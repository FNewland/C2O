"""Run an external program (the GPL simulator's tools, an FE solver, ...) as a subprocess.

The licence boundary (TOOL_MAP principle 8): GPL programs are only run as
separate executables that exchange files; nothing is imported or vendored.
``run_external`` never uses a shell, writes the given input files into a fresh
working directory, captures stdout/stderr and the files the program leaves
behind, and records the program path and version string in the result.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Sequence


class ExternalProgramNotFound(FileNotFoundError):
    pass


@dataclass
class RunResult:
    cmd: list[str]
    returncode: int
    stdout: str
    stderr: str
    workdir: Path
    program: str
    version: str
    duration_s: float
    files: dict[str, Path] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    def provenance(self) -> dict:
        return {"program": self.program, "version": self.version, "cmd": self.cmd,
                "returncode": self.returncode, "duration_s": round(self.duration_s, 3)}


def which(program: str) -> str | None:
    return shutil.which(program)


def run_external(cmd: Sequence[str], inputs: Mapping[str, str | bytes] | None = None,
                 timeout: float = 600.0, workdir: str | Path | None = None,
                 version_args: Sequence[str] | None = ("--version",),
                 env: Mapping[str, str] | None = None, check: bool = False) -> RunResult:
    """Run ``cmd`` (a list, no shell) in ``workdir`` (a new temp dir by default).

    ``inputs`` maps relative file names to their text/bytes, written before the
    run. ``version_args`` is appended to the program for the version string
    (``None`` to skip).
    """
    if isinstance(cmd, str):
        raise TypeError("cmd must be a list of arguments; shell strings are not accepted")
    cmd = [str(c) for c in cmd]
    prog = which(cmd[0]) if not Path(cmd[0]).is_file() else str(Path(cmd[0]).resolve())
    if prog is None:
        raise ExternalProgramNotFound(f"external program {cmd[0]!r} not found on PATH")
    wd = Path(workdir) if workdir else Path(tempfile.mkdtemp(prefix="c2o_ext_"))
    wd.mkdir(parents=True, exist_ok=True)
    for name, content in (inputs or {}).items():
        p = (wd / name).resolve()
        if wd.resolve() not in p.parents:
            raise ValueError(f"input file {name!r} escapes the working directory")
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            p.write_bytes(content)
        else:
            p.write_text(content, encoding="utf-8")
    before = {q for q in wd.rglob("*") if q.is_file()}
    version = ""
    if version_args is not None:
        try:
            vr = subprocess.run([prog, *version_args], capture_output=True, text=True,
                                timeout=30, cwd=wd)
            version = (vr.stdout or vr.stderr).strip().splitlines()[0] if (vr.stdout or vr.stderr) else ""
        except (OSError, subprocess.SubprocessError):
            version = ""
    t0 = time.monotonic()
    proc = subprocess.run([prog, *cmd[1:]], capture_output=True, text=True, timeout=timeout,
                          cwd=wd, env=dict(env) if env is not None else None)
    dt = time.monotonic() - t0
    after = {q for q in wd.rglob("*") if q.is_file()}
    files = {str(q.relative_to(wd)): q for q in sorted(after - before)}
    res = RunResult(cmd, proc.returncode, proc.stdout, proc.stderr, wd, prog, version, dt, files)
    if check and not res.ok:
        raise subprocess.CalledProcessError(proc.returncode, cmd, proc.stdout, proc.stderr)
    return res

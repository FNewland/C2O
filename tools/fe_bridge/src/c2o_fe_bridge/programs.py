"""The external GPL programs this tool drives: Gmsh (mesher) and CalculiX ``ccx`` (solver).

Licence boundary (TOOL_MAP principle 8): both are run only as separate executables through
``c2o_core.external.run_external``; the tool writes text input files and reads text output
files. The Gmsh Python module is never imported. Program names can be overridden with the
environment variables ``C2O_GMSH`` and ``C2O_CCX``.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ._core import external


class SolverError(RuntimeError):
    """The external program ran but reported an error. ``killed`` is True when the operating
    system stopped it (negative exit code, usually the out-of-memory killer)."""

    def __init__(self, message: str, returncode: int = 1):
        super().__init__(message)
        self.returncode = returncode

    @property
    def killed(self) -> bool:
        return self.returncode < 0


def gmsh_cmd() -> str:
    return os.environ.get("C2O_GMSH", "gmsh")


def ccx_cmd() -> str:
    return os.environ.get("C2O_CCX", "ccx")


def available(program: str) -> bool:
    cmd = {"gmsh": gmsh_cmd(), "ccx": ccx_cmd()}.get(program, program)
    return external.which(cmd) is not None or Path(cmd).is_file()


def have_fe() -> bool:
    return available("gmsh") and available("ccx")


@lru_cache(maxsize=None)
def version(program: str) -> str:
    """Version string of ``gmsh`` or ``ccx`` ("not found" when absent)."""
    import subprocess
    if not available(program):
        return "not found"
    cmd = {"gmsh": [gmsh_cmd(), "--version"], "ccx": [ccx_cmd(), "-v"]}[program]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    text = (p.stdout + p.stderr).strip()
    m = re.search(r"Version\s+([\d.]+)", text) or re.search(r"(\d+\.\d+(?:\.\d+)?)", text)
    return m.group(1) if m else "unknown"


def versions() -> dict:
    return {"gmsh": version("gmsh"), "ccx": version("ccx")}


@dataclass
class Run:
    name: str
    workdir: Path
    stdout: str
    files: dict
    provenance: dict


def _env(workdir: Path) -> dict:
    n = str(os.cpu_count() or 2)
    # Gmsh may write a preferences file under $HOME: keep it in the work directory.
    return {**os.environ, "HOME": str(workdir), "OMP_NUM_THREADS": n,
            "CCX_NPROC_EQUATION_SOLVER": n}


def run_gmsh(name: str, geo: str, workdir: Path, dim: int = 2, extra: dict | None = None,
             timeout: float = 900.0) -> Path:
    """Write ``<name>.geo`` and mesh it; returns the path of ``<name>.msh`` (MSH 2.2 ASCII)."""
    workdir = Path(workdir)
    inputs = {f"{name}.geo": geo, **(extra or {})}
    r = external.run_external([gmsh_cmd(), f"{name}.geo", f"-{dim}", "-format", "msh22",
                               "-o", f"{name}.msh", "-nopopup"],
                              inputs=inputs, timeout=timeout, workdir=workdir, version_args=None,
                              env=_env(workdir))
    msh = workdir / f"{name}.msh"
    if not r.ok or not msh.is_file() or "Error" in r.stderr:
        err = "\n".join(ln for ln in (r.stdout + r.stderr).splitlines() if "rror" in ln)[:2000]
        raise SolverError(f"gmsh failed on {name}.geo (exit {r.returncode}):\n{err}", r.returncode)
    return msh


def run_ccx(name: str, deck: str, workdir: Path, timeout: float = 3600.0) -> Run:
    """Write ``<name>.inp``, run ``ccx -i <name>``, return the ``.dat`` text and files."""
    workdir = Path(workdir)
    r = external.run_external([ccx_cmd(), "-i", name], inputs={f"{name}.inp": deck},
                              timeout=timeout, workdir=workdir, version_args=None,
                              env=_env(workdir))
    log = r.stdout + r.stderr
    dat = workdir / f"{name}.dat"
    if "*ERROR" in log or r.returncode != 0 or not dat.is_file() or dat.stat().st_size == 0:
        err = "\n".join(ln for ln in log.splitlines() if "ERROR" in ln)[:2000]
        hint = " (killed: out of memory?)" if r.returncode < 0 else ""
        raise SolverError(f"ccx failed on {name}.inp (exit {r.returncode}{hint}):\n{err}", r.returncode)
    prov = r.provenance()
    prov["version"] = version("ccx")
    return Run(name, workdir, log, {"dat": workdir / f"{name}.dat", "frd": workdir / f"{name}.frd",
                                    "inp": workdir / f"{name}.inp"}, prov)

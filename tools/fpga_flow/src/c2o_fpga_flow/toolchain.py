"""Find the open FPGA programs and record their versions.

Every program is run as a separate executable through ``c2o_core.external``
(TOOL_MAP principle 8: GHDL is GPL-2.0, Verilator LGPL-3.0 or Artistic-2.0,
Icarus Verilog GPL-2.0; Yosys, nextpnr and IceStorm are ISC). Nothing is
imported in-process and nothing is vendored.

Two builds are recognised for Yosys, nextpnr, IceStorm and SymbiYosys: the
native programs (distribution packages or the OSS CAD Suite) and the YoWASP
WebAssembly builds (``pip install yowasp-yosys yowasp-nextpnr-ice40``), which are
what S6 Chapter 12 used. The order is ``yowasp`` then ``native`` unless the
environment variable ``C2O_FPGA_TOOLCHAIN`` or a case file's ``toolchain:`` key
says ``native`` (or ``yowasp`` only). The simulators exist only as native builds.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from functools import lru_cache

# logical name -> {build: executable}
PROGRAMS: dict[str, dict[str, str]] = {
    "yosys": {"yowasp": "yowasp-yosys", "native": "yosys"},
    "nextpnr-ice40": {"yowasp": "yowasp-nextpnr-ice40", "native": "nextpnr-ice40"},
    "icepack": {"yowasp": "yowasp-icepack", "native": "icepack"},
    "icetime": {"native": "icetime"},
    "sby": {"yowasp": "yowasp-sby", "native": "sby"},
    "ghdl": {"native": "ghdl"},
    "iverilog": {"native": "iverilog"},
    "vvp": {"native": "vvp"},
    "verilator": {"native": "verilator"},
}
VERSION_ARGS: dict[str, list[str]] = {
    "yosys": ["-V"], "nextpnr-ice40": ["--version"], "icepack": None, "icetime": None,
    "sby": ["--help"], "ghdl": ["--version"], "iverilog": ["-V"], "vvp": ["-V"],
    "verilator": ["--version"],
}
LICENCES = {"yosys": "ISC", "nextpnr-ice40": "ISC", "icepack": "ISC", "icetime": "ISC",
            "sby": "ISC", "ghdl": "GPL-2.0", "iverilog": "GPL-2.0", "vvp": "GPL-2.0",
            "verilator": "LGPL-3.0-only or Artistic-2.0"}
BUILDS = ("yowasp", "native")


class ToolNotFound(FileNotFoundError):
    """An external FPGA program is not installed; tests skip, the CLI reports it."""


@dataclass(frozen=True)
class Program:
    name: str
    exe: str
    build: str
    path: str


def order(prefer: str | None = None) -> tuple[str, ...]:
    pref = (prefer or os.environ.get("C2O_FPGA_TOOLCHAIN") or "auto").lower()
    if pref in ("auto", ""):
        return BUILDS
    if pref == "native":
        return ("native", "yowasp")
    if pref == "yowasp":
        return ("yowasp", "native")
    if pref in ("native-only", "yowasp-only"):
        return (pref.split("-")[0],)
    raise ValueError("toolchain must be auto, native, yowasp, native-only or yowasp-only")


def find(name: str, prefer: str | None = None) -> Program | None:
    builds = PROGRAMS.get(name)
    if builds is None:
        raise KeyError(f"unknown program {name!r}")
    for b in order(prefer):
        exe = builds.get(b)
        if exe and (path := shutil.which(exe)):
            return Program(name, exe, b, path)
    return None


def require(name: str, prefer: str | None = None) -> Program:
    p = find(name, prefer)
    if p is None:
        exes = ", ".join(PROGRAMS[name].values())
        raise ToolNotFound(f"{name}: none of {exes} is on PATH")
    return p


def available(*names: str, prefer: str | None = None) -> bool:
    return all(find(n, prefer) is not None for n in names)


def version(name: str, prefer: str | None = None) -> str:
    p = find(name, prefer)
    if p is None:
        return ""
    return _version(name, p.path, p.exe)


@lru_cache(maxsize=None)
def _version(name: str, path: str, exe: str) -> str:
    """Version line of one executable (cached: the YoWASP builds start slowly)."""
    p = Program(name, exe, "", path)
    args = VERSION_ARGS.get(name)
    if args is None:
        return f"{p.exe} (no version option)"
    try:
        r = subprocess.run([p.path, *args], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ""
    lines = [ln.strip() for ln in (r.stdout + "\n" + r.stderr).splitlines() if ln.strip()]
    if name == "sby":
        return f"{p.exe} (SymbiYosys)"
    if name.startswith("nextpnr"):
        lines = [ln for ln in lines if "Version" in ln] or lines
    if not lines:
        return ""
    return lines[0].split(", ")[0].split(" (git sha1")[0][:100]


def report(prefer: str | None = None) -> list[dict]:
    """One row per program: name, build, executable, version, licence."""
    rows = []
    for name in PROGRAMS:
        p = find(name, prefer)
        rows.append({"program": name, "build": p.build if p else "-", "exe": p.path if p else "-",
                     "version": version(name, prefer) if p else "not installed",
                     "licence": LICENCES[name]})
    return rows

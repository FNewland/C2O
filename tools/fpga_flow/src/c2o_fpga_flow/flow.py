"""The open FPGA flow as functions: synthesis (Yosys), place and route with a timing
report (nextpnr), bitstream (IceStorm), static timing cross-check (icetime),
simulation (Icarus Verilog, GHDL, Verilator) and formal proofs (SymbiYosys).

Each step writes its inputs into a working directory and runs the program there
through ``c2o_core.external.run_external`` (no shell, files in and files out). The
parsers (``parse_stat_json``, ``parse_stat_text``, ``parse_nextpnr_report``,
``parse_nextpnr_log``, ``parse_sby``) are pure functions, so they are tested on
saved reports without the programs installed.

Only the iCE40 family is wired end to end (README, "Not yet built").
"""
from __future__ import annotations

import fnmatch
import json
import re
import shutil
import tempfile
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Mapping

import yaml

from ._core import c2o_core  # noqa: F401  (puts c2o_core on sys.path)
from c2o_core.external import RunResult, run_external

from . import toolchain
from .toolchain import ToolNotFound  # noqa: F401  (re-exported for callers)

PKG = Path(__file__).resolve().parent
HDL_DIR = PKG / "hdl"


class FlowError(RuntimeError):
    """A program ran but failed (non-zero exit, missing output)."""

    def __init__(self, msg: str, run: RunResult | None = None):
        tail = ""
        if run is not None:
            tail = "\n" + "\n".join((run.stdout + run.stderr).strip().splitlines()[-15:])
        super().__init__(msg + tail)
        self.run = run


@lru_cache(maxsize=None)
def devices() -> dict:
    from .data import load_yaml
    return load_yaml("devices.yaml")


def family_of(device: str) -> str:
    try:
        return devices()["devices"][device]["family"]
    except KeyError as exc:
        raise KeyError(f"unknown device {device!r} (data/devices.yaml)") from exc


# ---------------------------------------------------------------- parsers
def classify_cells(cells: Mapping[str, int], family: str = "ice40") -> dict[str, int]:
    """Group primitive counts into lut4 / ff / carry / bram / ... by the family's patterns."""
    pats = devices()["families"][family]["cells"]
    out = {k: 0 for k in pats}
    for name, n in cells.items():
        for k, globs in pats.items():
            if any(fnmatch.fnmatchcase(name, g) for g in globs):
                out[k] += int(n)
                break
    return out


def parse_stat_json(doc: Mapping | str) -> dict[str, int]:
    """Primitive counts of the whole design from Yosys ``stat -json`` (any version
    from 0.33 on): ``design.num_cells_by_type`` without hierarchy entries."""
    if isinstance(doc, str):
        doc = json.loads(doc)
    by = doc["design"]["num_cells_by_type"]
    mods = {m.lstrip("\\") for m in (doc.get("modules") or {})}
    return {k: int(v) for k, v in by.items() if not k.startswith("$") and k.lstrip("\\") not in mods}


def parse_stat_text(text: str) -> dict[str, int]:
    """Primitive counts from a text ``stat`` report (both the old "name count" and the
    new "count name" layouts). With a hierarchy, the last section (design totals) wins."""
    part = text.split("design hierarchy")[-1]
    cells: dict[str, int] = {}
    for m in re.finditer(r"^\s+(\d+)\s+(SB_\w+|\$\w+)\s*$", part, re.M):
        cells[m.group(2)] = int(m.group(1))
    for m in re.finditer(r"^\s+(SB_\w+)\s+(\d+)\s*$", part, re.M):
        cells[m.group(1)] = int(m.group(2))
    return {k: v for k, v in cells.items() if not k.startswith("$")}


def parse_nextpnr_report(doc: Mapping | str) -> dict:
    """Fmax per clock (MHz) and utilisation from nextpnr ``--report``."""
    if isinstance(doc, str):
        doc = json.loads(doc)
    clocks = {k: {"achieved_mhz": float(v["achieved"]), "constraint_mhz": float(v["constraint"])}
              for k, v in (doc.get("fmax") or {}).items()}
    util = {k: {"used": int(v["used"]), "available": int(v["available"])}
            for k, v in (doc.get("utilization") or {}).items()}
    fmax = min((c["achieved_mhz"] for c in clocks.values()), default=None)
    return {"fmax_mhz": fmax, "clocks": clocks, "utilization": util}


def parse_nextpnr_log(text: str) -> dict:
    """Fmax and logic-cell count from a nextpnr log (last occurrence: after routing)."""
    f = re.findall(r"Max frequency for clock .*?: ([0-9.]+) MHz", text)
    lc = re.findall(r"ICESTORM_LC:\s+(\d+)/\s*(\d+)", text)
    return {"fmax_mhz": float(f[-1]) if f else None,
            "logic_cells": int(lc[-1][0]) if lc else None,
            "logic_cells_available": int(lc[-1][1]) if lc else None}


def parse_icetime(text: str) -> float | None:
    m = re.search(r"Timing estimate:\s*([0-9.]+) ns \(([0-9.]+) MHz\)", text)
    return float(m.group(2)) if m else None


def parse_sby(text: str) -> dict:
    status = ("PASS" if "DONE (PASS" in text else "FAIL" if "DONE (FAIL" in text
              else "UNKNOWN" if "DONE (UNKNOWN" in text else "ERROR")
    m = re.search(r"failed assertion .*? at (\S+)", text)
    return {"status": status, "failed_at": m.group(1) if m else None,
            "counterexample_in_basecase": "FAIL for basecase" in text or
            bool(re.search(r"basecase: .*BMC failed", text)),
            "proof_by_induction": "successful proof by k-induction" in text}


# ---------------------------------------------------------------- helpers
def _workdir(workdir) -> Path:
    wd = Path(workdir) if workdir else Path(tempfile.mkdtemp(prefix="c2o_fpga_"))
    wd.mkdir(parents=True, exist_ok=True)
    return wd


def stage(sources: Iterable[str | Path], workdir: Path,
          derive: Iterable[Mapping] = ()) -> list[str]:
    """Copy source files (read-only originals) into ``workdir`` by base name; then make
    derived files by exact text replacement (a mutant for a formal check, a changed
    parameter). Each replacement must match, or the step fails."""
    names = []
    texts: dict[str, str] = {}
    for s in sources:
        p = Path(s)
        if not p.is_file():
            raise FileNotFoundError(f"HDL source not found: {p}")
        (workdir / p.name).write_bytes(p.read_bytes())
        texts[p.name] = p.read_text(encoding="utf-8", errors="replace")
        names.append(p.name)
    for d in derive or ():
        base = d["from"]
        txt = texts.get(base) or (workdir / base).read_text(encoding="utf-8")
        for old, new in d.get("replace", []):
            if old not in txt:
                raise FlowError(f"derive {d['name']}: text {old!r} not found in {base}")
            txt = txt.replace(old, new)
        (workdir / d["name"]).write_text(txt, encoding="utf-8")
        texts[d["name"]] = txt
        names.append(d["name"])
    return names


def _run(prog: toolchain.Program, args: list[str], wd: Path, timeout: float) -> RunResult:
    return run_external([prog.path, *args], workdir=wd, timeout=timeout, version_args=None)


# ---------------------------------------------------------------- synthesis
@dataclass
class SynthResult:
    top: str
    family: str
    cells: dict[str, int]
    counts: dict[str, int]
    json_path: Path
    workdir: Path
    program: str
    version: str
    seconds: float

    def to_dict(self) -> dict:
        return {"top": self.top, "cells": self.cells, **self.counts,
                "yosys": self.version, "synth_s": round(self.seconds, 2)}


def synth(sources: Iterable[str | Path], top: str, device: str = "up5k",
          options: Iterable[str] = (), params: Mapping[str, object] | None = None,
          workdir=None, prefer: str | None = None, timeout: float = 1800,
          derive: Iterable[Mapping] = ()) -> SynthResult:
    """Yosys ``synth_<family>``; counts from ``stat -json`` of the flattened design."""
    fam = family_of(device)
    yosys = toolchain.require("yosys", prefer)
    wd = _workdir(workdir)
    names = stage(sources, wd, derive)
    vlog = [n for n in names if n.endswith((".v", ".sv"))]
    if not vlog:
        raise FlowError("synthesis needs Verilog sources (.v/.sv); VHDL synthesis via the "
                        "GHDL plug-in is not wired (README, Not yet built)")
    lines = ["read_verilog " + ("-sv " if any(n.endswith(".sv") for n in vlog) else "") + " ".join(vlog)]
    for k, v in (params or {}).items():
        lines.append(f"chparam -set {k} {v} {top}")
    synth_cmd = devices()["families"][fam]["synth"]
    lines.append(f"{synth_cmd} -top {top} {' '.join(options)} -json {top}.json".replace("  ", " "))
    lines.append(f"tee -q -o {top}_stat.json stat -json")
    lines.append(f"tee -q -o {top}.stat stat")
    (wd / f"syn_{top}.ys").write_text("\n".join(lines) + "\n", encoding="utf-8")
    t0 = time.monotonic()
    r = _run(yosys, ["-q", f"syn_{top}.ys"], wd, timeout)
    dt = time.monotonic() - t0
    if not r.ok or not (wd / f"{top}_stat.json").is_file():
        raise FlowError(f"yosys failed on {top}", r)
    cells = parse_stat_json((wd / f"{top}_stat.json").read_text(encoding="utf-8"))
    return SynthResult(top, fam, cells, classify_cells(cells, fam), wd / f"{top}.json", wd,
                       yosys.exe, toolchain.version("yosys", prefer), dt)


# ---------------------------------------------------------------- place and route
@dataclass
class PnrResult:
    top: str
    seed: int
    fmax_mhz: float | None
    clocks: dict
    utilization: dict
    asc_path: Path | None
    program: str
    version: str
    seconds: float

    @property
    def logic_cells(self) -> int | None:
        u = self.utilization.get("ICESTORM_LC")
        return u["used"] if u else None

    def to_dict(self) -> dict:
        return {"seed": self.seed, "fmax_mhz": self.fmax_mhz, "logic_cells": self.logic_cells,
                "utilization": self.utilization, "nextpnr": self.version,
                "pnr_s": round(self.seconds, 2)}


def pnr(synth_json: str | Path, top: str, device: str = "up5k", package: str = "sg48",
        freq_hz: float = 12e6, seed: int = 1, workdir=None, prefer: str | None = None,
        pcf: str | Path | None = None, timeout: float = 1800) -> PnrResult:
    fam = family_of(device)
    dev = devices()["devices"][device]
    prog = toolchain.require(devices()["families"][fam]["pnr"], prefer)
    wd = _workdir(workdir or Path(synth_json).parent)
    js = Path(synth_json)
    if js.parent.resolve() != wd.resolve():
        shutil.copy(js, wd / js.name)
    rep, asc = f"{top}_s{seed}_rep.json", f"{top}_s{seed}.asc"
    args = [dev["nextpnr_flag"], "--package", package, "--json", js.name,
            "--freq", f"{freq_hz / 1e6:g}", "--seed", str(seed), "--report", rep, "--asc", asc]
    if pcf:
        shutil.copy(pcf, wd / Path(pcf).name)
        args += ["--pcf", Path(pcf).name]
    else:
        args += ["--pcf-allow-unconstrained"]
    t0 = time.monotonic()
    r = _run(prog, args, wd, timeout)
    dt = time.monotonic() - t0
    if not r.ok or not (wd / rep).is_file():
        raise FlowError(f"nextpnr failed on {top}", r)
    p = parse_nextpnr_report((wd / rep).read_text(encoding="utf-8"))
    return PnrResult(top, seed, p["fmax_mhz"], p["clocks"], p["utilization"],
                     wd / asc if (wd / asc).is_file() else None, prog.exe,
                     toolchain.version(prog.name, prefer), dt)


def bitstream(asc: str | Path, prefer: str | None = None, timeout: float = 600) -> dict:
    prog = toolchain.require("icepack", prefer)
    asc = Path(asc)
    out = asc.with_suffix(".bin")
    r = _run(prog, [asc.name, out.name], asc.parent, timeout)
    if not r.ok or not out.is_file():
        raise FlowError("icepack failed", r)
    return {"path": str(out), "bytes": out.stat().st_size}


def icetime(asc: str | Path, device: str = "up5k", freq_hz: float = 12e6,
            timeout: float = 600) -> float | None:
    """Independent static timing estimate (MHz) of a routed iCE40 design (IceStorm)."""
    prog = toolchain.require("icetime", "native")
    asc = Path(asc)
    dev = devices()["devices"][device]["icetime_device"]
    r = _run(prog, ["-d", dev, "-c", f"{freq_hz / 1e6:g}", asc.name], asc.parent, timeout)
    return parse_icetime(r.stdout + r.stderr)


# ---------------------------------------------------------------- simulation
@dataclass
class SimResult:
    simulator: str
    top: str
    output: str
    returncode: int
    seconds: float
    build_seconds: float
    version: str

    def to_dict(self) -> dict:
        return {"simulator": self.simulator, "top": self.top, "returncode": self.returncode,
                "sim_s": round(self.seconds, 2), "build_s": round(self.build_seconds, 2),
                "version": self.version}


def simulate(simulator: str, sources: Iterable[str | Path], top: str,
             params: Mapping[str, object] | None = None, workdir=None, std: str = "08",
             timeout: float = 3600, derive: Iterable[Mapping] = (),
             options: Iterable[str] = ()) -> SimResult:
    """Run a self-checking testbench and return its console output.

    iverilog: ``iverilog -g2012 -s top -P top.K=V`` then ``vvp -n``;
    ghdl: analyse (``--std``), elaborate, run with ``-gK=V``;
    verilator: ``verilator --binary --timing -GK=V`` then the executable.
    """
    wd = _workdir(workdir)
    names = stage(sources, wd, derive)
    params = dict(params or {})
    t_build = 0.0
    if simulator == "iverilog":
        iv, vvp = toolchain.require("iverilog"), toolchain.require("vvp")
        args = ["-g2012", "-o", f"{top}.vvp", "-s", top, *options]
        args += [f"-P{top}.{k}={v}" for k, v in params.items()]
        t0 = time.monotonic()
        r = _run(iv, args + names, wd, timeout)
        t_build = time.monotonic() - t0
        if not r.ok:
            raise FlowError(f"iverilog failed on {top}", r)
        t0 = time.monotonic()
        r = _run(vvp, ["-n", f"{top}.vvp"], wd, timeout)
        ver = toolchain.version("iverilog")
    elif simulator == "ghdl":
        g = toolchain.require("ghdl")
        t0 = time.monotonic()
        vhd = [n for n in names if n.endswith((".vhd", ".vhdl"))]
        for step in (["-a", f"--std={std}", *options, *vhd], ["-e", f"--std={std}", top]):
            r = _run(g, step, wd, timeout)
            if not r.ok:
                raise FlowError(f"ghdl {step[0]} failed on {top}", r)
        t_build = time.monotonic() - t0
        t0 = time.monotonic()
        r = _run(g, ["-r", f"--std={std}", top, *[f"-g{k}={v}" for k, v in params.items()]],
                 wd, timeout)
        ver = toolchain.version("ghdl")
    elif simulator == "verilator":
        v = toolchain.require("verilator")
        args = ["--binary", "-Wno-fatal", "--timing", "-O3", "--top-module", top,
                *options, *[f"-G{k}={val}" for k, val in params.items()], *names, "-o", f"V{top}"]
        t0 = time.monotonic()
        r = _run(v, args, wd, timeout)
        t_build = time.monotonic() - t0
        exe = wd / "obj_dir" / f"V{top}"
        if not r.ok or not exe.is_file():
            raise FlowError(f"verilator failed on {top}", r)
        t0 = time.monotonic()
        r = run_external([str(exe)], workdir=wd, timeout=timeout, version_args=None)
        ver = toolchain.version("verilator")
    else:
        raise ValueError("simulator must be iverilog, ghdl or verilator")
    dt = time.monotonic() - t0
    return SimResult(simulator, top, r.stdout + r.stderr, r.returncode, dt, t_build, ver)


def extract(output: str, spec: Mapping[str, object]) -> dict:
    """Pull values out of simulator output. ``spec`` maps a name to a regex (first
    match) or ``{regex: ..., all: true, type: int|str}``. One group gives a value,
    several a list; decimal strings become ints unless ``type: str`` (hexadecimal
    values that happen to have only decimal digits)."""
    out = {}
    for name, sp in spec.items():
        rx, every = (sp, False) if isinstance(sp, str) else (sp["regex"], bool(sp.get("all")))
        as_str = isinstance(sp, dict) and sp.get("type") == "str"

        def conv(s, as_str=as_str):
            return s if as_str or not re.fullmatch(r"-?\d+", s) else int(s)

        ms = list(re.finditer(rx, output))
        vals = [[conv(g) for g in m.groups()] if len(m.groups()) > 1 else conv(m.group(1))
                for m in ms]
        out[name] = vals if every else (vals[0] if vals else None)
    return out


# ---------------------------------------------------------------- formal
def formal(sby_file: str, sources: Iterable[str | Path], task: str | None = None,
           workdir=None, prefer: str | None = None, derive: Iterable[Mapping] = (),
           timeout: float = 1800) -> dict:
    """Run SymbiYosys on ``sby_file`` (one of the staged or derived files)."""
    prog = toolchain.require("sby", prefer)
    wd = _workdir(workdir)
    stage(sources, wd, derive)
    stem = Path(sby_file).stem + (f"_{task}" if task else "")
    shutil.rmtree(wd / stem, ignore_errors=True)
    t0 = time.monotonic()
    r = _run(prog, ["-f", Path(sby_file).name, *([task] if task else [])], wd, timeout)
    res = parse_sby(r.stdout + r.stderr)
    res["seconds"] = round(time.monotonic() - t0, 2)
    res["returncode"] = r.returncode
    return res


def yosys_script(sources: Iterable[str | Path], script: str, workdir=None,
                 prefer: str | None = None, timeout: float = 600) -> RunResult:
    """Run an arbitrary Yosys script over staged sources (used by benchmarks)."""
    yosys = toolchain.require("yosys", prefer)
    wd = _workdir(workdir)
    stage(sources, wd)
    (wd / "run.ys").write_text(script, encoding="utf-8")
    r = _run(yosys, ["-q", "run.ys"], wd, timeout)
    if not r.ok:
        raise FlowError("yosys script failed", r)
    return r


def load_yaml(path: str | Path) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))

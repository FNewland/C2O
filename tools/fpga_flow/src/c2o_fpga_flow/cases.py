"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.fpga_flow.flow/1``     synthesis, place and route, bitstream, simulation and
  formal steps on HDL sources, each compared with an expectation or a reference model
* ``c2o.fpga_flow.seu/1``      configuration-memory upset and scrub budget of an SRAM FPGA
* ``c2o.fpga_flow.edac/1``     memory EDAC with scrubbing (SEC-DED word model, symbol codes,
  scrub engine sizing)
* ``c2o.fpga_flow.tmr/1``      TMR reliability (voter, common cause, register TMR, partitions)
* ``c2o.fpga_flow.campaign/1`` fault-injection and beam-test planning statistics

Rates are strings with units (``"1.25e-9 /day"``, ``"2000 FIT"``), times and frequencies
strings with units (``"20 min"``, ``"12 MHz"``) or ``{eosat1: <file.yaml:key>}`` references;
bare numbers are refused for them. Counts and fractions are plain numbers.
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__, edac, flow, models, seu, stats, tmr, toolchain
from ._core import casefile, i18n, numbers
from .qty import DAY, YEAR, QuantityError, parse_flux, parse_q, parse_rate

SCHEMA_PREFIX = "c2o.fpga_flow."


def _tr(lang):
    """Translator for one run: keys live in i18n/{en,fr}.yaml under ``fpga_flow.``."""
    return lambda key, **kw: i18n.t(f"fpga_flow.{key}", lang, **kw)


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "labels": self.labels, "skipped": self.skipped,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail}
                           for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ loading helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(_tr(None)("err.mapping", path=path))
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _load(path, schema: str, allowed: set[str], eosat1_root=None):
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw) or raw.get("orbit_period") == "eosat1":
        from c2o_core import eosat1
        cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    except casefile.CaseError as exc:
        raise CaseError(str(exc)) from exc
    doc["_raw"] = raw
    doc["_cfg"] = cfg
    return doc, path.parent


def _isref(raw) -> bool:
    return isinstance(raw, dict) and set(raw) == {"eosat1"}


def _q(value, raw, dim: str, key: str) -> float:
    """A quantity: a resolved EOSAT-1 reference (already SI) or a string with units."""
    if _isref(raw):
        return float(value)
    try:
        return parse_q(raw, dim, key)
    except QuantityError as exc:
        raise CaseError(str(exc)) from exc


def _rate(raw, key: str) -> float:
    try:
        return parse_rate(raw, key)
    except QuantityError as exc:
        raise CaseError(str(exc)) from exc


def _keys(d: dict, allowed: set[str], where: str) -> None:
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(_tr(None)("err.unknown_keys", where=where, keys=sorted(unknown)))


def _row(res: CaseResult, label, value, unit, inputs, check, kind="calculated", basis=""):
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL,
                                      version=__version__, inputs_sha=numbers.inputs_sha(inputs),
                                      check=check, kind=kind, basis=basis))


def expect_ok(value, spec) -> bool:
    """``spec``: a number or string (equal), [lo, hi] (inclusive) or {min:, max:}."""
    if value is None:
        return False
    if isinstance(spec, list) and len(spec) == 2:
        return spec[0] <= value <= spec[1]
    if isinstance(spec, dict):
        ok = True
        if "min" in spec:
            ok &= value >= spec["min"]
        if "max" in spec:
            ok &= value <= spec["max"]
        return ok
    if isinstance(spec, float) or isinstance(value, float):
        return math.isclose(float(value), float(spec), rel_tol=1e-9, abs_tol=1e-12)
    return value == spec


def _spec_text(spec) -> str:
    if isinstance(spec, list):
        return f"∈ [{spec[0]}, {spec[1]}]"
    if isinstance(spec, dict):
        return " , ".join(f"{'≥' if k == 'min' else '≤'} {v}" for k, v in spec.items())
    return f"= {spec}"


# ------------------------------------------------------------------ flow
FLOW_KEYS = {"toolchain", "sources_root", "target", "designs", "simulations", "formal", "ratios",
             "watchdog_sizing"}
DESIGN_KEYS = {"name", "top", "sources", "options", "params", "derive", "pnr", "seeds",
               "bitstream", "icetime", "expect"}
SIM_KEYS = {"name", "simulator", "sources", "top", "params", "derive", "std", "options",
            "extract", "model", "expect", "timeout_s"}
FORMAL_KEYS = {"name", "sby", "task", "sources", "derive", "expect", "expect_basecase"}


def _sources(base: Path, root: str | None, names) -> list[Path]:
    """Source paths: relative to ``sources_root`` (itself relative to the case file), or
    ``pkg:<file>`` for the designs shipped in ``c2o_fpga_flow/hdl``."""
    r = (base / root).resolve() if root else base
    out = []
    for n in names:
        if str(n).startswith("pkg:"):
            out.append(flow.HDL_DIR / str(n)[4:])
        elif str(n).startswith("case:"):
            out.append(base / str(n)[5:])
        else:
            p = Path(n)
            out.append(p if p.is_absolute() else (r / p))
    return out


def _value_of(res_data: dict, ref: str) -> float:
    """``design.key`` or ``a.key/b.key`` over synthesis and simulation results."""
    if "/" in ref:
        a, b = ref.split("/", 1)
        return _value_of(res_data, a) / _value_of(res_data, b)
    name, _, key = ref.strip().partition(".")
    for group in ("designs", "simulations"):
        d = res_data.get(group, {}).get(name)
        if d is not None:
            v = d.get(key, (d.get("extracted") or {}).get(key))
            if v is not None:
                return float(v)
    raise KeyError(ref)


def run_flow(path, eosat1_root=None, workdir=None, lang=None) -> CaseResult:
    T = _tr(lang)
    case, base = _load(path, "c2o.fpga_flow.flow/1", FLOW_KEYS, eosat1_root)
    raw = case["_raw"]
    prefer = case.get("toolchain")
    tgt = case.get("target") or {}
    _keys(tgt, {"device", "package", "freq"}, "target")
    device = tgt.get("device", "up5k")
    package = tgt.get("package", "sg48")
    freq = _q(tgt.get("freq", "12 MHz"), (raw.get("target") or {}).get("freq", "12 MHz"),
              "frequency", "target.freq")
    root = case.get("sources_root")
    work = Path(workdir) if workdir else None
    if work is None:
        import tempfile
        work = Path(tempfile.mkdtemp(prefix="c2o_fpga_flow_"))
    res = CaseResult("flow", case.get("title", T("title.flow")),
                     {"toolchain": {}, "target": {"device": device, "package": package,
                                                  "freq_mhz": freq / 1e6},
                      "designs": {}, "simulations": {}, "formal": {}, "workdir": str(work)})
    used = set()
    # ---------------- synthesis and place and route
    table = []
    for i, d in enumerate(case.get("designs") or []):
        _keys(d, DESIGN_KEYS, f"designs[{i}]")
        top = d["top"]
        name = d.get("name", top)
        wd = work / name
        try:
            s = flow.synth(_sources(base, root, d["sources"]), top, device, d.get("options", []),
                           d.get("params"), wd, prefer, derive=d.get("derive", ()))
        except toolchain.ToolNotFound as exc:
            res.skipped.append(T("skip.step", step=name, reason=exc))
            continue
        used.add("yosys")
        out = s.to_dict()
        if d.get("pnr", True):
            seeds = d.get("seeds", [1])
            runs = []
            try:
                for sd in seeds:
                    runs.append(flow.pnr(s.json_path, top, device, package, freq, int(sd), wd, prefer))
                used.add("nextpnr-ice40")
            except toolchain.ToolNotFound as exc:
                res.skipped.append(T("skip.step", step=f"{name} (P&R)", reason=exc))
            if runs:
                fm = [r.fmax_mhz for r in runs if r.fmax_mhz is not None]
                out["pnr"] = [r.to_dict() for r in runs]
                out["fmax_mhz"] = statistics.median(fm) if fm else None
                out["fmax_mhz_seeds"] = sorted(fm)
                out["logic_cells"] = runs[0].logic_cells
                out["logic_cells_available"] = runs[0].utilization.get("ICESTORM_LC", {}).get("available")
                if out["fmax_mhz"]:
                    out["slack_ns"] = 1e9 / freq - 1e3 / out["fmax_mhz"]
                asc = runs[0].asc_path
                if d.get("bitstream") and asc:
                    try:
                        out["bitstream_bytes"] = flow.bitstream(asc, prefer)["bytes"]
                        used.add("icepack")
                    except toolchain.ToolNotFound as exc:
                        res.skipped.append(T("skip.step", step=f"{name} (icepack)", reason=exc))
                if d.get("icetime") and asc:
                    try:
                        out["icetime_mhz"] = flow.icetime(asc, device, freq)
                        used.add("icetime")
                    except toolchain.ToolNotFound as exc:
                        res.skipped.append(T("skip.step", step=f"{name} (icetime)", reason=exc))
        res.data["designs"][name] = out
        table.append([name, out.get("lut4"), out.get("ff"), out.get("carry"), out.get("bram"),
                      out.get("logic_cells", "-"),
                      f"{out['fmax_mhz']:.1f}" if out.get("fmax_mhz") else "-",
                      f"{out['slack_ns']:.1f}" if out.get("slack_ns") is not None else "-"])
        for k, spec in (d.get("expect") or {}).items():
            v = out.get(k)
            res.checks.append(Check(f"{name}: {k} {_spec_text(spec)}", expect_ok(v, spec), f"{k} = {v}"))
        _row(res, T("row.cells", name=name), f"{out['lut4']} / {out['ff']} / {out['carry']} / {out['bram']}",
             "cells", {"top": top, "sources": [str(x) for x in d["sources"]], "options": d.get("options", [])},
             T("chk.cells", yosys=s.version))
        if out.get("fmax_mhz"):
            _row(res, T("row.fmax", name=name, n=len(out["fmax_mhz_seeds"])), out["fmax_mhz"], "MHz",
                 {"top": top, "device": device, "seeds": d.get("seeds", [1])},
                 T("chk.fmax", device=device, package=package, f=f"{freq/1e6:g}")
                 + (f"; icetime {out['icetime_mhz']:.1f} MHz" if out.get("icetime_mhz") else ""))
            if out.get("icetime_mhz"):
                agree = abs(out["icetime_mhz"] / out["fmax_mhz"] - 1) <= 0.25
                res.checks.append(Check(T("check.icetime", name=name), agree,
                                        f"nextpnr {out['fmax_mhz']:.1f} MHz, icetime {out['icetime_mhz']:.1f} MHz"))
    if table:
        res.tables.append(("designs", [T("col.design"), "LUT4", "FF", T("col.carry"), "BRAM",
                                       T("col.logic_cells"), "Fmax MHz", T("col.slack", f=f"{freq/1e6:g}")],
                           table))
    # ---------------- watchdog sizing (analytic, linked to EOSAT-1)
    wsz = case.get("watchdog_sizing")
    if wsz:
        rw = raw["watchdog_sizing"]
        _keys(wsz, {"timeout_ticks", "tick", "window", "clock", "design", "extra_registers"},
              "watchdog_sizing")
        ticks = float(wsz["timeout_ticks"])
        tick = _q(wsz["tick"], rw["tick"], "time", "watchdog_sizing.tick")
        win = _q(wsz["window"], rw["window"], "time", "watchdog_sizing.window")
        clk = _q(wsz["clock"], rw["clock"], "frequency", "watchdog_sizing.clock")
        extra = int(wsz.get("extra_registers", 2))
        sz = models.watchdog_sizing(ticks * tick, win, clk, extra)
        res.data["watchdog_sizing"] = sz
        _row(res, T("row.wdt_timeout"), sz["timeout_cycles"], "cycles",
             {"ticks": ticks, "tick": tick, "clock": clk}, T("chk.times_clock"))
        _row(res, T("row.wdt_window"), sz["window_cycles"], "cycles", {"w": win, "clock": clk},
             T("chk.times_clock"))
        _row(res, T("row.wdt_bits"), sz["counter_bits"], "bits", sz,
             f"2^{sz['counter_bits']-1} < {sz['timeout_cycles']} ≤ 2^{sz['counter_bits']}")
        dn = wsz.get("design")
        if dn and dn in res.data["designs"]:
            ff = res.data["designs"][dn]["ff"]
            res.checks.append(Check(T("check.wdt_ff", name=dn, extra=extra), ff == sz["flip_flops"],
                                    T("det.synth_vs_analytic", a=ff, b=sz["flip_flops"])))
    # ---------------- simulations
    for i, sm in enumerate(case.get("simulations") or []):
        _keys(sm, SIM_KEYS, f"simulations[{i}]")
        name = sm.get("name", sm["top"])
        try:
            r = flow.simulate(sm["simulator"], _sources(base, root, sm["sources"]), sm["top"],
                              sm.get("params"), work / name, str(sm.get("std", "08")),
                              float(sm.get("timeout_s", 3600)), sm.get("derive", ()),
                              sm.get("options", ()))
        except toolchain.ToolNotFound as exc:
            res.skipped.append(T("skip.step", step=name, reason=exc))
            continue
        used.add(sm["simulator"])
        ex = flow.extract(r.output, sm.get("extract") or {})
        out = r.to_dict()
        out["extracted"] = ex
        res.data["simulations"][name] = out
        if r.returncode != 0:
            res.checks.append(Check(T("check.sim_exit", name=name), False, f"returncode {r.returncode}"))
        for k, spec in (sm.get("expect") or {}).items():
            v = ex.get(k, out.get(k))
            res.checks.append(Check(f"{name}: {k} {_spec_text(spec)}", expect_ok(v, spec), f"{k} = {v}"))
        if sm.get("model"):
            _apply_model(res, name, sm["model"], ex, out, T)
    # ---------------- formal
    for i, fm in enumerate(case.get("formal") or []):
        _keys(fm, FORMAL_KEYS, f"formal[{i}]")
        name = fm.get("name", Path(fm["sby"]).stem)
        try:
            r = flow.formal(fm["sby"], _sources(base, root, fm.get("sources", [])), fm.get("task"),
                            work / name, prefer, fm.get("derive", ()))
        except toolchain.ToolNotFound as exc:
            res.skipped.append(T("skip.step", step=name, reason=exc))
            continue
        used.add("sby")
        res.data["formal"][name] = r
        if "expect" in fm:
            res.checks.append(Check(T("check.formal", name=name, status=fm["expect"]), r["status"] == fm["expect"],
                                    f"status {r['status']}" + (f", {r['failed_at']}" if r["failed_at"] else "")))
        if "expect_basecase" in fm:
            res.checks.append(Check(T("check.basecase", name=name, v=fm["expect_basecase"]),
                                    r["counterexample_in_basecase"] == fm["expect_basecase"],
                                    f"{r['counterexample_in_basecase']}"))
    if res.data["formal"]:
        res.tables.append(("formal", [T("col.proof"), T("col.status"), T("col.failed_at"), "s"],
                           [[k, v["status"], v["failed_at"] or "-", v["seconds"]]
                            for k, v in res.data["formal"].items()]))
    # ---------------- ratios
    for i, ra in enumerate(case.get("ratios") or []):
        _keys(ra, {"name", "num", "den", "expect"}, f"ratios[{i}]")
        try:
            v = _value_of(res.data, ra["num"]) / _value_of(res.data, ra["den"])
        except (KeyError, ZeroDivisionError, TypeError):
            res.skipped.append(T("skip.ratio", name=ra["name"]))
            continue
        res.data.setdefault("ratios", {})[ra["name"]] = v
        _row(res, ra["name"], v, "-", ra, f"{ra['num']} / {ra['den']}")
        if "expect" in ra:
            res.checks.append(Check(f"{ra['name']} {_spec_text(ra['expect'])}", expect_ok(v, ra["expect"]),
                                    f"{v:.4g}"))
    res.data["toolchain"] = {n: toolchain.version(n, prefer) for n in sorted(used)}
    if res.skipped:
        res.labels.append(T("label.incomplete"))
    return res


def _apply_model(res: CaseResult, name: str, model: dict, ex: dict, out: dict, T) -> None:
    kind = model.get("kind")
    if kind == "watchdog":
        _keys(model, {"kind", "timeout", "window", "kicks", "cycles", "reset_cycles", "field"},
              f"{name}.model")
        ref = models.watchdog_bites(int(model["timeout"]), int(model["window"]), model["kicks"],
                                    int(model["cycles"]), int(model.get("reset_cycles", 2)))
        got = [(int(c), str(e).strip("'") in ("1", "True", "true"))
               for c, e in (ex.get(model.get("field", "bites")) or [])]
        out["model"] = [list(x) for x in ref]
        res.checks.append(Check(T("check.wdt_model", name=name), got == ref,
                                T("det.sim_model", a=got, b=ref)))
        early = T("word.early")
        _row(res, T("row.bites", name=name), ", ".join(f"{c}{f' ({early})' if e else ''}" for c, e in got),
             "cycle", model, T("chk.model_same") if got == ref else T("chk.model_differs"))
    elif kind == "secded":
        _keys(model, {"kind", "words", "double_words", "seed", "word"}, f"{name}.model")
        n1 = int(model["words"])
        n2 = int(model.get("double_words", n1))
        w0 = int(model.get("word", 0x0801C000))
        ref = models.secded_exhaustive(models.random_words(n1, int(model.get("seed", 5)), w0), n2)
        cw = models.secded_encode(w0)
        out["model"] = {**ref, "codeword": f"{cw:010X}"}
        got = str(ex.get("codeword", "")).upper()
        got = got[2:] if got.startswith("0X") else got
        got = got.rjust(10, "0")[-10:]
        res.checks.append(Check(T("check.codeword", name=name, w=f"0x{w0:08X}"), got == f"{cw:010X}",
                                f"HDL 0x{got}, model 0x{cw:010X}"))
        for k, rk in (("single", "single_corrected"), ("double", "double_flagged")):
            if k in ex:
                res.checks.append(Check(T(f"check.secded_{k}", name=name), ex[k] == ref[rk],
                                        f"HDL {ex[k]}, model {ref[rk]}"))
        if "failures" in ex:
            res.checks.append(Check(T("check.secded_fail", name=name), ex["failures"] == 0 == ref["failures"],
                                    f"HDL {ex['failures']}, model {ref['failures']}"))
        _row(res, T("row.codeword", w=f"0x{w0:08X}"), f"0x{got}", "-", model, f"Python 0x{cw:010X}")
        if "single" in ex:
            _row(res, T("row.secded_counts"), f"{ex['single']} / {ex['double']} / {ex.get('failures', 0)}",
                 "cases", model, f"model {ref['single_corrected']} / {ref['double_flagged']} / {ref['failures']}")
    elif kind == "scrub_campaign":
        _keys(model, {"kind", "depth", "gap", "p_ppm", "cycles_per_visit", "sigma_limit", "mc_samples",
                      "seed"}, f"{name}.model")
        visits = int(ex["visits"])
        e = edac.scrub_campaign_expectation(int(model["depth"]), int(model["gap"]), float(model["p_ppm"]),
                                            visits, int(model.get("cycles_per_visit", 4)),
                                            mc_samples=int(model.get("mc_samples", 400_000)),
                                            seed=int(model.get("seed", 3)))
        unc = int(ex["uncorrectable"])
        z = (unc - e["expected_unc_exact"]) / e["sigma"]
        e["z_vs_exact"] = z
        e["z_vs_closed_form"] = (unc - e["expected_unc_closed_form"]) / math.sqrt(e["expected_unc_closed_form"])
        out["model"] = e
        lim = float(model.get("sigma_limit", 3.0))
        res.checks.append(Check(T("check.campaign", name=name, k=f"{lim:g}"), abs(z) <= lim,
                                T("det.campaign", unc=unc, ex=f"{e['expected_unc_exact']:.1f}",
                                  mc=f"{e['expected_unc_mc']:.1f}", cf=f"{e['expected_unc_closed_form']:.1f}",
                                  z=f"{z:+.2f}")))
        _row(res, T("row.campaign", name=name), unc, "words", {**model, "visits": visits},
             T("det.campaign_short", ex=f"{e['expected_unc_exact']:.1f}", mc=f"{e['expected_unc_mc']:.1f}",
               cf=f"{e['expected_unc_closed_form']:.1f}"))
    else:
        raise CaseError(T("err.model_kind", name=name))


# ------------------------------------------------------------------ seu
SEU_KEYS = {"config_bits", "essential_fraction", "essential_fraction_range", "upset_rates", "central",
            "orbit_period", "life", "scrub_periods", "partitions", "targets", "port", "blind_scrub",
            "monte_carlo", "checks"}


def _per_bit_rate(spec, key: str) -> float:
    if isinstance(spec, dict):
        _keys(spec, {"cross_section", "flux"}, key)
        try:
            sigma = parse_q(spec["cross_section"], "area", f"{key}.cross_section")
            return seu.upset_rate_per_bit(sigma, parse_flux(spec["flux"], f"{key}.flux"))
        except QuantityError as exc:
            raise CaseError(str(exc)) from exc
    return _rate(spec, key)


def _orbit_period(case, raw, key="orbit_period") -> float | None:
    v = raw.get(key)
    if v is None:
        return None
    if v == "eosat1":
        return DAY / case["_cfg"].orbit.mean_motion_rev_day
    return _q(case[key], v, "time", key)


def run_seu(path, eosat1_root=None, lang=None) -> CaseResult:
    T = _tr(lang)
    est = T("label.estimate")
    case, base = _load(path, "c2o.fpga_flow.seu/1", SEU_KEYS, eosat1_root)
    raw = case["_raw"]
    nc = float(case["config_bits"])
    fe = float(case["essential_fraction"])
    rates = {k: _per_bit_rate(v, f"upset_rates.{k}") for k, v in raw["upset_rates"].items()}
    central = case.get("central", next(iter(rates)))
    t_orb = _orbit_period(case, raw)
    life = _q(case["life"], raw["life"], "time", "life")
    res = CaseResult("seu", case.get("title", T("title.seu")), {})
    res.labels.append(est)
    d = res.data
    d["inputs"] = {"config_bits": nc, "essential_fraction": fe, "orbit_period_s": t_orb,
                   "life_days": life / DAY, "central": central}
    rt = []
    d["rates"] = {}
    for k, lam in rates.items():
        le = seu.essential_upset_rate(nc, fe, lam)
        r = {"lambda_bit_per_day": lam * DAY, "config_upsets_per_day": nc * lam * DAY,
             "config_upsets_life": nc * lam * life,
             "le_per_day": le * DAY, "mean_days_between": 1 / (le * DAY),
             "interrupts_life": le * life, "p_no_interrupt_life": math.exp(-le * life)}
        if t_orb:
            r["p_interrupt_per_orbit"] = seu.p_at_least_one(le, t_orb)
        d["rates"][k] = r
        rt.append([k, f"{lam*DAY:.4g}", f"{r['le_per_day']:.4g}", f"{r['mean_days_between']:.4g}",
                   f"{r.get('p_interrupt_per_orbit', float('nan')):.3g}", f"{r['interrupts_life']:.3g}",
                   f"{r['p_no_interrupt_life']:.3g}"])
        _row(res, T("row.le", case=k), r["le_per_day"], "1/day", {"nc": nc, "fe": fe, "lam": lam},
             "N_c f_e lambda", kind="estimated", basis=est)
        _row(res, T("row.cfg_upsets", case=k), r["config_upsets_per_day"], "1/day", {"nc": nc, "lam": lam},
             "N_c lambda", kind="estimated", basis=est)
    res.tables.append(("rates", [T("col.case"), "λ /bit/day", "L_e /day", T("col.days_between"),
                                 T("col.p_orbit"), T("col.interrupts_life"), T("col.p_none_life")], rt))
    lc = seu.essential_upset_rate(nc, fe, rates[central])
    lo_hi = case.get("essential_fraction_range")
    if lo_hi:
        d["le_per_day_fe_range"] = {str(f): seu.essential_upset_rate(nc, float(f), rates[central]) * DAY
                                    for f in lo_hi}
    periods = [(_q(p, rp, "time", "scrub_periods"), rp) for p, rp in
               zip(case.get("scrub_periods", []), raw.get("scrub_periods", []))]
    parts = [int(g) for g in case.get("partitions", [1])]
    st = []
    d["scrub"] = {}
    for Tp, label in periods:
        e = {"period_s": Tp, "U_simplex": seu.simplex_unavailability(lc, Tp),
             "outage_s_per_year": seu.simplex_unavailability(lc, Tp) * YEAR}
        for g in parts:
            e[f"tmr_rate_G{g}"] = seu.tmr_failure_rate(lc, Tp, g)
            e[f"P_tmr_life_G{g}"] = seu.p_tmr_defeat(lc, Tp, g, life)
            if t_orb:
                e[f"P_tmr_orbit_G{g}"] = seu.p_tmr_defeat(lc, Tp, g, t_orb)
        d["scrub"][str(label)] = e
        st.append([str(label), f"{e['U_simplex']:.3g}", f"{e['outage_s_per_year']:.4g}",
                   *[f"{e[f'P_tmr_life_G{g}']:.3g}" for g in parts]])
        _row(res, T("row.u_simplex", T=label), e["U_simplex"], "-", {"le": lc, "T": Tp}, "L_e T / 2",
             kind="estimated", basis=est)
        for g in parts:
            _row(res, T("row.p_tmr_life", T=label, G=g), e[f"P_tmr_life_G{g}"], "-",
                 {"le": lc, "T": Tp, "G": g, "life": life}, "1 - exp(-L_e² T t / 3G)",
                 kind="estimated", basis=est)
    res.tables.append(("scrub", [T("col.scrub_period"), "U simplex", T("col.outage"),
                                 *[T("col.p_tmr_life", G=g) for g in parts]], st))
    tg = case.get("targets") or {}
    _keys(tg, {"unavailability", "tmr_life_probability"}, "targets")
    d["targets"] = {}
    for u in tg.get("unavailability", []):
        d["targets"][f"T_for_U_{u:g}_s"] = seu.period_for_unavailability(lc, float(u))
    for p in tg.get("tmr_life_probability", []):
        for g in parts:
            d["targets"][f"T_for_Ptmr_{p:g}_G{g}_s"] = seu.period_for_tmr(lc, float(p), life, g)
    for k, v in d["targets"].items():
        _row(res, T("row.period_target", k=k), v, "s", {"le": lc, "target": k}, T("chk.inversion"),
             kind="estimated", basis=est)
    for key in ("port", "blind_scrub"):
        if case.get(key):
            pc, rp = case[key], raw[key]
            _keys(pc, {"width_bits", "clock"}, key)
            clk = _q(pc["clock"], rp["clock"], "frequency", f"{key}.clock")
            t = seu.readback_time(nc, int(pc["width_bits"]), clk)
            d[key] = {"bytes_per_s": int(pc["width_bits"]) * clk / 8, "config_bytes": nc / 8,
                      "t_pass_s": t, "duty_pct": {str(lb): 100 * t / Tp for Tp, lb in periods}}
            _row(res, T(f"row.pass_{key}"), t, "s", {"nc": nc, **pc},
                 f"{nc/8/1e6:g} MB / {int(pc['width_bits'])*clk/8/1e6:g} MB/s")
    mc = case.get("monte_carlo")
    if mc:
        rm = raw["monte_carlo"]
        _keys(mc, {"rate", "scrub_period", "partitions", "horizon", "runs", "seed"}, "monte_carlo")
        L = _rate(rm["rate"], "monte_carlo.rate")
        Tp = _q(mc["scrub_period"], rm["scrub_period"], "time", "monte_carlo.scrub_period")
        H = _q(mc["horizon"], rm["horizon"], "time", "monte_carlo.horizon")
        G = int(mc["partitions"])
        p_mc = seu.mc_tmr(L, Tp, G, H, int(mc["runs"]), int(mc["seed"]))
        p_an = seu.p_tmr_defeat(L, Tp, G, H)
        se = math.sqrt(p_mc * (1 - p_mc) / int(mc["runs"]))
        d["monte_carlo"] = {"p_mc": p_mc, "p_analytic": p_an, "ratio": p_mc / p_an, "std_err": se,
                            "LT_over_3G": L * Tp / (3 * G), "seed": int(mc["seed"]), "runs": int(mc["runs"])}
        _row(res, T("row.mc_tmr"), p_mc / p_an, "-", {**rm},
             T("det.mc_tmr", mc=f"{p_mc:.4f}", an=f"{p_an:.4f}", se=f"{se:.4f}"))
    chk = case.get("checks") or {}
    _keys(chk, {"scrub_period", "max_unavailability", "max_tmr_life_probability", "partitions"}, "checks")
    if chk:
        rc = raw["checks"]
        Tp = _q(chk["scrub_period"], rc["scrub_period"], "time", "checks.scrub_period")
        if "max_unavailability" in chk:
            u = seu.simplex_unavailability(lc, Tp)
            res.checks.append(Check(T("check.u_limit"), u <= float(chk["max_unavailability"]),
                                    f"{u:.3g} / {chk['max_unavailability']}"))
        if "max_tmr_life_probability" in chk:
            g = int(chk.get("partitions", 1))
            p = seu.p_tmr_defeat(lc, Tp, g, life)
            res.checks.append(Check(T("check.p_tmr_limit", G=g), p <= float(chk["max_tmr_life_probability"]),
                                    f"{p:.3g} / {chk['max_tmr_life_probability']}"))
    return res


# ------------------------------------------------------------------ edac
EDAC_KEYS = {"memory", "rates", "scrub_periods", "durations", "target", "events", "symbol_code",
             "scrub_engine", "monte_carlo", "mbe", "checks"}


def run_edac(path, eosat1_root=None, lang=None) -> CaseResult:
    T = _tr(lang)
    case, base = _load(path, "c2o.fpga_flow.edac/1", EDAC_KEYS, eosat1_root)
    raw = case["_raw"]
    mem = case["memory"]
    _keys(mem, {"words", "word_bits", "data_bits"}, "memory")
    W = float(mem["words"])
    wb = int(mem.get("word_bits", 39))
    rates = {k: _rate(v, f"rates.{k}") for k, v in raw["rates"].items()}
    periods = [(_q(p, rp, "time", "scrub_periods"), str(rp)) for p, rp in
               zip(case.get("scrub_periods", []), raw.get("scrub_periods", []))]
    res = CaseResult("edac", case.get("title", T("title.edac")), {"rates": {}})
    d = res.data
    tab = []
    for name, lam in rates.items():
        e = {"upsets_per_day": lam * DAY, "scrub": {}, "no_scrub": {}}
        for Tp, lb in periods:
            u = edac.ue_rate(lam, W, Tp)
            e["scrub"][lb] = {"ue_per_year": u * YEAR, "approx_ue_per_year": edac.ue_rate_approx(lam, W, Tp) * YEAR,
                              "mtbue_years": 1 / (u * YEAR), "x": lam / W * Tp}
            tab.append([name, lb, f"{lam*DAY:.4g}", f"{u*YEAR:.4g}", f"{1/(u*YEAR):.4g}"])
            _row(res, T("row.ue_year", case=name, T=lb), u * YEAR, "1/yr", {"lam": lam, "W": W, "T": Tp},
                 f"λ² T / 2W = {edac.ue_rate_approx(lam, W, Tp)*YEAR:.4g}")
            _row(res, T("row.mtbue", case=name, T=lb), 1 / (u * YEAR), "yr", {"lam": lam, "W": W, "T": Tp},
                 "1 / UE rate")
        for dur_raw in raw.get("durations", []):
            dur = _q(dur_raw, dur_raw, "time", "durations")
            e["no_scrub"][str(dur_raw)] = edac.expected_ue(lam, W, dur, dur)
            _row(res, T("row.no_scrub", case=name, d=dur_raw), e["no_scrub"][str(dur_raw)], "words",
                 {"lam": lam, "W": W, "d": dur}, T("chk.t2_law"))
        d["rates"][name] = e
    res.tables.append(("edac", [T("col.case"), T("col.scrub"), T("col.upsets_day"), T("col.ue_year"),
                                T("col.mtbue")], tab))
    tg = case.get("target")
    if tg:
        _keys(tg, {"ue_rate", "rate"}, "target")
        tr = _rate(raw["target"]["ue_rate"], "target.ue_rate")
        lam = rates[tg["rate"]]
        d["max_scrub_period_h"] = {"exact": edac.max_scrub_period(lam, W, tr) / 3600,
                                   "approx": edac.max_scrub_period_approx(lam, W, tr) / 3600,
                                   "rate": tg["rate"]}
        _row(res, T("row.max_period", target=raw["target"]["ue_rate"], case=tg["rate"]),
             d["max_scrub_period_h"]["exact"], "h", {"lam": lam, "target": tr},
             f"2 W target / λ² = {d['max_scrub_period_h']['approx']:.4g} h")
    evs = case.get("events") or {}
    d["events"] = {}
    for en, ev in evs.items():
        _keys(ev, {"rate", "duration"}, f"events.{en}")
        dur = _q(ev["duration"], raw["events"][en]["duration"], "time", f"events.{en}.duration")
        lam = rates[ev["rate"]]
        d["events"][en] = {lb: edac.ue_rate(lam, W, Tp) * dur for Tp, lb in periods}
        for Tp, lb in periods:
            _row(res, T("row.event", ev=en, T=lb), d["events"][en][lb], "words",
                 {"lam": lam, "T": Tp, "dur": dur}, T("chk.rate_x_duration"))
    sc = case.get("symbol_code")
    if sc:
        _keys(sc, {"symbols", "symbol_bits", "correctable", "rate_word_bits", "name"}, "symbol_code")
        n, b, t = int(sc["symbols"]), int(sc["symbol_bits"]), int(sc["correctable"])
        rwb = int(sc.get("rate_word_bits", wb))
        out = {"name": sc.get("name", f"({n},{n-2*t}) / {b} bit"), "rates": {}, "events": {}}
        for name, lam in rates.items():
            lb_bit = lam / (W * rwb)
            out["rates"][name] = {lb: edac.symbol_code_ue_rate(lb_bit, W, n, b, t, Tp) * YEAR
                                  for Tp, lb in periods}
        for en, ev in evs.items():
            dur = _q(ev["duration"], raw["events"][en]["duration"], "time", "duration")
            lb_bit = rates[ev["rate"]] / (W * rwb)
            out["events"][en] = {lb: edac.symbol_code_ue_rate(lb_bit, W, n, b, t, Tp) * dur for Tp, lb in periods}
        d["symbol_code"] = out
        est = T("label.estimate")
        for name, v in out["rates"].items():
            for lb, x in v.items():
                _row(res, T("row.symbol_year", code=out["name"], case=name, T=lb), x, "1/yr", sc,
                     T("chk.binomial"), kind="estimated", basis=est)
        for en, v in out["events"].items():
            for lb, x in v.items():
                _row(res, T("row.symbol_event", code=out["name"], ev=en, T=lb), x, "words", sc,
                     T("chk.binomial"), kind="estimated", basis=est)
    se = case.get("scrub_engine")
    if se:
        rse = raw["scrub_engine"]
        _keys(se, {"words", "cycles_per_visit", "clock", "period", "data_bytes", "bus_peak_rate"},
              "scrub_engine")
        clk = _q(se["clock"], rse["clock"], "frequency", "scrub_engine.clock")
        Tp = _q(se["period"], rse["period"], "time", "scrub_engine.period")
        words = float(se.get("words", W))
        r = edac.scrub_engine(words, int(se["cycles_per_visit"]), clk, Tp)
        if "data_bytes" in se:
            nb = _q(se["data_bytes"], rse["data_bytes"], "data", "scrub_engine.data_bytes") / 8
            r["bandwidth_kB_s"] = edac.scrub_bandwidth(nb, Tp) / 1e3
            if "bus_peak_rate" in se:
                peak = _q(se["bus_peak_rate"], rse["bus_peak_rate"], "data_rate", "scrub_engine.bus_peak_rate") / 8
                r["share_of_bus_peak_pct"] = 100 * edac.scrub_bandwidth(nb, Tp) / peak
        d["scrub_engine"] = r
        _row(res, T("row.engine_pass"), r["min_full_pass_s"], "s", se, "W × cycles / f")
        _row(res, T("row.engine_gap"), r["gap_cycles"], "cycles", se, "T f / W − cycles")
        _row(res, T("row.engine_duty"), 100 * r["duty"], "%", se, "pass / T")
        if "bandwidth_kB_s" in r:
            _row(res, T("row.engine_bw"), r["bandwidth_kB_s"], "kB/s", se, "bytes / T")
    mbe = case.get("mbe")
    if mbe:
        rm = raw["mbe"]
        _keys(mbe, {"seu_rate", "words", "t_access"}, "mbe")
        sr = _rate(rm["seu_rate"], "mbe.seu_rate")
        ta = _q(mbe["t_access"], rm["t_access"], "time", "mbe.t_access")
        d["mbe_per_day"] = {c: edac.mbe_rate(sr, float(mbe["words"]), ta, c) * DAY
                            for c in ("poisson", "pair_bound")}
        _row(res, T("row.mbe"), d["mbe_per_day"]["poisson"], "1/day", mbe,
             f"SEU² t / N = {d['mbe_per_day']['pair_bound']:.3g} /day")
    mc = case.get("monte_carlo")
    if mc:
        _keys(mc, {"x", "words", "trials", "seed"}, "monte_carlo")
        import numpy as np
        rng = np.random.default_rng(int(mc["seed"]))
        n2 = sum(int(np.count_nonzero(rng.poisson(float(mc["x"]), size=int(mc["words"])) >= 2))
                 for _ in range(int(mc["trials"])))          # one trial at a time: small memory
        p = n2 / (int(mc["trials"]) * int(mc["words"]))
        d["monte_carlo"] = {"p_mc": p, "p_analytic": edac.p_ge2(float(mc["x"])), **mc}
        _row(res, T("row.mc_p2", x=mc["x"]), p, "-", mc, f"1 − e^−x (1 + x) = {edac.p_ge2(float(mc['x'])):.4e}")
    chk = case.get("checks") or {}
    if chk:
        _keys(chk, {"rate", "scrub_period", "max_ue_per_year"}, "checks")
        Tp = _q(chk["scrub_period"], raw["checks"]["scrub_period"], "time", "checks.scrub_period")
        u = edac.ue_rate(rates[chk["rate"]], W, Tp) * YEAR
        lim = _rate(raw["checks"]["max_ue_per_year"], "checks.max_ue_per_year") * YEAR
        res.checks.append(Check(T("check.ue_limit", case=chk["rate"]), u <= lim, f"{u:.3g} / {lim:.3g} /yr"))
    return res


# ------------------------------------------------------------------ tmr
TMR_KEYS = {"module_rate", "voter_rate", "mission", "betas", "register", "partitioned", "monte_carlo",
            "checks"}


def run_tmr(path, eosat1_root=None, lang=None) -> CaseResult:
    T = _tr(lang)
    case, base = _load(path, "c2o.fpga_flow.tmr/1", TMR_KEYS, eosat1_root)
    raw = case["_raw"]
    lam = _rate(raw["module_rate"], "module_rate")
    lv = _rate(raw["voter_rate"], "voter_rate") if "voter_rate" in raw else 0.0
    t = _q(case["mission"], raw["mission"], "time", "mission")
    res = CaseResult("tmr", case.get("title", T("title.tmr")), {})
    R = tmr.r_simplex(lam, t)
    Rt = tmr.r_tmr(R)
    d = res.data
    d.update({"R_simplex": R, "R_tmr": Rt, "R_tmr_voter": tmr.r_tmr_time(lam, t, lv),
              "crossover_years": tmr.crossover_time(lam) / YEAR,
              "voter_break_even_fit": tmr.voter_break_even_rate(lam, t) / 1e-9 * 3600,
              "unreliability_ratio": (1 - R) / (1 - Rt), "mttf_ratio": tmr.mttf_tmr(lam) / tmr.mttf_simplex(lam)})
    d["beta"] = {str(b): tmr.r_tmr_time(lam, t, 0.0, float(b)) for b in case.get("betas", [])}
    for k in ("R_simplex", "R_tmr", "R_tmr_voter"):
        _row(res, T(f"row.{k}"), d[k], "-", {"lam": lam, "lv": lv, "t": t}, "3R² − 2R³; Monte Carlo (tests)")
    _row(res, T("row.crossover"), d["crossover_years"], "yr", {"lam": lam}, "ln 2 / λ")
    _row(res, T("row.voter_even"), d["voter_break_even_fit"], "FIT", {"lam": lam, "t": t}, "ln(R_TMR / R) / t")
    _row(res, T("row.unrel_ratio"), d["unreliability_ratio"], "-", {"lam": lam, "t": t}, "(1 − R) / (1 − R_TMR)")
    for b, v in d["beta"].items():
        _row(res, T("row.beta", b=b), v, "-", {"lam": lam, "t": t, "beta": b}, T("chk.beta"))
    reg = case.get("register")
    if reg:
        rr = raw["register"]
        _keys(reg, {"upset_rate_per_bit", "clock"}, "register")
        lb = _rate(rr["upset_rate_per_bit"], "register.upset_rate_per_bit")
        clk = _q(reg["clock"], rr["clock"], "frequency", "register.clock")
        p = tmr.p_upset(lb, t)
        d["register"] = {"fail_rate_per_bit_year": tmr.register_fail_rate(lb, clk) * YEAR,
                         "p_simplex_unrefreshed": p, "p_tmr_unrefreshed": 3 * p * p - 2 * p ** 3}
        _row(res, T("row.register"), d["register"]["fail_rate_per_bit_year"], "1/bit/yr", rr, "3 λ² / f_clk")
    pt = case.get("partitioned")
    if pt:
        _keys(pt, {"r0", "modules", "voter_reliability", "target"}, "partitioned")
        r0, rv = float(pt["r0"]), float(pt.get("voter_reliability", 1.0))
        d["partitioned"] = {str(m): tmr.r_tmr_partitioned(r0, int(m), rv) for m in pt.get("modules", [])}
        d["partitioned_optimum"] = dict(zip(("modules", "reliability"), tmr.optimum_partitions(r0, rv)))
        if "target" in pt:
            d["partitioned_min_modules"] = tmr.partitions_for(r0, float(pt["target"]), rv)
    mc = case.get("monte_carlo")
    if mc:
        _keys(mc, {"runs", "seed"}, "monte_carlo")
        p = tmr.mc_tmr_reliability(lam, t, int(mc["runs"]), int(mc["seed"]), lv)
        d["monte_carlo"] = {"R_tmr_voter_mc": p, "runs": int(mc["runs"]), "seed": int(mc["seed"]),
                            "std_err": math.sqrt(p * (1 - p) / int(mc["runs"]))}
    chk = case.get("checks") or {}
    _keys(chk, {"min_reliability"}, "checks")
    if "min_reliability" in chk:
        res.checks.append(Check(T("check.r_min"), d["R_tmr_voter"] >= float(chk["min_reliability"]),
                                f"{d['R_tmr_voter']:.6f} / {chk['min_reliability']}"))
    return res


# ------------------------------------------------------------------ campaign
CAMPAIGN_KEYS = {"zero_failure", "proportion", "poisson_upper", "beam", "exhaustive"}


def run_campaign(path, eosat1_root=None, lang=None) -> CaseResult:
    T = _tr(lang)
    case, base = _load(path, "c2o.fpga_flow.campaign/1", CAMPAIGN_KEYS, eosat1_root)
    raw = case["_raw"]
    res = CaseResult("campaign", case.get("title", T("title.campaign")), {})
    d = res.data
    zf = case.get("zero_failure")
    if zf:
        _keys(zf, {"p", "conf"}, "zero_failure")
        c = float(zf.get("conf", 0.95))
        d["zero_failure"] = {str(p): stats.zero_failure_trials(float(p), c) for p in zf["p"]}
        for p, n in d["zero_failure"].items():
            _row(res, T("row.zero_fail", p=p, c=f"{c:.0%}"), n, "injections", zf, f"≈ 3/p = {3/float(p):.0f}")
    pr = case.get("proportion")
    if pr:
        _keys(pr, {"halfwidth", "conf", "p", "n"}, "proportion")
        c = float(pr.get("conf", 0.95))
        d["proportion"] = {}
        if "halfwidth" in pr:
            d["proportion"]["n"] = stats.proportion_sample_size(float(pr["halfwidth"]), c, float(pr.get("p", 0.5)))
            _row(res, T("row.prop_n", h=pr["halfwidth"], c=f"{c:.0%}"), d["proportion"]["n"], "injections", pr,
                 "z² p (1 − p) / h²")
        if "n" in pr:
            d["proportion"]["halfwidth"] = stats.proportion_halfwidth(int(pr["n"]), c, float(pr.get("p", 0.5)))
            _row(res, T("row.prop_h", n=pr["n"], c=f"{c:.0%}"), d["proportion"]["halfwidth"], "-", pr,
                 "z √(p (1 − p) / n)")
    pu = case.get("poisson_upper")
    if pu:
        _keys(pu, {"k", "conf"}, "poisson_upper")
        c = float(pu.get("conf", 0.95))
        d["poisson_upper"] = {str(k): stats.poisson_upper(int(k), c) for k in pu["k"]}
        for k, v in d["poisson_upper"].items():
            _row(res, T("row.poisson_upper", k=k, c=f"{c:.0%}"), v, "events", pu, "Gehrels (1986) Table 1")
    bm = case.get("beam")
    if bm:
        rb = raw["beam"]
        _keys(bm, {"n_events", "sigma_bit", "bits", "readback_time", "max_upsets_per_readback",
                   "sigma_design"}, "beam")
        sig = _q(bm["sigma_bit"], rb["sigma_bit"], "area", "beam.sigma_bit") * 1e4      # cm2 in the report
        bits = float(bm["bits"])
        tr = _q(bm["readback_time"], rb["readback_time"], "time", "beam.readback_time")
        n = float(bm.get("n_events", 100))
        flux = stats.flux_limit(float(bm.get("max_upsets_per_readback", 0.1)), sig * bits, tr)
        b = {"relative_error": stats.relative_error(n), "fluence_bit_cm2": stats.fluence_for_events(n, sig * bits),
             "upsets_per_unit_fluence": sig * bits, "flux_max_cm2_s": flux}
        b["time_bit_s"] = b["fluence_bit_cm2"] / flux
        if "sigma_design" in bm:
            sd = _q(bm["sigma_design"], rb["sigma_design"], "area", "beam.sigma_design") * 1e4
            b["fluence_design_cm2"] = stats.fluence_for_events(n, sd)
            b["time_design_days"] = b["fluence_design_cm2"] / flux / DAY
        d["beam"] = b
        _row(res, T("row.beam_fluence"), b["fluence_bit_cm2"], "ions/cm2", rb, "N / (σ N_bits)")
        _row(res, T("row.beam_flux"), flux, "ions/(cm2 s)", rb, T("chk.flux"))
        if "time_design_days" in b:
            _row(res, T("row.beam_design_days"), b["time_design_days"], "day", rb, "fluence / flux")
    ex = case.get("exhaustive")
    if ex:
        rx = raw["exhaustive"]
        _keys(ex, {"targets", "rate"}, "exhaustive")
        r = _rate(rx["rate"], "exhaustive.rate")
        d["exhaustive_h"] = float(ex["targets"]) / r / 3600
        _row(res, T("row.exhaustive"), d["exhaustive_h"], "h", rx, "targets / rate")
    return res


RUNNERS = {"flow": run_flow, "seu": run_seu, "edac": run_edac, "tmr": run_tmr, "campaign": run_campaign}


def run_case(path, eosat1_root=None, workdir=None, lang=None) -> CaseResult:
    """Dispatch on the schema line."""
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"{SCHEMA_PREFIX}{kind}/"):
            if kind == "flow":
                return fn(path, eosat1_root, workdir, lang)
            return fn(path, eosat1_root, lang=lang)
    raise CaseError(_tr(None)("err.schema", path=path, schema=schema))

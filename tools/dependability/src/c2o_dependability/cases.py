"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.dependability.rbd/1``         block diagram, R(t), MTTF, importance, Monte Carlo,
                                       variants (sensitivities), the equivalent fault tree
* ``c2o.dependability.fta/1``         fault tree: cut sets, exact / rare-event / MCUB, importance
* ``c2o.dependability.fmeca/1``       ECSS FMECA worksheet, critical items, SPF list,
                                       EOSAT-1 detection traceability, RPN, process FMECA
* ``c2o.dependability.partscount/1``  parts-count prediction with a source per row
* ``c2o.dependability.derate/1``      stress ratios, junction temperatures, minimum ratings

Quantities are strings with units (``"3 yr"``, ``"34 V"``, ``"60 degC"``) or
``{eosat1: <file.yaml:key>}`` references; a bare number for a time, voltage or temperature is
refused. Every case may carry ``expect: [{key, value, abs | rel, source}]``: the run checks
that the named result reproduces a published or book value, and exits 1 if it does not.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from . import derate as D
from . import fmeca as F
from . import fta as FT
from . import life as L
from . import partscount as PC
from . import rbd as RB
from ._core import casefile, i18n, numbers, units
from .methods import status_text
from .rates import RateTable

COMMON = {"title", "note", "expect"}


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
    notes: list[str] = field(default_factory=list)
    methods: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "methods": {m: status_text(m) for m in self.methods},
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "notes": self.notes, "result": self.data}


# ------------------------------------------------------------------ loading helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _load(path: str | Path, schema: str, allowed: set[str], eosat1_root=None, need_cfg=False):
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw) or need_cfg:
        from c2o_core import eosat1
        cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
    try:
        doc = casefile.load_case(path, schema, allowed | COMMON, eosat1=cfg)
    except casefile.CaseError as e:
        raise CaseError(str(e)) from None
    doc["_raw"] = raw
    return doc, path.parent, cfg


def _q(value, raw, dim: str, key: str) -> float:
    """A quantity: a resolved EOSAT-1 reference (already SI) or a string with units."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        if dim == "dimensionless":
            return float(raw)
        raise CaseError(f"{key}: give a unit (for example \"{raw} {_example_unit(dim)}\")")
    try:
        return units.parse(raw, dim)
    except units.UnitError as e:
        raise CaseError(f"{key}: {e}") from None


def _example_unit(dim: str) -> str:
    return {"time": "yr", "temperature": "degC", "voltage": "V", "current": "A", "power": "W"}.get(dim, "")


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


def _rates(case: dict, base: Path) -> RateTable | None:
    if "rates" not in case:
        return None
    p = (base / case["rates"]).resolve()
    if not p.is_file():
        raise CaseError(f"rates table not found: {p}")
    return RateTable.load(p)


def _expect(res: CaseResult, case: dict, lang) -> None:
    flat = res.data.get("numbers", {})
    for e in case.get("expect", []) or []:
        unknown = set(e) - {"key", "value", "abs", "rel", "source"}
        if unknown:
            raise CaseError(f"expect: unknown keys {sorted(unknown)}")
        k = e["key"]
        if k not in flat:
            raise CaseError(f"expect: no result named {k!r} (have {sorted(flat)})")
        got, want = flat[k], e["value"]
        if isinstance(want, (list, str, bool)) or isinstance(got, (list, str, bool)):
            ok = got == want
            det = f"{got} vs {want}"
        else:
            tol = float(e.get("abs", 0.0)) + float(e.get("rel", 0.0)) * abs(float(want))
            ok = abs(float(got) - float(want)) <= tol
            det = f"{float(got):.6g} vs {float(want):.6g} (tolerance {tol:.2g})"
        res.checks.append(Check(i18n.t("dep.check.reproduces", lang, key=k, source=e.get("source", "")),
                                ok, det))


def _h(t: float) -> float:
    return t / L.HOUR


def _tlabel(t: float) -> str:
    y = t / L.YEAR
    return f"{y:g} yr" if abs(y * 4 - round(y * 4)) < 1e-9 else f"{_h(t):.6g} h"


def _hdr(lang, *keys) -> list[str]:
    return [i18n.t(f"dep.col.{k}", lang) for k in keys]


# ------------------------------------------------------------------ RBD
RBD_KEYS = {"mission_time", "times", "rates", "dormant_ratio", "root", "single_string", "requirement",
            "importance", "monte_carlo", "uncertainty", "variants", "fault_tree", "curve"}


def run_rbd(path: str | Path, eosat1_root=None, lang=None, seed: int | None = None) -> CaseResult:
    """``seed`` overrides the seeds of the case (CLI ``--seed``); the seed used is recorded."""
    case, base, _ = _load(path, "c2o.dependability.rbd/1", RBD_KEYS, eosat1_root)
    raw = case["_raw"]
    if "mission_time" not in case or "root" not in case:
        raise CaseError("an rbd case needs mission_time and root")
    T = _q(case["mission_time"], raw["mission_time"], "time", "mission_time")
    times = [T] + [_q(v, r, "time", "times") for v, r in zip(case.get("times", []), raw.get("times", []))]
    rates = _rates(case, base)
    dr = case.get("dormant_ratio")
    try:
        root = RB.build(case["root"], rates, dr)
    except RB.RBDError as e:
        raise CaseError(str(e)) from None
    res = CaseResult("rbd", case.get("title", i18n.t("dep.title.rbd", lang)), {"numbers": {}})
    res.methods.append("rbd")
    if any(b.kind == "standby" for b in root.walk()):
        res.methods.append("standby")
    if any(b.beta for b in root.walk()):
        res.methods.append("ccf_beta")
    if any(b.life is not None and b.life.law == "weibull" for b in root.walk()):
        res.methods.append("life_weibull")
    nums = res.data["numbers"]
    ss = bool(case.get("single_string", False))
    res.data["mission_time_h"] = _h(T)
    if rates is not None:
        res.data["rates"] = {"file": rates.path, "verified": rates.verified, "title": rates.title}
        if rates.verified is False:
            res.notes.append(i18n.t("dep.note.rates_unverified", lang, file=Path(rates.path).name))
    # block table
    tbl = []
    vals = {t: RB.block_values(root, t) for t in times}
    for i, (nm, rv) in enumerate(vals[T]):
        b = root.children[i] if root.children else root
        cells = [nm, RB.describe(b), b.source or "-"] + [f"{vals[t][i][1]:.6f}" for t in times] + \
                [f"{1 - rv:.6f}"]
        tbl.append(cells)
        nums[f"block:{nm}@{_tlabel(T)}"] = rv
    res.tables.append(("blocks", _hdr(lang, "block", "arrangement", "rate_source") +
                       [f"R({_tlabel(t)})" for t in times] + [f"1 - R({_tlabel(T)})"], tbl))
    summ = []
    for t in times:
        r = RB.R(root, t)
        nums[f"R@{_tlabel(t)}"] = r
        line = [_tlabel(t), f"{_h(t):.6g}", f"{r:.6f}"]
        _row(res.rows, f"R({_tlabel(t)}) {res.title}", r, "", {"root": case["root"], "t": t},
             "closed form over the block tree; Monte Carlo in the tests" if t == T else "closed form")
        if ss:
            rs = RB.R(root, t, single_string=True)
            nums[f"R_single_string@{_tlabel(t)}"] = rs
            line.append(f"{rs:.6f}")
            _row(res.rows, f"R({_tlabel(t)}) single string", rs, "", {"root": case["root"], "t": t},
                 "spares removed (k units of k-of-n, one unit of a standby group)")
        summ.append(line)
    res.tables.append(("summary", _hdr(lang, "time", "time_h", "R") +
                       (_hdr(lang, "R_single_string") if ss else []), summ))
    if root.children and root.kind == "series":
        rare = sum(1 - rv for _, rv in vals[T])
        nums["sum_block_unreliability"] = rare
        res.data["rare_event_sum"] = {"sum": rare, "one_minus_R": 1 - RB.R(root, T)}
    m = RB.mttf(root)
    nums["mttf_h"] = _h(m)
    res.data["mttf_h"] = _h(m)
    req = case.get("requirement")
    if req:
        rq = req.get("R_min")
        at = _q(req["at"], raw["requirement"]["at"], "time", "requirement.at") if "at" in req else T
        r_at = RB.R(root, at)
        res.checks.append(Check(i18n.t("dep.check.requirement", lang, R=rq, t=_tlabel(at)),
                                r_at >= float(rq), f"R = {r_at:.4f}"))
    if case.get("importance", False):
        imp = RB.importance(root, T)
        res.data["importance"] = imp
        res.tables.append(("importance", _hdr(lang, "block", "R", "birnbaum", "improvement", "criticality"),
                           [[d["block"], f"{d['R_block']:.5f}", f"{d['birnbaum']:.5f}",
                             f"{d['improvement_potential']:.5f}", f"{d['criticality']:.4f}"]
                            for d in sorted(imp, key=lambda d: -d["improvement_potential"])]))
        for d in imp:
            nums[f"improvement:{d['block']}"] = d["improvement_potential"]
        res.methods.append("importance")
    mc = case.get("monte_carlo")
    if mc:
        n, sd = int(mc.get("n", 200_000)), int(seed if seed is not None else mc.get("seed", 20261201))
        r_mc, se = RB.monte_carlo(root, T, n, sd)
        r = RB.R(root, T)
        sig = (r_mc - r) / se if se else 0.0
        res.data["monte_carlo"] = {"n": n, "seed": sd, "R": r_mc, "sigma": se, "deviation_sigma": sig}
        nums["R_mc"] = r_mc
        res.checks.append(Check(i18n.t("dep.check.mc", lang), abs(sig) <= float(mc.get("max_sigma", 4.0)),
                                f"{r_mc:.5f} +/- {se:.5f} vs {r:.5f} ({sig:+.1f} sigma, n {n}, seed {sd})"))
    un = case.get("uncertainty")
    if un:
        u = RB.uncertainty(root, T, int(un.get("n", 2000)),
                           int(seed if seed is not None else un.get("seed", 20261201)))
        res.data["uncertainty"] = u
        if u:
            nums["R_q05"], nums["R_q50"], nums["R_q95"] = (u["quantiles"]["0.05"], u["quantiles"]["0.5"],
                                                         u["quantiles"]["0.95"])
            res.methods.append("uncertainty_mc")
    # variants
    if case.get("variants"):
        vt = []
        for v in case["variants"]:
            try:
                spec = RB.apply_variant(case["root"], v)
                vr = RB.build(spec, rates, dr)
            except RB.RBDError as e:
                raise CaseError(str(e)) from None
            vtimes = [T] + [_q(x, x, "time", "variants.times") for x in v.get("times", [])]
            rv = [RB.R(vr, t) for t in vtimes]
            for t, r in zip(vtimes, rv):
                nums[f"variant:{v['name']}@{_tlabel(t)}"] = r
            vt.append([v["name"], "; ".join(f"R({_tlabel(t)}) {r:.6f}" for t, r in zip(vtimes, rv)),
                       f"{rv[0] - RB.R(root, T):+.6f}", v.get("note", "")])
            _row(res.rows, f"R({_tlabel(T)}) variant: {v['name']}", rv[0], "", {"variant": v}, "closed form")
        res.tables.append(("variants", _hdr(lang, "variant", "R", "delta_R", "note"), vt))
    if case.get("fault_tree", False):
        ft = FT.from_rbd(root, T)
        a = FT.analyse(ft)
        res.data["fault_tree"] = {k: a[k] for k in ("cut_sets", "order", "exact", "rare_event", "mcub",
                                                    "repeated_events")}
        nums["Q_static_exact"], nums["Q_static_rare"] = a["exact"], a["rare_event"]
        nums["Q_dynamic"] = 1 - RB.R(root, T)
        res.tables.append(("fault_tree", _hdr(lang, "quantity", "value"), [
            [i18n.t("dep.ft.cut_sets", lang), f"{len(a['cut_sets'])} ({a['order']})"],
            [i18n.t("dep.ft.exact", lang), f"{a['exact']:.6e}"],
            [i18n.t("dep.ft.rare", lang), f"{a['rare_event']:.6e}"],
            [i18n.t("dep.ft.mcub", lang), f"{a['mcub']:.6e}"],
            [i18n.t("dep.ft.dynamic", lang), f"{1 - RB.R(root, T):.6e}"]]))
        res.methods += ["fta_cut_sets", "fta_exact"]
    # for the web view (additive): R(t) of the system and of each top-level block, and the requirement
    import numpy as np
    t_end = 1.5 * max(times)
    ts_web = np.linspace(0.0, t_end, 41)
    blocks_t = [RB.block_values(root, float(x)) for x in ts_web]
    res.data["r_of_t"] = {"t_h": [_h(float(x)) for x in ts_web], "R": [float(v) for v in RB.r_curve(root, ts_web)],
                          "R_single_string": [float(v) for v in RB.r_curve(root, ts_web, True)] if ss else None,
                          "blocks": {nm: [float(bt[i][1]) for bt in blocks_t]
                                     for i, (nm, _) in enumerate(blocks_t[0][:24])}}
    if req and req.get("R_min") is not None:
        res.data["requirement"] = {"R_min": float(req["R_min"]),
                                   "at_h": _h(_q(req["at"], raw["requirement"]["at"], "time", "requirement.at")
                                              if "at" in req else T)}
    if case.get("curve"):
        cv = case["curve"]
        t_end = _q(cv["to"], raw["curve"]["to"], "time", "curve.to")
        import numpy as np
        ts = np.linspace(0, t_end, int(cv.get("points", 61)))
        res.data["curve"] = {"t_h": [_h(x) for x in ts], "R": list(RB.r_curve(root, ts)),
                             "R_single_string": list(RB.r_curve(root, ts, True)) if ss else None}
    _expect(res, case, lang)
    return res


# ------------------------------------------------------------------ FTA
FTA_KEYS = {"mission_time", "rates", "events", "gates", "top", "importance", "variants"}
EVENT_KEYS = {"q", "fit", "unit", "mtbf", "one_shot_failure", "scale", "source"}


def _event_q(name: str, spec: dict, raw: dict, T: float | None, rates: RateTable | None) -> tuple[float, str]:
    unknown = set(spec) - EVENT_KEYS
    if unknown:
        raise CaseError(f"event {name}: unknown keys {sorted(unknown)}")
    sc = float(spec.get("scale", 1.0))
    if "q" in spec:
        return float(spec["q"]), spec.get("source", "stated")
    if "one_shot_failure" in spec:
        return float(spec["one_shot_failure"]), spec.get("source", "one-shot")
    if T is None:
        raise CaseError(f"event {name}: a rate needs mission_time")
    if "fit" in spec:
        lam, src = L.fit_to_lambda(float(spec["fit"])), f"{float(spec['fit']):g} FIT"
    elif "mtbf" in spec:
        lam, src = 1.0 / _q(spec["mtbf"], raw.get("mtbf"), "time", f"{name}.mtbf"), f"MTBF {spec['mtbf']}"
    elif "unit" in spec:
        if rates is None:
            raise CaseError(f"event {name}: unit needs a rates table")
        lam, src = L.fit_to_lambda(rates.fit(spec["unit"])), rates.source(spec["unit"])
    else:
        raise CaseError(f"event {name}: give q, fit, mtbf, unit or one_shot_failure")
    if sc != 1.0:
        src += f" x {sc:g}"
    return 1.0 - math.exp(-lam * sc * T), spec.get("source", src)


def _tree(case, raw, T, rates, events_override=None) -> FT.FaultTree:
    evs = dict(case.get("events") or {})
    if events_override:
        for k, v in events_override.items():
            if k not in evs:
                raise CaseError(f"variant: no event {k!r}")
            evs[k] = v
    q, src = {}, {}
    for nm, spec in evs.items():
        q[nm], src[nm] = _event_q(nm, spec, (raw.get("events") or {}).get(nm, {}), T, rates)
    gates = {}
    for g, spec in (case.get("gates") or {}).items():
        unknown = set(spec) - {"type", "inputs", "k", "note"}
        if unknown:
            raise CaseError(f"gate {g}: unknown keys {sorted(unknown)}")
        gates[g] = FT.Gate(str(spec["type"]), [str(x) for x in spec["inputs"]], int(spec.get("k", 1)))
    tree = FT.FaultTree(gates, q, str(case.get("top", "TOP")), src)
    try:
        tree.check()
    except FT.FTAError as e:
        raise CaseError(str(e)) from None
    return tree


def run_fta(path: str | Path, eosat1_root=None, lang=None) -> CaseResult:
    case, base, _ = _load(path, "c2o.dependability.fta/1", FTA_KEYS, eosat1_root)
    raw = case["_raw"]
    T = _q(case["mission_time"], raw["mission_time"], "time", "mission_time") if "mission_time" in case else None
    rates = _rates(case, base)
    tree = _tree(case, raw, T, rates)
    a = FT.analyse(tree)
    res = CaseResult("fta", case.get("title", i18n.t("dep.title.fta", lang)), {"numbers": {}})
    res.methods += ["fta_cut_sets", "fta_exact"]
    nums = res.data["numbers"]
    # the tree itself, for the web view's fault-tree drawing (additive)
    res.data["tree"] = {"top": tree.top, "gates": {g: {"type": gt.type, "inputs": list(gt.inputs), "k": gt.k}
                                                   for g, gt in tree.gates.items()}}
    res.data.update({"mission_time_h": _h(T) if T else None, "q": tree.q,
                     **{k: a[k] for k in ("cut_sets", "order", "exact", "rare_event", "mcub", "repeated_events")}})
    nums.update({"Q_exact": a["exact"], "Q_rare": a["rare_event"], "Q_mcub": a["mcub"],
                 "n_cut_sets": len(a["cut_sets"])})
    for e, v in tree.q.items():
        nums[f"q:{e}"] = v
    res.tables.append(("cut_sets", _hdr(lang, "cut_set", "order", "probability"),
                       [[" . ".join(c), len(c), f"{math.prod(tree.q[x] for x in c):.6e}"]
                        for c in sorted(a["cut_sets"], key=lambda c: -math.prod(tree.q[x] for x in c))]))
    res.tables.append(("top", _hdr(lang, "quantity", "value"), [
        [i18n.t("dep.ft.exact", lang), f"{a['exact']:.6e}"], [i18n.t("dep.ft.rare", lang), f"{a['rare_event']:.6e}"],
        [i18n.t("dep.ft.mcub", lang), f"{a['mcub']:.6e}"]]))
    _row(res.rows, f"top event {res.title} (exact)", a["exact"], "", {"q": tree.q, "gates": case["gates"]},
         f"rare-event {a['rare_event']:.6e} >= MCUB {a['mcub']:.6e} >= exact")
    res.checks.append(Check(i18n.t("dep.check.bounds", lang),
                            a["rare_event"] >= a["mcub"] - 1e-15 and a["mcub"] >= a["exact"] - 1e-15,
                            f"{a['rare_event']:.6e} >= {a['mcub']:.6e} >= {a['exact']:.6e}"))
    if case.get("importance", False):
        res.tables.append(("importance", _hdr(lang, "event", "q", "birnbaum", "fv", "fv_rare", "raw"),
                           [[d["event"], f"{d['q']:.5g}", f"{d['birnbaum']:.5g}", f"{d['fv']:.4f}",
                             f"{d['fv_rare']:.4f}", f"{d['raw']:.3g}"]
                            for d in sorted(a["importance"], key=lambda d: -d["fv"])]))
        res.data["importance"] = a["importance"]
        res.methods.append("fta_importance")
        for d in a["importance"]:
            nums[f"fv:{d['event']}"], nums[f"fv_rare:{d['event']}"] = d["fv"], d["fv_rare"]
    if case.get("variants"):
        vt = []
        for v in case["variants"]:
            unknown = set(v) - {"name", "set", "note", "importance"}
            if unknown:
                raise CaseError(f"variant {v.get('name')}: unknown keys {sorted(unknown)}")
            tv = _tree(case, raw, T, rates, v.get("set"))
            av = FT.analyse(tv)
            nums[f"variant:{v['name']}:Q_exact"] = av["exact"]
            nums[f"variant:{v['name']}:Q_rare"] = av["rare_event"]
            if v.get("importance"):
                for d in av["importance"]:
                    nums[f"variant:{v['name']}:fv:{d['event']}"] = d["fv"]
                    nums[f"variant:{v['name']}:fv_rare:{d['event']}"] = d["fv_rare"]
            vt.append([v["name"], f"{av['exact']:.6e}", f"{av['rare_event']:.6e}", v.get("note", "")])
        res.tables.append(("variants", _hdr(lang, "variant", "Q_exact", "Q_rare", "note"), vt))
    _expect(res, case, lang)
    return res


# ------------------------------------------------------------------ FMECA
FMECA_KEYS = {"mission_time", "rates", "scheme", "pn_scale", "compare_scale", "rows", "process_rows",
              "rpn", "eosat1_checks", "checks"}


def run_fmeca(path: str | Path, eosat1_root=None, lang=None) -> CaseResult:
    raw0 = _read(Path(path))
    case, base, cfg = _load(path, "c2o.dependability.fmeca/1", FMECA_KEYS, eosat1_root,
                            need_cfg=bool(raw0.get("eosat1_checks", False)))
    raw = case["_raw"]
    T = _q(case["mission_time"], raw["mission_time"], "time", "mission_time")
    rates = _rates(case, base)
    sch = F.scheme(case.get("scheme", "ecss-q-st-30-02c"))
    levels = F.levels_from(case["pn_scale"]) if case.get("pn_scale") else None
    try:
        rows = F.score_rows(case.get("rows", []), T, rates, levels, sch)
    except F.FMECAError as e:
        raise CaseError(str(e)) from None
    res = CaseResult("fmeca", case.get("title", i18n.t("dep.title.fmeca", lang)), {"numbers": {}})
    res.methods.append("fmeca_scoring")
    nums = res.data["numbers"]
    sev_name = {k: v["name"] for k, v in sch["severity"]["categories"].items()}
    tbl = []
    for r in rows:
        tbl.append([r.id, r.item, r.mode, f"{r.severity} ({sev_name[r.severity]})",
                    f"{r.P:.3e}" if r.P is not None else "-", r.PN, r.SN, r.CN,
                    i18n.t("dep.yes" if r.critical else "dep.no", lang),
                    i18n.t("dep.yes" if r.spf else "dep.no", lang),
                    "; ".join(F.ref_text(k, v) for k, v in r.detection) or "-",
                    r.data.get("compensation", "")])
        nums[f"P:{r.id}"] = r.P
        nums[f"CN:{r.id}"] = r.CN
    res.tables.append(("worksheet", _hdr(lang, "id", "item", "failure_mode", "severity", "P", "PN", "SN", "CN",
                                         "critical", "spf", "detection", "compensation"), tbl))
    crit = [r for r in rows if r.critical]
    spf = [r for r in rows if r.spf]
    res.tables.append(("cil", _hdr(lang, "id", "item", "failure_mode", "severity", "CN", "spf"),
                       [[r.id, r.item, r.mode, r.severity, r.CN, i18n.t("dep.yes" if r.spf else "dep.no", lang)]
                        for r in crit]))
    nums.update({"n_rows": len(rows), "n_critical": len(crit), "critical": [r.id for r in crit],
                 "n_spf": len(spf), "spf": [r.id for r in spf],
                 "n_catastrophic": sum(1 for r in rows if r.severity == 1),
                 "pn_counts": {pn: sum(1 for r in rows if r.PN == pn) for pn in (1, 2, 3, 4)},
                 "sev12_without_onboard_detection": [r.id for r in rows if r.severity <= 2 and not r.onboard]})
    for pn in (1, 2, 3, 4):
        nums[f"n_PN{pn}"] = nums["pn_counts"][pn]
    _row(res.rows, f"{res.title}: critical items", len(crit), "", case.get("rows"),
         f"{sch['criticality']['clause']}: severity 1 or CN >= {sch['criticality']['cn_min']}")
    _row(res.rows, f"{res.title}: single-point failures", len(spf), "", case.get("rows"), "rows marked spf")
    for nm, sc in (case.get("compare_scale") or {}).items():
        lv = F.levels_from(sc)
        alt = []
        for r in rows:
            pn = F.pn_of(r.P, lv) if r.P is not None else r.PN
            alt.append((r.id, pn, r.SN * pn, F.is_critical(r.severity, r.SN * pn, sch)))
        nums[f"critical[{nm}]"] = [x[0] for x in alt if x[3]]
        nums[f"n_critical[{nm}]"] = len(nums[f"critical[{nm}]"])
    # RPN comparison
    if case.get("rpn"):
        sp = case["rpn"]
        rp = [F.rpn(r, sp) for r in rows]
        cn_key = [r.CN + (0.5 if (sp.get("catastrophic_tiebreak") and r.severity == 1) else 0) for r in rows]
        rho = F.spearman(cn_key, rp)
        thr = int(sp.get("threshold", 30))
        flagged = {r.id for r, x in zip(rows, rp) if x >= thr}
        nums.update({"spearman_CN_RPN": rho,
                     "rpn_top5": [r.id for r, _ in sorted(zip(rows, rp), key=lambda z: -z[1])[:5]],
                     "critical_not_rpn": sorted({r.id for r in crit} - flagged),
                     "rpn_not_critical": sorted(flagged - {r.id for r in crit})})
        for r, x in zip(rows, rp):
            nums[f"RPN:{r.id}"] = x
        res.notes.append(i18n.t("dep.note.rpn", lang, rho=f"{rho:.2f}"))
    # EOSAT-1 traceability
    chk = case.get("checks") or {}
    if case.get("eosat1_checks"):
        idx = F.ConfigIndex.from_eosat1(cfg)
        missing = [(r.id, F.ref_text(k, v)) for r in rows for k, v in r.detection if not idx.exists(k, v)]
        cited = {v for r in rows for k, v in r.detection if k == "fdir"}
        uncited = sorted({x for x in idx.fdir if x not in cited})
        nums.update({"missing_refs": [f"{a}: {b}" for a, b in missing], "n_fdir_rules": len(idx.fdir),
                     "fdir_rules_not_cited": [f"{p} {t:g}" for p, t in uncited],
                     "n_fdir_rules_not_cited": len(uncited)})
        res.data["config_sources"] = idx.sources
        res.checks.append(Check(i18n.t("dep.check.refs_exist", lang), not missing,
                                ", ".join(f"{a} -> {b}" for a, b in missing) or
                                i18n.t("dep.all_resolved", lang, n=sum(len(r.detection) for r in rows))))
        if chk.get("all_fdir_rules_cited", False):
            res.checks.append(Check(i18n.t("dep.check.fdir_cited", lang), not uncited,
                                    ", ".join(nums["fdir_rules_not_cited"]) or "-"))
        else:
            res.notes.append(i18n.t("dep.note.fdir_uncited", lang, n=len(uncited), total=len(idx.fdir)))
    sev = chk.get("onboard_detection_for_severity")
    if sev:
        bad = [r.id for r in rows if r.severity in sev and not r.onboard]
        res.checks.append(Check(i18n.t("dep.check.onboard", lang, sev=sev), not bad, ", ".join(bad) or "-"))
    elif nums["sev12_without_onboard_detection"]:
        res.notes.append(i18n.t("dep.note.sev12", lang, rows=", ".join(nums["sev12_without_onboard_detection"])))
    # process FMECA
    if case.get("process_rows"):
        pt = []
        for i, pr in enumerate(case["process_rows"]):
            unknown = set(pr) - {"step", "sn", "pn", "dn", "note"}
            if unknown:
                raise CaseError(f"process_rows[{i}]: unknown keys {sorted(unknown)}")
            sn, pn, dn = int(pr["sn"]), int(pr["pn"]), int(pr["dn"])
            c = F.process_critical(sn, pn, dn, sch)
            pt.append([pr["step"], sn, pn, dn, sn * pn * dn, i18n.t("dep.yes" if c else "dep.no", lang)])
        nums["process_CN"] = [x[4] for x in pt]
        nums["process_critical"] = [x[0] for x in pt if x[5] == i18n.t("dep.yes", lang)]
        res.tables.append(("process", _hdr(lang, "step", "SN", "PN", "DN", "CN", "critical"), pt))
    res.data["scheme"] = {"document": sch["document"], "severity": sch["severity"]["clause"],
                          "probability": sch["probability"]["clause"] if not levels else "case pn_scale",
                          "criticality": sch["criticality"]["clause"]}
    _expect(res, case, lang)
    return res


# ------------------------------------------------------------------ parts count
PC_KEYS = {"mission_time", "parts", "requirement"}


def run_partscount(path: str | Path, eosat1_root=None, lang=None) -> CaseResult:
    case, base, _ = _load(path, "c2o.dependability.partscount/1", PC_KEYS, eosat1_root)
    raw = case["_raw"]
    T = _q(case["mission_time"], raw["mission_time"], "time", "mission_time")
    try:
        rows = PC.parse_rows(case.get("parts", []))
    except PC.PartsCountError as e:
        raise CaseError(str(e)) from None
    s = PC.summary(rows, T)
    res = CaseResult("partscount", case.get("title", i18n.t("dep.title.partscount", lang)), {"numbers": {}})
    res.methods.append("partscount")
    res.data.update({k: v for k, v in s.items() if k != "pareto"})
    res.data["mission_time_h"] = _h(T)
    res.data["numbers"].update({"fit": s["fit"], "per_1e6h": s["per_1e6h"], "mtbf_h": s["mtbf_h"],
                                f"R@{_tlabel(T)}": s["R"]})
    res.tables.append(("parts", _hdr(lang, "part", "group", "quantity", "fit_each", "pi", "fit", "share", "source"),
                       [[r.part, r.group or "-", r.quantity, f"{L.lambda_to_fit(r.lam_each):.4g}",
                         " x ".join(f"{k} {v:g}" for k, v in r.pi.items()) or "-", f"{r.fit:.4g}",
                         f"{100 * r.fit / s['fit']:.1f} %" if s["fit"] else "-", r.source]
                        for r in sorted(rows, key=lambda r: -r.fit)]))
    res.tables.append(("total", _hdr(lang, "quantity", "value"), [
        ["lambda (FIT)", f"{s['fit']:.6g}"], ["lambda (per 1e6 h)", f"{s['per_1e6h']:.6g}"],
        ["MTBF (h)", f"{s['mtbf_h']:.6g}"], [f"R({_tlabel(T)})", f"{s['R']:.6f}"]]))
    _row(res.rows, f"{res.title}: lambda", s["fit"], "FIT", case["parts"], "sum of N lambda pi by row")
    _row(res.rows, f"{res.title}: R({_tlabel(T)})", s["R"], "", case["parts"], "exp(-lambda t)")
    req = case.get("requirement") or {}
    if "fit_max" in req:
        res.checks.append(Check(i18n.t("dep.check.fit_max", lang, fit=req["fit_max"]),
                                s["fit"] <= float(req["fit_max"]), f"{s['fit']:.6g} FIT"))
    if "R_min" in req:
        res.checks.append(Check(i18n.t("dep.check.requirement", lang, R=req["R_min"], t=_tlabel(T)),
                                s["R"] >= float(req["R_min"]), f"R = {s['R']:.4f}"))
    _expect(res, case, lang)
    return res


# ------------------------------------------------------------------ derating
DR_KEYS = {"standard", "compare_standard", "environment", "parts", "select"}
PART_KEYS = {"ref", "family", "standard", "temperature", "rating", "applied", "junction", "note"}


def _env(case, raw) -> dict[str, float]:
    env = {}
    for k, v in (case.get("environment") or {}).items():
        rv = raw["environment"][k]
        if not isinstance(v, dict) or "dim" not in v:
            raise CaseError(f"environment.{k}: give {{dim: voltage, max: [...]}} or {{dim: ..., value: ...}}")
        unknown = set(v) - {"dim", "value", "max", "min", "unit", "note"}
        if unknown:
            raise CaseError(f"environment.{k}: unknown keys {sorted(unknown)}")
        dim = v["dim"]

        def one(a, b):
            # ``unit``: the unit of a config value whose key carries no unit suffix
            if "unit" in v and isinstance(b, dict) and set(b) == {"eosat1"}:
                return units.convert(float(a), v["unit"])
            return _q(a, b, dim, f"environment.{k}")
        if "value" in v:
            env[k] = one(v["value"], rv["value"])
        else:
            op = "max" if "max" in v else "min"
            vals = [one(a, b) for a, b in zip(v[op], rv[op])]
            env[k] = max(vals) if op == "max" else min(vals)
        env[f"{k}#dim"] = dim
    return env


def _pq(v, rv, dim, key, env) -> float:
    if isinstance(rv, str) and rv.startswith("@"):
        nm = rv[1:]
        if nm not in env:
            raise CaseError(f"{key}: no environment value {nm!r}")
        if env[f"{nm}#dim"] != dim:
            raise CaseError(f"{key}: {nm} is a {env[nm + '#dim']}, not a {dim}")
        return env[nm]
    return _q(v, rv, dim, key)


def _temp(part, rpart, table: D.Table, key, env) -> float | None:
    fam = table.family(part["family"])
    t = part.get("temperature")
    if t is None:
        return None
    ref = fam.get("temperature_ref")
    if not isinstance(t, dict):
        raise CaseError(f"{key}.temperature: give {{ambient: ...}} or {{case: ...}}")
    if ref and ref not in t:
        raise CaseError(f"{key}: {table.id} {part['family']} is stated against {ref} temperature")
    k = ref or next(iter(t))
    return units.to(_pq(t[k], rpart["temperature"][k], "temperature", f"{key}.temperature.{k}", env), "degC")


def run_derate(path: str | Path, eosat1_root=None, lang=None) -> CaseResult:
    case, base, _ = _load(path, "c2o.dependability.derate/1", DR_KEYS, eosat1_root)
    raw = case["_raw"]
    std_name = case.get("standard", "eee-inst-002")
    table = D.load_table(std_name if std_name in D.SHIPPED else str((base / std_name).resolve()))
    env = _env(case, raw)
    res = CaseResult("derate", case.get("title", i18n.t("dep.title.derate", lang)), {"numbers": {}})
    res.methods.append("derating")
    nums = res.data["numbers"]
    res.data["standard"] = {"id": table.id, "document": table.document, "url": table.url}
    res.data["environment"] = {k: v for k, v in env.items() if not k.endswith("#dim")}
    for k, v in res.data["environment"].items():
        nums[f"env:{k}"] = v
    st = []
    for i, p in enumerate(case.get("parts", []) or []):
        rp = raw["parts"][i]
        unknown = set(p) - PART_KEYS
        if unknown:
            raise CaseError(f"parts[{i}]: unknown keys {sorted(unknown)}")
        ref = str(p.get("ref", f"part {i}"))
        tb = D.load_table(p["standard"]) if p.get("standard") else table
        try:
            tc = _temp(p, rp, tb, ref, env)
            for par, av in (p.get("applied") or {}).items():
                dim = D.PARAM_DIMS.get(par)
                if dim is None:
                    raise CaseError(f"{ref}: unknown parameter {par!r} (one of {sorted(D.PARAM_DIMS)})")
                applied = _pq(av, rp["applied"][par], dim, f"{ref}.applied.{par}", env)
                rated = _pq(p["rating"][par], rp["rating"][par], dim, f"{ref}.rating.{par}", env)
                sr = D.check_stress(tb, ref, p["family"], par, applied, rated, tc)
                st.append([ref, p["family"], par, f"{applied:.4g}", f"{rated:.4g}", f"{sr.ratio:.3f}",
                           f"{sr.allowed:.3f}", f"{sr.allowed_applied:.4g}",
                           i18n.t("dep.pass" if sr.passed else "dep.fail", lang), sr.source])
                nums[f"ratio:{ref}:{par}"] = sr.ratio
                nums[f"allowed:{ref}:{par}"] = sr.allowed
                res.checks.append(Check(i18n.t("dep.check.stress", lang, ref=ref, par=par), sr.passed,
                                        f"{sr.ratio:.3f} vs {sr.allowed:.3f} ({sr.source})"))
                _row(res.rows, f"{ref} {par} stress ratio", sr.ratio, "", {"applied": applied, "rated": rated},
                     f"allowed {sr.allowed:.3f}, {sr.source}")
            if p.get("junction"):
                j, rj = p["junction"], rp["junction"]
                tref = units.to(_pq(j["t_ref"], rj["t_ref"], "temperature", f"{ref}.junction.t_ref", env), "degC")
                pw = _pq(j["power"], rj["power"], "power", f"{ref}.junction.power", env)
                th = _theta(j["theta"], f"{ref}.junction.theta")
                tjmax = units.to(_q(j["tjmax"], rj["tjmax"], "temperature", f"{ref}.junction.tjmax"), "degC")
                rule = tb.family(p["family"]).get("junction")
                if not rule:
                    raise CaseError(f"{ref}: {tb.id} {p['family']} has no junction rule")
                tj = tref + pw * th
                lim = D.junction_limit_c(rule, tjmax)
                nums[f"tj:{ref}"], nums[f"tj_limit:{ref}"] = tj, lim
                nums[f"tj_margin:{ref}"] = lim - tj
                nums[f"theta_max:{ref}"] = (lim - tref) / pw if pw else math.inf
                st.append([ref, p["family"], "Tj (degC)", f"{tj:.4g}", f"Tjmax {tjmax:g}", "-", "-", f"{lim:.4g}",
                           i18n.t("dep.pass" if tj <= lim else "dep.fail", lang), tb.cite(p["family"])])
                res.checks.append(Check(i18n.t("dep.check.tj", lang, ref=ref), tj <= lim + 1e-9,
                                        f"Tj {tj:.1f} C vs limit {lim:.1f} C ({tref:g} + {pw:g} W x {th:g} K/W)"))
                _row(res.rows, f"{ref} junction temperature", tj, "degC", j, f"limit {lim:g} C")
        except D.DerateError as e:
            raise CaseError(f"{ref}: {e}") from None
    if st:
        res.tables.append(("stress", _hdr(lang, "part", "family", "parameter", "applied", "rated", "ratio",
                                          "allowed_ratio", "allowed_applied", "result", "source"), st))
    sel = []
    for i, s in enumerate(case.get("select", []) or []):
        rs = raw["select"][i]
        unknown = set(s) - {"name", "family", "parameter", "applied", "temperature", "series", "standard"}
        if unknown:
            raise CaseError(f"select[{i}]: unknown keys {sorted(unknown)}")
        tb = D.load_table(s["standard"]) if s.get("standard") else table
        nm = s.get("name", f"select {i}")
        par = s.get("parameter", "voltage")
        dim = D.PARAM_DIMS[par]
        try:
            tc = _temp(s, rs, tb, nm, env)
            applied = _pq(s["applied"], rs["applied"], dim, f"{nm}.applied", env)
            series = [float(x) for x in s["series"]] if s.get("series") else None
            m = D.minimum_rating(tb, s["family"], par, applied, tc, series)
        except D.DerateError as e:
            raise CaseError(f"{nm}: {e}") from None
        nums[f"min_rating:{nm}"], nums[f"selected:{nm}"] = m["min_rating"], m["selected"]
        nums[f"ratio:{nm}"], nums[f"allowed:{nm}"] = m["ratio"], m["allowed"]
        sel.append([nm, s["family"], par, f"{applied:.4g}", f"{tc:g}" if tc is not None else "-",
                    f"{m['allowed']:.3f}", f"{m['min_rating']:.4g}", m["selected"] or "-",
                    f"{m['ratio']:.3f}" if m["ratio"] else "-", m["source"]])
        _row(res.rows, f"{nm}: minimum rating", m["min_rating"], {"voltage": "V", "current": "A", "power": "W"}[dim],
             {"applied": applied, "allowed": m["allowed"]},
             f"applied / {m['allowed']:.3f}; selected {m['selected']} (ratio {m['ratio']:.3f})" if m["ratio"] else "-")
    if sel:
        res.tables.append(("select", _hdr(lang, "name", "family", "parameter", "applied", "temperature_c",
                                          "allowed_ratio", "min_rating", "selected", "ratio", "source"), sel))
    _expect(res, case, lang)
    return res


def _theta(v, key) -> float:
    if isinstance(v, str) and v.strip().endswith("K/W"):
        return float(v.strip()[:-3])
    raise CaseError(f"{key}: give a thermal resistance as \"20 K/W\"")


# ------------------------------------------------------------------ unit supply range
SUPPLY_KEYS = {"bus", "units", "mission"}
SUPPLY_UNIT_KEYS = {"name", "input", "part", "supply", "source", "note"}


def run_supply(path: str | Path, eosat1_root=None, lang=None) -> CaseResult:
    """Each unit's stated input voltage range against the range of the bus that feeds it.

    A unit whose range does not cover the bus range is a design-review finding: the tool states
    the gap and proposes no fix (owner rulings of 15 December 2026). A finding is never a failed
    check. A unit with no stated range is an open row. A unit may be typed (``input: {min, max}``
    with its ``source``) or read from a GenCube part record (``part: <designator>`` with the
    case key ``mission``; needs ``gencube.core``)."""
    case, base, _ = _load(path, "c2o.dependability.supply/1", SUPPLY_KEYS, eosat1_root)
    raw = case["_raw"]
    bus, rbus = case.get("bus") or {}, raw.get("bus") or {}
    if set(bus) - {"min", "max", "name", "source"} or "min" not in bus or "max" not in bus:
        raise CaseError("bus: give min and max (optional name, source)")
    b_lo, b_hi = _q(bus["min"], rbus["min"], "voltage", "bus.min"), _q(bus["max"], rbus["max"], "voltage", "bus.max")
    if b_lo > b_hi:
        raise CaseError("bus: min is above max")
    res = CaseResult("supply", case.get("title", i18n.t("dep.title.supply", lang)), {"numbers": {}})
    res.methods.append("supply_range")
    res.data["bus"] = {"name": bus.get("name", "bus"), "min_v": b_lo, "max_v": b_hi}
    nums = res.data["numbers"]
    nums["bus:min_v"], nums["bus:max_v"] = b_lo, b_hi
    mission = None
    rows, table, findings = [], [], []
    for i, u in enumerate(case.get("units", []) or []):
        ru = raw["units"][i]
        unknown = set(u) - SUPPLY_UNIT_KEYS
        if unknown:
            raise CaseError(f"units[{i}]: unknown keys {sorted(unknown)}")
        name = str(u.get("name") or u.get("part") or f"units[{i}]")
        lo = hi = None
        source, flag = str(u.get("source", "")), ""
        if "part" in u:
            from c2o_core import parts as _parts
            try:
                if mission is None:
                    if not case.get("mission"):
                        raise CaseError(f"units[{i}]: part needs the case key mission (a GenCube mission file)")
                    mission = _parts.load_mission((base / case["mission"]).resolve())
                view = mission.parts.get(str(u["part"]))
                if view is None:
                    raise CaseError(f"units[{i}]: no designator {u['part']!r} in the mission")
                idx = next((k for k, sp in enumerate(view.supplies) if sp.name == u.get("supply")), 0)
                vlo, vhi = view.find(f"power.supplies[{idx}].voltage.min"), view.find(f"power.supplies[{idx}].voltage.max")
                if vlo is not None and vhi is not None:
                    lo, hi = float(vlo.v), float(vhi.v)
                    source = f"{vhi.source.file}:{vhi.source.key} {vhi.tag}"
                    flag = " [TO CONFIRM]" if vhi.to_confirm else ""
                else:
                    need = view.completeness(["electrical_limits"])
                    source = "; ".join(f"{n['item']} ({n['vendor_document'] or 'document not named'})" for n in need) \
                        or "no supply range in the part record"
            except _parts.PartsUnavailable as exc:
                raise CaseError(f"units[{i}]: {exc}") from None
            except _parts.PartsError as exc:
                raise CaseError(f"units[{i}]: {exc}") from None
        elif u.get("input") is not None:
            inp, rin = u["input"], ru["input"]
            if set(inp) != {"min", "max"}:
                raise CaseError(f"units[{i}].input: give min and max")
            lo, hi = (_q(inp["min"], rin["min"], "voltage", f"units[{i}].input.min"),
                      _q(inp["max"], rin["max"], "voltage", f"units[{i}].input.max"))
        if lo is None:
            verdict, over, under = "open", None, None
        else:
            over, under = max(0.0, b_hi - hi), max(0.0, lo - b_lo)
            verdict = "inside" if over == 0 and under == 0 else "finding"
        row = {"unit": name, "input_min_v": lo, "input_max_v": hi, "bus_above_max_v": over,
               "bus_below_min_v": under, "verdict": verdict, "source": source + flag}
        rows.append(row)
        if verdict == "finding":
            parts_txt = []
            if over:
                parts_txt.append(i18n.t("dep.supply.over", lang, bus=f"{b_hi:g}", lim=f"{hi:g}", d=f"{over:g}"))
            if under:
                parts_txt.append(i18n.t("dep.supply.under", lang, bus=f"{b_lo:g}", lim=f"{lo:g}", d=f"{under:g}"))
            text_ = i18n.t("dep.supply.finding", lang, unit=name, lo=f"{lo:g}", hi=f"{hi:g}",
                           blo=f"{b_lo:g}", bhi=f"{b_hi:g}", what="; ".join(parts_txt))
            findings.append({"unit": name, "text": text_})
            res.notes.append(text_)
        elif verdict == "open":
            res.notes.append(i18n.t("dep.supply.open", lang, unit=name, source=source or "-"))
        nums[f"over:{name}"] = over
        nums[f"under:{name}"] = under
        table.append([name, "-" if lo is None else f"{lo:g} .. {hi:g}", f"{b_lo:g} .. {b_hi:g}",
                      "-" if over is None else f"{over:g}", "-" if under is None else f"{under:g}",
                      i18n.t(f"dep.supply.verdict.{verdict}", lang), source + flag])
        if over is not None:
            _row(res.rows, f"{name}: bus maximum above the unit's input maximum", over, "V",
                 {"bus": [b_lo, b_hi], "input": [lo, hi]}, f"max(0, {b_hi:g} - {hi:g})")
    res.data["units"] = rows
    res.data["findings"] = findings
    res.data["summary"] = {v: sum(1 for r in rows if r["verdict"] == v) for v in ("inside", "finding", "open")}
    res.tables.append(("supply", _hdr(lang, "unit", "input_range_v", "bus_range_v", "bus_above_max_v",
                                      "bus_below_min_v", "verdict", "source"), table))
    _expect(res, case, lang)
    return res


# ------------------------------------------------------------------ dispatch
RUNNERS = {"rbd": run_rbd, "fta": run_fta, "fmeca": run_fmeca, "partscount": run_partscount,
           "derate": run_derate, "supply": run_supply}


def run_case(path: str | Path, eosat1_root=None, lang=None, seed: int | None = None) -> CaseResult:
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.dependability.{kind}/"):
            return fn(path, eosat1_root, lang, seed) if kind == "rbd" else fn(path, eosat1_root, lang)
    raise CaseError(f"{path}: schema {schema!r} is not a dependability case")

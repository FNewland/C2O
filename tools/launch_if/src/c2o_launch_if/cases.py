"""YAML case files -> compliance matrices, results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.launch_if.fit/1``          spacecraft against a dispenser slot and the launch
  requirement documents (mass, envelope, rails, protrusions, CG box, timers, inhibit
  counts, switches, RBF, outgassing, prohibitions, tip-off, ejection velocity), the
  compliance matrix, and the test-level case handed to T5 ``testlevels``
* ``c2o.launch_if.massprops/1``    CG, dry CG, CG shifts, CG box use, box inertia check,
  tip-off bound and the guided fraction
* ``c2o.launch_if.inhibits/1``     hazard paths as fault trees: minimal cut sets, inhibit
  count, fault tolerance
* ``c2o.launch_if.timeline/1``     deployables and first-RF times against the delays,
  timer tolerances, alternatives
* ``c2o.launch_if.icd/1``          ICD parameter register: TBD/TBC/non-compliant counts and
  the burn-down rate
* ``c2o.launch_if.procurement/1``  BOM with lead time, grade, need-by and order-by dates,
  export classification field for L1
"""
from __future__ import annotations

import math
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from ._core import i18n, margins, numbers
from .caseio import CaseError, Q, check_keys, load, q, qlist, read_yaml
from .dispensers import Dispenser, Rule, find_rule, load_dispenser
from .faulttree import FaultTree, analyse
from .massprops import (AXES, angular_momentum, box_inertia, box_use, cg_after_removal, cg_shift,
                        composite_cg, guided_fraction, map_axes, tipoff_rate,
                        tipoff_rate_closed_form)
from .procurement import DateError, Line, date_text, day_number, duration_days, schedule
from .timeline import (TimerDesign, min_nominal, single_timer_for_rf, tolerance_covered)
from .validation import method_label

T = i18n.t
OPEN_WORDS = ("TBC", "TBD")
NOTICE_KEY = "launch_if.legal_notice"
NOTICE_OPEN, NOTICE_CLOSE = "<!-- legal-notice:v1 -->", "<!-- /legal-notice:v1 -->"


def legal_notice(lang: str | None = None) -> str:
    """The shared legal notice (owner ruling 2 of 15 December 2026). The two strings live in
    ``i18n/en.yaml`` and ``i18n/fr.yaml`` under ``launch_if.legal_notice`` and nowhere else."""
    return T(NOTICE_KEY, lang)


def legal_notice_all() -> dict[str, str]:
    return {lg: T(NOTICE_KEY, lg) for lg in i18n.LANGS}


def legal_notice_block(lang: str | None = None) -> list[str]:
    """Markdown lines: the notice between its markers, so a script can replace the wording."""
    return [NOTICE_OPEN, legal_notice(lang), NOTICE_CLOSE, ""]


# ------------------------------------------------------------------ results
@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class MatrixLine:
    """One line of a compliance matrix."""
    id: str
    requirement: str
    clause: str
    value: str
    limit: str
    margin: str
    verdict: str                     # pass | fail | open | info
    note: str = ""

    def as_list(self) -> list[str]:
        return [self.id, self.requirement, self.clause, self.value, self.limit, self.margin,
                self.verdict, self.note]


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    matrix: list[MatrixLine] = field(default_factory=list)
    attachments: dict[str, str] = field(default_factory=dict)   # file name -> text (written by --out)
    findings: list[str] = field(default_factory=list)           # design-review findings; never fail a case

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks) and not any(m.verdict == "fail" for m in self.matrix)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "notice": legal_notice_all(),
                "findings": list(self.findings),
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "matrix": [m.__dict__ for m in self.matrix],
                "result": self.data}


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                  basis=basis))


def _is_open(v) -> bool:
    return isinstance(v, str) and v.strip().upper().startswith(OPEN_WORDS)


def _mm(x: float) -> float:
    return x * 1e3


def _fmt(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}"


# ------------------------------------------------------------------ fit
FIT_KEYS = {"dispenser", "slot", "rules_from", "spacecraft", "test_levels", "manual_lines", "mass_table"}
SC_KEYS = {"name", "mass", "envelope", "envelope_schematic", "axis_map", "cg", "stowed", "timers",
           "inhibits", "propulsion_inhibits", "deployment_switches", "rbf", "battery_protection",
           "outgassing", "propulsion", "pressure_vessel", "powered_off_until_deployment",
           "detumble_design_rate", "ejection_velocity"}


def _doc_list(case: dict) -> tuple[Dispenser, list[Dispenser]]:
    disp = load_dispenser(case["dispenser"])
    names = case.get("rules_from") or [case["dispenser"]]
    return disp, [load_dispenser(n) for n in names]


def _resolve_path(base: Path, p: str) -> Path:
    return (base / p).resolve()


def _timer_design(spec: dict, base: Path, eosat1_root, key: str) -> TimerDesign:
    if "case" in spec:
        check_keys(spec, {"case", "design"}, key)
        tl, _, _ = load(_resolve_path(base, spec["case"]), "c2o.launch_if.timeline/1", TIMELINE_KEYS,
                        eosat1_root)
        designs = {d["name"]: d for d in tl["designs"]}
        name = spec.get("design") or tl["designs"][0]["name"]
        if name not in designs:
            raise CaseError(f"{key}: no design {name!r} in {spec['case']}")
        return _design(designs[name], f"{spec['case']}:{name}")
    return _design(dict(spec, name=spec.get("name", "spacecraft")), key)


def _design(d: dict, key: str) -> TimerDesign:
    check_keys(d, {"name", "deploy_timer", "rf_steps", "tx_timer", "note"}, key)
    steps = [(s["name"], q(s["dt"], "time", f"{key}.rf_steps")) for s in d.get("rf_steps", []) or []]
    tx = q(d["tx_timer"], "time", f"{key}.tx_timer") if d.get("tx_timer") is not None else None
    return TimerDesign(d["name"], q(d["deploy_timer"], "time", f"{key}.deploy_timer"), steps, tx)


def _tree(spec: dict, base: Path, key: str) -> tuple[FaultTree, list[str], dict]:
    """A hazard-path tree inline or ``{case: <inhibits case>, path: <name>}``."""
    if "case" in spec:
        check_keys(spec, {"case", "path"}, key)
        doc = read_yaml(_resolve_path(base, spec["case"]))
        if doc.get("schema") != "c2o.launch_if.inhibits/1":
            raise CaseError(f"{key}: {spec['case']} is not a c2o.launch_if.inhibits/1 case")
        paths = doc.get("paths") or {}
        if spec["path"] not in paths:
            raise CaseError(f"{key}: no path {spec['path']!r} in {spec['case']}")
        p = paths[spec["path"]]
        name = f"{spec['case']}:{spec['path']}"
    else:
        p, name = spec, key
    check_keys(p, PATH_KEYS, key)
    return FaultTree.from_dict(p, name), list(p.get("not_credited", []) or []), p


def run_fit(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    case, base, prov = load(path, "c2o.launch_if.fit/1", FIT_KEYS, eosat1_root)
    disp, docs = _doc_list(case)
    slot = str(case["slot"])
    sc = case["spacecraft"]
    check_keys(sc, SC_KEYS, "spacecraft")
    name = sc.get("name", "spacecraft")
    res = CaseResult("fit", case.get("title", T("launch_if.title.fit", lang, name=name,
                                                  disp=disp.title, slot=slot)), {})
    res.data.update({"dispenser": disp.id, "slot": slot, "rules_from": [d.id for d in docs],
                     "provenance": prov})
    amap = sc.get("axis_map") or {a: a for a in AXES}
    mat = res.matrix
    n = [0]

    def line(req_key, rule: Rule | None, value, limit, margin, verdict, note="", **kw):
        n[0] += 1
        cite = rule.cite() if rule else "-"
        mat.append(MatrixLine(f"LI-{n[0]:02d}", T(f"launch_if.req.{req_key}", lang, **kw), cite,
                              str(value), str(limit), str(margin), verdict, note))

    # -- mass
    m = q(sc["mass"], "mass", "spacecraft.mass")
    lim = disp.mass_limit(slot)
    margin_kg = float(lim.value) - m
    frac = margins.margin_vs_allocation(float(lim.value), m)
    res.data["mass"] = {"mass_kg": m, "limit_kg": float(lim.value), "margin_kg": margin_kg,
                        "margin_pct_of_limit": 100 * frac, "source": lim.cite()}
    line("mass", lim, f"{m:.2f} kg", f"{float(lim.value):.2f} kg",
         f"{margin_kg:+.2f} kg ({100*frac:+.1f} %)", "pass" if margin_kg >= 0 else "fail")
    _row(res.rows, f"{name} mass margin to {disp.id} {slot}", margin_kg, "kg", [m, lim.value],
         f"{100*frac:+.1f} % of the {float(lim.value):g} kg limit; mass + margin = limit")

    # -- mass against other slots (book Table 4.2 style; information only)
    mt = []
    for i, ms in enumerate(case.get("mass_table", []) or []):
        check_keys(ms, {"dispenser", "slot"}, f"mass_table[{i}]")
        dd = load_dispenser(ms["dispenser"])
        r = dd.mass_limit(str(ms["slot"]))
        lim_i = float(r.value)
        mt.append({"dispenser": dd.id, "slot": str(ms["slot"]), "limit_kg": lim_i, "margin_kg": lim_i - m,
                   "margin_pct_of_limit": 100 * margins.margin_vs_allocation(lim_i, m), "source": r.cite()})
        _row(res.rows, f"{name} mass margin to {dd.id} {ms['slot']}", lim_i - m, "kg", [m, lim_i],
             f"{100 * (lim_i - m) / lim_i:+.1f} % of {lim_i:g} kg")
    if mt:
        res.data["mass_table"] = mt
        res.tables.append(("mass_table", [T("launch_if.col.dispenser", lang), T("launch_if.col.limit", lang),
                                          T("launch_if.col.margin", lang), T("launch_if.col.margin_pct", lang),
                                          T("launch_if.col.clause", lang)],
                           [[f"{x['dispenser']} {x['slot']}", f"{x['limit_kg']:.2f}", f"{x['margin_kg']:+.2f}",
                             f"{x['margin_pct_of_limit']:+.1f}", x["source"]] for x in mt]))

    # -- envelope, rails
    env = None
    if "envelope" in sc:
        env = qlist(sc["envelope"], "length", "spacecraft.envelope", 3)
        env_d = map_axes(env, amap)                         # dispenser axis -> length
        res.data["envelope_mm"] = [_mm(x) for x in env]
        schematic = bool(sc.get("envelope_schematic", False))
        rl = disp.slot(slot, "rail_length_mm")
        if rl is not None:
            L = float(rl.value) / 1e3
            diff = env_d["z"] - L
            tol = (rl.tol or 0.0) / 1e3
            ok = abs(diff) <= tol + 1e-12
            res.data["rail_length"] = {"rail_mm": float(rl.value), "diff_mm": _mm(diff), "tol_mm": rl.tol}
            line("rail_length", rl, f"{_mm(env_d['z']):.1f} mm", f"{float(rl.value):.1f} ± {rl.tol:g} mm",
                 f"{_mm(diff):+.1f} mm", "pass" if ok else "fail")
            _row(res.rows, f"{name} length minus {disp.id} {slot} rail", _mm(diff), "mm",
                 [env_d["z"], rl.value], f"tolerance ±{rl.tol:g} mm")
        rw = disp.slot(slot, "rail_width_mm")
        if rw is not None:
            for ax in ("x", "y"):
                w = float(rw.value[ax]) / 1e3
                diff = env_d[ax] - w
                tol = (rw.tol or 0.0) / 1e3
                ok = abs(diff) <= tol + 1e-12
                verdict = "pass" if ok else ("open" if schematic else "fail")
                note = "" if ok or not schematic else T("launch_if.note.schematic", lang)
                res.data.setdefault("rail_width", {})[ax] = {"rail_mm": float(rw.value[ax]),
                                                             "diff_mm": _mm(diff)}
                line("rail_width", rw, f"{_mm(env_d[ax]):.1f} mm", f"{float(rw.value[ax]):.1f} ± {rw.tol:g} mm",
                     f"{_mm(diff):+.1f} mm", verdict, note, axis=ax.upper())
        sb = disp.slot(slot, "space_between_rails_mm")
        if sb is not None and rw is not None:
            stand = {ax: (float(rw.value[ax]) - float(sb.value[ax])) / 2 for ax in ("x", "y")}
            res.data["rail_standoff_mm"] = stand
            line("rail_standoff", sb, ", ".join(f"{a.upper()} {v:.2f} mm" for a, v in stand.items()),
                 "-", "-", "info")
        envr = disp.slot(slot, "envelope_mm")
        if envr is not None:
            for ax in AXES:
                lim_ax = float(envr.value[ax]) / 1e3
                diff = env_d[ax] - lim_ax
                ok = diff <= 1e-12
                line("envelope", envr, f"{_mm(env_d[ax]):.1f} mm", f"{float(envr.value[ax]):.1f} mm",
                     f"{-_mm(diff):+.1f} mm", "pass" if ok else "fail", axis=ax.upper())

    # -- stowed protrusions
    prot = disp.slot(slot, "protrusion_max_mm")
    for i, st in enumerate(sc.get("stowed", []) or []):
        key = f"spacecraft.stowed[{i}]"
        check_keys(st, {"name", "face", "outer", "centroid", "thickness"}, key)
        face = str(st["face"]).lower()
        if len(face) != 2 or face[0] not in "+-" or face[1] not in "xy":
            raise CaseError(f"{key}: face is +x, -x, +y or -y (spacecraft axes)")
        ax = face[1]
        outer = q(st["outer"], "length", key) if "outer" in st else (
            q(st["centroid"], "length", key) + q(st["thickness"], "length", key) / 2)
        dax = amap[ax]
        if rw is None or env is None:
            raise CaseError(f"{key}: protrusion needs the slot's rail_width_mm and the spacecraft envelope")
        plane = float(rw.value[dax]) / 2e3
        beyond = outer - plane
        d = {"name": st.get("name", face), "face": face, "outer_mm": _mm(outer),
             "rail_plane_mm": _mm(plane), "beyond_rail_plane_mm": _mm(beyond)}
        if prot is not None:
            allow = float(prot.value[dax]) / 1e3
            d.update(allowance_mm=_mm(allow), spare_mm=_mm(allow - beyond))
            line("protrusion", prot, f"{_mm(beyond):.2f} mm", f"{_mm(allow):.1f} mm",
                 f"{_mm(allow - beyond):+.2f} mm", "pass" if beyond <= allow else "fail",
                 item=d["name"])
        res.data.setdefault("protrusions", []).append(d)
        _row(res.rows, f"{d['name']} beyond the rail plane", _mm(beyond), "mm", [outer, plane],
             f"outer face {_mm(outer):.2f} mm - rail half-width {_mm(plane):.2f} mm")

    # -- CG box
    box = disp.slot(slot, "cg_box_mm")
    if "cg" in sc and box is not None:
        cg = qlist(sc["cg"], "length", "spacecraft.cg", 3)
        boxm = {k: float(v) / 1e3 for k, v in box.value.items()}
        use = box_use(cg, boxm, amap)
        worst = max(use.values())
        verdict = "pass" if worst <= 1 else ("open" if box.guideline else "fail")
        res.data["cg"] = {"cg_mm": [_mm(c) for c in cg],
                          "box_mm_spacecraft_axes": [float(box.value[amap[a]]) for a in AXES],
                          "use_pct": {a: 100 * u for a, u in use.items()}, "guideline": box.guideline}
        line("cg", box, "(" + ", ".join(f"{_mm(c):.1f}" for c in cg) + ") mm",
             "±(" + ", ".join(f"{float(box.value[amap[a]]):g}" for a in AXES) + ") mm",
             ", ".join(f"{a.upper()} {100*u:.1f} %" for a, u in use.items()), verdict,
             T("launch_if.note.guideline", lang) if box.guideline else "")
        for a in AXES:
            _row(res.rows, f"{name} CG box use {a.upper()}", 100 * use[a], "%",
                 [cg, box.value, amap], f"|{_mm(cg[AXES.index(a)]):.1f}| / {float(box.value[amap[a]]):g} mm")

    # -- timers
    if "timers" in sc:
        des = _timer_design(sc["timers"], base, eosat1_root, "spacecraft.timers")
        res.data["timers"] = {"design": des.name, "deploy_s": des.deploy_s, "first_rf_s": des.first_rf_s}
        r = find_rule("deploy_delay_min_s", docs)
        if r is not None:
            mg = des.deploy_s - float(r.value)
            line("deploy_delay", r, f"{des.deploy_s/60:.2f} min", f"≥ {float(r.value)/60:g} min",
                 f"{mg/60:+.2f} min", "pass" if mg >= 0 else "fail")
        r = find_rule("rf_delay_min_s", docs)
        if r is not None:
            mg = des.first_rf_s - float(r.value)
            line("rf_delay", r, f"{des.first_rf_s/60:.2f} min", f"≥ {float(r.value)/60:g} min",
                 f"{mg/60:+.2f} min", "pass" if mg >= 0 else "fail")
            _row(res.rows, f"{name} first RF after separation ({des.name})", des.first_rf_s / 60, "min",
                 [des.deploy_s, des.rf_steps_s, des.tx_timer_s], f"{float(r.value)/60:g} min required")

    # -- inhibit counts
    for skey, rkey, req in (("inhibits", "rf_inhibits_min", "rf_inhibits"),
                            ("propulsion_inhibits", "propulsion_inhibits_min", "prop_inhibits")):
        if skey not in sc:
            continue
        if skey == "propulsion_inhibits" and not sc.get("propulsion", False):
            continue
        tree, nc, _ = _tree(sc[skey], base, f"spacecraft.{skey}")
        pr = analyse(tree, nc)
        r = find_rule(rkey, docs)
        res.data.setdefault("inhibit_paths", {})[skey] = pr.as_dict()
        if r is not None:
            line(req, r, f"{pr.inhibit_count}", f"≥ {r.value}", f"{pr.inhibit_count - int(r.value):+d}",
                 "pass" if pr.inhibit_count >= int(r.value) else "fail",
                 T("launch_if.note.cutset", lang, cut=" ".join(pr.counted_cut_sets[0]) if pr.counted_cut_sets else "-"))

    # -- switches, RBF, protection, outgassing, prohibitions
    def bool_line(req_key, rule_key, sc_key, want=True):
        r = find_rule(rule_key, docs)
        if r is None or sc_key not in sc:
            return
        v = sc[sc_key]
        if _is_open(v):
            line(req_key, r, v, str(r.value), "-", "open")
            return
        if rule_key.endswith("_allowed"):
            ok = bool(r.value) or not bool(v)
        else:
            ok = (not bool(r.value)) or bool(v) == want
        line(req_key, r, str(v), str(r.value), "-", "pass" if ok else "fail")

    r = find_rule("deployment_switches_min", docs)
    if r is not None and "deployment_switches" in sc:
        v = sc["deployment_switches"]
        line("switches", r, str(v), f"≥ {r.value}", "-",
             "open" if _is_open(v) else ("pass" if int(v) >= int(r.value) else "fail"))
    bool_line("rbf", "rbf_required", "rbf")
    bool_line("battery_protection", "battery_protection_required", "battery_protection")
    bool_line("propulsion_allowed", "propulsion_allowed", "propulsion")
    bool_line("pressure_vessel_allowed", "pressure_vessel_allowed", "pressure_vessel")
    bool_line("powered_off", "powered_off_until_deployment", "powered_off_until_deployment")
    og = sc.get("outgassing") or {}
    for k, rk in (("tml_pct", "tml_max_pct"), ("cvcm_pct", "cvcm_max_pct")):
        r = find_rule(rk, docs)
        if r is None or k not in og:
            continue
        v = og[k]
        if _is_open(v):
            line(k, r, v, f"≤ {r.value} %", "-", "open")
        else:
            line(k, r, f"{float(v):g} %", f"≤ {r.value} %", f"{float(r.value) - float(v):+.2f} %",
                 "pass" if float(v) <= float(r.value) else "fail")

    # -- tip-off and ejection velocity
    r = find_rule("tipoff_max_deg_s", docs)
    if r is not None and "detumble_design_rate" in sc:
        w = math.degrees(q(sc["detumble_design_rate"], "angular_rate", "spacecraft.detumble_design_rate"))
        line("tipoff", r, f"{w:g} deg/s", f"{r.value:g} deg/s", f"{w - float(r.value):+g} deg/s",
             "pass" if w >= float(r.value) else "fail")
    r = find_rule("ejection_velocity_m_s", docs)
    if r is not None and "ejection_velocity" in sc:
        v = q(sc["ejection_velocity"], "velocity", "spacecraft.ejection_velocity")
        lo, hi = (float(x) for x in r.value)
        line("ejection", r, f"{v:g} m/s", f"{lo:g}-{hi:g} m/s", "-",
             "pass" if lo <= v <= hi else "open")

    # -- manual lines
    for i, ml in enumerate(case.get("manual_lines", []) or []):
        check_keys(ml, {"clause", "requirement", "value", "method", "verdict", "note"}, f"manual_lines[{i}]")
        if ml.get("verdict", "open") not in ("pass", "fail", "open", "info"):
            raise CaseError(f"manual_lines[{i}]: verdict is pass, fail, open or info")
        n[0] += 1
        mat.append(MatrixLine(f"LI-{n[0]:02d}", str(ml["requirement"]), str(ml["clause"]),
                              str(ml.get("value", "")), "-", str(ml.get("method", "")),
                              ml.get("verdict", "open"), str(ml.get("note", ""))))

    counts = {v: sum(1 for x in mat if x.verdict == v) for v in ("pass", "fail", "open", "info")}
    res.data["matrix_counts"] = counts
    res.data["method"] = method_label("compliance", lang)
    res.tables.append(("matrix", [T(f"launch_if.col.{c}", lang) for c in
                                  ("id", "requirement", "clause", "value", "limit", "margin", "verdict", "note")],
                       [x.as_list() for x in mat]))
    if "test_levels" in case:
        _handoff(case["test_levels"], base, res, lang)
    return res


def _handoff(spec: dict, base: Path, res: CaseResult, lang) -> None:
    """Write the c2o.testlevels.random/1 case T5 runs; run it if c2o_testlevels is installed."""
    check_keys(spec, {"environment", "standard", "models", "workmanship_floor", "expected_grms",
                      "tolerance_grms"}, "test_levels")
    env = _resolve_path(base, spec["environment"])
    if not env.is_file():
        raise CaseError(f"test_levels.environment: {env} not found")
    tl = {"schema": "c2o.testlevels.random/1",
          "title": f"Random vibration test levels handed over by c2o_launch_if ({res.title})",
          "environment": str(env), "standard": spec.get("standard", "gevs"),
          "models": list(spec.get("models", ["protoflight"])),
          "workmanship_floor": bool(spec.get("workmanship_floor", True))}
    text = yaml.safe_dump(tl, sort_keys=False, allow_unicode=True)
    res.attachments["testlevels_random_case.yaml"] = text
    out = {"case": tl, "run_by": None}
    try:
        from c2o_testlevels.cases import run_random            # optional extra [levels]
    except ImportError:
        out["run_by"] = "not run: c2o_testlevels not installed (pip install c2o-launch-if[levels])"
        res.data["test_levels"] = out
        return
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "case.yaml"
        p.write_text(text, encoding="utf-8")
        r = run_random(p)
    out["run_by"] = "c2o_testlevels"
    out["grms"] = {m: r.data[m]["grms"] for m in tl["models"]}
    res.data["test_levels"] = out
    if "expected_grms" in spec:
        tol = float(spec.get("tolerance_grms", 0.005))
        for m, g in out["grms"].items():
            ok = abs(g - float(spec["expected_grms"])) <= tol
            res.checks.append(Check(T("launch_if.check.levels", lang, model=m), ok,
                                    f"{g:.3f} vs {spec['expected_grms']} grms (±{tol})"))


# ------------------------------------------------------------------ massprops
MP_KEYS = {"mass", "cg", "parts", "inertia", "envelope", "box_inertia_mass", "remove", "moves",
           "cg_box", "ejection"}


def run_massprops(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    case, base, prov = load(path, "c2o.launch_if.massprops/1", MP_KEYS, eosat1_root)
    res = CaseResult("massprops", case.get("title", T("launch_if.title.massprops", lang)), {"provenance": prov})
    rows = []
    if "parts" in case:
        parts = []
        for i, p in enumerate(case["parts"]):
            check_keys(p, {"name", "mass", "position"}, f"parts[{i}]")
            parts.append((q(p["mass"], "mass", f"parts[{i}].mass"),
                          qlist(p["position"], "length", f"parts[{i}].position", 3)))
        m, cg = composite_cg(parts)
        mom = [sum(pm * pr[k] for pm, pr in parts) for k in range(3)]
        res.data["parts"] = len(parts)
    else:
        m = q(case["mass"], "mass", "mass")
        cg = tuple(qlist(case["cg"], "length", "cg", 3))
    res.data["mass_kg"] = m
    res.data["cg_mm"] = [_mm(c) for c in cg]
    rows.append([T("launch_if.mp.cg", lang), "(" + ", ".join(f"{_mm(c):.2f}" for c in cg) + ") mm", ""])
    _row(res.rows, "CG (x, y, z)", [round(_mm(c), 3) for c in cg], "mm", [m, cg],
         "moment sum / mass" if "parts" in case else "input")
    for i, rm in enumerate(case.get("remove", []) or []):
        check_keys(rm, {"name", "mass", "position"}, f"remove[{i}]")
        mr = q(rm["mass"], "mass", f"remove[{i}].mass")
        rr = qlist(rm["position"], "length", f"remove[{i}].position", 3)
        m2, cg2 = cg_after_removal(m, cg, mr, rr)
        shift = [b - a for a, b in zip(cg, cg2)]
        res.data.setdefault("removed", []).append({"name": rm.get("name", ""), "mass_kg": m2,
                                                   "cg_mm": [_mm(c) for c in cg2],
                                                   "shift_mm": [_mm(s) for s in shift]})
        rows.append([T("launch_if.mp.removed", lang, item=rm.get("name", "")),
                     "(" + ", ".join(f"{_mm(c):.2f}" for c in cg2) + ") mm",
                     T("launch_if.mp.shift", lang) + " (" + ", ".join(f"{_mm(s):+.2f}" for s in shift) + ") mm"])
        _row(res.rows, f"CG shift on removing {rm.get('name', '')} (z)", _mm(shift[2]), "mm", [m, cg, mr, rr],
             f"-m r_z / M_after = {_mm(-mr * (rr[2] - cg[2]) / m2):+.3f} mm")
    for i, mv in enumerate(case.get("moves", []) or []):
        check_keys(mv, {"name", "mass", "displacement", "axis"}, f"moves[{i}]")
        mm_ = q(mv["mass"], "mass", f"moves[{i}].mass")
        d = q(mv["displacement"], "length", f"moves[{i}].displacement")
        s = cg_shift(mm_, d, m)
        ax = AXES.index(str(mv.get("axis", "y")).lower().lstrip("+-"))
        sign = -1.0 if str(mv.get("axis", "y")).startswith("-") else 1.0
        new = list(cg)
        new[ax] += sign * s
        res.data.setdefault("moves", []).append({"name": mv.get("name", ""), "shift_mm": _mm(s),
                                                 "cg_mm": [_mm(c) for c in new]})
        rows.append([T("launch_if.mp.moved", lang, item=mv.get("name", "")), f"{_mm(s):.2f} mm",
                     "(" + ", ".join(f"{_mm(c):.2f}" for c in new) + ") mm"])
        _row(res.rows, f"CG shift moving {mv.get('name', '')}", _mm(s), "mm", [mm_, d, m],
             f"composite route {_mm(_shift_check(m, cg, mm_, d, ax)):.3f} mm")
    if "cg_box" in case:
        cb = case["cg_box"]
        check_keys(cb, {"dispenser", "slot", "axis_map"}, "cg_box")
        disp = load_dispenser(cb["dispenser"])
        box = disp.slot(str(cb["slot"]), "cg_box_mm")
        boxm = {k: float(v) / 1e3 for k, v in box.value.items()}
        sets = [("wet", cg)] + [(r["name"], tuple(c / 1e3 for c in r["cg_mm"])) for r in res.data.get("moves", [])]
        res.data["cg_box"] = {"source": box.cite()}
        for nm, c in sets:
            use = box_use(c, boxm, cb.get("axis_map"))
            res.data["cg_box"][nm] = {a: 100 * u for a, u in use.items()}
            rows.append([T("launch_if.mp.box", lang, item=nm), ", ".join(f"{a.upper()} {100*u:.1f} %" for a, u in use.items()),
                         box.cite()])
    I = None
    if "inertia" in case:
        I = qlist(case["inertia"], "inertia", "inertia", 3)
        res.data["inertia_diag_kgm2"] = [I[k][k] for k in range(3)]
    if "envelope" in case:
        env = qlist(case["envelope"], "length", "envelope", 3)
        mb = q(case["box_inertia_mass"], "mass", "box_inertia_mass") if "box_inertia_mass" in case else m
        bi = box_inertia(mb, env)
        res.data["box_inertia_kgm2"] = list(bi)
        rows.append([T("launch_if.mp.box_inertia", lang, m=f"{mb:.2f}"), "(" + ", ".join(f"{x:.3f}" for x in bi) + ") kg m²",
                     ("config (" + ", ".join(f"{I[k][k]:.3f}" for k in range(3)) + ")") if I else ""])
        if I:
            dev = max(abs(I[k][k] / bi[k] - 1) for k in range(3))
            res.data["box_inertia_max_dev_pct"] = 100 * dev
    if "ejection" in case:
        ej = case["ejection"]
        check_keys(ej, {"velocity", "rate_limit", "offsets", "wheel_axis_capacity"}, "ejection")
        if I is None:
            raise CaseError("ejection needs inertia")
        v = q(ej["velocity"], "velocity", "ejection.velocity")
        lim = q(ej["rate_limit"], "angular_rate", "ejection.rate_limit") if "rate_limit" in ej else None
        e_xy = math.hypot(cg[0], cg[1])
        w = tipoff_rate(m, v, [cg[0], cg[1], 0.0], I)
        w_cf = tipoff_rate_closed_form(m, v, e_xy, I[0][0])
        wn = float(math.sqrt(sum(x * x for x in w)))
        tip = {"momentum_kg_m_s": m * v, "kinetic_energy_j": 0.5 * m * v * v, "offset_xy_mm": _mm(e_xy),
               "unguided_rate_deg_s": math.degrees(wn), "unguided_rate_vector_deg_s": [math.degrees(x) for x in w],
               "closed_form_about_x_deg_s": math.degrees(w_cf), "method": method_label("tipoff", lang)}
        rows.append([T("launch_if.mp.tipoff", lang, e=f"{_mm(e_xy):.2f}"), f"{math.degrees(wn):.1f} deg/s",
                     f"m v e / I_xx = {math.degrees(w_cf):.1f} deg/s; {method_label('tipoff', lang)}"])
        _row(res.rows, "Unguided tip-off bound", math.degrees(wn), "deg/s", [m, v, cg, I],
             f"m v e / I_xx = {math.degrees(w_cf):.2f} deg/s", kind="estimated",
             basis="engineering estimate: whole impulse through the CG offset")
        if lim is not None:
            gf = guided_fraction(lim, wn)
            tip.update(rate_limit_deg_s=math.degrees(lim), guided_fraction=gf,
                       h_at_limit_x_nms=angular_momentum(I[0][0], lim))
            rows.append([T("launch_if.mp.guided", lang, lim=f"{math.degrees(lim):g}"), f"{gf:.2f}",
                         f"H = I_xx w = {angular_momentum(I[0][0], lim):.4f} N m s"])
            if "wheel_axis_capacity" in ej:
                cap = q(ej["wheel_axis_capacity"], "angular_momentum", "ejection.wheel_axis_capacity")
                tip["h_over_wheel_capacity"] = angular_momentum(I[0][0], lim) / cap
        for j, off in enumerate(ej.get("offsets", []) or []):
            check_keys(off, {"name", "offset", "axis"}, f"ejection.offsets[{j}]")
            e = q(off["offset"], "length", f"ejection.offsets[{j}]")
            ax = str(off.get("axis", "y")).lower()
            vec = [0.0, 0.0, 0.0]
            vec[AXES.index(ax)] = e
            wv = tipoff_rate(m, v, vec, I)
            about = 0 if ax == "y" else 1
            r_deg = math.degrees(abs(wv[about]))
            d = {"name": off.get("name", f"{_mm(e):g} mm along {ax}"), "rate_deg_s": r_deg,
                 "about": AXES[about],
                 "closed_form_deg_s": math.degrees(tipoff_rate_closed_form(m, v, e, I[about][about]))}
            if lim is not None:
                d["guided_fraction"] = guided_fraction(lim, math.radians(r_deg))
            tip.setdefault("offsets", []).append(d)
            rows.append([T("launch_if.mp.offset", lang, name=d["name"], about=AXES[about].upper()),
                         f"{r_deg:.1f} deg/s", f"{d.get('guided_fraction', float('nan')):.2f}"])
        res.data["tipoff"] = tip
    res.data["method"] = method_label("cg", lang)
    res.tables.append(("massprops", [T("launch_if.col.quantity", lang), T("launch_if.col.value", lang),
                                     T("launch_if.col.note", lang)], rows))
    return res


def _shift_check(m, cg, mm_, d, ax):
    """Second route for a CG shift: composite CG with the item removed and put back moved."""
    r0 = [0.0, 0.0, 0.0]
    r1 = [0.0, 0.0, 0.0]
    r1[ax] = d
    _, c = composite_cg([(m, cg), (-mm_, r0), (mm_, r1)])
    return c[ax] - cg[ax]


# ------------------------------------------------------------------ inhibits
PATH_KEYS = {"hazard", "events", "gates", "top", "not_credited", "required", "stages", "note"}
INHIBIT_KEYS = {"rules_from", "paths", "events"}
EVENT_KEYS = {"leg", "wire_length", "note"}
LEGS = ("positive", "negative")


def _event_attrs(case_events, path_events, tree: FaultTree, key: str) -> dict[str, dict]:
    """Attributes of the basic events of one path: the case-level ``events`` map overlaid by the
    path's own. ``leg`` says which leg of the supply the inhibit opens (``positive`` or
    ``negative``; the negative leg is the return, or ground leg); ``wire_length`` is the run from
    the battery to that inhibit."""
    out: dict[str, dict] = {}
    names = set(tree.events())
    for src, where, strict in ((case_events, "events", False), (path_events, f"{key}.events", True)):
        if src is None:
            continue
        if not isinstance(src, dict):
            raise CaseError(f"{where}: a map of event name to attributes")
        for ev, attrs in src.items():
            if not isinstance(attrs, dict):
                raise CaseError(f"{where}.{ev}: a map with keys {sorted(EVENT_KEYS)}")
            check_keys(attrs, EVENT_KEYS, f"{where}.{ev}")
            if attrs.get("leg") is not None and attrs["leg"] not in LEGS:
                raise CaseError(f"{where}.{ev}.leg: one of {LEGS}")
            if ev not in names:
                if strict:
                    raise CaseError(f"{where}: {ev!r} is not a basic event of this path")
                continue
            out.setdefault(ev, {}).update(attrs)
    return out


def _ground_leg_count(cut_sets: list[list[str]], attrs: dict[str, dict]) -> int | None:
    """Fewest ground-leg inhibits on any route to the hazard (``None`` when no event of the
    path states its leg). A route is a counted minimal cut set; its inhibits are its members."""
    if not any("leg" in a for a in attrs.values()):
        return None
    if not cut_sets:
        return 0
    return min(sum(1 for e in c if attrs.get(e, {}).get("leg") == "negative") for c in cut_sets)


def run_inhibits(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    case, base, _ = load(path, "c2o.launch_if.inhibits/1", INHIBIT_KEYS, eosat1_root)
    docs = [load_dispenser(n) for n in case.get("rules_from", []) or []]
    res = CaseResult("inhibits", case.get("title", T("launch_if.title.inhibits", lang)), {"paths": {}})
    leg_rule = find_rule("ground_leg_inhibits_min", docs)
    wire_rule = find_rule("battery_to_first_inhibit_wire_max_mm", docs)
    table = []
    for name, p in (case.get("paths") or {}).items():
        check_keys(p, PATH_KEYS, f"paths.{name}")
        tree = FaultTree.from_dict(p, name)
        pr = analyse(tree, list(p.get("not_credited", []) or []))
        attrs = _event_attrs(case.get("events"), p.get("events"), tree, f"paths.{name}")
        d = pr.as_dict()
        d["hazard"] = p.get("hazard", "")
        d["n_min_cut_sets"] = len(pr.cut_sets)
        d["lowest_order_sets"] = [c for c in pr.cut_sets if len(c) == pr.min_order]
        ground = _ground_leg_count(pr.counted_cut_sets, attrs)
        if attrs:
            d["event_attributes"] = {e: dict(a) for e, a in attrs.items()}
        d["ground_leg_inhibits"] = ground
        req = p.get("required")
        rule = None
        if isinstance(req, dict):
            check_keys(req, {"rule"}, f"paths.{name}.required")
            rule = find_rule(req["rule"], docs)
            if rule is None:
                raise CaseError(f"paths.{name}.required: no document in rules_from has {req['rule']!r}")
            need = int(rule.value)
        elif req is not None:
            need = int(req)
        else:
            need = None
        if need is not None:
            ok = pr.inhibit_count >= need
            d["required"] = need
            res.checks.append(Check(T("launch_if.check.inhibits", lang, path=name), ok,
                                    f"{pr.inhibit_count} vs {need} ({rule.cite() if rule else 'case file'})"))
            if leg_rule is not None:
                # a path that states no leg cannot show a ground-leg inhibit: open counts as not met
                got = 0 if ground is None else ground
                detail = (T("launch_if.note.leg_not_stated", lang) if ground is None
                          else f"{got} vs {int(leg_rule.value)}") + f" ({leg_rule.cite()})"
                res.checks.append(Check(T("launch_if.check.ground_leg", lang, path=name),
                                        got >= int(leg_rule.value), detail))
            if wire_rule is not None:
                runs = {e: q(a["wire_length"], "length", f"paths.{name}.events.{e}.wire_length")
                        for e, a in attrs.items() if a.get("wire_length") is not None}
                if runs:
                    first, run = min(runs.items(), key=lambda kv: kv[1])
                    d["first_inhibit_wire_mm"] = {"event": first, "length_mm": _mm(run)}
                    res.checks.append(Check(T("launch_if.check.first_wire", lang, path=name),
                                            _mm(run) <= float(wire_rule.value) + 1e-9,
                                            f"{first} {_mm(run):.1f} mm vs {float(wire_rule.value):g} mm "
                                            f"({wire_rule.cite()})"))
                else:
                    res.findings.append(T("launch_if.finding.wire_not_stated", lang, path=name,
                                          cite=wire_rule.cite()))
        res.data["paths"][name] = d
        table.append([name, p.get("hazard", ""), pr.min_order, len(pr.cut_sets),
                      "; ".join(" ".join(c) for c in d["lowest_order_sets"]), ", ".join(pr.not_credited) or "-",
                      pr.inhibit_count, "-" if ground is None else ground, pr.fault_tolerance,
                      "-" if need is None else need, p.get("stages", "-")])
        _row(res.rows, f"{name}: inhibit count", pr.inhibit_count, "inhibits",
             {"top": p.get("top"), "gates": p.get("gates"), "nc": pr.not_credited},
             "Boolean expansion; exhaustive subset search agrees (tests)")
    res.data["method"] = method_label("faulttree", lang)
    res.tables.append(("inhibits", [T(f"launch_if.col.{c}", lang) for c in
                                    ("path", "hazard", "min_order", "n_cuts", "lowest", "not_credited",
                                     "inhibits", "ground_leg", "fault_tolerance", "required", "stages")], table))
    return res


# ------------------------------------------------------------------ timeline
TIMELINE_KEYS = {"rules_from", "designs", "tolerances"}


def run_timeline(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    case, base, prov = load(path, "c2o.launch_if.timeline/1", TIMELINE_KEYS, eosat1_root)
    docs = [load_dispenser(n) for n in case.get("rules_from", ["cds-14.1"])]
    r_dep, r_rf = find_rule("deploy_delay_min_s", docs), find_rule("rf_delay_min_s", docs)
    if r_rf is None:
        raise CaseError("no document in rules_from has rf_delay_min_s")
    req_dep = float(r_dep.value) if r_dep else 0.0
    req_rf = float(r_rf.value)
    designs = [_design(d, f"designs[{i}]") for i, d in enumerate(case["designs"])]
    base_d = designs[0]
    res = CaseResult("timeline", case.get("title", T("launch_if.title.timeline", lang)),
                     {"provenance": prov, "rf_rule": r_rf.cite(), "deploy_rule": r_dep.cite() if r_dep else None})
    table = []
    for d in designs:
        dd = {"deploy_s": d.deploy_s, "first_rf_s": d.first_rf_s, "first_rf_min": d.first_rf_s / 60,
              "rf_margin_min": (d.first_rf_s - req_rf) / 60, "deploy_margin_min": (d.deploy_s - req_dep) / 60,
              "extra_silence_min": (d.first_rf_s - base_d.first_rf_s) / 60,
              "deploy_tol_covered_pct": 100 * tolerance_covered(d.deploy_s, req_dep) if req_dep else None,
              "rf_tol_covered_pct": 100 * tolerance_covered(d.first_rf_s, req_rf)}
        res.data[d.name] = dd
        ok = d.first_rf_s >= req_rf and d.deploy_s >= req_dep
        res.checks.append(Check(T("launch_if.check.timeline", lang, design=d.name), ok,
                                f"deploy {d.deploy_s/60:.2f} min (≥ {req_dep/60:g}), first RF "
                                f"{d.first_rf_s/60:.2f} min (≥ {req_rf/60:g})"))
        table.append([d.name, f"{d.deploy_s:.0f}", f"{d.first_rf_s:.0f}", f"{d.first_rf_s/60:.2f}",
                      f"{dd['rf_margin_min']:+.2f}", f"{dd['extra_silence_min']:+.2f}",
                      f"{dd['deploy_tol_covered_pct']:.2f}" if req_dep else "-", f"{dd['rf_tol_covered_pct']:.2f}"])
        _row(res.rows, f"first RF after separation ({d.name})", d.first_rf_s / 60, "min",
             [d.deploy_s, d.rf_steps_s, d.tx_timer_s],
             f"timer {d.deploy_s:.0f} s + steps {d.steps_after_timer_s:.0f} s" if d.tx_timer_s is None
             else f"transmitter timer {d.tx_timer_s:.0f} s")
    single = single_timer_for_rf(req_rf, base_d.steps_after_timer_s)
    res.data["single_timer_for_rf_s"] = single
    res.data["rf_shortfall_min"] = (req_rf - base_d.first_rf_s) / 60
    tol = {}
    for t in case.get("tolerances", []) or []:
        f = q(t, "dimensionless", "tolerances")
        tol[f"{100*f:g}%"] = {"deploy_nominal_s": min_nominal(req_dep, f) if req_dep else None,
                              "rf_nominal_s": min_nominal(req_rf, f),
                              "fast_deploy_at_baseline_min": base_d.deploy_s * (1 - f) / 60}
    res.data["tolerances"] = tol
    res.data["method"] = method_label("timeline", lang)
    res.tables.append(("timeline", [T(f"launch_if.col.{c}", lang) for c in
                                    ("design", "deploy_s", "first_rf_s", "first_rf_min", "rf_margin_min",
                                     "extra_silence_min", "deploy_tol_pct", "rf_tol_pct")], table))
    if tol:
        res.tables.append(("tolerances", [T("launch_if.col.tolerance", lang), T("launch_if.col.deploy_nominal", lang),
                                          T("launch_if.col.rf_nominal", lang)],
                           [[k, f"{v['deploy_nominal_s']:.1f}" if v["deploy_nominal_s"] else "-",
                             f"{v['rf_nominal_s']:.1f}"] for k, v in tol.items()]))
    _row(res.rows, "single deployables timer for first RF at the delay", single, "s",
         [req_rf, base_d.steps_after_timer_s], f"{req_rf:.0f} s - {base_d.steps_after_timer_s:.0f} s")
    return res


# ------------------------------------------------------------------ ICD register
ICD_KEYS = {"rows", "burn_down_months"}
ICD_ROW_KEYS = {"section", "parameter", "value", "unit", "source", "owner", "status", "fmt"}


def _icd_value(v, fmt, key):
    if isinstance(v, dict) and set(v) <= {"sum", "fmt"} and "sum" in v:
        tot = sum(float(x) for x in v["sum"])
        return (v.get("fmt") or fmt or "{:g}").format(tot)
    if isinstance(v, Q):
        return (fmt or "{:g}").format(float(v))
    return str(v)


def run_icd(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    case, base, prov = load(path, "c2o.launch_if.icd/1", ICD_KEYS, eosat1_root)
    res = CaseResult("icd", case.get("title", T("launch_if.title.icd", lang)), {"provenance": prov})
    rows = []
    for i, r in enumerate(case["rows"]):
        check_keys(r, ICD_ROW_KEYS, f"rows[{i}]")
        rows.append([r.get("section", ""), r["parameter"], _icd_value(r["value"], r.get("fmt"), f"rows[{i}]"),
                     r.get("unit", ""), r.get("source", ""), r.get("owner", ""), r.get("status", "value")])
    stat = [r[6] for r in rows]
    tbd = sum(1 for s in stat if s.startswith("TBD"))
    tbc = sum(1 for s in stat if s.startswith("TBC"))
    nonc = sum(1 for s in stat if s.lower().startswith("non"))
    res.data.update(rows=len(rows), tbd=tbd, tbc=tbc, non_compliant=nonc)
    if "burn_down_months" in case:
        mo = q(case["burn_down_months"], "dimensionless", "burn_down_months")
        res.data["closure_rate_per_month"] = (tbd + tbc) / mo
        _row(res.rows, "ICD TBD/TBC closure rate", (tbd + tbc) / mo, "items/month", [tbd, tbc, mo],
             f"{tbd + tbc} items in {mo:g} months")
    for k in ("rows", "tbd", "tbc", "non_compliant"):
        _row(res.rows, f"ICD {k}", res.data[k], "items", stat, "count of the status column")
    res.tables.append(("icd", [T(f"launch_if.col.{c}", lang) for c in
                               ("section", "parameter", "value", "unit", "source", "owner", "status")], rows))
    return res


# ------------------------------------------------------------------ procurement
PROC_KEYS = {"launch", "as_of", "margin", "warn", "min_grade", "grades", "currency", "items"}
ITEM_KEYS = {"id", "name", "qty", "unit_mass", "unit_cost", "lead_time", "grade", "supplier", "need",
             "export_class", "subsystem", "note", "min_grade"}


def _grades(spec) -> dict:
    from .datafiles import load_shipped
    if spec:
        doc = read_yaml(Path(spec))
    else:
        doc = load_shipped("part-grades")
    if doc.get("schema") != "c2o.launch_if.part_grades/1":
        raise CaseError("grades file must have schema c2o.launch_if.part_grades/1")
    return doc["grades"]


def run_procurement(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    import datetime as _dt
    case, base, prov = load(path, "c2o.launch_if.procurement/1", PROC_KEYS, eosat1_root)
    launch = case.get("launch")
    if launch is not None and not isinstance(launch, _dt.date):
        launch = _dt.date.fromisoformat(str(launch))
    try:
        as_of = day_number(case["as_of"], launch)
        margin = duration_days(case.get("margin", "0 d"))
        warn = duration_days(case.get("warn", "30 d"))
    except DateError as exc:
        raise CaseError(str(exc)) from None
    grades = _grades(case.get("grades") and str(_resolve_path(base, case["grades"])))
    cur = case.get("currency", "")
    res = CaseResult("procurement", case.get("title", T("launch_if.title.procurement", lang)),
                     {"provenance": prov, "as_of": date_text(as_of, launch), "margin_d": margin,
                      "method": method_label("procurement", lang)})
    lines: list[Line] = []
    for i, it in enumerate(case["items"]):
        key = f"items[{i}]"
        check_keys(it, ITEM_KEYS, key)
        g = str(it.get("grade", "commercial"))
        if g not in grades:
            raise CaseError(f"{key}: grade {g!r} not in the grades file ({sorted(grades)})")
        try:
            lead = duration_days(it["lead_time"])
            need = day_number(it["need"], launch)
        except DateError as exc:
            raise CaseError(f"{key}: {exc}") from None
        order, fl, status = schedule(need, lead, margin, as_of, warn)
        ln = Line(str(it["id"]), str(it.get("name", it["id"])), int(it.get("qty", 1)), g, lead, need,
                  order, fl, status,
                  q(it["unit_mass"], "mass", f"{key}.unit_mass") if "unit_mass" in it else None,
                  float(it["unit_cost"]) if "unit_cost" in it else None, str(it.get("supplier", "")),
                  str(it.get("export_class", "") or ""), str(it.get("subsystem", "")), str(it.get("note", "")))
        lines.append(ln)
        mg = it.get("min_grade") or case.get("min_grade")
        if mg:
            if mg not in grades:
                raise CaseError(f"{key}: min_grade {mg!r} not in the grades file")
            ok = int(grades[g]["rank"]) >= int(grades[mg]["rank"])
            res.checks.append(Check(T("launch_if.check.grade", lang, item=ln.id), ok, f"{g} vs minimum {mg}"))
        res.checks.append(Check(T("launch_if.check.order", lang, item=ln.id), status != "late",
                                f"order by {date_text(order, launch)}, float {fl:+.0f} d"))
    table = []
    for ln in sorted(lines, key=lambda x: x.order_day):
        table.append([ln.id, ln.name, ln.subsystem, ln.qty, ln.grade, f"{ln.lead_days:.0f}",
                      date_text(ln.need_day, launch), date_text(ln.order_day, launch), f"{ln.float_days:+.0f}",
                      T(f"launch_if.status.{ln.status.replace(' ', '_')}", lang),
                      ln.export_class or T("launch_if.export_tbd", lang),
                      "-" if ln.mass_kg is None else f"{ln.mass_kg:.3f}",
                      "-" if ln.cost is None else f"{ln.cost:,.0f}", ln.supplier])
    masses = [ln.mass_kg for ln in lines if ln.mass_kg is not None]
    costs = [ln.cost for ln in lines if ln.cost is not None]
    by_grade = {}
    for ln in lines:
        by_grade[ln.grade] = by_grade.get(ln.grade, 0) + ln.qty
    crit = min(lines, key=lambda x: x.float_days) if lines else None
    res.data.update(
        items=len(lines), total_mass_kg=sum(masses) if masses else None, mass_lines=len(masses),
        total_cost=sum(costs) if costs else None, currency=cur, by_grade=by_grade,
        late=[ln.id for ln in lines if ln.status == "late"],
        order_now=[ln.id for ln in lines if ln.status == "order now"],
        export_unclassified=[ln.id for ln in lines if not ln.export_class],
        critical={"id": crit.id, "float_d": crit.float_days, "order_by": date_text(crit.order_day, launch)} if crit else None,
        lines=[{"id": ln.id, "lead_d": ln.lead_days, "need": date_text(ln.need_day, launch),
                "order_by": date_text(ln.order_day, launch), "float_d": ln.float_days, "status": ln.status,
                "grade": ln.grade, "export_class": ln.export_class} for ln in lines])
    if masses:
        _row(res.rows, "procurement sheet total mass", sum(masses), "kg", [(ln.id, ln.mass_kg) for ln in lines],
             f"{len(masses)} of {len(lines)} lines carry a mass", kind="estimated",
             basis="sum of the BOM masses entered")
    if crit:
        _row(res.rows, f"procurement critical line ({crit.id}) float", crit.float_days, "d",
             res.data["lines"], "need - lead - margin - as-of", kind="estimated",
             basis="engineering estimate: lead times as entered")
    res.tables.append(("procurement", [T(f"launch_if.col.{c}", lang) for c in
                                       ("item", "name", "subsystem", "qty", "grade", "lead_d", "need", "order_by",
                                        "float_d", "status", "export", "mass_kg", "cost", "supplier")], table))
    return res


RUNNERS = {"fit": run_fit, "massprops": run_massprops, "inhibits": run_inhibits, "timeline": run_timeline,
           "icd": run_icd, "procurement": run_procurement}


def run_case(path: str | Path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(read_yaml(Path(path)).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.launch_if.{kind}/"):
            return fn(path, eosat1_root, lang)
    raise CaseError(f"{path}: schema {schema!r} is not a launch_if case")

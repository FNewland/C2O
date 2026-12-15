"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.mfg.parts/1``      item master (read by a BOM, not run on its own)
* ``c2o.mfg.bom/1``        product structure of one model at one baseline
* ``c2o.mfg.harness/1``    harness wire list (imported by a BOM)
* ``c2o.mfg.cost/1``       cost roll-up with uncertainty
* ``c2o.mfg.schedule/1``   activity network (CPM), optionally laid on a calendar
* ``c2o.mfg.procurement/1`` procurement plan against the AIT and programme schedules
* ``c2o.mfg.traveller/1``  manufacturing and inspection traveller
* ``c2o.mfg.asbuilt/1``    as-built record against the as-designed BOM
* ``c2o.mfg.handover/1``   hand-over data package (EIDP index, evidence, CycloneDX)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import TOOL, __version__
from ._core import i18n, numbers  # noqa: F401
from .asbuilt import load_asbuilt
from .bom import load_bom
from .cost import CostLine, lines_from_bom, rollup
from .dist import Dist
from .handover import build as build_handover
from .io import SchemaError, check_keys, load, read
from .procure import build_plan
from .quantities import as_date
from .schedule import Calendar, cpm, lay_back, longest_path, parse_activities
from .traveller import load_traveller


class CaseError(ValueError):
    pass


class Msg(str):
    """A table cell translated at render time (``--lang``); as data it is the English text."""

    def __new__(cls, key: str, **kw):
        from ._core import i18n
        obj = super().__new__(cls, i18n.t(key, "en", **kw))
        obj.key = key
        obj.kw = kw
        return obj


NOTICE_KEY = "mfg.legal_notice"
NOTICE_OPEN, NOTICE_CLOSE = "<!-- legal-notice:v1 -->", "<!-- /legal-notice:v1 -->"


def legal_notice(lang: str | None = None) -> str:
    """The shared legal notice (owner ruling 2 of 15 December 2026): parts lists, procurement
    sheets and hand-over packs carry export, supplier and licensing content. The two strings live
    in ``i18n/en.yaml`` and ``i18n/fr.yaml`` under ``mfg.legal_notice`` and nowhere else."""
    from ._core import i18n
    return i18n.t(NOTICE_KEY, lang)


def legal_notice_block(lang: str | None = None) -> list[str]:
    return [NOTICE_OPEN, legal_notice(lang), NOTICE_CLOSE, ""]


def yes(flag: bool) -> Msg:
    return Msg("mfg.yes" if flag else "mfg.no")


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
    files: dict[str, str] = field(default_factory=dict)      # extra outputs: name -> text

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "notice": {lg: legal_notice(lg) for lg in ("en", "fr")},
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


def _kind_of(basis_set: set[str]) -> tuple[str, str]:
    if "assumed" in basis_set:
        return "assumed", "[ASSUMPTION: one or more lines are assumed values; see the parts files]"
    if basis_set & {"estimated"}:
        return "estimated", "engineering estimate lines included"
    return "calculated", ""


# ------------------------------------------------------------------ BOM
def _share(bom, exploded, pn, branch) -> float:
    """Fraction of the extended quantity of ``pn`` that sits under the level-1 ``branch``."""
    tot = sum(r["qty_ext"] for r in exploded if r["pn"] == pn)
    part = sum(r["qty_ext"] for r in exploded if r["pn"] == pn and len(r["path"]) > 1 and r["path"][1] == branch)
    return part / tot if tot else 0.0


def run_bom(path, eosat1_root=None) -> CaseResult:
    bom = load_bom(path, eosat1_root)
    res = CaseResult("bom", bom.title or f"BOM {bom.top} {bom.model}", {})
    finds = bom.check()
    errs = [f for f in finds if f.level == "error"]
    res.checks.append(Check(Msg("mfg.check.structure"), not errs, "; ".join(f.text for f in errs) or
                            f"{len(bom.lines)} lines, {len(bom.parts)} part numbers, no structural error"))
    if errs:
        res.data["findings"] = [f.__dict__ for f in finds]
        return res
    m_tree, memo, missing = bom.mass_tree()
    m_flat = bom.mass_flat()
    res.checks.append(Check(Msg("mfg.check.mass_routes"), abs(m_tree - m_flat) <= 1e-9 * max(1, m_tree),
                            f"tree {m_tree:.6f} kg, flat {m_flat:.6f} kg"))
    cl = bom.cost_lines()
    cost = sum(c["dist"].est for c in cl)
    leaves = bom.leaves()
    sub = []
    exploded = bom.explode()
    under: dict[str, set[str]] = {}
    for r in exploded:
        if len(r["path"]) > 1:
            under.setdefault(r["path"][1], set()).add(r["pn"])
    for ln in bom.children(bom.top):
        p = bom.parts[ln.pn]
        pns = under.get(ln.pn, set())
        n_items = sum(1 for r in exploded if len(r["path"]) > 1 and r["path"][1] == ln.pn)
        c_sub = sum(c["dist"].est * _share(bom, exploded, c["pn"], ln.pn) for c in cl if c["pn"] in pns)
        sub.append([p.pn, p.ci, p.name, f"{ln.qty:g}", f"{ln.qty * memo[ln.pn]:.3f}", f"{c_sub:.1f}", n_items])
    if bom.parts[bom.top].mass_added_kg:
        p = bom.parts[bom.top]
        sub.append([p.pn, p.ci, "(top-level added mass)", "1", f"{p.mass_added_kg:.3f}", "-", 0])
    res.tables.append(("bom_summary", ["pn", "ci", "name", "qty", "mass_kg", f"cost_{bom.currency or 'cost'}",
                                       "items"], sub))
    basis = {bom.parts[pn].basis for pn in leaves}
    k, b = _kind_of(basis)
    res.data = {"top": bom.top, "model": bom.model, "baseline": bom.baseline, "currency": bom.currency,
                "mass_kg": m_tree, "mass_flat_kg": m_flat, "cost_point": cost, "part_numbers": len(bom.parts),
                "lines": len(bom.lines), "leaf_items": sum(leaves.values()), "no_mass": missing,
                "cidl": bom.cidl(), "findings": [f.__dict__ for f in finds],
                "flattened": [{"pn": pn, "qty": q, "name": bom.parts[pn].name,
                               "unit_mass_kg": bom.parts[pn].mass_kg, "basis": bom.parts[pn].basis}
                              for pn, q in sorted(leaves.items())]}
    _row(res.rows, f"{bom.top} {bom.model} mass roll-up", m_tree, "kg", res.data["flattened"],
         f"flat leaf sum {m_flat:.4f} kg", kind="calculated" if k == "calculated" else "estimated",
         basis=b if k != "calculated" else "")
    if cost:
        _row(res.rows, f"{bom.top} {bom.model} hardware cost, point estimate", cost, bom.currency,
             [c["name"] for c in cl], "sum of line point estimates", kind=k if k != "calculated" else "calculated",
             basis=b)
    if bom.allocation_kg is not None:
        margin = bom.allocation_kg - m_tree
        res.data["allocation_kg"] = bom.allocation_kg
        res.data["mass_margin_kg"] = margin
        res.checks.append(Check(Msg("mfg.check.mass_allocation"), margin >= -1e-6 * bom.allocation_kg,
                                f"{m_tree:.3f} kg vs {bom.allocation_kg:.3f} kg ({bom.allocation_source}); "
                                f"margin {margin:+.3f} kg"))
    res.tables.append(("cidl", ["ci", "pn", "rev", "name", "level", "qty"],
                       [[r["ci"], r["pn"], r["rev"], r["name"], r["level"], f"{r['qty_ext']:g}"] for r in bom.cidl()]))
    return res


# ------------------------------------------------------------------ cost
COST_KEYS = {"currency", "bom", "bom_wbs_level", "lines", "draws", "seed", "percentiles", "correlation", "checks",
             "source"}


def run_cost(path, eosat1_root=None) -> CaseResult:
    path = Path(path)
    doc = load(path, "c2o.mfg.cost/1", COST_KEYS, eosat1_root)
    cur = str(doc.get("currency", "") or "")
    lines: list[CostLine] = []
    if doc.get("bom"):
        bom = load_bom(path.parent / doc["bom"], eosat1_root)
        if bom.currency and cur and bom.currency != cur:
            raise CaseError(f"{path}: currency {cur} but the BOM is in {bom.currency}")
        lines += lines_from_bom(bom, int(doc.get("bom_wbs_level", 1)))
    for i, ln in enumerate(doc.get("lines") or []):
        w = f"{path.name}: lines[{i}]"
        ln = dict(ln)
        meta = {k: ln.pop(k, "") for k in ("name", "wbs", "basis")}
        if not meta["name"]:
            raise CaseError(f"{w}: give name")
        lines.append(CostLine(str(meta["name"]), Dist.parse(ln, where=w), str(meta["basis"]), str(meta["wbs"])))
    if not lines:
        raise CaseError(f"{path}: no cost lines (give bom or lines)")
    pct = [int(p) for p in doc.get("percentiles", [50, 70, 80])]
    rho = float(doc.get("correlation", 0.0))
    seed = int(doc.get("seed", 20261201))
    r = rollup(lines, int(doc.get("draws", 200_000)), seed, rho, pct)
    res = CaseResult("cost", str(doc.get("title", "cost roll-up")), {"currency": cur, **r.to_dict()})
    res.tables.append(("cost_lines", ["line", "wbs", "dist", "point", "mean", "sd", "var_share"],
                       [[c["name"], c["wbs"], c["dist"], f"{c['point']:.1f}", f"{c['mean']:.1f}", f"{c['sd']:.1f}",
                         f"{100 * c['variance_share']:.1f} %"] for c in r.to_dict()["lines"]]))
    res.tables.append(("cost_summary", ["quantity", "monte_carlo", "moments"],
                       [["mean", f"{r.mc_mean:.1f}", f"{r.mean:.1f}"], ["sd", f"{r.mc_sd:.1f}", f"{r.sd:.1f}"]] +
                       [[f"P{p}", f"{r.percentiles[p]:.1f}", f"{r.normal_percentiles[p]:.1f}"] for p in pct] +
                       [["point", f"{r.point:.1f} (P{r.point_percentile:.0f})", "-"]]))
    basis = {c.basis for c in lines}
    k, b = _kind_of(basis)
    inputs = [(c.name, c.dist.describe()) for c in lines]
    for p in pct:
        _row(res.rows, f"cost P{p} ({len(lines)} lines, {r.draws} draws, seed {seed}, rho {rho:g})",
             r.percentiles[p], cur, inputs, f"moments, normal approx. {r.normal_percentiles[p]:.1f}",
             kind=k, basis=b)
    _row(res.rows, "cost mean / sd (moments)", f"{r.mean:.1f} / {r.sd:.1f}", cur, inputs,
         f"Monte Carlo {r.mc_mean:.1f} / {r.mc_sd:.1f}", kind=k, basis=b)
    chk = doc.get("checks") or {}
    check_keys(chk, {"budget", "at"}, f"{path.name}: checks")
    if "budget" in chk:
        at = int(str(chk.get("at", "P80")).lstrip("Pp"))
        if at not in r.percentiles:
            raise CaseError(f"{path}: checks.at P{at} is not in percentiles")
        v = r.percentiles[at]
        res.checks.append(Check(Msg("mfg.check.budget", p=at), v <= float(chk["budget"]),
                                f"P{at} {v:.1f} vs budget {float(chk['budget']):.1f} {cur}"))
    return res


# ------------------------------------------------------------------ schedule
SCHED_KEYS = {"activities", "milestones", "anchor", "calendar", "margin_pct", "margin_wd", "checks", "source", "unit"}


def _milestones(doc, where) -> dict:
    return {str(k): as_date(v, f"{where}.{k}") for k, v in (doc.get("milestones") or {}).items()}


def run_schedule(path, eosat1_root=None) -> CaseResult:
    path = Path(path)
    doc = load(path, "c2o.mfg.schedule/1", SCHED_KEYS, eosat1_root)
    acts = parse_activities(doc.get("activities"), f"{path.name}: activities")
    c = cpm(acts)
    L, lp = longest_path(acts)
    unit = str(doc.get("unit", "working days"))
    res = CaseResult("schedule", str(doc.get("title", "activity network")),
                     {"duration": c.T, "unit": unit, "critical": c.critical, "longest_path": lp,
                      "activities": {a.id: {"name": a.name, "d": a.duration, "es": c.es[a.id], "ef": c.ef[a.id],
                                            "ls": c.ls[a.id], "lf": c.lf[a.id], "tf": c.tf[a.id]} for a in acts}})
    res.checks.append(Check(Msg("mfg.check.cpm_paths"), abs(L - c.T) < 1e-9,
                            f"CPM {c.T:g}, longest path {L:g} {unit} ({' '.join(lp)})"))
    ms = _milestones(doc, path.name)
    table = []
    plan = None
    if doc.get("anchor"):
        cal = Calendar.parse(doc.get("calendar"), f"{path.name}: calendar")
        anchor = str(doc["anchor"])
        if anchor not in ms:
            raise CaseError(f"{path}: anchor {anchor} not in milestones")
        plan = lay_back(acts, anchor, ms[anchor], cal, float(doc.get("margin_pct", 0.0)), doc.get("margin_wd"))
        res.data.update({"start": plan.start.isoformat(), "finish": plan.finish.isoformat(), "anchor": anchor,
                         "anchor_date": ms[anchor].isoformat(), "margin_wd": plan.margin_wd})
    for a in acts:
        row = [a.id, a.name, f"{a.duration:.2f}".rstrip("0").rstrip("."), f"{c.es[a.id]:g}", f"{c.ef[a.id]:g}",
               f"{c.tf[a.id]:g}", yes(True) if a.id in c.critical else ""]
        if plan:
            row += [plan.start_of(a.id).isoformat(), plan.finish_of(a.id).isoformat()]
        table.append(row)
    head = ["id", "activity", "d", "es", "ef", "tf", "critical"] + (["start", "finish"] if plan else [])
    res.tables.append(("schedule", head, table))
    _row(res.rows, f"{res.title}: duration", c.T, unit, [(a.id, a.duration, a.pred) for a in acts],
         f"longest path enumerated {L:g}")
    chk = doc.get("checks") or {}
    check_keys(chk, {"max_duration", "finish_before"}, f"{path.name}: checks")
    if "max_duration" in chk:
        res.checks.append(Check(Msg("mfg.check.duration"), c.T <= float(chk["max_duration"]) + 1e-9,
                                f"{c.T:g} vs {chk['max_duration']} {unit}"))
    if "finish_before" in chk and plan:
        m = str(chk["finish_before"])
        res.checks.append(Check(Msg("mfg.check.finish_before", m=m), plan.finish <= ms[m],
                                f"{plan.finish} vs {m} {ms[m]}"))
    return res


# ------------------------------------------------------------------ procurement
PROC_KEYS = {"bom", "calendar", "milestones", "ait", "status_date", "confidence", "transit", "default_need", "needs",
             "orders", "long_lead_before", "checks", "source", "kinds"}


def run_procurement(path, eosat1_root=None) -> CaseResult:
    path = Path(path)
    doc = load(path, "c2o.mfg.procurement/1", PROC_KEYS, eosat1_root)
    bom = load_bom(path.parent / doc["bom"], eosat1_root)
    ms = _milestones(doc, path.name)
    ait = doc.get("ait")
    if isinstance(ait, dict) and "file" in ait:
        sd = read(path.parent / ait["file"])
        ait = {k: v for k, v in ait.items() if k != "file"}
        ait["activities"] = sd["activities"]
    cal = Calendar.parse(doc.get("calendar"), f"{path.name}: calendar")
    pp = build_plan(bom, ms, as_date(doc["status_date"], "status_date"), ait, cal, int(doc.get("confidence", 80)),
                    str(doc.get("transit", "0 d")), str(doc.get("default_need", "A01")), doc.get("needs"),
                    doc.get("orders"), str(doc.get("long_lead_before", "CDR") or ""),
                    tuple(doc.get("kinds", ("buy", "modify", "reuse", "material", "make"))))
    res = CaseResult("procurement", str(doc.get("title", "procurement plan")),
                     {"status_date": pp.status_date.isoformat(), "confidence": pp.confidence,
                      "items": [r.to_dict() for r in pp.rows], "late": [r.pn for r in pp.late],
                      "long_lead": [r.pn for r in pp.long_lead]})
    if pp.plan:
        res.data["ait"] = {"start": pp.plan.start.isoformat(), "finish": pp.plan.finish.isoformat(),
                           "duration_wd": pp.plan.cpm.T, "margin_wd": pp.plan.margin_wd, "anchor": pp.plan.anchor,
                           "anchor_date": pp.plan.anchor_date.isoformat()}
    res.tables.append(("procurement", ["pn", "name", "qty", "lead_p50", f"lead_p{pp.confidence}", "need",
                                       "need_date", "order_by", "status", "float_d", "flags"],
                       [[r.pn, r.name, f"{r.qty:g}", f"{r.lead_p50_d / 7:.1f} wk", f"{r.lead_conf_d / 7:.1f} wk",
                         r.need, r.need_date.isoformat(), r.order_by.isoformat(), r.status, f"{r.float_d:+.0f}",
                         " ".join(x for x in ("LATE" if r.late else "", "long-lead" if r.long_lead else "") if x)]
                        for r in pp.rows]))
    for r in pp.rows[:3]:
        _row(res.rows, f"order-by date {r.pn} (P{pp.confidence} lead {r.lead_conf_d:.0f} d)", r.order_by.isoformat(),
             "date", r.to_dict(), f"order-by + lead + transit = need {r.need_date}", kind="estimated",
             basis="lead times are engineering estimates (D1 §13.1.2 ranges) unless quoted")
    chk = doc.get("checks") or {}
    check_keys(chk, {"min_float", "finish_before"}, f"{path.name}: checks")
    mf = float(str(chk.get("min_float", "0 d")).split()[0])
    bad = [r for r in pp.rows if r.float_d < mf]
    res.checks.append(Check(Msg("mfg.check.need_dates"), not bad,
                            ", ".join(f"{r.pn} {r.float_d:+.0f} d" for r in bad) or
                            f"{len(pp.rows)} items, smallest float {min((r.float_d for r in pp.rows), default=0):+.0f} d"))
    if "finish_before" in chk and pp.plan:
        m = str(chk["finish_before"])
        res.checks.append(Check(Msg("mfg.check.ait_finish", m=m), pp.plan.finish <= ms[m], f"{pp.plan.finish} vs {ms[m]}"))
    return res


# ------------------------------------------------------------------ traveller
def run_traveller(path, eosat1_root=None) -> CaseResult:
    t = load_traveller(path)
    res = CaseResult("traveller", f"{t.id}: {t.item.get('name', t.item.get('pn'))}", t.to_dict())
    res.tables.append(("traveller", ["n", "operation", "station", "time_h", "inspection", "criteria", "operator",
                                     "inspector", "result"],
                       [[s.n, s.op, s.station, f"{s.time_h:g}", s.inspection, s.criteria, s.operator, s.inspector,
                         s.result + (f" ({', '.join(s.ncr)})" if s.ncr else "")] for s in t.steps]))
    v = t.violations()
    res.checks.append(Check(Msg("mfg.check.inspection"), not v, "; ".join(v) or "no self-inspection, no bypassed hold point"))
    c = t.counts()
    _row(res.rows, f"{t.id} planned labour", t.hours, "h", [(s.n, s.time_h) for s in t.steps],
         f"{c['steps']} steps, {c['MIP']} MIP, {c['KIP']} KIP", kind="estimated",
         basis="step times are planning estimates")
    return res


# ------------------------------------------------------------------ as-built
def run_asbuilt(path, eosat1_root=None) -> CaseResult:
    ab = load_asbuilt(path, eosat1_root)
    res = CaseResult("asbuilt", f"ABCL {ab.tag} {ab.model} s/n {ab.serial}", ab.to_dict())
    res.tables.append(("abcl", ["level", "ci", "pn", "rev", "name", "qty", "serial", "lot", "ncr", "rfw"],
                       [[r["level"], r["ci"], r["installed_pn"] or r["pn"], r["rev_built"] or r["rev_designed"],
                         r["name"], f"{r['qty']:g}", r["serial"], r["lot"], r["ncr"], r["rfw"]] for r in ab.abcl]))
    res.tables.append(("discrepancies", ["kind", "pn", "text", "refs", "covered"],
                       [[d.kind, d.pn, d.text, ", ".join(d.refs), yes(d.covered)]
                        for d in ab.discrepancies]))
    unc = ab.uncovered
    res.checks.append(Check(Msg("mfg.check.discrepancies"), not unc,
                            "; ".join(d.text for d in unc) or f"{len(ab.discrepancies)} discrepancies, all covered"))
    pred, built = ab.predicted_mass_kg(), ab.as_built_mass_kg()
    _row(res.rows, f"{ab.model} as-built mass (measured item masses in place)", built, "kg",
         [(i["pn"], i.get("serial"), i.get("_mass")) for i in ab.items], f"as-designed roll-up {pred:.3f} kg",
         kind="calculated")
    if ab.measured_mass_kg is not None:
        err = 100 * (ab.measured_mass_kg - built) / built
        res.data["mass_error_pct"] = err
        res.checks.append(Check(Msg("mfg.check.measured_mass"), abs(err) <= ab.mass_tol_pct,
                                f"measured {ab.measured_mass_kg:.3f} kg, roll-up {built:.3f} kg ({err:+.2f} %, "
                                f"tolerance {ab.mass_tol_pct:g} %)"))
    return res


# ------------------------------------------------------------------ hand-over
def run_handover(path, eosat1_root=None) -> CaseResult:
    from .handover import cyclonedx_json
    import yaml
    h = build_handover(path, eosat1_root)
    res = CaseResult("handover", h.title or f"hand-over {h.id}",
                     {"ready": h.ready, "integration": h.integration, "evidence": h.evidence, "eidp": h.eidp})
    res.tables.append(("eidp", ["no", "eidp_item", "status", "ref"],
                       [[e["n"], Msg(f"mfg.eidp.{e['key']}"), Msg(f"mfg.status.{e['status']}"),
                         Msg(e["gen_key"], **e["gen_kw"]) if e.get("gen_key") else e["ref"]] for e in h.eidp]))
    res.tables.append(("integration", ["ci", "pn", "rev", "serial", "ready", "reasons"],
                       [[i["ci"], i["pn"], i["rev"], i["serial"], yes(i["ready"]), "; ".join(i["reasons"])]
                        for i in h.integration["items"]]))
    res.tables.append(("evidence", ["id", "requirement", "result", "note"],
                       [[e["id"], e["requirement"], e["result"], e["note"]] for e in h.evidence]))
    missing = [e["title"] for e in h.eidp if e["status"] == "missing"]
    res.data["eidp_missing"] = missing
    not_ready = [i["ci"] for i in h.integration["items"] if not i["ready"]]
    res.checks.append(Check(Msg("mfg.check.ci_ready"), not not_ready,
                            ", ".join(not_ready) or f"{len(h.integration['items'])} CIs ready"))
    res.checks.append(Check(Msg("mfg.check.abcl_covered"), not h.asbuilt.uncovered,
                            f"{len(h.asbuilt.uncovered)} uncovered"))
    res.files["se_trace_evidence.yaml"] = yaml.safe_dump(h.evidence_doc(), sort_keys=False, allow_unicode=True)
    res.files["ait_integration_status.yaml"] = yaml.safe_dump(h.integration_doc(), sort_keys=False,
                                                              allow_unicode=True)
    res.files["cyclonedx.json"] = cyclonedx_json(h.asbuilt)
    return res


RUNNERS = {"bom": run_bom, "cost": run_cost, "schedule": run_schedule, "procurement": run_procurement,
           "traveller": run_traveller, "asbuilt": run_asbuilt, "handover": run_handover}


def run_case(path: str | Path, eosat1_root=None) -> CaseResult:
    try:
        schema = str(read(path).get("schema", ""))
    except SchemaError as e:
        raise CaseError(str(e)) from e
    for kind, fn in RUNNERS.items():
        if schema == f"c2o.mfg.{kind}/1":
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a runnable mfg case "
                    f"(c2o.mfg.{{{','.join(RUNNERS)}}}/1)")


_ = check_keys  # re-exported for callers that build cases in code

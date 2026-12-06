"""Command implementations: inputs -> results, NUMBERS.md rows and pass/fail checks.

Every runner returns a :class:`Result` with tables (rendered as Markdown by the CLI), the
structured data (``--format json|yaml``), NUMBERS rows (``--out``) and checks; the CLI exits
with status 1 when a check fails (TOOL_MAP principle 2).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import TOOL, __version__
from . import budgets as bud
from . import exchange, graph, model, quality, trace, vcd
from ._core import i18n, numbers

i18n.register(Path(__file__).resolve().parent / "i18n")


def t(key: str, lang: str | None = None, **kw) -> str:
    return i18n.t(f"se_trace.{key}", lang, **kw)


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class Result:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


def _row(res: Result, label, value, unit, inputs, check, kind="calculated", basis=""):
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                      inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


FORMER_PROP = Path(__file__).resolve().parents[2] / "examples" / "eosat1" / "d2_former_prop.yaml"
PROP_UNIT = Path(__file__).resolve().parents[2] / "examples" / "eosat1" / "d2_prop_unit.yaml"


def _load_cfg(eosat1_root, extensions=None):
    """The EOSAT-1 configuration with D2's propulsion extensions.

    Since books/D2 moved to the iodine thruster (2026-12-04) its cases read prop.yaml directly and
    need one extension, the unit's wet mass (``ext:d2.prop_unit.wet_mass_kg``). The former LMP-103S
    values (``ext:d2.former_prop.*``) are still loaded, for other tools that cite them.
    """
    from c2o_core import eosat1
    ext = list(extensions) if extensions is not None else [p for p in (PROP_UNIT, FORMER_PROP) if p.is_file()]
    return eosat1.load(eosat1_root, extensions=ext) if eosat1_root else eosat1.load(extensions=ext)


load_config = _load_cfg     # public name: T10 review_pack loads the T1 budget files with the same overlay


def _reqs(path) -> tuple[list[model.Requirement], tuple[str, ...]]:
    reqs = model.load_requirements(path)
    ec = model.expect_children_of(path) if not isinstance(path, (list, tuple)) else None
    return reqs, tuple(ec or graph.DEFAULT_EXPECT_CHILDREN)


# ------------------------------------------------------------------ check
def run_check(path, rules: str = "d2", expect_children=None, strict: bool = False,
              lang: str | None = None, reviews=("SRR", "PDR", "CDR")) -> Result:
    reqs, ec = _reqs(path)
    ec = tuple(expect_children) if expect_children else ec
    s = graph.structure(reqs, ec)
    findings = quality.check_all(reqs, rules)
    tbx = graph.tbx_register(reqs, reviews)
    res = Result("check", t("title.check", lang, n=s.n), {})
    res.data = {"n": s.n, "by_level": s.by_level, "upward_coverage_pct": s.upward_pct, "orphans": s.orphans,
                "downward_coverage_pct": s.downward_pct, "widows": s.widows, "expect_children": list(ec),
                "method_coverage_pct": s.method_pct, "no_method": s.no_method,
                "verification_coverage_pct": s.verification_pct, "no_closure_stage": s.no_stage,
                "errors": s.errors, "quality_rules": rules,
                "quality": quality.by_requirement(findings), "tbx": tbx,
                "method_level_matrix": {f"{lv}-{m}": n for (lv, m), n in sorted(s.matrix.items())},
                # the trace itself, for the web view's trace graph (additive)
                "links": [{"id": r.id, "level": r.level, "parents": list(r.parent), "method": list(r.method)}
                          for r in reqs]}
    res.tables.append(("summary", [t("col.quantity", lang), t("col.value", lang)], [
        [t("q.requirements", lang), s.n],
        [t("q.by_level", lang), ", ".join(f"{k} {v}" for k, v in s.by_level.items())],
        [t("q.upward", lang), f"{s.upward_pct:.1f} %"],
        [t("q.orphans", lang), ", ".join(s.orphans) or "-"],
        [t("q.downward", lang, levels="+".join(ec)), f"{s.downward_pct:.1f} %"],
        [t("q.widows", lang), ", ".join(s.widows) or "-"],
        [t("q.method", lang), f"{s.method_pct:.1f} %"],
        [t("q.no_method", lang), ", ".join(s.no_method) or "-"],
        [t("q.verification", lang), f"{s.verification_pct:.1f} %"],
        [t("q.tbx_open", lang, reviews=" / ".join(reviews)), " / ".join(str(tbx["open_at"][r]) for r in reviews)],
    ]))
    qrows = [[rid, "; ".join(m)] for rid, m in quality.by_requirement(findings).items()]
    res.tables.append(("quality", [t("col.requirement", lang), t("col.findings", lang, rules=rules)], qrows))
    if tbx["items"]:
        res.tables.append(("tbx", [t("col.requirement", lang), t("col.kind", lang), t("col.closed_at", lang)],
                           [[i["id"], i["kind"], i["closed_at"]] for i in tbx["items"]]))
    res.checks.append(Check(t("check.structure", lang), not s.errors, "; ".join(s.errors) or t("msg.none", lang)))
    if strict:
        errs = [f for f in findings if f.severity == "error"]
        res.checks.append(Check(t("check.quality", lang), not errs, f"{len(errs)} error-level findings"))
    ins = [r.as_record() for r in reqs]
    for label, v in (("upward trace coverage", s.upward_pct), ("downward trace coverage", s.downward_pct),
                     ("verification-method coverage", s.method_pct)):
        _row(res, label, v, "%", ins, f"{s.n} requirements; counts listed in the check report")
    return res


# ------------------------------------------------------------------ rtm
def run_rtm(path, lang: str | None = None) -> Result:
    reqs, _ = _reqs(path)
    rows = graph.rtm_rows(reqs)
    txt = {r.id: r.text for r in reqs}
    for r in rows:
        r["text"] = txt[r["id"]]
    res = Result("rtm", t("title.rtm", lang, n=len(rows)), {"rows": rows})
    res.tables.append(("rtm", [t("col.requirement", lang), t("col.level", lang), t("col.parents", lang),
                               t("col.children", lang), t("col.method", lang), t("col.closes_at", lang),
                               t("col.trace", lang)],
                       [[r["id"], r["level"], ", ".join(r["parents"]) or "-", ", ".join(r["children"]) or "-",
                         ",".join(r["method"]) or "-", r["closes_at"] or "-", "; ".join(x for x in r["traces"] if x) or "-"]
                        for r in rows]))
    return res


# ------------------------------------------------------------------ trace
def run_trace(path, eosat1_root=None, cfg=None, lang: str | None = None, fail_on_drift: bool = True) -> Result:
    reqs, _ = _reqs(path)
    cfg = cfg or _load_cfg(eosat1_root)
    results = trace.evaluate_requirements(reqs, cfg)
    flow = trace.flowdown_findings(reqs, results)
    st = trace.requirement_status(results)
    auto = [r for r in results if r.status in (trace.STATUS_PASS, trace.STATUS_FAIL)]
    res = Result("trace", t("title.trace", lang, root=str(cfg.root)), {})
    res.data = {"config_root": str(cfg.root), "traces": [r.as_dict() for r in results],
                "requirement_status": st, "n_requirements": len(reqs),
                "n_traced": sum(1 for r in reqs if r.config),
                "n_evaluated": len({r.requirement for r in auto}),
                "n_pass": sum(1 for v in st.values() if v == trace.STATUS_PASS),
                "failed": sorted(k for k, v in st.items() if v in (trace.STATUS_FAIL, trace.STATUS_ERROR)),
                "flowdown": flow}

    def fmt(v):
        if isinstance(v, float):
            return f"{v:.6g}"
        if isinstance(v, list):
            return "[" + ", ".join(fmt(x) for x in v) + "]"
        return "-" if v is None else str(v)

    rows = []
    for r in results:
        if r.status == trace.STATUS_NONE:
            continue
        rows.append([r.requirement, t(f"status.{r.status}", lang), fmt(r.value_display), r.unit or "-",
                     f"{r.compare} {r.threshold}".strip() or "-", fmt(r.margin),
                     "; ".join(r.sources) or r.detail or "-"])
        if r.status in (trace.STATUS_PASS, trace.STATUS_FAIL):
            _row(res, f"{r.requirement} trace value", r.value_display if not isinstance(r.value_display, list)
                 else str(r.value_display), r.unit or "-", {"sources": r.sources, "derive": r.detail},
                 f"{r.status} against {r.compare} {r.threshold}")
    res.tables.append(("trace", [t("col.requirement", lang), t("col.status", lang), t("col.value", lang),
                                 t("col.unit", lang), t("col.threshold", lang), t("col.margin", lang),
                                 t("col.source", lang)], rows))
    if flow:
        res.tables.append(("flowdown", [t("col.child", lang), t("col.parent", lang), t("col.shortfall", lang)],
                           [[f["child"], f["parent"], f"{fmt(f['shortfall'])} {f['unit']}"] for f in flow]))
    if fail_on_drift:
        for r in results:
            if r.status in (trace.STATUS_FAIL, trace.STATUS_ERROR):
                res.checks.append(Check(t("check.trace", lang, id=r.requirement), False,
                                        f"{fmt(r.value_display)} {r.unit} vs {r.compare} {r.threshold}; {r.detail}".strip()))
        res.checks.append(Check(t("check.trace_all", lang), not res.data["failed"],
                                t("msg.trace_summary", lang, n=res.data["n_evaluated"], p=res.data["n_pass"])))
    return res


# ------------------------------------------------------------------ vcd
def _vcd_lines(path):
    p = Path(path)
    files = sorted(p.rglob("*.yaml")) if p.is_dir() else [p]
    vcds = [f for f in files if model.file_schema(f) == model.VCD_SCHEMA]
    if len(vcds) > 1:
        raise model.SchemaError(f"{path}: more than one {model.VCD_SCHEMA} file; name one")
    if vcds:
        return model.load_vcd(vcds[0])
    reqs, _ = _reqs(path)
    return model.lines_from_requirements(reqs), {}


def run_vcd(path, evidence=None, at: str | None = None, stages=None, lang: str | None = None,
            plan_ref: str = "") -> Result:
    lines, hdr = _vcd_lines(path)
    at = model.norm_stage(at, "--at") if at else hdr.get("at", "AR")
    stages = [model.norm_stage(s, "--stages") for s in stages] if stages else hdr.get("stages") or list(vcd.DEFAULT_STAGES)
    ev = model.load_evidence(evidence) if evidence else []
    roll = vcd.rollup(lines, stages, at)
    rows, findings = vcd.drd_rows(lines, ev, plan_ref)
    res = Result("vcd", hdr.get("title") or t("title.vcd", lang, n=len(lines), at=at), {"rollup": roll, "vcd": rows,
                                                                                      "findings": findings})
    res.tables.append(("rollup", [t("col.quantity", lang), t("col.value", lang)], [
        [t("q.lines", lang), roll["n"]],
        [t("q.by_level", lang), ", ".join(f"{k} {v}" for k, v in roll["by_level_code"].items())],
        [t("q.method_lines", lang), ", ".join(f"{k} {v}" for k, v in roll["methods_lines"].items())
         + f"; {t('q.multi', lang)} {roll['multi_method_lines']}"],
        [t("q.planned", lang), ", ".join(f"{s} {n}" for s, n in roll["planned_per_stage"].items())],
        [t("q.due", lang, at=at), roll["due_by_at"]],
        [t("q.closed", lang, at=at), f"{roll['closed_by_at']} ({roll['closed_by_at_pct']:.1f} %)"],
        [t("q.rfd", lang), ", ".join(roll["closed_rfd"]) or "-"],
        [t("q.rfw", lang), ", ".join(roll["closed_rfw"]) or "-"],
        [t("q.ops", lang), ", ".join(roll["closed_ops"]) or "-"],
        [t("q.open_due", lang, at=at), ", ".join(roll["open_due"]) or "-"],
        [t("q.iov", lang), ", ".join(roll["open_iov"]) or "-"],
        [t("q.unplanned", lang), ", ".join(roll["unplanned"]) or "-"],
    ]))
    def cell(r, k):
        if k == "compliance" and r[k]:
            return t(f"val.{r[k]}", lang)
        if k == "closeout":
            return t(f"val.{r[k]}", lang)
        if k == "reason":
            return t(f"reason.{r['status']}", lang) + (f" ({r['note']})" if r["note"] else "")
        return r[k]

    res.tables.append(("vcd", [t(f"drd.{k}", lang) for k, _ in vcd.DRD_FIELDS],
                       [[cell(r, k) for k, _ in vcd.DRD_FIELDS] for r in rows]))
    res.checks.append(Check(t("check.evidence", lang), not findings, "; ".join(findings) or t("msg.none", lang)))
    _row(res, f"VCD lines closed by {at}", roll["closed_by_at_pct"], "%", [ln.__dict__ for ln in lines],
         f"{roll['closed_by_at']} of {roll['due_by_at']} lines due by {at}")
    return res


def run_testmatrix(path, evidence, lang: str | None = None) -> Result:
    lines, _ = _vcd_lines(path)
    ev = model.load_evidence(evidence)
    tm = vcd.test_matrix(lines, ev)
    res = Result("testmatrix", t("title.testmatrix", lang), tm)
    res.tables.append(("testmatrix", [t("col.requirement", lang)] + tm["tests"],
                       [[rid] + [cells.get(x, "") for x in tm["tests"]] for rid, cells in tm["rows"].items()]))
    if tm["uncovered"]:
        res.notes.append(t("msg.uncovered", lang, ids=", ".join(tm["uncovered"])))
    return res


# ------------------------------------------------------------------ margins
def _budget_files(path) -> list[Path]:
    p = Path(path)
    files = sorted(p.glob("*.yaml")) if p.is_dir() else [p]
    return [f for f in files if model.file_schema(f) == bud.BUDGET_SCHEMA]


def run_margins(path, eosat1_root=None, policy=None, budget=None, lang: str | None = None, cfg=None) -> Result:
    res = Result("margins", t("title.margins", lang), {"budgets": []})
    for f in _budget_files(path):
        needs_cfg = "eosat1" in f.read_text(encoding="utf-8") or "derive" in f.read_text(encoding="utf-8")
        if needs_cfg and cfg is None:
            cfg = _load_cfg(eosat1_root)
        b = bud.load_budget(f, cfg)
        if budget and b.budget != budget:
            continue
        if policy:
            b.policies = [policy]
        out = bud.evaluate_budget(b)
        res.data["budgets"].append({"file": str(f), "budget": b.budget, "kind": b.kind, "unit": b.unit,
                                    "title": b.title, "results": out})
        u = b.unit
        if b.kind == "allocation":
            rows = [[r["review"], r["phase"], r["policy"], f"{r['cbe']:.3f}", f"{r['mev']:.3f}",
                     f"{r['system_margin_pct']:.0f} %", f"{r['total']:.3f}", f"{r['allocation']:.2f}",
                     f"{r['margin']:+.3f}", f"{r['margin_pct']:+.1f} %"] for r in out]
            res.tables.append((b.budget, [t("col.review", lang), t("col.phase", lang), t("col.policy", lang),
                                          f"CBE ({u})", f"MEV ({u})", t("col.system", lang),
                                          t("col.total", lang, unit=u), t("col.allocation", lang, unit=u),
                                          t("col.margin_u", lang, unit=u), t("col.margin_pct", lang)], rows))
            for r in out:
                _row(res, f"{b.budget} total at {r['review']} ({r['policy']})", r["total"], u,
                     {"file": f.name, "result": r}, f"margin {r['margin_pct']:+.1f} % of {r['allocation']:.2f} {u}")
                res.checks.append(Check(t("check.margin", lang, budget=b.budget, review=r["review"], policy=r["policy"]),
                                        r["passed"], f"{r['margin']:+.3f} {u} ({r['margin_pct']:+.1f} %)"))
        else:
            rows = []
            for r in out:
                extra = ""
                if "thresholds" in r:
                    extra = ", ".join(f"{ph} >{v['min_pct']:.0f} %: {t('val.met' if v['met'] else 'val.not_met', lang)}"
                                      for ph, v in r["thresholds"].items())
                if "zero_margin_factor" in r:
                    extra += "; ".join(t("msg.zero_factor", lang, f=f"{v:.2f}", line=k)
                                       for k, v in r["zero_margin_factor"].items())
                if "remaining_before_reserve" in r:
                    extra += "; " + t("msg.reserve", lang, left=f"{r['remaining_before_reserve']:.2f}",
                                      reserve=f"{r['reserve']:.2f}", unit=u)
                rows.append([r["review"], r["phase"], r["policy"], f"{r['capability']:.2f}", f"{r['demand']:.2f}",
                             f"{r['required']:.2f}", f"{r['margin']:+.2f}", f"{r['margin_pct_of_required']:+.1f} %",
                             f"{r['margin_vs_capability_pct']:.1f} %", extra or "-"])
                _row(res, f"{b.budget} required at {r['review']} ({r['policy']})", r["required"], u,
                     {"file": f.name, "result": r}, f"capability {r['capability']:.2f} {u}, margin {r['margin']:+.2f} {u}")
                key = "check.threshold" if "thresholds" in r else "check.margin"
                res.checks.append(Check(t(key, lang, budget=b.budget, review=r["review"], policy=r["policy"]),
                                        r["passed"], f"{r['margin']:+.2f} {u}; (C - D)/C = {r['margin_vs_capability_pct']:.1f} %"))
            res.tables.append((b.budget, [t("col.review", lang), t("col.phase", lang), t("col.policy", lang),
                                          t("col.capability", lang, unit=u), t("col.demand", lang, unit=u),
                                          t("col.required", lang, unit=u), t("col.margin_u", lang, unit=u),
                                          t("col.margin_req", lang), t("col.margin_cap", lang),
                                          t("col.notes", lang)], rows))
    if not res.data["budgets"]:
        raise bud.BudgetError(f"{path}: no budget file (schema {bud.BUDGET_SCHEMA})")
    return res


def run_history(path, budget: str = "mass", eosat1_root=None, lang: str | None = None, out_dir=None,
                plot: bool = False) -> Result:
    m = run_margins(path, eosat1_root, budget=budget, lang=lang)
    res = Result("history", t("title.history", lang, budget=budget), {"budgets": []})
    for b in m.data["budgets"]:
        hist = bud.history_rows(b["results"])
        res.data["budgets"].append({"file": b["file"], "history": hist})
        res.tables.append((b["budget"], [t("col.review", lang), t("col.phase", lang), t("col.policy", lang),
                                         t("col.margin_pct", lang), t("col.system", lang)],
                           [[h["review"], h["phase"], h["policy"], f"{h['margin_pct']:+.1f} %",
                             f"{h['required_pct']:.0f} %" if h["required_pct"] is not None else "-"] for h in hist]))
        if plot and out_dir:
            from c2o_core import eosat1
            cfg = None
            txt = Path(b["file"]).read_text(encoding="utf-8")
            if "eosat1" in txt or "derive" in txt:
                cfg = _load_cfg(eosat1_root)
            bb = bud.load_budget(b["file"], cfg)
            fig = bud.plot_history(bb, b["results"], Path(out_dir), lang)
            res.notes.append(t("msg.figure", lang, path=fig))
    res.checks = m.checks
    return res


# ------------------------------------------------------------------ dispatch
def run_case(path, eosat1_root=None, lang: str | None = None) -> Result:
    s = model.file_schema(path)
    if s == model.REQ_SCHEMA:
        return run_check(path, lang=lang)
    if s == model.VCD_SCHEMA:
        return run_vcd(path, lang=lang)
    if s == bud.BUDGET_SCHEMA:
        return run_margins(path, eosat1_root, lang=lang)
    raise model.SchemaError(f"{path}: schema {s!r} is not a se_trace case")


__all__ = ["Result", "Check", "run_check", "run_rtm", "run_trace", "run_vcd", "run_testmatrix", "run_margins",
           "run_history", "run_case", "exchange"]

"""YAML case files -> documents, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.ait_kit.procedure/1`` one operations card -> AIT test procedure
* ``c2o.ait_kit.coverage/1``  a set of cards -> ground-test coverage and duration
* ``c2o.ait_kit.report/1``    procedure case + as-run file -> test report
* ``c2o.ait_kit.ncr_log/1``   NCR log -> NCR forms and completeness checks
* ``c2o.ait_kit.asrun/1``     as-run record (input to a report case, see :mod:`report`)

Times are strings with units (``"60 min"``); counts are bare integers. Paths in a
case are relative to the case file; a card may also be given relative to the
EOSAT-1 ``procedures/`` directory.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import TOOL, __version__
from . import card as _card, catalog as _catalog, coverage as _cov, ncr as _ncr, render
from . import report as _report
from ._core import casefile, i18n, numbers, units
from .procedure import TestProcedure, build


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
    documents: dict[str, str] = field(default_factory=dict)    # file name -> text
    markdown: str = ""
    objects: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


def _read(path: Path) -> dict:
    doc = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _load(path, schema: str, allowed: set[str]) -> tuple[dict, Path]:
    path = Path(path)
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note"})
    except casefile.CaseError as e:
        raise CaseError(str(e)) from e
    return doc, path.parent


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


def _minutes(x, key: str) -> float:
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        raise CaseError(f"{key}: give a unit (for example \"{x} min\")")
    return units.parse(x, "time") / 60.0


def _catalogue(eosat1_root) -> _catalog.Catalogue:
    return _catalog.load(eosat1_root)


def _card_path(ref, base: Path, cat: _catalog.Catalogue) -> Path:
    p = Path(ref)
    if not p.is_absolute() and (base / p).is_file():
        return base / p
    return _card.find_card(ref, cat.procedures_dir)


# ------------------------------------------------------------------ procedure
PROC_KEYS = {"id", "version", "card", "include_steps", "classification", "stimulus", "grammar",
             "approx_tolerance", "operator_checks", "step_notes", "test_spec", "purpose", "open_issues",
             "documents", "definitions", "requirements", "item_under_test", "setup", "preconditions",
             "gse", "instrumentation", "facility", "conditions", "documentation", "participants",
             "constraints", "abort_criteria", "duration", "checks", "expected"}
HEADER_KEYS = {"test_spec", "purpose", "open_issues", "documents", "definitions", "requirements",
               "item_under_test", "setup", "preconditions", "gse", "instrumentation", "facility",
               "conditions", "documentation", "participants", "constraints", "abort_criteria", "stimulus"}


def build_procedure(path, eosat1_root=None) -> tuple[TestProcedure, dict, Path]:
    case, base = _load(path, "c2o.ait_kit.procedure/1", PROC_KEYS)
    cat = _catalogue(eosat1_root)
    card = _card.load(_card_path(case["card"], base, cat))
    header = {k: case[k] for k in HEADER_KEYS if k in case}
    try:
        proc = build(card, cat, id=case.get("id"), version=str(case.get("version", "1.0")),
                     title=case.get("title"), include_steps=case.get("include_steps"),
                     classification=case.get("classification"), grammar=case.get("grammar", "strict"),
                     approx_tolerance=case.get("approx_tolerance"),
                     operator_checks=case.get("operator_checks", "go_nogo"),
                     step_notes=case.get("step_notes", True), header=header)
    except ValueError as e:
        raise CaseError(f"{path}: {e}") from e
    return proc, case, base


def _expected(res: CaseResult, expected: dict, got: dict, lang=None):
    """``expected:`` block of a case: published numbers the run must reproduce."""
    for key, want in (expected or {}).items():
        if key not in got:
            raise CaseError(f"expected.{key}: unknown quantity; one of {sorted(got)}")
        tol = 0.0
        if isinstance(want, dict):
            tol = float(want.get("tol", 0.0))
            src = want.get("source", "")
            want = want["value"]
        else:
            src = ""
        val = got[key]
        ok = abs(float(val) - float(want)) <= tol if isinstance(want, (int, float)) else val == want
        res.checks.append(Check(i18n.t("ait.chk.expected", lang, name=key),
                                ok, i18n.t("ait.chk.expected_detail", lang, got=f"{val:g}" if isinstance(val, (int, float)) else val,
                                           want=want, tol=f"{tol:g}", src=src)))


def run_procedure(path, eosat1_root=None, lang=None) -> CaseResult:
    proc, case, _ = build_procedure(path, eosat1_root)
    c = proc.counts
    res = CaseResult("procedure", f"{proc.id} v{proc.version}: {proc.title}", {})
    dur = None
    if case.get("duration"):
        d = case["duration"]
        unknown = set(d) - {"setup", "per_tc", "per_verify", "classes"}
        if unknown:
            raise CaseError(f"duration: unknown keys {sorted(unknown)}")
        sm, tm, vm = (_minutes(d.get("setup", "60 min"), "duration.setup"),
                      _minutes(d.get("per_tc", "1 min"), "duration.per_tc"),
                      _minutes(d.get("per_verify", "0.5 min"), "duration.per_verify"))
        dur = {"hours": _cov.duration_h(c["commands"], c["verify_lines"], sm, tm, vm), "setup_min": sm,
               "tc_min": tm, "verify_min": vm, "label": _cov.ENGINEERING_ESTIMATE}
    res.objects["procedure"] = proc
    res.data = {"id": proc.id, "version": proc.version, "card": proc.card.id,
                "counts": {k: v for k, v in c.items() if k != "verify"},
                "verify_lines": c["verify"], "findings": [f.as_dict() for f in proc.findings],
                "database": proc.provenance}
    if dur:
        res.data["duration"] = dur
    inputs = {"card": proc.card.summary(), "options": proc.options, "db": proc.provenance}
    T = lambda k, **kw: i18n.t("ait." + k, lang, **kw)  # noqa: E731
    _row(res.rows, f"{proc.card.id} commands / card GO-NO-GO", f"{c['commands']} / {c['card_gonogo']}", "",
         inputs, "line scan of the card in the tests")
    _row(res.rows, f"{proc.card.id} Verify lines", c["verify_lines"], "", inputs, "sum of convertible and operator")
    _row(res.rows, f"{proc.card.id} Verify lines convertible / operator", f"{c['verify_convertible']} / {c['verify_operator']}",
         "", inputs, f"grammar {proc.options['grammar']}")
    _row(res.rows, f"{proc.id} tlm_check steps", c["tlm_checks"], "", inputs, "a range gives two checks")
    if "verify_by_class" in c:
        v = c["verify_by_class"]
        _row(res.rows, f"{proc.card.id} verifications G / S / O", f"{v['G']} / {v['S']} / {v['O']}", "", inputs,
             "sum = Verify lines", kind="estimated", basis="classification is an engineering judgement")
    if dur:
        _row(res.rows, f"{proc.id} duration", round(dur["hours"], 3), "h", inputs,
             "(setup + n_tc t_tc + n_verify t_verify)/60", kind="estimated",
             basis=f"{_cov.ENGINEERING_ESTIMATE}: unit times {dur['setup_min']:g}/{dur['tc_min']:g}/{dur['verify_min']:g} min")
    res.checks.append(Check(T("chk.schema"), not any(f.code == "SCHEMA" for f in proc.findings),
                            T("chk.schema_detail", n=c["canonical_steps"])))
    res.checks.append(Check(T("chk.catalogue"), not proc.errors,
                            T("chk.catalogue_detail", e=c["errors"], w=c["warnings"])))
    chk = case.get("checks") or {}
    unknown = set(chk) - {"max_warnings", "max_operator_checks"}
    if unknown:
        raise CaseError(f"checks: unknown keys {sorted(unknown)}")
    if "max_warnings" in chk:
        res.checks.append(Check(T("chk.warnings"), c["warnings"] <= int(chk["max_warnings"]),
                                T("chk.le", got=c["warnings"], lim=chk["max_warnings"])))
    if "max_operator_checks" in chk:
        res.checks.append(Check(T("chk.operator"), c["verify_operator"] <= int(chk["max_operator_checks"]),
                                T("chk.le", got=c["verify_operator"], lim=chk["max_operator_checks"])))
    got = {k: v for k, v in c.items() if isinstance(v, int)}
    if "verify_by_class" in c:
        got.update({f"verify_{k}": n for k, n in c["verify_by_class"].items()})
    if dur:
        got["duration_h"] = dur["hours"]
    _expected(res, case.get("expected"), got, lang)
    res.markdown = render.procedure_md(proc, lang, dur)
    res.documents[f"{proc.id}.md"] = res.markdown
    res.documents[f"{proc.id}.yaml"] = yaml.safe_dump(proc.canonical(), sort_keys=False, allow_unicode=True)
    return res


# ------------------------------------------------------------------ coverage
COV_KEYS = {"cards", "classes", "variants", "duration", "expected", "source"}


def run_coverage(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base = _load(path, "c2o.ait_kit.coverage/1", COV_KEYS)
    cat = _catalogue(eosat1_root)
    covs = []
    for i, e in enumerate(case["cards"]):
        bad = set(e) - {"card", "classification", "id"}
        if bad:
            raise CaseError(f"cards[{i}]: unknown keys {sorted(bad)}")
        crd = _card.load(_card_path(e["card"], base, cat))
        if e.get("id") and e["id"] != crd.id:
            raise CaseError(f"cards[{i}]: file holds {crd.id}, case says {e['id']}")
        try:
            covs.append(_cov.card_coverage(crd, e["classification"]))
        except ValueError as err:
            raise CaseError(str(err)) from err
    tot = _cov.totals(covs)
    res = CaseResult("coverage", case.get("title", "ground-test coverage"), {})
    res.data = {"cards": [c.as_dict() for c in covs], "totals": tot, "variants": []}
    inputs = [c.as_dict() for c in covs]
    for v in case.get("variants", []) or []:
        try:
            out = _cov.variant(covs, v["move"])
        except ValueError as err:
            raise CaseError(str(err)) from err
        out["name"] = v["name"]
        res.data["variants"].append(out)
        _row(res.rows, f"variant '{v['name']}': steps G / S / O",
             f"{out['by_class']['G']['steps']} / {out['by_class']['S']['steps']} / {out['by_class']['O']['steps']}",
             "", [inputs, v], f"{out['moved']} steps moved", kind="estimated", basis="engineering judgement")
    b = tot["by_class"]
    gs_tc, gs_v = b["G"]["tc"] + b["S"]["tc"], b["G"]["verify"] + b["S"]["verify"]
    _row(res.rows, f"{len(covs)} cards: steps, TC, verifications", f"{tot['steps']}, {tot['tc']}, {tot['verify']}",
         "", inputs, "independent line scan in the tests")
    _row(res.rows, "steps G / S / O", f"{b['G']['steps']} / {b['S']['steps']} / {b['O']['steps']}", "", inputs,
         f"shares {tot['share_pct']['G']:.0f} / {tot['share_pct']['S']:.0f} / {tot['share_pct']['O']:.0f} %",
         kind="estimated", basis="classification is an engineering judgement")
    _row(res.rows, "TC / Verify lines in ground-runnable steps (G + S)", f"{gs_tc} / {gs_v}", "", inputs,
         f"orbit-only steps hold {b['O']['tc']} TC, {b['O']['verify']} verifies")
    got = {"steps": tot["steps"], "tc": tot["tc"], "verify": tot["verify"], "gs_tc": gs_tc, "gs_verify": gs_v,
           **{f"steps_{k}": b[k]["steps"] for k in "GSO"}}
    for j, v in enumerate(res.data["variants"]):
        got.update({f"variant{j}_steps_{k}": v["by_class"][k]["steps"] for k in "GSO"})
    if case.get("duration"):
        d = case["duration"]
        unknown = set(d) - {"setup", "per_tc", "per_verify", "classes"}
        if unknown:
            raise CaseError(f"duration: unknown keys {sorted(unknown)}")
        cls = d.get("classes", ["G", "S"])
        ntc = sum(b[k]["tc"] for k in cls)
        nv = sum(b[k]["verify"] for k in cls)
        sm, tm, vm = (_minutes(d.get("setup", "60 min"), "duration.setup"),
                      _minutes(d.get("per_tc", "1 min"), "duration.per_tc"),
                      _minutes(d.get("per_verify", "0.5 min"), "duration.per_verify"))
        h = _cov.duration_h(ntc, nv, sm, tm, vm)
        res.data["duration"] = {"hours": h, "n_tc": ntc, "n_verify": nv, "classes": cls, "setup_min": sm,
                                "tc_min": tm, "verify_min": vm, "label": _cov.ENGINEERING_ESTIMATE,
                                "per_minute_verify_increase_h": nv / 60.0}
        got["duration_h"] = h
        _row(res.rows, "functional test duration", round(h, 3), "h", [ntc, nv, sm, tm, vm],
             "(setup + n_tc t_tc + n_verify t_verify)/60", kind="estimated",
             basis=f"{_cov.ENGINEERING_ESTIMATE}: unit times {sm:g}/{tm:g}/{vm:g} min")
    _expected(res, case.get("expected"), got, lang)
    res.markdown = "\n".join([f"# {res.title}", ""] + render.coverage_md(res.data, lang))
    return res


# ------------------------------------------------------------------ report
REP_KEYS = {"id", "procedure", "asrun", "near_limit_pct", "purpose", "open_issues", "assumptions",
            "constraints", "documents", "definitions", "assessment", "assessments", "judgement",
            "open_items", "analyses", "expected"}


def run_report(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base = _load(path, "c2o.ait_kit.report/1", REP_KEYS)
    proc, _, _ = build_procedure((base / case["procedure"]).resolve(), eosat1_root)
    asrun_path = (base / case["asrun"]).resolve()
    try:
        asrun = _report.check_asrun(_read(asrun_path), str(asrun_path))
    except _report.AsRunError as e:
        raise CaseError(str(e)) from e
    nl = float(case.get("near_limit_pct", 10.0))
    rep = _report.evaluate(proc, asrun, nl, case.get("assessments"))
    rep.id = case.get("id", f"TR-{proc.id}-{asrun['run_id']}")
    rep.title = case.get("title", f"{proc.title}: test report")
    s = rep.summary
    T = lambda k, **kw: i18n.t("ait." + k, lang, **kw)  # noqa: E731
    checks = [
        Check(T("chk.version"), not any(d["kind"] == "version" for d in rep.deviations),
              f"{asrun['procedure'].get('id')} v{asrun['procedure'].get('version')} / {proc.id} v{proc.version}"),
        Check(T("chk.all_recorded"), s["not_run"] == 0, T("chk.n_missing", n=s["not_run"])),
        Check(T("chk.no_fail"), s["fail"] == 0, T("chk.n_fail", n=s["fail"])),
        Check(T("chk.agree"), not any(d["kind"] in ("disagreement", "no_value") for d in rep.deviations),
              T("chk.n_disagree", n=sum(d["kind"] in ("disagreement", "no_value") for d in rep.deviations))),
        Check(T("chk.near_assessed"), s["near_limit_unassessed"] == 0,
              T("chk.near_detail", n=s["near_limit"], u=s["near_limit_unassessed"], pct=f"{nl:g}"))]
    res = CaseResult("report", f"{rep.id}: {rep.title}", {}, checks=checks)
    verdict = "pass" if all(c.passed for c in checks) else "fail" if s["fail"] else "open"
    rep.info = {k: case.get(k) for k in REP_KEYS if k in case}
    rep.info.update(near_limit_pct=nl, verdict=verdict)
    res.objects["report"] = rep
    res.data = {"id": rep.id, "procedure": f"{proc.id} v{proc.version}", "run_id": asrun["run_id"],
                "synthetic": bool(asrun.get("synthetic")), "verdict": verdict, "summary": s,
                "near_limit": rep.near_limit, "deviations": rep.deviations, "requirements": rep.requirements,
                "ncrs": rep.ncrs, "results": [r.as_dict() for r in rep.results]}
    inputs = {"procedure": proc.canonical(), "asrun": asrun}
    kind = "estimated" if asrun.get("synthetic") else "calculated"
    basis = "[ILLUSTRATIVE AS-RUN DATA]" if asrun.get("synthetic") else ""
    _row(res.rows, f"{rep.id} steps pass / fail / not run", f"{s['pass']} / {s['fail']} / {s['not_run']}", "",
         inputs, "re-evaluated from measured values", kind=kind, basis=basis)
    _row(res.rows, f"{rep.id} smallest margin to a limit", round(s["min_margin_pct"], 2), "%", inputs,
         "distance to the nearer bound / band (range) or / |limit|", kind=kind, basis=basis)
    _row(res.rows, f"{rep.id} requirements verified", f"{s['requirements_verified']} / {s['requirements']}", "",
         inputs, "all mapped steps pass", kind=kind, basis=basis)
    got = {k: v for k, v in s.items() if isinstance(v, (int, float))}
    _expected(res, case.get("expected"), got, lang)
    res.markdown = render.report_md(rep, lang)
    res.documents[f"{rep.id}.md"] = res.markdown
    ev = {"schema": "c2o.ait_kit.evidence/1", "report": rep.id, "run_id": asrun["run_id"],
          "procedure": f"{proc.id} v{proc.version}", "synthetic": bool(asrun.get("synthetic")),
          "items": rep.requirements}
    res.documents[f"{rep.id}_vcd_evidence.yaml"] = yaml.safe_dump(ev, sort_keys=False, allow_unicode=True)
    if rep.ncrs:
        log = {"schema": "c2o.ait_kit.ncr_log/1", "project": (asrun.get("item") or {}).get("project", ""),
               "ncrs": [_ncr.template(**n) for n in rep.ncrs]}
        res.documents[f"{rep.id}_ncr_stubs.yaml"] = yaml.safe_dump(log, sort_keys=False, allow_unicode=True)
    return res


# ------------------------------------------------------------------ NCR log
def run_ncr_log(path, eosat1_root=None, lang=None) -> CaseResult:
    doc = _read(Path(path))
    try:
        _ncr.check_log(doc)
    except ValueError as e:
        raise CaseError(f"{path}: {e}") from e
    problems = {r.get("ncr_no"): _ncr.check(r) for r in doc.get("ncrs", [])}
    summ = _ncr.summary(doc)
    res = CaseResult("ncr", doc.get("title") or f"NCR log {doc.get('project', '')}".strip(), {})
    res.data = {"summary": summ, "problems": problems}
    T = lambda k, **kw: i18n.t("ait." + k, lang, **kw)  # noqa: E731
    for no, pr in problems.items():
        res.checks.append(Check(T("chk.ncr_complete", ncr=no), not pr, "; ".join(pr) or T("chk.ok")))
    _row(res.rows, "NCRs open / closed / major", f"{summ['open']} / {summ['closed']} / {summ['major']}", "",
         doc, "count by status and classification")
    res.markdown = render.ncr_md(doc, problems, lang)
    return res


RUNNERS = {"procedure": run_procedure, "coverage": run_coverage, "report": run_report, "ncr_log": run_ncr_log}


def run_case(path, eosat1_root=None, lang=None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(Path(path)).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.ait_kit.{kind}/"):
            return fn(path, eosat1_root, lang)
    raise CaseError(f"{path}: schema {schema!r} is not an ait_kit case")

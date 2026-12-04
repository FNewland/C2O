"""As-run record -> test report (ECSS-E-ST-10-02C Rev.1 Annex C content), NCR stubs and
verification evidence for the VCD.

An as-run file (schema ``c2o.ait_kit.asrun/1``) holds one record per executed
step of a procedure built by :mod:`procedure`::

    run_id: RUN-2026-12-04-01
    procedure: {id: AIT-EPS-001B, version: "1.0"}
    configuration: {database: ..., limit_set: AIT, fsw: ..., mcs: ...}
    item: {model: PFM, serial: "001"}
    start_utc / end_utc / operators / synthetic: true|false / note
    records:
      - {ref: "1.2", status: pass, measured: 30.1, time_utc: ..., by: runner}
    redlines: [{ref, text, signed}]
    deviations: [text]
    anomalies: [{id, ref, text}]

The report re-evaluates every telemetry check from its measured value, so a
recorded status that disagrees with the criterion is caught; computes the
margin of each pass to its limit and lists those within ``near_limit_pct``
(V1 Appendix C.3: within 10 % of a limit the report must say why the margin
is acceptable); refuses a run made against another procedure version (C.2);
raises an NCR stub (ECSS-Q-ST-10-09C Annex A fields) for every failed step; and
gives each mapped requirement a verdict with its evidence for the VCD (T1).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from . import canonical
from .procedure import TestProcedure

STATUSES = ("pass", "fail", "skip", "done")
RECORDED_TYPES = ("command", "tlm_check", "go_nogo", "wait", "branch")
ASRUN_KEYS = {"schema", "run_id", "procedure", "configuration", "item", "start_utc", "end_utc",
              "operators", "synthetic", "note", "records", "redlines", "deviations", "anomalies", "facility"}
RECORD_KEYS = {"ref", "status", "measured", "time_utc", "by", "note", "anomaly"}


class AsRunError(ValueError):
    pass


@dataclass
class StepResult:
    ref: str
    step: dict
    status: str              # pass, fail, skip, done, not_run
    recorded: str | None
    measured: Any = None
    computed: bool | None = None
    margin_pct: float | None = None
    time_utc: str = ""
    by: str = ""
    note: str = ""
    anomaly: str = ""

    def as_dict(self) -> dict:
        return {"ref": self.ref, "type": self.step.get("type"), "step": canonical.describe(self.step),
                "status": self.status, "recorded": self.recorded, "measured": self.measured,
                "computed": self.computed, "margin_pct": self.margin_pct, "time_utc": self.time_utc,
                "by": self.by, "note": self.note, "anomaly": self.anomaly}


@dataclass
class TestReport:
    id: str
    title: str
    procedure: TestProcedure
    asrun: dict
    results: list[StepResult]
    near_limit: list[dict] = field(default_factory=list)
    deviations: list[dict] = field(default_factory=list)
    requirements: list[dict] = field(default_factory=list)
    ncrs: list[dict] = field(default_factory=list)
    summary: dict = field(default_factory=dict)
    info: dict = field(default_factory=dict)


def check_asrun(doc: dict, where: str = "as-run") -> dict:
    if doc.get("schema") != "c2o.ait_kit.asrun/1":
        raise AsRunError(f"{where}: schema must be c2o.ait_kit.asrun/1")
    unknown = set(doc) - ASRUN_KEYS
    if unknown:
        raise AsRunError(f"{where}: unknown keys {sorted(unknown)}")
    for k in ("run_id", "procedure", "records"):
        if k not in doc:
            raise AsRunError(f"{where}: {k} is required")
    seen = set()
    for i, r in enumerate(doc["records"]):
        bad = set(r) - RECORD_KEYS
        if bad:
            raise AsRunError(f"{where}: records[{i}] unknown keys {sorted(bad)}")
        if r.get("status") not in STATUSES:
            raise AsRunError(f"{where}: records[{i}] status must be one of {STATUSES}")
        if str(r.get("ref")) in seen:
            raise AsRunError(f"{where}: step {r.get('ref')} recorded twice")
        seen.add(str(r.get("ref")))
    return doc


def margin_pct(step: dict, measured, pair_value=None) -> float | None:
    """Margin of a passed check to its limit, % (positive inside).

    Range pair (lo/hi of one verify line): distance to the nearer bound over the
    band width. Single bound: distance over |limit| (None when the limit is 0)."""
    try:
        m, v = float(measured), float(step["value"])
    except (TypeError, ValueError, KeyError):
        return None
    op = step.get("condition", "==")
    if op in ("==", "=", "!=", "eq", "ne"):
        return None
    lower = op in (">", ">=", "gt", "ge")
    if pair_value is not None:
        band = abs(float(pair_value) - v)
        if band == 0:
            return None
        return 100.0 * ((m - v) if lower else (v - m)) / band
    if v == 0:
        return None
    return 100.0 * ((m - v) if lower else (v - m)) / abs(v)


def evaluate(proc: TestProcedure, asrun: dict, near_limit_pct: float = 10.0,
             assessments: dict | None = None) -> TestReport:
    """Join the procedure and the as-run record."""
    asrun = check_asrun(asrun)
    recs = {str(r["ref"]): r for r in asrun["records"]}
    known_refs = {s["ref"] for s in proc.steps}
    results: list[StepResult] = []
    deviations: list[dict] = []
    for ref in sorted(set(recs) - known_refs):
        deviations.append({"kind": "unknown_step", "ref": ref,
                           "text": f"as-run record for step {ref}, which the procedure does not contain"})
    pv = str(asrun["procedure"].get("version", ""))
    pid = str(asrun["procedure"].get("id", ""))
    if pid != proc.id or pv != proc.version:
        deviations.append({"kind": "version", "ref": "",
                           "text": f"run made with {pid} v{pv}, report built for {proc.id} v{proc.version}"})
    pairs: dict[str, dict] = {}
    for s in proc.steps:
        if s.get("pair"):
            pairs.setdefault(s["verify_line"], {})[s["pair"]] = s
    for s in proc.steps:
        required = s["type"] in RECORDED_TYPES or s.get("ait") == "action"
        r = recs.get(s["ref"])
        if r is None:
            if required:
                results.append(StepResult(s["ref"], s, "not_run", None))
                deviations.append({"kind": "not_run", "ref": s["ref"],
                                   "text": f"no as-run record for step {s['ref']} ({canonical.describe(s)})"})
            continue
        res = StepResult(s["ref"], s, r["status"], r["status"], r.get("measured"),
                         time_utc=str(r.get("time_utc", "")), by=str(r.get("by", "")),
                         note=str(r.get("note", "")), anomaly=str(r.get("anomaly", "")))
        if s["type"] == "tlm_check" and r.get("measured") is not None and r["status"] in ("pass", "fail"):
            res.computed = canonical.compare(r["measured"], s.get("condition", "=="), s.get("value"))
            if res.computed != (r["status"] == "pass"):
                deviations.append({"kind": "disagreement", "ref": s["ref"],
                                   "text": f"recorded {r['status']} but {s['parameter']} = {r['measured']} "
                                           f"{'meets' if res.computed else 'does not meet'} "
                                           f"{s.get('condition')} {s.get('value')}"})
                res.status = "fail"
            if res.computed:
                other = None
                if s.get("pair"):
                    p = pairs.get(s["verify_line"], {})
                    o = p.get("hi" if s["pair"] == "lo" else "lo")
                    other = o.get("value") if o else None
                res.margin_pct = margin_pct(s, r["measured"], other)
        elif s["type"] == "tlm_check" and r["status"] == "pass" and r.get("measured") is None:
            deviations.append({"kind": "no_value", "ref": s["ref"],
                               "text": f"telemetry check {s['ref']} recorded pass with no measured value"})
        results.append(res)
    near = []
    assessments = assessments or {}
    for res in results:
        if res.margin_pct is not None and 0 <= res.margin_pct < near_limit_pct:
            key = res.ref if res.ref in assessments else res.step.get("parameter")
            near.append({"ref": res.ref, "parameter": res.step.get("parameter"), "measured": res.measured,
                         "limit": res.step.get("value"), "condition": res.step.get("condition"),
                         "unit": res.step.get("unit", ""), "margin_pct": res.margin_pct,
                         "assessment": assessments.get(key, "")})
    for x in asrun.get("redlines", []) or []:
        deviations.append({"kind": "redline", "ref": str(x.get("ref", "")), "text": str(x.get("text", "")),
                           "signed": x.get("signed", [])})
    for x in asrun.get("deviations", []) or []:
        deviations.append({"kind": "recorded", "ref": "", "text": str(x)})
    rep = TestReport(id="", title="", procedure=proc, asrun=asrun, results=results, near_limit=near,
                     deviations=deviations)
    rep.requirements = _requirements(proc, results, asrun)
    rep.ncrs = _ncr_stubs(proc, asrun, results)
    rep.summary = _summary(results, near, deviations, rep.requirements, rep.ncrs)
    return rep


def _requirements(proc: TestProcedure, results: list[StepResult], asrun: dict) -> list[dict]:
    out = []
    for rq in proc.header.get("requirements", []) or []:
        steps = {str(x) for x in rq.get("steps", [])}
        rs = [r for r in results if r.step.get("card_step") in steps and r.step["type"] in RECORDED_TYPES]
        if not rs:
            verdict = "no_evidence"
        elif any(r.status == "fail" for r in rs):
            verdict = "failed"
        elif any(r.status in ("not_run", "skip") for r in rs):
            verdict = "incomplete"
        else:
            verdict = "verified"
        out.append({"requirement": rq["id"], "text": rq.get("text", ""), "method": "T",
                    "card_steps": sorted(steps), "steps_checked": len(rs), "verdict": verdict,
                    "evidence": {"procedure": f"{proc.id} v{proc.version}", "run_id": asrun["run_id"],
                                 "steps": [r.ref for r in rs]}})
    return out


def _ncr_stubs(proc: TestProcedure, asrun: dict, results: list[StepResult]) -> list[dict]:
    item = asrun.get("item") or {}
    out = []
    for n, r in enumerate([x for x in results if x.status == "fail"], 1):
        s = r.step
        want = canonical.describe(s)
        out.append({"ncr_no": f"NCR-{asrun['run_id']}-{n:02d}", "status": "open",
                    "nc_item": " ".join(str(item.get(k, "")) for k in ("name", "model", "serial")).strip(),
                    "procedure_no": f"{proc.id} v{proc.version}, step {r.ref}",
                    "nc_observation": f"{r.time_utc} {asrun.get('facility', '')}".strip(),
                    "activity": f"{proc.title} (run {asrun['run_id']})",
                    "description": f"required: {want}; found: {r.measured if r.measured is not None else r.recorded}"
                                   + (f"; note: {r.note}" if r.note else ""),
                    "initiator": r.by, "failure_report": r.anomaly})
    for a in asrun.get("anomalies", []) or []:
        out.append({"ncr_no": a.get("id", f"NCR-{asrun['run_id']}-A"), "status": "open",
                    "procedure_no": f"{proc.id} v{proc.version}, step {a.get('ref', '')}",
                    "activity": f"{proc.title} (run {asrun['run_id']})", "description": a.get("text", "")})
    return out


def _summary(results, near, deviations, reqs, ncrs) -> dict:
    n = {k: sum(r.status == k for r in results) for k in ("pass", "fail", "skip", "done", "not_run")}
    checks = [r for r in results if r.step["type"] == "tlm_check"]
    margins = [r.margin_pct for r in results if r.margin_pct is not None]
    return {"steps_recorded": len(results) - n["not_run"], "steps_required": len(results), **n,
            "tlm_checks": len(checks), "tlm_checks_passed": sum(r.status == "pass" for r in checks),
            "min_margin_pct": min(margins) if margins else math.nan, "near_limit": len(near),
            "near_limit_unassessed": sum(not x["assessment"] for x in near),
            "deviations": len(deviations), "ncrs": len(ncrs),
            "requirements_verified": sum(r["verdict"] == "verified" for r in reqs),
            "requirements": len(reqs)}

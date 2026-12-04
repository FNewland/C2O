"""Verification control document (VCD), closure roll-up and test matrix.

The VCD content follows ECSS-E-ST-10-02C Annex B, clause B.2.1 item <6> ("verification
control data"): for each requirement the identifier, the text, the traceability between
requirements, the levels and stages of verification, the methods, a link to the verification
plan, references to the documents that demonstrate compliance, the compliance status
(yes / no / partial), the close-out status (open / closed) and the reasons for it
(:data:`DRD_FIELDS`). The roll-up (D2 Chapter 13, Appendix B.3 "VCD roll-up") gives lines by
level and method, planned closure by stage, closure achieved by a chosen review, and the lists
of lines closed with a deviation, a waiver or an operating rule, still open, or left to in-orbit
verification.

Status vocabulary (one per line): ``closed``, ``closed-rfd`` (request for deviation),
``closed-rfw`` (request for waiver), ``closed-ops`` (closed by an operating constraint carried
to the flight operations manual), ``open``, ``open-ncr`` (a nonconformance is open),
``open-iov`` (closes by in-orbit verification at the CRR), ``draft``, ``baselined``.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .model import CLOSED, LEVEL_CODES, STAGES, Evidence, VcdLine

DEFAULT_STAGES = ("SRR", "PDR", "CDR", "QR", "AR", "ORR", "CRR")

#: ECSS-E-ST-10-02C (6 March 2009) Annex B, B.2.1 <6> a. 1 to 10, as column headings.
DRD_FIELDS = (
    ("id", "Requirement identifier"),
    ("text", "Requirement text"),
    ("traceability", "Traceability between requirements"),
    ("level_stage", "Levels and stages of verification"),
    ("methods", "Methods"),
    ("plan_link", "Link to the verification plan"),
    ("documents", "Documents demonstrating compliance"),
    ("compliance", "Status of compliance (yes, no, partial)"),
    ("closeout", "Close-out status (open, closed)"),
    ("reason", "Reasons for the close-out status"),
)

COMPLIANCE = {"closed": "yes", "closed-ops": "partial", "closed-rfd": "no", "closed-rfw": "no"}
REASON = {"closed": "verified", "closed-ops": "closed by an operating constraint",
          "closed-rfd": "closed by a request for deviation", "closed-rfw": "closed by a request for waiver",
          "open": "open", "open-ncr": "a nonconformance is open", "open-iov": "in-orbit verification at the CRR",
          "draft": "not yet baselined", "baselined": "verification not started"}


class VcdError(ValueError):
    pass


def evidence_result(e: Evidence) -> bool | None:
    """``True``/``False`` for pass/fail; ``auto`` reads the referenced result file.

    A C2O tool result (``c2o-<tool> --format json``) carries ``"passed"``; a cached run of a
    ``sim/tools`` program carries ``"exit_status"`` (0 = the tool's own gate passed).
    """
    if e.result == "pass":
        return True
    if e.result == "fail":
        return False
    p = Path(e.document)
    if not p.is_absolute():
        p = Path(e.base) / p
    doc = json.loads(p.read_text(encoding="utf-8"))
    if "passed" in doc:
        return bool(doc["passed"])
    if "exit_status" in doc:
        return doc["exit_status"] == 0
    raise VcdError(f"{e.id}: {p} has neither 'passed' nor 'exit_status'; set result: pass|fail")


def rollup(lines: list[VcdLine], stages=DEFAULT_STAGES, at: str = "AR") -> dict:
    stages = list(stages)
    if at not in stages:
        raise VcdError(f"review {at!r} is not in the stage list {stages}")
    order = {s: i for i, s in enumerate(stages)}
    unplanned = [ln.id for ln in lines if not ln.closes_at]
    for ln in lines:
        if ln.closes_at and ln.closes_at not in order:
            raise VcdError(f"{ln.id}: closes_at {ln.closes_at!r} is not in the stage list {stages}")
    all_lines = lines
    lines = [ln for ln in lines if ln.closes_at]
    n = len(all_lines)
    meth = Counter(m for ln in all_lines for m in ln.method)
    planned = {s: 0 for s in stages}
    ach = {s: 0 for s in stages}
    for ln in lines:
        planned[ln.closes_at] += 1
        if ln.status in CLOSED:
            ach[ln.closes_at] += 1
    cum, c = {}, 0
    for s in stages:
        c += planned[s]
        cum[s] = c
    ach_cum, c = {}, 0
    for s in stages:
        if order[s] <= order[at]:
            c += ach[s]
            ach_cum[s] = c
    due = [ln for ln in lines if order[ln.closes_at] <= order[at]]
    closed_due = [ln for ln in due if ln.status in CLOSED]
    status = Counter(ln.status for ln in all_lines)
    by_level = Counter(ln.level for ln in all_lines)
    return {
        "n": n, "at": at, "stages": stages,
        "by_level": dict(by_level), "by_level_code": {LEVEL_CODES[k]: v for k, v in by_level.items()},
        "methods_lines": {m: meth[m] for m in ("A", "T", "I", "R", "D") if meth[m]},
        "multi_method_lines": sum(1 for ln in all_lines if len(ln.method) > 1),
        "unplanned": unplanned,
        "status": dict(status),
        "planned_per_stage": planned, "planned_cum": cum, "achieved_cum": ach_cum,
        "due_by_at": len(due), "closed_by_at": len(closed_due),
        "closed_by_at_pct": 100.0 * len(closed_due) / len(due) if due else 100.0,
        "closed_rfd": [ln.id for ln in all_lines if ln.status == "closed-rfd"],
        "closed_rfw": [ln.id for ln in all_lines if ln.status == "closed-rfw"],
        "closed_ops": [ln.id for ln in all_lines if ln.status == "closed-ops"],
        "open_ncr": [ln.id for ln in all_lines if ln.status == "open-ncr"],
        "open_iov": [ln.id for ln in all_lines if ln.status == "open-iov"],
        "open_due": [ln.id for ln in due if ln.status not in CLOSED],
        "not_due": [ln.id for ln in lines if order[ln.closes_at] > order[at]],
    }


def drd_rows(lines: list[VcdLine], evidence: list[Evidence] = (), plan_ref: str = "") -> tuple[list[dict], list[str]]:
    """The VCD matrix in the ECSS DRD layout, and consistency findings with the evidence."""
    ev: dict[str, list[Evidence]] = {}
    for e in evidence:
        ev.setdefault(e.requirement, []).append(e)
    ids = {ln.id for ln in lines}
    findings = [f"evidence {e.id} names unknown requirement {e.requirement}" for e in evidence
                if e.requirement not in ids]
    rows = []
    for ln in lines:
        docs, results = [], []
        for e in ev.get(ln.id, []):
            ok = evidence_result(e)
            results.append(ok)
            docs.append(f"{e.id} ({e.kind}{', ' + e.document if e.document else ''}: {'pass' if ok else 'FAIL'})")
        if ln.evidence:
            docs.append(ln.evidence)
        comp = COMPLIANCE.get(ln.status, "")
        if any(r is False for r in results):
            comp = "no"
            if ln.status in CLOSED and ln.status not in ("closed-rfd", "closed-rfw"):
                findings.append(f"{ln.id}: status {ln.status} but evidence fails")
        rows.append({"id": ln.id, "text": ln.text, "traceability": ", ".join(ln.parent),
                     "level_stage": f"{ln.verification_level or ln.level} / {ln.closes_at}",
                     "methods": ",".join(ln.method), "plan_link": plan_ref,
                     "documents": "; ".join(docs), "compliance": comp,
                     "closeout": "closed" if ln.status in CLOSED else "open",
                     "reason": REASON.get(ln.status, ln.status) + (f" ({ln.note})" if ln.note else ""),
                     "status": ln.status, "note": ln.note})
    return rows, findings


def test_matrix(lines: list[VcdLine], evidence: list[Evidence]) -> dict:
    """Requirement x test x model, from evidence records of kind test (or demonstration)."""
    tests: list[str] = []
    cells: dict[str, dict[str, str]] = {}
    for e in evidence:
        if e.kind not in ("test", "demonstration"):
            continue
        name = e.test or e.id
        if name not in tests:
            tests.append(name)
        cells.setdefault(e.requirement, {})[name] = e.model or "x"
    tested = [ln.id for ln in lines if set(ln.method) & {"T", "D"}]
    uncovered = [i for i in tested if i not in cells]
    return {"tests": tests, "rows": {i: cells.get(i, {}) for i in tested}, "uncovered": uncovered}


# --------------------------------------------------------------- SpaceCDF compatibility
SPACECDF_STATUS = {"closed": "passed", "closed-ops": "passed", "closed-rfd": "waived",
                   "closed-rfw": "waived", "open-ncr": "failed"}


def to_spacecdf_items(lines: list[VcdLine]) -> list[dict]:
    """The lines as SpaceCDF verification items (one item per line, first method)."""
    lv = {"mission": "system", "system": "system", "subsystem": "subsystem", "interface": "system",
          "operations": "system", "unit": "unit"}
    return [{"requirement_code": ln.id, "requirement_text": ln.text, "method": (ln.method or ["A"])[0],
             "level": ln.verification_level if ln.verification_level in ("unit", "subsystem", "system", "segment")
             else lv[ln.level], "phase": ln.closes_at,
             "status": SPACECDF_STATUS.get(ln.status, "planned")} for ln in lines]


def spacecdf_closure_pct(lines: list[VcdLine]) -> float:
    """Closure as SpaceCDF's VCD roll-up states it: (passed + waived) / all items."""
    items = to_spacecdf_items(lines)
    return 100.0 * sum(1 for i in items if i["status"] in ("passed", "waived")) / len(items) if items else 0.0

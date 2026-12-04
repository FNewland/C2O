"""Gate criteria, their evaluation against the pack's evidence, and the board outcome.

``c2o.review_pack.gates/1``::

    review: PDR
    source: D1 Table 16.5.2
    outcome_rule: {max_must_fail: 1, fail_needs_disposition: true}
    criteria:
      - {id: PDR-01, question: All requirements allocated, priority: must,
         auto: {check: metric, metric: sr_allocated_pct, pass_at: 100, partial_at: 50}}
      - {id: PDR-03, question: Budgets close with Phase B margin, priority: must,
         auto: {check: budgets_close}, disposition: RFD-001}
      - {id: PDR-04, question: Equipment selected (BOM), priority: must, status: P,
         evidence: BOM with TRL (X-05)}

Status: ``P`` pass, ``PA`` partial, ``F`` fail, ``open`` not yet assessed. A criterion either
carries a status set by the reviewers or an ``auto`` check the pack evaluates:

==================  ==========================================================================
``budgets_close``    every budget evaluated at the review passes its policy
``metric``           a pack metric (``sr_allocated_pct``, ``method_pct``, ``tbx_pct``,
                     ``vcd_closed_pct``...) against ``pass_at`` / ``partial_at``
                     (``direction: higher`` or ``lower``)
``vcd_due_closed``   every VCD line due by the review is closed (partial above ``partial_at`` %)
``no_blocking_risk`` no risk in a blocking band is open without a mitigation or a disposition
``no_open_major``    no open major item of the listed ``types`` (default RID, NCR)
``items_closed``     no open item of the listed ``types``
``no_stale_results`` no stale, unstamped or missing result
==================  ==========================================================================

Outcome (books/D2 §9.2.2 and Worked Example 9A, after D1 §16.6.3): NO GO when more must-pass
criteria fail than ``max_must_fail`` allows, or (with ``fail_needs_disposition``) when a failed
must-pass criterion has no disposition in the change process; GO WITH ACTIONS when a must-pass
criterion fails with a disposition or is partial; GO when every must-pass criterion passes.
NOT READY when a must-pass criterion is still open (the pack is incomplete).

SpaceCDF's ``configs/gate_exit_criteria.yaml`` can be converted with :func:`import_spacecdf`:
criteria keep their ids, questions, priorities and evidence text and start ``open``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .reviews import canonical

GATES_SCHEMA = "c2o.review_pack.gates/1"
GATE_KEYS = {"schema", "review", "title", "source", "note", "outcome_rule", "criteria"}
CRIT_KEYS = {"id", "question", "priority", "status", "auto", "evidence", "disposition", "owner",
             "category", "note", "spacecdf_mode"}
STATUSES = ("P", "PA", "F", "open")
CHECKS = ("budgets_close", "metric", "vcd_due_closed", "no_blocking_risk", "no_open_major",
          "items_closed", "no_stale_results")
AUTO_KEYS = {"check", "metric", "pass_at", "partial_at", "direction", "types"}
DEFAULT_RULE = {"max_must_fail": 1, "fail_needs_disposition": True}


class GateError(ValueError):
    pass


@dataclass
class Criterion:
    id: str
    question: str
    priority: str = "must"
    status: str = "open"
    auto: dict = field(default_factory=dict)
    evidence: str = ""
    disposition: str = ""
    owner: str = ""
    category: str = ""
    note: str = ""


@dataclass
class Gate:
    review: str
    criteria: list[Criterion]
    rule: dict
    title: str = ""
    source: str = ""
    note: str = ""
    path: str = ""


def gate_from_dict(d: dict, where: str = "gates") -> Gate:
    if d.get("schema") != GATES_SCHEMA:
        raise GateError(f"{where}: schema must be {GATES_SCHEMA}")
    bad = set(d) - GATE_KEYS
    if bad:
        raise GateError(f"{where}: unknown keys {sorted(bad)}")
    rule = dict(DEFAULT_RULE)
    r = d.get("outcome_rule") or {}
    bad = set(r) - set(DEFAULT_RULE)
    if bad:
        raise GateError(f"{where}: outcome_rule: unknown keys {sorted(bad)}")
    rule.update(r)
    crits, seen = [], set()
    for i, c in enumerate(d.get("criteria") or []):
        w = f"{where}: criteria[{i}]"
        bad = set(c) - CRIT_KEYS
        if bad:
            raise GateError(f"{w}: unknown keys {sorted(bad)}")
        cid = str(c.get("id", ""))
        if not cid or cid in seen:
            raise GateError(f"{w}: missing or duplicate id {cid!r}")
        seen.add(cid)
        pr = str(c.get("priority", "must"))
        if pr not in ("must", "should"):
            raise GateError(f"{w}: priority must be must or should")
        st = str(c.get("status", "open"))
        if st not in STATUSES:
            raise GateError(f"{w}: status must be one of {STATUSES}")
        auto = dict(c.get("auto") or {})
        if auto:
            bad = set(auto) - AUTO_KEYS
            if bad:
                raise GateError(f"{w}: auto: unknown keys {sorted(bad)}")
            if auto.get("check") not in CHECKS:
                raise GateError(f"{w}: auto.check must be one of {CHECKS}")
            if auto["check"] == "metric" and ("metric" not in auto or "pass_at" not in auto):
                raise GateError(f"{w}: a metric check needs metric and pass_at")
            if "status" in c:
                raise GateError(f"{w}: give status or auto, not both")
        crits.append(Criterion(id=cid, question=str(c.get("question", "")), priority=pr, status=st, auto=auto,
                               evidence=str(c.get("evidence", "")), disposition=str(c.get("disposition", "")),
                               owner=str(c.get("owner", "")), category=str(c.get("category", "")),
                               note=str(c.get("note", ""))))
    return Gate(review=canonical(d.get("review", "")), criteria=crits, rule=rule,
                title=str(d.get("title", "")), source=str(d.get("source", "")), note=str(d.get("note", "")),
                path=where)


def load_gate(path: str | Path) -> Gate:
    path = Path(path)
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        raise GateError(f"{path}: a gate file is a mapping")
    return gate_from_dict(d, str(path))


# ------------------------------------------------------------------ evaluation
def _metric(value, auto: dict) -> str:
    if value is None:
        return "open"
    hi = auto.get("direction", "higher") == "higher"
    pa = auto.get("pass_at")
    pt = auto.get("partial_at")
    ok = value >= pa if hi else value <= pa
    if ok:
        return "P"
    if pt is not None and (value >= pt if hi else value <= pt):
        return "PA"
    return "F"


def evaluate_criterion(c: Criterion, ctx: dict) -> tuple[str, str]:
    """(status, evidence text) of one criterion given the pack context.

    ``ctx`` keys (each may be missing): ``budget_checks`` [(name, passed, detail)], ``metrics``
    {name: value}, ``vcd`` (se_trace roll-up), ``risks`` (risks.assess), ``items`` (ItemSet),
    ``review``, ``stale`` (stale rows).
    """
    if not c.auto:
        return c.status, c.evidence
    from ._core import i18n
    lang = ctx.get("lang")

    def T(key, **kw):
        return i18n.t(f"review_pack.auto.{key}", lang, **kw)
    a, kind = c.auto, c.auto["check"]
    if kind == "budgets_close":
        bc = ctx.get("budget_checks")
        if not bc:
            return "open", T("no_budget")
        fails = [n for n, ok, _ in bc if not ok]
        detail = "; ".join(d for _, _, d in bc)
        return ("F" if fails else "P"), detail
    if kind == "metric":
        v = (ctx.get("metrics") or {}).get(a["metric"])
        st = _metric(v, a)
        return st, (T("metric", metric=a["metric"], v=f"{v:.4g}") if isinstance(v, (int, float))
                    else T("metric_na", metric=a["metric"]))
    if kind == "vcd_due_closed":
        v = ctx.get("vcd")
        if not v:
            return "open", T("no_vcd")
        pct = v["closed_by_at_pct"]
        st = _metric(pct, {"pass_at": 100.0, "partial_at": a.get("partial_at")})
        return st, T("vcd", closed=v["closed_by_at"], due=v["due_by_at"], at=v["at"], pct=f"{pct:.1f}")
    if kind == "no_blocking_risk":
        r = ctx.get("risks")
        if not r:
            return "open", T("no_risks")
        bl = r["blocking"]
        top = [x for x in r["rows"] if x["band"] in ctx.get("blocking_bands", [])]
        txt = ", ".join(f"{x['id']} {x['band']} ({x['disposition'] or x['mitigation'] or T('no_mitigation')})" for x in top)
        return ("F" if bl else "P"), (txt or T("no_blocking"))
    if kind in ("no_open_major", "items_closed"):
        s = ctx.get("items")
        if s is None:
            return "open", T("no_items")
        from .items import open_items
        types = tuple(a.get("types") or (("RID", "NCR") if kind == "no_open_major" else ("RID", "action")))
        opn = open_items(s, ctx.get("review"), types)
        if kind == "no_open_major":
            opn = [i for i in opn if i.severity == "major"]
        ids = [i.id for i in opn]
        from .items import tally_summary
        for tl in s.tallies:
            if tl.type in types:
                d = tally_summary(tl, ctx.get("review"))
                k = "open_major_at_review" if kind == "no_open_major" else "open_at_review"
                if d.get(k):
                    ids.append(T("tally_major" if kind == "no_open_major" else "tally", n=d[k], type=tl.type,
                                 at=d["counted_at"]))
        return ("F" if ids else "P"), (", ".join(ids) or T("none_open"))
    if kind == "no_stale_results":
        st = ctx.get("stale")
        if st is None:
            return "open", T("no_manifest")
        bad = [r for r in st if r["status"] not in ("current", "ci")]
        return ("F" if bad else "P"), (", ".join(f"{r['id']} {r['status']}" for r in bad) or T("all_current"))
    raise GateError(f"unknown check {kind}")  # pragma: no cover


def outcome(rows: list[dict], rule: dict) -> dict:
    """Board outcome from the evaluated criteria rows (D2 §9.2.2, Worked Example 9A)."""
    must = [r for r in rows if r["priority"] == "must"]
    fail = [r for r in must if r["status"] == "F"]
    part = [r for r in must if r["status"] == "PA"]
    opn = [r for r in must if r["status"] == "open"]
    undisposed = [r for r in fail if not r.get("disposition")]
    if len(fail) > int(rule["max_must_fail"]) or (rule.get("fail_needs_disposition") and undisposed):
        res = "NO GO"
    elif opn:
        res = "NOT READY"
    elif fail or part:
        res = "GO WITH ACTIONS"
    else:
        res = "GO"
    actions = [r["id"] for r in rows if r["status"] in ("F", "PA")]
    return {"outcome": res, "must": len(must), "must_fail": len(fail), "must_partial": len(part),
            "must_open": len(opn), "fail_without_disposition": [r["id"] for r in undisposed],
            "actions": actions, "ready": bool(must) and all(r["status"] == "P" for r in must)}


def evaluate(gate: Gate, ctx: dict) -> dict:
    rows = []
    for c in gate.criteria:
        st, ev = evaluate_criterion(c, ctx)
        rows.append({"id": c.id, "question": c.question, "priority": c.priority, "status": st,
                     "evidence": ev or c.evidence, "disposition": c.disposition, "owner": c.owner,
                     "auto": c.auto.get("check", "") if c.auto else ""})
    return {"review": gate.review, "rows": rows, **outcome(rows, gate.rule), "rule": dict(gate.rule)}


# ------------------------------------------------------------------ SpaceCDF import
def import_spacecdf(path: str | Path, review: str) -> dict:
    """Gate file content from SpaceCDF's gate_exit_criteria.yaml for one review (MDR ... FRR)."""
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    rv = canonical(review)
    for pid, g in (d.get("phases") or {}).items():
        if str(g.get("gate", "")).upper() == rv:
            crits = []
            for c in g.get("exit_criteria") or []:
                crits.append({"id": str(c["id"]), "question": " ".join(str(c.get("question", "")).split()),
                              "priority": "must" if c.get("priority") == "must_pass" else "should",
                              "status": "open", "evidence": " ".join(str(c.get("evidence", "")).split()),
                              "category": str(c.get("category", "")),
                              "spacecdf_mode": str(c.get("evaluated_by") or c.get("status", "manual"))})
            return {"schema": GATES_SCHEMA, "review": rv, "title": str(g.get("gate_name", rv)),
                    "source": f"SpaceCDF configs/gate_exit_criteria.yaml, phase {pid}",
                    "criteria": crits}
    raise GateError(f"{path}: no gate {rv}")

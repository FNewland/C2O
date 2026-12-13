"""Verification planning and the test plan builder (winter 2027). Under ``/api``.

Entries (``verification_items`` rows with ``origin = "person"``; services/verification_entries.py):

    GET    /requirements/{rid}/verification              entries, offers, roll-up, gaps of one requirement
    POST   /requirements/{rid}/verification              write an entry {method, test_kind, level, stage, activity,
                                                         acceptance_criterion, role, item_model, facility, status,
                                                         evidence_ref, waiver_reason, notes, phase, offer}; with
                                                         ``offer`` (the suggestion it started from) the acceptance or
                                                         the change is logged as a decision
    POST   /requirements/{rid}/verification/none         {reason}: "cannot be verified as written" (a requirement problem)
    POST   /requirements/{rid}/verification/decline      {reason?}: the offer is discarded (logged)
    PATCH  /verification-entries/{id}                    edit (a campaign holding it needs its roles' agreement again)
    DELETE /verification-entries/{id}

Matrix:

    GET    /studies/{sid}/verification/matrix            ?level=&role=&method=&stage=&gaps=1 rows + summary
    GET    /studies/{sid}/verification/summary           counts, per element and per role (guide, coverage, PDR)
    GET    /studies/{sid}/verification/export            ?fmt=csv|pdf|se_trace&lang=en|fr

Test plan (campaigns are ``ait_tests`` rows; services/campaigns.py, services/test_plan_store.py):

    GET    /studies/{sid}/test-plan                      campaigns, entries in none, model philosophy, order problems
    POST   /studies/{sid}/test-plan/propose              group the entries that are in no campaign
    POST   /studies/{sid}/test-plan/campaigns            {name, family, kind, level, stage, model, ...}
    PATCH  /test-plan/campaigns/{cid}                    {name, name_fr, owner_role, facility, model, stage, level,
                                                         depends_on, plan: {objectives, setup, success, risks, duration_wd}}
    DELETE /test-plan/campaigns/{cid}
    POST   /test-plan/campaigns/{cid}/entries            {add: [entry ids], remove: [entry ids]}
    POST   /test-plan/campaigns/{cid}/split              {entry_ids, name}
    POST   /studies/{sid}/test-plan/merge                {ids: [cid, cid...], name}
    POST   /test-plan/campaigns/{cid}/agree              the caller's role agrees (logged)
    PUT    /studies/{sid}/test-plan/order                {ids: [cid...]}
    PUT    /studies/{sid}/test-plan/philosophy           {philosophy: protoflight|prototype|hybrid, rationale} (logged)
    GET    /studies/{sid}/test-plan/draft                ?fmt=md|pdf&lang=en|fr  the draft test plan
    GET    /studies/{sid}/test-plan/handoff              ?tool=ait_kit|mfg  procedure skeletons (zip) / AIT schedule

Writes: in a study with roles, a person holding a role (or the instructor); the entry's role is the
caller's active role unless the body names one. Broadcasts ``verification_changed``.
"""
from __future__ import annotations

import io
import logging
import re
import zipfile
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response

from ..db import verification_repo as repo
from ..services import campaigns as cp
from ..services import test_plan_store as tps
from ..services import verification_entries as vf
from ..services import verification_handoff as ho
from ._arcadia_events import broadcast_mutation

logger = logging.getLogger(__name__)
router = APIRouter()

ENTRY_FIELDS = ("method", "test_kind", "level", "stage", "activity", "acceptance_criterion", "role", "item_model",
                "facility", "status", "evidence_ref", "waiver_reason", "notes", "phase")
PHILOSOPHIES = ("protoflight", "prototype", "hybrid")


# ── context ─────────────────────────────────────────────────────────────────

def _study_name(study_id: str) -> str:
    from .studies import get_study_store
    s = get_study_store().get(study_id)
    if s is None:
        raise HTTPException(404, f"Study {study_id} not found")
    return getattr(s, "name", None) or study_id


async def _requirements(study_id: str) -> list[dict]:
    from .requirements import _requirements as store, ensure_requirements_loaded, with_lists
    await ensure_requirements_loaded()
    reqs = [dict(r) for r in store.values() if r.get("study_id") == study_id and r.get("status") != "retired"]
    return await with_lists(study_id, reqs, parents_only=True)       # the matrix reads parents, not objectives


async def _requirement(rid: str) -> dict:
    from .requirements import _requirements as store, ensure_requirements_loaded
    await ensure_requirements_loaded()
    r = store.get(rid)
    if r is None or r.get("status") == "retired":
        raise HTTPException(404, f"Requirement {rid} not found")
    return dict(r)


async def _element_map(study_id: str, reqs: list[dict]) -> dict[str, list[str]]:
    from ..services.vv_closure import _linked_elements
    try:
        from ..db.relation_repo import list_relations_by_study
        rel = await list_relations_by_study(study_id)
    except Exception:  # noqa: BLE001
        rel = []
    return {r["id"]: _linked_elements(r, rel) for r in reqs}


class Who:
    def __init__(self, name: str, role: str, person: Any, ctx: Any) -> None:
        self.name, self.role, self.person, self.ctx = name, role, person, ctx


async def _who(request: Request, study_id: str, *, write: bool = True, req_level: str | None = None) -> Who:
    """The person and role writing. ``req_level``: the level of the requirement an entry belongs to;
    the Customer writes on needs and mission requirements only, as the seat guard rules for the
    requirement routes (seats/guard.py), which cannot see the study on /verification-entries paths."""
    from ..seats.guard import CUSTOMER_LEVELS
    from ..seats.service import seat_ctx
    ctx = await seat_ctx(request, study_id)
    if write and ctx.enabled and not (ctx.held or ctx.instructor):
        raise HTTPException(403, {"code": "no_role", "message": "Join a role to write verification entries"})
    if write and ctx.enabled and not ctx.instructor and req_level is not None and ctx.active_kind == "customer" \
            and req_level not in CUSTOMER_LEVELS:
        raise HTTPException(403, {"code": "customer_requirements_only",
                                  "message": "The Customer writes mission requirements only"})
    name = ctx.person.name or ("instructor" if ctx.instructor else "")
    return Who(name, ctx.active or ("instructor" if ctx.instructor else ""), ctx.person, ctx)


def _role_label(lang: str):
    from ..seats import config as cfg

    def f(key: str) -> str:
        if not key:
            return ""
        lab = cfg.label(key)
        return lab.get(lang) or lab.get("en") or key
    return f


async def _log(study_id: str, who: Who, subject: str, choice: str, rationale: str = "", level: str = "",
               alternatives: list[dict] | None = None) -> None:
    from ..seats import decision_log as dl
    try:
        await dl.add_entry(study_id, person=who.person, seat_id=who.role if who.role != "instructor" else "",
                           kind="verification", subject=subject[:240], choice=choice[:4000], rationale=rationale,
                           level=level, alternatives=alternatives or [])
    except Exception:  # noqa: BLE001 - the entry is written; the log is best effort
        logger.warning("verification decision not logged for %s", study_id, exc_info=True)


async def _broadcast(study_id: str, what: str, ref: str) -> None:
    try:
        await broadcast_mutation(study_id, "verification_changed", what, ref, {})
    except Exception:  # noqa: BLE001
        logger.debug("broadcast failed", exc_info=True)


def _clean(body: dict) -> dict:
    out = {k: body[k] for k in ENTRY_FIELDS if k in body}
    if "method" in out:
        out["method"] = vf.norm_method(out["method"]) if out["method"] else None
        if body.get("method") and out["method"] is None:
            raise HTTPException(422, {"code": "bad_method", "message": "method is one of T, A, R, I"})
    if out.get("level") == "system":
        out["level"] = "spacecraft"
    for k in ("level", "stage", "test_kind", "role", "item_model"):
        if k in out and out[k] == "":
            out[k] = None
    if out.get("method") != "T" and "method" in out:
        out["test_kind"] = None
    for k in ("activity", "acceptance_criterion", "facility", "evidence_ref", "waiver_reason", "notes"):
        if k in out:
            out[k] = str(out[k] or "").strip()
    return out


def _check_status(e: dict) -> dict:
    st = e.get("status") or "planned"
    if st in ("planned", "defined"):
        e["status"] = "defined" if vf.entry_complete(e) else "planned"
    elif st == "passed" and not str(e.get("evidence_ref") or "").strip():
        raise HTTPException(422, {"code": "evidence_required", "message": "Name the evidence before marking it done"})
    elif st == "waived" and not str(e.get("waiver_reason") or "").strip():
        raise HTTPException(422, {"code": "reason_required", "message": "Give the reason for the waiver"})
    if e.get("stage") and not e.get("phase"):
        e["phase"] = vf.STAGE_REVIEW.get(e["stage"])
    return e


def _describe(e: dict, lang: str = "en") -> str:
    parts = [vf.label(vf.METHOD_LABEL, e.get("method"), lang)]
    if e.get("test_kind"):
        parts.append(f"({vf.label(vf.TEST_KIND_LABEL, e['test_kind'], lang)})")
    if e.get("level"):
        parts.append(f"at {vf.label(vf.LEVEL_LABEL, e['level'], lang)} level")
    if e.get("stage"):
        parts.append(f"in {vf.label(vf.STAGE_LABEL, e['stage'], lang)}")
    return " ".join(p for p in parts if p)


# ── the requirement record follows the decided entries ──────────────────────

_REC_LEVEL = {"unit": "unit", "subsystem": "subsystem", "spacecraft": "system", "system": "system", "segment": "segment",
              "in_orbit": "mission"}
_REC_LEVEL_RANK = {"unit": 0, "subsystem": 1, "system": 2, "segment": 3, "mission": 4}
_REC_STAGE = {"qualification": "QR", "acceptance": "AR", "pre_launch": "AR", "in_orbit": "IOV"}


async def _sync_record(rid: str) -> None:
    """Write the person entries' methods, highest level and latest close-out review into the
    requirement's own fields (verification_methods, verification_level, verification_phase), which the
    gate checklist, the verification plan document and the older VCD read. With no entry left, the
    fields are cleared, so nothing a person did not decide stays on the record."""
    from .requirements import update_requirement
    es = [e for e in await repo.list_by_requirement(rid)
          if e.get("origin") == "person" and not e.get("deleted_at") and e.get("method") and e.get("status") != "waived"]
    if es:
        methods = sorted({e["method"] for e in es}, key="TARI".index)
        lvl = max((_REC_LEVEL.get(e.get("level") or "", "system") for e in es), key=lambda x: _REC_LEVEL_RANK[x])
        last = max(es, key=lambda e: vf.STAGE_RANK.get(e.get("stage") or "development", 0))
        phase = _REC_STAGE.get(last.get("stage") or "") or ("PDR" if str(last.get("phase") or "").upper() == "PDR" else "CDR")
        body = {"verification_methods": methods, "verification_method": methods[0], "verification_level": lvl,
                "verification_phase": phase}
    else:
        body = {"verification_methods": None, "verification_method": None, "verification_level": None,
                "verification_phase": None}
    try:
        await update_requirement(rid, body)
    except HTTPException:
        logger.warning("requirement %s record not synced with its verification", rid, exc_info=True)


# ── one requirement ─────────────────────────────────────────────────────────

async def _row(rid: str) -> dict:
    req = await _requirement(rid)
    reqs = await _requirements(req["study_id"])
    # its row reads its own entries and those of the requirements under it (roll-up, gaps)
    sub = {rid, *vf.descendants(rid, vf.children_map(reqs))}
    rows = vf.build_matrix(reqs, await repo.list_by_requirements(req["study_id"], sub), only={rid})
    row = next((r for r in rows if r["id"] == rid), None)
    if row is None:
        raise HTTPException(404, f"Requirement {rid} not found")
    return row


@router.get("/requirements/{rid}/verification")
async def get_requirement_verification(rid: str) -> dict:
    return await _row(rid)


@router.post("/requirements/{rid}/verification", status_code=201)
async def add_entry(rid: str, body: dict[str, Any], request: Request) -> dict:
    req = await _requirement(rid)
    sid = req["study_id"]
    who = await _who(request, sid)
    data = _clean(body)
    if not data.get("method"):
        raise HTTPException(422, {"code": "method_required", "message": "Choose a method, or record why it cannot be verified"})
    data.setdefault("role", who.role if who.role != "instructor" else None)
    data = _check_status(data)
    item = await repo.create_item({**data, "study_id": sid, "requirement_id": rid, "origin": "person",
                                   "edited_by_user": True, "decided_by": who.name, "decided_at": tps.now()})
    offer = body.get("offer") if isinstance(body.get("offer"), dict) else None
    if offer:
        same = all((offer.get(k) or None) == (item.get(k) or None) for k in ("method", "level", "stage"))
        await _log(sid, who, f"Verification of {req.get('code') or rid}",
                   ("Accepted the starting suggestion: " if same else "Changed the starting suggestion to: ") + _describe(item),
                   rationale=str(body.get("rationale") or ""), level=req.get("level") or "",
                   alternatives=[{"name": _describe({**offer, "method": vf.norm_method(offer.get("method"))}),
                                  "summary": "offered by SpaceCDF", "chosen": same}])
    for g in [e for e in await repo.list_by_requirement(rid) if e.get("origin") in (None, "generated")]:
        await repo.soft_delete_item(g["id"])             # a person decided: the generated offer is withdrawn
    await _sync_record(rid)
    await _broadcast(sid, "verification_entry", item["id"])
    return {"entry": item, "row": await _row(rid)}


@router.post("/requirements/{rid}/verification/none", status_code=201)
async def record_not_verifiable(rid: str, body: dict[str, Any], request: Request) -> dict:
    req = await _requirement(rid)
    reason = str(body.get("reason") or "").strip()
    if not reason:
        raise HTTPException(422, {"code": "reason_required", "message": "Say why it cannot be verified as written"})
    who = await _who(request, req["study_id"])
    item = await repo.create_item({"study_id": req["study_id"], "requirement_id": rid, "origin": "person", "method": None,
                                   "status": "waived", "waiver_reason": reason, "edited_by_user": True,
                                   "role": who.role if who.role != "instructor" else None,
                                   "decided_by": who.name, "decided_at": tps.now()})
    await _log(req["study_id"], who, f"Verification of {req.get('code') or rid}",
               "Recorded as not verifiable as written: the requirement needs rewriting", rationale=reason,
               level=req.get("level") or "")
    await _sync_record(rid)
    await _broadcast(req["study_id"], "verification_entry", item["id"])
    return {"entry": item, "row": await _row(rid)}


@router.post("/requirements/{rid}/verification/decline")
async def decline_offer(rid: str, body: dict[str, Any], request: Request) -> dict:
    req = await _requirement(rid)
    who = await _who(request, req["study_id"])
    gone = 0
    for g in [e for e in await repo.list_by_requirement(rid) if e.get("origin") in (None, "generated")]:
        await repo.soft_delete_item(g["id"])
        gone += 1
    await _log(req["study_id"], who, f"Verification of {req.get('code') or rid}",
               "Discarded the starting suggestion", rationale=str(body.get("reason") or ""), level=req.get("level") or "")
    return {"discarded": gone, "row": await _row(rid)}


@router.patch("/verification-entries/{eid}")
async def patch_entry(eid: str, body: dict[str, Any], request: Request) -> dict:
    item = await repo.get_item(eid)
    if item is None or item.get("deleted_at") or item.get("origin") != "person":
        raise HTTPException(404, f"Verification entry {eid} not found")
    req = await _requirement(item["requirement_id"])
    who = await _who(request, item["study_id"], req_level=req.get("level"))
    data = _clean(body)
    merged = _check_status({**item, **data})
    updates = {k: merged.get(k) for k in (*data.keys(), "status", "phase") if k in merged}
    updates["decided_by"], updates["decided_at"] = who.name, tps.now()
    new = await repo.update_item(eid, updates, by_user=True)
    if item.get("campaign_id"):
        await tps.clear_agreements({item["campaign_id"]})
    await _sync_record(item["requirement_id"])
    if data.get("status") == "waived" and item.get("status") != "waived":
        await _log(item["study_id"], who, f"Verification of {req.get('code')}", f"Waived: {_describe(item)}",
                   rationale=merged.get("waiver_reason") or "", level=req.get("level") or "")
    await _broadcast(item["study_id"], "verification_entry", eid)
    return {"entry": new, "row": await _row(item["requirement_id"])}


@router.delete("/verification-entries/{eid}")
async def delete_entry(eid: str, request: Request) -> dict:
    item = await repo.get_item(eid)
    if item is None or item.get("deleted_at") or item.get("origin") != "person":
        raise HTTPException(404, f"Verification entry {eid} not found")
    req = await _requirement(item["requirement_id"])
    await _who(request, item["study_id"], req_level=req.get("level"))
    await repo.soft_delete_item(eid)
    if item.get("campaign_id"):
        await tps.assign([eid], None, item["study_id"])
        await tps.clear_agreements({item["campaign_id"]})
    await _sync_record(item["requirement_id"])
    await _broadcast(item["study_id"], "verification_entry", eid)
    return {"deleted": eid, "row": await _row(item["requirement_id"])}


# ── matrix ──────────────────────────────────────────────────────────────────

async def _matrix(study_id: str) -> tuple[list[dict], list[dict], list[dict]]:
    reqs = await _requirements(study_id)
    entries = await repo.list_by_study(study_id)
    rows = vf.build_matrix(reqs, entries, element_of=await _element_map(study_id, reqs))
    return reqs, entries, rows


@router.get("/studies/{study_id}/verification/matrix")
async def get_matrix(study_id: str, level: str | None = None, role: str | None = None, method: str | None = None,
                     stage: str | None = None, gaps: bool = False) -> dict:
    _study_name(study_id)
    _reqs, _e, rows = await _matrix(study_id)
    cs, _ = await tps.load(study_id)
    shown = vf.filter_rows(rows, level=level, role=role, method=vf.norm_method(method) if method else None,
                           stage=stage, gaps_only=gaps)
    return {"study_id": study_id, "rows": shown, "total": len(rows), "summary": vf.summary(rows),
            "campaigns": {c["id"]: {"code": c["code"], "name": c["name"], "name_fr": c["name_fr"]} for c in cs},
            "gap_text": vf.GAP_TEXT, "gap_severity": vf.GAP_SEVERITY}


async def gate_evidence(study_id: str) -> dict:
    """What the PDR checklist reads (PDR-EC-09, PDR-EC-10; owner ruling 11 Dec 2026): requirements,
    those with a gap that stops the PDR, and the model philosophy decision."""
    _reqs, _e, rows = await _matrix(study_id)
    stop = [r["code"] for r in rows if any(vf.GAP_SEVERITY[g] == "alarm" for g in r["gaps"])]
    plan = await tps.get_plan(study_id)
    return {"requirements": len(rows), "stop": stop, "philosophy": plan.get("philosophy"),
            "decided_by": plan.get("decided_by")}


@router.get("/studies/{study_id}/verification/summary")
async def get_summary(study_id: str) -> dict:
    _study_name(study_id)
    _reqs, _e, rows = await _matrix(study_id)
    per_el: dict[str, dict[str, int]] = {}
    per_role: dict[str, dict[str, int]] = {}
    for r in rows:
        for el in r["element_ids"]:
            d = per_el.setdefault(el, {"requirements": 0, "complete": 0, "defined": 0})
            d["requirements"] += 1
            d["complete"] += int(r["complete"])
            d["defined"] += int(any(e.get("status") in ("defined", "in_progress", "passed") for e in r["entries"]))
        roles = {r.get("owner_role")} | {e.get("role") for e in r["entries"]}
        for ro in filter(None, roles):
            d = per_role.setdefault(ro, {"requirements": 0, "complete": 0, "entries": 0})
            d["requirements"] += 1
            d["complete"] += int(r["complete"])
            d["entries"] += sum(1 for e in r["entries"] if e.get("role") == ro)
    cs, _ = await tps.load(study_id)
    plan = await tps.get_plan(study_id)
    agreed = 0
    for c in cs:
        es = [e for e in _e if e.get("campaign_id") == c["id"] and e.get("origin") == "person"]
        agreed += int(cp.agreement_state(c, es)["complete"])
    return {"study_id": study_id, "summary": vf.summary(rows), "elements": per_el, "roles": per_role,
            "complete_ids": [r["id"] for r in rows if r["complete"]],
            "alarm_ids": [r["id"] for r in rows if any(vf.GAP_SEVERITY[g] == "alarm" for g in r["gaps"])],
            "campaigns": len(cs), "campaigns_agreed": agreed, "philosophy": plan.get("philosophy"),
            "needs_no_path": sum(1 for r in rows if "must_have_no_path" in r["gaps"])}


async def matrix_bytes(study_id: str, fmt: str, lang: str) -> tuple[bytes, str]:
    """The matrix as CSV or PDF (also the review-pack hooks ``verification_matrix``)."""
    name = _study_name(study_id)
    _reqs, _e, rows = await _matrix(study_id)
    cs, _ = await tps.load(study_id)
    cnames = {c["id"]: f"{c['code']} {(c['name_fr'] if lang == 'fr' else c['name'])}" for c in cs}
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "study"
    if fmt == "csv":
        return ho.matrix_csv(rows, cnames, _role_label(lang), lang), f"{slug}_verification_matrix_{lang}.csv"
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return (ho.matrix_pdf(rows, cnames, _role_label(lang), study_name=name, summary=vf.summary(rows), lang=lang,
                          assembled=stamp), f"{slug}_verification_matrix_{lang}.pdf")


@router.get("/studies/{study_id}/verification/export")
async def export_matrix(study_id: str, fmt: str = Query("csv", pattern="^(csv|pdf|se_trace)$"),
                        lang: str = Query("en", pattern="^(en|fr)$")) -> Response:
    if fmt in ("csv", "pdf"):
        data, fname = await matrix_bytes(study_id, fmt, lang)
        return _file(data, fname, "text/csv; charset=utf-8" if fmt == "csv" else "application/pdf")
    name = _study_name(study_id)
    _reqs, _e, rows = await _matrix(study_id)
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "study"
    files = ho.se_trace_files(rows, study_name=name, role_label=_role_label("en"))
    return _file(_zip({f"se_trace/{k}": v for k, v in files.items()}), f"{slug}_se_trace.zip", "application/zip")


def _zip(files: dict[str, str | bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)
    return buf.getvalue()


def _file(data: bytes, filename: str, media: str) -> Response:
    return Response(data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{filename}"'})


# ── test plan ───────────────────────────────────────────────────────────────

async def _test_plan(study_id: str, loaded: tuple[list[dict], list[dict]] | None = None) -> dict:
    cs, entries = loaded if loaded is not None else await tps.load(study_id)
    person = [e for e in entries if e.get("origin") == "person"]
    by_c: dict[str, list[dict]] = {}
    for e in person:
        if e.get("campaign_id"):
            by_c.setdefault(e["campaign_id"], []).append(e)
    for c in cs:
        c["agreement"] = cp.agreement_state(c, by_c.get(c["id"], []))
    flow = cp.flow_order(cs)
    plan = await tps.get_plan(study_id)
    loose = [e for e in person if not e.get("campaign_id") and e.get("method") and e.get("status") != "waived"]
    return {"study_id": study_id, "campaigns": flow, "unassigned": [e["id"] for e in loose],
            "entries": {e["id"]: e for e in person}, "plan": plan, "problems": cp.stage_problems(flow),
            "summary": {"campaigns": len(cs), "agreed": sum(1 for c in cs if c["agreement"]["complete"]),
                        "shared": sum(1 for c in cs if c["agreement"]["shared"]), "entries": len(person),
                        "unassigned": len(loose)}}


async def _after_change(study_id: str, what: str, ref: str) -> dict:
    reqs = await _requirements(study_id)
    loaded = await tps.sync_requirement_codes(study_id, {r["id"]: r.get("code") or r["id"] for r in reqs})
    await _broadcast(study_id, what, ref)
    return await _test_plan(study_id, loaded)


@router.get("/studies/{study_id}/test-plan")
async def get_test_plan(study_id: str) -> dict:
    _study_name(study_id)
    out = await _test_plan(study_id)
    reqs = await _requirements(study_id)
    out["requirements"] = {r["id"]: {"code": r.get("code") or r["id"], "text": r.get("text") or "", "level": r.get("level")}
                           for r in reqs}
    return out


@router.post("/studies/{study_id}/test-plan/propose")
async def propose(study_id: str, request: Request) -> dict:
    _study_name(study_id)
    await _who(request, study_id)
    res = await tps.propose(study_id)
    out = await _after_change(study_id, "test_plan", "propose")
    out["proposed"] = res
    return out


async def _campaign(cid: str) -> dict:
    from ..db._arcadia_common import get_session_factory
    from ..db.models_ait import AitTestRow
    async with get_session_factory()() as s:
        row = await s.get(AitTestRow, cid)
        if row is None:
            raise HTTPException(404, f"Campaign {cid} not found")
        return tps.campaign_dict(row, [])


@router.post("/studies/{study_id}/test-plan/campaigns", status_code=201)
async def create_campaign(study_id: str, body: dict[str, Any], request: Request) -> dict:
    _study_name(study_id)
    await _who(request, study_id)
    if not str(body.get("name") or "").strip():
        raise HTTPException(422, {"code": "name_required", "message": "Name the campaign"})
    cs, _ = await tps.load(study_id)
    cid = await tps.create_campaign(study_id, {**body, "order": max([c["order"] for c in cs] + [0]) + 1})
    if body.get("entry_ids"):
        await tps.assign(list(body["entry_ids"]), cid, study_id)
    out = await _after_change(study_id, "test_plan", cid)
    out["created"] = cid
    return out


@router.patch("/test-plan/campaigns/{cid}")
async def patch_campaign(cid: str, body: dict[str, Any], request: Request) -> dict:
    sid = await _study_of_campaign(cid)
    await _who(request, sid)
    allowed = {k: body[k] for k in ("name", "name_fr", "owner_role", "facility", "model", "stage", "level", "depends_on",
                                    "plan") if k in body}
    if "stage" in allowed and allowed["stage"] not in vf.STAGES:
        raise HTTPException(422, {"code": "bad_stage", "message": f"stage is one of {vf.STAGES}"})
    await tps.update_campaign(cid, allowed)
    return await _after_change(sid, "test_plan", cid)


async def _study_of_campaign(cid: str) -> str:
    from ..db._arcadia_common import get_session_factory
    from ..db.models_ait import AitTestRow
    async with get_session_factory()() as s:
        row = await s.get(AitTestRow, cid)
        if row is None:
            raise HTTPException(404, f"Campaign {cid} not found")
        return row.study_id


@router.delete("/test-plan/campaigns/{cid}")
async def delete_campaign(cid: str, request: Request) -> dict:
    sid = await _study_of_campaign(cid)
    await _who(request, sid)
    await tps.delete_campaign(cid)
    return await _after_change(sid, "test_plan", cid)


@router.post("/test-plan/campaigns/{cid}/entries")
async def move_entries(cid: str, body: dict[str, Any], request: Request) -> dict:
    sid = await _study_of_campaign(cid)
    await _who(request, sid)
    touched = await tps.assign([str(x) for x in body.get("add") or []], cid, sid)
    if body.get("remove"):
        _cs, entries = await tps.load(sid)
        mine = {e["id"] for e in entries if e.get("campaign_id") == cid}
        touched |= await tps.assign([str(x) for x in body.get("remove") or [] if str(x) in mine], None, sid)
    await tps.clear_agreements(touched)
    return await _after_change(sid, "test_plan", cid)


@router.post("/test-plan/campaigns/{cid}/split", status_code=201)
async def split_campaign(cid: str, body: dict[str, Any], request: Request) -> dict:
    sid = await _study_of_campaign(cid)
    await _who(request, sid)
    c = await _campaign(cid)
    ids = [str(x) for x in body.get("entry_ids") or []]
    if not ids:
        raise HTTPException(422, {"code": "entries_required", "message": "Choose the entries that go to the new campaign"})
    cs, _ = await tps.load(sid)
    new = await tps.create_campaign(sid, {"name": str(body.get("name") or f"{c['name']} (2)"), "name_fr": body.get("name_fr"),
                                          "family": c["family"], "kind": c["kind"], "level": c["level"], "stage": c["stage"],
                                          "model": c["model"], "facility": c["facility"], "owner_role": c["owner_role"],
                                          "depends_on": [cid], "order": c["order"]})
    await tps.assign(ids, new, sid)
    # the new campaign comes right after the one it was split from
    ordered = [x["id"] for x in sorted(cs, key=lambda x: x["order"])]
    ordered.insert(ordered.index(cid) + 1 if cid in ordered else len(ordered), new)
    for i, x in enumerate(ordered, start=1):
        await tps.update_campaign(x, {"order": i}, keep_agreements=True)
    await tps.clear_agreements({cid, new})
    out = await _after_change(sid, "test_plan", new)
    out["created"] = new
    return out


@router.post("/studies/{study_id}/test-plan/merge")
async def merge_campaigns(study_id: str, body: dict[str, Any], request: Request) -> dict:
    await _who(request, study_id)
    ids = [str(x) for x in body.get("ids") or []]
    if len(ids) < 2:
        raise HTTPException(422, {"code": "two_needed", "message": "Choose at least two campaigns to merge"})
    keep, rest = ids[0], ids[1:]
    _cs, entries = await tps.load(study_id)
    move = [e["id"] for e in entries if e.get("campaign_id") in rest]
    await tps.assign(move, keep, study_id)
    deps: list[str] = []
    for c in _cs:
        if c["id"] in ids:
            deps += [d for d in c["depends_on"] if d not in ids]
    fields: dict[str, Any] = {"depends_on": list(dict.fromkeys(deps))}
    if body.get("name"):
        fields["name"] = body["name"]
        fields["name_fr"] = body.get("name_fr") or body["name"]
    await tps.update_campaign(keep, fields)
    for c in _cs:                                  # whoever depended on a merged campaign depends on the one kept
        if c["id"] not in ids and any(d in rest for d in c["depends_on"]):
            await tps.update_campaign(c["id"], {"depends_on": list(dict.fromkeys(keep if d in rest else d for d in c["depends_on"]))},
                                      keep_agreements=True)
    for r in rest:
        await tps.delete_campaign(r)
    return await _after_change(study_id, "test_plan", keep)


@router.post("/test-plan/campaigns/{cid}/agree")
async def agree(cid: str, body: dict[str, Any], request: Request) -> dict:
    sid = await _study_of_campaign(cid)
    who = await _who(request, sid)
    plan = await _test_plan(sid)
    c = next(x for x in plan["campaigns"] if x["id"] == cid)
    roles = c["agreement"]["roles"]
    role = who.role if who.ctx.enabled else str(body.get("role") or who.role or "")
    if who.ctx.enabled and role not in roles:
        raise HTTPException(403, {"code": "not_involved", "message": "Only a role with entries in this campaign (or its owner role) agrees to it",
                                  "roles": roles})
    if not role:
        raise HTTPException(422, {"code": "role_required", "message": "Say which role agrees"})
    await tps.set_agreement(cid, role, who.name)
    req_codes = ", ".join(c.get("requirement_codes") or [])
    await _log(sid, who, f"Test campaign {c['code']} {c['name']}", f"{_role_label('en')(role)} agrees to the campaign",
               rationale=str(body.get("note") or "") + (f" Requirements: {req_codes}." if req_codes else ""))
    return await _after_change(sid, "test_plan", cid)


@router.put("/studies/{study_id}/test-plan/order")
async def set_order(study_id: str, body: dict[str, Any], request: Request) -> dict:
    await _who(request, study_id)
    ids = [str(x) for x in body.get("ids") or []]
    cs, _ = await tps.load(study_id)
    known = {c["id"] for c in cs}
    ordered = [i for i in ids if i in known] + [c["id"] for c in cs if c["id"] not in ids]
    for i, x in enumerate(ordered, start=1):
        await tps.update_campaign(x, {"order": i}, keep_agreements=True)
    await tps.set_plan(study_id, data={"order_set": True})
    return await _after_change(study_id, "test_plan", "order")


@router.put("/studies/{study_id}/test-plan/philosophy")
async def set_philosophy(study_id: str, body: dict[str, Any], request: Request) -> dict:
    _study_name(study_id)
    who = await _who(request, study_id)
    ph = str(body.get("philosophy") or "")
    if ph not in PHILOSOPHIES:
        raise HTTPException(422, {"code": "bad_philosophy", "message": f"philosophy is one of {PHILOSOPHIES}"})
    rationale = str(body.get("rationale") or "").strip()
    if not rationale:
        raise HTTPException(422, {"code": "reason_required", "message": "Give the reason for the model philosophy"})
    await tps.set_plan(study_id, philosophy=ph, rationale=rationale, decided_by=who.name,
                       decided_role=who.role or None, decided_at=tps.now())
    await _log(study_id, who, "Model philosophy", cp.PHILOSOPHY[ph]["en"], rationale=rationale, level="system",
               alternatives=[{"name": p, "summary": cp.PHILOSOPHY[p]["en"][:300], "chosen": p == ph} for p in PHILOSOPHIES])
    return await _after_change(study_id, "test_plan", "philosophy")


async def draft_bytes(study_id: str, fmt: str, lang: str) -> tuple[bytes, str]:
    name = _study_name(study_id)
    _reqs, _e, rows = await _matrix(study_id)
    tp = await _test_plan(study_id)
    entries = list(tp["entries"].values())
    doc = cp.draft_model(study_name=name, campaigns=tp["campaigns"], entries=entries, rows=rows, plan=tp["plan"],
                         role_label=_role_label(lang), lang=lang,
                         assembled=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "study"
    if fmt == "pdf":
        return cp.to_pdf(doc), f"{slug}_test_plan_DRAFT_{lang}.pdf"
    return cp.to_markdown(doc).encode("utf-8"), f"{slug}_test_plan_DRAFT_{lang}.md"


@router.get("/studies/{study_id}/test-plan/draft")
async def get_draft(study_id: str, fmt: str = Query("md", pattern="^(md|pdf)$"),
                    lang: str = Query("en", pattern="^(en|fr)$")) -> Response:
    data, fname = await draft_bytes(study_id, fmt, lang)
    return _file(data, fname, "application/pdf" if fmt == "pdf" else "text/markdown; charset=utf-8")


@router.get("/studies/{study_id}/test-plan/handoff")
async def get_handoff(study_id: str, tool: str = Query(..., pattern="^(ait_kit|mfg)$")) -> Response:
    name = _study_name(study_id)
    _reqs, _e, rows = await _matrix(study_id)
    tp = await _test_plan(study_id)
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "study"
    if tool == "mfg":
        return _file(ho.mfg_schedule(tp["campaigns"], study_name=name).encode("utf-8"), f"{slug}_ait_schedule.yaml",
                     "application/x-yaml")
    files = ho.ait_kit_skeletons(tp["campaigns"], list(tp["entries"].values()), rows, study_name=name,
                                 role_label=_role_label("en"))
    return _file(_zip({f"ait_kit/{k}": v for k, v in files.items()}), f"{slug}_ait_kit_procedures.zip", "application/zip")

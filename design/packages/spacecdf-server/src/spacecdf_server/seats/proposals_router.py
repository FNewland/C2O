"""Proposals API (WP6). Under ``/api``; see ``proposals.py`` for the model.

    GET  /studies/{sid}/team/proposals                  ?status=pending|accepted|rejected|withdrawn|all
                                                        &level=mission…unit|current &role=<key>|mine &mine=1
    POST /studies/{sid}/team/proposals                  {target_type, target, title, rationale,
                                                         evidence: [{label, value, url}], affected_roles: [...], level?}
    POST /studies/{sid}/team/proposals/{id}/comments    {text}          affected roles, owner, Systems, author
    POST /studies/{sid}/team/proposals/{id}/decide      {decision: accept|reject|counter, reason, counter?}
                                                        owning role, Systems or the instructor; the reason is
                                                        required; ``counter`` closes the proposal as countered and
                                                        opens the owner's value as a proposal back to the author's role
    POST /studies/{sid}/team/proposals/{id}/withdraw    the author

``target`` by type:
    parameter    {element_id, field, value, unit?, option_id?, current?}
    requirement  {requirement_id, changes: {text?, …}}  or  {requirement: {text, level, element_id, …}} (new)
    choice       {key: spacecraft_class|orbit_type|launch_option, value}
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from . import config as cfg
from . import decision_log as dl
from . import proposals as pr
from . import roles as rl
from . import store
from .service import SeatCtx, seat_ctx

router = APIRouter()


async def _ctx(request: Request, study_id: str) -> SeatCtx:
    from .router import _study_or_404
    _study_or_404(study_id)
    return await seat_ctx(request, study_id)


async def _broadcast(study_id: str) -> None:
    from .router import broadcast_team
    await broadcast_team(study_id, "pending")


@router.get("/studies/{study_id}/team/proposals")
async def list_proposals(study_id: str, request: Request, status: str = "pending", level: str | None = None,
                         level_mode: str = Query("exact", pattern="^(exact|upto)$"), role: str | None = None,
                         mine: bool = False, source: str = Query("all", pattern="^(all|proposal|edit)$")) -> dict:
    """Proposals and pending edits, filtered by the level in work and the role (WP6)."""
    ctx = await _ctx(request, study_id)
    rows = await store.list_pending(study_id, None if status in ("", "all") else status)
    lv = None
    if level:
        lv = (ctx.state.get("level") or {}).get("current") if level == "current" else rl.norm_level(level)
    seats: list[str] | None = None
    if role:
        r = rl.role_of_seat(ctx.state, ctx.active) if role == "mine" else rl.find_role(ctx.state, role)
        seats = list(r["seats"]) if r else []
    out = []
    for pc in rows:
        if source != "all" and (pc.get("source") or "edit") != source:
            continue
        if mine and pc["by_person"] != ctx.person.id:
            continue
        if lv and not rl.level_matches(pc.get("level") or None, lv, level_mode):
            continue
        if seats is not None and not ({pc["owner_seat"], pc.get("by_seat"), *(pc.get("affected_seats") or [])} & set(seats)):
            continue
        v = pr.view(pc, ctx.state)
        v["can_review"] = pc["status"] == "pending" and pr.may_review(ctx, pc)
        v["can_comment"] = pc["status"] == "pending" and pr.may_comment(ctx, pc)
        out.append(v)
    return {"study_id": study_id, "level": lv, "proposals": out, "count": len(out)}


class EvidenceIn(BaseModel):
    label: str = Field("", max_length=200)
    value: str = Field("", max_length=500)
    url: str = Field("", max_length=500)


class ProposalIn(BaseModel):
    target_type: str = Field(..., pattern="^(parameter|requirement|choice)$")
    target: dict[str, Any] = Field(default_factory=dict)
    title: str = Field(..., min_length=3, max_length=240)
    rationale: str = Field(..., min_length=3, max_length=8000)
    evidence: list[EvidenceIn] = Field(default_factory=list, max_length=20)
    affected_roles: list[str] = Field(default_factory=list, max_length=20)
    level: str = Field("", max_length=16)
    ai_use: str = Field("", max_length=2000)


@router.post("/studies/{study_id}/team/proposals", status_code=201)
async def create_proposal(study_id: str, body: ProposalIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    if ctx.person.anonymous:
        raise HTTPException(401, {"code": "anonymous", "message": "Sign in or enter a name first"})
    if ctx.enabled and not ctx.instructor:
        if not ctx.held:
            raise HTTPException(403, {"code": "no_seat", "message": "Join a role to write a proposal"})
        if ctx.active_kind == "observer":
            raise HTTPException(403, {"code": "observer_read_only", "message": "Observers have read-only access"})
    if ctx.state.get("frozen") and not ctx.instructor:
        raise HTTPException(423, {"code": "study_frozen", "message": "The instructor froze this study"})
    async with store.lock_for(study_id):
        t = pr.build(ctx.state, study_id, body.target_type, body.target)
        affected: list[str] = []
        for key in body.affected_roles:
            r = rl.find_role(ctx.state, key)
            for s in (r["seats"] if r else ([key] if key in cfg.seat_ids() else [])):
                if s not in affected:
                    affected.append(s)
        evidence = [e.model_dump() for e in body.evidence if e.label or e.value or e.url]
        for e in evidence:
            if e["url"] and not e["url"].startswith("https://"):
                e["url"] = ""
        by_seat = ctx.active or ("instructor" if ctx.instructor else "")
        from .changes import change_fields
        fields = change_fields(t["new"]) if t["kind"] in ("element_fields", "element_param") else []
        pc = await store.add_pending({
            "study_id": study_id, "owner_seat": t["owner_seat"], "kind": t["kind"], "element_id": t["element_id"],
            "element_name": t["element_name"], "param_keys": [f"{cfg.owner_prefix(t['owner_seat'])}.{f}" for f in fields],
            "old": t["old"], "new": t["new"], "option_id": t.get("option_id"),
            "by_person": ctx.person.id, "by_name": ctx.person.name, "by_seat": by_seat,
            "source": "proposal", "target_type": body.target_type, "title": body.title.strip(),
            "rationale": body.rationale.strip(), "level": rl.norm_level(body.level) or t.get("level") or
            (ctx.state.get("level") or {}).get("current") or "",
            "affected_seats": affected, "evidence": evidence})
        await store.log_event(study_id, by_seat, ctx.person, "propose", body.title[:200], {
            "pending_id": pc["id"], "kind": pc["kind"], "target_type": body.target_type, "owner_seat": pc["owner_seat"],
            "affected_seats": affected, "level": pc["level"], "element_id": pc["element_id"]})
        await dl.add_entry(study_id, person=ctx.person, seat_id=by_seat, kind="proposal", subject=body.title,
                           choice=_describe(pc), rationale=body.rationale, level=pc["level"], ai_use=body.ai_use,
                           alternatives=[{"name": f"Keep: {_fmt(pc['old'])}"}, {"name": f"Change: {_describe(pc)}", "chosen": True}],
                           links=[{"label": e["label"] or e["value"], "url": e["url"]} for e in evidence if e["url"] or e["label"]],
                           source_ref=f"proposal:{pc['id']}", data={"proposal_id": pc["id"], "status": "pending",
                                                                    "owner_seat": pc["owner_seat"]})
    await _broadcast(study_id)
    return pr.view(pc, ctx.state)


def _fmt(d: dict[str, Any]) -> str:
    d = {k: v for k, v in (d or {}).items() if not k.startswith("_")}
    if not d:
        return "—"
    return ", ".join(f"{k} = {v}" for k, v in d.items())


def _describe(pc: dict[str, Any]) -> str:
    new = dict(pc.get("new") or {})
    if pc["kind"] == "choice":
        from ..services import mission_choices as mc
        return f"{pc['element_name']}: {mc.label(new.get('_key'), new.get('value'))}"
    if pc["kind"] == "element_param":
        return f"{pc['element_name']} · {new.get('_name')} = {new.get('manual_value')}{(' ' + new['unit']) if new.get('unit') else ''}"
    if pc["kind"] == "requirement_new":
        return f"New requirement: {new.get('text', '')[:300]}"
    new.pop("_id", None)
    return f"{pc['element_name']} · {_fmt(new)}"


class CommentIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=4000)


@router.post("/studies/{study_id}/team/proposals/{pc_id}/comments")
async def comment_proposal(study_id: str, pc_id: str, body: CommentIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    pc = await store.get_pending(pc_id)
    if pc is None or pc["study_id"] != study_id:
        raise HTTPException(404, "Proposal not found")
    if not pr.may_comment(ctx, pc):
        raise HTTPException(403, {"code": "not_affected", "message": "The affected roles, the owning role and Systems comment on this proposal"})
    pc = await store.add_comment(pc_id, pr.new_comment(ctx, body.text))
    await store.log_event(study_id, ctx.active or "", ctx.person, "comment", pc.get("title") or pc_id,
                          {"pending_id": pc_id, "text": body.text[:500]})
    await _broadcast(study_id)
    return pr.view(pc, ctx.state)


class DecideIn(BaseModel):
    decision: str = Field(..., pattern="^(accept|reject|counter)$")
    reason: str = Field(..., min_length=3, max_length=4000)
    ai_use: str = Field("", max_length=2000)
    #: ``counter``: the owner's own value, same shape as the proposal's target
    #: (parameter {value}; requirement {changes: {...}}; choice {value})
    counter: dict[str, Any] | None = None


def _counter_target(pc: dict[str, Any], counter: dict[str, Any]) -> dict[str, Any]:
    tt = pc.get("target_type")
    if tt == "parameter":
        field = (pc["new"] or {}).get("_name") or next(iter(k for k in (pc["new"] or {}) if not k.startswith("_")), "")
        return {"element_id": pc["element_id"], "field": field, "value": counter.get("value"),
                "unit": (pc["new"] or {}).get("unit"), "option_id": pc.get("option_id")}
    if tt == "requirement":
        if pc["kind"] == "requirement_new":
            return {"requirement": {**(pc["new"] or {}), **(counter.get("changes") or counter.get("requirement") or {})}}
        return {"requirement_id": pc["element_id"], "changes": counter.get("changes") or {}}
    if tt == "choice":
        return {"key": pc["new"]["_key"], "value": counter.get("value")}
    raise HTTPException(422, {"code": "no_counter", "message": "Only written proposals take a counter-proposal"})


@router.post("/studies/{study_id}/team/proposals/{pc_id}/decide")
async def decide_proposal(study_id: str, pc_id: str, body: DecideIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    async with store.lock_for(study_id):
        pc = await store.get_pending(pc_id)
        if pc is None or pc["study_id"] != study_id:
            raise HTTPException(404, "Proposal not found")
        if pc["status"] != "pending":
            raise HTTPException(409, {"code": "already_reviewed", "message": f"Already {pc['status']}"})
        register_request = pc.get("kind") == "register"
    if register_request:
        # a request for change against a registered parameter follows the register's own rule
        # (owner agrees, Systems decides, instructor override): one code path, the register's
        from ..services import parameter_register as reg
        if body.decision == "counter":
            raise HTTPException(422, {"code": "no_counter", "message": "Raise a new request with your own value"})
        try:
            out = await reg.decide_request(ctx, pc_id, "approve" if body.decision == "accept" else "reject", body.reason)
        except reg.RegisterError as exc:
            raise HTTPException(exc.status, {"code": exc.code, "message": str(exc), **exc.extra}) from exc
        return {**pr.view(out["request"], ctx.state), "applied": out["applied"], "counter": None}
    async with store.lock_for(study_id):
        if not pr.may_review(ctx, pc):
            raise HTTPException(403, {"code": "not_owner", "owner_seat": pc["owner_seat"],
                                      "message": f"Only {cfg.label(pc['owner_seat'])['en']}, Systems or the instructor decide this proposal"})
        seat = pc["owner_seat"] if ctx.holds(pc["owner_seat"]) else next(
            (s for s in pr.REVIEWER_SEATS if ctx.holds(s)), "instructor" if ctx.instructor else (ctx.active or ""))
        applied = None
        counter_pc = None
        if body.decision == "counter":
            if not body.counter:
                raise HTTPException(422, {"code": "counter_required", "message": "Give your own value with the counter-proposal"})
            t = pr.build(ctx.state, study_id, pc["target_type"], _counter_target(pc, body.counter))
            counter_pc = await store.add_pending({
                "study_id": study_id, "owner_seat": pc["by_seat"] or t["owner_seat"], "kind": t["kind"],
                "element_id": t["element_id"], "element_name": t["element_name"], "param_keys": pc.get("param_keys") or [],
                "old": t["old"], "new": t["new"], "option_id": t.get("option_id"),
                "by_person": ctx.person.id, "by_name": ctx.person.name, "by_seat": seat,
                "source": "proposal", "target_type": pc["target_type"], "title": f"Counter: {pc.get('title') or ''}"[:240],
                "rationale": body.reason, "level": pc.get("level") or t.get("level") or "",
                "affected_seats": list(dict.fromkeys([pc["owner_seat"], *(pc.get("affected_seats") or [])])),
                "evidence": [{"label": "Counter to", "value": pc_id, "url": ""}]})
        if body.decision == "accept":
            applied = await pr.apply(pc)
        status = {"accept": "accepted", "reject": "rejected", "counter": "countered"}[body.decision]
        pc = await store.close_pending(pc_id, status, ctx.person, seat, body.reason)
        await store.log_event(study_id, seat, ctx.person, body.decision, pc.get("title") or pc.get("element_name", ""), {
            "pending_id": pc_id, "element_id": pc.get("element_id"), "by_person": pc.get("by_person"),
            "by_name": pc.get("by_name"), "by_seat": pc.get("by_seat"), "new": pc.get("new"), "old": pc.get("old"),
            "comment": body.reason, "source": "proposal"})
        await dl.add_entry(study_id, person=ctx.person, seat_id=seat, kind="review",
                           subject=pc.get("title") or pc.get("element_name", ""),
                           choice={"accepted": "Accepted: ", "rejected": "Rejected: ",
                                   "countered": "Counter-proposed: "}[status] + (_describe(counter_pc) if counter_pc else _describe(pc)),
                           alternatives=[{"name": "Accept", "chosen": status == "accepted" or None},
                                         {"name": "Reject", "chosen": status == "rejected" or None},
                                         {"name": "Counter-propose", "chosen": status == "countered" or None}],
                           rationale=body.reason, level=pc.get("level") or "", ai_use=body.ai_use,
                           source_ref=f"review:{pc_id}",
                           data={"proposal_id": pc_id, "proposed_by": pc.get("by_name"), "proposal_rationale": pc.get("rationale"),
                                 "comments": len(pc.get("comments") or []),
                                 "counter_id": counter_pc["id"] if counter_pc else None})
        if pc["kind"] == "choice" and status == "accepted" and isinstance(applied, dict):
            from ..services import mission_choices as mc
            await mc.record_changes(study_id, applied.get("before") or {}, applied.get("after") or {}, person=ctx.person,
                                    seat_id=seat, rationale=body.reason, source=f"proposal:{pc_id}")
    await _broadcast(study_id)
    return {**pr.view(pc, ctx.state), "applied": applied,
            "counter": pr.view(counter_pc, ctx.state) if counter_pc else None}


@router.post("/studies/{study_id}/team/proposals/{pc_id}/withdraw")
async def withdraw_proposal(study_id: str, pc_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    async with store.lock_for(study_id):
        pc = await store.get_pending(pc_id)
        if pc is None or pc["study_id"] != study_id:
            raise HTTPException(404, "Proposal not found")
        if pc["by_person"] != ctx.person.id:
            raise HTTPException(403, {"code": "not_author", "message": "Only the author withdraws a proposal"})
        if pc["status"] != "pending":
            raise HTTPException(409, {"code": "already_reviewed", "message": f"Already {pc['status']}"})
        pc = await store.close_pending(pc_id, "withdrawn", ctx.person, pc["by_seat"], "")
        await store.log_event(study_id, pc["by_seat"], ctx.person, "withdraw", pc.get("title") or pc_id, {"pending_id": pc_id})
    await _broadcast(study_id)
    return pr.view(pc, ctx.state)

"""Roles API (WP6, winter 2027): people in roles, the roster, the level in work. Under ``/api``.

    GET    /studies/{sid}/team/roles                    roles with their people, the roster, rights
    POST   /studies/{sid}/team/roles/assign             {role, person_ids?, people?, mode: add|replace|remove}
    POST   /studies/{sid}/team/roles/assign-all         {role, mode: add|replace}   everyone on the roster
    POST   /studies/{sid}/team/roster                   {people: [{name, email?}]} or {text: "one per line"}
    DELETE /studies/{sid}/team/roster/{person_id}       off the roster and out of every role
    POST   /studies/{sid}/team/settings                 {multi?, self_claim?}
    POST   /studies/{sid}/team/roles/sync               {class_id}   copy the registry's design roles
    POST   /studies/{sid}/team/role/active              {role}       switch my active role (no sign-out)
    GET    /studies/{sid}/team/level                    the level in work {current, by, at, levels}
    PUT    /studies/{sid}/team/level                    {level}

Who assigns: the instructor; stand-alone (no instructor list, no registry) the session owner
(``service.can_assign``). Every change is a seat event (``assign``, ``unassign``, ``roster``,
``level``) with the person who made it, and a ``team_changed`` broadcast.
"""
from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from . import config as cfg
from . import registry as reg
from . import roles as rl
from . import store
from .service import SeatCtx, can_assign, seat_ctx, switch_active, team_view

router = APIRouter()


async def _ctx(request: Request, study_id: str) -> SeatCtx:
    from .router import _study_or_404
    _study_or_404(study_id)
    return await seat_ctx(request, study_id)


def _require_assign(ctx: SeatCtx) -> None:
    if not ctx.enabled:
        raise HTTPException(409, {"code": "no_seats", "message": "This study has no roles (solo study). Choose how many roles first."})
    if not can_assign(ctx):
        raise HTTPException(403, {"code": "assign_not_allowed",
                                  "message": "Only the instructor (or, stand-alone, the session owner) assigns roles"})


def _role_or_404(ctx: SeatCtx, key: str) -> dict[str, Any]:
    r = reg.map_role_key(ctx.state, key)
    if r is None:
        raise HTTPException(404, {"code": "unknown_role", "message": f"Role {key} is not used in this study"})
    return r


async def _broadcast(study_id: str) -> None:
    from .router import broadcast_team
    await broadcast_team(study_id, "roles")


def known_people(study_id: str, state: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The roster plus everyone holding a seat or seen in the study (presence)."""
    out: dict[str, dict[str, Any]] = {pid: dict(p) for pid, p in (state.get("roster") or {}).items()}
    for hs in (state.get("holdings") or {}).values():
        for h in hs:
            out.setdefault(h["person_id"], rl.person_entry(h["person_id"], h.get("name", ""),
                                                           verified=bool(h.get("verified")), source="seen"))
    for pid, d in store.presence(study_id).items():
        out.setdefault(pid, rl.person_entry(pid, d.get("name", ""), verified=bool(d.get("verified")), source="seen"))
    # the listed instructors are not people to put in roles
    from .identity import instructor_emails
    for e in instructor_emails():
        if f"iap:{e}" in out and not (state.get("roster") or {}).get(f"iap:{e}"):
            out.pop(f"iap:{e}", None)
    return out


@router.get("/studies/{study_id}/team/roles")
async def get_roles(study_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    view = team_view(study_id, ctx.state, ctx)
    people = known_people(study_id, ctx.state)
    roster = []
    for pid, p in sorted(people.items(), key=lambda kv: kv[1].get("name", "").lower()):
        roster.append({**p, "roles": rl.roles_of_person(ctx.state, pid),
                       "status": store.holder_status(study_id, {"person_id": pid}) if pid in store.presence(study_id) else "away"})
    return {"study_id": study_id, "enabled": view["enabled"], "preset": view["preset"], "multi": view.get("multi"),
            "self_claim": view.get("self_claim"), "owner": view.get("owner"), "level": view.get("level"),
            "roles": view.get("roles", []), "roster": roster, "can_assign": can_assign(ctx),
            "registry": {**reg.describe(), **(ctx.state.get("registry") or {})}, "me": view.get("me")}


class PersonIn(BaseModel):
    name: str = Field("", max_length=80)
    email: str = Field("", max_length=120)
    id: str = Field("", max_length=200)


class AssignBody(BaseModel):
    role: str
    person_ids: list[str] = Field(default_factory=list)
    people: list[PersonIn] = Field(default_factory=list)
    mode: str = Field("add", pattern="^(add|replace|remove)$")


def _entries(study_id: str, state: dict[str, Any], body_ids: list[str], body_people: list[PersonIn]) -> list[dict[str, Any]]:
    known = known_people(study_id, state)
    out: list[dict[str, Any]] = []
    for pid in body_ids:
        if pid in known:
            out.append(known[pid])
        else:
            raise HTTPException(404, {"code": "unknown_person", "message": f"{pid} is not on the roster"})
    for p in body_people:
        if p.id and p.id in known:
            out.append(known[p.id])
        elif p.name.strip() or p.email.strip():
            out.append(rl.manual_person(p.name.strip(), p.email.strip()))
    seen: set[str] = set()
    return [e for e in out if not (e["id"] in seen or seen.add(e["id"]))]


async def _apply_assign(ctx: SeatCtx, role: dict[str, Any], entries: list[dict[str, Any]], mode: str) -> dict:
    by = "instructor" if ctx.instructor else "owner"
    res = rl.assign(ctx.state, role, entries, mode, by, store.now_iso())
    await store.save_team(ctx.study_id, ctx.state)
    names = {e["id"]: e.get("name", "") for e in entries}
    if res["added"]:
        await store.log_event(ctx.study_id, role["seats"][0], ctx.person, "assign", role["key"],
                              {"role": role["key"], "people": res["added"],
                               "names": [names.get(p, p) for p in res["added"]], "mode": mode})
    if res["removed"]:
        await store.log_event(ctx.study_id, role["seats"][0], ctx.person, "unassign", role["key"],
                              {"role": role["key"], "people": res["removed"], "mode": mode})
    return res


@router.post("/studies/{study_id}/team/roles/assign")
async def post_assign(study_id: str, body: AssignBody, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    async with store.lock_for(study_id):
        role = _role_or_404(ctx, body.role)
        entries = _entries(study_id, ctx.state, body.person_ids, body.people)
        if not entries and body.mode != "replace":
            raise HTTPException(400, {"code": "no_people", "message": "Name at least one person"})
        res = await _apply_assign(ctx, role, entries, body.mode)
    await _broadcast(study_id)
    return {**res, "role": role["key"], "team": team_view(study_id, ctx.state, ctx)}


class AssignAllBody(BaseModel):
    role: str
    mode: str = Field("add", pattern="^(add|replace)$")


@router.post("/studies/{study_id}/team/roles/assign-all")
async def post_assign_all(study_id: str, body: AssignAllBody, request: Request) -> dict:
    """Everyone on the roster (and everyone seen in the study) in one role, in one action
    (week 2: the whole class as Customer). ``replace`` also empties the role of anyone else."""
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    async with store.lock_for(study_id):
        role = _role_or_404(ctx, body.role)
        from .identity import instructor_emails
        lap = ((await store.laptop_instructor()) or {}).get("person_id")
        teachers = {f"iap:{e}" for e in instructor_emails()} | ({lap} if lap else set())
        everyone = [p for p in known_people(study_id, ctx.state).values() if p["id"] not in teachers]
        res = await _apply_assign(ctx, role, everyone, body.mode)
    await _broadcast(study_id)
    return {**res, "role": role["key"], "count": len(everyone), "team": team_view(study_id, ctx.state, ctx)}


class RosterBody(BaseModel):
    people: list[PersonIn] = Field(default_factory=list)
    text: str = Field("", max_length=20000)


_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def parse_roster_text(text: str) -> list[PersonIn]:
    """One person per line: ``Name``, ``Name, name@c2o.live`` or ``Name <name@c2o.live>``."""
    out = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _EMAIL.search(line)
        email = m.group(0) if m else ""
        name = re.sub(r"[<>,;\t]+", " ", line.replace(email, "")).strip() if email else line
        out.append(PersonIn(name=" ".join(name.split())[:80], email=email))
    return out


@router.post("/studies/{study_id}/team/roster")
async def post_roster(study_id: str, body: RosterBody, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    people = list(body.people) + parse_roster_text(body.text)
    if not people:
        raise HTTPException(400, {"code": "no_people", "message": "Name at least one person"})
    async with store.lock_for(study_id):
        added = []
        for p in people:
            if not (p.name.strip() or p.email.strip()):
                continue
            e = rl.roster_add(ctx.state, rl.manual_person(p.name.strip(), p.email.strip()))
            added.append(e["id"])
        await store.save_team(study_id, ctx.state)
        await store.log_event(study_id, "", ctx.person, "roster", f"{len(added)} people", {"people": added})
    await _broadcast(study_id)
    return await get_roles(study_id, request)


@router.delete("/studies/{study_id}/team/roster/{person_id:path}")
async def delete_roster(study_id: str, person_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    async with store.lock_for(study_id):
        (ctx.state.get("roster") or {}).pop(person_id, None)
        for r in rl.roles(ctx.state):
            rl.assign(ctx.state, r, [{"id": person_id}], "remove", "", store.now_iso())
        await store.save_team(study_id, ctx.state)
        await store.log_event(study_id, "", ctx.person, "roster_remove", person_id)
    await _broadcast(study_id)
    return await get_roles(study_id, request)


class SettingsBody(BaseModel):
    multi: bool | None = None
    self_claim: bool | None = None


@router.post("/studies/{study_id}/team/settings")
async def post_settings(study_id: str, body: SettingsBody, request: Request) -> dict:
    """``multi: false`` brings back one person per seat (the 2026 behaviour); a seat with
    several holders keeps its first holder. ``self_claim: false``: roles are assigned only."""
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    async with store.lock_for(study_id):
        if body.multi is not None:
            ctx.state["multi"] = bool(body.multi)
            if not body.multi:
                for sid, hs in (ctx.state.get("holdings") or {}).items():
                    if cfg.is_exclusive(sid) and len(hs) > 1:
                        del hs[1:]
        if body.self_claim is not None:
            ctx.state["self_claim"] = bool(body.self_claim)
        await store.save_team(study_id, ctx.state)
        await store.log_event(study_id, "", ctx.person, "team_settings", "",
                              {"multi": ctx.state.get("multi"), "self_claim": ctx.state.get("self_claim")})
    await _broadcast(study_id)
    return team_view(study_id, ctx.state, ctx)


class SyncBody(BaseModel):
    class_id: str = Field(..., min_length=1, max_length=80)
    mode: str = Field("replace", pattern="^(add|replace)$")


@router.post("/studies/{study_id}/team/roles/sync")
async def post_sync(study_id: str, body: SyncBody, request: Request) -> dict:
    """Copy the registry's design-role assignments of a class into this study (instructor)."""
    ctx = await _ctx(request, study_id)
    if not ctx.instructor:
        raise HTTPException(403, {"code": "instructor_only", "message": "Only the instructor syncs roles from the registry"})
    if not ctx.enabled:
        raise HTTPException(409, {"code": "no_seats", "message": "Choose how many roles first"})
    if not reg.registry_configured():
        raise HTTPException(409, {"code": "no_registry", "message": "No class registry is configured (SPACECDF_REGISTRY_URL)"})
    fwd = {k: v for k, v in request.headers.items() if k.lower() in ("x-goog-authenticated-user-email",
                                                                    "x-goog-iap-jwt-assertion", "cookie")}
    try:
        roster = await reg.class_roster(body.class_id, fwd)
        assignments = await reg.design_roles(body.class_id, fwd)
    except reg.RegistryError as exc:
        raise HTTPException(exc.status if exc.status < 500 else 502, {"code": "registry_error", "message": str(exc)}) from exc
    people = {str(p.get("id")): reg.person_from_registry(p) for p in roster if p.get("id")}
    design = await reg.class_design(body.class_id, fwd)
    unknown_roles: list[str] = []
    unknown_people: list[str] = []
    async with store.lock_for(study_id):
        # the registry's room size wins (CLASS_REGISTRY.md §3.1 design.preset / optional)
        if design.get("preset") and str(design["preset"]) != str(ctx.state.get("preset")):
            from .service import apply_preset
            apply_preset(ctx.state, str(design["preset"]), list(design.get("optional") or []))
        for e in people.values():
            rl.roster_add(ctx.state, e)
        for key, pids in assignments.items():
            role = reg.map_role_key(ctx.state, key)
            if role is None:
                unknown_roles.append(key)
                continue
            entries = []
            for pid in pids:
                if pid in people:
                    entries.append(people[pid])
                else:
                    unknown_people.append(pid)
            await _apply_assign(ctx, role, entries, body.mode)
        ctx.state["registry"] = {"class_id": body.class_id, "synced_at": store.now_iso()}
        ctx.state["self_claim"] = False
        await store.save_team(study_id, ctx.state)
    await _broadcast(study_id)
    return {"class_id": body.class_id, "people": len(people), "roles": len(assignments),
            "unknown_roles": unknown_roles, "unknown_people": sorted(set(unknown_people)),
            "team": team_view(study_id, ctx.state, ctx)}


class RoleBody(BaseModel):
    role: str


@router.post("/studies/{study_id}/team/role/active")
async def post_active_role(study_id: str, body: RoleBody, request: Request) -> dict:
    """Switch to another of my roles without signing out: the role's first seat becomes active."""
    ctx = await _ctx(request, study_id)
    role = _role_or_404(ctx, body.role)
    seat = next((s for s in role["seats"] if s in ctx.held), None)
    if seat is None:
        raise HTTPException(409, {"code": "not_in_role", "message": "You are not in this role"})
    await switch_active(ctx, seat)
    from .router import broadcast_team
    await broadcast_team(study_id, "active")
    return team_view(study_id, ctx.state, ctx)


# ─── level in work ───────────────────────────────────────────────────────────

@router.get("/studies/{study_id}/team/level")
async def get_level(study_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    cur = ctx.state.get("level") or {"current": "mission"}
    return {**cur, "levels": [{"id": lv, "label": rl.LEVEL_LABELS[lv]} for lv in rl.LEVELS],
            "above": rl.level_above(cur.get("current"))}


class LevelBody(BaseModel):
    level: str


@router.put("/studies/{study_id}/team/level")
async def put_level(study_id: str, body: LevelBody, request: Request) -> dict:
    """The level the team works at (mission, segment, system, subsystem, unit). Lists, rules,
    proposals and issues are filtered by it (``?level=``); WP7's task list follows it.
    Who: the instructor, the session owner, the Team leader or Systems; anyone in a solo study."""
    ctx = await _ctx(request, study_id)
    lv = rl.norm_level(body.level)
    if lv is None:
        raise HTTPException(422, {"code": "bad_level", "message": f"level must be one of {', '.join(rl.LEVELS)}"})
    if ctx.enabled and not (ctx.instructor or can_assign(ctx) or ctx.holds("team_leader") or ctx.holds("systems_engineer")):
        raise HTTPException(403, {"code": "lead_only", "message": "Only the instructor, the Team leader or Systems sets the level"})
    async with store.lock_for(study_id):
        prev = (ctx.state.get("level") or {}).get("current")
        ctx.state["level"] = {"current": lv, "by": ctx.person.name, "at": store.now_iso()}
        await store.save_team(study_id, ctx.state)
        await store.log_event(study_id, ctx.active or "", ctx.person, "level", lv, {"from": prev, "to": lv})
    from .router import broadcast_team
    await broadcast_team(study_id, "level")
    return await get_level(study_id, request)


@router.get("/studies/{study_id}/team/scope")
async def get_scope(study_id: str, request: Request) -> dict:
    """What the caller works on now (WP7 drives the task list and the lists from this): the level
    in work, my active role and its seats, and the query to add to each list to scope it."""
    ctx = await _ctx(request, study_id)
    cur = (ctx.state.get("level") or {}).get("current") or "mission"
    role = rl.role_of_seat(ctx.state, ctx.active) if ctx.active else None
    q = f"level={cur}"
    return {"study_id": study_id, "level": cur, "above": rl.level_above(cur),
            "levels": [{"id": lv, "label": rl.LEVEL_LABELS[lv]} for lv in rl.LEVELS],
            "role": role["key"] if role else None, "seats": role["seats"] if role else [],
            "role_label": role["label"] if role else None, "active_seat": ctx.active,
            "seat_level": rl.seat_level(ctx.active),
            "filters": {"elements": f"/api/studies/{study_id}/elements?{q}",
                        "issues": f"/api/studies/{study_id}/open-items?{q}&role=mine",
                        "proposals": f"/api/studies/{study_id}/team/proposals?{q}&role=mine",
                        "rule_proposals": f"/api/studies/{study_id}/design-rules/proposals?{q}",
                        "decision_catalogue": f"/api/logbook/decisions?study_id={study_id}&{q}"
                                              + (f"&seat={ctx.active}" if ctx.active else ""),
                        "decision_log": f"/api/studies/{study_id}/team/decisions?scope=me"}}


# ─── prepared assignments, applied in class (week 2: Customer until about 19:20, then the roles) ──

class PlanBody(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    #: {role_key: [person ids]}; each role listed gets exactly these people when the plan applies
    assignments: dict[str, list[str]] = Field(default_factory=dict)
    #: optional ISO time (with offset) at which it applies by itself; the next heartbeat applies it
    apply_at: str | None = None
    #: also put every listed person into their roles' active seat (they switch without signing out)
    switch_active: bool = True


def _plan_view(p: dict[str, Any]) -> dict[str, Any]:
    return {**p, "people": len({pid for ids in (p.get("assignments") or {}).values() for pid in ids})}


@router.get("/studies/{study_id}/team/roles/plans")
async def list_plans(study_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    return {"plans": [_plan_view(p) for p in (ctx.state.get("plans") or {}).values()]}


@router.post("/studies/{study_id}/team/roles/plans", status_code=201)
async def create_plan(study_id: str, body: PlanBody, request: Request) -> dict:
    """Prepare a set of role assignments in advance; apply it with one press (or at ``apply_at``)."""
    import uuid
    from datetime import datetime
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    for key in body.assignments:
        _role_or_404(ctx, key)
    if body.apply_at:
        try:
            datetime.fromisoformat(body.apply_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise HTTPException(422, {"code": "bad_time", "message": "apply_at must be an ISO time"}) from exc
    pid = uuid.uuid4().hex[:10]
    plan = {"id": pid, "name": body.name, "assignments": body.assignments, "apply_at": body.apply_at,
            "switch_active": body.switch_active, "created_by": ctx.person.name, "created_at": store.now_iso(),
            "applied_at": None}
    async with store.lock_for(study_id):
        ctx.state.setdefault("plans", {})[pid] = plan
        await store.save_team(study_id, ctx.state)
        await store.log_event(study_id, "", ctx.person, "plan", body.name, {"plan_id": pid, "apply_at": body.apply_at})
    return _plan_view(plan)


async def apply_plan(study_id: str, state: dict[str, Any], plan: dict[str, Any], by: Any) -> dict[str, Any]:
    known = known_people(study_id, state)
    out: dict[str, Any] = {"roles": {}, "unknown_people": []}
    for key, ids in (plan.get("assignments") or {}).items():
        role = reg.map_role_key(state, key)
        if role is None:
            continue
        entries = []
        for pid in ids:
            if pid in known:
                entries.append(known[pid])
            else:
                out["unknown_people"].append(pid)
        res = rl.assign(state, role, entries, "replace", "plan", store.now_iso())
        out["roles"][role["key"]] = res
        if plan.get("switch_active", True):
            act = state.setdefault("active", {})
            for e in entries:
                act[e["id"]] = role["seats"][0]
    plan["applied_at"] = store.now_iso()
    await store.save_team(study_id, state)
    await store.log_event(study_id, "", by, "plan_apply", plan.get("name", ""), {"plan_id": plan["id"], **out})
    return out


async def apply_due_plans(study_id: str, state: dict[str, Any]) -> bool:
    """Apply every plan whose ``apply_at`` has passed (called on team reads and heartbeats)."""
    from datetime import datetime, timezone
    due = []
    now = datetime.now(timezone.utc)
    for p in (state.get("plans") or {}).values():
        if p.get("applied_at") or not p.get("apply_at"):
            continue
        try:
            at = datetime.fromisoformat(str(p["apply_at"]).replace("Z", "+00:00"))
        except ValueError:
            continue
        if (at if at.tzinfo else at.replace(tzinfo=timezone.utc)) <= now:
            due.append(p)
    if not due:
        return False
    async with store.lock_for(study_id):
        for p in due:
            if not p.get("applied_at"):
                await apply_plan(study_id, state, p, None)
    from .router import broadcast_team
    await broadcast_team(study_id, "roles")
    return True


@router.post("/studies/{study_id}/team/roles/plans/{plan_id}/apply")
async def post_apply_plan(study_id: str, plan_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    plan = (ctx.state.get("plans") or {}).get(plan_id)
    if plan is None:
        raise HTTPException(404, "Plan not found")
    async with store.lock_for(study_id):
        res = await apply_plan(study_id, ctx.state, plan, ctx.person)
    await _broadcast(study_id)
    return {**res, "plan": _plan_view(plan), "team": team_view(study_id, ctx.state, ctx)}


@router.delete("/studies/{study_id}/team/roles/plans/{plan_id}")
async def delete_plan(study_id: str, plan_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _require_assign(ctx)
    async with store.lock_for(study_id):
        (ctx.state.get("plans") or {}).pop(plan_id, None)
        await store.save_team(study_id, ctx.state)
    return {"ok": True}

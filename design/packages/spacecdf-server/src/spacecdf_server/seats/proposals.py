"""Proposals written by a person (WP6, winter 2027).

The owner found that "Rules & proposals" let a team run the rules and accept or reject what they
proposed, with no way to PROPOSE. Three proposal mechanisms already existed:

* rule proposals (``design_rule_proposals``, Modes › Rules & proposals): made by the rules engine;
* pending changes (``pending_changes``, ruling 5): made when someone edits a parameter another seat
  owns, accepted or rejected by the owning seat;
* change proposals (``change_proposals`` + change control): ECP/CR at baseline level, for the Team leader.

The middle one is the right home for a person's proposal at any level: it already has an owning
seat, a review inbox, apply-on-accept and the audit trail. WP6 adds what a written proposal needs:

``target_type``  ``parameter`` (an element field or parameter), ``requirement`` (change the text or
                 values of a requirement, or a new one) or ``choice`` (spacecraft type, orbit type,
                 launch option)
``title``, ``rationale``, ``evidence`` [{label, value, url}], ``affected_seats`` (the roles asked for
                 comments), ``level`` (mission … unit), ``comments`` [{person, seat, text, at}]

Flow: a person in a role writes it → the affected roles (and anyone in the study) comment → the
owning role, or Systems, or the instructor accepts or rejects it with a reason → an accepted
proposal applies the change through the same code as a direct edit, and both the proposal and the
review land in the decision log (seats/decision_log.py).
"""
from __future__ import annotations

import uuid
from typing import Any

from fastapi import HTTPException

from . import config as cfg
from . import roles as rl
from . import store

TARGETS = ("parameter", "requirement", "choice")
REVIEWER_SEATS = ("systems_engineer",)     # besides the owning seat and the instructor


def _http(status: int, code: str, message: str, **extra: Any) -> HTTPException:
    return HTTPException(status, {"code": code, "message": message, **extra})


def requirement_owner(state: dict[str, Any], req: dict[str, Any]) -> str | None:
    """The role that owns a requirement: its element's owning seat, else by level
    (mission → Team leader, segment and system → Systems)."""
    from ..routers import elements as el_router
    from .service import owner_of_element, used_seats
    el = el_router._elements.get(req.get("element_id") or "")
    if el is not None:
        o = owner_of_element(state, el, el_router._elements)
        if o:
            return o
    lv = rl.norm_level(req.get("level"))
    seat = "team_leader" if lv in (None, "mission") else ("systems_engineer" if lv in ("segment", "system") else None)
    return cfg.resolve_in_study(seat, used_seats(state)) if seat and state.get("enabled") else seat


def build(state: dict[str, Any], study_id: str, target_type: str, target: dict[str, Any]) -> dict[str, Any]:
    """Resolve the target into a pending-change body: kind, owner seat, element, old and new, level."""
    from ..routers import elements as el_router
    from .service import owner_of_element
    if target_type == "parameter":
        el = el_router._elements.get(str(target.get("element_id") or ""))
        if el is None or el.get("study_id") != study_id or el.get("deleted_at"):
            raise _http(404, "element_not_found", "Element not found")
        field = str(target.get("field") or "").strip()
        if not field:
            raise _http(422, "field_required", "Name the parameter or field to change")
        value = target.get("value")
        owner = owner_of_element(state, el, el_router._elements) if state.get("enabled") else \
            cfg.element_owner_seat(el, el_router._elements)
        from ..routers.elements import ElementUpdate
        if field in ElementUpdate.model_fields and field != "version":
            kind, old, new = "element_fields", {field: el.get(field)}, {field: value}
        else:
            kind = "element_param"
            old = {"_name": field, "value": target.get("current")}
            try:
                num = float(value)
            except (TypeError, ValueError) as exc:
                raise _http(422, "number_required", "A parameter proposal needs a number") from exc
            new = {"_name": field, "manual_value": num, "value_switch": "manual",
                   **({"unit": str(target["unit"])[:20]} if target.get("unit") else {})}
        return {"kind": kind, "owner_seat": owner or "systems_engineer", "element_id": el["id"],
                "element_name": el.get("name", ""), "old": old, "new": new,
                "level": rl.element_level(el) or "", "option_id": target.get("option_id")}
    if target_type == "requirement":
        from ..routers import requirements as req_router
        rid = str(target.get("requirement_id") or "")
        changes = {k: v for k, v in (target.get("changes") or {}).items() if k not in ("id", "study_id")}
        if rid:
            req = req_router._requirements.get(rid)
            if req is None or req.get("study_id") != study_id:
                raise _http(404, "requirement_not_found", "Requirement not found")
            if not changes:
                raise _http(422, "changes_required", "Say what changes in the requirement")
            return {"kind": "requirement", "owner_seat": requirement_owner(state, req) or "systems_engineer",
                    "element_id": rid, "element_name": req.get("code") or req.get("text", "")[:60],
                    "old": {k: req.get(k) for k in changes}, "new": {"_id": rid, **changes},
                    "level": rl.norm_level(req.get("level")) or ""}
        new_req = dict(target.get("requirement") or changes)
        if not str(new_req.get("text") or "").strip():
            raise _http(422, "text_required", "A new requirement needs its text")
        new_req["study_id"] = study_id
        return {"kind": "requirement_new", "owner_seat": requirement_owner(state, new_req) or "systems_engineer",
                "element_id": new_req.get("element_id") or "", "element_name": str(new_req.get("code") or "new requirement"),
                "old": {}, "new": new_req, "level": rl.norm_level(new_req.get("level")) or ""}
    if target_type == "choice":
        from ..routers.studies import get_study_store
        from ..services import mission_choices as mc
        key, value = str(target.get("key") or ""), str(target.get("value") or "")
        try:
            mc.validate(key, value)
        except ValueError as exc:
            raise _http(422, "bad_choice", str(exc)) from exc
        study = get_study_store().get(study_id)
        cur = mc.snapshot(study.requirements).get(key) if study else None
        owner = (mc.choice(key) or {}).get("owner_seat")
        if state.get("enabled"):
            from .service import used_seats
            owner = cfg.resolve_in_study(owner, used_seats(state)) or owner
        return {"kind": "choice", "owner_seat": owner or "team_leader", "element_id": "",
                "element_name": (mc.choice(key) or {}).get("label", {}).get("en", key),
                "old": {key: cur}, "new": {"_key": key, "value": value}, "level": "mission"}
    raise _http(422, "bad_target", f"target_type must be one of {', '.join(TARGETS)}")


async def apply(pc: dict[str, Any]) -> Any:
    """Apply an accepted proposal of the WP6 kinds (requirement, new requirement, choice)."""
    if pc["kind"] == "requirement":
        from ..routers import requirements as req_router
        new = dict(pc.get("new") or {})
        rid = new.pop("_id")
        return await req_router.update_requirement(rid, new)
    if pc["kind"] == "requirement_new":
        from ..routers import requirements as req_router
        return await req_router.create_requirement(dict(pc.get("new") or {}))
    if pc["kind"] == "choice":
        from fastapi import HTTPException as _H
        from ..routers.studies import get_study_store
        from ..services import mission_choices as mc
        from ..services.mission_definition import MissionPatch, apply_mission_patch
        study = get_study_store().get(pc["study_id"])
        if study is None:
            raise _H(404, "study gone")
        key, value = pc["new"]["_key"], pc["new"]["value"]
        before = mc.snapshot(study.requirements)
        try:
            changed, warnings = apply_mission_patch(study, MissionPatch(**mc.patch_for(key, value)))
        except ValueError as exc:
            raise _H(422, str(exc)) from exc
        from ..db.study_repo import db_save_study
        if changed:
            try:
                await db_save_study(study)
            except Exception:  # noqa: BLE001
                pass
        if changed:
            from ..routers._arcadia_events import broadcast_mutation
            await broadcast_mutation(pc["study_id"], "mission_updated", "study", pc["study_id"], {"changed": changed})
        return {"changed": changed, "warnings": warnings, "before": before, "after": mc.snapshot(study.requirements)}
    from .changes import apply_pending
    return await apply_pending(pc)


def may_review(ctx: Any, pc: dict[str, Any]) -> bool:
    if pc.get("kind") == "register":
        # a request for change against a registered parameter (services/parameter_register.py):
        # the owning seat agrees, the systems engineer decides, the instructor can override
        from ..services import parameter_register as reg
        return reg.may_decide(ctx)
    return bool(ctx.instructor or ctx.holds(pc["owner_seat"]) or any(ctx.holds(s) for s in REVIEWER_SEATS)
                or not ctx.enabled)


def may_comment(ctx: Any, pc: dict[str, Any]) -> bool:
    if ctx.instructor or not ctx.enabled:
        return True
    if ctx.person.id == pc.get("by_person"):
        return True
    seats = {pc["owner_seat"], *REVIEWER_SEATS, "team_leader", *(pc.get("affected_seats") or [])}
    return any(ctx.holds(s) for s in seats)


def new_comment(ctx: Any, text: str) -> dict[str, Any]:
    return {"id": uuid.uuid4().hex[:10], "at": store.now_iso(), "person_id": ctx.person.id, "name": ctx.person.name,
            "seat": ctx.active or ("instructor" if ctx.instructor else ""), "text": text.strip()[:4000]}


def view(pc: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    out = dict(pc)
    out["owner_label"] = cfg.label(pc["owner_seat"]) if pc.get("owner_seat") else None
    out["owner_role"] = (rl.role_of_seat(state, pc.get("owner_seat")) or {}).get("key")
    out["affected_roles"] = sorted({(rl.role_of_seat(state, s) or {"key": s})["key"] for s in pc.get("affected_seats") or []})
    return out

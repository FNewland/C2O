"""Open-item register (negotiation #5; SE matrix #20). Owner D (3.D4).

Mounted under ``/api``:

* ``GET   /studies/{sid}/open-items?blocks_gate=&exact=&include_closed=``  the joined register
  (``services/open_items.py``): stored items, RIDs and actions, conditional decisions, undecided
  gate trades and change proposals, with the gate each blocks
* ``POST  /studies/{sid}/open-items``                 a new stored item (PI or seat decision, action …)
* ``PATCH /studies/{sid}/open-items/{id}``            update a stored item (close it with a resolution)
* ``POST  /studies/{sid}/open-items/import``          many items in one call (``{"items": [...]}``;
  NUMBERS ``open_decisions`` shape accepted: ``id``, ``owner``, ``question``)

Items that live elsewhere (RIDs, trades, change proposals) are listed with ``editable: false`` and
are changed where they live.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request

from ..services import open_items as oi
from ._lookup import study_or_404

router = APIRouter()


async def _broadcast(study_id: str) -> None:
    from .gates import _broadcast as bc
    await bc(study_id, "study_records_changed", {"kind": "open_items"})


@router.get("/studies/{study_id}/open-items")
async def list_open_items(study_id: str, request: Request, blocks_gate: str | None = Query(None), exact: bool = Query(False),
                          include_closed: bool = Query(False), level: str | None = Query(None),
                          level_mode: str = Query("exact", pattern="^(exact|upto)$"), role: str | None = Query(None)) -> dict:
    """Every open item (``include_closed`` adds the closed ones), filtered by the gate it blocks:
    that gate or an earlier one (``exact``: that gate only). WP6: ``level`` (mission … unit, or
    ``current`` for the team's level in work) and ``role`` (a role key or seat, or ``mine`` for the
    caller's active role) narrow it to what the team works on."""
    study = study_or_404(study_id)
    lv, seats = await _scope(request, study_id, level, role)
    reg = await oi.register(study_id, study, blocks_gate=blocks_gate, exact=exact, include_closed=include_closed,
                            level=lv, level_mode=level_mode, roles=seats)
    return {"study_id": study_id, **reg}


async def _scope(request: Request, study_id: str, level: str | None, role: str | None) -> tuple[str | None, list[str] | None]:
    """``level=current`` and ``role=mine`` resolved against the team document (seats/roles.py)."""
    from ..seats import roles as rl
    from ..seats.service import seat_ctx
    if not level and not role:
        return None, None
    ctx = await seat_ctx(request, study_id)
    lv = None
    if level:
        lv = (ctx.state.get("level") or {}).get("current") if level == "current" else rl.norm_level(level)
        if lv is None:
            raise HTTPException(422, f"level must be one of {', '.join(rl.LEVELS)} or current")
    seats = None
    if role:
        r = rl.role_of_seat(ctx.state, ctx.active) if role == "mine" else rl.find_role(ctx.state, role)
        seats = list(r["seats"]) if r else ([ctx.active] if role == "mine" and ctx.active else None)
    return lv, seats


@router.post("/studies/{study_id}/open-items")
async def create_open_item(study_id: str, body: dict[str, Any], request: Request) -> dict:
    """WP6: an issue is flagged with a level; without one it takes the team's level in work."""
    study_or_404(study_id)
    body = dict(body or {})
    from ..seats.identity import person as person_of
    from ..seats.service import seat_ctx
    ctx = await seat_ctx(request, study_id)
    if not body.get("level"):
        body["level"] = (ctx.state.get("level") or {}).get("current") or ""
    if not body.get("raised_by") and not ctx.person.anonymous:
        body["raised_by"] = ctx.person.name
    if not body.get("owner_seat") and ctx.active and ctx.active not in ("customer", "observer"):
        body["owner_seat"] = ctx.active
    try:
        row = await oi.create(study_id, body)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    await _broadcast(study_id)
    return row


@router.patch("/studies/{study_id}/open-items/{item_id}")
async def update_open_item(study_id: str, item_id: str, body: dict[str, Any]) -> dict:
    study_or_404(study_id)
    if ":" in item_id:
        raise HTTPException(409, {"code": "not_editable", "message": "This item lives in the review record, a trade or "
                                  "the change register; change it there"})
    try:
        row = await oi.update(study_id, item_id, body or {})
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if row is None:
        raise HTTPException(404, f"Open item {item_id} not found")
    await _broadcast(study_id)
    return row


@router.post("/studies/{study_id}/open-items/{item_id}/raise")
async def raise_open_item(study_id: str, item_id: str, request: Request, body: dict[str, Any] | None = None) -> dict:
    """Raise an issue to the level above (subsystem → system → segment → mission). A system or
    mission level item passes to Systems or the Team leader; the history stays in ``data.raised``."""
    study_or_404(study_id)
    if ":" in item_id:
        raise HTTPException(409, {"code": "not_editable", "message": "This item lives in the review record, a trade or "
                                  "the change register; change it there"})
    from ..seats import store as seat_store
    from ..seats.service import seat_ctx
    ctx = await seat_ctx(request, study_id)
    reason = str((body or {}).get("reason") or "")
    try:
        row = await oi.raise_level(study_id, item_id, ctx.person.name, reason)
    except ValueError as exc:
        raise HTTPException(409, {"code": "top_level", "message": str(exc)}) from exc
    if row is None:
        raise HTTPException(404, f"Open item {item_id} not found")
    await seat_store.log_event(study_id, ctx.active or "", ctx.person, "raise_issue", row.get("code") or row["id"],
                               {"item_id": item_id, "level": row["level"], "reason": reason})
    await _broadcast(study_id)
    return row


@router.post("/studies/{study_id}/open-items/import")
async def import_open_items(study_id: str, body: dict[str, Any]) -> dict:
    """NUMBERS ``open_decisions`` (or any list of items) in one call (seed S3)."""
    study_or_404(study_id)
    items = (body or {}).get("items") or (body or {}).get("open_decisions") or []
    if not isinstance(items, list) or len(items) > 500:
        raise HTTPException(422, "items must be a list of at most 500 objects")
    try:
        res = await oi.import_items(study_id, items, replace=bool((body or {}).get("replace")))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if res["added"] or res["replaced"]:
        await _broadcast(study_id)
    return res

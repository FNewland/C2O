"""Design Element CRUD API — model-centric architecture.

Every block in a diagram is a rich object. This router provides CRUD,
tree traversal, budget computation, and interface management.

Persistence: write-through cache.  In-memory dicts are the primary read
path (fast).  Every mutation is mirrored to the database via element_repo
so data survives restarts.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from ..db.element_repo import (
    db_bulk_create_elements,
    db_bulk_create_interfaces,
    db_create_element,
    db_create_interface,
    db_soft_delete_element,
    db_soft_delete_interface,
    db_update_element,
    db_update_interface,
    load_all_elements,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ─── In-memory store (write-through cache — DB is source of truth) ───
_elements: dict[str, dict] = {}
_interfaces: dict[str, dict] = {}
_mode_elements: list[dict] = []
_budget_allocations: list[dict] = []


async def init_element_cache() -> None:
    """Load persisted elements, interfaces and budget allocations into the in-memory cache.

    Called once during application startup (from app.py lifespan).
    """
    loaded_els, loaded_ifaces = await load_all_elements()
    _elements.update(loaded_els)
    _interfaces.update(loaded_ifaces)
    # W1.02: budget allocations survive a restart (before, only the project import filled them)
    from ..db.element_repo import load_all_budget_allocations
    loaded_allocs = await load_all_budget_allocations(set(_elements))
    seen = {(a["element_id"], a["budget_type"]) for a in loaded_allocs}
    _budget_allocations[:] = loaded_allocs + [
        a for a in _budget_allocations if (a["element_id"], a["budget_type"]) not in seen]
    logger.info(
        "Element cache initialized: %d elements, %d interfaces, %d budget allocations",
        len(_elements), len(_interfaces), len(_budget_allocations),
    )


# ─── Pydantic models ───

class ElementCreate(BaseModel):
    name: str
    element_type: str  # mission|segment|system|subsystem|component|software|mode|logical
    parent_id: str | None = None
    subsystem_domain: str | None = None
    segment: str = "space"
    description: str = ""
    mass_kg: float | None = None
    power_avg_w: float | None = None
    power_peak_w: float | None = None
    volume_cm3: float | None = None
    dimensions_mm: list[float] | None = None
    cost_nre_keur: float | None = None
    cost_recurring_keur: float | None = None
    trl: int | None = None
    manufacturer: str | None = None
    part_number: str | None = None
    kb_component_id: str | None = None
    quantity: int = 1
    redundancy_type: str | None = None
    performance: dict[str, Any] | None = None
    # F3: the maturity margin comes from margin_policy (category A–D); a value sent here
    # is ignored and replaced by the derived one (kept for old clients).
    margin_percent: float | None = None
    owner_position: str | None = None
    in_scope: bool = True
    frozen: bool = False
    diagram_x: float | None = None
    diagram_y: float | None = None


class ElementUpdate(BaseModel):
    version: int | None = None  # optimistic locking (routers/_locking.py): checked when sent
    name: str | None = None
    in_scope: bool | None = None
    frozen: bool | None = None
    parent_id: str | None = None
    description: str | None = None
    mass_kg: float | None = None
    power_avg_w: float | None = None
    power_peak_w: float | None = None
    volume_cm3: float | None = None
    cost_nre_keur: float | None = None
    cost_recurring_keur: float | None = None
    trl: int | None = None
    manufacturer: str | None = None
    kb_component_id: str | None = None
    quantity: int | None = None
    performance: dict[str, Any] | None = None
    margin_percent: float | None = None
    diagram_x: float | None = None
    diagram_y: float | None = None
    diagram_collapsed: bool | None = None
    # SCDF-170 verification fix: settable at create but silently dropped on PATCH before —
    # the physics envelope/box inertia (dimensions) and the FMECA single-point rule
    # (redundancy_type) depend on them.
    dimensions_mm: list[float] | None = None
    redundancy_type: str | None = None
    part_number: str | None = None
    subsystem_domain: str | None = None
    owner_position: str | None = None


class InterfaceCreate(BaseModel):
    name: str = ""
    # Canonical type (spacecdf_common.models.interface_types); old spellings
    # (electrical, propulsion, software, command, signal, ...) are mapped.
    interface_type: str | None = None
    type: str | None = None
    subtype: str | None = None
    direction: str = "bidirectional"
    from_element_id: str
    to_element_id: str
    properties: dict[str, Any] | None = None
    diagram_label: str = ""
    origin: str = "user"            # "user" | "import" | "rule:<id>"
    status: str = "accepted"        # "suggested" | "accepted" | "rejected"
    rationale: dict[str, str] | None = None
    standard_ref: str | None = None
    criticality: str = "standard"


class BudgetAllocationCreate(BaseModel):
    budget_type: str  # mass|power|cost|data|delta_v|volume
    allocation_value: float
    unit: str = ""
    source: str = "manual"
    rationale: str = ""


# Element fields whose change can change the expected links (Nov 2026 proposer)
_LINK_RELEVANT_FIELDS = {"name", "parent_id", "kb_component_id", "subsystem_domain", "power_avg_w",
                         "power_peak_w", "performance", "in_scope", "description"}


# Element fields interface requirement texts depend on (names, powers → line current)
_IRD_RELEVANT_FIELDS = {"name", "power_avg_w", "power_peak_w", "quantity", "kb_component_id"}


async def _auto_propose(study_id: str | None) -> None:
    """Re-run the rule-based link proposer after the tree changed (never raises).

    Set SPACECDF_AUTO_PROPOSE=0 to turn the automatic run off (POST
    /studies/{id}/interfaces/propose still works).
    """
    import os
    if not study_id or os.environ.get("SPACECDF_AUTO_PROPOSE", "1") in ("0", "false", "no"):
        return
    try:
        from .interfaces import run_proposer
        await run_proposer(study_id)
    except Exception:
        logger.exception("automatic interface proposal failed for %s", study_id)


# ─── Element CRUD ───

@router.post("/elements/")
async def create_element(body: ElementCreate, study_id: str = Query(...)) -> dict:
    """Create a new design element.

    The product tree is checked (services/product_tree.py, ECSS-M-ST-10C): a segment holds
    systems (spacecraft, ground stations), never subsystems or equipment directly; 422
    ``product_tree_level`` says what may go there instead."""
    from ..services.product_tree import placement_error
    parent = _elements.get(body.parent_id) if body.parent_id else None
    if parent is not None and not parent.get("deleted_at"):
        err = placement_error(body.element_type, parent)
        if err:
            raise HTTPException(422, err)
    elif body.parent_id is None:
        err = placement_error(body.element_type, None)
        if err:
            raise HTTPException(422, err)
    el_id = uuid4().hex
    element = {
        "id": el_id,
        "study_id": study_id,
        **body.model_dump(),
        "version": 1,
        "deleted_at": None,
    }

    # Auto-populate from KB if kb_component_id is set (F4: one copy helper, services/kb_copy)
    if body.kb_component_id:
        from ..services.kb_copy import apply_to_element, find_kb_part
        part = find_kb_part(body.kb_component_id)
        if part:
            apply_to_element(element, part)
    _sync_maturity(element)

    # Write to DB first, then cache
    await db_create_element(element)
    _elements[el_id] = element

    # Broadcast creation via study WebSocket
    from .ws import _broadcast_study
    try:
        await _broadcast_study(study_id, {"type": "element_created", "element": element})
    except Exception as exc:
        logger.warning("Broadcast failed: %s", exc)

    await _auto_propose(study_id)
    return element


@router.get("/elements/{element_id}")
async def get_element(element_id: str) -> dict:
    """Get a single design element."""
    el = _elements.get(element_id)
    if not el or el.get("deleted_at"):
        raise HTTPException(404, f"Element {element_id} not found")
    return el


@router.patch("/elements/{element_id}")
async def update_element(element_id: str, body: ElementUpdate, request: Request):
    """Update element with optimistic locking.

    In a study with seats (WP9) a change to an element owned by another seat is refused
    with 409 ``owned_by_other_seat`` (the warning); sent again with ``X-C2O-Confirm-Review: 1``
    it is stored as a pending change for the owning seat and the response is 202 with the
    unchanged element plus ``pending_change`` (REDESIGN_DECISIONS.md ruling 5). Layout fields
    (diagram position) are applied at once.
    """
    from ._locking import object_lock
    async with object_lock("element", element_id):   # the check and the change in one step
        return await _update_element_locked(element_id, body, request)


async def _update_element_locked(element_id: str, body: ElementUpdate, request: Request):
    from ._locking import already_true, conflict, is_stale
    el = _elements.get(element_id)
    if not el or el.get("deleted_at"):
        raise HTTPException(404, f"Element {element_id} not found")

    updates = {k: v for k, v in body.model_dump(exclude_unset=True, exclude={"version"}).items() if v is not None}
    # Optimistic lock check
    if is_stale(body.version, el.get("version")):
        if already_true(el, updates):
            return el   # asked twice: what it asks for is already so
        # WP6: several people in one role edit the same element; say who changed it first
        from ..seats.store import last_change
        raise conflict(body.version, el["version"], el, last_change=last_change(el["study_id"], element_id))

    if updates.get("parent_id") and updates["parent_id"] != el.get("parent_id"):
        # moving a block keeps the product tree valid (services/product_tree.py)
        from ..services.product_tree import placement_error
        new_parent = _elements.get(updates["parent_id"])
        if new_parent is not None:
            err = placement_error(el.get("element_type"), new_parent)
            if err:
                raise HTTPException(422, err)
    from ..seats import changes as seat_changes
    from ..seats import config as seat_cfg
    from ..seats.service import element_edit_decision
    decision = await element_edit_decision(request, el, list(updates))
    if decision["mode"] == "pending":
        layout = {k: v for k, v in updates.items() if k in seat_cfg.layout_fields()}
        owned = {k: v for k, v in updates.items() if k not in layout}
        pc = await seat_changes.propose(request, decision, el, "element_fields",
                                        {k: el.get(k) for k in owned}, owned)
        if layout:
            el = await apply_element_update(el, layout)
        return seat_changes.pending_response(el, pc)
    old = {k: el.get(k) for k in updates}
    el = await apply_element_update(el, updates)
    await seat_changes.log_direct_edit(request, decision, el, old, updates)
    return el


def _sync_maturity(el: dict) -> None:
    """F3: keep the stored ``margin_percent`` equal to the margin policy's maturity margin."""
    from ..services.margin_policy import maturity_percent
    el["margin_percent"] = maturity_percent(el)


#: Fields whose change can change the maturity category (TRL, KB part, heritage, override).
_MATURITY_FIELDS = {"trl", "kb_component_id", "performance", "heritage_json"}


async def apply_element_update(el: dict, updates: dict[str, Any]) -> dict:
    """Apply field updates to a cached element: version, DB, formulas, broadcast, link proposer."""
    element_id = el["id"]
    if updates.get("kb_component_id") and updates["kb_component_id"] != el.get("kb_component_id"):
        # F4: a new KB part re-copies its facts (explicit values in this update still win)
        from ..services.kb_copy import apply_to_element, find_kb_part
        part = find_kb_part(updates["kb_component_id"])
        if part:
            apply_to_element(el, part, overwrite=True)
    updates.pop("margin_percent", None)   # F3: derived, never set by hand
    for k, v in updates.items():
        if v is not None:
            el[k] = v
    if set(updates) & _MATURITY_FIELDS or el.get("margin_percent") is None:
        _sync_maturity(el)
    el["version"] += 1

    # Persist to DB
    await db_update_element(element_id, el)

    # SCDF-160 §1.5: re-evaluate parameter formulas that depend on this element (never raises)
    from ..services.equations import on_change as _equations_on_change
    await _equations_on_change(el["study_id"], [element_id])

    # Broadcast update via study WebSocket
    from .ws import _broadcast_study
    try:
        await _broadcast_study(el["study_id"], {"type": "element_updated", "element": el})
    except Exception as exc:
        logger.warning("Broadcast failed: %s", exc)

    if set(updates) & _LINK_RELEVANT_FIELDS:
        await _auto_propose(el["study_id"])
    if set(updates) & _IRD_RELEVANT_FIELDS:
        # interface requirements quote element names and powers (design rules IF-03)
        from ..services.interface_requirements import after_study_change
        await after_study_change(el["study_id"])
    return el


@router.delete("/elements/{element_id}")
async def delete_element_route(element_id: str, request: Request) -> dict:
    """Delete a design element and its children. In a study with seats only the owning
    seat, the Team leader, Systems or the instructor may (WP9)."""
    el = _elements.get(element_id)
    if not el:
        raise HTTPException(404, f"Element {element_id} not found")
    from ..seats.service import element_delete_allowed
    ctx = await element_delete_allowed(request, el)
    result = await delete_element(element_id)
    if ctx.enabled:
        from ..seats import store as seat_store
        await seat_store.log_event(el["study_id"], ctx.active or ("instructor" if ctx.instructor else ""), ctx.person,
                                   "delete_element", el.get("name") or element_id,
                                   {"element_id": element_id, "children": result.get("children_deleted", 0)})
        request.state.seat_logged = True
    return result


async def delete_element(element_id: str) -> dict:
    """Delete a design element and cascade to all children (no permission check)."""
    el = _elements.get(element_id)
    if not el:
        raise HTTPException(404, f"Element {element_id} not found")
    study_id_for_broadcast = el.get("study_id")
    from datetime import datetime, timezone
    deleted_at = datetime.now(timezone.utc).isoformat()

    # Find all children recursively (cascade delete)
    children_to_delete: list[str] = []
    def find_children(parent_id: str) -> None:
        for e in list(_elements.values()):
            if e.get("parent_id") == parent_id and not e.get("deleted_at"):
                children_to_delete.append(e["id"])
                find_children(e["id"])
    find_children(element_id)

    # REMOVE from in-memory dict — not just soft-delete flag
    # This is the critical fix: previously only set deleted_at but left
    # the element in the dict, causing it to reappear on model reload
    del _elements[element_id]
    for child_id in children_to_delete:
        if child_id in _elements:
            del _elements[child_id]

    # Also remove associated interfaces
    iface_ids_to_delete = []
    for iface_id, iface in list(_interfaces.items()):
        if iface.get("from_element_id") == element_id or iface.get("to_element_id") == element_id:
            iface_ids_to_delete.append(iface_id)
        elif iface.get("from_element_id") in children_to_delete or iface.get("to_element_id") in children_to_delete:
            iface_ids_to_delete.append(iface_id)
    for iface_id in iface_ids_to_delete:
        if iface_id in _interfaces:
            del _interfaces[iface_id]

    # Persist to DB (soft-delete for recovery if needed)
    await db_soft_delete_element(element_id, deleted_at)
    for child_id in children_to_delete:
        await db_soft_delete_element(child_id, deleted_at)
    for iface_id in iface_ids_to_delete:
        await db_soft_delete_interface(iface_id, deleted_at)
        await _broadcast_interface(study_id_for_broadcast, {"type": "interface_deleted", "id": iface_id})

    result = {"id": element_id, "deleted": True, "children_deleted": len(children_to_delete), "interfaces_deleted": len(iface_ids_to_delete)}

    # Broadcast deletion via study WebSocket
    if study_id_for_broadcast:
        from .ws import _broadcast_study
        try:
            await _broadcast_study(study_id_for_broadcast, {
                "type": "element_deleted", "element_id": element_id,
                "children_deleted": children_to_delete,
            })
        except Exception as exc:
            logger.warning("Broadcast failed: %s", exc)
        await _auto_propose(study_id_for_broadcast)

    return result


# ─── Tree Traversal ───

@router.get("/studies/{study_id}/elements/tree")
async def get_element_tree(study_id: str) -> list[dict]:
    """Get full element tree for a study."""
    elements = [e for e in _elements.values() if e["study_id"] == study_id and not e.get("deleted_at")]

    # Build tree
    by_id = {e["id"]: {**e, "children": []} for e in elements}
    roots = []
    for e in elements:
        node = by_id[e["id"]]
        parent_id = e.get("parent_id")
        if parent_id and parent_id in by_id:
            by_id[parent_id]["children"].append(node)
        else:
            roots.append(node)
    return roots


@router.get("/elements/{element_id}/subtree")
async def get_subtree(element_id: str) -> dict:
    """Get element with all descendants."""
    el = _elements.get(element_id)
    if not el:
        raise HTTPException(404)

    def _build(eid: str) -> dict:
        node = {**_elements[eid], "children": []}
        for e in _elements.values():
            if e.get("parent_id") == eid and not e.get("deleted_at"):
                node["children"].append(_build(e["id"]))
        return node

    return _build(element_id)


@router.get("/studies/{study_id}/elements")
async def list_elements(
    study_id: str,
    element_type: str | None = None,
    domain: str | None = None,
    segment: str | None = None,
    level: str | None = None,
    level_mode: str = Query("exact", pattern="^(exact|upto)$"),
) -> list[dict]:
    """List elements with optional filters. WP6: ``level`` (mission … unit, or ``current`` for
    the team's level in work) keeps the elements of that level (``upto``: and the levels above)."""
    from ..seats import roles as rl
    from ..services import budget_levels as _bl
    lv = None
    if level:
        if level == "current":
            from ..seats import store as seat_store
            lv = ((seat_store.peek_team(study_id) or await seat_store.get_team(study_id)).get("level") or {}).get("current")
        else:
            lv = rl.norm_level(level)
            if lv is None:
                raise HTTPException(422, f"level must be one of {', '.join(rl.LEVELS)} or current")
    results = []
    for e in _elements.values():
        if e["study_id"] != study_id or e.get("deleted_at"):
            continue
        if lv and not rl.level_matches(rl.element_level(e), lv, level_mode):
            continue
        if element_type and e["element_type"] != element_type:
            continue
        if domain and e.get("subsystem_domain") != domain:
            continue
        if segment and e.get("segment") != segment:
            continue
        # ``spacecraft_resources``: whether mass, power and volume have a meaning on this element
        # (services/budget_levels.py). Sent with the list so the Blocks tab and the proposal form
        # read the server's rule and keep no copy of it. A computed field: it is not stored.
        results.append({**e, "spacecraft_resources": _bl.applies("mass", e, _elements)})
    return results


# ─── Budget Computation ───

def _system_margin_info(study_id: str | None, budget_type: str) -> dict | None:
    """The gate-appropriate system margin (C2O ladder) and the margin convention for a budget."""
    if budget_type not in ("mass", "power", "power_peak"):
        return None
    try:
        from ..services.margin_policy import applied_system_margin, convention
        from .gates import study_margin_gate
        from .studies import get_study_store
        study = get_study_store().get(study_id) if study_id else None
        gate = study_margin_gate(study)
        res = "mass" if budget_type == "mass" else "power"
        # the larger of the ladder step and the study's own hold (owner ruling 2026-12-14, P2)
        sm = applied_system_margin(gate, res, getattr(study, "margin_policy", None))
        return {"gate": gate, "percent": sm["percent"], "source": sm["source"],
                "ladder_percent": sm["ladder_percent"], **convention()}
    except Exception:  # noqa: BLE001 — informative only
        logger.debug("system margin info unavailable", exc_info=True)
        return None


@router.get("/tab-levels")
async def tab_levels_table() -> dict:
    """The table of activity tabs by level and segment (``services/tab_levels.py``)."""
    from ..services import tab_levels as tl
    return tl.table()


@router.get("/studies/{study_id}/tab-levels")
async def study_tab_levels(study_id: str, element_id: str | None = None) -> dict:
    """Which activity tabs the workbench offers on an element of the study (no ``element_id``:
    the top of the study, the mission). A tab that is not offered comes with the reason in
    English and French and the element where it is offered. Nothing is refused on this table and
    nothing is deleted: it says what is offered where (owner ruling 2026-12-14, logic audit P7)."""
    from ..services import tab_levels as tl
    el = None
    if element_id:
        el = _elements.get(element_id)
        if not el or el.get("study_id") != study_id or el.get("deleted_at"):
            raise HTTPException(404, {"error": "element_not_found", "code": "element_not_found", "message": {
                "en": "This element is not in the study.", "fr": "Cet élément ne fait pas partie de l’étude."}})
    return {"study_id": study_id, **tl.view(el, _elements, study_id)}


@router.get("/elements/{element_id}/budget/{budget_type}")
async def compute_budget(element_id: str, budget_type: str) -> dict:
    """Budget view of an element: its product children with margins and allocations.

    The rules (levels a kind applies at, most detailed level wins, quantity, margins) are in
    ``services/element_budget.py`` and ``services/budget_levels.py``. A kind that does not
    apply at this element answers ``applicable: false`` with the reason (mass, power and volume
    belong to the space segment and below)."""
    el = _elements.get(element_id)
    if not el:
        raise HTTPException(404)
    from ..services import element_budget as eb
    if budget_type not in eb.PROP:
        raise HTTPException(400, f"Unknown budget type: {budget_type}")
    from ..services.margin_policy import maturity as _maturity
    altitude = None
    try:
        from .studies import get_study_store
        st = get_study_store().get(el.get("study_id")) if el.get("study_id") else None
        altitude = getattr(getattr(getattr(st, "requirements", None), "orbit", None), "altitude_km", None)
    except Exception:  # noqa: BLE001 — informative only (volume per orbit falls back to 95 min)
        altitude = None
    out = eb.compute(element_id, budget_type, _elements, _budget_allocations, maturity=_maturity,
                     system_margin=_system_margin_info(el.get("study_id"), budget_type),
                     altitude_km=altitude)
    if budget_type == "data" and out.get("applicable", True) is not False and el.get("study_id"):
        # Owner ruling 2026-12-14 (logic audit P5): the data budget of a study is the DAILY
        # closure in MB per day (capacity, housekeeping, science, margin) of services/data_budget,
        # the figure the Modes data chain, the gates and the packs quote. The lines of this view
        # (rate x duty of each block) are its inputs, and are named as such.
        out["rate_view"] = "inputs"
        out["daily_closure"] = await _daily_data_closure(el["study_id"])
    return out


async def _daily_data_closure(study_id: str) -> dict | None:
    """The daily data closure of the study in MB per day, or None while it cannot be computed."""
    try:
        from ..services import data_budget as db
        b = await db.for_study(study_id, include_degraded=False)
    except Exception:  # noqa: BLE001 — no modes, no stations: the view says "not computed yet"
        logger.debug("daily data closure unavailable for %s", study_id, exc_info=True)
        return None
    c = b.get("closure") or {}
    if c.get("capacity_mb") is None and c.get("demand_mb") is None:
        return None
    hk = [c.get("rt_hk_mb"), c.get("stored_hk_mb")]
    return {
        "unit": "MB/day", "case": c.get("id"), "label": c.get("label"),
        "capacity_mb": c.get("capacity_mb"),
        "housekeeping_mb": round(sum(float(x) for x in hk if x is not None), 2) if any(x is not None for x in hk) else None,
        "rt_hk_mb": c.get("rt_hk_mb"), "stored_hk_mb": c.get("stored_hk_mb"),
        "science_mb": c.get("science_mb"), "other_mb": c.get("other_mb"),
        "demand_mb": c.get("demand_mb"), "margin_pct": c.get("margin_pct"),
        "margin_required_percent": b.get("margin_required_percent"), "status": c.get("status"),
        "margin_gate": b.get("margin_gate"),
    }


def _budget_not_applicable(budget_type: str, el: dict) -> HTTPException:
    from ..services import budget_levels as bl
    return HTTPException(422, {
        "code": "budget_not_applicable", "budget_type": budget_type, "element_id": el.get("id"),
        "message": bl.reason(budget_type, el, _elements),
        "applies_at": [{"element_id": s["id"], "name": s.get("name", "")}
                       for s in bl.space_segments(_elements, el.get("study_id"))]
        if budget_type in bl.SPACE_ONLY else [],
    })


async def _allocation_allowed(request: Request, el: dict) -> None:
    """An allocation is a write on the element (API audit 2026-12-14, logic audit P17: any seat
    could set any allocation). In a study with seats: the seat that owns the element, the Team
    leader, Systems (who flow allocations down) and the instructor; anyone else gets 409
    ``owned_by_other_seat`` naming the owner, as for the element's own fields."""
    from ..seats import config as seat_cfg
    from ..seats.service import _http, owner_of_element, seat_ctx
    ctx = await seat_ctx(request, el["study_id"])
    if not ctx.enabled or ctx.instructor or ctx.holds("team_leader") or ctx.holds("systems_engineer"):
        return
    owner = owner_of_element(ctx.state, el, _elements)
    if owner is None or ctx.holds(owner):
        return
    raise _http(409, "owned_by_other_seat", f"Owned by {seat_cfg.label(owner)['en']}: ask that seat or Systems",
                owner_seat=owner, owner_label=seat_cfg.label(owner), fields=["allocation"],
                element_name=el.get("name", ""))


@router.post("/elements/{element_id}/allocations")
async def set_allocation(element_id: str, body: BudgetAllocationCreate, request: Request) -> dict:
    """Set a budget allocation constraint on an element.

    Refused with 422 ``budget_not_applicable`` where the kind has no meaning (mass, power, volume
    and delta-v above the space segment or outside it; data on the launch segment), and with 422
    ``allocation_value`` for a value that is negative or not a finite number."""
    if element_id not in _elements:
        raise HTTPException(404)
    await _allocation_allowed(request, _elements[element_id])
    import math as _math
    from ..services import budget_levels as bl
    if not bl.known(body.budget_type):
        raise HTTPException(422, {"code": "budget_type", "message": {
            "en": f"Unknown budget type: {body.budget_type}", "fr": f"Type de bilan inconnu : {body.budget_type}"}})
    if not _math.isfinite(body.allocation_value) or body.allocation_value < 0:
        raise HTTPException(422, {"code": "allocation_value", "message": {
            "en": "An allocation is a finite number, zero or above.",
            "fr": "Une allocation est un nombre fini, positif ou nul."}})
    if not bl.applies(body.budget_type, _elements[element_id], _elements):
        raise _budget_not_applicable(body.budget_type, _elements[element_id])
    alloc = {
        "element_id": element_id,
        "study_id": _elements[element_id]["study_id"],
        **body.model_dump(),
    }
    # Replace existing allocation for same type
    _budget_allocations[:] = [a for a in _budget_allocations if not (a["element_id"] == element_id and a["budget_type"] == body.budget_type)]
    _budget_allocations.append(alloc)
    # Persist to DB
    from ..db.element_repo import db_upsert_budget_allocation
    await db_upsert_budget_allocation(alloc)
    return alloc


@router.delete("/elements/{element_id}/allocations/{budget_type}")
async def delete_allocation(element_id: str, budget_type: str, request: Request) -> dict:
    """Remove an allocation (a person's explicit action; the server never removes one itself)."""
    if element_id not in _elements:
        raise HTTPException(404)
    await _allocation_allowed(request, _elements[element_id])
    old = next((a for a in _budget_allocations
                if a["element_id"] == element_id and a["budget_type"] == budget_type), None)
    if old is None:
        raise HTTPException(404, {"code": "no_allocation", "message": {
            "en": "No allocation of this kind on this element.",
            "fr": "Aucune allocation de ce type sur cet élément."}})
    _budget_allocations[:] = [a for a in _budget_allocations if a is not old]
    from ..db.element_repo import db_delete_budget_allocation
    await db_delete_budget_allocation(element_id, budget_type)
    return {"removed": old}


@router.post("/elements/{element_id}/allocations/{budget_type}/move")
async def move_allocation(element_id: str, budget_type: str, body: dict[str, Any], request: Request) -> dict:
    """Move an allocation to another element of the same study: ``{"to_element_id": ...}``.

    For a value recorded at a level where the kind no longer applies (a mass allocation on the
    mission): it goes to the space segment with a note of where it came from. Refused with 409
    ``target_has_allocation`` when the target already holds one, so nothing is overwritten."""
    if element_id not in _elements:
        raise HTTPException(404)
    target_id = str((body or {}).get("to_element_id") or "")
    target = _elements.get(target_id)
    if not target or target.get("deleted_at") or target.get("study_id") != _elements[element_id].get("study_id"):
        raise HTTPException(404, {"code": "no_target", "message": {
            "en": "The target element is not in this study.", "fr": "L’élément cible n’appartient pas à cette étude."}})
    old = next((a for a in _budget_allocations
                if a["element_id"] == element_id and a["budget_type"] == budget_type), None)
    if old is None:
        raise HTTPException(404, {"code": "no_allocation", "message": {
            "en": "No allocation of this kind on this element.",
            "fr": "Aucune allocation de ce type sur cet élément."}})
    from ..services import budget_levels as bl
    if not bl.applies(budget_type, target, _elements):
        raise _budget_not_applicable(budget_type, target)
    await _allocation_allowed(request, _elements[element_id])
    await _allocation_allowed(request, target)
    if any(a["element_id"] == target_id and a["budget_type"] == budget_type for a in _budget_allocations):
        raise HTTPException(409, {"code": "target_has_allocation", "message": {
            "en": "The target already has an allocation of this kind; nothing was moved.",
            "fr": "La cible possède déjà une allocation de ce type ; rien n’a été déplacé."}})
    note = f"moved from {_elements[element_id].get('name', '')}"
    moved = {**old, "element_id": target_id,
             "rationale": (f"{old.get('rationale')} ({note})" if old.get("rationale") else note)}
    _budget_allocations[:] = [a for a in _budget_allocations if a is not old]
    _budget_allocations.append(moved)
    from ..db.element_repo import db_delete_budget_allocation, db_upsert_budget_allocation
    await db_upsert_budget_allocation(moved)
    await db_delete_budget_allocation(element_id, budget_type)
    return {"moved": moved, "from_element_id": element_id}


@router.get("/studies/{study_id}/allocations")
async def list_allocations(study_id: str) -> list[dict]:
    """List all budget allocations for a study. ``applicable`` is false on a value kept from
    before the level rule (``services/budget_levels.py``): it is on record and checked against nothing."""
    from ..services import budget_levels as bl
    out = []
    for a in _budget_allocations:
        if a.get("study_id") != study_id:
            continue
        el = _elements.get(a.get("element_id") or "")
        out.append({**a, "applicable": bool(el) and bl.applies(a.get("budget_type") or "", el, _elements)})
    return out


# ─── Interfaces ───
#
# Nov 2026 contract: every interface carries a canonical ``type`` (also stored as
# ``interface_type``), ``subtype``, ``properties``, ``origin`` ("user" | "import" |
# "rule:<id>"), ``status`` ("suggested" | "accepted" | "rejected"), ``rationale``
# {en, fr} and ``standard_ref``. Every create/update/delete is written through to
# the database and broadcast on the study WebSocket as
# ``{type: "interface_changed", interface}`` / ``{type: "interface_deleted", id}``.

def _canonical_type_or_400(raw: Any) -> str:
    from spacecdf_common.models.interface_types import INTERFACE_TYPE_VALUES, canonical_interface_type
    canon = canonical_interface_type(raw)
    if not canon:
        raise HTTPException(400, f"interface type must be one of {INTERFACE_TYPE_VALUES} (got {raw!r})")
    return canon


def _status_or_400(raw: Any) -> str:
    from spacecdf_common.models.interface_types import INTERFACE_STATUSES
    if raw not in INTERFACE_STATUSES:
        raise HTTPException(400, f"status must be one of {INTERFACE_STATUSES} (got {raw!r})")
    return raw


async def _broadcast_interface(study_id: str | None, message: dict) -> None:
    if not study_id:
        return
    from .ws import _broadcast_study
    try:
        await _broadcast_study(study_id, message)
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("Broadcast failed: %s", exc)


def active_interfaces(study_id: str) -> list[dict]:
    """Interfaces that count in analyses, exports and budgets: not deleted, not rejected."""
    from ..services.interface_model import is_active
    return [i for i in _interfaces.values() if i.get("study_id") == study_id and is_active(i)]


async def store_interface(iface: dict, *, broadcast: bool = True) -> dict:
    """Normalise, persist, cache and announce a NEW interface (used by REST, WebSocket and the proposer)."""
    from ..services.interface_model import normalise_interface
    iface.setdefault("id", uuid4().hex)
    iface.setdefault("version", 1)
    iface.setdefault("deleted_at", None)
    normalise_interface(iface)
    await db_create_interface(iface)
    _interfaces[iface["id"]] = iface
    await _after_interface_change(iface)
    if broadcast:
        await _broadcast_interface(iface.get("study_id"), {"type": "interface_changed", "interface": iface})
    return iface


async def _after_interface_change(iface: dict) -> None:
    """Interface ↔ interface requirement rules (IF-01/03/04/05); never raises."""
    from ..services.interface_requirements import after_interface_change
    await after_interface_change(iface)


async def save_interface(iface: dict, *, broadcast: bool = True) -> dict:
    """Write an EXISTING interface through to the DB (version bump) and announce it."""
    iface["version"] = int(iface.get("version") or 1) + 1
    await db_update_interface(iface["id"], iface)
    await _after_interface_change(iface)
    if broadcast:
        await _broadcast_interface(iface.get("study_id"), {"type": "interface_changed", "interface": iface})
    return iface


async def remove_interface(iface: dict, *, broadcast: bool = True) -> None:
    from datetime import datetime, timezone
    deleted_at = datetime.now(timezone.utc).isoformat()
    iface["deleted_at"] = deleted_at
    await db_soft_delete_interface(iface["id"], deleted_at)
    await _after_interface_change(iface)
    if broadcast:
        await _broadcast_interface(iface.get("study_id"), {"type": "interface_deleted", "id": iface["id"]})


@router.post("/interfaces/")
async def create_interface(body: InterfaceCreate, study_id: str = Query(...)) -> dict:
    """Create an interface (connection) between two elements."""
    from ..services.interface_model import valid_origin
    if body.from_element_id not in _elements:
        raise HTTPException(400, f"from_element {body.from_element_id} not found")
    if body.to_element_id not in _elements:
        raise HTTPException(400, f"to_element {body.to_element_id} not found")
    itype = _canonical_type_or_400(body.type or body.interface_type)
    status = _status_or_400(body.status)
    if not valid_origin(body.origin):
        raise HTTPException(400, "origin must be 'user', 'import' or 'rule:<rule_id>'")
    data = body.model_dump(exclude={"type"})
    iface = {
        "id": uuid4().hex,
        "study_id": study_id,
        **data,
        "interface_type": itype,
        "status": status,
        "version": 1,
        "deleted_at": None,
    }
    return await store_interface(iface)


@router.get("/elements/{element_id}/interfaces")
async def get_element_interfaces(element_id: str) -> list[dict]:
    """Get all interfaces for an element."""
    return [
        i for i in _interfaces.values()
        if not i.get("deleted_at") and (i["from_element_id"] == element_id or i["to_element_id"] == element_id)
    ]


@router.get("/studies/{study_id}/interfaces")
async def list_interfaces(study_id: str, interface_type: str | None = None, type: str | None = None,
                          status: str | None = None) -> list[dict]:
    """List all interfaces for a study (rejected ones included; filter with ``status``)."""
    want = None
    if interface_type or type:
        want = _canonical_type_or_400(type or interface_type)
    results = []
    for i in _interfaces.values():
        if i["study_id"] != study_id or i.get("deleted_at"):
            continue
        if want and i["interface_type"] != want:
            continue
        if status and i.get("status") != status:
            continue
        results.append(i)
    return results


_EDIT_FIELDS = ("name", "interface_type", "subtype", "direction", "properties",
                "from_element_id", "to_element_id")


def _already_true(iface: dict, body: dict[str, Any]) -> bool:
    """Whether everything the request asks for already holds (accept an accepted link, ...)."""
    from ._locking import already_true
    return already_true(iface, body, merge_keys=("properties",), aliases={"type": "interface_type"})


async def _patch_interface(iface: dict, body: dict[str, Any]) -> dict:
    from ._locking import conflict, is_stale, object_lock, parse_version
    asked = parse_version(body.get("version"))
    async with object_lock("interface", iface["id"]):
        stale = is_stale(asked, iface.get("version"))
        # A request that arrives twice (a second click before the list refreshed, two people accepting
        # the same suggestion) asks for what is already so: answer with the link as it is, no conflict.
        if stale and _already_true(iface, body):
            return iface
        if stale:
            raise conflict(asked, iface.get("version"), iface)
        return await _apply_interface_patch(iface, body)


async def _apply_interface_patch(iface: dict, body: dict[str, Any]) -> dict:
    body = dict(body)
    if "properties" in body and not isinstance(body["properties"], dict):
        # checked before anything is changed: a refused patch leaves the cached link as it was
        raise HTTPException(400, "properties must be an object")
    for key in ("name", "type", "interface_type", "subtype", "direction", "status", "criticality", "diagram_label",
                "from_element_id", "to_element_id", "rationale", "standard_ref", "origin"):
        if body.get(key) is not None and not isinstance(body[key], str):
            # the database would refuse it after the cache had taken it (a silent divergence)
            raise HTTPException(422, {"error": "bad_input", "code": "bad_input", "message": f"{key} must be text"})
    if "type" in body:
        body["interface_type"] = body.pop("type")
    if "interface_type" in body:
        body["interface_type"] = _canonical_type_or_400(body["interface_type"])
    if "status" in body:
        _status_or_400(body["status"])
    for end in ("from_element_id", "to_element_id"):
        if end in body and body[end] not in _elements:
            raise HTTPException(400, f"{end} {body[end]} not found")
    if "origin" in body:
        from ..services.interface_model import valid_origin
        if not valid_origin(body["origin"]):
            raise HTTPException(400, "origin must be 'user', 'import' or 'rule:<rule_id>'")

    edited = False
    for key in ("name", "interface_type", "subtype", "direction", "properties", "status", "criticality",
                "diagram_label", "from_element_id", "to_element_id", "rationale", "standard_ref", "origin"):
        if key not in body:
            continue
        val = body[key]
        if key == "properties":
            if not isinstance(val, dict):
                raise HTTPException(400, "properties must be an object")
            # Merge; a key sent as null is removed
            merged = dict(iface.get("properties") or {})
            for k, v in val.items():
                if v is None:
                    merged.pop(k, None)
                else:
                    merged[k] = v
            if merged != (iface.get("properties") or {}):
                edited = True
            iface["properties"] = merged
            continue
        if key in _EDIT_FIELDS and iface.get(key) != val:
            edited = True
        iface[key] = val
    iface["type"] = iface["interface_type"]

    # A user edit of a rule-made link makes it the user's: origin=user, accepted,
    # never touched again by the proposer.
    if edited and str(iface.get("origin") or "").startswith("rule:") and "origin" not in body:
        iface["origin"] = "user"
        if body.get("status") in (None, "suggested"):
            iface["status"] = "accepted"
    return await save_interface(iface)


@router.patch("/interfaces/{interface_id}")
async def update_interface(interface_id: str, body: dict[str, Any]) -> dict:
    """Update an interface: status (accept/reject/restore), type, subtype, properties, endpoints.

    Persisted (write-through) and broadcast as ``interface_changed``.
    """
    iface = _interfaces.get(interface_id)
    if not iface or iface.get("deleted_at"):
        raise HTTPException(404)
    return await _patch_interface(iface, body)


@router.patch("/studies/{study_id}/interfaces/{interface_id}")
async def update_study_interface(study_id: str, interface_id: str, body: dict[str, Any]) -> dict:
    iface = _interfaces.get(interface_id)
    if not iface or iface.get("deleted_at") or iface.get("study_id") != study_id:
        raise HTTPException(404)
    return await _patch_interface(iface, body)


@router.delete("/interfaces/{interface_id}")
async def delete_interface(interface_id: str) -> dict:
    """Soft-delete an interface (broadcast ``interface_deleted``).

    To dismiss a rule suggestion use PATCH status=rejected instead: a deleted
    suggestion is proposed again on the next run, a rejected one is not.
    """
    iface = _interfaces.get(interface_id)
    if not iface:
        raise HTTPException(404)
    await remove_interface(iface)
    return {"id": interface_id, "deleted": True}


@router.delete("/studies/{study_id}/interfaces/{interface_id}")
async def delete_study_interface(study_id: str, interface_id: str) -> dict:
    iface = _interfaces.get(interface_id)
    if not iface or iface.get("study_id") != study_id:
        raise HTTPException(404)
    await remove_interface(iface)
    return {"id": interface_id, "deleted": True}


# ─── Exchange items on interfaces (SCDF-160 §1.2; used by routers/exchange_items.py) ───

async def set_interface_exchange_items(interface_id: str, exchange_item_ids: list[str]) -> dict:
    """Replace the exchange-item list of an interface, write-through to DB.

    Kept here so the interface cache stays the single source for readers.
    Raises ``KeyError`` when the interface is unknown or deleted.
    """
    iface = _interfaces.get(interface_id)
    if not iface or iface.get("deleted_at"):
        raise KeyError(interface_id)
    ids = list(dict.fromkeys(exchange_item_ids))
    iface["exchange_item_ids_json"] = ids
    iface["exchange_item_ids"] = ids
    iface["version"] = int(iface.get("version") or 1) + 1
    await db_update_interface(interface_id, iface)
    return iface


# ─── Modes ───

@router.post("/elements/{mode_id}/activate")
async def activate_element_in_mode(mode_id: str, element_id: str = Query(...), power_w: float | None = None, duty_cycle: float = 100.0) -> dict:
    """Add an element to a mode (mark it as active in that mode)."""
    if mode_id not in _elements:
        raise HTTPException(404, "Mode not found")
    if element_id not in _elements:
        raise HTTPException(404, "Element not found")
    entry = {"mode_id": mode_id, "element_id": element_id, "is_active": True, "power_w_in_mode": power_w, "duty_cycle_percent": duty_cycle}
    _mode_elements[:] = [m for m in _mode_elements if not (m["mode_id"] == mode_id and m["element_id"] == element_id)]
    _mode_elements.append(entry)
    # SCDF-170 verification fix: persist the membership (the analysis context reads
    # ``mode_elements`` rows; before, a restart emptied every mode -> 0 W in the simulation)
    await _db_upsert_mode_member(entry)
    return entry


async def _db_upsert_mode_member(entry: dict) -> None:
    try:
        from sqlalchemy import select
        from ..db.engine import get_session_factory
        from ..db.models import ModeElementRow
        async with get_session_factory()() as session:
            res = await session.execute(select(ModeElementRow).where(
                ModeElementRow.mode_id == entry["mode_id"], ModeElementRow.element_id == entry["element_id"]))
            row = res.scalars().first()
            if row is None:
                row = ModeElementRow(mode_id=entry["mode_id"], element_id=entry["element_id"])
                session.add(row)
            row.is_active = bool(entry.get("is_active", True))
            row.power_w_in_mode = entry.get("power_w_in_mode")
            row.duty_cycle_percent = float(entry.get("duty_cycle_percent") or 100.0)
            await session.commit()
    except Exception:
        logger.exception("mode_elements persist failed for mode %s", entry.get("mode_id"))


async def _db_load_mode_members(mode_id: str) -> list[dict]:
    try:
        from sqlalchemy import select
        from ..db.engine import get_session_factory
        from ..db.models import ModeElementRow
        async with get_session_factory()() as session:
            res = await session.execute(select(ModeElementRow).where(ModeElementRow.mode_id == mode_id))
            return [{"mode_id": r.mode_id, "element_id": r.element_id, "is_active": bool(r.is_active),
                     "power_w_in_mode": r.power_w_in_mode, "duty_cycle_percent": r.duty_cycle_percent}
                    for r in res.scalars()]
    except Exception:
        logger.debug("mode_elements table unavailable", exc_info=True)
        return []


@router.get("/elements/{mode_id}/mode-profile")
async def get_mode_profile(mode_id: str) -> dict:
    """Get power/data profile for a mode."""
    members = [m for m in _mode_elements if m["mode_id"] == mode_id and m["is_active"]]
    if not members:
        members = [m for m in await _db_load_mode_members(mode_id) if m["is_active"]]
    total_power = 0
    items = []
    for m in members:
        el = _elements.get(m["element_id"])
        if not el:
            continue
        pw = m["power_w_in_mode"] if m["power_w_in_mode"] is not None else (el.get("power_avg_w") or 0)
        dc = m["duty_cycle_percent"] / 100
        total_power += pw * dc
        items.append({"element_id": m["element_id"], "name": el["name"], "power_w": pw, "duty_cycle": dc})
    return {"mode_id": mode_id, "total_power_w": round(total_power, 2), "elements": items}


# ─── KB Lookup Helper ───

def _lookup_kb_component(kb_id: str) -> dict | None:
    """The element fields a KB part provides (F4: services/kb_copy.kb_element_fields)."""
    from ..services.kb_copy import find_kb_part, kb_element_fields
    part = find_kb_part(kb_id)
    return kb_element_fields(part) if part else None


# ─── Seed from design result ───

class SeedRequest(BaseModel):
    parameters: dict[str, Any]
    mission_type: str = "earth_observation"
    spacecraft_class: str = "nano"


@router.post("/studies/{study_id}/seed-elements", deprecated=True)
async def seed_elements_from_design(study_id: str, body: SeedRequest) -> dict:
    """DEPRECATED: Element tree is now built explicitly by the user via HierarchicalDesigner.

    Design agents annotate existing elements — they do not create new ones.
    This endpoint is retained for backward compatibility but is a no-op.
    """
    return {"status": "deprecated", "message": "Element tree is built by user, not auto-seeded from design results."}


# ─── Populate subsystem tree with recommended equipment ───

class PopulateRequest(BaseModel):
    """Request to auto-populate a segment with subsystems and initial equipment."""
    spacecraft_class: str = "nano"  # nano|micro|small|medium|large
    include_equipment: bool = True  # Also add recommended components from KB
    # Add another spacecraft (system) under the segment even when it already has one
    new_system: bool = False
    system_name: str | None = None


# Standard subsystems per spacecraft class
_SUBSYSTEM_TEMPLATES: dict[str, list[dict]] = {
    "space": [
        {"name": "Payload", "domain": "payload"},
        {"name": "EPS", "domain": "power"},
        {"name": "AOCS", "domain": "aocs"},
        {"name": "Communications", "domain": "ttc"},
        {"name": "On-Board Computer", "domain": "obc"},
        {"name": "Thermal", "domain": "thermal"},
        {"name": "Structure", "domain": "structure"},
        {"name": "Propulsion", "domain": "propulsion"},
    ],
    "ground": [
        {"name": "Ground Station Antenna System", "domain": "ground_rf"},
        {"name": "Ground Station Electronics", "domain": "ground_rf"},
        {"name": "Mission Control Centre", "domain": "ground_ops"},
        {"name": "Ground Network & Communications", "domain": "ground_ops"},
    ],
}

# Default equipment per subsystem domain for CubeSat-class missions
_DEFAULT_EQUIPMENT: dict[str, list[str]] = {
    "power": ["bat-gom-nanopow-bpx", "eps-gom-nanopow-p60", "sp-gom-nanopow-p110"],
    "aocs": ["rw-cubew-medium", "st-cubespace-cubestar", "ss-nss-css-01", "mtq-isis-imtq"],
    "ttc": ["txr-endurosat-uhf-ii", "ant-endurosat-uhf-dipole"],
    "obc": ["obc-gom-nanomind-a3200"],
    "thermal": [],  # Thermal hardware depends heavily on the mission
    "structure": [],  # Structure is mission-specific
    "propulsion": [],  # Not all missions need propulsion
}

# Default equipment for ground segment
_DEFAULT_GROUND_EQUIPMENT: dict[str, list[str]] = {
    "ground_rf": ["gs-ant-uhf-crossyagi", "gs-rf-lna-uhf", "gs-bb-gnuradio-sdr"],
    "ground_ops": ["gs-sw-openc3", "gs-time-gpsdo"],
}

# SCDF-170 N1: class heritage (mass_kg, power_avg_w) per subsystem domain, used
# when a subsystem has no equipment to roll up. Order of magnitude values from
# CubeSat / SmallSat heritage (3U, ~50 kg, ~200 kg, ~800 kg, ~2.5 t buses).
_CLASS_HERITAGE_DEFAULTS: dict[str, dict[str, tuple[float, float]]] = {
    "nano":   {"payload": (1.0, 3.0), "power": (0.6, 0.5), "aocs": (0.5, 1.5), "ttc": (0.3, 2.0),
               "obc": (0.15, 0.5), "thermal": (0.1, 0.5), "structure": (0.8, 0.0), "propulsion": (0.5, 1.0)},
    "micro":  {"payload": (10.0, 20.0), "power": (6.0, 2.0), "aocs": (5.0, 8.0), "ttc": (3.0, 10.0),
               "obc": (2.0, 5.0), "thermal": (2.0, 5.0), "structure": (8.0, 0.0), "propulsion": (6.0, 5.0)},
    "small":  {"payload": (40.0, 60.0), "power": (25.0, 5.0), "aocs": (20.0, 25.0), "ttc": (10.0, 20.0),
               "obc": (6.0, 10.0), "thermal": (8.0, 15.0), "structure": (35.0, 0.0), "propulsion": (25.0, 10.0)},
    "medium": {"payload": (150.0, 200.0), "power": (90.0, 10.0), "aocs": (70.0, 60.0), "ttc": (30.0, 50.0),
               "obc": (15.0, 20.0), "thermal": (30.0, 40.0), "structure": (130.0, 0.0), "propulsion": (90.0, 20.0)},
    "large":  {"payload": (500.0, 600.0), "power": (280.0, 20.0), "aocs": (200.0, 150.0), "ttc": (80.0, 120.0),
               "obc": (40.0, 40.0), "thermal": (90.0, 100.0), "structure": (400.0, 0.0), "propulsion": (300.0, 40.0)},
}
_GROUND_HERITAGE_DEFAULTS: dict[str, tuple[float, float]] = {"ground_rf": (50.0, 500.0), "ground_ops": (0.0, 200.0)}

# SCDF-170 N3 → Nov 2026: the default interface set is no longer hard-coded here;
# populate-subsystems calls the rule-based proposer (services/interface_proposer.py,
# configs/interface_rules.yaml).


def _heritage_default(spacecraft_class: str, domain: str) -> tuple[float, float]:
    if domain in _GROUND_HERITAGE_DEFAULTS:
        return _GROUND_HERITAGE_DEFAULTS[domain]
    table = _CLASS_HERITAGE_DEFAULTS.get(spacecraft_class) or _CLASS_HERITAGE_DEFAULTS["nano"]
    return table.get(domain, (0.0, 0.0))


async def _roll_up_subsystems(subsystem_ids: dict[str, str], spacecraft_class: str) -> list[str]:
    """N1: give every subsystem a numeric ``mass_kg`` / ``power_avg_w``
    (sum of live children × quantity, else the class heritage default).
    Only ``None`` columns are filled; returns the ids that were updated."""
    updated: list[str] = []
    for domain, sid in subsystem_ids.items():
        sub = _elements.get(sid)
        if not sub or sub.get("deleted_at"):
            continue
        children = [e for e in _elements.values() if e.get("parent_id") == sid and not e.get("deleted_at")]
        default_mass, default_power = _heritage_default(spacecraft_class, domain)
        changed = False
        for col, default in (("mass_kg", default_mass), ("power_avg_w", default_power)):
            if sub.get(col) is not None:
                continue
            if children:
                sub[col] = round(sum((c.get(col) or 0.0) * (c.get("quantity") or 1) for c in children), 4)
            else:
                sub[col] = default
            changed = True
        if changed:
            sub["version"] = int(sub.get("version") or 1) + 1
            await db_update_element(sid, sub)
            updated.append(sid)
    return updated


@router.post("/studies/{study_id}/populate-subsystems")
async def populate_subsystems(
    study_id: str,
    parent_element_id: str = Query(..., description="ID of the segment (or of a spacecraft/system) to populate"),
    body: PopulateRequest = PopulateRequest(),
) -> dict:
    """Auto-populate a segment (or one of its systems) with standard subsystems and equipment.

    Product tree (ECSS-M-ST-10C; services/product_tree.py): segment → system (a spacecraft,
    a ground station) → subsystems → equipment. Given a segment, creates:
    1. A system element (e.g. "Spacecraft") under the segment — reuses the first one, unless
       ``new_system`` asks for another spacecraft
    2. Standard subsystem elements under the system
    3. Optionally, recommended equipment from the KB under each subsystem
    Given a system (a spacecraft), steps 2 and 3 run on it.

    This bridges the gap between "I have a mission concept" and "I have
    equipment in the tree that drives budgets".

    SCDF-170 N1/N3: every subsystem ends up with a numeric ``mass_kg`` /
    ``power_avg_w`` (children roll-up or class heritage default, so formulas
    like ``mass_kg * 1.2`` work) and the study gets the expected interfaces
    from the rule-based proposer (``configs/interface_rules.yaml``) as
    *suggested* links with exchange items, for the user to accept or reject.
    """
    parent = _elements.get(parent_element_id)
    if not parent:
        raise HTTPException(404, "Parent element not found")
    if parent["study_id"] != study_id:
        raise HTTPException(400, "Element does not belong to this study")

    if parent.get("element_type") not in ("segment", "system"):
        raise HTTPException(422, {"error": "product_tree_level", "message": {
            "en": "Populate a segment (it gets a spacecraft) or a spacecraft (it gets its subsystems).",
            "fr": "Peupler un segment (il reçoit un satellite) ou un satellite (il reçoit ses sous-systèmes)."}})
    from ..services.rule_inputs import effective_segment
    segment = effective_segment(parent, {e["id"]: e for e in _elements.values() if e.get("study_id") == study_id})
    if segment not in _SUBSYSTEM_TEMPLATES:
        segment = "space" if segment not in ("ground", "operations", "user") else "ground"
    subsystem_defs = _SUBSYSTEM_TEMPLATES.get(segment, _SUBSYSTEM_TEMPLATES["space"])

    created_elements: list[dict] = []

    # Check if there's already a system under this segment
    existing_children = [
        e for e in _elements.values()
        if e.get("parent_id") == parent_element_id
        and not e.get("deleted_at")
    ]

    # Create system element if none exists (or another one on request)
    system_id = None
    if parent.get("element_type") == "system":
        system_id = parent_element_id
        sys_el = parent
        if segment == "space" and not (sys_el.get("performance") or {}).get("spacecraft_class"):
            sys_el["performance"] = {**(sys_el.get("performance") or {}), "spacecraft_class": body.spacecraft_class}
            await db_update_element(system_id, sys_el)
    elif body.new_system or not any(c.get("element_type") == "system" for c in existing_children):
        n_sys = sum(1 for c in existing_children if c.get("element_type") == "system")
        default_name = "Spacecraft" if segment == "space" else "Ground Station"
        system_name = body.system_name or (default_name if n_sys == 0 else f"{default_name} {n_sys + 1}")
        system_el = {
            "id": uuid4().hex,
            "study_id": study_id,
            "name": system_name,
            "element_type": "system",
            "parent_id": parent_element_id,
            "segment": segment,
            "version": 1,
            "deleted_at": None,
            "margin_percent": 20.0,   # F3: no KB part, no TRL -> category D (margin_policy)
            "quantity": parent.get("quantity", 1),
            # remembered so later proposer runs use the same class defaults (rails, bus, band)
            "performance": {"spacecraft_class": body.spacecraft_class} if segment == "space" else None,
        }
        await db_create_element(system_el)
        _elements[system_el["id"]] = system_el
        created_elements.append(system_el)
        system_id = system_el["id"]
    else:
        from ..services.product_tree import is_misplaced_subsystem
        kids_of: dict[str, list[dict]] = {}
        for e in _elements.values():
            if e.get("parent_id") and not e.get("deleted_at"):
                kids_of.setdefault(e["parent_id"], []).append(e)
        systems = [c for c in existing_children if c.get("element_type") == "system"]
        system_id = next((c["id"] for c in systems if not is_misplaced_subsystem(c, kids_of)), systems[0]["id"])
        sys_el = _elements[system_id]
        if segment == "space" and not (sys_el.get("performance") or {}).get("spacecraft_class"):
            sys_el["performance"] = {**(sys_el.get("performance") or {}), "spacecraft_class": body.spacecraft_class}
            await db_update_element(system_id, sys_el)

    # Create subsystems
    subsystem_ids: dict[str, str] = {}
    existing_subsystems = [
        e for e in _elements.values()
        if e.get("parent_id") == system_id
        and not e.get("deleted_at")
        and e.get("element_type") == "subsystem"
    ]
    existing_domains = {e.get("subsystem_domain") for e in existing_subsystems}

    for i, sub_def in enumerate(subsystem_defs):
        if sub_def["domain"] in existing_domains:
            # Already exists — use it
            match = next(e for e in existing_subsystems if e.get("subsystem_domain") == sub_def["domain"])
            subsystem_ids[sub_def["domain"]] = match["id"]
            continue

        sub_el = {
            "id": uuid4().hex,
            "study_id": study_id,
            "name": sub_def["name"],
            "element_type": "subsystem",
            "parent_id": system_id,
            "segment": segment,
            "subsystem_domain": sub_def["domain"],
            "version": 1,
            "deleted_at": None,
            "margin_percent": 20.0,   # F3: no KB part, no TRL -> category D (margin_policy)
            "diagram_x": 80 + (i % 4) * 200,
            "diagram_y": 40 + (i // 4) * 140,
        }
        await db_create_element(sub_el)
        _elements[sub_el["id"]] = sub_el
        created_elements.append(sub_el)
        subsystem_ids[sub_def["domain"]] = sub_el["id"]

    # Add default equipment from KB
    equipment_count = 0
    equip_map = (
        _DEFAULT_EQUIPMENT if segment == "space"
        else _DEFAULT_GROUND_EQUIPMENT if segment == "ground"
        else {}
    )
    if body.include_equipment and equip_map:
        for domain, kb_ids in equip_map.items():
            parent_sub_id = subsystem_ids.get(domain)
            if not parent_sub_id or not kb_ids:
                continue

            # Check existing components in this subsystem
            existing_comps = [
                e for e in _elements.values()
                if e.get("parent_id") == parent_sub_id
                and not e.get("deleted_at")
                and e.get("element_type") == "component"
            ]
            if existing_comps:
                continue  # Don't overwrite existing equipment selections

            for kb_id in kb_ids:
                kb_data = _lookup_kb_component(kb_id)
                if not kb_data:
                    continue
                comp_el = {
                    "id": uuid4().hex,
                    "study_id": study_id,
                    "name": kb_data.get("name") or kb_data.get("part_number", kb_id),
                    "element_type": "component",
                    "parent_id": parent_sub_id,
                    "segment": segment,
                    "subsystem_domain": domain,
                    "kb_component_id": kb_id,
                    "mass_kg": kb_data.get("mass_kg"),
                    "power_avg_w": kb_data.get("power_avg_w"),
                    "cost_recurring_keur": kb_data.get("cost_recurring_keur"),
                    "trl": kb_data.get("trl"),
                    "manufacturer": kb_data.get("manufacturer"),
                    "performance": kb_data.get("performance"),
                    # F4: the rest of the part's facts (dims, form factor, interfaces, temps)
                    "part_number": kb_data.get("part_number"),
                    "power_peak_w": kb_data.get("power_peak_w"),
                    "dimensions_mm": kb_data.get("dimensions_mm"),
                    "heritage_json": kb_data.get("heritage_json"),
                    "kb_spec": kb_data.get("kb_spec"),
                    "quantity": 1,
                    "version": 1,
                    "deleted_at": None,
                }
                _sync_maturity(comp_el)
                await db_create_element(comp_el)
                _elements[comp_el["id"]] = comp_el
                created_elements.append(comp_el)
                equipment_count += 1

    # N1: roll-up / heritage defaults so every subsystem has numeric mass & power
    rolled_up = await _roll_up_subsystems(subsystem_ids, body.spacecraft_class)

    # N3: expected interfaces from the rule set (suggested baseline, with exchange items)
    created_interfaces: list[dict] = []
    proposal: dict = {}
    try:
        from .interfaces import run_proposer
        proposal = await run_proposer(study_id, spacecraft_class=body.spacecraft_class)
        created_interfaces = proposal.get("created", [])
    except Exception:
        logger.exception("populate-subsystems: interface proposal failed for %s", study_id)

    # Broadcast
    from .ws import _broadcast_study
    try:
        await _broadcast_study(study_id, {
            "type": "elements_populated",
            "count": len(created_elements),
            "interfaces": len(created_interfaces),
        })
    except Exception:
        pass

    return {
        "created": len(created_elements),
        "system_id": system_id,
        "subsystem_ids": subsystem_ids,
        "equipment_count": equipment_count,
        "rolled_up": rolled_up,
        "interfaces_created": len(created_interfaces),
        "interface_ids": [i["id"] for i in created_interfaces],
        "interfaces_unmet": proposal.get("unmet", []),
        "interface_conflicts": proposal.get("conflicts", []),
        "message": (f"Created {len(created_elements)} elements ({equipment_count} equipment items from KB), "
                    f"{len(created_interfaces)} interfaces"),
    }


# ─── wave 3, step 0: the study's margin hold and the allocation ledger (A) ─────────────

@router.get("/studies/{study_id}/margin-policy")
async def get_margin_policy(study_id: str) -> dict:
    """The study's own margin choices (``study.margin_policy``) and the ladder they sit on."""
    from ..services.margin_policy import ladder
    from ._lookup import study_or_404
    study = study_or_404(study_id)
    return {"study_id": study_id, "margin_policy": dict(getattr(study, "margin_policy", None) or {}),
            "ladder": ladder()}


@router.put("/studies/{study_id}/margin-policy")
async def put_margin_policy(study_id: str, body: dict[str, Any]) -> dict:
    """Set the study's margin hold: ``{"study_override": {"percent": 20, "through_gate": "pdr",
    "resources": ["mass", "power"], "rationale": "..."}}`` (``{"study_override": null}`` clears it).
    The roll-up applies it (``services/rollup.margin_hold``); the ladder is unchanged."""
    from ..db.study_repo import db_save_study
    from ..services import rule_config as rc
    from ..services.margin_policy import LADDER_GATES
    from ._lookup import study_or_404
    study = study_or_404(study_id)
    pol = dict(getattr(study, "margin_policy", None) or {})
    if "study_override" in body:
        ov = body.get("study_override")
        if ov is None:
            pol.pop("study_override", None)
        else:
            if not isinstance(ov, dict):
                raise HTTPException(422, "study_override must be an object or null")
            lim = rc.load("margin_policy").get("study_override") or {}
            try:
                pct = float(ov.get("percent"))
            except (TypeError, ValueError):
                raise HTTPException(422, "study_override.percent must be a number")
            if not float(lim.get("min_percent", 0)) <= pct <= float(lim.get("max_percent", 50)):
                raise HTTPException(422, f"study_override.percent must be within {lim.get('min_percent', 0)}"
                                         f"–{lim.get('max_percent', 50)} %")
            through = str(ov.get("through_gate") or "").strip().lower() or None
            if through is not None and through not in LADDER_GATES:
                raise HTTPException(422, f"through_gate must be one of {list(LADDER_GATES)}")
            res = [r for r in (ov.get("resources") or ["mass", "power"]) if r in ("mass", "power")]
            pol["study_override"] = {"percent": pct, "through_gate": through, "resources": res or ["mass", "power"],
                                     "rationale": str(ov.get("rationale") or "")[:2000]}
    study.margin_policy = pol
    await db_save_study(study)
    return {"study_id": study_id, "margin_policy": pol}


# ─── wave 3 (3.A2): allocation ledger with owner sign-off ────────────────────

async def _ar_sync(study_id: str, *, create: bool = True) -> None:
    """Rule AR-01 (R, 3.R3) after a ledger change: one entry point, never raises."""
    from ..services.allocation_requirements import ledger_changed
    await ledger_changed(study_id, create=create)


async def _ledger_line(study_id: str, line_id: str) -> dict:
    from ..db.models_alloc import AllocationLedgerRow
    from ..services import study_rows
    from ._lookup import study_or_404
    study_or_404(study_id)
    line = await study_rows.get_row(AllocationLedgerRow, line_id)
    if line is None or line.get("study_id") != study_id:
        raise HTTPException(404, "allocation line not found")
    return line


async def _ledger_actor(request: Request, study_id: str, owner_seat: str | None) -> dict:
    """Who acts on a ledger line: ``{"mode": open|owner|other, "by", "ctx"}``. Without seats the
    study is open (the body's ``seat`` names the actor); with seats the active seat must hold the
    line's owner seat (or be the instructor) to agree or edit directly."""
    from ..seats import config as seat_cfg
    from ..seats.service import seat_ctx
    ctx = await seat_ctx(request, study_id)
    if not ctx.enabled:
        return {"mode": "open", "by": "", "ctx": ctx}
    owner = seat_cfg.resolve_in_study(owner_seat, seat_cfg.study_seats(ctx.state.get("groups") or [])) or owner_seat
    name = ctx.person.name or ctx.person.id
    if ctx.instructor or (owner and ctx.holds(owner)):
        return {"mode": "owner", "by": f"{owner or 'instructor'} ({name})", "ctx": ctx, "owner": owner}
    return {"mode": "other", "by": f"{ctx.active or ''} ({name})", "ctx": ctx, "owner": owner}


@router.get("/studies/{study_id}/allocation-ledger")
async def list_allocation_ledger(study_id: str) -> dict:
    """The ledger lines (``allocation_ledger``) with the Systems reserve, the closure per resource
    and the counts by type and state."""
    from ..services import allocation_ledger as al
    from ._lookup import study_or_404
    study_or_404(study_id)
    return await al.list_lines(study_id)


@router.get("/studies/{study_id}/allocation-ledger/status")
async def allocation_ledger_status(study_id: str) -> dict:
    """Readiness evidence: mass and power lines agreed for every space subsystem, closure, coverage."""
    from ..services import allocation_ledger as al
    from ._lookup import study_or_404
    study_or_404(study_id)
    return await al.status(study_id)


@router.post("/studies/{study_id}/allocation-ledger")
async def create_ledger_line(study_id: str, body: dict[str, Any], request: Request) -> dict:
    """A new line, proposed (Systems offers it; the owner seat agrees it)."""
    from ..services import allocation_ledger as al
    from ._lookup import study_or_404
    study_or_404(study_id)
    actor = await _ledger_actor(request, study_id, body.get("owner_seat"))
    try:
        row = await al.create_line(study_id, body, by=actor["by"] or str(body.get("seat") or ""))
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    await _ar_sync(study_id)
    return row


@router.post("/studies/{study_id}/allocation-ledger/import")
async def import_ledger(study_id: str, body: dict[str, Any]) -> dict:
    """Every allocation of a ``budgets.yaml`` document in one call (seed S2):
    ``{"budgets": {...}, "agree": true, "replace": true}``."""
    from ..services import allocation_ledger as al
    from ._lookup import study_or_404
    study_or_404(study_id)
    budgets = body.get("budgets") or body.get("document")
    if not isinstance(budgets, dict):
        raise HTTPException(422, "budgets must be the budgets.yaml document (an object)")
    res = await al.import_budgets(study_id, budgets, agree=bool(body.get("agree")),
                                  replace=body.get("replace", True) is not False, by=str(body.get("by") or ""))
    # the baseline rows may arrive after the ledger (seed S2 → S3): mark, do not create
    await _ar_sync(study_id, create=False)
    return res


@router.post("/studies/{study_id}/allocation-ledger/propose")
async def propose_ledger(study_id: str) -> dict:
    """Mass and orbit-average power lines per space subsystem from the roll-up, proposed."""
    from ..services import allocation_ledger as al
    from ._lookup import study_or_404
    study_or_404(study_id)
    res = await al.propose(study_id)
    await _ar_sync(study_id)
    return res


@router.patch("/studies/{study_id}/allocation-ledger/{line_id}")
async def update_ledger_line(study_id: str, line_id: str, body: dict[str, Any], request: Request):
    """Edit a line. The owner seat edits directly (the line stays agreed by it); another seat's
    edit becomes a pending change for the owner (409 ``owned_by_other_seat`` first, then 202 with
    ``pending_change`` once the request carries the review confirmation), as for element fields."""
    from ..services import allocation_ledger as al
    line = await _ledger_line(study_id, line_id)
    fields = {k: v for k, v in body.items() if k in al.EDITABLE}
    why = str(body.get("why") or body.get("rationale_change") or "")
    actor = await _ledger_actor(request, study_id, line.get("owner_seat"))
    if actor["mode"] == "open":
        by = str(body.get("seat") or "")
        return await al.update_line(line, fields, by=by, by_owner=bool(by) and by == line.get("owner_seat"), why=why)
    if actor["mode"] == "owner":
        return await al.update_line(line, fields, by=actor["by"], by_owner=True, why=why)
    from ..seats import config as seat_cfg
    from ..seats.identity import confirmed_review
    ctx, owner = actor["ctx"], actor["owner"]
    if not (ctx.instructor or ctx.active_kind in seat_cfg.EDITING_KINDS):
        raise HTTPException(403, {"code": "read_only_seat", "message": "Your seat cannot edit allocations"})
    if not confirmed_review(request):
        raise HTTPException(409, {"code": "owned_by_other_seat", "owner_seat": owner,
                                  "owner_label": seat_cfg.label(owner) if owner else None,
                                  "message": f"Owned by {seat_cfg.label(owner)['en'] if owner else 'another seat'}"
                                             " — your change goes to them for review",
                                  "fields": list(fields)})
    from fastapi.encoders import jsonable_encoder
    from fastapi.responses import JSONResponse
    from ..seats import store as seat_store
    from ..seats.router import broadcast_team
    by_seat = ctx.active or ("instructor" if ctx.instructor else "")
    old = {k: line.get(k) for k in fields}
    pc = await seat_store.add_pending({
        "study_id": study_id, "owner_seat": owner, "kind": "allocation_ledger",
        "element_id": line.get("element_id") or line_id,
        "element_name": f"{line.get('element_code') or ''} {line.get('budget_type')} allocation".strip(),
        "param_keys": [f"allocation.{line.get('element_code')}.{line.get('budget_type')}.{k}" for k in fields],
        "old": jsonable_encoder(old),
        "new": jsonable_encoder({"_entity": "allocation_ledger", "_id": line_id, **fields, "why": why}),
        "option_id": None, "by_person": ctx.person.id, "by_name": ctx.person.name, "by_seat": by_seat})
    await seat_store.log_event(study_id, by_seat, ctx.person, "propose", pc["element_name"], {
        "pending_id": pc["id"], "kind": "allocation_ledger", "line_id": line_id, "owner_seat": owner,
        "old": pc["old"], "new": pc["new"]})
    try:
        request.state.seat_logged = True
    except Exception:  # noqa: BLE001
        pass
    await broadcast_team(study_id, "pending")
    data = dict(line.get("data_json") or {})
    data["pending_change_id"] = pc["id"]
    from ..db.models_alloc import AllocationLedgerRow
    from ..services import study_rows
    line = await study_rows.update_row(AllocationLedgerRow, line_id, {"data_json": data}) or line
    return JSONResponse(status_code=202, content=jsonable_encoder(
        {**line, "pending_change": {**pc, "owner_label": seat_cfg.label(owner) if owner else None}}))


@router.post("/studies/{study_id}/allocation-ledger/{line_id}/agree")
async def agree_ledger_line(study_id: str, line_id: str, request: Request, body: dict[str, Any] | None = None) -> dict:
    """The owner seat agrees its line (403 ``not_owner`` from another seat)."""
    from ..services import allocation_ledger as al
    line = await _ledger_line(study_id, line_id)
    actor = await _ledger_actor(request, study_id, line.get("owner_seat"))
    if actor["mode"] == "other":
        raise HTTPException(403, {"code": "not_owner", "owner_seat": actor["owner"],
                                  "message": "Only the owner seat agrees its allocation"})
    by = actor["by"] or str((body or {}).get("seat") or line.get("owner_seat") or "")
    row = await al.agree(line, by)
    await _ar_sync(study_id, create=False)
    return row


@router.post("/studies/{study_id}/allocation-ledger/{line_id}/dispute")
async def dispute_ledger_line(study_id: str, line_id: str, body: dict[str, Any], request: Request) -> dict:
    """The owner seat disputes its line, with a reason (the line is renegotiated)."""
    from ..services import allocation_ledger as al
    line = await _ledger_line(study_id, line_id)
    reason = str(body.get("reason") or "").strip()
    if not reason:
        raise HTTPException(422, "a dispute needs a reason")
    actor = await _ledger_actor(request, study_id, line.get("owner_seat"))
    if actor["mode"] == "other":
        raise HTTPException(403, {"code": "not_owner", "owner_seat": actor["owner"],
                                  "message": "Only the owner seat disputes its allocation"})
    by = actor["by"] or str(body.get("seat") or line.get("owner_seat") or "")
    return await al.dispute(line, by, reason)


@router.delete("/studies/{study_id}/allocation-ledger/{line_id}")
async def delete_ledger_line(study_id: str, line_id: str) -> dict:
    from ..db.models_alloc import AllocationLedgerRow
    from ..services import allocation_ledger as al
    from ..services import study_rows
    line = await _ledger_line(study_id, line_id)
    await study_rows.delete_rows(AllocationLedgerRow, study_id, ids=[line["id"]])
    await al.refresh_reserves(study_id)
    await _ar_sync(study_id, create=False)
    return {"deleted": line_id}

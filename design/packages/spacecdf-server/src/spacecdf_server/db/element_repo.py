"""Async repository for DesignElement and ElementInterface persistence.

Write-through cache: the in-memory dicts in elements.py are the primary
read path; this module ensures durability by mirroring every mutation
to the database. On startup, existing rows are loaded back into memory.

A failed write is not swallowed (owner ruling 2026-12-14): it is logged, the cache entries it
touched are put back to what the database holds, and ``db.errors.PersistenceError`` is raised,
which the application answers with 503 ``database_write_failed``. Only the explicit memory-only
mode (``SPACECDF_MEMORY_ONLY=1``) keeps the old behaviour. A failed load at start-up still logs
and returns what it has; the start-up check in ``app.py`` refuses to start without a database.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import select, update as sa_update

from .engine import get_engine, get_session_factory
from .models import Base, DesignElementRow, ElementInterfaceRow

logger = logging.getLogger(__name__)


# ── Column mapping helpers ──────────────────────────────────────────────
# The in-memory dicts use flat keys (e.g. "performance", "dimensions",
# "properties") while the ORM columns use _json suffixes.

_ELEMENT_JSON_FIELDS = {
    "performance": "performance_json",
    "dimensions_mm": "dimensions_json",
    "kb_spec": "kb_spec_json",
}

_INTERFACE_JSON_FIELDS = {
    "properties": "properties_json",
    "rationale": "rationale_json",
}


def _dict_to_element_row_kwargs(d: dict) -> dict:
    """Convert an in-memory element dict to DesignElementRow column kwargs."""
    skip = {"children"}
    kw = {}
    for k, v in d.items():
        if k in skip:
            continue
        col = _ELEMENT_JSON_FIELDS.get(k, k)
        # Only set columns that actually exist on the model
        if hasattr(DesignElementRow, col):
            kw[col] = v
    return kw


def _element_row_to_dict(row: DesignElementRow) -> dict:
    """Convert a DesignElementRow to the flat dict format used in-memory."""
    d: dict = {}
    for c in DesignElementRow.__table__.columns:
        val = getattr(row, c.key)
        d[c.key] = val
    # Re-map JSON columns to the API-level keys
    d["performance"] = d.pop("performance_json", None)
    d["dimensions_mm"] = d.pop("dimensions_json", None)
    d["kb_spec"] = d.pop("kb_spec_json", None)
    # deleted_at: keep as ISO string or None for consistency with router
    if d.get("deleted_at") and isinstance(d["deleted_at"], datetime):
        d["deleted_at"] = d["deleted_at"].isoformat()
    return d


def _dict_to_interface_row_kwargs(d: dict) -> dict:
    # ``type`` is the API alias of the ``interface_type`` column (Nov 2026 contract)
    skip = {"children", "type"}
    kw = {}
    for k, v in d.items():
        if k in skip:
            continue
        col = _INTERFACE_JSON_FIELDS.get(k, k)
        if hasattr(ElementInterfaceRow, col):
            kw[col] = v
    return kw


def _interface_row_to_dict(row: ElementInterfaceRow) -> dict:
    d: dict = {}
    for c in ElementInterfaceRow.__table__.columns:
        val = getattr(row, c.key)
        d[c.key] = val
    d["properties"] = d.pop("properties_json", None)
    d["rationale"] = d.pop("rationale_json", None)
    if d.get("deleted_at") and isinstance(d["deleted_at"], datetime):
        d["deleted_at"] = d["deleted_at"].isoformat()
    # Canonical type / status / origin on read (old spellings migrated, Nov 2026)
    from ..services.interface_model import normalise_interface
    return normalise_interface(d)


async def _mirror_parameters(element_dict: dict) -> None:
    """SCDF-160 §1.5: write-through the six well-known columns into
    ElementParameterRow. Non-fatal — the element write already succeeded."""
    try:
        from .parameter_repo import mirror_well_known_columns
        await mirror_well_known_columns(element_dict)
    except Exception:
        logger.exception("parameter mirroring failed for %s", element_dict.get("id"))



# ── Failed writes (owner ruling 2026-12-14) ─────────────────────────────

#: rows whose cache entry could not be put back after a failed write; retried before the next write
_unsynced: dict[str, set] = {"element": set(), "interface": set(), "allocation": set()}


async def _resync(kind: str, ids) -> bool:
    """Put the cache entries of ``ids`` back to what the database holds (the callers change the
    cache first, then write). Returns False when the database could not be read either; the ids
    are then remembered and retried before the next write."""
    ids = [i for i in ids if i]
    if not ids:
        return True
    try:
        from ..routers import elements as er
        factory = get_session_factory()
        async with factory() as session:
            if kind == "element":
                rows = (await session.execute(select(DesignElementRow).where(DesignElementRow.id.in_(ids)))).scalars().all()
                found = {r.id: r for r in rows}
                for i in ids:
                    r = found.get(i)
                    if r is None or r.deleted_at is not None:
                        er._elements.pop(i, None)
                    else:
                        er._elements[i] = _element_row_to_dict(r)
            elif kind == "interface":
                rows = (await session.execute(select(ElementInterfaceRow).where(ElementInterfaceRow.id.in_(ids)))).scalars().all()
                found = {r.id: r for r in rows}
                for i in ids:
                    r = found.get(i)
                    if r is None or r.deleted_at is not None:
                        er._interfaces.pop(i, None)
                    else:
                        er._interfaces[i] = _interface_row_to_dict(r)
            else:
                from .models import BudgetAllocationRow
                keys = {tuple(k) for k in ids}
                els = {k[0] for k in keys}
                rows = (await session.execute(select(BudgetAllocationRow).where(
                    BudgetAllocationRow.element_id.in_(els)).order_by(BudgetAllocationRow.id))).scalars().all()
                stored = {(r.element_id, r.budget_type): budget_allocation_row_to_dict(r) for r in rows}
                er._budget_allocations[:] = [a for a in er._budget_allocations
                                             if (a["element_id"], a["budget_type"]) not in keys]
                er._budget_allocations.extend(v for k, v in stored.items() if k in keys)
        _unsynced[kind].difference_update(ids if kind != "allocation" else {tuple(k) for k in ids})
        return True
    except Exception:  # noqa: BLE001 — the database cannot be read either
        logger.exception("cache of %s %s could not be put back after a failed write", kind, ids)
        _unsynced[kind].update(ids if kind != "allocation" else {tuple(k) for k in ids})
        return False


async def _retry_unsynced() -> None:
    for kind, ids in _unsynced.items():
        if ids:
            await _resync(kind, list(ids))


async def _failed(op: str, exc: Exception, kind: str, ids) -> None:
    """A write failed: log it, put the cache back, and fail the request. In memory-only mode
    (no database on purpose) the cached change stands, as before."""
    from .errors import PersistenceError, memory_only
    if memory_only():
        logger.warning("%s failed (memory-only mode: the change is kept in memory): %s", op, type(exc).__name__)
        return
    logger.exception("%s failed for %s", op, ids)
    synced = await _resync(kind, ids)
    from sqlalchemy.exc import DataError, DBAPIError, IntegrityError, StatementError
    if isinstance(exc, (IntegrityError, DataError)) or (isinstance(exc, StatementError)
                                                         and not isinstance(exc, DBAPIError)):
        # the request's own data was refused (a value the database cannot bind, a duplicate key):
        # the cache is back in step and the error goes on as it is (422 ``bad_input`` on the
        # routes with a free-form body, ``app._bad_body``), since the database itself is working
        raise exc
    raise PersistenceError(op, exc, synced=synced) from exc


# ── Public API ──────────────────────────────────────────────────────────

async def load_all_elements() -> tuple[dict[str, dict], dict[str, dict]]:
    """Load all non-deleted elements and interfaces from DB into dicts.

    Returns (elements_dict, interfaces_dict) keyed by id.
    """
    elements: dict[str, dict] = {}
    interfaces: dict[str, dict] = {}
    try:
        factory = get_session_factory()
        async with factory() as session:
            # Elements — exclude soft-deleted
            result = await session.execute(
                select(DesignElementRow).where(DesignElementRow.deleted_at.is_(None))
            )
            for row in result.scalars():
                d = _element_row_to_dict(row)
                elements[d["id"]] = d

            # Interfaces — exclude soft-deleted
            result = await session.execute(
                select(ElementInterfaceRow).where(ElementInterfaceRow.deleted_at.is_(None))
            )
            for row in result.scalars():
                d = _interface_row_to_dict(row)
                interfaces[d["id"]] = d

        logger.info(
            "Loaded %d elements and %d interfaces from DB",
            len(elements), len(interfaces),
        )
    except Exception:
        logger.exception("Failed to load elements from DB — starting with empty cache")
    return elements, interfaces


async def db_create_element(element_dict: dict) -> None:
    """Persist a new element to the database."""
    await _retry_unsynced()
    try:
        factory = get_session_factory()
        async with factory() as session:
            row = DesignElementRow(**_dict_to_element_row_kwargs(element_dict))
            session.add(row)
            await session.commit()
    except Exception as exc:
        await _failed("db_create_element", exc, "element", [element_dict.get("id")])
        return
    await _mirror_parameters(element_dict)


async def db_update_element(element_id: str, full_dict: dict) -> None:
    """Update an existing element row with the full current state."""
    await _retry_unsynced()
    try:
        factory = get_session_factory()
        async with factory() as session:
            kw = _dict_to_element_row_kwargs(full_dict)
            kw.pop("id", None)  # Don't update PK
            kw["updated_at"] = datetime.now(timezone.utc)
            stmt = (
                sa_update(DesignElementRow)
                .where(DesignElementRow.id == element_id)
                .values(**kw)
            )
            await session.execute(stmt)
            await session.commit()
    except Exception as exc:
        await _failed("db_update_element", exc, "element", [element_id])
        return
    await _mirror_parameters({**full_dict, "id": element_id})


async def db_soft_delete_element(element_id: str, deleted_at_iso: str) -> None:
    """Set deleted_at on an element row."""
    await _retry_unsynced()
    try:
        factory = get_session_factory()
        async with factory() as session:
            stmt = (
                sa_update(DesignElementRow)
                .where(DesignElementRow.id == element_id)
                .values(deleted_at=datetime.fromisoformat(deleted_at_iso))
            )
            await session.execute(stmt)
            await session.commit()
    except Exception as exc:
        await _failed("db_soft_delete_element", exc, "element", [element_id])


async def db_create_interface(interface_dict: dict) -> None:
    """Persist a new interface to the database."""
    await _retry_unsynced()
    try:
        factory = get_session_factory()
        async with factory() as session:
            row = ElementInterfaceRow(**_dict_to_interface_row_kwargs(interface_dict))
            session.add(row)
            await session.commit()
    except Exception as exc:
        await _failed("db_create_interface", exc, "interface", [interface_dict.get("id")])


async def db_update_interface(interface_id: str, full_dict: dict) -> None:
    """Persist the full in-memory interface dict (write-through, SCDF-160 §1.2)."""
    await _retry_unsynced()
    try:
        factory = get_session_factory()
        async with factory() as session:
            kw = _dict_to_interface_row_kwargs(full_dict)
            kw.pop("id", None)
            kw.pop("created_at", None)
            kw["updated_at"] = datetime.now(timezone.utc)
            if isinstance(kw.get("deleted_at"), str):
                kw["deleted_at"] = datetime.fromisoformat(kw["deleted_at"])
            stmt = sa_update(ElementInterfaceRow).where(ElementInterfaceRow.id == interface_id).values(**kw)
            await session.execute(stmt)
            await session.commit()
    except Exception as exc:
        await _failed("db_update_interface", exc, "interface", [interface_id])


async def db_soft_delete_interface(interface_id: str, deleted_at_iso: str) -> None:
    """Set deleted_at on an interface row."""
    await _retry_unsynced()
    try:
        factory = get_session_factory()
        async with factory() as session:
            stmt = (
                sa_update(ElementInterfaceRow)
                .where(ElementInterfaceRow.id == interface_id)
                .values(deleted_at=datetime.fromisoformat(deleted_at_iso))
            )
            await session.execute(stmt)
            await session.commit()
    except Exception as exc:
        await _failed("db_soft_delete_interface", exc, "interface", [interface_id])


async def db_bulk_create_elements(element_dicts: list[dict]) -> None:
    """Persist multiple elements in a single transaction (used by seed)."""
    if not element_dicts:
        return
    try:
        factory = get_session_factory()
        async with factory() as session:
            for d in element_dicts:
                session.add(DesignElementRow(**_dict_to_element_row_kwargs(d)))
            await session.commit()
        logger.info("Bulk-created %d elements in DB", len(element_dicts))
    except Exception as exc:
        await _failed("db_bulk_create_elements", exc, "element", [d.get("id") for d in element_dicts])


async def db_bulk_create_interfaces(interface_dicts: list[dict]) -> None:
    """Persist multiple interfaces in a single transaction (used by seed)."""
    if not interface_dicts:
        return
    try:
        factory = get_session_factory()
        async with factory() as session:
            for d in interface_dicts:
                session.add(ElementInterfaceRow(**_dict_to_interface_row_kwargs(d)))
            await session.commit()
        logger.info("Bulk-created %d interfaces in DB", len(interface_dicts))
    except Exception as exc:
        await _failed("db_bulk_create_interfaces", exc, "interface", [d.get("id") for d in interface_dicts])


def budget_allocation_row_to_dict(row) -> dict:
    """The cache form of a ``BudgetAllocationRow`` (same keys as ``POST /elements/{id}/allocations``)."""
    return {
        "element_id": row.element_id, "study_id": row.study_id, "budget_type": row.budget_type,
        "allocation_value": row.allocation_value, "unit": row.unit or "", "source": row.source or "manual",
        "rationale": row.rationale or "",
    }


async def load_all_budget_allocations(element_ids: set[str] | None = None) -> list[dict]:
    """Every persisted budget allocation (W1.02: reloaded at start-up).

    With ``element_ids``, allocations of elements that are not loaded (soft-deleted)
    are skipped. Duplicates for one (element, budget type) keep the newest row.
    """
    from .models import BudgetAllocationRow
    out: dict[tuple[str, str], dict] = {}
    try:
        factory = get_session_factory()
        async with factory() as session:
            result = await session.execute(
                select(BudgetAllocationRow).order_by(BudgetAllocationRow.id))
            for row in result.scalars():
                if element_ids is not None and row.element_id not in element_ids:
                    continue
                out[(row.element_id, row.budget_type)] = budget_allocation_row_to_dict(row)
    except Exception:
        logger.exception("Failed to load budget allocations from DB")
    return list(out.values())


async def db_upsert_budget_allocation(alloc: dict) -> None:
    """Persist a budget allocation to DB (upsert by element_id + budget_type)."""
    await _retry_unsynced()
    from .models import BudgetAllocationRow
    try:
        factory = get_session_factory()
        async with factory() as session:
            # Delete existing for same element + type
            from sqlalchemy import delete
            await session.execute(
                delete(BudgetAllocationRow).where(
                    BudgetAllocationRow.element_id == alloc["element_id"],
                    BudgetAllocationRow.budget_type == alloc["budget_type"],
                )
            )
            session.add(BudgetAllocationRow(
                study_id=alloc["study_id"],
                element_id=alloc["element_id"],
                budget_type=alloc["budget_type"],
                allocation_value=alloc["allocation_value"],
                unit=alloc.get("unit", ""),
                source=alloc.get("source", "manual"),
                rationale=alloc.get("rationale", ""),
            ))
            await session.commit()
        logger.info("Persisted budget allocation %s/%s", alloc["element_id"], alloc["budget_type"])
    except Exception as exc:
        await _failed("db_upsert_budget_allocation", exc, "allocation", [(alloc["element_id"], alloc["budget_type"])])


async def db_delete_budget_allocation(element_id: str, budget_type: str) -> None:
    """Remove a budget allocation row (an explicit user action: delete or move)."""
    await _retry_unsynced()
    from .models import BudgetAllocationRow
    try:
        factory = get_session_factory()
        async with factory() as session:
            from sqlalchemy import delete
            await session.execute(
                delete(BudgetAllocationRow).where(
                    BudgetAllocationRow.element_id == element_id,
                    BudgetAllocationRow.budget_type == budget_type,
                )
            )
            await session.commit()
    except Exception as exc:
        await _failed("db_delete_budget_allocation", exc, "allocation", [(element_id, budget_type)])

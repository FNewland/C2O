"""Section ``rollup``: mass, power and form factor from services/rollup.py (the one roll-up).
Owner: X (export core); the roll-up rules themselves are services/rollup.py."""
from __future__ import annotations


def empty() -> dict:
    return {"mass": {}, "power": {}, "form_factor": None, "form_factor_source": "unknown", "warnings": [],
            "stack_waiver": None}


async def collect(ctx) -> dict:
    from ...rollup import compute
    ru = await compute(ctx.study_id, gate=ctx.gate)
    ctx.cache["rollup"] = ru
    out = ru.as_dict()
    # P10 (owner ruling 2026-12-14): a stack layout approved while fit checks fail carries a
    # waiver (who, when, why); the review packs show it beside the mass budget.
    out["stack_waiver"] = await _stack_waiver(ctx.study_id)
    return out


async def _stack_waiver(study_id: str) -> dict | None:
    """The waiver of the approved CubeSat stack layout, with the names of the checks it covers."""
    try:
        from ....routers.stack import _context, _evaluate
        from ... import stack_builder as sb
        sctx = await _context(study_id, None)
        approved = (sctx.get("layout") or {}).get("approved")
        if not approved or not approved.get("waiver"):
            return None
        w = dict(approved["waiver"])
        labels: dict[str, dict] = {}
        if sb.applicable(sctx.get("ff")):
            real = _evaluate(approved, sb.collect_units(sctx["elements"]),
                             sb.envelope(approved.get("form_factor") or sctx["ff"]), sctx) or {}
            labels = {c.get("id"): c.get("label") or {} for c in real.get("checks") or []}
        w["check_labels"] = {cid: labels.get(cid) or {} for cid in w.get("checks") or []}
        return w
    except Exception:  # noqa: BLE001 — no stack layout: nothing to show
        return None

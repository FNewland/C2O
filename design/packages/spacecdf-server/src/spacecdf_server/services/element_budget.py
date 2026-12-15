"""The Budget tab's roll-up of one element: its children, their margins and allocations.

``compute(element_id, budget_type, elements, allocations, ...)`` is what
``GET /api/elements/{id}/budget/{type}`` returns (the route in ``routers/elements.py`` passes
the caches in). Rules, each stated once here (logic audit 2026-12-14):

* **Where a kind applies**: ``services/budget_levels.py``. On an element where the kind does not
  apply the answer has ``applicable: false``, no lines and no allocation; a value stored there
  before the rule is returned as ``set_aside`` and is never compared with anything.
* **Lines**: the live product children of the element. Modes, logical and software elements are
  not products and are never a line.
* **Most detailed level wins** (the rule of ``rule_inputs.leaves_with`` and of the study roll-up):
  an element's own estimate counts until something below it carries a value, so a subsystem
  estimate and its equipment are never both counted, and adding an empty block below an estimate
  does not erase it.
* **Quantity**: the value of ONE instance of an element is the sum over its children of
  (one instance of the child × the child's quantity). A line shows one instance (``per_unit``)
  and the total for its quantity (``nominal``). The element in view is always read as one
  instance; its allocation is the total for its own quantity, so ``allocation_per_unit`` is the
  figure compared with the sum (a spacecraft ×3: the allocation of the three, a third each).
* **Maturity margin**: each contributing unit's category (A/B 5 %, C 10 %, D 20 %;
  ``margin_policy.maturity``), for power the unit's power category when it has one. Applied once,
  at the unit. Data rates and volumes carry no maturity margin (the categories describe hardware
  mass and power). Cost keeps the category margin as a cost-risk allowance (C2O default).
* **Power**: ``nominal`` is the average of the units (ON power × the unit's duty cycle);
  ``power_peak_w`` is the sum of the units' peaks (all on at once), an upper bound, not a
  simultaneous-load analysis. The orbit average by mode comes from the Modes energy balance.
* **Data**: ``nominal`` is the rate (Mbit/s) × duty cycle; ``volume_per_orbit_mb`` uses the
  study's orbit period when the altitude is known (95 min otherwise, said in
  ``orbit_period_source``). At mission level the total is the data produced on board
  (``counts_in_total`` on each line).
"""
from __future__ import annotations

import math
from typing import Any, Callable

from . import budget_levels as bl
from spacecdf_common.physics.constants import R_EARTH_KM as _RE_SHARED_KM

PROP = {"mass": "mass_kg", "power": "power_avg_w", "power_peak": "power_peak_w", "cost": "cost_recurring_keur",
        "volume": "volume_cm3", "data": None}
DEFAULT_ORBIT_PERIOD_MIN = 95.0
_MU_KM3_S2 = 398600.4418
_RE_KM = _RE_SHARED_KM


def orbit_period_min(altitude_km: float | None) -> float | None:
    """Period of a circular orbit at ``altitude_km`` (minutes); None when the altitude is unusable."""
    try:
        h = float(altitude_km)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    if not (100.0 <= h <= 400000.0):
        return None
    a = _RE_KM + h
    return 2 * math.pi * math.sqrt(a ** 3 / _MU_KM3_S2) / 60.0


def _qty(e: dict) -> int:
    try:
        return max(1, int(e.get("quantity") or 1))
    except (TypeError, ValueError):
        return 1


def _num(v: Any) -> float:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def _perf(e: dict) -> dict:
    p = e.get("performance")
    return p if isinstance(p, dict) else {}


def _duty(e: dict) -> float:
    d = _perf(e).get("duty_cycle")
    return float(d) if isinstance(d, (int, float)) and not isinstance(d, bool) else 1.0


def compute(
    element_id: str,
    budget_type: str,
    elements: dict[str, dict],
    allocations: list[dict],
    *,
    maturity: Callable[..., dict] | None = None,
    system_margin: dict | None = None,
    altitude_km: float | None = None,
) -> dict[str, Any]:
    """Budget view of ``element_id`` (see the module text). ``elements`` is the element cache
    (id -> dict), ``allocations`` the Budget tab's allocation cache."""
    el = elements[element_id]
    index = elements
    unit_label = bl.BUDGET_UNITS[budget_type]
    #: where the mass and power budgets of this study start (for the panel's "Open …" and "Move it to …")
    space_roots = [{"element_id": s["id"], "name": s.get("name", ""), "element_type": s.get("element_type")}
                   for s in bl.space_segments(index, el.get("study_id"))]
    own_alloc = next((a for a in allocations
                      if a.get("element_id") == element_id and a.get("budget_type") == budget_type), None)

    if not bl.applies(budget_type, el, index):
        return {
            "element_id": element_id, "element_name": el.get("name", ""), "budget_type": budget_type,
            "applicable": False, "reason": bl.reason(budget_type, el, index),
            "applicable_kinds": bl.applicable_kinds(el, index), "space_roots": space_roots,
            "applies_at": [{"element_id": s["id"], "name": s.get("name", "")}
                           for s in bl.space_segments(index, el.get("study_id"))]
            if budget_type in bl.SPACE_ONLY else [],
            "set_aside": bl.set_aside(own_alloc, budget_type, el, index),
            "context": "total", "allocation": None, "unit": unit_label,
            "sum_nominal": 0.0, "sum_with_margin": 0.0, "remaining": None, "margin_pct": None,
            "status": "undefined", "lines": [], "system_margin": None,
        }

    kids: dict[str, list[dict]] = {}
    for e in elements.values():
        if e.get("deleted_at") or e.get("element_type") in bl.NON_PRODUCT_TYPES:
            continue
        pid = e.get("parent_id")
        if pid:
            kids.setdefault(pid, []).append(e)

    resource = "power" if budget_type in ("power", "power_peak") else "mass"
    with_maturity = budget_type != "data"

    def mat_pct(e: dict) -> float:
        if not with_maturity or maturity is None:
            return 0.0 if not with_maturity else 20.0
        try:
            return float(maturity(e, resource=resource)["percent"])
        except Exception:  # noqa: BLE001 — unreadable policy: category D
            return 20.0

    def own(e: dict) -> dict[str, float]:
        """The element's own figures for ONE instance."""
        if budget_type == "power":
            avg = _num(e.get("power_avg_w"))
            peak = _num(e.get("power_peak_w")) or avg
            return {"v": avg * _duty(e), "peak": peak}
        if budget_type == "data":
            p = _perf(e)
            return {"v": _num(p.get("data_rate_mbps")) * _duty(e), "vol": _num(p.get("data_volume_gb_per_day"))}
        return {"v": _num(e.get(PROP[budget_type]))}

    def one(e: dict, depth: int = 0) -> dict[str, float]:
        """Figures of ONE instance of ``e``: what is below it when anything below carries a value,
        its own estimate otherwise. ``m`` is the value with the units' maturity margins."""
        below: dict[str, float] = {}
        if depth <= 30:
            for c in kids.get(e["id"], []):
                if not bl.applies(budget_type, c, index):
                    continue
                sub = one(c, depth + 1)
                q = _qty(c)
                for k, v in sub.items():
                    below[k] = below.get(k, 0.0) + v * q
        if any(v > 0 for v in below.values()):
            return below
        o = own(e)
        o["m"] = o["v"] * (1 + mat_pct(e) / 100)
        return o

    lines: list[dict[str, Any]] = []
    tot = {"v": 0.0, "m": 0.0, "peak": 0.0, "vol": 0.0}
    period = orbit_period_min(altitude_km)
    period_src = "study orbit" if period else "default"
    period = period or DEFAULT_ORBIT_PERIOD_MIN

    child_alloc = {a["element_id"]: a for a in allocations if a.get("budget_type") == budget_type}
    for e in kids.get(element_id, []):
        if not bl.applies(budget_type, e, index):
            continue
        q = _qty(e)
        fig = one(e)
        per_unit = fig.get("v", 0.0)
        nominal = per_unit * q
        with_m = fig.get("m", per_unit) * q
        pct = ((with_m / nominal - 1) * 100) if nominal > 0 else mat_pct(e)
        counts = bl.counts_in_total(budget_type, el, e, index)
        a = child_alloc.get(e["id"])
        alloc_v = a.get("allocation_value") if a else None
        is_leaf = not kids.get(e["id"])
        line: dict[str, Any] = {
            "element_id": e["id"], "name": e.get("name", ""),
            "per_unit": round(per_unit, 3), "nominal": round(nominal, 3),
            "margin_pct": round(pct, 1),
            "maturity_category": (maturity(e, resource=resource)["category"]
                                  if maturity is not None and with_maturity and e.get("element_type") == "component"
                                  else None),
            "with_margin": round(with_m, 3), "quantity": q,
            "allocation": alloc_v,
            "allocation_per_unit": round(alloc_v / q, 3) if alloc_v is not None and q > 1 else alloc_v,
            "counts_in_total": counts,
        }
        if budget_type == "power":
            line["power_avg_w"] = round(nominal, 3)
            line["power_peak_w"] = round(fig.get("peak", 0.0) * q, 3)
            # The duty cycle is applied at the unit that carries the power figure. On a line that
            # sums units below it, the block's own duty cycle was not applied and is not quoted.
            line["duty_cycle"] = _duty(e) if is_leaf else None
        if budget_type == "data":
            vol = fig.get("vol", 0.0) * q
            line["data_rate_mbps"] = round(nominal, 3)
            line["data_volume_gb_per_day"] = round(vol, 3)
            line["duty_cycle"] = _duty(e) if is_leaf else None
            line["volume_per_orbit_mb"] = round(nominal * period * 60 / 8, 3)   # Mbit/s × s / 8 = MB
        lines.append(line)
        if counts:
            tot["v"] += nominal
            tot["m"] += with_m
            tot["peak"] += fig.get("peak", 0.0) * q
            tot["vol"] += fig.get("vol", 0.0) * q

    total_nominal = tot["v"]
    total_with_margin = sum(l["with_margin"] for l in lines if l["counts_in_total"])

    # The element in view is one instance; its allocation covers its own quantity.
    own_q = _qty(el)
    allocation = own_alloc.get("allocation_value") if own_alloc else None
    alloc_per_unit = round(allocation / own_q, 3) if allocation is not None and own_q > 1 else allocation
    remaining = (alloc_per_unit - total_with_margin) if alloc_per_unit else None
    margin_pct = ((alloc_per_unit - total_with_margin) / alloc_per_unit * 100) if alloc_per_unit and alloc_per_unit > 0 else None
    status = ("undefined" if margin_pct is None else "green" if margin_pct > 20
              else "amber" if margin_pct > 0 else "red")

    # Constellation context for the label: the product of the quantities above and at this element.
    constellation_qty = 1
    cur: dict | None = el
    seen = 0
    while cur is not None and seen < 50:
        if _qty(cur) > 1:
            constellation_qty *= _qty(cur)
        cur = elements.get(cur.get("parent_id") or "")
        seen += 1

    result: dict[str, Any] = {
        "element_id": element_id, "element_name": el.get("name", ""), "budget_type": budget_type,
        "applicable": True, "applicable_kinds": bl.applicable_kinds(el, index), "space_roots": space_roots,
        "context": "per_spacecraft" if constellation_qty > 1 else "total",
        "allocation": allocation, "unit": unit_label,
        "sum_nominal": round(total_nominal, 3), "sum_with_margin": round(total_with_margin, 3),
        "remaining": round(remaining, 3) if remaining is not None else None,
        "margin_pct": round(margin_pct, 1) if margin_pct is not None else None,
        "status": status, "lines": lines, "system_margin": system_margin, "set_aside": None,
    }
    if budget_type == "power":
        result["total_avg_power"] = round(tot["v"], 3)
        result["total_peak_power"] = round(tot["peak"], 3)
    if budget_type == "data":
        result["total_data_rate_mbps"] = round(tot["v"], 3)
        result["total_data_volume_gb_per_day"] = round(tot["vol"], 3)
        result["orbit_period_min"] = round(period, 2)
        result["orbit_period_source"] = period_src
    if constellation_qty > 1:
        result["constellation_quantity"] = constellation_qty
        result["per_spacecraft_nominal"] = round(total_nominal, 3)
        result["per_spacecraft_with_margin"] = round(total_with_margin, 3)
        result["total_nominal"] = round(total_nominal * constellation_qty, 3)
        result["total_with_margin"] = round(total_with_margin * constellation_qty, 3)
        result["allocation_per_spacecraft"] = alloc_per_unit
    return result


__all__ = ["DEFAULT_ORBIT_PERIOD_MIN", "PROP", "compute", "orbit_period_min"]

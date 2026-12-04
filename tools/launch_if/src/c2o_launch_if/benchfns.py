"""Functions the benchmark files call (``method: c2o_launch_if.benchfns:<name>``).

Each returns one float so ``c2o_core.bench`` can compare it with the published
value. ``FAMILY`` maps each function to the method family whose label
("validated" or "engineering estimate") it decides (TOOL_MAP principle 6).
"""
from __future__ import annotations

import math

from .dispensers import load_dispenser
from .faulttree import FaultTree, analyse, min_cut_sets
from .massprops import composite_cg, tipoff_rate
from .timeline import TimerDesign

FAMILY = {"limit": "compliance", "mass_margin": "compliance", "n_min_cut_sets": "faulttree",
          "inhibit_count": "faulttree", "composite_cg_axis": "cg", "tipoff_bound_deg_s": "tipoff",
          "first_rf_min": "timeline"}


def limit(dispenser: str, slot: str | None = None, key: str = "mass_max_kg", axis: str | None = None,
          index: int | None = None) -> float:
    """A limit read from a shipped data file (slot row, or a document rule when slot is None)."""
    d = load_dispenser(dispenser)
    if slot is None:
        r = d.rule(key)
    elif key == "mass_max_kg":
        r = d.mass_limit(slot)
    else:
        r = d.slot(slot, key)
    v = r.value
    if axis is not None:
        v = v[axis]
    if index is not None:
        v = v[index]
    return float(v)


def mass_margin(dispenser: str, slot: str, mass_kg: float) -> float:
    return float(load_dispenser(dispenser).mass_limit(slot).value) - float(mass_kg)


def n_min_cut_sets(top, gates: dict | None = None, order: int | None = None) -> float:
    cuts = min_cut_sets(FaultTree.from_dict({"top": top, "gates": gates or {}}, "bench"))
    return float(len([c for c in cuts if order is None or len(c) == order]))


def inhibit_count(top, gates: dict | None = None, not_credited: list | None = None) -> float:
    return float(analyse(FaultTree.from_dict({"top": top, "gates": gates or {}}, "bench"),
                         not_credited).inhibit_count)


def composite_cg_axis(parts: list, axis: int) -> float:
    return composite_cg([(w, r) for w, r in parts])[1][axis]


def tipoff_bound_deg_s(mass: float, velocity: float, offset: list, inertia: list) -> float:
    w = tipoff_rate(mass, velocity, offset, inertia)
    return math.degrees(float(sum(x * x for x in w)) ** 0.5)


def first_rf_min(deploy_timer: float, steps: list) -> float:
    return TimerDesign("bench", deploy_timer, [(f"s{i}", float(s)) for i, s in enumerate(steps)]).first_rf_s / 60

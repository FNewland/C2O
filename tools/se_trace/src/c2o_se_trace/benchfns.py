"""Functions the benchmark files call (``method: c2o_se_trace.benchfns:<name>``).

Each one goes through the tool's public API (budget files, policies, traces, VCD roll-up) so a
benchmark checks the same code path a user runs. Quantities with units are parsed here because
a benchmark input may be a list.
"""
from __future__ import annotations

from pathlib import Path

from . import budgets as bud
from . import graph, model, trace, vcd
from ._core import units

PKG = Path(__file__).resolve().parents[2]
EXAMPLES = PKG / "examples" / "eosat1"


def mass_budget_phase_a(items: list[str], allocation: str, category: str = "D", phase: str = "A",
                        policy: str = "d1_table_8_4", output: str = "margin") -> float:
    """A one-snapshot mass budget, every item in ``category``: margin (fraction) or total (kg)."""
    doc = {"budget": "mass", "kind": "allocation", "policy": policy, "allocation": allocation,
           "phase": phase, "items": [{"name": f"item {i + 1}", "cbe": v, "category": category}
                                     for i, v in enumerate(items)]}
    r = bud.evaluate_budget(bud.budget_from_dict(doc, None, "benchmark"))[0]
    if output == "margin":
        return r["margin_pct"] / 100.0
    return units.parse(f"{r[output]} kg", "mass")   # display unit of a mass budget is kg


def dv_required(lines: dict[str, list[str]], policy: str) -> float:
    """Required delta-V (m/s) of class-tagged lines under a policy (capability set to zero)."""
    items = [{"name": f"{cls} {i + 1}", "value": v, "class": cls}
             for cls, vals in lines.items() for i, v in enumerate(vals)]
    doc = {"budget": "dv", "kind": "capability", "policy": policy, "capability": "0 m/s", "items": items}
    return bud.evaluate_budget(bud.budget_from_dict(doc, None, "benchmark"))[0]["required"]


def eosat1_budget(file: str, key: str, review: str = "", policy: str = "") -> float:
    """A number from an EOSAT-1 example budget (examples/eosat1/budgets/<file>)."""
    from .cases import _load_cfg
    b = bud.load_budget(EXAMPLES / "budgets" / file, _load_cfg(None))
    for r in bud.evaluate_budget(b):
        if (not review or r["review"] == review) and (not policy or r["policy"] == policy):
            v = r
            for part in key.split("."):
                v = v[part]
            if key.endswith("_pct"):
                return v / 100.0
            return float(v)
    raise KeyError(f"{file}: no snapshot {review!r} under {policy!r}")


def eosat1_seed_coverage(kind: str = "upward") -> float:
    reqs = model.load_requirements(EXAMPLES / "requirements")
    s = graph.structure(reqs)
    return {"upward": s.upward_pct, "downward": s.downward_pct, "method": s.method_pct}[kind] / 100.0


def eosat1_trace_value(requirement: str, folder: str = "requirements") -> float:
    """SI value of a requirement's first configuration trace on the live EOSAT-1 configuration."""
    from .cases import _load_cfg
    reqs = [r for r in model.load_requirements(EXAMPLES / folder) if r.id == requirement]
    return float(trace.evaluate_trace(reqs[0].config[0], _load_cfg(None), requirement).value)


def eosat1_vcd_closure(at: str = "AR") -> float:
    lines, hdr = model.load_vcd(EXAMPLES / "vcd" / "eosat1_vcd_ar_sample.yaml")
    return vcd.rollup(lines, hdr["stages"], at)["closed_by_at_pct"] / 100.0


def trend_at(xs: list[float], ys: list[float], x: float) -> float:
    return bud.trend(xs, ys)["at"](x)

"""Technical budgets and margins through the lifecycle (D2 Chapter 7, Appendix C).

Two kinds of budget:

* **allocation** (mass): each item's current best estimate CBE_i gets the maturity margin
  c_i of its category, MEV_i = CBE_i (1 + c_i); the system margin s of the phase is added to
  the sum, and the propellant with its residual r:

      M_tot = (1 + s) sum(MEV_i) + m_p (1 + r),      margin = (A - M_tot) / A

  (``c2o_core.margins.margin_vs_allocation``); the allocation needed for zero margin is M_tot.
  In a phase listed as ``measured_phases`` the masses are measured and no maturity margin applies.
* **capability** (power, delta-V, data...): the demand lines d_i get the margin of their
  category (``contingency``) or class (``classes``), then the system margin of the phase and any
  ``compound`` factors in turn; the required capability R is compared with the capability C:

      R = (1 + s) prod(1 + k_j) sum(d_i (1 + m_i)),   margin = C - R

  Margins are also stated against the capability, (C - D)/C, and over the demand, (C - D)/D,
  with D the bare demand; a policy's ``capability_margin_min`` (GSFC) is checked on (C - D)/C.
  For a chosen line the factor on it that brings the margin to zero is reported (the
  "drag factor" of D2 7C and 14B).

Policies are ``c2o.margin_policy/1`` files read by :class:`c2o_core.margins.MarginPolicy`;
the extra keys ``propellant_residual``, ``harness_fraction`` (added to the summed MEV before the
system margin, as SpaceCDF reads ESA R-M1-7), ``measured_phases``, ``classes``, ``compound`` and
``capability_margin_min`` sit inside a budget's block. No policy number is in the code.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import _cfg
from ._core import margins as cm
from ._core import units
from .expr import evaluate

POLICY_DIR = Path(__file__).resolve().parent / "data" / "policies"
BUDGET_SCHEMA = "c2o.se_trace.budget/1"
BUDGET_KEYS = {"schema", "budget", "kind", "title", "policy", "unit", "allocation", "capability",
               "propellant", "items", "phase", "review", "measured", "snapshots", "sensitivity", "note",
               "source"}
ITEM_KEYS = {"name", "cbe", "value", "category", "class", "source", "note"}
SNAP_KEYS = {"review", "phase", "measured", "month", "note"}
DIMS = {"mass": "mass", "power": "power", "dv": "velocity", "energy": "energy", "data": "data",
        "data_rate": "data_rate", "link": "dimensionless", "pointing": "angle"}


class BudgetError(ValueError):
    pass


def shipped_policies() -> dict[str, Path]:
    return {p.stem: p for p in sorted(POLICY_DIR.glob("*.yaml"))}


def load_policy(name_or_path: str | Path) -> cm.MarginPolicy:
    p = shipped_policies().get(str(name_or_path), Path(name_or_path))
    if not Path(p).is_file():
        raise BudgetError(f"margin policy {name_or_path!r} not found (shipped: {sorted(shipped_policies())})")
    pol = cm.MarginPolicy.from_yaml(p)
    pol.path = str(p)          # type: ignore[attr-defined]
    return pol


def _block(pol: cm.MarginPolicy, budget: str) -> dict:
    if budget not in pol.budgets:
        raise BudgetError(f"policy {pol.name!r} has no rules for the {budget} budget")
    return pol.budgets[budget]


# ------------------------------------------------------------------ quantities
def quantity(spec: Any, dim: str, cfg=None, where: str = "") -> tuple[float, str]:
    """SI value of a budget quantity and its provenance.

    ``"0.6 kg"`` (units required), ``{eosat1: "file.yaml:key"}``, ``{derive: expr, refs: {...},
    raw_refs: {...}, unit: "W"}`` (result in ``unit``, default SI) or ``{sum: [spec, ...]}``.
    """
    if isinstance(spec, bool):
        raise BudgetError(f"{where}: boolean is not a quantity")
    if isinstance(spec, (int, float)):
        if dim == "dimensionless":
            return float(spec), "case file"
        raise BudgetError(f"{where}: give a unit (for example \"{spec} {_eg(dim)}\")")
    if isinstance(spec, str):
        return units.parse(spec, dim), "case file"
    if isinstance(spec, dict) and "value" in spec and set(spec) <= {"value", "unit", "source", "note"}:
        val = spec["value"]
        if spec.get("unit") and isinstance(val, (int, float)) and not isinstance(val, bool):
            val = f"{val} {spec['unit']}"                     # Appendix C form: {value: 12.00, unit: kg}
        v, src = quantity(val, dim, cfg, where)
        return v, spec.get("source", src)
    if isinstance(spec, dict) and set(spec) == {"eosat1"}:
        if cfg is None:
            raise BudgetError(f"{where}: references EOSAT-1 but no configuration was loaded")
        ref = str(spec["eosat1"]).replace(".yaml#", ".yaml:")
        rel = ref.partition(":")[0]
        if ":" in ref and not (cfg.root / rel).is_file() and (cfg.root / "subsystems" / rel).is_file():
            ref = "subsystems/" + ref                         # "tcs.yaml:..." shorthand
        v, src = _cfg.get(cfg, ref, si=True)
        return float(v), src
    if isinstance(spec, dict) and "derive" in spec:
        unknown = set(spec) - {"derive", "refs", "raw_refs", "unit", "source"}
        if unknown:
            raise BudgetError(f"{where}: unknown keys {sorted(unknown)}")
        names, srcs = {}, []
        if cfg is None:
            raise BudgetError(f"{where}: a derivation needs the EOSAT-1 configuration")
        for k, ref in (spec.get("refs") or {}).items():
            names[k], s = _cfg.get(cfg, str(ref).replace(".yaml#", ".yaml:"), si=True)
            srcs.append(s)
        for k, ref in (spec.get("raw_refs") or {}).items():
            names[k], s = _cfg.get(cfg, str(ref).replace(".yaml#", ".yaml:"), si=False)
            srcs.append(s)
        x = float(evaluate(spec["derive"], names))
        if spec.get("unit"):
            x = units.convert(x, spec["unit"])
        return x, spec.get("source", "; ".join(srcs) or "derived")
    if isinstance(spec, dict) and set(spec) == {"sum"}:
        parts = [quantity(s, dim, cfg, where) for s in spec["sum"]]
        return sum(p[0] for p in parts), " + ".join(p[1] for p in parts)
    raise BudgetError(f"{where}: cannot read quantity {spec!r}")


def _eg(dim: str) -> str:
    return {"mass": "kg", "power": "W", "velocity": "m/s", "angle": "deg", "data": "MB"}.get(dim, "SI unit")


# ------------------------------------------------------------------ model
@dataclass
class Item:
    name: str
    value: float                      # SI
    category: Any = None              # letter or {phase: letter}
    cls: str = ""
    source: str = ""
    remainder: bool = False

    def category_at(self, phase: str) -> str | None:
        if isinstance(self.category, dict):
            if phase not in self.category:
                raise BudgetError(f"item {self.name!r}: no category for phase {phase}")
            return str(self.category[phase])
        return None if self.category is None else str(self.category)


@dataclass
class Snapshot:
    review: str
    phase: str
    measured: bool = False
    month: float | None = None


@dataclass
class Budget:
    budget: str
    kind: str
    unit: str
    items: list[Item]
    policies: list[str]
    snapshots: list[Snapshot]
    allocation: float | None = None
    allocation_source: str = ""
    capability: float | None = None
    capability_source: str = ""
    propellant: float = 0.0
    propellant_source: str = ""
    residual: float | None = None
    sensitivity: list[str] = field(default_factory=list)
    title: str = ""
    path: str = ""


def load_budget(path: str | Path, cfg=None) -> Budget:
    path = Path(path)
    doc = without_meta(yaml.safe_load(path.read_text(encoding="utf-8")))
    if not isinstance(doc, dict) or doc.get("schema") != BUDGET_SCHEMA:
        raise BudgetError(f"{path}: schema must be {BUDGET_SCHEMA}")
    unknown = set(doc) - BUDGET_KEYS
    if unknown:
        raise BudgetError(f"{path}: unknown keys {sorted(unknown)}")
    return budget_from_dict(doc, cfg, str(path))


def budget_from_dict(doc: dict, cfg=None, where: str = "budget") -> Budget:
    name = str(doc.get("budget", ""))
    if name not in DIMS:
        raise BudgetError(f"{where}: budget must be one of {sorted(DIMS)}")
    dim = DIMS[name]
    kind = str(doc.get("kind", "allocation" if name == "mass" else "capability"))
    if kind not in ("allocation", "capability"):
        raise BudgetError(f"{where}: kind must be allocation or capability")
    items, rem = [], None
    for i, it in enumerate(doc.get("items") or []):
        w = f"{where}: items[{i}]"
        bad = set(it) - ITEM_KEYS
        if bad:
            raise BudgetError(f"{w}: unknown keys {sorted(bad)}")
        spec = it.get("cbe", it.get("value"))
        if isinstance(spec, dict) and "remainder_of" in spec:
            if rem is not None:
                raise BudgetError(f"{w}: only one remainder item is allowed")
            total, src = quantity(spec["remainder_of"], dim, cfg, w)
            rem = (len(items), total, src)
            items.append(Item(str(it["name"]), 0.0, it.get("category"), str(it.get("class", "")),
                              f"remainder of {src}", True))
            continue
        v, src = quantity(spec, dim, cfg, w)
        items.append(Item(str(it["name"]), v, it.get("category"), str(it.get("class", "")),
                          str(it.get("source", src))))
    if rem is not None:
        idx, total, _ = rem
        items[idx].value = total - sum(x.value for j, x in enumerate(items) if j != idx)
    pol = doc.get("policy")
    policies = [str(p) for p in (pol if isinstance(pol, list) else [pol])] if pol else []
    if not policies:
        raise BudgetError(f"{where}: name a margin policy (policy: d1_table_8_4, or a path)")
    snaps = []
    for i, s in enumerate(doc.get("snapshots") or [{"review": doc.get("review", ""), "phase": doc.get("phase", ""),
                                                    "measured": doc.get("measured", False)}]):
        bad = set(s) - SNAP_KEYS
        if bad:
            raise BudgetError(f"{where}: snapshots[{i}]: unknown keys {sorted(bad)}")
        snaps.append(Snapshot(str(s.get("review", "")), str(s.get("phase", "")), bool(s.get("measured", False)),
                              s.get("month")))
    b = Budget(budget=name, kind=kind, unit=str(doc.get("unit", _eg(dim))), items=items, policies=policies,
               snapshots=snaps, sensitivity=[str(x) for x in doc.get("sensitivity") or []],
               title=str(doc.get("title", "")), path=where)
    if kind == "allocation":
        if "allocation" not in doc:
            raise BudgetError(f"{where}: an allocation budget needs allocation:")
        a = doc["allocation"]
        b.allocation, b.allocation_source = quantity(a, dim, cfg, f"{where}: allocation")
        if isinstance(a, dict) and a.get("source"):
            b.allocation_source = a["source"]
        p = doc.get("propellant")
        if p:
            bad = set(p) - {"value", "residual", "source"}
            if bad:
                raise BudgetError(f"{where}: propellant: unknown keys {sorted(bad)}")
            b.propellant, b.propellant_source = quantity(p["value"], dim, cfg, f"{where}: propellant")
            b.residual = p.get("residual")
    else:
        if "capability" not in doc:
            raise BudgetError(f"{where}: a capability budget needs capability:")
        c = doc["capability"]
        b.capability, b.capability_source = quantity(c, dim, cfg, f"{where}: capability")
        if isinstance(c, dict) and c.get("source"):
            b.capability_source = c["source"]
    return b


# ------------------------------------------------------------------ computation
def _disp(b: Budget, x: float) -> float:
    return units.to(x, b.unit) if b.unit else x


def mass_snapshot(b: Budget, snap: Snapshot, pol: cm.MarginPolicy) -> dict:
    blk = _block(pol, b.budget)
    measured = snap.measured or snap.phase in blk.get("measured_phases", [])
    rows, mev = [], 0.0
    for it in b.items:
        cat = it.category_at(snap.phase)
        c = 0.0 if measured else (pol.contingency(b.budget, cat) if cat else 0.0)
        m = it.value * (1.0 + c)
        mev += m
        rows.append({"name": it.name, "cbe": _disp(b, it.value), "category": cat or "-",
                     "contingency_pct": 100 * c, "mev": _disp(b, m), "source": it.source})
    cbe = sum(it.value for it in b.items)
    s = pol.system_margin(b.budget, snap.phase)
    h = 0.0 if measured else float(blk.get("harness_fraction", 0.0))
    nominal = mev * (1.0 + h)
    dry_tot = nominal * (1.0 + s)
    r = b.residual if b.residual is not None else float(blk.get("propellant_residual", 0.0))
    prop = b.propellant * (1.0 + r)
    total = dry_tot + prop
    A = b.allocation
    margin = cm.margin_vs_allocation(A, total, 0.0)
    return {"review": snap.review, "phase": snap.phase, "measured": measured, "policy": pol.name,
            "items": rows, "cbe": _disp(b, cbe), "mev": _disp(b, mev), "maturity": _disp(b, mev - cbe),
            "harness_pct": 100 * h, "harness": _disp(b, mev * h),
            "system_margin_pct": 100 * s, "system": _disp(b, nominal * s), "dry_total": _disp(b, dry_tot),
            "propellant": _disp(b, prop), "residual_pct": 100 * r, "total": _disp(b, total),
            "allocation": _disp(b, A), "margin": _disp(b, A - total) - _disp(b, 0.0),
            "margin_pct": 100 * margin, "allocation_for_zero_margin": _disp(b, total),
            "allowance_pct": 100 * (dry_tot / cbe - 1.0) if cbe else float("nan"),
            "maturity_allowance_pct": 100 * (mev / cbe - 1.0) if cbe else float("nan"),
            "passed": margin >= -1e-12}


def capability_snapshot(b: Budget, snap: Snapshot, pol: cm.MarginPolicy) -> dict:
    blk = _block(pol, b.budget)
    classes = blk.get("classes", {})
    rows, demand, req_lines = [], 0.0, 0.0
    line_factor = {}
    for it in b.items:
        cat = it.category_at(snap.phase)
        if it.cls:
            if it.cls not in classes:
                raise BudgetError(f"item {it.name!r}: class {it.cls!r} not in policy {pol.name} "
                                  f"({sorted(classes)})")
            m = float(classes[it.cls])
        elif cat and "contingency" in blk:
            m = pol.contingency(b.budget, cat)
        else:
            m = 0.0
        demand += it.value
        req_lines += it.value * (1 + m)
        line_factor[it.name] = 1 + m
        rows.append({"name": it.name, "demand": _disp(b, it.value), "class": it.cls or (cat or "-"),
                     "margin_pct": 100 * m, "with_margin": _disp(b, it.value * (1 + m)), "source": it.source})
    s = float(blk["system_margin"][snap.phase]) if "system_margin" in blk and snap.phase else 0.0
    if "system_margin" in blk and snap.phase and snap.phase not in blk["system_margin"]:
        raise BudgetError(f"policy {pol.name}: no system margin for phase {snap.phase}")
    comp = 1.0
    for k in blk.get("compound", []):
        comp *= 1.0 + float(k)
    factor = (1.0 + s) * comp
    req = req_lines * factor
    C = b.capability
    out = {"review": snap.review, "phase": snap.phase, "policy": pol.name, "items": rows,
           "capability": _disp(b, C), "demand": _disp(b, demand), "required": _disp(b, req),
           "system_margin_pct": 100 * s, "compound_pct": [100 * float(k) for k in blk.get("compound", [])],
           "margin": _disp(b, C) - _disp(b, req),
           "margin_pct_of_required": cm.margin_pct(C, req),
           "margin_vs_capability_pct": 100 * (C - demand) / C if C else float("nan"),
           "margin_over_demand_pct": cm.margin_pct(C, demand), "ratio": cm.ratio(C, demand),
           "passed": C >= req - 1e-12}
    reserve = [it for it in b.items if it.cls == "reserve"]
    if reserve:
        used = sum(it.value * line_factor[it.name] for it in b.items if it.cls != "reserve") * factor
        out["reserve"] = _disp(b, sum(it.value for it in reserve))
        out["remaining_before_reserve"] = _disp(b, C - used)
    thr = blk.get("capability_margin_min")
    if thr:
        mcap = (C - demand) / C
        out["thresholds"] = {ph: {"min_pct": 100 * float(v), "met": mcap > float(v)} for ph, v in thr.items()}
        if snap.phase:
            if snap.phase not in thr:
                raise BudgetError(f"policy {pol.name}: no capability margin for phase {snap.phase}")
            out["passed"] = mcap > float(thr[snap.phase])
        else:
            out["passed"] = all(v["met"] for v in out["thresholds"].values())
    sens = {}
    for name in b.sensitivity:
        if name not in line_factor:
            raise BudgetError(f"sensitivity: no line named {name!r}")
        it = next(x for x in b.items if x.name == name)
        sens[name] = 1.0 + (C - req) / (it.value * line_factor[name] * factor)
    if sens:
        out["zero_margin_factor"] = sens
    return out


def evaluate_budget(b: Budget) -> list[dict]:
    """Every snapshot under every policy the budget names."""
    out = []
    for pname in b.policies:
        pol = load_policy(pname)
        for snap in b.snapshots:
            out.append(mass_snapshot(b, snap, pol) if b.kind == "allocation" else capability_snapshot(b, snap, pol))
    return out


def trend(xs: list[float], ys: list[float]) -> dict:
    """Least-squares burn rate of a margin history (D2 7D, problem 7.8)."""
    n = len(xs)
    if n < 2:
        raise BudgetError("a trend needs at least two points")
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    icpt = my - slope * mx
    return {"slope": slope, "intercept": icpt,
            "at": lambda x: icpt + slope * x,
            "reaches": lambda y: (y - icpt) / slope if slope else math.inf}


def history_rows(results: list[dict]) -> list[dict]:
    return [{"review": r["review"], "phase": r["phase"], "policy": r["policy"],
             "margin_pct": r.get("margin_pct", r.get("margin_pct_of_required")),
             "required_pct": r.get("system_margin_pct"), "passed": r["passed"]} for r in results]


def plot_history(b: Budget, results: list[dict], out_dir: Path, lang: str | None = None) -> Path:
    from c2o_core import plotting

    from ._core import i18n
    import matplotlib.pyplot as plt
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for pname in b.policies:
        rs = [r for r in results if r["policy"] == load_policy(pname).name]
        xs = list(range(len(rs)))
        key = "margin_pct" if b.kind == "allocation" else "margin_pct_of_required"
        ax.plot(xs, [r[key] for r in rs], "o-", label=f"{b.budget} ({pname})")
        if b.kind == "allocation":
            ax.plot(xs, [r["system_margin_pct"] for r in rs], "--", color=plotting.COLORS["grey"],
                    label=i18n.t("se_trace.legend.policy", lang))
        ax.set_xticks(xs, [r["review"] or r["phase"] for r in rs])
    ax.axhline(0.0, color="black", lw=0.8)
    ax.set_ylabel(i18n.t("se_trace.axis.margin_pct", lang))
    ax.set_xlabel(i18n.t("se_trace.axis.review", lang))
    ax.legend()
    return plotting.save(fig, f"se_trace_history_{b.budget}", out_dir, lang, strict=False)

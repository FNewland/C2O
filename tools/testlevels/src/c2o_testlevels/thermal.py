"""Thermal-vacuum test temperatures, cycles and durations.

Two routes, both data-driven (margins come from the standard files):

**ECSS ladder** (ECSS-E-ST-31C Fig. 3-1, ECSS-E-ST-10-03C margins)::

    calculated --(+- uncertainty: 10 K before thermal balance)--> predicted
    predicted  (contained in) design
    design     --(+- 5 K acceptance margin)--> acceptance
    acceptance --(+- 5 K qualification margin)--> qualification (= protoflight)

**GEVS** (GSFC-STD-7000B §2.6.1): test = AFT +- margin, with margins
qualification 15, protoflight 10, acceptance 5 C beyond the allowable flight
temperature (AFT) range. The AFT is either given, or taken as the predicted
range (``aft_from="predicted"``, the reading of books/V1 Ch. 3 and V1-X06), or
the predicted range widened by the 5 C uncertainty margin of §2.6.4.1
(``aft_from="uncertainty"``, books/V1 Ch. 10 and S2 Ch. 13 reading B).

A heater-held cold end (thermostat ON set point) has no free cold prediction:
the cold design/AFT end becomes set point - sensor accuracy, and GEVS
§2.6.3.2.1.1 lets the protoflight cold margin fall to 5 C.

All temperatures are kelvin inside (SI); ``TempRange.c`` gives degC.
Cycle time (books/V1 NUMBERS H4.7):  t = 2 dT / rate + 2 (t_dwell + t_test).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .standards import MODELS, Rule, Standard, load_standard

K0 = 273.15


@dataclass(frozen=True)
class TempRange:
    lo: float  # K
    hi: float  # K

    def __post_init__(self):
        if self.hi < self.lo:
            raise ValueError(f"range low {self.lo} K above high {self.hi} K")

    @classmethod
    def from_c(cls, lo_c: float, hi_c: float) -> "TempRange":
        return cls(lo_c + K0, hi_c + K0)

    @property
    def c(self) -> tuple[float, float]:
        return (self.lo - K0, self.hi - K0)

    @property
    def span(self) -> float:
        return self.hi - self.lo

    def widened(self, d_lo: float, d_hi: float | None = None) -> "TempRange":
        return TempRange(self.lo - d_lo, self.hi + (d_lo if d_hi is None else d_hi))

    def contains(self, other: "TempRange", tol: float = 1e-9) -> bool:
        return self.lo <= other.lo + tol and self.hi >= other.hi - tol

    def text(self, fmt: str = "{:+.1f}") -> str:
        a, b = self.c
        return f"{fmt.format(a)} .. {fmt.format(b)} C"


def margins_to(rng: TempRange, limits: TempRange) -> tuple[float, float]:
    """(cold, hot) margin in K of a test range inside limits; negative = outside."""
    return rng.lo - limits.lo, limits.hi - rng.hi


def capped(rng: TempRange, limits: TempRange) -> tuple[TempRange, tuple[float, float]]:
    """Range clipped to limits, and the (cold, hot) shortfall in K (>= 0)."""
    out = TempRange(max(rng.lo, limits.lo), min(rng.hi, limits.hi))
    return out, (out.lo - rng.lo, rng.hi - out.hi)


@dataclass
class ThermalRanges:
    route: str
    ranges: dict[str, TempRange]
    rules: list[Rule] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def __getitem__(self, k: str) -> TempRange:
        return self.ranges[k]

    @property
    def confirmed(self) -> bool:
        return all(r.confirmed for r in self.rules)

    def to_dict(self, limits: TempRange | None = None) -> dict:
        d = {"route": self.route,
             "ranges_c": {k: list(v.c) for k, v in self.ranges.items()},
             "sources": [r.cite() for r in self.rules], "notes": self.notes,
             "confirmed": self.confirmed}
        if limits is not None:
            d["limits_c"] = list(limits.c)
            d["margins_to_limits_K"] = {k: list(margins_to(v, limits)) for k, v in self.ranges.items()
                                        if k in MODELS}
            pf, short = capped(self.ranges["protoflight"], limits)
            d["protoflight_capped_c"] = list(pf.c)
            d["protoflight_shortfall_K"] = list(short)
        return d


def ecss_ranges(rng: TempRange, basis: str = "predicted", correlated: bool = False,
                design: TempRange | None = None, standard: str | Standard = "ecss",
                heater_setpoint: float | None = None, sensor_accuracy: float = 0.0) -> ThermalRanges:
    """ECSS temperature ladder from a calculated or predicted range (K).

    ``basis="calculated"`` adds the model uncertainty (10 K before the thermal
    balance test, or the after-correlation value when ``correlated``).
    ``design`` (optional) must contain the predicted range; default: equal.
    ``heater_setpoint`` (K): cold design end = set point - ``sensor_accuracy``.
    """
    std = load_standard(standard)
    rules: list[Rule] = []
    notes: list[str] = []
    out: dict[str, TempRange] = {}
    if basis == "calculated":
        r = std.rule("thermal", "uncertainty_K", "after_correlation" if correlated else "before_thermal_balance")
        rules.append(r)
        out["calculated"] = rng
        pred = rng.widened(float(r.value))
    elif basis == "predicted":
        pred = rng
    else:
        raise ValueError("basis must be 'calculated' or 'predicted'")
    out["predicted"] = pred
    des = design or pred
    if heater_setpoint is not None:
        des = TempRange(heater_setpoint - sensor_accuracy, des.hi)
        notes.append("cold design end held by thermostat: set point - sensor accuracy")
    elif not des.contains(pred):
        notes.append("design range does not contain the predicted range")
    out["design"] = des
    ra = std.rule("thermal", "acceptance_margin_K")
    rq = std.rule("thermal", "qualification_margin_K")
    rp = std.rule("thermal", "protoflight_range")
    rules += [ra, rq, rp]
    out["acceptance"] = des.widened(float(ra.value))
    out["qualification"] = out["acceptance"].widened(float(rq.value))
    out["protoflight"] = out[str(rp.value)] if rp.value in out else out["qualification"]
    return ThermalRanges("ecss", out, rules, notes)


def gevs_ranges(predicted: TempRange | None = None, aft: TempRange | None = None,
                aft_from: str = "predicted", standard: str | Standard = "gevs",
                heater_setpoint: float | None = None, sensor_accuracy: float = 0.0) -> ThermalRanges:
    """GEVS test temperatures: AFT +- (15 qual, 10 protoflight, 5 acceptance).

    Give ``aft``, or ``predicted`` with ``aft_from`` = ``"predicted"`` (AFT taken
    equal to the prediction) or ``"uncertainty"`` (prediction +- 5 C, §2.6.4.1).
    """
    std = load_standard(standard)
    rules: list[Rule] = []
    notes: list[str] = []
    out: dict[str, TempRange] = {}
    if aft is None:
        if predicted is None:
            raise ValueError("give aft or predicted")
        out["predicted"] = predicted
        if aft_from == "predicted":
            aft = predicted
            notes.append("AFT taken equal to the predicted range (no uncertainty margin)")
        elif aft_from == "uncertainty":
            r = std.rule("thermal", "uncertainty_margin_K")
            rules.append(r)
            aft = predicted.widened(float(r.value))
        else:
            raise ValueError("aft_from must be 'predicted' or 'uncertainty'")
    cold_pf = None
    if heater_setpoint is not None:
        aft = TempRange(heater_setpoint - sensor_accuracy, aft.hi)
        rh = std.rule("thermal", "heater_controlled_cold_margin_K")
        rules.append(rh)
        cold_pf = float(rh.value)
        notes.append("cold AFT end held by thermostat (set point - sensor accuracy); protoflight cold "
                     "margin from the fixed-setpoint heater rule")
    out["aft"] = aft
    for m in MODELS:
        r = std.rule("thermal", "margins_beyond_aft_K", m)
        rules.append(r)
        d = float(r.value)
        d_lo = cold_pf if (m == "protoflight" and cold_pf is not None) else d
        out[m] = aft.widened(d_lo, d)
    return ThermalRanges("gevs", out, rules, notes)


def thermal_ranges(route: str, **kw) -> ThermalRanges:
    if route == "ecss":
        return ecss_ranges(**kw)
    if route == "gevs":
        return gevs_ranges(**kw)
    raise ValueError("route must be 'ecss' or 'gevs'")


# ------------------------------------------------------------------ benchmark-friendly
def gevs_test_range(pred_lo: float, pred_hi: float, model: str = "protoflight",
                    aft_from: str = "predicted") -> tuple[float, float]:
    """(lo, hi) K of a GEVS test range from a predicted range in K."""
    r = gevs_ranges(TempRange(pred_lo, pred_hi), aft_from=aft_from)[model]
    return r.lo, r.hi


def ecss_test_range(lo: float, hi: float, model: str = "qualification",
                    basis: str = "predicted") -> tuple[float, float]:
    r = ecss_ranges(TempRange(lo, hi), basis=basis)[model]
    return r.lo, r.hi


# ------------------------------------------------------------------ cycles and durations
def cycle_duration_s(span: float, rate_K_per_s: float, dwell_s: float, test_s: float) -> float:
    """One cycle: two transitions of ``span`` K plus a dwell and a test at each plateau."""
    return 2.0 * span / rate_K_per_s + 2.0 * (dwell_s + test_s)


def campaign_duration_s(n_cycles: int, cycle_s: float, overhead_s: float = 0.0) -> float:
    return n_cycles * cycle_s + overhead_s


def cycles(standard: str | Standard = "gevs", key: str = "system") -> tuple[int, Rule]:
    """Cycle count from the standard (GEVS: ``total_minimum``, ``system``,
    ``before_system``, ``subsystem_minimum``; ECSS: ``qualification``,
    ``acceptance``, ``protoflight``)."""
    std = load_standard(standard)
    sec = std.section("thermal", "cycles")
    if key not in sec:
        raise KeyError(f"{std.id} cycles has no {key!r}; keys: "
                       f"{[k for k in sec if k not in ('clause', 'status')]}")
    return int(sec[key]), Rule(sec[key], sec.get("clause", ""), sec.get("status", "C"), std.id)


def dwell(standard: str | Standard = "gevs", level: str = "system") -> tuple[float, Rule]:
    """Minimum dwell (s) at an operational plateau from the standard."""
    std = load_standard(standard)
    sec = std.section("thermal", "dwell_h")
    return float(sec[level]) * 3600.0, Rule(sec[level], sec.get("clause", ""), sec.get("status", "C"), std.id)


def tvac_profile(hot: float, cold: float, n_cycles: int, rate_K_per_s: float, dwell_s: float,
                 test_s: float, start: float | None = None, start_hot: bool = True) -> list[tuple[float, float]]:
    """Set-point profile (t s, T K) break points: optional start temperature,
    then ``n_cycles`` of hot plateau -> cold plateau (or cold first), back to start."""
    t = 0.0
    T = start if start is not None else (hot if start_hot else cold)
    pts = [(t, T)]

    def go(target):
        nonlocal t, T
        t += abs(target - T) / rate_K_per_s
        T = target
        pts.append((t, T))
        t += dwell_s + test_s
        pts.append((t, T))

    seq = (hot, cold) if start_hot else (cold, hot)
    for _ in range(n_cycles):
        for target in seq:
            go(target)
    if start is not None:
        t += abs(start - T) / rate_K_per_s
        pts.append((t, start))
    return pts


__all__ = ["K0", "TempRange", "margins_to", "capped", "ThermalRanges", "ecss_ranges", "gevs_ranges",
           "thermal_ranges", "gevs_test_range", "ecss_test_range", "cycle_duration_s",
           "campaign_duration_s", "cycles", "dwell", "tvac_profile"]

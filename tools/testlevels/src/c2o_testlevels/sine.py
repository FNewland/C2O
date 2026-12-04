"""Sine sweep test levels, shaker limits and notching inputs.

* Level: factor x limit (GEVS Table 2.2-2; ECSS-E-ST-10-03C Table 6-6 with
  KQ = 1.25 from ECSS-E-ST-32-10 Table 4-2), sweep rate from the same row.
* Sweep time: log2(f2/f1) / rate.
* Kinematics: d = a g0 / (2 pi f)^2, v = a g0 / (2 pi f); the crossover
  frequency where a stroke limit d_max takes over is f_c = sqrt(a g0 / d)/(2 pi).
  A constant-displacement segment is a straight line of slope 2 on log-log axes,
  so a displacement-limited profile is the exact lower envelope of two curves.
* Notching: with a response limit a_lim at a mode (fn, Q) the input is lowered
  to a_lim / |H(f)| where the response would exceed it; the primary notch
  depth is 20 log10(a_lim / (|H(fn)| a_in(fn))).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ._core import g0
from .curve import Curve, envelope
from .response import peak_transmissibility_at_fn, transmissibility
from .standards import MODELS, Rule, Standard, load_standard


def sweep_time_s(f1: float, f2: float, rate_oct_per_min: float) -> float:
    """Logarithmic sweep time between f1 and f2 (one direction), s."""
    return math.log2(f2 / f1) / rate_oct_per_min * 60.0


def displacement_m(a_g: float, f: float) -> float:
    """0-peak displacement of a sine of a_g (g 0-peak) at f (Hz), m."""
    return a_g * g0 / (2.0 * math.pi * f) ** 2


def velocity_m_s(a_g: float, f: float) -> float:
    return a_g * g0 / (2.0 * math.pi * f)


def acceleration_g(d_m: float, f: float) -> float:
    """0-peak acceleration (g) of a sine with 0-peak displacement d at f."""
    return d_m * (2.0 * math.pi * f) ** 2 / g0


def crossover_frequency(a_g: float, d_m: float) -> float:
    """Frequency where a sine of a_g has 0-peak displacement d_m, Hz."""
    return math.sqrt(a_g * g0 / d_m) / (2.0 * math.pi)


def sine_profile(level_g: float, f_lo: float, f_hi: float, name: str = "") -> Curve:
    return Curve.flat(level_g, f_lo, f_hi, power=False, unit="g", name=name)


def displacement_limited(profile: Curve, d_max_m: float) -> Curve:
    """Lower envelope of a profile and the constant-displacement line d_max (exact)."""
    f_lo, f_hi = profile.f_min, profile.f_max
    line = Curve.from_points([(f_lo, acceleration_g(d_max_m, f_lo)),
                              (f_hi, acceleration_g(d_max_m, f_hi))], power=False, unit="g")
    return envelope([profile, line], "min", name=f"{profile.name} (d <= {d_max_m*1e3:g} mm)")


def halfpower_time_s(fn: float, q: float, rate_oct_per_min: float, symmetric: bool = True) -> float:
    """Time a log sweep spends in the half-power band of a mode.

    ``symmetric=True``: band fn(1 -+ 1/(2Q)); ``False``: log2(1 + 1/Q), the
    short form used in books/V1 Ch. 9.
    """
    oct_ = (math.log2((1 + 0.5 / q) / (1 - 0.5 / q)) if symmetric else math.log2(1 + 1.0 / q))
    return oct_ / rate_oct_per_min * 60.0


def sine_test_needed(f1_hz: float, f_upper_hz: float, standard: str | Standard = "gevs") -> tuple[bool, float, Rule]:
    """GEVS App. B §2.4.3: a sine test is needed when f1 < factor x upper sine frequency."""
    std = load_standard(standard)
    r = std.rule("sine", "sine_test_if_f1_below_factor")
    lim = float(r.value) * f_upper_hz
    return f1_hz < lim, lim, r


@dataclass
class SineLevel:
    model: str
    axis: str
    limit_g: float
    level_g: float
    factor: float
    rate_oct_per_min: float
    f_lo: float
    f_hi: float
    sweep_time_s: float
    profile: Curve
    rules: list[Rule] = field(default_factory=list)
    stroke_m: float | None = None

    @property
    def confirmed(self) -> bool:
        return all(r.confirmed for r in self.rules)

    def to_dict(self) -> dict:
        d = {"model": self.model, "axis": self.axis, "limit_g": self.limit_g,
             "level_g": self.level_g, "factor": self.factor,
             "rate_oct_per_min": self.rate_oct_per_min, "band_hz": [self.f_lo, self.f_hi],
             "sweep_time_s": self.sweep_time_s,
             "displacement_at_f_lo_mm": displacement_m(self.level_g, self.f_lo) * 1e3,
             "velocity_at_f_lo_m_s": velocity_m_s(self.level_g, self.f_lo),
             "breakpoints": [[f, a] for f, a in self.profile.points()],
             "sources": [r.cite() for r in self.rules], "confirmed": self.confirmed}
        if self.stroke_m:
            d["stroke_0pk_mm"] = self.stroke_m * 1e3
            d["crossover_hz"] = crossover_frequency(self.level_g, self.stroke_m)
        return d


def sine_level(limit_g: float, model: str = "protoflight", standard: str | Standard = "gevs",
               band_hz: tuple[float, float] | None = None, axis: str = "",
               stroke_0pk_m: float | None = None, factor: float | None = None,
               rate_oct_per_min: float | None = None) -> SineLevel:
    """Sine test level for one axis from a flat limit (launcher sine MPE).

    ``band_hz`` defaults to the standard row's band, else 5-100 Hz is refused:
    give it (the launcher user's guide defines it).
    """
    if model not in MODELS:
        raise ValueError(f"model must be one of {MODELS}")
    std = load_standard(standard)
    rules = []
    r = std.model_rule("sine", model)
    rules.append(r)
    k = r.value["factor"] if factor is None else factor
    rate = r.value["rate_oct_per_min"] if rate_oct_per_min is None else rate_oct_per_min
    if band_hz is None:
        if "band_hz" not in r.value:
            raise ValueError("give band_hz (the launcher's sine band)")
        band_hz = tuple(r.value["band_hz"])
    f_lo, f_hi = map(float, band_hz)
    lvl = k * limit_g
    prof = sine_profile(lvl, f_lo, f_hi, name=f"{model} sine {axis}".strip())
    if stroke_0pk_m:
        prof = displacement_limited(prof, stroke_0pk_m)
    return SineLevel(model, axis, float(limit_g), lvl, float(k), float(rate), f_lo, f_hi,
                     sweep_time_s(f_lo, f_hi, rate), prof, rules, stroke_0pk_m)


# ------------------------------------------------------------------ notching
def notch_depth_db(input_g: float, fn: float, q: float, response_limit_g: float) -> float:
    """Primary notch depth (dB, <= 0) so the response at fn stays at the limit."""
    resp = input_g * peak_transmissibility_at_fn(q)
    return min(0.0, 20.0 * math.log10(response_limit_g / resp))


def notched_profile(profile: Curve, fn: float, q: float, response_limit_g: float,
                    n: int = 4001) -> dict:
    """Input profile notched so that a SDOF (fn, Q) response stays below the limit.

    Returns the notched curve (sampled on a log grid where the notch is active,
    exact elsewhere), the notch band and the depth at fn.
    """
    f = np.geomspace(profile.f_min, profile.f_max, n)
    extra = [x for x, _ in profile.points()] + ([fn] if profile.f_min <= fn <= profile.f_max else [])
    f = np.unique(np.concatenate([f, extra]))
    a_in = profile.value_at(f)
    cap = response_limit_g / transmissibility(f, fn, q)
    active = a_in > cap
    if not active.any():
        return {"notched": profile, "band_hz": None, "depth_db": 0.0,
                "response_at_fn_g": float(profile.value_at(fn) * peak_transmissibility_at_fn(q))}
    i0, i1 = int(np.argmax(active)), int(len(active) - 1 - np.argmax(active[::-1]))
    # exact band edges by bisection on a_in(f) = cap(f)
    def edge(fa, fb):
        for _ in range(80):
            fm = math.sqrt(fa * fb)
            ina = profile.value_at(fm) > response_limit_g / transmissibility(fm, fn, q)
            if ina == (profile.value_at(fa) > response_limit_g / transmissibility(fa, fn, q)):
                fa = fm
            else:
                fb = fm
        return math.sqrt(fa * fb)
    lo = edge(f[i0 - 1], f[i0]) if i0 > 0 else f[0]
    hi = edge(f[i1], f[i1 + 1]) if i1 < len(f) - 1 else f[-1]
    fs = np.geomspace(lo, hi, 401)
    pts = [(x, profile.value_at(x)) for x in f if x < lo]
    pts += [(x, min(profile.value_at(x), response_limit_g / transmissibility(x, fn, q))) for x in fs]
    pts += [(x, profile.value_at(x)) for x in f if x > hi]
    notched = Curve.from_points(pts, power=False, unit="g", name=f"{profile.name} notched")
    return {"notched": notched, "band_hz": (lo, hi),
            "depth_db": notch_depth_db(profile.value_at(fn), fn, q, response_limit_g),
            "response_at_fn_g": float(profile.value_at(fn) * peak_transmissibility_at_fn(q))}


__all__ = ["sweep_time_s", "displacement_m", "velocity_m_s", "acceleration_g", "crossover_frequency",
           "sine_profile", "displacement_limited", "halfpower_time_s", "sine_test_needed",
           "SineLevel", "sine_level", "notch_depth_db", "notched_profile"]

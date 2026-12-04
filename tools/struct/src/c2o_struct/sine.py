"""Sine response of a base-excited SDOF (TOOL_MAP T3 ``sine``).

* transmissibility |H(r)| and its peak: r_pk = sqrt(sqrt(1 + 8 zeta^2) - 1) / (2 zeta)
* response to a sine level, displacement a g0 / omega^2
* sweep through resonance: time in the half-power band (f_n / Q wide) at R oct/min,
  cycles in it, and the sweep parameter eta = Q^2 R ln2 / f_n (R in oct/s); eta well below
  1 means the steady-state peak Q x input is reached
* primary notch: input reduced so that the response (Q x input, or the interface force
  m_eff |H| a g0) stays at a limit; depth in dB of amplitude
* highest frequency for a sine burst so that a mode f_1 amplifies by less than a given
  overshoot (undamped |H| = 1 / (1 - r^2))
"""
from __future__ import annotations

import math

import numpy as np

from ._core import g0


def transmissibility(r, q: float):
    z = 1.0 / (2.0 * q)
    r = np.asarray(r, dtype=float)
    h = np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
    return float(h) if np.ndim(h) == 0 else h


def peak(q: float) -> tuple[float, float]:
    """(|H|max, r at the peak) in closed form."""
    z = 1.0 / (2.0 * q)
    r = math.sqrt(math.sqrt(1 + 8 * z ** 2) - 1) / (2 * z)
    return transmissibility(r, q), r


def bench_peak(q: float) -> float:
    return peak(q)[0]


def displacement(a_g: float, f: float) -> float:
    """0-peak displacement (m) of a sine acceleration a (g) at f."""
    return a_g * g0 / (2 * math.pi * f) ** 2


def sweep_through(fn: float, q: float, rate_oct_per_min: float) -> dict:
    R = rate_oct_per_min / 60.0
    bw = fn / q
    t_hp = math.log2((fn + bw / 2) / (fn - bw / 2)) / R
    return {"t_halfpower_s": t_hp, "cycles_halfpower": fn * t_hp,
            "eta": q ** 2 * R * math.log(2.0) / fn}


def bench_sweep_eta(fn: float, q: float, rate_oct_per_min: float) -> float:
    return sweep_through(fn, q, rate_oct_per_min)["eta"]


def notch_for_response(input_g: float, fn: float, q: float, limit_g: float) -> dict:
    """Notch depth (dB, negative) so the SDOF steady response at fn stays at ``limit_g``."""
    resp = input_g * transmissibility(1.0, q)
    if resp <= limit_g:
        return {"response_g": resp, "notched_input_g": input_g, "depth_db": 0.0}
    a = limit_g / transmissibility(1.0, q)
    return {"response_g": resp, "notched_input_g": a, "depth_db": 20 * math.log10(a / input_g)}


def notch_for_force(input_g: float, q: float, m_eff: float, force_limit: float) -> dict:
    """Notch depth so that the modal interface force m_eff |H(1)| a g0 stays at ``force_limit``."""
    F = m_eff * transmissibility(1.0, q) * input_g * g0
    if F <= force_limit:
        return {"force_N": F, "notched_input_g": input_g, "depth_db": 0.0}
    a = force_limit / (m_eff * transmissibility(1.0, q) * g0)
    return {"force_N": F, "notched_input_g": a, "depth_db": 20 * math.log10(a / input_g)}


def burst_max_frequency(f1: float, overshoot: float) -> float:
    """Highest burst frequency with undamped amplification 1/(1 - r^2) <= 1 + overshoot."""
    return f1 * math.sqrt(1.0 - 1.0 / (1.0 + overshoot))

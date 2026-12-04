"""Single-degree-of-freedom response helpers: Miles' equation and its check.

Base-excited SDOF, absolute acceleration transmissibility

    |H(f)|^2 = (1 + (2 zeta r)^2) / ((1 - r^2)^2 + (2 zeta r)^2),  r = f/fn, zeta = 1/(2Q)

Miles' equation (white input near fn, light damping):

    G_rms = sqrt(pi/2 * fn * Q * W(fn))      [g, with W in g^2/Hz]

:func:`sdof_grms` integrates |H|^2 W over the input band numerically, the
independent route the drafting brief asks for (books/kit/DRAFTING_BRIEF.md §4).
"""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np

from ._core import g0
from .psd import PSD, as_psd


def transmissibility(f, fn: float, q: float):
    """|H| of absolute acceleration for a base-excited SDOF (scalar or array)."""
    z = 1.0 / (2.0 * q)
    r = np.asarray(f, dtype=float) / fn
    h = np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
    return float(h) if np.ndim(h) == 0 else h


def peak_transmissibility_at_fn(q: float) -> float:
    """|H(fn)| = sqrt(1 + (1/Q)^2) Q (slightly above Q)."""
    return math.sqrt(1.0 + (1.0 / q) ** 2) * q


def miles_grms(fn: float, q: float, asd: float) -> float:
    """Miles' equation with the input ASD value at fn (g^2/Hz) -> g_rms."""
    if fn <= 0 or q <= 0 or asd < 0:
        raise ValueError("fn and Q must be positive and the ASD not negative")
    return math.sqrt(math.pi / 2.0 * fn * q * asd)


def miles(psd, fn: float, q: float) -> float:
    """Miles' equation on a break-point PSD (ASD read at fn)."""
    p = as_psd(psd)
    return miles_grms(fn, q, p.value_at(fn))


def sdof_grms(psd, fn: float, q: float, n: int = 400_001) -> float:
    """Exact SDOF response g_rms by numerical integration of |H|^2 W over the PSD band."""
    p = as_psd(psd)
    f = np.geomspace(p.f_min, p.f_max, n)
    # put grid points on fn and on every break point so no feature is stepped over
    extra = [fn] + [x for x, _ in p.points()]
    f = np.unique(np.concatenate([f, [x for x in extra if p.f_min <= x <= p.f_max]]))
    h2 = transmissibility(f, fn, q) ** 2
    return math.sqrt(np.trapezoid(h2 * p.value_at(f), f))


def relative_displacement_peak_m(grms: float, fn: float, k_sigma: float = 3.0) -> float:
    """Pseudo-static relative displacement k_sigma * grms * g0 / (2 pi fn)^2, m."""
    return k_sigma * grms * g0 / (2.0 * math.pi * fn) ** 2


def equivalent_static_load_n(mass_kg: float, grms: float, k_sigma: float = 3.0) -> float:
    """k_sigma * grms * g0 * m (the 3-sigma load factor approach), N."""
    return k_sigma * grms * g0 * mass_kg


def random_equivalent_srs(psd, fns: Iterable[float], q: float = 10.0, k_sigma: float = 3.0) -> list[tuple[float, float]]:
    """(fn, k_sigma x Miles g) pairs: the random-equivalent shock spectrum
    (LSP-REQ-317.01 Rev. B Table 1 note 3 uses 3 sigma, Q = 10)."""
    return [(float(f), k_sigma * miles(psd, f, q)) for f in fns]


def miles_error_pct(psd, fn: float, q: float) -> float:
    """100 (Miles / exact - 1): how far Miles' white-noise assumption is off."""
    return 100.0 * (miles(psd, fn, q) / sdof_grms(psd, fn, q) - 1.0)


__all__ = ["transmissibility", "peak_transmissibility_at_fn", "miles_grms", "miles", "sdof_grms",
           "relative_displacement_peak_m", "equivalent_static_load_n", "random_equivalent_srs",
           "miles_error_pct", "PSD"]

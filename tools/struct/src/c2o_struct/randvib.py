"""Random vibration response (TOOL_MAP T3 ``random``).

* A break-point ASD (g^2/Hz) is straight on log-log axes between points; its integral is
  exact per segment: int p1 (f/f1)^n df = p1 f1 / (n + 1) ((f2/f1)^(n+1) - 1), or p1 f1 ln(f2/f1)
  for n = -1. An envelope (pointwise maximum) of several spectra is integrated on a dense
  log grid.
* Miles' equation G_rms = sqrt(pi/2 f_n Q W(f_n)) for a base-excited SDOF and the direct
  integral sqrt(int |H(f)|^2 W(f) df) with the absolute-acceleration transmissibility, the
  independent route that also shows when Miles is not valid (sloped or notched input).
* 3-sigma peak and the equivalent static interface force m 3 G_rms g0.

Accelerations stay in g here (test specifications print g); forces are N.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from ._core import g0


@dataclass(frozen=True)
class PSD:
    f: tuple[float, ...]
    w: tuple[float, ...]
    name: str = ""

    @classmethod
    def from_points(cls, pts: Sequence[Sequence[float]], name: str = "", scale_db: float = 0.0,
                    factor: float | None = None) -> "PSD":
        f = [float(p[0]) for p in pts]
        if any(b <= a for a, b in zip(f, f[1:])) or f[0] <= 0:
            raise ValueError("PSD frequencies must be positive and increasing")
        k = factor if factor is not None else 10.0 ** (scale_db / 10.0)
        return cls(tuple(f), tuple(float(p[1]) * k for p in pts), name)

    @property
    def band(self) -> tuple[float, float]:
        return self.f[0], self.f[-1]

    def value_at(self, f):
        x = np.log(np.asarray(f, dtype=float))
        v = np.exp(np.interp(x, np.log(self.f), np.log(self.w), left=-np.inf, right=-np.inf))
        return float(v) if np.ndim(v) == 0 else v

    def area(self) -> float:
        tot = 0.0
        for (f1, p1), (f2, p2) in zip(zip(self.f, self.w), zip(self.f[1:], self.w[1:])):
            n = math.log(p2 / p1) / math.log(f2 / f1)
            if abs(n + 1.0) < 1e-12:
                tot += p1 * f1 * math.log(f2 / f1)
            else:
                tot += p1 * f1 / (n + 1.0) * ((f2 / f1) ** (n + 1.0) - 1.0)
        return tot

    def grms(self) -> float:
        return math.sqrt(self.area())


class Envelope:
    """Pointwise maximum of several break-point spectra."""

    def __init__(self, psds: Sequence[PSD], name: str = "envelope"):
        self.psds, self.name = list(psds), name
        self.band = (min(p.f[0] for p in psds), max(p.f[-1] for p in psds))
        self.f = tuple(sorted({x for p in psds for x in p.f}))

    def value_at(self, f):
        v = np.max([np.nan_to_num(np.asarray(p.value_at(f), dtype=float), neginf=0.0) for p in self.psds], axis=0)
        return float(v) if np.ndim(v) == 0 else v

    def grms(self, n: int = 200_001) -> float:
        fq = _grid(self.band, n, self.f)
        return math.sqrt(np.trapezoid(self.value_at(fq), fq))


def _grid(band, n, extra=()):
    fq = np.geomspace(band[0], band[1], n)
    return np.unique(np.concatenate([fq, [x for x in extra if band[0] <= x <= band[1]]]))


def spectrum(spec) -> PSD | Envelope:
    if isinstance(spec, (PSD, Envelope)):
        return spec
    return PSD.from_points(spec)


def transmissibility(f, fn: float, q: float):
    """|H| of absolute acceleration, base-excited SDOF."""
    z = 1.0 / (2.0 * q)
    r = np.asarray(f, dtype=float) / fn
    h = np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
    return float(h) if np.ndim(h) == 0 else h


def miles_grms(fn: float, q: float, asd: float) -> float:
    if fn <= 0 or q <= 0 or asd < 0:
        raise ValueError("fn and Q must be positive and the ASD not negative")
    return math.sqrt(math.pi / 2.0 * fn * q * asd)


def miles(spec, fn: float, q: float) -> float:
    return miles_grms(fn, q, float(spectrum(spec).value_at(fn)))


def sdof_grms(spec, fn: float, q: float, n: int = 200_001) -> float:
    """Direct integral of |H|^2 W over the input band (log grid with fn and break points added)."""
    s = spectrum(spec)
    fq = _grid(s.band, n, list(s.f) + [fn])
    return math.sqrt(np.trapezoid(transmissibility(fq, fn, q) ** 2 * s.value_at(fq), fq))


def white_noise_sdof_grms(fn: float, q: float, asd: float) -> float:
    """Exact response of a base-excited SDOF to white noise over 0..inf: Miles x sqrt(1 + 1/Q^2)."""
    return miles_grms(fn, q, asd) * math.sqrt(1.0 + 1.0 / q ** 2)


def response(spec, fn: float, q: float, mass: float | None = None, sigma: float = 3.0) -> dict:
    s = spectrum(spec)
    asd = float(s.value_at(fn))
    gm, ge = miles_grms(fn, q, asd), sdof_grms(s, fn, q)
    out = {"fn_hz": fn, "q": q, "asd_at_fn": asd, "miles_grms": gm, "direct_grms": ge,
           "miles_error_pct": 100.0 * (gm / ge - 1.0), "peak_g": sigma * gm, "sigma": sigma}
    if mass is not None:
        out["mass_kg"] = mass
        out["force_N"] = mass * sigma * gm * g0
    return out


def bench_grms(points) -> float:
    return PSD.from_points(points).grms()


def bench_miles(fn: float, q: float, asd: float) -> float:
    return miles_grms(fn, q, asd)


def bench_envelope_miles(fn: float, q: float, spectra: list, factors: list) -> float:
    env = Envelope([PSD.from_points(p, factor=k) for p, k in zip(spectra, factors)])
    return miles(env, fn, q)

"""Controlled impedance of board transmission lines (quasi-TEM closed forms).

Single-ended lines
  ``microstrip``     Hammerstad and Jensen (1980), with their thickness correction;
                     accuracy about 0.2 % in Z0 for zero thickness.
  ``microstrip_ipc`` IPC-2141 / Analog Devices MT-094 Eq. 3:
                     Z0 = 87/sqrt(er + 1.41) ln(5.98 h/(0.8 w + t)) (rough, 0.1 < w/h < 2.0).
  ``stripline``      symmetric: Cohn's exact conformal-mapping result for a zero-thickness strip,
                     Z0 = 30 pi/sqrt(er) K(k)/K(k'), k = sech(pi w/2b); with thickness, Wheeler's
                     1978 formula.
  ``stripline_asym`` offset stripline between planes h1 and h2 away: the two symmetric lines of
                     spacing 2 h1 + t and 2 h2 + t in parallel, Z = 2 Z1 Z2/(Z1 + Z2) (Cohn's
                     approximation as used by most calculators).

Differential pairs (edge-coupled, IPC-2141 approximations; the field solver is the check):
  microstrip Zdiff = 2 Z0 (1 - 0.48 exp(-0.96 s/h)); stripline Zdiff = 2 Z0 (1 - 0.347 exp(-2.9 s/b)).

``fieldsolve`` computes the same quantities by finite differences as the independent route.
All lengths in m.
"""
from __future__ import annotations

import math

from scipy.optimize import brentq
from scipy.special import ellipk, ellipkm1

ETA0 = 376.730313668        # ohm, impedance of free space (CODATA 2018)
C0 = 299792458.0


# ---------------------------------------------------------------- microstrip
def _hj_z01(u: float) -> float:
    f = 6.0 + (2 * math.pi - 6.0) * math.exp(-((30.666 / u) ** 0.7528))
    return ETA0 / (2 * math.pi) * math.log(f / u + math.sqrt(1.0 + (2.0 / u) ** 2))


def _hj_eeff(u: float, er: float) -> float:
    a = (1.0 + math.log((u ** 4 + (u / 52.0) ** 2) / (u ** 4 + 0.432)) / 49.0
         + math.log(1.0 + (u / 18.1) ** 3) / 18.7)
    b = 0.564 * ((er - 0.9) / (er + 3.0)) ** 0.053
    return (er + 1.0) / 2.0 + (er - 1.0) / 2.0 * (1.0 + 10.0 / u) ** (-a * b)


def microstrip(w: float, h: float, er: float, t: float = 0.0) -> tuple[float, float]:
    """(Z0 ohm, effective permittivity) of a surface microstrip, Hammerstad and Jensen 1980."""
    if w <= 0 or h <= 0 or er < 1 or t < 0:
        raise ValueError("w, h positive, er >= 1, t >= 0")
    u = w / h
    if t == 0:
        ee = _hj_eeff(u, er)
        return _hj_z01(u) / math.sqrt(ee), ee
    th = t / h
    coth2 = 1.0 / math.tanh(math.sqrt(6.517 * u)) ** 2
    du1 = th / math.pi * math.log(1.0 + 4.0 * math.e / (th * coth2))
    dur = 0.5 * (1.0 + 1.0 / math.cosh(math.sqrt(er - 1.0))) * du1
    u1, ur = u + du1, u + dur
    ee_r = _hj_eeff(ur, er)
    z = _hj_z01(ur) / math.sqrt(ee_r)
    ee = ee_r * (_hj_z01(u1) / _hj_z01(ur)) ** 2
    return z, ee


def microstrip_ipc(w: float, h: float, er: float, t: float = 0.0) -> float:
    """IPC-2141 surface microstrip (ADI MT-094 Eq. 3)."""
    return 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))


def embedded_microstrip(w: float, h: float, er: float, t: float, cover: float) -> tuple[float, float]:
    """Microstrip under a dielectric cover of thickness ``cover`` (solder mask, or prepreg with
    no plane above). The effective permittivity is moved towards er by
    er_eff' = er_eff exp(-2 c/h) + er (1 - exp(-2 c/h)), and Z0 scales as 1/sqrt(er_eff').
    Engineering estimate (no benchmark); the field solver is the check."""
    z, ee = microstrip(w, h, er, t)
    x = math.exp(-2.0 * cover / h)
    ee2 = ee * x + er * (1.0 - x)
    return z * math.sqrt(ee / ee2), ee2


# ---------------------------------------------------------------- stripline
def stripline_cohn(w: float, b: float, er: float) -> float:
    """Exact Z0 of a zero-thickness strip centred between planes ``b`` apart (Cohn 1954)."""
    if w <= 0 or b <= 0:
        raise ValueError("w and b must be positive")
    x = math.pi * w / (2.0 * b)
    m = 1.0 / math.cosh(x) ** 2 if x < 350 else 0.0      # k^2 = sech^2 x
    m1 = math.tanh(x) ** 2 if x > 1e-8 else x * x        # k'^2 = tanh^2 x = 1 - m
    K = ellipk(m) if m < 0.5 else ellipkm1(m1)           # ellipkm1(p) = K(1 - p), stable near m = 1
    Kp = ellipk(m1) if m1 < 0.5 else ellipkm1(m)
    return 30.0 * math.pi / math.sqrt(er) * K / Kp


def stripline_wheeler(w: float, b: float, er: float, t: float) -> float:
    """Z0 of a centred strip of thickness ``t`` (Wheeler 1978, as given by Wadell 1991)."""
    if t <= 0:
        return stripline_cohn(w, b, er)
    x = t / b
    m = 2.0 / (1.0 + (2.0 / 3.0) * x / (1.0 - x))
    dw = (x / (math.pi * (1.0 - x))) * (1.0 - 0.5 * math.log((x / (2.0 - x)) ** 2
                                                             + (0.0796 * x / (w / b + 1.1 * x)) ** m))
    wp = w / (b - t) + dw
    return 30.0 / math.sqrt(er) * math.log(1.0 + 4.0 / (math.pi * wp) * (
        8.0 / (math.pi * wp) + math.sqrt((8.0 / (math.pi * wp)) ** 2 + 6.27)))


def stripline(w: float, b: float, er: float, t: float = 0.0) -> float:
    """Symmetric stripline Z0: Cohn exact for t = 0, Wheeler 1978 otherwise."""
    return stripline_cohn(w, b, er) if t == 0 else stripline_wheeler(w, b, er, t)


def stripline_asym(w: float, h1: float, h2: float, er: float, t: float = 0.0) -> float:
    """Offset stripline: dielectric h1 from one plane to the strip, h2 from the strip to the other."""
    z1 = stripline(w, 2 * h1 + t, er, t)
    z2 = stripline(w, 2 * h2 + t, er, t)
    return 2.0 * z1 * z2 / (z1 + z2)


# ---------------------------------------------------------------- pairs and delay
def diff_microstrip(w: float, s: float, h: float, er: float, t: float = 0.0) -> float:
    z0, _ = microstrip(w, h, er, t)
    return 2.0 * z0 * (1.0 - 0.48 * math.exp(-0.96 * s / h))


def diff_stripline(w: float, s: float, b: float, er: float, t: float = 0.0) -> float:
    return 2.0 * stripline(w, b, er, t) * (1.0 - 0.347 * math.exp(-2.9 * s / b))


def delay_s_per_m(eeff: float) -> float:
    return math.sqrt(eeff) / C0


def delay_ipc_microstrip_ps_per_in(er: float) -> float:
    """MT-094 Eq. 6: tpd = 85 sqrt(0.475 er + 0.67) ps/in."""
    return 85.0 * math.sqrt(0.475 * er + 0.67)


# ---------------------------------------------------------------- generic line description
def line_z0(kind: str, w: float, er: float, t: float = 0.0, h: float | None = None,
            h1: float | None = None, h2: float | None = None, s: float | None = None,
            cover: float = 0.0) -> tuple[float, float]:
    """(Z, er_eff) for ``kind`` in microstrip, embedded_microstrip, stripline, stripline_asym,
    diff_microstrip, diff_stripline. For pairs Z is the differential impedance. For a
    stripline er_eff = er."""
    if kind == "microstrip":
        return microstrip(w, h, er, t)
    if kind == "embedded_microstrip":
        return embedded_microstrip(w, h, er, t, cover)
    if kind == "stripline":
        return stripline(w, h1 + h2 + t, er, t), er
    if kind == "stripline_asym":
        return stripline_asym(w, h1, h2, er, t), er
    if kind == "diff_microstrip":
        return diff_microstrip(w, s, h, er, t), microstrip(w, h, er, t)[1]
    if kind == "diff_stripline":
        if abs(h1 - h2) > 1e-9 * max(h1, h2):
            z1 = diff_stripline(w, s, 2 * h1 + t, er, t)
            z2 = diff_stripline(w, s, 2 * h2 + t, er, t)
            return 2.0 * z1 * z2 / (z1 + z2), er
        return diff_stripline(w, s, h1 + h2 + t, er, t), er
    raise ValueError(f"unknown line kind {kind!r}")


def solve_width(target_ohm: float, kind: str, er: float, t: float = 0.0, **geom) -> float:
    """Width that gives ``target_ohm`` for a line kind (Z falls monotonically with width)."""
    f = lambda w: line_z0(kind, w, er, t, **geom)[0] - target_ohm  # noqa: E731
    lo, hi = 1e-6, 0.05
    if f(lo) < 0 or f(hi) > 0:
        raise ValueError(f"{target_ohm} ohm is out of reach for this {kind} geometry")
    return brentq(f, lo, hi, xtol=1e-12, rtol=1e-12)

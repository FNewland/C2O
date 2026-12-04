"""Geomagnetic field: centred dipole and IGRF-14 spherical-harmonic synthesis.

All inputs and outputs in SI (m, rad, T). Positions are Earth-fixed (ECEF,
geocentric) unless a function says ECI; :func:`c2o_core.orbit.gmst` gives the
rotation angle between the two.

Methods and sources
-------------------
* Centred dipole magnitude B = B0 (r_ref/r)^3 sqrt(1 + 3 sin^2 lambda), lambda
  the magnetic latitude (NASA SP-8018 dipole approximation; any attitude-control
  text). B0 defaults to the IGRF-14 degree-1 strength at 2025.0
  (sqrt(g10^2 + g11^2 + h11^2) = 29.73 uT at 6371.2 km); a tool that follows the
  simulator passes its own B0.
* IGRF-14 (IAGA Working Group V-MOD, 14th generation, main field 2025.0 and
  secular variation to 2030), Schmidt semi-normalised coefficients to degree 13,
  shipped as ``data/igrf14.yaml`` (SHA-256 in ``data/MANIFEST.yaml``; values
  compared with NOAA NCEI ``igrf14coeffs.txt`` on 2026-12-04). Geocentric
  spherical synthesis, the same recursion as ``tools/adcsbud`` (to which it is
  compared in the tests).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import data as _data

#: IGRF reference radius, m
IGRF_REFERENCE_RADIUS = 6371200.0


@lru_cache(maxsize=1)
def _igrf_table() -> dict:
    return _data.load_yaml("igrf14")


def igrf_epoch_range() -> tuple[float, float]:
    """Decimal years the shipped IGRF-14 table may be used for (2020.0, 2030.0)."""
    tab = _igrf_table()
    return float(tab["epoch"]) - 5.0, float(tab["valid_to"])


def igrf_coefficients(year: float, nmax: int = 13) -> tuple[np.ndarray, np.ndarray, float]:
    """IGRF-14 g, h (nT, arrays [n, m]) at decimal ``year`` and the reference radius (m).

    Main field at 2025.0 plus secular variation times (year - 2025.0). Accepted
    for 2020.0-2030.0, as ``tools/adcsbud`` does; before 2025.0 the linear SV is
    run backwards, which IGRF-14 itself does not define (it gives DGRF 2020).
    """
    tab = _igrf_table()
    lo, hi = igrf_epoch_range()
    if not lo <= year <= hi:
        raise ValueError(f"IGRF-14 table is valid {lo:g}-{hi:g} (asked {year})")
    if not 1 <= nmax <= 13:
        raise ValueError("nmax must be 1-13")
    g = np.zeros((nmax + 1, nmax + 1))
    h = np.zeros_like(g)
    dt = year - float(tab["epoch"])
    for kind, n, m, val, sv in tab["coefficients"]:
        if n <= nmax:
            (g if kind == "g" else h)[n, m] = val + sv * dt
    return g, h, float(tab["reference_radius_m"])


def igrf_dipole(year: float = 2025.0) -> tuple[float, tuple[float, float, float]]:
    """(B0 in T, unit dipole axis in ECEF pointing to the geomagnetic north pole)."""
    g, h, _ = igrf_coefficients(year, 1)
    b0 = math.sqrt(g[1, 0] ** 2 + g[1, 1] ** 2 + h[1, 1] ** 2)
    # the moment points south (g10 < 0); the boreal geomagnetic pole is -m_hat
    axis = -np.array([g[1, 1], h[1, 1], g[1, 0]]) / b0
    return 1e-9 * b0, tuple(float(x) for x in axis)


def igrf_dipole_b0(year: float = 2025.0) -> float:
    """IGRF degree-1 dipole strength at the reference radius, T."""
    return igrf_dipole(year)[0]


def dipole_field(r_m: float, mag_lat_rad: float = 0.0, b0: float | None = None,
                 r_ref: float = IGRF_REFERENCE_RADIUS) -> float:
    """Centred-dipole magnitude B0 (r_ref/r)^3 sqrt(1 + 3 sin^2 lambda), T.

    ``b0`` defaults to :func:`igrf_dipole_b0` at 2025.0 with ``r_ref`` the IGRF
    reference radius. Pass both to follow another convention (the EOSAT-1
    simulator uses its own B0 and the equatorial radius).
    """
    if b0 is None:
        b0 = igrf_dipole_b0(2025.0)
    return b0 * (r_ref / r_m) ** 3 * math.sqrt(1.0 + 3.0 * math.sin(mag_lat_rad) ** 2)


def dipole_field_range(r_m: float, b0: float | None = None,
                       r_ref: float = IGRF_REFERENCE_RADIUS) -> tuple[float, float]:
    """(magnetic equator, magnetic pole) dipole magnitudes at radius ``r_m``, T."""
    return dipole_field(r_m, 0.0, b0, r_ref), dipole_field(r_m, math.pi / 2, b0, r_ref)


def dipole_field_ecef(r_ecef, b0: float | None = None, axis=(0.0, 0.0, 1.0),
                      r_ref: float = IGRF_REFERENCE_RADIUS) -> np.ndarray:
    """Centred-dipole field vector, T. ``axis`` is the unit vector to the boreal
    geomagnetic pole (default the rotation axis); the field there points down."""
    if b0 is None:
        b0 = igrf_dipole_b0(2025.0)
    r = np.asarray(r_ecef, dtype=float)
    rn = float(np.linalg.norm(r))
    rh = r / rn
    m = -b0 * np.asarray(axis, dtype=float) / float(np.linalg.norm(axis))
    return (r_ref / rn) ** 3 * (3.0 * float(m @ rh) * rh - m)


def _schmidt(nmax: int, theta: float) -> tuple[np.ndarray, np.ndarray]:
    """Schmidt semi-normalised P_n^m(cos theta) and dP/dtheta."""
    c, s = math.cos(theta), math.sin(theta)
    P = np.zeros((nmax + 1, nmax + 1))
    dP = np.zeros_like(P)
    P[0, 0] = 1.0
    for n in range(1, nmax + 1):
        for m in range(n + 1):
            if n == m:
                P[n, m] = s * P[n - 1, m - 1]
                dP[n, m] = c * P[n - 1, m - 1] + s * dP[n - 1, m - 1]
            elif n == 1:
                P[n, m] = c * P[n - 1, m]
                dP[n, m] = -s * P[n - 1, m] + c * dP[n - 1, m]
            else:
                K = ((n - 1) ** 2 - m * m) / ((2 * n - 1) * (2 * n - 3))
                P[n, m] = c * P[n - 1, m] - K * P[n - 2, m]
                dP[n, m] = -s * P[n - 1, m] + c * dP[n - 1, m] - K * dP[n - 2, m]
    S = np.zeros_like(P)
    S[0, 0] = 1.0
    for n in range(1, nmax + 1):
        S[n, 0] = S[n - 1, 0] * (2 * n - 1) / n
        for m in range(1, n + 1):
            S[n, m] = S[n, m - 1] * math.sqrt((n - m + 1) * (2 if m == 1 else 1) / (n + m))
    return P * S, dP * S


def igrf_field_rtp(r_m: float, colat_rad: float, lon_rad: float, year: float,
                   nmax: int = 13) -> tuple[float, float, float]:
    """IGRF (B_r, B_theta, B_phi) in T at a geocentric point (radius, colatitude, east longitude)."""
    g, h, a = igrf_coefficients(year, nmax)
    P, dP = _schmidt(nmax, colat_rad)
    st = max(math.sin(colat_rad), 1e-12)
    Br = Bt = Bp = 0.0
    for n in range(1, nmax + 1):
        ar = (a / r_m) ** (n + 2)
        for m in range(n + 1):
            cm, sm = math.cos(m * lon_rad), math.sin(m * lon_rad)
            gh = g[n, m] * cm + h[n, m] * sm
            Br += ar * (n + 1) * gh * P[n, m]
            Bt -= ar * gh * dP[n, m]
            Bp += ar * m * (g[n, m] * sm - h[n, m] * cm) * P[n, m] / st
    return 1e-9 * Br, 1e-9 * Bt, 1e-9 * Bp


def igrf_field_ecef(r_ecef, year: float, nmax: int = 13) -> np.ndarray:
    """IGRF-14 field vector in ECEF (geocentric synthesis), T."""
    x, y, z = (float(c) for c in r_ecef)
    r = math.sqrt(x * x + y * y + z * z)
    theta, phi = math.acos(z / r), math.atan2(y, x)
    Br, Bt, Bp = igrf_field_rtp(r, theta, phi, year, nmax)
    st, ct, cp, sp = math.sin(theta), math.cos(theta), math.cos(phi), math.sin(phi)
    e_r = np.array([st * cp, st * sp, ct])
    e_t = np.array([ct * cp, ct * sp, -st])
    e_p = np.array([-sp, cp, 0.0])
    return Br * e_r + Bt * e_t + Bp * e_p


def field_ecef(r_ecef, year: float = 2025.0, model: str = "igrf", nmax: int = 13) -> np.ndarray:
    """Field vector in ECEF, T. ``model``: ``"igrf"`` (degree ``nmax``),
    ``"igrf_dipole"`` (IGRF degree-1 tilted dipole) or ``"dipole"`` (axial dipole
    with the IGRF B0)."""
    if model == "igrf":
        return igrf_field_ecef(r_ecef, year, nmax)
    if model == "igrf_dipole":
        return igrf_field_ecef(r_ecef, year, 1)
    if model == "dipole":
        return dipole_field_ecef(r_ecef, igrf_dipole_b0(year))
    raise ValueError(f"unknown field model {model!r} (igrf, igrf_dipole, dipole)")


__all__ = ["IGRF_REFERENCE_RADIUS", "igrf_coefficients", "igrf_epoch_range", "igrf_dipole",
           "igrf_dipole_b0", "dipole_field", "dipole_field_range", "dipole_field_ecef",
           "igrf_field_rtp", "igrf_field_ecef", "field_ecef"]

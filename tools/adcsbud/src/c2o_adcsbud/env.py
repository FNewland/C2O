"""Orbit environment needed by the ADCS budgets: circular-orbit rates, the
geomagnetic field (centred dipole and IGRF-14), solar pressure, Earth
rotation angle and a cylindrical eclipse test.

All inputs and outputs are SI floats (m, s, rad, T, N/m^2). Constants come
from ``c2o_core.constants``; field models come from ``data/`` (see
``data/MANIFEST.yaml``).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

from ._core import constants

MU = float(constants.MU_EARTH)
R_E = float(constants.R_EARTH_EQ)
C_LIGHT = float(constants.C_LIGHT)
S_1AU = float(constants.SOLAR_CONSTANT_1AU)
DATA = Path(__file__).resolve().parent / "data"


# ------------------------------------------------------------------ circular orbit
def orbit_radius(alt_m: float, r_earth: float = R_E) -> float:
    """Geocentric radius of a circular orbit, m (equatorial Earth radius by default)."""
    return r_earth + alt_m


def orbit_rate(r_m: float, mu: float = MU) -> float:
    """Mean motion n = sqrt(mu / r^3), rad/s."""
    return math.sqrt(mu / r_m ** 3)


def orbital_speed(r_m: float, mu: float = MU) -> float:
    """Circular speed sqrt(mu / r), m/s."""
    return math.sqrt(mu / r_m)


def orbital_period(r_m: float, mu: float = MU) -> float:
    return 2 * math.pi / orbit_rate(r_m, mu)


def period_from_mean_motion(rev_per_day: float) -> float:
    """Period from a TLE mean motion (rev/day), s."""
    return 86400.0 / rev_per_day


def solar_pressure(flux: float = S_1AU, c: float = C_LIGHT) -> float:
    """Solar radiation pressure on a perfect absorber, P = S / c, N/m^2."""
    return flux / c


# ------------------------------------------------------------------ Earth rotation
def gmst(jd_ut1: float) -> float:
    """Greenwich mean sidereal time, rad (IAU 1982 polynomial in degrees, the form the
    EOSAT-1 simulator and books/S4 use)."""
    d = jd_ut1 - 2451545.0
    T = d / 36525.0
    g = (280.46061837 + 360.98564736629 * d + 0.000387933 * T * T - T ** 3 / 38710000.0) % 360.0
    return math.radians(g)


def rot3(angle: float) -> np.ndarray:
    """Passive (frame) rotation about axis 3: rot3(gmst) maps ECI to ECEF."""
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


def eclipse_cylindrical(r_eci: np.ndarray, s_hat: np.ndarray, r_earth: float = R_E) -> bool:
    """Cylindrical umbra test (as books/S4 Chapter 4 and the simulator torque model)."""
    p = float(r_eci @ s_hat)
    return p < 0 and float(np.linalg.norm(r_eci - p * s_hat)) < r_earth


# ------------------------------------------------------------------ geomagnetic field
def dipole_field(r_m: float, mag_lat_rad: float = 0.0, b0: float = 3.12e-5,
                 r_ref: float = R_E) -> float:
    """Centred-dipole field magnitude B = b0 (r_ref/r)^3 sqrt(1 + 3 sin^2 lambda), T.

    lambda is the magnetic latitude: the field is b0 (r_ref/r)^3 at the magnetic equator and
    twice that over the magnetic poles (NASA SP-8018 dipole approximation).
    """
    return b0 * (r_ref / r_m) ** 3 * math.sqrt(1.0 + 3.0 * math.sin(mag_lat_rad) ** 2)


def dipole_field_range(r_m: float, b0: float = 3.12e-5, r_ref: float = R_E) -> tuple[float, float]:
    """(equator, pole) dipole field magnitude at radius r, T."""
    return dipole_field(r_m, 0.0, b0, r_ref), dipole_field(r_m, math.pi / 2, b0, r_ref)


@lru_cache(maxsize=None)
def _igrf_table() -> dict:
    return yaml.safe_load((DATA / "igrf14.yaml").read_text(encoding="utf-8"))


def igrf_coefficients(year: float, nmax: int = 13) -> tuple[np.ndarray, np.ndarray, float]:
    """IGRF-14 g, h (nT) at decimal ``year`` (main field + secular variation) and a_ref (m)."""
    tab = _igrf_table()
    g = np.zeros((nmax + 1, nmax + 1))
    h = np.zeros_like(g)
    dt = year - float(tab["epoch"])
    if not -5.0 <= dt <= float(tab["valid_to"]) - float(tab["epoch"]):
        raise ValueError(f"IGRF-14 table is valid {float(tab['epoch']) - 5:g}-{tab['valid_to']} (asked {year})")
    for kind, n, m, val, sv in tab["coefficients"]:
        if n <= nmax:
            (g if kind == "g" else h)[n, m] = val + sv * dt
    return g, h, float(tab["reference_radius_m"])


def _schmidt(nmax: int, theta: float) -> tuple[np.ndarray, np.ndarray]:
    """Schmidt semi-normalised associated Legendre functions P_n^m(cos theta) and dP/dtheta."""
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


def igrf_ecef(r_ecef: np.ndarray, year: float, nmax: int = 13) -> np.ndarray:
    """IGRF-14 field vector in ECEF (geocentric spherical synthesis), T."""
    g, h, a = igrf_coefficients(year, nmax)
    x, y, z = (float(c) for c in r_ecef)
    r = math.sqrt(x * x + y * y + z * z)
    theta, phi = math.acos(z / r), math.atan2(y, x)
    P, dP = _schmidt(nmax, theta)
    st = max(math.sin(theta), 1e-12)
    Br = Bt = Bp = 0.0
    for n in range(1, nmax + 1):
        ar = (a / r) ** (n + 2)
        for m in range(n + 1):
            cm, sm = math.cos(m * phi), math.sin(m * phi)
            gh = g[n, m] * cm + h[n, m] * sm
            Br += ar * (n + 1) * gh * P[n, m]
            Bt -= ar * gh * dP[n, m]
            Bp += ar * m * (g[n, m] * sm - h[n, m] * cm) * P[n, m] / st
    ct, cp, sp = math.cos(theta), math.cos(phi), math.sin(phi)
    e_r = np.array([st * cp, st * sp, ct])
    e_t = np.array([ct * cp, ct * sp, -st])
    e_p = np.array([-sp, cp, 0.0])
    return 1e-9 * (Br * e_r + Bt * e_t + Bp * e_p)


@dataclass(frozen=True)
class FieldModel:
    """A geomagnetic field model usable along an orbit.

    ``kind`` is ``dipole`` (centred dipole with moment ``m_ecef`` in T at ``r_ref``) or
    ``igrf`` (full IGRF-14 synthesis to degree ``nmax`` at decimal ``year``).
    """
    name: str
    kind: str
    m_ecef: tuple[float, float, float] = (0.0, 0.0, 0.0)
    r_ref: float = R_E
    year: float = 2026.0
    nmax: int = 13

    @property
    def b0(self) -> float:
        if self.kind == "dipole":
            return float(np.linalg.norm(self.m_ecef))
        g, h, _ = igrf_coefficients(self.year, 1)
        return 1e-9 * math.sqrt(g[1, 0] ** 2 + g[1, 1] ** 2 + h[1, 1] ** 2)

    def ecef(self, r_ecef: np.ndarray) -> np.ndarray:
        if self.kind == "igrf":
            return igrf_ecef(r_ecef, self.year, self.nmax)
        m = np.asarray(self.m_ecef)
        r = float(np.linalg.norm(r_ecef))
        rh = np.asarray(r_ecef) / r
        return (self.r_ref / r) ** 3 * (3.0 * float(m @ rh) * rh - m)

    def eci(self, r_eci: np.ndarray, gmst_rad: float) -> np.ndarray:
        """Field in ECI at ``r_eci`` given the Earth rotation angle."""
        R = rot3(gmst_rad)
        return R.T @ self.ecef(R @ np.asarray(r_eci))


def field_model(name: str = "sim_tilted_dipole", year: float = 2026.0, nmax: int = 13) -> FieldModel:
    """Load a field model by name: ``sim_tilted_dipole``, ``igrf14_dipole`` or ``igrf14``."""
    if name == "igrf14":
        return FieldModel("igrf14", "igrf", year=year, nmax=nmax)
    doc = yaml.safe_load((DATA / "field_models.yaml").read_text(encoding="utf-8"))["models"]
    if name not in doc:
        raise KeyError(f"unknown field model {name!r}: {sorted(doc) + ['igrf14']}")
    d = doc[name]
    if "from_igrf" in d:
        g, h, a = igrf_coefficients(year, 1)
        m = 1e-9 * np.array([g[1, 1], h[1, 1], g[1, 0]])
        return FieldModel(name, "dipole", tuple(float(x) for x in m), a, year, 1)
    th, ph = math.radians(d["pole_colatitude_deg"]), math.radians(d["pole_east_longitude_deg"])
    mh = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
    return FieldModel(name, "dipole", tuple(float(x) for x in d["sign"] * d["b0_T"] * mh),
                      float(d["r_ref_m"]), year, 1)


def decimal_year(jd: float) -> float:
    """Decimal year from a Julian date (365.25-day years from J2000)."""
    return 2000.0 + (jd - 2451545.0) / 365.25

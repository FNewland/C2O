"""Meteoroid flux: the Grün interplanetary model with Earth focusing and shielding.

All arguments and results are SI: mass in kg, diameter in m, density in kg/m^3,
altitude in m, flux in impacts per m^2 per second (multiply by ``YEAR_S`` for
per year). The model coefficients come from ``data/grun_ecss.yaml``.

Flux definition (ECSS-E-ST-10-04C cl. 10.2.4.1): particles of mass m or larger
striking a single-sided, randomly oriented flat plate. Under an isotropic flux a
fixed one-sided plate collects the same flux, so this is also the flux on one face
of a spacecraft before Earth shielding and focusing are applied.
"""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Sequence

import numpy as np

from . import models

G_PER_KG = 1.0e3
G_CM3_PER_KG_M3 = 1.0e-3


def _grun_g(m_g):
    c = models.load("grun_ecss")
    a1, a2, a3 = c["F1"], c["F2"], c["F3"]
    m = np.asarray(m_g, float)
    f1 = (a1["a"] * m ** a1["b"] + a1["c"]) ** a1["e"]
    f2 = a2["a"] * (m + a2["c1"] * m ** 2 + a2["c2"] * m ** 4) ** a2["e"]
    f3 = a3["a"] * (m + a3["c1"] * m ** 2) ** a3["e"]
    return f1 + f2 + f3


def grun_flux(m_kg):
    """Cumulative Grün flux at 1 AU of particles of mass >= m (m^-2 s^-1).

    The published form is 3.15576e7 (F1+F2+F3) per m^2 per year with m in grams;
    3.15576e7 s is the Julian year, so F1+F2+F3 is the flux per second."""
    out = _grun_g(np.asarray(m_kg, float) * G_PER_KG)
    return float(out) if np.ndim(out) == 0 else out


def grun_flux_per_year(m_kg):
    """The published form, m^-2 yr^-1 (for comparison with ECSS Table J-5)."""
    c = models.load("grun_ecss")
    return np.asarray(grun_flux(m_kg)) * float(c["year_s"])


# ------------------------------------------------------------------ mass <-> diameter
def density_model(name: str | float = "spenvis_piecewise"):
    """Return ``rho(m_kg) -> kg/m^3``. ``name`` is a key of ``densities`` in
    grun_ecss.yaml or a constant density in kg/m^3."""
    if isinstance(name, (int, float)) and not isinstance(name, bool):
        rho = float(name)
        return lambda m: np.full_like(np.asarray(m, float), rho)
    d = models.load("grun_ecss")["densities"].get(name)
    if d is None:
        raise KeyError(f"unknown meteoroid density model {name!r}")
    if "breaks_g" not in d:
        rho = d["rho_g_cm3"] / G_CM3_PER_KG_M3
        return lambda m: np.full_like(np.asarray(m, float), rho)
    b1, b2 = (x / G_PER_KG for x in d["breaks_g"])
    r1, r2, r3 = (x / G_CM3_PER_KG_M3 for x in d["rho_g_cm3"])

    def rho(m):
        m = np.asarray(m, float)
        return np.where(m < b1, r1, np.where(m <= b2, r2, r3))
    return rho


def mass_from_diameter(d_m, density="spenvis_piecewise"):
    """Mass (kg) of a sphere of diameter ``d_m`` with the density model.

    With a piecewise density one diameter can match two densities at a break
    (the curve in diameter jumps there). The densest consistent value is taken,
    as books/D3 ``ch15_mmod.met_mass_from_d`` does: densities are tried from the
    smallest-mass branch upward and the first self-consistent one wins."""
    rho_of = density_model(density)
    d = np.atleast_1d(np.asarray(d_m, float))
    if isinstance(density, str) and "breaks_g" in models.load("grun_ecss")["densities"][density]:
        rhos = [r / G_CM3_PER_KG_M3 for r in models.load("grun_ecss")["densities"][density]["rho_g_cm3"]]
    else:
        rhos = [float(rho_of(np.array(1.0)))]
    out = np.full_like(d, np.nan)
    for rho in rhos:                         # first self-consistent density wins
        m = rho * math.pi / 6.0 * d ** 3
        ok = np.isnan(out) & np.isclose(rho_of(m), rho)
        out[ok] = m[ok]
    gap = np.isnan(out)
    out[gap] = rhos[-1] * math.pi / 6.0 * d[gap] ** 3
    return float(out[0]) if np.ndim(d_m) == 0 else out


def diameter_from_mass(m_kg, density="spenvis_piecewise"):
    rho = density_model(density)(m_kg)
    out = (6.0 * np.asarray(m_kg, float) / (math.pi * rho)) ** (1.0 / 3.0)
    return float(out) if np.ndim(m_kg) == 0 else out


def grun_flux_diameter(d_m, density="spenvis_piecewise"):
    """Grün flux (m^-2 s^-1) of particles of diameter >= d."""
    return grun_flux(mass_from_diameter(d_m, density))


# ------------------------------------------------------------------ Earth corrections
def _r_atm(r_earth_m=None, atm_m=None):
    c = models.load("grun_ecss")
    r = c["earth_radius_km"] * 1e3 if r_earth_m is None else r_earth_m
    a = c["atmosphere_km"] * 1e3 if atm_m is None else atm_m
    return r, a


def shielding_angle(alt_m: float, r_earth_m=None, atm_m=None) -> float:
    """Half-angle eta (rad) of the cone Earth plus 100 km of atmosphere blocks:
    sin eta = (R + 100 km)/(R + h)."""
    r, a = _r_atm(r_earth_m, atm_m)
    s = (r + a) / (r + alt_m)
    if not 0.0 < s <= 1.0:
        raise ValueError("altitude must be at least the 100 km atmosphere height")
    return math.asin(s)


def focusing_factor(alt_m: float, r_earth_m=None, atm_m=None) -> float:
    """SPENVIS gravitational focusing G = 1 + (R+100)/(R+h) (SPENVIS-METDEB 2.1.3.2)."""
    r, a = _r_atm(r_earth_m, atm_m)
    return 1.0 + (r + a) / (r + alt_m)


def shielding_mean(alt_m: float, r_earth_m=None, atm_m=None) -> float:
    """Mean shielding factor of a randomly oriented plate, (1 + cos eta)/2 (ECSS C-13)."""
    return 0.5 * (1.0 + math.cos(shielding_angle(alt_m, r_earth_m, atm_m)))


def ecss_table_factors(alt_m: float) -> dict:
    """G_bar, sf and K of ECSS Table J-6, linearly interpolated in log altitude."""
    t = models.load("grun_ecss")["table_j6"]
    h = np.log10(np.asarray(t["altitude_km"], float))
    x = math.log10(alt_m / 1e3)
    if not h[0] <= x <= h[-1]:
        raise ValueError("altitude outside ECSS Table J-6 (100 to 100 000 km)")
    return {k: float(np.interp(x, h, t[k])) for k in ("G_bar", "sf", "K")}


def unblocked_fraction(normal: Sequence[float], eta: float, method: str = "closed",
                       nth: int = 400, nph: int = 800) -> float:
    """Cosine-weighted fraction of a face's hemisphere not blocked by Earth.

    ``normal`` is the face normal in the local frame (z = zenith, x = velocity).
    The blocked set is the cone of half-angle ``eta`` about nadir.

    ``method="closed"`` uses the plate-to-sphere view factor (the blocked
    cosine-weighted fraction of an isotropic field is exactly the view factor
    from the plate to the blocking sphere): ``1 - F(cos theta_nadir, sin eta)``,
    ``c2o_core.orbit.albedo_view_factor_plate``. ``method="grid"`` integrates on
    a midpoint grid in the face's own polar coordinates, as books/D3
    ``ch15_mmod.py`` does (400 x 800 points)."""
    n = np.asarray(normal, float)
    n = n / np.linalg.norm(n)
    return _unblocked(tuple(float(x) for x in n), float(eta), method, nth, nph)


@lru_cache(maxsize=256)
def _unblocked(n: tuple, eta: float, method: str, nth: int, nph: int) -> float:
    n = np.asarray(n, float)
    if method == "closed":
        from c2o_core.orbit import albedo_view_factor_plate
        return 1.0 - albedo_view_factor_plate(float(-n[2]), math.sin(eta))
    if method != "grid":
        raise ValueError("method is 'closed' or 'grid'")
    th = (np.arange(nth) + 0.5) * (math.pi / 2) / nth
    ph = (np.arange(nph) + 0.5) * 2 * math.pi / nph
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    w = np.cos(TH) * np.sin(TH)
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n, a)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    z = np.cos(TH) * n[2] + np.sin(TH) * (np.cos(PH) * u[2] + np.sin(PH) * v[2])
    blocked = z < -math.cos(eta)
    return float((w * ~blocked).sum() / w.sum())


def sphere_visible_fraction(eta: float, n: int = 200001) -> float:
    """Second route for the mean shielding factor: the fraction of directions on a
    sphere (uniform in cos) outside the nadir cone of half-angle eta, on a grid."""
    mu = np.linspace(-1.0, 1.0, n)
    return float(np.mean(mu > -math.cos(eta)))

"""Functions the benchmark files call (``method: c2o_mmod.benchfns:<name>``).

Each takes SI keyword inputs (parsed by ``c2o_core.bench`` from ``input_dims``) and
returns the number in the unit the benchmark's source prints.
"""
from __future__ import annotations

import math
from functools import lru_cache

from . import ble, meteoroid, risk
from ._core import YEAR_S

D3_S_SFU = 139.31898734177216      # books/D3 R15.4 (13-month mean F10.7 2025-08..2026-08, GFZ)


def grun_per_year(m_kg: float) -> float:
    """Grün flux, m^-2 yr^-1, mass >= m (ECSS Table J-5 column N_met)."""
    return float(meteoroid.grun_flux_per_year(m_kg))


def diameter_cm(m_kg: float, rho_kg_m3: float) -> float:
    return meteoroid.diameter_from_mass(m_kg, rho_kg_m3) * 100.0


def focusing_spenvis(alt_m: float) -> float:
    return meteoroid.focusing_factor(alt_m)


def shielding_spenvis(alt_m: float) -> float:
    return meteoroid.shielding_mean(alt_m)


def shielding_sphere_grid_minus_closed(alt_m: float) -> float:
    eta = meteoroid.shielding_angle(alt_m)
    return meteoroid.sphere_visible_fraction(eta) - meteoroid.shielding_mean(alt_m)


def td_threshold(rho_p_kg_m3: float, v_m_s: float, mode: str = "perforation", material: str = "al6061-t6") -> float:
    """t/d at the damage threshold for a projectile at normal incidence (Cour-Palais)."""
    d = 0.01
    return ble.thickness_for(d, rho_p_kg_m3, v_m_s, 1.0, ble.Wall.of(material, 1.0), mode) / d


def face_factor_ram(half_width_rad: float) -> float:
    return risk.debris_face_factor((1.0, 0.0, 0.0), half_width_rad)


def wing_factor_grid(half_width_rad: float) -> float:
    return risk.wing_debris_factor_grid(half_width_rad)


@lru_cache(maxsize=None)
def _eosat1():
    from .geometry import eosat1_surfaces
    faces, wings, _ = eosat1_surfaces()
    env = risk.Environment(alt_m=505.8e3, i_rad=math.radians(97.39), year=2027.0, s_sfu=D3_S_SFU,
                           shielding_method="grid", meteoroid_angle="separable")
    return faces, wings, env


def eosat1_d3_pnp(t_m: float) -> float:
    """EOSAT-1 body P_NP over 2 yr with books/D3 Ch. 15 inputs and method."""
    faces, _, env = _eosat1()
    return risk.body_risk(faces, ble.Wall.of("al6061-t6", t_m), env, 2 * YEAR_S).pnp


def eosat1_d3_thickness_mm(pnp: float) -> float:
    faces, _, env = _eosat1()
    return risk.thickness_for_pnp(faces, ble.Wall.of("al6061-t6", 1e-3), env, 2 * YEAR_S, pnp) * 1e3


def eosat1_d3_p_impact(d_m: float) -> float:
    faces, wings, env = _eosat1()
    return risk.p_impact_debris(d_m, risk.effective_debris_area(faces, wings, env), env, 2 * YEAR_S)

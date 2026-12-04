"""Thin wrappers that give each benchmark file (``benchmarks/*.yaml``) one number.

Each takes SI keyword arguments (``c2o_core.bench`` parses the units) and returns one float.
The EOSAT-1 consistency cases run the shipped example case files.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from . import lifetime as L
from . import manoeuvres as M
from . import rocket as R
from .finite_burn import perigee_lowering_loss_fraction, sma_loss_fraction

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"


# ---- rocket equation (ERAU, Leishman, worked examples) ----------------------------------
def dv_constant_thrust(m0: float, thrust: float, isp_s: float, t: float) -> float:
    return R.dv_of_burn(m0, thrust, isp_s, t)


def final_mass_constant_thrust(m0: float, thrust: float, isp_s: float, t: float) -> float:
    return m0 - R.mass_flow(thrust, isp_s) * t


def dv_mass_ratio(m_payload: float, m_prop: float, m_struct: float, isp_s: float) -> float:
    m0 = m_payload + m_prop + m_struct
    return R.dv_from_masses(m0, m0 - m_prop, isp_s)


# ---- impulsive manoeuvres (George, Introduction to Orbital Mechanics, Ch 7) ----------------
def hohmann_total(r1: float, r2: float, mu: float = 3.986004418e14) -> float:
    return M.hohmann_total(r1, r2, mu)


def hohmann_tof(r1: float, r2: float, mu: float = 3.986004418e14) -> float:
    return M.hohmann(r1, r2, mu)[2]


def plane_change(v: float, di: float) -> float:
    return M.plane_change(v, di)


def combined_at_apogee(r1: float, r2: float, di: float, mu: float = 3.986004418e14) -> float:
    """Second burn of a Hohmann transfer r1 -> r2 combined with a plane change di at r2."""
    at = 0.5 * (r1 + r2)
    return M.combined_plane_change(M.vis_viva(r2, at, mu), M.circular_speed(r2, mu), di)


def perigee_lowering(alt: float, perigee: float) -> float:
    return M.perigee_lowering(M.radius_of(alt), M.radius_of(perigee))


# ---- drag ----------------------------------------------------------------------------------
def drag_force(rho: float, v: float, cd: float, area: float) -> float:
    return M.drag_force(rho, v, cd, area)


def drag_makeup_per_year(alt: float, rho: float, ballistic_coefficient: float) -> float:
    return M.drag_makeup_per_year(rho, M.radius_of(alt), ballistic_coefficient)


# ---- finite burns (closed form, checked by Cowell integration in the tests) ------------------
def sma_loss_pct(t: float, alt: float, law: str = "inertial") -> float:
    n = M.mean_motion(M.radius_of(alt))
    return 100.0 * sma_loss_fraction(n * t, law)


def perigee_loss_pct(t: float, alt: float) -> float:
    n = M.mean_motion(M.radius_of(alt))
    return 100.0 * perigee_lowering_loss_fraction(n * t)


# ---- decay lifetime ------------------------------------------------------------------------
def ips_lifetime(alt: float, stop_alt: float, mass: float, effective_area: float, f107: float = 70.0,
                 ap: float = 0.0, r_body: float = 6378e3) -> float:
    """IPS decay note example: B = m/A_e with A_e = C_D A (the note folds C_D into the area)."""
    return L.lifetime_circular(alt, mass / effective_area, L.IpsKennewell(f107, ap), 0.0, stop_alt,
                               r_body=r_body).lifetime


def canx7_lifetime(alt: float, start_year: float, mass: float, sail_area: float, factor: float = 0.38,
                   bus_area: float = 0.05, cd: float = 2.2, scenario: str = "nominal",
                   stop_alt: float = 150e3, integrator: str = "dvbud") -> float:
    """CanX-7 drag-sail re-entry: tool's circular integrator (or SpaceCDF's) with the NRLMSIS 2.1
    global-mean density along the cycle-24/25 F10.7 of spacecdf-common."""
    area = bus_area + factor * sail_area
    if integrator == "spacecdf":
        return L.lifetime_spacecdf(alt, start_year, mass, area, scenario, cd, stop_alt).lifetime
    return L.lifetime_circular(alt, mass / (cd * area), L.SpaceCDFMsis(scenario=scenario), start_year,
                               stop_alt).lifetime


def exp_lifetime(alt: float, ballistic_coefficient: float, scale: float = 1.0, perigee: float | None = None,
                 stop_alt: float = 120e3) -> float:
    m = L.Exponential(scale)
    if perigee is None:
        return L.lifetime_circular(alt, ballistic_coefficient, m, 0.0, stop_alt).lifetime
    return L.lifetime_eccentric(perigee, alt, ballistic_coefficient, m, 0.0, stop_alt).lifetime


# ---- EOSAT-1 consistency cases (example files) -----------------------------------------------
@lru_cache(maxsize=8)
def _case(name: str):
    from .cases import run_case
    return run_case(EXAMPLES / name)


def eosat1_value(case: str, path: str) -> float:
    """A number from an EOSAT-1 example result, ``path`` like "capability/blowdown/capability_m_s"."""
    obj = _case(case).data
    for part in path.split("/"):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return float(obj)

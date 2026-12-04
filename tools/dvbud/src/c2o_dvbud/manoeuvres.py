"""Impulsive manoeuvre dv on near-circular orbits, drag make-up and along-track separation.

All inputs and outputs SI (m, m/s, rad, s). ``mu`` defaults to WGS-84 (``c2o_core.constants``).

Radius convention: EOSAT-1's prop.yaml and books/S5 use r = R_E + h with the WGS-84
equatorial radius for drag and disposal figures (``radius_of`` does the same).
"""
from __future__ import annotations

import math

from c2o_core.constants import MU_EARTH, R_EARTH_EQ

YEAR = 365.25 * 86400.0      # Julian year, s


def radius_of(alt: float, r_body: float = R_EARTH_EQ) -> float:
    return r_body + alt


def circular_speed(r: float, mu: float = MU_EARTH) -> float:
    return math.sqrt(mu / r)


def mean_motion(a: float, mu: float = MU_EARTH) -> float:
    return math.sqrt(mu / a ** 3)


def vis_viva(r: float, a: float, mu: float = MU_EARTH) -> float:
    return math.sqrt(mu * (2.0 / r - 1.0 / a))


# ------------------------------------------------------------------ coplanar
def hohmann(r1: float, r2: float, mu: float = MU_EARTH) -> tuple[float, float, float]:
    """Two-burn Hohmann transfer between circular radii: (|dv1|, |dv2|, time of flight s)."""
    at = 0.5 * (r1 + r2)
    dv1 = abs(vis_viva(r1, at, mu) - circular_speed(r1, mu))
    dv2 = abs(circular_speed(r2, mu) - vis_viva(r2, at, mu))
    return dv1, dv2, math.pi * math.sqrt(at ** 3 / mu)


def hohmann_total(r1: float, r2: float, mu: float = MU_EARTH) -> float:
    dv1, dv2, _ = hohmann(r1, r2, mu)
    return dv1 + dv2


def apse_change(r: float, r_other_new: float, mu: float = MU_EARTH) -> float:
    """|dv| of one tangential burn on a circular orbit of radius r that moves the opposite apsis
    to r_other_new (perigee lowering when r_other_new < r: the disposal burn)."""
    return abs(circular_speed(r, mu) - vis_viva(r, 0.5 * (r + r_other_new), mu))


def perigee_lowering(r: float, rp: float, mu: float = MU_EARTH) -> float:
    """Retrograde burn on a circular orbit r that puts the perigee at rp, m/s."""
    if rp > r:
        raise ValueError("rp must be below r")
    return apse_change(r, rp, mu)


def perigee_lowering_linear(r: float, rp: float, mu: float = MU_EARTH) -> float:
    """Small-burn form dv ~ v (r - rp)/(4 r) (under-estimates; 1.1 % for EOSAT-1)."""
    return circular_speed(r, mu) * (r - rp) / (4.0 * r)


def perigee_after(r: float, dv: float, mu: float = MU_EARTH) -> float:
    """Perigee radius after a retrograde burn dv on a circular orbit r (inverse of perigee_lowering)."""
    va = circular_speed(r, mu) - dv
    a = 1.0 / (2.0 / r - va * va / mu)
    return 2.0 * a - r


def sma_change_linear(r: float, da: float, mu: float = MU_EARTH) -> float:
    """Gauss form for a small change of a on a circular orbit: dv = v da/(2a) (two burns total)."""
    return circular_speed(r, mu) * abs(da) / (2.0 * r)


def single_tangential(r: float, a_new: float, mu: float = MU_EARTH) -> float:
    """One tangential burn on a circular orbit r that gives semi-major axis a_new."""
    return abs(vis_viva(r, a_new, mu) - circular_speed(r, mu))


def sma_change_per_dv(r: float, mu: float = MU_EARTH) -> float:
    """da/dv = 2 a/v for a tangential burn on a circular orbit, m per m/s."""
    return 2.0 * r / circular_speed(r, mu)


# ------------------------------------------------------------------ plane changes
def plane_change(v: float, di: float) -> float:
    """Simple plane change at speed v by angle di: 2 v sin(di/2)."""
    return 2.0 * v * math.sin(abs(di) / 2.0)


def combined_plane_change(v1: float, v2: float, di: float) -> float:
    """One burn from speed v1 to v2 while turning the plane by di (law of cosines)."""
    return math.sqrt(v1 * v1 + v2 * v2 - 2.0 * v1 * v2 * math.cos(di))


def edelbaum(v1: float, v2: float, di: float = 0.0) -> float:
    """Edelbaum low-thrust circle-to-circle dv with a plane change di (continuous thrust)."""
    return math.sqrt(v1 * v1 + v2 * v2 - 2.0 * v1 * v2 * math.cos(math.pi / 2.0 * di))


# ------------------------------------------------------------------ drag
def drag_acceleration(rho: float, v: float, ballistic_coefficient: float) -> float:
    """a_D = rho v^2 / (2 B), B = m/(C_D A), m/s^2."""
    return rho * v * v / (2.0 * ballistic_coefficient)


def drag_force(rho: float, v: float, cd: float, area: float) -> float:
    """D = rho v^2 C_D A / 2, N."""
    return 0.5 * rho * v * v * cd * area


def drag_makeup_rate(rho: float, r: float, ballistic_coefficient: float, mu: float = MU_EARTH) -> float:
    """dv per second that holds a circular orbit against drag (= a_D), m/s per s."""
    return drag_acceleration(rho, circular_speed(r, mu), ballistic_coefficient)


def drag_makeup_per_year(rho: float, r: float, ballistic_coefficient: float, mu: float = MU_EARTH) -> float:
    """dv per Julian year to hold a circular orbit against drag, m/s per year."""
    return drag_makeup_rate(rho, r, ballistic_coefficient, mu) * YEAR


def drag_makeup_per_year_revs(rho: float, r: float, ballistic_coefficient: float,
                              mu: float = MU_EARTH) -> float:
    """TOOL_MAP form dv_yr = pi (C_D A/m) rho a v N_rev (same quantity, second route)."""
    v = circular_speed(r, mu)
    n_rev = YEAR / (2.0 * math.pi * math.sqrt(r ** 3 / mu))
    return math.pi / ballistic_coefficient * rho * r * v * n_rev


def decay_rate(rho: float, a: float, ballistic_coefficient: float, mu: float = MU_EARTH) -> float:
    """da/dt = -rho sqrt(mu a)/B on a circular orbit, m/s (negative)."""
    return -rho * math.sqrt(mu * a) / ballistic_coefficient


def ballistic_coefficient(mass: float, cd: float, area: float) -> float:
    return mass / (cd * area)


# ------------------------------------------------------------------ collision avoidance
def cam_alongtrack_dv(separation: float, t: float) -> float:
    """Tangential dv that gives an along-track separation at a whole number of orbits after the
    burn, |y| = 3 dv t (Clohessy-Wiltshire secular term), m/s."""
    return separation / (3.0 * t)


def cw_tangential(dv: float, n: float, t: float) -> tuple[float, float]:
    """Clohessy-Wiltshire (radial x, along-track y) at time t after a tangential dv."""
    nt = n * t
    return 2.0 * dv / n * (1.0 - math.cos(nt)), dv / n * (4.0 * math.sin(nt) - 3.0 * nt)


def cw_radial(dv: float, n: float, t: float) -> tuple[float, float]:
    """Clohessy-Wiltshire (radial x, along-track y) at time t after a radial dv."""
    nt = n * t
    return dv / n * math.sin(nt), 2.0 * dv / n * (math.cos(nt) - 1.0)


def cam_radial_halforbit_dv(radial_offset: float, n: float) -> float:
    """Tangential dv whose radial offset half an orbit later is radial_offset (x = 4 dv/n)."""
    return radial_offset * n / 4.0

"""Array and battery sizing (the D1 section 9.2 chain and S3 chapters 5 to 7).

Array (D1 Steps 2 to 4)::

    P_SA,EOL = (P_sun t_sun / eta_sun + P_ecl t_ecl / eta_ecl) / t_sun
    P_SA,BOL = P_SA,EOL / (L_d L_T)
    A        = P_SA,BOL / (eta_cell S cos(theta) f_pack f_cover)

Battery::

    E_bat = P_ecl t_ecl / (DoD eta_dis n)          (n = number of batteries/strings sharing)

Cycle life, power law fitted to the open Sandia dataset of Preger et al. (2020)
as tabulated in D1 section 9.3.2 (25 degC, 0.5C/1C, cycles to 80 % capacity)::

    N = A DoD^-k ;  DoD_allowed = (A / N_required)^(1/k)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .array import S_1AU, ArrayGeometry, orbit_average, total, wing_area_for

# D1 section 9.3.2 power-law fits to Preger et al. (2020); A, k
CYCLE_LIFE_FITS = {"NMC": (618.0, 1.88), "NCA": (278.0, 2.08), "LFP": (6555.0, 1.11)}
CYCLE_LIFE_SOURCE = ("D1 sect. 9.3.2 fit N = A DoD^-k to Preger et al. (2020), J. Electrochem. Soc. "
                     "167, 120532 (25 C, 0.5C/1C, cycles to 80 % capacity)")


def array_power_eol(p_sun_w: float, p_ecl_w: float, t_sun_s: float, t_ecl_s: float,
                    eta_sun: float = 1.0, eta_ecl: float = 1.0) -> float:
    """D1 Step 2: array power needed in sunlight at end of life, W."""
    return (p_sun_w * t_sun_s / eta_sun + p_ecl_w * t_ecl_s / eta_ecl) / t_sun_s


def array_power_bol(p_eol_w: float, l_d: float, l_t: float = 1.0) -> float:
    """D1 Step 3."""
    return p_eol_w / (l_d * l_t)


def array_area(p_bol_w: float, eta_cell: float, theta_rad: float = 0.0, f_pack: float = 1.0,
               f_cover: float = 1.0, solar_constant: float = S_1AU) -> float:
    """D1 Step 4: array (cell) area, m^2."""
    return p_bol_w / (eta_cell * solar_constant * math.cos(theta_rad) * f_pack * f_cover)


@dataclass
class ChainResult:
    p_eol_w: float
    p_bol_w: float
    area_m2: float
    l_d: float
    l_t: float
    ecl_term_w: float

    def to_dict(self) -> dict:
        return dict(self.__dict__)


def d1_chain(p_sun_w, p_ecl_w, t_sun_s, t_ecl_s, eta_sun, eta_ecl, annual_degradation,
             years, temp_coeff_per_k, cell_temp_k, temp_ref_k, eta_cell, theta_rad,
             f_pack, f_cover, solar_constant=S_1AU, age_law="compounded") -> ChainResult:
    from .array import age_factor
    p_eol = array_power_eol(p_sun_w, p_ecl_w, t_sun_s, t_ecl_s, eta_sun, eta_ecl)
    l_d = age_factor(annual_degradation, years, age_law)
    l_t = 1.0 + temp_coeff_per_k * (cell_temp_k - temp_ref_k)
    p_bol = array_power_bol(p_eol, l_d, l_t)
    a = array_area(p_bol, eta_cell, theta_rad, f_pack, f_cover, solar_constant)
    return ChainResult(p_eol, p_bol, a, l_d, l_t, p_ecl_w * t_ecl_s / (eta_ecl * t_sun_s))


def wing_area_required(p_load_w: float, geom: ArrayGeometry, k: float, beta_rad: float,
                       f_ecl: float, eta_ecl: float, margin: float = 0.0) -> dict:
    """Tracked-wing area for an orbit-average load (S3 WE5.2 form).

    Sunlit array power ``P_SA = P (1 + margin) [1 + t_e/(eta_ecl t_s)]``; the body faces'
    sunlit average is subtracted and the rest is carried by wings at cos(beta).
    """
    p = p_load_w * (1.0 + margin)
    t_ratio = f_ecl / (1.0 - f_ecl)
    p_sa_sun = p + p * t_ratio / eta_ecl
    body_avg = total(orbit_average(geom.with_wing_area(0.0), k, beta_rad, f_ecl))
    body_sun = body_avg / (1.0 - f_ecl)
    a = (p_sa_sun - body_sun) / (k * math.cos(beta_rad))
    # forward route (independent): orbit-average generation with A equals load + recharge loss
    need_avg = p + p * f_ecl * (1.0 / eta_ecl - 1.0)
    a_fwd = wing_area_for(need_avg, geom, k, beta_rad, f_ecl)
    return {"p_sa_sun_w": p_sa_sun, "body_sun_avg_w": body_sun, "wing_area_m2": a,
            "wing_area_forward_m2": a_fwd, "configured_ratio": geom.wing_area / a if a > 0 else math.inf}


def max_load_for_area(geom: ArrayGeometry, k: float, beta_rad: float, f_ecl: float,
                      eta_ecl: float, lo: float = 0.0, hi: float = 1000.0) -> float:
    """Largest orbit-average load the configured wings carry with zero margin (bisection)."""
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if wing_area_required(mid, geom, k, beta_rad, f_ecl, eta_ecl)["wing_area_m2"] > geom.wing_area:
            hi = mid
        else:
            lo = mid
    return lo


def battery_energy(p_ecl_w: float, t_ecl_s: float, dod: float, eta_dis: float = 1.0,
                   n_batt: int = 1) -> float:
    """Nameplate battery energy, J: P_e T_e / (DoD eta_dis n)."""
    return p_ecl_w * t_ecl_s / (dod * eta_dis * n_batt)


def cycle_life(dod: float, chem: str = "NMC", fits: dict | None = None) -> float:
    a, k = (fits or CYCLE_LIFE_FITS)[chem]
    return a * dod ** -k


def dod_allowed(n_cycles: float, chem: str = "NMC", fits: dict | None = None) -> float:
    a, k = (fits or CYCLE_LIFE_FITS)[chem]
    return (a / n_cycles) ** (1.0 / k)


def cycles_per_year(period_s: float, eclipses_per_orbit: float = 1.0) -> float:
    return 365.25 * 86400.0 / period_s * eclipses_per_orbit

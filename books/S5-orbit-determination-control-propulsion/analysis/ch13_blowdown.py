#!/usr/bin/env python3
"""S5 Ch 13 -- EOSAT-1's FORMER blowdown feed system (LMP-103S module, baseline until 2026-12-04),
kept as the worked design of Chapter 13. Values from ch09_common.FORMER_MONOPROP.

B1  Tank sizing: propellant volume, ullage, blowdown ratio, end pressure (prop.yaml).
B2  Pressurant (N2) mass and stored gas energy at BOL and at depletion.
B3  Isothermal blowdown integrated through the whole load: capability, total impulse,
    firing time (reproduces prop.yaml 65.8 m/s, NUMBERS H2b/H2c).
B4  Adiabatic limit of the blowdown (gamma = 1.40, N2): end pressure and gas temperature
    if no heat reached the gas, and the pressure dip during one 5.72 m/s disposal burn.
B5  Tank pressure against tank temperature (MEOP study), with liquid thermal expansion.
B6  Thermal time constant of the gas (order of magnitude) for the isothermal assumption.

Run: python3 -I ch13_blowdown.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402

R_U = 8.314462618         # J/(mol K)
M_N2 = 0.0280134          # kg/mol
GAMMA_N2 = 1.40
T_LOAD_C = 20.0           # [ASSUMPTION] loading temperature at which 22.0 bar is set
BETA_LIQ = 5.0e-4         # [ASSUMPTION] volumetric expansion coefficient of LMP-103S, 1/K
P_ARM_MAX = 24.0          # former prop.yaml interlocks.tank_p_max_bar


def main():
    p = C.former_prop()
    v_tank = p["tank_volume_cm3"]
    rho = p["propellant_density_kg_m3"]
    m0 = p["propellant_mass_kg"]
    p0 = p["tank_pressure_bol_bar"]
    v_prop = m0 / rho * 1e6
    v_ull = v_tank - v_prop
    br = v_tank / v_ull
    p_end_iso = p0 * v_ull / v_tank
    out = {"B1": {"v_prop_cm3": v_prop, "v_ull_cm3": v_ull, "blowdown_ratio": br,
                  "p_end_iso_bar": p_end_iso, "ullage_fraction": v_ull / v_tank,
                  "tank_from_ratio_cm3": v_prop * br / (br - 1)}}

    # B2 pressurant
    T0 = T_LOAD_C + 273.15
    m_gas = p0 * 1e5 * v_ull * 1e-6 * M_N2 / (R_U * T0)
    E_bol = p0 * 1e5 * v_ull * 1e-6 / (GAMMA_N2 - 1)
    E_eol = p_end_iso * 1e5 * v_tank * 1e-6 / (GAMMA_N2 - 1)
    out["B2"] = {"m_n2_g": m_gas * 1e3, "E_gas_bol_J": E_bol, "E_gas_eol_J": E_eol,
                 "pv_bol_J": p0 * 1e5 * v_ull * 1e-6}

    # B3 integrated blowdown (reuse ch09 spend, 0.05 s steps)
    m_dry = p["sc_dry_mass_kg"]
    mp, t, dv, imp = m0, 0.0, 0.0, 0.0
    dt = 0.05
    while mp > 0:
        P, isp, F = C.blowdown_state(p, mp)
        mdot = F / (isp * C.G0)
        dv += F / (m_dry + mp) * dt
        imp += F * dt
        mp -= mdot * dt
        t += dt
    out["B3"] = {"dv_blowdown": dv, "I_total_Ns": imp, "t_fire_s": t,
                 "isp_mass_avg_s": imp / (m0 * C.G0),
                 "dv_mean_isp": 208.0 * C.G0 * math.log((m_dry + m0) / m_dry),
                 "F_mean_N": imp / t}

    # B4 adiabatic limit
    p_end_ad = p0 * (v_ull / v_tank) ** GAMMA_N2
    T_end_ad = T0 * (v_ull / v_tank) ** (GAMMA_N2 - 1)
    # one disposal burn: 5.72 m/s from the state left after the active phase (ch10: 14.74 bar)
    mp_start = m0 - 0.14515047170783368      # ch10_budget propellant_check active_used_kg
    mp_after, tb = C.spend(p, mp_start, 5.72)
    used = mp_start - mp_after
    v1 = v_tank - mp_start / rho * 1e6
    v2 = v_tank - mp_after / rho * 1e6
    P1 = p0 * v_ull / v1
    P2_iso = p0 * v_ull / v2
    P2_ad = P1 * (v1 / v2) ** GAMMA_N2
    T2_ad = T0 * (v1 / v2) ** (GAMMA_N2 - 1)
    out["B4"] = {"p_end_adiabatic_bar": p_end_ad, "T_end_adiabatic_K": T_end_ad,
                 "T_end_adiabatic_C": T_end_ad - 273.15,
                 "F_end_adiabatic_N": p["thrust_bol_n"] * p_end_ad / p0,
                 "burn1_used_g": used * 1e3, "burn1_t_s": tb,
                 "burn1_P1_bar": P1, "burn1_P2_iso_bar": P2_iso, "burn1_P2_ad_bar": P2_ad,
                 "burn1_T2_ad_C": T2_ad - 273.15,
                 "burn1_thrust_dip_pct": (1 - P2_ad / P2_iso) * 100}

    # B5 pressure vs temperature at BOL (full load) incl. liquid expansion
    rows = []
    for tc in (-10.0, 0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0):
        T = tc + 273.15
        v_l = v_prop * (1 + BETA_LIQ * (tc - T_LOAD_C))
        vu = v_tank - v_l
        P_gas_only = p0 * T / T0
        P = p0 * (v_ull / vu) * (T / T0)
        rows.append({"T_C": tc, "P_gas_only_bar": P_gas_only, "P_bar": P, "v_ull_cm3": vu})
    # temperature at which P reaches 24 bar (arm interlock ceiling)
    lo, hi = 20.0, 80.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        T = mid + 273.15
        vu = v_tank - v_prop * (1 + BETA_LIQ * (mid - T_LOAD_C))
        P = p0 * (v_ull / vu) * (T / T0)
        lo, hi = (mid, hi) if P < P_ARM_MAX else (lo, mid)
    p50 = [r for r in rows if r["T_C"] == 50.0][0]["P_bar"]
    out["B5"] = {"rows": rows, "T_at_24bar_C": 0.5 * (lo + hi),
                 "load_for_24bar_at_50C_bar": p0 * P_ARM_MAX / p50,
                 "thrust_loss_pct_lower_load": (1 - P_ARM_MAX / p50) * 100,
                 "assumptions": {"T_load_C": T_LOAD_C, "beta_liq_per_K": BETA_LIQ}}

    # B6 gas thermal time constant: gas heat capacity vs h*A to tank wall
    # [ASSUMPTION] natural convection is absent in microgravity; conduction-limited h ~ k/L
    k_n2 = 0.026   # W/(m K) at 300 K
    r_tank = (3 * v_tank * 1e-6 / (4 * math.pi)) ** (1 / 3)
    L = (v_ull * 1e-6) / (4 * math.pi * r_tank ** 2) * 3   # [ASSUMPTION] gas layer ~ 3 x V/A
    h = k_n2 / max(L, 1e-3)
    cv = 743.0     # J/(kg K) N2
    tau = m_gas * cv / (h * 4 * math.pi * r_tank ** 2)
    out["B6"] = {"r_tank_cm": r_tank * 100, "h_W_m2K": h, "tau_s": tau}
    C.dump("ch13_blowdown", out)
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""L2 Chapter 7 -- passivation: stored-energy inventory of EOSAT-1 and the battery discharge.

WE 7.1  stored energy at end of life: pressurant (isothermal expansion to 1 bar and the
        isentropic bound to vacuum, N2 and He as alternatives), propellant residue (lower
        bound from the jet kinetic energy 1/2 (Isp g0)^2 per kg), battery, reaction wheels.
        Depletion burn of the residue left after the disposal burns (prop.yaml 0.044 kg).
WE 7.2  battery discharge after EOL-001 opens the charge path: load cases from eps.yaml and
        tcs.yaml, with and without the arrays carrying the bus in sunlight (eps_basic clamps
        only the CHARGE: loads are still fed in sunlight), eclipse fraction from geometry.
Also: wheel coast-down by friction (aocs.yaml), probability of successful passivation.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch05to08_common import base, dump, show, HERE, load  # noqa: E402

MU, RE, G0 = base.MU, base.RE, base.G0
TNT = 4.184e6  # J/kg, conventional TNT equivalent


def main():
    prop, eps, aocs, tcs = (load("subsystems/prop.yaml"), load("subsystems/eps.yaml"),
                            load("subsystems/aocs.yaml"), load("subsystems/tcs.yaml"))
    # Iodine baseline (live prop.yaml): no pressurant and no chemical energy in the propellant.
    # The pressurant and residue blocks below teach with the FORMER blowdown module, whose
    # values are held constants (_prop_baselines.FORMER_MONOPROP); no retired key is read.
    from _prop_baselines import FORMER_MONOPROP as FM, SIM_MG_PER_ARC
    V_tank = FM["tank_volume_cm3"] * 1e-6
    p_bol, p_eol = FM["tank_pressure_bol_bar"] * 1e5, FM["tank_pressure_eol_bar"] * 1e5
    rho_p = FM["propellant_density_kg_m3"]
    m_load = FM["propellant_mass_kg"]
    V_ull_bol = V_tank - m_load / rho_p
    isp_bol, isp_eol = FM["isp_bol_s"], FM["isp_eol_s"]
    m_min = FM["prop_min_g"] / 1e3
    res = {}

    # ------------- iodine store (live baseline)
    def p_vap_kpa(t_c):
        return math.exp(float(prop["vapour_a"]) - float(prop["vapour_b_k"]) / (t_c + 273.15))
    i_load_g = 1e3 * float(prop["propellant_mass_kg"])
    i_res_g = float(prop["interlocks"]["prop_min_g"])
    # S5 Chapter 10 mission totals (NUMBERS I-rows): iodine used by the rocket equation
    # 71.0 g + 10.2 g of start-up losses; simulator basis 199.6 g. [C, S5]
    used_rocket_g, used_sim_g = 71.0 + 10.2, 199.6
    res["iodine"] = {
        "load_g": i_load_g, "residual_design_g": i_res_g,
        "left_after_disposal_g_rocket_basis": round(i_load_g - used_rocket_g, 1),
        "left_after_disposal_g_sim_basis": round(i_load_g - used_sim_g, 1),
        "arcs_to_deplete_to_residual_sim_basis": round((i_load_g - used_sim_g - i_res_g) / (SIM_MG_PER_ARC / 1e3), 0),
        "vapour_kpa_25C": round(p_vap_kpa(25.0), 3),
        "vapour_kpa_50C": round(p_vap_kpa(50.0), 2),
        "vapour_kpa_110C_limit": round(p_vap_kpa(110.0), 1),
        "vapour_kpa_113p7C_melting": round(p_vap_kpa(113.7), 1),
        "pressure_vessel_threshold_kpa": 690.0,
        "ratio_threshold_to_50C": round(690.0 / p_vap_kpa(50.0), 0),
        "pressurant_J": 0.0,
        "note": "stores no pressure and no chemical energy; passivation = heater, power unit and line off, inhibit latched",
    }

    # ------------- pressurant
    def gas(p, V):
        pV = p * V
        return {"p_bar": round(p / 1e5, 2), "V_cm3": round(V * 1e6, 1), "pV_J": round(pV, 1),
                "E_isothermal_to_1bar_J": round(pV * math.log(p / 1e5), 0),
                "E_isentropic_vacuum_N2_J": round(pV / 0.4, 0),
                "E_isentropic_vacuum_He_J": round(pV / (5 / 3 - 1), 0)}
    res["pressurant"] = {"basis": "former blowdown tank (held constants)", "BOL": gas(p_bol, V_ull_bol), "EOL": gas(p_eol, V_tank),
                         "check_isothermal_blowdown_p_eol_bar": round(p_bol * V_ull_bol / V_tank / 1e5, 2),
                         "EOL_TNT_equiv_g_N2_bound": round(1e3 * p_eol * V_tank / 0.4 / TNT, 2)}

    # ------------- propellant residue and depletion burn
    def ejet(isp):
        return 0.5 * (isp * G0) ** 2
    m_after_disposal = 0.044                     # former prop.yaml propellant check
    m_dry = FM["sc_dry_mass_kg"]
    dv_depl = isp_eol * G0 * math.log((m_dry + m_after_disposal) / (m_dry + m_min))
    # burned retrograde at the apogee of the 513 x 390 km disposal orbit
    ra, rp = RE + 513e3, RE + 390e3
    a = (ra + rp) / 2
    va = math.sqrt(MU * (2 / ra - 1 / a)) - dv_depl
    a2 = 1 / (2 / ra - va * va / MU)
    hp2 = (2 * a2 - ra - RE) / 1e3
    res["propellant"] = {
        "basis": "former LMP-103S module (held constants)",
        "jet_energy_MJ_per_kg_isp196": round(ejet(isp_eol) / 1e6, 3),
        "jet_energy_MJ_per_kg_isp220": round(ejet(isp_bol) / 1e6, 3),
        "residue_5g_lower_bound_kJ": round(m_min * ejet(isp_eol) / 1e3, 2),
        "after_disposal_44g_lower_bound_kJ": round(m_after_disposal * ejet(isp_eol) / 1e3, 1),
        "full_load_lower_bound_kJ": round(m_load * ejet(isp_bol) / 1e3, 0),
        "depletion_dv_m_s": round(dv_depl, 2),
        "perigee_after_depletion_km": round(hp2, 1),
        "check_sensitivity_route_km": round(390 - dv_depl * 3.58, 1),
        "residual_life_after_depletion_mean_yr": round(base.lifetime_eccentric(513e3, hp2 * 1e3, 77.9, 1.0), 2),
        "residual_life_after_depletion_solmin_yr": round(base.lifetime_eccentric(513e3, hp2 * 1e3, 77.9, base.SOLMIN), 2),
    }

    # ------------- battery energy
    C = eps["battery"]["capacity_wh"]
    res["battery"] = {"capacity_Wh": C, "E_full_kJ": round(C * 3.6, 0),
                      "E_at_70pct_kJ": round(0.7 * C * 3.6, 0),
                      "E_at_40pct_kJ": round(0.4 * C * 3.6, 0),
                      "TNT_equiv_full_g": round(C * 3600 / TNT * 1e3, 1),
                      "ESA_structural_analysis_threshold_Wh": 100.0,
                      "cells": "8S-1P 18650 Li-ion (eps.yaml)",
                      "energy_per_cell_full_kJ": round(C * 3.6 / 8, 1)}

    # ------------- wheels
    I = aocs["reaction_wheels"]["rotor_inertia_kgm2"]
    n = aocs["num_wheels"]
    w_nom = aocs["reaction_wheels"]["nominal_speed_rpm"] * 2 * math.pi / 60
    w_max = aocs["reaction_wheels"]["max_speed_rpm"] * 2 * math.pi / 60
    c = aocs["reaction_wheels"]["coulomb_friction_nm"]
    b = aocs["reaction_wheels"]["viscous_friction_nm_per_rads"]
    t_coast = I / b * math.log(1 + b * w_nom / c)
    res["wheels"] = {"per_wheel_J_1200rpm": round(0.5 * I * w_nom ** 2, 3),
                     "total_J_1200rpm": round(n * 0.5 * I * w_nom ** 2, 2),
                     "per_wheel_J_5500rpm": round(0.5 * I * w_max ** 2, 2),
                     "total_J_5500rpm": round(n * 0.5 * I * w_max ** 2, 1),
                     "coast_down_s_from_1200rpm": round(t_coast, 0),
                     "check_coulomb_only_s": round(I * w_nom / c, 0)}

    # ------------- eclipse fraction (cylindrical shadow), check against sim power_budget
    h = 513e3
    r = RE + h
    def fecl(beta_deg):
        x = math.sqrt(h * h + 2 * RE * h) / (r * math.cos(math.radians(beta_deg)))
        return math.acos(x) / math.pi if x < 1 else 0.0
    f_lo, f_hi = fecl(31.2), fecl(20.8)
    res["eclipse"] = {"f_beta0": round(fecl(0.0), 3), "f_beta20p8": round(f_hi, 3),
                      "f_beta31p2": round(f_lo, 3),
                      "sim_power_budget_range": "0.351-0.372 (tools/TOOL_MAP.md, sim/tools/power_budget.py)"}
    f_mid = 0.5 * (f_lo + f_hi)

    # ------------- battery discharge after the charge path opens
    P_obc = eps["obc_power_w"]
    P_rx = eps["transponder_rx_power_w"]
    P_tx = eps["transponder_power_w"]
    heaters = {hh["name"]: hh["power_w"] for hh in tcs["heaters"]}
    loads = {"after_EOL002_no_heaters_W": P_obc + P_rx,
             "after_EOL002_heaters_full_W": P_obc + P_rx + heaters["battery"] + heaters["obc"],
             "before_EOL002_tx_on_W": P_obc + P_rx + P_tx}
    E70 = 0.7 * C
    dis = {}
    for k, P in loads.items():
        dis[k] = {"P_W": P, "hours_continuous_from_70pct": round(E70 / P, 1),
                  "hours_eclipse_only_from_70pct": round(E70 / (P * f_mid), 1)}
    res["discharge"] = {"loads": dis, "eclipse_fraction_used": round(f_mid, 3),
                        "orbit_period_min": round(2 * math.pi * math.sqrt(r ** 3 / MU) / 60, 1)}
    # time series for Figure 7.2: SoC from 70 % with discharge in eclipse only (arrays carry the
    # loads in sunlight) and continuous discharge, 1-minute steps
    T = 2 * math.pi * math.sqrt(r ** 3 / MU)
    ser = {}
    for k, P in (("7.5W", loads["after_EOL002_no_heaters_W"]), ("19.5W", loads["after_EOL002_heaters_full_W"])):
        for mode in ("eclipse_only", "continuous"):
            soc, t, ts, ss = 70.0, 0.0, [], []
            while soc > 0 and t < 40 * 3600:
                ts.append(round(t / 3600, 3)); ss.append(round(soc, 2))
                in_ecl = ((t % T) / T) < f_mid
                if mode == "continuous" or in_ecl:
                    soc -= P * 60 / 3600 / C * 100
                t += 60
            ts.append(round(t / 3600, 3)); ss.append(max(soc, 0.0))
            ser[f"{k}_{mode}"] = {"t_h": ts[::5] + [ts[-1]], "soc": ss[::5] + [ss[-1]], "t_empty_h": round(t / 3600, 1)}
    res["discharge_series"] = ser
    P12 = loads["before_EOL002_tx_on_W"]
    res["text_checks"] = {
        "hours_70_to_40pct_at_12p5W_continuous": round(30.0 / P12, 2),
        "hours_70_to_40pct_at_12p5W_eclipse_only": round(30.0 / P12 / f_mid, 2),
        "ratio_battery70_to_former_prop44g": round(0.7 * C * 3.6 / (m_after_disposal * ejet(isp_eol) / 1e3), 2),
        "ratio_battery70_to_former_pressurant_N2": round(0.7 * C * 3600 / (p_eol * V_tank / 0.4), 0),
        "ratio_battery70_to_wheels_5500": round(0.7 * C * 3600 / (n * 0.5 * I * w_max ** 2), 0),
        "P7_6_prop_0p21kg_lower_bound_MJ": round(0.21 * ejet(isp_eol) / 1e6, 3),
        "P7_8_coast_from_5500rpm_s": round(I / b * math.log(1 + b * w_max / c), 0),
        "P7_8_b_w_over_c": round(b * w_max / c, 2),
        "solmin_margin_before_depletion_yr": round(5 - base.lifetime_eccentric(513e3, 390e3, 77.9, base.SOLMIN), 2),
    }
    res["text_checks"]["solmin_margin_after_depletion_yr"] = round(5 - res["propellant"]["residual_life_after_depletion_solmin_yr"], 2)
    # self-discharge sensitivity (problem): [ASSUMPTION] 2 %/month of capacity at 20 % SoC
    res["self_discharge"] = {"rate_pct_per_month": 2.0, "months_from_20pct_to_0": round(20 / 2.0, 0)}

    # ------------- probability of successful passivation (series, 2 yr)
    units = {"OBC (cold-redundant)": 0.995, "TT&C commanding": 0.995,
             "EPS charge-regulator switching": 0.990}
    P = math.prod(units.values())
    res["P_passivation"] = {"units": units, "P_2yr": round(P, 3),
                            "P_3yr": round(P ** 1.5, 3), "requirement": 0.90}
    show(res)
    dump(res, HERE / "ch07_passivation.out.json")


if __name__ == "__main__":
    main()

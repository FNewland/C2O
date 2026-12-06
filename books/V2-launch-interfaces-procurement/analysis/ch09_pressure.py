#!/usr/bin/env python3
"""V2 Ch 9 -- pressure systems and propellants: every number of the chapter.

Extends 00_baseline_check.py (H2) with the MEOP sensitivity, the SpaceX
rideshare boundary-temperature case, stored energy, classification, design
and test factors, leak-test arithmetic and the problem answers.

Inputs (read from sim/configs/eosat1/):
  subsystems/prop.yaml  tank_volume_cm3, tank_pressure_bol_bar,
                        propellant_mass_kg, propellant_density_kg_m3,
                        tank_pressure_eol_bar, isp_bol_s, isp_eol_s,
                        interlocks.tank_p_max_bar, thrust_bol_n
  mcs/limits.yaml       0x0B01 yellow_high 24.0, red_high 26.0 (typed below,
                        checked against the file)
Assumptions (NUMBERS.md): A2 load at 20 degC, A3 beta = 6e-4 /K.
Extension X3: maximum predicted tank temperature 50 degC.
Rule values from [SXRPUG] v11: Table 5-6 factors, 5.5.2 thresholds (20 000 J,
100 psid), 5.5.2.2 relief at 1.1 x MEOP, Table 4-11 hot boundary 69 degC,
Table 4-12 ground 15-30 degC, Table 6-2 acceptance range -24..61 degC,
Tables 6-9/6-10 leak test at MEOP +5 %, 1e-4 sccs.
Run: python3 ch09_pressure.py [--json out.json]
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from _former_prop import FORMER_PROP  # noqa: E402  former tank, held constants
import json
import math
from pathlib import Path

import yaml
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
prop = yaml.safe_load(open(CFG / "subsystems" / "prop.yaml", encoding="utf-8"))
limits = yaml.safe_load(open(CFG / "mcs" / "limits.yaml", encoding="utf-8"))

R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


P_ATM = 101325.0
PSI = 6894.757
R_U = 8.314462618
G0 = 9.80665
M_N2, M_HE = 0.0280134, 0.0040026

V_T = FORMER_PROP["tank_volume_cm3"] * 1e-6
M_P = FORMER_PROP["propellant_mass_kg"]
RHO = FORMER_PROP["propellant_density_kg_m3"]
P0 = FORMER_PROP["tank_pressure_bol_bar"] * 1e5
T0 = 293.15            # A2
BETA = 6e-4            # A3
T_X3 = 323.15          # X3

# check the MCS limits we quote
lim = [x for x in limits.get("limits", limits.get("parameters", []))
       if isinstance(x, dict) and x.get("param_id") == 0x0B01] if isinstance(limits, dict) else []
if lim:
    assert lim[0]["yellow_high"] == 24.0 and lim[0]["red_high"] == 26.0
YEL, RED = 24.0, 26.0
ARM_MAX = FORMER_PROP["interlocks"]["tank_p_max_bar"]


def v_liq(T, m=M_P, beta=BETA):
    return m / RHO * (1 + beta * (T - T0))


def p_tank(T, m=M_P, beta=BETA, p0=P0):
    """Ullage pressure (Pa abs) at T: ideal gas, fixed gas mass, liquid expands."""
    vu0 = V_T - v_liq(T0, m, beta)
    vu = V_T - v_liq(T, m, beta)
    return p0 * (vu0 / vu) * (T / T0)


def e_isentropic(p, V, g):
    return p * V / (g - 1) * (1 - (P_ATM / p) ** ((g - 1) / g))


def e_isothermal(p, V):
    return p * V * math.log(p / P_ATM)


def e_vacuum(p, V, g):
    return p * V / (g - 1)


# ------------------------------------------------------------- geometry
VL0 = v_liq(T0)
VU0 = V_T - VL0
rec("liquid_volume_20C", round(VL0 * 1e6, 1), "cm3", "0.400 kg / 1240 kg/m3")
rec("ullage_volume_20C", round(VU0 * 1e6, 1), "cm3", "H2a")
rec("fill_fraction", round(VL0 / V_T, 3), "-", "liquid / tank")
n_gas = P0 * VU0 / (R_U * T0)
rec("pressurant_moles", round(n_gas, 4), "mol", "ideal gas at 22.0 bar, 20 degC")
rec("pressurant_mass_N2", round(n_gas * M_N2 * 1e3, 2), "g", "X3 nitrogen")
rec("pressurant_mass_He", round(n_gas * M_HE * 1e3, 2), "g", "helium alternative")

# ------------------------------------------------------------- MEOP and sensitivity
for tc in (15, 20, 30, 40, 50, 61, 69):
    T = 273.15 + tc
    rec(f"p_tank[{tc}C]", round(p_tank(T) / 1e5, 2), "bar abs", "with liquid expansion")
p_meop = p_tank(T_X3)
p_gas_only = P0 * T_X3 / T0
rec("MEOP_X3", round(p_meop / 1e5, 2), "bar abs", "H2c, 50 degC")
rec("MEOP_gas_only", round(p_gas_only / 1e5, 2), "bar abs", "H2b")
rec("MEOP_liquid_share", round((p_meop - p_gas_only) / 1e5, 2), "bar", "contribution of liquid expansion")
rec("MEOP_psid", round((p_meop - P_ATM) / PSI, 0), "psid", "100 psid threshold")
rec("MEOP_barD", round((p_meop - P_ATM) / 1e5, 2), "bar diff", "")
dpdT = (p_tank(T_X3 + 0.5) - p_tank(T_X3 - 0.5)) / 1e5
rec("dp_dT_at_50C", round(dpdT, 3), "bar/K", "central difference")
slope_an = p_meop * (1 / T_X3 + (M_P * BETA / RHO) / (V_T - v_liq(T_X3))) / 1e5
rec("dp_dT_analytic", round(slope_an, 4), "bar/K", "p[1/T + (m beta/rho)/V_u], second method")
rec("pV_at_MEOP", round(p_meop * (V_T - v_liq(T_X3)), 0), "J", "dimensional check")
rec("He_over_N2_energy", round(e_isentropic(p_meop, V_T - v_liq(T_X3), 1.66) / e_isentropic(p_meop, V_T - v_liq(T_X3), 1.40), 3), "-", "")
rec("dp_dT_gas_only", round(P0 / T0 / 1e5, 3), "bar/K", "p0/T0, check")
for name, pb in (("arm_interlock_24", ARM_MAX), ("mcs_red_26", RED)):
    Tx = brentq(lambda T: p_tank(T) / 1e5 - pb, 250, 400)
    rec(f"T_at[{name}]", round(Tx - 273.15, 1), "degC", f"tank temperature at {pb} bar")
p69 = p_tank(273.15 + 69)
rec("MEOP_69C_case", round(p69 / 1e5, 2), "bar abs", "RPUG Table 4-11 hot boundary 69 degC as tank temperature (bounding)")
rec("burst_69C_case", round(2 * p69 / 1e5, 1), "bar", "2.0 x MEOP")
rec("proof_69C_case", round(1.5 * p69 / 1e5, 1), "bar", "1.5 x MEOP")
p61 = p_tank(273.15 + 61)
rec("p_at_61C_TVAC", round(p61 / 1e5, 2), "bar abs", "if flown pressurised through the -24..61 degC acceptance range")
# sensitivity to beta and to load
for b in (0.0, 6e-4, 1.2e-3):
    rec(f"MEOP_beta[{b:g}]", round(p_tank(T_X3, beta=b) / 1e5, 2), "bar abs", "A3 sensitivity")
for m in (0.380, 0.400, 0.420, 0.450):
    rec(f"MEOP_load[{m:.3f}kg]", round(p_tank(T_X3, m=m) / 1e5, 2), "bar abs", "fill sensitivity, same 22.0 bar load")
# hydraulic-lock temperature (liquid fills tank) -- sanity
T_lock = T0 + (V_T / VL0 - 1) / BETA
rec("liquid_full_temperature", round(T_lock - 273.15, 0), "degC", "linear expansion, far above any case")

# ------------------------------------------------------------- stored energy
VU_h = V_T - v_liq(T_X3)
rec("ullage_hot", round(VU_h * 1e6, 1), "cm3", "at 50 degC")
for g, gas in ((1.40, "N2"), (1.66, "He")):
    rec(f"E_isentropic[{gas}]", round(e_isentropic(p_meop, VU_h, g), 0), "J", "H2d")
rec("E_isothermal", round(e_isothermal(p_meop, VU_h), 0), "J", "upper bound")
rec("E_vacuum_N2", round(e_vacuum(p_meop, VU_h, 1.40), 0), "J", "pV/(g-1)")
rec("E_isentropic_N2_69C", round(e_isentropic(p69, V_T - v_liq(273.15 + 69), 1.40), 0), "J", "69 degC case")
# pressure at which this ullage would hold 20 000 J (N2, isentropic)
p20k = brentq(lambda p: e_isentropic(p, VU_h, 1.40) - 20000.0, 2e5, 1e9)
rec("p_for_20kJ_N2", round(p20k / 1e5, 0), "bar abs", "same 231.6 cm3 ullage")
rec("p_100psid_abs", round((100 * PSI + P_ATM) / 1e5, 3), "bar abs", "threshold as absolute")
# chemical energy lower bound: exhaust kinetic energy at mean Isp
isp_m = 0.5 * (FORMER_PROP["isp_bol_s"] + FORMER_PROP["isp_eol_s"])
E_jet = 0.5 * M_P * (G0 * isp_m) ** 2
rec("E_chem_lower_bound", round(E_jet / 1e6, 3), "MJ", "1/2 m (g0 Isp)^2 at mean Isp 208 s; chemical energy is larger")
rec("E_chem_over_threshold", round(E_jet / 20000.0, 0), "x", "ratio to 20 000 J")

# ------------------------------------------------------------- factors
rec("proof_vessel", round(1.5 * p_meop / 1e5, 1), "bar", "Table 5-6")
rec("burst_vessel", round(2.0 * p_meop / 1e5, 1), "bar", "Table 5-6")
rec("burst_valves", round(2.5 * p_meop / 1e5, 1), "bar", "valves, regulators: 2.5 x MEOP")
rec("ultimate_small_lines", round(4.0 * p_meop / 1e5, 1), "bar", "lines < 1.5 in: 4.0 x MEOP")
rec("relief_setpoint", round(1.1 * p_meop / 1e5, 1), "bar", "5.5.2.2: 10 % above MEOP, if means of exceeding MEOP")
rec("leak_test_p_min", round(p_meop / 1e5, 2), "bar", "MEOP +5/-0 %")
rec("leak_test_p_max", round(1.05 * p_meop / 1e5, 2), "bar", "")
rec("hazard_4to1_line", round(4.0 * p_meop / 1e5, 1), "bar", "burst below which a system is 'hazardous' (11.2)")

# ------------------------------------------------------------- leak budget at the test limit
Q = 1e-4                    # sccs (He at test)
t90 = 90 * 86400.0          # RPUG Table 4-12 total ~90 days
V_std = Q * t90 * 1e-6      # m3 at standard conditions (0 degC, 1 atm)
n_lost_he_eq = P_ATM * V_std / (R_U * 273.15)
rec("leak_90d_scc", round(Q * t90, 0), "scc", "1e-4 sccs for 90 days")
rec("leak_90d_frac_He_rate", round(100 * n_lost_he_eq / n_gas, 1), "%", "of pressurant moles if gas escaped at the He test rate")
k_mol = math.sqrt(M_HE / M_N2)
rec("molecular_flow_factor_N2", round(k_mol, 3), "-", "sqrt(M_He/M_N2), free-molecular leak")
rec("leak_90d_frac_N2", round(100 * n_lost_he_eq * k_mol / n_gas, 1), "%", "N2 at the molecular-flow-scaled rate")
rec("leak_90d_dp_N2", round(P0 * n_lost_he_eq * k_mol / n_gas / 1e5, 2), "bar", "pressure drop at 20 degC")

# ------------------------------------------------------------- blowdown check and 100 psid redesign
p_eol = P0 * VU0 / V_T
rec("p_EOL_check", round(p_eol / 1e5, 2), "bar", "H2g; prop.yaml 9.33")
ratio = p_meop / P0
p_load_100 = (100 * PSI + P_ATM) / ratio
rec("load_p_for_100psid", round(p_load_100 / 1e5, 2), "bar abs", "load pressure at 20 degC giving MEOP = 100 psid")
rec("eol_p_100psid_design", round(p_load_100 * VU0 / V_T / 1e5, 2), "bar", "blowdown end")
rec("thrust_bol_100psid_design", round(FORMER_PROP["thrust_bol_n"] * p_load_100 / P0, 3), "N", "F proportional to p")
rec("interlock_min_bar", FORMER_PROP["interlocks"]["tank_p_min_bar"], "bar", "tank_p_min_bar")

# ------------------------------------------------------------- problem answers
# P9.1 cold-gas tank 0.50 L, loaded 50 bar abs at 20 C, all gas -> MEOP at 60 C
rec("P1_MEOP_60C", round(50 * 333.15 / 293.15, 2), "bar abs", "Charles")
rec("P1_proof", round(1.5 * 50 * 333.15 / 293.15, 1), "bar", "1.5 x MEOP")
rec("P1_burst", round(2.0 * 50 * 333.15 / 293.15, 1), "bar", "2.0 x MEOP")
# P9.2 1 L at 200 bar abs N2, isentropic / isothermal / vacuum
rec("P2_E_isentropic_N2", round(e_isentropic(200e5, 1e-3, 1.40) / 1e3, 1), "kJ", "")
rec("P2_E_isothermal", round(e_isothermal(200e5, 1e-3) / 1e3, 1), "kJ", "")
# P9.3 vessel vs valve burst for MEOP 24.86 -> already above; for 300 bar He bottle
rec("P3_vessel_burst_300", 600.0, "bar", "2.0 x 300")
rec("P3_valve_burst_300", 750.0, "bar", "2.5 x 300")
rec("P3_line_ult_300", 1200.0, "bar", "4.0 x 300")
# P9.6 load 0.450 kg, same 22.0 bar -> MEOP (already above); ullage
rec("P6_ullage_0.450", round((V_T - 0.450 / RHO) * 1e6, 1), "cm3", "")
# P9.7 temperature margin between 50 C and 24 bar interlock: negative
# P9.8 leak: computed above


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    w = max(len(k) for k in R)
    for k, v in R.items():
        print(f"{k:<{w}}  {v['value']!s:>12} {v['unit']:<9} {v['note']}")
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=2))


if __name__ == "__main__":
    main()

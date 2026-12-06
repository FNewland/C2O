#!/usr/bin/env python3
"""S5 Ch 12: ideal nozzle performance and what the LMP-103S datasheet numbers imply.

Isentropic quasi-1-D flow. Area ratio eps = 100 (Bradford ECAPS 1N HPGP datasheet, [ECAPS-1N]).
Ratio of specific heats gamma: [ASSUMPTION] 1.20-1.25 for the hot decomposition/combustion products.
Computes exit Mach and pressure ratio, ideal vacuum thrust coefficient C_F, conical divergence factor,
the characteristic velocity c* implied by the datasheet Isp range 204-231 s, and T_c/M from c*;
throat size and throat Reynolds number for EOSAT-1's 0.33 N at an assumed chamber pressure.
Checks: C_F from the closed form against direct integration of the momentum + pressure terms;
limiting case eps -> infinity against the closed-form maximum C_F.
Run: python3 -I ch12_nozzle.py
"""
import json
import math
import sys
from pathlib import Path

from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import G0, former_prop, dump

RU = 8.314462618   # J/(mol K)


def area_ratio(M, g):
    return (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M**2)) ** ((g + 1) / (2 * (g - 1)))


def exit_mach(eps, g):
    return brentq(lambda M: area_ratio(M, g) - eps, 1.0001, 50.0)


def cf_vac(eps, g):
    Me = exit_mach(eps, g)
    pr = (1 + (g - 1) / 2 * Me**2) ** (-g / (g - 1))          # pe/pc
    term = (2 * g**2 / (g - 1)) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g))
    return math.sqrt(term) + pr * eps, Me, pr


def cf_direct(eps, g):
    # momentum + pressure route: F/(pc At) = mdot ue/(pc At) + pe Ae/(pc At)
    Me = exit_mach(eps, g)
    Te_Tc = 1 / (1 + (g - 1) / 2 * Me**2)
    pr = Te_Tc ** (g / (g - 1))
    Gam = math.sqrt(g) * (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1)))
    # mdot/(pc At) = Gam / sqrt(R Tc); ue = Me sqrt(g R Te)  -> product = Gam * Me * sqrt(g * Te/Tc)
    return Gam * Me * math.sqrt(g * Te_Tc) + pr * eps


def cstar(Tc, M, g):
    Gam = math.sqrt(g) * (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1)))
    return math.sqrt(RU / M * Tc) / Gam


out = {"eps": 100.0, "cases": {}}
lam15 = (1 + math.cos(math.radians(15))) / 2
out["lambda_15deg"] = lam15
for g in (1.20, 1.25):
    cf, Me, pr = cf_vac(100.0, g)
    cfd = cf_direct(100.0, g)
    cf_inf = math.sqrt(2 * g**2 / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)))
    Gam = math.sqrt(g) * (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1)))
    case = {"Me": Me, "pe_pc": pr, "CF_vac_ideal": cf, "CF_direct": cfd, "CF_eps_inf": cf_inf,
            "CF_with_divergence_15deg": lam15 * (cf - pr * 100) + pr * 100}
    for isp in (204.0, 231.0):
        cs = isp * G0 / (case["CF_with_divergence_15deg"])
        TcM = (cs * Gam) ** 2 / RU          # Tc/M in K mol/kg
        case[f"cstar_from_isp{int(isp)}"] = cs
        case[f"Tc_over_M_isp{int(isp)}"] = TcM
        case[f"Tc_if_M21p5_isp{int(isp)}_K"] = TcM * 0.0215
    out["cases"][str(g)] = case
# throat sizing for the former EOSAT-1 monopropellant thruster at BOL, assumed chamber pressure
prop = former_prop()
F = prop["thrust_bol_n"]
pc = 15e5      # Pa [ASSUMPTION: chamber pressure about 70 % of the 22 bar inlet]
g = 1.22
cf, Me, pr = cf_vac(100.0, g)
At = F / (cf * pc)
dt = math.sqrt(4 * At / math.pi)
mdot = F / (prop["isp_bol_s"] * G0)
mu = 6e-5      # Pa s [ASSUMPTION: viscosity of the hot products near the throat]
Re = 4 * mdot / (math.pi * dt * mu)
de = dt * 10.0
out["eosat1_throat"] = {"pc_bar": pc / 1e5, "gamma": g, "CF": cf, "At_mm2": At * 1e6,
                        "dt_mm": dt * 1e3, "de_mm": de * 1e3, "mdot_g_s": mdot * 1e3, "Re_throat": Re,
                        "cstar_implied_m_s": prop["isp_bol_s"] * G0 / cf,
                        "pc_eol_bar_same_At": F * prop["tank_pressure_eol_bar"] / prop["tank_pressure_bol_bar"] / (cf * At) / 1e5}
# thrust-pressure scaling read from the ECAPS 1N range endpoints (0.25 N at 4.5 bar, 1 N at 22 bar),
# an interpretation of the datasheet ranges, compared with prop.yaml's F proportional to P
k_exp = math.log(1.0 / 0.25) / math.log(22.0 / 4.5)
out["thrust_scaling"] = {"exponent_ecaps_endpoints": k_exp,
                         "F_eol_if_ecaps_exponent_N": F * (prop["tank_pressure_eol_bar"] / prop["tank_pressure_bol_bar"]) ** k_exp,
                         "F_eol_prop_yaml_N": F * prop["tank_pressure_eol_bar"] / prop["tank_pressure_bol_bar"],
                         "isp_drop_pct_prop_yaml": 100 * (1 - prop["isp_eol_s"] / prop["isp_bol_s"])}
# illustrative ideal Isp for assumed chamber conditions [ASSUMPTION: Tc 1900 K, M 21.5 g/mol, gamma 1.22]
Tc_a, M_a = 1900.0, 0.0215
cs_a = cstar(Tc_a, M_a, g)
isp_ideal = cs_a * cf / G0
out["illustrative_ideal"] = {"Tc_K": Tc_a, "M_kg_mol": M_a, "gamma": g, "cstar_m_s": cs_a, "CF": cf,
                             "isp_ideal_s": isp_ideal,
                             "isp_ideal_div_s": cs_a * (lam15 * (cf - pr * 100) + pr * 100) / G0,
                             "efficiency_220_over_ideal": 220.0 / isp_ideal}
dump("ch12_nozzle", out)
print(json.dumps(out, indent=1))

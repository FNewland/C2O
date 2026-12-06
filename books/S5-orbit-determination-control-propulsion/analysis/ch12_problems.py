#!/usr/bin/env python3
"""S5 Ch 12: numerical answers to the end-of-chapter problems and values quoted in the text.
Run: python3 -I ch12_problems.py"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import G0, former_prop, iodine, blowdown_state, dump
H = Path(__file__).resolve().parent
re_ = json.loads((H / "ch12_rocket_eq_out.json").read_text())
nz = json.loads((H / "ch12_nozzle_out.json").read_text())
prop = former_prop()     # former monopropellant module (chemical teaching examples)
io = iodine()
a = {}
a["P1_mass_ratio_100"] = math.exp(100 / (208 * G0))
a["P2_isp_s"] = 0.33 / (0.15295743194668926e-3 * G0)
# P3: C_F for eps = 50, gamma = 1.2 (vacuum, ideal)
from scipy.optimize import brentq
def ar(M, g): return (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M**2)) ** ((g + 1) / (2 * (g - 1)))
g = 1.2; eps = 50.0
Me = brentq(lambda M: ar(M, g) - eps, 1.0001, 50)
pr = (1 + (g - 1) / 2 * Me**2) ** (-g / (g - 1))
cf = math.sqrt((2 * g**2 / (g - 1)) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g))) + pr * eps
a["P3_Me"], a["P3_pe_pc"], a["P3_CF"] = Me, pr, cf
a["P4_volumes_L"] = {k: v["volume_for_816Ns_L"] for k, v in re_["rho_isp"].items()}
_, _, f_eol = blowdown_state(prop, 0.0)
a["P5_ibit_mNs"] = 1e3 * f_eol * 0.05
a["P5_dv_mm_s"] = 1e3 * f_eol * 0.05 / 12.0
a["P6_units_dv"] = {k: v["dv_m_s"] for k, v in re_["units_dv"].items()}
a["P7_dv_wrong"] = 208 * G0 * math.log(12.8 / 12.4)
a["P7_err_pct"] = 100 * (a["P7_dv_wrong"] / re_["dv_mean"] - 1)
a["P8_Re"] = nz["eosat1_throat"]["Re_throat"] / math.sqrt(10)
a["P8_dt_mm"] = nz["eosat1_throat"]["dt_mm"] / math.sqrt(10)
# text values
a["text_isp_massavg_s"] = re_["I_total_blowdown_Ns"] / (prop["propellant_mass_kg"] * G0)
a["text_ve_bol_m_s"] = prop["isp_bol_s"] * G0
a["text_ve_eol_m_s"] = prop["isp_eol_s"] * G0
a["text_cf_ratio_eps100_vs_inf_1p2"] = nz["cases"]["1.2"]["CF_vac_ideal"] / nz["cases"]["1.2"]["CF_eps_inf"]
a["text_rho_isp_ratio_lmp_r134a"] = re_["rho_isp"]["LMP-103S"]["rho_isp_s_g_cm3"] / re_["rho_isp"]["R134a (cold gas)"]["rho_isp_s_g_cm3"]
a["text_burn_count_ibit_29mm"] = 29.4e-3 / (0.033 / 12.4)
a["text_fire_hours"] = re_["t_fire_blowdown_s"] / 3600
a["text_ecaps_fire_hours_ratio"] = 25 / (re_["t_fire_blowdown_s"] / 3600)
a["text_dv_40s_at_fraction"] = 40 * G0 * math.log(12.4 / 12.0)
a["text_dv_2500s_at_fraction"] = 2500 * G0 * math.log(12.4 / 12.0)
a["text_isp_shortfall_pct"] = 100 * (1 - a["text_isp_massavg_s"] / 208.0)
a["text_volume_ratio_lmp_r134a"] = re_["rho_isp"]["LMP-103S"]["volume_for_816Ns_L"] / re_["rho_isp"]["R134a (cold gas)"]["volume_for_816Ns_L"]
a["text_mdot_ratio_eol_bol"] = re_["mdot_eol_g_s"] / re_["mdot_bol_g_s"]
a["P9_iodine_ve_m_s"] = io["ve"]
a["P9_iodine_mdot_mg_s"] = io["mdot"] * 1e6
a["P9_jet_power_W"] = re_["iodine"]["jet_power_W"]
a["P9_jet_eff"] = re_["iodine"]["jet_eff_at_60W"]
a["text_iodine_dv_40s"] = 40 * G0 * math.log(io["m0"] / io["m_dry"])
a["text_iodine_dv_2500s"] = 2500 * G0 * math.log(io["m0"] / io["m_dry"])
dump("ch12_problems", a)
print(json.dumps(a, indent=1))

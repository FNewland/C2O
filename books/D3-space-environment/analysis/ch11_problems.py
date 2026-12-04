#!/usr/bin/env python3
"""Numerical answers to the Chapter 11 problems. Reads ch11_contamination.out.json and
uses the same kinetics. Problem 11.1 data are invented for the exercise (labelled so
in the text). Run: python3 analysis/ch11_problems.py"""
import json, math
from pathlib import Path
import ch11_contamination as c
HERE = Path(__file__).resolve().parent
j = json.loads((HERE / "ch11_contamination.out.json").read_text())
ans = {}
data = {"A": (0.85, 0.02, 0.10), "B": (1.20, 0.05, 0.35), "C": (0.45, 0.12, 0.05),
        "D": (0.30, 0.01, 0.02), "E": (0.95, 0.09, 0.40)}   # TML %, CVCM %, WVR %
res = {}
for k, (tml, cvcm, wvr) in data.items():
    rml = tml - wvr
    res[k] = {"RML_pct": rml, "pass_GSFC_TML_CVCM": tml <= 1.0 and cvcm <= 0.10,
              "pass_RML_CVCM": rml <= 1.0 and cvcm <= 0.10}
ans["P11.1"] = res
ans["P11.2_tau_h"] = 24.0 / math.log(1.0 / (1.0 - 0.30 / 0.40))
ans["P11.3_loss_per_10nm"] = j["11c_loss_per_10nm"]
ans["P11.4_time_ratio_60_vs_40"] = j["11a_kinetics"]["bake_60_vs_40_time_ratio"]
ans["P11.4_h_90pct_60C"] = j["11a_kinetics"]["hours_at_60C_to_remove_90pct"]
ans["P11.4_h_90pct_80C"] = math.log(10) * c.tau_s(80.0) / 3600
ans["P11.5_ratio_tau_r"] = j["11b_ratio_tau_r_FPA_over_12C"]
ans["P11.6_max_deposit_nm"] = j["11c_alloc_max_deposit_nm"]
ans["P11.6_max_deposit_ug_cm2"] = j["11c_alloc_max_deposit_ug_cm2"]
ans["P11.7_decon_h_Ed100"] = j["11c_sensitivity"]["Ed100_decon_clear_1e-3_h"]
ans["P11.7_decon_h_Ed110"] = j["11c_sensitivity"]["Ed110_decon_clear_1e-3_h"]
ans["P11.8_mfp_km"] = j["11d_mean_free_path_km"]
der = {"tau_s_12C_yr": j["11a_kinetics"]["tau_s_12C_h"] / 8766.0,
       "tau_r_FPA_Ed100_days": j["11c_sensitivity"]["Ed100_tau_r_FPA_s"] / 86400,
       "tau_r_12C_Ed100_days": j["11b_residence_s"]["12C"]["Ed100"] / 86400,
       "tau_r_50C_Ed100_min": j["11b_residence_s"]["50C"]["Ed100"] / 60,
       "tau_r_FPA_Ed110_yr": j["11c_sensitivity"]["Ed110_tau_r_FPA_s"] / (365.25 * 86400),
       "tau_r_50C_Ed110_h": j["11c_sensitivity"]["Ed110_tau_r_50C_s"] / 3600,
       "planA_margin_factor": 0.01 / j["11c_plans"]["A_no_bake"]["loss_443_max"],
       "reservoir_mg": j["inputs"]["M_src_g"] * j["inputs"]["CVCM"] * 1e3,
       "released_2yr_mg": j["inputs"]["M_src_g"] * j["inputs"]["CVCM"] * 1e3 * j["11a_kinetics"]["fraction_released_2yr_at_12C"],
       "bakeB_remaining_fraction": math.exp(-24.0 / 8.0)}
ans["derived_text"] = der
print(json.dumps(ans, indent=2))
(HERE / "ch11_problems.out.json").write_text(json.dumps(ans, indent=2))

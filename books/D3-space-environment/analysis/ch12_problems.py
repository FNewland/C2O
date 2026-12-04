#!/usr/bin/env python3
"""Numerical answers to the Chapter 12 problems and derived numbers quoted in the text.
Reads ch12_thermal_env.out.json. Run: python3 analysis/ch12_problems.py"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
j = json.loads((HERE / "ch12_thermal_env.out.json").read_text())
c = j["12d_cases"]
ans = {
 "P12.1_front_only_C": j["12e_Z93_plate_sun_front_only_C"],
 "P12.1_both_sides_C": j["12e_Z93_plate_sun_both_sides_C"],
 "P12.2_vf_nadir": j["12b_view_factor"]["nadir_limit_1_over_H2"],
 "P12.2_albedo_flux_subsolar_W_m2": 1361 * 0.30 * j["12b_view_factor"]["nadir_limit_1_over_H2"],
 "P12.3_dQabs_body_W": c["hot"]["body"]["Q_abs_body_W"] - c["cold"]["body"]["Q_abs_body_W"],
 "P12.3_dT_body_K": j["12d_body_hot_minus_cold_K"],
 "P12.4_beta_star_deg": j["12a_year"]["beta_star_deg"],
 "P12.4_beta_abs_max_deg": abs(j["12a_year"]["beta_min_deg"]),
 "P12.5_minusZ_T0_C": j["12e_minusZ_plate_T_avg_flux_C_da0.0"],
 "P12.5_minusZ_T1_C": j["12e_minusZ_plate_T_avg_flux_C_da0.05"],
 "P12.5_body_dT_K": j["12e_spacecraft_dT_K_for_Z93_da0p05"],
 "P12.6_cyl_frac_beta_long": j["12a_check_cylindrical"]["frac_at_beta_longest"],
 "P12.6_conical_frac_long": j["12a_year"]["eclipse_fraction_max"],
}
qz = c["hot"]["faces"]["-Z"]["q_abs_max_W_m2"]
ans["P12.8_minusZ_peak_T_C"] = (qz / (srf_eps := j["12c_surfaces"]["-Z"]["eps"]) / 5.670374419e-8) ** 0.25 - 273.15
ans["P12.8_minusZ_peak_T_alb0p5_C"] = ((qz + srf_eps * 0 + j["12c_surfaces"]["-Z"]["alpha"] * 1407.6506 * 0.15 * j["12b_view_factor"]["nadir_limit_1_over_H2"]) / (srf_eps * 5.670374419e-8)) ** 0.25 - 273.15
ans["P12.5_dT_K"] = ans["P12.5_minusZ_T1_C"] - ans["P12.5_minusZ_T0_C"]
period = 1440 / 15.24
der = {"S_ratio_peri_aph": j["12a_solar_flux_extremes"]["perihelion_W_m2"] / j["12a_solar_flux_extremes"]["aphelion_W_m2"],
       "eclipse_min_from_cyl_long_min": j["12a_check_cylindrical"]["frac_at_beta_longest"] * period,
       "eclipse_min_from_cyl_short_min": j["12a_check_cylindrical"]["frac_at_beta_shortest"] * period,
       "body_vs_wing_epsA_fraction_wings": 1 - c["hot"]["body"]["sum_epsA_body_m2"] / c["hot"]["sum_epsA_m2"],
       "olr_hot_cold_ratio": 261 / 218,
       "dT_dQ_K_per_W": j["12e_dT_dQ_K_per_W"]}
SIG = 5.670374419e-8
srf = j["12c_surfaces"]
# time constants: imager thermal island (payload 1.1 kg + -Z panel 0.15 kg, cp 900; tcs.yaml) and one wing (1.07 kg)
T_isl = c["nominal_long"]["faces"]["-Z"]["T_orbit_avg_flux_C"] + 273.15
G_isl = 4 * srf["-Z"]["eps"] * SIG * T_isl ** 3 * srf["-Z"]["area"]
der["tau_imager_island_h"] = (1.1 + 0.15) * 900 / G_isl / 3600
T_w = c["nominal_long"]["wing_two_sided"]["T_avgflux_C"] + 273.15
G_w = 4 * (srf["wing front"]["eps"] + srf["wing back"]["eps"]) / 2 * SIG * T_w ** 3 * (srf["wing front"]["area"] + srf["wing back"]["area"]) / 2
der["tau_one_wing_min"] = 1.07 * 900 / G_w / 60
der["minusZ_extra_absorbed_albedo0p5_W_m2"] = srf["-Z"]["alpha"] * 1361 * (0.50 - 0.30) * j["12b_view_factor"]["nadir_limit_1_over_H2"]
der["net_heat_diff_hot_cold_W"] = c["hot"]["body"]["Q_net_W"] - c["cold"]["body"]["Q_net_W"]
der["wing_front_solar_over_S0"] = j["12c_orbit_flux_nominal_env"]["beta_long"]["faces"]["wing front"]["sol"] / 1361.0
der["olr_half_range_pct"] = 100 * (261 - 218) / 2 / 237
der["solar_half_range_pct"] = 100 * (j["12a_solar_flux_extremes"]["perihelion_W_m2"] - j["12a_solar_flux_extremes"]["aphelion_W_m2"]) / 2 / 1361
der["albedo_half_range_pct"] = 100 * 0.05 / 0.30
der["earth_effective_T_K"] = (237 / SIG) ** 0.25
der["beta_range_deg"] = j["12a_year"]["beta_max_deg"] - j["12a_year"]["beta_min_deg"]
der["eclipse_frac_variation_pct"] = 100 * (j["12a_year"]["eclipse_fraction_max"] - j["12a_year"]["eclipse_fraction_min"]) / (0.5 * (j["12a_year"]["eclipse_fraction_max"] + j["12a_year"]["eclipse_fraction_min"]))
der["obc_rise_K"] = 3.0 / 0.6
der["body_below_units_K"] = [8 - c["nominal_long"]["body"]["T_body_C"], 22 - c["nominal_long"]["body"]["T_body_C"]]
der["eta_cell"] = 292 / 1361
ans["P12.7_tau_wing_min"] = der["tau_one_wing_min"]
ans["derived_text"] = der
print(json.dumps(ans, indent=2))
(HERE / "ch12_problems.out.json").write_text(json.dumps(ans, indent=2))

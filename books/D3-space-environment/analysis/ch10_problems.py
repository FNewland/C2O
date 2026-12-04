#!/usr/bin/env python3
"""Numerical answers to the Chapter 10 problems and derived numbers quoted in the
Chapter 10 text. Reads ch10_ao_fluence.out.json and ch10_uv_esh.out.json.
Run: python3 analysis/ch10_problems.py"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
a = json.loads((HERE / "ch10_ao_fluence.out.json").read_text())
u = json.loads((HERE / "ch10_uv_esh.out.json").read_text())
SIG = 5.670374419e-8
ans = {}
p = a["10a_profiles"]["F140"]
ans["P10.1_O_number_fraction"] = {h: p[h]["O_number_fraction"] for h in ("400.0", "513.0", "700.0")}
ram = a["10c_fluence_constant"]["F140"]["+X (ram)"]
ans["P10.2_fluence_60deg_F140_cm2"] = ram * 0.5
ans["P10.3_kapton_erosion_F200_um"] = a["10d_erosion_um"]["F200"]["Kapton H"]["+X (ram)"]
ans["P10.3_days_to_consume_25um"] = a["10d_time_to_erode_25um_kapton_days"]["F200"]
ans["P10.4_zenith_ESH_per_year_h"] = u["nominal_LTAN10"]["esh_per_year_h"]["+Z (zenith)"]
for al in (0.17, 0.22):
    ans[f"P10.5_T_plate_alpha{al}_C"] = (al * 1361.0 / (0.92 * SIG)) ** 0.25 - 273.15
ans["P10.5_delta_T_K"] = ans["P10.5_T_plate_alpha0.22_C"] - ans["P10.5_T_plate_alpha0.17_C"]
ans["P10.6_minusY_ESH_nominal_h"] = u["nominal_LTAN10"]["esh_per_year_h"]["-Y"]
ans["P10.6_minusY_ESH_dawn_dusk_h"] = u["dawn_dusk_LTAN06"]["esh_per_year_h"]["-Y"]
ans["P10.7_side_over_ram"] = a["10b_check"]["side_face_limit_over_nV"]
ans["P10.7_speed_ratio"] = a["10b_check"]["speed_ratio_s"]
fc = a["10c_fluence_forecast"]["predicted_f10.7"]["fluence_2yr_ram_cm2"]
ans["P10.8_forecast_fluence_cm2"] = fc
ans["P10.8_forecast_kapton_um"] = 3.0e-24 * fc * 1e4
der = {}
p70, p200 = a["10a_profiles"]["F70"], a["10a_profiles"]["F200"]
der["rho_ratio_F200_F70_at_505p8"] = p200["505.8"]["rho"] / p70["505.8"]["rho"]
der["nO_ratio_F200_F70_at_505p8"] = p200["505.8"]["nO_m3"] / p70["505.8"]["nO_m3"]
fb = a["10b_face_flux"]["F140"]
der["F140_side_minus_Z_over_ram"] = fb["-Z (nadir)_flux_cm2_s"] / fb["+X (ram)_flux_cm2_s"]
der["F140_plusY_over_ram"] = fb["+Y_flux_cm2_s"] / fb["+X (ram)_flux_cm2_s"]
der["F140_minusY_over_ram"] = fb["-Y (sun side)_flux_cm2_s"] / fb["+X (ram)_flux_cm2_s"]
der["F140_wingback_over_ram"] = fb["wing back_flux_cm2_s"] / fb["+X (ram)_flux_cm2_s"]
der["F140_wingfront_over_ram"] = fb["wing front_flux_cm2_s"] / fb["+X (ram)_flux_cm2_s"]
der["corotation_crosswind_m_s"] = 7.2921150e-5 * 6871.9e3 * math.cos(math.radians(0))  # equatorial upper bound
der["forecast_high75_kapton_um"] = 3.0e-24 * a["10c_fluence_forecast"]["high75_f10.7"]["fluence_2yr_ram_cm2"] * 1e4
der["forecast_low75_kapton_um"] = 3.0e-24 * a["10c_fluence_forecast"]["low75_f10.7"]["fluence_2yr_ram_cm2"] * 1e4
der["forecast_pred_over_F140_constant"] = fc / ram
der["wing_back_epoxy_proxy_um_F140"] = a["10d_erosion_um"]["F140"]["Kapton H"]["wing back"]
der["wing_back_epoxy_proxy_um_F200"] = a["10d_erosion_um"]["F200"]["Kapton H"]["wing back"]
der["wing_back_epoxy_proxy_um_forecast"] = 3.0e-24 * 1e4 * fc * (fb["wing back_flux_cm2_s"] / fb["+X (ram)_flux_cm2_s"])
der["eclipse_fraction_from_sunlit"] = 1 - u["nominal_LTAN10"]["sunlit_fraction_mean"]
der["wing_front_over_sun_normal"] = u["nominal_LTAN10"]["esh_per_year_h"]["wing front"] / u["check_sun_normal_ESH_per_year"]
der["cos_beta_mean_check"] = (math.cos(math.radians(u["nominal_LTAN10"]["beta_min_deg"])) + math.cos(math.radians(u["nominal_LTAN10"]["beta_max_deg"]))) / 2
der["ram_ESH_check_1_over_pi_fraction"] = u["nominal_LTAN10"]["esh_per_year_h"]["+X (ram)"] / u["check_sun_normal_ESH_per_year"]
der["ram_2yr_F140_over_LDEF_9p09e21"] = ram / 9.09e21
der["rho_505p8_over_513_F140"] = a["10a_profiles"]["F140"]["505.8"]["rho"] / a["10a_profiles"]["F140"]["513.0"]["rho"]
der["maxwellian_over_coldbeam_ram_F140"] = fb["+X (ram)_flux_cm2_s"] / a["10b_face_flux"]["F140"]["cold_beam_ram_flux_cm2_s"]
der["blackpaint_nadir_kapton_proxy_um_F140"] = a["10d_erosion_um"]["F140"]["Kapton H"]["-Z (nadir)"]
der["blackpaint_nadir_kapton_proxy_um_F200"] = a["10d_erosion_um"]["F200"]["Kapton H"]["-Z (nadir)"]
der["rho_505p8_F140_over_sea_level_1p225"] = a["10a_profiles"]["F140"]["505.8"]["rho"] / 1.225
der["O_impact_energy_eV"] = 0.5 * 15.999 * 1.66053907e-27 * (7685.274) ** 2 / 1.602176634e-19
der["absorbed_increase_white_0p05_over_0p17"] = 0.05 / 0.17
der["absorbed_increase_black_0p05_over_0p97"] = 0.05 / 0.97
der["two_year_s"] = 2 * 365.25 * 86400
ans["derived_text"] = der
print(json.dumps(ans, indent=2))
(HERE / "ch10_problems.out.json").write_text(json.dumps(ans, indent=2))

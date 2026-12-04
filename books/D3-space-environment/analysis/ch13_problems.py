#!/usr/bin/env python3
"""D3 Chapter 13 problem answers (reads ch13_*.out.json; writes ch13_problems.out.json)."""
import json, math
import ch13_orbitlib as L

a = json.loads((L.HERE / "ch13_igrf_vs_dipole.out.json").read_text())
m = json.loads((L.HERE / "ch13_mtq_authority.out.json").read_text())
out = {}
Beq = a["checks"]["deg1_equator_nT"] * 1e-9
out["P13_1_torque_equator_Nm"] = 1.6 * Beq
out["P13_1_Beq_uT"] = Beq * 1e6
out["P13_2_vec_rms_uT"] = a["vector_err_rms_uT"]
out["P13_2_mag_rms_uT"] = a["mag_err_rms_uT"]
out["P13_2_dir_rms_deg"] = a["dir_err_after_sign_rms_deg"]
out["P13_3_mres_allow_Am2"] = 0.01 * 1.6 * m["B_min_uT"] / m["B_max_uT"]
out["P13_3_eosat_over_allow"] = m["residual_dipole_mag_Am2"] / out["P13_3_mres_allow_Am2"]
out["P13_4_err_min_deg"] = m["angle_err_dB500nT_at_Bmax_deg"]
out["P13_4_err_max_deg"] = m["angle_err_dB500nT_at_Bmin_deg"]
out["P13_5_frac_psi_lt30"] = {k: v["frac_time_psi_lt_30deg"] for k, v in m["dump_per_axis"].items()}
out["P13_6_ratio_cfg_over_F200"] = m["cfg_over_F200_ratio"]
out["P13_6_orbits_to_0p030"] = 0.030 / m["aero_momentum_per_orbit_F200_Nms"]
out["P13_6_days_to_0p030"] = out["P13_6_orbits_to_0p030"] * 94.49 / 1440
out["P13_7_noise_err_max_deg"] = m["angle_err_dB50nT_at_Bmin_deg"]
d0 = L.igrf_dipole(2026.634); d1 = L.igrf_dipole(2029.634)
out["P13_8_B0_2026_nT"] = d0["B0_nT"]; out["P13_8_B0_2029_nT"] = d1["B0_nT"]
out["P13_8_change_nT"] = d1["B0_nT"] - d0["B0_nT"]
out["P13_8_change_pct"] = 100 * (d1["B0_nT"] / d0["B0_nT"] - 1)
out["P13_8_pole_move_deg"] = math.degrees(math.acos(
    math.cos(math.radians(d0["pole_colat_deg"])) * math.cos(math.radians(d1["pole_colat_deg"])) +
    math.sin(math.radians(d0["pole_colat_deg"])) * math.sin(math.radians(d1["pole_colat_deg"])) *
    math.cos(math.radians(d0["pole_lon_deg"] - d1["pole_lon_deg"]))))
L.write_json(out, L.HERE / "ch13_problems.out.json")
for k, v in out.items():
    print(k, v)

# text support values (Chapter 13 sections 13.2.5, 13.4.2, 13.6.2)
import numpy as np
s = a["series_day"]
r2 = np.array(s["B_sim_uT"]) ** 2 / np.array(s["B_igrf_uT"]) ** 2
extra = {
    "T13_bdot_tau_ratio_mean": float(np.mean(1 / r2)),
    "T13_bdot_tau_shorter_pct_mean": float(100 * (1 - np.mean(1 / r2))),
    "T13_ratio_sq_max": float(r2.max()),
    "T13_min_rod_over_max_res": m["mtq_torque_min_Nm"] / m["res_torque_max_Nm"],
    "T13_mean_rod_over_aero_cfg": m["mtq_torque_mean_Nm"] / m["aero_torque_cfg_rho_Nm"],
    "T13_cfg_over_F140": 2.0e-12 / m["rho_track_mean_F140"],
    "T13_bias_field_nT_0p15m": 2e-7 * m["residual_dipole_mag_Am2"] / 0.15 ** 3 * 1e9,
    "T13_mres_2pct_Am2": 0.02 * 1.6 * m["B_min_uT"] / m["B_max_uT"],
}
out.update(extra)
L.write_json(out, L.HERE / "ch13_problems.out.json")
for k, v in extra.items():
    print(k, v)

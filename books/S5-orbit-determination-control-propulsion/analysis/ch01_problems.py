#!/usr/bin/env python3
"""S5 Ch 1 problem answers (numerical parts). Run: python3 -I ch01_problems.py"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
from c2o_core import orbit as CO  # noqa: E402

G0 = 9.80665
out = {}
# P1.1: TLE with n = 15.06 rev/day
a = A.a_kepler(15.06); out["p1_a_km"] = a; out["p1_T_min"] = 1440 / 15.06; out["p1_a_minus_RE_km"] = a - A.RE
# P1.2: decomposition of the 19 km (from ch01_baseline.json)
b = json.loads((HERE / "ch01_baseline.json").read_text())
out["p2_total_km"] = 513.0 - b["a_minus_RE_km"]
out["p2_radius_term_km"] = A.RE - A.R_SPHERE_SIM
out["p2_meanr_minus_a_km"] = b["mean_r_minus_a_kepler_km"]
out["p2_flattening_term_km"] = b["h_wgs84_mean_km"] - (b["r_mean_km"] - A.RE)
out["p2_mean_track_radius_c2o_km"] = CO.mean_ground_track_radius(math.radians(97.39)) / 1e3
out["p2_sum_km"] = out["p2_radius_term_km"] + out["p2_meanr_minus_a_km"] + out["p2_flattening_term_km"] + (b["h_sim_convention_mean_km"] - b["h_wgs84_mean_km"] - out["p2_radius_term_km"])
# P1.7: iodine capability with 0.500 kg instead of 0.378 kg, at 1165 s and at the brochure's 2400 s
for isp in (1165.0, 2400.0):
    out[f"p7_dv_0p5kg_isp{isp:.0f}"] = isp * G0 * math.log(12.5 / 12.0)
# former baseline version of P1.7 (LMP-103S, 196/208/220 s)
for isp in (196.0, 208.0, 220.0):
    out[f"p7_former_dv_0p5kg_isp{isp:.0f}"] = isp * G0 * math.log(12.5 / 12.0)
# P1.8: firing time for 1 m/s with the iodine thruster (0.80 mN, 12.378 kg), and the former
# module at BOL (0.33 N, 12.40 kg) and EOL (0.14 N, ~12.0 kg)
out["p8_t_iodine_s"] = 1.0 * 12.378 / 0.0008
out["p8_arcs_iodine"] = out["p8_t_iodine_s"] / 1200.0
out["p8_t_bol_s"] = 1.0 * 12.40 / 0.33
out["p8_t_eol_s"] = 1.0 * 12.0 / 0.13995
print(json.dumps(out, indent=2)); (HERE / "ch01_problems.json").write_text(json.dumps(out, indent=2))

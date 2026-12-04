#!/usr/bin/env python3
"""S5 Ch 11: numerical answers to the end-of-chapter problems and values quoted in the text.
Run: python3 -I ch11_problems.py"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import prop_cfg, tle_elements, dump
import ch11_pc as pc

T = tle_elements()["period_s"]; n = 2 * math.pi / T
a = {}
a["P1_miss_m"] = math.sqrt(30**2 + 150**2 + 80**2)
d, s, hbr = 100.0, 50.0, 1.0
a["P2_pc_small"] = hbr**2 / (2 * s**2) * math.exp(-d**2 / (2 * s**2))
a["P2_pc_exact"] = pc.pc_circ_series(d, s, hbr)
a["P3_pc_hbr2_small"] = 2.0**2 / (2 * s**2) * math.exp(-d**2 / (2 * s**2))
a["P3_pc_hbr2_exact"] = pc.pc_circ_series(d, s, 2.0)
a["P4_along_m"] = 3 * 0.020 * T
a["P4_radial_max_m"] = 0.020 / n
cp = json.loads((Path(__file__).resolve().parent / "ch11_commitment_point_out.json").read_text())
a["P5_commit_1orbit_worst_h"] = cp["worst"]["commit_before_TCA_1orbit_h"]
d6 = 200.0
a["P6_sigma_max_m"] = d6 / math.sqrt(2)
a["P6_pc_max"] = 1.0**2 / (math.e * d6**2)
a["P6_pc_max_exact"] = pc.pc_circ_series(d6, d6 / math.sqrt(2), 1.0)
prop = prop_cfg()
dv7 = 350.0 * n / 4
a["P7_dv_mm_s"] = dv7 * 1e3
a["P7_t_bol_s"] = 12.4 * dv7 / prop["thrust_bol_n"]
cam = json.loads((Path(__file__).resolve().parent / "ch11_pc_out.json").read_text())
dv8 = cam["cam_to_3e-6"]["1.0"]["dv_mm_s"] * 1e-3
a["P8_shift_1day_km"] = 3 * dv8 * 15 * T / 1e3
# values in the text
a["text_hbr_halfdiag_m"] = math.sqrt((0.226 / 2 + 2 * 0.209) ** 2 + (0.366 / 2) ** 2 + (0.100 / 2) ** 2)  # half span (bus + two panels per wing), half bus height, half bus depth (X5)
a["text_reduction_29mm_1orbit"] = cam["pc_quad"] / cam["cam_to_3e-6"]["1.0"]["pc_after_29mm"]
a["text_orders_29mm_1orbit"] = math.log10(a["text_reduction_29mm_1orbit"])
a["text_alongtrack_in_plane_500m"] = 500 * cam["T_projection_factor"]
a["text_pc_at_scale_1p5"] = pc.pc_small(pc.m, pc.P * 1.5**2)
dump("ch11_problems", a)
print(json.dumps(a, indent=1))
a["text_sphere_area_m2"] = math.pi * 0.6**2
a["text_sphere_over_tumble"] = a["text_sphere_area_m2"] / 0.213914
a["text_cal_err_41_mm_s"] = 41.0 * 0.0045905914407167614
a["text_cal_alongtrack_1orbit_m"] = 3 * a["text_cal_err_41_mm_s"] * 1e-3 * T
a["text_uncal_alongtrack_1orbit_m"] = 3 * 0.05 * 41.0e-3 * T
a["text_contact_waits_min"] = 2 * 79.3
a["text_cam_budget_pct"] = 100 * 0.6 / 64.14194339879883
dump("ch11_problems", a)
print({k: v for k, v in a.items() if k.startswith("text_")})

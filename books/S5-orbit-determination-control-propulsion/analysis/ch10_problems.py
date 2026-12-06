#!/usr/bin/env python3
"""S5 Ch 10: numerical answers to the end-of-chapter problems. Run: python3 -I ch10_problems.py"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, RE, G0, YEAR_S, r_prop, dump
from scipy.optimize import brentq

H = Path(__file__).resolve().parent
b = json.loads((H / "ch10_budget_out.json").read_text())
r = r_prop(); v = math.sqrt(MU / r); n = math.sqrt(MU / r**3)
a = {}
# P1 3U with VACCO MiPS (250 N s, 40 s), 4.0 kg wet; lines CAM 1.0 + commissioning 0.5 + drag 5.0
mp = 250 / (40 * G0)
a["P1_mp_kg"] = mp
a["P1_cap_m_s"] = 40 * G0 * math.log(4.0 / (4.0 - mp))
a["P1_req_m_s"] = (1.0 + 0.5 + 5.0) * 1.155
a["P1_margin_m_s"] = a["P1_cap_m_s"] - a["P1_req_m_s"]
# P2 margins
a["P2_rollup"] = 40 * 1.05 * 1.10
a["P2_flat15"] = 40 * 1.15
# P3 drag over a 3-year cycle with yearly density factors 0.5, 1.0, 2.0
a["P3_dv_m_s"] = b["drag_rate_m_s_per_yr"] * (0.5 + 1.0 + 2.0)
# P4 +/-0.25 km band
adot = -6.45e-13 * v * r / 77.9
a["P4_cycle_days"] = 500 / abs(adot) / 86400
a["P4_dv_per_corr_m_s"] = v * 500 / (2 * r)
a["P4_corr_2yr"] = 2 * YEAR_S / (500 / abs(adot))
# P5 disposal reserve policy (iodine): 40 m/s, 170 h, 500 cycles; active phase as planned
bi = b["iodine"]
disp_lt = bi["lines"]["End-of-life disposal 513 -> 390 km perigee"]["low_thrust"]
active_lt = (bi["subtotal"] - disp_lt) * b["factor"]
a["P5_active_dv_m_s"] = active_lt
a["P5_active_arcs"] = active_lt / bi["dv_per_arc_m_s"]
a["P5_active_h"] = a["P5_active_arcs"] * 1200 / 3600
a["P5_available_dv_m_s"] = bi["cap_after_residual_and_startup_m_s"] - 40.0
a["P5_available_h"] = 1500 - 170
a["P5_cycles_left_of_1270_test"] = 1272 - 500
# former baseline: 38 m/s policy
a["P5_former_available_active_m_s"] = b["former"]["cap_blowdown"] - 38.0
a["P5_former_planned_active_m_s"] = b["former"]["propellant_check"]["active_dv_with_margins"]
# P6 stop drag make-up after year 1: the saved low-thrust dv (with margins) moves to disposal
extra = b["drag_rate_m_s_per_yr"] * 1.155
dv_new = b["lines"]["End-of-life disposal 513 -> 390 km perigee"] + extra * bi["eta_apsis"]
f = lambda rp: v - math.sqrt(MU * (2 / r - 2 / (r + rp))) - dv_new
rp = brentq(f, RE + 100e3, r - 1)
a["P6_extra_m_s"] = extra
a["P6_disposal_dv_m_s"] = dv_new
a["P6_perigee_km"] = (rp - RE) / 1e3
a["P6_disposal_lt_m_s"] = dv_new / bi["eta_apsis"]
a["P6_disposal_arcs"] = a["P6_disposal_lt_m_s"] / bi["dv_per_arc_m_s"]
# P7 differential drag: B 68.1 (feathered) vs 21.3 (tracking), design density
s = json.loads((H / "ch10_sensitivity_out.json").read_text())
adot1 = 6.45e-13 * v * r / s["B"]["tracking_wet"]
adot2 = 6.45e-13 * v * r / s["B"]["body_only_wet"]
dadot = adot1 - adot2
a["P7_dadot_m_per_day"] = dadot * 86400
t100 = math.sqrt(100e3 / (0.75 * n * dadot))
a["P7_t_100km_days"] = t100 / 86400
# P8 12U at 450 km: 24 kg, 0.30 m2 mean, C_D 2.2, rho 1.8e-12 (prop.yaml retired 450 km value)
r8 = RE + 450e3; v8 = math.sqrt(MU / r8)
B8 = 24.0 / (2.2 * 0.30)
a["P8_B"] = B8
a["P8_drag_per_yr_m_s"] = 1.8e-12 * v8**2 / (2 * B8) * YEAR_S
a["P8_3yr_with_margins_m_s"] = 3 * a["P8_drag_per_yr_m_s"] * 1.155
dump("ch10_problems", a)
print(json.dumps(a, indent=1))

# values quoted in the chapter text (Ch 10) that are derived from the outputs above
tc = {"former_margin_floor_pct": 100 * b["former"]["margin_floor"] / b["total"],
      "geo_over_cfg_drag": s["drag_per_yr"]["tracking_wet"] / s["drag_per_yr"]["configured"],
      "density_change_2km_pct": 100 * (math.exp(2.0 / 63.822) - 1),
      "slant_range_change_pct": 100 * 1.0 / 513.0,
      "ltan_01deg_min_per_yr": 2 * 9.689015756943762,
      "cam_line_ratio": 0.1 / (2 * 0.0294),
      "active_lines_m_s": b["subtotal"] - b["lines"]["End-of-life disposal 513 -> 390 km perigee"],
      "former_usable_end_g": 1e3 * (b["former"]["propellant_check"]["left_after_disposal_margins_kg"] - 0.005),
      "arcs_per_week_drag": b["iodine"]["per_manoeuvre"]["Drag make-up, 2 years"]["arcs"] / (2 * 52.18),
      "r134a_volume_L": a["P1_mp_kg"] / 1.21}
a["text_checks"] = tc
dump("ch10_problems", a)
print(json.dumps(tc, indent=1))

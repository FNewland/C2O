#!/usr/bin/env python3
"""S5 Ch 9: numerical answers to the end-of-chapter problems. Run: python3 -I ch09_problems.py"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, RE, J2, G0, ARC_S, iodine, r_prop, tle_elements, dump

io = iodine(); r = r_prop(); v = math.sqrt(MU / r); n = math.sqrt(MU / r**3)
T = tle_elements()["period_s"]; inc = math.radians(tle_elements()["inc_deg"])
a = {}
a["P1_da_m"] = 2 * r * 0.20 / v
a["P1_t_s"] = io["m0"] * 0.20 / io["F"]
a["P1_arcs"] = a["P1_t_s"] / ARC_S
a["P2_dv_total_m_s"] = v * (0.0012 - 0.0002) / 2
a["P3_dv_m_s"] = 2 * v * math.sin(math.radians(0.02) / 2)
dvN = a["P3_dv_m_s"]
a["P3_di_at_u45_deg"] = math.degrees(dvN * math.cos(math.radians(45)) / v)
a["P3_dOmega_at_u45_deg"] = math.degrees(dvN * math.sin(math.radians(45)) / (v * math.sin(inc)))
r1, r2 = RE + 450e3, RE + 513e3
dv = abs(math.sqrt(MU / r1) - math.sqrt(MU / r2))
a["P4_dv_m_s"] = dv
a["P4_t_days"] = 12.0 * dv / 350e-6 / 86400
a["P4_mp_g"] = 1e3 * 12.0 * (1 - math.exp(-dv / (2500 * G0)))
th = 2 * math.pi * 3600 / T
a["P5_theta_deg"] = math.degrees(th)
a["P5_loss_inertial_pct"] = 100 * (1 - math.sin(th / 2) / (th / 2))
dv_arc = io["accel"] * ARC_S
s1 = math.radians(1.0 / 3)          # 1 deg thrust-vector accuracy taken as 3 sigma
a["P6_dv_arc_m_s"] = dv_arc
a["P6_dvN_1sigma_mm_s"] = 1e3 * dv_arc * math.sin(s1)
a["P6_di_1sigma_max_deg"] = math.degrees(dv_arc * math.sin(s1) / v)
a["P6_de_1sigma"] = dv_arc * math.sin(s1) / v          # radial component: |de| = dv_R / v
a["P7_dvN_max_mm_s"] = 1e3 * dv_arc * math.sin(math.radians(2))
a["P7_di_max_deg"] = math.degrees(dv_arc * math.sin(math.radians(2)) / v)
a["P7_inplane_loss_mm_s"] = 1e3 * dv_arc * (1 - math.cos(math.radians(2)))
imp = json.loads((Path(__file__).resolve().parent / "ch09_impulsive_out.json").read_text())
da = imp["disposal_arcs"]
a["P8_dv_arc_m_s"] = dv_arc
a["P8_eta_apsis"] = da["eta_apsis"]
a["P8_dv_tracked_m_s"] = da["dv_tracked_m_s"]
a["P8_arcs"] = da["arcs"]
a["P8_days"] = da["days_one_per_orbit"]
a["P8_omega_dot_start_deg_day"] = da["omega_dot_start_deg_day"]
a["P8_omega_dot_final_deg_day"] = imp["disposal_orbit"]["omega_dot_deg_day"]
a["P8_rotation_deg"] = da["apsis_rotation_deg"]
a["P8_dv_fixed_m_s"] = da["dv_fixed_centre_m_s"]
sunlit = T / 60 - 35.2
a["P9_sunlit_min_worst"] = sunlit
# ARM at 1080 s, 60 s ignition, 1200 s arc: [1080 s, 2340 s] of the activity must be sunlit
a["P9_sunlit_span_needed_min"] = (io["t_ign"] + ARC_S + 0.0) / 60 + 0.0
a["P9_start_window_min"] = sunlit - (1080 + io["t_ign"] + ARC_S - 1080) / 60
# P10 former baseline: six blowdown disposal burns
fb = json.loads((Path(__file__).resolve().parent / "ch09_finite_burn_out.json").read_text())
ts = [b["t_s"] for b in fb["disposal_burns"]]
a["P10_t_min_s"], a["P10_t_max_s"], a["P10_t_total_s"] = min(ts), max(ts), sum(ts)
a["P10_mp_used_kg"] = fb["disposal_burns"][0]["m_p_before_kg"] - fb["disposal_burns"][-1]["m_p_after_kg"]
a["P10_omega_dot_deg_day"] = imp["disposal_orbit"]["omega_dot_deg_day"]
# P2 as arcs
a["P2_dv_arcs_m_s"] = a["P2_dv_total_m_s"] / imp["iodine"]["eta_ecc"]
a["P2_arcs"] = a["P2_dv_arcs_m_s"] / dv_arc
# text checks for section 9.6
eta_in = fb["iodine_disposal_arc"]["eta_apsis_inertial_num"]
a["text_disposal_inertial_dv_m_s"] = imp["disposal"]["dv_m_s"] / eta_in
a["text_disposal_inertial_extra_arcs"] = (imp["disposal"]["dv_m_s"] / eta_in - da["dv_tracked_m_s"]) / dv_arc
a["text_warmup_Wh_800s"] = io["P_heater"] * 800 / 3600       # 800 s measured in the simulator
a["text_firing_Wh"] = io["P"] * ARC_S / 3600
dump("ch09_problems", a)
print(json.dumps(a, indent=1))

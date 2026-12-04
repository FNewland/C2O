#!/usr/bin/env python3
"""S5 Ch 9: numerical answers to the end-of-chapter problems. Run: python3 -I ch09_problems.py"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, RE, J2, G0, prop_cfg, r_prop, tle_elements, dump

prop = prop_cfg(); r = r_prop(); v = math.sqrt(MU / r); n = math.sqrt(MU / r**3)
T = tle_elements()["period_s"]; inc = math.radians(tle_elements()["inc_deg"])
a = {}
a["P1_da_m"] = 2 * r * 0.20 / v
a["P1_t_s"] = 12.4 * 0.20 / 0.33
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
s1 = math.radians(0.5 / 3)
a["P6_dvN_1sigma_mm_s"] = 1e3 * 0.85 * math.sin(s1)
a["P6_di_1sigma_max_deg"] = math.degrees(0.85 * math.sin(s1) / v)
a["P6_de_1sigma"] = 0.85 * math.sin(s1) / v          # radial component: |de| = dv_R / v
a["P7_dvN_max_m_s"] = 5.72 * math.sin(math.radians(2))
a["P7_di_max_deg"] = math.degrees(a["P7_dvN_max_m_s"] / v)
a["P7_inplane_loss_mm_s"] = 1e3 * 5.72 * (1 - math.cos(math.radians(2)))
fb = json.loads((Path(__file__).resolve().parent / "ch09_finite_burn_out.json").read_text())
ts = [b["t_s"] for b in fb["disposal_burns"]]
a["P8_t_min_s"], a["P8_t_max_s"], a["P8_t_total_s"] = min(ts), max(ts), sum(ts)
a["P8_mp_used_kg"] = fb["disposal_burns"][0]["m_p_before_kg"] - fb["disposal_burns"][-1]["m_p_after_kg"]
imp = json.loads((Path(__file__).resolve().parent / "ch09_impulsive_out.json").read_text())
a["P8_omega_dot_deg_day"] = imp["disposal_orbit"]["omega_dot_deg_day"]
sunlit = T / 60 - 35.2
a["P9_sunlit_min_worst"] = sunlit
a["P9_start_window_min"] = sunlit - 1230 / 60 - 32.2 / 60
dump("ch09_problems", a)
print(json.dumps(a, indent=1))

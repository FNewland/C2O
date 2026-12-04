#!/usr/bin/env python3
"""S5 Ch 14 -- answers to the chapter problems. Run: python3 -I ch14_problems.py"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402

g0 = C.G0
Q = 1.602176634e-19; AMU = 1.66053906660e-27; EPS0 = 8.8541878128e-12
e = json.loads((HERE.parent / "ch14_ep_sizing_out.json").read_text())
a = {}
a["P1"] = {"P_W": 1e-3 * 1500 * g0 / (2 * 0.4)}
a["P2"] = {"v_opt": math.sqrt(2 * 0.5 * 90 * 86400 / 0.05), "isp_opt": math.sqrt(2 * 0.5 * 90 * 86400 / 0.05) / g0}
# P3 storage volume for 0.2 kg: iodine solid 4.93 g/cm3; xenon 1.6 g/cm3 [ASSUMPTION]
a["P3"] = {"V_iodine_cm3": 200 / 4.93, "V_xenon_cm3": 200 / 1.6}
t = e["E4"]["disposal_34p32"]["t_fire_days"]
a["P4"] = {"t_fire_days": t, "calendar_daylight_only_days": t / (1 - 0.372)}
mdot = 350e-6 / (2500 * g0)
n = mdot / (114.818 * AMU)
I = n * Q
a["P5"] = {"mdot_kg_s": mdot, "I_beam_mA": I * 1e3, "dVdt_V_s_100pF": I / 100e-12}
F = 2 * 0.5 * 100 / (1500 * g0)
a["P6"] = {"F_mN": F * 1e3, "t_days": 24 * 300 / F / 86400, "mp_kg": 24 * (1 - math.exp(-300 / (1500 * g0)))}
a["P7"] = {k: e["E5"]["min"][k] for k in ("h_eq_km", "dv_spiral", "t_fire_days", "t_cal_days")}
td = 8 / 9 * EPS0 * (1200 / 1e-3) ** 2
a["P8"] = {"thrust_density_N_m2": td, "area_cm2_for_10mN": 10e-3 / td * 1e4}
C.dump("ch14_problems", a)
print(json.dumps(a, indent=1))

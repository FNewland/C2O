#!/usr/bin/env python3
"""S5 Ch 13 -- answers to the chapter problems. Run: python3 -I ch13_problems.py"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402

g0 = C.G0
a = {}
# P1 tank for 0.5 kg at blowdown ratio 3
vp = 0.5 / 1240 * 1e6
a["P1"] = {"v_prop_cm3": vp, "v_tank_cm3": vp * 3 / 2, "v_ull_cm3": vp * 3 / 2 - vp}
# P2 from ch13_blowdown
b = json.loads((HERE.parent / "ch13_blowdown_out.json").read_text())
a["P2"] = {"iso_bar": b["B1"]["p_end_iso_bar"], "ad_bar": b["B4"]["p_end_adiabatic_bar"], "T_ad_C": b["B4"]["T_end_adiabatic_C"]}
# P3 cold gas for 64.14 m/s at 40 s, dry 12.0 kg
c = 40 * g0
mp = 12.0 * (math.exp(64.14 / c) - 1)
a["P3"] = {"mp_kg": mp, "vol_L": mp / 1210 * 1e3, "I_Ns": mp * c}
# P4 preheat: six burns
a["P4"] = {"E_six_Wh": 6 * 4.0, "frac_battery": 6 * 4.0 / 100, "t_cold_min": 21.57}
# P5 tank at 45 C
T0 = 293.15; vp0 = 400 / 1.24; vu0 = 560 - vp0
T = 318.15; vu = 560 - vp0 * (1 + 5e-4 * 25)
a["P5"] = {"P_gas_only": 22 * T / T0, "P_with_liquid": 22 * (vu0 / vu) * T / T0}
# P6 slosh pendulum
acc = 0.33 / 12.4
r = (3 * 560e-6 / (4 * math.pi)) ** (1 / 3)
L = 0.5 * r
a["P6"] = {"acc": acc, "L_m": L, "f_Hz": math.sqrt(acc / L) / (2 * math.pi), "period_s": 2 * math.pi / math.sqrt(acc / L)}
# P7 offset allowed for 0.85 m/s burn in 36.7 mN m s
h = 2 * math.cos(math.radians(30)) * math.cos(math.radians(45)) * 0.030
a["P7"] = {"d_mm": h / (12.4 * 0.85) * 1e3}
# P8 helium pressurant mass
R = 8.314462618
m_n2 = 22e5 * vu0 * 1e-6 * 0.0280134 / (R * T0)
m_he = 22e5 * vu0 * 1e-6 * 0.0040026 / (R * T0)
a["P8"] = {"m_n2_g": m_n2 * 1e3, "m_he_g": m_he * 1e3, "saving_g": (m_n2 - m_he) * 1e3}
# P9 load to reach 6 bar at depletion
vu_new = 6 / 22 * 560
vp_new = 560 - vu_new
mp_new = vp_new * 1.24 / 1e3
dv_new = 208 * g0 * math.log((12.0 + mp_new) / 12.0)
a["P9"] = {"v_ull_cm3": vu_new, "mp_kg": mp_new, "dv_mean": dv_new, "gain": dv_new - 66.884}
C.dump("ch13_problems", a)
print(json.dumps(a, indent=1))

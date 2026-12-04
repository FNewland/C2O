#!/usr/bin/env python3
"""S3 chapter 12 -- numerical answers to the end-of-chapter problems."""
from __future__ import annotations

import json
import math
from pathlib import Path

from ch12_duty_cycle import gen

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ans = {}
G, L = 45.67, 22.87
T_H = 94.488 / 60


def rec(k, v, note=""):
    ans[k] = v
    print(f"{k:10s} {v:12.4g}  {note}")


# P12.1 Phase A: 20 % system margin on the load; GSFC Phase A > 20 %
rec("P12.1a", L * 1.20, "W load with 20 % system margin")
rec("P12.1b", (G - L * 1.2) / G * 100, "% GSFC margin after the 20 % system margin")
# P12.2 two margin forms on the nominal budget
rec("P12.2a", (G - L) / G * 100, "% GSFC form (available - estimated)/available")
rec("P12.2b", (G - L) / L * 100, "% load-referenced form (available - estimated)/estimated")
# P12.3 add a 10 W continuous payload
rec("P12.3a", (G - L - 10) / G * 100, "% GSFC margin")
rec("P12.3b", (G - L - 10) * T_H, "Wh per orbit")
# P12.4 dawn-dusk orbit with the same hardware: beta -75 deg, no eclipse, EOL
g_dd, f_dd = gen(-75.0, 3.0)
rec("P12.4a", g_dd, "W orbit-average generation, beta -75 deg EOL")
rec("P12.4b", f_dd, "eclipse fraction")
# P12.5 imaging duty at BOL, worst beta, bottom-up increment
g_bol, _ = gen(-30.66, 0.0)
rec("P12.5", (g_bol / 1.1 - 22.9) / 24.1 * 100, "% design duty at BOL")
# P12.6 AOCS at 2 W nominal instead of 9 W
rec("P12.6a", L - 7.0, "W nominal load")
rec("P12.6b", (G - (L - 7.0)) / G * 100, "% GSFC margin")
# P12.7 passivation: OBC + RX for two passes of commanding, 2 h at 7.5 W
rec("P12.7", 7.5 * 2.0, "Wh")
# P12.8 manoeuvre once per day vs every orbit: daily-average increment
d_man = 25.83 - 22.87
rec("P12.8a", d_man, "W orbit-average increment on a manoeuvre orbit")
rec("P12.8b", d_man / 15.24, "W daily average, one manoeuvre per day")
# P12.9 commanding duty 0.25 -> 0.60 outside passes, LOW tier 5 W, pass duty 0.332
rec("P12.9", 5.0 * (0.60 - 0.25) * (1 - 0.332), "W added")
(OUT / "ch12_problems.json").write_text(json.dumps(ans, indent=1))
# auxiliary numbers quoted in the chapter text
rec("aux_cooler_over_rest", 3.440 / (0.381 + 0.197), "cooler increment / (FINE + payload increments)")
rec("aux_imaging_plus_preheat_W", 26.52 + 2.96, "W imaging orbit with a manoeuvre preheat")
g_s, l_s = 45.07, 22.86
sun_surplus = (g_s / (1 - 0.35756) - l_s) * (1 - 0.35756) * T_H
rec("aux_sunlit_surplus_Wh", sun_surplus, "Wh nominal sunlit surplus per orbit (simulator gen/load)")
rec("aux_eta_effect_Wh", 34.97 - 32.10, "Wh simple minus charge-efficiency balance")
rec("aux_eta_effect_pct", (34.97 - 32.10) / 34.97 * 100, "% of the simple margin")
rec("aux_string_share_gen", 8.02 / 45.67 * 100, "% of generation lost with one string")
rec("aux_string_share_area", 0.0543 / 0.438 * 100, "% of deployed cell area")
rec("aux_cos_beta", math.cos(math.radians(-30.66)), "cos(beta) worst")
rec("aux_G_minus_L", G - L, "W nominal surplus (closed-form generation)")
(OUT / "ch12_problems.json").write_text(json.dumps(ans, indent=1))

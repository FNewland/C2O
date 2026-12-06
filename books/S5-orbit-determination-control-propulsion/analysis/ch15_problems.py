#!/usr/bin/env python3
"""S5 Ch 15 -- answers to the chapter problems. Run: python3 -I ch15_problems.py"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402
import ch15_disposal as D  # noqa: E402
scd = D.scd
a = {}
a["P1"] = {str(h): D.dv_perigee(h) for h in (350.0, 390.0, 420.0)}
d = json.loads((HERE.parent / "ch15_disposal_out.json").read_text())
lives = [v["life_513x390"] for v in d["D2"].values()]
a["P2"] = {"min": min(lives), "max": max(lives)}
a["P3"] = {"eom": 2028.63, "deadline": 2028.63 + 5}
# P4 sail for 5 yr from 600 km: 4.0 kg 3U, body 0.03 m2, factor 0.5, weak cycle, start 2030.0
lo, hi = 0.0, 10.0
for _ in range(30):
    mid = 0.5 * (lo + hi)
    lt = scd.decay_lifetime_years(600.0, 2030.0, 4.0, 0.03 + 0.5 * mid, "weak")
    lo, hi = (lo, mid) if lt <= 5.0 else (mid, hi)
a["P4"] = {"sail_m2": hi, "life_no_sail": scd.decay_lifetime_years(600.0, 2030.0, 4.0, 0.03, "weak")}
a["P5"] = {"three": 0.95 * 0.99 ** 3, "six": 0.95 * 0.99 ** 6,
           "iodine_R_prop_min_Rp095": 0.90 / 0.95,
           "iodine_lambda_max_per_h_Rp095": d["D5"]["iodine"]["Rp_0.95"]["lambda_max_per_h"],
           "iodine_campaign_h": d["D5"]["iodine"]["campaign_h"]}
a["P6"] = {"former_E_J": d["D6"]["former"]["E_gas_after_depletion_J"],
           "iodine_residual_g": d["D6"]["iodine"]["residual_g"],
           "iodine_vapour_kPa_50C": d["D6"]["iodine"]["vapour_kPa_at_50C"]}
a["P7"] = {"ratio_F70_expmin": d["D2"]["msis_F70"]["life_513x390"] / d["D2"]["exp_min"]["life_513x390"]}
# P8 3U at 550 km: dv to 390 km perigee; sail for 5 yr weak cycle start 2030
a["P8"] = {"dv_550_390": D.dv_perigee(390.0, 550.0)}
lo, hi = 0.0, 10.0
for _ in range(30):
    mid = 0.5 * (lo + hi)
    lt = scd.decay_lifetime_years(550.0, 2030.0, 4.0, 0.03 + 0.5 * mid, "weak")
    lo, hi = (lo, mid) if lt <= 5.0 else (mid, hi)
a["P8"]["sail_m2"] = hi
a["P9"] = {"former_policy": 34.32 * 1.1, "former_weak_cycle": d["D3"]["msis_cycle_weak"]["dv"] * 1.1,
           "iodine_policy": d["D1"]["iodine"]["dv_arcs"] * 1.1,
           "iodine_weak_cycle": d["D3"]["msis_cycle_weak"]["dv_arcs"] * 1.1,
           "iodine_weak_cycle_arcs": d["D3"]["msis_cycle_weak"]["arcs"] * 1.1}
C.dump("ch15_problems", a)
print(json.dumps(a, indent=1))

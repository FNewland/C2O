#!/usr/bin/env python3
"""S5 Ch 16 -- answers to the chapter problems. Run: python3 -I ch16_problems.py"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402
a = {}
mdp = 24.755944032287864
a["P2"] = {"proof": 1.25 * mdp, "burst": 1.5 * mdp, "line_proof": 1.5 * mdp, "line_burst": 4.0 * mdp}
loss = 1e-10 * 2 * C.YEAR_S   # kg, 1e-4 mg/s over 2 years
a["P3"] = {"loss_g": loss * 1e3, "dv_cost": 208 * C.G0 * math.log((12.0 + 0.4) / (12.0 + 0.4 - loss)) }
a["P4"] = {"three": 1e-3 ** 3, "two": 1e-3 ** 2}
a["P5"] = {"water_kg": 322.58 * 0.998 / 1e3, "diff_g": 400 - 322.58 * 0.998}
mp = 0.400 - 0.14515
a["P6_former"] = {"t_empty_h": mp / 20e-6 / 3600}
p = json.loads((HERE.parent / "ch16_pressure_levels_out.json").read_text())
a["P7_former"] = {"t_detect_min": p["P4"]["BOL"]["t_detect_min"]}
# iodine baseline problems
b = json.loads((HERE.parent / "ch10_budget_out.json").read_text())["iodine"]
cyc = b["cycles"]
a["P3_iodine"] = {"extra_loss_g": cyc * 600 * 0.07e-6 * 1e3}          # heater left on 10 min per arc at 0.07 mg/s
T_orb_min = 86400 / 15.24 / 60
a["P5_iodine"] = {"cycles": 1.5 * cyc, "days_at_flight_cadence": 1.5 * cyc * T_orb_min / 1440,
                  "fire_h": 1.5 * cyc * 20 / 60, "vs_qual_h": 120.0, "vs_qual_cycles": 109}
disp_h = b["per_manoeuvre"]["End-of-life disposal 513 -> 390 km perigee"]["fire_h"]
a["P6_iodine"] = {"filament_B_h": disp_h, "frac_of_3600h": disp_h / 3600}
e = json.loads((HERE.parent / "ch14_problems_out.json").read_text())
a["P7_iodine"] = {"warmup_m5C_s": e["P11"]["t_m5C_s"], "warmup_15C_s": e["P11"]["t_15C_s"]}
a["P4_iodine_series"] = {"three": 1e-3 ** 3, "two": 1e-3 ** 2}
C.dump("ch16_problems", a)
print(json.dumps(a, indent=1))

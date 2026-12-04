#!/usr/bin/env python3
"""S3 chapter 11 -- numerical answers to the end-of-chapter problems."""
from __future__ import annotations

import json
import math
from pathlib import Path

from ch11_ladder import soc_loaded

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ans = {}


def rec(k, v, note=""):
    ans[k] = v
    print(f"{k:10s} {v:12.4g}  {note}")


# P11.2 hysteresis width in SoC
rec("P11.2", 0.5 / 9.6 * 100, "% SoC for 0.5 V")
# P11.3 UV flag on the loaded bus, cold battery R0 doubled to 0.64 ohm [ASSUMPTION], 22.9 W
rec("P11.3a", soc_loaded(28.4, 22.9, 0.64), "% SoC, 0.64 ohm")
rec("P11.3b", soc_loaded(28.4, 22.9, 0.32), "% SoC, 0.32 ohm")
# P11.4 soft short 80 W: time 90 % -> UV (from ch10_battery_fault)
bf = json.loads((OUT / "ch10_battery_fault.json").read_text())
rec("P11.4", bf["t_to_UV_from_90_h"] * 60, "min, orbit-average generation")
# P11.5 -Y body panel lost: K_EOL x 0.030 x |sin beta| x (1 - f)
b, f = math.radians(-30.66), 0.35756
loss = 267.1846 * 0.030 * abs(math.sin(b)) * (1 - f)
rec("P11.5a", loss, "W orbit-average loss")
rec("P11.5b", 45.67 - loss - 22.9, "W remaining margin")
# P11.6 string group B: orbit-average expected power and its fraction after one wing string lost
A_w = 0.120 * math.cos(b) * (1 - f)
A_my = 0.030 * abs(math.sin(b)) * (1 - f)
phs = math.pi * (1 - f)
A_mx = 0.060 * math.cos(b) * (1 - math.cos(phs)) / (2 * math.pi)
grpB = 267.1846 * (A_w + A_my + A_mx)
s_loss = 267.1846 * 18 * 30.18e-4 * math.cos(b) * (1 - f)
rec("P11.6a", grpB, "W group B orbit average")
rec("P11.6b", (grpB - s_loss) / grpB * 100, "% yield after one wing string lost")
# P11.7 7S ladder (7/8 scaling)
for name, v in (("uv", 28.4), ("eps_safe", 27.7), ("aocs_safe", 26.1), ("cascade", 25.9)):
    rec(f"P11.7_{name}", v * 7 / 8, "V")
# P11.8 time to EMG-002 with arrays lost, from the UV flag, survival loads
sm = json.loads((OUT / "ch11_safe_mode.json").read_text())
rec("P11.8a", sm["no_array_hours_45.8_to_10_survival_warm"], "h warm")
rec("P11.8b", sm["no_array_hours_45.8_to_10_survival_cold"], "h cold")
(OUT / "ch11_problems.json").write_text(json.dumps(ans, indent=1))
# auxiliary numbers quoted in the chapter text
rec("aux_shed_spread_V", 28.4 - 26.1, "V spread of the per-line levels")
rec("aux_shed_spread_soc", (28.4 - 26.1) / 9.6 * 100, "% SoC")
rec("aux_simfail_exact_soc", (8 * 3.7 - 24.0) / 9.6 * 100, "% SoC where 1/8 OCV = 3.7 V")
rec("aux_inst_charge_W", 0.94 * (71.09 - 12.96), "W instantaneous stored power, survival, nominal attitude")
rec("aux_20pts_h", 20.0 / (0.94 * (71.09 - 12.96)), "h to add 20 points")
rec("aux_cap7_over_ecl", 87.5 / (22.9 * 34.9423 / 60), "ratio 7S capacity to eclipse energy")
rec("aux_load_diff_nominal_vs_string", 22.86 - 20.72, "W nominal profile minus string-run load")
(OUT / "ch11_problems.json").write_text(json.dumps(ans, indent=1))

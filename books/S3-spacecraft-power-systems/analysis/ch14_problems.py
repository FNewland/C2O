#!/usr/bin/env python3
"""S3 ch. 14 -- answers to the chapter's problems. Outputs out/ch14_problems.json."""
from __future__ import annotations

import json
import math
from pathlib import Path

from scipy.stats import norm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
acc = json.loads((OUT / "ch14_acceptance.json").read_text())
ans = {}


def rec(k, v, unit=""):
    ans[k] = {"value": float(v), "unit": unit}
    print(f"{k:<36s} {v:.5g} {unit}")


# 14.1 spectral mismatch
rec("p1_Isc_corr_A", 0.500 / 1.02, "A"); rec("p1_err_pct", 2.0, "%")
# 14.2 calibration budget with a class-B non-uniformity of 2 %
terms = [1.0, 0.7, 2.0, 0.2, 0.2, 0.3]
u = math.sqrt(sum(t * t for t in terms))
rec("p2_u_pct", u, "%"); rec("p2_U_k2_pct", 2 * u, "%")
# 14.3 lot statistics
mean, sig = 3.52, 0.012 * 3.52
cmin = acc["cell_capacity_min_2p5V_Ah"]["value"]
rec("p3_frac_above_min", 1 - norm.cdf((cmin - mean) / sig), "")
f_band = 2 * norm.cdf(0.015 / 0.012) - 1
rec("p3_frac_in_band", f_band, ""); rec("p3_cells_to_screen", math.ceil(8 / f_band), "")
# 14.5 protection test energy
rec("p5_trip_energy_J", 2.5 * 33.4 * 0.05, "J")
steps = [0.1 * k for k in range(1, 26)]
rec("p5_staircase_energy_Wh", sum(i * 33.4 * 1.0 for i in steps) / 3600, "Wh")
# 14.6 DITL with a stuck SADA at the worst seize angle (N5.34 11.95 W)
rec("p6_deficit_W", 22.9 - 11.95, "W")
rec("p6_hours_90_to_UV", 100 * (0.90 - 0.458) / (22.9 - 11.95), "h")
# 14.7 COM-001 sun-pointing prediction
rec("p7_sun_point_BOL_W", 0.300 * 291.21, "W"); rec("p7_sun_point_EOL_W", 0.300 * 267.18, "W")
rec("p7_peak_EOL_W", 88.1 * 0.9175, "W", )
# 14.8 sensitivity to dVoc/dT -6.2 vs -6.0 mV/K for an 18-cell string
rec("p8_dV_25_to_28_mV", 18 * 0.2 * 3, "mV")
rec("p8_dV_28_to_65_mV", 18 * 0.2 * 37, "mV"); rec("p8_rel_pct", 100 * 18 * 0.2e-3 * 37 / 37.30, "%")
rec("p8_share_of_headroom_pct", 100 * 18 * 0.2e-3 * 37 / 0.91, "%")  # ch05 N5.8 headroom 0.91 V
(OUT / "ch14_problems.json").write_text(json.dumps(ans, indent=1))

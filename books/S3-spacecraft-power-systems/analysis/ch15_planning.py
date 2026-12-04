#!/usr/bin/env python3
"""S3 ch. 15 -- WE15.3 planner constraints from the design analysis, passivation numbers,
and the chapter's problem answers.

(a) End-of-eclipse state-of-charge floor for the mission planner:
    floor = SoC at which the loaded bus reaches the 28.4 V UV flag (linear OCV, R0 0.32 ohm,
            22.9 W)  + OCV-curve uncertainty (6.0 points, the largest linear-vs-anchored
            difference of ch06, N6.15)  + one further eclipse at the warm survival load
            (12.14 W, N11.10) over the longest eclipse (34.94 min).
    Checked against the simulator's continuous-imaging run (orbit minima, EOL worst beta).
(b) Sustainable imaging duty as a function of the measured array constant (WE12.5 formula,
    bottom-up increment 24.1 W, ratio 1.10), with the WE15.1 measured/closed ratio.
(c) Passivation after EOL-001 step 5 (charge path open): discharge time from 70 % SoC with
    the transmitters on (12.5 W) and off (7.5 W), and the energy left below the 24.0 V
    bottom of the bus window on the anchored OCV curve.
Outputs: out/ch15_planning.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


T_ECL_MAX = 0.36977 * 94.488          # min, longest eclipse (H1.7, N7.1 34.94 min)
UV, R0, P_NOM, P_SURV = 28.4, 0.32, 22.9, 12.14
# (a) floor
i_uv = brentq(lambda i: (UV) * i - P_NOM, 0.01, 5)          # current at the flag (terminal 28.4 V)
ocv_uv = UV + i_uv * R0
soc_uv_loaded = (ocv_uv - 24.0) / 9.6
rec("I_at_UV_A", i_uv, "A"); rec("OCV_at_UV_loaded_V", ocv_uv, "V")
rec("SoC_UV_loaded_pct", 100 * soc_uv_loaded, "%")
ocv_err = 6.0
e_surv = P_SURV * T_ECL_MAX / 60
rec("eclipse_min", T_ECL_MAX, "min"); rec("survival_eclipse_Wh", e_surv, "Wh")
floor = 100 * soc_uv_loaded + ocv_err + e_surv
rec("floor_BOL_pct", floor, "%"); rec("floor_BOL_rounded_pct", math.ceil(floor), "%")
floor_eol = 100 * soc_uv_loaded + ocv_err + 100 * e_surv / 80.0
rec("floor_EOL_fade20_pct", floor_eol, "%", "survival eclipse on 80 Wh")
rec("floor_minus_COM001_pct", math.ceil(floor) - 50, "points", "COM-001 step 6: end-of-eclipse SoC > 50 %")
rec("COM001_margin_over_UV_pts", 50 - 45.8, "points", "open-circuit flag 45.8 % (H7.4)")
rec("nominal_min_over_floor_pts", 86.86 - math.ceil(floor), "points", "N11.5")
max_ecl_load = (100 - math.ceil(floor)) / 100 * 100 / (T_ECL_MAX / 60)
rec("max_single_eclipse_load_from_full_W", max_ecl_load, "W", "peak bus 62.0 W (ch01)")
pb = json.loads((OUT / "ch12_power_budget_eol.json").read_text())
ic = next(r for r in pb["results"]["worst-beta (day 345, β=-31.2°)"] if r["profile"] == "imaging_continuous")
mins = ic["orbit_mins"]
n_ok = next(k for k, m in enumerate(mins) if m < math.ceil(floor))
rec("imaging_continuous_orbits_above_floor", n_ok, "orbits", "simulator, from 90 %")

# (b) imaging duty vs array constant
ratio_meas = 0.9876
for lab, K in (("BOL", g.K_BOL), ("EOL", g.K_EOL), ("5yr", g.K_BOL * 0.8625)):
    G = g.gen_closed(-30.66, 0.35756, K)["total"] * ratio_meas
    d = (G / 1.10 - P_NOM) / 24.1
    rec(f"gen_{lab}_measured_basis_W", G, "W"); rec(f"duty_{lab}_pct", 100 * d, "%")

# (c) passivation
oc = json.loads((OUT / "ch06_ocv_compare.json").read_text())["numbers"]
A_, B_, SG = oc["ocv_a"]["value"], oc["ocv_b"]["value"], oc["ocv_sigma"]["value"]
ocv = lambda s: 8 * (4.2 - A_ * (1 - s) - B_ * (math.exp(-s / SG) - math.exp(-1 / SG)))
s24 = brentq(lambda s: ocv(s) - 24.0, 0.0, 1.0)
ss = np.linspace(0, s24, 2001)
e_below = np.trapezoid([ocv(x) for x in ss], ss) * (100 / 28.8)
rec("anchored_soc_at_24V_pct", 100 * s24, "%"); rec("energy_below_24V_Wh", e_below, "Wh")
for lab, P in (("tx_on", 12.5), ("tx_off", 7.5)):
    rec(f"passivation_hours_{lab}", 70.0 / P, "h", "70 Wh from 70 % on the linear (energy) model")

# problems
rec("p15_3_apparent_rate_pct_per_yr", 100 * ((45.043 - 47.000) / 47.000) / (255 / 365.25), "%/yr",
    "raw generation, day 90 to day 345 of the simulator year")
rec("p15_6_gen_implied_W", P_NOM + 0.7 * 35.9 / (94.488 / 60), "W")
rec("p15_6_K_ratio", (P_NOM + 0.7 * 35.9 / (94.488 / 60)) / 45.67, "")
kb = json.loads((OUT / "ch13_k_budget.json").read_text())
rec("p15_6_z", ((P_NOM + 0.7 * 35.9 / (94.488 / 60)) / 45.67 - 1) / (kb["rss_EOL_pct"]["value"] / 100), "sigma")

cap = json.loads((OUT / "ch15_capacity_estimation.json").read_text())["numbers"]
ctrue = cap["C_true_Ah"]["value"]
rec("p15_2_reported_capacity_Ah", ctrue * (1 + cap["A_cold_error_pct"]["value"] / 100), "Ah")
rec("noise_ratio_A_over_B", cap["A_single_sd_pct"]["value"] / cap["B_sd_pct"]["value"], "")
rec("swing_ratio_B_over_A", cap["B_true_dSoC_pct"]["value"] / cap["A_true_swing_pct"]["value"], "")
trd = json.loads((OUT / "ch15_trending.json").read_text())["numbers"]
rec("eol_gain_if_fitted_rate", trd["projected_age_3yr"]["value"] / g.AGE_EOL - 1, "", "fitted 1-yr rate vs config age factor")
rec("planner_minus_measured_duty_pts", 77 - out["duty_EOL_pct"]["value"], "points")
(OUT / "ch15_planning.json").write_text(json.dumps(out, indent=1))
(OUT / "ch15_planning.log").write_text("\n".join(lines) + "\n")

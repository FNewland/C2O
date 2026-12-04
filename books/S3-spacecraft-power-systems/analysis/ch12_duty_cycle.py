#!/usr/bin/env python3
"""S3 chapter 12, WE12.2 -- sustainable imaging duty cycle against beta and age.

Duty d at which the orbit-average budget closes with a margin ratio r:
    G(beta, age) = r (L_nom + d dP)   =>   d = (G/r - L_nom)/dP
G: closed-form orbit-average generation of 00_baseline_check.py (nominal
attitude, SADA tracking, cylindrical shadow), K = K_BOL x age factor,
age factor 1 - 0.0275 t (eps.yaml linear law).
L_nom 22.9 W (H4.3). Imaging increment dP: bottom-up 24.1 W (payload
+3.1, FPA cooler 15, AOCS FINE - NOMINAL +6) or the simulator's 23.24 W
(power_budget worst beta, continuous - nominal).
r = 1.0 (break-even) and 1.10 (power_budget CI gate; planner warning).
Orbit: a = 6871.93 km, h = 493.79 km above R_eq (00_baseline H1).
Also: the duty limits from illumination (sunlit fraction) and from the
thermal limit of 32 % (manual 01_eps.md / 03_tcs.md).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

A_KM, H_KM = 6871.927, 493.790
K_BOL = 291.2094
AW, PX, MX, PY, MY, PZ = 0.240, 0.060, 0.060, 0.030, 0.030, 0.018
L_NOM = 22.9
DP_BU, DP_SIM = 24.1, 23.24


def f_ecl(beta):
    c = math.sqrt(H_KM ** 2 + 2 * 6378.137 * H_KM) / (A_KM * math.cos(beta))
    return 0.0 if c >= 1 else math.acos(c) / math.pi


def gen(beta_deg, age_years):
    b = math.radians(beta_deg)
    f = f_ecl(b)
    K = K_BOL * (1 - 0.0275 * age_years)
    phs = math.pi * (1 - f)
    cb, sb = math.cos(b), math.sin(b)
    wings = AW * cb * (1 - f)
    side = (PY if sb > 0 else MY) * abs(sb) * (1 - f)
    zen = PZ * cb * (2 * math.sin(min(phs, math.pi / 2))) / (2 * math.pi)
    rw = (PX + MX) * cb * (1 - math.cos(phs)) / (2 * math.pi)
    return K * (wings + side + zen + rw), f


def duty(g, r, dp):
    return max(0.0, min(1.0, (g / r - L_NOM) / dp))


def main():
    res = {}
    for name, b in (("worst_beta", -30.66), ("longest_eclipse", -20.62)):
        g, f = gen(b, 3.0)
        res[name] = {"gen_W": g, "f": f, "sunlit_fraction": 1 - f}
        for dpn, dp in (("bottom_up", DP_BU), ("sim", DP_SIM)):
            res[name][f"breakeven_{dpn}"] = (g - L_NOM) / dp
            res[name][f"design_{dpn}"] = (g / 1.1 - L_NOM) / dp
    curves = {"beta": list(np.linspace(-32, -20, 49))}
    for age in (0.0, 1.5, 3.0, 5.0):
        curves[f"age_{age}"] = [duty(gen(b, age)[0], 1.1, DP_BU) for b in curves["beta"]]
        curves[f"age_{age}_be"] = [duty(gen(b, age)[0], 1.0, DP_BU) for b in curves["beta"]]
    g5, _ = gen(-30.66, 5.0)
    res["age5_worst"] = {"gen_W": g5, "design_bottom_up": (g5 / 1.1 - L_NOM) / DP_BU,
                         "margin_ratio_nominal": g5 / L_NOM}
    res["thermal_limit"] = 0.32
    (OUT / "ch12_duty.json").write_text(json.dumps({"summary": res, "curves": curves}, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""S5 Ch 15 -- what-if drag sail on EOSAT-1 [EXTENSION X7] and the CanX-7 benchmark.

S1  EOSAT-1 at end of mission (12.0 kg dry + 0.25 kg sail, 0.070 m2 configured body area)
    with a 2.0 m2 sail deployed at 513 km: lifetime for effective-area factors 0.38
    (spacecdf-common CanX-7 calibration), 0.5 (random tumbling flat plate) and 1.0
    (held broadside), under exp mean / exp min / NRLMSIS cycle nominal and weak / F10.7 70.
S2  Sail area needed for 5 years in the weak-cycle and F10.7 = 70 cases (factor 0.5).
S3  Lifetime against sail area (figure data).
S4  CanX-7 benchmark ([SST-SOA-13]): 3.6 kg, ~4 m2, ~700 km, deployed May 2017, re-entry
    April 2022 (4.9 yr). Circular decay with NRLMSIS global-mean density and the cycle
    24/25 F10.7 of spacecdf-common, factors 0.38 and 0.5, start altitudes 690/700/710 km.

Run: python3 -I ch15_sail_sizing.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402
import ch05_lifetime as L  # noqa: E402
scd = L.scd

T_EOM = 2026.633812457221 + 2.0
M = 12.0 + 0.25
A_BODY = 0.070
CD = 2.2


def life(h0, area, case):
    B = M / (CD * area)
    if case == "exp_mean":
        return L.life_circular(h0, B, lambda h, t: L.rho_exp(h, 1.0), stop_km=150.0)
    if case == "exp_min":
        return L.life_circular(h0, B, lambda h, t: L.rho_exp(h, L.MIN_SCALE), stop_km=150.0)
    if case == "F70":
        return L.life_circular(h0, B, lambda h, t: scd.density_kg_m3(h, 70.0), stop_km=150.0)
    scen = case.split("_")[1]
    return scd.decay_lifetime_years(h0, T_EOM, M, area, scen)


def main():
    out = {"inputs": {"m": M, "A_body": A_BODY, "sail": 2.0}}
    cases = ("exp_mean", "exp_min", "cycle_nominal", "cycle_weak", "F70")
    s1 = {}
    for fac in (0.38, 0.5, 1.0):
        area = A_BODY + fac * 2.0
        s1[str(fac)] = {"A_eff": area, "B": M / (CD * area), **{c: life(513.0, area, c) for c in cases}}
    s1["no_sail"] = {c: life(513.0, A_BODY, c) for c in ("exp_mean", "exp_min", "cycle_nominal", "cycle_weak")}
    out["S1"] = s1
    s2 = {}
    for c in ("cycle_weak", "F70", "exp_min"):
        lo, hi = 0.0, 4.0
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            lt = life(513.0, A_BODY + 0.5 * mid, c)
            lo, hi = (lo, mid) if lt <= 5.0 else (mid, hi)
        s2[c] = {"sail_m2_factor0p5": hi}
    out["S2"] = s2
    areas = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0]
    out["S3"] = {"areas": areas, **{c: [life(513.0, A_BODY + 0.5 * a, c) for a in areas]
                                     for c in ("exp_mean", "exp_min", "cycle_weak", "F70")}}
    # S4 CanX-7
    t_dep = 2017 + 4.5 / 12.0
    t_re = 2022 + 3.5 / 12.0
    obs = t_re - t_dep
    s4 = {"observed_yr": obs, "f107_at_deploy": scd.f107_at(t_dep), "f107_2019_9": scd.f107_at(2019.9)}
    for fac in (0.38, 0.5):
        for h0 in (690.0, 700.0, 710.0):
            area = fac * 4.0 + 0.05
            s4[f"f{fac}_h{int(h0)}"] = scd.decay_lifetime_years(h0, t_dep, 3.6, area, "nominal")
    out["S4"] = s4
    C.dump("ch15_sail_sizing", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

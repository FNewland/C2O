#!/usr/bin/env python3
"""S3 chapter 11, WE11.3 -- safe-mode and survival energy balance, recovery time.

Per-orbit energy balance with the charge efficiency applied to the stored
sunlit surplus:
    dE = eta_c (P_sun - P_load) t_sun - P_load t_ecl         (P_sun > P_load)
Inputs:
  period 94.488 min, eclipse fraction 0.35756 at worst-generation beta
  (00_baseline H1); K_EOL 267.18 W/m2, K_BOL 291.21 W/m2 (H2); eta_c 0.94
  (eps.yaml); cell areas (eps.yaml): body 0.198 m2, wings 2 x 0.120 m2,
  +X 0.060 m2.
  Attitudes: COARSE_SUN points +X at the Sun (aocs.yaml coarse_sun_mag
  comment); a tracking SADA then puts the wings normal to the Sun.
  Tumbling: Cauchy mean projection, 1/4 of the one-sided cell area
  (eps_basic TUMBLING_PROJECTION_FACTOR 0.25).
  Loads: OBC 6, RX 1.5 (eps.yaml), AOCS COARSE_SUN 4 W (aocs.yaml), TX off
  (stage-3 survival), battery heater on thermostat: simulator orbit average
  0.64 W (power_budget, longest eclipse quiescent) or a cold bound of 50 %
  of 8 W [ASSUMPTION, as O1 problem 17.3]; EPS safe in nominal attitude
  sheds payload and cooler only (eps_basic, n_shed = 2).
Recovery thresholds: 10 % (EMG-002 entry), 30 % (EMG-002 no-restore floor),
51.0 % (auto-restore at 28.9 V), 90 %.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

T_H = 94.488 / 60
F = 0.35756
T_SUN, T_ECL = (1 - F) * T_H, F * T_H
K_EOL, K_BOL = 267.1846, 291.2094
ETA = 0.94
CAP = 100.0
A_BODY, A_WINGS, A_PX = 0.198, 0.240, 0.060
GEN_NOM_EOL = 45.67      # H3.2 numeric, orbit average


def per_orbit(p_sun, p_load):
    if p_sun >= p_load:
        return ETA * (p_sun - p_load) * T_SUN - p_load * T_ECL
    return -(p_load - p_sun) * T_SUN - p_load * T_ECL


def main():
    loads = {
        "survival_warm": 6 + 1.5 + 4 + 0.64,
        "survival_cold": 6 + 1.5 + 4 + 4.0,
        "eps_safe_nominal_att": 22.9 - 2.4,
    }
    gens = {   # sunlit power, W
        "sun_point_wings_EOL": K_EOL * (A_WINGS + A_PX),
        "tumble_wings_EOL": K_EOL * 0.25 * (A_BODY + A_WINGS),
        "sun_point_stowed_BOL": K_BOL * A_PX,
        "tumble_stowed_BOL": K_BOL * 0.25 * A_BODY,
        "nominal_att_EOL": GEN_NOM_EOL / (1 - F),
    }
    res = {"loads_W": loads, "gen_sunlit_W": gens,
           "gen_orbit_avg_W": {k: v * (1 - F) for k, v in gens.items()}, "cases": []}
    for g in gens:
        for l in loads:
            de = per_orbit(gens[g], loads[l])
            row = {"gen": g, "load": l, "dE_Wh_per_orbit": de}
            if de > 0:
                for a, b in ((10, 30), (10, 51.04), (10, 90)):
                    n = (b - a) / 100 * CAP / de
                    row[f"orbits_{a}_to_{b}"] = n
                    row[f"hours_{a}_to_{b}"] = n * T_H
            else:
                row["hours_from_45.8_to_10"] = (45.8 - 10) / 100 * CAP / (-de / T_H)
            res["cases"].append(row)
    # time to EMG-002 with all arrays lost, from the UV flag (45.8 %) and from 90 %
    for l in ("survival_warm", "survival_cold"):
        res[f"no_array_hours_45.8_to_10_{l}"] = (45.8 - 10) / loads[l]
        res[f"no_array_hours_90_to_10_{l}"] = (90 - 10) / loads[l]
    (OUT / "ch11_safe_mode.json").write_text(json.dumps(res, indent=1))
    print("loads", {k: round(v, 2) for k, v in loads.items()})
    print("gen sunlit", {k: round(v, 2) for k, v in gens.items()})
    print("gen orbit avg", {k: round(v, 2) for k, v in res["gen_orbit_avg_W"].items()})
    for r in res["cases"]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    for k, v in res.items():
        if k.startswith("no_array"):
            print(k, round(v, 2))


if __name__ == "__main__":
    main()

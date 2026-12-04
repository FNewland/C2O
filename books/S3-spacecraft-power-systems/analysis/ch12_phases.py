#!/usr/bin/env python3
"""S3 chapter 12, WE12.3 and the phase table -- per-orbit energy balance by
mission phase, and the LEOP battery clock.

Per-orbit balance with charge efficiency on the stored surplus (sunlit
generation taken flat at its sunlit average, P_sun = P_avg / (1 - f)):
    dE = 0.94 (P_sun - P_load) t_sun - P_load t_ecl   if P_sun > P_load
The simple budget form (P_avg - P_load) T is printed alongside.

Period 94.488 min; eclipse fraction 0.35756 (worst-generation beta) or
0.36981 (longest eclipse) from 00_baseline.
Generation (orbit average):
  LEOP stowed, tumbling: K_BOL x 0.25 x 0.198 m2 x (1 - f)
  LEOP stowed, +X Sun-pointing (COARSE_SUN without wheels, LEOP-005):
     K_BOL x 0.060 m2 x (1 - f)
  LEOP deployed, +X Sun-pointing, wings tracking: K_BOL x 0.300 m2 x (1 - f)
  Commissioning (BOL, nominal attitude): power_budget --bol worst beta
  Routine, imaging, manoeuvre (EOL): power_budget EOL worst beta
  Safe (EOL, +X Sun-pointing, wings tracking): K_EOL x 0.300 m2 x (1 - f)
Loads:
  LEOP before AOCS: OBC 6 + RX 1.5 + AOCS DETUMBLE 4 W + TX auto-hold on
  passes (5 W x pass duty 0.332, power_budget contact analysis) = 13.16 W;
  battery heater idle (battery starts at 15 C, simulation.yaml; thermostat
  ON at 5 C).  Commissioning: nominal_imaging --bol.  Safe: survival_warm
  of ch11_safe_mode (12.14 W).
LEOP clock: from 90 % SoC (simulation.yaml eps.initial) to the LEOP-002
abort threshold 50 % (O1 ch. 14), per-orbit balance.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

T_H = 94.488 / 60
F = 0.35756
K_BOL, K_EOL = 291.2094, 267.1846
ETA = 0.94
LEOP_LOAD = 6 + 1.5 + 4 + 5 * 0.332


def balance(p_avg, p_load, f=F):
    t_sun, t_ecl = (1 - f) * T_H, f * T_H
    p_sun = p_avg / (1 - f)
    if p_sun > p_load:
        de = ETA * (p_sun - p_load) * t_sun - p_load * t_ecl
    else:
        de = -(p_load - p_sun) * t_sun - p_load * t_ecl
    return de, (p_avg - p_load) * T_H


def main():
    eol = json.loads((OUT / "ch12_power_budget_eol.json").read_text())
    bol = json.loads((OUT / "ch12_power_budget_bol.json").read_text())
    e = {r["profile"]: r for r in eol["results"][next(iter(eol["results"]))]}
    b = {r["profile"]: r for r in bol["results"][next(iter(bol["results"]))]}
    phases = [
        ("LEOP, stowed, tumbling", K_BOL * 0.25 * 0.198 * (1 - F), LEOP_LOAD),
        ("LEOP, stowed, +X to Sun", K_BOL * 0.060 * (1 - F), LEOP_LOAD),
        ("LEOP, wings deployed, Sun-pointing", K_BOL * 0.300 * (1 - F), LEOP_LOAD),
        ("Commissioning (BOL, imaging tests)", b["nominal_imaging"]["gen_avg_w"], b["nominal_imaging"]["load_avg_w"]),
        ("Routine, nominal (EOL)", e["nominal"]["gen_avg_w"], e["nominal"]["load_avg_w"]),
        ("Routine, three captures (EOL)", e["nominal_imaging"]["gen_avg_w"], e["nominal_imaging"]["load_avg_w"]),
        ("Manoeuvre orbit (EOL)", e["manoeuvre"]["gen_avg_w"], e["manoeuvre"]["load_avg_w"]),
        ("Continuous imaging (EOL)", e["imaging_continuous"]["gen_avg_w"], e["imaging_continuous"]["load_avg_w"]),
        ("Safe, Sun-pointing (EOL)", K_EOL * 0.300 * (1 - F), 6 + 1.5 + 4 + 0.64),
    ]
    rows = []
    for name, g, l in phases:
        de, simple = balance(g, l)
        rows.append({"phase": name, "gen_W": g, "load_W": l, "dE_Wh": de, "simple_Wh": simple})
    res = {"rows": rows, "leop_load_W": LEOP_LOAD}
    # LEOP clock 90 -> 50 %
    for r in rows[:2]:
        if r["dE_Wh"] < 0:
            n = 40.0 / -r["dE_Wh"]
            r["orbits_90_to_50"] = n
            r["hours_90_to_50"] = n * T_H
    res["hours_90_to_50_no_generation"] = 40.0 / LEOP_LOAD
    (OUT / "ch12_phases.json").write_text(json.dumps(res, indent=1))
    print(f"LEOP load {LEOP_LOAD:.2f} W")
    for r in rows:
        extra = (f"  90->50 %: {r['orbits_90_to_50']:.1f} orbits, {r['hours_90_to_50']:.1f} h"
                 if "orbits_90_to_50" in r else "")
        print(f"{r['phase']:38s} gen {r['gen_W']:6.2f} load {r['load_W']:6.2f} dE {r['dE_Wh']:7.2f} Wh "
              f"(simple {r['simple_Wh']:7.2f}){extra}")
    print(f"no generation: 90->50 % in {res['hours_90_to_50_no_generation']:.2f} h")


if __name__ == "__main__":
    main()

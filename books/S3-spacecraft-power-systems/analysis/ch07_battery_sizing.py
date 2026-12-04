#!/usr/bin/env python3
"""S3 ch. 7 -- is 100 Wh the right battery for EOSAT-1? (WE7.1, Fig. 7.1)

Four sizing cases, each giving the minimum nameplate energy:
  A  eclipse energy against the manual's 35 % DoD limit (manual 01_eps.md 2.2)
  B  cycle life: allowable NMC DoD for 3 years (ch06_cycle_life) with and without
     20 % capacity fade at EOL [ASSUMPTION: 20 % fade, the conventional EOL]
  C  safe-mode eclipse with a cold battery: OBC 6 + RX 1.5 + AOCS COARSE_SUN 4
     + battery heater 8 W on for the whole eclipse, against the 35 % DoD limit
  D  LEOP before wing deployment: tumbling body-only generation (Cauchy 1/4 of
     the cell area, BOL), LEOP load, from the simulator's 90 % initial SoC down to
     O1's 50 % LEOP abort rule within a stated time to deployment
Plus the energy the battery must hold for one orbit with no generation at
the safe-mode load (arrays lost, CTG-024 class event), and the 87 Wh window.
"""
from __future__ import annotations

import json
import math

import yaml

import ch05_orbit_power as op

HERE = op.HERE
base = op.base
cl = json.loads((HERE / "out" / "ch06_cycle_life.json").read_text())
aocs = yaml.safe_load((op.REPO / "sim/configs/eosat1/subsystems/aocs.yaml").read_text())["control"]["modes"]
simc = yaml.safe_load((op.REPO / "sim/configs/eosat1/simulation.yaml").read_text())["eps"]
T_H = op.T_MIN / 60
f_max = op.F_ECL
t_ecl_h = f_max * T_H
E_ECL = base["H5.eclipse_energy_Wh"]["value"]
DOD_MAX = 0.35
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<40s} {v:>9.4g} {unit:<5s} {note}")


rec("t_ecl_max_min", t_ecl_h * 60, "min")
# A
rec("A_E_req_Wh", E_ECL / DOD_MAX, "Wh", f"{E_ECL:.2f} Wh / 0.35")
# B
d3 = cl["dod_allow_NMC_3yr"]["value"]
rec("B_dod_allow", d3, "")
rec("B_E_req_Wh", E_ECL / d3, "Wh")
rec("B_E_req_fade20_Wh", E_ECL / d3 / 0.8, "Wh")
# C safe-mode eclipse, cold battery
P_safe = 6.0 + 1.5 + aocs["COARSE_SUN"]["power_w"]
P_safe_cold = P_safe + 8.0
rec("C_P_safe_W", P_safe, "W", "OBC 6 + RX 1.5 + AOCS COARSE_SUN 4")
rec("C_P_safe_cold_W", P_safe_cold, "W", "+ battery heater 8 W continuously")
E_c = P_safe_cold * t_ecl_h
rec("C_E_ecl_Wh", E_c, "Wh")
rec("C_E_req_Wh", E_c / DOD_MAX, "Wh")
# D LEOP, tumbling, body only
A_body = sum(op.sp[k] for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2", "pz_area_m2"))
for nm, (b, f) in op.CASES.items():
    g = A_body / 4 * op.K_BOL * (1 - f)
    rec(f"D_gen_tumble_{nm}_W", g, "W", "Cauchy 1/4, BOL, no cos(beta)")
    rec(f"D_gen_tumble_sim_{nm}_W", g * math.cos(math.radians(b)), "W", "simulator law with cos(beta)")
g_t = A_body / 4 * op.K_BOL * (1 - f_max)          # longest eclipse is the worst for a tumbling body
rec("D_A_body_m2", A_body, "m2")
leop_loads = {"unswitchable_only": 7.5, "detumble": 7.5 + aocs["DETUMBLE"]["power_w"],
              "detumble_heater50": 7.5 + aocs["DETUMBLE"]["power_w"] + 0.5 * 8.0}
soc0 = simc["initial"]["soc_pct"] / 100
E_avail = (soc0 - 0.50) * 100.0
rec("D_E_avail_to_50pct_Wh", E_avail, "Wh", "90 % -> 50 % of 100 Wh")
for k, P in leop_loads.items():
    net = g_t - P
    rec(f"D_net_{k}_W", net, "W", f"load {P} W")
    if net < 0:
        rec(f"D_hours_to_50pct_{k}", E_avail / -net, "h")
        rec(f"D_E_24h_{k}_Wh", -net * 24, "Wh", "deficit over 24 h before deployment")
rec("D_E_req_24h_detumble_Wh", -(g_t - leop_loads["detumble"]) * 24 / (soc0 - 0.50), "Wh",
    "nameplate for 24 h at 11.5 W between 90 % and 50 % SoC")
# arrays lost, one orbit at safe load (no generation)
rec("E_one_orbit_safe_Wh", P_safe * T_H, "Wh")
rec("E_one_orbit_safe_cold_Wh", P_safe_cold * T_H, "Wh")
# window sensitivity
rec("window_DoD", E_ECL / 87.0, "")
rec("governing_E_req_Wh", max(E_ECL / DOD_MAX, E_ECL / d3 / 0.8, E_c / DOD_MAX), "Wh")
rec("airline_100Wh_note", 100.0, "Wh", "CDS 2.1.5 note")
json.dump(out, open(HERE / "out" / "ch07_battery_sizing.json", "w"), indent=1)

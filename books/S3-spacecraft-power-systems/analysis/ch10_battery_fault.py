#!/usr/bin/env python3
"""S3 chapter 10, WE10.3 -- battery-side faults and where the protection must sit.

The GomSpace BPX has no internal over-current protection and 6 A connector
pins derated to ECSS-Q-ST-30-11 (GS-BPX). Line LCLs in the PDM protect only
the lines downstream of them; a fault on the bus bar, an unswitched line or
the battery harness is fed by the battery directly.

Cases:
 1. Hard short at the bus: I = OCV / (R_bat + R_harness), with R_bat 0.32 ohm
    (EXT-S3-05) and 0.05 ohm (config), harness 30 mOhm [ASSUMPTION].
 2. The simulator's bus_short injection: an extra 80 W load (eps_basic.tick).
    Battery current at 24.0, 28.8 and 33.4 V with the nominal 22.9 W load;
    time from 90 % SoC to the UV flag (45.8 %) and to 0 % with the EOL
    worst-beta orbit-average generation 45.7 W (H3.2), and with the arrays
    in eclipse only.
 3. Maximum normal battery current: all nine lines at worst-case power at
    24.0 V and the 3.4 A charge limit (EXT-S3-04); fuse rating with a 0.75
    current derating [ASSUMPTION]. Two cases since the iodine baseline of
    2026-12-04:
      * current configuration, sum read from out/ch10_trips.json (148.0 W
        with the 82 W propulsion line): the derated fuse rating is above
        the 6 A pin rating, so no single fuse value carries the worst case
        and protects the pins;
      * former module (80.0 W with the 14 W line, held as a constant): the
        5 A fuse of the first draft.
    Also: what a 5 A fuse carries after derating, and what is left for the
    other eight lines while the thruster line draws its 3.417 A.
Run ch10_trip_levels.py first. Outputs printed and out/ch10_battery_fault.json.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

V_FULL, V_MIN, V_NOM, V_CAP = 33.6, 24.0, 28.8, 33.4
R_H = 0.030
P_SHORT, P_LOAD = 80.0, 22.9
GEN_AVG = 45.7
CAP = 100.0
SOC0, SOC_UV = 0.90, (28.4 - 24.0) / 9.6
I_PIN = 6.0
I_CHG = 3.4
P_ALL_FORMER = 80.0        # W, former 14 W propulsion line (kept for the labelled former-module case)
STD_FUSES = (1.0, 2.0, 3.0, 4.0, 5.0, 7.5, 10.0, 15.0)   # A, common ratings [ASSUMPTION]
FUSE_DERATE = 0.75


def main():
    res = {}
    for name, rb in (("R0_0p32", 0.32), ("config_0p05", 0.05)):
        res[f"hard_short_A_{name}"] = V_FULL / (rb + R_H)
        res[f"hard_short_A_at_24V_{name}"] = V_MIN / (rb + R_H)
        res[f"hard_short_power_in_battery_W_{name}"] = (V_FULL / (rb + R_H)) ** 2 * rb
    for v in (V_MIN, V_NOM, V_CAP):
        res[f"soft_short_current_A_{v}"] = (P_SHORT + P_LOAD) / v
    net_avg = GEN_AVG - P_SHORT - P_LOAD
    res["soft_short_net_orbit_avg_W"] = net_avg
    res["t_to_UV_from_90_h"] = (SOC0 - SOC_UV) * CAP / -net_avg
    res["t_to_empty_after_full_shed_h"] = SOC_UV * CAP / -(GEN_AVG - P_SHORT - 7.5 - 4.0)
    res["t_to_UV_from_90_eclipse_h"] = (SOC0 - SOC_UV) * CAP / (P_SHORT + P_LOAD)
    trips = json.loads((OUT / "ch10_trips.json").read_text())
    p_all = trips["sum_pmax_W"]
    p_prop = next(r["p_max_W"] for r in trips["rows"] if r["line"] == "prop")
    for tag, p in (("", p_all), ("_former", P_ALL_FORMER)):
        i_max_dis = p / V_MIN
        i_design = max(i_max_dis, I_CHG)
        rating_min = i_design / FUSE_DERATE
        std = min(f for f in STD_FUSES if f >= rating_min)
        res[f"p_all_W{tag}"] = p
        res[f"i_max_discharge_A{tag}"] = i_max_dis
        res[f"fuse_rating_min_A{tag}"] = rating_min
        res[f"fuse_standard_A{tag}"] = std
        res[f"fuse_within_pin_rating{tag}"] = float(std <= I_PIN)
        res[f"short_to_fuse_ratio_R0{tag}"] = res["hard_short_A_R0_0p32"] / std
    res["pin_A"] = I_PIN
    # what a 5 A fuse allows after derating, and the room beside the thruster line
    res["fuse5_derated_carry_A"] = 5.0 * FUSE_DERATE
    res["fuse5_derated_power_at_24V_W"] = 5.0 * FUSE_DERATE * V_MIN
    res["prop_line_A_at_24V"] = p_prop / V_MIN
    res["fuse5_room_beside_prop_W"] = 5.0 * FUSE_DERATE * V_MIN - p_prop
    # largest load the 6 A pins carry at 24 V, and what is left beside the thruster line
    res["pin_power_at_24V_W"] = I_PIN * V_MIN
    res["pin_room_beside_prop_W"] = I_PIN * V_MIN - p_prop
    (OUT / "ch10_battery_fault.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(f"{k:42s} {v:10.3f}")


if __name__ == "__main__":
    main()

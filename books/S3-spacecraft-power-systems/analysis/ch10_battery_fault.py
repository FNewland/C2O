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
    24.0 V (ch10_trip_levels, 80.0 W) and the 3.4 A charge limit (EXT-S3-04);
    fuse rating with a 0.75 current derating [ASSUMPTION].
Outputs printed and out/ch10_battery_fault.json.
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
P_ALL = 80.0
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
    i_max_dis = P_ALL / V_MIN
    res["i_max_discharge_A"] = i_max_dis
    i_design = max(i_max_dis, I_CHG)
    res["fuse_rating_min_A"] = i_design / FUSE_DERATE
    res["pin_A"] = I_PIN
    res["short_to_fuse_ratio_R0"] = res["hard_short_A_R0_0p32"] / 5.0
    (OUT / "ch10_battery_fault.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(f"{k:42s} {v:10.3f}")


if __name__ == "__main__":
    main()

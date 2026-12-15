#!/usr/bin/env python3
"""S3 chapter 8, section 8.4.4 -- every user of the battery rail against the bus window.

EOSAT-1's bus is battery-clamped: open-circuit voltage 24.0 + 9.6 SoC V (eps.yaml
battery, linear model of Chapter 9), capped at 33.4 V in the simulator. Requirement
EPS-R5 asks every user to perform across 24.0-33.6 V. Two bought units named as
reference parts state an input range that ends at 28 V:

  * iodine thruster, ThrustMe NPT30-I2 class: 12-28 V (brochure, as cited in S5);
  * S-band transceiver, EnduroSat class: 11-28 V (eps.yaml comment on the reference
    part; vendor product page).

This script computes, from the configuration's own voltage model and load-shed
ladder, the state of charge above which the open-circuit bus exceeds a unit's
maximum input, the window in which the unit's line is both powered and inside its
range, and the excess at the top of the bus. No design change is proposed
(findings S3-DR-28 and S3-DR-29).

Other rows of the rail-user table are published input ranges of representative
catalogue units [values read by the GenCube research pass, 2026-12; see SOURCES.md
section F]; they are compared with the window in the same way.
Outputs printed and out/ch08_rail_users.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

V_EMPTY, V_FULL, V_CAP = 24.0, 33.6, 33.4      # eps.yaml battery window; eps_basic bus cap
R0 = 0.32                                      # ohm, EXT-S3-05
P_NOM = 22.9                                   # W, NUMBERS H4.3
DOD_NOM = 0.1334                               # 13.34 Wh of the 100 Wh nameplate (NUMBERS H5.1; Chapter 7)


def soc_at(v):
    """State of charge at which the linear open-circuit voltage equals v."""
    return (v - V_EMPTY) / (V_FULL - V_EMPTY)


def ocv(soc):
    return V_EMPTY + (V_FULL - V_EMPTY) * soc


# (unit, published input range V_min..V_max, EOSAT-1 line or None, source key)
USERS = [
    ("Iodine thruster (NPT30-I2 class)", 12.0, 28.0, "prop", "THRUSTME-NPT30"),
    ("S-band transceiver (EnduroSat class)", 11.0, 28.0, "ttc_tx", "ES-SBAND"),
    ("Reaction wheel (RW-0.03 class)", 3.5, 6.0, None, "RL-RW-ICD"),
    ("Star tracker, wide-input build (ST-16RT2 '28 V' option)", 9.0, 34.0, None, "RL-ST16-ICD"),
    ("GNSS receiver (OEM719 class)", 3.135, 3.465, None, "NOVATEL-OEM719"),
    ("UHF/VHF transceiver (TRXVU class)", 6.5, 20.0, None, "ISIS-TRXVU"),
]


def main():
    sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
    shed = sim["load_shed"]["levels_v"]
    res = {"soc_at_28V_pct": 100 * soc_at(28.0),
           "uv_flag_soc_pct": 100 * soc_at(shed["payload"]),
           "bus_at_nominal_eclipse_min_V": ocv(1.0 - DOD_NOM),
           "sag_nominal_V": P_NOM / 28.8 * R0,
           "soc_at_28V_terminal_nominal_discharge_pct": 100 * soc_at(28.0 + P_NOM / 28.8 * R0),
           "users": []}
    print(f"open-circuit bus = 28.0 V at SoC {res['soc_at_28V_pct']:.2f} %; "
          f"UV flag {shed['payload']} V at {res['uv_flag_soc_pct']:.2f} %")
    print(f"nominal eclipse minimum (DoD {100 * DOD_NOM:.2f} %): {res['bus_at_nominal_eclipse_min_V']:.2f} V")
    print(f"{'unit':58s} {'range V':>12s} {'verdict':24s} {'SoC>max %':>9s} {'excess V':>8s} window")
    for name, vmin, vmax, line, key in USERS:
        row = {"unit": name, "v_min": vmin, "v_max": vmax, "source": key}
        if vmin <= V_EMPTY and vmax >= V_FULL:
            row["verdict"] = "inside"
        elif vmax < V_EMPTY:
            row["verdict"] = "needs a converter"
        else:
            row["verdict"] = "exceeded above V_max"
            row["soc_above_which_exceeded_pct"] = 100 * soc_at(vmax)
            row["excess_at_cap_V"] = V_CAP - vmax
            row["excess_at_full_V"] = V_FULL - vmax
            row["excess_at_full_pct_of_max"] = 100 * (V_FULL - vmax) / vmax
            if line:
                v_shed = shed[line]
                row["line_shed_V"] = v_shed
                row["in_range_window_V"] = [v_shed, vmax]
                row["in_range_window_soc_pct"] = [100 * soc_at(v_shed), 100 * soc_at(vmax)]
        res["users"].append(row)
        win = row.get("in_range_window_soc_pct")
        print(f"{name:58s} {vmin:5.1f}-{vmax:5.1f} {row['verdict']:24s} "
              f"{row.get('soc_above_which_exceeded_pct', float('nan')):9.2f} "
              f"{row.get('excess_at_cap_V', float('nan')):8.2f} "
              + (f"{row['in_range_window_V'][0]:.1f}-{vmax:.1f} V = SoC {win[0]:.2f}-{win[1]:.2f} %" if win else ""))
    (OUT / "ch08_rail_users.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

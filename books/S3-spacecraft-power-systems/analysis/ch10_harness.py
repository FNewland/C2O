#!/usr/bin/env python3
"""S3 chapter 10, WE10.2 -- harness conductor sizing, voltage drop and loss.

Copper resistance from first principles: AWG diameter d = 0.127 mm x
92^((36 - n)/39); resistivity 1.7241e-8 ohm m at 20 C (annealed copper,
IACS); temperature coefficient 0.00393 /K; harness hot case 60 C
[ASSUMPTION]. Plating and stranding ignored (a few per cent).

Distribution side (PDM -> unit, dedicated return to the PDM): one-way
lengths [ASSUMPTION] obc 0.15, ttc_rx 0.25, ttc_tx 0.25, payload 0.35,
fpa_cooler 0.35, htr_bat 0.20, htr_obc 0.15, aocs_wheels 0.30, prop 0.40 m.
Currents at the minimum bus 24.0 V and worst-case line power (ch10_trip_levels).
Drop allocation: 1 % of 24.0 V round trip (0.24 V) [ASSUMPTION: project
allocation, ECSS-E-ST-20-20 leaves it to the interface specification].

Array side (one wing string, -Y channel): string current at hot EOL MPP
from ch09_cell_model times the 0.85 inherent factor; harness 0.6 m one way
AWG 26; SADA twist-capsule/slip-ring circuit 0.10 ohm round trip
[ASSUMPTION]; blocking diode 0.45 V Schottky [ASSUMPTION]; four connector
contacts 5 mOhm each [ASSUMPTION]. Compared with eps.yaml harness_efficiency
0.95.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from ch09_cell_model import Cell, N_SERIES

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

RHO20 = 1.7241e-8
ALPHA = 0.00393
T_HOT = 60.0
V_MIN = 24.0
LENGTH = {"obc": 0.15, "ttc_rx": 0.25, "ttc_tx": 0.25, "payload": 0.35, "fpa_cooler": 0.35,
          "htr_bat": 0.20, "htr_obc": 0.15, "aocs_wheels": 0.30, "prop": 0.40}
P_MAX = {"obc": 6.0, "ttc_rx": 1.5, "ttc_tx": 11.0, "payload": 5.5, "fpa_cooler": 15.0,
         "htr_bat": 8.0, "htr_obc": 4.0, "aocs_wheels": 15.0, "prop": 82.0}  # prop: iodine line 82 W (former 14 W)


def awg_ohm_per_m(n: int, T: float = 20.0) -> float:
    d = 0.127e-3 * 92 ** ((36 - n) / 39)
    a = math.pi * d * d / 4
    return RHO20 * (1 + ALPHA * (T - 20)) / a


def main():
    res = {"awg_ohm_per_m_20C": {n: awg_ohm_per_m(n) for n in (20, 22, 24, 26, 28)},
           "awg_ohm_per_m_60C": {n: awg_ohm_per_m(n, T_HOT) for n in (20, 22, 24, 26, 28)}}
    rows = []
    for line, L in LENGTH.items():
        i = P_MAX[line] / V_MIN
        r = {"line": line, "L_m": L, "I_A": i}
        for n in (28, 26, 24):
            R = 2 * L * awg_ohm_per_m(n, T_HOT)
            r[f"drop_V_awg{n}"] = i * R
            r[f"loss_W_awg{n}"] = i * i * R
        rows.append(r)
    res["rows"] = rows
    res["drop_allocation_V"] = 0.01 * V_MIN
    res["total_loss_W_awg26"] = sum(r["loss_W_awg26"] for r in rows)
    res["total_loss_W_awg28"] = sum(r["loss_W_awg28"] for r in rows)
    # propulsion line in three paralleled AWG 24 pairs (S3-DR-27), and the eight other lines in AWG 26
    prop = next(r for r in rows if r["line"] == "prop")
    res["prop_3xawg24_drop_V"] = prop["drop_V_awg24"] / 3
    res["prop_3xawg24_loss_W"] = prop["loss_W_awg24"] / 3
    res["loss_W_awg26_without_prop"] = res["total_loss_W_awg26"] - prop["loss_W_awg26"]
    res["worst_drop_V_awg26_without_prop"] = max(r["drop_V_awg26"] for r in rows if r["line"] != "prop")
    # nominal orbit-average currents (22.9 W at 28.8 V) for the average loss
    res["nominal_avg_current_A"] = 22.9 / 28.8

    c = Cell(65.0, eol=True)
    i_str = c.imp * 0.85
    v_str = c.vmp * N_SERIES
    r_wire = 2 * 0.6 * awg_ohm_per_m(26, T_HOT)
    # wing contributes two strings through one SADA circuit pair
    i_sada = 2 * i_str
    p_str = i_str * v_str
    loss_wire = i_str ** 2 * r_wire
    loss_diode = 0.45 * i_str
    loss_conn = i_str ** 2 * 4 * 0.005
    loss_sada_per_string = (i_sada ** 2 * 0.10) / 2
    loss_tot = loss_wire + loss_diode + loss_conn + loss_sada_per_string
    res["array"] = {"i_string_A": i_str, "v_string_V": v_str, "p_string_W": p_str,
                    "loss_wire_W": loss_wire, "loss_diode_W": loss_diode,
                    "loss_conn_W": loss_conn, "loss_sada_W": loss_sada_per_string,
                    "eta_harness": 1 - loss_tot / p_str, "config_eta": 0.95,
                    "generation_gain_if_eta_used": (1 - loss_tot / p_str) / 0.95 - 1}
    (OUT / "ch10_harness.json").write_text(json.dumps(res, indent=1))
    for n in (28, 26, 24, 22):
        print(f"AWG {n}: {awg_ohm_per_m(n)*1e3:.1f} mOhm/m at 20 C, {awg_ohm_per_m(n, T_HOT)*1e3:.1f} at 60 C")
    for r in rows:
        print(f"{r['line']:12s} L {r['L_m']:.2f} m I {r['I_A']:.3f} A  drop28 {r['drop_V_awg28']*1e3:6.1f} mV "
              f"drop26 {r['drop_V_awg26']*1e3:6.1f} mV drop24 {r['drop_V_awg24']*1e3:6.1f} mV  "
              f"loss26 {r['loss_W_awg26']*1e3:6.2f} mW")
    print(f"allocation {res['drop_allocation_V']*1e3:.0f} mV; total loss at worst-case currents AWG26 "
          f"{res['total_loss_W_awg26']:.3f} W, AWG28 {res['total_loss_W_awg28']:.3f} W")
    a = res["array"]
    print(f"array string: I {a['i_string_A']:.3f} A V {a['v_string_V']:.2f} V P {a['p_string_W']:.2f} W; "
          f"losses wire {a['loss_wire_W']*1e3:.1f} diode {a['loss_diode_W']*1e3:.1f} conn {a['loss_conn_W']*1e3:.1f} "
          f"sada {a['loss_sada_W']*1e3:.1f} mW -> eta {a['eta_harness']:.4f} (config 0.95; "
          f"gain {a['generation_gain_if_eta_used']*100:.1f} %)")


if __name__ == "__main__":
    main()

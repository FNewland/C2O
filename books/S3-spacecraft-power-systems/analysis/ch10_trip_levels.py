#!/usr/bin/env python3
"""S3 chapter 10, WE10.1 -- over-current trip levels of the EOSAT-1 PDM.

Reads the trip levels (simulation.yaml eps.overcurrent.thresholds_a) and the
line powers (eps.yaml, simulation.yaml eps.line_power_w, aocs.yaml mode
powers, prop.yaml) and checks, for every line:
  * worst-case nominal current at the minimum bus, I_max = P_max / 24.0 V;
  * ratio trip / I_max (must be > 1 with margin, or the line trips in
    normal service);
  * the comment's rule '150 % of nominal at 28 V': 1.5 P_nom / 28 V;
  * the power a fault can draw before the trip acts, I_trip x V at 33.4 V;
  * inrush: time for the LCL, current-limiting at the trip level, to charge
    the unit's input capacitance, against the 50 ms trip time.
A revised trip table is proposed with I_trip = 1.5 x P_max / 24.0 V rounded
up to 0.05 A, floored at 0.10 A.

[ASSUMPTION] unit input capacitances (typical for COTS CubeSat units):
  obc 100 uF, ttc_rx 22 uF, ttc_tx 100 uF, payload 47 uF, fpa_cooler 220 uF,
  heaters 0 (resistive), aocs_wheels 220 uF, prop 47 uF.
Outputs: table printed, out/ch10_trips.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def load(n):
    return yaml.safe_load((CFG / n).read_text(encoding="utf-8"))


eps = load("subsystems/eps.yaml")
sim = load("simulation.yaml")["eps"]
aocs = load("subsystems/aocs.yaml")
prop = load("subsystems/prop.yaml")
trips = sim["overcurrent"]["thresholds_a"]
t_trip = sim["overcurrent"]["trip_time_s"]
modes = aocs["control"]["modes"]
aocs_max = max(m["power_w"] for m in modes.values())
aocs_nom = modes["NOMINAL"]["power_w"]

V_MIN, V_NOM, V_CAP = 24.0, 28.0, 33.4
LINES = {
    # name: (P_nominal for the '150 % at 28 V' rule, P_max worst case, source)
    "obc": (eps["obc_power_w"], eps["obc_power_w"], "eps.yaml obc_power_w"),
    "ttc_rx": (eps["transponder_rx_power_w"], eps["transponder_rx_power_w"], "eps.yaml"),
    "ttc_tx": (eps["transponder_power_w"], eps["transponder_hi_power_w"], "eps.yaml LOW 5 / HIGH 11 W"),
    "payload": (eps["payload_standby_power_w"], eps["payload_power_w"], "eps.yaml 2.4 / 5.5 W"),
    "fpa_cooler": (eps["fpa_cooler_power_w"], eps["fpa_cooler_power_w"], "eps.yaml"),
    "htr_bat": (sim["line_power_w"]["htr_bat"], sim["line_power_w"]["htr_bat"], "simulation.yaml"),
    "htr_obc": (sim["line_power_w"]["htr_obc"], sim["line_power_w"]["htr_obc"], "simulation.yaml"),
    "aocs_wheels": (aocs_nom, aocs_max, f"aocs.yaml NOMINAL {aocs_nom} / max mode {aocs_max} W"),
    # Iodine thruster line (since 2026-12-04): firing 60 W + reservoir heater 20 W + PPU standby 2 W,
    # billed as simulation.yaml eps.line_power_w.prop = 82 W. Former module: catbed 12 + valves 2 W.
    "prop": (sim["line_power_w"]["prop"], sim["line_power_w"]["prop"],
             "simulation.yaml line_power_w.prop 82 W (60 firing + 20 heater + 2 PPU)"),
}
CIN = {"obc": 100e-6, "ttc_rx": 22e-6, "ttc_tx": 100e-6, "payload": 47e-6, "fpa_cooler": 220e-6,
       "htr_bat": 0.0, "htr_obc": 0.0, "aocs_wheels": 220e-6, "prop": 47e-6}


def main():
    rows = []
    for name, (p_nom, p_max, src) in LINES.items():
        i_max = p_max / V_MIN
        trip = trips[name]
        rule = 1.5 * p_nom / V_NOM
        prop_trip = max(0.10, math.ceil(1.5 * i_max / 0.05 - 1e-9) * 0.05)
        i_load_inrush = 0.0  # unit draws little until its input is charged
        t_inrush = CIN[name] * V_CAP / trip if trip > 0 else 0.0
        t_inrush_new = CIN[name] * V_CAP / prop_trip
        rows.append({"line": name, "p_nom_W": p_nom, "p_max_W": p_max, "source": src,
                     "i_max_24V_A": i_max, "i_max_33V_A": p_max / V_CAP, "trip_A": trip,
                     "ratio_trip_to_imax": trip / i_max, "rule_150pct_28V_A": rule,
                     "trip_over_rule": trip / rule, "fault_power_before_trip_W": trip * V_CAP,
                     "proposed_trip_A": prop_trip, "proposed_fault_power_W": prop_trip * V_CAP,
                     "t_inrush_ms": 1e3 * t_inrush, "t_inrush_new_ms": 1e3 * t_inrush_new,
                     "C_in_uF": CIN[name] * 1e6})
    total_pmax = sum(r["p_max_W"] for r in rows)
    res = {"rows": rows, "trip_time_s": t_trip, "sum_pmax_W": total_pmax,
           "sum_imax_24V_A": total_pmax / V_MIN, "sum_trips_A": sum(trips.values())}
    (OUT / "ch10_trips.json").write_text(json.dumps(res, indent=1))
    print(f"{'line':12s} {'Pnom':>5s} {'Pmax':>5s} {'Imax24':>7s} {'trip':>5s} {'ratio':>6s} "
          f"{'150%@28':>7s} {'x rule':>6s} {'Pfault':>6s} {'new':>5s} {'Pf new':>6s} {'tin ms':>6s} {'new ms':>6s}")
    for r in rows:
        print(f"{r['line']:12s} {r['p_nom_W']:5.1f} {r['p_max_W']:5.1f} {r['i_max_24V_A']:7.3f} "
              f"{r['trip_A']:5.2f} {r['ratio_trip_to_imax']:6.2f} {r['rule_150pct_28V_A']:7.3f} "
              f"{r['trip_over_rule']:6.2f} {r['fault_power_before_trip_W']:6.1f} {r['proposed_trip_A']:5.2f} "
              f"{r['proposed_fault_power_W']:6.1f} {r['t_inrush_ms']:6.2f} {r['t_inrush_new_ms']:6.2f}")
    print(f"sum of worst-case line powers {total_pmax:.1f} W = {total_pmax/V_MIN:.2f} A at 24 V; "
          f"sum of trips {sum(trips.values()):.2f} A; trip time {t_trip*1e3:.0f} ms")


if __name__ == "__main__":
    main()

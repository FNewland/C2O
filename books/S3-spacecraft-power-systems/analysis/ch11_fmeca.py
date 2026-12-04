#!/usr/bin/env python3
"""S3 chapter 11 -- EOSAT-1 EPS FMECA worksheet and criticality ranking.

Severity S and probability P on 1-4 scales [ASSUMPTION: engineering
judgement for teaching; S: 1 negligible, 2 major (degraded mission),
3 critical (loss of mission objective), 4 catastrophic (loss of spacecraft
or a hazard to people); P: 1 extremely remote ... 4 probable over the
3-year life]. Criticality number CN = S x P. Items with CN >= 6, or S = 4,
are carried to the critical-items list [ASSUMPTION: project rule, set in
the dependability plan per ECSS-Q-ST-30].

Each row: item, failure mode, local effect, end effect, detection (EOSAT-1
telemetry), on-board response, O1 card, S, P (before), S, P (after the
recommended change; equal to before when the baseline already covers it).
Outputs: out/ch11_fmeca.json (rows with CN) and a printed table.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

ROWS = [
    # id, item, mode, end effect, detection, response, card, S, P, S2, P2, change
    ("F01", "Solar string", "open circuit (interconnect fatigue)", "generation -1 string",
     "string yield 0x014C/D < 70 %", "report only", "CTG-009", 2, 3, 2, 3, "none (budget closes, ch. 12)"),
    ("F02", "Solar cell", "short / shaded cell, bypass diode conducts", "string power falls, local maximum",
     "string current, yield", "report only", "CTG-009", 1, 3, 1, 3, "global MPP sweep in MPPT"),
    ("F03", "Wing", "fails to deploy", "generation 45.7 -> about 10 W orbit average",
     "wing_status 0x0144, currents", "LEOP abort rules", "LEOP-004, CTG-024", 3, 2, 3, 2, "redundant burn wires"),
    ("F04", "SADA", "drive stuck", "wings on |sin phi| duty, about -36 % generation",
     "drive angle 0x0133 flat", "none", "CTG-009", 2, 2, 2, 2, "none"),
    ("F05", "MPPT channel", "converter fails off", "one string lost (8 W for a wing string)",
     "sa_a/b current zero in sun", "none", "CTG-009", 2, 2, 2, 2, "none"),
    ("F06", "MPPT channel", "converter fails short (input to output)", "array clamped to bus, DET-like operation",
     "string voltage = bus", "none", "CTG-009", 1, 2, 1, 2, "none"),
    ("F07", "Battery cell", "internal short", "pack 7S; ladder trips each eclipse; charger at 33.6 V puts 4.8 V on each remaining cell",
     "bat_voltage step", "UV ladder", "CTG-013", 4, 2, 2, 2, "cell-count-aware EOCV and ladder; BMS cell over-voltage cut-off"),
    ("F08", "Battery cell", "open circuit (CID)", "8S-1P string open: battery lost; bus collapses in eclipse",
     "bat_current zero, bus = array only", "none", "EMG-002", 4, 1, 4, 1, "accept (1P pack); consider 8S-2P"),
    ("F09", "Battery", "over-temperature / thermal runaway", "loss of spacecraft, debris",
     "bat_temp 0x0102 > 45 C", "charge inhibit, heater off > 42 C", "CTG-004, EMG-006", 4, 1, 4, 1, "screening per JSC-20793 (ch. 7)"),
    ("F10", "Battery heater", "stuck on", "battery over-temperature",
     "bat_temp rising", "FDIR heater off > 42 C", "EMG-006", 3, 2, 3, 2, "none"),
    ("F11", "Load", "short circuit downstream of an LCL", "line trips; unit lost until reset",
     "oc_trip_flags 0x010D", "LCL trip 50 ms", "CTG-012", 2, 2, 2, 2, "revised trip levels (ch. 10)"),
    ("F12", "Bus / unswitched line", "hard short upstream of the LCLs", "battery short circuit, about 96 A",
     "bus voltage collapse", "none (no battery-side protection)", "EMG-002", 4, 1, 3, 1, "battery-side fuse and main-bus limiter"),
    ("F13", "Bus", "soft short (80 W class)", "battery drained in about 1 h even after full shed",
     "power_cons - sum(line currents)", "UV ladder sheds, cannot clear", "CTG-023, EMG-002", 4, 1, 3, 1, "unaccounted-current monitor + main-bus limiter"),
    ("F14", "PDM", "switch fails open", "one load lost", "line status vs command", "none", "CTG-012", 2, 2, 2, 2, "PDM-B cold redundant"),
    ("F15", "PDM", "switch fails closed", "load cannot be shed", "line status vs command",
     "next shed level", "CTG-001", 2, 2, 2, 2, "series switch on heater lines"),
    ("F16", "Bus voltage sensor", "reads high (drift)", "ladder acts late, deep discharge",
     "bus vs battery voltage disagree", "SoC stages back up", "CTG-023", 3, 2, 3, 1, "cross-check bus/battery/SoC in FDIR"),
    ("F17", "Separation switch", "opens in orbit (chatter)", "spurious resets",
     "boot counter", "none", "CTG-010", 2, 1, 2, 1, "none"),
]


def main():
    out = []
    for r in ROWS:
        (rid, item, mode, eff, det, resp, card, s, p, s2, p2, chg) = r
        cn, cn2 = s * p, s2 * p2
        crit = cn >= 6 or s == 4
        crit2 = cn2 >= 6 or s2 == 4
        out.append({"id": rid, "item": item, "mode": mode, "end_effect": eff, "detection": det,
                    "response": resp, "card": card, "S": s, "P": p, "CN": cn, "critical": crit,
                    "S2": s2, "P2": p2, "CN2": cn2, "critical2": crit2, "change": chg})
    (OUT / "ch11_fmeca.json").write_text(json.dumps(out, indent=1))
    n_crit = sum(o["critical"] for o in out)
    n_crit2 = sum(o["critical2"] for o in out)
    for o in out:
        print(f"{o['id']} {o['item']:22s} S{o['S']} P{o['P']} CN{o['CN']:2d} {'CRIT' if o['critical'] else '    '} "
              f"-> S{o['S2']} P{o['P2']} CN{o['CN2']:2d} {'CRIT' if o['critical2'] else '    '} {o['mode']}")
    print(f"critical items before {n_crit}, after {n_crit2} of {len(out)}")


if __name__ == "__main__":
    main()

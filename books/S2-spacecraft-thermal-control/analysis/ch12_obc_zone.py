#!/usr/bin/env python3
"""S2 Chapter 12, WE12.1: the retired OBC zone model and its hand checks.

Reproduces OBC_THERMAL_ANALYSIS.md sections 2 and 4.1: the first-order zone
    C dT/dt = UA (T_sink + soak - T) + G (T_bat - T) + P_htr
with C 800 J/K, tau 900 s (UA = C/tau), G 0.1 W/K to the battery, sink +10 C in
eclipse and +12 C in sunlight; the six steady states against the simulator means;
the deterministic orbit swing; heater authority and recovery time constant;
recommendations R1 (deepest recoverable soak) and R2 (heater power to win the
-25 K soak back). Also the periodic zone-model trace for Fig 12.1.

Run: python3 ch12_obc_zone.py   (writes ch12_obc_zone.json)
"""
from __future__ import annotations

import json
import math

import numpy as np

import ch09_harness as h

C, TAU, G = 800.0, 900.0, 0.1
UA = C / TAU
F_ECL = 0.363                       # epoch of the zone-model runs (section 2)
T_SINK = F_ECL * 10.0 + (1 - F_ECL) * 12.0
P_H = 4.0
cases = [  # name, soak, battery mean (measured, section 4.1), heater, simulator mean
    ("nominal", 0.0, 7.45, 0.0, 10.96), ("lines_off", 0.0, 0.37, 0.0, 10.25),
    ("soak-25_off", -25.0, -5.44, 0.0, -12.76), ("soak-25_on", -25.0, 16.69, 4.0, -6.85),
    ("soak-60_off", -60.0, -13.51, 0.0, -45.03), ("soak-60_on", -60.0, 7.59, 4.0, -39.23)]
out = {"UA_W_per_K": UA, "tau_eff_s": C / (UA + G), "T_sink_avg_c": T_SINK,
       "heater_authority_K": P_H / (UA + G), "heater_authority_no_battery_K": P_H / UA}
rows = []
for n, soak, tb, p, sim in cases:
    tss = (UA * (T_SINK + soak) + G * tb + p) / (UA + G)
    rows.append({"case": n, "T_ss_hand_c": tss, "sim_mean_c": sim, "delta_K": sim - tss})
out["six_cases"] = rows
out["max_abs_delta_K"] = max(abs(r["delta_K"]) for r in rows)
# R1: deepest soak recoverable to green (+5 C yellow-low + 1.5 K ripple) with heater on, battery at 7.5 C
x_r1 = (0.989 * 6.5 - 0.75 - 4.0) / UA - T_SINK
out["R1_deepest_soak_K"] = (((UA + G) * 6.5 - G * 7.5 - P_H) / UA) - T_SINK
out["R1_as_printed_K"] = x_r1
# R2: heater power to hold +6.5 C under the -25 K soak
out["R2_P_needed_W"] = (UA + G) * 6.5 - UA * (T_SINK - 25.0) - G * 7.5
out["R2_share_of_25W_load"] = out["R2_P_needed_W"] / 25.0
# deterministic orbit swing: periodic solution of the zone driven by a 2 K sink step
P_orb = h.PERIOD_S
t_e = F_ECL * P_orb
tau_e = C / (UA + G)
# square-wave response amplitude: peak-to-peak of first-order response to a step 2K*UA/(UA+G)
A = 2.0 * UA / (UA + G)
a1 = math.exp(-t_e / tau_e); a2 = math.exp(-(P_orb - t_e) / tau_e)
pp = A * (1 - a1) * (1 - a2) / (1 - a1 * a2)
out["orbit_swing_pp_K"] = pp
# numerical check of the swing
T = 11.0; trace = []
dt = 1.0
tb = 7.45
for k in range(int(6 * P_orb)):
    ph = (k % int(P_orb)) / P_orb          # orbit phase from orbit noon; eclipse centred on midnight
    ts = 10.0 if abs(ph - 0.5) < F_ECL / 2 else 12.0
    T += (UA * (ts - T) + G * (tb - T)) * dt / C
    if k >= int(5 * P_orb):
        trace.append(T)
trace = np.array(trace)
out["orbit_swing_numeric_K"] = float(trace.max() - trace.min())
out["zone_trace_nominal"] = {"t_min": (np.arange(len(trace)) / 60.0).tolist()[::30],
                             "T": trace.tolist()[::30]}
# Network traces for Fig 12.1 (harness, simulator extraction convention, epoch beta)
for cname in ("nominal_nocooler", "shed", "cold"):
    r = h.run_case(cname, extraction="sim")
    out[f"network_trace_{cname}"] = {"t_min": (np.arange(len(r["trace"])) * r["dt"] / 60).tolist(),
                                     "obc": r["trace"][:, h.IDX["obc"]].tolist(),
                                     "structure": r["trace"][:, h.IDX["structure"]].tolist(),
                                     "lit": r["inputs"]["lit"].astype(int).tolist()}
(h.HERE / "ch12_obc_zone.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps({k: v for k, v in out.items() if not (k.startswith("zone_trace") or k.startswith("network_trace"))}, indent=1, default=float))

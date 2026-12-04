#!/usr/bin/env python3
"""S2 Chapter 12, WE12.2: how internal dissipation sets the bus temperature.

1. Single-node slope dT/dP = T/(4(Q+P)) for the H4 body (00_baseline_check.json).
2. Network slope: orbit-average structure and OBC against total internal
   dissipation, attitude and environment held fixed (nadir, nominal environment,
   beta -30.4, simulator extraction), dissipation scaled uniformly over the
   nominal load map.
3. The simulator engine's mode-to-mode slope (nominal with cooler 38.5 W to load
   shed 7.7 W, OBC_THERMAL_ANALYSIS 8.1), which mixes dissipation and attitude.
4. Problem answers: safe mode with +X or -Y at the Sun; the OBC moved to the +Y wall.

Run: python3 ch12_obc_modes.py   (writes ch12_obc_modes.json)
"""
from __future__ import annotations

import json

import numpy as np

import ch09_harness as h

out = {}
b = json.loads((h.HERE / "00_baseline_check.json").read_text())["H4_single_node"]
for c in ("hot", "nominal", "cold"):
    T = b[c]["T_eq_orbit_avg_C"] + h.K0
    Q, P = b[c]["Q_env_avg_W"], b["P_int_W"][c]
    out[f"single_node_slope_{c}_K_per_W"] = T / (4 * (Q + P))

# Network slope at fixed attitude
base = dict(h.LOADS["nominal_nocooler"])
ptot = sum(base.values())
rows = []
for target in (8.0, 15.0, 23.14, 30.0, 38.5, 45.0):
    s = target / ptot
    inp = h.orbit_inputs("nadir", h.BETA_SIM, h.ENV["nominal"], target, extraction="sim")
    pw = {k: v * s for k, v in base.items()}
    r = h.run(inp, pw, {"battery": False, "obc": False}, orbits=14)
    rows.append({"P_int_W": target, "structure_mean": r["mean"]["structure"], "obc_mean": r["mean"]["obc"],
                 "obc_min": r["min"]["obc"], "obc_max": r["max"]["obc"]})
P = np.array([r["P_int_W"] for r in rows])
Ts = np.array([r["structure_mean"] for r in rows]); To = np.array([r["obc_mean"] for r in rows])
out["network_rows"] = rows
out["network_slope_structure_K_per_W"] = float(np.polyfit(P, Ts, 1)[0])
out["network_slope_obc_K_per_W"] = float(np.polyfit(P, To, 1)[0])
out["network_slope_low_end_K_per_W"] = float((Ts[1] - Ts[0]) / (P[1] - P[0]))
out["network_slope_high_end_K_per_W"] = float((Ts[-1] - Ts[-2]) / (P[-1] - P[-2]))
# engine: mode-to-mode
out["engine_mode_slope_structure_K_per_W"] = (23.1 - (-7.5)) / (38.5 - 7.7)
out["engine_mode_slope_obc_K_per_W"] = (27.6 - (-2.9)) / (38.5 - 7.7)
# OBC self-heating offset over the structure: P_obc / G_obc
G_obc = h.node_g_sum("obc") + 4 * h.SIGMA * 0.01 * 288.15 ** 3
out["obc_offset_K"] = 3.0 / G_obc
out["obc_offset_network_K"] = float(np.mean(To - Ts))

# Problem 12.3: safe-mode attitude +X vs -Y at the Sun (safe loads, nominal and cold env)
prob3 = {}
for att in ("sun_x", "sun_my"):
    for env in ("nominal", "cold"):
        pw = dict(h.LOADS["safe"])
        inp = h.orbit_inputs(att, -20.8, h.ENV[env], sum(pw.values()), extraction="sim")
        r = h.run(inp, pw, {"battery": True, "obc": True}, orbits=14)
        prob3[f"{att}_{env}"] = {"obc_mean": r["mean"]["obc"], "obc_min": r["min"]["obc"],
                                 "structure_mean": r["mean"]["structure"], "battery_duty": r["duty"]["battery"],
                                 "array_capability_W": inp["array_capability_w"]}
out["problem3_safe_attitude"] = prob3

# Problem 12.4: move the OBC's 0.6 W/K mount from the structure to the +Y panel
LG0 = h.LG.copy()
i, js, jp = h.IDX["obc"], h.IDX["structure"], h.IDX["panel_py"]
LGm = LG0.copy()
LGm[i, js] -= 0.6; LGm[js, i] -= 0.6; LGm[js, js] += 0.6
LGm[i, jp] += 0.6; LGm[jp, i] += 0.6; LGm[jp, jp] -= 0.6
prob4 = {}
for name in ("nominal_nocooler", "cold_htr", "hot"):
    base_r = h.run_case(name, extraction="sim")
    h.LG = LGm
    try:
        mod = h.run_case(name, extraction="sim")
    finally:
        h.LG = LG0
    prob4[name] = {"obc_mean_base": base_r["mean"]["obc"], "obc_mean_py": mod["mean"]["obc"],
                   "obc_min_base": base_r["min"]["obc"], "obc_min_py": mod["min"]["obc"],
                   "obc_max_base": base_r["max"]["obc"], "obc_max_py": mod["max"]["obc"],
                   "obc_duty_py": mod["duty"]["obc"], "battery_mean_base": base_r["mean"]["battery"],
                   "battery_mean_py": mod["mean"]["battery"]}
out["problem4_obc_on_py"] = prob4
(h.HERE / "ch12_obc_modes.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))

# §12.7: FPA operating constraint in the hot season (S2-DR-95), from the imager
# island of ch10_pcm (hot-case idle equilibrium, G_eff, tau) and the cooler model.
import math as _m
from scipy.optimize import brentq as _brentq
import ch10_cooler as _cool
isl = json.loads((h.HERE / "ch10_pcm.json").read_text())["island"]
T_idle, T_img, tau = isl["T_idle_hot_c"], isl["T_img_hot_c"], isl["tau_s"]
floor = lambda s, q: s - _cool.lift_fraction_carnot(s, q)
sink_for = lambda target, q: _brentq(lambda s: floor(s, q) - target, -40, 80)
ops = {"T_idle_hot": T_idle, "floor_idle_hot": floor(T_idle, 0.0),
       "floor_imaging_at_idle_sink": floor(T_idle, _cool.Q_IMG),
       "sink_end_10min_pass": T_idle + (T_img - T_idle) * (1 - _m.exp(-600 / tau)),
       "floor_end_10min_pass": floor(T_idle + (T_img - T_idle) * (1 - _m.exp(-600 / tau)), _cool.Q_IMG),
       "sink_for_floor_-3C_imaging": sink_for(-3.0, _cool.Q_IMG)}
s3 = ops["sink_for_floor_-3C_imaging"]
ops["t_continuous_until_floor_-3C_min"] = -tau * _m.log(1 - (s3 - T_idle) / (T_img - T_idle)) / 60
ops["setpoint_hot_season_with_1K_margin_c"] = _m.ceil(ops["floor_end_10min_pass"] + 1.0)
# safe-mode surplus energy discarded by the simulator convention (S2-DR-93)
hj = json.loads((h.HERE / "ch09_harness.json").read_text())
ops["surplus_discarded_W"] = {c: hj["sim"][c]["array_capability_w"] - hj["physical"][c]["p_int_w"]
                              for c in ("nominal_nocooler", "safe", "shed", "hot")}
ops["structure_physical_minus_sim_K"] = {c: hj["physical"][c]["structure"]["mean"] - hj["sim"][c]["structure"]["mean"]
                                         for c in hj["sim"]}
ops["harness_minus_engine_sim_conv_K"] = {c: {n: hj["sim"][c][n]["mean"] - hj["sim"][c][n]["sim_mean"]
                                              for n in ("structure", "obc", "battery", "payload")} for c in hj["sim"]}
out["ops"] = ops
(h.HERE / "ch12_obc_modes.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(ops, indent=1, default=float))

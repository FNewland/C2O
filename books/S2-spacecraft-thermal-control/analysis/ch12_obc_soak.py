#!/usr/bin/env python3
"""S2 Chapter 12, WE12.3 and WE12.4: OBC limits, survival heater and cold soak.

1. Limits re-based on the iOBC AFT (-25 / +65 C) with the 10 K pre-correlation
   uncertainty and the 5 K margin of the study; red-high finding (X1, Q3).
2. Instructor cold soak at the default -20 K on the OBC zone (leak G x offset with
   G = 0.6 W/K, plus the immediate step), from the cooler-off nominal state:
   4 h heater lines OFF, 6 h lines ON, then cleared (the section 8.2 sequence),
   harness against the simulator.
3. Deepest soak the 4 W heater recovers to the thermostat band (duty < 100 %).
4. WE12.4: heater power to hold the old +6.5 C green floor under a -25 K soak,
   on the network, against the zone model's 17.9 W.

Run: python3 ch12_obc_soak.py   (writes ch12_obc_soak.json)
"""
from __future__ import annotations

import json

import numpy as np
from scipy.optimize import brentq

import ch09_harness as h

out = {}
AFT_LO, AFT_HI = -25.0, 65.0
out["limits"] = {"aft": [AFT_LO, AFT_HI], "red_low": -20.0, "yellow_low": -10.0, "red_high": 70.0,
                 "yellow_high": 60.0, "red_low_margin_K": -20.0 - AFT_LO, "red_high_over_aft_K": 70.0 - AFT_HI,
                 "proposed_red_high": AFT_HI - 5.0, "proposed_yellow_high": AFT_HI - 10.0}
G_SOAK = h.TCS["network"]["cold_soak"]["conductance_w_per_k"]["obc"]
OFF = h.TCS["network"]["cold_soak"]["default_offset_c"]["obc"]

name = "nominal_nocooler"
att, env, loads, _ = h.CASES[name]
pw = dict(h.LOADS[loads])
inp = h.orbit_inputs(att, h.BETA_SIM, h.ENV[env], sum(pw.values()), extraction="sim")
pre = h.run(inp, pw, {"battery": True, "obc": True}, orbits=14)


def sequence(offset: float, record: bool = True):
    T0 = pre["T_end"].copy()
    T0[h.IDX["obc"]] += offset
    orb_h = h.PERIOD_S / 3600
    n_off = int(round(4 / orb_h)); n_on = int(round(6 / orb_h)); n_clr = int(round(4 / orb_h))
    a = h.run(inp, pw, {"battery": False, "obc": False}, orbits=n_off, T0=T0,
              soak={"obc": (G_SOAK, offset)}, record_all=record)
    b = h.run(inp, pw, {"battery": True, "obc": True}, orbits=n_on, T0=a["T_end"],
              soak={"obc": (G_SOAK, offset)}, record_all=record)
    c = h.run(inp, pw, {"battery": True, "obc": True}, orbits=n_clr, T0=b["T_end"], record_all=record)
    return a, b, c


a, b, c = sequence(OFF)
io = h.IDX["obc"]
out["default_soak"] = {
    "offset_K": OFF, "G_soak": G_SOAK, "leak_W": G_SOAK * OFF,
    "pre_obc_mean": pre["mean"]["obc"],
    "off_mean": a["mean"]["obc"], "off_min": a["min"]["obc"],
    "on_mean": b["mean"]["obc"], "on_min": b["min"]["obc"], "on_duty_obc": b["duty"]["obc"],
    "after_clear_mean": c["mean"]["obc"],
    "sim": {"pre": 14.9, "off_mean": -13.6, "off_min": -20.4, "on_mean": -8.6, "on_min": -12.8, "duty": 0.55,
            "after": 12.6},
    "zone_moves_x_offset": (a["mean"]["obc"] - pre["mean"]["obc"]) / OFF}
tr = np.concatenate([a["trace"][:, io], b["trace"][:, io], c["trace"][:, io]])
hs = np.concatenate([a["htr_trace"][:, 1], b["htr_trace"][:, 1], c["htr_trace"][:, 1]]).astype(int)
t_h = np.arange(len(tr)) * a["dt"] / 3600
# passive comparison: lines stay OFF throughout the soak
a2 = h.run(inp, pw, {"battery": False, "obc": False}, orbits=int(round(10 / (h.PERIOD_S / 3600))),
           T0=a["T_end"], soak={"obc": (G_SOAK, OFF)}, record_all=True)
tr_passive = np.concatenate([a["trace"][:, io], a2["trace"][:, io]])
out["fig12_3"] = {"t_h": t_h.tolist()[::4], "obc_heater_seq": tr.tolist()[::4], "heater": hs.tolist()[::4],
                  "t_h_passive": (np.arange(len(tr_passive)) * a["dt"] / 3600).tolist()[::4],
                  "obc_passive": tr_passive.tolist()[::4],
                  "t_lines_on_h": len(a["trace"]) * a["dt"] / 3600,
                  "t_clear_h": (len(a["trace"]) + len(b["trace"])) * a["dt"] / 3600}

# Deepest soak the heater wins back (duty < 0.95 and mean >= -10 C)
scan = []
for off in (-10.0, -15.0, -20.0, -25.0, -30.0, -35.0, -40.0):
    T0 = pre["T_end"].copy(); T0[io] += off
    r = h.run(inp, pw, {"battery": True, "obc": True}, orbits=10, T0=T0, soak={"obc": (G_SOAK, off)})
    scan.append({"offset": off, "obc_mean": r["mean"]["obc"], "obc_min": r["min"]["obc"], "duty": r["duty"]["obc"]})
out["scan"] = scan
ok = [s["offset"] for s in scan if s["duty"] < 0.95 and s["obc_min"] >= -20.0]
out["deepest_recoverable_offset_K"] = min(ok) if ok else None

# WE12.4: power to hold +6.5 C orbit-average under a -25 K soak (network, orbit-average steady state)
qavg = inp["q"].mean(0)
P0 = np.zeros(h.N)
for k, w in pw.items():
    P0[h.IDX[k]] += w
P0[h.IDX["battery"]] += 8.0 * pre["duty"]["battery"]


def obc_mean(p_htr: float, off: float) -> float:
    P = P0.copy()
    P[io] += G_SOAK * off + p_htr
    return h.steady_state(qavg, inp["ea"], P)[io] - h.K0


out["we12_4"] = {"P_for_+6.5C_soak-25_W": brentq(lambda p: obc_mean(p, -25.0) - 6.5, 0, 100),
                 "P_for_-5C_soak-20_W": brentq(lambda p: obc_mean(p, -20.0) - (-5.0), 0, 100),
                 "zone_model_W": 17.88,
                 "obc_mean_no_heater_soak-25": obc_mean(0.0, -25.0),
                 "obc_mean_no_soak": obc_mean(0.0, 0.0)}
out["we12_4"]["leak_soak-25_W"] = G_SOAK * 25
out["we12_4"]["network_dT_dPobc_K_per_W"] = obc_mean(1.0, 0.0) - obc_mean(0.0, 0.0)
(h.HERE / "ch12_obc_soak.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps({k: v for k, v in out.items() if not k.startswith("fig")}, indent=1, default=float))

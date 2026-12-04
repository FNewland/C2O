"""S2 Chapter 13 -- simulating the orbit in a chamber: equivalent sinks, test-heater powers and the
error of an orbit-averaged thermal-balance case.

For each body face i the orbit-average absorbed environmental heat Q_i (sun + albedo + Earth IR, minus
the cells' electrical output) defines
    * the absorbed-flux test-heater power  P_i = Q_i  (skin heater on the face, black shroud behind), and
    * the equivalent sink temperature      T_sink,i = (Q_i / (eps_i A_i sigma))^(1/4),
      the temperature of a black IR plate filling the face's view that delivers the same absorbed IR.
Cases: hot operational (hot environment, beta -31.2 deg, nadir), cold operational (cold environment,
beta -20.8 deg, nadir), survival (cold environment, beta -20.8 deg, tumbling after AOCS shed).

Second part: the flight hot case (orbit transient, wings deployed) against the thermal-balance hot case
(steady, orbit-average heater powers, wings stowed) from ch13_stabilisation.json; differences show what
an orbit-averaged chamber case does and does not reproduce.

Output ch13_chamber.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
net = nl.load_network()
FACES = ["panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz"]
CASES = {"hot_op": (-31.2, "hot", "nadir"), "cold_op": (-20.8, "cold", "nadir"),
         "survival": (-20.8, "cold", "tumble")}
out = {"faces": {}}
for case, (beta, env, att) in CASES.items():
    q, ea, lit = nl.env_loads(net, beta, nl.ENV[env], attitude=att)
    rec = {}
    for f in FACES:
        i = net.idx[f]
        Q = float(q[:, i].mean())
        Ts = (Q / (ea[i] * nl.SIGMA)) ** 0.25
        rec[f] = {"Q_avg_W": Q, "Q_min_W": float(q[:, i].min()), "Q_max_W": float(q[:, i].max()),
                  "epsA_m2": float(ea[i]), "T_sink_C": float(Ts - nl.K0)}
    rec["total_body_W"] = float(sum(rec[f]["Q_avg_W"] for f in FACES))
    out["faces"][case] = rec

# flight hot transient vs chamber steady
q, ea, lit = nl.env_loads(net, -31.2, nl.ENV["hot"])
P = nl.case_power(net, "hot")
r = nl.transient(net, q, ea, np.tile(P, (q.shape[0], 1)), n_orbits=16,
                 heaters=[nl.HEATERS["battery"], nl.HEATERS["obc"]], T_init=300.0)
flight = {n: {"mean": float(r["T"][:, i].mean() - nl.K0), "min": float(r["T"][:, i].min() - nl.K0),
              "max": float(r["T"][:, i].max() - nl.K0)} for i, n in enumerate(net.names)}
chamber = json.loads((HERE / "ch13_stabilisation.json").read_text())["chamber_steady_C"]
cmp = {n: {"flight_mean": flight[n]["mean"], "flight_min": flight[n]["min"], "flight_max": flight[n]["max"],
           "chamber": chamber[n], "chamber_minus_mean": chamber[n] - flight[n]["mean"]}
       for n in net.names if not n.startswith("wing")}
# isolate the two causes: flight network (wings deployed) solved steady with orbit-average inputs
Tavg_in = nl.steady(net, q.mean(axis=0), ea, P, T0=300.0)
for n in cmp:
    i = net.idx[n]
    cmp[n]["flight_steady_avg_input"] = float(Tavg_in[i] - nl.K0)
    cmp[n]["nonlinearity_K"] = cmp[n]["flight_steady_avg_input"] - cmp[n]["flight_mean"]
    cmp[n]["stowed_wings_and_shroud_K"] = cmp[n]["chamber"] - cmp[n]["flight_steady_avg_input"]
out["flight_vs_chamber_hot"] = cmp
out["max_abs_mean_error_units_K"] = max(abs(cmp[n]["chamber_minus_mean"]) for n in
                                        ("structure", "obc", "battery", "ttc", "payload", "aocs", "prop"))
out["max_abs_mean_error_panels_K"] = max(abs(cmp[n]["chamber_minus_mean"]) for n in FACES)

out["shroud_100K_W_m2"] = nl.SIGMA * 100.0 ** 4
out["black_290K_W_m2"] = nl.SIGMA * 290.0 ** 4
out["shroud_ratio"] = out["shroud_100K_W_m2"] / out["black_290K_W_m2"]
out["heater_2pct_error_my_hot_W"] = 0.02 * out["faces"]["hot_op"]["panel_my"]["Q_avg_W"]
(HERE / "ch13_chamber.json").write_text(json.dumps(out, indent=2))
for case, rec in out["faces"].items():
    print(case, round(rec["total_body_W"], 2))
    for f in FACES:
        print("   ", f, {k: round(v, 3) for k, v in rec[f].items()})
for n, d in cmp.items():
    print(f"{n:10s}", {k: round(v, 2) for k, v in d.items()})
print(out["max_abs_mean_error_units_K"], out["max_abs_mean_error_panels_K"])

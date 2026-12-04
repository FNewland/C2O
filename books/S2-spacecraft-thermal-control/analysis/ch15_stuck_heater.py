"""S2 Chapter 15 -- stuck-on heater timelines (WE15.3 and Problem 15.2).

Method: ch13_netlib.transient. The spacecraft is first settled to its periodic steady state (14 orbits)
in the named case with the thermostats working; at t = 0 the named heater is forced ON and the run
continues for 8 orbits. Times to the yellow-high, red-high and the 50 C battery hazard level of EMG-006
are read from the trace (first crossing). Independent check: the single-node estimate
T(t) = T_inf + (T0 - T_inf) exp(-t/tau) with tau = C/G_mount and T_inf = T_before + P/G_mount, which
ignores the warming of the mounting node and so should reach each level later than the network does
only if the mount warms; the comparison shows how much.
Output ch15_stuck_heater.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
net = nl.load_network()
LEVELS = {"battery": {"yellow": 40.0, "red": 45.0, "hazard": 50.0}, "obc": {"yellow": 60.0, "red": 70.0}}
GMOUNT = {"battery": 0.30, "obc": 0.654}


def run(case, beta, env, heater):
    q, ea, _ = nl.env_loads(net, beta, nl.ENV[env])
    P = np.tile(nl.case_power(net, case), (q.shape[0], 1))
    hts = [nl.HEATERS["battery"], nl.HEATERS["obc"]]
    r0 = nl.transient(net, q, ea, P, n_orbits=14, heaters=hts, T_init=290.0)
    T0 = r0["T"][-1]
    r = nl.transient(net, q, ea, P, n_orbits=8, heaters=hts, T_init=T0, stuck={heater: True},
                     record_all=True)
    i = net.idx[heater]
    tr = r["T"][:, i] - nl.K0
    res = {"T_before_C": float(T0[i] - nl.K0), "T_final_orbit_mean_C": float(tr[-720:].mean()),
           "T_final_orbit_max_C": float(tr[-720:].max()), "times_min": {}}
    for lab, lev in LEVELS[heater].items():
        k = np.argmax(tr >= lev) if np.any(tr >= lev) else None
        res["times_min"][lab] = float(r["t"][k] / 60) if k is not None else None
    # single-node estimate
    G = GMOUNT[heater]
    tau = net.C[i] / G
    Tinf = res["T_before_C"] + nl.HEATERS[heater].power / G
    res["single_node"] = {"tau_s": float(tau), "T_inf_C": Tinf, "times_min": {}}
    for lab, lev in LEVELS[heater].items():
        if Tinf > lev:
            res["single_node"]["times_min"][lab] = float(-tau * math.log((Tinf - lev) / (Tinf - res["T_before_C"])) / 60)
        else:
            res["single_node"]["times_min"][lab] = None
    res["trace_t_min"] = (r["t"][::10] / 60).tolist()
    res["trace_C"] = tr[::10].tolist()
    return res


out = {
    "battery_nominal": run("nominal", -31.2, "nominal", "battery"),
    "battery_hot": run("hot", -31.2, "hot", "battery"),
    "obc_hot": run("hot", -31.2, "hot", "obc"),
}
(HERE / "ch15_stuck_heater.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k, {a: b for a, b in v.items() if not a.startswith("trace")})

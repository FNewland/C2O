#!/usr/bin/env python3
"""S2 Chapter 6: numbers for the chapter's problems.

  P6.1  explicit limit for one node: dt < 2 tau (panel_mz value).
  P6.2  Newton-Raphson by hand for a two-node radiator: a unit (10 W) on a
        radiator (0.05 m^2, eps 0.90, no environment) through G = 0.5 W/K.
        Iterates listed; check: closed form T_r = (P/(eps A sigma))^0.25, T_u = T_r + P/G.
  P6.4  energy-closure check with a planted error in the radiated power.
  P6.5  the four +-X/+-Y panels merged into the structure (G -> 1000 W/K):
        structure and panel temperatures, nominal case.
  P6.6  cooler running (15 W on the structure) against cooler off.
  P6.7  explicit vs implicit step counts (from ch06_stiffness.json) and timed runs.

Run: python3 ch06_problems.py -> ch06_problems.json
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

from ch06_network import Model, ENV, HEATERS, SIGMA, K0, PERIOD_S, loads, stats

HERE = Path(__file__).resolve().parent


def main() -> dict:
    out = {}
    st = json.loads((HERE / "ch06_stiffness.json").read_text(encoding="utf-8"))
    out["P6_1"] = {"tau_mz_s": st["tau_s"]["panel_mz"], "dt_crit_s": 2 * st["tau_s"]["panel_mz"]}

    # P6.2 two-node Newton
    P, A, e, G = 10.0, 0.05, 0.90, 0.5
    T = np.array([300.0, 300.0])            # [unit, radiator]
    its = []
    for k in range(8):
        f = np.array([P - G * (T[0] - T[1]), G * (T[0] - T[1]) - e * A * SIGMA * T[1] ** 4])
        J = np.array([[-G, G], [G, -G - 4 * e * A * SIGMA * T[1] ** 3]])
        d = np.linalg.solve(J, -f)
        T = T + d
        its.append({"iter": k + 1, "T_unit_K": float(T[0]), "T_rad_K": float(T[1]), "max_step_K": float(np.max(np.abs(d)))})
        if np.max(np.abs(d)) < 1e-6:
            break
    Tr = (P / (e * A * SIGMA)) ** 0.25
    out["P6_2"] = {"iterates": its, "closed_T_rad_K": Tr, "closed_T_unit_K": Tr + P / G}

    # P6.4 planted error
    n = json.loads((HERE / "ch06_network.json").read_text(encoding="utf-8"))["nominal_nocooler"]
    q_in = n["q_abs_orbit_avg_W"] + n["P_total_W"] + 8.0 * n["heater_duty"]["battery"]
    q_rad_reported = q_in - 5.0
    out["P6_4"] = {"absorbed_W": n["q_abs_orbit_avg_W"], "dissipated_W": n["P_total_W"],
                   "heater_W": 8.0 * n["heater_duty"]["battery"], "in_W": q_in,
                   "radiated_reported_W": q_rad_reported, "imbalance_W": q_in - q_rad_reported,
                   "imbalance_fraction": (q_in - q_rad_reported) / q_in}

    m = Model()
    inp = m.orbit_inputs(-30.44, ENV["nominal"])
    Pn = loads("nominal_nocooler")
    base = stats(m.periodic(inp, Pn, HEATERS)["T"], m.names)
    ov = {("G", p, "structure"): 1000.0 for p in ("panel_px", "panel_mx", "panel_py", "panel_my")}
    mm = Model(overrides=ov)
    r = mm.periodic(mm.orbit_inputs(-30.44, ENV["nominal"]), Pn, HEATERS)
    sm = stats(r["T"], mm.names)
    out["P6_5"] = {"base": {k: base[k] for k in ("structure", "panel_px", "panel_my", "obc", "battery")},
                   "merged": {k: sm[k] for k in ("structure", "panel_px", "panel_my", "obc", "battery")},
                   "battery_duty_merged": r["duty"]["battery"]}

    Pc = dict(Pn); Pc["structure"] += 15.0
    rc = m.periodic(inp, Pc, HEATERS)
    sc = stats(rc["T"], m.names)
    out["P6_6"] = {"cooler_on": {k: sc[k]["mean"] for k in ("structure", "obc", "battery", "payload", "aocs")},
                   "cooler_off": {k: base[k]["mean"] for k in ("structure", "obc", "battery", "payload", "aocs")},
                   "structure_rise_K": sc["structure"]["mean"] - base["structure"]["mean"],
                   "K_per_W": (sc["structure"]["mean"] - base["structure"]["mean"]) / 15.0,
                   "battery_duty_on": rc["duty"]["battery"]}

    # P6.7 step counts and a timed comparison of one orbit: explicit (sim rule) vs implicit (60 s)
    out["P6_7"] = st["steps_per_orbit"]
    T0 = rc["T"][-1]
    Pv = np.zeros(len(m.names))
    for k, v in Pn.items():
        Pv[m.idx[k]] += v
    q = inp["q_abs"]
    N = q.shape[0]
    dt_ex = min(st["sim_rule"]["dt_max_s"], st["sim_rule"]["max_step_s"])
    t0 = time.perf_counter()
    T = T0.copy()
    n_ex = 0
    t = 0.0
    while t < PERIOD_S:
        k = int(t / PERIOD_S * N) % N
        T = T + dt_ex * m.net_flow(T, q[k], Pv) / m.C
        t += dt_ex
        n_ex += 1
    t_ex = time.perf_counter() - t0
    t0 = time.perf_counter()
    T2 = T0.copy()
    n_im = 0
    for s in range(math.ceil(PERIOD_S / 60.0)):
        k = int(s * 60.0 / PERIOD_S * N) % N
        Tn = T2.copy()
        for _ in range(6):
            rr = m.C / 60.0 * (Tn - T2) - m.net_flow(Tn, q[k], Pv)
            Tn += np.linalg.solve(np.diag(m.C / 60.0) - m.jacobian(Tn), -rr)
        T2 = Tn
        n_im += 1
    t_im = time.perf_counter() - t0
    # reference: backward Euler at 1 s from the same start, same load indexing
    T3 = T0.copy()
    for s1 in range(int(round(PERIOD_S))):
        k = int(s1 / PERIOD_S * N) % N
        Tn = T3.copy()
        for _ in range(4):
            rr = m.C * (Tn - T3) - m.net_flow(Tn, q[k], Pv)
            Tn += np.linalg.solve(np.diag(m.C) - m.jacobian(Tn), -rr)
        T3 = Tn
    out["P6_7"].update({"explicit_vs_ref_K": float(np.max(np.abs(T - T3))),
                        "implicit60_vs_ref_K": float(np.max(np.abs(T2 - T3))),"explicit_steps": n_ex, "implicit_steps": n_im, "explicit_dt_s": dt_ex,
                        "end_of_orbit_diff_K": float(np.max(np.abs(T - T2))),
                        "wall_explicit_ms": 1000 * t_ex, "wall_implicit_ms": 1000 * t_im})
    (HERE / "ch06_problems.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, default=float))

#!/usr/bin/env python3
"""S2 Chapter 6, WE6.2: explicit stability limit and stiffness of the EOSAT-1 network.

  * Node time constants tau_i = C_i / (sum_j G_ij + 4 sigma T^3 (sum_j R_ij + eps A_i))
    at a reference temperature (the book's definition, Chapter 5).
  * The simulator's sub-step rule: dt <= 0.4 x min tau with the internal-radiation
    sum doubled (thermal_network.py max_stable_step).
  * Exact explicit-Euler limit for the linearised network: dt < 2 / |lambda|_max,
    lambda the eigenvalues of C^-1 J (J the Jacobian, symmetric; C^-1 J has real
    negative eigenvalues).  Check: Gershgorin bound 2 / max_i(sum |J_ij| / C_i) <= exact.
  * Stiffness ratio |lambda|_max / |lambda|_min.
  * Two-node demonstration for Figure 6.2 (panel_pz on the structure, radiation
    linearised): explicit Euler at 0.9, 1.0 and 1.1 x the exact limit.
  * Step counts per orbit: explicit at the simulator's rule vs implicit Euler at 60 s.

Run: python3 ch06_stiffness.py -> ch06_stiffness.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ch06_network import Model, SIGMA, K0, PERIOD_S, NET

HERE = Path(__file__).resolve().parent
T_REF = 288.15


def main() -> dict:
    m = Model()
    tau = m.taus(T_REF)
    # simulator rule (max_stable_step): internal radiation counted twice, T floored at 200 K
    T3 = T_REF ** 3
    k_sim = m.G.sum(1) + 4 * SIGMA * T3 * (2 * m.R.sum(1) + m.emit)
    tau_sim = m.C / k_sim
    frac = NET["integration"]["stability_fraction"]
    dt_sim = frac * tau_sim.min()
    J = m.jacobian(np.full(len(m.names), T_REF))
    A = J / m.C[:, None]
    lam = np.linalg.eigvals(A)
    lam_r = np.sort(-lam.real)
    dt_exact = 2.0 / lam_r.max()
    gersh = 2.0 / np.max(np.sum(np.abs(J), 1) / m.C)
    out = {
        "T_ref_K": T_REF,
        "tau_s": tau,
        "tau_min_node": min(tau, key=tau.get), "tau_min_s": min(tau.values()),
        "tau_max_node": max(tau, key=tau.get), "tau_max_s": max(tau.values()),
        "tau_ratio_max_min": max(tau.values()) / min(tau.values()),
        "sim_rule": {"stability_fraction": frac, "tau_min_sim_s": float(tau_sim.min()),
                     "tau_min_sim_node": m.names[int(np.argmin(tau_sim))], "dt_max_s": float(dt_sim),
                     "max_step_s": NET["integration"]["max_step_s"]},
        "eigen": {"lambda_max_per_s": float(lam_r.max()), "lambda_min_per_s": float(lam_r.min()),
                  "slowest_time_constant_s": float(1 / lam_r.min()),
                  "fastest_time_constant_s": float(1 / lam_r.max()),
                  "stiffness_ratio": float(lam_r.max() / lam_r.min()),
                  "dt_explicit_exact_s": float(dt_exact), "dt_gershgorin_s": float(gersh),
                  "all_real": bool(np.max(np.abs(lam.imag)) < 1e-12)},
        "steps_per_orbit": {"explicit_sim_rule": math.ceil(PERIOD_S / min(dt_sim, NET["integration"]["max_step_s"])),
                            "explicit_exact_limit": math.ceil(PERIOD_S / dt_exact),
                            "implicit_60s": math.ceil(PERIOD_S / 60.0)},
    }
    # single-node limit check: dt_crit = 2 tau for one node on a fixed sink
    out["single_node_check"] = {"tau_s": 100.0, "dt_crit_s": 2 * 100.0,
                                "eigen_dt_crit_s": 2.0 / (1 / 100.0)}

    # two-node demonstration: panel_pz (radiating, linearised) on the structure
    i, j = m.idx["panel_pz"], m.idx["structure"]
    C1, C2 = m.C[i], m.C[j]
    G = m.G[i, j] + 4 * SIGMA * T3 * m.R[i, j]
    h1 = 4 * SIGMA * T3 * m.emit[i]
    h2 = 4 * SIGMA * T3 * m.emit[j]
    A2 = np.array([[-(G + h1) / C1, G / C1], [G / C2, -(G + h2) / C2]])
    l2 = np.sort(-np.linalg.eigvals(A2).real)
    dt2 = 2.0 / l2.max()
    runs = {}
    for f in (0.9, 1.0, 1.1):
        dt = f * dt2
        x = np.array([10.0, 0.0])           # node 1 starts 10 K above equilibrium, node 2 at it
        tr = [x.copy()]
        for _ in range(int(round(3000 / dt))):
            x = x + dt * (A2 @ x)
            tr.append(x.copy())
        runs[f"{f:.1f}"] = {"dt_s": dt, "t_s": [k * dt for k in range(len(tr))],
                            "x1_K": [float(v[0]) for v in tr]}
    # exact solution for reference
    t_ex = np.linspace(0, 3000, 601)
    w, V = np.linalg.eig(A2)
    c = np.linalg.solve(V, np.array([10.0, 0.0]))
    x_ex = (V @ (c[:, None] * np.exp(np.outer(w, t_ex)))).real
    out["two_node"] = {"C1_J_per_K": C1, "C2_J_per_K": C2, "G_W_per_K": G, "h1_W_per_K": h1,
                       "h2_W_per_K": h2, "lambda_per_s": l2.tolist(), "dt_crit_s": dt2,
                       "tau1_alone_s": C1 / (G + h1), "runs": runs,
                       "exact": {"t_s": t_ex.tolist(), "x1_K": x_ex[0].tolist()}}
    (HERE / "ch06_stiffness.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    for k, v in sorted(o["tau_s"].items(), key=lambda kv: kv[1]):
        print(f"  tau {k:10s} {v:9.1f} s")
    print({k: v for k, v in o.items() if k not in ("tau_s", "two_node")})
    t = o["two_node"]
    print("two-node", {k: t[k] for k in ("C1_J_per_K", "G_W_per_K", "h1_W_per_K", "h2_W_per_K", "lambda_per_s", "dt_crit_s", "tau1_alone_s")})

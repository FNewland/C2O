#!/usr/bin/env python3
"""S2 Chapter 6: discretisation convergence on the one-dimensional slab benchmark.

A slab of thickness L, adiabatic at x = 0, starts uniform at theta = 1 and has
its face x = L held at theta = 0 from t = 0.  Exact solution (separation of
variables):
    theta(x, Fo) = sum_n 2 (-1)^n / lambda_n  cos(lambda_n x / L) exp(-lambda_n^2 Fo),
    lambda_n = (2n + 1) pi / 2,   Fo = a t / L^2.
The lumped model splits the slab into k equal nodes (centre nodes, conductance
k A / dx between neighbours, k A / (dx / 2) from the last node to the face).
Time is integrated exactly with the matrix exponential, so the error shown is
the spatial (node-breakdown) error only.

Error metric: max over 0.05 <= Fo <= 1.5 of |theta_model(node 1) - theta_exact(x_1)|
and of the adiabatic-face temperature estimate.  Checks: (1) the error falls as
1/k^2 (second-order central differences) - fitted slope reported; (2) the
k = 1 model reproduces the closed-form single-node decay exp(-2 Fo).

Also gives a physical reading: a 10 mm aluminium plate and a 1.6 mm FR4 board.

Run: python3 ch06_slab_benchmark.py -> ch06_slab_benchmark.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
FO = np.linspace(0.05, 1.5, 300)


def exact(xi: float, fo: np.ndarray, n_terms: int = 200) -> np.ndarray:
    s = np.zeros_like(fo)
    for n in range(n_terms):
        lam = (2 * n + 1) * math.pi / 2
        s += 2 * (-1) ** n / lam * math.cos(lam * xi) * np.exp(-lam * lam * fo)
    return s


def lumped(k: int) -> tuple[np.ndarray, np.ndarray]:
    """Return theta(Fo) for all k nodes, nondimensional (L = 1, a = 1)."""
    dx = 1.0 / k
    C = dx * np.ones(k)                  # rho c A dx with rho c A = 1
    A = np.zeros((k, k))
    g = 1.0 / dx
    for i in range(k - 1):
        A[i, i] -= g; A[i + 1, i + 1] -= g
        A[i, i + 1] += g; A[i + 1, i] += g
    A[k - 1, k - 1] -= 1.0 / (dx / 2)    # to the fixed face
    M = A / C[:, None]
    x0 = np.ones(k)
    th = np.array([expm(M * f) @ x0 for f in FO])
    xc = (np.arange(k) + 0.5) * dx
    return th, xc


def main() -> dict:
    res = {}
    ks = [1, 2, 3, 4, 5, 6, 8, 10, 16, 32]
    for k in ks:
        th, xc = lumped(k)
        err_node1 = np.max(np.abs(th[:, 0] - exact(xc[0], FO)))
        err_face = np.max(np.abs(th[:, 0] - exact(0.0, FO)))   # node 1 used as the face estimate
        res[k] = {"err_node1": float(err_node1), "err_face_by_node1": float(err_face)}
    k1, _ = lumped(1)
    single_check = float(np.max(np.abs(k1[:, 0] - np.exp(-2 * FO))))
    big = [k for k in ks if k >= 4]
    slope = float(np.polyfit(np.log(big), np.log([res[k]["err_node1"] for k in big]), 1)[0])
    k_1pct = next(k for k in range(1, 200) if np.max(np.abs(lumped(k)[0][:, 0] - exact((0.5) / k, FO))) < 0.01)
    # physical readings: time for Fo = 1
    al = {"k": 155.9, "rho": 2700.0, "cp": 896.0, "L": 0.010}   # 6061 at 293 K (ch05 NIST fit), cp tcs.yaml
    fr4 = {"k": 0.6, "rho": 1850.0, "cp": 1100.0, "L": 0.0016}   # [ASSUMPTION] through-thickness FR4
    t_fo1 = {name: d["rho"] * d["cp"] * d["L"] ** 2 / d["k"] for name, d in (("al_10mm", al), ("fr4_1p6mm", fr4))}
    out = {"errors": res, "k1_vs_single_node_closed_form": single_check, "fitted_order": slope,
           "k_for_1pct_node1": k_1pct, "time_for_Fo1_s": t_fo1,
           "curves": {str(k): {"Fo": FO.tolist(), "theta_node1": lumped(k)[0][:, 0].tolist()} for k in (1, 2, 4, 10)},
           "exact_face": exact(0.0, FO).tolist()}
    (HERE / "ch06_slab_benchmark.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    for k, v in o["errors"].items():
        print(f"k={k:3d}  err node1 {v['err_node1']:.5f}   face-by-node1 {v['err_face_by_node1']:.5f}")
    print("k=1 vs exp(-2Fo):", o["k1_vs_single_node_closed_form"], " order", o["fitted_order"],
          " k for 1%:", o["k_for_1pct_node1"], " t(Fo=1):", o["time_for_Fo1_s"])

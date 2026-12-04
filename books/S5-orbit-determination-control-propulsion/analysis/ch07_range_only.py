#!/usr/bin/env python3
"""S5 Ch 7 -- GPS-denied orbit determination of EOSAT-1 from two-way range at the five stations.

Truth: numerical two-body + J2-J4 + drag, B = 77.9 kg/m^2, density 1.3 x the design density (unknown
to the filter), from the SGP4 epoch state. Measurements (X2): one range per 10 s per station above its
5 deg mask, white noise 10 m, plus a constant bias per station drawn from N(0, 5 m) each run.
Model: same force model at the design density, drag scale k estimated (7 parameters), station biases
NOT estimated but carried as consider parameters (consider covariance, [NAV-BP]).

R1  Range samples in a 1-day and a 3-day arc.
R2  Formal (noise-only) and consider 1-sigma position, RIC, at the arc end; estimated k and its sigma.
R3  Monte Carlo (5 runs for the 1-day arc, 3 for the 3-day arc): actual RMS position error at the arc end against the consider sigma.
R4  Prediction 24 h past the end of the 1-day arc: consider 1-sigma along-track and the actual error.

Run: python3 -I ch07_range_only.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402

DT = 10.0
SIG, SIG_B = 10.0, 5.0
RHO_TRUE = 1.3


def setup(days):
    times = np.arange(0.0, days * 86400 + 0.1, DT)
    Xs, _ = O.sgp4_truth(np.array([0.0]))
    Xt = O.propagate(Xs[0], times, kdrag=1.0, rho_scale=RHO_TRUE)
    sta = O.stations()
    vis, pos = O.range_visibility(Xt, times, sta)
    keep = vis.any(axis=1)
    keep[0] = True
    return times[keep], Xt[keep], vis[keep], pos[keep], Xs[0], sta


def solve(times, Xt, vis, pos, x_epoch_true, rng):
    S = vis.shape[1]
    bias = rng.normal(0, SIG_B, S)
    z = []
    for k in range(len(times)):
        if not vis[k].any():
            z.append(None); continue
        js = np.where(vis[k])[0]
        z.append(np.array([np.linalg.norm(Xt[k, :3] - pos[k, j]) + bias[j] + rng.normal(0, SIG) for j in js]))

    def H(k, X):
        js = np.where(vis[k])[0]
        h, Hs = [], []
        for j in js:
            d = X[:3] - pos[k, j]
            rr = np.linalg.norm(d)
            h.append(rr); Hs.append(np.concatenate([d / rr, np.zeros(3)]))
        return np.array(h), np.array(Hs)

    W = [None if zz is None else np.eye(len(zz)) / SIG**2 for zz in z]
    x0 = np.concatenate([x_epoch_true[:3] + rng.normal(0, 200, 3), x_epoch_true[3:] + rng.normal(0, 0.2, 3), [1.0]])
    x, P, res, hist = O.batch_ls(x0, times, z, H, W, n_iter=6)
    # consider covariance for the station biases
    X, PHI = O.propagate_stm(x, times)
    Lam = np.zeros((7, 7)); C = np.zeros((7, S))
    for k in range(len(times)):
        if z[k] is None:
            continue
        js = np.where(vis[k])[0]
        _, Hs = H(k, X[k])
        Hk = np.zeros((len(js), 7)); Hk[:, :6] = Hs
        Hx = Hk @ PHI[k]
        Hb = np.zeros((len(js), S))
        for i, j in enumerate(js):
            Hb[i, j] = 1.0
        Lam += Hx.T @ Hx / SIG**2
        C += Hx.T @ Hb / SIG**2
    Pn = np.linalg.inv(Lam)
    Sx = Pn @ C
    Pc = Pn + Sx @ (np.eye(S) * SIG_B**2) @ Sx.T
    return x, Pn, Pc, PHI, X


def main():
    rng = np.random.default_rng(21)
    for days in (1, 3):
        times, Xt, vis, pos, xs0, sta = setup(days)
        n_meas = int(vis.sum())
        print(f"R1 {days}-day arc: {n_meas} range measurements")
        errs, k_est = [], []
        for run in range(5 if days == 1 else 3):
            x, Pn, Pc, PHI, X = solve(times, Xt, vis, pos, xs0, rng)
            C = O.ric_matrix(Xt[-1, :3], Xt[-1, 3:])
            e = C @ (X[-1, :3] - Xt[-1, :3])
            errs.append(e); k_est.append(x[6])
            if run == 0:
                Pend_n = PHI[-1] @ Pn @ PHI[-1].T
                Pend_c = PHI[-1] @ Pc @ PHI[-1].T
                sn = np.sqrt(np.diag(C @ Pend_n[:3, :3] @ C.T))
                sc = np.sqrt(np.diag(C @ Pend_c[:3, :3] @ C.T))
                print(f"R2 {days}-day: formal 1-sigma RIC at arc end {np.round(sn, 1)} m (3D {np.linalg.norm(sn):.1f}); "
                      f"consider {np.round(sc, 1)} m (3D {np.linalg.norm(sc):.1f}); k = {x[6]:.3f} +/- "
                      f"{math.sqrt(Pc[6, 6]):.3f} (truth 1.3)")
                if days == 1:
                    # R4 prediction 24 h past arc end
                    tp = np.array([times[0], times[-1], times[-1] + 86400.0])
                    Xp, PHp = O.propagate_stm(x, tp)
                    Xtp = O.propagate(xs0, np.array([0.0, tp[-1]]), kdrag=1.0, rho_scale=RHO_TRUE)[-1]
                    Pp = PHp[-1] @ Pc @ PHp[-1].T
                    Cp = O.ric_matrix(Xtp[:3], Xtp[3:])
                    sp = np.sqrt(np.diag(Cp @ Pp[:3, :3] @ Cp.T))
                    ep = Cp @ (Xp[-1, :3] - Xtp[:3])
                    print(f"R4 prediction +24 h: consider 1-sigma RIC {np.round(sp, 1)} m; actual {np.round(ep, 1)} m")
        errs = np.array(errs)
        print(f"R3 {days}-day: Monte Carlo RMS error RIC at arc end {np.round(np.sqrt(np.mean(errs**2, axis=0)), 1)} m "
              f"(3D {np.sqrt(np.mean(np.sum(errs**2, axis=1))):.1f}); k mean {np.mean(k_est):.3f} sd {np.std(k_est):.3f}")


if __name__ == "__main__":
    main()

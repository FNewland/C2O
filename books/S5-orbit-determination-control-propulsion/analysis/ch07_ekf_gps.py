#!/usr/bin/env python3
"""S5 Ch 7 -- extended Kalman filter on EOSAT-1 GPS fixes, with state noise compensation (SNC).

Truth A (K1-K3): numerical two-body + J2-J4 + drag with the configuration's B = 77.9 kg/m^2 at the
design density, from the SGP4 epoch state; the filter carries no drag, so drag (2.4e-7 m/s^2) is the
unmodelled acceleration that the process noise must cover.
Truth B (K4): SGP4 of the orbit.yaml TLE (the simulator's orbit). Measurements: simulator GPS position model
(8 s, 5 m x PDOP per axis, PDOP 1.2 + N(0, 0.3)). Filter model: two-body + J2-J4 (no drag: Ch 7 B3
shows the data cannot see the configured drag), propagated with one RK4 step per 8 s interval; STM to
second order, Phi = I + A dt + (A dt)^2/2 with A from the central-difference Jacobian.
Process noise (SNC): white acceleration of spectral density sigma_a^2 on each axis,
  Q = sigma_a^2 [[dt^3/3 I, dt^2/2 I], [dt^2/2 I, dt I]].
Initial covariance: 1 km and 1 m/s per axis; initial error drawn from it.

K1  Single run (seed 11), truth A, sigma_a = 5e-7 m/s^2: steady-state formal 1-sigma position (RIC) and the
    actual error statistics after 1 h.
K2  NEES over M = 25 Monte Carlo runs, truth A, for sigma_a = 5e-7, 5e-6, 8e-6, 1.5e-5, 5e-5 m/s^2: mean NEES over the last
    5 h against the two-sided 95 % chi-square bounds for 6 x M degrees of freedom (divided by M), and the
    fraction of epochs inside the bounds.
K5  Steady-state lag of a white-acceleration filter to a constant unmodelled acceleration a_u:
    e ~ a_u / w^2 with w = (sigma_a^2 / (sigma_z^2 dt))^(1/4) (per-axis, constant-velocity limit),
    sigma_z = 5 m x 1.2; compared with the K2 along-track RMS.
K3  NIS (normalised innovation squared) mean for the same tunings (expected 3).
K4  Truth B (SGP4) with sigma_a = 5e-7 and 5e-5: NEES, actual RIC error -- the systematic difference
    between SGP4 theory and the numerical model is not white and breaks the consistency test.

Run: python3 -I ch07_ekf_gps.py [--npz run.npz]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402

DT = 8.0
HOURS = 6.0


def f(y):
    return np.concatenate([y[3:], O.accel(y[:3], y[3:], drag=False)])


def rk4(y, h):
    k1 = f(y); k2 = f(y + 0.5 * h * k1); k3 = f(y + 0.5 * h * k2); k4 = f(y + h * k3)
    return y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def jac(y):
    A = np.zeros((6, 6)); A[:3, 3:] = np.eye(3)
    for i in range(3):
        d = np.zeros(3); d[i] = 1.0
        A[3:, i] = (O.accel(y[:3] + d, y[3:], drag=False) - O.accel(y[:3] - d, y[3:], drag=False)) / 2
    return A


def Qmat(sa, dt):
    Q = np.zeros((6, 6))
    Q[:3, :3] = np.eye(3) * dt**3 / 3; Q[:3, 3:] = Q[3:, :3] = np.eye(3) * dt**2 / 2
    Q[3:, 3:] = np.eye(3) * dt
    return sa * sa * Q


def run(Xt, sa, seed):
    rng = np.random.default_rng(seed)
    n = len(Xt)
    Z, pdop = O.gps_pos_measurements(Xt[:, :3], rng)
    P = np.diag([1e6] * 3 + [1.0] * 3)
    x = Xt[0] + rng.multivariate_normal(np.zeros(6), P)
    H = np.hstack([np.eye(3), np.zeros((3, 3))])
    nees = np.zeros(n); nis = np.zeros(n); err = np.zeros((n, 3)); sig = np.zeros((n, 3))
    Q = Qmat(sa, DT)
    for k in range(n):
        if k > 0:
            A = jac(x)
            Phi = np.eye(6) + A * DT + (A @ A) * DT * DT / 2
            x = rk4(x, DT)
            P = Phi @ P @ Phi.T + Q
        R = np.eye(3) * (5.0 * pdop[k]) ** 2
        nu = Z[k] - x[:3]
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.inv(S)
        x = x + K @ nu
        IKH = np.eye(6) - K @ H
        P = IKH @ P @ IKH.T + K @ R @ K.T          # Joseph form
        e = x - Xt[k]
        nees[k] = e @ np.linalg.solve(P, e)
        nis[k] = nu @ np.linalg.solve(S, nu)
        C = O.ric_matrix(Xt[k, :3], Xt[k, 3:])
        err[k] = C @ e[:3]
        sig[k] = np.sqrt(np.diag(C @ P[:3, :3] @ C.T))
    return nees, nis, err, sig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    times = np.arange(0.0, HOURS * 3600 + 0.1, DT)
    Xs, _ = O.sgp4_truth(times)
    Xt = O.propagate(Xs[0], times, kdrag=1.0)
    nees, nis, err, sig = run(Xt, 5e-7, 11)
    m = times >= 3600
    print(f"K1 sigma_a 5e-7: steady formal 1-sigma RIC (mean after 1 h) {np.round(sig[m].mean(axis=0), 2)} m; "
          f"actual RMS RIC {np.round(np.sqrt(np.mean(err[m]**2, axis=0)), 2)} m")
    if args.npz:
        np.savez(args.npz, t=times, err=err, sig=sig)
    M = 25
    lo, hi = chi2.ppf(0.025, 6 * M) / M, chi2.ppf(0.975, 6 * M) / M
    print(f"K2 95 % NEES bounds for M={M}: [{lo:.2f}, {hi:.2f}] (expected 6)")
    for sa in (5e-7, 5e-6, 8e-6, 1.5e-5, 5e-5):
        NE, NI = [], []
        pos_rms, at_rms = [], []
        for s in range(M):
            ne, ni, er, _ = run(Xt, sa, 100 + s)
            NE.append(ne); NI.append(ni); pos_rms.append(np.sqrt(np.mean(er[m]**2)))
            at_rms.append(np.sqrt(np.mean(er[m, 1]**2)))
        NE = np.mean(NE, axis=0); NI = np.mean(NI, axis=0)
        inside = np.mean((NE[m] >= lo) & (NE[m] <= hi))
        print(f"K2 sigma_a {sa:.1e}: mean NEES (t > 1 h) {NE[m].mean():.2f}; fraction inside bounds {inside:.2f}; "
              f"K3 mean NIS {NI[m].mean():.2f}; actual position RMS per axis {np.mean(pos_rms):.2f} m; "
              f"along-track RMS {np.sqrt(np.mean(np.array(at_rms)**2)):.2f} m")





def k5():
    a_u = 0.5 * O.RHO_REF * 7605.4**2 / O.B_NOM
    for sa in (5e-7, 5e-6, 5e-5):
        w = (sa**2 / ((5.0 * 1.2) ** 2 * DT)) ** 0.25
        print(f"K5 sigma_a {sa:.1e}: bandwidth {w:.2e} rad/s, predicted lag a_u/w^2 = {a_u / w**2:.2f} m "
              f"(a_u = {a_u:.2e} m/s^2)")


def k4():
    times = np.arange(0.0, HOURS * 3600 + 0.1, DT)
    Xs, _ = O.sgp4_truth(times)
    m = times >= 3600
    for sa in (5e-7, 5e-5):
        NE, ER = [], []
        for s in range(10):
            ne, _, er, sg = run(Xs, sa, 300 + s)
            NE.append(ne); ER.append(er)
        ER = np.array(ER)
        print(f"K4 SGP4 truth, sigma_a {sa:.1e}: mean NEES (t > 1 h) {np.mean(NE, axis=0)[m].mean():.0f}; "
              f"actual RMS RIC {np.round(np.sqrt(np.mean(ER[:, m]**2, axis=(0, 1))), 2)} m; formal "
              f"{np.round(sg[m].mean(axis=0), 2)} m")


if __name__ == "__main__":
    main()
    k5()
    k4()

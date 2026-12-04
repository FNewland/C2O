#!/usr/bin/env python3
"""S5 Ch 7 -- batch weighted least squares on 6 h of EOSAT-1 GPS fixes.

Truth: the simulator's orbit, i.e. SGP4 of the orbit.yaml TLE (TEME treated as inertial).
Measurements: the simulator's GPS model (aocs_basic._publish_gps_pvt): position every 8 s (HK SID 12
GPS_NAV interval), per-axis white noise 5 m x PDOP with PDOP drawn as the simulator does after a fix
(1.2 + N(0, 0.3)); each fix weighted with its own telemetered PDOP. Seed 7.
Model: two-body + J2-J4 + drag (configuration's B = 77.9 kg/m^2, design density) with a drag scale
factor k estimated (7 parameters). No a priori.

B1  Converged estimate: iterations, post-fit residual RMS per axis, normalised RMS.
B2  Formal 1-sigma position (RIC) at epoch and at the arc end; actual error against truth.
B3  Estimated drag scale factor k and its sigma (what B the data imply).
B4  The same arc with a Gauss-Markov GPS error (3 m, tau 30 min) [ASSUMPTION] added to the white
    noise: formal sigma versus actual error (covariance realism).
B5  Arc-length check: 2 h and 12 h arcs (formal sigma at epoch).
B7  B1 repeated with SGP4's own WGS-72 constants (mu, R_E, J2-J4) in the model.
B8  Prediction from the 6 h solution: actual RIC error against SGP4 truth at +24 h and +72 h after the
    arc end, and the formal 1-sigma there; actual velocity error at the arc end.
B6  STM check: Phi from the variational equations against a central-difference STM of the trajectory.

Run: python3 -I ch07_batch_gps.py [--npz residuals.npz]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402


def H_pos(k, X):
    return X[:3], np.hstack([np.eye(3), np.zeros((3, 3))])


def fit(hours, seed=7, gm_sigma=0.0, verbose=True, label=""):
    rng = np.random.default_rng(seed)
    times = np.arange(0.0, hours * 3600 + 0.1, 8.0)
    Xt, _ = O.sgp4_truth(times)
    Z, pdop = O.gps_pos_measurements(Xt[:, :3], rng, gm_sigma=gm_sigma)
    W = [np.eye(3) / (5.0 * p) ** 2 for p in pdop]
    x0 = np.concatenate([Z[0], Xt[0, 3:] + rng.normal(0, 0.1, 3), [1.0]])   # first fix + coarse velocity
    x, P, res, hist = O.batch_ls(x0, times, list(Z), H_pos, W, n_iter=10)
    R = np.array(res)
    Xf, PHI = O.propagate_stm(x, times)
    Pend = PHI[-1] @ P @ PHI[-1].T
    C0 = O.ric_matrix(Xt[0, :3], Xt[0, 3:])
    C1 = O.ric_matrix(Xt[-1, :3], Xt[-1, 3:])
    s0 = np.sqrt(np.diag(C0 @ P[:3, :3] @ C0.T))
    s1 = np.sqrt(np.diag(C1 @ Pend[:3, :3] @ C1.T))
    e0 = C0 @ (x[:3] - Xt[0, :3])
    e1 = C1 @ (Xf[-1, :3] - Xt[-1, :3])
    nrms = math.sqrt(np.mean([(r / (5 * p)) ** 2 for r, p in zip(R, pdop)]))
    out = dict(iters=len(hist), rms=np.sqrt(np.mean(R**2, axis=0)), nrms=nrms, s0=s0, s1=s1, e0=e0, e1=e1,
               k=x[6], sk=math.sqrt(P[6, 6]), sv0=np.sqrt(np.diag(C0 @ P[3:6, 3:6] @ C0.T)),
               R=R, pdop=pdop, times=times, P=P, x=x, Xt=Xt)
    if verbose:
        print(f"{label} arc {hours} h: {len(times)} fixes, {out['iters']} iterations; post-fit RMS per axis "
              f"{np.round(out['rms'], 2)} m; normalised RMS {nrms:.3f}")
        print(f"{label}   formal 1-sigma RIC at epoch {np.round(s0, 2)} m (3D {np.linalg.norm(s0):.2f}); "
              f"actual {np.round(e0, 2)} m (3D {np.linalg.norm(e0):.2f})")
        print(f"{label}   formal 1-sigma RIC at arc end {np.round(s1, 2)} m (3D {np.linalg.norm(s1):.2f}); "
              f"actual {np.round(e1, 2)} m (3D {np.linalg.norm(e1):.2f})")
        print(f"{label}   velocity 1-sigma RIC at epoch {np.round(out['sv0']*1e3, 2)} mm/s")
        print(f"{label}   drag scale k = {x[6]:.3f} +/- {out['sk']:.3f} (B implied {77.9/max(x[6],1e-9):.0f} kg/m2)")
    return out


def stm_check():
    l1, l2, _ = O.load_tle()
    times = np.array([0.0, 3600.0])
    Xt, _ = O.sgp4_truth(np.array([0.0]))
    x0 = np.concatenate([Xt[0], [1.0]])
    _, PHI = O.propagate_stm(x0, times)
    num = np.zeros((7, 7))
    steps = [1.0, 1.0, 1.0, 1e-3, 1e-3, 1e-3, 1e-2]
    for i in range(7):
        dp = np.zeros(7); dp[i] = steps[i]
        yp = O.propagate(x0[:6] + dp[:6], times, kdrag=x0[6] + dp[6])[-1]
        ym = O.propagate(x0[:6] - dp[:6], times, kdrag=x0[6] - dp[6])[-1]
        num[:6, i] = (yp - ym) / (2 * steps[i])
    rel = np.max(np.abs(num[:6] - PHI[-1][:6])) / np.max(np.abs(PHI[-1][:6]))
    print(f"B6 STM check over 1 h: max |Phi_var - Phi_fd| / max|Phi| = {rel:.2e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    o = fit(6.0, label="B1-B3")
    print(f"B2 X3 requirement 20 m 3D (1 sigma): formal {np.linalg.norm(o['s0']):.2f} m")
    t_end = o["times"][-1]
    Xf, _ = O.propagate_stm(o["x"], np.array([0.0, t_end]))
    C = O.ric_matrix(o["Xt"][-1, :3], o["Xt"][-1, 3:])
    print(f"B8 actual velocity error RIC at arc end {np.round(C @ (Xf[-1, 3:6] - o['Xt'][-1, 3:]) * 1e3, 2)} mm/s")
    for h in (24, 72):
        tp = np.array([0.0, t_end + h * 3600.0])
        Xp, PH = O.propagate_stm(o["x"], tp)
        Xtp, _ = O.sgp4_truth(tp[-1:])
        C = O.ric_matrix(Xtp[0, :3], Xtp[0, 3:])
        Pp = PH[-1] @ o["P"] @ PH[-1].T
        print(f"B8 prediction +{h} h after arc end: actual RIC {np.round(C @ (Xp[-1, :3] - Xtp[0, :3]), 1)} m; "
              f"formal 1-sigma {np.round(np.sqrt(np.diag(C @ Pp[:3, :3] @ C.T)), 1)} m")
    g = fit(6.0, gm_sigma=3.0, label="B4 (with 3 m Gauss-Markov)")
    for h in (2.0, 12.0):
        fit(h, label=f"B5")
    stm_check()
    saved = (O.MU, O.RE, O.J2, O.J3, O.J4)
    O.MU, O.RE, O.J2, O.J3, O.J4 = 398600.8e9, 6378.135e3, 0.001082616, -0.00000253881, -0.00000165597
    fit(6.0, label="B7 (WGS-72 constants)")
    O.MU, O.RE, O.J2, O.J3, O.J4 = saved
    if args.npz:
        np.savez(args.npz, R=o["R"], pdop=o["pdop"], t=o["times"], Rg=g["R"])


if __name__ == "__main__":
    main()

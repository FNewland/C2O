#!/usr/bin/env python3
"""S5 Ch 7 -- recovering a burn and the thrust scale factor from two GPS orbit determinations.

Scenario: the planner's orbit_manoeuvre activity commands 0.85 m/s prograde (PROP_SET_BURN default in
planning/activity_types.yaml). Truth [ASSUMPTION for the example]: the module delivers 3 % less than
commanded (scale 0.97) and the thrust vector is 0.5 deg off (X4, worst direction: radial). Burn at
t_b = 6 h, treated as impulsive (Ch 9: the finite-burn loss is negligible).
Truth trajectory: numerical two-body + J2-J4 + drag at the design density, B = 77.9 kg/m^2.
OD: batch least squares on the simulator GPS position model (8 s, 5 m x PDOP), 6 h before the burn
(estimate at t_b) and 6 h after (estimate at t_b), each with a drag scale factor.

C1  Estimated delta-v vector in RIC and its 1-sigma (sum of the two velocity covariances).
C2  Thrust scale factor = |dv_est| / 0.85 with 1-sigma; misalignment angle from the radial component.
C3  Semi-major axis change from vis-viva before/after against the analytic 2 a^2 v dv / mu.

Run: python3 -I ch07_burn_calibration.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402

DV_CMD = 0.85
SCALE = 0.97
MIS_DEG = 0.5
TB = 6 * 3600.0


def H_pos(k, X):
    return X[:3], np.hstack([np.eye(3), np.zeros((3, 3))])


def od(times, Xt, rng, t_ref_index):
    Z, pdop = O.gps_pos_measurements(Xt[:, :3], rng)
    W = [np.eye(3) / (5.0 * p) ** 2 for p in pdop]
    x0 = np.concatenate([Z[0], Xt[0, 3:] + rng.normal(0, 0.1, 3), [1.0]])
    x, P, _, _ = O.batch_ls(x0, times, list(Z), H_pos, W, n_iter=10)
    X, PHI = O.propagate_stm(x, times)
    Pk = PHI[t_ref_index] @ P @ PHI[t_ref_index].T
    return X[t_ref_index], Pk


def sma(r, v):
    return 1.0 / (2.0 / np.linalg.norm(r) - np.dot(v, v) / O.MU)


def main():
    rng = np.random.default_rng(31)
    Xs, _ = O.sgp4_truth(np.array([0.0]))
    t1 = np.arange(0.0, TB + 0.1, 8.0)
    X1 = O.propagate(Xs[0], t1)
    rb, vb = X1[-1, :3], X1[-1, 3:]
    C = O.ric_matrix(rb, vb)
    dv_mag = DV_CMD * SCALE
    m = math.radians(MIS_DEG)
    dv_ric = dv_mag * np.array([math.sin(m), math.cos(m), 0.0])
    dv_eci = C.T @ dv_ric
    t2 = np.arange(TB, 2 * TB + 0.1, 8.0)
    X2 = O.propagate(np.concatenate([rb, vb + dv_eci]), t2)
    xa, Pa = od(t1, X1, rng, -1)
    xb, Pb = od(t2, X2, rng, 0)
    dv_est = C @ (xb[3:6] - xa[3:6])
    Pdv = C @ (Pa[3:6, 3:6] + Pb[3:6, 3:6]) @ C.T
    s = np.sqrt(np.diag(Pdv))
    print(f"C1 true dv RIC {np.round(dv_ric*1e3, 2)} mm/s; estimated {np.round(dv_est*1e3, 2)} mm/s; "
          f"1-sigma {np.round(s*1e3, 2)} mm/s")
    mag = np.linalg.norm(dv_est)
    smag = math.sqrt(dv_est @ Pdv @ dv_est) / mag
    print(f"C2 thrust scale factor {mag/DV_CMD:.4f} +/- {smag/DV_CMD:.4f} (truth {SCALE}); misalignment in R-I plane "
          f"{math.degrees(math.atan2(dv_est[0], dv_est[1])):.2f} deg +/- "
          f"{math.degrees(s[0]/mag):.2f} deg (truth {MIS_DEG})")
    a1, a2 = sma(rb, vb), sma(rb, vb + dv_eci)
    v = np.linalg.norm(vb)
    print(f"C3 da (vis-viva, osculating) {(a2-a1):.1f} m; analytic 2 a^2 v dv_t / mu = "
          f"{2*a1*a1*v*dv_ric[1]/O.MU:.1f} m; estimated from OD states {(sma(xb[:3], xb[3:6]) - sma(xa[:3], xa[3:6])):.1f} m")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""S5 Ch 8 -- SGP4 against a numerical propagator for EOSAT-1 over 7 days.

N1  Fit a numerical two-body + J2-J4 trajectory (no drag; the TLE's own drag is negligible, ch08_bstar.py)
    to SGP4 positions of the orbit.yaml TLE every 5 min over day 1 (batch least squares, 6 parameters).
    Fit RMS per axis.
N2  Predict 7 days with both; RIC differences SGP4 minus numerical at days 1, 3, 7 and the maximum.
N3  The same with the configuration's drag in the numerical model (B = 77.9, design density): the
    along-track divergence that results from the B* inconsistency, compared with (3/4) n da/dt t^2.

Run: python3 -I ch08_sgp4_vs_numerical.py [--npz out.npz]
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


def H(k, X):
    return X[:3], np.hstack([np.eye(3), np.zeros((3, 3))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    tfit = np.arange(0.0, 86400.0 + 0.1, 300.0)
    Xs, sat = O.sgp4_truth(tfit)
    x, P, res, hist = O.batch_ls(Xs[0], tfit, list(Xs[:, :3]), H, [np.eye(3)] * len(tfit), drag=False, n_iter=6)
    R = np.array(res)
    print(f"N1 day-1 fit: RMS per axis {np.round(np.sqrt(np.mean(R**2, axis=0)), 2)} m, max |res| {np.abs(R).max():.1f} m")
    tp = np.arange(0.0, 7 * 86400.0 + 0.1, 300.0)
    Xsp, _ = O.sgp4_truth(tp, sat)
    out = {}
    for label, drag in (("no drag", False), ("configured drag", True)):
        Xn = O.propagate(x, tp, drag=drag)
        ric = np.array([O.ric_matrix(Xsp[k, :3], Xsp[k, 3:]) @ (Xsp[k, :3] - Xn[k, :3]) for k in range(len(tp))])
        out[label] = ric
        for d in (1, 3, 7):
            k = int(d * 86400 / 300)
            print(f"N2 {label}: day {d}: SGP4 - numerical RIC {np.round(ric[k] / 1e3, 3)} km")
        print(f"N2 {label}: max |radial| {np.abs(ric[:, 0]).max():.0f} m, max |along| {np.abs(ric[:, 1]).max():.0f} m, "
              f"max |cross| {np.abs(ric[:, 2]).max():.0f} m")
    # review 2026-12-03: mean motion from the TLE (Kepler a), per the book's rule 1 (Ch 1 §1.4.1); was R_E + 513 km
    n = 15.24 * 2 * math.pi / 86400.0
    for d in (1, 3, 7):
        t = d * 86400.0
        print(f"N3 (3/4) n |da/dt| t^2 with 37.49 - 1.45 m/day at day {d}: {0.75*n*(36.04/86400)*t*t/1e3:.1f} km")
    if args.npz:
        np.savez(args.npz, t=tp, ric_nodrag=out["no drag"], ric_drag=out["configured drag"])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""S5 Ch 8 -- a 72-hour CCSDS OEM (KVN) with covariance for EOSAT-1, for a screening service.

State and covariance at t0: the Ch 7 six-hour GPS batch solution (ch07_batch_gps.fit, seed 7), with
three changes for delivery to a screening service [method from NAV-BP covariance realism, values as
stated]:
  - the drag scale is reset to the configured value (k = 1, B = 77.9 kg/m^2), because the ephemeris must
    predict the spacecraft's physics, not the SGP4 orbit's (Ch 8 finding on B*);
  - its variance is set to (0.20 k)^2: a 20 % (1 sigma) density forecast error over the span,
    with its cross-covariances zeroed;
  - a 7 m position floor is added at epoch in the along-track and cross-track directions only (the
    actual error of the batch, B1-B3). A radial floor uncorrelated with velocity would imply a
    semi-major-axis error of about 2 x 7 m and a spurious along-track growth of about 2 km per day;
    O4 shows it.
Propagated with the 7x7 STM of the Ch 7 force model at the design density.

O1  Along-track, radial and cross-track 1-sigma at +24 h and +72 h, against X3 (1 km at 24 h, 5 km at 72 h).
O2  Same with the geometry-based B = 21.3 kg/m^2 (drag scale 3.66 x, ch05_projected_area.py).
O4  As O1 with the 7 m floor also applied radially (the mistake described above).
O3  The OEM header, the first two ephemeris lines and the first covariance block (lower triangle, km and
    km/s, CCSDS 502.0-B-3 KVN), printed; --out writes the whole 72 h message at 60 s.

Run: python3 -I ch08_write_oem.py [--out file.oem]
"""
from __future__ import annotations

import argparse
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402
import ch07_batch_gps as BG  # noqa: E402

STEP = 60.0
HOURS = 72


def covariance_history(x0, P0, k_nom, times, radial_floor=False):
    C0 = O.ric_matrix(x0[:3], x0[3:])
    P = P0.copy()
    P[6, :] = 0.0; P[:, 6] = 0.0; P[6, 6] = (0.2 * k_nom) ** 2
    P[:3, :3] += C0.T @ np.diag([49.0 if radial_floor else 0.0, 49.0, 49.0]) @ C0
    X, PHI = O.propagate_stm(np.concatenate([x0, [k_nom]]), times)
    return X, [F @ P @ F.T for F in PHI]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    sol = BG.fit(6.0, verbose=False)
    x0, P0 = sol["x"][:6], sol["P"]
    times = np.arange(0.0, HOURS * 3600 + 0.1, STEP)
    for label, k in (("B = 77.9", 1.0), ("B = 21.3", 77.9 / 21.29)):
        X, Ps = covariance_history(x0, P0, k, times)
        for h in (24, 72):
            i = int(h * 3600 / STEP)
            C = O.ric_matrix(X[i, :3], X[i, 3:6])
            s = np.sqrt(np.diag(C @ Ps[i][:3, :3] @ C.T))
            print(f"O1/O2 {label}: +{h} h 1-sigma RIC {np.round(s, 0)} m")
        if k == 1.0:
            Xk, Pk = X, Ps
    X4, P4 = covariance_history(x0, P0, 1.0, times, radial_floor=True)
    i = int(24 * 3600 / STEP)
    C = O.ric_matrix(X4[i, :3], X4[i, 3:6])
    print(f"O4 radial floor included: +24 h 1-sigma RIC {np.round(np.sqrt(np.diag(C @ P4[i][:3, :3] @ C.T)), 0)} m")
    lines = ["CCSDS_OEM_VERS = 3.0",
             "CREATION_DATE = 2026-08-20T12:30:00",
             "ORIGINATOR = EOSAT-1 FLIGHT DYNAMICS",
             "", "META_START",
             "OBJECT_NAME = EOSAT-1", "OBJECT_ID = 2026-001A", "CENTER_NAME = EARTH",
             "REF_FRAME = TEME", "TIME_SYSTEM = UTC",
             "START_TIME = 2026-08-20T12:00:00.000", "USEABLE_START_TIME = 2026-08-20T12:00:00.000",
             "USEABLE_STOP_TIME = 2026-08-23T12:00:00.000", "STOP_TIME = 2026-08-23T12:00:00.000",
             "INTERPOLATION = HERMITE", "INTERPOLATION_DEGREE = 7", "META_STOP", ""]
    eph = []
    for t, x in zip(times, Xk):
        ep = (O.T0 + timedelta(seconds=float(t))).strftime("%Y-%m-%dT%H:%M:%S.000")
        eph.append(f"{ep} " + " ".join(f"{v/1e3:.6f}" for v in x[:6]))
    cov = ["COVARIANCE_START"]
    for t_idx in range(0, len(times), int(3600 / STEP)):
        ep = (O.T0 + timedelta(seconds=float(times[t_idx]))).strftime("%Y-%m-%dT%H:%M:%S.000")
        Pkm = Pk[t_idx][:6, :6] / 1e6
        cov += [f"EPOCH = {ep}", "COV_REF_FRAME = TEME"]
        for i in range(6):
            cov.append(" ".join(f"{Pkm[i, j]: .7e}" for j in range(i + 1)))
    cov.append("COVARIANCE_STOP")
    print("O3 excerpt:")
    print("\n".join(lines + eph[:2] + ["..."] + cov[:9] + ["..."]))
    print(f"O3 full message: {len(eph)} ephemeris lines, {(len(cov)-2)//8} covariance blocks")
    if args.out:
        args.out.write_text("\n".join(lines + eph + [""] + cov) + "\n")


if __name__ == "__main__":
    main()

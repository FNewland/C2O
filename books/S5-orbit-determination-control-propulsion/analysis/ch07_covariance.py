#!/usr/bin/env python3
"""S5 Ch 7 -- covariance analysis: how many stations (passes per day) does range-only OD need?

Linear covariance analysis about the truth trajectory of ch07_range_only.py (1-day arc, range every 10 s
above the 5 deg mask, sigma 10 m white, 5 m station biases as consider parameters, state + drag scale
estimated). Station sets are built up in order of passes per day: Svalbard, + Troll, + Inuvik,
+ Iqaluit, + O'Higgins.

V1  Passes per day, measurements, consider 1-sigma 3D position at the arc end, and the 1-sigma
    along-track at +24 h from the propagated consider covariance.
V2  Total predicted along-track 1-sigma at +24 h including a 20 % (1 sigma) density error over the
    prediction day (ch05_density_error_alongtrack.py E2: 536 m for B = 77.9, 1962 m for B = 21.3),
    added in quadrature, against X3 (1 km at 24 h).

Run: python3 -I ch07_covariance.py [--npz out.npz]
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
import ch07_range_only as RO  # noqa: E402

ORDER = ["Svalbard", "Troll", "Inuvik", "Iqaluit", "O'Higgins"]
DENS_24H = {"B=77.9": 536.3, "B=21.3": 1962.2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    times, Xt, vis, pos, xs0, sta = RO.setup(1)
    names = [s[0] for s in sta]
    x_true = np.concatenate([xs0, [RO.RHO_TRUE]])
    X, PHI = O.propagate_stm(x_true, times, rho_scale=1.0)
    tp = np.array([0.0, times[-1] + 86400.0])
    _, PHp = O.propagate_stm(x_true, tp)
    Xtp = O.propagate(xs0, tp, kdrag=RO.RHO_TRUE)[-1]
    Cend = O.ric_matrix(Xt[-1, :3], Xt[-1, 3:])
    Cp = O.ric_matrix(Xtp[:3], Xtp[3:])
    rows = []
    for m in range(1, 6):
        use = [names.index(n) for n in ORDER[:m]]
        S = len(use)
        Lam = np.zeros((7, 7)); C = np.zeros((7, S)); nmeas = 0
        for k in range(len(times)):
            for i, j in enumerate(use):
                if not vis[k, j]:
                    continue
                d = X[k, :3] - pos[k, j]
                Hk = np.zeros(7); Hk[:3] = d / np.linalg.norm(d)
                Hx = Hk @ PHI[k]
                Lam += np.outer(Hx, Hx) / RO.SIG**2
                hb = np.zeros(S); hb[i] = 1.0
                C += np.outer(Hx, hb) / RO.SIG**2
                nmeas += 1
        Pn = np.linalg.inv(Lam)
        Sx = Pn @ C
        Pc = Pn + Sx @ Sx.T * RO.SIG_B**2
        Pe = PHI[-1] @ Pc @ PHI[-1].T
        Pp = PHp[-1] @ Pc @ PHp[-1].T
        s_end = math.sqrt(np.trace(Pe[:3, :3]))
        s_at = math.sqrt((Cp @ Pp[:3, :3] @ Cp.T)[1, 1])
        passes = {"Svalbard": 13.0, "Troll": 11.0, "Inuvik": 10.5, "Iqaluit": 9.0, "O'Higgins": 8.0}
        ppd = sum(passes[n] for n in ORDER[:m])
        tot = {k: math.sqrt(s_at**2 + v**2) for k, v in DENS_24H.items()}
        rows.append((m, ppd, nmeas, s_end, s_at, tot["B=77.9"], tot["B=21.3"]))
        print(f"V1 {m} station(s) ({' + '.join(ORDER[:m])}): {ppd:.1f} passes/day, {nmeas} ranges; consider 1-sigma 3D "
              f"at arc end {s_end:.1f} m; along-track +24 h {s_at:.1f} m; V2 with density error: "
              f"{tot['B=77.9']:.0f} m (B 77.9), {tot['B=21.3']:.0f} m (B 21.3)")
    if args.npz:
        np.savez(args.npz, rows=np.array(rows))


if __name__ == "__main__":
    main()

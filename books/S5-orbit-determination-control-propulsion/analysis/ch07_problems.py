#!/usr/bin/env python3
"""S5 Ch 7 -- numerical answers to problems P7.2-P7.9 and derived numbers quoted in the text."""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import chi2


def main():
    z = np.array([10.2, 9.8, 10.5]); s = 0.5
    print(f"P7.2 no a priori: x = {z.mean():.3f}, sigma = {s/math.sqrt(3):.3f}")
    for xb, sb in ((9.5, 0.5), (9.5, 0.1)):
        info = 3 / s**2 + 1 / sb**2
        x = (z.sum() / s**2 + xb / sb**2) / info
        print(f"P7.2/7.3 a priori {xb} +/- {sb}: x = {x:.3f}, sigma = {1/math.sqrt(info):.3f}")
    a_u = 0.2 * 2.39e-7
    sz, dt = 6.0, 8.0
    w = math.sqrt(a_u / 1.0)
    sa = w**2 * sz * math.sqrt(dt)
    print(f"P7.5 a_u {a_u:.2e} m/s2: bandwidth for 1 m lag {w:.2e} rad/s -> sigma_a {sa:.2e} m/s2")
    e = np.array([3.0, -2.0, 1.0]); P = np.diag([4.0, 4.0, 1.0])
    nees = e @ np.linalg.solve(P, e)
    print(f"P7.6 NEES {nees:.2f}; 95 % two-sided chi2(3) bounds [{chi2.ppf(0.025,3):.3f}, {chi2.ppf(0.975,3):.2f}]")
    n_orb = 86400 / 5669.3
    print(f"P7.7 sigma_a(sma) 1 m -> along-track after 24 h = 3 pi x 1 m x {n_orb:.2f} orbits = {3*math.pi*n_orb:.0f} m")
    sv = 0.3e-3
    print(f"P7.9 scale-factor sigma = sqrt(2) x 0.3 mm/s / 0.85 m/s = {math.sqrt(2)*sv/0.85:.5f}")
    # text numbers
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ch07_odlib as O
    worst = 0.0
    for r in (np.array([3000e3, -4000e3, 5200e3]), np.array([6871e3, 0, 0]), np.array([0, 1000e3, 6800e3])):
        a = O.accel(r, np.zeros(3), drag=False)
        g = np.array([(O.potential(r + d) - O.potential(r - d)) / 2 for d in np.eye(3)])
        worst = max(worst, float(np.max(np.abs(a - g))))
    print(f"T accel vs numerical gradient of the J2-J4 potential: max difference {worst:.1e} m/s2")
    print(f"T 13.3 mm/s / 850 mm/s = {13.31/850*100:.1f} %")
    print(f"T formal vs actual 3D at epoch: 7.04 / 0.38 = {7.04/0.38:.1f}")
    print(f"T NEES M=25 bounds: [{chi2.ppf(0.025,150)/25:.2f}, {chi2.ppf(0.975,150)/25:.2f}]")
    print(f"T dv sigma ratio along-track: 0.12 mm/s / 824.47 mm/s = {0.12/824.47*100:.3f} %")


if __name__ == "__main__":
    main()

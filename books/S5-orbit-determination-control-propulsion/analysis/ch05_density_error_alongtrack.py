#!/usr/bin/env python3
"""S5 Ch 5 -- along-track prediction error caused by a density error.

E1  Decay rate at 513 km, design density, B = 77.9 kg/m^2: da/dt per day.
E2  Closed form: a fractional density error k gives delta(adot) = k*adot, and
    the along-track error grows as s(t) = (3/4) n delta(adot) t^2.
    Evaluated for k = 0.20 at t = 24 h, for B = 77.9 and for the geometry-based
    B = 21.29 kg/m^2 (ch05_projected_area.py), and at 72 h.
E3  Numerical check: integrate two-body + drag (non-rotating atmosphere,
    constant density) for 24 h with rho and 1.2 rho from the same state;
    along-track separation from the angle between the two position vectors.
E4  Storm: density x1.51 (Ap 100, ch05_density.py D4) for 2 days -> extra
    decay of a and along-track shift after the 2 days.

Run: python3 -I ch05_density_error_alongtrack.py
"""
from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp

MU = 398600.4418e9
RE = 6378.137e3
RHO = 6.45e-13
A0 = RE + 513e3


def rhs(t, y, B, rho):
    r, v = y[:3], y[3:]
    rn = np.linalg.norm(r)
    vn = np.linalg.norm(v)
    acc = -MU * r / rn**3 - 0.5 * rho * vn * v / B
    return np.concatenate([v, acc])


def along_track_numeric(B, k, t_end):
    y0 = np.array([A0, 0, 0, 0, math.sqrt(MU / A0), 0])
    kw = dict(rtol=1e-12, atol=1e-6, max_step=60.0)
    s1 = solve_ivp(rhs, (0, t_end), y0, args=(B, RHO), **kw)
    s2 = solve_ivp(rhs, (0, t_end), y0, args=(B, RHO * (1 + k)), **kw)
    r1, r2 = s1.y[:3, -1], s2.y[:3, -1]
    ang = math.atan2(np.linalg.norm(np.cross(r1, r2)), np.dot(r1, r2))
    return ang * np.linalg.norm(r1)


def main():
    n = math.sqrt(MU / A0**3)
    for B in (77.9, 21.29):
        adot = -RHO * math.sqrt(MU * A0) / B                 # m/s
        print(f"E1 B={B}: da/dt = {adot*86400:.2f} m/day, per orbit {adot*2*math.pi/n:.3f} m")
        for t_h in (24, 72):
            t = t_h * 3600.0
            s = 0.75 * n * abs(0.2 * adot) * t * t
            print(f"E2 B={B}: 20 % density error, s({t_h} h) closed form = {s:.1f} m")
        s_num = along_track_numeric(B, 0.2, 86400.0)
        print(f"E3 B={B}: numerical 24 h along-track separation = {s_num:.1f} m")
    # storm
    B = 77.9
    adot = -RHO * math.sqrt(MU * A0) / B
    k, T = 0.51, 2 * 86400.0
    da = k * adot * T
    s = 0.75 * n * abs(k * adot) * T * T
    print(f"E4 storm x1.51 for 2 days, B={B}: extra da = {da:.1f} m, along-track shift after 2 days = {s:.0f} m")
    B = 21.29
    adot = -RHO * math.sqrt(MU * A0) / B
    print(f"E4 same with B=21.29: extra da = {k*adot*T:.1f} m, shift = {0.75*n*abs(k*adot)*T*T:.0f} m")


if __name__ == "__main__":
    main()

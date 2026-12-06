#!/usr/bin/env python3
"""S5 Ch 8 -- numerical answers to problems P8.1-P8.7 and derived numbers quoted in the text."""
from __future__ import annotations

import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
from sgp4.api import Satrec

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402

MU = 398600.4418


def alpha5_decode(s):
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"       # I and O excluded
    return (10 + letters.index(s[0])) * 10000 + int(s[1:])


def alpha5_encode(n):
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    return letters[n // 10000 - 10] + f"{n % 10000:04d}"


def main():
    n = 15.23492379
    nr = n * 2 * math.pi / 86400
    a = (MU / nr**2) ** (1 / 3)
    print(f"P8.1 post-burn TLE: a (Kepler, WGS-84 mu) = {a:.2f} km, period = {1440/n:.3f} min, epoch day 232.75 "
          f"= 2026-08-20 18:00 UTC")
    rho0 = 0.15696615
    print(f"P8.2 B* for B = 77.9: {rho0/(2*77.9):.4e} 1/ER; B for B* 2.5803e-4: {rho0/(2*2.5803e-4):.1f} kg/m2")
    l1, l2, _ = O.load_tle()
    sat = Satrec.twoline2rv(l1, l2)
    aa = []
    for k in range(0, 95):
        r, v = O.sgp4_state(sat, O.T0 + timedelta(minutes=k))
        aa.append(1 / (2 / np.linalg.norm(r) - np.dot(v, v) / (MU * 1e9)) / 1e3)
    aa = np.array(aa)
    print(f"P8.3 osculating a over one orbit (WGS-84 mu): min {aa.min():.2f} max {aa.max():.2f} mean {aa.mean():.2f} km; "
          f"Kepler a from n 6871.93 km; SGP4 Brouwer a {sat.a*6378.135:.2f} km (orbit.yaml quotes 6868.9)")
    dv, m, isp, g0, F = 0.078, 12.378, 1165.0, 9.80665, 0.0008      # iodine baseline: planner arc
    print(f"P8.6 OPM manoeuvre (iodine arc): duration {dv*m/F:.1f} s; delta mass {m*(1-math.exp(-dv/(isp*g0)))*1e3:.4f} g")
    dv, m, isp, g0, F = 0.85, 12.40, 220.0, 9.80665, 0.33           # former baseline: 0.85 m/s burn
    print(f"P8.6 former OPM manoeuvre: duration at BOL thrust {dv*m/F:.1f} s; delta mass {m*(1-math.exp(-dv/(isp*g0)))*1e3:.2f} g")
    for s in ("E1234", "J0042"):
        print(f"P8.7 {s} -> {alpha5_decode(s)}")
    for nn in (270000, 339999):
        print(f"P8.7 {nn} -> {alpha5_encode(nn)}")
    # text
    print(f"T 216.0 km / 7605.4 m/s = {216.009e3/7605.4:.1f} s; O1 34 s per m/s x 0.85 = {34*0.85:.1f} s")
    print(f"T fitted da 1526.4 vs 2a dv/v 1533.9: {(1526.4/1533.9-1)*100:.2f} %")
    print(f"T configured vs SGP4 drag ratio 37.49/1.453 = {37.49/1.453:.1f}; GPS batch k 0.032 -> 1/k = {1/0.032:.0f}")
    # float32 quantisation of an uplinked ECEF state (sim/tools/orbit_tools.py packs IEEE-754 float32)
    r, v = O.sgp4_state(sat, O.T0)
    th = O.gmst(O.T0)
    re = O.rot3(th) @ r
    ve = O.rot3(th) @ v - np.cross([0, 0, O.OMEGA_E], re)
    rq = np.array(re, dtype=np.float32).astype(float)
    vq = np.array(ve, dtype=np.float32).astype(float)
    ulp_r = np.spacing(np.float32(np.max(np.abs(re))))
    ulp_v = np.spacing(np.float32(np.max(np.abs(ve))))
    dv = np.linalg.norm(vq - ve)
    print(f"T float32 ECEF uplink: ulp at |x|max {float(ulp_r):.3f} m, at |v|max {float(ulp_v)*1e3:.3f} mm/s; "
          f"rounding error at epoch |dr| {np.linalg.norm(rq-re):.3f} m, |dv| {dv*1e3:.3f} mm/s; "
          f"along-track drift bound 3 x ulp_v/2 x 1 day = {3*float(ulp_v)/2*86400:.0f} m")
    print(f"T two-year decay: SGP4 {1.453*730/1e3:.2f} km, configuration {37.49*730/1e3:.1f} km")
    print(f"T OEM 72 h margin to X3 5 km: {(1-4959/5000)*100:.1f} %; 2 s x 7605 m/s = {2*7605.4/1e3:.1f} km")
    print(f"T fig 8.1 scale ratio 130.648/4.404 = {130.648/4.404:.0f}")
    print(f"T N2 drag case day 7 numerical/analytic: {130.648/126.8:.3f}")


if __name__ == "__main__":
    main()

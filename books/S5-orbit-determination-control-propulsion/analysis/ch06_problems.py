#!/usr/bin/env python3
"""S5 Ch 6 -- numerical answers to problems P6.1-P6.8 and derived numbers quoted in the text."""
from __future__ import annotations

import math

import numpy as np

C = 299792458.0


def unit(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)])


def dop(us):
    G = np.array([[-u[0], -u[1], -u[2], 1.0] for u in us])
    Q = np.linalg.inv(G.T @ G)
    return math.sqrt(Q[0, 0] + Q[1, 1] + Q[2, 2]), math.sqrt(Q[3, 3]), math.sqrt(np.trace(Q))


def main():
    # P6.1 partials of a pseudorange: receiver at r, GPS sat at 20 200 km altitude straight up
    r = np.array([6891.1e3, 0, 0]); s = np.array([6891.1e3 + 20200e3, 0, 0])
    print(f"P6.1 d rho / d r = {-(s - r) / np.linalg.norm(s - r)} ; d rho / d(c dt) = 1")
    # P6.2 zenith + three at 30 deg elevation, 120 deg apart; and the same with three at 0 deg
    for el in (30.0, 0.0):
        p, t, g = dop([unit(0, 90), unit(0, el), unit(120, el), unit(240, el)])
        print(f"P6.2 zenith + 3 at {el:.0f} deg elevation: PDOP {p:.2f}, TDOP {t:.2f}, GDOP {g:.2f}")
    # P6.3 ambiguity of a 20 kHz tone
    print(f"P6.3 20 kHz tone: ambiguity {C/(2*20e3)/1e3:.2f} km")
    # P6.4 Doppler at 7.08 km/s range rate
    rr = 7080.0
    print(f"P6.4 one-way at 2200 MHz {2200e6*rr/C/1e3:.1f} kHz; two-way coherent, 2025 MHz uplink "
          f"{2*2025e6*rr/C/1e3:.1f} kHz; a 1 ppm oscillator offset on one-way gives a {2200e6*1e-6/1e3:.1f} kHz bias, "
          f"equivalent to a range-rate error of {1e-6*C:.1f} m/s")
    # P6.5 ionospheric delay at S-band, 20 TECU vertical, 10 deg elevation, thin shell 350 km
    R, h, e = 6371.0, 350.0, math.radians(10.0)
    M = 1 / math.sqrt(1 - (R * math.cos(e) / (R + h)) ** 2)
    for f in (2025e6, 2200e6):
        d = 40.3 * 20e16 / f**2
        print(f"P6.5 f {f/1e6:.0f} MHz: vertical {d:.3f} m, mapping {M:.2f}, slant one-way {d*M:.2f} m")
    up = 40.3 * 20e16 / 2025e6**2 * M
    dn = 40.3 * 20e16 / 2200e6**2 * M
    print(f"P6.5 two-way range error (uplink 2025 + downlink 2200 MHz, halved for range) {(up + dn)/2:.2f} m")
    # P6.7 clock drift 12 ppm during a GPS outage of one orbit; time-tag error as position
    for t in (60.0, 5669.3, 86400.0):
        dt = 12e-6 * t
        print(f"P6.7 12 ppm over {t:.0f} s: {dt*1e3:.2f} ms -> along-track equivalent {dt*7605.4:.0f} m")
    # text: the simulator per-axis sigma vs budget
    rt = 2 * 2153e3 / C
    print(f"T round trip at 2153 km: {rt*1e3:.1f} ms; spacecraft motion {rt*7605.4:.0f} m")
    print(f"T worst PDOP 10 deg / 0 deg mask: {10.53/2.41:.2f}")
    print(f"T sigma ratio simulator/budget at PDOP 1.8: {9.0/3.98:.2f}")
    print(f"T 95 % -> 1 sigma: 7.0/1.96 = {7.0/1.96:.2f} m; zero AOD 3.8/1.96 = {3.8/1.96:.2f} m; any AOD 9.7/1.96 = {9.7/1.96:.2f} m")


if __name__ == "__main__":
    main()

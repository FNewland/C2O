#!/usr/bin/env python3
"""S5 Ch 6 -- GNSS measurement error budget and geometry for EOSAT-1.

G1  User-equivalent range error (UERE) budget, 1 sigma:
      signal-in-space URE from [GPS-SPS-PS] Table 3.4-1: 7.0 m (95 %, global,
      all ages of data) -> 1 sigma 3.57 m assuming a Gaussian; zero AOD 3.8 m 95 %.
      ionosphere above 513 km, single frequency, uncorrected: 1.0 m [ASSUMPTION]
      multipath on a small spacecraft: 0.5 m [ASSUMPTION]
      receiver code noise: 0.8 m [ASSUMPTION]
      troposphere: none (receiver above the troposphere).
G2  Ionospheric group delay per TECU at L1 and at S-band 2025/2200 MHz:
      d = 40.3 TEC / f^2 (m, TEC in electrons/m^2).
G3  PDOP over one EOSAT-1 orbit for a zenith-pointing antenna (0 deg mask about
    the local horizontal), idealised 24-satellite GPS constellation: Walker
    24/6/1, i = 55 deg, a = 26 559.7 km [ASSUMPTION: approximates the baseline
    24-slot constellation of GPS-SPS-PS, which is not uniformly phased].
    EOSAT-1 positions from SGP4 of the orbit.yaml TLE, GPS by two-body in the
    same frame. Statistics: min, median, max PDOP, satellites in view.
G4  Predicted 1-sigma position error per axis = UERE x PDOP / sqrt(3), against
    the simulator's model (5 m x PDOP per axis, aocs_basic._publish_gps_pvt) at
    PDOP 1.8 (initial value) and 1.2 (mean value after a fix).
G5  Range ambiguity of a ranging tone, R_amb = c/(2 f), for 100 kHz and 500 kHz.

Run: python3 -I ch06_gps_error_budget.py [--npz out.npz]
"""
from __future__ import annotations

import argparse
import math
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
C = 299792458.0
MU = 398600.4418


def uere():
    sis = 7.0 / 1.96
    terms = {"SIS URE (all AOD)": sis, "ionosphere above 513 km": 1.0,
             "multipath": 0.5, "receiver noise": 0.8}
    total = math.sqrt(sum(v * v for v in terms.values()))
    return terms, total


def gps_constellation(t_s):
    a = 26559.7
    n = math.sqrt(MU / a**3)
    inc = math.radians(55.0)
    pos = []
    for p in range(6):
        raan = math.radians(60.0 * p)
        for s in range(4):
            u = math.radians(90.0 * s + 15.0 * p) + n * t_s
            r_orb = a * np.array([math.cos(u), math.sin(u), 0.0])
            ci, si = math.cos(inc), math.sin(inc)
            cr, sr = math.cos(raan), math.sin(raan)
            R = np.array([[cr, -sr * ci, sr * si], [sr, cr * ci, -cr * si], [0, si, ci]])
            pos.append(R @ r_orb)
    return np.array(pos)


def pdop_series(mask_deg=0.0, step_s=30.0):
    orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
    t0 = datetime(2026, 8, 20, 12, 0, 0)
    out_t, out_p, out_n = [], [], []
    for k in range(int(5669.3 / step_s) + 1):
        t = t0 + timedelta(seconds=k * step_s)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second)
        _, r, _ = sat.sgp4(jd, fr)
        r = np.array(r)
        up = r / np.linalg.norm(r)
        G = []
        for g in gps_constellation(k * step_s):
            los = g - r
            u = los / np.linalg.norm(los)
            el = math.degrees(math.asin(np.dot(u, up)))
            if el >= mask_deg:
                G.append([-u[0], -u[1], -u[2], 1.0])
        G = np.array(G)
        if len(G) >= 4:
            Q = np.linalg.inv(G.T @ G)
            out_p.append(math.sqrt(Q[0, 0] + Q[1, 1] + Q[2, 2]))
        else:
            out_p.append(float("nan"))
        out_n.append(len(G))
        out_t.append(k * step_s / 60.0)
    return np.array(out_t), np.array(out_p), np.array(out_n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    terms, total = uere()
    for k, v in terms.items():
        print(f"G1 {k:28s} {v:.2f} m")
    print(f"G1 UERE (1 sigma, RSS)            {total:.2f} m; zero-AOD SIS 1 sigma {3.8/1.96:.2f} m")
    for f, name in ((1575.42e6, "L1"), (2025e6, "S-band uplink 2025 MHz"), (2200e6, "S-band downlink 2200 MHz")):
        print(f"G2 delay per TECU at {name}: {40.3e16 / f**2:.4f} m")
    t, p, n = pdop_series()
    print(f"G3 PDOP over one orbit (0 deg mask): min {np.nanmin(p):.2f} median {np.nanmedian(p):.2f} "
          f"max {np.nanmax(p):.2f}; satellites in view {n.min()}-{n.max()} (median {int(np.median(n))})")
    t5, p5, n5 = pdop_series(mask_deg=10.0)
    print(f"G3 PDOP with 10 deg mask: median {np.nanmedian(p5):.2f} max {np.nanmax(p5):.2f}; "
          f"in view {n5.min()}-{n5.max()}")
    for pdop in (1.2, 1.8, float(np.nanmedian(p))):
        print(f"G4 PDOP {pdop:.2f}: budget per axis {total*pdop/math.sqrt(3):.2f} m (3D {total*pdop:.2f} m); "
              f"simulator per axis {5*pdop:.2f} m (3D {5*pdop*math.sqrt(3):.2f} m)")
    for f in (100e3, 500e3):
        print(f"G5 tone {f/1e3:.0f} kHz: ambiguity {C/(2*f):.1f} m")
    if args.npz:
        np.savez(args.npz, t=t, pdop=p, n=n, pdop10=p5, n10=n5)


if __name__ == "__main__":
    main()

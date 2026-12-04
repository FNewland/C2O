#!/usr/bin/env python3
"""P1 Chapter 2 -- revisit of the EOSAT-1 nadir swath versus latitude, and cloud.

Extends NUMBERS.md H5 (equator only) to latitudes 0-75 deg.
Method: circular orbit at the TLE mean motion (15.24 rev/day) and 97.39 deg,
node precessing at the Sun-synchronous 0.98565 deg/day, Earth rotating at the
sidereal rate.  Only the ascending (daylight, LTAN ~10:00) half of each orbit is
sampled, every 2 s.  A target on a latitude circle (720 targets per circle) is
"visited" on a pass when the sub-satellite point comes within the half-swath
Earth central angle (spherical swath 274.3 km at 513 km).  Mean revisit is the
reciprocal of the visit rate (as H5); gaps are differences of visit times.

Independent checks
  * the equator reproduces H5 (coverage-fraction estimate 9.40 d; simulation
    9.39 d, median 4 d, maximum 21 d) from 00_baseline_check.py;
  * coverage-fraction estimate at each latitude, f = n_pass * w / (2 pi Re cos(lat))
    with w the longitude span covered, for latitudes where swaths do not overlap.
Cloud: probability of a clear view p = 0.3 per visit, independent; the expected
wait for the first clear view from a random start time is found by Monte Carlo
on the simulated visit sequences, and compared with mean revisit / p.
Run: python3 books/P1-optical-payloads/analysis/ch02_revisit.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
payload = yaml.safe_load(open(CFG / "subsystems" / "payload.yaml", encoding="utf-8"))

RE = float(orbit["earth_radius_km"])
H = float(orbit["altitude_km"])
INC = math.radians(float(orbit["inclination_deg"]))
REV = float(orbit["tle_line2"].split()[7])
P = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
NPX = int(payload["pixels_across_track"])
HALF = math.atan(NPX * P / 2 / F)
r = RE + H
eps_int = math.pi - math.asin(r / RE * math.sin(HALF))
LAM = math.pi - HALF - eps_int                      # half-swath central angle
SWATH = 2 * RE * LAM
SID = 86164.0905
WE = 2 * math.pi / SID
NODE = math.radians(0.98565) / 86400
N_RAD = REV * 2 * math.pi / 86400
T = 86400 / REV
DAYS = 50                                            # two 25-day repeat cycles
LATS = [0, 15, 30, 45, 60, 75]
NT = 720
P_CLEAR = 0.3

rng = np.random.default_rng(20261201)


def targets(lat_deg):
    lat = math.radians(lat_deg)
    lon = np.linspace(0, 2 * math.pi, NT, endpoint=False)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.full(NT, math.sin(lat))], axis=1)


tg = np.concatenate([targets(l) for l in LATS], axis=0)           # (NT*nl, 3)
cos_lim = math.cos(LAM)
tau = np.arange(-T / 4, T / 4 + 2.0, 2.0)
visits = [[] for _ in range(tg.shape[0])]
npass = int(DAYS * REV)
for k in range(npass):
    t = k * T + tau
    u = N_RAD * tau
    raan = (NODE - WE) * t
    cu, su = np.cos(u), np.sin(u)
    x = np.cos(raan) * cu - np.sin(raan) * su * math.cos(INC)
    y = np.sin(raan) * cu + np.cos(raan) * su * math.cos(INC)
    z = su * math.sin(INC)
    sub = np.stack([x, y, z], axis=1)
    best = (sub @ tg.T).max(axis=0)
    for j in np.nonzero(best >= cos_lim)[0]:
        visits[j].append(k * T / 86400)

res = {"swath_km": SWATH, "lam_deg": math.degrees(LAM), "days": DAYS, "lats": {}}
hist_eq = []
for i, lat in enumerate(LATS):
    sl = visits[i * NT:(i + 1) * NT]
    nvis = sum(len(v) for v in sl)
    rate = nvis / (NT * DAYS)
    gaps = np.concatenate([np.diff(v) for v in sl if len(v) > 1])
    maxg = max(np.diff(v).max() for v in sl if len(v) > 1)
    # coverage-fraction estimate (valid while swaths do not overlap)
    # ground-track heading at latitude on the ascending pass (rotating Earth), approximate:
    latr = math.radians(lat)
    u_l = math.asin(min(1.0, math.sin(latr) / math.sin(INC)))
    # local north/east components of the inertial track direction
    north = math.sin(INC) * math.cos(u_l) / math.cos(latr)
    east = math.cos(INC) / math.cos(latr)
    v_e = N_RAD * east - WE * math.cos(latr)      # rad/s on the sphere (x Re for speed)
    v_n = N_RAD * north
    head = math.atan2(v_n, v_e)
    w_lon = SWATH / abs(math.sin(head))
    frac = REV * w_lon / (2 * math.pi * RE * math.cos(latr))
    est = 1 / frac
    res["lats"][lat] = dict(mean_revisit_days=1 / rate, median_gap_days=float(np.median(gaps)),
                            max_gap_days=float(maxg), min_gap_days=float(gaps.min()),
                            visits_per_day=rate, coverage_estimate_days=est, coverage_fraction=frac)
    if lat == 0:
        hist_eq = gaps.tolist()
    # cloud: Monte Carlo wait to first clear visit, start uniform in the first 25 days
    waits = []
    for v in sl:
        if len(v) < 2:
            continue
        vv = np.array(v)
        for _ in range(20):
            t0 = rng.uniform(0, 25)
            fut = vv[vv >= t0]
            # extend periodically (25-day repeat) so the sequence never runs out
            seq = np.concatenate([fut, vv + 50, vv + 100, vv + 150, vv + 200, vv + 250])
            clear = rng.random(seq.size) < P_CLEAR
            idx = np.argmax(clear)
            waits.append(seq[idx] - t0)
    res["lats"][lat]["cloud_wait_mc_days"] = float(np.mean(waits))
    res["lats"][lat]["cloud_wait_simple_days"] = (1 / rate) / P_CLEAR
res["gaps_equator"] = hist_eq

with open(HERE / "ch02_revisit.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2)
print(f"swath {SWATH:.1f} km; half-swath central angle {math.degrees(LAM):.4f} deg; {DAYS} days")
print("| Latitude (deg) | Mean revisit (d) | Coverage estimate (d) | Median gap (d) | Longest gap (d) | Shortest gap (d) | Clear-view wait, MC (d) | Mean/p (d) |")
print("|---|---|---|---|---|---|---|---|")
for lat, d in res["lats"].items():
    print(f"| {lat} | {d['mean_revisit_days']:.2f} | {d['coverage_estimate_days']:.2f} | {d['median_gap_days']:.2f} | "
          f"{d['max_gap_days']:.2f} | {d['min_gap_days']:.3f} | {d['cloud_wait_mc_days']:.1f} | {d['cloud_wait_simple_days']:.1f} |")

#!/usr/bin/env python3
"""P2 Chapter 2 -- Doppler shift and Doppler rate for EOSAT-1 (WE2.4, Fig 2.4,
problem 2.4).

Three routes:
 (a) closed form, circular orbit over a non-rotating spherical Earth
     (max range rate v Re/(Re+h); range acceleration at closest approach);
 (b) a 3-D kinematic pass over a non-rotating Earth for any maximum elevation
     (finite differences), which checks (a) and answers problem 2.4;
 (c) SGP4 from the EOSAT-1 TLE (orbit.yaml) with Earth rotation, for a ship
     at 60 N 20 W (North Atlantic, south of Iceland), highest pass in 48 h.

Run:  python3 analysis/ch02_doppler.py [--json]
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
C = 299_792.458          # km/s
MU = 398_600.4418
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
H = float(orbit["altitude_km"]); RE = float(orbit["earth_radius_km"])
N = float(orbit["tle_line2"][52:63])
A = (MU / (N * 2 * math.pi / 86400) ** 2) ** (1 / 3)
V = math.sqrt(MU / A)
FREQS = {"ais": 161.975e6, "adsb": 1090e6}
R = {"a_km": A, "v_km_s": V}

# ---- (a) closed form, sphere radius Re + h for the satellite (as H3)
a_s = RE + H
w = V / a_s
rr_max = V * RE / a_s
rdd_tca = a_s * RE * w ** 2 / H          # r rdd + rd^2 = a Re w^2 cos(wt) at t=0, rd=0, r=h
R["closed"] = {"rr_max_km_s": rr_max, "rdd_tca_km_s2": rdd_tca}
for k, f in FREQS.items():
    R["closed"][f"fd_max_{k}_hz"] = f * rr_max / C
    R["closed"][f"fdot_tca_{k}_hz_s"] = f * rdd_tca / C


# ---- (b) 3-D pass, non-rotating Earth; ground point offset cross-track
def pass_profile(max_elev_deg, t_half=700.0, dt=0.05):
    # cross-track Earth central angle for the given max elevation
    e = math.radians(max_elev_deg)
    eta = math.asin(RE * math.cos(e) / a_s)
    lam = math.pi / 2 - e - eta
    t = np.arange(-t_half, t_half + dt, dt)
    sat = np.stack([a_s * np.sin(w * t), np.zeros_like(t), a_s * np.cos(w * t)])
    gs = np.array([0.0, RE * math.sin(lam), RE * math.cos(lam)])[:, None]
    rel = sat - gs
    rng = np.linalg.norm(rel, axis=0)
    elev = np.degrees(np.arcsin((rel * gs).sum(0) / (rng * RE)))
    rd = np.gradient(rng, t)
    rdd = np.gradient(rd, t)
    vis = elev >= 0
    return t[vis], rng[vis], rd[vis], rdd[vis], elev[vis]


prof = {}
for me in (90.0, 60.0, 30.0, 10.0):
    t, rng, rd, rdd, el = pass_profile(me)
    prof[me] = (t, rng, rd, rdd, el)
    R[f"pass_{int(me)}deg"] = {
        "duration_s": float(t[-1] - t[0]),
        "rr_max_km_s": float(np.max(np.abs(rd))),
        "rdd_max_km_s2": float(np.max(np.abs(rdd))),
        "fd_max_ais_hz": float(np.max(np.abs(rd))) * FREQS["ais"] / C,
        "fdot_max_ais_hz_s": float(np.max(np.abs(rdd))) * FREQS["ais"] / C,
        "fd_max_adsb_hz": float(np.max(np.abs(rd))) * FREQS["adsb"] / C,
        "fdot_max_adsb_hz_s": float(np.max(np.abs(rdd))) * FREQS["adsb"] / C,
    }
R["check_closed_vs_numeric_rdd"] = abs(R["pass_90deg"]["rdd_max_km_s2"] - rdd_tca) / rdd_tca
R["check_closed_vs_numeric_rr"] = abs(R["pass_90deg"]["rr_max_km_s"] - rr_max) / rr_max

# Doppler change across one AIS message (256 bits at 9600 bit/s = 26.67 ms) at TCA
T_MSG = 256 / 9600
R["doppler_change_in_one_slot_hz"] = R["closed"]["fdot_tca_ais_hz_s"] * T_MSG
# Doppler expressed as fraction of the 25 kHz channel and of the 9600 bit/s symbol rate
R["fd_ais_over_bitrate"] = R["closed"]["fd_max_ais_hz"] / 9600.0


# ---- (c) SGP4 with Earth rotation
def gmst_rad(jd_ut1):
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = 67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t - 6.2e-6 * t ** 3
    return math.radians((g % 86400) / 240.0)


sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
t0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
LAT, LON = math.radians(60.0), math.radians(-20.0)
WE = 7.2921150e-5
# spherical ground point consistent with the sim's 6371 km sphere
gp_ecef = RE * np.array([math.cos(LAT) * math.cos(LON), math.cos(LAT) * math.sin(LON), math.sin(LAT)])
step = 1.0
ts = np.arange(0, 48 * 3600, step)
rows = []
for s in ts:
    tt = t0 + timedelta(seconds=float(s))
    jd, fr = jday(tt.year, tt.month, tt.day, tt.hour, tt.minute, tt.second + tt.microsecond / 1e6)
    e, r, v = sat.sgp4(jd, fr)
    th = gmst_rad(jd + fr)
    ct, st = math.cos(th), math.sin(th)
    # TEME -> pseudo-ECEF (rotation about z by GMST)
    r_e = np.array([ct * r[0] + st * r[1], -st * r[0] + ct * r[1], r[2]])
    v_e = np.array([ct * v[0] + st * v[1], -st * v[0] + ct * v[1], v[2]]) - np.cross([0, 0, WE], r_e)
    rel = r_e - gp_ecef
    rng = np.linalg.norm(rel)
    up = gp_ecef / RE
    el = math.degrees(math.asin(rel @ up / rng))
    rows.append((s, rng, rel @ v_e / rng, el))
arr = np.array(rows)
vis = arr[:, 3] >= 0
# split into passes
idx = np.where(vis)[0]
breaks = np.where(np.diff(idx) > 1)[0]
starts = np.r_[idx[0], idx[breaks + 1]]
ends = np.r_[idx[breaks], idx[-1]]
passes = [(a, b) for a, b in zip(starts, ends)]
maxel = [arr[a:b + 1, 3].max() for a, b in passes]
best = int(np.argmax(maxel))
a, b = passes[best]
seg = arr[a:b + 1]
rdd = np.gradient(seg[:, 2], step)
R["sgp4"] = {
    "site": "60.0N 20.0W, spherical Earth 6371 km",
    "passes_in_48h": len(passes),
    "best_pass_max_elev_deg": float(seg[:, 3].max()),
    "best_pass_start_utc": (t0 + timedelta(seconds=float(seg[0, 0]))).isoformat(),
    "best_pass_duration_s": float(seg[-1, 0] - seg[0, 0]),
    "rr_max_km_s": float(np.max(np.abs(seg[:, 2]))),
    "fd_max_ais_hz": float(np.max(np.abs(seg[:, 2]))) * FREQS["ais"] / C,
    "fd_approach_ais_hz": -float(np.min(seg[:, 2])) * FREQS["ais"] / C,
    "fd_recede_ais_hz": -float(np.max(seg[:, 2])) * FREQS["ais"] / C,
    "fdot_max_ais_hz_s": float(np.max(np.abs(rdd))) * FREQS["ais"] / C,
    "mean_pass_duration_s": float(np.mean([arr[b2, 0] - arr[a2, 0] for a2, b2 in passes])),
}
R["sgp4_over_closed_fd"] = R["sgp4"]["fd_max_ais_hz"] / R["closed"]["fd_max_ais_hz"]
R["sgp4_time_in_view_per_day_s"] = len(passes) / 2 * R["sgp4"]["mean_pass_duration_s"]
R["sgp4_fraction_of_day"] = R["sgp4_time_in_view_per_day_s"] / 86400
# Earth-rotation bound: equatorial surface speed and at 60 N
R["earth_rot_speed_eq_km_s"] = WE * RE
R["earth_rot_speed_60N_km_s"] = WE * RE * math.cos(LAT)

# save curves for the figure
np.savez(HERE / "ch02_doppler_curves.npz",
         **{f"t_{int(k)}": v[0] for k, v in prof.items()},
         **{f"rd_{int(k)}": v[2] for k, v in prof.items()},
         **{f"rdd_{int(k)}": v[3] for k, v in prof.items()},
         sgp4_t=seg[:, 0] - seg[np.argmax(seg[:, 3]), 0], sgp4_rd=seg[:, 2])

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=2))
    else:
        for k, v in R.items():
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    print(f"   {kk:28s} {vv:.5g}" if isinstance(vv, float) else f"   {kk:28s} {vv}")
            else:
                print(f"{k:34s} {v:.5g}")

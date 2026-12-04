#!/usr/bin/env python3
"""S8 Chapter 2: Doppler shift and Doppler rate of EOSAT-1 passes.

Propagates the canonical TLE (orbit.yaml tle_line1/2) with SGP4 for 48 h from
epoch at 2 s steps, finds every pass above 5 deg at the five EOSAT-1 stations,
and for (a) the highest pass and (b) the pass whose maximum elevation is closest
to 10 deg, computes range rate, Doppler at 2025.0 / 2200.0 / 437.5 MHz and
Doppler rate. Also gives the closed-form bounds used as checks:

  max range rate at elevation e, overhead pass, non-rotating Earth:
      rdot = v * Re * cos(e) / (Re + h)
  max Doppler rate at closest approach of an overhead pass (flat-geometry limit):
      d(rdot)/dt ~ v_rel^2 / h

Frames: TEME -> pseudo-Earth-fixed by GMST (IAU-82) rotation; polar motion and
the equation of the equinoxes are neglected (effect on range rate < 1 m/s).
Station geodetic -> ECEF on WGS-84.

Run: python3 analysis/ch02_doppler.py [--json out.json] [--series out.npz]
Needs numpy, pyyaml, sgp4 (MIT).
"""
from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
C = 299_792_458.0
MU = 3.986004418e14
OMEGA_E = 7.2921150e-5          # rad/s
A_WGS, F_WGS = 6378.137, 1 / 298.257223563


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def gmst_rad(jd_ut1):
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t**2
         - 6.2e-6 * t**3)
    return math.radians((g % 86400) / 240.0)


def station_ecef(lat, lon, alt):
    la, lo = math.radians(lat), math.radians(lon)
    e2 = F_WGS * (2 - F_WGS)
    n = A_WGS / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return np.array([(n + alt) * math.cos(la) * math.cos(lo),
                     (n + alt) * math.cos(la) * math.sin(lo),
                     (n * (1 - e2) + alt) * math.sin(la)])


def run(step_s=2.0, hours=48.0):
    orbit = load("orbit.yaml")
    ttc = load("subsystems/ttc.yaml")
    stations = load("planning/ground_stations.yaml")["ground_stations"]
    sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
    epoch = datetime(2000 + int(orbit["tle_line1"][18:20]), 1, 1, tzinfo=timezone.utc) \
        + timedelta(days=float(orbit["tle_line1"][20:32]) - 1)
    n = int(hours * 3600 / step_s) + 1
    ts = np.arange(n) * step_s
    r_ecef = np.zeros((n, 3))
    v_ecef = np.zeros((n, 3))
    for i, t in enumerate(ts):
        d = epoch + timedelta(seconds=float(t))
        jd, fr = jday(d.year, d.month, d.day, d.hour, d.minute, d.second + d.microsecond * 1e-6)
        e, r, v = sat.sgp4(jd, fr)
        th = gmst_rad(jd + fr)
        c, s = math.cos(th), math.sin(th)
        rot = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        re = rot @ np.array(r)
        r_ecef[i] = re
        v_ecef[i] = rot @ np.array(v) - np.cross([0, 0, OMEGA_E], re)

    freqs = {"ul": ttc["ul_freq_mhz"] * 1e6, "dl": ttc["dl_freq_mhz"] * 1e6,
             "uhf": ttc["beacon"]["dl_freq_mhz"] * 1e6}
    passes = []
    for st in stations:
        rs = station_ecef(st["lat_deg"], st["lon_deg"], st["alt_km"])
        up = rs / np.linalg.norm(rs)          # geocentric up (elevation error < 0.2 deg)
        # geodetic up is better for elevation:
        la, lo = math.radians(st["lat_deg"]), math.radians(st["lon_deg"])
        up = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
        rho = r_ecef - rs
        rng = np.linalg.norm(rho, axis=1)
        el = np.degrees(np.arcsin((rho @ up) / rng))
        rdot = np.sum(rho * v_ecef, axis=1) / rng * 1e3   # m/s
        vis = el >= st["min_elevation_deg"]
        idx = np.flatnonzero(np.diff(vis.astype(int)) != 0)
        edges = list(idx + 1)
        if vis[0]:
            edges = [0] + edges
        if vis[-1]:
            edges = edges + [n]
        for a, b in zip(edges[0::2], edges[1::2]):
            seg = slice(a, b)
            k = a + int(np.argmax(el[seg]))
            passes.append({"station": st["name"], "i0": a, "i1": b, "tca_s": float(ts[k]),
                           "max_el_deg": float(el[k]), "t": ts[seg] - ts[k],
                           "el": el[seg], "rdot": rdot[seg], "rng": rng[seg]})
    return passes, freqs, epoch


def summarise(p, freqs, step_s):
    rdot = p["rdot"]
    rate = np.gradient(rdot, step_s)                 # m/s^2
    k5 = [0, len(rdot) - 1]
    res = {"station": p["station"], "max_el_deg": p["max_el_deg"],
           "duration_s": float(p["t"][-1] - p["t"][0]),
           "range_rate_at_aos_m_s": float(rdot[0]), "range_rate_at_los_m_s": float(rdot[-1]),
           "max_abs_range_rate_m_s": float(np.max(np.abs(rdot))),
           "max_abs_range_accel_m_s2": float(np.max(np.abs(rate))),
           "min_range_km": float(np.min(p["rng"]))}
    for key, f in freqs.items():
        res[f"max_doppler_{key}_khz"] = float(np.max(np.abs(rdot)) * f / C / 1e3)
        res[f"max_doppler_rate_{key}_hz_s"] = float(np.max(np.abs(rate)) * f / C)
    return res


def main(step_s=2.0, hours=48.0, series=None):
    passes, freqs, epoch = run(step_s, hours)
    orbit = load("orbit.yaml")
    h, re_ = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
    v = math.sqrt(MU / ((re_ + h) * 1e3))
    full = [p for p in passes if p["i0"] > 0 and p["i1"] < int(hours * 3600 / step_s)]
    hi = max(full, key=lambda p: p["max_el_deg"])
    lo = min(full, key=lambda p: abs(p["max_el_deg"] - 10.0))
    out = {
        "epoch_utc": epoch.isoformat(),
        "n_passes_48h": len(full),
        "high_pass": summarise(hi, freqs, step_s),
        "ten_deg_pass": summarise(lo, freqs, step_s),
        "all_passes_max_abs_range_rate_m_s": float(max(np.max(np.abs(p["rdot"])) for p in full)),
        "closed_form": {
            "orbital_speed_m_s": v,
            "rdot_max_5deg_m_s": v * re_ * math.cos(math.radians(5)) / (re_ + h),
            "doppler_dl_5deg_khz": v * re_ * math.cos(math.radians(5)) / (re_ + h) * freqs["dl"] / C / 1e3,
            "accel_overhead_flat_v2_over_h_m_s2": v ** 2 / (h * 1e3),
            # better: relative speed at TCA of overhead pass on a sphere, satellite speed
            # projected at the station: v*(Re+h)/(Re+h) ... closed form for circular
            # orbit over a non-rotating sphere: rho_ddot = v^2 * Re / ((Re+h) * h)
            "accel_overhead_sphere_m_s2": v ** 2 * re_ / ((re_ + h) * h * 1e3),
        },
    }
    out["closed_form"]["doppler_rate_dl_overhead_sphere_hz_s"] = \
        out["closed_form"]["accel_overhead_sphere_m_s2"] * freqs["dl"] / C
    if series:
        np.savez(series, hi_t=hi["t"], hi_rdot=hi["rdot"], hi_el=hi["el"],
                 lo_t=lo["t"], lo_rdot=lo["rdot"], lo_el=lo["el"],
                 hi_station=hi["station"], lo_station=lo["station"],
                 hi_maxel=hi["max_el_deg"], lo_maxel=lo["max_el_deg"], step=step_s,
                 f_ul=freqs["ul"], f_dl=freqs["dl"], f_uhf=freqs["uhf"])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--series")
    a = ap.parse_args()
    r = main(series=a.series)
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")

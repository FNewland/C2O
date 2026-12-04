#!/usr/bin/env python3
"""S5 Ch 6 -- ground tracking geometry of EOSAT-1's five stations.

T1  Contact windows over 48 h from t0 with the simulator's own propagator
    (smo_common OrbitPropagator.contact_windows, 10 s step, 5 deg masks) --
    reproduces O1 NUMBER_LOG: 103 passes, 51.5 per day.
T2  Range samples per day at one sample per 10 s in contact (X2), counting
    overlapping passes once per station (each station ranges independently).
T3  Fraction of time with at least one station in contact; longest gap.
T4  Sub-satellite latitude while in contact (min |lat|): the arcs of the orbit
    that ground ranging can see.
T5  Slant range and range-rate extremes over all passes (for the measurement
    model): min/max range, max |range rate|.

Run: python3 -I ch06_tracking_geometry.py [--npz out.npz]
"""
from __future__ import annotations

import argparse
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import jday

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
from smo_common.orbit.propagator import (OrbitPropagator, GroundStation,  # noqa: E402
                                         _eci_to_ecef, _gmst, _look_angles)


def build():
    orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    gss = [GroundStation(g["name"], g["lat_deg"], g["lon_deg"], g["alt_km"], g["min_elevation_deg"])
           for g in orbit["ground_stations"]]
    prop = OrbitPropagator(orbit["tle_line1"], orbit["tle_line2"], gss, orbit["earth_radius_km"])
    t0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
    prop.reset(t0)
    return prop, gss, t0


def sweep(prop, gss, t0, hours=48.0, step=10.0):
    """Per-step elevation, range, range-rate per station and sub-satellite latitude."""
    n = int(hours * 3600 / step)
    el = np.zeros((n, len(gss))); rng = np.zeros((n, len(gss))); lat = np.zeros(n)
    sat = prop._sat
    for k in range(n):
        t = t0 + timedelta(seconds=k * step)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second)
        _, r, _ = sat.sgp4(jd, fr)
        r_ecef = _eci_to_ecef(np.array(r), _gmst(jd + fr))
        lat[k] = math.degrees(math.asin(r_ecef[2] / np.linalg.norm(r_ecef)))
        for j, g in enumerate(gss):
            e, _, d = _look_angles(r_ecef, g.ecef, g.lat_rad, g.lon_rad)
            el[k, j], rng[k, j] = e, d
    rr = np.gradient(rng, step, axis=0)
    return np.arange(n) * step / 3600.0, el, rng, rr, lat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    prop, gss, t0 = build()
    wins = prop.contact_windows(duration_s=48 * 3600.0, step_s=10.0)
    print(f"T1 passes in 48 h: {len(wins)}  ({len(wins)/2:.1f} per day); mean duration "
          f"{np.mean([w['duration_s'] for w in wins])/60:.2f} min")
    for g in gss:
        ws = [w for w in wins if w["gs_name"] == g.name]
        print(f"   {g.name:10s} {len(ws)/2:5.1f} passes/day")
    t, el, rng, rr, lat = sweep(prop, gss, t0)
    vis = np.array([el[:, j] >= g.min_elevation_deg for j, g in enumerate(gss)]).T
    samples = vis.sum() / 2.0
    print(f"T2 range samples per day at 10 s (all stations): {samples:.0f}")
    anyv = vis.any(axis=1)
    print(f"T3 fraction of time in contact with >= 1 station: {anyv.mean():.3f}")
    # longest gap
    gaps, cur = [], 0
    for v in anyv:
        if not v:
            cur += 1
        else:
            if cur:
                gaps.append(cur)
            cur = 0
    print(f"T3 longest gap {max(gaps)*10/60:.1f} min; median gap {np.median(gaps)*10/60:.1f} min")
    print(f"T4 |sub-satellite latitude| in contact: min {np.min(np.abs(lat[anyv])):.1f} deg; "
          f"fraction of in-contact samples with |lat| > 50 deg: {np.mean(np.abs(lat[anyv]) > 50):.3f}")
    rv, rrv = rng[vis], rr[vis]
    print(f"T5 slant range in contact: min {rv.min():.0f} km, max {rv.max():.0f} km; "
          f"max |range rate| {np.abs(rrv).max():.2f} km/s")
    if args.npz:
        np.savez(args.npz, t=t, el=el, vis=vis, lat=lat, names=np.array([g.name for g in gss]))


if __name__ == "__main__":
    main()

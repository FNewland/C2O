#!/usr/bin/env python3
"""S5 Ch 4 numbers: daylight coverage of EOSAT-1's ocean-current target regions.

SGP4 propagation of the TLE for 30 days from t0 at 10 s steps; sub-satellite point
on the WGS-84 ellipsoid; a ground point is imaged when its great-circle distance
from the sub-satellite point is within half the swath and the local solar
elevation exceeds the target's min_solar_elevation_deg (planning/imaging_targets.yaml).
Swath cases: 273 km (payload.yaml optics at 513 km) and 240 km (the 2026-08 ruling).
Outputs per target: fraction of the 1-deg grid of the box imaged within each
revisit window (revisit_days), and the revisit gaps at the box centre.
Check: the daily number of daylit equator crossings equals the nodal revolutions
per day; the coverage fraction of a band rises with latitude as 1/cos(lat).
Run: python3 -I ch04_coverage.py   (writes ch04_coverage.json)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402

RE_MEAN = 6371.0088


def unit(lat, lon):
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)


def main(days=30, step=10.0):
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    tg = yaml.safe_load((A.CFG / "planning" / "imaging_targets.yaml").read_text(encoding="utf-8"))
    targets = tg["imaging_targets"]
    n = int(days * 86400 / step)
    sub = np.empty((n, 2)); sunv = np.empty((n, 3)); tt = np.arange(n) * step
    for k in range(n):
        t = t0 + timedelta(seconds=float(tt[k]))
        r, v = A.teme_state(sat, t)
        re, _ = A.teme_to_ecef(r, v, t)
        lat, lon, _ = A.ecef_to_geodetic(re)
        sub[k] = (lat, lon)
        if k % 60 == 0:
            jd, fr = A.jd_of(t)
            s_ecef = A.rot3(A.gmst82(jd + fr)) @ Fz.sun_vector_km(t)
            s_hat = s_ecef / np.linalg.norm(s_ecef)
        sunv[k] = s_hat
    U = unit(sub[:, 0], sub[:, 1])
    out = {"days": days, "step_s": step}
    # equator crossings (ascending) per day
    asc = np.where((sub[:-1, 0] < 0) & (sub[1:, 0] >= 0))[0]
    out["ascending_crossings_per_day"] = len(asc) / days
    for swath in (273.0, 240.0):
        half = swath / 2 / RE_MEAN
        res = {}
        for T in targets:
            b = T["region"]
            lats = np.radians(np.arange(b["min_lat"] + 0.5, b["max_lat"], 1.0))
            lons = np.radians(np.arange(b["min_lon"] + 0.5, b["max_lon"], 1.0))
            LA, LO = np.meshgrid(lats, lons, indexing="ij")
            P = unit(LA.ravel(), LO.ravel())                      # (m,3)
            m = (np.degrees(sub[:, 0]) > b["min_lat"] - 3) & (np.degrees(sub[:, 0]) < b["max_lat"] + 3)
            idx = np.where(m)[0]
            first = np.full((len(P), 0), 0.0)
            hits = [[] for _ in range(len(P))]
            for k in idx:
                d = np.arccos(np.clip(P @ U[k], -1, 1))
                ok = d < half
                if not ok.any():
                    continue
                sel = np.where(ok)[0]
                elev = np.degrees(np.arcsin(np.clip(P[sel] @ sunv[k], -1, 1)))
                for j in sel[elev > T["min_solar_elevation_deg"]]:
                    if not hits[j] or tt[k] - hits[j][-1] > 3600:
                        hits[j].append(tt[k])
            Dw = T["revisit_days"] * 86400
            fr = []
            for w0 in np.arange(0, days * 86400 - Dw + 1, 86400):
                cov = np.mean([any(w0 <= h < w0 + Dw for h in hs) for hs in hits])
                fr.append(cov)
            # centre point gaps
            c = len(P) // 2
            cl = np.radians(0.5 * (b["min_lat"] + b["max_lat"])); co = np.radians(0.5 * (b["min_lon"] + b["max_lon"]))
            j = np.argmin(np.linalg.norm(P - unit(cl, co), axis=1))
            h = np.array(hits[j]) / 86400
            gaps = np.diff(h) if len(h) > 1 else np.array([days])
            res[T["name"]] = {"revisit_days": T["revisit_days"], "window_coverage_mean": float(np.mean(fr)),
                              "window_coverage_min": float(np.min(fr)), "centre_accesses": int(len(h)),
                              "centre_gap_max_day": float(gaps.max()), "centre_gap_mean_day": float(gaps.mean()),
                              "centre_lat_deg": math.degrees(cl),
                              "theory_daily_fraction": swath / (2 * math.pi * RE_MEAN / out["ascending_crossings_per_day"] * math.cos(cl)),
                              "theory_window_coverage": min(1.0, T["revisit_days"] * swath / (2 * math.pi * RE_MEAN / out["ascending_crossings_per_day"] * math.cos(cl)))}
        out[f"swath_{swath:.0f}km"] = res
    sp45 = 2 * math.pi * RE_MEAN / out["ascending_crossings_per_day"] * math.cos(math.radians(45))
    out["mean_revisit_45deg_20km_swath_day"] = sp45 / 20.0
    out["mean_revisit_45deg_273km_swath_day"] = sp45 / 273.0
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_coverage.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()

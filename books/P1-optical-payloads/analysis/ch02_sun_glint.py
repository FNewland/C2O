#!/usr/bin/env python3
"""P1 Chapter 2 -- solar zenith and sun-glint geometry along EOSAT-1 day passes.

Works in a Sun-fixed equatorial frame (x towards the Sun's right ascension,
z the Earth's spin axis).  In that frame the orbit plane of a Sun-synchronous
orbit is fixed: the ascending node sits at hour angle (LTAN - 12 h) x 15 deg.
Local solar time of the sub-satellite point depends only on the right-
ascension difference from the Sun, so Earth rotation drops out.

For each argument of latitude u on the ascending (day) half and each of three
solar declinations (equinox 0, June solstice +23.44, December solstice -23.44
deg) the script computes:
  * the solar zenith angle at the sub-satellite point;
  * the glint angle across the swath: the angle between the direction from a
    ground point to the satellite and the specular reflection of the Sun
    direction about the local vertical (flat sea, no waves); its minimum and
    whether the minimum lies east or west of the ground track;
  * the latitudes where the planner's 10 deg solar-elevation gate
    (planner.yaml default_min_solar_elevation_deg) is met.
Inputs: LTAN 10:01 (O1 NUMBER_LOG, derived from orbit.yaml RAAN at the epoch),
inclination 97.39 deg, 513 km, the 29.856 deg FOV.
Independent checks: the glint angle at nadir equals the solar zenith angle
(specular geometry), and the minimum glint angle lies on the Sun side of the
track (the specular point lies between the sub-satellite and sub-solar points).
Run: python3 books/P1-optical-payloads/analysis/ch02_sun_glint.py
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
planner = yaml.safe_load(open(CFG / "planning" / "planner.yaml", encoding="utf-8"))
payload = yaml.safe_load(open(CFG / "subsystems" / "payload.yaml", encoding="utf-8"))

LTAN_H = 10 + 1 / 60                       # O1 NUMBER_LOG: LTAN at epoch 10:01
RE = float(orbit["earth_radius_km"])
H = float(orbit["altitude_km"])
INC = math.radians(float(orbit["inclination_deg"]))
GATE = float(planner["imaging"]["default_min_solar_elevation_deg"])
GLINT_LIM = 20.0                           # [ASSUMPTION] glint-angle exclusion used for the illustration
P = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
NPX = int(payload["pixels_across_track"])
HALF = math.atan(NPX * P / 2 / F)
r = RE + H
LAM = math.pi - HALF - (math.pi - math.asin(r / RE * math.sin(HALF)))
OM = math.radians((LTAN_H - 12) * 15)     # node hour angle relative to the Sun
CASES = {"equinox": 0.0, "june_solstice": 23.44, "december_solstice": -23.44}

u_deg = np.linspace(-89, 89, 357)
lam_x = np.linspace(-LAM, LAM, 81)        # cross-track central angle (+ = right of track)
out = {"ltan_h": LTAN_H, "node_hour_angle_deg": math.degrees(OM), "glint_limit_deg": GLINT_LIM, "cases": {}}
for name, dec in CASES.items():
    S = np.array([math.cos(math.radians(dec)), 0.0, math.sin(math.radians(dec))])
    rec = dict(lat=[], sza=[], glint_min=[], glint_side=[], glint_nadir=[], lst=[])
    for ud in u_deg:
        u = math.radians(ud)
        rhat = np.array([math.cos(OM) * math.cos(u) - math.sin(OM) * math.sin(u) * math.cos(INC),
                         math.sin(OM) * math.cos(u) + math.cos(OM) * math.sin(u) * math.cos(INC),
                         math.sin(u) * math.sin(INC)])
        that = np.array([-math.cos(OM) * math.sin(u) - math.sin(OM) * math.cos(u) * math.cos(INC),
                         -math.sin(OM) * math.sin(u) + math.cos(OM) * math.cos(u) * math.cos(INC),
                         math.cos(u) * math.sin(INC)])
        nhat = np.cross(rhat, that)                   # left of track; right = -nhat
        lat = math.degrees(math.asin(rhat[2]))
        sat = rhat * r
        best, side, gn = 1e9, 0.0, None
        east = np.cross([0, 0, 1.0], rhat)
        east /= np.linalg.norm(east)
        for lx in lam_x:
            g = math.cos(lx) * rhat - math.sin(lx) * nhat
            if np.dot(S, g) <= 0:
                continue
            v = sat - RE * g
            v /= np.linalg.norm(v)
            spec = 2 * np.dot(S, g) * g - S
            ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(spec, v))))))
            if abs(lx) < 1e-12:
                gn = ang
            if ang < best:
                best = ang
                side = float(np.dot(g - rhat, east))
        sza = math.degrees(math.acos(float(np.dot(S, rhat))))
        lst = 12 + math.degrees(math.atan2(rhat[1], rhat[0])) / 15
        rec["lat"].append(lat)
        rec["sza"].append(sza)
        rec["glint_min"].append(best)
        rec["glint_side"].append("east" if side > 0 else "west")
        rec["glint_nadir"].append(gn)
        rec["lst"].append(lst)
    lat = np.array(rec["lat"])
    sza = np.array(rec["sza"])
    gm = np.array(rec["glint_min"])
    ok = sza <= 90 - GATE
    rec["gate_lat_range"] = [float(lat[ok].min()), float(lat[ok].max())] if ok.any() else None
    gl = gm < GLINT_LIM
    rec["glint_lat_range"] = [float(lat[gl].min()), float(lat[gl].max())] if gl.any() else None
    rec["min_sza"] = float(sza.min())
    rec["lat_of_min_sza"] = float(lat[np.argmin(sza)])
    rec["min_glint"] = float(gm.min())
    rec["lat_of_min_glint"] = float(lat[np.argmin(gm)])
    rec["side_at_min_glint"] = rec["glint_side"][int(np.argmin(gm))]
    rec["check_nadir_glint_eq_sza_maxdiff"] = float(np.nanmax(np.abs(np.array(rec["glint_nadir"], dtype=float) - sza)))
    i0 = int(np.argmin(np.abs(lat)))
    rec["equator"] = dict(sza=float(sza[i0]), glint_min=float(gm[i0]), lst=rec["lst"][i0], side=rec["glint_side"][i0])
    out["cases"][name] = rec

with open(HERE / "ch02_sun_glint.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(f"LTAN {LTAN_H:.3f} h, node hour angle {math.degrees(OM):.2f} deg, gate {GATE} deg, glint limit {GLINT_LIM} deg (assumed)")
print("| Case | SZA at equator (deg) | LST at equator (h) | Min SZA (deg) at lat | Gate met for lat | Min glint in swath (deg) at lat, side | Glint < 20 deg for lat | nadir glint - SZA max diff |")
print("|---|---|---|---|---|---|---|---|")
for name, d in out["cases"].items():
    gr = d["gate_lat_range"]
    glr = d["glint_lat_range"]
    print(f"| {name} | {d['equator']['sza']:.1f} | {d['equator']['lst']:.2f} | {d['min_sza']:.1f} at {d['lat_of_min_sza']:.1f} | "
          f"{gr[0]:.1f} to {gr[1]:.1f} | {d['min_glint']:.1f} at {d['lat_of_min_glint']:.1f}, {d['side_at_min_glint']} | "
          f"{('%.1f to %.1f' % tuple(glr)) if glr else 'none'} | {d['check_nadir_glint_eq_sza_maxdiff']:.2e} |")

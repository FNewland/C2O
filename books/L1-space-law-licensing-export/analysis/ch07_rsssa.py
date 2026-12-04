#!/usr/bin/env python3
"""L1 Chapter 7 — Remote sensing licensing (RSSSA): computed numbers.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch07_rsssa.py
Writes ch07_rsssa.json next to this file (and ch07_footprint_samples.npz for Fig 7.4).

Sections
  C7.1  Spatial resolution statement for RSSSR Schedule 1 item 13(f): GSD and swath at
        450 / 513 / 600 km (flat and spherical), diffraction limit with E-1 (30 mm), and
        the resolution figure an application would state
  C7.2  Data-handling numbers for the data protection plan (store, images, archive rule)
  C7.3  RSSSA reporting calendar from T-0 (RSSSR ss. 7, 20, 22, 23)
  C7.4  Imaging opportunity by jurisdiction (SGP4 from the orbit.yaml TLE; coarse
        hand-coded polygons for Canada and the USA, labelled approximate), August and
        December weeks, with an analytic latitude-dwell check
  C7.5  Contacts per station and per jurisdiction over 48 h from T-0 (check: O1 Table 10.1)

Standard library + numpy + PyYAML + sgp4.
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
RE = 6378.137
F_WGS = 1 / 298.257223563


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


orbit = load("orbit.yaml")
pay = load("subsystems/payload.yaml")
mission = load("mission.yaml")
out: dict = {}

# ------------------------------------------------------------------ C7.1 resolution
p = pay["pixel_pitch_um"] * 1e-6
f = pay["focal_length_mm"] * 1e-3
npx = pay["pixels_across_track"]
half = math.atan(npx * p / 2 / f)
D = 0.030                                   # E-1 [EXTENSION] clear aperture, m
lam_max = max(mission["payload"]["bands"]) * 1e-9


def geom(h_km):
    gsd = h_km * 1e3 * p / f
    sw_flat = 2 * h_km * math.tan(half)
    rho = math.asin(RE / (RE + h_km))
    eps = math.acos(math.sin(half) / math.sin(rho))
    lam = math.pi / 2 - half - eps
    sw_sph = 2 * RE * lam
    diff = 1.22 * lam_max / D * h_km * 1e3          # Rayleigh ground resolution at the longest band
    # edge-of-swath pixel footprint across track (spherical): GSD / (cos(eta) * sin(eps)) approx
    d_edge = (RE + h_km) * math.cos(half) - math.sqrt(RE ** 2 - ((RE + h_km) * math.sin(half)) ** 2)
    gsd_edge_across = d_edge * 1e3 * p / f / math.sin(eps)
    return {"h_km": h_km, "gsd_m": round(gsd, 2), "swath_flat_km": round(sw_flat, 1),
            "swath_sph_km": round(sw_sph, 1), "edge_elev_deg": round(math.degrees(eps), 1),
            "diffraction_rayleigh_865nm_m": round(diff, 1), "slant_edge_km": round(d_edge, 1),
            "gsd_edge_across_m": round(gsd_edge_across, 1)}


res = {str(h): geom(h) for h in (450.0, 513.0, 600.0)}
f_number = f / D
blur = 2.44 * lam_max * f_number * 1e6
out["C7.1"] = {"geometry": res, "f_number": round(f_number, 2), "airy_blur_um_865": round(blur, 2),
               "pixel_um": pay["pixel_pitch_um"], "ifov_urad": round(p / f * 1e6, 2),
               "full_fov_deg": round(2 * math.degrees(half), 3),
               "stated_resolution_513_m": max(res["513.0"]["gsd_m"], res["513.0"]["diffraction_rayleigh_865nm_m"]),
               "courseware_swath_km": 240.0,
               "swath_excess_over_courseware_pct": round(100 * (res["513.0"]["swath_flat_km"] / 240.0 - 1), 1)}
assert res["513.0"]["gsd_m"] == 33.39 and res["513.0"]["swath_flat_km"] == 273.5   # NUMBERS H1

# ------------------------------------------------------------------ C7.2 data handling
store = pay["total_storage_mb"]
img = pay["image_size_mb"]
raw_phys_mb = npx * len(mission["payload"]["bands"]) * pay["bits_per_pixel"] * 2048 / 8 / 1e6
out["C7.2"] = {"store_MB": store, "image_MB": img, "images_in_store": int(store // img),
               "physical_raw_frame_MB": round(raw_phys_mb, 1),
               "ratio_physical_to_config": round(raw_phys_mb / img, 1),
               "archive_min_months_s17": 15, "notice_after_months_s17": 12, "wait_after_notice_months": 3,
               "records_retention_years_s16": 1}

# ------------------------------------------------------------------ C7.3 calendar
t0 = dt.date(2026, 8, 20)
op = t0 - dt.timedelta(days=60)
out["C7.3"] = {"T0": t0.isoformat(),
               "complete_application_by_(180 d before T0-60 d)": (op - dt.timedelta(days=180)).isoformat(),
               "launch_report_by_(s.22, >=45 d before)": (t0 - dt.timedelta(days=45)).isoformat(),
               "operational_report_by_(s.23, 21 d after) [assumed commissioning end T0+60 d]":
                   (t0 + dt.timedelta(days=60 + 21)).isoformat(),
               "design_review_report_lag_days_s20": 45,
               "amendment_decision_days_s7": 90}

# ------------------------------------------------------------------ C7.4 footprint
# Coarse hand-coded polygons (lon, lat), degrees. [ASSUMPTION: outlines to ~1 deg; the
# Arctic archipelago is enclosed with its channels; adequate for an order-of-magnitude
# imaging-time estimate, not for boundary work.]
CANADA = [
    [(-141, 69.6), (-136, 68.9), (-129, 70.0), (-121, 69.5), (-114, 68.3), (-108, 68.6), (-98, 67.8),
     (-94, 69.0), (-89, 68.5), (-82, 68.5), (-81, 64.0), (-87, 64.0), (-93, 61.0), (-94.8, 59.0),
     (-92, 57.0), (-87, 55.8), (-82.3, 55.1), (-82, 52.9), (-79, 51.5), (-78.5, 54.5), (-77, 58.5),
     (-78, 62.3), (-73, 62.0), (-69.5, 61.0), (-64.5, 60.3), (-61.5, 56.0), (-57, 53.5), (-55.7, 52.0),
     (-60, 50.2), (-64.5, 49.0), (-64.2, 48.5), (-61, 46.5), (-60, 46.0), (-66, 43.5), (-67, 45.0),
     (-69.2, 47.4), (-71, 45.0), (-74.7, 45.0), (-76.5, 44.0), (-79, 43.5), (-79, 43.0), (-82.5, 41.7),
     (-83.1, 42.1), (-82.4, 43.0), (-84, 46.5), (-89, 48.0), (-95.15, 49.0), (-123.0, 49.0),
     (-123.5, 48.3), (-125.5, 48.9), (-128.5, 50.7), (-130.5, 54.3), (-130, 55.9), (-133.4, 58.4),
     (-137.5, 59.0), (-139, 60.3), (-141, 60.3)],
    [(-59.4, 47.6), (-56, 51.6), (-55.5, 49.9), (-53, 46.6)],                       # Newfoundland
    [(-80, 63.5), (-73, 62.2), (-65, 62.5), (-61.8, 66.6), (-68, 70.5), (-77, 72.7), (-90, 73.8),
     (-85, 69.8)],                                                                   # Baffin and Foxe
    [(-125, 72), (-115, 74.5), (-122, 76), (-110, 78), (-95, 81), (-75, 83), (-62, 82.3), (-70, 79),
     (-78, 76), (-90, 74.8), (-97, 72.5), (-101, 70.0), (-111, 68.6), (-117, 69.6), (-125, 71.5)],
]
USA = [
    [(-124.7, 48.4), (-123, 49), (-95.15, 49), (-89, 48), (-84, 46.5), (-82.4, 43), (-79, 43.2),
     (-76.5, 44), (-74.7, 45), (-71, 45), (-69.2, 47.4), (-67, 45), (-70.7, 43), (-70, 41.6),
     (-74, 40.5), (-75.5, 38.5), (-76, 35), (-81, 31.5), (-80, 26.5), (-81.8, 24.6), (-82.8, 28),
     (-84.5, 30), (-89.5, 30.2), (-94, 29.5), (-97.2, 26), (-99.5, 27.5), (-104.5, 29.6),
     (-106.5, 31.8), (-111, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-120.6, 34.5), (-122.5, 37.5),
     (-124.3, 40.3)],
    [(-141, 69.6), (-156.8, 71.3), (-166, 68.8), (-162, 66), (-168, 65.6), (-161.5, 58.7),
     (-164.6, 54.4), (-153, 57.5), (-148, 60), (-141, 60.3)],                       # Alaska
]


def in_poly(lon, lat, poly):
    x = np.asarray(lon); y = np.asarray(lat)
    inside = np.zeros(x.shape, bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        cond = ((y1 > y) != (y2 > y))
        xint = (x2 - x1) * (y - y1) / ((y2 - y1) if y2 != y1 else 1e-12) + x1
        inside ^= cond & (x < xint)
    return inside


def in_region(lon, lat, region):
    m = np.zeros(np.asarray(lon).shape, bool)
    for poly in region:
        m |= in_poly(lon, lat, poly)
    return m


def poly_area_km2(region):
    """Spherical-excess area by numerical integration on a 0.05-deg grid (independent of
    the ray-casting edges only through the same test)."""
    tot = 0.0
    for poly in region:
        lons = [q[0] for q in poly]; lats = [q[1] for q in poly]
        g = 0.05
        LO, LA = np.meshgrid(np.arange(min(lons), max(lons), g) + g / 2,
                             np.arange(min(lats), max(lats), g) + g / 2)
        m = in_poly(LO, LA, poly)
        cell = (math.radians(g) ** 2) * RE ** 2 * np.cos(np.radians(LA))
        tot += float((cell * m).sum())
    return tot


sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])


def gmst_rad(jd):
    T = (jd - 2451545.0) / 36525.0
    g = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * T * T
    return math.radians(g % 360.0)


def sun_eci(jd):
    n = jd - 2451545.0
    L = math.radians((280.460 + 0.9856474 * n) % 360)
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps = math.radians(23.439 - 4e-7 * n)
    return np.array([math.cos(lam), math.cos(eps) * math.sin(lam), math.sin(eps) * math.sin(lam)])


def track(start: dt.datetime, hours: float, step_s: float):
    N = int(hours * 3600 / step_s)
    rec = []
    for k in range(N):
        t = start + dt.timedelta(seconds=k * step_s)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second + t.microsecond * 1e-6)
        e, r, v = sat.sgp4(jd, fr)
        th = gmst_rad(jd + fr)
        c, s = math.cos(th), math.sin(th)
        x, y, z = c * r[0] + s * r[1], -s * r[0] + c * r[1], r[2]
        vx, vy, vz = c * v[0] + s * v[1], -s * v[0] + c * v[1], v[2]
        su = sun_eci(jd + fr)
        sx, sy, sz = c * su[0] + s * su[1], -s * su[0] + c * su[1], su[2]
        rec.append((x, y, z, vx, vy, vz, sx, sy, sz))
    return np.array(rec)


def geodetic(x, y, z):
    lon = np.degrees(np.arctan2(y, x))
    lat = np.degrees(np.arctan2(z, np.hypot(x, y) * (1 - F_WGS) ** 2))   # good to ~0.01 deg here
    return lon, lat


def imaging_stats(start, hours=168.0, step=10.0, half_swath_km=None, sza_max=80.0):
    A = track(start, hours, step)
    r = A[:, 0:3]; v = A[:, 3:6]; s = A[:, 6:9]
    rn = r / np.linalg.norm(r, axis=1)[:, None]
    # cross-track unit vector (horizontal, perpendicular to velocity)
    ct = np.cross(rn, v); ct /= np.linalg.norm(ct, axis=1)[:, None]
    lon0, lat0 = geodetic(*(rn * RE).T)
    pts = [(lon0, lat0)]
    if half_swath_km:
        ang = half_swath_km / RE
        for sgn in (+1, -1):
            q = rn * math.cos(ang) + sgn * ct * math.sin(ang)
            pts.append(geodetic(*(q * RE).T))
    sza = np.degrees(np.arccos(np.clip(np.sum(rn * s, axis=1), -1, 1)))
    day = sza < sza_max
    stats = {}
    for name, reg in (("Canada", CANADA), ("USA", USA)):
        nadir_in = in_region(*pts[0], reg)
        any_in = nadir_in.copy()
        for q in pts[1:]:
            any_in |= in_region(*q, reg)
        days = hours / 24
        stats[name] = {"nadir_min_per_day_all": round(nadir_in.sum() * step / 60 / days, 1),
                       "nadir_min_per_day_daylit": round((nadir_in & day).sum() * step / 60 / days, 1),
                       "swath_min_per_day_daylit": round((any_in & day).sum() * step / 60 / days, 1)}
    stats["daylit_fraction_of_orbit"] = round(float(day.mean()), 3)
    stats["daylit_min_per_day"] = round(day.sum() * step / 60 / (hours / 24), 1)
    return stats, lon0, lat0, day


half_sw = res["513.0"]["swath_sph_km"] / 2
t_aug = dt.datetime(2026, 8, 20, 12, 0, 0)
t_dec = dt.datetime(2026, 12, 21, 12, 0, 0)
aug, lon_a, lat_a, day_a = imaging_stats(t_aug, half_swath_km=half_sw)
dec, _, _, _ = imaging_stats(t_dec, half_swath_km=half_sw)

# Analytic check (no Earth rotation model, longitude uniform): fraction of time over a
# region = sum over cells of p(lat) dlat * dlon / 360, with the latitude dwell density
# p(lat) = cos(lat) / (pi * sqrt(sin^2 i - sin^2 lat)) for a circular orbit.
inc = math.radians(float(orbit["inclination_deg"]))


def analytic_fraction(region, g=0.1):
    """Exact per-row integral of the dwell density: time fraction with latitude in
    [phi1, phi2] is (1/pi)[asin(sin phi2 / sin i) - asin(sin phi1 / sin i)] (one hemisphere
    crossing counted twice per orbit, so this is already the full-orbit fraction)."""
    si = math.sin(inc)
    def F(phi_deg):
        x = max(-1.0, min(1.0, math.sin(math.radians(phi_deg)) / si))
        return math.asin(x) / math.pi
    tot = 0.0
    for poly in region:
        lons = [q[0] for q in poly]; lats = [q[1] for q in poly]
        for la in np.arange(min(lats), max(lats), g):
            lo_c = np.arange(min(lons), max(lons), g) + g / 2
            m = in_poly(lo_c, np.full(lo_c.shape, la + g / 2), poly)
            tot += (F(la + g) - F(la)) * m.sum() * g / 360.0
    return tot


fr_can = analytic_fraction(CANADA)
fr_usa = analytic_fraction(USA)
out["C7.4"] = {
    "half_swath_km": round(half_sw, 2),
    "polygon_area_Mkm2": {"Canada_coarse": round(poly_area_km2(CANADA) / 1e6, 2),
                          "USA_coarse": round(poly_area_km2(USA) / 1e6, 2)},
    "August_week_from_T0": aug, "December_week": dec,
    "check_analytic_nadir_min_per_day": {"Canada": round(fr_can * 1440, 1), "USA": round(fr_usa * 1440, 1)},
    "sza_max_deg": 80.0,
}
np.savez_compressed(HERE / "ch07_footprint_samples.npz", lon=lon_a[:8640], lat=lat_a[:8640], day=day_a[:8640])

# ------------------------------------------------------------------ C7.5 station contacts (48 h)
stations = orbit["ground_stations"]


def ecef_station(lat, lon, alt):
    la, lo = math.radians(lat), math.radians(lon)
    a = RE; e2 = F_WGS * (2 - F_WGS)
    N = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return np.array([(N + alt) * math.cos(la) * math.cos(lo), (N + alt) * math.cos(la) * math.sin(lo),
                     (N * (1 - e2) + alt) * math.sin(la)]), np.array([math.cos(la) * math.cos(lo),
                                                                     math.cos(la) * math.sin(lo), math.sin(la)])


A48 = track(dt.datetime(2026, 8, 20, 12, 0, 0), 48.0, 10.0)
JUR = {"Iqaluit": "Canada", "Inuvik": "Canada", "Svalbard": "Norway (Svalbard)",
       "Troll": "Antarctica (Norwegian station)", "O'Higgins": "Antarctica (German station at a Chilean base)"}
O1_PASSES = {"Svalbard": 13.0, "Troll": 11.0, "Inuvik": 10.5, "O'Higgins": 8.0, "Iqaluit": 9.0}
cont = {}
for st in stations:
    pos, up = ecef_station(st["lat_deg"], st["lon_deg"], st["alt_km"])
    rel = A48[:, 0:3] - pos
    el = np.degrees(np.arcsin(np.sum(rel * up, axis=1) / np.linalg.norm(rel, axis=1)))
    vis = el >= st["min_elevation_deg"]
    passes = int(np.sum(vis[1:] & ~vis[:-1]) + (1 if vis[0] else 0))
    cont[st["name"]] = {"jurisdiction": JUR[st["name"]], "passes_per_day": passes / 2,
                        "contact_min_per_day": round(vis.sum() * 10 / 60 / 2, 1),
                        "O1_table_10_1_passes_per_day": O1_PASSES[st["name"]]}
by_j = {}
for k, v in cont.items():
    by_j.setdefault(v["jurisdiction"], 0.0)
    by_j[v["jurisdiction"]] += v["contact_min_per_day"]
out["C7.5"] = {"stations": cont, "contact_min_per_day_by_jurisdiction": {k: round(v, 1) for k, v in by_j.items()},
               "canada_share_pct": round(100 * by_j["Canada"] / sum(by_j.values()), 1)}

(HERE / "ch07_rsssa.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=1))

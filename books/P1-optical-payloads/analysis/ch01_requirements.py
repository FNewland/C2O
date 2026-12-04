#!/usr/bin/env python3
"""P1 Chapter 1 -- requirement numbers, comparator table and platform flow-down.

Computes every number Chapter 1 quotes:
  * the EOSAT-1 geometric requirements (GSD, swath) and the aggregation factors
    to the IOCCG-13 300 m and 1 km product scales;
  * WE 1.2: SpaceCDF's first-cut payload geometry
    (spacecdf_common.physics.payload_sizing) against the flat- and
    spherical-Earth results;
  * the comparator table of flown imagers (GSD, swath, implied pixel count);
  * the platform numbers that follow from the payload (jitter in urad,
    geolocation pointing, raw data rate, power while imaging);
  * the numerical answers to the chapter's problems.

Inputs: sim/configs/eosat1/ (read-only), EOSAT1_EXTENSIONS.md values, and
published instrument figures cited in SOURCES.md (keys in comments).
Run:  python3 books/P1-optical-payloads/analysis/ch01_requirements.py
Writes ch01_requirements.json next to this script and prints Markdown rows.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics import payload_sizing as ps  # noqa: E402


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


payload = load("subsystems/payload.yaml")
orbit = load("orbit.yaml")
eps = load("subsystems/eps.yaml")
aocs = load("subsystems/aocs.yaml")
N_PX = int(payload["pixels_across_track"])
P = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
BITS = int(payload["bits_per_pixel"])
LINE_RATE = float(payload["line_rate_hz"])
H_KM = float(orbit["altitude_km"])
RE = float(orbit["earth_radius_km"])
MU = 398600.4418
N_BANDS = 4
F_NUMBER = 2.8                       # X-02

rows = []
R = {}


def row(name, value, unit, inputs, check=""):
    rows.append((name, value, unit, inputs, check))


# ---------------------------------------------------------------- geometry
ifov = P / F
gsd = H_KM * 1e3 * ifov
half = math.atan(N_PX * P / 2 / F)
swath_flat = 2 * H_KM * math.tan(half)
r = RE + H_KM
eps_t = math.pi - math.asin(r / RE * math.sin(half))
lam = math.pi - half - eps_t
swath_sph = 2 * RE * lam
R["gsd_m"] = gsd
R["swath_flat_km"] = swath_flat
R["swath_sph_km"] = swath_sph
R["fov_deg"] = 2 * math.degrees(half)
R["nx_check_km"] = N_PX * gsd / 1e3          # N * GSD, identical to flat swath? (no: tan vs angle)
row("IFOV p/f", f"{ifov*1e6:.2f}", "urad", "payload.yaml", "dimension m/m")
row("Nadir GSD", f"{gsd:.2f}", "m", "513 km, 5.5 um, 84.5 mm", "manual 06 Sec. 2: ~33.4 m")
row("Full FOV", f"{R['fov_deg']:.3f}", "deg", "8192 x 5.5 um, 84.5 mm", "= planner.yaml fov_deg")
row("Swath, flat Earth 2h tan(FOV/2)", f"{swath_flat:.1f}", "km", "", "= N*GSD exactly (see WE 1.2)")
row("Swath, spherical Earth", f"{swath_sph:.1f}", "km", "Re = 6371 km", "0.3 % above flat; NUMBERS H1")

# Aggregation to product scales (IOCCG-13 Sec. 4.8.2.2: 300 m coastal, 1 km open ocean)
for scale in (300.0, 1000.0):
    side = scale / gsd
    R[f"agg_side_{int(scale)}"] = side
    R[f"agg_n_{int(scale)}"] = side ** 2
    R[f"agg_int_{int(scale)}"] = round(side) ** 2
    row(f"Pixels per side of a {scale:.0f} m cell", f"{side:.2f}", "px", "GSD 33.39 m",
        f"integer block {round(side)} x {round(side)} = {round(side)**2}")
    row(f"Pixels in a {scale:.0f} m cell", f"{side**2:.0f}", "px", "", "sqrt gain " + f"{side:.2f}")

# ---------------------------------------------------------------- WE 1.2 SpaceCDF
cg = ps.camera_geometry(altitude_km=H_KM, pixel_pitch_um=5.5, resolution_px=(N_PX, 1),
                        focal_length_mm=84.5)
gsd_cdf = ps.native_gsd_m(H_KM, 5.5, 84.5)
R["spacecdf"] = dict(native_gsd_m=gsd_cdf, camera_geometry=cg)
# N*GSD equals 2 h tan(atan(N p / 2f)) exactly, because tan(atan(x)) = x
nx_gsd = N_PX * gsd / 1e3
R["N_times_GSD_km"] = nx_gsd
row("SpaceCDF native_gsd_m", f"{gsd_cdf:.2f}", "m", "payload_sizing.native_gsd_m(513,5.5,84.5)", "equals h p / f")
row("SpaceCDF camera_geometry swath", f"{cg['swath_km']:.1f}", "km", "rounded by the function", "N*GSD")
row("N x GSD", f"{nx_gsd:.3f}", "km", "", f"flat formula {swath_flat:.3f} km: identical")
row("Spherical minus flat swath", f"{swath_sph - swath_flat:.2f}", "km", "", f"{(swath_sph/swath_flat-1)*100:.2f} %")

# SpaceCDF size_optical_imager at its default f/8 for the EOSAT-1 GSD (Ch. 3 discusses)
soi = ps.size_optical_imager(gsd_m=gsd, altitude_km=H_KM, pixel_size_um=5.5,
                             swath_pixels=N_PX, f_number=8.0)
R["size_optical_imager_f8"] = dict(aperture_mm=soi.aperture_m * 1e3, focal_mm=soi.focal_length_m * 1e3,
                                   swath_km=soi.swath_km, data_rate_mbps=soi.data_rate_mbps,
                                   mass_kg=soi.mass_kg, power_w=soi.power_w)

# ---------------------------------------------------------------- comparator table
# Each entry: GSD (m), swath (km), source key. Swath / GSD = implied pixels across track.
comparators = [
    # name, gsd_lo, gsd_hi, swath_km, bands, key, note
    ("EOSAT-1 (this book)", gsd, gsd, swath_flat, 4, "config", "pushbroom"),
    ("HawkEye (SeaHawk, 3U)", 120, 120, 200, 8, "HAWKEYE", "scene width 200 km at ~575 km"),
    ("Landsat 8 OLI", 30, 30, 185, 9, "KNIGHT2014", "pushbroom, 14 FPMs"),
    ("Sentinel-2A MSI (VNIR 10 m)", 10, 10, 295, 13, "GASCON2017", "compound swath, 786 km"),
    ("TriScape100", 4.75, 4.75, 19.4, 3, "SIMERA-TS100", "frame, at 500 km"),
    ("Dove Classic (PS2)", 3.0, 4.1, 24.0, 4, "PLANET-SPECS", "frame 24 x 8 km"),
    ("SuperDove (PSB.SD)", 3.7, 4.2, 32.5, 8, "PLANET-SPECS", "frame 32.5 x 19.6 km"),
]
comp_out = []
for name, glo, ghi, sw, nb, key, note in comparators:
    gmid = 0.5 * (glo + ghi)
    npx = sw * 1e3 / gmid
    comp_out.append(dict(name=name, gsd_lo=glo, gsd_hi=ghi, gsd_mid=gmid, swath_km=sw, bands=nb,
                         key=key, note=note, implied_px=npx,
                         px_per_1km=(1000 / gmid) ** 2, px_per_300m=(300 / gmid) ** 2))
    row(f"{name}: implied pixels across", f"{npx:.0f}", "px", f"{sw} km / {gmid:.3g} m [{key}]", note)
R["comparators"] = comp_out
# Checks against known pixel counts
ts_implied = 19.4e3 / 4.75
R["triscape_implied_px"] = ts_implied
oli_detectors = 14 * 494
R["oli_detectors_per_band"] = oli_detectors
row("TriScape100 implied vs actual 4096 px", f"{ts_implied:.0f}", "px", "19.4 km/4.75 m", "actual 4096: 0.3 % (rounding)")
row("OLI detectors per MS band (14 x 494)", f"{oli_detectors}", "", "KNIGHT2014", "> 6167 implied: FPM overlap")
# TriScape100 FOV check: 2 atan(4096*5.5um/2/580mm)
ts_fov = 2 * math.degrees(math.atan(4096 * 5.5e-3 / 2 / 580))
R["triscape_fov_deg"] = ts_fov
row("TriScape100 across-track FOV from optics", f"{ts_fov:.2f}", "deg", "4096 x 5.5 um, 580 mm", "page: 2.22 deg")
ts_gsd = 500e3 * 5.5e-6 / 0.580
R["triscape_gsd_m"] = ts_gsd
row("TriScape100 GSD from optics at 500 km", f"{ts_gsd:.2f}", "m", "", "page: 4.75 m")
ts_fn = 580 / 95
R["triscape_fnumber"] = ts_fn
row("TriScape100 f-number f/D", f"{ts_fn:.1f}", "", "580/95 mm", "")

# ---------------------------------------------------------------- platform flow-down
jitter_px = 0.10                                   # A-02
jitter_urad = jitter_px * ifov * 1e6
R["jitter_urad"] = jitter_urad
row("Jitter allocation 0.1 px", f"{jitter_urad:.2f}", "urad rms", "A-02 x IFOV", f"= {jitter_urad*1e-6*206264.8:.2f} arcsec")
geo_1gsd_deg = math.degrees(ifov)
R["pointing_for_1gsd_deg"] = geo_1gsd_deg
row("Pointing knowledge for 1 GSD geolocation at nadir", f"{geo_1gsd_deg:.5f}", "deg", "IFOV", f"= {math.degrees(ifov)*3600:.1f} arcsec")
geo_1km_deg = math.degrees(math.atan(1.0 / H_KM))
R["pointing_for_1km_deg"] = geo_1km_deg
row("Pointing knowledge for 1 km geolocation at nadir", f"{geo_1km_deg:.3f}", "deg", "atan(1/513)", "small angle agrees")
v_g = math.sqrt(MU / r) * RE / r
lr_match = v_g * 1e3 / gsd
R["line_rate_matched_hz"] = lr_match
raw_cfg = N_PX * N_BANDS * BITS * LINE_RATE / 1e6
raw_match = N_PX * N_BANDS * BITS * lr_match / 1e6
R["raw_rate_cfg_mbps"] = raw_cfg
R["raw_rate_matched_mbps"] = raw_match
row("Raw rate at 244 Hz", f"{raw_cfg:.1f}", "Mbit/s", "8192 x 4 x 12 x 244", "payload.yaml 96")
row("Raw rate at matched 210.9 Hz", f"{raw_match:.1f}", "Mbit/s", "", "NUMBERS H2")
p_img = float(eps["payload_power_w"]) + float(eps["fpa_cooler_power_w"])
R["imaging_power_w"] = p_img
row("Payload power while imaging (imager + cooler)", f"{p_img:.1f}", "W", "eps.yaml 5.5 + 15.0", "")
row("Payload standby power", f"{float(eps['payload_standby_power_w']):.1f}", "W", "eps.yaml", "")
cooler_share = float(eps["fpa_cooler_power_w"]) / p_img
R["cooler_share"] = cooler_share
row("Cooler share of imaging power", f"{cooler_share*100:.0f}", "%", "", "")
# Raw data per minute of imaging at 244 Hz
mb_per_min = raw_cfg * 60 / 8
R["raw_MB_per_min"] = mb_per_min
row("Raw data per minute of imaging", f"{mb_per_min:.0f}", "MB", "95.9 Mbit/s", "")
# One 10-min maximum continuous imaging (manual 06 Sec. 3.2)
gb_10min = raw_cfg * 600 / 8 / 1e3
R["raw_GB_10min"] = gb_10min
row("Raw data in 10 min of imaging", f"{gb_10min:.2f}", "GB", "", "vs 20 GB store (payload.yaml)")
# Downlink for one 10-min strip at HIGH 128 kbit/s x 0.8
t_dl_days = raw_cfg * 1e6 * 600 / (128000 * 0.8) / 86400
R["dl_days_10min_raw"] = t_dl_days
row("Contact time to dump a 10-min raw strip at HIGH", f"{t_dl_days:.0f}", "days of contact", "128 kbit/s x 0.8", "order-of-magnitude gap")
# Pointing: FINE_POINT 0.007 deg vs IFOV
fp = float(aocs["control"]["modes"]["FINE_POINT"]["pointing_sigma_deg"])
R["fine_point_in_ifov"] = math.radians(fp) / ifov
row("FINE_POINT 0.007 deg in IFOV", f"{math.radians(fp)/ifov:.2f}", "IFOV", "aocs.yaml", "NUMBERS H6")

# ---------------------------------------------------------------- problems
# P2: pixels in a 1 km product
R["P2_hawkeye_px_1km"] = (1000 / 120) ** 2
R["P2_eosat_px_1km"] = (1000 / gsd) ** 2
# P4: 10 m GSD over the same swath
gsd_req = 10.0
npx10 = swath_flat * 1e3 / gsd_req
fpa10 = npx10 * P * 1e3
f10 = P * H_KM * 1e3 / gsd_req
d10 = f10 / F_NUMBER
R["P4"] = dict(pixels=npx10, fpa_mm=fpa10, focal_mm=f10 * 1e3, aperture_mm=d10 * 1e3,
               raw_rate_mbps=npx10 * N_BANDS * BITS * (v_g * 1e3 / gsd_req) / 1e6)
row("P4: pixels for 10 m over 273.5 km", f"{npx10:.0f}", "px", "", "")
row("P4: focal-plane length", f"{fpa10:.1f}", "mm", "5.5 um", "")
row("P4: focal length", f"{f10*1e3:.1f}", "mm", "", "")
row("P4: aperture at N = 2.8", f"{d10*1e3:.1f}", "mm", "", "vs 98.3 mm envelope width")
row("P4: raw rate at matched line rate", f"{R['P4']['raw_rate_mbps']:.0f}", "Mbit/s", "", "")
# P5: rate error that smears 0.1 px within one 4.098 ms dwell
tint = 1 / LINE_RATE
rate_lim = 0.1 * ifov / tint
R["P5_rate_limit_deg_s"] = math.degrees(rate_lim)
row("P5: body-rate error for 0.1 px smear in 4.098 ms", f"{math.degrees(rate_lim):.4f}", "deg/s", "", f"{rate_lim*1e3:.2f} mrad/s")
# P3: pixels per 300 m cell for each comparator
for c in comp_out:
    row(f"P3: {c['name']} pixels per 300 m cell", f"{c['px_per_300m']:.2f}", "px", "", "")

with open(HERE / "ch01_requirements.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, default=float)

print("| Quantity | Value | Unit | Inputs | Check |")
print("|---|---|---|---|---|")
for r_ in rows:
    print("| " + " | ".join(str(x) for x in r_) + " |")
print()
print("size_optical_imager f/8:", R["size_optical_imager_f8"])

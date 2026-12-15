#!/usr/bin/env python3
"""P1 Chapter 2 -- imaging geometry, pushbroom timing and geolocation.

Numbers for WE 2.1 (GSD/swath at 503/513/530 km), WE 2.2 (line rate and
along-track sampling, Earth rotation, crab angle, band-to-band offset),
WE 2.5 (geolocation from pointing control and from attitude knowledge) and
the chapter problems. Also writes the cross-track GSD profile used by
Figure 2.3.

Methods
  Spherical Earth, satellite at r = Re + h, nadir angle eta.
    sin(rho_E) = Re / r ; target interior angle from the law of sines:
    sin(eps') = (r/Re) sin(eta), eps' obtuse; elevation e = eps' - 90 deg;
    Earth central angle lam = 90 deg - eta - e ; slant range
    D = Re sin(lam)/sin(eta).  GSD_along = IFOV D ; GSD_cross = IFOV D / sin(e).
  Flat Earth: ground offset h tan(eta); GSD_cross = IFOV h / cos^2(eta).
  Independent checks: law-of-cosines slant range; small-angle limits;
  the manual 06 Sec. 2.2 table.
Run: python3 books/P1-optical-payloads/analysis/ch02_geometry.py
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


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


payload = load("subsystems/payload.yaml")
orbit = load("orbit.yaml")
aocs = load("subsystems/aocs.yaml")
obdh = load("subsystems/obdh.yaml")
N_PX = int(payload["pixels_across_track"])
P = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
LINE_RATE = float(payload["line_rate_hz"])
H0 = float(orbit["altitude_km"])
RE = float(orbit["earth_radius_km"])
INC = math.radians(float(orbit["inclination_deg"]))
REV_DAY = float(orbit["tle_line2"].split()[7])
MU = 398600.4418
SID = 86164.0905
WE = 2 * math.pi / SID
IFOV = P / F
HALF = math.atan(N_PX * P / 2 / F)
st = aocs["sensors"]["star_tracker"] if "sensors" in aocs else None

rows, R = [], {}


def row(name, value, unit, inputs="", check=""):
    rows.append((name, value, unit, inputs, check))


def geom(eta, h):
    """Spherical-Earth geometry at nadir angle eta (rad), altitude h (km)."""
    r = RE + h
    s = r / RE * math.sin(eta)
    if s >= 1:
        raise ValueError("beyond the horizon")
    eps_int = math.pi - math.asin(s)               # interior angle at target
    elev = eps_int - math.pi / 2
    lam = math.pi - eta - eps_int
    D = RE * math.sin(lam) / math.sin(eta) if eta > 0 else h
    return dict(elev=elev, lam=lam, D=D, ground=RE * lam,
                gsd_along=IFOV * D * 1e3, gsd_cross=IFOV * D * 1e3 / math.sin(elev) if eta > 0 else IFOV * h * 1e3)


def ground_speed(h):
    r = RE + h
    return math.sqrt(MU / r) * RE / r


# ---------------------------------------------------------------- WE 2.1
we21 = {}
for h in (503.0, 513.0, 530.0):
    g = geom(HALF, h)
    d = dict(gsd=IFOV * h * 1e3, swath_flat=2 * h * math.tan(HALF), swath_sph=2 * g["ground"],
             edge_gsd_cross=g["gsd_cross"], edge_gsd_along=g["gsd_along"], edge_range=g["D"],
             edge_view_zenith_deg=90 - math.degrees(g["elev"]), edge_elev_deg=math.degrees(g["elev"]),
             edge_gsd_cross_flat=IFOV * h * 1e3 / math.cos(HALF) ** 2,
             edge_gsd_along_flat=IFOV * h * 1e3 / math.cos(HALF))
    # independent: law of cosines for the slant range
    r = RE + h
    D2 = math.sqrt(r * r + RE * RE - 2 * r * RE * math.cos(g["lam"]))
    d["edge_range_cos_law"] = D2
    we21[int(h)] = d
    row(f"{int(h)} km: nadir GSD", f"{d['gsd']:.2f}", "m", "h p/f", "manual 06 Sec. 2.2")
    row(f"{int(h)} km: swath flat / spherical", f"{d['swath_flat']:.1f} / {d['swath_sph']:.1f}", "km", "", "manual: 268/273/283 (flat)")
    row(f"{int(h)} km: edge GSD cross / along (spherical)", f"{d['edge_gsd_cross']:.1f} / {d['edge_gsd_along']:.1f}", "m", "", f"flat {d['edge_gsd_cross_flat']:.1f} / {d['edge_gsd_along_flat']:.1f}")
    row(f"{int(h)} km: edge slant range", f"{d['edge_range']:.1f}", "km", "law of sines", f"law of cosines {D2:.1f}")
    row(f"{int(h)} km: view zenith at edge", f"{d['edge_view_zenith_deg']:.2f}", "deg", "", "> nadir angle 14.928 (curvature)")
R["WE2_1"] = we21

# cross-track profile for Fig 2.3 (513 km)
etas = np.linspace(0, HALF, 200)
prof = []
for e in etas:
    g = geom(max(e, 1e-9), H0)
    prof.append((math.degrees(e), g["ground"] if e > 0 else 0.0, g["gsd_cross"], g["gsd_along"],
                 IFOV * H0 * 1e3 / math.cos(e) ** 2, H0 * math.tan(e)))
R["profile_513"] = prof

# Problem 1: 40 deg full FOV at 513 km (same IFOV)
g40 = geom(math.radians(20), H0)
R["P1_40deg"] = dict(edge_gsd_cross=g40["gsd_cross"], edge_gsd_along=g40["gsd_along"],
                     flat_cross=IFOV * H0 * 1e3 / math.cos(math.radians(20)) ** 2, swath=2 * g40["ground"])
row("P1: 40 deg FOV edge GSD cross / along", f"{g40['gsd_cross']:.1f} / {g40['gsd_along']:.1f}", "m", "", f"flat cross {R['P1_40deg']['flat_cross']:.1f}")
row("P1: 40 deg FOV swath (spherical)", f"{2*g40['ground']:.1f}", "km", "", "")

# ---------------------------------------------------------------- WE 2.2 line rate
vg = ground_speed(H0)
gsd0 = IFOV * H0 * 1e3
lr = vg * 1e3 / gsd0
R["WE2_2"] = dict(v_ground=vg, lr_matched=lr, oversampling=LINE_RATE / lr,
                  along_sample_244=vg * 1e3 / LINE_RATE, dwell_matched_ms=1e3 / lr,
                  period_244_ms=1e3 / LINE_RATE, smear_px=lr / LINE_RATE)
row("Ground speed (non-rotating)", f"{vg:.4f}", "km/s", "sqrt(mu/r) Re/r", "NUMBERS H2")
row("Matched line rate", f"{lr:.1f}", "Hz", "", "")
row("Oversampling at 244 Hz", f"{LINE_RATE/lr:.3f}", "", "", "")
row("Along-track sample spacing at 244 Hz", f"{vg*1e3/LINE_RATE:.1f}", "m", "", "")
row("Image motion during one 4.098 ms line", f"{lr/LINE_RATE:.3f}", "px", "", "= 1/oversampling")
# matched rate over the altitude band (GSD scales with h, v_g decreases with h)
for h in (503.0, 530.0):
    lrh = ground_speed(h) * 1e3 / (IFOV * h * 1e3)
    R["WE2_2"][f"lr_matched_{int(h)}"] = lrh
    row(f"Matched line rate at {int(h)} km", f"{lrh:.1f}", "Hz", "", "")

# Earth rotation along the ascending pass: relative ground velocity and crab angle
lat_tab = []
for lat_deg in (0, 15, 30, 45, 60, 75):
    lat = math.radians(lat_deg)
    u = math.asin(math.sin(lat) / math.sin(INC))     # ascending branch
    # inertial frame with node on x axis
    rhat = np.array([math.cos(u), math.sin(u) * math.cos(INC), math.sin(u) * math.sin(INC)])
    that = np.array([-math.sin(u), math.cos(u) * math.cos(INC), math.cos(u) * math.sin(INC)])
    v_in = vg * that
    v_surf = np.cross([0, 0, WE], rhat * RE)
    v_rel = v_in - v_surf
    crab = math.atan2(np.dot(v_rel, np.cross(rhat, that)), np.dot(v_rel, that))
    speed = float(np.linalg.norm(v_rel))
    lat_tab.append(dict(lat=lat_deg, v_rel=speed, crab_deg=math.degrees(crab),
                        lr_rot=speed * 1e3 / gsd0, change_pct=(speed / vg - 1) * 100))
R["rotation_table"] = lat_tab
for d in lat_tab:
    row(f"lat {d['lat']} deg: v_rel / crab / matched rate", f"{d['v_rel']:.4f} / {d['crab_deg']:.2f} / {d['lr_rot']:.1f}",
        "km/s / deg / Hz", "ascending pass", f"speed change {d['change_pct']:+.2f} %")
# Check: equator crab closed form atan(we Re sin i' / (vg - we Re cos i)) style
crab_eq_cf = math.degrees(math.atan2(WE * RE * math.sin(INC), vg - WE * RE * math.cos(INC)))
R["crab_eq_closed_form_deg"] = crab_eq_cf
row("Equator crab, closed form atan(we Re sin i / (vg - we Re cos i))", f"{crab_eq_cf:.2f}", "deg", "", "vector result above")

# Band-to-band cross-track offset from Earth rotation (no yaw steering)
for d_um in (100.0, 500.0):
    nlines = d_um * 1e-6 / P
    off_px_eq = nlines * math.tan(math.radians(lat_tab[0]["crab_deg"]))
    dt = nlines * gsd0 / (lat_tab[0]["v_rel"] * 1e3)
    R[f"band_offset_{int(d_um)}um"] = dict(lines=nlines, dt_ms=dt * 1e3, offset_px_eq=off_px_eq,
                                           offset_m_eq=off_px_eq * gsd0)
    row(f"{int(d_um)} um line spacing: delay / cross offset at equator", f"{dt*1e3:.1f} / {off_px_eq:.2f}", "ms / px",
        f"{nlines:.2f} lines", f"{off_px_eq*gsd0:.1f} m")

# Problem 2: altitude at which 244 Hz gives square pixels
lo, hi = 300.0, 700.0
for _ in range(80):
    mid = 0.5 * (lo + hi)
    f_mid = ground_speed(mid) * 1e3 / (IFOV * mid * 1e3) - LINE_RATE
    if f_mid > 0:
        lo = mid
    else:
        hi = mid
R["P2_alt_square_km"] = 0.5 * (lo + hi)
row("P2: altitude for square pixels at 244 Hz", f"{R['P2_alt_square_km']:.1f}", "km", "bisection", "payload.yaml sized at 450 km")

# Problem 6: roll that doubles the accessible width (halves mean revisit)
sw = we21[513]["swath_sph"]
lam_for = sw / RE                                   # half-width of field of regard = one full swath
# nadir angle to a point at central angle lam_for: tan(eta) = Re sin(lam)/(r - Re cos(lam))
r0 = RE + H0
eta_far = math.atan2(RE * math.sin(lam_for), r0 - RE * math.cos(lam_for))
roll = eta_far - HALF
gfar = geom(eta_far, H0)
R["P6"] = dict(eta_far_deg=math.degrees(eta_far), roll_deg=math.degrees(roll),
               far_gsd_cross=gfar["gsd_cross"], far_gsd_along=gfar["gsd_along"])
row("P6: roll to double accessible width", f"{math.degrees(roll):.2f}", "deg", f"far-edge nadir angle {math.degrees(eta_far):.2f}", "planner max_off_nadir 14.928")
row("P6: far-edge GSD cross / along", f"{gfar['gsd_cross']:.1f} / {gfar['gsd_along']:.1f}", "m", "", "")

# ---------------------------------------------------------------- WE 2.5 geolocation
fp = float(aocs["control"]["modes"]["FINE_POINT"]["pointing_sigma_deg"])
geo_ctrl = H0 * 1e3 * math.tan(math.radians(fp))
R["geo_control_m"] = geo_ctrl
row("Geolocation from FINE_POINT control error 0.007 deg", f"{geo_ctrl:.1f}", "m", "aocs.yaml", f"{geo_ctrl/gsd0:.2f} GSD")
# knowledge budget (star tracker per aocs.yaml), ST1 boresight +Z anti-parallel to imager -Z
stc = None
for key in ("sensors",):
    pass
def find_st(d):
    if isinstance(d, dict):
        if "nea_cross_arcsec" in d:
            return d
        for v in d.values():
            x = find_st(v)
            if x:
                return x
    return None
stc = find_st(aocs)
AS = math.pi / 180 / 3600
half_sw_m = we21[513]["swath_sph"] / 2 * 1e3
terms = {
    "ST noise across boresight (6 arcsec)": H0 * 1e3 * stc["nea_cross_arcsec"] * AS,
    "ST noise about boresight (40 arcsec) at swath edge": half_sw_m * stc["nea_roll_arcsec"] * AS,
    "ST low-frequency bias (3 arcsec)": H0 * 1e3 * stc["lf_bias_arcsec"] * AS,
    "Imager-to-tracker alignment, uncalibrated (15 arcsec)": H0 * 1e3 * stc["misalign_arcsec"] * AS,
    "Orbit position knowledge (assumed 10 m)": 10.0,
    "Time-tag error (assumed 1 ms, GPS-disciplined)": 1e-3 * vg * 1e3,
}
rss = math.sqrt(sum(v * v for v in terms.values()))
terms_cal = dict(terms)
terms_cal["Imager-to-tracker alignment, uncalibrated (15 arcsec)"] = 0.0
rss_cal = math.sqrt(sum(v * v for v in terms_cal.values()))
R["geo_knowledge"] = dict(terms=terms, rss=rss, rss_aligned=rss_cal)
for k, v in terms.items():
    row(f"Knowledge term: {k}", f"{v:.1f}", "m", "aocs.yaml star_tracker" if "ST" in k or "tracker" in k else "ASSUMPTION", "")
row("Knowledge RSS (with alignment)", f"{rss:.1f}", "m", "", f"{rss/gsd0:.2f} GSD")
row("Knowledge RSS after in-flight alignment calibration", f"{rss_cal:.1f}", "m", "", f"{rss_cal/gsd0:.2f} GSD")
# Variants added 2026-12-15 (finding P1-104): the same budget with a coarser tracker and with no
# tracker. ASSUMPTIONS, not configuration values: (a) a 30 arcsec-class tracker, 30 arcsec across and
# 200 arcsec about the boresight, the figures one public datasheet states (SOURCES.md AAC-ST200),
# taken here as 1-sigma, which is pessimistic if the datasheet's 3-sigma label applies; (b) no
# tracker, attitude knowledge 0.3 deg per axis, the figure one public listing of a magnetometer and
# sun-sensor unit states (SOURCES.md TENSOR-ADCS-MTQ). Bias, alignment, orbit and time terms as above.
def knowledge_variant(cross_as, roll_as, with_alignment):
    t = dict(terms_cal)
    t["ST noise across boresight (6 arcsec)"] = H0 * 1e3 * cross_as * AS
    t["ST noise about boresight (40 arcsec) at swath edge"] = half_sw_m * roll_as * AS
    if with_alignment:
        t["Imager-to-tracker alignment, uncalibrated (15 arcsec)"] = terms["Imager-to-tracker alignment, uncalibrated (15 arcsec)"]
    return t, math.sqrt(sum(v * v for v in t.values()))
t30, rss30 = knowledge_variant(30.0, 200.0, False)
t30u, rss30u = knowledge_variant(30.0, 200.0, True)
tnt, rssnt = knowledge_variant(0.3 * 3600, 0.3 * 3600, False)
R["geo_knowledge_variants"] = {
    "tracker_30_200_arcsec": dict(across_m=t30["ST noise across boresight (6 arcsec)"],
                                  about_m=t30["ST noise about boresight (40 arcsec) at swath edge"],
                                  rss_aligned_m=rss30, rss_aligned_gsd=rss30 / gsd0,
                                  rss_unaligned_m=rss30u, rss_unaligned_gsd=rss30u / gsd0),
    "no_tracker_0p3_deg": dict(across_m=tnt["ST noise across boresight (6 arcsec)"],
                               about_m=tnt["ST noise about boresight (40 arcsec) at swath edge"],
                               rss_m=rssnt, rss_gsd=rssnt / gsd0),
    "cross_arcsec_for_2_gsd_alone": 2 * gsd0 / (H0 * 1e3) / AS,
}
row("Variant: 30/200 arcsec tracker, across / about boresight", f"{t30['ST noise across boresight (6 arcsec)']:.1f} / {t30['ST noise about boresight (40 arcsec) at swath edge']:.1f}", "m", "ASSUMPTION (AAC-ST200 figures as 1-sigma)", "30/6 x 14.9 = 74.6; 200/40 x 26.6 = 133 by hand")
row("Variant: 30/200 arcsec tracker, RSS after / before alignment calibration", f"{rss30:.1f} / {rss30u:.1f}", "m", "", f"{rss30/gsd0:.2f} / {rss30u/gsd0:.2f} GSD")
row("Variant: no tracker, 0.3 deg knowledge, across / about boresight / RSS", f"{tnt['ST noise across boresight (6 arcsec)']:.0f} / {tnt['ST noise about boresight (40 arcsec) at swath edge']:.0f} / {rssnt:.0f}", "m", "ASSUMPTION (TENSOR-ADCS-MTQ listing)", f"{rssnt/gsd0:.0f} GSD")
row("Across-boresight knowledge that alone uses the 2 GSD of PLR-10", f"{R['geo_knowledge_variants']['cross_arcsec_for_2_gsd_alone']:.1f}", "arcsec", "2 GSD / h", "2 x 13.4 arcsec")
# free-running clock drift (obdh 12 ppm) along-track error per day
drift_ppm = None
def find_key(d, key):
    if isinstance(d, dict):
        for k, v in d.items():
            if k == key:
                return v
            x = find_key(v, key)
            if x is not None:
                return x
    return None
drift_ppm = find_key(obdh, "clock_drift_ppm_nominal")
if drift_ppm is None:
    drift_ppm = 12.0
drift_s_day = drift_ppm * 1e-6 * 86400
R["clock_drift"] = dict(ppm=drift_ppm, s_per_day=drift_s_day, km_per_day=drift_s_day * vg)
row("Free-running clock drift (12 ppm) per day", f"{drift_s_day:.2f}", "s", "obdh.yaml clock_drift_ppm_nominal", f"{drift_s_day*vg:.1f} km along track")
# Problem 7: 1 km geolocation as pointing knowledge
R["P7_deg"] = math.degrees(math.atan(1.0 / H0))
row("P7: pointing knowledge for 1 km", f"{R['P7_deg']:.3f}", "deg", "", f"{R['P7_deg']*3600:.0f} arcsec")
# 0.1 deg manual threshold
R["geo_0p1deg_m"] = H0 * 1e3 * math.tan(math.radians(0.1))
row("Image displacement for 0.1 deg", f"{R['geo_0p1deg_m']:.0f}", "m", "manual 06 Sec. 2.4", f"{R['geo_0p1deg_m']/gsd0:.1f} GSD")

# Supporting values quoted in the text
row("Earth rotation rate 2 pi / sidereal day", f"{WE:.4e}", "rad/s", "", "")
row("Equatorial surface speed", f"{WE*RE*1e3:.0f}", "m/s", "", "")
for e in (15, 30, 45):
    row(f"Flat-Earth cross-track growth 1/cos^2 at {e} deg", f"{1/math.cos(math.radians(e))**2:.2f}", "", "", "")
row("Edge/nadir GSD growth cross / along (513 km)", f"{we21[513]['edge_gsd_cross']/gsd0:.3f} / {we21[513]['edge_gsd_along']/gsd0:.3f}", "", "", "")
# Problem 8: time for 12 ppm drift to reach 1 GSD
t_err = gsd0 / (vg * 1e3)
t_reach = t_err / (drift_ppm * 1e-6)
R["P8"] = dict(t_err_ms=t_err * 1e3, t_reach_s=t_reach)
row("P8: time error equal to 1 GSD along track", f"{t_err*1e3:.2f}", "ms", "GSD / v_g", "")
row("P8: time for 12 ppm drift to reach it", f"{t_reach:.0f}", "s", "", f"{t_reach/60:.1f} min")

with open(HERE / "ch02_geometry.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, default=float)
print("| Quantity | Value | Unit | Inputs | Check |")
print("|---|---|---|---|---|")
for r_ in rows:
    print("| " + " | ".join(str(x) for x in r_) + " |")

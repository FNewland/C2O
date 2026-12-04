#!/usr/bin/env python3
"""P1 Optical Payloads -- baseline check of the EOSAT-1 numbers the volume rests on.

Loads the EOSAT-1 configuration (sim/configs/eosat1/) and computes six headline
numbers, each with an independent check:

  H1  GSD and swath at the 513 km mean altitude (flat-Earth formula vs
      spherical-Earth geometry).
  H2  Velocity-matched line rate, dwell time, raw data rate and raw frame size
      (closed form vs the config's own 244 Hz / 96 Mbit/s and the
      100.7 MB frame quoted in payload.yaml).
  H3  Per-band SNR at the IOCCG Report 13 typical radiance, at full resolution
      and after aggregation to 300 m and 1 km (photon-count route vs the
      irradiance route with the exact 1/(1+4N^2) cone factor; limiting cases).
  H4  System MTF at the detector Nyquist frequency, per band (product of
      component MTFs; diffraction MTF cross-checked by numerical
      autocorrelation of a circular pupil).
  H5  Equatorial revisit of the nadir swath on daylight (ascending) passes
      (coverage-fraction estimate vs a ground-track simulation).
  H6  Geolocation error implied by the FINE_POINT pointing error (small angle
      vs exact tangent; expressed in GSD).

Values that EOSAT-1 does not define are taken from EOSAT1_EXTENSIONS.md and
marked EXTENSION or ASSUMPTION below.  Standard library + numpy + PyYAML only.

Run from anywhere:  python3 books/P1-optical-payloads/analysis/00_baseline_check.py
Writes analysis/00_baseline_check.json next to this script.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                     # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"

# ----------------------------------------------------------------------------
# Physical constants
# ----------------------------------------------------------------------------
MU_KM3_S2 = 398600.4418        # Earth GM (WGS-84 / EGM96)
H_PLANCK = 6.62607015e-34      # J s (exact, SI 2019)
C_LIGHT = 2.99792458e8         # m/s (exact)
SIDEREAL_DAY_S = 86164.0905

# ----------------------------------------------------------------------------
# 1. Load the EOSAT-1 configuration
# ----------------------------------------------------------------------------
def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)

payload = load("subsystems/payload.yaml")
mission = load("mission.yaml")
orbit = load("orbit.yaml")
aocs = load("subsystems/aocs.yaml")
ttc = load("subsystems/ttc.yaml")
planner = load("planning/planner.yaml")

N_PX = int(payload["pixels_across_track"])          # 8192
PITCH_M = float(payload["pixel_pitch_um"]) * 1e-6   # 5.5 um
F_M = float(payload["focal_length_mm"]) * 1e-3      # 84.5 mm
BITS = int(payload["bits_per_pixel"])               # 12
LINE_RATE_CFG = float(payload["line_rate_hz"])      # 244 Hz (sized at 450 km)
DATA_RATE_CFG = float(payload["data_rate_mbps"])    # 96 Mbit/s
IMAGE_MB_CFG = float(payload["image_size_mb"])      # 4.0 MB courseware frame
BANDS_NM = list(mission["payload"]["bands"])        # [443, 560, 665, 865]
ALT_KM = float(orbit["altitude_km"])                # 513
INC_DEG = float(orbit["inclination_deg"])           # 97.39
RE_KM = float(orbit["earth_radius_km"])             # 6371.0 (mean)
REV_PER_DAY = float(orbit["tle_line2"].split()[7])  # 15.24
FINE_SIGMA_DEG = float(aocs["control"]["modes"]["FINE_POINT"]["pointing_sigma_deg"])
HIGH_BPS = max(t["bps"] for t in ttc["tm_rate_tiers"])
FOV_PLANNER = float(planner["imaging"]["fov_deg"])
DEFAULT_LINES = 2048                                # PAYLOAD_CAPTURE default (manual 06)
DEFAULT_TINT_S = 2.0e-3                             # PAYLOAD_SET_INTEGRATION_TIME default

# Band widths: manual 06_payload.md section 2.1 (the manual is the authority
# for the instrument description; payload_basic.py carries 20 nm for green
# and red -- recorded as a discrepancy in NUMBERS.md).
BANDWIDTH_NM = {443: 20.0, 560: 35.0, 665: 30.0, 865: 40.0}

# ----------------------------------------------------------------------------
# 2. Extensions and assumptions (EOSAT1_EXTENSIONS.md)
# ----------------------------------------------------------------------------
F_NUMBER = 2.8                 # EXTENSION X-02: working f-number -> D = 30.2 mm
TAU_OPT = {443: 0.65, 560: 0.72, 665: 0.72, 865: 0.70}   # EXTENSION X-05: optics x filter in-band transmittance
QE = {443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30}        # EXTENSION X-04: detector QE (front-illuminated Si class)
READ_NOISE_E = 25.0            # EXTENSION X-04: read noise, e- rms
FULL_WELL_E = 40000.0          # EXTENSION X-04: full-well capacity, e-
DARK_E_PER_S = 200.0           # EXTENSION X-04: dark signal at -15 C, e-/s
ABERR_MTF_NYQ = 0.75           # ASSUMPTION A-01: residual aberration + fabrication MTF factor at Nyquist
JITTER_SIGMA_PX = 0.10         # ASSUMPTION A-02: high-frequency LOS jitter during one dwell, px rms
DOWNLINK_EFF = 0.8             # mission planner protocol allowance (O1 ch. 8)

# IOCCG Report 13 (2012) Table 4.1: typical clear-sky TOA ocean radiance,
# W m^-2 um^-1 sr^-1, and SNR-spec at Ltyp (1 km product).  EOSAT-1's 560 nm
# band uses the 555 nm entry.
LTYP = {443: 70.2, 560: 33.9, 665: 16.0, 865: 4.5}
LMAX = {443: 664.0, 560: 643.0, 665: 536.0, 865: 333.0}
SNR_SPEC_1KM = {443: 1000, 560: 1000, 665: 1000, 865: 600}

results: dict = {"inputs": {}, "H1": {}, "H2": {}, "H3": {}, "H4": {}, "H5": {}, "H6": {}}
results["inputs"] = dict(N_PX=N_PX, pitch_um=PITCH_M * 1e6, f_mm=F_M * 1e3, bits=BITS,
                         line_rate_cfg_hz=LINE_RATE_CFG, data_rate_cfg_mbps=DATA_RATE_CFG,
                         alt_km=ALT_KM, inc_deg=INC_DEG, re_km=RE_KM, rev_per_day=REV_PER_DAY,
                         bands_nm=BANDS_NM, fine_sigma_deg=FINE_SIGMA_DEG, high_bps=HIGH_BPS,
                         f_number=F_NUMBER)

# ----------------------------------------------------------------------------
# H1  GSD and swath
# ----------------------------------------------------------------------------
h_m = ALT_KM * 1e3
ifov_rad = PITCH_M / F_M
gsd_m = h_m * ifov_rad
half_fov = math.atan(N_PX * PITCH_M / 2 / F_M)
swath_flat_km = 2 * ALT_KM * math.tan(half_fov)
# Spherical Earth: nadir angle eta -> Earth central angle lambda
r_km = RE_KM + ALT_KM
gamma = math.asin(min(1.0, r_km / RE_KM * math.sin(half_fov)))   # angle at target (obtuse branch handled below)
eps = math.pi - gamma                                            # interior angle at the target point
lam = math.pi - half_fov - eps                                   # Earth central angle
swath_sph_km = 2 * RE_KM * lam
edge_range_km = RE_KM * math.sin(lam) / math.sin(half_fov)
gsd_edge_cross_m = gsd_m * (edge_range_km / ALT_KM) / math.sin(eps - math.pi / 2)  # cross-track GSD at edge (elevation = eps - 90 deg)
results["H1"] = dict(ifov_urad=ifov_rad * 1e6, gsd_m=gsd_m, full_fov_deg=2 * math.degrees(half_fov),
                     fov_planner_deg=FOV_PLANNER, swath_flat_km=swath_flat_km,
                     swath_spherical_km=swath_sph_km, edge_slant_range_km=edge_range_km,
                     gsd_edge_cross_m=gsd_edge_cross_m)

# ----------------------------------------------------------------------------
# H2  line rate, dwell, data rate, frame size
# ----------------------------------------------------------------------------
v_orb = math.sqrt(MU_KM3_S2 / r_km)                  # km/s, circular
v_ground = v_orb * RE_KM / r_km                      # sub-satellite point speed, non-rotating Earth
line_rate_matched = v_ground * 1e3 / gsd_m
dwell_s = 1 / line_rate_matched
data_rate_matched = N_PX * len(BANDS_NM) * BITS * line_rate_matched / 1e6
data_rate_at_cfg = N_PX * len(BANDS_NM) * BITS * LINE_RATE_CFG / 1e6
frame_bytes = N_PX * len(BANDS_NM) * BITS / 8 * DEFAULT_LINES
strip_km_cfg = DEFAULT_LINES / LINE_RATE_CFG * v_ground
along_sample_cfg_m = v_ground * 1e3 / LINE_RATE_CFG
t_dump_frame_s = frame_bytes * 8 / (HIGH_BPS * DOWNLINK_EFF)
t_dump_cfg_s = IMAGE_MB_CFG * 2**20 * 8 / (HIGH_BPS * DOWNLINK_EFF)
# Independent check: Earth-rotation correction at the equator for a 97.39 deg orbit
v_rot_eq = 2 * math.pi * RE_KM / SIDEREAL_DAY_S
inc = math.radians(INC_DEG)
v_ground_rot_eq = math.sqrt((v_ground - v_rot_eq * math.cos(inc)) ** 2 + (v_rot_eq * math.sin(inc)) ** 2)
results["H2"] = dict(v_orbit_km_s=v_orb, v_ground_km_s=v_ground, line_rate_matched_hz=line_rate_matched,
                     dwell_ms=dwell_s * 1e3, line_period_cfg_ms=1e3 / LINE_RATE_CFG,
                     along_track_oversampling=LINE_RATE_CFG / line_rate_matched,
                     along_sample_cfg_m=along_sample_cfg_m,
                     data_rate_matched_mbps=data_rate_matched, data_rate_at_cfg_line_rate_mbps=data_rate_at_cfg,
                     frame_bytes=frame_bytes, frame_MB=frame_bytes / 1e6,
                     frame_to_cfg_ratio=frame_bytes / (IMAGE_MB_CFG * 2**20),
                     strip_km_at_cfg_rate=strip_km_cfg,
                     t_dump_raw_frame_s=t_dump_frame_s, t_dump_cfg_image_s=t_dump_cfg_s,
                     v_ground_with_rotation_equator_km_s=v_ground_rot_eq)

# ----------------------------------------------------------------------------
# H3  SNR at Ltyp
# ----------------------------------------------------------------------------
def electrons(L_um, band, dl_nm, tint, fnum, cone_exact=False):
    """Signal electrons per pixel from in-band radiance L (W m^-2 um^-1 sr^-1)."""
    L_band = L_um * dl_nm * 1e-3                    # W m^-2 sr^-1
    if cone_exact:
        E = math.pi * L_band * TAU_OPT[band] / (1 + 4 * fnum ** 2)   # image-plane irradiance, W m^-2
    else:
        D = F_M / fnum
        A_ap = math.pi * D ** 2 / 4
        omega_px = (PITCH_M / F_M) ** 2
        E = L_band * TAU_OPT[band] * A_ap * omega_px / PITCH_M ** 2  # etendue route
    P = E * PITCH_M ** 2
    photons = P * tint * band * 1e-9 / (H_PLANCK * C_LIGHT)
    return photons * QE[band]

def snr(S, tint):
    dark = DARK_E_PER_S * tint
    q_noise = (FULL_WELL_E / 2 ** BITS) / math.sqrt(12)
    return S / math.sqrt(S + dark + READ_NOISE_E ** 2 + q_noise ** 2)

tint_cfg = 1 / LINE_RATE_CFG
smear_px = tint_cfg * line_rate_matched            # along-track motion during the dwell, in pixels
h3 = {}
for b in BANDS_NM:
    S = electrons(LTYP[b], b, BANDWIDTH_NM[b], tint_cfg, F_NUMBER)
    S_exact = electrons(LTYP[b], b, BANDWIDTH_NM[b], tint_cfg, F_NUMBER, cone_exact=True)
    S_def = electrons(LTYP[b], b, BANDWIDTH_NM[b], DEFAULT_TINT_S, F_NUMBER)
    S_max = electrons(LMAX[b], b, BANDWIDTH_NM[b], tint_cfg, F_NUMBER)
    s1 = snr(S, tint_cfg)
    n300 = (300.0 / gsd_m) ** 2
    n1k = (1000.0 / gsd_m) ** 2
    h3[str(b)] = dict(bandwidth_nm=BANDWIDTH_NM[b], Ltyp=LTYP[b], signal_e=S,
                      signal_e_exact_cone=S_exact, cone_ratio=S_exact / S,
                      snr_full=s1, snr_full_default_2ms=snr(S_def, DEFAULT_TINT_S),
                      shot_limit_snr=math.sqrt(S),
                      snr_300m=s1 * math.sqrt(n300), snr_1km=s1 * math.sqrt(n1k),
                      snr_spec_1km=SNR_SPEC_1KM[b],
                      nedl_full=LTYP[b] / s1,
                      lmax_signal_e=S_max, lmax_fill=S_max / FULL_WELL_E)
results["H3"] = dict(t_int_ms=tint_cfg * 1e3, aperture_mm=F_M / F_NUMBER * 1e3,
                     n_px_300m=(300 / gsd_m) ** 2, n_px_1km=(1000 / gsd_m) ** 2, bands=h3)

# ----------------------------------------------------------------------------
# H4  MTF at Nyquist
# ----------------------------------------------------------------------------
nu_nyq = 1 / (2 * PITCH_M)                           # cycles/m in the focal plane

def mtf_diff(nu, lam_m, fnum):
    x = nu * lam_m * fnum
    if x >= 1:
        return 0.0
    return 2 / math.pi * (math.acos(x) - x * math.sqrt(1 - x * x))

def mtf_diff_numeric(nu, lam_m, fnum, n=1024):
    """Diffraction MTF as the normalised autocorrelation of a circular pupil."""
    cutoff = 1 / (lam_m * fnum)
    shift = nu / cutoff                               # fraction of pupil diameter
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    pupil = (x ** 2 + y ** 2) <= 1.0
    shifted = ((x - 2 * shift) ** 2 + y ** 2) <= 1.0  # pupil radius 1, diameter 2
    return float(np.logical_and(pupil, shifted).sum() / pupil.sum())

def sinc(x):
    return 1.0 if x == 0 else math.sin(math.pi * x) / (math.pi * x)

mtf_det = sinc(PITCH_M * nu_nyq)                     # square pixel, 100 % fill
mtf_smear = sinc(smear_px * 0.5)                     # linear motion of smear_px pixels, at 0.5 cy/px
mtf_jit = math.exp(-2 * math.pi ** 2 * JITTER_SIGMA_PX ** 2 * 0.5 ** 2)
h4 = {}
for b in BANDS_NM:
    lam_m = b * 1e-9
    md = mtf_diff(nu_nyq, lam_m, F_NUMBER)
    mdn = mtf_diff_numeric(nu_nyq, lam_m, F_NUMBER)
    sys_cross = md * ABERR_MTF_NYQ * mtf_det * mtf_jit
    sys_along = sys_cross * mtf_smear
    h4[str(b)] = dict(cutoff_cy_mm=1 / (lam_m * F_NUMBER) / 1e3, mtf_diffraction=md,
                      mtf_diffraction_numeric=mdn, mtf_system_across=sys_cross,
                      mtf_system_along=sys_along, airy_diam_um=2.44 * lam_m * F_NUMBER * 1e6,
                      Q=lam_m * F_NUMBER / PITCH_M,
                      depth_of_focus_pm_um=2 * lam_m * F_NUMBER ** 2 * 1e6)   # +/- 2 lambda N^2 (quarter-wave defocus)
results["H4"] = dict(nyquist_cy_mm=nu_nyq / 1e3, mtf_detector=mtf_det, smear_px=smear_px,
                     mtf_smear=mtf_smear, mtf_jitter=mtf_jit, aberration_factor=ABERR_MTF_NYQ, bands=h4)

# ----------------------------------------------------------------------------
# H5  Equatorial revisit (nadir swath, daylight ascending passes)
# ----------------------------------------------------------------------------
lam_half = lam                                       # half-swath Earth central angle (rad)
w_eq_km = swath_sph_km                               # swath measured perpendicular to the track
# Ground-track angle to the equator at the ascending node, rotating Earth
n_rad_s = REV_PER_DAY * 2 * math.pi / 86400.0
we = 2 * math.pi / SIDEREAL_DAY_S
psi = math.atan2(math.sin(inc) * n_rad_s, n_rad_s * math.cos(inc) - we)
w_lon_km = w_eq_km / abs(math.sin(psi))              # longitude span covered on the equator
frac_per_day = REV_PER_DAY * w_lon_km / (2 * math.pi * RE_KM)
revisit_est_days = 1 / frac_per_day

def simulate_revisit(days=60, n_targets=720, dt=1.0):
    node_rate = math.radians(0.98565) / 86400.0      # SSO node rate
    T = 86400.0 / REV_PER_DAY
    lons_t = np.linspace(0, 2 * math.pi, n_targets, endpoint=False)
    tgt = np.stack([np.cos(lons_t), np.sin(lons_t), np.zeros_like(lons_t)], axis=1)
    cos_lim = math.cos(lam_half)
    visits = [[] for _ in range(n_targets)]
    win = np.arange(-120.0, 120.0 + dt, dt)
    for k in range(int(days * REV_PER_DAY)):
        t = k * T + win                              # ascending node at u = 0
        u = n_rad_s * t - 2 * math.pi * k
        raan = node_rate * t - we * t                # node longitude in the rotating frame (Omega0 = 0)
        x = np.cos(raan) * np.cos(u) - np.sin(raan) * np.sin(u) * math.cos(inc)
        y = np.sin(raan) * np.cos(u) + np.cos(raan) * np.sin(u) * math.cos(inc)
        z = np.sin(u) * math.sin(inc)
        sub = np.stack([x, y, z], axis=1)
        dots = sub @ tgt.T                           # (n_t, n_targets)
        hit = (dots.max(axis=0) >= cos_lim)
        for j in np.nonzero(hit)[0]:
            visits[j].append(k * T / 86400.0)
    gaps = []
    for v in visits:
        if len(v) >= 2:
            gaps.extend(np.diff(v).tolist())
    gaps = np.array(gaps)
    max_gaps = [max(np.diff(v)) for v in visits if len(v) >= 2]
    visits_per_day = sum(len(v) for v in visits) / (n_targets * days)
    return (1.0 / visits_per_day, float(np.median(gaps)), float(np.max(max_gaps)), float(gaps.min()))

# 15.24 rev/day = 381 rev / 25 days: the ground track repeats every 25 days, so a
# 50-day run covers two full cycles.
REPEAT_DAYS = 25
mean_gap, med_gap, max_gap, min_gap = simulate_revisit(days=2 * REPEAT_DAYS)
results["H5"] = dict(swath_km=w_eq_km, groundtrack_angle_deg=math.degrees(psi),
                     equator_lon_span_km=w_lon_km, coverage_fraction_per_day=frac_per_day,
                     revisit_estimate_days=revisit_est_days, repeat_cycle_days=REPEAT_DAYS,
                     repeat_check_rev=REV_PER_DAY * REPEAT_DAYS, sim_mean_gap_days=mean_gap,
                     sim_median_gap_days=med_gap, sim_max_gap_days=max_gap, sim_min_gap_days=min_gap)

# ----------------------------------------------------------------------------
# H6  Geolocation error from pointing
# ----------------------------------------------------------------------------
geo_small = h_m * math.radians(FINE_SIGMA_DEG)
geo_exact = h_m * math.tan(math.radians(FINE_SIGMA_DEG))
results["H6"] = dict(pointing_sigma_deg=FINE_SIGMA_DEG, ifov_deg=math.degrees(ifov_rad),
                     pointing_in_ifov=math.radians(FINE_SIGMA_DEG) / ifov_rad,
                     geoloc_1sigma_m=geo_exact, geoloc_small_angle_m=geo_small,
                     geoloc_in_gsd=geo_exact / gsd_m,
                     manual_full_quality_0p1deg_m=h_m * math.tan(math.radians(0.1)))

# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
def p(fmt, *a):
    print(fmt.format(*a))

R = results
p("H1 GSD {:.2f} m | IFOV {:.2f} urad | FOV {:.3f} deg (planner {:.3f}) | swath flat {:.1f} km, spherical {:.1f} km | edge cross-track GSD {:.1f} m",
  R["H1"]["gsd_m"], R["H1"]["ifov_urad"], R["H1"]["full_fov_deg"], FOV_PLANNER,
  R["H1"]["swath_flat_km"], R["H1"]["swath_spherical_km"], R["H1"]["gsd_edge_cross_m"])
p("H2 v_orb {:.4f} km/s, v_ground {:.4f} km/s | matched line rate {:.1f} Hz (cfg {:.0f} Hz, oversample {:.3f}) | dwell {:.3f} ms",
  R["H2"]["v_orbit_km_s"], R["H2"]["v_ground_km_s"], R["H2"]["line_rate_matched_hz"], LINE_RATE_CFG,
  R["H2"]["along_track_oversampling"], R["H2"]["dwell_ms"])
p("   raw rate matched {:.1f} Mbit/s, at cfg line rate {:.1f} Mbit/s (cfg {:.0f}) | frame {:.2f} MB = {:.1f}x the 4 MiB courseware image | strip {:.1f} km",
  R["H2"]["data_rate_matched_mbps"], R["H2"]["data_rate_at_cfg_line_rate_mbps"], DATA_RATE_CFG,
  R["H2"]["frame_MB"], R["H2"]["frame_to_cfg_ratio"], R["H2"]["strip_km_at_cfg_rate"])
p("   dump raw frame at HIGH {:.0f} s ({:.2f} h); 4 MiB image {:.1f} s | v_ground with rotation at equator {:.4f} km/s",
  R["H2"]["t_dump_raw_frame_s"], R["H2"]["t_dump_raw_frame_s"] / 3600, R["H2"]["t_dump_cfg_image_s"],
  R["H2"]["v_ground_with_rotation_equator_km_s"])
p("H3 t_int {:.3f} ms, D {:.1f} mm, 300 m = {:.0f} px, 1 km = {:.0f} px", R["H3"]["t_int_ms"],
  R["H3"]["aperture_mm"], R["H3"]["n_px_300m"], R["H3"]["n_px_1km"])
for b, d in R["H3"]["bands"].items():
    p("   {} nm: S {:.0f} e- (exact cone x{:.4f}) | SNR full {:.1f} (2 ms: {:.1f}; shot limit {:.1f}) | 300 m {:.0f} | 1 km {:.0f} (spec {}) | NEdL {:.3f} | Lmax fill {:.2f}",
      b, d["signal_e"], d["cone_ratio"], d["snr_full"], d["snr_full_default_2ms"], d["shot_limit_snr"],
      d["snr_300m"], d["snr_1km"], d["snr_spec_1km"], d["nedl_full"], d["lmax_fill"])
p("H4 Nyquist {:.2f} cy/mm | det {:.3f} | smear {:.3f} px -> {:.3f} | jitter {:.3f} | aberr {:.2f}",
  R["H4"]["nyquist_cy_mm"], R["H4"]["mtf_detector"], R["H4"]["smear_px"], R["H4"]["mtf_smear"],
  R["H4"]["mtf_jitter"], ABERR_MTF_NYQ)
for b, d in R["H4"]["bands"].items():
    p("   {} nm: diffraction {:.4f} (numeric {:.4f}) | Q {:.2f} | Airy {:.2f} um | DOF +/-{:.1f} um | system across {:.3f}, along {:.3f}",
      b, d["mtf_diffraction"], d["mtf_diffraction_numeric"], d["Q"], d["airy_diam_um"],
      d["depth_of_focus_pm_um"], d["mtf_system_across"], d["mtf_system_along"])
p("H5 track angle {:.2f} deg | lon span {:.1f} km | coverage {:.4f}/day -> revisit est {:.2f} d | sim mean (1/visit rate) {:.2f} d, median {:.2f} d, max {:.2f} d, min {:.2f} d",
  R["H5"]["groundtrack_angle_deg"], R["H5"]["equator_lon_span_km"], R["H5"]["coverage_fraction_per_day"],
  R["H5"]["revisit_estimate_days"], R["H5"]["sim_mean_gap_days"], R["H5"]["sim_median_gap_days"],
  R["H5"]["sim_max_gap_days"], R["H5"]["sim_min_gap_days"])
p("H6 pointing {:.3f} deg = {:.2f} IFOV -> geolocation {:.1f} m (small angle {:.1f} m) = {:.2f} GSD | 0.1 deg -> {:.0f} m",
  FINE_SIGMA_DEG, R["H6"]["pointing_in_ifov"], R["H6"]["geoloc_1sigma_m"], R["H6"]["geoloc_small_angle_m"],
  R["H6"]["geoloc_in_gsd"], R["H6"]["manual_full_quality_0p1deg_m"])

with open(HERE / "00_baseline_check.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

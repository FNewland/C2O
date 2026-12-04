#!/usr/bin/env python3
"""P1 Chapter 8 -- Spectral design: bands and filters.  Every computed number.

Blocks:
  S1  Band edges against IOCCG-1 channels and IOCCG-13 Table 4.1 (WE 8.1); signal per nm.
  S2  Interference-filter angular shift: chief-ray and cone averaging (WE 8.2);
      radiometric effect of a field-dependent shift on a sloping spectrum.
  S3  Out-of-band leakage at 865 nm (WE 8.3) and the leakage for a 1 % error.
  S4  Line spacing from the filter gap, band delay, Earth-rotation offset and the
      registration budget (WE 8.4).
  S5  Polarisation sensitivity (problem 5).
  S6  Sequential (filter wheel) against simultaneous capture (problem 4).
Run: python3 books/P1-optical-payloads/analysis/ch08_spectral.py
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
base = json.load(open(HERE / "00_baseline_check.json", encoding="utf-8"))
payload = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))

PITCH_UM = float(payload["pixel_pitch_um"])
F_MM = float(payload["focal_length_mm"])
LINE_RATE = float(payload["line_rate_hz"])
N_PX = int(payload["pixels_across_track"])
FNUM = 2.8
BANDS = [443, 560, 665, 865]
BW = {443: 20.0, 560: 35.0, 665: 30.0, 865: 40.0}
QE_PTS = {400: 0.35, 443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30, 950: 0.12}  # X-04; 400/950 ASSUMPTION
TAU = {443: 0.65, 560: 0.72, 665: 0.72, 865: 0.70}
F_MATCH = base["H2"]["line_rate_matched_hz"]
GSD = base["H1"]["gsd_m"]
V_G = base["H2"]["v_ground_km_s"] * 1e3

# IOCCG-13 Table 4.1 (lambda nm: (dlambda, Ltyp, Lmax))
IOCCG13 = {350: (15, 74.6, 356), 360: (15, 72.2, 376), 385: (15, 61.1, 381), 412: (15, 78.6, 602),
           425: (15, 69.5, 585), 443: (15, 70.2, 664), 460: (15, 68.3, 724), 475: (15, 61.9, 722),
           490: (15, 53.1, 686), 510: (15, 45.8, 663), 532: (15, 39.2, 651), 555: (15, 33.9, 643),
           583: (15, 28.1, 624), 617: (15, 21.9, 582), 640: (10, 19.0, 564), 655: (15, 16.7, 535),
           665: (10, 16.0, 536), 678: (10, 14.5, 519), 710: (15, 11.9, 489), 748: (10, 9.3, 447),
           765: (40, 8.3, 430), 820: (15, 5.9, 393), 865: (40, 4.5, 333)}
# IOCCG-1 section 4.2 channels (range nm)
IOCCG1 = {"1": (855, 890), "2": (744, 757), "3": (704, 713), "4": (550, 565), "5": (485, 495),
          "6": (438, 448), "7": (407, 417), "0": (1024, 1064)}
WV_BAND = (567, 637)          # IOCCG-1: water-vapour absorption constraining channel 4

lam_tab = np.array(sorted(IOCCG13))
ltyp_tab = np.array([IOCCG13[k][1] for k in lam_tab])
lmax_tab = np.array([IOCCG13[k][2] for k in lam_tab])


def ltyp(lam):
    return np.interp(lam, lam_tab, ltyp_tab)


def lmax(lam):
    return np.interp(lam, lam_tab, lmax_tab)


def qe(lam):
    xs = np.array(sorted(QE_PTS))
    return np.interp(lam, xs, [QE_PTS[x] for x in xs])


R = {}
# ---------------------------------------------------------------- S1
s1 = {}
for b in BANDS:
    lo, hi = b - BW[b] / 2, b + BW[b] / 2
    overlaps = [k for k, (a, c) in IOCCG1.items() if not (hi < a or lo > c)]
    ref = 555 if b == 560 else b
    s1[str(b)] = dict(lo=lo, hi=hi, ioccg1_overlap=overlaps, ioccg13_width=IOCCG13[ref][0],
                      width_ratio=BW[b] / IOCCG13[ref][0],
                      snr_ratio_vs_ioccg13_width=math.sqrt(BW[b] / IOCCG13[ref][0]),
                      into_wv_band_nm=max(0.0, hi - WV_BAND[0]) if b == 560 else 0.0)
# Ltyp slope at 560 nm from the neighbouring IOCCG-13 points
s1["Ltyp_560_interp"] = float(ltyp(560.0))
s1["Ltyp_555"] = 33.9
s1["Ltyp_560_vs_555_pct"] = (float(ltyp(560.0)) / 33.9 - 1) * 100
# Option: the payload_basic.py widths (20/20/20/40) -- SNR with the same detector model
RN, QN, DK = 25.0, (40000 / 4096) / math.sqrt(12), 200.0 / LINE_RATE
SIG = {int(k): v["signal_e"] for k, v in base["H3"]["bands"].items()}
n1k = (1000 / GSD) ** 2
alt_w = {443: 20.0, 560: 20.0, 665: 20.0, 865: 40.0}
s1["model_widths"] = {}
for b in BANDS:
    S = SIG[b] * alt_w[b] / BW[b]
    snr = S / math.sqrt(S + DK + RN**2 + QN**2)
    s1["model_widths"][str(b)] = dict(width=alt_w[b], signal=S, snr=snr, snr_1km=snr * math.sqrt(n1k),
                                      into_wv=max(0.0, b + alt_w[b] / 2 - WV_BAND[0]) if b == 560 else 0.0)
R["S1"] = s1

# ---------------------------------------------------------------- S2
N_EFF = 2.0                    # ASSUMPTION effective index of the filter stack
theta_m = math.atan(1 / (2 * FNUM))
half_field = math.degrees(math.atan(N_PX * PITCH_UM * 1e-3 / 2 / F_MM))
CRA_DESIGN = 5.0               # ASSUMPTION near-telecentric design target (X-01), deg at field edge


def lam_shift(lam0, th_rad, n=N_EFF):
    return lam0 * (1 - math.sqrt(1 - (math.sin(th_rad) / n) ** 2))


def cone_mean_shift(lam0, cra_deg, n=N_EFF, npts=401):
    """Mean shift over a uniformly filled circular pupil (angles in the image space)."""
    u = np.linspace(-1, 1, npts)
    X, Y = np.meshgrid(u, u)
    m = X**2 + Y**2 <= 1
    tm = math.tan(theta_m)
    tc = math.tan(math.radians(cra_deg))
    tx = tc + X[m] * tm
    ty = Y[m] * tm
    th = np.arctan(np.sqrt(tx**2 + ty**2))
    return float(np.mean(lam0 * (1 - np.sqrt(1 - (np.sin(th) / n) ** 2))))


s2 = dict(n_eff=N_EFF, marginal_deg=math.degrees(theta_m), half_field_deg=half_field, cra_design_deg=CRA_DESIGN)
for b in BANDS:
    d = {}
    for cra in (0.0, CRA_DESIGN, 10.0, half_field):
        d[f"{cra:.2f}"] = dict(chief_only=lam_shift(b, math.radians(cra)), cone_mean=cone_mean_shift(b, cra))
    d["cone_mean_centre_to_edge_design"] = d[f"{CRA_DESIGN:.2f}"]["cone_mean"] - d["0.00"]["cone_mean"]
    d["cone_mean_centre_to_edge_nontelecentric"] = d[f"{half_field:.2f}"]["cone_mean"] - d["0.00"]["cone_mean"]
    d["frac_of_width_design"] = d["cone_mean_centre_to_edge_design"] / BW[b]
    d["frac_of_width_nontel"] = d["cone_mean_centre_to_edge_nontelecentric"] / BW[b]
    # radiometric effect: relative change of band radiance for a blue-shift dl on the TOA spectrum
    ref = b
    slope = (ltyp(ref + 5) - ltyp(ref - 5)) / 10.0
    d["dlnL_dlam_pct_per_nm"] = float(slope / ltyp(ref) * 100)
    d["radiance_change_design_pct"] = float(-d["cone_mean_centre_to_edge_design"] * slope / ltyp(ref) * 100)
    d["radiance_change_nontel_pct"] = float(-d["cone_mean_centre_to_edge_nontelecentric"] * slope / ltyp(ref) * 100)
    s2[str(b)] = d
# problem: 665 nm at 10 deg
s2["p_665_10deg_chief"] = lam_shift(665, math.radians(10))
R["S2"] = s2

# ---------------------------------------------------------------- S3 out-of-band leakage at 865 nm
lam = np.arange(380.0, 1000.0, 0.5)
T_PEAK = 0.83                  # filter peak (ch06 R5 budget) -- the leak is relative to this
inband = (lam >= 845) & (lam <= 885)
oob = (lam >= 400) & (lam <= 700)


def signal(spec, leak):
    T = np.where(inband, T_PEAK, 0.0) + np.where(oob, leak * T_PEAK, 0.0)
    w = spec(lam) * T * qe(lam) * lam              # photon-weighted response
    return float(np.trapezoid(np.where(inband, w, 0), lam)), float(np.trapezoid(np.where(oob, w, 0), lam))


s3 = {}
for name, spec in (("ocean_Ltyp", ltyp), ("cloud_Lmax", lmax)):
    sin, sout = signal(spec, 1e-3)
    s3[name] = dict(error_pct_at_0p1pct=sout / sin * 100, leak_for_1pct=1e-3 * 0.01 / (sout / sin),
                    leak_for_0p1pct=1e-3 * 0.001 / (sout / sin))
# cloud-adjacent: visible enhanced to Lmax-like while 865 stays ocean-like (stray light / adjacency)
sin_o, _ = signal(ltyp, 1e-3)
_, sout_c = signal(lmax, 1e-3)
s3["mixed_vis_cloud_nir_ocean"] = dict(error_pct_at_0p1pct=sout_c / sin_o * 100,
                                       leak_for_1pct=1e-3 * 0.01 / (sout_c / sin_o))
# fraction of total (unweighted) response that is out of band (IOCCG-13 sec. 4.9.4 metric)
resp_in = T_PEAK * 40.0
resp_out = 1e-3 * T_PEAK * 300.0
s3["oob_fraction_of_total_response_pct"] = resp_out / (resp_in + resp_out) * 100
s3["mean_vis_over_865_Ltyp"] = float(np.mean(ltyp(lam[oob])) / 4.5)
R["S3"] = s3

# ---------------------------------------------------------------- S4 line spacing and registration
GAP_MM = 0.30                  # ASSUMPTION filter-to-die air gap
DEAD_UM = 50.0                 # ASSUMPTION masked dead zone between strips (bond line + edge)
footprint_um = GAP_MM * 1e3 / FNUM
s_min_um = footprint_um + DEAD_UM
s_px = math.ceil(s_min_um / PITCH_UM / 5) * 5          # round up to a multiple of 5 px
s_um = s_px * PITCH_UM
img_px_rate = F_MATCH                                   # image motion, px/s
dt = s_px / img_px_rate
lines_244 = dt * LINE_RATE
psi = math.radians(base["H5"]["groundtrack_angle_deg"])
v_rot = 2 * math.pi * 6371.0e3 / 86164.0905
v_cross = v_rot * abs(math.sin(psi))
off_m = v_cross * dt
budget = {   # 1 sigma, px
    "attitude change between band lines (RPE over 3 delays)": 0.08,     # allocation to S4
    "resampling to a common grid": 0.05,                                 # ASSUMPTION
    "lateral colour residual after design": 0.05,                        # allocation to the lens (Ch. 4)
    "altitude knowledge 50 m (on-board GPS) in the delay model": 3 * s_px * 0.05 / 513.0,
    "yaw knowledge 0.007 deg over the band separation": 3 * s_px * math.radians(0.007),
    "line-spacing knowledge 0.1 um (lithography)": 3 * 0.1 / PITCH_UM,
}
rss = math.sqrt(sum(v * v for v in budget.values()))
budget_tle = dict(budget)
budget_tle.pop("altitude knowledge 50 m (on-board GPS) in the delay model")
budget_tle["altitude knowledge 1 km (TLE only)"] = 3 * s_px * 1.0 / 513.0
rss_tle = math.sqrt(sum(v * v for v in budget_tle.values()))
R["S4"] = dict(gap_mm=GAP_MM, dead_um=DEAD_UM, footprint_um=footprint_um, s_min_um=s_min_um,
               spacing_px=s_px, spacing_um=s_um, die_band_span_um=3 * s_um + PITCH_UM,
               delay_ms=dt * 1e3, delay_lines_244=lines_244, delay_total_ms=3 * dt * 1e3,
               delay_total_lines_244=3 * lines_244,
               v_cross_m_s=v_cross, offset_m=off_m, offset_px=off_m / GSD,
               offset_total_px=3 * off_m / GSD,
               spacing_for_1line_um=PITCH_UM * img_px_rate / LINE_RATE,
               budget=budget, rss_px=rss, rss_tle_px=rss_tle, alt_tle_px=3 * s_px * 1.0 / 513.0, goal_px=0.2, overlap_pct=(1 - rss) * 100,
               overlap_goal_pct=80.0,
               spacing_100um_px=100 / PITCH_UM, delay_100um_ms=100 / PITCH_UM / img_px_rate * 1e3,
               offset_100um_m=v_cross * 100 / PITCH_UM / img_px_rate)

R["Sx"] = dict(rpe_alloc_urad=0.08 * PITCH_UM / F_MM * 1e3, yaw_rad=math.radians(0.007),
               blocking_abs=s3["ocean_Ltyp"]["leak_for_1pct"] * T_PEAK,
               hand_leak_pct=s3["mean_vis_over_865_Ltyp"] * (1e-3 * 300) / 40 * 100,
               offset_100um_px=R["S4"]["offset_100um_m"] / GSD,
               green_snr_ratio=s1["model_widths"]["560"]["snr"] / (SIG[560] / math.sqrt(SIG[560] + DK + RN**2 + QN**2)))

# ---------------------------------------------------------------- S5 polarisation
s5 = {}
for dolp in (0.3, 0.5, 0.7):
    s5[str(dolp)] = dict(m_for_0p5pct=0.5 / dolp, error_pct_at_m1pct=1.0 * dolp)
R["S5"] = s5

# ---------------------------------------------------------------- S6 filter wheel
step_s = 2.0                   # PAYLOAD_SELECT_FILTER: 2 s per 90 deg step (tc catalogue)
R["S6"] = dict(step_s=step_s, ground_m_per_step=V_G * step_s, gsd_per_step=V_G * step_s / GSD,
               ground_m_3steps=3 * V_G * step_s)

# ---------------------------------------------------------------- report
for b in BANDS:
    y = s1[str(b)]
    print(f"S1 {b}: {y['lo']}-{y['hi']} nm, IOCCG-1 overlap {y['ioccg1_overlap']}, IOCCG-13 width {y['ioccg13_width']} (ratio {y['width_ratio']:.2f}, SNR x{y['snr_ratio_vs_ioccg13_width']:.3f}), into WV {y['into_wv_band_nm']}")
print("   model widths: " + json.dumps({k: {kk: round(vv, 1) for kk, vv in v.items()} for k, v in s1["model_widths"].items()}))
print(f"   Ltyp(560) interp {s1['Ltyp_560_interp']:.2f} vs 555 {s1['Ltyp_555']} ({s1['Ltyp_560_vs_555_pct']:+.1f} %)")
print(f"S2 marginal {s2['marginal_deg']:.2f} deg, half field {s2['half_field_deg']:.3f} deg, n_eff {N_EFF}")
for b in BANDS:
    d = s2[str(b)]
    print(f"   {b}: " + "; ".join(f"CRA {k}: chief {v['chief_only']:.2f} cone {v['cone_mean']:.2f}" for k, v in d.items() if isinstance(v, dict))
          + f" | centre-edge design {d['cone_mean_centre_to_edge_design']:.2f} nm ({d['frac_of_width_design']*100:.1f} % of width), non-tel {d['cone_mean_centre_to_edge_nontelecentric']:.2f} nm ({d['frac_of_width_nontel']*100:.1f} %)"
          + f" | slope {d['dlnL_dlam_pct_per_nm']:+.3f} %/nm -> dL design {d['radiance_change_design_pct']:+.3f} %, non-tel {d['radiance_change_nontel_pct']:+.3f} %")
print(f"   665 at 10 deg chief only: {s2['p_665_10deg_chief']:.2f} nm")
print("S3 " + json.dumps(s3, indent=None))
x = R["S4"]
print(f"S4 footprint {x['footprint_um']:.1f} um + dead {DEAD_UM} = {x['s_min_um']:.1f} um -> {x['spacing_px']} px = {x['spacing_um']:.1f} um; band span {x['die_band_span_um']:.1f} um")
print(f"   delay {x['delay_ms']:.1f} ms = {x['delay_lines_244']:.2f} lines at 244 Hz; total {x['delay_total_ms']:.1f} ms = {x['delay_total_lines_244']:.2f} lines")
print(f"   v_cross {x['v_cross_m_s']:.1f} m/s, offset {x['offset_m']:.1f} m = {x['offset_px']:.2f} px per spacing, total {x['offset_total_px']:.2f} px; spacing for 1 line {x['spacing_for_1line_um']:.2f} um")
print(f"   100 um: {x['spacing_100um_px']:.2f} px, delay {x['delay_100um_ms']:.1f} ms, offset {x['offset_100um_m']:.1f} m")
for k, v in x["budget"].items():
    print(f"   {v:.3f} px  {k}")
print(f"   RSS {x['rss_px']:.3f} px vs 0.2 goal; overlap {x['overlap_pct']:.1f} %; TLE-only altitude term {x['alt_tle_px']:.3f} -> RSS {x['rss_tle_px']:.3f}")
print("Sx " + json.dumps(R["Sx"]))
print("S5 " + json.dumps(s5))
print("S6 " + json.dumps(R["S6"]))

with open(HERE / "ch08_spectral.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=1)

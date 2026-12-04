#!/usr/bin/env python3
"""P1 Chapter 7 -- The MTF and the image-quality budget: every computed number.

Blocks:
  M1  Component and system MTF at Nyquist across and along track (WE 7.2); reproduces H4.
      Curves 0..Nyquist for Fig. 7.1.
  M2  Jitter allocation in angle, and scale checks against aocs.yaml sensors (WE 7.3).
  M3  Pointing table of manual 06 sec. 2.4 re-expressed (WE 7.1); rate limits.
  M4  Sinusoidal jitter MTF (problem 2) and the jitter-MTF curve (Fig. 7.2).
  M5  Along-track sampling with 244 Hz oversampling (problem 4).
  M6  Re-allocation for along-track MTF 0.3 at 865 nm (problem 3).
  M7  ECSS-E-ST-60-10 error indices on a synthetic attitude history (Fig. 7.3).
  M8  Slanted-edge MTF recovery on synthetic EOSAT-1 images (WE 7.5, Fig. 7.4).
  M9  Smear MTF values for 0.5/1/2 px (problem 1).
Run: python3 books/P1-optical-payloads/analysis/ch07_mtf_budget.py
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
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml", encoding="utf-8"))
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))

PITCH = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
LINE_RATE = float(payload["line_rate_hz"])
T_INT = 1 / LINE_RATE
FNUM = 2.8
BANDS = [443, 560, 665, 865]
A01 = 0.75
JIT_PX = 0.10
H_M = float(orbit["altitude_km"]) * 1e3
IFOV = PITCH / F
GSD = base["H1"]["gsd_m"]
F_MATCH = base["H2"]["line_rate_matched_hz"]
V_G = base["H2"]["v_ground_km_s"] * 1e3
SMEAR_PX = T_INT * F_MATCH


def sinc(x):
    x = np.asarray(x, dtype=float)
    return np.sinc(x)          # numpy sinc = sin(pi x)/(pi x)


def mtf_diff(nu_cyc_px, lam_nm):
    x = np.asarray(nu_cyc_px) / PITCH * lam_nm * 1e-9 * FNUM
    x = np.clip(x, 0, 1)
    return 2 / np.pi * (np.arccos(x) - x * np.sqrt(1 - x * x))


def mtf_aberr(nu):                       # Gaussian shape through A-01 at Nyquist
    k = -math.log(A01) / 0.25
    return np.exp(-k * np.asarray(nu) ** 2)


def mtf_jit(nu, sig=JIT_PX):
    return np.exp(-2 * np.pi**2 * sig**2 * np.asarray(nu) ** 2)


def mtf_smear(nu, s=SMEAR_PX):
    return sinc(s * np.asarray(nu))


R = {}
# ---------------------------------------------------------------- M1
nu = np.linspace(0, 0.5, 101)
curves = {"nu": nu.tolist(), "detector": sinc(nu).tolist(), "smear": mtf_smear(nu).tolist(),
          "jitter": mtf_jit(nu).tolist(), "aberration": mtf_aberr(nu).tolist()}
m1 = {}
for b in BANDS:
    md = mtf_diff(nu, b)
    across = md * mtf_aberr(nu) * sinc(nu) * mtf_jit(nu)
    along = across * mtf_smear(nu)
    curves[f"diff_{b}"] = md.tolist()
    curves[f"across_{b}"] = across.tolist()
    curves[f"along_{b}"] = along.tolist()
    m1[str(b)] = dict(diff=float(md[-1]), across=float(across[-1]), along=float(along[-1]))
    assert abs(m1[str(b)]["across"] - base["H4"]["bands"][str(b)]["mtf_system_across"]) < 1e-9
    assert abs(m1[str(b)]["along"] - base["H4"]["bands"][str(b)]["mtf_system_along"]) < 1e-9
R["M1"] = dict(nyquist=dict(detector=float(sinc(0.5)), smear=float(mtf_smear(0.5)),
                            jitter=float(mtf_jit(0.5)), aberration=A01, smear_px=SMEAR_PX),
               bands=m1, curves=curves,
               limit_detector=2 / math.pi,
               mtf_smear_t0=float(mtf_smear(0.5, 0.0)))

# ---------------------------------------------------------------- M2
jit_rad = JIT_PX * IFOV
st = aocs["sensors"]["star_tracker"] if "sensors" in aocs else None


def find(d, key):
    if isinstance(d, dict):
        for k, v in d.items():
            if k == key:
                return v
            r = find(v, key)
            if r is not None:
                return r
    return None


nea_cross = float(find(aocs, "nea_cross_arcsec"))
arw = float(find(aocs, "arw_dps_rtsec"))
nea_rad = math.radians(nea_cross / 3600)
arw_angle_dwell = math.radians(arw) * math.sqrt(T_INT)
R["M2"] = dict(jitter_px=JIT_PX, ifov_urad=IFOV * 1e6, jitter_urad=jit_rad * 1e6,
               jitter_arcsec=math.degrees(jit_rad) * 3600, jitter_ground_m=jit_rad * H_M,
               nea_cross_arcsec=nea_cross, nea_cross_urad=nea_rad * 1e6, nea_over_jitter=nea_rad / jit_rad,
               arw_deg_rtsec=arw, arw_angle_dwell_urad=arw_angle_dwell * 1e6,
               arw_over_jitter=arw_angle_dwell / jit_rad,
               mtf_jitter_nyq=float(mtf_jit(0.5)))

# ---------------------------------------------------------------- M3
m3 = {}
for a in (0.007, 0.02, 0.1, 0.5, 1.0):
    g = H_M * math.tan(math.radians(a))
    m3[str(a)] = dict(ground_m=g, gsd=g / GSD, ifov=math.radians(a) / IFOV)
rate_dwell = 0.1 * IFOV / T_INT                    # 0.1 px of smear inside one dwell
strip_s = 2048 / LINE_RATE
rate_strip = 1.0 * IFOV / strip_s                  # 1 px of shear over the default 2048-line strip
R["M3x"] = dict(rate_criterion_deg_s=0.01, rate_margin=math.degrees(rate_dwell) / 0.01,
                knowledge_0p01_m=H_M * math.tan(math.radians(0.01)),
                knowledge_0p01_gsd=H_M * math.tan(math.radians(0.01)) / GSD,
                sigma_0p90_urad=math.sqrt(-math.log(0.90) / (2 * math.pi**2 * 0.25)) * IFOV * 1e6)
R["M3"] = dict(angles=m3, rate_dwell_rad_s=rate_dwell, rate_dwell_deg_s=math.degrees(rate_dwell),
               strip_s=strip_s, rate_strip_rad_s=rate_strip, rate_strip_deg_s=math.degrees(rate_strip))

# ---------------------------------------------------------------- M4  sinusoidal jitter


def mtf_sin(nu, amp_px, f_hz, T=T_INT, nphi=721, nt=2001):
    t = np.linspace(0, T, nt)
    vals = []
    for ph in np.linspace(0, 2 * np.pi, nphi, endpoint=False):
        x = amp_px * np.sin(2 * np.pi * f_hz * t + ph)
        vals.append(abs(np.trapezoid(np.exp(2j * np.pi * nu * x), t) / T))
    vals = np.array(vals)
    return float(vals.mean()), float(vals.min()), float(vals.max())


from math import pi
def j0(x):
    # Bessel J0 by integral (stdlib only)
    th = np.linspace(0, pi, 4001)
    return float(np.trapezoid(np.cos(x * np.sin(th)), th) / pi)


m4 = {}
for f in (50.0, 500.0, 5000.0):
    mean, lo, hi = mtf_sin(0.5, 0.2, f)
    m4[str(f)] = dict(mean=mean, min=lo, max=hi, fT=f * T_INT)
m4["J0_limit"] = j0(2 * pi * 0.5 * 0.2)
sig = np.linspace(0, 0.4, 81)
m4["curve_sigma_px"] = sig.tolist()
m4["curve_mtf_nyq"] = mtf_jit(0.5, sig).tolist()
m4["sigma_for_mtf_0p95"] = math.sqrt(-math.log(0.95) / (2 * pi**2 * 0.25))
m4["sigma_for_mtf_0p90"] = math.sqrt(-math.log(0.90) / (2 * pi**2 * 0.25))
R["M4"] = m4

# ---------------------------------------------------------------- M5
along_spacing = V_G / LINE_RATE
R["M5"] = dict(along_spacing_m=along_spacing, across_gsd_m=GSD,
               nyq_ground_across_cyc_km=1e3 / (2 * GSD), nyq_ground_along_cyc_km=1e3 / (2 * along_spacing),
               smear_in_along_samples=T_INT * LINE_RATE,
               mtf_smear_at_along_nyq=float(sinc(0.5 * 1.0)),
               mtf_smear_at_across_nyq=float(mtf_smear(0.5)))

# ---------------------------------------------------------------- M6  reallocation
target = 0.30
across865 = m1["865"]["across"]
need_smear = target / across865
lo, hi = 0.0, SMEAR_PX
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if float(mtf_smear(0.5, mid)) > need_smear:
        lo = mid
    else:
        hi = mid
s_need = lo
t_need = s_need / F_MATCH
# SNR at 865 for that dwell (same model as H3)
H_ = 6.62607015e-34; C_ = 2.99792458e8
Lb = 4.5 * 40e-3
D = F / FNUM
S_per_s = Lb * 0.70 * (math.pi * D**2 / 4) * IFOV**2 * 865e-9 / (H_ * C_) * 0.30
QN = (40000 / 4096) / math.sqrt(12)
snr_t = lambda t: S_per_s * t / math.sqrt(S_per_s * t + 200 * t + 625 + QN**2)
a01_needed = A01 * target / m1["865"]["along"]
R["M6"] = dict(target=target, along_now=m1["865"]["along"], smear_needed_px=s_need, t_needed_ms=t_need * 1e3,
               snr_865_now=snr_t(T_INT), snr_865_at_t=snr_t(t_need),
               snr_865_at_2ms=snr_t(2e-3), along_865_at_2ms=across865 * float(mtf_smear(0.5, 2e-3 * F_MATCH)),
               a01_needed=a01_needed, jitter_zero_along=m1["865"]["along"] / float(mtf_jit(0.5)))

# ---------------------------------------------------------------- M7  error indices (synthetic)
rng = np.random.default_rng(6010)
fs = 10000.0
tt = np.arange(0, 20.0, 1 / fs)
bias = 0.004                                  # deg, constant mounting/alignment residual [synthetic]
drift = 0.002 * np.sin(2 * np.pi * tt / 5400.0 * 60)   # slow thermo-elastic term [synthetic]
lowf = 0.003 * np.sin(2 * np.pi * 0.05 * tt + 0.3)     # control-loop wander [synthetic]
hf = math.degrees(3.0e-6) * np.sin(2 * np.pi * 47.0 * tt) # wheel-induced 47 Hz [synthetic]
noise = math.degrees(2.0e-6) * rng.standard_normal(tt.size)
err = bias + drift + lowf + hf + noise
win = int(round(T_INT * fs))                  # one dwell, 41 samples at 10 kHz
nwin = tt.size // win
E = err[: nwin * win].reshape(nwin, win)
mpe = E.mean(axis=1)
rpe = (E - mpe[:, None]).ravel()
p = 99.73
APE_ = float(np.percentile(np.abs(err), p))
RPE_ = float(np.percentile(np.abs(rpe), p))
R["M7x"] = dict(APE_urad=APE_ * math.pi / 180 * 1e6, APE_over_RPE=APE_ / RPE_)
R["M7"] = dict(APE_deg=float(np.percentile(np.abs(err), p)), MPE_deg=float(np.percentile(np.abs(mpe), p)),
               RPE_urad=float(np.percentile(np.abs(rpe), p) * math.pi / 180 * 1e6),
               RPE_rms_urad=float(np.std(rpe) * math.pi / 180 * 1e6),
               window_ms=win / fs * 1e3, percentile=p,
               t=tt[::20].tolist(), err=err[::20].tolist())

# ---------------------------------------------------------------- M8  slanted edge


def true_mtf(nu, b=865):
    return mtf_diff(nu, b) * mtf_aberr(nu) * sinc(nu) * mtf_jit(nu)


def make_esf(b=865, os=64, half=64):
    n = 2 * half * os
    f = np.fft.rfftfreq(n, d=1 / os)          # cy/px
    lsf = np.fft.irfft(true_mtf(f, b), n)
    lsf = np.fft.fftshift(lsf)
    esf = np.cumsum(lsf)
    esf /= esf[-1]
    x = (np.arange(n) - n / 2) / os
    return x, esf


def edge_image(rng, angle_deg=5.0, rows=100, cols=40, lo=600.0, hi=2044.0, rn=25.0):
    x, esf = make_esf()
    img = np.zeros((rows, cols))
    tanA = math.tan(math.radians(angle_deg))
    for i in range(rows):
        x0 = cols / 2 + (i - rows / 2) * tanA
        d = np.arange(cols) + 0.5 - x0
        img[i] = lo + (hi - lo) * np.interp(d, x, esf)
    img = rng.poisson(img) + rng.normal(0, rn, img.shape)
    return img


def edge_mtf(img, angle_deg=5.0, binw=0.25):
    rows, cols = img.shape
    tanA = math.tan(math.radians(angle_deg))
    # locate the edge row by row (centroid of the derivative) and fit a line
    xs = []
    for i in range(rows):
        r = img[max(0, i - 1): i + 2].mean(axis=0)
        lo_, hi_ = np.median(r[:8]), np.median(r[-8:])
        mid = 0.5 * (lo_ + hi_)
        j = int(np.argmax(r > mid))
        # linear interpolation of the half-level crossing (pixel centres at j + 0.5)
        xs.append(j - 0.5 + (mid - r[j - 1]) / (r[j] - r[j - 1]) + 0.5)
    pfit = np.polyfit(np.arange(rows), xs, 1)
    dist, val = [], []
    for i in range(rows):
        x0 = np.polyval(pfit, i)
        d = (np.arange(cols) + 0.5 - x0) * math.cos(math.atan(pfit[0]))
        dist.extend(d)
        val.extend(img[i])
    dist = np.array(dist); val = np.array(val)
    edges = np.arange(-12, 12 + binw, binw)
    idx = np.digitize(dist, edges)
    esf = np.array([val[idx == k].mean() for k in range(1, len(edges))])
    lsf = np.gradient(esf)
    lsf *= np.hamming(lsf.size)
    mtf = np.abs(np.fft.rfft(lsf))
    mtf /= mtf[0]
    f = np.fft.rfftfreq(lsf.size, d=binw)
    # correct for the finite-difference derivative (sinc of the bin width)
    corr = np.sinc(f * binw)
    corr[corr < 0.2] = 1.0
    mtf = mtf / corr
    centers = 0.5 * (edges[1:] + edges[:-1])
    return f, mtf, centers, esf, lsf, pfit


rng2 = np.random.default_rng(2004)
est = []
for k in range(40):
    img = edge_image(rng2)
    f, mtf, c, esf, lsf, pfit = edge_mtf(img)
    est.append(float(np.interp(0.5, f, mtf)))
img = edge_image(np.random.default_rng(7))
f, mtf, c, esf, lsf, pfit = edge_mtf(img)
truth_nyq = float(true_mtf(0.5))
R["M8"] = dict(truth_nyq=truth_nyq, est_mean=float(np.mean(est)), est_std=float(np.std(est, ddof=1)),
               bias=float(np.mean(est) - truth_nyq), n_trials=len(est), angle_deg=5.0,
               fitted_angle_deg=float(math.degrees(math.atan(pfit[0]))),
               demo=dict(f=f.tolist(), mtf=mtf.tolist(), centers=c.tolist(), esf=esf.tolist(),
                         lsf=lsf.tolist(), img=img.tolist(),
                         truth_f=np.linspace(0, 1, 101).tolist(),
                         truth=true_mtf(np.linspace(0, 1, 101)).tolist()))

# ---------------------------------------------------------------- M10 aliasing
m10 = {}
for b in BANDS:
    f_ = lambda v: float(mtf_diff(v, b) * mtf_aberr(v) * sinc(v) * mtf_jit(v))
    m10[str(b)] = dict(at_0p25=f_(0.25), at_0p75=f_(0.75), alias_ratio_0p25=f_(0.75) / f_(0.25),
                       at_0p5=f_(0.5), Q=b * 1e-9 * FNUM / PITCH)
R["M10"] = m10

# ---------------------------------------------------------------- M9
R["M9"] = {str(s): float(sinc(0.5 * s)) for s in (0.5, 1.0, 2.0)}

# ---------------------------------------------------------------- report
x = R["M1"]["nyquist"]
print(f"M1 Nyquist: det {x['detector']:.3f} smear({x['smear_px']:.3f} px) {x['smear']:.3f} jitter {x['jitter']:.3f} aberr {x['aberration']}")
for b in BANDS:
    y = m1[str(b)]
    print(f"   {b}: diff {y['diff']:.3f} across {y['across']:.3f} along {y['along']:.3f}")
x = R["M2"]
print(f"M2 jitter {x['jitter_urad']:.2f} urad = {x['jitter_arcsec']:.2f} arcsec = {x['jitter_ground_m']:.2f} m; NEA {x['nea_cross_arcsec']} arcsec = {x['nea_cross_urad']:.1f} urad ({x['nea_over_jitter']:.1f}x); ARW over dwell {x['arw_angle_dwell_urad']:.2f} urad ({x['arw_over_jitter']:.2f}x)")
for a, y in R["M3"]["angles"].items():
    print(f"M3 {a} deg -> {y['ground_m']:.1f} m = {y['gsd']:.2f} GSD")
x = R["M3"]
print(f"   rate for 0.1 px in dwell {x['rate_dwell_rad_s']*1e3:.3f} mrad/s = {x['rate_dwell_deg_s']:.4f} deg/s; strip {x['strip_s']:.2f} s, rate for 1 px {x['rate_strip_rad_s']*1e6:.2f} urad/s = {x['rate_strip_deg_s']:.2e} deg/s")
for k, v in R["M4"].items():
    if isinstance(v, dict):
        print(f"M4 f={k} Hz (fT {v['fT']:.3f}): mean {v['mean']:.3f} min {v['min']:.3f} max {v['max']:.3f}")
print(f"   J0 limit {R['M4']['J0_limit']:.4f}; sigma for MTF 0.95 {R['M4']['sigma_for_mtf_0p95']:.3f} px, 0.90 {R['M4']['sigma_for_mtf_0p90']:.3f} px")
print("M5 " + json.dumps({k: round(v, 4) for k, v in R["M5"].items()}))
print("M6 " + json.dumps({k: round(v, 4) for k, v in R["M6"].items()}))
print("M3x " + json.dumps(R["M3x"]) + " M7x " + json.dumps(R["M7x"]))
x = R["M7"]
print(f"M7 APE {x['APE_deg']:.4f} deg, MPE {x['MPE_deg']:.4f} deg, RPE {x['RPE_urad']:.2f} urad (rms {x['RPE_rms_urad']:.2f}) window {x['window_ms']} ms")
x = R["M8"]
print(f"M8 truth {x['truth_nyq']:.4f}, est {x['est_mean']:.4f} +/- {x['est_std']:.4f} (bias {x['bias']:+.4f}) over {x['n_trials']}; angle fit {x['fitted_angle_deg']:.2f}")
print("M10 " + json.dumps({k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in R["M10"].items()}))
print("M9 " + json.dumps({k: round(v, 4) for k, v in R["M9"].items()}))

with open(HERE / "ch07_mtf_budget.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=0)

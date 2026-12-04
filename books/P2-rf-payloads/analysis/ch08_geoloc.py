#!/usr/bin/env python3
"""P2 Chapter 8 -- spectrum monitoring and RF geolocation: every computed number.

(A) energy detector: thresholds, ROC, minimum detectable SNR, noise-uncertainty wall;
(B) spectrum survey timing; (C) single-satellite Doppler positioning from one SGP4 pass:
Gauss-Newton, Monte Carlo against the CRLB, mirror ambiguity; (D) two-satellite TDOA/FDOA
snapshot: CRLB ellipse, Monte Carlo, sensitivity; (E) problems.
Run: python3 ch08_geoloc.py
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy import stats

import ch05_orbit_util as u

R = {}
C = 299_792.458          # km/s
F0 = 161.975e6           # Hz, VHF emitter (AIS 1 used as the example frequency)
rng = np.random.default_rng(8)

# ------------------------------------------------------------------ (A) energy detector
def threshold(pfa, m):
    """Complex samples m; statistic sum |x|^2 / (sigma^2/2) ~ chi2(2m) under H0."""
    return stats.chi2.isf(pfa, 2 * m)


def pd(pfa, m, snr_lin):
    return stats.ncx2.sf(threshold(pfa, m), 2 * m, 2 * m * snr_lin)


def min_snr_db(pfa, pdt, m):
    lo, hi = -60.0, 30.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if pd(pfa, m, 10 ** (mid / 10)) > pdt else (mid, hi)
    return 0.5 * (lo + hi)


B_ED = 25e3
cases = {"burst_26ms7": 26.667e-3, "dwell_100ms": 0.1, "dwell_10s": 10.0}
ed = {}
for k, T in cases.items():
    m = int(B_ED * T)
    ed[k] = {"M": m, "min_snr_db_pd0.9_pfa1e-6": min_snr_db(1e-6, 0.9, m),
             "approx_db": 10 * math.log10((stats.norm.isf(1e-6) - stats.norm.isf(0.9)) / math.sqrt(m))}
ed["single_sample"] = {"M": 1, "min_snr_db_pd0.9_pfa1e-6": min_snr_db(1e-6, 0.9, 1)}
ed["burst_vs_single_db"] = ed["single_sample"]["min_snr_db_pd0.9_pfa1e-6"] - ed["burst_26ms7"]["min_snr_db_pd0.9_pfa1e-6"]
rho = 0.5
snr_wall = 10 * math.log10(10 ** (rho / 10) - 10 ** (-rho / 10))
R["A_energy"] = {"bandwidth_hz": B_ED, "cases": ed, "noise_uncertainty_db": rho, "snr_wall_db": snr_wall,
                 "horizon_cn_H1_db": 19.3,
                 "pd_at_minus10db_100ms_pfa1e-3": pd(1e-3, int(B_ED * 0.1), 0.1),
                 "excess_over_burst_threshold_db": 19.3 - ed["burst_26ms7"]["min_snr_db_pd0.9_pfa1e-6"],
                 "excess_over_wall_db": 19.3 - snr_wall,
                 "power_25db_below_class_a_mw": 12.5e3 * 10 ** (-25 / 10)}

# ------------------------------------------------------------------ (B) survey timing
BAND, IBW = 100e6, 56e6            # AD9361 56 MHz maximum channel bandwidth
USABLE = 0.8                       # [ASSUMPTION] flat fraction of the IBW after filter roll-off
n_tunes = math.ceil(BAND / (IBW * USABLE))
RBW = 1e3
DWELL = 0.1                        # s per tuning [design choice]
SETTLE = 5e-3                      # [ASSUMPTION] retune + settle
revisit = n_tunes * (DWELL + SETTLE)
fft_n = 2 ** math.ceil(math.log2(61.44e6 / RBW))
R["B_survey"] = {"n_tunings": n_tunes, "rbw_hz": RBW, "dwell_s": DWELL, "revisit_s": revisit,
                 "ffts_per_dwell": DWELL * RBW, "fft_size_at_61M44": fft_n, "bin_width_hz": 61.44e6 / fft_n,
                 "ground_track_per_revisit_km": revisit * 7.0,
                 "survey_rate_MB_s": fft_n * 2 / (DWELL + SETTLE) / 1e6,
                 "measurements_per_9p4min_pass": 9.44 * 60 / revisit,
                 "noise_per_rbw_dbm_at_345K": 10 * math.log10(1.380649e-23 * 344.7 * RBW) + 30}

# ------------------------------------------------------------------ (B2) interferometer AOA
def aoa_sigma_deg(f, base_m, sig_phi_deg, theta_deg=0.0):
    lam = 299792458.0 / f
    return math.degrees(math.radians(sig_phi_deg) * lam / (2 * math.pi * base_m * math.cos(math.radians(theta_deg))))
R["B2_aoa"] = {"vhf_0p3m_5deg_sigma_deg": aoa_sigma_deg(161.975e6, 0.3, 5.0),
               "vhf_ground_err_nadir_km": 513.0 * math.radians(aoa_sigma_deg(161.975e6, 0.3, 5.0)),
               "lband_0p2m_5deg_sigma_deg": aoa_sigma_deg(1.6e9, 0.2, 5.0),
               "lband_ground_err_nadir_km": 513.0 * math.radians(aoa_sigma_deg(1.6e9, 0.2, 5.0)),
               "barnes_0p05deg_ground_err_nadir_km": 513.0 * math.radians(0.05),
               "vhf_unambiguous_baseline_m": 299792458.0 / 161.975e6 / 2}

# ------------------------------------------------------------------ (C) Doppler positioning
EMIT = (45.0, -56.0)               # emitter: ship or buoy south of Newfoundland [choice]
t = np.arange(0.0, 24 * 3600.0, 1.0)
r_all, v_all = u.propagate(t)
e_true = u.site_ecef(*EMIT)
up = u.up_vector(*EMIT)
el = u.elevation_deg(r_all, e_true, up)
ps = [p for p in u.passes(t, el, 5.0)]
best = [p for p in ps if 30.0 <= p[2] <= 60.0][0]          # first mid-elevation pass
i0, i1 = int(best[0]), int(best[1])
STEP = 2
tt = t[i0:i1 + 1:STEP]
rs, vs = r_all[i0:i1 + 1:STEP], v_all[i0:i1 + 1:STEP]
SIG_F = 10.0                       # Hz [ASSUMPTION] per measurement


def fmeas(lat, lon, f0):
    e = u.site_ecef(lat, lon)
    d = rs - e
    rr = np.sum(d * vs, 1) / np.linalg.norm(d, axis=1)
    return f0 * (1 - rr / C)


def jac(x):
    lat, lon, f0 = x
    h = 1e-5
    j0 = (fmeas(lat + h, lon, f0) - fmeas(lat - h, lon, f0)) / (2 * h)
    j1 = (fmeas(lat, lon + h, f0) - fmeas(lat, lon - h, f0)) / (2 * h)
    j2 = (fmeas(lat, lon, f0 + 1.0) - fmeas(lat, lon, f0 - 1.0)) / 2.0
    return np.stack([j0, j1, j2], 1)


def solve(y, x0, it=20):
    x = np.array(x0, float)
    for _ in range(it):
        J = jac(x)
        dx = np.linalg.lstsq(J, y - fmeas(*x), rcond=None)[0]
        x = x + dx
        if np.max(np.abs(dx[:2])) < 1e-9:
            break
    return x


KM_PER_DEG_LAT = 111.13
km_lon = KM_PER_DEG_LAT * math.cos(math.radians(EMIT[0]))
xt = np.array([EMIT[0], EMIT[1], F0])
J = jac(xt)
cov = SIG_F**2 * np.linalg.inv(J.T @ J)
S = np.diag([KM_PER_DEG_LAT, km_lon])
cov_km = S @ cov[:2, :2] @ S
evals, evecs = np.linalg.eigh(cov_km)
# Monte Carlo
y0 = fmeas(*xt)
errs = []
for _ in range(300):
    y = y0 + rng.normal(0, SIG_F, y0.size)
    x = solve(y, xt + [0.3, 0.3, 200.0])
    errs.append([(x[0] - xt[0]) * KM_PER_DEG_LAT, (x[1] - xt[1]) * km_lon, x[2] - xt[2]])
errs = np.array(errs)
# mirror ambiguity: start on the other side of the ground track
kc = int(np.argmin(np.linalg.norm(rs - e_true, axis=1)))      # closest approach
rhat = rs[kc] / np.linalg.norm(rs[kc])
nhat = np.cross(rs[kc], vs[kc]); nhat /= np.linalg.norm(nhat)  # orbit normal (cross-track)
e_m = e_true - 2 * (e_true @ nhat) * nhat                       # reflect through the orbit plane
lat_m = math.degrees(math.asin(e_m[2] / np.linalg.norm(e_m)))
lon_m = math.degrees(math.atan2(e_m[1], e_m[0]))
sub = np.array(u.subpoint(rs[[kc]])).ravel()
x_m = solve(y0, [lat_m, lon_m, F0], it=50)
cross_track_km = float(abs(e_true @ nhat))
res_true = float(np.sqrt(np.mean((y0 - fmeas(*xt)) ** 2)))
res_m = float(np.sqrt(np.mean((y0 - fmeas(*x_m)) ** 2)))
np.save(u.HERE / "ch08_doppler_mc.npy", errs)
R["C_doppler"] = {
    "emitter": EMIT, "pass_start_s": float(best[0]), "pass_dur_s": float(best[1] - best[0]),
    "max_el_deg": best[2], "n_meas": int(tt.size), "sigma_f_hz": SIG_F,
    "doppler_span_hz": float(y0.max() - y0.min()), "max_doppler_rate_hz_s": float(np.max(np.abs(np.diff(y0))) / STEP),
    "crlb_semi_axes_km": [float(math.sqrt(evals[1])), float(math.sqrt(evals[0]))],
    "crlb_north_km": float(math.sqrt(cov_km[0, 0])), "crlb_east_km": float(math.sqrt(cov_km[1, 1])),
    "crlb_f0_hz": float(math.sqrt(cov[2, 2])),
    "mc_rms_north_km": float(np.sqrt(np.mean(errs[:, 0] ** 2))), "mc_rms_east_km": float(np.sqrt(np.mean(errs[:, 1] ** 2))),
    "mc_rms_f0_hz": float(np.sqrt(np.mean(errs[:, 2] ** 2))),
    "mc_cep50_km": float(np.median(np.hypot(errs[:, 0], errs[:, 1]))),
    "mirror_start": [lat_m, lon_m], "mirror_solution": [float(x_m[0]), float(x_m[1])], "mirror_rms_residual_hz": res_m,
    "cross_track_offset_km": cross_track_km,
    "mirror_residual_over_sigma": res_m / SIG_F,
    "mirror_delta_chi2": float(tt.size * (res_m / SIG_F) ** 2),
    "true_rms_residual_noiseless_hz": res_true,
    "subpoint_closest": [float(sub[0]), float(sub[1])],
    "pass_ellipse_major_axis_azimuth_deg": float(math.degrees(math.atan2(evecs[1, 1], evecs[0, 1]))),
}
# 1 ppm oscillator: f0 bias only (absorbed by f0 estimate) vs drift of 0.1 ppm over the pass
R["C_doppler"]["sens_sigma1hz_major_km"] = float(R["C_doppler"]["crlb_semi_axes_km"][0] / SIG_F * 1.0)
# drift test: linear drift of 0.01 ppm over the pass, unmodelled
drift = F0 * 1e-8 * (tt - tt[0]) / (tt[-1] - tt[0])
x_d = solve(y0 + drift, xt)
R["C_doppler"]["mc_over_crlb_north"] = R["C_doppler"]["mc_rms_north_km"] / R["C_doppler"]["crlb_north_km"]
R["C_doppler"]["mc_over_crlb_east"] = R["C_doppler"]["mc_rms_east_km"] / R["C_doppler"]["crlb_east_km"]
R["C_doppler"]["drift_0p01ppm_bias_km"] = float(math.hypot((x_d[0] - xt[0]) * KM_PER_DEG_LAT, (x_d[1] - xt[1]) * km_lon))

# ------------------------------------------------------------------ (C2) AIS burst Doppler: position check of a reporting ship
def crlb_subset(idx):
    Js = J[idx]
    cv = SIG_F**2 * np.linalg.inv(Js.T @ Js)
    cvk = S @ cv[:2, :2] @ S
    ev = np.linalg.eigvalsh(cvk)
    return [float(math.sqrt(ev[1])), float(math.sqrt(ev[0]))]
every7 = np.arange(0, len(tt), int(round(7.0 / STEP)))          # one burst per 7 s (both channels)
rng_b = np.random.default_rng(27)
arctic_keep = every7[rng_b.random(every7.size) < 0.688]          # Arctic single-message success (Ch 6)
R["C2_ais_check"] = {"bursts_all": int(every7.size), "crlb_all_bursts_km": crlb_subset(every7),
                     "bursts_arctic": int(arctic_keep.size), "crlb_arctic_km": crlb_subset(arctic_keep),
                     "bursts_natl_expected": float(every7.size * 0.0262),
                     "spoof_offset_km": 10.0,
                     "spoof_sigmas_arctic": 10.0 / crlb_subset(arctic_keep)[0]}

# ------------------------------------------------------------------ (D) TDOA / FDOA
SEP_KM = 100.0
v_mean = float(np.mean(np.linalg.norm(vs, axis=1)))
lag = SEP_KM / v_mean
kmid = len(tt) // 2
r_lead, v_lead = rs[kmid], vs[kmid]
r2_all, v2_all = u.propagate(np.array([tt[kmid] - lag]))
r_trail, v_trail = r2_all[0], v2_all[0]
SIG_T, SIG_FD = 50e-9, 100.0       # BARNES2017 error levels


def td_fd(lat, lon, f=F0):
    e = u.site_ecef(lat, lon)
    d1, d2 = r_lead - e, r_trail - e
    n1, n2 = np.linalg.norm(d1), np.linalg.norm(d2)
    tdoa = (n1 - n2) / C
    rr1, rr2 = d1 @ v_lead / n1, d2 @ v_trail / n2
    fdoa = -f / C * (rr1 - rr2)
    return np.array([tdoa, fdoa])


def jac2(lat, lon, f=F0):
    h = 1e-5
    a = (td_fd(lat + h, lon, f) - td_fd(lat - h, lon, f)) / (2 * h)
    b = (td_fd(lat, lon + h, f) - td_fd(lat, lon - h, f)) / (2 * h)
    return np.stack([a, b], 1)


def ellipse_km(lat, lon, st, sf, f=F0, which="both"):
    Jd = jac2(lat, lon, f)
    S2 = np.diag([KM_PER_DEG_LAT, KM_PER_DEG_LAT * math.cos(math.radians(lat))])
    if which == "both":
        W = np.diag([1 / st**2, 1 / sf**2])
        cv = np.linalg.inv(Jd.T @ W @ Jd)
    cvk = S2 @ cv @ S2
    ev = np.linalg.eigvalsh(cvk)
    return [float(math.sqrt(ev[1])), float(math.sqrt(ev[0]))], cvk


# emitter for the snapshot: 300 km cross-track from the cluster's sub-point
sub2 = np.array(u.subpoint(r_lead[None, :])).ravel()
EM2 = (sub2[0], sub2[1] + 300.0 / (KM_PER_DEG_LAT * math.cos(math.radians(sub2[0]))))
ax_both, cvk = ellipse_km(*EM2, SIG_T, SIG_FD)
ax_fd1, _ = ellipse_km(*EM2, SIG_T, 1.0)
ax_1ghz, _ = ellipse_km(*EM2, SIG_T, SIG_FD, f=1e9)
# Monte Carlo at sigma_fd = 1 Hz (well-conditioned snapshot), against its CRLB
y_true = td_fd(*EM2)
err2 = []
for _ in range(300):
    y = y_true + np.array([rng.normal(0, SIG_T), rng.normal(0, 1.0)])
    x = np.array(EM2, float)
    for _ in range(15):
        Jd = jac2(*x)
        x = x + np.linalg.solve(Jd, y - td_fd(*x))
    err2.append([(x[0] - EM2[0]) * KM_PER_DEG_LAT, (x[1] - EM2[1]) * KM_PER_DEG_LAT * math.cos(math.radians(EM2[0]))])
err2 = np.array(err2)
np.save(u.HERE / "ch08_tdoa_mc.npy", err2)
_, cvk1 = ellipse_km(*EM2, SIG_T, 1.0)

# multi-snapshot: TDOA and FDOA every 2 s while both satellites see the emitter (60 snapshots, 120 s)
def multi_crlb(st, sf, nsnap=60, use_fd=True, f=F0):
    global r_lead, v_lead, r_trail, v_trail
    keep = (r_lead, v_lead, r_trail, v_trail)
    info = np.zeros((2, 2))
    ks = range(kmid - nsnap // 2, kmid + nsnap // 2)
    for k in ks:
        r_lead, v_lead = rs[k], vs[k]
        rr2, vv2 = u.propagate(np.array([tt[k] - lag]))
        r_trail, v_trail = rr2[0], vv2[0]
        Jd = jac2(*EM2, f)
        W = np.diag([1 / st**2, (1 / sf**2) if use_fd else 0.0])
        info += Jd.T @ W @ Jd
    r_lead, v_lead, r_trail, v_trail = keep
    S2 = np.diag([KM_PER_DEG_LAT, KM_PER_DEG_LAT * math.cos(math.radians(EM2[0]))])
    cvk_ = S2 @ np.linalg.inv(info) @ S2
    ev = np.linalg.eigvalsh(cvk_)
    return [float(math.sqrt(ev[1])), float(math.sqrt(ev[0]))]
multi_both = multi_crlb(SIG_T, SIG_FD)
multi_tdoa = multi_crlb(SIG_T, SIG_FD, use_fd=False)
# TDOA gradient (problem 1): km of ground motion along the baseline per ns of TDOA, emitter under the midpoint
mid_lat, mid_lon = np.array(u.subpoint(((r_lead + r_trail) / 2)[None, :])).ravel()
g = jac2(mid_lat, mid_lon)[0]                    # s per degree
grad_along = np.hypot(g[0] / KM_PER_DEG_LAT, g[1] / (KM_PER_DEG_LAT * math.cos(math.radians(mid_lat))))
R["D_tdoa_fdoa"] = {
    "separation_km": SEP_KM, "lag_s": lag, "emitter": [float(EM2[0]), float(EM2[1])],
    "sigma_t_s": SIG_T, "sigma_fd_hz": SIG_FD,
    "crlb_axes_km": ax_both, "crlb_axes_km_fdoa_1hz": ax_fd1, "crlb_axes_km_1ghz": ax_1ghz,
    "mc_rms_km_fd1hz": float(np.sqrt(np.mean(np.sum(err2**2, 1)))),
    "crlb_rss_km_fd1hz": float(math.sqrt(np.trace(cvk1))),
    "multi60_both_axes_km": multi_both, "multi60_tdoa_only_axes_km": multi_tdoa,
    "tdoa_true_us": float(y_true[0] * 1e6), "fdoa_true_hz": float(y_true[1]),
    "tdoa_gradient_ns_per_km_under_mid": float(grad_along * 1e9),
    "p1_tdoa_resolution_for_1km_ns": float(grad_along * 1e9),
    "p2_fdoa_error_1ppm_hz": F0 * 1e-6,
    "range_rate_per_100hz_m_s": 100.0 * C * 1e3 / F0,
    "range_diff_per_km_m": float(grad_along * 1e9) * 1e-9 * C * 1e3,
    "range_diff_sigma_m": SIG_T * C * 1e3,
}
# ------------------------------------------------------------------ (D2) TDOA precision achievable on an AIS burst
_sps = 32
_bits = np.random.default_rng(3).integers(0, 2, 20000)
_tb = np.arange(-3, 3, 1 / _sps)
_sg = math.sqrt(math.log(2)) / (2 * math.pi * 0.4)
_g = np.exp(-_tb**2 / (2 * _sg**2)); _g = _g / _g.sum() * 0.5 * math.pi / _sps
_x = np.exp(1j * np.cumsum(np.convolve(np.repeat(2 * _bits - 1, _sps), _g, mode="same")))
_fs = 9600 * _sps
_P = np.abs(np.fft.fftshift(np.fft.fft(_x))) ** 2
_f = np.fft.fftshift(np.fft.fftfreq(_x.size, 1 / _fs))
beta = float(math.sqrt(np.sum(_f**2 * _P) / np.sum(_P)))      # RMS bandwidth, Hz
cn_db = 19.3                                                     # H1 horizon C/N in 25 kHz
EN0 = 10 ** (cn_db / 10) * 25e3 * (232 / 9600)                   # energy-to-noise-density over one burst
sig_t_burst = 1 / (2 * math.pi * beta * math.sqrt(2 * EN0))
R["D2_tdoa_precision"] = {"gmsk_rms_bandwidth_hz": beta, "E_over_N0_burst": EN0,
                          "sigma_t_one_receiver_s": sig_t_burst,
                          "sigma_tdoa_two_receivers_s": sig_t_burst * math.sqrt(2),
                          "ratio_to_50ns": sig_t_burst * math.sqrt(2) / 50e-9}
R["E_problems"] = {"p3_min_snr_10s_db": ed["dwell_10s"]["min_snr_db_pd0.9_pfa1e-6"],
                   "p4_revisit_s": revisit, "p4_tunings": n_tunes}

if __name__ == "__main__":
    out = json.dumps(R, indent=1, default=float)
    (u.HERE / "ch08_geoloc.json").write_text(out)
    print(out)

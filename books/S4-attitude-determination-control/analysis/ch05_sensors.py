#!/usr/bin/env python3
"""S4 Chapter 5 (Attitude sensors): every computed number in the chapter.

  WE5.1  star-tracker sun blinding over the year (closed form + orbit model)
  WE5.2  gyro Allan deviation: configured model, simulator-as-coded model and
         datasheet model; analytic curves and synthetic-data estimates
  WE5.3  six-head coarse sun sensor: error distribution of the simulator's
         difference-and-normalise sun vector (Monte Carlo)
  WE5.4  attitude-independent magnetometer bias estimation (scalar check)
  P5.x   end-of-chapter problem answers

Run: python3 ch05_sensors.py [--json out.json]   (about 20 s)
Seeded: numpy default_rng(505).
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

import ch05_env as E

DEG, ARCSEC = E.DEG, E.ARCSEC
OUT: dict = {}
rng = np.random.default_rng(505)


def rec(key, val, fmt="{:.4g}", unit=""):
    OUT[key] = val
    s = fmt.format(val) if not isinstance(val, str) else val
    print(f"  {key:<44s} {s} {unit}")


def head(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


# ─────────────────────────────────────────────────────────────── WE5.1
head("WE5.1 Star-tracker sun blinding (nadir attitude)")
st = {g["id"]: np.array(g["boresight"], float) for g in E.GEOM["star_trackers"]}
excl_cfg = float(E.GEOM["star_tracker_sun_exclusion_deg"])
excl_ds = 45.0           # MDA NST datasheet, standard baffle
days = np.arange(0, 366)
betas = np.array([E.env(d * 86400.0)["beta"] for d in days]) / DEG
d_lo, d_hi = int(days[np.argmax(betas)]), int(days[np.argmin(betas)])
rec("beta_min_abs_deg", float(-betas.max()), "{:.2f}", "deg (day %d)" % d_lo)
rec("beta_max_abs_deg", float(-betas.min()), "{:.2f}", "deg (day %d)" % d_hi)


def closed_frac(beta_deg, eps_deg):
    c = math.cos(eps_deg * DEG) / math.cos(beta_deg * DEG)
    return 0.0 if c >= 1 else 2 * math.acos(c) / (2 * math.pi)


def orbit_blind(day, eps, raan_off=0.0):
    ts = np.arange(0.0, E.PERIOD, 1.0) + day * 86400.0
    n = {k: 0 for k in st}
    mins = {k: 180.0 for k in st}
    for t in ts:
        if raan_off:
            r, v, h = E.orbit_state(t, raan0=E.RAAN0 + raan_off)
            sun = E.sun_eci(E.JD0 + t / 86400.0)
            pr = float(np.dot(r, sun))
            if pr < 0 and np.linalg.norm(r - pr * sun) < E.RE:
                continue
        else:
            e = E.env(t)
            if e["eclipse"]:
                continue
            r, v, sun = e["r"], e["v"], e["sun"]
        C = E.nadir_dcm(r, v)
        sb = C @ sun
        for k, b in st.items():
            a = math.degrees(math.acos(np.clip(np.dot(sb, b), -1, 1)))
            mins[k] = min(mins[k], a)
            if a < eps:
                n[k] += 1
    return {k: n[k] / len(ts) for k in st}, mins


for lbl, day in (("lo", d_lo), ("hi", d_hi)):
    b = -betas[day]
    for eps in (excl_cfg, excl_ds):
        fr, mins = orbit_blind(day, eps)
        rec(f"ST1_blind_frac_beta{lbl}_{int(eps)}", fr["st1"] * 100, "{:.1f}", "% (orbit model)")
        rec(f"ST1_blind_frac_beta{lbl}_{int(eps)}_closed",
            closed_frac(b, eps) * 100, "{:.1f}", "% (closed form)")
        rec(f"ST2_blind_frac_beta{lbl}_{int(eps)}", fr["st2"] * 100, "{:.1f}", "%")
    rec(f"ST1_min_sun_angle_beta{lbl}", mins["st1"], "{:.1f}", "deg")
    rec(f"ST2_min_sun_angle_beta{lbl}", mins["st2"], "{:.1f}", "deg")
    rec(f"ST1_blind_minutes_beta{lbl}_45",
        closed_frac(b, 45.0) * E.PERIOD / 60, "{:.1f}", "min per orbit")
# Earth limb clearance of ST2 in nadir pointing
rho = math.degrees(math.asin(E.RE / E.R_ORB))
rec("earth_angular_radius_deg", rho, "{:.1f}", "deg")
rec("ST2_limb_clearance_deg", 180.0 - 45.0 - rho, "{:.1f}", "deg")

# ─────────────────────────────────────────────────────────────── WE5.2
head("WE5.2 Gyro Allan deviation")
g = E.AOCS["sensors"]["gyro"]
N_cfg = g["arw_dps_rtsec"]                     # deg/sqrt(s)
tau_b = g["bias_tau_s"]
sig_b = g["bias_ss_dps"]                       # deg/s
floor = g["noise_dps"]
N_ds = 0.06 / 60.0                             # 0.06 deg/sqrt(h) -> deg/sqrt(s)
B_ds = 0.8 / 3600.0                            # deg/s bias instability (datasheet)
rec("ARW_cfg_deg_rth", N_cfg * 60, "{:.3f}", "deg/sqrt(h)")
rec("ARW_ds_deg_rth", N_ds * 60, "{:.3f}", "deg/sqrt(h)")
rec("bias_ss_cfg_deg_h", sig_b * 3600, "{:.3f}", "deg/h")
rec("RRW_equiv_cfg", sig_b * math.sqrt(2 / tau_b), "{:.3e}", "deg/s/sqrt(s)")
dt = 1.0
N_sim = N_cfg / math.sqrt(dt) * math.sqrt(dt) + floor * math.sqrt(dt)
rec("ARW_sim_effective_1Hz", N_sim, "{:.4f}", "deg/sqrt(s) (ARW/sqrt(dt)+floor, dt=1 s)")
rec("ARW_sim_over_cfg_ratio", N_sim / N_cfg, "{:.2f}", "")


def avar_white(N, T):
    return N ** 2 / T


def avar_gm(sig, tc, T):
    x = T / tc
    return (2 * sig ** 2 * tc / T) * (1 - (1 / (2 * x)) * (3 - 4 * np.exp(-x) + np.exp(-2 * x)))


# Configured bias: first-order Gauss-Markov. Its Allan deviation has no flat
# floor: it peaks at 0.617 sigma near T = 1.90 tau and then falls as T^-1/2.
Ts = np.logspace(0, 5.0, 500)
gm1 = np.sqrt(avar_gm(1.0, 1.0, Ts))           # unit sigma, unit tau (T in tau units)
pk = float(gm1.max())
rec("GM_peak_adev_per_sigma", pk, "{:.3f}", "(unit-sigma GM, analytic)")
rec("GM_peak_T_over_tau", float(Ts[np.argmax(gm1)]), "{:.2f}", "")
gm_peak_cfg = pk * sig_b
rec("GM_peak_adev_cfg_deg_h", gm_peak_cfg * 3600, "{:.3f}", "deg/h")
rec("GM_peak_T_cfg_s", float(Ts[np.argmax(gm1)]) * tau_b, "{:.0f}", "s")
rec("B_equiv_cfg_deg_h", gm_peak_cfg / 0.664 * 3600, "{:.3f}", "deg/h (peak read as a floor)")
rec("B_ratio_ds_over_cfg", B_ds / (gm_peak_cfg / 0.664), "{:.1f}", "")
T_peak = float(Ts[np.argmax(gm1)]) * tau_b
rec("ARW_term_at_GM_peak_deg_h", N_cfg / math.sqrt(T_peak) * 3600, "{:.3f}", "deg/h")
# Datasheet: ARW plus a flicker (bias-instability) floor 0.664 B.
fl_ds = 0.664 * B_ds
rec("adev_floor_ds_deg_h", fl_ds * 3600, "{:.3f}", "deg/h (0.664 x 0.8)")
T_cross = (N_ds / fl_ds) ** 2
rec("T_ARW_meets_floor_ds_s", T_cross, "{:.0f}", "s")
# flicker synthesised as a sum of Gauss-Markov terms with log-spaced tau
taus_fl = np.array([3.0, 30.0, 300.0, 3000.0, 30000.0])


def adev_models(T):
    cfg = np.sqrt(avar_white(N_cfg, T) + avar_gm(sig_b, tau_b, T))
    sim = np.sqrt(avar_white(N_sim, T) + avar_gm(sig_b, tau_b, T))
    ds = np.sqrt(avar_white(N_ds, T) + fl_ds ** 2)
    return cfg, sim, ds


cfg, sim, ds = adev_models(Ts)
# sigma of each flicker component so the sum's plateau equals the floor
plateau = np.sqrt(sum(avar_gm(1.0, tf, 1000.0) for tf in taus_fl))
sig_fl = fl_ds / plateau
rec("flicker_component_sigma_deg_h", sig_fl * 3600, "{:.3f}", "deg/h each (5 terms)")
for T0 in (100.0, 1000.0, 10000.0):
    rec(f"adev_ds_an_T{int(T0)}_deg_h", float(np.sqrt(avar_white(N_ds, T0) + fl_ds ** 2) * 3600), "{:.3f}", "deg/h")
    rec(f"adev_cfg_an_T{int(T0)}_deg_h", float(np.sqrt(avar_white(N_cfg, T0) + avar_gm(sig_b, tau_b, T0)) * 3600), "{:.3f}", "deg/h")


def gm_series(sig, tc, n):
    a = math.exp(-dt / tc)
    e = rng.normal(0, sig * math.sqrt(1 - a * a), n)
    b = np.empty(n)
    b[0] = rng.normal(0, sig)
    for k in range(1, n):
        b[k] = a * b[k - 1] + e[k]
    return b


def synth(N, n, fl=0.0, gms=()):
    y = rng.normal(0, N / math.sqrt(dt) + fl, n)
    for sig, tc in gms:
        y = y + gm_series(sig, tc, n)
    return y


def oadev(y, m_list):
    th = np.concatenate([[0.0], np.cumsum(y) * dt])
    out = []
    for m in m_list:
        d = th[2 * m:] - 2 * th[m:-m] + th[:-2 * m]
        out.append(math.sqrt(np.mean(d ** 2) / (2 * (m * dt) ** 2)))
    return np.array(out)


nS = 400_000
m_list = np.unique(np.logspace(0, 4.6, 60).astype(int))
y_cfg = synth(N_cfg, nS, gms=[(sig_b, tau_b)])
y_sim = synth(N_cfg, nS, fl=floor, gms=[(sig_b, tau_b)])
y_ds = synth(N_ds, nS, gms=[(sig_fl, tf) for tf in taus_fl])
ad_cfg, ad_sim, ad_ds = (oadev(y, m_list) for y in (y_cfg, y_sim, y_ds))
OUT["allan_T"] = (m_list * dt).tolist()
OUT["allan_cfg_syn"], OUT["allan_sim_syn"], OUT["allan_ds_syn"] = (
    ad_cfg.tolist(), ad_sim.tolist(), ad_ds.tolist())
OUT["allan_T_an"] = Ts.tolist()
OUT["allan_cfg_an"], OUT["allan_sim_an"], OUT["allan_ds_an"] = (
    cfg.tolist(), sim.tolist(), ds.tolist())
sel = (m_list >= 1) & (m_list <= 10)
N_read = float(np.mean(ad_cfg[sel] * np.sqrt(m_list[sel] * dt)))
rec("ARW_read_from_synth_cfg", N_read, "{:.5f}", "deg/sqrt(s)")
rec("ARW_read_error_pct", (N_read / N_cfg - 1) * 100, "{:.1f}", "% (check: < 5 %)")
N_read_sim = float(np.mean(ad_sim[sel] * np.sqrt(m_list[sel] * dt)))
rec("ARW_read_from_synth_sim", N_read_sim, "{:.5f}", "deg/sqrt(s)")
sel2 = (m_list >= 300) & (m_list <= 30000)
rec("adev_ds_synth_plateau_deg_h", float(np.min(ad_ds[sel2]) * 3600), "{:.3f}", "deg/h (min over 300-30000 s)")
rec("adev_ds_synth_plateau_err_pct", float((np.min(ad_ds[sel2]) / fl_ds - 1) * 100), "{:.1f}", "%")
i_pk = int(np.argmin(np.abs(m_list - T_peak)))
rec("adev_cfg_synth_at_T_peak_deg_h", float(ad_cfg[i_pk] * 3600), "{:.3f}", f"deg/h at T = {m_list[i_pk]} s")
rec("adev_cfg_an_at_T_peak_deg_h", float(np.sqrt(avar_white(N_cfg, m_list[i_pk]) + avar_gm(sig_b, tau_b, m_list[i_pk])) * 3600), "{:.3f}", "deg/h")

# ─────────────────────────────────────────────────────────────── WE5.3
head("WE5.3 Six-head CSS sun vector (simulator model)")
nmc = 200_000
s = rng.normal(size=(nmc, 3))
s /= np.linalg.norm(s, axis=1)[:, None]
sig_h = 0.02
normals = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
cosang = s @ normals.T
heads = np.maximum(0.0, np.maximum(0.0, cosang) + rng.normal(0, sig_h, cosang.shape))
v = np.stack([heads[:, 0] - heads[:, 1], heads[:, 2] - heads[:, 3], heads[:, 4] - heads[:, 5]], 1)
mag = np.linalg.norm(v, axis=1)
vh = v / mag[:, None]
err = np.degrees(np.arccos(np.clip(np.sum(vh * s, 1), -1, 1)))
rec("css_err_median_deg", float(np.median(err)), "{:.2f}", "deg")
rec("css_err_rms_deg", float(np.sqrt(np.mean(err ** 2))), "{:.2f}", "deg")
rec("css_err_p95_deg", float(np.percentile(err, 95)), "{:.2f}", "deg")
rec("css_err_p997_deg", float(np.percentile(err, 99.73)), "{:.2f}", "deg")
rec("css_err_per_axis_sigma_deg", float(np.sqrt(np.mean(err ** 2) / 2)), "{:.2f}", "deg (filter assumes 2.0)")
lit = np.sum(cosang > 3 * sig_h, 1)
rec("css_frac_fewer_than_2_lit_3sig", float(np.mean(lit < 2) * 100), "{:.2f}", "% of sky")
rec("css_frac_3_lit", float(np.mean(lit == 3) * 100), "{:.1f}", "% of sky")
# noise-only analytic: perpendicular component noise per axis = sqrt(2)*sigma (lit-dark pair)
rec("css_analytic_axis_sigma_deg", math.degrees(math.sqrt(2) * sig_h), "{:.2f}",
    "deg (lit head + dark head noise, ignoring clipping)")
# bias of the dark head: mean of max(0, N(0, s)) = s/sqrt(2 pi)
rec("dark_head_mean_reading", sig_h / math.sqrt(2 * math.pi), "{:.4f}", "(fraction of full scale)")
cbin = np.linspace(0, 1, 11)
OUT["css_err_samples"] = err[:20000].tolist()
OUT["css_dirs"] = s[:20000].tolist()
# face-normal case (sun on +X): worst geometric bias
s1 = np.array([1.0, 0, 0])
h1 = np.maximum(0.0, np.maximum(0.0, normals @ s1) + rng.normal(0, sig_h, (50000, 6)))
v1 = np.stack([h1[:, 0] - h1[:, 1], h1[:, 2] - h1[:, 3], h1[:, 4] - h1[:, 5]], 1)
v1 /= np.linalg.norm(v1, axis=1)[:, None]
e1 = np.degrees(np.arccos(np.clip(v1 @ s1, -1, 1)))
rec("css_err_rms_face_normal_deg", float(np.sqrt(np.mean(e1 ** 2))), "{:.2f}", "deg")
s2 = np.ones(3) / math.sqrt(3)
h2 = np.maximum(0.0, np.maximum(0.0, normals @ s2) + rng.normal(0, sig_h, (50000, 6)))
v2 = np.stack([h2[:, 0] - h2[:, 1], h2[:, 2] - h2[:, 3], h2[:, 4] - h2[:, 5]], 1)
v2 /= np.linalg.norm(v2, axis=1)[:, None]
e2 = np.degrees(np.arccos(np.clip(v2 @ s2, -1, 1)))
rec("css_err_rms_cube_diagonal_deg", float(np.sqrt(np.mean(e2 ** 2))), "{:.2f}", "deg")

# ─────────────────────────────────────────────────────────────── WE5.4
head("WE5.4 Magnetometer bias from the scalar (attitude-independent) check")
b_true = np.array([300.0, -200.0, 150.0])     # nT, ASSUMPTION
sig_m = 50.0                                   # nT, AOCSState.mag_noise


def mag_series(case, dur, step=10.0):
    ts = np.arange(0.0, dur, step)
    Bm, Br = [], []
    w = np.array([0.6, -0.5, 0.62]); w = w / np.linalg.norm(w) * 1.0 * DEG
    for t in ts:
        e = E.env(t)
        if case == "tumble":
            ang = np.linalg.norm(w) * t
            ax = w / np.linalg.norm(w)
            q = np.concatenate([ax * math.sin(ang / 2), [math.cos(ang / 2)]])
            C = E.att.quat_to_dcm(q)
        else:
            C = E.nadir_dcm(e["r"], e["v"])
        Bb = C @ e["B"] * 1e9
        Br.append(np.linalg.norm(e["B"]) * 1e9)
        Bm.append(Bb + b_true + rng.normal(0, sig_m, 3))
    return np.array(Bm), np.array(Br), ts


def solve_bias(Bm, Br):
    # linear first guess: |Bm|^2 - |Br|^2 = 2 Bm.b - |b|^2 ; centre to remove |b|^2
    z = np.sum(Bm ** 2, 1) - Br ** 2
    A = np.hstack([2 * Bm, -np.ones((len(z), 1))])
    x, *_ = np.linalg.lstsq(A, z, rcond=None)
    b = x[:3]
    for _ in range(10):                         # Gauss-Newton on the exact residual
        d = Bm - b
        res = np.sum(d ** 2, 1) - Br ** 2
        J = -2 * d
        sig_res = 2 * Br * sig_m                # 1-sigma of the scalar residual
        W = 1 / sig_res ** 2
        JTW = J.T * W
        db = np.linalg.solve(JTW @ J, -JTW @ res)
        b = b + db
    P = np.linalg.inv(JTW @ J)
    return b, np.sqrt(np.diag(P))


for case, dur in (("nadir_1orbit", E.PERIOD), ("nadir_1day", 86400.0),
                  ("tumble_1orbit", E.PERIOD)):
    Bm, Br, ts = mag_series("tumble" if case.startswith("tumble") else "nadir", dur)
    b, sb = solve_bias(Bm, Br)
    zsc = (b - b_true) / sb
    rec(f"magcal_{case}_bias", "[" + ", ".join(f"{x:.0f}" for x in b) + "] nT")
    rec(f"magcal_{case}_sigma", "[" + ", ".join(f"{x:.0f}" for x in sb) + "] nT")
    rec(f"magcal_{case}_maxz", float(np.max(np.abs(zsc))), "{:.2f}", "sigma (check < 3)")
    OUT[f"magcal_{case}_b"] = b.tolist()
    OUT[f"magcal_{case}_s"] = sb.tolist()
    if case == "nadir_1orbit":
        rec("nadir_By_rms_nT", float(np.sqrt(np.mean((Bm[:, 1] - b_true[1]) ** 2))), "{:.0f}", "nT")
        rec("nadir_Bx_rms_nT", float(np.sqrt(np.mean((Bm[:, 0] - b_true[0]) ** 2))), "{:.0f}", "nT")
        rec("nadir_Bz_rms_nT", float(np.sqrt(np.mean((Bm[:, 2] - b_true[2]) ** 2))), "{:.0f}", "nT")

# ─────────────────────────────────────────────────────────────── problems
head("Problem answers")
# P1: datasheet 0.05 deg 3-sigma -> 1-sigma
rec("P1_1sigma_total_arcsec", 0.05 / 3 * 3600, "{:.0f}", "arcsec")
rec("P1_per_axis_if_3axis_arcsec", 0.05 / 3 * 3600 / math.sqrt(3), "{:.1f}", "arcsec")
rec("P1_per_axis_if_2axis_arcsec", 0.05 / 3 * 3600 / math.sqrt(2), "{:.1f}", "arcsec")
# P2: boom length for 0.01 A m^2 to give < 50 nT
m_in, Bmax = 0.01, 50e-9
rec("P2_r_axial_m", (2e-7 * m_in / Bmax) ** (1 / 3), "{:.3f}", "m (on the dipole axis)")
rec("P2_r_equatorial_m", (1e-7 * m_in / Bmax) ** (1 / 3), "{:.3f}", "m (in the equatorial plane)")
m_res = float(np.linalg.norm(E.AOCS["disturbances"]["residual_dipole_am2"]))
rec("P2_field_of_EOSAT1_residual_at_0p3m_axial_nT", 2e-7 * m_res / 0.3 ** 3 * 1e9, "{:.0f}", "nT")
# P3: 13:30 LTAN
raan_shift = (13.5 - 10.0) * 15.0 * DEG
b1330 = []
for d in range(366):
    t = d * 86400.0
    r, v, h = E.orbit_state(t, raan0=E.RAAN0 + raan_shift)
    b1330.append(math.degrees(math.asin(float(np.dot(E.sun_eci(E.JD0 + d), h)))))
b1330 = np.array(b1330)
rec("P3_beta_1330_min_deg", float(b1330.min()), "{:.1f}", "deg")
rec("P3_beta_1330_max_deg", float(b1330.max()), "{:.1f}", "deg")
bmin_abs = float(np.min(np.abs(b1330)))
rec("P3_ST1_blind_frac_at_min_beta_45", closed_frac(bmin_abs, 45.0) * 100, "{:.1f}", "%")
bmax_abs = float(np.max(np.abs(b1330)))
rec("P3_ST1_blind_frac_at_max_beta_45", closed_frac(bmax_abs, 45.0) * 100, "{:.1f}", "%")
d1330 = int(np.argmax(b1330))
fr1330, mn1330 = orbit_blind(d1330, 45.0, raan_off=raan_shift)
rec("P3_ST2_blind_frac_1330_maxbeta_45", fr1330["st2"] * 100, "{:.1f}", "%")
rec("P3_ST2_min_sun_1330_maxbeta", mn1330["st2"], "{:.1f}", "deg")
rec("P3_ST1_blind_frac_1330_maxbeta_45_orbit", fr1330["st1"] * 100, "{:.1f}", "%")
# P4: temperature coefficient
tc = g["tempco_dps_per_k"]
rec("P4_bias_shift_30K_deg_h", tc * 30 * 3600, "{:.3f}", "deg/h")
rec("P4_ratio_to_cfg_GM_peak", tc * 30 / gm_peak_cfg, "{:.1f}", "x configured GM peak")
rec("P4_ratio_to_ds_floor", tc * 30 / fl_ds, "{:.2f}", "x datasheet floor")
# P5: albedo on a nadir head (sun horizontal)
a_alb = 0.30                                    # ASSUMPTION Earth albedo
F_view = (E.RE / E.R_ORB) ** 2
lit_frac = 0.25                                 # ASSUMPTION lit share of the disc at terminator
f = a_alb * F_view * lit_frac
rec("P5_view_factor_nadir_plate", F_view, "{:.3f}", "")
rec("P5_albedo_over_direct", f, "{:.3f}", "")
rec("P5_error_deg", math.degrees(math.atan(f)), "{:.1f}", "deg")
rec("P5_subsolar_albedo_over_direct", a_alb * F_view, "{:.3f}", "")
rec("P5_subsolar_error_deg", math.degrees(math.atan(a_alb * F_view)), "{:.1f}", "deg (Sun horizontal, whole view sunlit)")
rec("rod_field_0p3m_axial_uT", 2e-7 * E.AOCS["magnetorquers"]["max_dipole_am2"] / 0.3 ** 3 * 1e6, "{:.1f}", "uT")
# P7: coarse knowledge from CSS + magnetometer (TRIAD, field first, 90 deg apart)
for Bt, lbl in ((24.7e-6, "Bmin"), (49.5e-6, "Bmax")):
    rec(f"P7_mag_dir_noise_{lbl}_deg", math.degrees(50e-9 / Bt), "{:.3f}", "deg per axis")
sig_css_axis = float(np.sqrt(np.mean(err ** 2) / 2))
rec("P7_about_field_deg", sig_css_axis, "{:.2f}", "deg (CSS per-axis error, sin 90 = 1)")
rec("P7_rss_Bmin_deg", math.sqrt(sig_css_axis ** 2 + 2 * math.degrees(50e-9 / 24.7e-6) ** 2), "{:.2f}", "deg")
# P6: separation tumble against gyro range
rec("P6_tumble_over_range_pct", 14.0 / g["max_rate_dps"] * 100, "{:.1f}", "%")
# P8: GPS position error -> reference-direction errors
rec("P8_nadir_dir_err_arcsec_10m", 10.0 / E.R_ORB / ARCSEC, "{:.2f}", "arcsec")
rec("P8_along_track_m_per_ms", math.sqrt(E.MU / E.R_ORB) * 1e-3, "{:.2f}", "m per ms")
# field direction error from a 10 km position error, dipole: |dB/B| ~ 3 dr/r
rec("P8_field_dir_err_deg_10km", math.degrees(1.5 * 10e3 / E.R_ORB), "{:.3f}",
    "deg (dipole gradient bound 1.5 dr/r)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.json:
        with open(a.json, "w") as f:
            json.dump(OUT, f)

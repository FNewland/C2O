#!/usr/bin/env python3
"""S4 Chapter 8 (MEKF): every computed number in the chapter.

  WE8.1  steady-state knowledge: continuous-time closed form, discrete
         Riccati (scipy DARE) and the simulator's MEKF6 iterated, NOMINAL
         (1 Hz) and FINE (4 fixes per tick); plus a run of the full AOCS model
  WE8.2  coast without a tracker: covariance growth over the longest
         eclipse (35.2 min) and the ST1 blinding arc (E4), configured and
         datasheet gyro
  WE8.3  50-run Monte Carlo NEES of MEKF6 against an independent truth model
         for three cases (matched, simulator-as-coded, as-coded without the
         gyro noise floor)
  WE8.4  innovation gate: Mahalanobis distance of a 45 deg wild fix
  P8.x   problem answers
Run: python3 ch08_mekf.py [--json out.json] [--runs 50]   (about 2 min)
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np
from scipy.linalg import solve_discrete_are
from scipy.stats import chi2

import ch05_env as E
import ch06_simrun as S
from smo_common import attitude as att
from smo_simulator.models.aocs_estimator import MEKF6

DEG, ARCSEC = E.DEG, E.ARCSEC
OUT: dict = {}
ap = argparse.ArgumentParser()
ap.add_argument("--json")
ap.add_argument("--runs", type=int, default=50)
ARGS = ap.parse_args()


def rec(key, val, fmt="{:.4g}", unit=""):
    OUT[key] = val
    s = fmt.format(val) if not isinstance(val, str) else val
    print(f"  {key:<48s} {s} {unit}")


def head(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


g = E.AOCS["sensors"]["gyro"]
sc = E.AOCS["sensors"]["star_tracker"]
sv = g["arw_dps_rtsec"] * DEG                       # rad/sqrt(s)
tau_b = g["bias_tau_s"]
sb = g["bias_ss_dps"] * DEG
su = sb * math.sqrt(2 / tau_b)                      # rad/s/sqrt(s), RRW equivalent
nea_c, nea_r = sc["nea_cross_arcsec"] * ARCSEC, sc["nea_roll_arcsec"] * ARCSEC
bias_R = math.sqrt(sc["lf_bias_arcsec"] ** 2 + sc["misalign_arcsec"] ** 2) * ARCSEC
floor = g["noise_dps"] * DEG
n_orb = math.sqrt(E.MU / E.R_ORB ** 3)
rec("sigma_v_rad_rts", sv, "{:.3e}", "rad/sqrt(s)")
rec("sigma_u_rad_s_rts", su, "{:.3e}", "rad/s/sqrt(s)")
rec("Q_cross_over_arw_ratio", (2 * sb ** 2 / tau_b) * 1.0 / (2 * sv ** 2), "{:.1e}", "(omitted Q_theta-b term relative to ARW term, h = 1 s)")
rec("R_bias_arcsec", bias_R / ARCSEC, "{:.2f}", "arcsec (sqrt(3^2+15^2))")

# ─────────────────────────────────────────────────────────────── WE8.1
head("WE8.1 Steady-state knowledge")


def closed_form(sig_meas, dt):
    r = sig_meas ** 2 * dt
    return math.sqrt(math.sqrt(r) * math.sqrt(sv ** 2 + 2 * su * math.sqrt(r)))


def dare_axis(sig_meas, dt=1.0):
    a = math.exp(-dt / tau_b)
    Phi = np.array([[1.0, -dt], [0.0, a]])
    Q = np.diag([sv ** 2 * dt, 2 * sb ** 2 / tau_b * dt])
    H = np.array([[1.0, 0.0]])
    R = np.array([[sig_meas ** 2]])
    Pm = solve_discrete_are(Phi.T, H.T, Q, R)        # prior (before update)
    K = Pm @ H.T / (H @ Pm @ H.T + R)
    Pp = (np.eye(2) - K @ H) @ Pm
    return math.sqrt(Pm[0, 0]), math.sqrt(Pp[0, 0])


def mekf_iter(n_avg, steps=6000):
    f = MEKF6(arw_dps_rthz=g["arw_dps_rtsec"], bias_tau_s=tau_b, bias_ss_dps=g["bias_ss_dps"],
              st_nea_cross_arcsec=sc["nea_cross_arcsec"], st_nea_roll_arcsec=sc["nea_roll_arcsec"],
              st_bias_arcsec=bias_R / ARCSEC)
    f.init_from_quat([0, 0, 0, 1.0], 0.01 * DEG)
    w = np.array([0.0, -n_orb, 0.0])
    for _ in range(steps):
        f.P = f.P  # noqa
        # covariance-only update (zero innovation): measurement equals prediction
        f.update_st(f.q.copy(), n_avg=n_avg)
        f.propagate(w, 1.0)
    return f


for mode, n_avg in (("NOMINAL", 1), ("FINE", 4)):
    sig_c = math.sqrt(nea_c ** 2 / n_avg + bias_R ** 2)
    sig_r = math.sqrt(nea_r ** 2 / n_avg + bias_R ** 2)
    cf_c, cf_r = closed_form(sig_c, 1.0), closed_form(sig_r, 1.0)
    (dm_c, dp_c), (dm_r, dp_r) = dare_axis(sig_c), dare_axis(sig_r)
    f = mekf_iter(n_avg)
    sd = np.sqrt(np.diag(f.P[:3, :3]))
    rec(f"{mode}_meas_sigma_cross_arcsec", sig_c / ARCSEC, "{:.2f}", "arcsec per fix")
    rec(f"{mode}_meas_sigma_roll_arcsec", sig_r / ARCSEC, "{:.2f}", "arcsec per fix")
    rec(f"{mode}_closed_cross_arcsec", cf_c / ARCSEC, "{:.2f}", "arcsec (continuous limit)")
    rec(f"{mode}_closed_roll_arcsec", cf_r / ARCSEC, "{:.2f}", "arcsec")
    rec(f"{mode}_dare_post_cross_arcsec", dp_c / ARCSEC, "{:.2f}", "arcsec (after update)")
    rec(f"{mode}_dare_prior_cross_arcsec", dm_c / ARCSEC, "{:.2f}", "arcsec (before update)")
    rec(f"{mode}_dare_post_roll_arcsec", dp_r / ARCSEC, "{:.2f}", "arcsec")
    rec(f"{mode}_mekf6_post_sigma_xyz_arcsec", "[" + ", ".join(f"{x/ARCSEC:.2f}" for x in sd) + "]")
    k3 = f.knowledge_3sigma_deg()
    rec(f"{mode}_mekf6_knowledge_3sig_deg", k3, "{:.4f}", "deg (3 sqrt(trace P_att), after propagate)")
    k3_dare = 3 * math.sqrt(2 * dm_c ** 2 + dm_r ** 2) / DEG
    rec(f"{mode}_dare_knowledge_3sig_deg", k3_dare, "{:.4f}", "deg (prior, same definition)")
    rec(f"{mode}_bias_sigma_deg_h", math.sqrt(f.P[3, 3]) / DEG * 3600, "{:.4f}", "deg/h (steady-state bias knowledge)")
    OUT[f"{mode}_P_ss"] = f.P.tolist()

# full AOCS model, NOMINAL, one orbit after settling
m = S.make_model(seed=81)
t0, p = S.settle_nominal(m, n=1500)
log = []
for k in range(int(E.PERIOD)):
    m.tick(1.0, S.orbit_ns(t0 + k), p)
    s = m._state
    e = 2 * att.quat_mult(att.quat_conj(m._ekf.q), np.array(s.q_true))[:3]
    log.append([k, *e, *np.sqrt(np.diag(m._ekf.P[:3, :3])), s.knowledge_err_3sig_deg, s.mode,
                int(s.est_source & 1)])
L = np.array(log)
err = np.linalg.norm(L[:, 1:4], axis=1)
rec("sim_knowledge_3sig_median_deg", float(np.median(L[:, 7])), "{:.4f}", "deg (reported, full model)")
rec("sim_actual_err_rms_deg", float(np.sqrt(np.mean(err ** 2)) / DEG), "{:.4f}", "deg (|q_est vs q_true|)")
rec("sim_actual_err_p997_deg", float(np.percentile(err, 99.73) / DEG), "{:.4f}", "deg")
rec("sim_axis_err_mean_arcsec", "[" + ", ".join(f"{x/ARCSEC:.1f}" for x in L[:, 1:4].mean(0)) + "]")
rec("sim_axis_err_std_arcsec", "[" + ", ".join(f"{x/ARCSEC:.1f}" for x in L[:, 1:4].std(0)) + "]")
rec("sim_frac_outside_3sig_pct",
    float(np.mean(np.abs(L[:, 1:4]) > 3 * L[:, 4:7]) * 100), "{:.1f}", "% of axis samples")
rec("sim_st_aiding_frac_pct", float(L[:, 9].mean() * 100), "{:.1f}", "% of ticks")
mis1 = np.array([1.0, -0.7, 0.4]) * sc["misalign_arcsec"]
Pn = np.array(OUT["NOMINAL_P_ss"])
rec("k3_with_consider_floor_deg", 3 * math.sqrt(np.trace(Pn[:3, :3]) + 3 * bias_R ** 2) / DEG, "{:.4f}",
    "deg (filter P plus 15.3 arcsec per axis not averaged)")
rec("st1_misalign_vector_norm_arcsec", float(np.linalg.norm(mis1)), "{:.1f}", "arcsec (aocs_basic._st_misalign_vec[0])")
OUT["sim_log"] = L.tolist()

# ─────────────────────────────────────────────────────────────── WE8.2
head("WE8.2 Coast without a tracker")
P0 = np.array(OUT["NOMINAL_P_ss"])


def coast(P0, dur, sig_b=sb, arw=sv, dt=1.0):
    f = MEKF6(arw_dps_rthz=arw / DEG, bias_tau_s=tau_b, bias_ss_dps=sig_b / DEG)
    f.initialised = True
    f.P = P0.copy()
    w = np.array([0.0, -n_orb, 0.0])
    ks = []
    for _ in range(int(dur / dt)):
        f.propagate(w, dt)
        ks.append(f.knowledge_3sigma_deg())
    return np.array(ks)


T_ecl = 35.2 * 60
T_blind = 21.5 * 60
k_cfg = coast(P0, T_ecl)
rec("coast_k3_start_deg", float(3 * math.sqrt(np.trace(P0[:3, :3])) / DEG), "{:.4f}", "deg")
rec("coast_k3_300s_deg", float(k_cfg[299]), "{:.4f}", "deg (test: > 3x start)")
rec("coast_ratio_300s", float(k_cfg[299] / (3 * math.sqrt(np.trace(P0[:3, :3])) / DEG)), "{:.1f}", "")
rec("coast_k3_blind_21p5min_deg", float(k_cfg[int(T_blind) - 1]), "{:.3f}", "deg")
rec("coast_k3_ecl_35p2min_deg", float(k_cfg[-1]), "{:.3f}", "deg")
# closed form per axis: p(t) = p0 + 2 p0_tb (-t) + pb t^2 + sv^2 t + su^2 t^3 / 3
t = T_ecl
p0, pb = P0[0, 0], P0[3, 3]
pxb = P0[0, 3]
pt = p0 - 2 * pxb * t + pb * t ** 2 + sv ** 2 * t + su ** 2 * t ** 3 / 3
rec("coast_rw_axis_sigma_deg", math.sqrt(pt) / DEG, "{:.4f}", "deg per axis (random-walk bias bound)")
rec("coast_rw_k3_deg", 3 * math.sqrt(3 * pt) / DEG, "{:.3f}", "deg (3 axes, random-walk bound)")
# Gauss-Markov bias, exact moments: delta_theta(t) = delta_theta0 - int_0^t delta_b
ex = math.exp(-t / tau_b)
g1 = tau_b * (1 - ex)
v_int = pb * g1 ** 2 + sb ** 2 * (2 * tau_b ** 2 * (t / tau_b - 1 + ex) - g1 ** 2)
pt_gm = p0 - 2 * pxb * g1 + v_int + sv ** 2 * t
rec("coast_closedGM_axis_sigma_deg", math.sqrt(pt_gm) / DEG, "{:.4f}", "deg per axis (cross axis P0)")
P0r = P0[2, 2]
pt_gm_r = P0r - 2 * P0[2, 5] * g1 + P0[5, 5] * g1 ** 2 + sb ** 2 * (2 * tau_b ** 2 * (t / tau_b - 1 + ex) - g1 ** 2) + sv ** 2 * t
pt_gm_y = P0[1, 1] - 2 * P0[1, 4] * g1 + P0[4, 4] * g1 ** 2 + sb ** 2 * (2 * tau_b ** 2 * (t / tau_b - 1 + ex) - g1 ** 2) + sv ** 2 * t
rec("coast_closedGM_k3_deg", 3 * math.sqrt(pt_gm + pt_gm_y + pt_gm_r) / DEG, "{:.3f}", "deg (3 axes, compare MEKF6)")
rec("coast_terms_arw_deg", math.sqrt(sv ** 2 * t) / DEG, "{:.4f}", "deg (ARW term)")
rec("coast_terms_rrw_deg", math.sqrt(su ** 2 * t ** 3 / 3) / DEG, "{:.4f}", "deg (bias walk term)")
rec("coast_terms_bias0_deg", math.sqrt(pb) * t / DEG, "{:.4f}", "deg (initial bias knowledge x t)")
# datasheet gyro (E5): bias sigma 0.8 deg/h as a Gauss-Markov term, same tau [ASSUMPTION]
sb_ds = 0.8 / 3600 * DEG
P0d = P0.copy()
k_ds = coast(P0d, T_ecl, sig_b=sb_ds)
rec("coast_k3_ecl_datasheet_deg", float(k_ds[-1]), "{:.3f}", "deg (bias 0.8 deg/h GM, tau 1800 s)")
rec("coast_k3_blind_datasheet_deg", float(k_ds[int(T_blind) - 1]), "{:.3f}", "deg")
# with the simulator's effective 1 Hz white noise (ARW 1.5x)
k_sim = coast(P0, T_ecl, arw=sv * 1.5)
rec("coast_k3_ecl_arw1p5_deg", float(k_sim[-1]), "{:.3f}", "deg (ARW 0.0015 deg/sqrt(s))")
OUT["coast_cfg"], OUT["coast_ds"], OUT["coast_sim"] = k_cfg[::10].tolist(), k_ds[::10].tolist(), k_sim[::10].tolist()
rec("knowledge_budget_deg", 0.05, "{:.2f}", "deg 3-sigma (manual 02_aocs.md section 7)")
# time to exceed the 0.05 deg budget
rec("coast_t_to_budget_cfg_s", float(np.argmax(k_cfg > 0.05) + 1), "{:.0f}", "s")
rec("coast_t_to_budget_ds_s", float(np.argmax(k_ds > 0.05) + 1), "{:.0f}", "s")
rec("coast_k3_60s_deg", float(k_cfg[59]), "{:.4f}", "deg (manual: gyro-only up to 60 s)")

# ─────────────────────────────────────────────────────────────── WE8.3
head("WE8.3 Monte Carlo NEES of MEKF6")
NR = ARGS.runs
TT = 3600
SKIP = 600


def mc_case(floor_on, lf_on, mis_on, filt_bias_arcsec, seed):
    rng = np.random.default_rng(seed)
    nees_runs, nees_t = [], np.zeros(TT)
    for run in range(NR):
        q = np.array([0, 0, 0, 1.0])
        w = np.array([0.0, -n_orb, 0.0])
        b = rng.normal(0, sb, 3)
        a = math.exp(-1.0 / tau_b)
        lf = rng.normal(0, sc["lf_bias_arcsec"] * ARCSEC, 3) if lf_on else np.zeros(3)
        mis = (np.array([1.0, -0.7, 0.4]) * sc["misalign_arcsec"] * ARCSEC) if mis_on else np.zeros(3)
        f = MEKF6(arw_dps_rthz=g["arw_dps_rtsec"], bias_tau_s=tau_b, bias_ss_dps=g["bias_ss_dps"],
                  st_nea_cross_arcsec=sc["nea_cross_arcsec"], st_nea_roll_arcsec=sc["nea_roll_arcsec"],
                  st_bias_arcsec=filt_bias_arcsec)
        e0 = rng.normal(0, 0.5 * DEG, 3)
        f.init_from_quat(att.quat_mult(q, np.concatenate([e0 / 2, [1.0]]) / np.linalg.norm(np.concatenate([e0 / 2, [1.0]]))), 1.0 * DEG)
        ne = []
        for k in range(TT):
            # star-tracker fix of the current truth (aocs_basic._st_measurement model)
            if lf_on:
                lf = lf + (-lf / 5670.0 + rng.normal(0, sc["lf_bias_arcsec"] * ARCSEC, 3) * math.sqrt(2 / 5670.0))
            err = rng.normal(0, 1, 3) * np.array([nea_c, nea_c, nea_r]) + lf + mis
            ang = np.linalg.norm(err)
            dq = np.concatenate([err / ang * math.sin(ang / 2), [math.cos(ang / 2)]])
            f.update_st(att.quat_normalize(att.quat_mult(q, dq)))
            # NEES after the update
            de = 2 * att.quat_mult(att.quat_conj(f.q), q)[:3]
            ne.append(float(de @ np.linalg.solve(f.P[:3, :3], de)))
            # gyro (aocs_basic._gyro_measurement model) and propagation
            sig = sv + (floor if floor_on else 0.0)
            wm = w + b + rng.normal(0, sig, 3)
            f.propagate(wm, 1.0)
            # truth: rotate, walk the bias
            wn = np.linalg.norm(w)
            q = att.quat_normalize(att.quat_mult(q, np.concatenate([w / wn * math.sin(wn / 2), [math.cos(wn / 2)]])))
            b = a * b + rng.normal(0, sb * math.sqrt(1 - a * a), 3)
        ne = np.array(ne)
        nees_t += ne
        nees_runs.append(ne[SKIP:].mean())
    return np.array(nees_runs), nees_t / NR


lo, hi = chi2.ppf(0.025, 3 * NR) / NR, chi2.ppf(0.975, 3 * NR) / NR
rec("nees_band_lo", lo, "{:.2f}", f"(95 % band for the {NR}-run mean, 3 dof)")
rec("nees_band_hi", hi, "{:.2f}", "")
cases = {"A_matched": (False, False, False, 1e-3),
         "B_as_coded": (True, True, True, bias_R / ARCSEC),
         "C_no_floor": (False, True, True, bias_R / ARCSEC),
         "D_floor_only": (True, False, False, 1e-3)}
for i, (nm, cfg) in enumerate(cases.items()):
    runs, tser = mc_case(*cfg, seed=800 + i)
    rec(f"nees_{nm}_mean", float(runs.mean()), "{:.2f}", "")
    rec(f"nees_{nm}_in_band", str(bool(lo <= runs.mean() <= hi)))
    OUT[f"nees_{nm}_t"] = tser[::10].tolist()
# expected NEES if the gyro white noise is 1.5x the modelled one (single-axis DARE check)
def nees_mismatch(scale):
    a = math.exp(-1.0 / tau_b)
    Phi = np.array([[1.0, -1.0], [0.0, a]]); H = np.array([[1.0, 0.0]])
    Qf = np.diag([sv ** 2, 2 * sb ** 2 / tau_b]); Qt = np.diag([(scale * sv) ** 2, 2 * sb ** 2 / tau_b])
    R = np.array([[nea_c ** 2]])
    Pm = solve_discrete_are(Phi.T, H.T, Qf, R)
    K = Pm @ H.T / (H @ Pm @ H.T + R)
    Pp = (np.eye(2) - K @ H) @ Pm
    X = Pp.copy()                                 # true error covariance under mismatch
    for _ in range(20000):
        Xm = Phi @ X @ Phi.T + Qt
        X = (np.eye(2) - K @ H) @ Xm @ (np.eye(2) - K @ H).T + K @ R @ K.T
    return X[0, 0] / Pp[0, 0]
rec("nees_ratio_cross_axis_arw1p5", nees_mismatch(1.5), "{:.2f}", "(true/filter variance, cross axis, NEA only)")

# ─────────────────────────────────────────────────────────────── WE8.4
head("WE8.4 Innovation gate")
P_ss = np.array(OUT["NOMINAL_P_ss"])
R_st = np.diag([nea_c ** 2, nea_c ** 2, nea_r ** 2]) + np.eye(3) * bias_R ** 2
Sm = P_ss[:3, :3] + R_st
for ang_deg, lbl in ((45.8, "wild_45deg"), (0.01, "0p01deg"), (0.02, "0p02deg")):
    th = ang_deg * DEG
    dq = np.array([math.sin(th / 2), 0, 0, math.cos(th / 2)])
    innov = 2 * dq[:3]
    rec(f"gate_md2_{lbl}", float(innov @ np.linalg.solve(Sm, innov)), "{:.3g}", "")
rec("gate_threshold", 27.0, "{:.0f}", "(3^2 x 3, aocs_estimator.update_st)")
rec("gate_false_reject_prob", float(chi2.sf(27.0, 3)), "{:.2e}", "(chi2, 3 dof)")
rec("gate_1pct_threshold", float(chi2.ppf(0.99, 3)), "{:.2f}", "")
rec("gate_1pct_x_axis_arcsec", float(math.sqrt(chi2.ppf(0.99, 3) * Sm[0, 0]) / ARCSEC), "{:.1f}",
    "arcsec (single-axis error that reaches the 1 % gate)")
rec("gate_27_x_axis_arcsec", float(math.sqrt(27.0 * Sm[0, 0]) / ARCSEC), "{:.1f}", "arcsec")
rec("test_bogus_fix_angle_deg", 2 * 0.4 / DEG, "{:.1f}", "deg (test uses sin(0.4), cos(0.4))")

# ─────────────────────────────────────────────────────────────── WE8.5
head("WE8.5 Vector-update check (MEKF6.update_vector)")
from smo_simulator.models import aocs_estimator as AE
_orig_uv = AE.MEKF6.update_vector


def _fixed_uv(self, v_body_meas, v_ref_eci, sigma_rad):
    """Corrected update: residual v_meas - v_pred, H = [v_pred x] (same gate and Joseph form)."""
    vm = np.asarray(v_body_meas, float); nm = np.linalg.norm(vm)
    if nm < 1e-9 or not self.initialised:
        return False
    vm = vm / nm
    r = np.asarray(v_ref_eci, float); r = r / (np.linalg.norm(r) + 1e-12)
    vp = att.quat_to_dcm(self.q) @ r
    innov = vm - vp
    H = np.zeros((3, 6)); H[:, :3] = att.skew(vp)
    R = np.eye(3) * sigma_rad ** 2
    Sm_ = H @ self.P @ H.T + R
    Si = np.linalg.pinv(Sm_)
    if float(innov @ Si @ innov) > 27.0:
        self.innov_reject_count += 1
        return False
    K = self.P @ H.T @ Si
    IKH = np.eye(6) - K @ H
    self.P = IKH @ self.P @ IKH.T + K @ R @ K.T
    self.P = 0.5 * (self.P + self.P.T)
    self._apply_correction(K @ innov)
    return True


# (a) single update: true error 1 deg about X, reference vector along Z
for lbl, fn in (("as_coded", _orig_uv), ("fixed", _fixed_uv)):
    f = MEKF6(); f.init_from_quat([0, 0, 0, 1.0], 5 * DEG)
    dth = np.array([1 * DEG, 0, 0])
    qt = att.quat_mult(f.q, att.quat_normalize(np.concatenate([dth / 2, [1.0]])))
    q0 = f.q.copy()
    fn(f, att.quat_to_dcm(qt) @ np.array([0, 0, 1.0]), np.array([0, 0, 1.0]), 0.01 * DEG)
    corr = 2 * att.quat_mult(att.quat_conj(q0), f.q)[:3] / DEG
    rec(f"uv_single_{lbl}_correction_deg", "[" + ", ".join(f"{x:.3f}" for x in corr) + "]")
    rec(f"uv_single_{lbl}_residual_deg", att.quat_angle_deg(f.q, qt), "{:.3f}", "deg (true error 1 deg about X)")
# (b) static two-vector convergence, 600 s, 2 deg sigma, 0.05 deg measurement noise
rng_v = np.random.default_rng(85)
for lbl, fn in (("as_coded", _orig_uv), ("fixed", _fixed_uv)):
    f = MEKF6()
    e0 = np.radians([3, -2, 2.5])
    f.init_from_quat(att.quat_normalize(np.concatenate([e0 / 2, [1.0]])), 5 * DEG)
    qt = np.array([0, 0, 0, 1.0])
    r1 = np.array([1.0, 0, 0]); r2 = unit2 = np.array([0.3, 0.2, 0.93]) / np.linalg.norm([0.3, 0.2, 0.93])
    ev = []
    for k in range(600):
        for rr in (r1, r2):
            fn(f, att.quat_to_dcm(qt) @ rr + rng_v.normal(0, 0.05 * DEG, 3), rr, 2 * DEG)
        f.propagate(rng_v.normal(0, 0.001 * DEG, 3), 1.0)
        ev.append(att.quat_angle_deg(f.q, qt))
    rec(f"uv_static_{lbl}_err_t600_deg", ev[-1], "{:.3f}", "deg (start 4.4 deg)")
    rec(f"uv_static_{lbl}_rejects", float(f.innov_reject_count), "{:.0f}", "")
# (c) full AOCS model in COARSE_SUN without a tracker, one orbit, as coded and with the fix patched in memory
for lbl, fn in (("as_coded", _orig_uv), ("fixed", _fixed_uv)):
    AE.MEKF6.update_vector = fn
    m = S.make_model(seed=5)
    m.handle_command({"command": "set_mode", "mode": 3})
    pp = {}
    rows = []
    for k in range(int(E.PERIOD)):
        o = S.orbit_ns(k)
        m.tick(1.0, o, pp)
        st_ = m._state
        rows.append([k, att.quat_angle_deg(m._ekf.q, np.array(st_.q_true)), int(o.in_eclipse),
                     st_.knowledge_err_3sig_deg])
    AE.MEKF6.update_vector = _orig_uv
    R_ = np.array(rows)[600:]
    ec = R_[:, 2] > 0
    rec(f"cs_{lbl}_sunlit_rms_deg", float(np.sqrt(np.mean(R_[~ec, 1] ** 2))), "{:.2f}", "deg")
    rec(f"cs_{lbl}_eclipse_rms_deg", float(np.sqrt(np.mean(R_[ec, 1] ** 2))), "{:.2f}", "deg")
    rec(f"cs_{lbl}_max_deg", float(R_[:, 1].max()), "{:.1f}", "deg")
    rec(f"cs_{lbl}_rejects", float(m._ekf.innov_reject_count), "{:.0f}", "")
    OUT[f"cs_{lbl}"] = np.array(rows)[::5].tolist()

# ─────────────────────────────────────────────────────────────── problems
head("Problem answers")
rec("P5_timetag_50ms_arcsec", n_orb * 0.05 / ARCSEC, "{:.1f}", "arcsec at the nadir pitch rate")
rec("P5_nadir_rate_dps", n_orb / DEG, "{:.4f}", "deg/s")
# P1: second-order term size at h = 1 s and orbit rate
rec("P1_F2h2_over_Fh", n_orb * 1.0 / 2, "{:.2e}", "(ratio of the attitude-block terms)")
# P3 (datasheet tuning): eclipse knowledge from WE8.2
rec("P3_eclipse_k3_datasheet_deg", float(k_ds[-1]), "{:.3f}", "deg")

if ARGS.json:
    with open(ARGS.json, "w") as fh:
        json.dump(OUT, fh)

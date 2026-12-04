#!/usr/bin/env python3
"""S4 Chapter 6 (Reaction wheels and magnetorquers): every computed number.

  WE6.1  pyramid momentum and torque envelopes (LP, closed form, inscribed sphere)
  WE6.2  three-of-four subsets: condition numbers and per-axis capacity
  WE6.3  30 deg slew sizing, closed form and a run of the EOSAT-1 AOCS model
  WE6.4  bearing-degradation signature, run of the EOSAT-1 AOCS model
  WE6.5  magnetorquer authority per body axis over one nadir orbit
  P6.x   problem answers
Run: python3 ch06_actuators.py [--json out.json]   (about 40 s)
"""
from __future__ import annotations

import argparse
import itertools
import json
import math

import numpy as np
from scipy.optimize import linprog

import ch05_env as E
import ch06_simrun as S
from smo_common import attitude as att

DEG = E.DEG
RPM = 2 * math.pi / 60
OUT: dict = {}


def rec(key, val, fmt="{:.4g}", unit=""):
    OUT[key] = val
    s = fmt.format(val) if not isinstance(val, str) else val
    print(f"  {key:<46s} {s} {unit}")


def head(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


rw = E.AOCS["reaction_wheels"]
Iw = rw["rotor_inertia_kgm2"]
wmax = rw["max_speed_rpm"] * RPM
h = Iw * wmax
tmax = rw["max_torque_nm"]
I = np.array(E.AOCS["mass_properties"]["inertia_kgm2"], float)


def pyramid(el_deg, az=(45, 135, 225, 315)):
    el = el_deg * DEG
    return np.array([[math.cos(el) * math.cos(a * DEG), math.cos(el) * math.sin(a * DEG),
                      math.sin(el)] for a in az]).T     # 3 x 4, columns = wheel axes


A = pyramid(30.0)


def envelope(A, cap, d):
    """max t such that A w = t d with |w_i| <= cap (linear programme)."""
    n = A.shape[1]
    c = np.zeros(n + 1); c[-1] = -1
    Aeq = np.hstack([A, -d.reshape(3, 1)])
    res = linprog(c, A_eq=Aeq, b_eq=np.zeros(3),
                  bounds=[(-cap, cap)] * n + [(0, None)], method="highs")
    return res.x[-1]


def support(A, cap, d):
    """Closed form for a zonotope: max over w of d.(A w) = cap * sum |d.a_i|,
    attained along d only when that maximiser is parallel to d. The envelope
    along d is the minimum of support over all directions u with u.d>0,
    divided by u.d; here we only use it as a check along symmetry axes."""
    return cap * np.sum(np.abs(d @ A))


# ─────────────────────────────────────────────────────────────── WE6.1
head("WE6.1 Pyramid envelopes")
rec("h_wheel_mNms", h * 1e3, "{:.2f}", "mN m s")
rec("h_bias_mNms", Iw * rw["nominal_speed_rpm"] * RPM * 1e3, "{:.2f}", "mN m s")
for nm, d in (("X", [1, 0, 0]), ("Y", [0, 1, 0]), ("Z", [0, 0, 1])):
    d = np.array(d, float)
    rec(f"env_{nm}_LP_mNms", envelope(A, h, d) * 1e3, "{:.1f}", "mN m s")
    rec(f"env_{nm}_support_mNms", support(A, h, d) * 1e3, "{:.1f}", "mN m s (closed form)")
    rec(f"torque_env_{nm}_mNm", envelope(A, tmax, d) * 1e3, "{:.2f}", "mN m")
rng = np.random.default_rng(606)
dirs = rng.normal(size=(4000, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
envs = np.array([envelope(A, h, d) for d in dirs])
rec("env_min_any_dir_mNms", envs.min() * 1e3, "{:.1f}", "mN m s (inscribed sphere, 4000 directions)")
rec("env_max_any_dir_mNms", envs.max() * 1e3, "{:.1f}", "mN m s")
imin = int(np.argmin(envs))
rec("env_min_dir", "[" + ", ".join(f"{x:.2f}" for x in dirs[imin]) + "]")
OUT["env_dirs"] = dirs.tolist(); OUT["env_vals"] = envs.tolist()
# allowable bias-adjusted: envelope remaining after the bias? bias is in the null space
null = np.array([1, -1, 1, -1]) / 2.0
rec("null_check_norm", float(np.linalg.norm(A @ null)), "{:.1e}", "(A n, must be 0)")
# 70 % threshold in each axis and orbits to it (H4 accumulation 3.67 mN m s/orbit)
acc = 3.67e-3
rec("orbits_to_70pct_Z", 0.7 * envelope(A, h, np.array([0, 0, 1.0])) / acc, "{:.1f}", "orbits")
# The simulator's 70 % desat trigger (_h_env_frac) is the MOST-LOADED WHEEL at
# 70 % of h, with pseudo-inverse allocation plus the null-space bias.
Ap = np.linalg.pinv(A)
hb = Iw * rw["nominal_speed_rpm"] * RPM * null * 2   # [+,-,+,-] * h_bias


def body_h_at_trigger(d, frac=0.7):
    w1 = Ap @ d                               # wheel momentum per unit body momentum
    # find largest t with max|hb - t*w1| <= frac*h  (wheels absorb -H; sign covered by +/-)
    ts = []
    for sgn in (1, -1):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if np.max(np.abs(hb + sgn * mid * w1)) <= frac * h:
                lo = mid
            else:
                hi = mid
        ts.append(lo)
    return min(ts)


for nm, d in (("X", [1, 0, 0]), ("Y", [0, 1, 0]), ("Z", [0, 0, 1])):
    d = np.array(d, float)
    rec(f"trig70_bias_{nm}_mNms", body_h_at_trigger(d) * 1e3, "{:.1f}", "mN m s (pinv + bias)")
    hb0 = hb.copy(); hb[:] = 0
    rec(f"trig70_nobias_{nm}_mNms", body_h_at_trigger(d) * 1e3, "{:.1f}", "mN m s (pinv, no bias)")
    hb[:] = hb0
tr = np.array([body_h_at_trigger(d) for d in dirs[:1500]])
rec("trig70_bias_min_mNms", tr.min() * 1e3, "{:.1f}", "mN m s (any direction)")
rec("orbits_to_trigger_worst", tr.min() / acc, "{:.1f}", "orbits at 3.67 mN m s/orbit")
rec("orbits_to_trigger_Z", body_h_at_trigger(np.array([0, 0, 1.0])) / acc, "{:.1f}", "orbits")
rec("orbits_to_trigger_aero_only_min", tr.min() / 1.30e-3, "{:.1f}", "orbits at 1.30 mN m s/orbit")
for el in (20.0, 45.0):
    Ae = pyramid(el)
    rec(f"P1_env_X_el{int(el)}_mNms", envelope(Ae, h, np.array([1.0, 0, 0])) * 1e3, "{:.1f}", "")
    rec(f"P1_env_Z_el{int(el)}_mNms", envelope(Ae, h, np.array([0, 0, 1.0])) * 1e3, "{:.1f}", "")
    e_s = np.array([envelope(Ae, h, d) for d in dirs[:1500]])
    rec(f"P1_env_min_el{int(el)}_mNms", e_s.min() * 1e3, "{:.1f}", "")
# elevation that equalises X and Z: 4 cos el cos45 = 4 sin el -> tan el = cos 45
rec("el_equal_XZ_deg", math.degrees(math.atan(math.cos(45 * DEG))), "{:.1f}", "deg")

# ─────────────────────────────────────────────────────────────── WE6.2
head("WE6.2 Three-of-four subsets")
for drop in range(4):
    idx = [i for i in range(4) if i != drop]
    A3 = A[:, idx]
    cn = np.linalg.cond(A3)
    ex = [envelope(A3, h, np.array(d, float)) * 1e3 for d in ([1, 0, 0], [0, 1, 0], [0, 0, 1])]
    rec(f"cond_without_RW{drop+1}", cn, "{:.3f}", "")
    rec(f"env3_without_RW{drop+1}_XYZ", "[" + ", ".join(f"{x:.1f}" for x in ex) + "] mN m s")
    e3 = np.array([envelope(A3, h, d) for d in dirs[:1500]])
    rec(f"env3_min_without_RW{drop+1}", e3.min() * 1e3, "{:.1f}", "mN m s")
    tq = [envelope(A3, tmax, np.array(d, float)) * 1e3 for d in ([1, 0, 0], [0, 1, 0], [0, 0, 1])]
    rec(f"torque3_without_RW{drop+1}_XYZ", "[" + ", ".join(f"{x:.2f}" for x in tq) + "] mN m")
rec("cond_4wheel", np.linalg.cond(A), "{:.3f}", "")
rec("sv_4wheel", "[" + ", ".join(f"{x:.3f}" for x in np.linalg.svd(A, compute_uv=False)) + "]")
sv3 = np.linalg.svd(A[:, :3], compute_uv=False)
rec("sv_3wheel", "[" + ", ".join(f"{x:.3f}" for x in sv3) + "]")
OUT["env3_dirs_vals"] = [envelope(A[:, 1:], h, d) for d in dirs[:1500]]

# ─────────────────────────────────────────────────────────────── WE6.3
head("WE6.3 30 deg slew about body Y")
rate = 0.5 * DEG
Iyy = I[1, 1]
Hs = Iyy * rate
rec("slew_momentum_mNms", Hs * 1e3, "{:.2f}", "mN m s")
tY = envelope(A, tmax, np.array([0, 1.0, 0]))
rec("slew_accel_time_at_full_torque_s", Hs / tY, "{:.2f}", "s")
rec("slew_kinematic_time_s", 30.0 / 0.5, "{:.0f}", "s")
wn, z = 0.060, 0.90
Kp, Kd = 2 * Iyy * wn ** 2, 2 * z * Iyy * wn
rec("slew_Kp_Y", Kp, "{:.3e}", "N m per rad (2 I wn^2)")
rec("slew_Kd_Y", Kd, "{:.3e}", "N m s per rad")
rec("slew_rate_cap_from_envelope_dps", envelope(A, h, np.array([0, 1.0, 0])) / Iyy / DEG, "{:.1f}", "deg/s")
# model run
m = S.make_model(seed=63)
t, p = S.settle_nominal(m)
q0 = np.array(m._state.q_true)
dq = np.array([0.0, math.sin(15 * DEG), 0.0, math.cos(15 * DEG)])
qt = att.quat_mult(q0, dq)
r = m.handle_command({"command": "slew_to_quaternion", "quaternion": [float(x) for x in qt],
                      "rate_dps": 0.5})
done, tau_pk, hwp, rates = None, 0.0, [], []
h0 = np.array(m._state.h_wheel)
log = []
for k in range(400):
    m.tick(1.0, S.orbit_ns(t + k), p)
    s = m._state
    tau_pk = max(tau_pk, max(abs(x) for x in s.tau_wheel))
    hwp.append(np.max(np.abs(np.array(s.h_wheel) - h0)))
    rates.append(math.degrees(np.linalg.norm(s.omega_true)))
    log.append([k, s.mode, att.quat_angle_deg(np.array(s.q_true), qt), rates[-1]] + list(s.rw_speed))
    if done is None and s.mode == 4 and k > 5:
        done = k
        err_done = att.quat_angle_deg(np.array(s.q_true), qt)
rec("slew_cmd_accepted", str(r.get("success")))
rec("slew_completed_s", float(done) if done is not None else -1.0, "{:.0f}", "s")
rec("slew_err_at_completion_deg", err_done if done is not None else -1.0, "{:.3f}", "deg")
rec("slew_peak_wheel_torque_mNm", tau_pk * 1e3, "{:.3f}", "mN m")
rec("slew_peak_wheel_dh_mNms", max(hwp) * 1e3, "{:.2f}", "mN m s")
rec("slew_peak_body_rate_dps", max(rates), "{:.3f}", "deg/s")
OUT["slew_log"] = log

# ─────────────────────────────────────────────────────────────── WE6.4
head("WE6.4 Bearing degradation signature (RW1, magnitude 0.5)")
m = S.make_model(seed=64)
t, p = S.settle_nominal(m)
t_inj = 600
blog = []
for k in range(int(E.PERIOD)):
    if k == t_inj:
        m.inject_failure("rw_bearing", magnitude=0.5, wheel=0)
    m.tick(1.0, S.orbit_ns(t + k), p)
    s = m._state
    blog.append([k] + list(s.rw_speed) + list(s.rw_current) + list(s.rw_temp)
                + [s.att_error, s.mode])
B = np.array(blog)
pre, post = B[t_inj - 60:t_inj, :], B[t_inj + 1800:t_inj + 2400, :]
rec("bear_current_pre_A", float(pre[:, 5].mean()), "{:.3f}", "A")
rec("bear_current_post_A", float(post[:, 5].mean()), "{:.3f}", "A")
rec("bear_temp_pre_C", float(pre[:, 9].mean()), "{:.1f}", "degC")
rec("bear_temp_end_C", float(B[-60:, 9].mean()), "{:.1f}", "degC")
rec("bear_temp_other_end_C", float(B[-60:, 10].mean()), "{:.1f}", "degC (RW2)")
rec("bear_atterr_pre_deg", float(pre[:, 13].mean()), "{:.3f}", "deg")
rec("bear_atterr_post_deg", float(post[:, 13].mean()), "{:.3f}", "deg")
rec("bear_atterr_peak_deg", float(B[t_inj:t_inj + 300, 13].max()), "{:.3f}", "deg (first 300 s)")
rec("bear_speed_RW1_change_rpm", float(post[:, 1].mean() - pre[:, 1].mean()), "{:.0f}", "rpm")
c_nom = rw["coulomb_friction_nm"]
rec("bear_excess_coulomb_Nm", c_nom * 10 * 0.5, "{:.2e}", "N m (10 x 0.5 x nominal)")
rec("bear_excess_momentum_per_orbit_mNms", c_nom * 10 * 0.5 * E.PERIOD * 1e3, "{:.1f}", "mN m s")
rec("bear_excess_vs_disturbance_ratio", c_nom * 5 / 1.12e-6, "{:.0f}", "x worst-case disturbance sum")
OUT["bear_log"] = blog
wn_nom = E.AOCS["control"]["modes"]["NOMINAL"]["omega_n_rad_s"]
w1sign = math.copysign(1.0, B[t_inj - 1, 1])
tau_b = c_nom * 10 * 0.5 * w1sign * A[:, 0]          # friction drag reacts on the body
theta = np.linalg.solve(2 * I * wn_nom ** 2, tau_b)
rec("bear_pd_offset_analytic_deg", float(np.linalg.norm(theta) / DEG), "{:.2f}", "deg (tau/Kp, Kp = 2 I wn^2)")
rec("bear_pd_offset_axes_deg", "[" + ", ".join(f"{x/DEG:.2f}" for x in theta) + "]")

# ─────────────────────────────────────────────────────────────── WE6.5
head("WE6.5 Magnetorquer authority per body axis, nadir orbit")
mmax = E.AOCS["magnetorquers"]["max_dipole_am2"]
ts = np.arange(0.0, E.PERIOD, 10.0)
tau_ax, angs, Bmag = [], [], []
for t in ts:
    e = E.env(94 * 86400.0 + t)
    Bb = E.nadir_dcm(e["r"], e["v"]) @ e["B"]
    Bmag.append(np.linalg.norm(Bb))
    tau_ax.append([mmax * (abs(Bb[1]) + abs(Bb[2])), mmax * (abs(Bb[0]) + abs(Bb[2])),
                   mmax * (abs(Bb[0]) + abs(Bb[1]))])
    angs.append([math.degrees(math.acos(min(1, abs(Bb[i]) / np.linalg.norm(Bb)))) for i in range(3)])
tau_ax, angs, Bmag = np.array(tau_ax), np.array(angs), np.array(Bmag)
rec("mtq_mB_min_uNm", mmax * Bmag.min() * 1e6, "{:.1f}", "uN m (one rod perpendicular to B)")
rec("mtq_mB_max_uNm", mmax * Bmag.max() * 1e6, "{:.1f}", "uN m")
for i, nm in enumerate("XYZ"):
    rec(f"mtq_tau_{nm}_min_uNm", tau_ax[:, i].min() * 1e6, "{:.1f}", "uN m")
    rec(f"mtq_tau_{nm}_mean_uNm", tau_ax[:, i].mean() * 1e6, "{:.1f}", "uN m")
    rec(f"mtq_frac_B_within20_{nm}", float(np.mean(angs[:, i] < 20.0) * 100), "{:.1f}", "% of orbit")
OUT["mtq_t"] = ts.tolist(); OUT["mtq_tau"] = tau_ax.tolist(); OUT["mtq_ang"] = angs.tolist()
# torque ABOUT an axis parallel to B is zero: fraction of orbit with < 25 % of mean
for i, nm in enumerate("XYZ"):
    pass

rec("mag_lat_incl70_deg", math.degrees(math.atan(math.tan(70 * DEG) / 2)), "{:.1f}", "deg (tan I = 2 tan lat)")
rec("mtq_mean_over_dist_min", tau_ax[:, 2].mean() / 1.12e-6, "{:.1f}", "(Z mean / 1.12 uN m)")
rec("mtq_mean_over_dist_max", tau_ax[:, 1].mean() / 1.12e-6, "{:.1f}", "(Y mean / 1.12 uN m)")
rec("rod_field_frac_of_B", "0.24 .. 0.48 (11.9 uT over 49.5 .. 24.7 uT)")

# ─────────────────────────────────────────────────────────────── problems / friction
head("Friction, power and problem answers")
cf, vf = rw["coulomb_friction_nm"], rw["viscous_friction_nm_per_rads"]
for rpm in (200, 1200, 4000, 5500):
    w = rpm * RPM
    tf = cf + vf * w
    rec(f"fric_torque_{rpm}rpm_uNm", tf * 1e6, "{:.2f}", "uN m")
    rec(f"fric_power_{rpm}rpm_mW", tf * w * 1e3, "{:.3f}", "mW")
rec("fric_coulomb_eq_viscous_rpm", cf / vf / RPM, "{:.0f}", "rpm")
# Thruster misalignment (prop.yaml: 5.72 m/s burns, 0.33 -> 0.14 N). Mass at the start of
# disposal 12.255 kg (12.0 dry + 0.044 margin + 0.211 disposal propellant, prop.yaml comment),
# as Chapter 4 (ch04_disturbances.py); review 2026-12-03 replaced the wet 12.40 kg.
# The simulator applies the misalignment torque about body Y, so the Y envelope governs.
J = 12.255 * 5.72
rec("thr_impulse_per_burn_Ns", J, "{:.1f}", "N s (m dv, independent of thrust)")
rec("thr_torque_1mm_BOL_uNm", 0.33 * 1e-3 * 1e6, "{:.0f}", "uN m")
rec("thr_torque_1mm_EOL_uNm", 0.14 * 1e-3 * 1e6, "{:.0f}", "uN m")
rec("thr_H_per_mm_mNms", J * 1e-3 * 1e3, "{:.1f}", "mN m s per mm of offset per burn")
ez = envelope(A, h, np.array([0, 0, 1.0])); ey = envelope(A, h, np.array([0, 1.0, 0]))
rec("thr_offset_max_envZ_mm", ez / J * 1e3, "{:.2f}", "mm (full Z envelope)")
rec("thr_offset_max_envY_mm", ey / J * 1e3, "{:.2f}", "mm (full Y envelope)")
rec("thr_offset_max_trigZ_mm", body_h_at_trigger(np.array([0, 0, 1.0])) / J * 1e3, "{:.2f}", "mm (70 % trigger, bias)")
rec("thr_offset_max_trigY_mm", body_h_at_trigger(np.array([0, 1.0, 0])) / J * 1e3, "{:.2f}", "mm (70 % trigger, bias)")
rec("thr_rod_vs_thrust_torque_ratio", 79.1e-6 / (0.14e-3), "{:.2f}", "(best rod torque / EOL thrust torque at 1 mm)")
# P3 spin-up 0 -> 1200 rpm at 2 mN m
hb = Iw * 1200 * RPM
rec("P3_spinup_time_s", hb / tmax, "{:.2f}", "s")
a1 = A[:, 0]
I_ax = float(a1 @ I @ a1)
rec("P3_body_inertia_about_RW1_axis", I_ax, "{:.4f}", "kg m2")
rec("P3_body_rate_dps", hb / I_ax / DEG, "{:.2f}", "deg/s")
# P5 rod size to dump 20 mN m s in one orbit, half the orbit effective, 30 uT
rec("P5_rod_dipole_Am2", 0.020 / (30e-6 * E.PERIOD / 2), "{:.3f}", "A m2")
# P6 jitter from an assumed static imbalance
Us = 1e-7          # kg m, ASSUMPTION (problem input, not a product value)
w20 = 1200 * RPM
F = Us * w20 ** 2
rec("P6_wheel_freq_Hz", 1200 / 60, "{:.0f}", "Hz")
rec("P6_force_N", F, "{:.3e}", "N")
rec("P6_torque_Nm_at_0p1m", F * 0.1, "{:.3e}", "N m")
th = F * 0.1 / (I[1, 1] * w20 ** 2)
rec("P6_angle_amp_arcsec", th / E.ARCSEC, "{:.4f}", "arcsec (rigid body, about Y)")
rec("P6_disp_amp_m", F / 12.0 / w20 ** 2, "{:.2e}", "m")
# P7 wheel failure at 5000 rpm, momentum to body
h5 = Iw * 5000 * RPM
rec("P7_h_mNms", h5 * 1e3, "{:.2f}", "mN m s")
rec("P7_body_rate_dps", h5 / I_ax / DEG, "{:.2f}", "deg/s (uncontrolled, about RW1 axis)")
A3 = A[:, 1:]
w3 = np.linalg.lstsq(A3, A[:, 0] * h5, rcond=None)[0]
rec("P7_three_wheel_absorb_max_mNms", float(np.max(np.abs(w3))) * 1e3, "{:.2f}", "mN m s on one wheel")
# P8 MDA RWp015/050/100
for nm, hh, mass in (("RWp015", 0.015, 0.13), ("RWp050", 0.050, 0.24), ("RWp100", 0.100, 0.33)):
    ez = envelope(A, hh, np.array([0, 0, 1.0]))
    rec(f"P8_{nm}_envZ_mNms", ez * 1e3, "{:.1f}", "")
    rec(f"P8_{nm}_orbits_to_70", 0.7 * ez / acc, "{:.1f}", "orbits")
    rec(f"P8_{nm}_cluster_mass_kg", 4 * mass, "{:.2f}", "kg")
rec("P8_cfg_cluster_mass_kg", 4 * 0.185, "{:.2f}", "kg (aocs.yaml anchor 185 g)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--json")
    a = ap.parse_args()
    if a.json:
        with open(a.json, "w") as f:
            json.dump(OUT, f)

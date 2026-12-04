#!/usr/bin/env python3
"""Numerical answers to the end-of-chapter problems of Chapters 9-11 that are
not already printed by the chapter scripts. Writes out/problems_09_11.json."""
import json, math
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
DEG = math.pi / 180; AS = DEG / 3600
N = math.sqrt(3.986004418e14 / (6378137.0 + 513e3) ** 3)
res = {}
# P9.1: B-dot power for w = (0.10, 0.05, 0.00) rad/s, B = (20, 0, -30) uT, k = 5e5 (unsaturated check)
w = np.array([0.10, 0.05, 0.0]); B = np.array([20e-6, 0, -30e-6]); k = 5e5
m = k * np.cross(w, B); tau = np.cross(m, B)
wperp = w - (w @ B) / (B @ B) * B
res["p9_1"] = dict(m=m.tolist(), tau=tau.tolist(), power=float(w @ tau),
                   check=float(-k * (B @ B) * (wperp @ wperp)), mmax=float(np.abs(m).max()))
print(f"P9.1 m = {m} A m2 (max {np.abs(m).max():.2f}), tau = {tau} N m, w.tau = {w@tau:.3e} W, "
      f"-k|B|^2|w_perp|^2 = {res['p9_1']['check']:.3e} W")
# P9.4 rod saturation boundary for k = 1e6 at 30 uT
res["p9_wsat_1e6"] = 1.6 / (1e6 * 30e-6) / DEG
print(f"P9 w_sat for k = 1e6 at 30 uT: {res['p9_wsat_1e6']:.2f} deg/s")
# P9.6 dumps per day worst case: 11.4 orbits to 70 % (NUMBERS H4), 15.24 rev/day
res["p9_dumps_day"] = 15.24 / 11.4
print(f"P9.6 worst-case dumps per day {15.24/11.4:.2f}; one dump per day covers {11.4/15.24*24:.1f} h of worst-case loading")
# Ch 9 text: absolute dump floor, uniformly scaled dipole along a body diagonal, polar field
res["p9_floor"] = 0.020 / (1.6 * math.sqrt(3) * 49.5e-6)
print(f"dump floor 20 mN m s at 1.6*sqrt(3) = {1.6*math.sqrt(3):.2f} A m2 and 49.5 uT: {res['p9_floor']:.0f} s")
# Ch 10 text: gyroscopic torque of 20 mN m s stored momentum at orbit rate
res["p10_gyro"] = 0.020 * N
print(f"gyroscopic term n x h for 20 mN m s: {0.020*N*1e6:.1f} uN m")
# deployed inertia with stowed NOMINAL gains: bandwidth ratio sqrt(I_stow/I_dep) on X
res["p10_bw_ratio_x"] = math.sqrt(0.180 / 0.426)
print(f"bandwidth ratio X stowed gains on deployed inertia: {math.sqrt(0.180/0.426):.2f}")
# P10.2 deployed gains, NOMINAL
Idep = np.array([0.426, 0.139, 0.303]); wn, z = 0.040, 0.70
res["p10_2"] = dict(kp=(2 * Idep * wn ** 2).tolist(), kd=(2 * z * Idep * wn).tolist())
print(f"P10.2 deployed NOMINAL Kp {2*Idep*wn**2} N m/rad, Kd {2*z*Idep*wn} N m s/rad")
# P10.3 phase loss of 0.75 s delay at FINE crossover 0.1479 rad/s
res["p10_3"] = 0.1479 * 0.75 / DEG
print(f"P10.3 phase lost at FINE crossover: {0.1479*0.75/DEG:.1f} deg")
# P10.6 estimator noise through the FINE loop: single-axis discrete simulation, 1 s estimate hold
# estimate error = AR(1) with the Kalman gain of the FINE estimator (K = 0.206) driven by NEA/2 white noise
rng = np.random.default_rng(6)
I, wnf, zf = 0.180, 0.080, 0.75
kp, kd = 2 * I * wnf ** 2, 2 * zf * I * wnf
K, nea = 0.206, 6.0 / 2 * AS          # 4 fixes averaged -> NEA/2
arw = 0.001 * 3600 * AS               # ARW 0.001 deg/rt s over 1 s
e_est, th, om, out = 0.0, 0.0, 0.0, []
for i in range(400000):
    e_est = (1 - K) * (e_est + rng.normal(0, arw)) + K * rng.normal(0, nea)   # gyro ARW in propagation, NEA in update
    meas = th + e_est
    for _ in range(2):
        tau = -kp * meas - kd * om
        om += tau / I * 0.5; th += om * 0.5
    out.append(th)
x = np.array(out[2000:])
res["p10_6"] = dict(est_sigma_as=float(np.std([0])), point_sigma_as=float(x.std() / AS))
# estimator noise sigma alone
e, ee = 0.0, []
for i in range(200000):
    e = (1 - K) * (e + rng.normal(0, arw)) + K * rng.normal(0, nea); ee.append(e)
res["p10_6"]["est_sigma_as"] = float(np.std(ee) / AS)
print(f"P10.6 estimate noise {np.std(ee)/AS:.2f}\" -> pointing jitter through the FINE loop {x.std()/AS:.2f}\" (1 sigma, X axis)")
# P10.7 torque gain 0.5 on Y: w_eff, zeta_eff of actual loop
g = 0.5
we = math.sqrt(2 * g) * 0.040; ze = 0.70 * g / math.sqrt(2 * g)
res["p10_7"] = dict(w=we, z=ze)
print(f"P10.7 Y torque gain 0.5 in NOMINAL: w_eff {we:.4f} rad/s, zeta_eff {ze:.3f}")
# P11.3 orbit-periodic 5" amplitude: temporal sigma and 3 sigma vs amplitude
res["p11_3"] = dict(sigma=5 / math.sqrt(2), three=3 * 5 / math.sqrt(2))
print(f"P11.3 sinusoid A = 5\": sigma {5/math.sqrt(2):.2f}\", '3 sigma' {15/math.sqrt(2):.2f}\" > A: a sine never exceeds 5\"")
# P11.4 RPE for 0.25 pixel
ifov = 5.5e-6 / 84.5e-3 / AS
res["p11_4"] = 0.25 * ifov
print(f"P11.4 0.25 pixel = {0.25*ifov:.2f}\"")
# P11.5 alignment knowledge doubled
b = json.load(open(HERE / "out" / "ch11_budget.json"))
vals = [l[2] for l in b["ake"]["lines"]]
names = [l[0] for l in b["ake"]["lines"]]
v2 = [v * 2 if n.startswith("Imager-to-ST") else v for v, n in zip(vals, names)]
r1 = math.sqrt(sum(v * v for v in vals)); r2 = math.sqrt(sum(v * v for v in v2))
ctrl = b["ape"]["ctrl_axis"]
res["p11_5"] = dict(ake3=3 * r2 / 3600, ape3=3 * math.hypot(r2, ctrl) / 3600, ake3_base=3 * r1 / 3600)
print(f"P11.5 imager alignment 30\": AKE 3s {3*r2/3600:.4f} deg per axis (base {3*r1/3600:.4f}); "
      f"APE 3s {3*math.hypot(r2, ctrl)/3600:.4f} deg; margin to 0.10 deg {(0.10 - 3*math.hypot(r2, ctrl)/3600)/0.10*100:.0f} %")
# P11.6 worst case: linear sum of per-source 3-sigma (biases at 3 sigma) vs RSS
lin = 3 * (sum(vals) + ctrl)
res["p11_6"] = dict(lin=lin / 3600, rss=3 * math.hypot(r1, ctrl) / 3600)
print(f"P11.6 linear sum of 3s contributions {lin/3600:.4f} deg vs RSS {3*math.hypot(r1, ctrl)/3600:.4f} deg")
# P11.8 imbalance for a 1" allocation
res["p11_8"] = dict(Ud=1 * AS * 0.150, Us=1 * AS * 0.150 / 0.05)
print(f"P11.8 1\" allocation: U_d {1*AS*0.150*1e9:.0f} g mm2, U_s {1*AS*0.150/0.05*1e6:.1f} g mm")
json.dump(res, open(HERE / "out" / "problems_09_11.json", "w"), indent=1)

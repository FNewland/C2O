#!/usr/bin/env python3
"""Chapter 10: quaternion-feedback PD design for EOSAT-1 (analytic).

For each wheel mode of aocs.yaml control.modes:
  * gains K_p = 2 I wn^2, K_d = 2 zeta I wn per body axis (stowed inertia);
  * the loop the simulator actually closes: _pd_torque multiplies K_p by
    att.quat_error_vec, which is 2 q_v (the full small-angle rotation), not
    q_v. The closed loop is then I th'' + K_d th' + K_p th = 0, so
    w_eff = sqrt(2) wn and zeta_eff = zeta / sqrt(2);
  * overshoot, 2 % settling 4/(zeta_eff w_eff), peak time;
  * continuous open loop L(s) = (K_d s + K_p)/(I s^2) e^{-s Td}: gain
    crossover, phase margin without delay and with Td = 0.75 s (estimate
    held over the 1 s model tick plus half the 0.5 s control step), delay
    margin;
  * steady-state errors: disturbance th = T/K_p, tracking lag without the
    rate feed-forward th = K_d n / K_p = zeta n / wn;
  * acquisition: error saturation err_max = cap zeta/wn and the peak rate
    of the unsaturated PD from 120 deg (linear simulation);
  * separation from the deployed-wing first mode (S1 E-07, >= 1 Hz).
Writes out/ch10_loop.json.
"""
import json, math
import numpy as np
import yaml
from pathlib import Path

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml", encoding="utf-8"))
I = np.array(aocs["mass_properties"]["inertia_kgm2"], float)
MODES = aocs["control"]["modes"]
N = math.sqrt(3.986004418e14 / (6378137.0 + 513e3) ** 3)
DEG = math.pi / 180
TD = 0.75
CAP = 0.5 * DEG            # slew_rate_dps default (AOCSBasicModel.configure)
T_RSS, T_AERO = 6.48e-7, 2.29e-7   # NUMBERS.md H3


def margins(Iax, kp, kd, td):
    w = np.logspace(-4, 1, 200001)
    L = (kd * 1j * w + kp) / (Iax * (1j * w) ** 2) * np.exp(-1j * w * td)
    mag = np.abs(L)
    i = np.where(mag < 1)[0][0]
    wc = w[i]
    pm = 180 + math.degrees(np.angle(L[i]))
    pm0 = 180 + math.degrees(math.atan2(kd * wc, kp) - math.pi)
    return wc, pm, pm0


def lin_acq(Iax, kp, kd, th0, T=600, h=0.05, sat=None, zeta=0.7, wn=0.04):
    th, w, t, wmax, tset = th0, 0.0, 0.0, 0.0, None
    emax = CAP * zeta / wn
    while t < T:
        e = -th
        if sat and abs(e) > emax:
            e = math.copysign(emax, e)
        a = (kp * e - kd * w) / Iax
        w += a * h; th += w * h; t += h
        wmax = max(wmax, abs(w))
        if tset is None and abs(th) < 0.1 * DEG:
            tset = t
    return wmax, tset


res = {}
for mode in ("NOMINAL", "FINE_POINT", "SLEW", "DESAT", "ECLIPSE", "INERTIAL"):
    wn, z = MODES[mode]["omega_n_rad_s"], MODES[mode]["zeta"]
    we, ze = math.sqrt(2) * wn, z / math.sqrt(2)
    os_int = 100 * math.exp(-math.pi * z / math.sqrt(1 - z * z))
    os_eff = 100 * math.exp(-math.pi * ze / math.sqrt(1 - ze * ze))
    ts = 4 / (ze * we)
    tp = math.pi / (we * math.sqrt(1 - ze * ze))
    row = dict(wn=wn, zeta=z, w_eff=we, zeta_eff=ze, os_int=os_int, os_eff=os_eff,
               t_settle=ts, t_peak=tp, wn_h=wn * 0.5, axes={})
    for ax, lab in enumerate("XYZ"):
        Iax = I[ax, ax]
        kp, kd = 2 * Iax * wn ** 2, 2 * z * Iax * wn
        wc, pm, pm0 = margins(Iax, kp, kd, TD)
        dm = math.radians(pm) / wc
        row["axes"][lab] = dict(I=Iax, kp=kp, kd=kd, wc=wc, pm=pm, pm0=pm0, delay_margin=dm,
                                th_rss_deg=T_RSS / kp / DEG, th_aero_deg=T_AERO / kp / DEG)
    row["lag_noff_deg"] = z * N / wn / DEG
    row["err_max_deg"] = CAP * z / wn / DEG
    res[mode] = row
    a = row["axes"]
    print(f"{mode:10s} wn {wn:.3f} z {z:.2f} -> w_eff {we:.4f} rad/s ({we/(2*math.pi)*1e3:.2f} mHz), "
          f"z_eff {ze:.3f}; overshoot {os_int:.1f} % intended / {os_eff:.1f} % actual; "
          f"settling {ts:.0f} s; peak {tp:.0f} s; wn h {wn*0.5:.3f}")
    print(f"           Kp X/Y/Z {a['X']['kp']:.2e} {a['Y']['kp']:.2e} {a['Z']['kp']:.2e} N m/rad; "
          f"Kd {a['X']['kd']:.2e} {a['Y']['kd']:.2e} {a['Z']['kd']:.2e} N m s/rad")
    print(f"           crossover {a['X']['wc']:.4f} rad/s; PM no delay {a['X']['pm0']:.1f} deg, "
          f"with {TD} s delay {a['X']['pm']:.1f} deg; delay margin {a['X']['delay_margin']:.1f} s")
    print(f"           disturbance offset (Y axis): RSS {a['Y']['th_rss_deg']:.4f} deg, aero "
          f"{a['Y']['th_aero_deg']:.4f} deg; lag without rate FF {row['lag_noff_deg']:.3f} deg; "
          f"err_max {row['err_max_deg']:.2f} deg")

# acquisition from 120 deg, NOMINAL gains, Y axis
wn, z = MODES["NOMINAL"]["omega_n_rad_s"], MODES["NOMINAL"]["zeta"]
Iy = I[1, 1]
kp, kd = 2 * Iy * wn ** 2, 2 * z * Iy * wn
w_unsat, t_unsat = lin_acq(Iy, kp, kd, 120 * DEG)
w_sat, t_sat = lin_acq(Iy, kp, kd, 120 * DEG, sat=True, zeta=z, wn=wn, T=1200)
print(f"120 deg acquisition, NOMINAL, single-axis linear model: unsaturated peak rate "
      f"{w_unsat/DEG:.2f} deg/s (to 0.1 deg in {t_unsat:.0f} s); saturated peak "
      f"{w_sat/DEG:.3f} deg/s, to 0.1 deg in {t_sat:.0f} s; 120/0.5 = 240 s")
tau_peak = kp * (CAP * z / wn)
print(f"torque at saturated error (Y): {tau_peak*1e6:.1f} uN m vs 2 mN m wheel limit")
res["acq"] = dict(w_unsat=w_unsat / DEG, t_unsat=t_unsat, w_sat=w_sat / DEG, t_sat=t_sat,
                  tau_sat=tau_peak)
# wheel torque for a 30 deg slew in 120 s (bang-bang, Y axis) and momentum
th, T = 30 * DEG, 120.0
alpha = 4 * th / T ** 2
print(f"30 deg rest-to-rest in 120 s, bang-bang: alpha {alpha:.2e} rad/s2, torque Y "
      f"{alpha*Iy*1e6:.1f} uN m, peak rate {alpha*T/2/DEG:.3f} deg/s, momentum "
      f"{alpha*T/2*Iy*1e3:.3f} mN m s")
res["slew30"] = dict(alpha=alpha, torque=alpha * Iy, w_peak=alpha * T / 2 / DEG, h=alpha * T / 2 * Iy)
# wing mode separation
fw = 1.0
for mode in ("NOMINAL", "FINE_POINT"):
    we = res[mode]["w_eff"]
    print(f"{mode}: wing mode 1 Hz / closed-loop {we/(2*math.pi):.4f} Hz = {fw/(we/(2*math.pi)):.0f}x")
    res[mode]["wing_sep"] = fw / (we / (2 * math.pi))
# FINE integral gain: Ki = Kp wn/8 per code
wn_f = MODES["FINE_POINT"]["omega_n_rad_s"]
print(f"FINE integral: Ki = Kp wn/8, integral corner wn/8 = {wn_f/8:.4f} rad/s")
res["fine_ki_corner"] = wn_f / 8
json.dump(res, open(HERE / "out" / "ch10_loop.json", "w"), indent=1)

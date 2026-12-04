#!/usr/bin/env python3
"""Chapter 9: B-dot rate damping on EOSAT-1 (analytic and independent numerical).

Computes, from the frozen EOSAT-1 configuration:
  1. the closed-form detumble estimate (saturated + linear phase) for the
     stowed inertia, the deployed inertia [EXTENSION E1] and one rod failed;
  2. an independent rigid-body RK4 detumble (ideal B-dot from the differenced
     body-frame field, tilted dipole, circular 97.39 deg orbit at 513 km) for
     the same three cases, and with the simulator's sensor pipeline
     (50 nT noise, sampling once per 1 s tick, control every 0.5 s,
     first-order IIR alpha = 0.3);
  3. the energy-dissipation check  w . tau <= 0  along the ideal run;
  4. the noise of the differenced, filtered field and the rate floor it sets
     as a function of gain;
  5. the phase lag of the B-dot estimate against tumble rate (sample-rate
     limit).
Writes analysis/out/ch09_bdot.json and prints every number quoted in the
chapter.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
MU, RE, B0 = 3.986004418e14, 6378137.0, 3.12e-5
WE = 7.2921159e-5
DEG = math.pi / 180.0


def cfg(rel):
    return yaml.safe_load(open(CFG / rel, encoding="utf-8"))


aocs = cfg("subsystems/aocs.yaml")
orbit = cfg("orbit.yaml")
ALT = float(orbit["altitude_km"]) * 1e3
R = RE + ALT
N = math.sqrt(MU / R**3)
TLE2 = orbit["tle_line2"] if "tle_line2" in orbit else None
P = 1440.0 * 60.0 / 15.24          # TLE period (NUMBERS.md H1), s
I_STOW = np.array(aocs["mass_properties"]["inertia_kgm2"], float)
I_DEP = I_STOW.copy()
I_DEP[0, 0], I_DEP[1, 1], I_DEP[2, 2] = 0.426, 0.139, 0.303   # E1 / H2
K = float(aocs["magnetorquers"]["bdot_gain_am2_per_tps"])
MMAX = float(aocs["magnetorquers"]["max_dipole_am2"])
W_EXIT = aocs["control"]["transitions"]["detumble_exit_rate_dps"] * DEG
HOLD = aocs["control"]["transitions"]["detumble_exit_hold_s"]
W0 = 14.0 * DEG
INC = 97.39 * DEG
M_ECEF = np.array([math.sin(9.41*DEG)*math.cos(-72.7*DEG),
                   math.sin(9.41*DEG)*math.sin(-72.7*DEG), math.cos(9.41*DEG)])
SIG_B = 50e-9                       # T, magnetometer noise (manual 2.1.1, AOCSState)


def B_eci(t):
    ph = N * t
    rh = np.array([math.cos(ph), math.sin(ph)*math.cos(INC), math.sin(ph)*math.sin(INC)])
    g = WE * t
    Rz = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    mh = Rz @ M_ECEF
    return B0 * (RE / R)**3 * (3 * (mh @ rh) * rh - mh)


def dcm(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w)],
                     [2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w)],
                     [2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y)]])


def qdot(q, w):
    x, y, z, s = q
    wx, wy, wz = w
    return 0.5*np.array([s*wx+y*wz-z*wy, s*wy-x*wz+z*wx, s*wz+x*wy-y*wx, -x*wx-y*wy-z*wz])


def closed_form(I, k=K, mmax=MMAX, Bm=30e-6, w0=W0, eta=2/3):
    Imax = np.linalg.eigvalsh(I).max()
    w_sat = mmax / (k * Bm)
    t_sat = Imax * max(0.0, w0 - w_sat) / (eta * mmax * Bm)
    tau = Imax / (eta * k * Bm**2)
    t_lin = tau * math.log(min(w0, w_sat) / W_EXIT)
    return dict(w_sat_dps=w_sat/DEG, t_sat=t_sat, tau=tau, t_lin=t_lin, t=t_sat+t_lin)


def rk4_detumble(I, k=K, rod_mask=(1, 1, 1), sensor=False, seed=0, tmax=5*P,
                 h=0.5, keep=10, check_power=False):
    """Rigid-body detumble. sensor=True uses the simulator's pipeline."""
    rng = np.random.default_rng(seed)
    Iinv = np.linalg.inv(I)
    q = np.array([0.0, 0.0, 0.0, 1.0])
    w = W0 * np.ones(3) / math.sqrt(3)
    mask = np.array(rod_mask, float)
    t, hold, t_exit = 0.0, 0.0, None
    Bprev, filt, held, n_step = None, np.zeros(3), None, 0
    trace, mbar, pw_max = [], [], -np.inf
    while t < tmax:
        Bb = dcm(q) @ B_eci(t)
        if not sensor:
            Bdot = (Bb - Bprev) / h if Bprev is not None else -np.cross(w, Bb)
            Bprev = Bb
            mc = -k * Bdot
        else:
            if n_step % 2 == 0:                      # magnetometer once per 1 s tick
                held = Bb + rng.normal(0, SIG_B, 3)
            if Bprev is not None:
                filt = 0.7 * filt + 0.3 * (held - Bprev) / h
            Bprev = held.copy()
            mc = -k * filt
        mc = mc * mask
        mx = np.abs(mc).max()
        if mx > MMAX:
            mc *= MMAX / mx
        tau = np.cross(mc, Bb)
        if check_power:
            pw_max = max(pw_max, float(w @ tau))
        mbar.append(np.linalg.norm(mc))

        def f(qq, ww):
            return qdot(qq, ww), Iinv @ (tau - np.cross(ww, I @ ww))
        k1q, k1w = f(q, w); k2q, k2w = f(q+h/2*k1q, w+h/2*k1w)
        k3q, k3w = f(q+h/2*k2q, w+h/2*k2w); k4q, k4w = f(q+h*k3q, w+h*k3w)
        q = q + h/6*(k1q+2*k2q+2*k3q+k4q); q /= np.linalg.norm(q)
        w = w + h/6*(k1w+2*k2w+2*k3w+k4w)
        t += h; n_step += 1
        if n_step % keep == 0:
            Bh = Bb / np.linalg.norm(Bb)
            trace.append((t, np.linalg.norm(w)/DEG, abs(w @ Bh)/DEG))
        hold = hold + h if np.linalg.norm(w) < W_EXIT else 0.0
        if hold >= HOLD:
            t_exit = t
            break
    return dict(t_exit=t_exit, trace=trace, m_mean=float(np.mean(mbar)),
                pw_max=pw_max)


def noise_pipeline(nsteps=200000, h=0.5, seed=3):
    """sigma and correlation time of the filtered B-dot noise (per axis)."""
    rng = np.random.default_rng(seed)
    filt, prev, held, out = 0.0, None, 0.0, []
    for i in range(nsteps):
        if i % 2 == 0:
            held = rng.normal(0, SIG_B)
        if prev is not None:
            filt = 0.7 * filt + 0.3 * (held - prev) / h
        prev = held
        out.append(filt)
    x = np.array(out[100:])
    s = x.std()
    ac = [np.mean(x[:-j] * x[j:]) / s**2 if j else 1.0 for j in range(0, 40)]
    t_c = h * (1 + 2 * sum(ac[1:]))         # integral time scale (two-sided)
    return s, t_c, ac


def main():
    res = {}
    print(f"orbit radius {R/1e3:.1f} km, n = {N:.4e} rad/s, period(TLE) {P:.0f} s")
    for name, I, mask in (("stowed", I_STOW, (1, 1, 1)), ("deployed", I_DEP, (1, 1, 1))):
        cf = closed_form(I)
        print(f"[{name}] closed form: w_sat {cf['w_sat_dps']:.2f} deg/s, saturated "
              f"{cf['t_sat']:.0f} s, tau {cf['tau']:.0f} s, linear {cf['t_lin']:.0f} s, "
              f"total {cf['t']:.0f} s = {cf['t']/P:.2f} orbit")
        res[f"cf_{name}"] = cf
    # one rod failed: eta drops; closed form with eta = 1/3 is a crude bound
    cf1 = closed_form(I_STOW, eta=1/3)
    print(f"[one rod failed] closed form with eta = 1/3: {cf1['t']:.0f} s")
    res["cf_rod"] = cf1

    cases = [("stowed", I_STOW, (1, 1, 1), False),
             ("deployed", I_DEP, (1, 1, 1), False),
             ("rodX_failed", I_STOW, (0, 1, 1), False),
             ("rodZ_failed", I_STOW, (1, 1, 0), False),
             ("stowed_sensor", I_STOW, (1, 1, 1), True)]
    for name, I, mask, sens in cases:
        r = rk4_detumble(I, rod_mask=mask, sensor=sens, check_power=(name == "stowed"))
        te = r["t_exit"]
        print(f"[RK4 {name}] exit {te if te is None else round(te)} s"
              f"{'' if te is None else f' = {te/P:.2f} orbit'}; mean |m| {r['m_mean']:.2f} A m2"
              + (f"; max w.tau {r['pw_max']:.2e} W" if name == "stowed" else ""))
        res[f"rk4_{name}"] = dict(t_exit=te, m_mean=r["m_mean"], pw_max=r["pw_max"],
                                  trace=r["trace"])
    # gain dependence of the ideal law (no noise): k sweep
    sweep = {}
    for k in (2e5, 5e5, 1.5e6, 4e6):
        r = rk4_detumble(I_STOW, k=k, keep=1000)
        sweep[k] = r["t_exit"]
        print(f"[RK4 ideal, k = {k:.1e}] exit {r['t_exit']:.0f} s")
    res["ideal_sweep"] = {str(k): v for k, v in sweep.items()}
    sweep_n = {}
    for k in (5e5, 1.5e6, 4e6):
        r = rk4_detumble(I_STOW, k=k, sensor=True, keep=1000)
        sweep_n[k] = r["t_exit"]
        print(f"[RK4 sensor pipeline, k = {k:.1e}] exit {r['t_exit']}")
    res["sensor_sweep"] = {str(k): v for k, v in sweep_n.items()}

    # noise of filtered B-dot and the rate floor
    s, tc, ac = noise_pipeline()
    raw = math.sqrt(2) * SIG_B / 1.0
    print(f"filtered B-dot noise sigma {s:.3e} T/s per axis (raw 1 s difference "
          f"{raw:.3e}); integral time scale {tc:.2f} s")
    Bm, Imax, eta = 30e-6, 0.180, 2/3
    floors = {}
    for k in (2e5, 5e5, 1.5e6, 4e6):
        sig_tau = k * s * Bm * math.sqrt(2/3)          # torque noise per axis
        S = sig_tau**2 * tc                             # two-sided PSD x 2pi
        a = eta * k * Bm**2 / Imax
        w_rms = math.sqrt(3 * S / (2 * a * Imax**2))    # three axes
        floors[k] = w_rms / DEG
        print(f"k = {k:.1e}: torque noise {sig_tau:.2e} N m, damping rate a "
              f"{a:.2e} 1/s, rate floor (rms |w|) {w_rms/DEG:.3f} deg/s, "
              f"noise dipole {k*s:.2f} A m2")
    res["noise"] = dict(sigma=s, t_c=tc, raw=raw, floors={str(k): v for k, v in floors.items()})
    # equal signal and noise
    w_eq = s / Bm
    print(f"rate at which |Bdot| signal (w B) equals the noise: {w_eq/DEG:.3f} deg/s")
    res["w_eq_dps"] = w_eq / DEG

    # phase lag of the estimate: half-sample delay of the 1 s difference + IIR
    tau_f = 0.5 * 0.7 / 0.3
    def lag(wr, dt_s=1.0):
        return wr * dt_s / 2 + math.atan(wr * tau_f)
    lag14 = lag(W0)
    print(f"IIR time constant {tau_f:.2f} s; lag at 14 deg/s {lag14/DEG:.1f} deg "
          f"(cos {math.cos(lag14):.3f})")
    from scipy.optimize import brentq
    w90 = brentq(lambda x: lag(x) - math.pi/2, 1e-3, 10.0)
    print(f"rate at which the lag reaches 90 deg (no damping): {w90/DEG:.1f} deg/s")
    res["lag"] = dict(tau_f=tau_f, lag14_deg=lag14/DEG, cos14=math.cos(lag14), w90_dps=w90/DEG)
    # field magnitude along the orbit
    Bs = np.array([np.linalg.norm(B_eci(t)) for t in np.linspace(0, P, 2000)])
    print(f"|B| along the orbit {Bs.min()*1e6:.1f} .. {Bs.max()*1e6:.1f} uT, "
          f"mean {Bs.mean()*1e6:.1f} uT, rms {math.sqrt((Bs**2).mean())*1e6:.1f} uT")
    res["B"] = dict(min=Bs.min(), max=Bs.max(), mean=Bs.mean(), rms=math.sqrt((Bs**2).mean()))
    json.dump(res, open(HERE / "out" / "ch09_bdot.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()

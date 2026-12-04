#!/usr/bin/env python3
"""S1 Ch. 9 -- shock response spectra (Section 9.6, WE 9.4).

1. SRS routine: maximax absolute acceleration of base-excited SDOF oscillators, exact
   ZOH discretisation (scipy.signal.lsim).
2. Validation: half-sine pulse against the closed-form undamped residual spectrum
   A_res = wn A (pi/T) 2|cos(wn T/2)| / |(pi/T)^2 - wn^2|, and its low-frequency limit
   4 A T fn (velocity-change asymptote).
3. WE 9.4: a synthetic separation-type shock built from damped sinusoids, matched
   iteratively at Q = 10 to the RPUG Table 4-5 interface SRS breakpoints as used in
   E-05 (30 g at 100 Hz, 1000 g from 1000 to 10 000 Hz).
Writes analysis/out/ch09_srs.json.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import signal

from ch09_psd import G0, save

SPEC_F = [100.0, 1000.0, 10000.0]
SPEC_A = [30.0, 1000.0, 1000.0]


def spec_at(f):
    return np.exp(np.interp(np.log(f), np.log(SPEC_F), np.log(SPEC_A)))


def srs(t, a, fn_list, Q):
    out = []
    z = 1 / (2 * Q)
    dt = t[1] - t[0]
    for fn in fn_list:
        wn = 2 * math.pi * fn
        # extend record by 3 natural periods of free decay (zero input) to capture residual peaks
        n_ext = int(3.0 / fn / dt) + 1
        tt = np.arange(len(t) + n_ext) * dt
        aa = np.concatenate([a, np.zeros(n_ext)])
        sys = signal.lti([2 * z * wn, wn**2], [1.0, 2 * z * wn, wn**2])
        _, y, _ = signal.lsim(sys, aa, tt)
        out.append(float(np.max(np.abs(y))))
    return np.array(out)


def halfsine_check():
    A, T = 100.0, 1.0e-3          # 100 g, 1 ms half-sine (illustrative)
    fs = 2.0e6
    t = np.arange(0, 0.05, 1 / fs)
    a = np.where(t < T, A * np.sin(math.pi * t / T), 0.0)
    fns = np.array([20.0, 50.0, 100.0, 200.0, 300.0, 1000.0, 3000.0, 10000.0])
    s_und = srs(t, a, fns, 1e5)
    s_q10 = srs(t, a, fns, 10.0)
    wn = 2 * np.pi * fns
    res_cf = wn * A * (math.pi / T) * 2 * np.abs(np.cos(wn * T / 2)) / np.abs((math.pi / T)**2 - wn**2)
    return {"A_g": A, "T_s": T, "fn": fns.tolist(), "srs_undamped": s_und.tolist(),
            "srs_q10": s_q10.tolist(), "residual_closed_form": res_cf.tolist(),
            "lowfreq_asymptote": (4 * A * T * fns).tolist()}


def wavelet(t, f, A, N, d):
    """Smallwood-type wavelet: A sin(2 pi f tau / N) sin(2 pi f tau), 0 <= tau <= N/(2f), N odd.
    Zero net velocity and displacement, so the synthetic record has no residual drift."""
    tau = t - d
    on = (tau >= 0) & (tau <= N / (2 * f))
    return np.where(on, A * np.sin(2 * np.pi * f * tau / N) * np.sin(2 * np.pi * f * tau), 0.0)


def synth_shock():
    fs = 200e3
    t = np.arange(0, 0.04, 1 / fs)
    fc = np.geomspace(100, 10000, 25)
    Nw = np.where(fc < 300, 5, np.where(fc < 2000, 11, 21))
    rng = np.random.default_rng(1)
    delay = rng.uniform(0, 3e-3, len(fc))
    amp = spec_at(fc) * 0.3
    hist = []
    for it in range(20):
        a = sum(wavelet(t, f, A, N, d) for f, A, N, d in zip(fc, amp, Nw, delay))
        s = srs(t, a, fc, 10.0)
        ratio = spec_at(fc) / s
        hist.append(float(np.max(np.abs(np.log10(ratio)))) * 20)
        amp = amp * ratio**0.8
    fchk = np.geomspace(100, 10000, 41)
    s_chk = srs(t, a, fchk, 10.0)
    dev_db = 20 * np.log10(s_chk / spec_at(fchk))
    # velocity change and peak velocity of the synthetic record
    v = np.cumsum(a) * G0 / fs
    return {"fc": fc.tolist(), "f_check": fchk.tolist(), "srs_check": s_chk.tolist(),
            "spec_check": spec_at(fchk).tolist(), "dev_db_max": float(dev_db.max()),
            "dev_db_min": float(dev_db.min()), "iter_maxdev_db": hist,
            "peak_accel_g": float(np.max(np.abs(a))), "final_velocity_m_s": float(v[-1]),
            "peak_velocity_m_s": float(np.max(np.abs(v))),
            "t": t[:4000].tolist(), "a": a[:4000].tolist(),
            "pv_1000Hz_m_s": 1000 * G0 / (2 * math.pi * 1000.0),
            "pv_100Hz_m_s": 30 * G0 / (2 * math.pi * 100.0)}


def damped_sine_attempt():
    """First attempt kept for the text: plain decaying sinusoids (non-zero net velocity)."""
    fs = 200e3
    t = np.arange(0, 0.04, 1 / fs)
    fc = np.geomspace(100, 10000, 25)
    amp = spec_at(fc) * 0.3
    delay = np.linspace(0, 2e-3, len(fc))
    for it in range(12):
        a = np.zeros_like(t)
        for f, A, d in zip(fc, amp, delay):
            tt = np.clip(t - d, 0, None)
            a += np.where(t >= d, A * np.exp(-0.05 * 2 * np.pi * f * tt) * np.sin(2 * np.pi * f * tt), 0.0)
        s = srs(t, a, fc, 10.0)
        amp = amp * (spec_at(fc) / s)**0.8
    fchk = np.geomspace(100, 10000, 41)
    dev = 20 * np.log10(srs(t, a, fchk, 10.0) / spec_at(fchk))
    v = np.cumsum(a) * G0 / fs
    return {"dev_db_max": float(dev.max()), "dev_db_min": float(dev.min()), "final_velocity_m_s": float(v[-1])}


def main():
    res = {"halfsine": halfsine_check(), "we94": synth_shock(), "damped_sine_attempt": damped_sine_attempt()}
    save("ch09_srs", res)
    return res


if __name__ == "__main__":
    r = main()
    h = r["halfsine"]
    for f, a, b, c, d in zip(h["fn"], h["srs_undamped"], h["residual_closed_form"], h["lowfreq_asymptote"], h["srs_q10"]):
        print(f"fn {f:7.0f}: undamped {a:8.3f} residual_cf {c if False else b:8.3f} 4ATf {c:8.3f} Q10 {d:8.3f}")
    w = r["we94"]
    print("dev dB", w["dev_db_min"], w["dev_db_max"], "iters", [round(x, 2) for x in w["iter_maxdev_db"]])
    print("peak", w["peak_accel_g"], "vfinal", w["final_velocity_m_s"], "vpeak", w["peak_velocity_m_s"], "PV", w["pv_100Hz_m_s"], w["pv_1000Hz_m_s"])

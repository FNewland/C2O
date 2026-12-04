#!/usr/bin/env python3
"""S1 Ch. 9 -- sine response through resonance and sweep-rate effects (Section 9.5).

Cases: (a) imager mode 300 Hz, Q 10, under the 0.25 g signature survey at 2 oct/min
[E-04]; (b) a Q 25 mode at 80 Hz swept at 4 oct/min (problem 5); (c) a 100 Hz
spacecraft mode, Q 10, under 1.25 x 1.4 g at 4 oct/min (ECSS protoflight sine logic,
taught only: RPUG does not require sine testing of containerised CubeSats).
Method: exact discrete-time (ZOH) response of the base-excited SDOF to a logarithmic
chirp; steady-state check Q x input. Writes analysis/out/ch09_sine.json.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import signal

from ch09_psd import save


def sweep_response(fn, Q, A_g, R_oct_min, f_lo, f_hi, ppc=40):
    R = R_oct_min / 60.0                       # oct/s
    T = math.log2(f_hi / f_lo) / R
    fs = ppc * f_hi
    t = np.arange(0.0, T, 1.0 / fs)
    phi = 2 * math.pi * f_lo * (2.0 ** (R * t) - 1.0) / (R * math.log(2.0))
    a_b = A_g * np.sin(phi)
    wn, z = 2 * math.pi * fn, 1 / (2 * Q)
    # absolute acceleration of the mass: (2 z wn s + wn^2)/(s^2 + 2 z wn s + wn^2) * a_b
    sys = signal.lti([2 * z * wn, wn**2], [1.0, 2 * z * wn, wn**2])
    _, y, _ = signal.lsim(sys, a_b, t)
    k = int(np.argmax(np.abs(y)))
    f_at_peak = f_lo * 2.0 ** (R * t[k])
    steady = A_g * math.sqrt(1 + (2 * z) ** 2) / (2 * z)  # |H| at r = 1
    # time and cycles spent inside the half-power band
    bw = fn / Q
    t_hp = math.log2((fn + bw / 2) / (fn - bw / 2)) / R
    return {"fn_Hz": fn, "Q": Q, "A_g": A_g, "R_oct_min": R_oct_min, "sweep_s": T,
            "peak_g": float(np.abs(y[k])), "steady_g": steady, "ratio": float(np.abs(y[k]) / steady),
            "f_at_peak_Hz": float(f_at_peak), "t_halfpower_s": t_hp, "cycles_halfpower": fn * t_hp,
            "eta_Q2_fdot_over_fn2": Q**2 * R * math.log(2) / fn}


def main():
    res = {}
    res["a_imager_survey"] = sweep_response(300.0, 10.0, 0.25, 2.0, 200.0, 450.0)
    res["b_q25_80Hz_4oct"] = sweep_response(80.0, 25.0, 1.0, 4.0, 50.0, 130.0, ppc=60)
    res["c_sc_100Hz_pf"] = sweep_response(100.0, 10.0, 1.25 * 1.4, 4.0, 60.0, 160.0, ppc=60)
    res["c_sc_100Hz_pf_Q25"] = sweep_response(100.0, 25.0, 1.25 * 1.4, 4.0, 60.0, 160.0, ppc=60)
    # quasi-static amplification of a 300 Hz imager mode at the top of the 5-100 Hz sine band
    r = 100.0 / 300.0
    z = 0.05
    H = math.sqrt((1 + (2 * z * r)**2) / ((1 - r**2)**2 + (2 * z * r)**2))
    res["imager_at_100Hz_sine"] = {"H": H, "resp_g_1p5": 1.5 * H, "resp_g_1p4": 1.4 * H}
    # sine displacement at 5 Hz for 1.4 g (cross-reference to Ch. 2)
    res["disp_5Hz_1p4g_mm_pk"] = 1.4 * 9.80665 / (2 * math.pi * 5.0)**2 * 1e3
    save("ch09_sine", res)
    return res


if __name__ == "__main__":
    r = main()
    for k, v in r.items():
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()} if isinstance(v, dict) else round(v, 3))

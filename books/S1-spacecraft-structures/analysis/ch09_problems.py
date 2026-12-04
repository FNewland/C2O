#!/usr/bin/env python3
"""S1 Ch. 9 -- numerical answers to the end-of-chapter problems.
Writes analysis/out/ch09_problems.json."""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.linalg import eigh
from scipy.special import gamma

from ch09_psd import G0, OUT, T2_abs, envelope, grms_num, miles, save


def main():
    r = {}
    fq = np.geomspace(20, 2000, 40001)
    # P1 flat 0.04 g2/Hz, 300 Hz, Q 10: Miles vs exact over 20-2000 Hz and over 0-infinity
    flat = np.full_like(fq, 0.04)
    r["p1"] = {"miles": miles(300, 10, 0.04), "exact_20_2000": grms_num(fq, T2_abs(fq, 300, 10) * flat)}
    fw = np.linspace(0.01, 60000, 2_000_001)
    r["p1"]["exact_0_60k"] = math.sqrt(np.trapezoid(T2_abs(fw, 300, 10) * 0.04, fw))
    # exact closed form of the integral of |T|^2 over 0..inf: (pi/2) fn Q (1 + 4 zeta^2)
    r["p1"]["exact_closed_inf"] = math.sqrt(math.pi / 2 * 300 * 10 * 0.04 * (1 + 4 * 0.05**2))
    # P2 from ch09_random_response
    rr = json.load(open(OUT / "ch09_random_response.json"))
    r["p2"] = {"interior": rr["miles_error_mpe_interior"], "bands": rr["miles_error"]["mpe"]["bands_err_gt10"]}
    # P3 0.3 kg at 500 Hz Q 15 on the envelope
    a = float(np.interp(500, fq, envelope(fq)))
    g = miles(500, 15, a)
    r["p3"] = {"asd": a, "grms": g, "g3s": 3 * g, "F3s_N": 3 * g * 0.3 * G0}
    # P4 Rayleigh damage: sigma 40 MPa rms, nu0 250 Hz, 60 s, N S^5 = 1e6 * (100 MPa)^5
    b, C = 5.0, 1e6 * (100e6)**5
    s, n = 40e6, 250 * 60
    D = n / C * (math.sqrt(2) * s)**b * gamma(1 + b / 2)
    d_st = sum(fr * n / (C / (k * s)**b) for k, fr in ((1, 0.683), (2, 0.271), (3, 0.0433)))
    r["p4"] = {"D_rayleigh": D, "D_steinberg": d_st, "life_s_rayleigh": 60 / D, "life_used_x4_pct": 100 * 4 * D}
    # P5, P6 from ch09_sine / ch09_srs
    sn = json.load(open(OUT / "ch09_sine.json"))["b_q25_80Hz_4oct"]
    r["p5"] = {k: sn[k] for k in ("eta_Q2_fdot_over_fn2", "ratio", "cycles_halfpower", "t_halfpower_s")}
    hs = json.load(open(OUT / "ch09_srs.json"))["halfsine"]
    r["p6"] = {"fn": hs["fn"][1], "srs_undamped": hs["srs_undamped"][1], "asymptote": hs["lowfreq_asymptote"][1],
               "closed_residual": hs["residual_closed_form"][1], "srs_q10": hs["srs_q10"][1]}
    r["p7"] = {"pv_1000Hz_m_s": json.load(open(OUT / "ch09_srs.json"))["we94"]["pv_1000Hz_m_s"]}
    # P8 2-DOF chain: base - k1 - m1 - k2 - m2; modal damping zeta 0.05; flat 0.04 g2/Hz
    m1, m2, k1, k2, z = 1.0, 0.5, 4.0e6, 1.0e6, 0.05
    M = np.diag([m1, m2])
    K = np.array([[k1 + k2, -k2], [-k2, k2]])
    w2, V = eigh(K, M)
    wn = np.sqrt(w2)
    gam = V.T @ M @ np.ones(2)
    meff = gam**2
    om = 2 * np.pi * fq
    Hm = 1 + (V[1, :][None, :] * gam[None, :] * om[:, None]**2 /
              (wn[None, :]**2 - om[:, None]**2 + 2j * z * wn[None, :] * om[:, None])).sum(axis=1)
    Cm = M @ V @ np.diag(2 * z * wn) @ V.T @ M
    Hd = np.zeros(len(fq), complex)
    for i, o in enumerate(om):
        A = K - o**2 * M + 1j * o * Cm
        u = np.linalg.solve(A, -M @ np.ones(2))
        Hd[i] = 1 - o**2 * u[1]
    r["p8"] = {"f_Hz": (wn / 2 / np.pi).tolist(), "meff_kg": meff.tolist(), "sum_meff": float(meff.sum()),
               "grms_m2_modal": grms_num(fq, np.abs(Hm)**2 * 0.04), "grms_m2_direct": grms_num(fq, np.abs(Hd)**2 * 0.04)}
    save("ch09_problems", r)
    return r


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))

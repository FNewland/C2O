#!/usr/bin/env python3
"""S8 Chapter 8: polarisation mismatch, axial ratio, Faraday rotation and impedance match.

Polarisation loss between two elliptical polarisations (axial ratios r1, r2 as
linear ratios >= 1, sense +1 RH / -1 LH, tilt difference dtau):
  route 1  closed form
           PLF = 1/2 + 2 s r1 r2 / ((1+r1^2)(1+r2^2)) + (r1^2-1)(r2^2-1) cos(2 dtau) / (2 (1+r1^2)(1+r2^2))
  route 2  Jones vectors |<e_rx, e_tx>|^2 (wave and antenna both described as the
           field they radiate; receive antenna conjugated) numerically.
Cases: linear dipole vs circular ground antenna (UHF beacon, ttc.yaml 3.0 dB);
EOSAT-1 S-band pair (patch AR 1, 3, 6 dB vs ground AR 1 dB, worst and best tilt);
the AR that would make 0.3 dB the worst case (ttc.yaml polarization_loss_db).

Faraday rotation (ITU-R P.531): Omega = 2.36e4 B N_T / f^2 rad, B = 5e-5 T, TEC
10 and 100 TECU, at 437.5 and 2025/2200 MHz.

Impedance: |Gamma| = (VSWR-1)/(VSWR+1), return loss, mismatch loss for VSWR 1.2,
1.5, 1.73, 2.0; VSWR that gives the 0.3 dB of E4.
Run: python3 analysis/ch08_polarisation_loss.py  (writes ch08_polarisation_loss.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve()
OUT = HERE.with_suffix(".json")


def ar_lin(ar_db):
    return 10 ** (ar_db / 20)


def plf_closed(r1, r2, same_sense, dtau):
    s = 1 if same_sense else -1
    a = (1 + r1 ** 2) * (1 + r2 ** 2)
    return 0.5 + 2 * s * r1 * r2 / a + (r1 ** 2 - 1) * (r2 ** 2 - 1) * math.cos(2 * dtau) / (2 * a)


def jones(r, sense, tau):
    """Unit Jones vector of an ellipse with axial ratio r (>=1, inf = linear), sense +-1, tilt tau."""
    if math.isinf(r):
        e = np.array([1.0, 0.0], dtype=complex)
    else:
        e = np.array([r, 1j * sense], dtype=complex) / math.sqrt(r ** 2 + 1)
    c, s = math.cos(tau), math.sin(tau)
    return np.array([[c, -s], [s, c]]) @ e


def plf_jones(r1, r2, same_sense, dtau):
    e1 = jones(r1, +1, 0.0)
    e2 = jones(r2, +1 if same_sense else -1, dtau)
    return abs(np.vdot(e2, e1)) ** 2


def loss_db(p):
    return -10 * math.log10(p)


def main():
    r = {}
    inf = float("inf")
    # linear vs circular: closed form with r1 -> large
    r["linear_vs_circular_closed_db"] = loss_db(plf_closed(1e6, 1.0, True, 0.0))
    r["linear_vs_circular_jones_db"] = loss_db(plf_jones(inf, 1.0, True, 0.3))
    # S-band pair
    cases = []
    for ar_sc in (1.0, 3.0, 6.0):
        for ar_gs in (1.0,):
            r1, r2 = ar_lin(ar_sc), ar_lin(ar_gs)
            worst = loss_db(plf_closed(r1, r2, True, math.pi / 2))
            best = loss_db(plf_closed(r1, r2, True, 0.0))
            wj = loss_db(plf_jones(r1, r2, True, math.pi / 2))
            cases.append({"ar_sc_db": ar_sc, "ar_gs_db": ar_gs, "worst_db": worst, "best_db": best,
                          "worst_jones_db": wj})
    r["sband_cases"] = cases
    # AR (both equal) giving 0.3 dB worst case, and AR_sc with ground 1 dB
    r["ar_equal_for_0p3_db"] = brentq(lambda a: loss_db(plf_closed(ar_lin(a), ar_lin(a), True, math.pi / 2)) - 0.3, 0.01, 10)
    r["ar_sc_for_0p3_with_gs1_db"] = brentq(lambda a: loss_db(plf_closed(ar_lin(a), ar_lin(1.0), True, math.pi / 2)) - 0.3, 0.01, 10)
    r["cross_pol_AR1_vs_AR1_db"] = loss_db(plf_closed(ar_lin(1.0), ar_lin(1.0), False, 0.0))   # opposite sense, axes aligned (least isolation)
    # curve for figure: worst-case loss vs spacecraft AR for ground AR 0.5, 1, 3 dB; and best
    grid = np.linspace(0, 20, 201)
    r["curve_ar_db"] = grid.tolist()
    for g in (0.5, 1.0, 3.0):
        r[f"curve_worst_gs{g}"] = [loss_db(plf_closed(ar_lin(a), ar_lin(g), True, math.pi / 2)) for a in grid]
        r[f"curve_best_gs{g}"] = [loss_db(plf_closed(ar_lin(a), ar_lin(g), True, 0.0)) for a in grid]

    # Faraday rotation
    B = 5e-5
    far = {}
    for tecu in (10, 100):
        for f_mhz in (437.5, 2025.0, 2200.0):
            om = 2.36e4 * B * tecu * 1e16 / (f_mhz * 1e6) ** 2
            far[f"{tecu}TECU_{f_mhz}"] = math.degrees(om)
    r["faraday_deg"] = far
    # linear-linear loss for a rotation of 35 deg and 90 deg
    r["lin_lin_loss_35deg_db"] = loss_db(math.cos(math.radians(far["10TECU_437.5"])) ** 2)

    # VSWR
    vs = {}
    for v in (1.2, 1.5, 1.73, 2.0, 3.0):
        g = (v - 1) / (v + 1)
        vs[str(v)] = {"gamma": g, "rl_db": -20 * math.log10(g), "ml_db": -10 * math.log10(1 - g ** 2)}
    r["vswr"] = vs
    r["vswr_for_0p3_db"] = brentq(lambda v: -10 * math.log10(1 - ((v - 1) / (v + 1)) ** 2) - 0.3, 1.01, 5)
    # two VSWR 1.5 mismatches in series, worst phasing (|G| total ~ (2g)/(1+g^2))
    g = 0.2
    gt = (2 * g) / (1 + g * g)
    r["two_vswr1p5_worst_ml_db"] = -10 * math.log10(1 - gt ** 2)

    json.dump(r, open(OUT, "w"), indent=1)
    for k, v in r.items():
        if isinstance(v, float):
            print(f"{k:34s} {v:8.3f}")
    for c in cases:
        print("  ", {k: round(v, 3) for k, v in c.items()})
    print("Faraday", {k: round(v, 1) for k, v in far.items()})
    for k, v in vs.items():
        print("  VSWR", k, {kk: round(vv, 3) for kk, vv in v.items()})


if __name__ == "__main__":
    main()

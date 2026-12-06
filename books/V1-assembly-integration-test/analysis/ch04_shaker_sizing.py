#!/usr/bin/env python3
"""V1 Chapter 4 -- shaker sizing for the EOSAT-1 protoflight vibration test.

    python3 books/V1-assembly-integration-test/analysis/ch04_shaker_sizing.py

Inputs: the EOSAT-1 protoflight random envelope (V1-X03, 8.19 grms, from
ch03_test_levels.py), the protoflight sine level 1.25 x 1.5 g (SPX-RPUG Table
4-2, GEVS Table 2.2-2), a 25 kg moving mass [ASSUMPTION V1-X14] and a 25.4 mm
peak-to-peak shaker stroke [ASSUMPTION NUMBERS H2.3].

Checks: random and sine force demands computed separately (the larger
governs); random displacement by numerical integration of ASD/(2 pi f)^4
checked against the closed-form value for the flat-ASD limiting case.
"""
from __future__ import annotations

import math

import numpy as np

from ch03_test_levels import envelope, grms_fn, asd_at, GEVS_WM, G0

M_MOVING = 25.0         # kg: spacecraft 12.378 + test pod, adapter, head expander [ASSUMPTION V1-X14]
STROKE_PP = 25.4e-3     # m peak-to-peak [ASSUMPTION]
A_SINE = 1.25 * 1.5     # g, protoflight lateral


def random_motion(asd_fn, f1=20.0, f2=2000.0, n=400_001):
    f = np.geomspace(f1, f2, n)
    a = asd_fn(f) * G0 ** 2                     # (m/s^2)^2/Hz
    w = 2 * math.pi * f
    a_rms = math.sqrt(np.trapezoid(a, f))
    v_rms = math.sqrt(np.trapezoid(a / w ** 2, f))
    d_rms = math.sqrt(np.trapezoid(a / w ** 4, f))
    return a_rms, v_rms, d_rms


def flat_closed_form(p, f1, f2):
    """d_rms for a flat ASD p (g^2/Hz): integral of p g0^2 /(2 pi f)^4 df."""
    return math.sqrt(p * G0 ** 2 / (2 * math.pi) ** 4 * (f1 ** -3 - f2 ** -3) / 3)


def size(mass, grms_level, a_sine, label):
    f_rms = mass * grms_level * G0
    f_sine = mass * a_sine * G0
    print(f"{label}: m={mass:.1f} kg  random {f_rms/1e3:.2f} kN rms, 3-sigma {3*f_rms/1e3:.2f} kN;"
          f" sine {f_sine/1e3:.2f} kN peak; governing {'random' if 3*f_rms > f_sine else 'sine'}")
    return f_rms, f_sine


def main():
    g = grms_fn(envelope)
    print(f"envelope {g:.2f} grms")
    f_rms, f_sine = size(M_MOVING, g, A_SINE, "EOSAT-1")
    a_rms, v_rms, d_rms = random_motion(envelope)
    print(f"random: a_rms {a_rms/G0:.2f} g, v_rms {v_rms*1e3:.1f} mm/s, d_rms {d_rms*1e3:.3f} mm,"
          f" 3-sigma p-p {6*d_rms*1e3:.2f} mm (stroke {STROKE_PP*1e3:.1f} mm p-p)")
    # check: flat ASD limiting case
    p = 0.04
    d_num = random_motion(lambda f: p * np.ones_like(f))[2]
    d_cf = flat_closed_form(p, 20, 2000)
    print(f"check flat 0.04 g2/Hz: numerical d_rms {d_num*1e3:.4f} mm, closed form {d_cf*1e3:.4f} mm")
    assert abs(d_num - d_cf) / d_cf < 1e-4
    # share of d_rms^2 below 40 Hz
    f = np.geomspace(20, 2000, 400001); a = envelope(f) * G0 ** 2 / (2 * math.pi * f) ** 4
    lo = np.trapezoid(np.where(f < 40, a, 0), f) / np.trapezoid(a, f)
    print(f"share of displacement mean-square below 40 Hz: {lo*100:.0f} %")
    # sine displacement and velocity
    for fz in (5.0, 6.06, 10.0):
        d = A_SINE * G0 / (2 * math.pi * fz) ** 2
        v = A_SINE * G0 / (2 * math.pi * fz)
        print(f"sine {fz:5.2f} Hz: d {d*1e3:.1f} mm 0-pk ({2*d*1e3:.1f} p-p), v {v:.3f} m/s")
    fc = math.sqrt(A_SINE * G0 / (STROKE_PP / 2)) / (2 * math.pi)
    print(f"crossover for {STROKE_PP*1e3:.1f} mm p-p: {fc:.2f} Hz; full-profile stroke needed"
          f" {2*A_SINE*G0/(2*math.pi*5)**2*1e3:.1f} mm p-p")
    # Problem 4.2: 12U 24 kg + 9 kg dispenser + 6 kg fixture and expander [ASSUMPTION]
    size(24 + 9 + 6, g, A_SINE, "P4.2 12U")
    # sensitivity: moving mass 20-30 kg
    for m in (20, 25, 30):
        print(f"  m={m} kg -> 3-sigma random {3*m*g*G0/1e3:.2f} kN")


if __name__ == "__main__":
    main()

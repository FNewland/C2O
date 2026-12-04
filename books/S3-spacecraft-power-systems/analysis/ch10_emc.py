#!/usr/bin/env python3
"""S3 chapter 10 -- conducted emission of a point-of-load converter and the
magnetic moment of EPS current loops.

Part 1. Input current of a 15 W POL buck (FPA cooler unit) taking 28.8 V from
the bus and making 5 V [ASSUMPTION: unit-internal rail], f_sw 300 kHz,
edge time 20 ns [ASSUMPTION]. The switch current is a trapezoidal pulse
train of height I_out and duty D; its Fourier harmonics are
    I_n = 2 I_out D |sinc(n D)| |sinc(n f t_r)|   (sinc x = sin(pi x)/(pi x)).
The harmonic current reaching the bus (measured into a 50 ohm line
impedance stabilisation network, LISN) is computed for
  (a) a 10 uF ceramic input capacitor (ESR 10 mOhm) only, and
  (b) the same plus a series 4.7 uH / shunt 10 uF (ESR 10 mOhm) LC stage.
Converter efficiency inside the unit 0.88 (EXT-S3-08 [ASSUMPTION]).
The limit line drawn on the figure is ILLUSTRATIVE (not ECSS-E-ST-20-07's).

Part 2. Magnetic moment m = I A of
  battery supply/return loop: 0.80 A (22.9 W / 28.8 V), conductors 20 mm
  apart over 150 mm [ASSUMPTION], untwisted;
  one wing string loop: string current 0.423 A (ch10_harness), return
  routed along the far edge so the loop encloses half a 209 x 342 mm panel
  (eps.yaml comment) [ASSUMPTION, worst case];
compared with the aocs.yaml residual dipole |m| = 0.011 A m2 and the
magnetorquer capacity 1.6 A m2; torque at B = 30 uT (aocs.yaml comment).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

P_OUT_UNIT = 15.0 * 0.88       # 15 W drawn from the bus, 0.88 efficient
V_IN, V_OUT = 28.8, 5.0
F_SW, T_R = 300e3, 20e-9
C1, ESR1 = 10e-6, 0.010
LF, C2, ESR2 = 4.7e-6, 10e-6, 0.010
R_LISN = 50.0


def sinc(x):
    return np.sinc(x)


def main():
    i_out = P_OUT_UNIT / V_OUT
    d = V_OUT / V_IN / 0.95        # small allowance for losses in duty
    n = np.arange(1, 201)
    f = n * F_SW
    i_n = 2 * i_out * d * np.abs(sinc(n * d)) * np.abs(sinc(n * F_SW * T_R))
    w = 2 * np.pi * f
    zc1 = ESR1 + 1 / (1j * w * C1)
    h_a = np.abs(zc1 / (zc1 + R_LISN))
    zc2 = ESR2 + 1 / (1j * w * C2)
    # two stages: switch current into C1 || (L + (C2 || LISN))
    z_tail = 1j * w * LF + zc2 * R_LISN / (zc2 + R_LISN)
    i_into_tail = zc1 / (zc1 + z_tail)
    i_lisn = i_into_tail * zc2 / (zc2 + R_LISN)
    h_b = np.abs(i_lisn)
    to_dbua = lambda i: 20 * np.log10(np.maximum(i, 1e-12) / 1e-6)
    res = {"i_out_A": i_out, "duty": d, "I1_switch_A": float(i_n[0]),
           "fundamental_dBuA_a": float(to_dbua(i_n[0] * h_a[0])),
           "fundamental_dBuA_b": float(to_dbua(i_n[0] * h_b[0])),
           "filter_attenuation_dB_at_fsw": float(20 * np.log10(h_a[0] / h_b[0])),
           "LC_resonance_Hz": 1 / (2 * math.pi * math.sqrt(LF * C2))}
    spec = {"f": f.tolist(), "a": to_dbua(i_n * h_a).tolist(), "b": to_dbua(i_n * h_b).tolist()}

    i_bat = 22.9 / 28.8
    m_bat = i_bat * 0.020 * 0.150
    i_str = 0.423
    a_half = 0.5 * 0.209 * 0.342
    m_str = i_str * a_half
    b = 30e-6
    res.update({"i_bat_A": i_bat, "m_battery_loop_Am2": m_bat, "m_string_loop_Am2": m_str,
                "m_residual_aocs_Am2": math.sqrt(0.008**2 + 0.005**2 + 0.006**2),
                "torque_string_loop_Nm": m_str * b, "torque_residual_Nm":
                math.sqrt(0.008**2 + 0.005**2 + 0.006**2) * b,
                "ratio_string_to_residual": m_str / math.sqrt(0.008**2 + 0.005**2 + 0.006**2)})
    (OUT / "ch10_emc.json").write_text(json.dumps({"summary": res, "spectrum": spec}))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""S3 chapter 9 -- bus impedance and constant-power-load stability on EOSAT-1.

The battery-clamped bus is a battery branch (R_b + j w L_b) in parallel with
the bus capacitance (C_bus with ESR) and the MPPT converters. A current-mode
series MPPT behaves as a current source at the bus (high output impedance),
so it does not lower the bus impedance; the battery and the capacitor do.

Loads behind point-of-load (POL) converters draw constant power, so their
small-signal input resistance is negative, R_in = -V^2/P. The Middlebrook
condition asks |Z_bus| << |Z_in| over the POL converters' control bandwidth;
here a 6 dB margin is imposed: |Z_bus| <= |V^2/P| / 2.

Inputs:
  bus minimum 24.0 V (eps.yaml soc_0_v); imaging load 26.5 W (O1 log, H4.3
  context: nominal_imaging 26.47 W); largest single POL load 15 W (FPA cooler
  or AOCS FINE, eps.yaml / aocs.yaml)
  battery: R0 0.32 ohm (EXT-S3-05 [ASSUMPTION]); config 0.05 ohm as a variant
  battery-to-bus harness 30 mOhm, loop inductance 0.5 uH [ASSUMPTION]
  bus capacitance 220 uF, ESR 50 mOhm [ASSUMPTION]
  POL input filter of the 15 W unit: L 10 uH, C 22 uF, damping R 0.5 ohm in
  series with a 47 uF damping capacitor [ASSUMPTION]
Outputs: impedance curves, minimum margin, filter peak; out/ch09_stability.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

V_MIN = 24.0
P_BUS = 26.5
P_UNIT = 15.0
R_H, L_B = 0.030, 0.5e-6
C_BUS, ESR = 220e-6, 0.050
LF, CF, RD, CD = 10e-6, 22e-6, 0.5, 47e-6


def z_bus(f, r_bat):
    w = 2 * np.pi * f
    zb = r_bat + R_H + 1j * w * L_B
    zc = ESR + 1 / (1j * w * C_BUS)
    return zb * zc / (zb + zc)


def z_filter_out(f, z_src):
    """Output impedance of the POL input filter seen by the converter."""
    w = 2 * np.pi * f
    zl = 1j * w * LF + z_src
    zc = 1 / (1j * w * CF)
    zd = RD + 1 / (1j * w * CD)
    zpar = 1 / (1 / zc + 1 / zd)
    return zl * zpar / (zl + zpar)


def main():
    f = np.logspace(1, 6, 1001)
    r_neg_bus = V_MIN ** 2 / P_BUS
    r_neg_unit = V_MIN ** 2 / P_UNIT
    res = {"R_in_bus_ohm": r_neg_bus, "R_in_unit_ohm": r_neg_unit,
           "mask_bus_ohm": r_neg_bus / 2, "mask_unit_ohm": r_neg_unit / 2}
    curves = {"f": f.tolist()}
    for name, rb in (("R0_0p32", 0.32), ("R0_0p05_config", 0.05)):
        z = np.abs(z_bus(f, rb))
        curves[name] = z.tolist()
        res[f"Zbus_max_{name}"] = float(z.max())
        res[f"Zbus_dc_{name}"] = float(z[0])
        res[f"margin_dB_{name}"] = float(20 * np.log10((r_neg_bus / 2) / z.max()) + 20 * math.log10(2))
        zf = np.abs(z_filter_out(f, z_bus(f, rb)))
        curves[f"filter_{name}"] = zf.tolist()
        res[f"filter_peak_ohm_{name}"] = float(zf.max())
        res[f"filter_peak_f_Hz_{name}"] = float(f[int(np.argmax(zf))])
        res[f"filter_margin_dB_{name}"] = float(20 * np.log10(r_neg_unit / zf.max()))
    # undamped filter for comparison
    w = 2 * np.pi * f
    zl = 1j * w * LF
    zc = 1 / (1j * w * CF)
    zu = np.abs(zl * zc / (zl + zc + 1e-30) + 0)
    res["undamped_char_impedance_ohm"] = math.sqrt(LF / CF)
    res["filter_resonance_Hz"] = 1 / (2 * math.pi * math.sqrt(LF * CF))
    # ripple: 1 A pk-pk of ripple current from a converter at 150 kHz into the bus
    z150 = abs(z_bus(150e3, 0.32))
    res["Zbus_150kHz_ohm"] = z150
    res["ripple_mVpp_per_App_150kHz"] = 1000 * z150
    (OUT / "ch09_stability.json").write_text(json.dumps({"summary": res, "curves": curves}))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

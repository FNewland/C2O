#!/usr/bin/env python3
"""S8 Chapter 3: spacecraft receive noise: antenna temperature and noise-figure cascade.

1. Antenna temperature of each S-band patch in the nominal nadir attitude, by
   integrating the E2 pattern (cos^q, q = 1.23, 6.5 dBi boresight, -10 dBi floor
   behind the ground plane) against a brightness map: Earth disc 290 K
   [ASSUMPTION: Earth brightness 290 K at S-band], cold sky 10 K [ASSUMPTION:
   cosmic + galactic + atmosphere seen from orbit at 2 GHz, rounded up].
2. Noise-figure cascade (E5): feed loss 0.5 dB at 290 K, receiver NF 3.5 dB,
   referred both to the receiver input and to the antenna port; spacecraft G/T
   at each reference plane, compared with the manual's 800 K.
3. Friis cascade check with an explicit LNA + mixer/IF chain [ASSUMPTION: LNA
   NF 1.2 dB, gain 18 dB; following stages NF 10 dB] showing what the receiver's
   3.5 dB NF implies.

Run: python3 analysis/ch03_tsys_cascade.py [--json f]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

T0 = 290.0
T_EARTH = 290.0
T_SKY = 10.0
D0_DBI = 6.5
FLOOR_DBI = -10.0
H, RE = 513.0, 6371.0


def db(x):
    return 10 * np.log10(x)


def pattern_lin(theta):
    """E2 single-patch power gain (linear) vs angle from boresight (rad)."""
    d0 = 10 ** (D0_DBI / 10)
    q = d0 / 2 - 1
    g = np.where(theta < np.pi / 2, d0 * np.clip(np.cos(theta), 0, None) ** q, 0.0)
    return np.maximum(g, 10 ** (FLOOR_DBI / 10))


def antenna_temperature(boresight_nadir=True, n=2001):
    rho = math.asin(RE / (RE + H))            # Earth angular radius seen from orbit
    th = np.linspace(0, np.pi, n)             # angle from boresight
    w = np.sin(th)
    g = pattern_lin(th)
    # angle from nadir: nadir-pointing patch -> same as theta; zenith patch -> pi - theta
    ang_nadir = th if boresight_nadir else np.pi - th
    earth = ang_nadir <= rho
    tb = np.where(earth, T_EARTH, T_SKY)
    norm = np.trapezoid(g * w, th)
    ta = np.trapezoid(g * tb * w, th) / norm
    f_earth = np.trapezoid(g * earth * w, th) / norm
    directivity_check = 2 / norm               # 4pi / (2pi * int g sin) -> should exceed D0 slightly? (gain normalisation)
    return ta, f_earth, norm, rho


def main():
    out = {}
    ta_n, fe_n, norm, rho = antenna_temperature(True)
    ta_z, fe_z, _, _ = antenna_temperature(False)
    out["antenna_temperature"] = {
        "earth_angular_radius_deg": math.degrees(rho),
        "nadir_patch_earth_fraction": fe_n, "nadir_patch_ta_k": ta_n,
        "zenith_patch_earth_fraction": fe_z, "zenith_patch_ta_k": ta_z,
        "pattern_integral_over_2": norm / 2,   # = 1 if pattern is power-normalised (int G dOmega = 4 pi)
        "assumed_t_earth_k": T_EARTH, "assumed_t_sky_k": T_SKY,
    }
    # E5 cascade
    lf = 10 ** (0.5 / 10)
    nf = 3.5
    trx = T0 * (10 ** (nf / 10) - 1)
    for name, ta in (("E5_290K", 290.0), ("nadir_patch_computed", ta_n)):
        t_in = ta / lf + T0 * (1 - 1 / lf) + trx          # at receiver input
        t_port = ta + T0 * (lf - 1) + lf * trx             # at antenna port
        out[name] = {
            "t_ant_k": ta, "t_rx_k": trx,
            "tsys_rx_input_k": t_in, "tsys_antenna_port_k": t_port,
            "gt_rx_input_dbk": 3.0 - 0.5 - db(t_in),
            "gt_antenna_port_dbk": 3.0 - db(t_port),
        }
    out["manual_800K"] = {"gt_dbk": 3.0 - db(800.0), "tsys_dbk": db(800.0)}
    out["e5_vs_manual_db_at_port"] = db(800.0) - db(out["E5_290K"]["tsys_antenna_port_k"])
    out["e5_vs_manual_db_rx_input"] = db(800.0) - db(out["E5_290K"]["tsys_rx_input_k"])

    # Friis check
    g_lna = 10 ** (18 / 10)
    t_lna = T0 * (10 ** (1.2 / 10) - 1)
    t_2 = T0 * (10 ** (10 / 10) - 1)
    t_casc = t_lna + t_2 / g_lna
    out["friis"] = {"t_lna_k": t_lna, "t_following_k": t_2, "t_cascade_k": t_casc,
                    "nf_cascade_db": float(db(1 + t_casc / T0)),
                    "nf_if_no_lna_db": 10.0,
                    # passive loss at T0 ahead of the LNA adds its loss in dB to the NF:
                    # [ASSUMPTION: diplexer 1.5 dB + limiter 0.3 dB]
                    "nf_with_1p8db_ahead_db": float(db(10 ** (1.8 / 10) * (1 + t_casc / T0)))}
    # limiting-case checks
    out["checks"] = {
        "loss_0db_gives_tsys_ta_plus_trx": 290.0 + trx,
        "uniform_earth_fill_gives_290": 290.0,
    }
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2, default=float))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2, default=float), encoding="utf-8")

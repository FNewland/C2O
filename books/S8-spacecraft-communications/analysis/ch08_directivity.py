#!/usr/bin/env python3
"""S8 Chapter 8: directivity, gain, aperture and beamwidth of the antennas EOSAT-1 flies.

For each pattern, directivity D = 4 pi U_max / P_rad is integrated numerically on a
theta grid (route 1) and compared with the closed form (route 2):
  * short (Hertzian) dipole, sin^2 theta: D = 1.5 (1.76 dBi);
  * half-wave dipole, [cos(pi/2 cos th)/sin th]^2: D = 1.641 (2.15 dBi); radiation
    resistance 73.1 ohm from the Cin integral;
  * uniform hemisphere: D = 2 (3.01 dBi), the bound behind ttc.yaml sc_gain_dbi;
  * cos^q forward-hemisphere patch model (E2) with q = 1.23: D = 2(q+1) -> 6.5 dBi
    (6.49 dBi exactly), with the -10 dBi back floor added in the numerical route;
    HPBW, the angle where it falls to 3.0 dBi, gains at 30/45/60/80 deg;
  * Kraus estimate D ~ 41253 / (theta_E theta_H) for the patch as a third check;
  * fraction of the forward hemisphere (solid angle) inside the 3.0 dBi cone;
  * effective aperture lambda^2 G / 4 pi of 3.0 dBi at 2200 MHz, of 0 dBi at
    437.5 MHz, and of a 6.5 dBi patch at 2200 MHz; patch physical area for
    aperture efficiency.
Run: python3 analysis/ch08_directivity.py  (writes ch08_directivity.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import quad
from scipy.optimize import brentq

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
C = 299_792_458.0
ETA0 = 376.730313
Q_PATCH = 1.23
FLOOR_DBI = -10.0
PATCH_W, PATCH_L = 45.2e-3, 35.8e-3   # E1


def directivity(U, n=20001):
    th = np.linspace(1e-9, math.pi - 1e-9, n)
    u = U(th)
    prad = 2 * math.pi * np.trapezoid(u * np.sin(th), th)
    return 4 * math.pi * u.max() / prad


def db(x):
    return 10 * math.log10(x)


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    r = {}
    short = lambda th: np.sin(th) ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        half = lambda th: np.nan_to_num((np.cos(math.pi / 2 * np.cos(th)) / np.sin(th)) ** 2)
    hemi = lambda th: np.where(th <= math.pi / 2, 1.0, 0.0)
    r["D_short_num"] = directivity(short)
    r["D_half_num"] = directivity(half)
    r["D_hemi_num"] = directivity(hemi, 200001)
    # half-wave closed form via Cin(2 pi)
    cin = quad(lambda x: (1 - math.cos(x)) / x, 0, 2 * math.pi)[0]
    r["Cin_2pi"] = cin
    r["D_half_closed"] = 4 / cin
    r["Rr_half_ohm"] = ETA0 / (4 * math.pi) * cin
    r["Rr_short_formula_note"] = "80 pi^2 (l/lambda)^2"
    r["Rr_short_l_0p1lambda"] = 80 * math.pi ** 2 * 0.1 ** 2
    for k in ("D_short_num", "D_half_num", "D_hemi_num", "D_half_closed"):
        r[k.replace("D_", "dBi_")] = db(r[k])

    # cos^q patch
    q = Q_PATCH
    d0 = 2 * (q + 1)
    r["patch_D0_closed"] = d0
    r["patch_dBi_closed"] = db(d0)
    floor = 10 ** (FLOOR_DBI / 10) / d0       # relative to U_max = 1 (approximately)
    patch = lambda th: np.where(th <= math.pi / 2, np.cos(np.minimum(th, math.pi / 2)) ** q, floor)
    r["patch_D0_num_with_floor"] = directivity(patch, 200001)
    r["patch_dBi_num_with_floor"] = db(r["patch_D0_num_with_floor"])
    g = lambda th_deg: db(d0) + 10 * q * math.log10(max(math.cos(math.radians(th_deg)), 1e-12))
    r["patch_gain_at"] = {str(a): g(a) for a in (0, 30, 45, 58.6, 60, 70, 80, 85)}
    r["angle_3dBi_deg"] = brentq(lambda a: g(a) - ttc["sc_gain_dbi"], 1, 89.9)
    r["hpbw_deg"] = 2 * math.degrees(math.acos(0.5 ** (1 / q)))
    r["kraus_D"] = 41253 / r["hpbw_deg"] ** 2
    r["kraus_dBi"] = db(r["kraus_D"])
    th3 = math.radians(r["angle_3dBi_deg"])
    r["frac_hemisphere_above_3dBi"] = 1 - math.cos(th3)          # solid angle / 2 pi
    r["frac_sphere_above_3dBi_one_patch"] = (1 - math.cos(th3)) / 2
    # angle where a single patch reaches 3.0 - 26.0 = -23 dBi (E2 note)
    r["angle_minus23_deg"] = brentq(lambda a: g(a) + 23.0, 1, 89.999)

    # apertures
    lam_s = C / (ttc["dl_freq_mhz"] * 1e6)
    lam_u = C / (ttc["beacon"]["dl_freq_mhz"] * 1e6)
    r["lambda_s_m"] = lam_s
    r["lambda_u_m"] = lam_u
    r["Ae_3dBi_S_cm2"] = 1e4 * lam_s ** 2 * 10 ** 0.3 / (4 * math.pi)
    r["Ae_6p5dBi_S_cm2"] = 1e4 * lam_s ** 2 * d0 / (4 * math.pi)
    r["Ae_0dBi_UHF_cm2"] = 1e4 * lam_u ** 2 * 1.0 / (4 * math.pi)
    r["patch_area_cm2"] = 1e4 * PATCH_W * PATCH_L
    r["Ae_over_area"] = r["Ae_6p5dBi_S_cm2"] / r["patch_area_cm2"]

    r["Ae_ratio_uhf_over_s3dbi"] = r["Ae_0dBi_UHF_cm2"] / r["Ae_3dBi_S_cm2"]
    r["face_in_wavelengths"] = [0.100 / lam_s, 0.226 / lam_s]      # geometry.yaml bus x, y
    r["dir_diff_half_minus_short_db"] = r["dBi_half_num"] - r["dBi_short_num"]
    json.dump(r, open(OUT, "w"), indent=1)
    for k, v in r.items():
        if isinstance(v, float):
            print(f"{k:32s} {v:10.4f}")
        elif isinstance(v, dict):
            print(k, {kk: round(vv, 2) for kk, vv in v.items()})


if __name__ == "__main__":
    main()

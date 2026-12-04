#!/usr/bin/env python3
"""P2 Chapter 10 -- RO forward model and Abel inversion round trip, defocusing,
Fresnel resolution, clock requirement and the limb C/N0 budget (WE10.2).

Atmosphere: exponential refractivity N(z) = N0 exp(-z/Hs), N0 = 315, Hs = 7 km
[ASSUMPTION: a reference-atmosphere shape; not a climatology].
GPS L1 C/A minimum received power -158.5 dBW for a 3 dBi linearly polarised
antenna at >= 5 deg elevation on the ground (ISGPS200).
Run: python3 analysis/ch10_abel_limb.py -> stdout + ch10_abel_limb.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import quad

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
RE = float(orbit["earth_radius_km"]) * 1e3
H = float(orbit["altitude_km"]) * 1e3
R_LEO = RE + H
R_GPS = 26559.7e3
C = 299_792_458.0
F_L1 = 1575.42e6
LAM = C / F_L1
N0, HS = 315.0, 7000.0

def n_of_r(r):
    return 1.0 + 1e-6 * N0 * np.exp(-(r - RE) / HS)

def dlnn_dr(r):
    nn = n_of_r(r)
    return -(1e-6 * N0 / HS) * np.exp(-(r - RE) / HS) / nn

# x = n r grid and its inverse r(x)
r_grid = np.linspace(RE - 2000.0, RE + 200e3, 400001)
x_grid = n_of_r(r_grid) * r_grid
dx_dr = np.gradient(x_grid, r_grid)
dlnn_dx_grid = dlnn_dr(r_grid) / dx_dr

def dlnn_dx(x):
    return np.interp(x, x_grid, dlnn_dx_grid)

def bending(a):
    """alpha(a) = -2a int_a^inf dlnn/dx / sqrt(x^2 - a^2) dx, with x = sqrt(a^2 + s^2)."""
    f = lambda s: dlnn_dx(math.sqrt(a * a + s * s)) / math.sqrt(a * a + s * s)
    val, _ = quad(f, 0.0, 2.5e6, limit=400, points=[1e4, 5e4, 2e5])
    return -2.0 * a * val

z_imp = np.concatenate  # tangent heights (m)
z_imp = np.concatenate([np.arange(0.0, 40e3, 500.0), np.arange(40e3, 150e3 + 1, 2000.0)])
x0 = np.interp(RE, r_grid, x_grid)
a_grid = np.interp(RE + z_imp, r_grid, x_grid)   # impact parameter for tangent height z_imp
alpha = np.array([bending(a) for a in a_grid])

def alpha_of_a(a):
    return math.exp(np.interp(a, a_grid, np.log(alpha)))

def abel_inverse(x):
    f = lambda s: alpha_of_a(math.sqrt(x * x + s * s)) / math.sqrt(x * x + s * s)
    smax = math.sqrt(max(a_grid[-1] ** 2 - x * x, 1.0))
    val, _ = quad(f, 0.0, smax, limit=400, points=[1e4, 5e4, 2e5])
    return val / math.pi

z_test = np.array([1e3, 5e3, 10e3, 20e3, 30e3])
rec = []
for z in z_test:
    x = float(np.interp(RE + z, r_grid, x_grid))
    lnn = abel_inverse(x)
    r = np.interp(x, x_grid, r_grid)
    n_true = n_of_r(r)
    rec.append(dict(z_km=z / 1e3, N_true=(n_true - 1) * 1e6, N_rec=(math.exp(lnn) - 1) * 1e6))

R = {}
for zz in (0.0, 10e3, 20e3):
    a = float(np.interp(RE + zz, r_grid, x_grid))
    al = alpha_of_a(a)
    # first-order closed form for an exponential atmosphere (neglects x != r)
    approx = 1e-6 * N0 * math.exp(-zz / HS) * math.sqrt(2 * math.pi * a / HS)
    R[f"alpha_{int(zz/1e3)}km_deg"] = math.degrees(al)
    R[f"alpha_{int(zz/1e3)}km_approx_deg"] = math.degrees(approx)
R["impact_minus_tangent_surface_m"] = x0 - RE
R["abel_max_rel_err_pct"] = max(abs(r["N_rec"] - r["N_true"]) / r["N_true"] * 100 for r in rec)

# ---------------------------------------------------------------- defocusing
def geom(a):
    lr = math.sqrt(R_LEO ** 2 - a ** 2); lt = math.sqrt(R_GPS ** 2 - a ** 2)
    return lr, lt, lr * lt / (lr + lt)
for zz in (0.0, 5e3, 10e3, 20e3):
    a = float(np.interp(RE + zz, r_grid, x_grid))
    lr, lt, L = geom(a)
    da = 50.0
    dad = (alpha_of_a(a + da) - alpha_of_a(a - da)) / (2 * da)
    mu = 1.0 / (1.0 - L * dad)
    R[f"defocus_{int(zz/1e3)}km_dB"] = 10 * math.log10(mu)
lr0, lt0, L0 = geom(RE)
R.update(L_R_km=lr0 / 1e3, L_T_km=lt0 / 1e3, L_eff_km=L0 / 1e3, limb_range_km=(lr0 + lt0) / 1e3)

# ---------------------------------------------------------------- Fresnel and resolution
DF = 2 * math.sqrt(LAM * L0)
R["fresnel_diam_km"] = DF / 1e3
R["horizontal_res_km"] = 2 * math.sqrt(2 * RE * DF) / 1e3

# ---------------------------------------------------------------- clock
R["clock_sigma_y_1mm_60s"] = 1e-3 / (C * 60.0)
R["tcxo_12ppm_range_err_60s_km"] = 12e-6 * 60.0 * C / 1e3

# ---------------------------------------------------------------- WE10.2 limb C/N0
P_min = -158.5          # dBW, ISGPS200, 3 dBi linear ~ 0 dBic RHCP-equivalent
e5 = math.radians(5.0)
d_user = math.sqrt(R_GPS ** 2 - (RE * math.cos(e5)) ** 2) - RE * math.sin(e5)
d_limb = lr0 + lt0
extra = 20 * math.log10(d_limb / d_user)
offnadir_user = math.degrees(math.asin(RE * math.cos(e5) / R_GPS))
offnadir_limb = math.degrees(math.asin(RE / R_GPS))
P_limb_iso = P_min - extra
TSYS = 344.7            # K, H1 value (290 K antenna + 0.75 dB LNA), conservative for a limb view
k_db = 10 * math.log10(1.380649e-23)
N0_dB = k_db + 10 * math.log10(TSYS)
G_ro = 10.0             # dBic [ASSUMPTION] aft limb-pointing array
G_zen = -10.0           # dBic [ASSUMPTION] EOSAT-1 zenith GPS patch 112 deg off boresight
cn0_ro = P_limb_iso + G_ro - N0_dB
cn0_zen = P_limb_iso + G_zen - N0_dB
R.update(d_user_km=d_user / 1e3, d_limb_km=d_limb / 1e3, extra_spreading_dB=extra,
         offnadir_user_deg=offnadir_user, offnadir_limb_deg=offnadir_limb,
         P_limb_iso_dBW=P_limb_iso, N0_dBW_Hz=N0_dB,
         CN0_ro_above_atm_dBHz=cn0_ro,
         CN0_ro_10km_dBHz=cn0_ro + R["defocus_10km_dB"],
         CN0_ro_surface_dBHz=cn0_ro + R["defocus_0km_dB"],
         CN0_zenith_patch_above_atm_dBHz=cn0_zen,
         CN0_zenith_patch_10km_dBHz=cn0_zen + R["defocus_10km_dB"],
         zenith_patch_offboresight_deg=90 + (90 - math.degrees(math.asin(RE / R_LEO))))
# aperture needed for G_ro with 60 % aperture efficiency [ASSUMPTION]
R['ro_array_area_m2'] = 10 ** (G_ro / 10) * LAM ** 2 / (4 * math.pi * 0.6)
R['ro_array_side_m'] = math.sqrt(R['ro_array_area_m2'])
R['mx_face_area_m2'] = 0.226 * 0.366
# text values
R['CN0_ground_user_0dBic_dBHz'] = P_min - N0_dB
R['critical_gradient_N_per_km'] = 1e6 / (RE / 1e3)
R['surface_gradient_N_per_km'] = N0 / (HS / 1e3)
ev_bytes = 50 * 2 * 4 * 120
R['ro_event_bytes'] = ev_bytes
R['ro_daily_MB_336'] = ev_bytes * 336 / 1e6
R['ro_share_of_LOW_46p4MB_pct'] = 100 * R['ro_daily_MB_336'] / 46.4
R['P6_gain_for_35dBHz_surface_dBic'] = G_ro - (R['CN0_ro_surface_dBHz'] - 35.0)
R['P7_face_fraction_pct'] = 100 * R['ro_array_area_m2'] / R['mx_face_area_m2']
for hh in (800e3,):
    rl = RE + hh
    lr = math.sqrt(rl ** 2 - RE ** 2); lt = math.sqrt(R_GPS ** 2 - RE ** 2); Le = lr * lt / (lr + lt)
    R['P5_LR_km'] = lr / 1e3; R['P5_L_km'] = Le / 1e3
    R['P5_DF_L1_km'] = 2 * math.sqrt(LAM * Le) / 1e3
    R['P5_DF_L2_km'] = 2 * math.sqrt(C / 1227.60e6 * Le) / 1e3
# check: dB budget vs linear computation of C/N0 above atmosphere
p_lin = 10 ** (P_limb_iso / 10) * 10 ** (G_ro / 10)
R["check_CN0_linear_dBHz"] = 10 * math.log10(p_lin / (1.380649e-23 * TSYS))

out = dict(results=R, abel_round_trip=rec, profile=dict(z_km=(z_imp / 1e3).tolist(),
           alpha_deg=np.degrees(alpha).tolist()))
(HERE / "ch10_abel_limb.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:34s} {v:.6g}")
for r in rec:
    print(r)

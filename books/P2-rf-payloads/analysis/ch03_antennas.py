#!/usr/bin/env python3
"""P2 Chapter 3 -- antenna numbers for EOSAT-1/AIS (WE3.1, WE3.2, Sections 3.1-3.6,
problems).

* element lengths and the UHF-dipole check (WE3.1);
* directivity of short and half-wave dipoles by numerical integration (check of
  the closed forms 1.5 and 1.64);
* polarisation-mismatch statistics for randomly oriented linear antennas;
* pattern of the E2 monopoles over the 513 km footprint, modelled as
  half-wave-dipole-shaped radiators along their axes [ASSUMPTION: a quarter-wave
  monopole on a body ~0.2 wavelength across radiates like an asymmetric dipole];
  received AIS power over the footprint with each antenna and with selection
  diversity; isoflux requirement (WE3.2);
* the same with a vertical half-wave-dipole pattern on the ship;
* aperture-limited gain and beamwidth examples (patch array on a 6U face,
  ICEYE-class SAR panel), and the end-fire length for a given gain.

Run:  python3 analysis/ch03_antennas.py [--json]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
C = 299_792_458.0
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
geom = yaml.safe_load(open(CFG / "geometry.yaml", encoding="utf-8"))
ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
H, RE = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
F_AIS = 161.975e6
EIRP_SHIP = 10 * math.log10(12.5e3) - 3.0      # dBm, [ASSUMPTION A1]
L_POL = 3.0
R = {}

# ---------------------------------------------------------------- WE3.1
lam = C / F_AIS
f_uhf = ttc["beacon"]["dl_freq_mhz"] * 1e6
R["we31"] = {
    "lambda_ais_m": lam, "quarter_wave_ais_m": lam / 4, "half_wave_ais_m": lam / 2,
    "lambda_uhf_m": C / f_uhf, "quarter_wave_uhf_m": C / f_uhf / 4,
    "geometry_uhf_element_m": geom["antennas"][2]["length_m"],
    "uhf_check_rel_diff": abs(C / f_uhf / 4 - geom["antennas"][2]["length_m"]) / geom["antennas"][2]["length_m"],
    "ais_monopole_in_uhf_wavelengths": (lam / 4) / (C / f_uhf),
    "ais_monopole_in_sband_wavelengths": (lam / 4) / (C / 2200e6),
    "bus_z_over_lambda": geom["bus"]["size_m"][2] / lam,
}


# ---------------------------------------------------------------- dipole directivity
def F_half(theta):
    s = np.sin(theta)
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.cos(np.pi / 2 * np.cos(theta)) / s
    return np.where(s < 1e-9, 0.0, f)


th = np.linspace(0, np.pi, 200001)
for name, Fp in (("short", np.sin(th) ** 2), ("half_wave", F_half(th) ** 2)):
    D = 2.0 / np.trapezoid(Fp * np.sin(th), th) * np.max(Fp)
    R[f"D_{name}"] = {"linear": float(D), "dbi": float(10 * np.log10(D))}
R["D_closed_short_dbi"] = 10 * math.log10(1.5)
R["D_closed_half_dbi"] = 10 * math.log10(1.6409)
G_PK = R["D_half_wave"]["dbi"]

# ---------------------------------------------------------------- polarisation statistics
psi = np.linspace(0, np.pi, 1_000_001)[:-1]
c2 = np.cos(psi) ** 2
R["pol"] = {
    "mean_power_loss_db": float(-10 * np.log10(np.mean(c2))),
    "median_loss_db": float(-10 * np.log10(np.median(c2))),
    "mean_of_db_loss": float(np.mean(-10 * np.log10(np.maximum(c2, 1e-30)))),
    "p_loss_gt_10db": float(np.mean(c2 < 0.1)),
    "p_loss_gt_20db": float(np.mean(c2 < 0.01)),
    "linear_vs_circular_db": 10 * math.log10(2),
    # check: analytic P(cos^2 < x) = 1 - (2/pi) acos(sqrt(x))
    "check_p_gt_10db_analytic": 1 - 2 / math.pi * math.acos(math.sqrt(0.1)),
    # two independent random linear antennas, selection of the better
    "p_both_gt_10db_independent": float(np.mean(c2 < 0.1)) ** 2,
    "p_both_gt_20db_independent": float(np.mean(c2 < 0.01)) ** 2,
}

# ---------------------------------------------------------------- footprint patterns
a_s = RE + H
eta_max = math.asin(RE / a_s)


def slant(eta):
    # range from satellite to the Earth point seen at nadir angle eta
    return a_s * np.cos(eta) - np.sqrt(np.maximum(RE ** 2 - (a_s * np.sin(eta)) ** 2, 0))


def elev_at_ground(eta):
    return np.degrees(np.arccos(np.clip(a_s * np.sin(eta) / RE, -1, 1)))


def fspl(d_km):
    return 20 * np.log10(4 * np.pi * d_km * 1e3 * F_AIS / C)


def gain_db(u, axis):
    cth = np.clip(u @ axis, -1, 1)
    f = F_half(np.arccos(cth))
    return G_PK + 20 * np.log10(np.maximum(np.abs(f), 1e-5))


n_eta, n_phi = 400, 361
etas = np.linspace(0, eta_max * 0.99999, n_eta)
phis = np.radians(np.linspace(0, 360, n_phi))
EE, PP = np.meshgrid(etas, phis, indexing="ij")
U = np.stack([np.sin(EE) * np.cos(PP), np.sin(EE) * np.sin(PP), -np.cos(EE)], axis=-1)
AX = {"x": np.array([1.0, 0, 0]), "z": np.array([0, 0, 1.0])}
G = {k: gain_db(U, a) for k, a in AX.items()}
D = slant(EE)
PR0 = EIRP_SHIP - L_POL - fspl(D)                    # 0 dBi spacecraft (H1 model)
PRX, PRZ = PR0 + G["x"], PR0 + G["z"]
PRD = np.maximum(PRX, PRZ)
# area weights on the ground: dA ~ sin(lambda) dlambda dphi, lambda = pi/2 - e - eta
lam_c = np.pi / 2 - np.radians(elev_at_ground(EE)) - EE
wA = np.sin(lam_c) * np.gradient(lam_c, axis=0)
wA = np.abs(wA) / np.abs(wA).sum()


def stats(P, label):
    return {f"{label}_min_dbm": float(P.min()), f"{label}_max_dbm": float(P.max()),
            f"{label}_spread_db": float(P.max() - P.min()),
            f"{label}_area_frac_ge_iso_horizon": float((wA * (P >= PR0.min())).sum())}


R["footprint"] = {}
R["footprint"].update(stats(PR0, "iso"))
R["footprint"].update(stats(PRX, "mono_x"))
R["footprint"].update(stats(PRZ, "mono_z"))
R["footprint"].update(stats(PRD, "diversity"))
# gains at named points
def g_at(eta_deg, phi_deg, k):
    e, p = math.radians(eta_deg), math.radians(phi_deg)
    u = np.array([math.sin(e) * math.cos(p), math.sin(e) * math.sin(p), -math.cos(e)])
    return float(gain_db(u, AX[k]))
eh = math.degrees(eta_max)
R["gains"] = {
    "z_at_nadir_dbi": g_at(0.001, 0, "z"),
    "z_at_limb_dbi": g_at(eh, 0, "z"),
    "x_at_nadir_dbi": g_at(0, 0, "x"),
    "x_at_limb_alongtrack_dbi": g_at(eh, 0, "x"),
    "x_at_limb_crosstrack_dbi": g_at(eh, 90, "x"),
    "z_theta_at_limb_deg": 180 - eh,
    "x_theta_at_limb_alongtrack_deg": 90 - eh,
}
GD = np.maximum(G["x"], G["z"])
k = np.unravel_index(np.argmin(GD), GD.shape)
R["gains"]["diversity_min_gain_dbi"] = float(GD.min())
R["gains"]["diversity_min_gain_eta_deg"] = float(np.degrees(etas[k[0]]))
R["gains"]["diversity_min_gain_phi_deg"] = float(np.degrees(phis[k[1]]))
R["gains"]["diversity_min_gain_ground_km"] = float(RE * (np.pi / 2 - np.radians(elev_at_ground(etas[k[0]])) - etas[k[0]]))
R["gains"]["diversity_area_frac_ge_0dbi"] = float((wA * (GD >= 0.0)).sum())
# sensitivity: zenith monopole tilted (finding P2-DR-03 options): 20 deg toward -X, 12 deg toward +Y
R["tilt_cases"] = {}
for name, az, t in (("minusX_20", 180.0, 20.0), ("plusY_12", 90.0, 12.0)):
    ax_t = np.array([math.sin(math.radians(t)) * math.cos(math.radians(az)),
                     math.sin(math.radians(t)) * math.sin(math.radians(az)), math.cos(math.radians(t))])
    Gt = gain_db(U, ax_t)
    GDt = np.maximum(G["x"], Gt)
    PRDt = PR0 + GDt
    R["tilt_cases"][name] = {"diversity_min_gain_dbi": float(GDt.min()),
                             "diversity_worst_minus_iso_horizon_db": float(PRDt.min() - PR0.min()),
                             "diversity_spread_db": float(PRDt.max() - PRDt.min()),
                             "area_frac_ge_0dbi": float((wA * (GDt >= 0.0)).sum()),
                             "area_frac_ge_iso_horizon": float((wA * (PRDt >= PR0.min())).sum())}
# isoflux: required relative gain vs nadir angle, normalised to nadir
R["isoflux_horizon_db"] = float(20 * np.log10(slant(eta_max) / H))
# diversity worst-case relative to isotropic-at-horizon budget
R["diversity_worst_minus_iso_horizon_db"] = float(PRD.min() - PR0.min())
# where is the diversity minimum?
i, j = np.unravel_index(np.argmin(PRD), PRD.shape)
R["diversity_worst_at"] = {"eta_deg": float(np.degrees(etas[i])), "phi_deg": float(np.degrees(phis[j])),
                           "elev_ground_deg": float(elev_at_ground(etas[i]))}
# Ship-side vertical half-wave dipole: angle from vertical = 90 - elevation
el_g = np.radians(elev_at_ground(EE))
G_ship = G_PK + 20 * np.log10(np.maximum(np.abs(F_half(np.pi / 2 - el_g)), 1e-5))
PRD_s = PRD + G_ship
R["ship_dipole"] = {
    "ship_gain_nadir_dbi": float(G_PK + 20 * np.log10(max(abs(F_half(np.array(1e-6)).item()), 1e-5))),
    "ship_gain_10deg_dbi": float(G_PK + 20 * np.log10(abs(F_half(np.radians(80.0)).item()))),
    "ship_gain_30deg_dbi": float(G_PK + 20 * np.log10(abs(F_half(np.radians(60.0)).item()))),
    "ship_gain_60deg_dbi": float(G_PK + 20 * np.log10(abs(F_half(np.radians(30.0)).item()))),
    "div_with_ship_min_dbm_excl_5deg_cone": float(PRD_s[el_g < np.radians(85)].min()),
    "div_with_ship_max_dbm": float(PRD_s.max()),
    "div_with_ship_at_horizon_crosstrack_dbm": float(PRD_s[-1, 90]),
}
# 1-D cuts for the figures: along-track (phi=0) and cross-track (phi=90)
np.savez(HERE / "ch03_footprint.npz", etas=np.degrees(etas), phis=np.degrees(phis),
         PR0=PR0, PRX=PRX, PRZ=PRZ, PRD=PRD, PRDs=PRD_s, elev=elev_at_ground(EE))

# ---------------------------------------------------------------- aperture examples
def ap_gain_dbi(A, f, eff=1.0):
    return 10 * math.log10(eff * 4 * math.pi * A / (C / f) ** 2)


X, Yb, Zb = geom["bus"]["size_m"]
R["aperture"] = {
    "pz_face_1575_dbi": ap_gain_dbi(X * Yb, 1575.42e6),
    "px_face_1575_dbi": ap_gain_dbi(Yb * Zb, 1575.42e6),
    "patch_spacing_half_lambda_1575_m": C / 1575.42e6 / 2,
    "array_2x2_footprint_m": C / 1575.42e6,      # 2 elements at lambda/2 spacing span ~ lambda
    "iceye_dbi_ideal": ap_gain_dbi(3.2 * 0.4, 9.65e9),
    "iceye_bw_az_deg": math.degrees(C / 9.65e9 / 3.2),
    "iceye_bw_el_deg": math.degrees(C / 9.65e9 / 0.4),
    # check: D ~ 4 pi / (theta_az theta_el) for a uniform aperture (beam solid angle)
    "iceye_check_beam_solid_angle_dbi": 10 * math.log10(4 * math.pi / ((C / 9.65e9 / 3.2) * (C / 9.65e9 / 0.4))),
    "endfire_len_10dbi_1090_m": 10 ** (10 / 10) / 4 * C / 1090e6,
    "endfire_len_10dbi_1090_lambda": 10 ** (10 / 10) / 4,
    # a 0.10 m reflector at 183 GHz (radiometer what-if) with 60 % efficiency
    "refl_0p1m_183GHz_dbi": 10 * math.log10(0.6 * (math.pi * 0.10 / (C / 183.31e9)) ** 2),
    "refl_0p1m_183GHz_hpbw_deg": 70 * (C / 183.31e9) / 0.10,
    "refl_0p1m_183GHz_footprint_km": 2 * H * math.tan(math.radians(70 * (C / 183.31e9) / 0.10 / 2)),
}
# mismatch loss for given return loss
R["mismatch"] = {}
for rl in (6.0, 10.0, 15.0, 20.0):
    g = 10 ** (-rl / 20)
    R["mismatch"][f"rl{int(rl)}"] = {"gamma": g, "vswr": (1 + g) / (1 - g), "mismatch_loss_db": -10 * math.log10(1 - g * g)}
# phased-array element spacing and count for the ICEYE-class panel at lambda/2
lam_x = C / 9.65e9
R["array_half_lambda_mm_9p65"] = lam_x / 2 * 1e3
R["array_elements_3p2x0p4_half_lambda"] = (3.2 / (lam_x / 2)) * (0.4 / (lam_x / 2))
R["sband_patch_eff_area_cm2"] = 10 ** (3.0 / 10) * (C / 2200e6) ** 2 / (4 * math.pi) * 1e4
R["ais_monopole_eff_area_m2_at_0dbi"] = (C / F_AIS) ** 2 / (4 * math.pi)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=2))
    else:
        for k, v in R.items():
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    print(f"   {kk:42s} {vv:.4f}" if isinstance(vv, float) else f"   {kk:42s} {vv}")
            else:
                print(f"{k:44s} {v:.4f}")

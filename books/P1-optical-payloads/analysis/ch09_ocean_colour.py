#!/usr/bin/env python3
"""P1 Chapter 9 -- Ocean colour from a small satellite: analysis.

Sections (each result written to ch09_ocean_colour.json):
  A  Water-leaving fraction and the TOA SNR needed for a stated Lw noise.
  B  Propagation of 865 nm noise through a single-NIR-band aerosol correction
     to 443 nm, versus aggregation and Angstrom exponent.
  C  Systematic aerosol-model error of a single-NIR-band correction.
  D  Aggregation choices: SNR per band versus aggregate size; size to meet the
     IOCCG-13 SNR-spec; size to detect a 1 % TOA step at 443 nm (front).
  E  Stray-light (adjacency) requirement near clouds (IOCCG-13 4.8.4.3) and
     the diffraction-only edge response for comparison.
  F  HawkEye scale comparison.

Inputs: ch09_instrument.py (config + extensions X-02..X-07), IOCCG-13 values,
and the assumptions marked ASSUMPTION below (stated in the chapter text).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch09_instrument as M

HERE = Path(__file__).resolve().parent
OUT: dict = {}

# --------------------------------------------------------------------------
# A. Water-leaving fraction -> TOA SNR requirement
# --------------------------------------------------------------------------
# IOCCG-13: water-leaving radiance is "typically <10%" (4.10.1) and "0-15%"
# (4.9) of the TOA signal.  ASSUMPTION: f_w(443) = 0.10 as the design case.
FW_443 = 0.10
LW_NOISE_TARGET = 0.05            # ASSUMPTION: 5 % (1 sigma) noise on Lw(443) per product pixel
A = {}
for fw in (0.05, 0.10, 0.15):
    A[str(fw)] = dict(fw=fw, snr_toa_required=1 / (LW_NOISE_TARGET * fw),
                      toa_accuracy_for_5pct_lw=LW_NOISE_TARGET * fw)
A["lw443_W"] = FW_443 * M.LTYP[443]
A["lw_noise_full_res_direct_pct"] = 100 / (M.snr_at(M.LTYP[443], 443) * FW_443)
OUT["A"] = A

# --------------------------------------------------------------------------
# B. NIR noise propagated through single-band aerosol correction
# --------------------------------------------------------------------------
# Model: La(443) = kappa * La(865), kappa = (443/865)^-alpha * F0(443)/F0(865)
# (single-scattering aerosol reflectance proportional to AOT ~ lambda^-alpha,
# converted to radiance with the solar irradiance ratio).  Lw(865) = 0 over
# open ocean (black-pixel assumption, IOCCG-10); Rayleigh is computed, so the
# noise on La(865) is the noise on Lt(865).
F0R = M.planck_solar_irradiance(443) / M.planck_solar_irradiance(865)
AGGS = {"33 m (1 px)": 1.0, "100 m": M.n_pixels(100.0), "300 m": M.n_pixels(300.0),
        "1 km": M.n_pixels(1000.0)}
ALPHAS = (0.0, 0.5, 1.0, 1.5)    # ASSUMPTION: Angstrom exponent range for marine to mixed aerosol
snr443_1 = M.snr_at(M.LTYP[443], 443)
snr865_1 = M.snr_at(M.LTYP[865], 865)
B = {"F0_ratio_443_865_planck": F0R, "snr443_full": snr443_1, "snr865_full": snr865_1, "cases": {}}
for alpha in ALPHAS:
    kappa = (443 / 865) ** (-alpha) * F0R
    rows = {}
    for name, n in AGGS.items():
        s443 = snr443_1 * math.sqrt(n)
        s865 = snr865_1 * math.sqrt(n)
        sig_direct = M.LTYP[443] / s443
        sig_ac = kappa * M.LTYP[865] / s865
        lw = FW_443 * M.LTYP[443]
        tot = math.hypot(sig_direct, sig_ac)
        rows[name] = dict(n=n, snr443=s443, snr865=s865, sigma_direct_W=sig_direct,
                          sigma_ac_W=sig_ac, lw_noise_direct_pct=100 * sig_direct / lw,
                          lw_noise_ac_pct=100 * sig_ac / lw, lw_noise_total_pct=100 * tot / lw,
                          ac_to_direct=sig_ac / sig_direct)
    # aggregate side needed for total Lw noise = 5 %
    # tot/lw scales as 1/sqrt(n): n_req = (tot_1px/lw / 0.05)^2
    tot1 = rows["33 m (1 px)"]["lw_noise_total_pct"] / 100
    n_req = (tot1 / LW_NOISE_TARGET) ** 2
    B["cases"][str(alpha)] = dict(kappa=kappa, rows=rows, n_for_5pct=n_req,
                                  side_m_for_5pct=math.sqrt(n_req) * M.GSD_M)
# Second check: with alpha = 0 and F0 ratio = 1 the AC term reduces to
# Ltyp865/SNR865 = NEdL(865) (limiting case)
B["check_alpha0_unitF0_W"] = M.LTYP[865] / snr865_1
OUT["B"] = B

# --------------------------------------------------------------------------
# C. Systematic error from an assumed aerosol model (one NIR band)
# --------------------------------------------------------------------------
FA_865 = 0.5     # ASSUMPTION: aerosol share of Ltyp(865) (the rest Rayleigh), moderate marine case
La865 = FA_865 * M.LTYP[865]
C = {"fa865": FA_865, "La865_W": La865, "cases": {}}
for a_true, a_assumed in ((1.0, 0.5), (0.5, 1.0), (1.0, 0.8)):
    k_t = (443 / 865) ** (-a_true) * F0R
    k_a = (443 / 865) ** (-a_assumed) * F0R
    err = (k_a - k_t) * La865
    C["cases"][f"{a_true}->{a_assumed}"] = dict(alpha_true=a_true, alpha_assumed=a_assumed,
                                                La443_true_W=k_t * La865, error_W=err,
                                                error_pct_of_lw443=100 * err / (FW_443 * M.LTYP[443]))
OUT["C"] = C

# --------------------------------------------------------------------------
# D. Aggregation choices
# --------------------------------------------------------------------------
D = {"snr_by_size": {}, "size_for_spec_m": {}}
sizes = [33.39, 66.8, 100.0, 150.0, 200.0, 300.0, 500.0, 1000.0]
for b in M.BANDS:
    s1 = M.snr_at(M.LTYP[b], b)
    D["snr_by_size"][str(b)] = {f"{s:.0f}": s1 * s / M.GSD_M for s in sizes}
    n_req = (M.SNR_SPEC_1KM[b] / s1) ** 2
    D["size_for_spec_m"][str(b)] = dict(n_req=n_req, side_px=math.sqrt(n_req), side_m=math.sqrt(n_req) * M.GSD_M)
# Problem: SNR 600 at 865 nm with the least resolution loss
n600 = (600 / snr865_1) ** 2
D["snr600_865"] = dict(n_req=n600, n_int=math.ceil(n600), side_px=math.sqrt(n600), side_m=math.sqrt(n600) * M.GSD_M)
# Front detection: a step dL = 1 % of Ltyp(443) detected at k = 3 sigma between two
# aggregates (difference noise = sqrt(2) * sigma_agg).  ASSUMPTION: 1 % TOA step
# (a 10 % change in Lw(443) at f_w = 0.10) and 3-sigma detection.
STEP = 0.01
K_DET = 3.0
snr_need = K_DET * math.sqrt(2) / STEP
n_front = (snr_need / snr443_1) ** 2
D["front"] = dict(step_frac=STEP, k=K_DET, snr_needed=snr_need, n_req=n_front,
                  side_px=math.sqrt(n_front), side_m=math.sqrt(n_front) * M.GSD_M)
# Integer binning options k x k
D["binning"] = {f"{k}x{k}": dict(side_m=k * M.GSD_M,
                                 snr443=snr443_1 * k, snr865=snr865_1 * k)
                for k in (1, 2, 3, 4, 5, 9, 15, 30)}
OUT["D"] = D

# --------------------------------------------------------------------------
# E. Stray light near clouds
# --------------------------------------------------------------------------
# IOCCG-13 4.8.4.3: ocean-colour processing about 3-4 km from a cloud.
# Requirement: stray radiance at distance d <= 1 % of Lw(443) (ASSUMPTION: 1 %).
# Cloud radiance: ASSUMPTION L_cloud = Lmax(443) (IOCCG Lmax is a bright-cloud
# saturation radiance).  Edge geometry: half-plane cloud.
ERR_ADJ = 0.01
L_cloud = M.LMAX[443]
dL_allow = ERR_ADJ * FW_443 * M.LTYP[443]
E = {"dL_allow_W": dL_allow, "L_cloud_W": L_cloud, "edge_req": dL_allow / L_cloud, "dist": {}}
for d_km in (1.0, 3.0, 4.0):
    E["dist"][f"{d_km:.0f} km"] = dict(d_px=d_km * 1e3 / M.GSD_M)
# Diffraction-only edge response at 443 nm (circular pupil, F/2.8):
# LSF(x) = 2 * int_0^nc MTF(nu) cos(2 pi nu x) dnu; ESF tail = int_d^inf LSF.
lam = 443e-9
nc = 1 / (lam * M.F_NUMBER)                    # cycles/m
nu = np.linspace(0, nc, 200001)
x_t = nu / nc
mtf = 2 / np.pi * (np.arccos(x_t) - x_t * np.sqrt(1 - x_t ** 2))
# tail fraction beyond d: E(d) = 1/2 - int_0^d LSF = 1/2 - int MTF(nu) sin(2 pi nu d)/(pi nu) dnu
def esf_tail(d_m: float) -> float:
    integrand = np.where(nu > 0, mtf * np.sin(2 * np.pi * nu * d_m) / (np.pi * np.where(nu > 0, nu, 1)), 2 * d_m)
    return 0.5 - np.trapezoid(integrand, nu)
for key, v in E["dist"].items():
    d_m = v["d_px"] * M.PITCH_M
    v["diffraction_edge_tail"] = float(esf_tail(d_m))
    v["margin_factor"] = E["edge_req"] / max(v["diffraction_edge_tail"], 1e-30)
    v["diffraction_tail_analytic"] = 2 * lam * M.F_NUMBER / (math.pi ** 3 * d_m)   # asymptote 2*lam*N/(pi^3 d)
    v["diffraction_error_pct_lw"] = 100 * v["diffraction_edge_tail"] * L_cloud / (FW_443 * M.LTYP[443])
# check: tail at d = 0 must be 0.5
E["check_tail_at_0"] = float(esf_tail(0.0))
# asymptotic check: for a circular pupil, ESF tail -> lam*N/(pi^2 d) * (something); report
# product tail*d for two distances (should be ~constant if tail ~ 1/d)
t3 = E["dist"]["3 km"]["diffraction_edge_tail"] * E["dist"]["3 km"]["d_px"]
t1 = E["dist"]["1 km"]["diffraction_edge_tail"] * E["dist"]["1 km"]["d_px"]
E["tail_times_d_ratio_3km_1km"] = t3 / t1
d_meet = 2 * lam * M.F_NUMBER / (math.pi ** 3 * E["edge_req"])
E["diffraction_meets_req_at_px"] = d_meet / M.PITCH_M
E["diffraction_meets_req_at_km"] = d_meet / M.PITCH_M * M.GSD_M / 1e3
OUT["E"] = E

# --------------------------------------------------------------------------
# F. HawkEye scale (HAWKEYE: ~120 m GSD, 10 um pixels, ~4.1 ms exposure)
# --------------------------------------------------------------------------
G_HE = 120.0
F = dict(gsd_ratio=G_HE / M.GSD_M, n_px=(G_HE / M.GSD_M) ** 2,
         snr443_at_120m=snr443_1 * G_HE / M.GSD_M, snr865_at_120m=snr865_1 * G_HE / M.GSD_M,
         pixel_area_ratio=(10.0 / 5.5) ** 2)
OUT["F"] = F


# --------------------------------------------------------------------------
# P. Answers to the chapter problems
# --------------------------------------------------------------------------
P = {}
P["p1_dLt_for_10pct_Rrs"] = 0.10 * FW_443 * M.LTYP[443]
k10 = B["cases"]["1.0"]["kappa"]
P["p2_snr865_equal_terms"] = k10 * M.LTYP[865] * snr443_1 / M.LTYP[443]
P["p3_bin16_side_m"] = 16 * M.GSD_M
P["p3_bin16_snr865"] = 16 * snr865_1
n05 = (K_DET * math.sqrt(2) / 0.005 / snr443_1) ** 2
P["p7_front_0p5pct_n"] = n05
P["p7_front_0p5pct_side_m"] = math.sqrt(n05) * M.GSD_M
n400 = (A["0.05"]["snr_toa_required"] / snr443_1) ** 2
P["p8_n_for_snr400"] = n400
P["p8_side_m_for_snr400"] = math.sqrt(n400) * M.GSD_M
P["ratio_Ltyp443_865"] = M.LTYP[443] / M.LTYP[865]
P["ratio_Lmax_Ltyp_443"] = M.LMAX[443] / M.LTYP[443]
P["p2_margin_below_actual_pct"] = 100 * (1 - P["p2_snr865_equal_terms"] / snr865_1)
P["p2_2ms_over_equal"] = M.snr_at(M.LTYP[865], 865, M.DEFAULT_TINT_S) / P["p2_snr865_equal_terms"]
P["front_finer_than_1km_4px"] = 1000 / D["front"]["side_m"]
P["front_finer_than_1km_5x5"] = 1000 / (5 * M.GSD_M)
P["edge_3km_um"] = E["dist"]["3 km"]["d_px"] * M.PITCH_M * 1e6
P["tail_over_req_3km"] = E["dist"]["3 km"]["diffraction_edge_tail"] / E["edge_req"]
P["total_over_direct_alpha1"] = math.hypot(1, B["cases"]["1.0"]["rows"]["1 km"]["ac_to_direct"])
OUT["P"] = P

(HERE / "ch09_ocean_colour.json").write_text(json.dumps(OUT, indent=2), encoding="utf-8")

# --------------------------------------------------------------------------
# report
# --------------------------------------------------------------------------
print("A  Lw(443) =", f"{A['lw443_W']:.2f} W m-2 um-1 sr-1;", "full-res direct Lw noise",
      f"{A['lw_noise_full_res_direct_pct']:.1f} %")
for fw in ("0.05", "0.1", "0.15"):
    print(f"   f_w {fw}: SNR_TOA needed {A[fw]['snr_toa_required']:.0f}; TOA noise {100*A[fw]['toa_accuracy_for_5pct_lw']:.2f} %")
print(f"B  F0(443)/F0(865) Planck = {F0R:.3f}; SNR443 {snr443_1:.1f}, SNR865 {snr865_1:.1f}")
for a, c in B["cases"].items():
    print(f"   alpha {a}: kappa {c['kappa']:.3f}; side for 5 % = {c['side_m_for_5pct']:.0f} m ({c['n_for_5pct']:.0f} px)")
    for name, r in c["rows"].items():
        print(f"      {name:12s} n {r['n']:.0f}: direct {r['lw_noise_direct_pct']:.2f} %, AC {r['lw_noise_ac_pct']:.2f} %, total {r['lw_noise_total_pct']:.2f} %, AC/direct {r['ac_to_direct']:.2f}")
print(f"   check alpha=0, F0 ratio 1: AC sigma = NEdL(865) = {B['check_alpha0_unitF0_W']:.3f}")
print(f"C  La865 = {La865:.2f}")
for k, c in C["cases"].items():
    print(f"   alpha {k}: La443 true {c['La443_true_W']:.2f}, error {c['error_W']:+.2f} W = {c['error_pct_of_lw443']:+.1f} % of Lw443")
for b, v in D["size_for_spec_m"].items():
    print(f"D  {b}: spec size {v['side_m']:.0f} m ({v['side_px']:.1f} px, n {v['n_req']:.0f})")
print(f"   SNR 600 @865: n {D['snr600_865']['n_req']:.1f} ({D['snr600_865']['n_int']}), side {D['snr600_865']['side_px']:.2f} px = {D['snr600_865']['side_m']:.0f} m")
print(f"   front: SNR needed {D['front']['snr_needed']:.0f}, n {D['front']['n_req']:.1f}, side {D['front']['side_px']:.2f} px = {D['front']['side_m']:.0f} m")
for k, v in D["binning"].items():
    print(f"   bin {k}: {v['side_m']:.0f} m, SNR443 {v['snr443']:.0f}, SNR865 {v['snr865']:.0f}")
print(f"E  allowed stray {dL_allow:.4f} W; edge requirement {E['edge_req']:.3e}; tail(0) {E['check_tail_at_0']:.4f}; tail*d ratio {E['tail_times_d_ratio_3km_1km']:.3f}")
for k, v in E["dist"].items():
    print(f"   {k}: {v['d_px']:.1f} px, diffraction tail {v['diffraction_edge_tail']:.3e} (asymptote {v['diffraction_tail_analytic']:.3e}), req/tail {v['margin_factor']:.2f}, error {v['diffraction_error_pct_lw']:.2f} % of Lw443")
print(f"   diffraction alone meets the requirement at {E['diffraction_meets_req_at_px']:.0f} px = {E['diffraction_meets_req_at_km']:.2f} km")
print(f"F  HawkEye: GSD ratio {F['gsd_ratio']:.2f}, n {F['n_px']:.1f}, SNR443 {F['snr443_at_120m']:.0f}, SNR865 {F['snr865_at_120m']:.0f}, pixel area ratio {F['pixel_area_ratio']:.2f}")
print("P  " + "; ".join(f"{k} {v:.3f}" for k, v in P.items()))

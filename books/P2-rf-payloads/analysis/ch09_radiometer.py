#!/usr/bin/env python3
"""P2 Chapter 9 -- microwave radiometry: brightness temperature, radiometer
equation, footprint/scan geometry of a 183 GHz what-if sounder on the EOSAT-1
bus, and the TROPICS benchmark (BLACKWELL2018).

Run: python3 analysis/ch09_radiometer.py   -> stdout + ch09_radiometer.json
Inputs: orbit.yaml (altitude_km, earth_radius_km, TLE mean motion); the rest
are labelled ASSUMPTION or taken from BLACKWELL2018 Table 2.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

H = 6.62607015e-34
KB = 1.380649e-23
C = 299_792_458.0
MU = 398_600.4418  # km^3/s^2

orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
H_KM = float(orbit["altitude_km"])
RE_KM = float(orbit["earth_radius_km"])
N_REV = float(orbit["tle_line2"][52:63])
a_km = (MU / (N_REV * 2 * math.pi / 86400.0) ** 2) ** (1 / 3)
v_orb = math.sqrt(MU / a_km)                       # km/s, circular, at Kepler a
v_ground = v_orb * RE_KM / (RE_KM + H_KM)          # sub-satellite point speed (non-rotating)

R = {}

# ---------------------------------------------------------------- 9.1 Planck vs Rayleigh-Jeans
def planck_rj_brightness(T, f):
    """Rayleigh-Jeans-equivalent brightness of a blackbody at physical T (K)."""
    x = H * f / (KB * T)
    return (H * f / KB) / math.expm1(x)

F183 = 183.31e9
hf_k = H * F183 / KB
R["hf_over_k_183_K"] = hf_k
for T in (290.0, 150.0, 2.725):
    tb = planck_rj_brightness(T, F183)
    R[f"TB_RJ_equiv_{T:g}K_183GHz"] = tb
R["RJ_error_290K_183GHz_K"] = 290.0 - R["TB_RJ_equiv_290K_183GHz"]
R["RJ_error_290K_183GHz_K_approx"] = hf_k / 2      # first-order: T - TB ~ hf/2k
R["TB_CMB_1p4GHz_K"] = planck_rj_brightness(2.725, 1.4135e9)
R["TB_CMB_23p8GHz_K"] = planck_rj_brightness(2.725, 23.8e9)

# power per kelvin
B = 2e9  # [ASSUMPTION] 183 GHz channel bandwidth (TROPICS G-band channels are 2000 MHz)
R["P_per_K_2GHz_W"] = KB * 1.0 * B
R["P_per_K_2GHz_dBm"] = 10 * math.log10(KB * B) + 30

# ---------------------------------------------------------------- 9.4 footprint
D = 0.04            # [ASSUMPTION] reflector diameter (plan WE9.2)
lam = C / F183
k_bw_deg = 70.0     # HPBW ~ 70 lambda/D degrees (tapered aperture rule of thumb)
hpbw_deg = k_bw_deg * lam / D
fp_nadir_km = 2 * H_KM * math.tan(math.radians(hpbw_deg / 2))
R.update(lambda_183_mm=lam * 1e3, hpbw_deg=hpbw_deg, footprint_nadir_km=fp_nadir_km,
         v_orb_kms=v_orb, v_ground_kms=v_ground, a_km=a_km)

# scan geometry: rotation about the velocity vector, Earth sector +-45 deg scan angle
scan_half = 45.0    # [ASSUMPTION]
sin_inc = (RE_KM + H_KM) / RE_KM * math.sin(math.radians(scan_half))
inc_edge = math.degrees(math.asin(sin_inc))
gamma_edge = inc_edge - scan_half
swath_km = 2 * RE_KM * math.radians(gamma_edge)
slant_edge = math.sqrt((RE_KM + H_KM) ** 2 + RE_KM ** 2 -
                       2 * RE_KM * (RE_KM + H_KM) * math.cos(math.radians(gamma_edge)))
fp_edge_cross = slant_edge * math.radians(hpbw_deg) / math.cos(math.radians(inc_edge))
fp_edge_along = slant_edge * math.radians(hpbw_deg)
R.update(scan_half_deg=scan_half, incidence_edge_deg=inc_edge, swath_km=swath_km,
         slant_edge_km=slant_edge, footprint_edge_cross_km=fp_edge_cross,
         footprint_edge_along_km=fp_edge_along)

# contiguous along-track sampling at nadir: advance one footprint per scan
T_scan = fp_nadir_km / v_ground
rpm = 60.0 / T_scan
tau = T_scan * hpbw_deg / 360.0     # time the beam takes to sweep one beamwidth
n_samples = 2 * scan_half / hpbw_deg
R.update(T_scan_s=T_scan, scan_rpm=rpm, tau_s=tau, samples_per_scan=n_samples)

# ---------------------------------------------------------------- 9.2 radiometer equation
TSYS = 1500.0       # [ASSUMPTION] plan WE9.1
def nedt_tp(tsys, b, t, dg=0.0):
    return tsys * math.sqrt(1.0 / (b * t) + dg ** 2)

R["NEDT_total_power_K"] = nedt_tp(TSYS, B, tau)
R["NEDT_dicke_K"] = 2 * TSYS / math.sqrt(B * tau)
R["NEDT_tp_dg1e-3_K"] = nedt_tp(TSYS, B, tau, 1e-3)
R["NEDT_tp_dg1e-4_K"] = nedt_tp(TSYS, B, tau, 1e-4)
R["dG_over_G_for_equal_terms"] = 1.0 / math.sqrt(B * tau)
R["NEDT_tp_tau_1s_K"] = nedt_tp(TSYS, B, 1.0)
# Monte Carlo check of the radiometer equation: square-law detector + integrator
rng = np.random.default_rng(9)
Bsim, Nsamp, Ntrials = 1.0, 4000, 4000   # 2*B*tau = Nsamp real samples -> B*tau = Nsamp/2
x = rng.standard_normal((Ntrials, Nsamp))
est = (x ** 2).mean(axis=1)              # estimate of noise power (T_sys = 1 normalised)
mc_rel = est.std(ddof=1) / est.mean()
R["MC_rel_std"] = mc_rel
R["MC_theory_rel_std"] = 1 / math.sqrt(Nsamp / 2)

# ---------------------------------------------------------------- TROPICS benchmark (BLACKWELL2018)
# Published: G-band channels 9-11, 2000 MHz, beamwidth 1.5 deg down-track, dT_rms 0.9 K;
# cold-sky calibration once per revolution, about every 2 s; 81 footprints per scan.
tro_rev = 2.0                 # s, from "about every two seconds"
tro_sector = 120.0            # [ASSUMPTION] Earth-viewing sector of the rotating reflector
tro_tau = tro_rev * (tro_sector / 81) / 360.0
tro_tsys_implied = 0.9 * math.sqrt(2e9 * tro_tau)
R.update(TROPICS_tau_s=tro_tau, TROPICS_sample_spacing_deg=tro_sector / 81,
         TROPICS_Tsys_implied_K=tro_tsys_implied,
         TROPICS_equiv_aperture_mm=k_bw_deg * lam / 1.5 * 1e3,
         NEDT_EOSAT_with_TROPICS_Tsys_K=nedt_tp(tro_tsys_implied, B, tau))

# ---------------------------------------------------------------- sensitivity grid (Fig 9.2)
taus = np.logspace(-3, 0, 61)
grid = {f"{bb/1e9:g}GHz": [nedt_tp(TSYS, bb, t) for t in taus] for bb in (0.5e9, 1e9, 2e9, 4e9)}
grid_dg = [nedt_tp(TSYS, B, t, 1e-4) for t in taus]

# ---------------------------------------------------------------- scanner momentum vs EOSAT-1 wheels
aocs = yaml.safe_load((CFG / "subsystems" / "aocs.yaml").read_text(encoding="utf-8"))
I_wheel = float(aocs["reaction_wheels"]["rotor_inertia_kgm2"]) if "reaction_wheels" in aocs else 5.2e-5
w_max = 5500 * 2 * math.pi / 60
H_wheel = I_wheel * w_max
I_scan = 5e-5        # [ASSUMPTION] rotating reflector + rotor inertia about the spin axis
H_scan = I_scan * rpm * 2 * math.pi / 60
R.update(H_wheel_Nms=H_wheel, H_scan_Nms=H_scan, H_scan_frac_wheel=H_scan / H_wheel)

# ---------------------------------------------------------------- problems
R["P1_double_B_factor"] = 1 / math.sqrt(2)
# P2: Dicke vs total power at dG/G = 1e-3, B = 1 GHz, tau = 10 ms, Tsys 800 K
p2_tp = nedt_tp(800, 1e9, 0.01, 1e-3)
p2_dk = 2 * 800 / math.sqrt(1e9 * 0.01)
R.update(P2_tp_K=p2_tp, P2_dicke_K=p2_dk)
# P3: beam efficiency for 1 K land contamination with 130 K land-ocean contrast
R["P3_max_land_fraction"] = 1.0 / 130.0
# P5: noise-diode excess for 300 K step at antenna reference plane; coupler 20 dB
R["P5_ENR_at_ref_dB"] = 10 * math.log10(300.0 / 290.0)
R["P5_ENR_diode_dB"] = R["P5_ENR_at_ref_dB"] + 20.0
# P6: integration time needed for 0.3 K at Tsys 1500 K, B 2 GHz
R["P6_tau_for_0p3K_s"] = (TSYS / 0.3) ** 2 / B

# P1: 0.6 K scaled
R["P1_a_K"] = 0.6 / math.sqrt(2); R["P1_c_K"] = 0.6 / 2
# P8: 7.6 cm reflector
D8 = 0.076
bw8 = k_bw_deg * lam / D8
fp8 = 2 * H_KM * math.tan(math.radians(bw8 / 2))
T8 = fp8 / v_ground
tau8 = T8 * bw8 / 360.0
R.update(P8_hpbw_deg=bw8, P8_fp_km=fp8, P8_Tscan_s=T8, P8_rpm=60 / T8, P8_tau_s=tau8,
         P8_NEDT_K=nedt_tp(TSYS, B, tau8))
# text checks
R["flat_earth_swath_km"] = 2 * H_KM * math.tan(math.radians(scan_half))
R["swath_flat_vs_sphere_pct"] = 100 * (swath_km - R["flat_earth_swath_km"]) / swath_km
lam24 = C / 23.8e9
bw24 = k_bw_deg * lam24 / D
R.update(hpbw_23p8_4cm_deg=bw24, fp_23p8_4cm_km=2 * H_KM * math.tan(math.radians(bw24 / 2)))
R["data_rate_Bps_1ch"] = round(n_samples) * 2 / T_scan
R["spill_0p1pct_250K_K"] = 0.001 * 250.0
R["tau_ratio_EOSAT_TROPICS"] = tau / tro_tau

out = dict(results=R, fig92=dict(taus=taus.tolist(), grid=grid, grid_dg1e4=grid_dg))
(HERE / "ch09_radiometer.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:40s} {v:.6g}")

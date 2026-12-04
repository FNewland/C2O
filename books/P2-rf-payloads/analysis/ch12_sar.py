#!/usr/bin/env python3
"""P2 Chapter 12 -- SAR fundamentals: geometry on a spherical Earth, resolution,
Doppler bandwidth, PRF window and timing diagram (WE12.1), NESZ from the SAR
radar equation, minimum antenna area, Sentinel-1 IW swath check (WE12.2),
interferometric height of ambiguity, and the problem answers.

What-if radar: ICEYE-class X-band SAR flown at EOSAT-1's 513 km (EOP-ICEYE:
9.65 GHz, 3.2 x 0.4 m antenna, 4 kW peak, 100 MHz for 1.5 m slant range); the
other parameters are ASSUMPTIONS stated below and in NUMBERS_ch12.md.
Run: python3 analysis/ch12_sar.py -> stdout + ch12_sar.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
RE = float(orbit["earth_radius_km"]) * 1e3
H = float(orbit["altitude_km"]) * 1e3
N_REV = float(orbit["tle_line2"][52:63])
MU = 398600.4418e9
C = 299_792_458.0
KB = 1.380649e-23
A_ORB = (MU / (N_REV * 2 * math.pi / 86400.0) ** 2) ** (1 / 3)
VS = math.sqrt(MU / A_ORB)

def geom(theta_i_deg, h=H):
    """incidence -> look angle, Earth central angle, slant range (spherical Earth)."""
    ti = math.radians(theta_i_deg)
    tl = math.asin(RE * math.sin(ti) / (RE + h))
    g = ti - tl
    r = math.sqrt(RE ** 2 + (RE + h) ** 2 - 2 * RE * (RE + h) * math.cos(g))
    return tl, g, r

def inc_from_look(tl, h=H):
    ti = math.asin((RE + h) * math.sin(tl) / RE)
    return ti

R = {"v_s_ms": VS}
# ---------------------------------------------------------------- what-if radar parameters
F0 = 9.65e9; LAM = C / F0
L_ANT, W_ANT = 3.2, 0.4           # EOP-ICEYE
P_PEAK = 4000.0                   # EOP-ICEYE
B_R = 100e6                       # EOP-ICEYE stripmap 1.5 m slant-range case
TH_I = 30.0                       # [ASSUMPTION] centre incidence (ICEYE stripmap 10-30 deg)
DUTY = 0.15                       # [ASSUMPTION] transmit duty (as Chapter 13)
ETA_A = 0.7                       # [ASSUMPTION] aperture efficiency
F_DB, LS_DB, T0 = 4.0, 3.0, 290.0 # [ASSUMPTION] noise figure, system losses, reference temperature
OVERS = 1.15                      # [ASSUMPTION] minimum azimuth oversampling PRF / B_D
R.update(lambda_m=LAM)

tl, g, R0 = geom(TH_I)
R.update(look_deg=math.degrees(tl), central_deg=math.degrees(g), slant_range_km=R0 / 1e3,
         ground_dist_km=RE * g / 1e3)

# resolution
R["slant_res_m"] = C / (2 * B_R)
R["ground_res_m"] = C / (2 * B_R * math.sin(math.radians(TH_I)))
vg = VS * RE * math.cos(g) / (RE + H)     # beam-footprint speed on the ground (non-rotating Earth)
R["v_g_ms"] = vg
R["az_res_flat_m"] = L_ANT / 2
R["az_res_spaceborne_m"] = L_ANT / 2 * vg / VS
R["synthetic_aperture_km"] = LAM * R0 / L_ANT / 1e3
R["T_ill_s"] = LAM * R0 / (L_ANT * vg)
R["B_D_Hz"] = 2 * VS / L_ANT
R["az_res_from_BD_m"] = vg / R["B_D_Hz"]
R["PRF_min_Hz"] = OVERS * R["B_D_Hz"]

# elevation beam and swath
th_el = LAM / W_ANT
tln, tlf = tl - th_el / 2, tl + th_el / 2
tin, tif = inc_from_look(tln), inc_from_look(tlf)
gn, gf = tin - tln, tif - tlf
Rn = math.sqrt(RE ** 2 + (RE + H) ** 2 - 2 * RE * (RE + H) * math.cos(gn))
Rf = math.sqrt(RE ** 2 + (RE + H) ** 2 - 2 * RE * (RE + H) * math.cos(gf))
R.update(elev_beam_deg=math.degrees(th_el), inc_near_deg=math.degrees(tin), inc_far_deg=math.degrees(tif),
         swath_beam_km=RE * (gf - gn) / 1e3, slant_near_km=Rn / 1e3, slant_far_km=Rf / 1e3)
R["swath_beam_flat_approx_km"] = R0 * th_el / math.cos(math.radians(TH_I)) / 1e3

# PRF window for the 30 km nominal ICEYE stripmap swath centred at TH_I
SW = 30e3
def slant_at_ground(gd):
    gg = gd / RE
    return math.sqrt(RE ** 2 + (RE + H) ** 2 - 2 * RE * (RE + H) * math.cos(gg))
Rn30 = slant_at_ground(RE * g - SW / 2); Rf30 = slant_at_ground(RE * g + SW / 2)
R.update(slant_near_30km_km=Rn30 / 1e3, slant_far_30km_km=Rf30 / 1e3)
R["echo_spread_30km_us"] = 2 * (Rf30 - Rn30) / C * 1e6

def feasible(prf, rn, rf, tau, guard=0.05):
    """True if echoes from [rn, rf] avoid transmit events and the nadir echo."""
    T = 1.0 / prf
    for r in np.linspace(rn, rf, 60):
        t = 2 * r / C
        ph = (t % T) / T
        # transmit blocking: echo arriving while transmitting (with guard)
        if ph < (tau / T + guard) or ph > (1 - guard):
            return False
        # nadir echo of any earlier pulse: arrives at 2H/C + k T, lasts ~tau
        tn = 2 * H / C
        dn = ((t - tn) % T) / T
        if dn < (tau / T + guard / 2) or dn > (1 - guard / 2):
            return False
    return True

prfs = np.arange(4000.0, 10000.0, 5.0)
ok = []
for prf in prfs:
    tau = DUTY / prf
    ok.append(feasible(prf, Rn30, Rf30, tau))
ok = np.array(ok)
# feasible intervals list
iv = []
start = None
for p, o in zip(prfs, ok):
    if o and start is None: start = p
    if (not o) and start is not None: iv.append((start, p - 5)); start = None
if start is not None: iv.append((start, prfs[-1]))
ivs = [x for x in iv if x[1] - x[0] >= 20]
sel = next(x for x in ivs if x[0] >= R["PRF_min_Hz"])
R["PRF_selected_Hz"] = float(5 * round((sel[0] + sel[1]) / 2 / 5))     # centre of the first window above PRF_min
R["PRF_window_Hz"] = [float(sel[0]), float(sel[1])]
R["oversampling_selected"] = R["PRF_selected_Hz"] / R["B_D_Hz"]
R["tau_selected_us"] = DUTY / R["PRF_selected_Hz"] * 1e6
R["PRF_max_range_amb_Hz"] = 1.0 / (2 * (Rf30 - Rn30) / C + 2 * R["tau_selected_us"] * 1e-6)
R["feasible_intervals_Hz"] = [list(map(float, x)) for x in iv if x[1] - x[0] >= 20][:12]

# minimum antenna area (ambiguity constraint)
R["A_min_m2"] = 4 * VS * LAM * R0 * math.tan(math.radians(TH_I)) / C
R["A_ant_m2"] = L_ANT * W_ANT

# NESZ from the SAR radar equation (derived in Section 12.4)
G = 4 * math.pi * ETA_A * L_ANT * W_ANT / LAM ** 2
P_AVG = P_PEAK * DUTY
F = 10 ** (F_DB / 10); LS = 10 ** (LS_DB / 10)
def nesz(p_avg=P_AVG, r=R0, th=TH_I, b=B_R, g=G):
    return (4 * (4 * math.pi) ** 3 * r ** 3 * KB * T0 * F * LS * b * VS * math.sin(math.radians(th))
            / (p_avg * g ** 2 * LAM ** 3 * C))
R.update(G_dBi=10 * math.log10(G), P_avg_W=P_AVG, NESZ_dB=10 * math.log10(nesz()))
R["NESZ_half_power_dB"] = 10 * math.log10(nesz(p_avg=P_AVG / 2))
R["NESZ_at_inc15_dB"] = 10 * math.log10(nesz(r=geom(15.0)[2], th=15.0))
R["NESZ_at_inc35_dB"] = 10 * math.log10(nesz(r=geom(35.0)[2], th=35.0))
# second route: assemble single-pulse SNR x compression gains for sigma0 = NESZ -> SNR = 1
s0 = nesz()
d_az = L_ANT / 2 * vg / VS; d_g = C / (2 * B_R * math.sin(math.radians(TH_I)))
tau = R["tau_selected_us"] * 1e-6; prf = R["PRF_selected_Hz"]
snr1 = P_PEAK * G ** 2 * LAM ** 2 * s0 * d_az * d_g / ((4 * math.pi) ** 3 * R0 ** 4 * KB * T0 * F * B_R * LS)
snr = snr1 * (tau * B_R) * (prf * R["T_ill_s"]) * (DUTY / (tau * prf))
R["check_SNR_at_NESZ_second_route"] = snr

# ---------------------------------------------------------------- WE12.2 Sentinel-1 IW (ESA-S1)
H1 = 693e3
def gd_from_inc(ti_deg, h):
    ti = math.radians(ti_deg)
    tlk = math.asin(RE * math.sin(ti) / (RE + h))
    return RE * (ti - tlk)
sw_s1 = gd_from_inc(46.0, H1) - gd_from_inc(29.1, H1)
R.update(S1_swath_km=sw_s1 / 1e3, S1_swath_pub_km=250.0, S1_swath_diff_pct=100 * (sw_s1 / 250e3 - 1))
R["S1_flat_swath_km"] = H1 * (math.tan(math.radians(46.0)) - math.tan(math.radians(29.1))) / 1e3
a1 = (RE + H1); v1 = math.sqrt(MU / a1); lam1 = C / 5.405e9
r_mid1 = geom(38.0, H1)[2]
R["S1_A_min_m2"] = 4 * v1 * lam1 * r_mid1 * math.tan(math.radians(38.0)) / C
R["S1_A_ant_m2"] = 12.3 * 0.821
R["S1_BD_Hz"] = 2 * v1 / 12.3
R["S1_slant_res_100MHz_m"] = C / (2 * 100e6)

# range cell migration over the synthetic aperture
Lsa = LAM * R0 / L_ANT
R["RCM_m"] = math.sqrt(R0 ** 2 + (Lsa / 2) ** 2) - R0
R["RCM_cells"] = R["RCM_m"] / R["slant_res_m"]
# ---------------------------------------------------------------- InSAR
R["height_ambiguity_Bperp200_m"] = LAM * R0 * math.sin(math.radians(TH_I)) / (2 * 200.0)
R["los_per_fringe_X_mm"] = LAM / 2 * 1e3
R["los_per_fringe_C_mm"] = lam1 / 2 * 1e3

# ---------------------------------------------------------------- problems
R["P1_B_for_1m_MHz"] = C / (2 * 1.0) / 1e6
R["P1_ground_res_30deg_m"] = 1.0 / math.sin(math.radians(30.0))
R["A_margin_pct"] = 100 * (R["A_ant_m2"] / R["A_min_m2"] - 1)
R["az_finer_than_L2_pct"] = 100 * (1 - R["az_res_spaceborne_m"] / R["az_res_flat_m"])
R["swath_sph_vs_flat_pct"] = 100 * (R["swath_beam_km"] - R["swath_beam_flat_approx_km"]) / R["swath_beam_km"]
R["P3_NESZ_change_dB"] = R["NESZ_half_power_dB"] - R["NESZ_dB"]
R["P4_spotlight_res_1deg_m"] = LAM / (2 * math.radians(1.0))
fs = 1.2 * B_R
R["P5_rate_during_window_Gbps"] = fs * 2 * 8 / 1e9
R["P5_avg_rate_Mbps"] = fs * 2 * 8 * 0.20 / 1e6
R["P5_ratio_to_HIGH"] = R["P5_avg_rate_Mbps"] * 1e6 / 128000.0
R["P2_PRF_max_30km_Hz"] = R["PRF_max_range_amb_Hz"]

# zebra grid: for each PRF and incidence, 1 = transmit blocking, 2 = nadir echo, 0 = clear (tau at 15 % duty)
zp = np.arange(3000.0, 9000.0, 10.0); zi = np.arange(10.0, 50.0, 0.1)
Z = np.zeros((len(zi), len(zp)), dtype=int)
for j, prf in enumerate(zp):
    T = 1 / prf; tau = DUTY / prf
    for i, ti in enumerate(zi):
        t = 2 * geom(ti)[2] / C
        ph = (t % T) / T
        if ph < tau / T + 0.05 or ph > 0.95:
            Z[i, j] = 1
        else:
            dn = ((t - 2 * H / C) % T) / T
            if dn < tau / T + 0.025 or dn > 0.975:
                Z[i, j] = 2
timing = dict(prfs=prfs.tolist(), ok=ok.astype(int).tolist(), zp=zp.tolist(), zi=zi.tolist(),
              Z=Z.tolist(), inc_near_30=None)
from scipy.optimize import brentq
def inc_for_central(gc):
    return brentq(lambda ti: geom(ti)[1] - gc, 1.0, 80.0)
R["inc_near_30km_deg"] = inc_for_central(g - SW / 2 / RE)
R["inc_far_30km_deg"] = inc_for_central(g + SW / 2 / RE)
timing["inc_30km"] = [R["inc_near_30km_deg"], R["inc_far_30km_deg"]]
timing["prf_sel"] = R["PRF_selected_Hz"]
out = dict(results=R, timing=timing)
(HERE / "ch12_sar.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:34s} {v}")

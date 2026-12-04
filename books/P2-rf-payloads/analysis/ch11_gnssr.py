#!/usr/bin/env python3
"""P2 Chapter 11 -- GNSS reflectometry: specular points under EOSAT-1 for one
orbit (WE11.1), iso-delay and glistening-zone geometry, a first-principles
geometric-optics delay-Doppler map, and the specular SNR (WE11.2).

Run: python3 analysis/ch11_gnssr.py -> stdout + ch11_gnssr.json
EOSAT-1: SGP4 from orbit.yaml. GPS: the nominal 31-satellite Keplerian
constellation of ch10_occultation_count.py [ASSUMPTION]. Spherical Earth 6371 km.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import minimize_scalar, brentq
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
RE = float(orbit["earth_radius_km"]) * 1e3
H = float(orbit["altitude_km"]) * 1e3
N_REV = float(orbit["tle_line2"][52:63])
MU = 398600.4418e9
C = 299_792_458.0
F_L1 = 1575.42e6
LAM = C / F_L1
CHIP = C / 1.023e6                       # m per C/A chip
KB = 1.380649e-23
R = {"lambda_m": LAM, "chip_m": CHIP}

# ---------------------------------------------------------------- specular point solver
def specular(T, Rx):
    """Specular point on a sphere of radius RE for transmitter T and receiver Rx
    (vectors in m). Fermat: minimise |T-S| + |S-Rx| over S on the great circle in
    the plane of T, Rx and the Earth's centre."""
    e1 = Rx / np.linalg.norm(Rx)
    t_perp = T - np.dot(T, e1) * e1
    e2 = t_perp / np.linalg.norm(t_perp)
    th_max = math.atan2(np.dot(T, e2), np.dot(T, e1))
    f = lambda th: (np.linalg.norm(T - RE * (math.cos(th) * e1 + math.sin(th) * e2)) +
                    np.linalg.norm(Rx - RE * (math.cos(th) * e1 + math.sin(th) * e2)))
    res = minimize_scalar(f, bounds=(0.0, th_max), method="bounded", options={"xatol": 1e-10})
    S = RE * (math.cos(res.x) * e1 + math.sin(res.x) * e2)
    n = S / RE
    ur = (Rx - S) / np.linalg.norm(Rx - S)
    ut = (T - S) / np.linalg.norm(T - S)
    inc_r = math.degrees(math.acos(np.clip(np.dot(n, ur), -1, 1)))
    inc_t = math.degrees(math.acos(np.clip(np.dot(n, ut), -1, 1)))
    return S, inc_r, inc_t

# limiting-case check: GPS directly above EOSAT-1 -> specular at the sub-satellite point
Rx0 = np.array([RE + H, 0.0, 0.0]); T0 = np.array([26559.7e3, 1.0, 0.0])
S0, i0r, i0t = specular(T0, Rx0)
R["check_zenith_specular_offset_m"] = float(np.linalg.norm(S0 - np.array([RE, 0, 0])))

# ---------------------------------------------------------------- WE11.1 one orbit of specular points
sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
jd0, fr0 = jday(2026, 8, 20, 12, 0, 0.0)
P_orb = 86400.0 / N_REV
t = np.arange(0.0, P_orb, 10.0)
err, r_l, v_l = sat.sgp4_array(np.full_like(t, jd0), fr0 + t / 86400.0)
r_l = r_l * 1e3

A_GPS = 26559.7e3; INC = math.radians(55.0); w_gps = math.sqrt(MU / A_GPS ** 3)
per_plane = [6, 5, 5, 5, 5, 5]
gps = [(math.radians(60.0 * p), 2 * math.pi * k / n + math.radians(15.0 * p))
       for p, n in enumerate(per_plane) for k in range(n)]

def gps_pos(raan, u0, tt):
    u = u0 + w_gps * tt
    xo, yo = A_GPS * math.cos(u), A_GPS * math.sin(u)
    return np.array([math.cos(raan) * xo - math.sin(raan) * math.cos(INC) * yo,
                     math.sin(raan) * xo + math.cos(raan) * math.cos(INC) * yo,
                     math.sin(INC) * yo])

def gmst(jdf):
    return math.radians((280.46061837 + 360.98564736629 * (jdf - 2451545.0)) % 360.0)

pts, counts45, counts30, counts60, snell_res = [], [], [], [], []
for i, tt in enumerate(t):
    rx = r_l[i]
    n45 = n30 = n60 = 0
    for raan, u0 in gps:
        T = gps_pos(raan, u0, tt)
        # GPS must be above the receiver's horizon for a reflection to exist
        if np.dot(T - rx, rx) <= -np.linalg.norm(T - rx) * np.linalg.norm(rx) * math.cos(math.asin(RE / np.linalg.norm(rx))):
            pass
        S, ir, it = specular(T, rx)
        if ir >= 90.0 or it >= 90.0:
            continue
        snell_res.append(abs(ir - it))
        if ir < 60: n60 += 1
        if ir < 45:
            n45 += 1
            th = gmst(jd0 + fr0 + tt / 86400.0)
            xe = math.cos(th) * S[0] + math.sin(th) * S[1]
            ye = -math.sin(th) * S[0] + math.cos(th) * S[1]
            pts.append(dict(t=float(tt), lat=math.degrees(math.asin(S[2] / RE)),
                            lon=math.degrees(math.atan2(ye, xe)), inc=ir))
        if ir < 30: n30 += 1
    counts45.append(n45); counts30.append(n30); counts60.append(n60)
sub = []
for i, tt in enumerate(t):
    th = gmst(jd0 + fr0 + tt / 86400.0)
    p = r_l[i]
    xe = math.cos(th) * p[0] + math.sin(th) * p[1]; ye = -math.sin(th) * p[0] + math.cos(th) * p[1]
    sub.append((math.degrees(math.atan2(ye, xe)), math.degrees(math.asin(p[2] / np.linalg.norm(p)))))
R.update(orbit_period_s=P_orb, mean_sp_inc_lt30=float(np.mean(counts30)),
         mean_sp_inc_lt45=float(np.mean(counts45)), mean_sp_inc_lt60=float(np.mean(counts60)),
         min_sp_inc_lt45=int(min(counts45)), max_sp_inc_lt45=int(max(counts45)),
         snell_max_residual_deg=float(max(snell_res)))
R["offnadir_at_inc45_deg"] = math.degrees(math.asin(RE / (RE + H) * math.sin(math.radians(45))))

# analytic check: fraction of GPS satellites whose specular incidence < 45 deg.
# A GPS at zenith angle z (from the specular point) ... use the receiver-centred cap:
# for a distant transmitter, incidence at the specular point equals the transmitter's
# zenith angle there; specular points with incidence < theta lie within central angle
# gamma(theta) of the sub-satellite point. A GPS satellite produces such a point if its
# direction lies within the cone where the incidence < theta, i.e. within angle theta of
# the local zenith at S. Averaged, the number is about N_vis_cap: N * (solid angle of
# directions from Earth's centre that give incidence < theta) / 4 pi, taking GPS at
# infinity, which is N * (1 - cos(theta + gamma)) / 2 approximately.
def gamma_of_inc(inc_deg):
    eta = math.asin(RE / (RE + H) * math.sin(math.radians(inc_deg)))
    return math.radians(inc_deg) - eta
for th in (30, 45, 60):
    g = gamma_of_inc(th)
    # A transmitter whose zenith angle at S is th lies at geocentric angle
    # psi = th - asin(RE sin th / A_GPS) from S; S lies at geocentric angle g from the
    # sub-satellite point. Specular incidence < th therefore requires the GPS to lie within
    # geocentric angle g + psi of the receiver's zenith (cap fraction (1 - cos)/2).
    psi = math.radians(th) - math.asin(RE * math.sin(math.radians(th)) / A_GPS)
    R[f"analytic_sp_inc_lt{th}"] = len(gps) * (1 - math.cos(g + psi)) / 2
    R[f"ground_dist_inc{th}_km"] = RE * g / 1e3
    R[f"offnadir_inc{th}_deg"] = math.degrees(math.asin(RE / (RE + H) * math.sin(math.radians(th))))

# ---------------------------------------------------------------- iso-delay and glistening zone
def delay_flat(s, h=H):
    return math.sqrt(s * s + h * h) - h
def delay_sph(s, h=H):
    d = s * s / (2 * RE)
    return math.sqrt(s * s + (h + d) ** 2) - h + d
rho_flat = brentq(lambda s: delay_flat(s) - CHIP, 1.0, 2e5)
rho_sph = brentq(lambda s: delay_sph(s) - CHIP, 1.0, 2e5)
R.update(isodelay_1chip_flat_km=rho_flat / 1e3, isodelay_1chip_sph_km=rho_sph / 1e3,
         isodelay_1chip_analytic_km=math.sqrt(2 * H * CHIP + CHIP ** 2) / 1e3,
         first_chip_area_km2=math.pi * rho_sph ** 2 / 1e6)
# at incidence theta (flat, GPS at infinity): semi-axes rho/cos(theta) along the plane, rho across
for th in (30, 60):
    R[f"isodelay_axes_inc{th}_km"] = [rho_flat / math.cos(math.radians(th)) / 1e3, rho_flat / 1e3]

# ---------------------------------------------------------------- DDM model (nadir geometry)
P_INC_DBW = -158.5          # ISGPS200 minimum at the surface, 0 dBic equivalent (conservative)
G_R_DBI = 6.0               # [ASSUMPTION] nadir patch
R2 = 0.65                   # [ASSUMPTION] |R|^2, LHCP reflectivity of sea water near normal incidence
TSYS = 344.7                # K, H1
T_COH = 1e-3
A_LEO = (MU / (N_REV * 2 * math.pi / 86400.0) ** 2) ** (1 / 3)
V_RX = math.sqrt(MU / A_LEO)          # 7616 m/s, from the TLE mean motion
R["v_rx_ms"] = V_RX

def ddm(h=H, g_dbi=G_R_DBI, mss=0.02, half=90e3, step=500.0):
    x = np.arange(-half, half + step / 2, step)
    X, Y = np.meshgrid(x, x)
    Rr = np.sqrt(X ** 2 + Y ** 2 + h ** 2)
    qz = h / Rr + 1.0
    qx, qy = -X / Rr, -Y / Rr
    q2 = qx ** 2 + qy ** 2 + qz ** 2
    s2 = (qx ** 2 + qy ** 2) / qz ** 2
    sigma0 = R2 * (q2 / qz ** 2) ** 2 * np.exp(-s2 / mss) / mss
    p_inc = 10 ** (P_INC_DBW / 10); g = 10 ** (g_dbi / 10)
    p = p_inc * g * sigma0 * step * step / (4 * math.pi * Rr ** 2)          # W per cell
    tau = (Rr - h) / CHIP                                                    # chips
    fd = V_RX * X / (LAM * Rr)                                               # Hz
    taus = np.arange(-1.0, 6.0 + 1e-9, 0.25)
    fds = np.arange(-5000.0, 5000.0 + 1e-6, 250.0)
    pv, tv, fv = p.ravel(), tau.ravel(), fd.ravel()
    lam_m = np.clip(1 - np.abs(taus[:, None] - tv[None, :]), 0, None) ** 2   # Lambda^2
    sinc = np.sinc((fds[:, None] - fv[None, :]) * T_COH) ** 2
    D = (lam_m * pv[None, :]) @ sinc.T                                       # [delay, doppler]
    ddm.last_waveform = (lam_m * pv[None, :]).sum(axis=1)                     # delay waveform, no Doppler filter
    return taus, fds, D, float(pv.sum())

taus, fds, D, ptot = ddm()
noise = KB * TSYS / T_COH
peak = float(D.max())
R.update(P_inc_dBW=P_INC_DBW, noise_bin_dBW=10 * math.log10(noise),
         ddm_peak_dBW=10 * math.log10(peak), snr_1ms_dB=10 * math.log10(peak / noise),
         snr_1s_incoh_dB=10 * math.log10(peak / noise * math.sqrt(1000)),
         incoh_gain_1000_dB=10 * math.log10(math.sqrt(1000)),
         total_scattered_dBW=10 * math.log10(ptot),
         check_flat_mirror_dBW=P_INC_DBW + G_R_DBI + 10 * math.log10(R2),
         )
# energy check: total diffuse power over a wide area vs a flat mirror of the same reflectivity
_, _, _, ptot_wide = ddm(half=600e3, step=2000.0)
R["total_scattered_wide_dBW"] = 10 * math.log10(ptot_wide)
R["check_wide_minus_mirror_dB"] = R["total_scattered_wide_dBW"] - R["check_flat_mirror_dBW"]
ipk = np.unravel_index(np.argmax(D), D.shape)
R["ddm_peak_delay_chips"] = float(taus[ipk[0]]); R["ddm_peak_doppler_Hz"] = float(fds[ipk[1]])
R["glistening_radius_km_mss0p02"] = 2 * H * math.sqrt(0.02) / 1e3
R["equiv_GPS_EIRP_dBW"] = P_INC_DBW + 20 * math.log10(4 * math.pi * (A_GPS - RE) / LAM)
# wind sensitivity: peak SNR for mss 0.01 and 0.03
for m in (0.01, 0.03):
    _, _, Dm, _ = ddm(mss=m)
    R[f"snr_1ms_mss{m:g}_dB"] = 10 * math.log10(Dm.max() / noise)
# CYGNSS scaling check: 14 dBi at 510 km (RUF2016)
_, _, Dc, _ = ddm(h=510e3, g_dbi=14.0)
R["snr_1ms_cygnss_like_dB"] = 10 * math.log10(Dc.max() / noise)
R["cygnss_minus_eosat_dB"] = R["snr_1ms_cygnss_like_dB"] - R["snr_1ms_dB"]
# altitude effect (problem): 800 km
_, _, _, _ = ddm(half=200e3, step=1000.0)
wf513 = ddm.last_waveform.max()
_, _, D8w, _ = ddm(h=800e3, half=250e3, step=1000.0)
wf800 = ddm.last_waveform.max()
R["waveform_peak_800_minus_513_dB"] = 10 * math.log10(wf800 / wf513)
_, _, D8, _ = ddm(h=800e3, half=120e3)
R["snr_1ms_800km_dB"] = 10 * math.log10(D8.max() / noise)
R["alt_800_minus_513_dB"] = R["snr_1ms_800km_dB"] - R["snr_1ms_dB"]
R["alt_ratio_dB_1_over_h"] = 10 * math.log10(H / 800e3)

# accommodation: effective aperture of a 6 dBi L1 antenna (60 % efficiency) vs the -Z face
R["patch6dBi_area_m2"] = 10 ** (G_R_DBI / 10) * LAM ** 2 / (4 * math.pi * 0.6)
R["mz_face_area_m2"] = 0.100 * 0.226
R["patch_frac_of_mz_pct"] = 100 * R["patch6dBi_area_m2"] / R["mz_face_area_m2"]
# data: DDM of 17 delay x 11 Doppler bins, 4 bytes, 4 specular points, 1 Hz [ASSUMPTION]
ddm_Bps = 17 * 11 * 4 * 4
R["ddm_Bps"] = ddm_Bps
R["ddm_MB_day"] = ddm_Bps * 86400 / 1e6
R["ddm_share_HIGH_370p8_pct"] = 100 * R["ddm_MB_day"] / 370.8
R["ddm_share_LOW_46p4_pct"] = 100 * R["ddm_MB_day"] / 46.4
# refined payload capacities of Chapter 5 WE5.1 (P2-DR-06), added at review 2026-12-03
_c05 = json.load(open(HERE / "ch05_adc_sdr.json"))["A_contacts"]
R["ddm_share_HIGH_refined_pct"] = 100 * R["ddm_MB_day"] / _c05["capacity_high_refined_mb_day"]
R["ddm_share_LOW_refined_pct"] = 100 * R["ddm_MB_day"] / _c05["capacity_low_refined_mb_day"]
# observables only (8 bytes per SP per second)
R["obs_MB_day"] = 8 * 4 * 86400 / 1e6
R["despread_gain_1ms_dB"] = 10 * math.log10(1023)
R["snr_1s_3dBic_dB"] = R["snr_1s_incoh_dB"] - 3.0
R["fresnel_radius_coherent_m"] = math.sqrt(LAM * H)
R["mss_0p01_minus_0p03_dB"] = R["snr_1ms_mss0.01_dB"] - R["snr_1ms_mss0.03_dB"]
R["mss_error_per_dB"] = 0.02 / R["mss_0p01_minus_0p03_dB"]   # secant slope over 0.01-0.03

out = dict(results=R, specular_points=pts, subtrack=sub,
           ddm=dict(taus=taus.tolist(), fds=fds.tolist(), D_dBW=(10 * np.log10(D + 1e-40)).tolist()),
           counts45=counts45, t=t.tolist())
(HERE / "ch11_gnssr.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:34s} {v}")

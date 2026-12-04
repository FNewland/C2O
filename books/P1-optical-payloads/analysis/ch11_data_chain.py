#!/usr/bin/env python3
"""P1 Chapter 11 -- The payload data chain and compression: analysis.

  A  Readout and interface: pixel rates, raw data rate (H2), SpaceWire link
     rate needed (10-bit data characters).
  B  Storage: raw frames in the 20 000 MB store.
  C  Compression of synthetic EOSAT-1 scenes built from the instrument's own
     radiometric model (ocean, ocean front, coast/land, broken cloud):
       (i)   zeroth-order entropy of unit-delay (west-neighbour) residuals,
       (ii)  a simplified CCSDS 121 Rice coder (J = 16, split-sample options
             k = 0..13 plus no-compression, 4-bit option ID) on the same
             residuals -- bits actually produced,
       (iii) entropy of residuals of a 3-D predictor (spatial average of west
             and north neighbours, plus the previous band's prediction error
             where that lowers the residual variance) as a crude stand-in for
             CCSDS 123 adaptive prediction,
       (iv)  closed-loop near-lossless coding with error limit m (north
             predictor), entropy of the quantised residual index.
     Check: the ocean-scene entropy is compared with the Gaussian closed form
     log2(sigma_r sqrt(2 pi e)).
  D  Product definitions that fit the 4 MiB courseware image.
  E  Daily downlink capacity and the number of 59 km strips returned.
  F  Packet and CFDP overhead for a 25 MB product.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch09_instrument as M

HERE = Path(__file__).resolve().parent
OUT: dict = {}
rng = np.random.default_rng(20261201)
NB = len(M.BANDS)

# ---------------------------------------------------------------- A
v_g = M.ground_speed_km_s()
line_matched = v_g * 1e3 / M.GSD_M
A = dict(px_rate_per_band_mpx=M.N_PX * M.LINE_RATE_CFG / 1e6,
         px_rate_total_mpx=M.N_PX * NB * M.LINE_RATE_CFG / 1e6,
         raw_rate_cfg_mbps=M.N_PX * NB * M.BITS * M.LINE_RATE_CFG / 1e6,
         raw_rate_matched_mbps=M.N_PX * NB * M.BITS * line_matched / 1e6,
         raw_rate_16bit_mbps=M.N_PX * NB * 16 * M.LINE_RATE_CFG / 1e6,
         bytes_per_line=M.N_PX * NB * M.BITS / 8,
         frame_bytes=M.N_PX * NB * M.BITS / 8 * M.DEFAULT_LINES,
         readout_time_4MiB_s=M.IMAGE_MB_CFG * 2 ** 20 * 8 / (M.N_PX * NB * M.BITS * M.LINE_RATE_CFG))
# SpaceWire data character: 10 bits (parity, data-control flag, 8 data bits).
# 12-bit samples carried in 16-bit words (2 bytes per sample) -- ASSUMPTION.
A["rate_ratio_focal_to_HIGH"] = A["raw_rate_cfg_mbps"] * 1e6 / M.HIGH_BPS
A["spw_line_rate_needed_mbps_packed"] = A["raw_rate_cfg_mbps"] * 10 / 8
A["spw_line_rate_needed_mbps_16bit"] = A["raw_rate_16bit_mbps"] * 10 / 8
OUT["A"] = A

# ---------------------------------------------------------------- B
B = dict(store_mb=M.STORE_MB, raw_frames_in_store=M.STORE_MB * 1e6 / A["frame_bytes"],
         courseware_images_in_store=M.STORE_MB / M.IMAGE_MB_CFG,
         frames_per_store_at_ratio={})
OUT["B"] = B

# ---------------------------------------------------------------- C  scenes
NL, NP = 256, 1024


def gauss_field(scale_px, amp, shape=(NL, NP)):
    """Smooth random field (Gaussian spectrum) with rms amp."""
    ky = np.fft.fftfreq(shape[0])[:, None]
    kx = np.fft.fftfreq(shape[1])[None, :]
    filt = np.exp(-(kx ** 2 + ky ** 2) * (2 * np.pi * scale_px) ** 2 / 2)
    w = np.fft.ifft2(np.fft.fft2(rng.standard_normal(shape)) * filt).real
    w = w / w.std() * amp
    return w


def to_dn(rad):
    """rad: dict band -> radiance field; returns uint16 DN cube (bands, lines, px)."""
    cube = np.zeros((NB, NL, NP), dtype=np.int32)
    for i, b in enumerate(M.BANDS):
        S = M.electrons(1.0, b) * rad[b]                      # electrons (linear in L)
        noise = np.sqrt(np.clip(S, 0, None) + M.DARK_E_S * M.T_INT_S + M.READ_E ** 2)
        e = S + noise * rng.standard_normal(S.shape)
        dn = np.floor(np.clip(e, 0, M.FULL_WELL_E) / M.GAIN_E_PER_DN)
        cube[i] = np.clip(dn, 0, 2 ** M.BITS - 1)
    return cube


def scene_ocean():
    st = gauss_field(60, 0.005)                             # 0.5 % TOA mesoscale structure
    return {b: M.LTYP[b] * (1 + st) for b in M.BANDS}


def scene_front():
    x = np.arange(NP)[None, :] * np.ones((NL, 1))
    y = np.arange(NL)[:, None] * np.ones((1, NP))
    edge = 0.5 * (1 + np.tanh((x - NP / 2 - 40 * np.sin(y / 40)) / 3.0))
    st = gauss_field(40, 0.01)
    rad = {}
    for b in M.BANDS:
        step = {443: -0.01, 560: 0.004, 665: 0.002, 865: 0.0}[b]   # 10 % change in Lw(443) at f_w=0.1
        rad[b] = M.LTYP[b] * (1 + st + step * edge)
    return rad


def scene_coast():
    x = np.arange(NP)[None, :] * np.ones((NL, 1))
    land = (x > NP * 0.45 + gauss_field(30, 40)).astype(float)
    tex = np.clip(0.18 + gauss_field(3, 0.05) + gauss_field(25, 0.05), 0.03, 0.5)   # land reflectance texture
    ocean = scene_ocean()
    rad = {}
    for b in M.BANDS:
        veg = {443: 0.4, 560: 0.7, 665: 0.6, 865: 1.6}[b]                      # crude vegetated-land spectrum shape
        L_land = tex * veg * M.planck_solar_irradiance(b) * math.cos(math.radians(35)) / math.pi
        rad[b] = np.where(land > 0, L_land, ocean[b])
    return rad


def scene_cloud():
    c = gauss_field(25, 1.0)
    cloud = c > np.quantile(c, 0.4)                          # 60 % broken cloud
    ocean = scene_ocean()
    return {b: np.where(cloud, M.LMAX[b] * (0.8 + 0.2 * np.abs(gauss_field(5, 1.0))), ocean[b]) for b in M.BANDS}


SCENES = {"open ocean": scene_ocean, "ocean front": scene_front, "coast and land": scene_coast,
          "broken cloud": scene_cloud}


def entropy(r):
    _, counts = np.unique(r, return_counts=True)
    p = counts / counts.sum()
    return float(-(p * np.log2(p)).sum())


def rice_bits(res, J=16, n=12):
    """Simplified CCSDS 121: map residuals to non-negative, J-sample blocks,
    best split-sample option k (0..n-2) or no-compression; ID = 4 bits."""
    d = np.where(res >= 0, 2 * res, -2 * res - 1).astype(np.int64).ravel()
    d = d[: (d.size // J) * J].reshape(-1, J)
    costs = [((d >> k) + 1 + k).sum(axis=1) for k in range(0, n - 1)]
    costs.append(np.full(d.shape[0], n * J))
    best = np.min(np.stack(costs), axis=0) + 4
    return float(best.sum() / d.size)


def residual_unit_delay(cube):
    r = cube[:, :, 1:] - cube[:, :, :-1]
    return r


def residual_3d(cube):
    c = cube.astype(np.int64)
    pred2d = (c[:, 1:, :-1] + c[:, :-1, 1:]) // 2            # mean of west and north
    cur = c[:, 1:, 1:]
    e2d = cur - pred2d
    out = [e2d[0]]
    for i in range(1, NB):
        # previous band's 2-D prediction error, scaled by the band mean ratio
        scale = cur[i].mean() / max(cur[i - 1].mean(), 1)
        e3d = e2d[i] - np.round(scale * e2d[i - 1]).astype(np.int64)
        # crude stand-in for CCSDS 123's adaptive weights: keep the spectral
        # term only where it lowers the residual variance for this band
        out.append(e3d if e3d.var() < e2d[i].var() else e2d[i])
    return np.stack(out)


def near_lossless_north(cube, m):
    """Closed-loop DPCM with the north neighbour, uniform quantiser step 2m+1."""
    c = cube.astype(np.int64)
    rec = np.zeros_like(c)
    rec[:, 0, :] = c[:, 0, :]
    q_all = []
    for l in range(1, c.shape[1]):
        e = c[:, l, :] - rec[:, l - 1, :]
        q = np.sign(e) * ((np.abs(e) + m) // (2 * m + 1))
        rec[:, l, :] = np.clip(rec[:, l - 1, :] + q * (2 * m + 1), 0, 2 ** M.BITS - 1)
        q_all.append(q)
    q_all = np.stack(q_all, axis=1)
    err = rec[:, 1:, :] - c[:, 1:, :]
    return entropy(q_all), int(np.abs(err).max()), float(np.sqrt((err.astype(float) ** 2).mean()))


C = {"scenes": {}}
for name, fn in SCENES.items():
    cube = to_dn(fn())
    ru = residual_unit_delay(cube)
    r3 = residual_3d(cube)
    per_band = {}
    for i, b in enumerate(M.BANDS):
        per_band[str(b)] = dict(mean_dn=float(cube[i].mean()), sat_frac=float((cube[i] >= 4095).mean()),
                                H_unit=entropy(ru[i]), rice_bits=rice_bits(ru[i]), H_3d=entropy(r3[i]))
    nl = {}
    for m in (0, 1, 2, 4, 8):
        H, emax, rmse = near_lossless_north(cube, m)
        nl[str(m)] = dict(H=H, max_err=emax, rmse=rmse, ratio=M.BITS / H)
    avg = lambda key: float(np.mean([per_band[k][key] for k in per_band]))
    C["scenes"][name] = dict(per_band=per_band, H_unit=avg("H_unit"), rice_bits=avg("rice_bits"),
                             H_3d=avg("H_3d"), ratio_unit=M.BITS / avg("H_unit"),
                             ratio_rice=M.BITS / avg("rice_bits"), ratio_3d=M.BITS / avg("H_3d"),
                             near_lossless=nl)
# Gaussian closed-form check on the open-ocean scene (unit-delay residual = difference of two
# independent noisy samples; structure negligible): sigma_r = sqrt(2) sigma_DN
chk = {}
for b in M.BANDS:
    S = M.electrons(M.LTYP[b], b)
    sig_dn = math.sqrt(S + M.DARK_E_S * M.T_INT_S + M.READ_E ** 2) / M.GAIN_E_PER_DN
    sig_r = math.sqrt(2 * sig_dn ** 2 + 1 / 6)              # + quantisation of both samples
    chk[str(b)] = dict(sigma_dn=sig_dn, H_gauss=math.log2(sig_r * math.sqrt(2 * math.pi * math.e)),
                       H_sim=C["scenes"]["open ocean"]["per_band"][str(b)]["H_unit"])
C["gauss_check"] = chk
C["read_noise_dn"] = M.READ_E / M.GAIN_E_PER_DN
OUT["C"] = C
for name in SCENES:
    for key in ("ratio_rice", "ratio_3d"):
        r = C["scenes"][name][key]
        B["frames_per_store_at_ratio"][f"{name} {key}"] = B["raw_frames_in_store"] * r

# ---------------------------------------------------------------- D
MiB4 = M.IMAGE_MB_CFG * 2 ** 20
D = {"bytes": MiB4}
D["full_res_lines"] = MiB4 / A["bytes_per_line"]
D["full_res_strip_km"] = D["full_res_lines"] / M.LINE_RATE_CFG * v_g
for agg_m, bits in ((300.0, 16), (1000.0, 16)):
    k = round(agg_m / M.GSD_M)                     # integer binning factor
    px = M.N_PX // k
    line_bytes = px * NB * bits / 8
    lines = MiB4 / line_bytes
    along_m = k * v_g * 1e3 / M.LINE_RATE_CFG      # k lines at 244 Hz
    D[f"agg_{int(agg_m)}m"] = dict(k=k, px_across=px, bits=bits, line_bytes=line_bytes,
                                   lines=lines, along_m_per_line=along_m,
                                   scene_km=lines * along_m / 1e3, swath_km=px * k * M.GSD_M / 1e3)
roi = int(math.sqrt(MiB4 / (NB * M.BITS / 8)))
D["roi_square_px"] = roi
D["roi_square_km"] = roi * M.GSD_M / 1e3
OUT["D"] = D

# ---------------------------------------------------------------- E
DAILY_CONTACT_H = 5.6           # O1 Ch. 8 (five stations, overlaps counted once)
PASSES_10DEG = 42.5             # O1 NUMBER_LOG (passes per day reaching 10 deg)
STD_DAY_DUMPS = 8               # O1 Ch. 8 standard day
E = {}
cap_std = STD_DAY_DUMPS * MiB4
cap_10 = PASSES_10DEG * MiB4
cap_upper = DAILY_CONTACT_H * 3600 * M.HIGH_BPS * M.DOWNLINK_EFF / 8
E["capacity_bytes"] = dict(standard_day=cap_std, every_10deg_pass=cap_10, all_contact_at_HIGH=cap_upper)
E["raw_frame_bytes"] = A["frame_bytes"]
E["t_dump_raw_frame_h"] = A["frame_bytes"] * 8 / (M.HIGH_BPS * M.DOWNLINK_EFF) / 3600
r_ocean = C["scenes"]["open ocean"]["ratio_3d"]
r_nl1 = C["scenes"]["open ocean"]["near_lossless"]["1"]["ratio"]
E["strips_per_day"] = {}
for cap_name, cap in E["capacity_bytes"].items():
    E["strips_per_day"][cap_name] = dict(raw=cap / A["frame_bytes"], lossless_ocean=cap * r_ocean / A["frame_bytes"],
                                         near_lossless_m1=cap * r_nl1 / A["frame_bytes"])
E["generated_per_day_one_frame_per_orbit_bytes"] = M.REV_PER_DAY * A["frame_bytes"]
OUT["E"] = E

# ---------------------------------------------------------------- F
PRODUCT = 25e6
SP_PRIMARY = 6                   # CCSDS 133.0-B-2 primary header, octets
SP_SECONDARY = 10                # ASSUMPTION: PUS-C-style secondary header length
PDF_MAX = 1024                   # ASSUMPTION: packet data field length used for products
CFDP_FIXED = 4                   # CFDP fixed PDU header octets
CFDP_VAR = 2 + 2 + 2             # ASSUMPTION: 2-octet source ID, sequence number, destination ID
FD_OFFSET = 4                    # file-data PDU segment offset (32-bit, small-file mode)
user = PDF_MAX - SP_SECONDARY - CFDP_FIXED - CFDP_VAR - FD_OFFSET
n_pk = math.ceil(PRODUCT / user)
total = n_pk * (SP_PRIMARY + PDF_MAX)
F = dict(product_bytes=PRODUCT, user_bytes_per_packet=user, packets=n_pk, total_bytes=total,
         overhead_pct=100 * (total / PRODUCT - 1), crc32_bytes=4,
         t_dump_s=total * 8 / M.HIGH_BPS, t_dump_planning_s=PRODUCT * 8 / (M.HIGH_BPS * M.DOWNLINK_EFF))
OUT["F"] = F

# ---------------------------------------------------------------- P  problem answers and checks
P = {}
sig = {b: C["gauss_check"][str(b)]["sigma_dn"] for b in M.BANDS}
for m in ("1", "2", "8"):
    rm = C["scenes"]["open ocean"]["near_lossless"][m]["rmse"]
    P[f"snr_loss_pct_m{m}_443"] = 100 * (1 - 1 / math.sqrt(1 + (rm / sig[443]) ** 2))
    P[f"snr_loss_pct_m{m}_865"] = 100 * (1 - 1 / math.sqrt(1 + (rm / sig[865]) ** 2))
P["p1_1000_agg_lines_16bit_MB"] = 1000 * D["agg_300m"]["line_bytes"] / 1e6
P["p1_1000_agg_lines_12bit_MB"] = 1000 * D["agg_300m"]["px_across"] * NB * 12 / 8 / 1e6
P["p3_half_read_noise_dn"] = 0.5 * C["read_noise_dn"]
P["p3_gain_m1_over_m0"] = C["scenes"]["open ocean"]["near_lossless"]["1"]["ratio"] / C["scenes"]["open ocean"]["near_lossless"]["0"]["ratio"]
P["p7_days_to_fill_store_one_frame_per_orbit"] = M.STORE_MB * 1e6 / E["generated_per_day_one_frame_per_orbit_bytes"]
P["generated_over_upper_bound"] = E["generated_per_day_one_frame_per_orbit_bytes"] / E["capacity_bytes"]["all_contact_at_HIGH"]
P["sim_ocean_ratio_model"] = 4.0 - 0.2 * 2.5          # payload_basic.py: 4.0 - entropy*2.5 with base ocean entropy 0.2
P["courseware_frames_per_raw"] = A["frame_bytes"] / (M.IMAGE_MB_CFG * 2 ** 20)
pure_s = PRODUCT * 8 / M.HIGH_BPS
P["F_link_MB"] = F["total_bytes"] / 1e6
P["F_pure_channel_s"] = pure_s
P["F_allowance_s"] = F["t_dump_planning_s"] - pure_s
P["F_packet_share_of_allowance"] = (F["t_dump_s"] - pure_s) / (F["t_dump_planning_s"] - pure_s)
# Worked example 11.4 product mix on the every-10-deg-pass capacity
mix = dict(agg300_dumps=20, crop_dumps=10, rest_dumps=PASSES_10DEG - 30)
P["mix_agg300_MB"] = mix["agg300_dumps"] * MiB4 / 1e6
P["mix_crop_MB"] = mix["crop_dumps"] * MiB4 / 1e6
P["mix_rest_MB"] = mix["rest_dumps"] * MiB4 / 1e6
P["mix_raw_m1_MB"] = A["frame_bytes"] / r_nl1 / 1e6
P["mix_total_MB"] = P["mix_agg300_MB"] + P["mix_crop_MB"] + P["mix_rest_MB"]
P["mix_track_km"] = mix["agg300_dumps"] * D["agg_300m"]["scene_km"]
P["agg300_scenes_per_day"] = E["capacity_bytes"]["every_10deg_pass"] / MiB4
P["std_day_share_of_mix"] = STD_DAY_DUMPS / PASSES_10DEG
P["along_m_per_ms"] = v_g * 1e3 * 1e-3
P["along_px_per_ms"] = P["along_m_per_ms"] / M.GSD_M
OUT["P"] = P

(HERE / "ch11_data_chain.json").write_text(json.dumps(OUT, indent=2), encoding="utf-8")

print(f"A px rate {A['px_rate_per_band_mpx']:.3f} Mpx/s/band, {A['px_rate_total_mpx']:.3f} total; raw {A['raw_rate_cfg_mbps']:.1f} Mbit/s (matched {A['raw_rate_matched_mbps']:.1f}; 16-bit words {A['raw_rate_16bit_mbps']:.1f}); "
      f"SpW needed {A['spw_line_rate_needed_mbps_packed']:.1f} / {A['spw_line_rate_needed_mbps_16bit']:.1f} Mbit/s; line {A['bytes_per_line']:.0f} B; frame {A['frame_bytes']/1e6:.2f} MB; 4 MiB readout {A['readout_time_4MiB_s']:.3f} s; focal/HIGH {A['rate_ratio_focal_to_HIGH']:.0f}")
print(f"B raw frames in store {B['raw_frames_in_store']:.0f}; courseware images {B['courseware_images_in_store']:.0f}")
for name, s in C["scenes"].items():
    nl = s["near_lossless"]
    print(f"C {name}: H_unit {s['H_unit']:.2f} b (ratio {s['ratio_unit']:.2f}); Rice {s['rice_bits']:.2f} b (ratio {s['ratio_rice']:.2f}); H_3d {s['H_3d']:.2f} b (ratio {s['ratio_3d']:.2f})")
    print("   near-lossless (north DPCM): " + "; ".join(f"m={m}: H {v['H']:.2f} b, ratio {v['ratio']:.2f}, max err {v['max_err']}, rmse {v['rmse']:.2f}" for m, v in nl.items()))
    print("   per band: " + "; ".join(f"{b}: mean {v['mean_dn']:.0f} DN sat {100*v['sat_frac']:.0f} % Hu {v['H_unit']:.2f} R {v['rice_bits']:.2f} H3 {v['H_3d']:.2f}" for b, v in s["per_band"].items()))
for b, v in C["gauss_check"].items():
    print(f"   gauss check {b}: sigma {v['sigma_dn']:.2f} DN, H_gauss {v['H_gauss']:.2f}, H_sim {v['H_sim']:.2f}")
print(f"   read noise {C['read_noise_dn']:.2f} DN")
print(f"D 4 MiB = {D['full_res_lines']:.1f} full-res lines = {D['full_res_strip_km']:.2f} km; ROI {D['roi_square_px']} px square = {D['roi_square_km']:.1f} km")
for k in ("agg_300m", "agg_1000m"):
    d = D[k]
    print(f"  {k}: bin {d['k']}, {d['px_across']} px, {d['line_bytes']:.0f} B/line, {d['lines']:.0f} lines x {d['along_m_per_line']:.0f} m = {d['scene_km']:.0f} km x {d['swath_km']:.0f} km")
for k, v in E["capacity_bytes"].items():
    s = E["strips_per_day"][k]
    print(f"E {k}: {v/1e6:.1f} MB/day -> strips raw {s['raw']:.2f}, lossless ocean {s['lossless_ocean']:.2f}, near-lossless m=1 {s['near_lossless_m1']:.2f}")
print(f"  raw frame dump {E['t_dump_raw_frame_h']:.2f} h; one frame per orbit generates {E['generated_per_day_one_frame_per_orbit_bytes']/1e6:.0f} MB/day")
print(f"F {F['packets']} packets x ({SP_PRIMARY}+{PDF_MAX}) B, user {F['user_bytes_per_packet']} B -> overhead {F['overhead_pct']:.2f} %; dump {F['t_dump_s']:.0f} s raw channel, planning {F['t_dump_planning_s']:.0f} s")
print("P " + "; ".join(f"{k} {v:.3f}" for k, v in P.items()))

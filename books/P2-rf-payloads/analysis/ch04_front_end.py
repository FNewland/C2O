#!/usr/bin/env python3
"""P2 Chapter 4 -- front-end linearity, blocking and self-interference for
EOSAT-1/AIS (WE4.2, WE4.1, Fig 4.2, Fig 4.3, problems).

Inputs
  ttc.yaml   beacon.dl_freq_mhz 437.5, beacon.rf_power_w 1.0, beacon duty from
             SID 11 (28 B at 1000 bit/s every 30 s); dl_freq_mhz 2200,
             pa_nominal_power_w 2.0, pa_max_power_w 5.0
  MC-PSA4    PSA4-5043+ table (5 V) interpolated in log f
  E3         NF 0.75 dB; SAW after LNA in the baseline
  [ASSUMPTION] antenna-to-antenna isolation 20 dB (UHF beacon -> VHF monopole)
  [ASSUMPTION] antenna-to-antenna isolation 30 dB (S-band patch -> VHF monopole)
  series baseline: OBC clock 80 MHz (GR712RC-class, stated extension)

Checks
  hand IM3 formula vs a two-tone numerical simulation of a memoryless cubic
  amplifier calibrated to the same IIP3; spur search vs a brute-force grid.

Run:  python3 analysis/ch04_front_end.py [--json]
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))

PSA4 = {50: (0.73, 25.4, 18.9, 31.0), 500: (0.65, 22.1, 19.3, 32.1),
        1000: (0.75, 18.4, 19.8, 33.5), 2000: (0.98, 13.3, 20.7, 32.7),
        3000: (1.1, 10.2, 21.2, 33.6), 4000: (1.44, 8.0, 21.5, 32.6)}
ABS_MAX_CONT_DBM = 17.0   # MC-PSA4 absolute maximum RF input, continuous
ABS_MAX_5MIN_DBM = 23.0


def psa4(f_mhz, idx):
    fs = np.array(sorted(PSA4)); vals = np.array([PSA4[f][idx] for f in fs])
    return float(np.interp(math.log10(f_mhz), np.log10(fs), vals))


def lna_at(f_mhz):
    nf, g, op1, oip3 = (psa4(f_mhz, i) for i in range(4))
    return {"nf_db": nf, "gain_db": g, "op1db_dbm": op1, "oip3_dbm": oip3,
            "ip1db_dbm": op1 - g + 1.0,          # input-referred 1 dB compression point
            "iip3_dbm": oip3 - g}


F_AIS = 161.975
F_BCN = float(ttc["beacon"]["dl_freq_mhz"])
P_BCN = 10 * math.log10(ttc["beacon"]["rf_power_w"] * 1e3)
F_SB = float(ttc["dl_freq_mhz"])
P_SB = 10 * math.log10(ttc["pa_nominal_power_w"] * 1e3)
P_SB_MAX = 10 * math.log10(ttc["pa_max_power_w"] * 1e3)
ISO_BCN, ISO_SB = 20.0, 30.0
R = {"inputs": {"beacon_mhz": F_BCN, "beacon_dbm": P_BCN, "sband_mhz": F_SB, "sband_dbm": P_SB,
                "sband_max_dbm": P_SB_MAX, "iso_beacon_db": ISO_BCN, "iso_sband_db": ISO_SB}}
for f in (F_AIS, F_BCN, 1090.0, F_SB):
    R[f"lna_{f:g}MHz"] = lna_at(f)

# ---- beacon duty (SID 11: 28 bytes at 1000 bit/s every 30 s, ttc.yaml comment)
t_key = 28 * 8 / ttc["beacon"]["bps"]
R["beacon_key_s"] = t_key
R["beacon_duty"] = t_key / 30.0
R["beacon_slots_hit_per_key"] = math.ceil(t_key / (60.0 / 2250)) + 1   # AIS slot = 26.67 ms; +1 for straddle

# ---- WE4.2 blocking at the LNA input (no filter ahead of the LNA: E3 baseline)
blk = {}
for name, f, p, iso in (("beacon", F_BCN, P_BCN, ISO_BCN), ("sband_nom", F_SB, P_SB, ISO_SB),
                        ("sband_max", F_SB, P_SB_MAX, ISO_SB)):
    l = lna_at(f)
    pin = p - iso
    blk[name] = {"pin_dbm": pin, "ip1db_dbm": l["ip1db_dbm"], "over_p1db_db": pin - l["ip1db_dbm"],
                 "below_abs_max_cont_db": ABS_MAX_CONT_DBM - pin,
                 # isolation needed to keep the blocker 10 dB below input P1dB
                 "iso_needed_10db_backoff_db": p - (l["ip1db_dbm"] - 10.0)}
R["blocking_no_prefilter"] = blk
# with a pre-LNA LC low-pass/band-pass of given rejection at the blocker [ASSUMPTION values]
R["prefilter_rejection_needed_beacon_db"] = blk["beacon"]["pin_dbm"] - (blk["beacon"]["ip1db_dbm"] - 10.0)
R["prefilter_rejection_needed_sband_max_db"] = blk["sband_max"]["pin_dbm"] - (blk["sband_max"]["ip1db_dbm"] - 10.0)
# isolation sweep for the beacon (Fig/table)
R["beacon_iso_sweep"] = {f"{iso}dB": P_BCN - iso - lna_at(F_BCN)["ip1db_dbm"] for iso in (20, 30, 40, 50)}

# ---- IM3 of the two transmitters inside the LNA: products 2f1-f2, 2f2-f1 etc. land where?
im = {}
for (m, n) in ((2, -1), (-1, 2), (1, -2), (2, 1), (1, 2), (3, -1), (-1, 3)):
    im[f"{m}*bcn{n:+d}*sb"] = abs(m * F_BCN + n * F_SB)
R["im_products_mhz"] = im


# ---- two-tone IM3 hand formula vs numerical simulation (LNA at 162 MHz)
def im3_hand(pin_dbm, iip3_dbm):
    """Output-referred to input: IM3 level (input-referred) = 3 Pin - 2 IIP3."""
    return 3 * pin_dbm - 2 * iip3_dbm


def im3_sim(pin_dbm, iip3_dbm, f1=0.13, f2=0.17, n=2 ** 16):
    """y = x - (4/3)/A_ip3^2 x^3 (unit-gain normalised, voltages in sqrt(mW) into 1 ohm-equivalent)."""
    a_ip3 = math.sqrt(2 * 10 ** (iip3_dbm / 10))       # peak amplitude at IIP3 per tone
    a = math.sqrt(2 * 10 ** (pin_dbm / 10))
    t = np.arange(n)
    k1, k2 = round(f1 * n), round(f2 * n)
    x = a * np.cos(2 * np.pi * k1 * t / n) + a * np.cos(2 * np.pi * k2 * t / n)
    c3 = 4.0 / (3.0 * a_ip3 ** 2)
    yv = x - c3 * x ** 3
    S = np.fft.rfft(yv) / n
    p = lambda k: 10 * math.log10(2 * abs(S[k]) ** 2)   # tone power a^2/2 with |S| = a/2
    k_im = 2 * k1 - k2
    return p(k_im), p(k1)


LNA162 = lna_at(F_AIS)
im3c = {}
for pin in (-60.0, -40.0, -30.0):
    h = im3_hand(pin, LNA162["iip3_dbm"])
    s, fund = im3_sim(pin, LNA162["iip3_dbm"])
    im3c[f"pin{int(pin)}"] = {"hand_dbm": h, "sim_dbm": s, "diff_db": s - h, "fund_dbm": fund}
R["im3_check"] = im3c

# ---- SFDR of the AIS front end (Fig 4.2)
T_SYS = 371.3129    # K, ch02_cascade baseline
B = 25e3
n_floor = -228.6 + 10 * math.log10(T_SYS) + 10 * math.log10(B) + 30
R["sfdr"] = {"noise_floor_dbm": n_floor, "iip3_dbm": LNA162["iip3_dbm"],
             "sfdr_db": 2.0 / 3.0 * (LNA162["iip3_dbm"] - n_floor),
             "ip1db_dbm": LNA162["ip1db_dbm"],
             "compression_dr_db": LNA162["ip1db_dbm"] - n_floor,
             # two-tone input level at which IM3 = noise floor (equal-power tones)
             "pin_at_sfdr_dbm": (2 * LNA162["iip3_dbm"] + n_floor) / 3}
R["sfdr"]["check_im3_at_pin_equals_floor_db"] = im3_hand(R["sfdr"]["pin_at_sfdr_dbm"], LNA162["iip3_dbm"]) - n_floor
# IM3 from two nadir ships (-95.9 dBm each) and from the strongest signals plus 6 dB
R["im3_two_nadir_ships_dbm"] = im3_hand(-95.87, LNA162["iip3_dbm"])
R["im3_two_nadir_ships_below_floor_db"] = n_floor - R["im3_two_nadir_ships_dbm"]

# ---- WE4.1 spur search: |m f1 + n f2| for |m|+|n| <= 7, plus OBC clock harmonics
BANDS = {"AIS1/2": (161.9625, 162.0375),     # 161.975 and 162.025 MHz +- 12.5 kHz
         "AIS_LR_75_76": (156.7625, 156.8375),
         "ADS-B": (1087.7, 1092.3)}
WATCH = 2.0   # MHz proximity reported
hits, near = [], []
for m in range(-7, 8):
    for n in range(-7, 8):
        order = abs(m) + abs(n)
        if order == 0 or order > 7:
            continue
        f = m * F_BCN + n * F_SB
        if f <= 0:
            continue
        for bn, (lo, hi) in BANDS.items():
            dist = 0.0 if lo <= f <= hi else min(abs(f - lo), abs(f - hi))
            if dist == 0.0:
                hits.append((bn, m, n, order, f))
            elif dist <= 25.0:
                near.append((bn, m, n, order, round(f, 3), round(dist, 3)))
R["spur_hits"] = hits
near.sort(key=lambda r: (r[0], r[5]))
R["spur_near_25MHz"] = near
# brute-force check: dense sweep of |m f1 + n f2| without the sign shortcut
cnt = 0
for m, n in itertools.product(range(-7, 8), repeat=2):
    if 0 < abs(m) + abs(n) <= 7:
        f = abs(m * F_BCN + n * F_SB)
        for lo, hi in BANDS.values():
            if lo <= f <= hi:
                cnt += 1
R["spur_check_bruteforce_hits"] = cnt
# nearest product of each order to 1090 and to 162
best = {}
for target_name, tgt in (("162", 162.0), ("1090", 1090.0)):
    for order in range(1, 8):
        cands = [(abs(abs(m * F_BCN + n * F_SB) - tgt), m, n, abs(m * F_BCN + n * F_SB))
                 for m in range(-order, order + 1) for n in range(-order, order + 1)
                 if abs(m) + abs(n) == order]
        d, m, n, f = min(cands)
        best[f"{target_name}_order{order}"] = {"m_bcn": m, "n_sb": n, "f_mhz": f, "dist_mhz": d}
R["nearest_by_order"] = best
# first order whose nearest product is within 2 MHz of 1090 (problem 4.6)
R["lowest_order_within_2MHz_of_1090"] = next((o for o in range(1, 8) if best[f"1090_order{o}"]["dist_mhz"] <= 2.0), None)
# extended search (problem 4.6): lowest order up to 30 with a product within 2 MHz of 1090 MHz
ext = None
for order in range(1, 31):
    c = [(abs(abs(m * F_BCN + n * F_SB) - 1090.0), m, n) for m in range(-order, order + 1)
         for n in range(-order, order + 1) if abs(m) + abs(n) == order]
    d, m, n = min(c)
    if d <= 2.0:
        ext = {"order": order, "m_bcn": m, "n_sb": n, "f_mhz": abs(m * F_BCN + n * F_SB), "dist_mhz": d}
        break
R["p46_lowest_order_within_2MHz_1090"] = ext
ext = None
for order in range(1, 31):
    c = [(abs(abs(m * F_BCN + n * F_SB) - 161.975), m, n) for m in range(-order, order + 1)
         for n in range(-order, order + 1) if abs(m) + abs(n) == order]
    d, m, n = min(c)
    if d <= 2.0:
        ext = {"order": order, "m_bcn": m, "n_sb": n, "f_mhz": abs(m * F_BCN + n * F_SB), "dist_mhz": d}
        break
R["lowest_order_within_2MHz_ais1"] = ext
# allow the beacon anywhere in its 435-438 MHz band and the S-band in 2200-2290 MHz:
# can any order <= 5 product hit AIS1/2?
grid_hits = []
for fb in np.arange(435.0, 438.0001, 0.025):
    for fs in np.arange(2200.0, 2290.0001, 0.5):
        for m in range(-5, 6):
            for n in range(-5, 6):
                if 0 < abs(m) + abs(n) <= 5:
                    f = abs(m * fb + n * fs)
                    if 161.9625 <= f <= 162.0375:
                        grid_hits.append((round(fb, 3), round(fs, 1), m, n))
R["tunable_band_hits_order_le5_count"] = len(grid_hits)
R["tunable_band_hits_examples"] = grid_hits[:6]

# Lattice argument: every product m f1 + n f2 is a multiple of gcd(f1, f2).
G_KHZ = math.gcd(int(round(F_BCN * 1000)), int(round(F_SB * 1000)))
R["im_grid_khz"] = G_KHZ
lat = {}
for name, tgt in (("near_ais", 161.975), ("near_1090", 1090.0)):
    k = round(tgt * 1000 / G_KHZ)
    for kk in (k, k + (1 if k * G_KHZ / 1000 < tgt else -1)):
        fk = kk * G_KHZ / 1000
        a, b = int(round(F_BCN * 1000 / G_KHZ)), int(round(F_SB * 1000 / G_KHZ))
        sols = [(abs(m) + abs(n), m, n) for m in range(-400, 401) for n in range(-100, 101) if a * m + b * n == kk]
        o, m, n = min(sols)
        lat[f"{name}_{fk:g}MHz"] = {"dist_mhz": fk - tgt, "min_order": o, "m_bcn": m, "n_sb": n}
R["im_grid_nearest"] = lat

# OBC clock harmonics (80 MHz, series baseline) near the payload bands
clk = 80.0
R["obc_clock_harmonics"] = {f"{k}x": {"f_mhz": k * clk, "dist_ais1_mhz": k * clk - 161.975,
                                      "dist_1090_mhz": k * clk - 1090.0} for k in (2, 13, 14)}

# ---- problem answers
# P4.1 reciprocal mixing: LO phase noise -100 dBc/Hz at 25 kHz offset, 25 kHz channel
L_pn = -100.0
R["p41_recip_mix_rel_db"] = L_pn + 10 * math.log10(B)
R["p41_max_blocker_dbm"] = n_floor - R["p41_recip_mix_rel_db"]
R["p41_nadir_ship_adjacent_noise_dbm"] = -95.87 + R["p41_recip_mix_rel_db"]
# P4.2 image of a 10.7 MHz IF receiver
IF = 10.7
R["p42"] = {"lo_high_mhz": F_AIS + IF, "image_high_mhz": F_AIS + 2 * IF,
            "lo_low_mhz": F_AIS - IF, "image_low_mhz": F_AIS - 2 * IF,
            # rejection so that a -60 dBm image-band signal [ASSUMPTION] sits 10 dB below the weakest wanted (-110 dBm)
            "rejection_needed_db": -60.0 - (-109.99 - 10.0)}
# P4.3 LNA comparison at 1090 MHz: PSA4 vs a hypothetical LNA-B (NF 1.5 dB, G 15 dB, OIP3 40 dBm)
def lna_sfdr(nf, g, oip3, t_ant=290.0, bw=2.6e6):
    ts = t_ant + 290 * (10 ** (nf / 10) - 1)
    nfl = -228.6 + 10 * math.log10(ts) + 10 * math.log10(bw) + 30
    return {"t_sys_k": ts, "floor_dbm": nfl, "iip3_dbm": oip3 - g, "sfdr_db": 2 / 3 * (oip3 - g - nfl)}
l1090 = lna_at(1090.0)
R["p43"] = {"psa4": lna_sfdr(l1090["nf_db"], l1090["gain_db"], l1090["oip3_dbm"]),
            "lna_b": lna_sfdr(1.5, 15.0, 40.0)}
R["p43"]["tsys_ratio_db"] = 10 * math.log10(R["p43"]["lna_b"]["t_sys_k"] / R["p43"]["psa4"]["t_sys_k"])

# ---- zero-IF image rejection from I/Q gain and phase imbalance
def irr_db(g_db, ph_deg):
    g = 10 ** (g_db / 20); ph = math.radians(ph_deg)
    return 10 * math.log10((1 + 2 * g * math.cos(ph) + g * g) / (1 - 2 * g * math.cos(ph) + g * g))
R["irr"] = {f"{g}dB_{p}deg": irr_db(g, p) for g, p in ((0.1, 0.5), (0.2, 1.0), (0.5, 3.0))}
# small-error check: IRR ~ 4 / (eps^2 + phi^2)
eg = 10 ** (0.2 / 20) - 1; ep = math.radians(1.0)
R["irr_check_small_error_0p2_1"] = 10 * math.log10(4 / (eg ** 2 + ep ** 2))

# ---- pre-LNA LC low-pass (Butterworth, order n, cutoff fc) [ASSUMPTION: 0.3 dB passband loss]
def butter_db(f, fc, n):
    return 10 * math.log10(1 + (f / fc) ** (2 * n))
FC, NB, L_LPF = 230.0, 7, 0.3
R["lpf"] = {"fc_mhz": FC, "order": NB, "passband_loss_db": L_LPF,
            "rej_beacon_db": butter_db(F_BCN, FC, NB), "rej_sband_db": butter_db(F_SB, FC, NB),
            "rej_162_db": butter_db(F_AIS, FC, NB),
            "order_for_22db_at_beacon": next(n for n in range(1, 15) if butter_db(F_BCN, FC, n) >= R["prefilter_rejection_needed_beacon_db"])}
# beacon at the LNA input with the LPF; real filters are limited by parasitics, so cap stopband at 50 dB [ASSUMPTION]
rej_b = min(R["lpf"]["rej_beacon_db"], 50.0)
rej_s = min(R["lpf"]["rej_sband_db"], 50.0)
R["lpf"]["beacon_pin_dbm"] = P_BCN - ISO_BCN - rej_b
R["lpf"]["beacon_backoff_from_ip1db_db"] = lna_at(F_BCN)["ip1db_dbm"] - R["lpf"]["beacon_pin_dbm"]
R["lpf"]["sband_max_pin_dbm"] = P_SB_MAX - ISO_SB - rej_s
R["lpf"]["sband_backoff_from_ip1db_db"] = lna_at(F_SB)["ip1db_dbm"] - R["lpf"]["sband_max_pin_dbm"]
# noise cost: cascade with the LPF ahead of the LNA (reuse ch02_cascade model)
T0 = 290.0
def te_loss(Ldb): return (10 ** (Ldb / 10) - 1) * T0
def g_lin(db): return 10 ** (db / 10)
G_LNA = LNA162["gain_db"]
def tsys(stages, ta=290.0):
    g, t = 1.0, ta
    for te, gd in stages:
        t += te / g; g *= g_lin(gd)
    return t
base = [(te_loss(0.3), -0.3), (T0 * (g_lin(0.75) - 1), G_LNA), (te_loss(2.0), -2.0), (T0 * (g_lin(2.0) - 1), 0.0)]
withlpf = [(te_loss(0.3), -0.3), (te_loss(L_LPF), -L_LPF)] + base[1:]
R["lpf"]["tsys_base_k"] = tsys(base)
R["lpf"]["tsys_with_lpf_k"] = tsys(withlpf)
R["lpf"]["penalty_db"] = 10 * math.log10(tsys(withlpf) / tsys(base))
R["lpf"]["cn_horizon_db"] = -109.9928 - (-228.6 + 10 * math.log10(tsys(withlpf)) + 10 * math.log10(25e3) + 30)
R["lpf"]["margin_horizon_db"] = R["lpf"]["cn_horizon_db"] - 10.0

# problem 4.4: largest pre-LNA loss meeting T_sys <= 400 K (IR-RF-01), and slope
def tsys_lpf(L):
    return tsys([(te_loss(0.3), -0.3), (te_loss(L), -L)] + base[1:])
lo, hi = 0.0, 2.0
for _ in range(100):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if tsys_lpf(mid) < 400.0 else (lo, mid)
R["p44_max_lpf_loss_db"] = lo
R["p44_dT_per_0p01dB_k"] = tsys_lpf(0.31) - tsys_lpf(0.30)
# problem 4.8: attenuation of the order-4 filter at 162 MHz
R["p48_order4_att_162_db"] = butter_db(F_AIS, FC, 4)
R["p48_order4_att_beacon_db"] = butter_db(F_BCN, FC, 4)
R["beacon_keys_per_day"] = 86400 / 30.0
R["beacon_slots_per_key_exact"] = t_key / (60.0 / 2250)

# ---- level diagram of the beacon through the chain (SAW stopband 40 dB [ASSUMPTION])
SAW_REJ = 40.0
def chain(with_lpf):
    pin = P_BCN - ISO_BCN - (rej_b if with_lpf else 0.0) - 0.3
    l = lna_at(F_BCN)
    lin_out = pin + l["gain_db"]
    out = min(lin_out, l["op1db_dbm"] + 1.0)   # crude saturation at ~P1dB+1
    return {"lna_in_dbm": pin, "lna_out_dbm": out, "rfic_in_dbm": out - SAW_REJ,
            "compressed": bool(lin_out > l["op1db_dbm"])}
R["level_beacon_no_lpf"] = chain(False)
R["level_beacon_with_lpf"] = chain(True)
# reciprocal mixing of the beacon with far-out LO phase noise (-150 dBc/Hz [ASSUMPTION]) in 25 kHz,
# referred to the antenna through the gain ahead of the RFIC (cable, LPF, LNA, SAW in-band)
L_far = -150.0
g_ahead = -0.3 - L_LPF + G_LNA - 2.0
rm = R["level_beacon_with_lpf"]["rfic_in_dbm"] + L_far + 10 * math.log10(B)
R["recip_beacon_far_rfic_dbm"] = rm
R["recip_beacon_far_ant_dbm"] = rm - g_ahead
R["recip_beacon_far_below_floor_db"] = n_floor - R["recip_beacon_far_ant_dbm"]

# ---- reference oscillator offset [ASSUMPTION: TCXO +-2 ppm] and OBC clock drift (obdh.yaml 12 ppm)
R["tcxo_2ppm_offset_162_hz"] = 2e-6 * F_AIS * 1e6
R["obc_12ppm_offset_162_hz"] = 12e-6 * F_AIS * 1e6
R["obc_harm2_to_ch76_mhz"] = 160.0 - 156.825
R["obc_harm2_to_ais2_mhz"] = 162.025 - 160.0
R["obc_harm2_channels_from_ais1"] = (161.975 - 160.0) / 0.025

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=2, default=str))
    else:
        for k, v in R.items():
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    print(f"   {kk:34s} {vv:.4f}" if isinstance(vv, float) else f"   {kk:34s} {vv}")
            elif isinstance(v, list):
                print(f"== {k} ({len(v)})")
                for r in v[:40]:
                    print("   ", r)
            else:
                print(f"{k:40s} {v:.4f}" if isinstance(v, float) else f"{k:40s} {v}")

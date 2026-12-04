#!/usr/bin/env python3
"""P2 Chapter 7 -- ADS-B from orbit: every computed number of the chapter.

(A) link budget and ITU-R M.2413 reproduction; (B) EOSAT-1 what-if footprint; (C) antenna
gain to reach the horizon; (D) Doppler against PPM timing; (E) garbling and update
probability; (F) CRC-24 and CPR on published example frames; (G) Monte Carlo PPM
demodulation, frame success versus C/N against theory; (H) problems.
Run: python3 ch07_adsb.py
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.special import erfc

import ch05_orbit_util as u

R = {}
RE = float(u.ORBIT["earth_radius_km"])
H = float(u.ORBIT["altitude_km"])
C = 299792458.0
F = 1090e6
K_DB = -228.6
MU = 398600.4418


def fspl(d_km):
    return 20 * math.log10(4 * math.pi * d_km * 1e3 * F / C)


def slant(h, el):
    e = math.radians(el)
    return math.sqrt((RE + h) ** 2 - (RE * math.cos(e)) ** 2) - RE * math.sin(e)


def elev_at_range(h, d):
    # law of cosines: Re^2 = (Re+h)^2 + d^2 - 2(Re+h) d cos(eta)
    ce = ((RE + h) ** 2 + d**2 - RE**2) / (2 * (RE + h) * d)
    eta = math.acos(ce)
    el = math.degrees(math.acos(min(1.0, (RE + h) * math.sin(eta) / RE)))
    lam = math.radians(90 - el) - eta
    return el, math.degrees(eta), lam


# ------------------------------------------------------------------ (A) M.2413
T_SYS, B, G_M2413 = 400.0, 2.6e6, 11.0
N = K_DB + 10 * math.log10(T_SYS) + 10 * math.log10(B) + 30
EIRP = N + 25.7 - G_M2413 + fspl(500.0)
cn = lambda d, g: EIRP + g - fspl(d) - N
R["A_m2413"] = {"noise_dbm": N, "eirp_dbm": EIRP, "eirp_w": 10 ** (EIRP / 10) / 1e3,
                "cn_1500_model": cn(1500.0, G_M2413), "cn_1500_published": 16.2,
                "check_6db_per_doubling": cn(500.0, 11) - cn(1000.0, 11)}

# ------------------------------------------------------------------ (B) EOSAT-1 what-if
G_WI = 3.0          # [ASSUMPTION] nadir patch, what-if only
REQ = 9.0           # M.2413 required C/(N+I)
cn_nadir = cn(H, G_WI)
d_max = H * 10 ** ((cn_nadir - REQ) / 20)
el_min, eta_max, lam_u = elev_at_range(H, d_max)
d_hor = slant(H, 0.0)
lam_hor = math.acos(RE / (RE + H))
# check: slant range back from the elevation (independent closed form)
d_back = slant(H, el_min)
area_u = 2 * math.pi * RE**2 * (1 - math.cos(lam_u))
area_h = 2 * math.pi * RE**2 * (1 - math.cos(lam_hor))
R["B_whatif"] = {"cn_nadir": cn_nadir, "cn_horizon": cn(d_hor, G_WI), "d_max_km": d_max, "el_min_deg": el_min,
                 "nadir_angle_max_deg": eta_max, "ground_radius_km": RE * lam_u,
                 "check_slant_from_el_km": d_back, "area_usable_km2": area_u, "area_ratio_to_horizon": area_u / area_h,
                 "horizon_radius_km": RE * lam_hor}

# ------------------------------------------------------------------ (C) gain to the horizon
g_hor = REQ - cn(d_hor, 0.0)
nadir_angle_hor = math.degrees(math.asin(RE / (RE + H)))
R["C_horizon_gain_extra"] = {"cn_horizon_21p5dbi": cn(d_hor, 21.5), "cn_horizon_11dbi": cn(d_hor, 11.0)}
R["C_horizon_gain"] = {"gain_needed_at_horizon_dbi": g_hor, "nadir_angle_horizon_deg": nadir_angle_hor,
                       "isoflux_spread_db": 20 * math.log10(d_hor / H),
                       "gain_m2413_at_1500_for_9db": REQ - cn(1500.0, 0.0)}

# ------------------------------------------------------------------ (D) Doppler and PPM
V = math.sqrt(MU / (RE + H))
rr = V * RE / (RE + H)
fd = F * rr * 1e3 / C
R["D_doppler"] = {"fd_max_hz": fd, "fd_frac_of_bw": 2 * fd / B,
                  "time_scale_error_over_frame_ns": rr * 1e3 / C * 120e-6 * 1e9,
                  "chip_us": 0.5, "range_change_during_frame_m": rr * 1e3 * 120e-6}

# ------------------------------------------------------------------ (E) garbling
T_FRAME = 120e-6
SQ_RATE = 6.2           # squitters/s per aircraft (problem statement; airborne pos 2, vel 2, id 0.2, + others)
POS_RATE = 2.0          # airborne position squitters/s
def p_clean(n, rate=SQ_RATE):
    lam = n * rate
    return math.exp(-2 * lam * T_FRAME)
def p_update(n, interval, rate=SQ_RATE):
    pc = p_clean(n, rate) * (1 - frame_err_9db)
    m = POS_RATE * interval
    return 1 - (1 - pc) ** m
# frame error of the ideal PPM detector at the required 9 dB, from section G theory
def pb_theory(cn_db):
    ebn0 = 10 ** (cn_db / 10) * B * 1e-6
    return 0.5 * erfc(math.sqrt(ebn0) / math.sqrt(2))
frame_err_9db = 1 - (1 - pb_theory(9.0)) ** 112
gar = {}
for n in (100, 250, 500, 1000, 2000):
    gar[str(n)] = {"p_clean": p_clean(n), "p_pos_update_4s": p_update(n, 4.0), "p_pos_update_8s": p_update(n, 8.0),
                   "p_pos_update_1s": p_update(n, 1.0)}
# capacity: aircraft at which P(at least one clean position report in 8 s) = 0.95
lo, hi = 1, 20000
for _ in range(50):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if p_update(mid, 8.0) > 0.95 else (lo, mid)
R["E_garbling"] = {"frame_s": T_FRAME, "vulnerable_window_s": 2 * T_FRAME, "cases": gar,
                   "n_for_95pct_update_8s": 0.5 * (lo + hi), "frame_err_ideal_at_9db": frame_err_9db,
                   "check_small_load_linear": 1 - 2 * 10 * SQ_RATE * T_FRAME, "check_small_load_exact": p_clean(10)}

# ------------------------------------------------------------------ (F) CRC-24 and CPR
GEN = 0x1FFF409


def crc_remainder(hexmsg):
    bits = bin(int(hexmsg, 16))[2:].zfill(len(hexmsg) * 4)
    data = [int(b) for b in bits]
    g = [int(b) for b in bin(GEN)[2:]]
    for i in range(len(data) - 24):
        if data[i]:
            for j in range(25):
                data[i + j] ^= g[j]
    return int("".join(map(str, data[-24:])), 2)


EX_ID = "8D4840D6202CC371C32CE0576098"       # SUN2021 / pyModeS identification example
EX_EVEN = "8D40621D58C382D690C8AC2863A7"     # SUN2021 CPR example, even frame (the newer of the pair)
EX_ODD = "8D40621D58C386435CC412692AD6"      # SUN2021 CPR example, odd frame
flip = hex(int(EX_ID, 16) ^ (1 << 60))[2:].upper()


def nl(lat):
    if abs(lat) >= 87.0:
        return 1
    nz = 15
    a = 1 - math.cos(math.pi / (2 * nz))
    b = math.cos(math.pi / 180 * abs(lat)) ** 2
    return int(math.floor(2 * math.pi / math.acos(1 - a / b)))


def cpr_fields(hexmsg):
    b = bin(int(hexmsg, 16))[2:].zfill(112)
    me = b[32:88]
    return int(me[22:39], 2) / 131072, int(me[39:56], 2) / 131072, int(me[21])


def cpr_global(even, odd):
    lat_e, lon_e, _ = cpr_fields(even)
    lat_o, lon_o, _ = cpr_fields(odd)
    d_e, d_o = 360 / 60, 360 / 59
    j = math.floor(59 * lat_e - 60 * lat_o + 0.5)
    la_e = d_e * (j % 60 + lat_e)
    la_o = d_o * (j % 59 + lat_o)
    la_e = la_e - 360 if la_e >= 270 else la_e
    la_o = la_o - 360 if la_o >= 270 else la_o
    if nl(la_e) != nl(la_o):
        return None
    lat = la_e        # even frame is the newer one: use its latitude and longitude zone
    nlv = nl(lat)
    ni = max(nlv, 1)
    m = math.floor(lon_e * (nlv - 1) - lon_o * nlv + 0.5)
    lon = (360 / ni) * (m % ni + lon_e)
    lon = lon - 360 if lon >= 180 else lon
    return lat, lon


ID_CHARS = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ##### ###############0123456789######"
def callsign(hexmsg):
    b = bin(int(hexmsg, 16))[2:].zfill(112)[40:88]
    return "".join(ID_CHARS[int(b[i:i + 6], 2)] for i in range(0, 48, 6)).strip("#_ ")


lat, lon = cpr_global(EX_EVEN, EX_ODD)
_le, _, _ = cpr_fields(EX_EVEN)
_lo, _, _ = cpr_fields(EX_ODD)
cpr_odd_lat = 360 / 59 * (math.floor(59 * _le - 60 * _lo + 0.5) % 59 + _lo)
R["F_frames"] = {"crc_id": crc_remainder(EX_ID), "crc_even": crc_remainder(EX_EVEN), "crc_odd": crc_remainder(EX_ODD),
                 "crc_flipped_bit": crc_remainder(flip), "callsign_id": callsign(EX_ID),
                 "icao_id": EX_ID[2:8], "tc_id": int(bin(int(EX_ID, 16))[2:].zfill(112)[32:37], 2),
                 "cpr_lat": lat, "cpr_lon": lon, "cpr_lat_odd_ref": cpr_odd_lat, "nl_at_lat": nl(lat), "nl_at_70": nl(70.0), "nl_at_0": nl(0.0),
                 "cpr_lat_resolution_even_m": 360 / 60 / 131072 * 111320.0,
                 "flip_check_bit_index": 60,
                 "cpr_zone_km": 6.0 * math.pi / 180 * RE, "cpr_half_zone_km": 3.0 * math.pi / 180 * RE,
                 "usable_radius_over_half_zone": (RE * lam_u) / (3.0 * math.pi / 180 * RE),
                 "ais_slot_over_adsb_frame": (60.0 / 2250) / T_FRAME,
                 "nl_table": {str(x): nl(float(x)) for x in (0, 30, 45, 52, 60, 70, 80, 86, 87)}}

# ------------------------------------------------------------------ (G) PPM Monte Carlo
rng = np.random.default_rng(1090)
SPS = 8                       # samples per microsecond (4 per half-bit)
PRE = np.zeros(8 * SPS)
for p in (0.0, 1.0, 3.5, 4.5):
    PRE[int(p * SPS):int(p * SPS) + SPS // 2] = 1.0


def modulate(hexmsg):
    bits = bin(int(hexmsg, 16))[2:].zfill(112)
    x = [PRE]
    half = SPS // 2
    for bt in bits:
        chip = np.zeros(SPS)
        if bt == "1":
            chip[:half] = 1.0
        else:
            chip[half:] = 1.0
        x.append(chip)
    return np.concatenate(x)


def demod(y):
    half = SPS // 2
    d = y[8 * SPS:].reshape(112, SPS)
    bits = (d[:, :half].sum(1) > d[:, half:].sum(1)).astype(int)
    return format(int("".join(map(str, bits)), 2), "028X")


def frame_success(cn_db, trials=3000):
    x = modulate(EX_ID)
    # C = mean power during the 112 us data block (pulse amplitude 1, 50 % duty) -> 0.5
    # noise variance per complex sample in bandwidth fs = SPS MHz; scale to C/N in B = 2.6 MHz
    c = 0.5
    n0 = c / (10 ** (cn_db / 10) * B)          # W/Hz equivalent
    sigma2 = n0 * SPS * 1e6                     # per-sample noise power (complex)
    ok = 0
    for _ in range(trials):
        nse = rng.normal(0, math.sqrt(sigma2 / 2), x.size) + 1j * rng.normal(0, math.sqrt(sigma2 / 2), x.size)
        y = np.real(x + nse)                    # coherent amplitude (phase known): ideal detector
        if crc_remainder(demod(y)) == 0 and demod(y) == EX_ID:
            ok += 1
    return ok / trials


mc = {}
for cn_db in (-2.0, 0.0, 2.0, 4.0, 6.0):
    th = (1 - pb_theory(cn_db)) ** 112
    mc[str(cn_db)] = {"mc": frame_success(cn_db), "theory": th}
R["G_ppm"] = {"cases": mc, "ebn0_minus_cn_db": 10 * math.log10(B * 1e-6), "pb_at_9db": pb_theory(9.0)}

# ------------------------------------------------------------------ (G2) data volume and on-board thinning
import json as _json
_cap_high = _json.load(open(u.HERE / "ch05_adc_sdr.json"))["A_contacts"]["capacity_high_refined_mb_day"]
N_AVG = 200            # [ASSUMPTION] orbit-average aircraft in the usable footprint
REC = 24               # bytes: 14-byte frame + time, signal level, quality tags
frames_day = N_AVG * SQ_RATE * p_clean(N_AVG) * (1 - frame_err_9db) * 86400
thin_records = N_AVG / 8.0 * 86400          # one position record per aircraft per 8 s
R["G2_volume"] = {"n_avg": N_AVG, "record_b": REC, "frames_per_day": frames_day,
                  "all_frames_mb_day": frames_day * REC / 1e6, "share_of_high": frames_day * REC / 1e6 / _cap_high,
                  "thinned_records_per_day": thin_records, "thinned_mb_day": thin_records * REC / 1e6,
                  "thinned_share_of_high": thin_records * REC / 1e6 / _cap_high, "cap_high_mb_day": _cap_high,
                  "density_for_1188_per_km2": R["E_garbling"]["n_for_95pct_update_8s"] / area_u,
                  "km2_per_aircraft_at_capacity": area_u / R["E_garbling"]["n_for_95pct_update_8s"]}

# ------------------------------------------------------------------ (H) problems
R["H_problems"] = {
    "p1_pclean_500": p_clean(500), "p2_gain_horizon_dbi": g_hor, "p3_fd_hz": fd,
    "p3_fd_frac_bw": 2 * fd / B, "p4_n95_8s": R["E_garbling"]["n_for_95pct_update_8s"],
    "p6_cn_at_1361_with_11dbi": cn(d_max, 11.0),
}

if __name__ == "__main__":
    out = json.dumps(R, indent=1, default=float)
    (u.HERE / "ch07_adsb.json").write_text(out)
    print(out)

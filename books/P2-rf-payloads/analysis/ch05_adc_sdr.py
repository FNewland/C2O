#!/usr/bin/env python3
"""P2 Chapter 5 -- ADCs, SDR and on-board processing: every number of the chapter.

Sections: (A) contact time and payload downlink capacity from SGP4 passes; (B) data-volume
ladder; (C) bandpass-sampling windows; (D) ADC dynamic-range sizing; (E) CIC + FIR
decimation chain; (F) processing load; (G) SDR power bottom-up; (H) SEU / scrub sizing;
(I) problem answers. Run: python3 ch05_adc_sdr.py [--json]
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np

import ch05_orbit_util as u

R = {}
ttc = u.load_yaml("subsystems/ttc.yaml")
pl = u.load_yaml("subsystems/payload.yaml")
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
HIGH_MIN_EL = float(ttc["tm_rate_tiers"][2]["min_elevation_deg"])  # 10 deg ground policy
STORE_MB = float(pl["total_storage_mb"])
NSEG = int(pl["num_memory_segments"])
N_REV_DAY = float(u.ORBIT["tle_line2"][52:63])
T_ORBIT_S = 86400.0 / N_REV_DAY

# ------------------------------------------------------------------ (A) contacts
DT = 10.0
t = np.arange(0.0, 48 * 3600.0, DT)
r, _ = u.propagate(t)
any5 = np.zeros_like(t, bool)
any10 = np.zeros_like(t, bool)
npass = 0
n10 = 0
durs = []
for s in u.ORBIT["ground_stations"]:
    el = u.elevation_deg(r, u.site_ecef(s["lat_deg"], s["lon_deg"], s["alt_km"]),
                         u.up_vector(s["lat_deg"], s["lon_deg"]))
    any5 |= el >= s["min_elevation_deg"]
    any10 |= el >= HIGH_MIN_EL
    p = u.passes(t, el, s["min_elevation_deg"])
    npass += len(p)
    n10 += sum(1 for a in p if a[2] >= HIGH_MIN_EL)
    durs += [a[1] - a[0] + DT for a in p]   # +DT: each run of k samples spans k steps
days = 2.0
contact5_s = any5.sum() * DT / days
contact10_s = any10.sum() * DT / days
sum_pass_s = sum(durs) / days
# HK real-time load (ttc.yaml comment): 1378.5 bit/s of PUS packets = 1588 bit/s of channel
HK_USER, HK_CHAN = 1378.5, 1588.0
ETA = HK_USER / HK_CHAN
user_high = ETA * tiers["HIGH"] - HK_USER     # payload user bits/s left on HIGH
user_low = ETA * tiers["LOW"] - HK_USER
cap_high_mb = contact10_s * user_high / 8 / 1e6
cap_low_mb = contact5_s * user_low / 8 / 1e6
R["A_contacts"] = {
    "passes_per_day": npass / days, "passes_ge10_per_day": n10 / days,
    "mean_pass_min": float(np.mean(durs)) / 60,
    "sum_of_pass_durations_s_day": sum_pass_s,
    "union_contact_5deg_s_day": contact5_s, "union_contact_10deg_s_day": contact10_s,
    "duty_5deg": contact5_s / 86400, "duty_10deg": contact10_s / 86400,
    "frame_efficiency": ETA,
    "user_rate_high_bps": user_high, "user_rate_low_bps": user_low,
    "capacity_high_refined_mb_day": cap_high_mb, "capacity_low_refined_mb_day": cap_low_mb,
    "capacity_high_H5_upper_mb_day": 51.5 * 450 * tiers["HIGH"] / 8e6,
    "check_overlap_s_day": sum_pass_s - contact5_s,
}

# ------------------------------------------------------------------ (B) data ladder
MSG_DAY = 1.0e6           # [ASSUMPTION] A4; NorSat-1 logged 1.47e6 on 6 Aug 2017 (ERIKSEN2019)
REC_B = 48                # E5
FS_CH = 48e3              # complex samples/s per channel (E5)
IQ_B_PER_SAMPLE = 4       # 16-bit I + 16-bit Q
NCH = 2
BURST_S = 256 / 9600.0    # one AIS slot
SNIP_B = BURST_S * FS_CH * IQ_B_PER_SAMPLE  # IQ snippet of one burst, one channel
SOFT_B = 256 * 1          # 8-bit soft decision per bit, one burst (overestimate: whole slot)
ladder = {
    "decoded_records": MSG_DAY * REC_B / 1e6,
    "soft_bits": MSG_DAY * SOFT_B / 1e6,
    "burst_snippets_all": MSG_DAY * SNIP_B / 1e6,
    "continuous_iq": NCH * FS_CH * IQ_B_PER_SAMPLE * 86400 / 1e6,
}
R["B_ladder_mb_day"] = ladder
R["B_shares"] = {k: {"of_low": v / cap_low_mb, "of_high": v / cap_high_mb} for k, v in ladder.items()}
R["B_misc"] = {
    "snippet_bytes": SNIP_B,
    "iq_mb_per_orbit": NCH * FS_CH * IQ_B_PER_SAMPLE * T_ORBIT_S / 1e6,
    "orbits_to_fill_store_iq": STORE_MB / (NCH * FS_CH * IQ_B_PER_SAMPLE * T_ORBIT_S / 1e6),
    "segment_mb": STORE_MB / NSEG,
    "days_decoded_in_segment": STORE_MB / NSEG / ladder["decoded_records"],
    "orbits_decoded_in_segment": STORE_MB / NSEG / (ladder["decoded_records"] / N_REV_DAY),
    "iq_seconds_per_day_in_20pct_high": 0.2 * cap_high_mb * 1e6 / (NCH * FS_CH * IQ_B_PER_SAMPLE),
    "decoded_duty_fitting_low": cap_low_mb / ladder["decoded_records"],
    "check_snippet_fraction_affordable_high": (cap_high_mb - ladder["decoded_records"]) / ladder["burst_snippets_all"],
}

IMG_B = 4 * 1024 * 1024          # 4 MiB image (ttc.yaml comment: 4 MiB / 128 kbit/s = 262.1 s)
R["B_imager"] = {"image_s_at_128k": IMG_B * 8 / tiers["HIGH"], "image_s_at_user_high": IMG_B * 8 / user_high,
                 "ais_day_in_images": ladder["decoded_records"] * 1e6 / IMG_B,
                 "record32_share_high": MSG_DAY * 32 / 1e6 / cap_high_mb,
                 "uplink_4MB_bitstream_s": 4e6 * 8 / float(ttc["tc_uplink_rate_bps"]),
                 "uplink_passes": 4e6 * 8 / float(ttc["tc_uplink_rate_bps"]) / float(np.mean(durs))}

# ------------------------------------------------------------------ (C) bandpass sampling
F_L, F_H = 156.0e6, 163.0e6          # covers ch 75/76 (156.775/156.825) and AIS1/2 + Doppler
B = F_H - F_L
nmax = int(F_H // B)
win = []
for n in range(1, nmax + 1):
    lo = 2 * F_H / n
    hi = 2 * F_L / (n - 1) if n > 1 else float("inf")
    if lo <= hi:
        win.append((n, lo, hi))
# design choice: n with window containing ~ 4x bandwidth headroom; pick n=8
chosen_n = 8
lo8, hi8 = [w for w in win if w[0] == chosen_n][0][1:]
fs_bp = 0.5 * (lo8 + hi8)
def alias(f, fs):
    fa = f % fs
    return fa if fa <= fs / 2 else fs - fa
R["C_bandpass"] = {
    "band_hz": [F_L, F_H], "bandwidth_hz": B, "n_max": nmax,
    "windows_first6": [(n, lo / 1e6, hi / 1e6) for n, lo, hi in win[:6]],
    "windows_last3": [(n, lo / 1e6, hi / 1e6) for n, lo, hi in win[-3:]],
    "chosen_n": chosen_n, "window_mhz": [lo8 / 1e6, hi8 / 1e6], "fs_chosen_hz": fs_bp,
    "alias_ais1_hz": alias(161.975e6, fs_bp), "alias_ais2_hz": alias(162.025e6, fs_bp),
    "alias_ch75_hz": alias(156.775e6, fs_bp), "alias_ch76_hz": alias(156.825e6, fs_bp),
    "spectral_inversion": chosen_n % 2 == 0,
    "lowpass_nyquist_hz": 2 * F_H,
    "min_complex_rate_two_ais_with_doppler_hz": 1 * ((162.025e6 + 12.5e3 + 3.81e3) - (161.975e6 - 12.5e3 - 3.81e3)),
}

w23 = [w for w in win if w[0] == nmax][0]
R["C_bandpass"]["n_max_window_width_hz"] = w23[2] - w23[1]
R["C_bandpass"]["n_max_half_width_frac"] = (w23[2] - w23[1]) / 2 / ((w23[2] + w23[1]) / 2)
R["C_bandpass"]["sampled_band_edges_hz"] = sorted([alias(F_L, fs_bp), alias(F_H, fs_bp)])
z = fs_bp / 2
R["C_bandpass"]["zone8_edges_hz"] = [7 * z, 8 * z]
# frequencies in zones 7 and 9 whose aliases fall on the sampled band (7.64-14.64 MHz)
lo_a, hi_a = R["C_bandpass"]["sampled_band_edges_hz"]
R["C_bandpass"]["zone7_overlay_hz"] = [6 * z + lo_a, 6 * z + hi_a]   # zone 7 (odd, upright): f = 6 z + f_alias
R["C_bandpass"]["zone9_overlay_hz"] = [8 * z + lo_a, 8 * z + hi_a]   # zone 9 (odd, upright): f = 8 z + f_alias
# check by direct aliasing of the overlay band edges
R["C_bandpass"]["check_zone7_alias_hz"] = [alias(x, fs_bp) for x in R["C_bandpass"]["zone7_overlay_hz"]]
R["C_bandpass"]["check_zone9_alias_hz"] = [alias(x, fs_bp) for x in R["C_bandpass"]["zone9_overlay_hz"]]
R["C_jitter"] = {"snr_1ps_162MHz_db": -20 * math.log10(2 * math.pi * 162e6 * 1e-12),
                 "snr_10ps_162MHz_db": -20 * math.log10(2 * math.pi * 162e6 * 10e-12)}

# ------------------------------------------------------------------ (D) ADC sizing
K = 1.380649e-23
T_SYS = 344.7                      # NUMBERS H1
N_25 = 10 * math.log10(K * T_SYS * 25e3) + 30   # dBm
P_NADIR, P_HOR = -95.9, -110.0     # NUMBERS H1
DIV_GAIN_MAX = 2.15                # dBi, half-wave dipole peak (Chapter 3 monopole model)
HEADROOM = 12.0                    # dB [ASSUMPTION] crest factor of several overlapping bursts + AGC error
ADC_MARGIN = 10.0                  # ADC noise 10 dB below thermal -> 0.41 dB degradation
strongest = P_NADIR + DIV_GAIN_MAX
need_sinad_25k = (strongest + HEADROOM) - N_25 + ADC_MARGIN  # SNR the ADC must give in 25 kHz
def adc_snr_in_bw(nbits, fs, bw, enob=None):
    snr = 6.02 * (enob if enob is not None else nbits) + 1.76
    return snr + 10 * math.log10(fs / 2 / bw)
cases = {}
for name, nb, enob, fs in [("ideal12_61M44", 12, None, 61.44e6), ("enob10_61M44", 12, 10.0, 61.44e6),
                           ("enob10_1M92", 12, 10.0, 1.92e6), ("ideal8_1M92", 8, None, 1.92e6),
                           ("ideal16_10M", 16, None, 10e6)]:
    cases[name] = adc_snr_in_bw(nb, fs, 25e3, enob)
# minimum ENOB at fs = 1.92 MS/s to meet need
enob_min_1m92 = (need_sinad_25k - 10 * math.log10(1.92e6 / 2 / 25e3) - 1.76) / 6.02
degr_10db = 10 * math.log10(1 + 10 ** (-ADC_MARGIN / 10))
R["D_adc"] = {
    "noise_25khz_dbm": N_25, "strongest_dbm": strongest, "headroom_db": HEADROOM,
    "in_band_spread_db": strongest - P_HOR,
    "required_snr_in_25khz_db": need_sinad_25k,
    "adc_snr_in_25khz_db": cases,
    "processing_gain_61M44_to_48k_db": 10 * math.log10(61.44e6 / 48e3),
    "processing_gain_61M44_to_25kHz_db": 10 * math.log10(61.44e6 / 2 / 25e3),
    "min_enob_at_1M92": enob_min_1m92,
    "degradation_adc_10db_below_db": degr_10db,
    "check_snr_formula_12bit_db": 6.02 * 12 + 1.76,
}

# ------------------------------------------------------------------ (E) decimation chain
FS_IN = 1.92e6            # AD9361 output rate chosen for the AIS case (design choice, within 61.44 MHz max data clock)
R_CIC, N_CIC = 10, 4      # CIC decimate by 10 -> 192 kS/s
R_FIR = 4                 # two half-band stages -> 48 kS/s
FS_OUT = FS_IN / R_CIC / R_FIR
def cic_db(f, fs, R_, N_):
    x = math.pi * f / fs
    if abs(math.sin(x)) < 1e-15:
        return 0.0
    h = abs(math.sin(R_ * x) / (R_ * math.sin(x))) ** N_
    return 20 * math.log10(max(h, 1e-300))
fs_mid = FS_IN / R_CIC
droop = cic_db(12.5e3, FS_IN, R_CIC, N_CIC)
# worst alias that folds onto the passband edge after CIC decimation: fs_mid - 12.5 kHz
alias_att = cic_db(fs_mid - 12.5e3, FS_IN, R_CIC, N_CIC)
bit_growth = N_CIC * math.log2(R_CIC * 1)
# numeric check of droop by direct evaluation of the CIC impulse response DFT
h = np.ones(R_CIC)
for _ in range(N_CIC - 1):
    h = np.convolve(h, np.ones(R_CIC))
h = h / h.sum()
w = 2 * math.pi * 12.5e3 / FS_IN
droop_num = 20 * math.log10(abs(np.sum(h * np.exp(-1j * w * np.arange(len(h))))))
R["E_ddc"] = {
    "fs_in": FS_IN, "R_cic": R_CIC, "N_cic": N_CIC, "R_fir": R_FIR, "fs_out": FS_OUT,
    "fs_after_cic": fs_mid, "cic_droop_12k5_db": droop, "cic_droop_numeric_db": droop_num,
    "cic_alias_att_db": alias_att, "cic_bit_growth_bits": bit_growth,
    "cic_impulse_len": len(h),
}

# ------------------------------------------------------------------ (F) processing load
# Per channel: complex NCO mix at FS_IN (complex input from AD9361: 4 real mult per sample),
# CIC no multiplies, half-band 1 (at 192k in, ~ 11 non-zero taps of 23, complex), half-band 2
# (at 96k in, ~ 19 of 39), channel FIR 64 taps at 48k complex, GMSK demod ~ 20 ops/sample at 48 kS/s.
def macs():
    mix = 4 * FS_IN
    hb1 = 2 * 11 * 192e3 / 2
    hb2 = 2 * 19 * 96e3 / 2
    chf = 2 * 64 * 48e3
    dem = 20 * 48e3
    return mix + hb1 + hb2 + chf + dem
macs_ch = macs()
N_CH_RX = 4      # AIS1, AIS2 on two antennas (diversity) ; option 8 with ch 75/76
R["F_processing"] = {
    "macs_per_channel_per_s": macs_ch, "channels": N_CH_RX, "total_macs_per_s": macs_ch * N_CH_RX,
    "dsp_slices_at_100MHz": macs_ch * N_CH_RX / 100e6,
    "with_longrange_8ch_macs": macs_ch * 8,
}

# ------------------------------------------------------------------ (G) power bottom-up
LNA_W = 2 * 5.0 * 0.056            # MC-PSA4: 56 mA at 5 V
RFIC_W = 0.265 * 1.3               # AD9361 data sheet Table 5: 2RX, 5 MHz BW, 800 MHz: 265 mA on 1.3 V
RFIC_IO_W = 0.05                   # [ASSUMPTION] interface + GPO rails
FPGA_W = 1.5                       # [ASSUMPTION] small SoC/FPGA running 4 channels + demod
MEM_OSC_W = 0.3                    # [ASSUMPTION] DDR/flash, TCXO, housekeeping MCU
DCDC = 0.85                        # [ASSUMPTION] point-of-load conversion efficiency
FPGA_IDLE_W = 0.5                  # [ASSUMPTION] FPGA configured, clocks gated (STANDBY, E7)
load = LNA_W + RFIC_W + RFIC_IO_W + FPGA_W + MEM_OSC_W
dc_in = load / DCDC
E1 = 3.5
R["G_power"] = {
    "lna_w": LNA_W, "rfic_core_w": RFIC_W, "rfic_io_w": RFIC_IO_W, "fpga_w": FPGA_W,
    "mem_osc_w": MEM_OSC_W, "sum_loads_w": load, "dcdc_eff": DCDC, "dc_input_w": dc_in,
    "margin_to_E1_w": E1 - dc_in, "margin_to_E1_pct": (E1 - dc_in) / dc_in * 100,
    "fpga_w_that_reaches_E1": E1 * DCDC - (LNA_W + RFIC_W + RFIC_IO_W + MEM_OSC_W),
    "standby_w": (FPGA_IDLE_W + MEM_OSC_W) / DCDC,   # LNAs and RFIC off, FPGA idle
    "thermal_dissipation_w": dc_in,
}

# ------------------------------------------------------------------ (H) SEU / scrubbing
CFG_BITS = 30e6        # [ASSUMPTION] configuration memory of a mid-size SRAM FPGA
ESSENTIAL = 0.10       # [ASSUMPTION] fraction of configuration bits that affect the design
RATE_BIT_DAY = 1e-7    # [ASSUMPTION] upsets per bit per day; D3 owns the physical value
ups_day = CFG_BITS * RATE_BIT_DAY
ess_day = ups_day * ESSENTIAL
mtbf_ess_h = 24 / ess_day
P_TARGET = 1e-3        # probability that a functional upset persists for >1 scrub period (design target)
# time a functional upset survives before repair ~ scrub period Ts; fraction of time corrupted = ess_rate*Ts/2
TS = 60.0
frac_time_corrupt = ess_day / 86400 * TS / 2
# messages lost per day if every corrupted interval loses all messages
lost_msgs = frac_time_corrupt * MSG_DAY
R["H_seu"] = {
    "config_bits": CFG_BITS, "upsets_per_day": ups_day, "essential_upsets_per_day": ess_day,
    "mean_time_between_essential_upsets_h": mtbf_ess_h,
    "scrub_period_s": TS, "fraction_time_corrupted": frac_time_corrupt,
    "messages_lost_per_day_at_1e6": lost_msgs,
    "frames_per_scrub_bits_per_s": CFG_BITS / TS,
}

# ------------------------------------------------------------------ (I) problem answers
R["I_problems"] = {
    "p1_min_complex_rate_hz": R["C_bandpass"]["min_complex_rate_two_ais_with_doppler_hz"],
    "p1_min_real_rate_hz": 2 * R["C_bandpass"]["min_complex_rate_two_ais_with_doppler_hz"],
    "p2_proc_gain_61M44_to_48k_db": R["D_adc"]["processing_gain_61M44_to_48k_db"],
    "p3_orbits_in_segment": R["B_misc"]["orbits_decoded_in_segment"],
    "p4_iq_duty_in_20pct_high": R["B_misc"]["iq_seconds_per_day_in_20pct_high"] / 86400,
    "p5_mtbf_essential_h": mtbf_ess_h,
    "p6_16bit_10M_snr25k_db": cases["ideal16_10M"], "p6_12bit_61M44_snr25k_db": cases["ideal12_61M44"],
    "p7_decoded_duty_low": R["B_misc"]["decoded_duty_fitting_low"],
}

if __name__ == "__main__":
    out = json.dumps(R, indent=1, default=float)
    (u.HERE / "ch05_adc_sdr.json").write_text(out)
    print(out)

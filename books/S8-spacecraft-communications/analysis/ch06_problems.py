#!/usr/bin/env python3
"""S8 Chapter 6: numerical answers to the end-of-chapter problems (writes ch06_problems.json)."""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve()
rs = json.load(open(HERE.parent / "ch06_receiver_spec.json"))
aq = json.load(open(HERE.parent / "ch06_acquisition.json"))
T0 = 290.0
a = {}
# P6.1 image for IF 140 MHz
im = next(i for i in rs["images"] if i["if_mhz"] == 140.0)
a["p1_lo_low"], a["p1_image_low"] = im["lo_low"], im["image_low"]
a["p1_lo_high"], a["p1_image_high"] = im["lo_high"], im["image_high"]
# P6.2 lossy diplexer 1.2 dB ahead of the 2.11 dB line-up (T_ant 290 K at its input)
L = 10 ** (1.2 / 10)
F_rx = 10 ** (rs["lineup_nf_db"] / 10)
F_tot = L * F_rx                      # passive loss at T0: F = L
a["p2_nf_total_db"] = 10 * math.log10(F_tot)
t_in_ant = 290.0 + T0 * (F_tot - 1)   # referred to the diplexer input
a["p2_tsys_ant_port_K"] = t_in_ant
a["p2_meets_requirement"] = a["p2_nf_total_db"] <= 3.5 + 0.5   # 0.5 dB front end + 3.5 dB receiver in E5
a["p2_e5_budget_db"] = 4.0
# P6.3 blocking with the 5.0 W level (37 dBm) and LNA P1dB -20 dBm with 10 dB back-off
a["p3_rejection_2W_db"] = rs["diplexer_rejection_for_blocking_db"]
a["p3_rejection_5W_db"] = 10 * math.log10(5.0e3) - (-20.0 - 10.0)
# P6.4 sweep acquisition with B_L 100 Hz and FFT alternative
l100 = next(l for l in aq["loops"] if l["B_L"] == 100.0)
a["p4_sweep_time_s"] = l100["sweep_time_s"]
a["p4_fft_bins"] = aq["fft_bins"]
# P6.5 SDR receiver at 3.5 W instead of 1.5 W on the always-on line, per orbit (94.74 min)
per = 94.74 / 60
a["p5_rx_wh_orbit_1p5"] = 1.5 * per
a["p5_rx_wh_orbit_3p5"] = 3.5 * per
a["p5_extra_wh_orbit"] = 2.0 * per
a["p5_extra_wh_day"] = 2.0 * 24
# P6.6 range error from 3 ns uncalibrated group-delay variation
a["p6_range_err_m"] = 3 * 0.299792458 / 2
# P6.7 TCXO ageing 1 ppm/yr over 5 years
f = 2025e6
a["p7_offset_khz"] = (2 + 5) * 1e-6 * f / 1e3
a["p7_window_need_khz"] = aq["passes"][0]["fd_max_hz"] / 1e3 + a["p7_offset_khz"]
a["p7_guard_khz"] = 60.0 - a["p7_window_need_khz"]
# P6.8 cold redundancy with lambda = 5e-6 /h over 3 years
lt = 5e-6 * 3 * 8766
a["p8_R_single"] = math.exp(-lt)
a["p8_R_pair"] = math.exp(-lt) * (1 + lt)
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in a.items():
    print(f"{k:28s} {v:.4f}" if isinstance(v, float) else f"{k:28s} {v}")

# Section 6.1.3: aperture-jitter-limited SNR, SNR = -20 log10(2 pi f sigma_j)
e = {}
for fj, lab in ((2025e6, "rf"), (70e6, "if70")):
    for sj in (0.1e-12, 1e-12):
        e[f"jitter_snr_{lab}_{sj*1e12:.1f}ps_db"] = -20 * math.log10(2 * math.pi * fj * sj)
# processing gain from 1 GS/s bandwidth (500 MHz Nyquist) to a 4 kHz channel
e["processing_gain_500MHz_to_4kHz_db"] = 10 * math.log10(500e6 / 4e3)
a.update(e)
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in e.items():
    print(f"{k:34s} {v:.2f}")

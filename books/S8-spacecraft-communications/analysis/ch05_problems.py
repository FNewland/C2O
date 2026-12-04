#!/usr/bin/env python3
"""S8 Chapter 5: numerical answers to the end-of-chapter problems.

Uses the results of ch05_coding_gain.json, ch05_frame_expansion.json and
ch05_cltu.json (run those first) plus closed forms. Writes ch05_problems.json.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch05_cltu as cl  # noqa: E402
from scipy.optimize import brentq  # noqa: E402

cg = json.load(open(HERE.parent / "ch05_coding_gain.json"))
fe = json.load(open(HERE.parent / "ch05_frame_expansion.json"))
a = {}
# P5.1 RS(255,239) E = 8, I = 5
L = 239 * 5
a["p1_frame_bytes"] = L
a["p1_rs_expansion"] = 255 / 239
a["p1_channel_bits_per_info_bit"] = (5 * 255 + 4) / (L - 8)
# P5.2 128 kbit/s with conv+RS: BPSK and QPSK occupied bandwidth; margin difference
a["p2_bw_bpsk_concat_khz"] = 128e3 * fe["expansion_concat"] * 1.35 / 1e3
a["p2_bw_qpsk_concat_khz"] = 128e3 * fe["expansion_concat"] / 2 * 1.35 / 1e3
a["p2_bw_qpsk_rs_khz"] = 128e3 * fe["expansion_rs_only"] / 2 * 1.35 / 1e3
a["p2_gain_difference_db"] = cg["gains_db"]["concat"] - cg["gains_db"]["rs_only"]
# P5.3 randomiser period and transition densities
a["p3_period_bits"] = 2 ** 8 - 1
a["p3_td_idle"] = fe["transition_density_idle"]
a["p3_td_rand"] = fe["transition_density_randomised"]
# P5.4 64-byte TC frame
b, fill, length = cl.cltu_geometry(64)
a.update(p4_blocks=b, p4_fill=fill, p4_cltu_bytes=length, p4_duration_ms=1e3 * length * 8 / 4000,
         p4_efficiency_pct=100 * 64 / length)
# P5.5 32-byte CLTU 99 % acceptance, detection vs correction
c = json.load(open(HERE.parent / "ch05_cltu.json"))["cases"][0]
a["p5_ebn0_99_det"] = c["ebn0_99_det"]
a["p5_ebn0_99_sec"] = c["ebn0_99_sec"]
a["p5_difference_db"] = c["ebn0_99_det"] - c["ebn0_99_sec"]
# P5.6 antenna gain at which HIGH closes with 3 dB at Troll 5 deg (corrected RS)
m_high = cg["high_troll_5deg_corrected_db"]
a["p6_gain_rs_only_dbi"] = 3.0 - (m_high - 3.0)
a["p6_gain_concat_bpsk_dbi"] = a["p6_gain_rs_only_dbi"] - a["p2_gain_difference_db"]
# P5.7 SEU in the convolutional encoder register: input bits affected and code symbols
a["p7_conv_bits_affected"] = 6
a["p7_conv_symbols_affected"] = 12
a["p7_rs_symbol_errors"] = 1
# P5.8 frame length 223 B (I = 1) at SAFE
a["p8_frame_period_s"] = (223 - 8) * 8 / 1000
a["p8_overhead_pct_223"] = 100 * 8 / 223
a["p8_overhead_pct_1115"] = 100 * 8 / 1115
a["p8_frame_period_1115_s"] = fe["rungs"][0]["frame_period_s"]
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in a.items():
    print(f"{k:32s} {v:.4f}" if isinstance(v, float) else f"{k:32s} {v}")

# Section 5.6 estimate: software RS + conv encoding load on the 80 MHz OBC (series baseline)
# [ASSUMPTION] 5 cycles per GF(256) multiply-accumulate (table driven), 32 per input byte;
# 4 cycles per convolutional output symbol (table lookup on the 7-bit register).
CLK = 80e6
rate = 128e3
bytes_in = rate / 8 * 255 / 223 * 1115 / 1107
rs_cycles = bytes_in * 223 / 255 * 32 * 5
conv_cycles_low = 16e3 * fe["expansion_concat"] * 4
e = {"est_rs_cycles_per_s_high": rs_cycles, "est_rs_load_pct_high": 100 * rs_cycles / CLK,
     "est_conv_cycles_per_s_low": conv_cycles_low, "est_conv_load_pct_low": 100 * conv_cycles_low / CLK}
a.update(e)
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in e.items():
    print(f"{k:32s} {v:.4f}")

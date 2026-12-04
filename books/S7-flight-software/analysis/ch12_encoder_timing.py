#!/usr/bin/env python3
"""S7 Ch. 12 -- clock and throughput budget of the EOSAT-1 FPGA functions (WE12.1),
watchdog counter sizing, synchroniser MTBF illustration and TC decoder timing.

Inputs:
  subsystems/ttc.yaml  tm_rate_tiers (SAFE 1 / LOW 16 / HIGH 128 kbit/s), tc_uplink_rate_bps
  rfsim.yaml           tm_frame_length 1115, rs_enabled, convolutional_enabled
  E-1                  20 MHz board clock [ASSUMPTION]; E-5 FPGA watchdog 60 s [ASSUMPTION]
Standards facts: ASM 4 octets; RS(255,223) adds 32 octets per interleaved codeword;
I = 1115/223 = 5 (CCSDS 131.0-B-5 §4.3, §9); CLTU codeblock 8 octets (CCSDS 231.0-B-4).

Method: cycles available per channel bit = f_clk / R_ch; work per CADU of a
byte-serial encoder = one clock per octet in, one per parity octet out.
Independent check: limiting case at a 1 Mbit/s rung and at the clock rate itself
(a bit-serial output stage needs >= 1 clock per bit).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
ttc = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text())
rf = yaml.safe_load((CFG / "rfsim.yaml").read_text())["ccsds"]
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}


F_CLK = 20e6
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
FRAME = rf["tm_frame_length"]
I = FRAME // 223
CW = FRAME + 32 * I
CADU = 4 + CW
rec("f_clk", F_CLK / 1e6, "MHz", "E-1 assumption")
rec("interleave", I, "-", "1115 / 223")
rec("codeblock", CW, "octet", "1115 + 5 x 32")
rec("cadu", CADU, "octet", "ASM + codeblock")
rec("conv_enabled", rf["convolutional_enabled"], "", "rfsim.yaml: channel bit = coded bit")
for name in ("SAFE", "LOW", "HIGH"):
    R = tiers[name]
    rec(f"cyc_per_bit_{name}", round(F_CLK / R, 2), "cycles", f"{R} bit/s")
    rec(f"cadu_time_{name}_ms", round(CADU * 8 / R * 1e3, 2), "ms", "")
    rec(f"frames_per_s_{name}", round(R / (CADU * 8), 3), "1/s", "")
enc_cycles = FRAME + 32 * I + 4          # one clock per octet through the encoder
rec("encoder_cycles_per_cadu", enc_cycles, "cycles", "byte-serial, 1 octet/clock")
rec("encoder_time_us", round(enc_cycles / F_CLK * 1e6, 2), "us", "")
rec("encoder_duty_HIGH", float(f"{enc_cycles / F_CLK / (CADU * 8 / tiers['HIGH']):.3g}"), "-",
    "fraction of a CADU period the encoder is busy")
rec("cyc_per_bit_1M", round(F_CLK / 1e6, 1), "cycles", "limiting case 1 Mbit/s")
rec("max_rate_bitserial", F_CLK / 1e6, "Mbit/s", "one output bit per clock")
rec("max_rate_conv", F_CLK / 2 / 1e6, "Mbit/s", "rate-1/2 convolutional code: two symbols per bit")
# frame-generator buffer: double buffering one 1115-octet frame per VC
rec("frame_buffer_octets", 2 * FRAME, "octet", "ping-pong buffer, one VC")
rec("frame_buffer_bram_18k", math.ceil(2 * FRAME * 8 / 18432), "18 kbit blocks", "")
rec("rs_buffer_octets", I * 32, "octet", "parity of the five interleaved codewords")

# TC decoder
R_tc = ttc["tc_uplink_rate_bps"]
rec("cyc_per_bit_tc", F_CLK / R_tc, "cycles", f"{R_tc} bit/s")
rec("codeblock_time_ms", 64 / R_tc * 1e3, "ms", "one 64-bit BCH codeblock")
# Frame of maximum length 1024 octets as CLTU
nblk = math.ceil(1024 / 7)
rec("cltu_max_octets", 2 + nblk * 8 + 8, "octet", "1024-octet TC frame")
rec("cltu_max_time_s", round((2 + nblk * 8 + 8) * 8 / R_tc, 3), "s", "")

# Watchdog counter
T_WD = 60.0
counts = T_WD * F_CLK
rec("wd_counts", f"{counts:.3g}", "counts", "60 s x 20 MHz")
rec("wd_bits_direct", math.ceil(math.log2(counts)), "bits", "single counter")
pre = int(F_CLK / 1000)
rec("wd_prescaler_bits", math.ceil(math.log2(pre)), "bits", "divide 20 MHz to 1 kHz (20 000)")
rec("wd_ms_bits", math.ceil(math.log2(T_WD * 1000)), "bits", "count 60 000 ms")
rec("wd_resolution_ms", 1.0, "ms", "")

# Synchroniser MTBF illustration (device constants are ASSUMPTIONS, illustrative)
tau = 50e-12      # metastability resolution time constant
Tw = 100e-12      # metastability window
f_d = tiers["HIGH"]
t_res = 1 / F_CLK - 2e-9     # one period minus 2 ns of setup and routing
log10_mtbf_s = t_res / tau / math.log(10) - math.log10(Tw * F_CLK * f_d)
rec("sync_tres_ns", round(t_res * 1e9, 1), "ns", "one stage")
rec("sync_mtbf_log10_years", round(log10_mtbf_s - math.log10(365.25 * 86400), 0), "log10 years",
    "one flip-flop; tau 50 ps, Tw 100 ps [ASSUMPTION]")
t_res_bad = 0.5e-9
mtbf_bad = math.exp(t_res_bad / tau) / (Tw * F_CLK * f_d)
rec("sync_mtbf_0p5ns_s", float(f"{mtbf_bad:.3g}"), "s", "if only 0.5 ns of slack were left")

# problem answers
rec("p1_cycles_per_frame", FRAME * 8, "cycles", "one bit per clock")
leon = 80e6
rec("p5_leon_cyc_per_bit", leon / tiers["HIGH"], "cycles", "80 MHz LEON3")
sw_cyc_frame = FRAME * 32 * 30                     # [ASSUMPTION] 30 cycles per symbol per check symbol
rec("p5_sw_cyc_per_frame", f"{sw_cyc_frame:.3g}", "cycles", "")
rec("p5_sw_load_pct", round(sw_cyc_frame * tiers["HIGH"] / (CADU * 8) / leon * 100, 1), "%", "")
busy = 0.10
t_cadu = enc_cycles / F_CLK / busy
rec("p9_rate_10pct_Mbps", round(CADU * 8 / t_cadu / 1e6, 1), "Mbit/s", "")
rec("p9_cadu_time_us", round(t_cadu * 1e6, 1), "us", "")
rec("p9_cadu_bits", CADU * 8, "bit", "")
# watchdog flip-flop count of Listing 12.4 (binary-encoded 4-state FSM)
rec("wd_ff_listing", 2 + math.ceil(math.log2(20000)) + math.ceil(math.log2(60001)) + 16 + 2, "flip-flops",
    "state 2 + prescaler 15 + ms 16 + key 16 + reset count 2")

(HERE / "ch12_encoder_timing.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:26s} {v['value']!s:>12} {v['unit']:14s} {v['note']}")

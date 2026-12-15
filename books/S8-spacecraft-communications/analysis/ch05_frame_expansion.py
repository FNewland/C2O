#!/usr/bin/env python3
"""S8 Chapter 5: one EOSAT-1 TM transfer frame from packet bytes to channel symbols.

Builds one 1115-byte TM transfer frame (rfsim.yaml ccsds.tm_frame_length) and passes
it through the on-board coding chain twice:

  route 1  closed-form byte counting (CCSDS 131.0-B-6 structure: RS(255,223) with
           interleaving depth I = 1115/223 = 5, 4-byte ASM, r = 1/2 K = 7
           convolutional code);
  route 2  the reference encoders in sim/packages/smo-rfsim/src/smo_rfsim/ccsds/
           (reed_solomon, scrambler, asm, convolutional), run on real bytes and
           the output lengths measured.

Then derives, per rung of ttc.yaml tm_rate_tiers:
  * coded channel symbol rate and occupied bandwidth (SRRC alpha 0.35) with the ASM
    counted, against NUMBERS.md S1 (which uses 255/223 x 1115/1107 x 2, no ASM);
  * the frame period and the frames per second;
  * the housekeeping channel rate (1378.5 bit/s of packets, ttc.yaml comment);
  * transition density of an all-zero (idle) frame before and after randomisation.

Run: python3 analysis/ch05_frame_expansion.py  (writes ch05_frame_expansion.json)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-rfsim" / "src"))
from smo_rfsim.ccsds import reed_solomon, scrambler, asm, convolutional  # noqa: E402

OUT = HERE.with_suffix(".json")
ALPHA = 0.35
HDR, FECF, ASM_LEN = 6, 2, 4
HK_COMMENT_BPS = 1378.5       # ttc.yaml comment / manual 05 2.4 (stale: predates growth of the structures)


def hk_packet_bps() -> float:
    """HK generation from telemetry/hk_structures.yaml (S7 NUMBERS H1a method):
    packet = 6 primary + 9 PUS TM secondary + 2 SID + parameters + 2 CRC octets."""
    import struct
    sts = yaml.safe_load(open(CFG / "telemetry" / "hk_structures.yaml", encoding="utf-8"))["structures"]
    return sum(8.0 * (19 + sum(struct.calcsize(">" + p["pack_format"]) for p in st["parameters"]))
               / st["interval_s"] for st in sts)


HK_PACKET_BPS = hk_packet_bps()


def transitions(b: bytes) -> float:
    bits = "".join(f"{x:08b}" for x in b)
    return sum(1 for i in range(1, len(bits)) if bits[i] != bits[i - 1]) / (len(bits) - 1)


def interleave_rs(frame: bytes, depth: int) -> bytes:
    """CCSDS symbol interleaving: byte j of the frame goes to codeword j mod I."""
    words = [bytes(frame[i::depth]) for i in range(depth)]
    coded = [reed_solomon.encode(w) for w in words]
    out = bytearray()
    for j in range(255):
        for w in coded:
            out.append(w[j])
    return bytes(out)


def main():
    rf = yaml.safe_load(open(CFG / "rfsim.yaml", encoding="utf-8"))
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    L = rf["ccsds"]["tm_frame_length"]
    depth = L // 223
    assert depth * 223 == L, "frame length is not a multiple of 223"
    data_field = L - HDR - FECF

    # ---- route 1: counting
    rs_len = depth * 255
    cadu = rs_len + ASM_LEN
    conv_bits = 2 * (cadu * 8)          # continuous convolutional stream, no flush per frame
    exp_rs_only = cadu / data_field
    exp_concat = conv_bits / 8 / data_field
    exp_s1 = 255 / 223 * L / data_field   # NUMBERS.md S1 factor

    # ---- route 2: run the encoders
    frame = bytes([0x08, 0x10, 0x00, 0x00, 0x18, 0x00]) + bytes(data_field) + b"\x00\x00"
    assert len(frame) == L
    rs_out = interleave_rs(frame, depth)
    randomised = scrambler.scramble(rs_out)
    with_asm = asm.attach_asm(randomised)
    conv_out = convolutional.encode(with_asm)
    measured = {
        "frame": len(frame), "rs": len(rs_out), "cadu": len(with_asm),
        "conv_bytes_with_flush": len(conv_out),
        "conv_bytes_expected_with_flush": convolutional.encoded_length(len(with_asm)),
    }
    td_idle = transitions(rs_out)
    td_rand = transitions(randomised)

    rungs = []
    for t in ttc["tm_rate_tiers"]:
        bps = t["bps"]
        bits_per_sym = 2 if t["modulation"] == "QPSK" else 1
        conv = t["coding"] == "CONV_RS"
        exp = exp_concat if conv else exp_rs_only
        exp_s1_r = exp_s1 * (2 if conv else 1)
        sym = bps * exp / bits_per_sym
        sym_s1 = bps * exp_s1_r / bits_per_sym
        frame_period = data_field * 8 / bps
        rungs.append({
            "name": t["name"], "bps": bps, "modulation": t["modulation"], "coding": t["coding"],
            "channel_bits_per_info_bit": exp,
            "symbol_rate": sym, "symbol_rate_s1": sym_s1,
            "occ_bw_hz": sym * (1 + ALPHA), "occ_bw_s1_hz": sym_s1 * (1 + ALPHA),
            "frame_period_s": frame_period, "frames_per_s": 1 / frame_period,
        })
    hk_channel = HK_PACKET_BPS * exp_s1
    hk_channel_asm = HK_PACKET_BPS * exp_rs_only

    res = {"frame_length": L, "interleave_depth": depth, "data_field": data_field,
           "rs_len": rs_len, "cadu": cadu, "conv_bits": conv_bits,
           "expansion_rs_only": exp_rs_only, "expansion_concat": exp_concat,
           "expansion_s1_rs": exp_s1, "expansion_s1_concat": 2 * exp_s1,
           "asm_overhead_pct": 100 * (exp_rs_only / exp_s1 - 1),
           "measured": measured, "transition_density_idle": td_idle,
           "transition_density_randomised": td_rand,
           "hk_packet_bps": HK_PACKET_BPS, "hk_comment_bps_stale": HK_COMMENT_BPS,
           "hk_channel_bps_s1": hk_channel, "hk_channel_bps_with_asm": hk_channel_asm,
           "rs_overhead_pct": 100 * (255 / 223 - 1),
           "rungs": rungs}
    json.dump(res, open(OUT, "w"), indent=1)

    print(f"frame {L} B, data field {data_field} B, interleave depth I = {depth}")
    print(f"RS block {rs_len} B, CADU with ASM {cadu} B, conv stream {conv_bits} bits/frame")
    print(f"channel bits per info bit: RS only {exp_rs_only:.4f}, concat {exp_concat:.4f}")
    print(f"NUMBERS S1 factor (no ASM): {exp_s1:.4f} / {2*exp_s1:.4f}; ASM adds {res['asm_overhead_pct']:.2f} %")
    print(f"encoder run: {measured}")
    print(f"transition density idle {td_idle:.3f} -> randomised {td_rand:.3f}")
    print(f"HK packets {HK_PACKET_BPS:.1f} bit/s (hk_structures.yaml; ttc.yaml comment {HK_COMMENT_BPS})")
    print(f"HK channel {hk_channel:.1f} bit/s (S1 factor), {hk_channel_asm:.1f} with ASM")
    for r in rungs:
        print(f"{r['name']:5s} {r['bps']:6d} b/s {r['modulation']} {r['coding']:8s} "
              f"sym {r['symbol_rate']:.1f} (S1 {r['symbol_rate_s1']:.1f}) sym/s  "
              f"BW {r['occ_bw_hz']/1e3:.2f} (S1 {r['occ_bw_s1_hz']/1e3:.2f}) kHz  "
              f"frame {r['frame_period_s']:.3f} s")


if __name__ == "__main__":
    main()

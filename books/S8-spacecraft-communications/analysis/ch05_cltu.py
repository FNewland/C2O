#!/usr/bin/env python3
"""S8 Chapter 5: on-board telecommand decoding of EOSAT-1 CLTUs.

For a TC transfer frame of n bytes (32 bytes in Worked Example 5.3, plus the
1024-byte maximum of CCSDS 232.0), computes:

  * number of BCH(63,56) code blocks, fill bytes, CLTU length (2-byte start
    sequence + 8-byte blocks + 8-byte tail), duration at 4 kbit/s, efficiency;
  * route 2: the same length from smo_rfsim.ccsds.tc_cltu.encode_cltu on real bytes;
  * probability that every code block of the CLTU is accepted, in single-error-
    correction (SEC) mode and in pure detection mode, against uncoded BPSK Eb/N0;
  * the Eb/N0 for 99 % and 99.9 % CLTU acceptance, and the margin at the 49.3 dB
    uplink Eb/N0 at 5 deg (NUMBERS.md N3);
  * probability of three or more errors in a block (the miscorrection/undetected
    region of a distance-4 code), which the TC frame CRC must catch;
  * single-error correction check: flip every one of the 64 bits of a code block in
    turn and confirm smo_rfsim corrects the 56 data bits.

Run: python3 analysis/ch05_cltu.py  (writes ch05_cltu.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import erfc

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-rfsim" / "src"))
from smo_rfsim.ccsds import tc_cltu, bch  # noqa: E402

OUT = HERE.with_suffix(".json")
RATE = 4000.0
UPLINK_EBN0_5DEG = 49.3       # NUMBERS.md N3
NBITS = 63                    # code bits that matter (filler bit ignored)


def p_bit(ebn0_db):
    return 0.5 * erfc(math.sqrt(10 ** (ebn0_db / 10)))


def p_block_ok(p, sec=True):
    ok = (1 - p) ** NBITS
    if sec:
        ok += NBITS * p * (1 - p) ** (NBITS - 1)
    return ok


def p_ge3(p):
    return 1 - sum(math.comb(NBITS, k) * p ** k * (1 - p) ** (NBITS - k) for k in range(3))


def cltu_geometry(n):
    blocks = math.ceil(n / 7)
    fill = blocks * 7 - n
    length = 2 + 8 * blocks + 8
    return blocks, fill, length


def main():
    res = {"cases": []}
    for n in (32, 1024):
        blocks, fill, length = cltu_geometry(n)
        enc = tc_cltu.encode_cltu(bytes(range(256)) * (n // 256) + bytes(range(n % 256)))
        dur = length * 8 / RATE
        case = {"tc_frame_bytes": n, "blocks": blocks, "fill_bytes": fill,
                "cltu_bytes": length, "cltu_bytes_smo_rfsim": len(enc),
                "duration_s": dur, "efficiency": n / length}
        for mode in ("sec", "det"):
            f = lambda e, tgt: blocks * math.log(p_block_ok(p_bit(e), mode == "sec")) - math.log(tgt)
            case[f"ebn0_99_{mode}"] = brentq(lambda e: f(e, 0.99), 0, 20)
            case[f"ebn0_999_{mode}"] = brentq(lambda e: f(e, 0.999), 0, 20)
            case[f"accept_at_9p6_{mode}"] = p_block_ok(p_bit(9.6), mode == "sec") ** blocks
        res["cases"].append(case)
    res["p_bit_at_uplink_5deg"] = p_bit(UPLINK_EBN0_5DEG)
    res["margin_over_99pct_32B_sec_db"] = UPLINK_EBN0_5DEG - res["cases"][0]["ebn0_99_sec"]
    p96 = p_bit(9.6)
    res["p_ge3_block_at_9p6"] = p_ge3(p96)
    res["p_ge3_block_at_6"] = p_ge3(p_bit(6.0))

    # single-error correction check on the simulator's BCH
    data = bytes([0x1A, 0x2B, 0x3C, 0x4D, 0x5E, 0x6F, 0x70])
    blk = bch.encode_code_block(data)
    corrected = 0
    for bitpos in range(64):
        b = bytearray(blk)
        b[bitpos // 8] ^= 0x80 >> (bitpos % 8)
        out, ok, n = bch.correct_code_block(bytes(b))
        corrected += int(out == data)
    res["smo_rfsim_single_errors_corrected_of_64"] = corrected
    # curve for the figure
    grid = np.linspace(4, 14, 101)
    res["curve_grid_db"] = grid.tolist()
    res["curve_32_sec"] = [p_block_ok(p_bit(e), True) ** 5 for e in grid]
    res["curve_32_det"] = [p_block_ok(p_bit(e), False) ** 5 for e in grid]
    res["curve_1024_sec"] = [p_block_ok(p_bit(e), True) ** 147 for e in grid]
    json.dump(res, open(OUT, "w"), indent=1)

    for c in res["cases"]:
        print(c)
    print(f"p_bit at {UPLINK_EBN0_5DEG} dB: {res['p_bit_at_uplink_5deg']:.3e}")
    print(f"margin over 99 % acceptance (32 B, SEC): {res['margin_over_99pct_32B_sec_db']:.1f} dB")
    print(f"P(>=3 errors in a block) at 9.6 dB: {res['p_ge3_block_at_9p6']:.2e}; at 6 dB: {res['p_ge3_block_at_6']:.2e}")
    print(f"smo_rfsim BCH corrected {corrected}/64 single-bit errors")


if __name__ == "__main__":
    main()

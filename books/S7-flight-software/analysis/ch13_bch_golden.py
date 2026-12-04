#!/usr/bin/env python3
"""Ch. 13 WE13.1 -- BCH(63,56) codeblock: reference model, simulator model, decoder test, GHDL run.

What it does
1. Implements the TC BCH codeblock encoder exactly as CCSDS 231.0-B-4 section 3 defines it:
   g(x) = x^7 + x^6 + x^2 + 1, the seven parity bits COMPLEMENTED, filler bit F0 = 0.
2. Imports the simulator's encoder (sim/packages/smo-rfsim/.../ccsds/bch.py), which the
   volume planned to use as the golden model, and compares the two on random and edge-case
   data.
3. Implements a syndrome decoder for the standard code (single-error correction, double-error
   detection) and tests it exhaustively on every single-bit and every double-bit error pattern
   for a sample of random codeblocks.
4. Writes test vectors and runs the VHDL testbench analysis/ch13_tb_bch.vhd against the
   bit-serial VHDL encoder analysis/ch13_bch_enc.vhd with GHDL (if installed), and parses
   the PASS/FAIL counts.
5. Writes analysis/ch13_bch_golden.json.

Run:  python3 ch13_bch_golden.py
"""
from __future__ import annotations

import json
import random
import shutil
import subprocess
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "sim/packages/smo-rfsim/src"))

from smo_rfsim.ccsds import bch as simbch  # noqa: E402

G_TAPS = 0x45   # x^6 + x^2 + 1 : g(x) without the x^7 term
N_RANDOM = 10_000
N_DECODER_BLOCKS = 200
SEED = 20261201


# ---------------------------------------------------------------- reference model
def lfsr_remainder(data7: bytes) -> int:
    """Remainder of x^7 d(x) mod g(x), bits fed MSB first (CCSDS 231.0-B-4 fig. 3-2)."""
    sr = 0
    for byte in data7:
        for k in range(7, -1, -1):
            fb = ((byte >> k) & 1) ^ ((sr >> 6) & 1)
            sr = (sr << 1) & 0x7F
            if fb:
                sr ^= G_TAPS
    return sr


def ccsds_parity(data7: bytes) -> int:
    """Parity octet: complemented remainder in bits 7..1, filler bit 0 = 0."""
    return ((~lfsr_remainder(data7)) & 0x7F) << 1


def ccsds_encode(data7: bytes) -> bytes:
    return bytes(data7) + bytes([ccsds_parity(data7)])


# ---------------------------------------------------------------- decoder
def _codeword_bits(block8: bytes) -> int:
    """63-bit codeword (56 info + 7 parity, parity un-complemented), MSB = first bit."""
    info = int.from_bytes(block8[:7], "big")
    par = ((block8[7] >> 1) & 0x7F) ^ 0x7F          # undo the complement
    return (info << 7) | par


def _syndrome(cw63: int) -> int:
    """Remainder of c(x) mod g(x) for a 63-bit word, MSB first."""
    sr = 0
    for k in range(62, -1, -1):
        bit = (cw63 >> k) & 1
        top = (sr >> 6) & 1
        sr = ((sr << 1) & 0x7F) | bit
        if top:
            sr ^= G_TAPS
    return sr


SYN_TABLE = {_syndrome(1 << k): k for k in range(63)}   # single-error syndromes


def ccsds_decode(block8: bytes):
    """Return (data7, status) with status in {'clean','corrected','detected'}.

    The filler bit is ignored by the code (always transmitted as 0)."""
    cw = _codeword_bits(block8)
    s = _syndrome(cw)
    if s == 0:
        return bytes(block8[:7]), "clean"
    if s in SYN_TABLE:
        cw ^= 1 << SYN_TABLE[s]
        return (cw >> 7).to_bytes(7, "big"), "corrected"
    return bytes(block8[:7]), "detected"


def flip(block8: bytes, pos: int) -> bytes:
    """Flip bit pos (0 = first transmitted bit = MSB of octet 0)."""
    b = bytearray(block8)
    b[pos // 8] ^= 0x80 >> (pos % 8)
    return bytes(b)


def main() -> dict:
    rng = random.Random(SEED)
    edge = [bytes(7), bytes([0xFF] * 7), bytes([0x55] * 7), bytes([0xAA] * 7),
            bytes([0x80, 0, 0, 0, 0, 0, 0]), bytes([0, 0, 0, 0, 0, 0, 0x01])]
    data = edge + [bytes(rng.getrandbits(8) for _ in range(7)) for _ in range(N_RANDOM)]

    # 1. self-consistency of the reference model: every codeword has zero syndrome
    ref_ok = sum(1 for d in data if _syndrome(_codeword_bits(ccsds_encode(d))) == 0)

    # 2. simulator model vs the standard
    mism = [d for d in data if simbch.encode_code_block(d) != ccsds_encode(d)]
    sim_parity_zero = simbch.encode_code_block(bytes(7))[7]
    ref_parity_zero = ccsds_encode(bytes(7))[7]
    # does the simulator's checker accept standard codeblocks?
    sim_accepts_std = sum(1 for d in data if simbch.check_code_block(ccsds_encode(d))[1])
    # does the simulator's corrector "repair" standard blocks into different data?
    sample = data[:500]
    sim_wrong_repair = 0
    sim_reject = 0
    for d in sample:
        out, ok, n = simbch.correct_code_block(ccsds_encode(d))
        if not ok:
            sim_reject += 1
        elif out != d:
            sim_wrong_repair += 1
    # a test bench that uses the simulator as both encoder and checker passes
    sim_self_pass = sum(1 for d in data if simbch.check_code_block(simbch.encode_code_block(d))[1])

    # 3. decoder: exhaustive single and double errors on a sample of blocks
    blocks = [ccsds_encode(d) for d in data[:N_DECODER_BLOCKS]]
    single_total = single_ok = 0
    double_total = double_detected = double_miscorrected = 0
    for blk in blocks:
        d0 = blk[:7]
        for p in range(63):                      # 63 coded bit positions (filler excluded)
            out, st = ccsds_decode(flip(blk, p))
            single_total += 1
            single_ok += (st == "corrected" and out == d0)
        for p, q in combinations(range(63), 2):
            out, st = ccsds_decode(flip(flip(blk, p), q))
            double_total += 1
            if st == "detected":
                double_detected += 1
            elif out != d0:
                double_miscorrected += 1
    # filler bit flip is invisible to the code
    filler_flip_clean = sum(1 for blk in blocks if ccsds_decode(flip(blk, 63))[1] == "clean")

    # 4. vectors for the VHDL testbench and the GHDL run
    vec = HERE / "ch13_bch_vectors.txt"
    vec.write_text("".join(f"{d.hex().upper()} {ccsds_parity(d):02X}\n" for d in data[:1000]))
    ghdl = {"available": bool(shutil.which("ghdl"))}
    if ghdl["available"]:
        work = HERE / "_ghdl_work"
        work.mkdir(exist_ok=True)
        cmds = [["ghdl", "-a", "--std=08", f"--workdir={work}", str(HERE / "ch13_bch_enc.vhd")],
                ["ghdl", "-a", "--std=08", f"--workdir={work}", str(HERE / "ch13_tb_bch.vhd")],
                ["ghdl", "-e", "--std=08", f"--workdir={work}", "tb_bch"],
                ["ghdl", "-r", "--std=08", f"--workdir={work}", "tb_bch",
                 f"-gVECTORS={vec}", "--assert-level=failure"]]
        log = ""
        for c in cmds:
            r = subprocess.run(c, cwd=work, capture_output=True, text=True)
            log += r.stdout + r.stderr
            if r.returncode != 0:
                break
        ghdl["returncode"] = r.returncode
        for line in log.splitlines():
            if "RESULT" in line:
                ghdl["result_line"] = line.split("RESULT", 1)[1].strip()
        try:
            ghdl["version"] = subprocess.run(["ghdl", "--version"], capture_output=True,
                                             text=True).stdout.splitlines()[0]
        except Exception:  # noqa: BLE001
            pass
        ghdl["log_tail"] = log.splitlines()[-4:]
        # vectors from the SIMULATOR model, to show what the testbench would report
        vec2 = HERE / "_ghdl_work" / "sim_vectors.txt"
        vec2.write_text("".join(f"{d.hex().upper()} {simbch.encode_code_block(d)[7]:02X}\n"
                                for d in data[:1000]))
        r = subprocess.run(["ghdl", "-r", "--std=08", f"--workdir={work}", "tb_bch",
                            f"-gVECTORS={vec2}"], cwd=work, capture_output=True, text=True)
        for line in (r.stdout + r.stderr).splitlines():
            if "RESULT" in line:
                ghdl["result_line_sim_vectors"] = line.split("RESULT", 1)[1].strip()

    out = {
        "inputs": {"generator": "x^7+x^6+x^2+1", "n_random": N_RANDOM, "n_edge": len(edge),
                   "seed": SEED, "decoder_blocks": N_DECODER_BLOCKS},
        "reference_codewords_zero_syndrome": f"{ref_ok}/{len(data)}",
        "sim_vs_ccsds_mismatches": f"{len(mism)}/{len(data)}",
        "parity_all_zero_data": {"ccsds": f"0x{ref_parity_zero:02X}", "sim": f"0x{sim_parity_zero:02X}"},
        "sim_checker_accepts_standard_blocks": f"{sim_accepts_std}/{len(data)}",
        "sim_corrector_on_standard_blocks_500": {"rejected": sim_reject,
                                                 "accepted_with_wrong_data": sim_wrong_repair},
        "sim_self_consistency_pass": f"{sim_self_pass}/{len(data)}",
        "decoder_single_errors_corrected": f"{single_ok}/{single_total}",
        "decoder_double_errors": {"total": double_total, "detected": double_detected,
                                  "miscorrected": double_miscorrected},
        "filler_bit_flip_seen_as_clean": f"{filler_flip_clean}/{len(blocks)}",
        "ghdl": ghdl,
    }
    (HERE / "ch13_bch_golden.json").write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))

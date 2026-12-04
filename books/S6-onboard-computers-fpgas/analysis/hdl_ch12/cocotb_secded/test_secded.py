"""cocotb test of secded_enc/secded_dec against the Python model of Chapter 5.

Exhaustive single-error test on 200 random words plus the Chapter 5 word 0x0801C000,
and every one of the 741 double-error patterns on 20 words."""
import itertools
import random

import cocotb
from cocotb.triggers import Timer

NPOS = 38
CHK = [1, 2, 4, 8, 16, 32]
DPOS = [p for p in range(1, NPOS + 1) if p not in CHK]


def encode(word):
    c = 0
    for i, p in enumerate(DPOS):
        if (word >> i) & 1:
            c |= 1 << p
    s = 0
    for p in range(1, NPOS + 1):
        if (c >> p) & 1:
            s ^= p
    for k in CHK:
        if s & k:
            c |= 1 << k
    if bin(c).count("1") & 1:
        c |= 1
    return c


@cocotb.test()
async def single_and_double(dut):
    rng = random.Random(12)
    words = [0x0801C000] + [rng.getrandbits(32) for _ in range(200)]
    n_single = n_double = 0
    for w in words:
        dut.d.value = w
        await Timer(1, unit="ns")
        cw = int(dut.c.value)
        assert cw == encode(w), f"encoder mismatch for {w:08X}"
        for i in range(39):
            dut.cin.value = cw ^ (1 << i)
            await Timer(1, unit="ns")
            assert int(dut.dout.value) == w and int(dut.corr.value) == 1 and int(dut.unc.value) == 0
            n_single += 1
    for w in words[:20]:
        cw = encode(w)
        for i, j in itertools.combinations(range(39), 2):
            dut.cin.value = cw ^ (1 << i) ^ (1 << j)
            await Timer(1, unit="ns")
            assert int(dut.unc.value) == 1 and int(dut.corr.value) == 0
            n_double += 1
    dut._log.info(f"RESULT single={n_single} double={n_double} codeword0=0x{encode(0x0801C000):010X}")

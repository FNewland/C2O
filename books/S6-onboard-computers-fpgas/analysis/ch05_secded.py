#!/usr/bin/env python3
"""S6 Ch 5 -- Hamming (7,4), extended-Hamming SEC-DED (39,32), check-bit counts, RS capability,
CRC-16 of a telecommand.

Method: positional Hamming code (check bits at positions 1,2,4,8,16,32 of a 38-bit word) plus an
overall parity bit p0, as in [Hamming-1950].  Every single and double error is enumerated
(exhaustive check).  CRC-16/CCITT-FALSE (poly 0x1021, preset 0xFFFF) as the simulator's
ecss_packet.crc16_ccitt; checked against the standard check value 0x29B1 for "123456789" and
against Python's binascii.crc_hqx (independent implementation).
"""
from __future__ import annotations

import binascii
import itertools
import random
import struct

from ch05_08_common import Log

L = Log("ch05_secded")

# ---------------------------------------------------------------- Hamming (7,4)
def h74_encode(d):          # d = [d1,d2,d3,d4]; positions 1..7: p1 p2 d1 p4 d2 d3 d4
    p1 = d[0] ^ d[1] ^ d[3]
    p2 = d[0] ^ d[2] ^ d[3]
    p4 = d[1] ^ d[2] ^ d[3]
    return [p1, p2, d[0], p4, d[1], d[2], d[3]]

def h74_syndrome(c):
    s = 0
    for pos in range(1, 8):
        if c[pos - 1]:
            s ^= pos
    return s

nib = [1, 0, 1, 1]            # 0xB (d1..d4)
cw = h74_encode(nib)
L.rec("H74 data 1011 -> codeword p1p2d1p4d2d3d4", "".join(map(str, cw)))
bad = cw.copy(); bad[4] ^= 1  # flip position 5 (d2)
L.rec("H74 syndrome after flipping position 5", h74_syndrome(bad), "", "must equal 5")
ok74 = all(h74_syndrome([b ^ (i == j) for j, b in enumerate(h74_encode(list(d)))]) == i + 1
           for d in itertools.product([0, 1], repeat=4) for i in range(7))
L.rec("H74 all 16x7 single errors located", ok74)

# ---------------------------------------------------------------- SEC-DED (39,32)
NPOS = 38
CHK = [1, 2, 4, 8, 16, 32]
DPOS = [p for p in range(1, NPOS + 1) if p not in CHK]
assert len(DPOS) == 32

def encode(word: int) -> int:
    """Return 39-bit codeword as int: bit 0 = overall parity p0, bit p = Hamming position p."""
    c = 0
    for i, p in enumerate(DPOS):           # data bit i (LSB first) -> position DPOS[i]
        if (word >> i) & 1:
            c |= 1 << p
    s = 0
    for p in range(1, NPOS + 1):
        if (c >> p) & 1:
            s ^= p
    for k in CHK:                          # set check bits so the syndrome is zero
        if s & k:
            c |= 1 << k
    if bin(c).count("1") & 1:              # overall even parity over all 39 bits
        c |= 1
    return c

def decode(c: int):
    s = 0
    for p in range(1, NPOS + 1):
        if (c >> p) & 1:
            s ^= p
    par = bin(c).count("1") & 1            # 1 = overall parity fails
    if s == 0 and par == 0:
        return "ok", c, s
    if par == 1:                           # odd number of errors: assume single
        if s == 0:
            return "corrected_p0", c ^ 1, s
        if s <= NPOS:
            return "corrected", c ^ (1 << s), s
        return "detected", c, s            # syndrome points outside the word
    return "double", c, s

def data_of(c: int) -> int:
    return sum(((c >> p) & 1) << i for i, p in enumerate(DPOS))

# EOSAT-1 word: first 32 bits of a TM packet primary header, APID 0x001, sec. hdr flag 1,
# sequence flags 11, count 0 -> 0x0801 C000.
W = 0x0801C000
c = encode(W)
L.rec("SECDED data word", f"0x{W:08X}")
chk_bits = {k: (c >> k) & 1 for k in CHK}
L.rec("SECDED check bits c1 c2 c4 c8 c16 c32", "".join(str(chk_bits[k]) for k in CHK))
L.rec("SECDED overall parity p0", c & 1)
L.rec("SECDED codeword (39 bits, hex)", f"0x{c:010X}")
# single error in data bit 13 (an arbitrary choice for the text)
pos13 = DPOS[13]
st, cc, s = decode(c ^ (1 << pos13))
L.rec("SECDED flip data bit 13: Hamming position", pos13)
L.rec("SECDED flip data bit 13: syndrome", s, "", f"status {st}, corrected word 0x{data_of(cc):08X}")
st2, _, s2 = decode(c ^ (1 << pos13) ^ (1 << DPOS[20]))
L.rec("SECDED flip data bits 13 and 20: status/syndrome", f"{st2}/{s2}")

# exhaustive single and double errors, plus random-word repetition
rng = random.Random(5)
words = [W] + [rng.getrandbits(32) for _ in range(200)]
n1 = n2 = fail = 0
for w in words:
    cw = encode(w)
    for i in range(39):
        st, cc, _ = decode(cw ^ (1 << i)); n1 += 1
        if data_of(cc) != w or st == "double": fail += 1
    for i, j in itertools.combinations(range(39), 2):
        st, _, _ = decode(cw ^ (1 << i) ^ (1 << j)); n2 += 1
        if st != "double": fail += 1
L.rec("SECDED single errors tested", n1, "", "all corrected" if fail == 0 else "FAIL")
L.rec("SECDED double errors tested", n2, "", "all detected" if fail == 0 else "FAIL")
L.rec("SECDED failures in exhaustive test", fail)
L.rec("SECDED double patterns per word", 39 * 38 // 2)
# triple errors: fraction mis-corrected (silent data corruption)
tri = list(itertools.combinations(range(39), 3))
mis = det = 0
for (i, j, k) in tri:
    st, cc, _ = decode(c ^ (1 << i) ^ (1 << j) ^ (1 << k))
    if st == "detected":
        det += 1
    elif data_of(cc) != W:
        mis += 1
L.rec("SECDED triple patterns", len(tri))
L.rec("SECDED triple errors miscorrected (fraction)", mis / len(tri), "", f"{det} flagged by out-of-range syndrome")
L.rec("SECDED code rate 32/39", 32 / 39)
L.rec("SECDED storage overhead 7/32", 7 / 32)

# ---------------------------------------------------------------- check bits needed
def r_sec(k):
    r = 1
    while 2 ** r < k + r + 1:
        r += 1
    return r
for k in (8, 16, 32, 64, 128):
    L.rec(f"SEC-DED check bits for k={k}", r_sec(k) + 1, "bits", f"SEC r={r_sec(k)}; overhead {(r_sec(k)+1)/k:.3f}")

# ---------------------------------------------------------------- Reed-Solomon capability
for n, k, m in ((12, 8, 4), (255, 223, 8)):
    L.rec(f"RS({n},{k}) over GF(2^{m}): t symbols", (n - k) // 2, "symbols",
          f"burst of up to {((n-k)//2 - 1) * m + 1} bits always inside t symbols")

# ---------------------------------------------------------------- CRC-16/CCITT-FALSE
def crc16(data: bytes, crc=0xFFFF) -> int:
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc

chk = crc16(b"123456789")
L.rec("CRC check value '123456789'", f"0x{chk:04X}", "", "standard check value 0x29B1")
assert chk == 0x29B1 and binascii.crc_hqx(b"123456789", 0xFFFF) == chk

# Telecommand TC(17,1) connection test, APID 0x001, sequence count 1, PUS-C TC secondary header
# (3 octets: version 2/ack flags 0xF, service 17, subtype 1) as the simulator's TC_SEC_HDR_LEN = 3.
prim = struct.pack(">HHH", 0x1801, 0xC001, 3 + 2 - 1)   # type=1 (TC), sec hdr=1, APID 1; len-1
sec = bytes([0x2F, 17, 1])
body = prim + sec
crc = crc16(body)
L.rec("TC(17,1) octets before CRC", body.hex(" ").upper())
L.rec("TC(17,1) CRC", f"0x{crc:04X}", "", f"binascii.crc_hqx gives 0x{binascii.crc_hqx(body, 0xFFFF):04X}")
L.rec("CRC-16 undetected fraction of random long errors", 2.0 ** -16)
L.save()

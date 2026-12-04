#!/usr/bin/env python3
"""S6 Appendix B -- codes and checks reference: Hamming (7,4), SEC-DED (39,32), CRC-16/CCITT-FALSE
test vectors and properties, CUC field tables. Every table is computed here and written to
chapters/92_appendix_b_codes_checks.md. The SEC-DED construction is the one of
analysis/ch05_secded.py and analysis/hdl_ch12/secded.v; values are cross-checked against
ch05_secded.out.json where that file holds them.
"""
import binascii, datetime, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
ch05 = json.loads((HERE / "ch05_secded.out.json").read_text())
mem = json.loads((HERE / "results_ch14_memcheck.json").read_text())

# ---------- Hamming (7,4): positions 1..7 = p1 p2 d1 p4 d2 d3 d4
G74 = []
for i in range(4):
    d = [0] * 4; d[i] = 1
    p1 = d[0] ^ d[1] ^ d[3]; p2 = d[0] ^ d[2] ^ d[3]; p4 = d[1] ^ d[2] ^ d[3]
    G74.append([p1, p2, d[0], p4, d[1], d[2], d[3]])
H74 = [[(pos >> k) & 1 for pos in range(1, 8)] for k in range(3)]

# ---------- SEC-DED (39,32)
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


vecs = [0x00000000, 0xFFFFFFFF, 0x0801C000, 0x12345678, 0xDEADBEEF]
cw = {v: encode(v) for v in vecs}
assert f"0x{cw[0x0801C000]:010X}" == ch05["SECDED codeword (39 bits, hex)"]["value"]


def crc16(data, crc=0xFFFF):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc


crc_vecs = [("ASCII \"123456789\"", b"123456789"), ("empty string", b""), ("one octet 0x00", b"\x00"),
            ("TC(17,1) of Chapter 5", bytes.fromhex(ch05["TC(17,1) octets before CRC"]["value"].replace(" ", "")))]
for _, d in crc_vecs:
    assert crc16(d) == binascii.crc_hqx(d, 0xFFFF)

epoch = datetime.datetime(2000, 1, 1, 12, 0, 0)
L = []
w = L.append
w("# Appendix B — Codes and checks reference")
w("")
w("This appendix collects the codes and checks used in the volume in one place, with test vectors a reader can use to check an implementation. Every value is computed by `analysis/B_codes.py`; the SEC-DED construction is the one derived in Chapter 5 and implemented in hardware in Chapter 12, and the CRC is the one the EOSAT-1 simulator uses for telecommands and memory checks.")
w("")
w("## B.1 Hamming (7,4)")
w("")
w("Codeword positions 1 to 7 hold $p_1\\,p_2\\,d_1\\,p_4\\,d_2\\,d_3\\,d_4$; check bit $p_k$ is the even parity of the positions whose index has bit $k$ set [Hamming-1950]. The syndrome, read as a binary number, is the position of a single error.")
w("")
w("**Table B.1** — Generator matrix $G$ (rows: data bits $d_1$ to $d_4$; columns: positions 1 to 7) and parity-check matrix $H$ (rows: syndrome bits $s_1, s_2, s_4$).")
w("")
w("| Row | 1 | 2 | 3 | 4 | 5 | 6 | 7 |")
w("|---|---|---|---|---|---|---|---|")
for i, r in enumerate(G74):
    w(f"| $G$: $d_{i+1}$ | " + " | ".join(map(str, r)) + " |")
for k, r in enumerate(H74):
    w(f"| $H$: $s_{1 << k}$ | " + " | ".join(map(str, r)) + " |")
w("")
w("Check: every row of $G$ is orthogonal to every row of $H$ modulo 2, so $G H^{\\mathsf{T}} = 0$. "
  + ("Verified by the script." if all(sum(a * b for a, b in zip(g, h)) % 2 == 0 for g in G74 for h in H74) else "FAILED"))
w("")
w("## B.2 SEC-DED (39,32)")
w("")
w("The 32 data bits occupy Hamming positions 3, 5, 6, 7, 9 to 15, 17 to 31 and 33 to 38 in order from the least significant bit; check bits sit at positions 1, 2, 4, 8, 16 and 32; an overall even-parity bit $p_0$ is stored at codeword bit 0. Decoding: syndrome $s$ = exclusive-OR of the indices of the set bits in positions 1 to 38; overall parity $P$ over all 39 bits.")
w("")
w("**Table B.2** — Positions covered by each check bit of the (39,32) code.")
w("")
w("| Check bit | Positions covered (excluding itself) | Count |")
w("|---|---|---|")
for k in CHK:
    cov = [p for p in range(1, NPOS + 1) if (p & k) and p != k]
    w(f"| $c_{{{k}}}$ (position {k}) | {', '.join(map(str, cov))} | {len(cov)} |")
w("| $p_0$ (bit 0) | all 38 positions | 38 |")
w("")
w("**Table B.3** — Decoder decisions.")
w("")
w("| Syndrome $s$ | Overall parity $P$ | Decision |")
w("|---|---|---|")
w("| 0 | even | no error |")
w("| 0 | odd | error in $p_0$; correct bit 0 |")
w("| 1 to 38 | odd | single error at position $s$; correct it |")
w("| 39 to 63 | odd | odd number (≥ 3) of errors; uncorrectable |")
w("| non-zero | even | double error; uncorrectable |")
w("")
w("**Table B.4** — SEC-DED (39,32) test vectors (codeword bit 0 = $p_0$, bit $p$ = Hamming position $p$; hexadecimal, 39 bits).")
w("")
w("| Data word | Codeword |")
w("|---|---|")
for v in vecs:
    w(f"| 0x{v:08X} | 0x{cw[v]:010X} |")
w("")
w(f"The vector 0x0801C000 (the first 32 bits of a telemetry packet primary header with APID 0x001) gives 0x{cw[0x0801C000]:010X}, the value of Chapter 5 and of the Chapter 12 hardware.")
w("")
w("## B.3 CRC-16/CCITT-FALSE")
w("")
w("Generator $x^{16} + x^{12} + x^5 + 1$ (0x1021), register preset 0xFFFF, no reflection of input or output, no final exclusive-OR, most significant bit first. EOSAT-1 uses it for telecommand packets (manual 04 §4.2) and for the PUS service 6 memory check (Chapter 14).")
w("")
w("**Table B.5** — CRC-16/CCITT-FALSE test vectors (checked against an independent implementation, Python `binascii.crc_hqx`).")
w("")
w("| Input | Octets (hex) | CRC |")
w("|---|---|---|")
for name, d in crc_vecs:
    w(f"| {name} | {d.hex(' ').upper() if d else '(none)'} | 0x{crc16(d):04X} |")
w(f"| Chapter 14 memory check: 65 535 bytes of image B with a 16-byte patch | (see `analysis/ch14_memory_check.py`) | {mem['crc_ground']} |")
w("")
w("**Table B.6** — Error-detection properties of this CRC.")
w("")
w("| Property | Value | Basis |")
w("|---|---|---|")
w(f"| Factorisation of the generator | $(x+1)\\,p(x)$, $p$ = {mem['primitive_factor']} (degree 15) | polynomial division in the script |")
w(f"| Order of $x$ modulo $p(x)$ | {mem['order_of_x_mod_p']} | computed |")
w(f"| Longest data length with Hamming distance 4 | {mem['max_bits_HD4']} bits ({mem['max_bytes_HD4']} bytes) | order − 16 |")
w("| All odd numbers of bit errors | detected | factor $(x + 1)$ |")
w("| All bursts of length ≤ 16 | detected | degree 16 |")
w(f"| Undetected double-bit pairs in a 65 535-byte block | {mem['pairs_undetected_in_block']} of {mem['pairs_total_in_block']:.3e} ({mem['fraction_double_undetected']:.2e}) | pairs a multiple of {mem['order_of_x_mod_p']} bits apart |")
w(f"| Undetected fraction of long random error patterns | $2^{{-16}}$ = {2**-16:.3e} | 16 check bits |")
w("")
w("## B.4 CCSDS unsegmented time code")
w("")
w("The P-field of a CUC code holds an extension flag (bit 0), a time-code identifier (bits 1 to 3: 001 for the 1958 TAI epoch, 010 for an agency-defined epoch), the number of coarse octets minus one (bits 4 and 5) and the number of fine octets (bits 6 and 7) [CCSDS-301.0-B-4]. EOSAT-1 uses 4 coarse and 2 fine octets from 2000-01-01T12:00:00 (`mission.yaml time_epoch`), with the P-field implicit (Chapter 9).")
w("")
w("**Table B.7** — CUC options: resolution, span and rollover from the EOSAT-1 epoch, and P-field values.")
w("")
w("| Coarse + fine octets | Resolution | Span of coarse field | Rollover from 2000-01-01T12:00 | P-field, agency epoch | P-field, 1958 epoch |")
w("|---|---|---|---|---|---|")
for c, f in ((2, 1), (3, 1), (4, 0), (4, 2), (4, 3)):
    res = 2.0 ** (-8 * f)
    span_s = 2 ** (8 * c)
    yrs = span_s / (365.25 * 86400)
    try:
        roll = (epoch + datetime.timedelta(seconds=span_s)).date().isoformat()
    except OverflowError:
        roll = "beyond year 9999"
    pa = (0b010 << 4) | ((c - 1) << 2) | f
    p58 = (0b001 << 4) | ((c - 1) << 2) | f
    res_s = "1 s" if f == 0 else (f"{res*1e3:.3f} ms" if res >= 1e-3 else (f"{res*1e6:.3f} µs" if res >= 1e-6 else f"{res*1e9:.1f} ns"))
    span_txt = f"{yrs:.2f} years" if yrs >= 1 else f"{span_s/86400:.1f} days"
    w(f"| {c} + {f}{' (EOSAT-1)' if (c, f) == (4, 2) else ''} | {res_s} | {span_txt} | {roll} | 0x{pa:02X} | 0x{p58:02X} |")
w("")
w("*[Source: computed by `analysis/B_codes.py`; code definitions from [Hamming-1950] and [CCSDS-301.0-B-4]; CRC parameters from the simulator's `ecss_packet.crc16_ccitt`.]*")
out = VOL / "chapters" / "92_appendix_b_codes_checks.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("wrote", out, len(" ".join(L).split()), "words")

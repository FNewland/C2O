# Appendix B — Codes and checks reference

This appendix collects the codes and checks used in the volume in one place, with test vectors a reader can use to check an implementation. Every value is computed by `analysis/B_codes.py`; the SEC-DED construction is the one derived in Chapter 5 and implemented in hardware in Chapter 12, and the CRC is the one the EOSAT-1 simulator uses for telecommands and memory checks.

## B.1 Hamming (7,4)

Codeword positions 1 to 7 hold $p_1\,p_2\,d_1\,p_4\,d_2\,d_3\,d_4$; check bit $p_k$ is the even parity of the positions whose index has bit $k$ set [Hamming-1950]. The syndrome, read as a binary number, is the position of a single error.

**Table B.1** — Generator matrix $G$ (rows: data bits $d_1$ to $d_4$; columns: positions 1 to 7) and parity-check matrix $H$ (rows: syndrome bits $s_1, s_2, s_4$).

| Row | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| $G$: $d_1$ | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| $G$: $d_2$ | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| $G$: $d_3$ | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| $G$: $d_4$ | 1 | 1 | 0 | 1 | 0 | 0 | 1 |
| $H$: $s_1$ | 1 | 0 | 1 | 0 | 1 | 0 | 1 |
| $H$: $s_2$ | 0 | 1 | 1 | 0 | 0 | 1 | 1 |
| $H$: $s_4$ | 0 | 0 | 0 | 1 | 1 | 1 | 1 |

Check: every row of $G$ is orthogonal to every row of $H$ modulo 2, so $G H^{\mathsf{T}} = 0$. Verified by the script.

## B.2 SEC-DED (39,32)

The 32 data bits occupy Hamming positions 3, 5, 6, 7, 9 to 15, 17 to 31 and 33 to 38 in order from the least significant bit; check bits sit at positions 1, 2, 4, 8, 16 and 32; an overall even-parity bit $p_0$ is stored at codeword bit 0. Decoding: syndrome $s$ = exclusive-OR of the indices of the set bits in positions 1 to 38; overall parity $P$ over all 39 bits.

**Table B.2** — Positions covered by each check bit of the (39,32) code.

| Check bit | Positions covered (excluding itself) | Count |
|---|---|---|
| $c_{1}$ (position 1) | 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37 | 18 |
| $c_{2}$ (position 2) | 3, 6, 7, 10, 11, 14, 15, 18, 19, 22, 23, 26, 27, 30, 31, 34, 35, 38 | 18 |
| $c_{4}$ (position 4) | 5, 6, 7, 12, 13, 14, 15, 20, 21, 22, 23, 28, 29, 30, 31, 36, 37, 38 | 18 |
| $c_{8}$ (position 8) | 9, 10, 11, 12, 13, 14, 15, 24, 25, 26, 27, 28, 29, 30, 31 | 15 |
| $c_{16}$ (position 16) | 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31 | 15 |
| $c_{32}$ (position 32) | 33, 34, 35, 36, 37, 38 | 6 |
| $p_0$ (bit 0) | all 38 positions | 38 |

**Table B.3** — Decoder decisions.

| Syndrome $s$ | Overall parity $P$ | Decision |
|---|---|---|
| 0 | even | no error |
| 0 | odd | error in $p_0$; correct bit 0 |
| 1 to 38 | odd | single error at position $s$; correct it |
| 39 to 63 | odd | odd number (≥ 3) of errors; uncorrectable |
| non-zero | even | double error; uncorrectable |

**Table B.4** — SEC-DED (39,32) test vectors (codeword bit 0 = $p_0$, bit $p$ = Hamming position $p$; hexadecimal, 39 bits).

| Data word | Codeword |
|---|---|
| 0x00000000 | 0x0000000000 |
| 0xFFFFFFFF | 0x7EFFFFFFE8 |
| 0x0801C000 | 0x0500710012 |
| 0x12345678 | 0x098D14CF93 |
| 0xDEADBEEF | 0x6FAB6EDCEF |

The vector 0x0801C000 (the first 32 bits of a telemetry packet primary header with APID 0x001) gives 0x0500710012, the value of Chapter 5 and of the Chapter 12 hardware.

## B.3 CRC-16/CCITT-FALSE

Generator $x^{16} + x^{12} + x^5 + 1$ (0x1021), register preset 0xFFFF, no reflection of input or output, no final exclusive-OR, most significant bit first. EOSAT-1 uses it for telecommand packets (manual 04 §4.2) and for the PUS service 6 memory check (Chapter 14).

**Table B.5** — CRC-16/CCITT-FALSE test vectors (checked against an independent implementation, Python `binascii.crc_hqx`).

| Input | Octets (hex) | CRC |
|---|---|---|
| ASCII "123456789" | 31 32 33 34 35 36 37 38 39 | 0x29B1 |
| empty string | (none) | 0xFFFF |
| one octet 0x00 | 00 | 0xE1F0 |
| TC(17,1) of Chapter 5 | 18 01 C0 01 00 04 2F 11 01 | 0x5670 |
| Chapter 14 memory check: 65 535 bytes of image B with a 16-byte patch | (see `analysis/ch14_memory_check.py`) | 0x578A |

**Table B.6** — Error-detection properties of this CRC.

| Property | Value | Basis |
|---|---|---|
| Factorisation of the generator | $(x+1)\,p(x)$, $p$ = 0xf01f (degree 15) | polynomial division in the script |
| Order of $x$ modulo $p(x)$ | 32767 | computed |
| Longest data length with Hamming distance 4 | 32751 bits (4093 bytes) | order − 16 |
| All odd numbers of bit errors | detected | factor $(x + 1)$ |
| All bursts of length ≤ 16 | detected | degree 16 |
| Undetected double-bit pairs in a 65 535-byte block | 3932168 of 1.374e+11 (2.86e-05) | pairs a multiple of 32767 bits apart |
| Undetected fraction of long random error patterns | $2^{-16}$ = 1.526e-05 | 16 check bits |

## B.4 CCSDS unsegmented time code

The P-field of a CUC code holds an extension flag (bit 0), a time-code identifier (bits 1 to 3: 001 for the 1958 TAI epoch, 010 for an agency-defined epoch), the number of coarse octets minus one (bits 4 and 5) and the number of fine octets (bits 6 and 7) [CCSDS-301.0-B-4]. EOSAT-1 uses 4 coarse and 2 fine octets from 2000-01-01T12:00:00 (`mission.yaml time_epoch`), with the P-field implicit (Chapter 9).

**Table B.7** — CUC options: resolution, span and rollover from the EOSAT-1 epoch, and P-field values.

| Coarse + fine octets | Resolution | Span of coarse field | Rollover from 2000-01-01T12:00 | P-field, agency epoch | P-field, 1958 epoch |
|---|---|---|---|---|---|
| 2 + 1 | 3.906 ms | 0.8 days | 2000-01-02 | 0x25 | 0x15 |
| 3 + 1 | 3.906 ms | 194.2 days | 2000-07-13 | 0x29 | 0x19 |
| 4 + 0 | 1 s | 136.10 years | 2136-02-07 | 0x2C | 0x1C |
| 4 + 2 (EOSAT-1) | 15.259 µs | 136.10 years | 2136-02-07 | 0x2E | 0x1E |
| 4 + 3 | 59.6 ns | 136.10 years | 2136-02-07 | 0x2F | 0x1F |

*[Source: computed by `analysis/B_codes.py`; code definitions from [Hamming-1950] and [CCSDS-301.0-B-4]; CRC parameters from the simulator's `ecss_packet.crc16_ccitt`.]*

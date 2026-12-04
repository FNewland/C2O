# Appendix B — CCSDS Field Reference

This appendix collects, field by field, the structures that EOSAT-1's on-board software and FPGA build and parse: the space packet with its PUS secondary headers, the TM transfer frame and its channel coding, the TC transfer frame and the CLTU, the CLCW, the time code, and the SDLS fields proposed in Chapter 16. Each table gives the field, its length, its meaning and EOSAT-1's value with the configuration file it comes from. Where EOSAT-1 departs from the recommendation, or where this volume proposes a value the configuration does not define, the table says so and points to the chapter that discusses it. Bit 0 is the first transmitted, most significant bit, as in the CCSDS recommendations.

## B.1 Space packet

**Table B.1** — Space packet primary header (CCSDS 133.0-B-2 [CCSDS-133]), 6 octets.

| Field | Bits | Meaning | EOSAT-1 |
|---|---|---|---|
| Packet version number | 3 | always `000` | `000` |
| Packet type | 1 | 0 telemetry, 1 telecommand | both |
| Secondary header flag | 1 | 1 if a secondary header follows | 1 on every packet |
| Application process identifier (APID) | 11 | source (TM) or destination (TC) process | 1 application, 2 boot loader (`mission.yaml` `spacecraft_apid`, `bootloader_apid`); 2047 reserved for idle packets |
| Sequence flags | 2 | `11` unsegmented, `01` first, `00` continuation, `10` last | `11`, except the segmented "report all" replies (Chapter 6) |
| Packet sequence count | 14 | per-APID counter, modulo 16 384 | one counter per APID; reset when the source APID changes (`tm_builder.set_apid`) |
| Packet data length | 16 | number of octets after the primary header, minus one | computed per packet |

*[Source: CCSDS-133; `sim/packages/smo-common/src/smo_common/protocol/ecss_packet.py`; `mission.yaml`.]*

**Table B.2** — EOSAT-1 TC secondary header (tailored from ECSS-E-ST-70-41C [ECSS-PUS]), 3 octets.

| Octet | Field | PUS-C definition | EOSAT-1 |
|---|---|---|---|
| 0 | TC packet PUS version (4 bits) and acknowledgement flags (4 bits) | version `0010`; flags for acceptance, start, progress, completion | `0x20`: version 2, all flags clear (the simulator always reports acceptance and completion) |
| 1 | Service type | 8 bits | service |
| 2 | Message subtype | 8 bits | subtype |
| — | Source identifier (16 bits) | present in PUS-C | **omitted** |

**Table B.3** — EOSAT-1 TM secondary header (tailored), 9 octets.

| Octet | Field | PUS-C definition | EOSAT-1 |
|---|---|---|---|
| 0 | TM packet PUS version (4 bits) and spacecraft time reference status (4 bits) | version `0010` in the first four bits | `0x10` from `TMBuilder`, `0x12` from `SecondaryHeader`: version read from the low nibble, which departs from PUS-C (S7-DR-11) |
| 1 | Service type | 8 bits | service |
| 2 | Message subtype | 8 bits | subtype |
| — | Message type counter (16 bits), destination identifier (16 bits) | present in PUS-C | **omitted** |
| 3–6 | Time, CUC coarse | absolute time in the mission's CUC format | 4 octets, seconds since the epoch (Table B.11) |
| 7–8 | Time, CUC fine | | 2 octets, units of $2^{-16}$ s |

*[Source: ECSS-PUS; `ecss_packet.py`; `tm_builder.py`; Chapter 5 §5.2.2.]*

**Table B.4** — Packet error control.

| Item | Value |
|---|---|
| Field | 2 octets at the end of every packet |
| Algorithm | CRC-16/CCITT-FALSE: polynomial $x^{16}+x^{12}+x^5+1$ (`0x1021`), initial value `0xFFFF`, no reflection, no final exclusive-OR |
| Coverage | the whole packet before the field, primary header included |
| Check value | `0x29B1` for the nine ASCII octets "123456789" (Chapter 12) |
| Residue | the CRC over packet plus CRC is `0x0000` |
| EOSAT-1 implementation | `ecss_packet.crc16_ccitt` |

---

## B.2 TM transfer frame and channel coding

**Table B.5** — TM transfer frame (CCSDS 132.0-B-3 [CCSDS-132]).

| Field | Length | Meaning | EOSAT-1 (`rfsim.yaml`) |
|---|---|---|---|
| Transfer frame version number | 2 bits | `00` for TM | `00` |
| Spacecraft identifier | 10 bits | assigned by SANA | 1 (`ccsds.scid`) |
| Virtual channel identifier | 3 bits | 0–7 | 0 real time, 1 playback, 7 idle |
| Operational control field flag | 1 bit | 1 if the OCF is present | 0 as configured; 1 proposed so that the CLCW can be carried (Chapter 5) |
| Master channel frame count | 8 bits | all frames, modulo 256 | per frame |
| Virtual channel frame count | 8 bits | frames of this VC, modulo 256 | per VC |
| Data field status | 16 bits | secondary header flag (1), synchronisation flag (1), packet order flag (1), segment length identifier (2, `11`), first header pointer (11) | FHP points to the first packet header in the data field; `0x7FF` none starts here, `0x7FE` idle data |
| Transfer frame data field | variable | packets | 1 107 octets without OCF, 1 103 with |
| Operational control field | 4 octets, optional | CLCW (Table B.9) | absent as configured |
| Frame error control field | 2 octets, optional | CRC-16 over the frame | present (`fecf_present: true`) |
| **Frame length** | fixed per mission phase | | **1 115 octets** (`tm_frame_length`) |

**Table B.6** — TM synchronisation and channel coding (CCSDS 131.0-B-5 [CCSDS-131]).

| Item | Value | EOSAT-1 |
|---|---|---|
| Attached sync marker (ASM) | 32 bits, `0x1ACFFC1D` | before each codeblock |
| Pseudo-randomiser | $h(x) = x^8+x^7+x^5+x^3+1$, initialised to all ones, period 255 bits; sequence begins `FF 48 0E C0 9A` | applied after RS encoding; the simulator's sequence differs from the second octet (S7-DR-05) |
| Reed–Solomon code | RS(255,223), corrects $E = 16$ symbol errors per codeword | enabled (`rs_enabled: true`) |
| Interleaving depth | $I$ codewords | 5, since 1 115 = 5 × 223 |
| RS codeblock | frame + $I \times 32$ check octets | 1 275 octets |
| Channel access data unit (CADU) | ASM + codeblock | 1 279 octets |
| Convolutional code (7, ½) | optional inner code | disabled in the simulator (`convolutional_enabled: false`); the rate tiers declare it for the 1 kbit/s and 16 kbit/s rungs (`ttc.yaml`) |

*[Source: CCSDS-131; CCSDS-132; `rfsim.yaml`; Chapter 5 §5.3 and §5.5; Chapter 12 §12.6.]*

---

## B.3 TC transfer frame and CLTU

**Table B.7** — TC transfer frame (CCSDS 232.0-B-4 [CCSDS-232]), as proposed for EOSAT-1.

| Field | Length | Meaning | EOSAT-1 |
|---|---|---|---|
| Transfer frame version number | 2 bits | `00` | `00` |
| Bypass flag | 1 bit | 0 type A (sequence-controlled), 1 type B (expedited) | A for routine commanding, B for recovery |
| Control command flag | 1 bit | 0 data, 1 COP control command | per frame |
| Reserved spare | 2 bits | `00` | `00` |
| Spacecraft identifier | 10 bits | | 1 |
| Virtual channel identifier | 6 bits | | one application VC; a separate boot-loader VC is an option (Chapter 16) |
| Frame length | 10 bits | total frame octets minus one | per frame |
| Frame sequence number | 8 bits | $N(S)$ for type-A frames | maintained by FOP-1 |
| Segment header | 1 octet, optional | MAP identifier and sequence flags | not used (NUMBERS H4b) |
| Security header | 0–64 octets, optional | SDLS (Table B.10) | 6 octets proposed (Chapter 16) |
| Frame data field | variable | one or more TC packets | up to 1 017 octets without SDLS |
| Security trailer (MAC) | optional | SDLS | 16 octets proposed |
| Frame error control field | 2 octets, optional | CRC-16 | present |
| **Maximum frame length** | | | **1 024 octets** |

The simulator's uplink carries packets without a TC frame layer (Chapter 5 §5.4, S7-DR-06); the table gives the layer the flight software and the FPGA of extension E-1 implement.

**Table B.8** — Communications link transmission unit (CCSDS 231.0-B-4 [CCSDS-231]).

| Element | Length | Value |
|---|---|---|
| Start sequence | 2 octets | `0xEB90` (bits `1110 1011 1001 0000`) |
| BCH codeblock | 8 octets | 7 information octets, then 7 parity bits **complemented**, then a filler bit `0`; code (63,56) with $g(x) = x^7+x^6+x^2+1$ |
| Fill | to complete the last codeblock | alternating ones and zeros starting with zero (`0x55`) |
| Tail sequence | 8 octets | `0xC5C5C5C5C5C5C579`, an uncorrectable pattern that ends decoding |
| CLTU length for a frame of $F$ octets | | $2 + 8\lceil F/7 \rceil + 8$ octets; 626 for the 535-octet MEM_LOAD frame (NUMBERS H4b) |

*[Source: CCSDS-231 §3 and §5; the simulator's encoder omits the complement and sets the filler bit differently (S7-DR-05).]*

**Table B.9** — Communications link control word, carried in the OCF (CCSDS 232.0-B-4).

| Field | Bits | Meaning |
|---|---|---|
| Control word type | 1 | `0` for a CLCW |
| CLCW version number | 2 | `00` |
| Status field | 3 | mission-defined |
| COP in effect | 2 | `01` for COP-1 |
| Virtual channel identifier | 6 | VC whose FARM is reported |
| Reserved spare | 2 | `00` |
| No RF available flag | 1 | receiver has no carrier |
| No bit lock flag | 1 | receiver has no bit lock |
| Lockout flag | 1 | FARM-1 in lockout |
| Wait flag | 1 | FARM-1 cannot accept more frames |
| Retransmit flag | 1 | a frame is missing; retransmission needed |
| FARM-B counter | 2 | count of accepted type-B frames, modulo 4 |
| Reserved spare | 1 | `0` |
| Report value | 8 | $V(R)$, the next expected frame sequence number |

*[Source: CCSDS-232; CCSDS-232.1; Chapter 5 §5.3.2.]*

---

## B.4 Security and time

**Table B.10** — SDLS security header and trailer (CCSDS 355.0-B-2 [CCSDS-355]) with the EOSAT-1 profile of Chapter 16 [EXTENSION, E-8].

| Field | Allowed length | EOSAT-1 |
|---|---|---|
| Security parameter index | 2 octets | 2 octets; values 0 and 65 535 reserved |
| Initialisation vector | 0–32 octets | 0 |
| Sequence number | 0 or 2–8 octets | 4 |
| Pad length | 0–2 octets | 0 |
| Message authentication code (trailer) | 8–64 octets | 16 |
| Total per frame | header ≤ 64 octets | 22 octets |

**Table B.11** — EOSAT-1 time code (CCSDS 301.0-B-4 [CCSDS-301] unsegmented code, CUC).

| Item | Value | Source |
|---|---|---|
| Preamble field | not transmitted (implicit, fixed by the mission) | `ecss_packet.py` |
| Coarse time | 4 octets, seconds | `CUC_SIZE` |
| Fine time | 2 octets, $2^{-16}$ s = 15.259 µs | NUMBERS H3e |
| Epoch | 2000-01-01T12:00:00 (J2000) | `mission.yaml` `time_epoch` |
| Coarse roll-over | 2136-02-07 | NUMBERS H3f |
| After a boot-loader reset | clock restarts at the epoch until synchronised | `manual/12_time_and_clocks.md` §8; Chapter 7 |

*[Source: CCSDS-301; CCSDS-355; configuration files as listed.]*

# S7 Chapter 5 — proposed EOSAT-1 extensions (for the editor to merge into EOSAT1_EXTENSIONS.md)

Status: proposed 2026-12-01. Neither changes a value in `sim/configs/eosat1/`.

## X-ch05-1 TC link-layer parameters

| Item | Proposed value |
|---|---|
| TC virtual channel | VC 0 for application and boot-loader commands (Type-AD sequence-controlled; Type-BD expedited for recovery) |
| Segment header | None: exactly one space packet per TC frame |
| TC frame FECF | Present (CRC-16, CCSDS 232.0-B-4) |
| FOP-1 sliding window K (ground) | 20 frames |
| FARM-1 sliding window W (on board) | 40 (PW = NW = 20) |

**Reasoning.** Chapter 5 needs a TC frame layer to encode WE5.1 and to size COP-1. The configuration defines the SCID
(1) and the CLTU coding but no TC frame parameters, and the simulator wraps bare packets in CLTUs (S7-DR-52). K = 20
covers the 18 frames needed to keep a 4 kbit/s uplink busy while the downlink is at the SAFE rung
(`analysis/ch05_link_overheads.py`, `fop.per_rung.SAFE.K_min`); W must be at least K and is limited to 254 by the
8-bit sequence number.

**Consistency.** H4b (626-octet MEM_LOAD CLTU) already assumes no segment header and a FECF; unchanged.

## X-ch05-2 CLCW in every TM frame

| Item | Proposed value |
|---|---|
| TM operational control field | Present in every frame (OCF flag 1), carrying the CLCW written by the FARM-1 software |
| TM data field | 1103 octets (1115 − 6 − 4 − 2) |

**Reasoning.** COP-1 needs a CLCW on the downlink. Cost: all-SID housekeeping channel rate 2028.1 → 2035.5 bit/s
(+0.36 %); boot set at SAFE 97.9 % → 98.3 %. Replaces the NUMBERS.md assumption "no OCF, data field 1107" for chapters
that adopt COP-1. Owner of the radio-side consequences: S8.

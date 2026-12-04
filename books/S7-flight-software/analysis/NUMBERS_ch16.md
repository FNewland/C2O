# S7 Chapter 16 — number log

Scripts (run 2026-12-01): `ch16_sdls_overhead.py`, `ch16_threats.py`, `ch16_problems.py`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| SDLS octets per frame, EOSAT-1 profile | 22 (SPI 2, SN 4, MAC 16) | octets | A | E-8 / Ch. 16 Table 16.3 [EXTENSION]; ranges CCSDS 355.0-B-2 table 6-1 | inside ranges |
| Comparison AEAD profile | 30 (SPI 2, IV 12, MAC 16) | octets | A | — | — |
| MEM_LOAD frame plain / auth / AEAD | 535 / 557 / 565 | octets | C | 5 + S + 528 + 2 | NUMBERS H4b 535 |
| MEM_LOAD CLTU plain / auth / AEAD | 626 / 650 / 658 | octets | C | 2 + 8⌈F/7⌉ + 8 | H4b 626; 77 vs 80 codeblocks |
| Full-image upload plain / auth / AEAD | 1 282.0 / 1 331.2 / 1 347.6 | s | C | 1 024 loads, 4 000 bit/s | H4c 1 282 s |
| Increase auth / AEAD | 3.8 / 5.1 | % | C | — | 24/626 = 3.8 % |
| Passes of 570 s (longest pass) | 2.25 / 2.34 / 2.36 | — | C | 570 s from the propagator (O1 NUMBER_LOG 9.5 min; Ch. 11 replaces the 514 s `ttc.yaml` comment) | H4c/570 = 2.25 |
| TC[17,1] CLTU plain / auth / AEAD | 34 / 58 / 66 | octets | C | packet 11 | Ch. 5 WE5.1 34 octets |
| S8 function, 3 octets app data, CLTU | 34 / 66 / 74 | octets | C | func id u8 + 2 args (engine reads `data_field[0]`) | — |
| Largest memory load in one frame plain / auth / AEAD | 1 001 / 979 / 971 | octets | C | 1024 − 5 − S − 2 − 6 − 3 − 2 − 5 | Ch. 11 L_max_frame 1 001 |
| Forgery probability per attempt (16-octet MAC) | 10^-38.5 | — | C | 2^-128 | — |
| Attempts per 570 s pass / per-pass probability | 4 914 / 10^-34.8 | — | C | 58-octet CLTU at 4 kbit/s | — |
| Truncated 8-octet MAC per attempt | 10^-19.3 | — | C | 2^-64 | — |
| SN lifetime, 4 octets at 10 000 frames/day | 1 176 | years | C | 2^32/10 000/365.25 | — |
| Boot-loader allowlist entries | 22 | — | C | engine `in_bootloader` gate: S17.1, S9.128, S3 ×5, S20 ×2, S8 ×13 | manual §3.2 lists the same set |
| Classes read / denial / integrity / resource / irreversible | 7 / 8 / 4 / 2 / 1 | — | C | classification (this chapter) | sum 22; harmful 15 |
| Narrow unauthenticated set | 5 (all "read") | — | C | — | — |
| Threat-model TC paths / without mitigation | 8 / 0 | — | C | Table 16.1 | — |
| P16.2 run of W losses at p = 0.01, W = 4, 8, 16 | 10^-8, 10^-16, 10^-32 | — | C | p^W | — |
| P16.5 added uplink per day (200 short TCs) | 9.6 s (1.7 % of a 570 s pass) | s | C | (58 − 34) × 8 × 200 / 4 000 | — |
| P16.7 2-octet SN roll-over at 10 000/day | 6.55 | days | C | 65 536/10 000 | — |
| Anti-replay window | 8 | frames | A | Ch. 16 Table 16.3 | tolerates 7 lost frames |
| Maximum-length TC frame CLTU time (used in §16.4.2) | 2.37 (1 186-octet CLTU) | s | C | taken from Ch. 5 `ch05_link_overheads.json` memload_max | 1186 × 8 / 4000 |

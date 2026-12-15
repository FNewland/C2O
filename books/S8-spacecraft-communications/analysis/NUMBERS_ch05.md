# S8 Chapter 5 — Numbers

Every computed number in `chapters/05_coding_and_framing.md`. Scripts run 2026-12-01 (Python 3, numpy, scipy, PyYAML, reedsolo); outputs in the matching `.out` and `.json` files. Labels: C calculated, A assumed, X extension.

## Frame and expansion — `ch05_frame_expansion.py`

Inputs: `rfsim.yaml` `ccsds.tm_frame_length` 1115, `fecf_present`, `rs_enabled`; `ttc.yaml` `tm_rate_tiers`; SRRC 0.35 (`rfsim.yaml` `rrc_rolloff`); 6-byte header, 2-byte FECF, 4-byte ASM (CCSDS132/131); 1759.4 bit/s HK packets (summed from `telemetry/hk_structures.yaml`; changed 2026-12-15 from the 1378.5 of the `ttc.yaml` comment).

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Interleaving depth I | 5 | — | C | 1115 = 5 × 223 exactly (assert in script) |
| Data field | 1107 | B | C | 1115 − 8 |
| RS codeblock / CADU | 1275 / 1279 | B | C | smo_rfsim encoders measured 1275 / 1279 B (route 2) |
| Conv. channel bits per frame | 20 464 | bit | C | smo_rfsim conv output 2560 B incl. 6-bit tail; 2 × 1279 × 8 = 20 464 without tail |
| Channel bits per info bit, concat / RS only | 2.3107 / 1.1554 | — | C | NUMBERS S1 factor 2.3035 / 1.1518 + ASM 0.31 % |
| ASM overhead | 0.31 | % | C | 1279/1275 − 1 = 0.314 % |
| Symbol rate SAFE / LOW / HIGH | 2310.7 / 36 972.0 / 73 944.0 | sym/s | C | S1 2303.5 / 36 856.4 / 73 712.7 × 1.00314 |
| Occupied BW SAFE / LOW / HIGH | 3.12 / 49.91 / 99.82 | kHz | C | manual §2.4 3.1 / 49.8 / 99.5 (no ASM) |
| Frame period SAFE / LOW / HIGH | 8.856 / 0.553 / 0.069 | s | C | 1107 × 8 / rate |
| HK channel rate (S1 factor / with ASM) | 2026.4 / 2032.8 | bit/s | C | S7 H1c 2026.4 and Table 5.4 2032.8 |
| Transition density idle / randomised | 0.040 / 0.498 | — | C | random data limit 0.5 |
| Header+FECF overhead 1115 B / 223 B | 0.72 / 3.59 | % | C | 8/1115, 8/223 |

## Coding gain — `ch05_coding_gain.py` (seed 20261201)

Inputs: `ttc.yaml` `required_eb_n0_db` 9.6, `coding_gain_db` 7.5 / 6.0; target BER 1e-5; distance spectrum of the (171,133) code c_d = 36, 211, 1404, 11 633, 77 433, 502 690 (d = 10 … 20).

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Uncoded required Eb/N0 | 9.59 | dB | C | BER at 9.6 dB = 9.74e-6 (N2 check 3) |
| Conv. soft, union bound | 4.17 | dB | C | Monte Carlo 8.25e-5 vs UB 1.05e-4 at 3.5 dB; 1.30e-5 vs 1.84e-5 at 4.0 dB |
| Conv. hard, union bound | 6.52 | dB | C | soft − hard = 2.35 dB (textbook ~2 dB) |
| Concatenated (ideal interleaving) | 2.25 | dB | C | interpolated between MC-based points 2.33 dB (1.41e-6) and 2.08 dB (4.91e-4); right of capacity −0.09 dB |
| RS(255,223) alone, hard | 6.16 | dB | C | leading term carries 60.5 % (limit p→0); right of capacity 2.84 dB |
| RS rate penalty | 0.58 | dB | C | 10 log(255/223) |
| Capacity limits r = 1/2 / 0.437 / 0.875 | 0.19 / −0.09 / 2.84 | dB | C | r=1/2 BI-AWGN limit 0.19 dB published widely |
| Gains conv / concat / RS | 5.42 / 7.34 / 3.43 | dB | C | differences of the above |
| Configured − computed, concat / RS | 0.15 / 2.56 | dB | C | finding S8-DR-50 |
| HIGH margin Troll 5°, corrected | 23.4 | dB | C | 26.0 (N2) − 2.56 |

Not yet done: overlay of the concatenated curve on the CCSDS130_1 published I = 5 curve (published benchmark); listed in CHANGES_ch05.md.

## Telecommand — `ch05_cltu.py`

Inputs: CLTU format from CCSDS231 / `smo_rfsim/ccsds/tc_cltu.py`; 4000 bit/s; uplink Eb/N0 49.3 dB (N3).

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| 32 B frame: blocks / fill / CLTU / time / efficiency | 5 / 3 / 50 B / 0.100 s / 64 % | — | C | smo_rfsim encode_cltu gives 50 B |
| 1024 B frame: blocks / CLTU / time / efficiency | 147 / 1186 B / 2.372 s / 86.3 % | — | C | smo_rfsim gives 1186 B |
| 99 % acceptance 32 B, SEC / DET | 6.76 / 9.03 | dB | C | limit: acceptance → 1 as Eb/N0 → ∞ |
| 99.9 % acceptance 32 B, SEC | 7.65 | dB | C | — |
| 99 % acceptance 1024 B, SEC / DET | 8.01 / 10.50 | dB | C | — |
| Acceptance at 9.6 dB, 32 B SEC / DET | 0.99999907 / 0.99694 | — | C | DET < SEC as required |
| Margin over 99 % (32 B SEC) at 49.3 dB | 42.5 | dB | C | — |
| P(≥3 errors / block) at 9.6 / 6 dB | 3.66e-11 / 4.86e-4 | — | C | — |
| smo_rfsim single errors corrected | 64 / 64 | — | C | exhaustive test |

## Problems and estimates — `ch05_problems.py`

| Quantity | Value | Unit | Label |
|---|---|---|---|
| P1 frame / RS factor / channel bits per info bit | 1195 B / 1.0669 / 1.0775 | — | C |
| P2 BW BPSK concat / QPSK concat; gain difference | 399.3 / 199.6 kHz; 3.91 dB | — | C |
| P3 randomiser period | 255 | bit | C |
| P4 64 B: blocks / fill / CLTU / time / efficiency | 10 / 6 / 90 B / 180 ms / 71.1 % | — | C |
| P5 DET − SEC at 99 % | 2.27 | dB | C |
| P6 gain for 3 dB margin, RS / concat | −17.4 / −21.4 | dBi | C |
| P7 conv. bits / symbols affected; RS symbol errors | 6 / 12; 1 | — | C |
| P8 frame period 223 B at SAFE | 1.72 | s | C |
| Software RS load at 128 kbit/s on 80 MHz OBC | 2.58 Mcycle/s, 3.2 % | — | A (5 cycles per GF MAC) |
| Software conv. load at 16 kbit/s | 0.15 Mcycle/s | — | A (4 cycles per symbol) |

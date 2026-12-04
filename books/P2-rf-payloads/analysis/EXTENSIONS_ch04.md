# P2 Chapter 4 — EOSAT-1 extension notes

## Proposed change to E3 (from finding P2-DR-04)

| Item | E3 now | Proposed |
|---|---|---|
| Pre-LNA filtering | None (SAW after LNA) | Seventh-order LC low-pass, cutoff 230 MHz, passband loss 0.3 dB [ASSUMPTION], ahead of the LNA; SAW stays after the LNA |

**Reasoning.** With an assumed 20 dB isolation, the 1.0 W UHF beacon reaches the unprotected LNA at
+10.0 dBm, 12.0 dB above its input P1dB (−2.0 dBm at 437.5 MHz, MC-PSA4), 2880 times a day. The filter
rejects 437.5 MHz by 39.1 dB (ideal) and costs 0.30 dB of system noise: T_sys 371.3 → 397.9 K, still below
the 400 K of IR-RF-01 (Ch. 1 Table 1.5) with 2.1 K to spare; horizon margin 8.6 dB. Script:
`analysis/ch04_front_end.py`.

## Values used, not extensions

OBC clock 80 MHz (series baseline); antenna isolations 20 dB (beacon) and 30 dB (S-band), SAW stopband
40 dB, LO phase noise and TCXO stability are [ASSUMPTION] in NUMBERS_ch04.md, to be replaced by
measurement or data sheets.

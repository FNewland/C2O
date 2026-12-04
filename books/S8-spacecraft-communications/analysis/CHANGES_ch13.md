# S8 Chapter 13 — Changes

## 2026-12-01 — Pass 1: first draft (agent S8d, last agent of the volume)

- Wrote `chapters/13_emc_rfi_self_compatibility.md` (about 7 750 words): sections 13.1–13.7 as PLAN.md; Worked examples 13.1 (desense criterion), 13.2 (spur screen to 7th order incl. 80 MHz OBC clock and 500 kHz DC/DC), 13.3 (UHF beacon 5th harmonic), 13.4 (conducted emission on `ttc_tx`); 8 problems with answers.
- Scripts: `ch13_desense.py`, `ch13_spur_scan.py`, `ch13_conducted_emission.py`, `ch13_problems.py` (plan names `13_*.py` renamed to the chNN_ form). Numbers in `NUMBERS_ch13.md`.
- Figures: `fig_s8_13_1_emc_matrix.py`, `fig_s8_13_2_desense.py`, `fig_s8_13_3_spur_chart.py` (plan figures 13.2/13.3 swapped to follow order of first reference).
- Sources: added ISGPS200 (verified in S5) in `SOURCES_ch13.md`; MIL-STD-461G title and date re-confirmed; no MIL-STD-461 or ECSS limit values quoted (not transcribable within the search quota).
- Finding: **S8-DR-20** (drafted as S8-DR-13) — E11's −135 dBm equals the noise floor (−134.5 dBm); corrected criterion −144.5 dBm (`EXTENSIONS_ch13.md`).
- Reconciled after Chapters 6, 11, 12 appeared: transmit-arm 62.5 dB and receive-arm 93 dB requirements adopted by Ch 12 WE 12.3; Ch 11's 23.5 dB dipole–patch coupling (S8-DR-16) folded into WE 13.3 (66.5 / 26.5 dBc); Ch 12's front-end loss (S8-DR-18) noted against the criterion.
- Results: no two-transmitter product to 7th order within ±15 MHz of 2025 MHz, GPS L1 or L2; clock harmonic 2080 MHz and product 2200 − 2×80 = 2040 MHz fall inside the receiver preselector (passed to S6); bus-ripple allocation for `ttc_tx` passed to S3.

# S8 Chapter 4 — Changes

## 2026-12-01 — Pass 1: first draft

- Wrote `chapters/04_modulation_transmitter.md` (about 6 000 words): sections 4.1–4.6 as PLAN.md (4.5 extended to cover the PA as part of the modulator, carrier suppression and other CCSDS parameters; 4.4.1 mask checking and 4.4.2 envelope and PA sizing added) plus 4.7 verification; Worked Examples 4.1 (occupied bandwidth incl. BPSK and GMSK alternatives for HIGH), 4.2 (QPSK/OQPSK/GMSK through a Rapp PA and a hard limiter), 4.3 (I/Q imbalance against CCSDS 401 §2.4.12A); 7 problems with answers.
- Scripts: `ch04_occupied_bw.py` (independent numpy modulator; smo_rfsim not imported), `ch04_pa_regrowth.py`, `ch04_iq_imbalance.py`, `ch04_problems.py`. Numbers in `NUMBERS_ch04.md`.
- Figures: `fig_s8_04_1_constellations.py`, `fig_s8_04_2_psd.py`, `fig_s8_04_3_regrowth.py`.
- Correction to PLAN.md worked example 4.3: the CCSDS 401 §2.4.12A Category A limit is 5° phase / 0.5 dB amplitude (confirmed from the Blue Book), so the rfsim example (2°, 0.5 dB) is inside it; 2°/0.2 dB is the Category B subcarrier limit (§2.4.13B).
- Result that differs from common teaching: with a soft Rapp (p = 2) PA and SRRC α 0.35, OQPSK regrows almost as much as QPSK at equal output back-off; OQPSK's advantage appears in hard limiting (ACPR −19.1 vs −16.6 dB, out-of-band power 2.4 vs 5.7 %). Stated with the model's limits (no AM/PM).
- Findings (provisional, range 4x):
  - **S8-DR-41** HIGH-rung QPSK at the PA's rated 2.0 W: ACPR −22.8 dB if the rating is 1 dB below saturation (assumption); −30 dB needs 1.74 dB of back-off (1.34 W; HIGH Troll 5° margin 24.2 dB). Options: back off / OQPSK / GMSK (152 kHz at 99 %) / specify PA linearity. Linked to plan Q3 (reference radio is GFSK) and Ch 7.
  - Noted: ttc.yaml's statement that BPSK "keeps the PA in constant envelope" holds only for unfiltered BPSK; filtered BPSK has PAPR 3.98 dB.
- Assumptions to be replaced by Ch 7 PA data listed in `EXTENSIONS_ch04.md`.
- Sources: no new references; clause confirmations for CCSDS401 and YUEN82 in `SOURCES_ch04.md`. CCSDS413 cited by identifier only (still [RECHECK] for year).

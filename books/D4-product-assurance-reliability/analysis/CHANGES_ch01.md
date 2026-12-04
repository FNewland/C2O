# CHANGES — Chapter 1 (What product assurance is for)

## 2026-12-01 — first drafting pass

- Wrote `chapters/01_what_pa_is_for.md` (≈7 500 words): §1.1 why PA (field record, Hitomi read through the JAXA report with slide references), §1.2 ECSS-Q branch and NASA equivalents (Tables 1.1, 1.2), §1.3 organising PA (ECSS-Q-ST-10C Rev.1 §5.1.1–5.2.6, Annexes A, D), §1.4 PA on a small team, §1.5 EOSAT-1 PA plan outline (Table 1.3 product tree, critical-item screen, ten-part outline, checks); summary; 8 problems with answers.
- Script `analysis/ch01_pa_plan.py`; data `analysis/data/pa_deliverables.yaml`; numbers in `NUMBERS_ch01.md`.
- Figures: `fig_d4_01_1_q_branch`, `fig_d4_01_2_pa_reviews`, `fig_d4_01_3_pa_org` (scripts in `figures/scripts/`, shared helper `d4_fig_common_ch01_04.py`).
- **Plan deviations.** (1) Figure numbers 1.2 and 1.3 swapped relative to PLAN.md (deliverables-vs-reviews is Fig 1.2, PA organisation Fig 1.3) so that figures appear in text order; PLAN.md should be updated. (2) §1.2.3 cites only the NASA documents verified in SOURCES.md; the NPD/NPR 8730 and 8739 families named in PLAN.md are not cited because they were not verified. (3) Added a short analysis script although PLAN.md says "none", so that the few computed numbers (Hitomi arithmetic, critical-item shares, deliverable counts) are traceable.
- **Open point recorded (not a new finding).** Manual 00 §4.3 vs 04 §2.2/08 OBDH-02 on OBC switchover: worked as D4-DR-02 in Chapter 3. Watchdog 10 s (manual) vs 30 s (config) noted as the known series-baseline mismatch (owner S6/S7).
- Sources: added `SOURCES_ch01.md` (ECSS-M-ST-80C, relying on D2's verification; ecss.nl was down at recheck). ECSS-Q-ST-10C Rev.1 and JAXA-HITOMI-2016 read in full.
- House-style pass: no prose em dashes; stock-word, reversal-frame, label-colon and closer checks run (`/tmp/stylecheck.py`, not committed) and fixed.

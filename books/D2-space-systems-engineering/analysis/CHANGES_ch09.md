# Changes — Chapter 9 (2026-12-01, drafting pass)

- Wrote `chapters/09_technical_reviews.md` (≈ 8 900 words): ECSS-M-ST-10-01C review conduct, review objectives SRR→MCR with NPR 7123.1D App. G equivalents, review sizing and RID-closure model, Genesis case, worked examples 9A (PDR pack → GO WITH ACTIONS), 9B (QR/AR NCR status, PFM case), 9C (CRR criteria from COM-013); 8 problems with answers.
- Scripts: `analysis/ch09_reviews.py` (+ `ch09_results.json`); figures `fig_d2_09_1_review_flow`, `fig_d2_09_2_crosswalk`, `fig_d2_09_3_rids` (scripts in figures/scripts).
- Numbers in `NUMBERS_ch09.md`; teaching data E9-1…E9-5 in `EXTENSIONS_ch09.md`; source verification updates in `SOURCES_ch09.md`.
- Plan deviation: ECSS SRR placed during Phase B (ECSS-M-ST-10C Rev.1 §4.4.3.4), with D1's end-of-Phase-A SRR mapped to the ECSS PRR; QR/AR treated for the PFM model philosophy of the series baseline.
- 9B reads Chapter 13's VCD sample from `ch13_results.json`; if Chapter 13 changes, rerun ch09_reviews.py and update §9.8.2.
- Design-review finding **D2-DR-31** (provisional): CRR fixed at T0 + 28 d precedes the worst-case end of LEOP + commissioning (31 d, O1 Table 12.2) by 3 d. Options: schedule the CRR on the closure of COM-013 (+7 d for the report) with T0 + 28 d as planning date (recommended); or move the planning date to T0 + 38 d.
- House-style pass done (reversal frames, announced counts, stock words, em dashes in prose: none).

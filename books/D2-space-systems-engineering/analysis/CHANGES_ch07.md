# CHANGES — Chapter 7 (Technical Budgets and Margins)

## 2026-12-01 — first draft
- Wrote `chapters/07_budgets_margins.md` (≈6 200 words): sections 7.1–7.8 per PLAN; worked examples 7A (mass at
  SRR/PDR/CDR/AR), 7B (power 41.2 %, continuous −2.2 %, duty 77.9 %), 7C (ΔV +2.8 vs −7.2 m/s), 7D (margin
  history); data/link/pointing in brief; 9 problems with answers.
- Analysis `analysis/ch07_margins.py` (PLAN: `07_margin_history.py`), asserting agreement with
  `00_baseline_check.py` H1–H3; results `NUMBERS_ch07.md`. `margintrack` not built (TOOL_MAP: `se_trace`), so own scripts.
- Figures `fig_d2_07_1_mass_envelope`, `fig_d2_07_2_power`, `fig_d2_07_3_dv`, `fig_d2_07_4_history`.
- The skill reference's ECSS margin table (20 % at PDR etc.) disagrees with the primary sources; the chapter follows
  ESA SRE-PA/2011.097 and D1 Table 8.4 (GSFC Rule 1.06) as recorded in SOURCES.md.
- Findings (provisional IDs):
  - **D2-DR-71** mass margin negative at every review vs 12.00 kg (−35.6/−24.6/−17.2/−3.4 %). Owner SE with V2.
  - **D2-DR-72** ΔV closes only under the project rule (+2.8 m/s; ESA −7.2 m/s; zero at 1.16 × design drag).
    Owner SE with S5/O3. Note the series finding that the configured drag area 0.07 m² is below the ram face (S5).

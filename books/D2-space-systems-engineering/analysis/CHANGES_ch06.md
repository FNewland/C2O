# CHANGES — Chapter 6 (Configuration Management and Change Control)

## 2026-12-01 — first draft
- Wrote `chapters/06_configuration_management.md` (≈6 600 words): sections 6.1–6.6 per PLAN; worked examples 6A
  (five config rulings as ECRs with budget replay), 6B (0.77 kg status-accounting finding), 6C (RFD on SR-MASS-001),
  6D (baseline manifest digest, number log); Hitomi case from the JAXA report (re-read via WebFetch 2026-12-01);
  8 problems with answers.
- Analysis `analysis/ch06_change_impact.py` (PLAN name `06_change_impact.py`; renamed to the task's `chNN_` form);
  results `NUMBERS_ch06.md`; ECR dating in `EXTENSIONS_ch06.md`.
- Figures `fig_d2_06_1_change_flow`, `fig_d2_06_2_change_timeline`, `fig_d2_06_3_baselines`.
- Plan deviation: the disposal reversal (as-flown 2026-10-30, after T0) is re-dated as ECR-005 after CDR; the text
  states the as-flown date. Chapter 1 (1B) should use the same ECR numbering if it re-dates the same change.
- Findings (provisional IDs):
  - **D2-DR-61** ECR-002 impact analysis missed the disposal analysis (natural life 4.8 → 14.2 yr at solar
    minimum, SR-EOL-001 lost for nine months) and the imager line rate. Owner system engineer.
  - **D2-DR-62** mass items sum to 11.23 kg vs 12.0 kg (= X-01). Owner system engineer with S1/S2.

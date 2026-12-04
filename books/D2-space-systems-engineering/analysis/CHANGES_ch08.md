# CHANGES — Chapter 8 (Design Definition, Justification and TPMs)

## 2026-12-01 — first draft
- Wrote `chapters/08_design_definition_tpm.md` (≈5 500 words): sections 8.1–8.5 per PLAN; worked examples 8A
  (product tree, 40 nodes), 8B (disposal trade with exact B-scaling of lifetimes, sensitivity, threshold weight),
  8C (five TPMs with planned profiles and alarm levels); 6 problems with answers.
- Analysis `analysis/ch08_disposal_trade.py`; results `NUMBERS_ch08.md`; extensions `EXTENSIONS_ch08.md`
  (CI numbering, SR-IMG-002 GSD ≤ 35 m, TPM alarm policy, drag-sail assumptions).
- Figures `fig_d2_08_1_product_tree`, `fig_d2_08_2_tornado`, `fig_d2_08_3_tpm`.
- Result differs from the as-flown choice: the scored trade prefers a drag sail (3.60 vs 3.05). Presented as a
  finding with options, not adjusted.
- Findings (provisional IDs):
  - **D2-DR-81** disposal approach adopted without a recorded trade; flips if launch-mass weight > 0.297, if the
    sail cannot be accommodated, or if area-time product is counted (0.29 vs 1.06 m²·yr). Owner SE with S5/L2.
  - **D2-DR-82** GSD TPM in its watch band since PDR (33.4 m vs proposed 35 m threshold); threshold is an owner
    decision (payload.yaml). Owner P1.

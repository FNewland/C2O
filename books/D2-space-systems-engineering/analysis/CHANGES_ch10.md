# Changes — Chapter 10 (2026-12-01, drafting pass)

- Wrote `chapters/10_risk_management.md` (≈ 6 500 words): ECSS-M-ST-80C steps/tasks and example index; NPR 8000.4C RIDM/CRM; mitigation plans, triggers, waterfalls; acceptance; EMV vs reserve; margins as risk buffers; Columbia/MPIAT organisational risk; worked examples 10A (register PDR→CDR), 10B (EMV vs P80−P50), 10C (RIDM on disposal); 8 problems.
- Script `analysis/ch10_risk_reserve.py` (+ `ch10_results.json`); figures `fig_d2_10_1_matrix`, `fig_d2_10_2_waterfall`.
- Design-review findings (provisional numbers):
  - **D2-DR-32**: at PDR the expected cost of the two cost-bearing discrete risks (R-01, R-04) is 146.6 kCAD, 108 % of the P80−P50 estimating reserve (135.4 kCAD). Options: hold reserve = P80 + discrete EMV (2 408 kCAD) and release as risks retire (recommended); or fund mitigations that cut EMV (R-04 EM test: net −4.2 kCAD on cost, but 0.67 months of expected slip removed); or accept P80 only and document the exposure.
  - **D2-DR-33**: with the drag area at the body ram-face value (0.0827 m², series-baseline finding owned by S5) the ΔV margin under EOSAT-1's own rule becomes −0.38 m/s (design +2.78 m/s); drag 1.5× design gives −5.94 m/s. Recommend raising R-02 to likelihood 4 until S5 rules; trigger at measured drag make-up > 8.75 m/s/yr.
- Cross-chapter: Chapter 8's disposal trade sizes a drag sail for fastest decay; Chapter 10's RIDM sizes a device for equal solar-minimum lifetime (0.173 m² added). Editor to cross-reference.
- House-style pass done.

# CHANGES — Chapter 6 (drafting pass, 2026-12-01 to 2026-12-03)

- Wrote `chapters/06_design_for_disposal.md` (about 6 600 words), sections 6.1–6.6 as PLAN.md, summary, 9 problems with answers.
- Worked examples: WE 6.1 (34.32 m/s; linearised 33.94; 3.58/3.62 km per m/s); WE 6.2 (1.46/4.17 yr; 5 yr at solar minimum needs 405.8 km / 29.87 m/s); WE 6.3 (51.3 % of capability, 0.207–0.217 kg, 37.8 m/s reserve; 20 % drag overrun 3.02 m/s exceeds the 2.8 m/s margin); WE 6.4 (drag-sail trade; 0.264 m² tumbling sail meets 5 yr; area-time product invariant to drag area, derived and shown: 0.99 natural vs 1.01 sail vs 0.29 m²·yr propulsive); WE 6.5 (P_disposal 0.920 at 2 yr, 0.883 at 3 yr, 0.90 at 2.54 yr). Weighted decision matrix with a must-pass gate (Table 6.2).
- Script `analysis/ch06_disposal_trade.py` (new). Checks: H2/H3/H4 reproduced; linearisation; single-impulse vs six burns; brackets; 1/B scaling; log-sum reliability; NOM-014 perigee list.
- Figures: `fig_l2_6_1_dv_perigee`, `fig_l2_6_2_burns` (adds the depletion burn from Chapter 7), `fig_l2_6_3_sail`, `fig_l2_6_4_rbd`.
- Plan deviations: sail products named only as SSTSOA2026 classes (datasheets not fetched; search quota); sail effective-area factor 0.38 taken from SpaceCDF's disposal.py calibration, flagged as unverified primary source. T1 not built.
- Design-review findings: **L2-DR-61 (provisional)** P_disposal crosses 0.90 at 2.54 yr (extension gives 0.883); **L2-DR-62 (provisional)** Δv margin (2.8 m/s) smaller than a 20 % drag make-up overrun (3.02 m/s). Options and recommendations in §6.6.1.
- Extension X-6 refined with explicit unit reliabilities (EXTENSIONS_ch06.md).

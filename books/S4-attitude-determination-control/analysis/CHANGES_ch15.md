# CHANGES — Chapter 15 (Commissioning and operating the AOCS)

## 2026-12-01 — first drafting pass

- Wrote `chapters/15_commissioning_operations.md` (about 6 400 words): LEOP end state; dependency ordering and ruling Q16 (COM-004 before COM-003); WE15.1 commissioning order; in-flight magnetometer calibration (links Ch 5 WE5.1 / S4-DR-51); gyro calibration analysis and simulation (WE15.2); tracker relative alignment; in-orbit rod sign check; momentum management (uses Ch 6 S4-DR-61 per-wheel trigger, 5.1 orbits); trending and WE15.3 wheel trend; anomaly cards; Dove and NEOSSat lessons. 8 problems with answers.
- Scripts: `ch15_commissioning_order.py`, `ch15_bias_observability.py`, `ch15_gyro_cal.py`, `ch15_inflight_checks.py`, `ch15_wheel_trend.py`, `ch15_numbers.py`. Numbers in `NUMBERS_ch15.md`.
- Figures: `fig_S4_15_1_commissioning`, `fig_S4_15_2_gyro_cal`, `fig_S4_15_3_wheel_trend`.
- Plan deviation: PLAN Problem 15.1 asks "why COM-003 can run before COM-004"; the configuration (ruling Q16, 2026-10-30) now flies COM-004 first, so the problem asks why COM-003 cannot reliably run first. PLAN should be updated by the editor.

### Design-review findings (provisional IDs; the volume register renumbers them)

| Provisional ID | Finding | Options | Recommendation |
|---|---|---|---|
| S4-DR-15a (final S4-DR-26) | Manual §7 note 2, aocs.yaml calibration comment and LEOP-005 purpose describe the pre-Q16 order; manual §8 lists 12 steps in that order (12 step pairs inverted against the card chain). | (1) reorder §8 and fix 3 texts; (2) replace §8 with a pointer to the card chain | (2) |
| S4-DR-15b (final S4-DR-27) | Manual §8 step 2 (magnetometer calibration) and step 8 (rod sign check) have no owning card; COM-013 attributes sign checks to COM-004, which only exercises rods via desat. | (1) add ground mag calibration and per-rod 60 s pulse check (±216 rpm patterns) to COM-004; (2) drop the steps | (1) |
| S4-DR-15c (final S4-DR-28) | NOM-007 says desat once per orbit; COM-004 Step 8 says 5–10 min; planner books 30 W vs 6 W DESAT power; analysis gives 5.1–14.5 orbits and 25–48 min. | (1) correct the cards and the planner power; (2) keep planner power as stated conservatism | (1) for cards; S3 to state what 30 W includes |
| S4-DR-15d (final S4-DR-29) | Slow bearing degradation (coulomb ×2.5 over 30 days) meets no CTG-007 entry criterion (temp 32.6 °C vs 60 °C); current level/slope rule detects it in 5–6 days. | (1) trend entry in CTG-007; (2) rule in monthly trend report with pointer from CTG-007; (3) on-board current rule | (2) |

## 2026-12-01 — second pass

- Integrated other chapters' results: Chapter 5 WE5.1 (magnetometer calibration arc, S4-DR-06), Chapter 4 S4-DR-03 (field sign, in the in-orbit rod sign check) and S4-DR-04 (no secular drag in the model), Chapter 6 S4-DR-09 (per-wheel trigger, 5.1 orbits) and S4-DR-10 (NOMINAL pointing offset from a degraded bearing, added to WE15.3: 0.088° at the alarm, 0.531° on day 40), Chapter 8 S4-DR-12 (vector update) and the 0.0831 °/h bias knowledge, Chapter 11 S4-DR-19 (alignment dominates AKE), Chapter 12 S4-DR-20 (plan imaging on ST2 with E4) and S4-DR-21 (magnetometer dependence).
- Renumbered findings to final IDs; house-style pass.

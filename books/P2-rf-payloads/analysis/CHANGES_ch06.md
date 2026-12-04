# P2 Chapter 6 — changes

## 2026-12-01 — first draft (agent P2b)
- Wrote `chapters/06_ais_from_orbit.md` (≈5700 words), 3 worked examples, 9 problems.
- Script `analysis/ch06_ais.py`; log `NUMBERS_ch06.md`. Figures 6_1_gmsk, 6_2_slots, 6_3_detection, 6_4_arctic.
- Collision model with delay spread and capture; benchmark: M.2084 own formula 1405 vs 1420 (−1.0 %), this model 1527 (+7.5 %); Monte Carlo check of the analytic model.
- Plan deviations: WE6.3 became a diversity Monte Carlo (two-antenna end-to-end discussed in §6.6.2); revisit target 70° N 135° W; GMSK done in numpy (no `smo_rfsim` import); reporting interval taken from M.2084 (7 s) instead of an assumed 10 s.
- **P2-DR-61 (provisional):** E2 misquotes ERIKSEN2019 ("roughly doubled ship count"); measured ×1.51 ships, ×1.83 messages (Med). Amend wording.
- **P2-DR-62 (provisional):** 80 % single-pass capacity at 513 km ≈ 1540 ships in view; busy seas exceed it. Recommend channels 75/76 in the baseline (message 27 success 0.80 at 1500 ships).
- Note: E5/A4's 10⁶ messages/day is consistent with NorSat-1's 1.47 M (6 Aug 2017).

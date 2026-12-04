# V1 Chapter 3 — changes log

## 2026-12-01 — first draft (pass 1)

- Wrote `chapters/03_model_philosophy_test_levels.md` (about 7 100 words): sections 3.1–3.5, worked example 3.1 (protoflight random envelope 8.19 grms with break-point table), worked example 3.2 (model philosophy trade with sensitivity), P95/50 tolerance-factor derivation, Tables 3.1–3.6, Figures 3.1–3.3, 8 problems with answers.
- Script `analysis/ch03_test_levels.py` (prototype of `tools/testlevels`, TOOL_MAP T5, not built); it reproduces NUMBERS H1–H4 exactly. Numbers in `NUMBERS_ch03.md`.
- **Design-review finding V1-DR-04 (provisional): status of the predicted temperature ranges.** If the simulator-network ranges are treated as ECSS "calculated" ranges (uncertainty ≥ 10 K before correlation), the OBC protoflight cold plateau becomes −32.6 °C, 7.6 K below its −25 °C rating, and the battery range −15…+42 °C. V1 position: run thermal balance first in the single chamber run and set cycling plateaus from the correlated model; adopt S2 ranges when published.
- Plan open question Q1 (model philosophy) answered for the baseline by the trade (EM/FlatSat + PFM, 4.10 vs 3.45 vs 3.00; insensitive to single weight changes); the QM + FM case is left to Problem 3.6.
- The fatigue exponent b in the time–level equivalence (§3.2.3) is illustrative (4–8), labelled as an assumption; no source value is claimed.
- ECSS-E-ST-10-03 durations and cycle numbers were not quoted (only margins), because the document text was not re-read in this pass; GEVS values are used for durations.
- Nothing outside the named files was changed. No git commit.

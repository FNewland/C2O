# CHANGES — Chapter 2 (Probability of failure: the reliability functions)

## 2026-12-01 — first drafting pass

- Wrote `chapters/02_reliability_functions.md` (≈5 200 words): four functions and their relations; time base, duty cycle and dormant hazard; events on demand (§2.1.3, added); exponential, MTBF and FIT; Weibull; lognormal wear-out; bathtub and the CubeSat evidence; EOSAT-1 worked examples (OBC single unit, GSFC survival curve, S-band transmitter duty from `sim/tools/power_budget.py`, planning table as MTBF and R(3 y), Table 2.1); summary; 8 problems with answers.
- Script `analysis/ch02_distributions.py` (2A–2H, 2R); numbers in `NUMBERS_ch02.md`.
- Figures: `fig_d4_02_1_reliability_functions`, `fig_d4_02_2_bathtub` (constant branch = EOSAT-1 single-string prediction, wear-out branch illustrative), `fig_d4_02_3_obc_rt`.
- **Plan deviations.** (1) Analysis script named `ch02_distributions.py` (task instruction) instead of PLAN.md's `02_distributions.py`. (2) Added worked example on transmitter duty cycle using power_budget.py contact statistics. (3) Problem 7 uses the three Kaplan–Meier points of the GSFC report as real data instead of invented points; the fit gives β = 0.329, which the text discusses against the GSFC 0.54.
- **New source detail** (KAMINSKIY-GSFC-2015 KM values at 30/365/1000 d) recorded in `SOURCES_ch04.md` notes.
- No design-review finding in this chapter.

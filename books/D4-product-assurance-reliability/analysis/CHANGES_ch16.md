# Chapter 16 — changes log

## 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/16_tailoring_cubesats.md` (≈6 000 words; 8 problems with answers): census and survival evidence (Swartwout 2013 read in full; Jacklin, Kaminskiy, Villela, Langer & Bouwmeester from SOURCES.md), limits of the evidence with Wilson intervals and a two-proportion test, what to keep and drop, the redundancy-or-test trade on EOSAT-1, SSRI, the tailoring matrix for all ECSS-Q standards used, and eight tailored PA requirements.
- Script `analysis/ch16_redundancy_vs_test.py` (imports the Chapter 7 test-hours model and asserts it reproduces it); numbers in `NUMBERS_ch16.md`.
- Figures: `fig_d4_16_1_census`, `fig_d4_16_2_redundancy_vs_test`.
- **Assumption A16-1** (composite measure): field Weibull × ratio of RBD reliabilities. Result: a second magnetometer equals about 11 h of powered system test at k = 0.5; all EOSAT-1 redundancy equals about 1 062 h. The text flags that the small-hour region sits where the β < 1 hazard is unbounded.
- **Finding:** the chapter's provisional P16A duplicated Chapter 4's provisional D4-DR-03; merged as **D4-DR-03** (final), which Chapter 16 quantifies and turns into requirement PA-03 (500 h powered system test plus an end-to-end run from bootloader start). PA-06 implements D4-DR-13.
- **Plan deviation.** The Langer et al. (2017) Bayesian method is cited for existence only (full text not checked), consistent with Chapter 7.
- House-style pass done.

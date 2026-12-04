# S7 Chapter 15 — change log

## 2026-12-01 — first draft (agent S7d)

Written: `chapters/15_vv.md`; `analysis/ch15_coverage_example.py`, `ch15_test_inventory.py`, `ch15_problems.py`
(+ json); `NUMBERS_ch15.md`; figures `fig_s7_15_1_levels`, `fig_s7_15_2_cov`, `fig_s7_15_3_sil`.

Worked examples: WE15.1 minimal unique-cause MC/DC set for the S12 decision with coupled limit conditions: 6 tests
(= n + 1); WE15.2 test pyramid of `sim/tests/`: 358 files, 5 355 test functions, 82.1 % unit, 10.6 % content,
4.2 % integration, 3.1 % acceptance (files); WE15.3 SIL acceptance test with F Prime through `fswlab`, specified with
pass criteria, **not executed** (fswlab not built).

Coverage policy (Table 15.3) is the volume's own policy on the Ch. 2 categories (B 9, C 6, D 1); it is not presented
as a quotation of ECSS-Q-ST-80C Rev.2, whose coverage table was not re-read in this pass.

Plan deviations: Figures 15.2 and 15.3 swapped to follow text order (`fig_s7_15_2_cov`, `fig_s7_15_3_sil`; plan names
were 15_2_sil and 15_3_cov). WE15.3 not run. No design-review finding.

Sources: no new references. Style scan zero hits A–K.

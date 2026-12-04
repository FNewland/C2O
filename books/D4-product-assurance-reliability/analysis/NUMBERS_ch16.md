# D4 Chapter 16 — number log

Script: `analysis/ch16_redundancy_vs_test.py` (run 2026-12-01; imports the test-hours model of `analysis/ch07_life_test.py`). Figures: `fig_d4_16_1_census.py`, `fig_d4_16_2_redundancy_vs_test.py` (import the script).

Assumption A16-1: `[ASSUMPTION: the GSFC Weibull (beta 0.54, eta 200.25 d) describes the field survival of a CubeSat of EOSAT-1's class with the baseline architecture; architecture changes scale it by the ratio of RBD reliabilities at the same time (independent mechanisms)]`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Swartwout: first 13 failed | 9/13 = 0.692 [0.424, 0.873] | — | [C] Wilson on [P] counts | SWARTWOUT-2013 | — |
| Swartwout: first 36 survived and operated | 8/36 = 0.222 [0.117, 0.381] | — | [C] | same | — |
| Swartwout: failures university-led | 27/34 = 0.794 [0.632, 0.897] | — | [C] | same | — |
| Kaminskiy launch success | 62/96 = 0.646 [0.546, 0.734] | — | [C] | KAMINSKIY-GSFC-2015 | — |
| Jacklin 2000–2008 | 40/139 = 0.288 [0.219, 0.368] (published 28.6 %) | — | [C] count rounded from % | JACKLIN-2019 | count 39.8 → 40 |
| Jacklin 2009–2016 | 163/383 = 0.426 [0.377, 0.476] | — | [C] | same | equals NUMBERS.md H4 |
| Two-proportion z, Jacklin periods | z = 2.85, p = 0.0043 (two-sided) | — | [C] | pooled-variance test | — |
| Second magnetometer RBD ratio (cold, d = 0.1) | 1.02626 (3 y); 1.00876 (1 y) | — | [C] | 1000 FIT (X2), T = 26 298 h | hot pair 1 + (1 − e^{−λT}) gives 1.026; d → 0 limit e^{−λT}(1+λT)/e^{−λT} = 1.026 |
| H1 with second magnetometer | 0.830 → 0.852 (+0.022) | — | [C] | H1 0.830295 | hot pair also 0.852 |
| Redundant / single-string ratio, 3 y | 1.319 | — | [C] | H1 0.830295 / 0.629318 | — |
| Field survival, no test: 30 d / 1 y / 3 y | 0.699 / 0.251 / 0.082 | — | [C] | GSFC Weibull | 30 d equals Ch 7 `r_month(0)` (asserted); 1 y equals H3 |
| Survival with test (Table 16.1) | e.g. 500 h, k = 0.5: 0.804 / 0.301 / 0.099 | — | [C] | Ch 7 equivalent-age model | 30 d values equal Ch 7 table |
| Hours equal to second magnetometer, 3 y | 6 / 11 / 23 (k = 1 / 0.5 / 0.25) | h | [C] under A16-1 | root-finding | scales as 1/k (model depends on kh) |
| Hours equal to all redundancy, 3 y | 531 / 1062 / 2123 | h | [C] under A16-1 | same | scales as 1/k |
| 1062 h of continuous running | 6.3 | weeks | [C] | /168 | — |
| Composite 3-y success | baseline 0.082; +500 h (k 0.5) 0.099; 2nd mag 0.084; 2nd mag + 500 h 0.101; single string 0.062; single string + 500 h 0.075 | — | [C] under A16-1 | — | single string = baseline / 1.319 |
| 500 h continuous | 3.0 | weeks | [C] | /168 | — |
| Problem 16.1: Wilson 26/40 | 0.650 [0.495, 0.779] | — | [C] | — | — |
| Problem 16.3: MPPT cold pair (750 FIT) ratio; hours | 1.0197; 3 / 7 / 13 h | — , h | [C] | X2 EPS split | — |
| Problem 16.4: half-width p = 0.5, n = 35 | 0.157 | — | [C] | Wilson | normal approx. 0.166 |
| Problem 16.4: teams per group for 0.10 difference | 392 | — | [C] | (1.96+0.84)² × 0.5 / 0.01 | — |

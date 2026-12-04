# NUMBERS — Chapter 7 (life testing)

Script: `analysis/ch07_life_test.py` (run 2026-12-01; numpy, scipy, PyYAML; seeds 20261207 and 7). Rerun: `python3 analysis/ch07_life_test.py` (`--json`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Success run R 0.98, C 0.90 | 113.97 → 114 | trials | [C] | C2O antenna one-shot | approximation 2.303/0.02 = 115 |
| One failure allowed | 194 | trials | [C] | binomial search | – |
| R 0.98 at C 0.60 | 46 | trials | [C] | | – |
| R 0.99 at C 0.90 | 230 | trials | [C] | wing one-shot | – |
| R demonstrated by n = 5/10/20/50 | 0.631 / 0.794 / 0.891 / 0.955 | – | [C] | C 0.90 | $R^n = 0.10$ checked |
| 10 × 1000 h, 0 failures: MTBF lower | 10 914 (60 %); 4343 (90 %) | h | [C] | χ²(C, 2)/(2T) | zero-failure identity −ln(1−C)/T |
| Unit-hours for MTBF 1e6 | 9.16e5 (60 %); 2.30e6 (90 %) | h | [C] | | – |
| λ for R(3 y) = 0.98 | 7.682e-7 | 1/h | [C] | T = 26 298 h | – |
| Zero-failure test, 60 % | 1.193e6 (45.4 units × 3 y; 59 637 h with 20 units = 6.8 y) | unit-h | [C] | | χ² and closed form agree |
| One failure allowed, 60 % | 2.632e6 | unit-h | [C] | χ²(0.6, 4) | – |
| Synthetic fleet | N 120, 106 failures, 14 suspensions | – | [C] | Weibull(0.54, 200.25 d), U(0, 2500 d) censoring [A] | – |
| MLE β, η | 0.566 [0.497, 0.644]; 167.0 d [125.2, 222.8] (90 %) | –, d | [C] | profile likelihood + Fisher CI on logs | covers seeded values |
| Rank regression β, η | 0.584; 159.6 d | –, d | [C] | Johnson + Benard | – |
| Uncensored MLE vs scipy | (0.5730, 165.54) both | –, d | [C] | | scipy.stats.weibull_min.fit(floc=0) |
| CI coverage of β (400 reps) | 0.880 | – | [C] | nominal 0.90 | – |
| From MLE: R(1 y), median | 0.211; 87.4 d | –, d | [C] | | population 0.251, 101.6 d (H3) |
| Hand set (5 F, 3 S) | MLE (1.146, 1444 h); RR (1.114, 1319 h) | – | [C] | Problem 7.5 data | – |
| Complete set (6 F) RR | (1.427, 76.3 h) | – | [C] | Problem 7.2 data | – |
| AF 25→85 °C at 0.4 / 0.7 / 1.0 eV | 13.6 / 96.0 / 678.9 | – | [C] | k = 8.617333e-5 eV/K | – |
| 3 y at 85 °C, 0.7 eV | 274 | h | [C] | | – |
| AF 15→50 °C, 0.7 eV | 21.2 (500 h ≙ 10 593 h ≈ 14.5 months) | – | [C] | tcs.yaml OBC band +10..+20 °C; 50 °C [A] | – |
| First-month survival, no test | 0.699 | – | [C] | GSFC fit | $\exp[-(30/200.25)^{0.54}]$ |
| Constant-rate first month | 0.9940 | – | [C] | from H1 R(1 y) 0.929808 | – |
| Table 7.2 values | see chapter | – | [C] | k = 1, 0.5, 0.25 [A] | k-scaling: hours ∝ 1/k (2358/4716/9431) |
| Hours for 0.90 / 0.95 at k = 1 | 2358 / 12 583 | h | [C] | | – |
| R(1 y) no test → 500 h at k 0.5 | 0.251 → 0.301 | – | [C] | | – |
| 1000 h calendar | 6.0 weeks (24/7); 25 weeks (8 × 5) | – | [C] | | – |

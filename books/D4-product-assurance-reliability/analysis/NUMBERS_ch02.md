# NUMBERS — Chapter 2 (Reliability functions)

Script: `analysis/ch02_distributions.py` (reads `design/configs/reliability_rates.yaml`, `sim/configs/eosat1/subsystems/eps.yaml`, `analysis/data/ch03_power_budget.json`; imports `ch03_rbd_eosat1.py` for 2H). Run of 2026-12-01. Section labels (2A…2R) refer to the script output.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 2.1 | Design life $T$ | 26 298 | h | config | 3.0 y × 8766 h | – |
| 2.2 | OBC λ; MTBF | 1.5e-6; 666 667 (76.1 y) | h⁻¹; h | [C] 2A | 1500 FIT [A, X2] | 1e9/1500 by hand |
| 2.3 | λT; R(3 y) one OBC | 0.0394; 0.9613 | – | [C] 2A | | First order 1-λT = 0.9606, error 0.080 % ≈ (λT)²/2 = 0.078 % |
| 2.4 | R(MTBF) | 0.3679 | – | [C] 2B | e^-1 | Weibull R(η) = e^-1 for any β (Fig 2.1) |
| 2.5 | Wheel 120 000 h: R 1/3/5 y | 0.9296 / 0.8032 / 0.6940 | – | [C] 2B | D1 problem data | – |
| 2.6 | Time to R = 0.95 | 6155 h = 0.70 y | h | [C] 2B | -MTBF ln 0.95 | – |
| 2.7 | GSFC Weibull R(30 d), R(365.25 d), R(1000 d), R(η) | 0.699, 0.251, 0.092, 0.368 | – | [C] 2C | β 0.54, η 200.25 d [S] | KM approx. 0.60, 0.34, 0.19 [S]; R(η) = e^-1 |
| 2.8 | Weibull median | 101.6 | d | [C] 2C | η (ln 2)^(1/β) | KM median 110 d, −7.7 % |
| 2.9 | Weibull mean | 350.9 | d | [C] 2C | η Γ(1+1/β) | Numerical ∫R dt = 350.9 d |
| 2.10 | F(365.25 d) | 0.7493 | – | [C] 2C | | Numerical ∫ f dt = 0.7493 |
| 2.11 | h(30)/h(365); h(30); h(365) | 3.16; 6.46e-3; 2.05e-3 | –; d⁻¹ | [C] 2C | | (30/365)^(β−1) independent of η; NUMBERS.md H3 (3.2) |
| 2.12 | Exponential with 110 d median: R(30), R(365), R(1000) | 0.828, 0.100, 0.0018 | – | [C] 2C | λ = ln2/110 d⁻¹ | – |
| 2.13 | Regression on KM points: β, η, r² | 0.329, 243 d, 0.9924 | – | [C] 2D | 3 KM points | scipy.stats.linregress; R(365) from fit 0.319 vs KM 0.34 |
| 2.14 | S-band TX duty | 0.332 | – | [C] 2E | `sim/tools/power_budget.py` contact_stats.tx_duty_with_hold | – |
| 2.15 | Transceiver R(3 y): always on / operating / with dormant | 0.9488 / 0.9827 / 0.9792 | – | [C] 2E | 2000 FIT, d 0.1 [A] | Dormant value between the two limits; λ_eff = 798 FIT = 2000 (0.332 + 0.668×0.1) |
| 2.16 | Ratio of unreliabilities always-on / dormant | 2.47 | – | [C] 2R | | – |
| 2.17 | 1000 FIT, 25 % duty: R always / operating / dormant | 0.9740 / 0.99345 / 0.99149 | – | [C] 2E problem | | Ordering as above |
| 2.18 | Table 2.1 (all rows) | see table | | [C] 2F | C2O table [A] | MTBF = 1e9/FIT |
| 2.19 | Antenna deploy/operate unreliability ratio | 7.6 | – | [C] 2R | 0.02 / 0.0026 | – |
| 2.20 | MTBF/T for OBC | 25.4 | – | [C] 2R | | – |
| 2.21 | Weibull mean/median | 3.45 | – | [C] 2R | | – |
| 2.22 | Lognormal (median 10 y, σ 0.5, illustrative [A]): R(3), R(5), R(10), mean, h(3), h(10) | 0.9920, 0.9172, 0.500, 11.33 y, 0.0148 y⁻¹, 0.160 y⁻¹ | | [C] 2G | scipy.stats.lognorm | R(median) = 0.5 exactly; mean = e^(μ+σ²/2) |
| 2.23 | h(10)/h(3) lognormal | 10.8 | – | [C] 2R | | – |
| 2.24 | EOSAT-1 single-string equivalent constant hazard | 4.23e-4 d⁻¹ = 17 610 FIT | | [C] 2H | −ln(0.629318)/T | – |
| 2.25 | GSFC hazard / single-string hazard at 1 y and 3 y | 4.8 and 2.9 | – | [C] 2H | | – |
| 2.26 | Cold OBC pair R(3 y), benefit 46.5 | 0.99917 | – | [C] ch03 3B | | NUMBERS.md H2 |

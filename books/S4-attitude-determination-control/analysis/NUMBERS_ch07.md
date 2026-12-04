# S4 Chapter 7 — Number log (Attitude from vector observations)

Script: `analysis/ch07_vector_methods.py` (helpers `ch05_env.py`), run 2026-12-01; seeded `default_rng(707)`. Output `analysis/out/ch07.txt`, `.json`. Figures `fig_S4_07_{1,2,3}_*.py`.

## Solver checks

| Quantity | Value | Check |
|---|---|---|
| Noise-free ‖C − C_true‖_F: TRIAD / q-method / QUEST / SVD | 4.4e-16 / 2.7e-15 / 1.5e-16 / 4.7e-16 | machine precision; four independent solvers agree |
| P7.2 hand case: tr B, λmax, q | 0.3333, 1.0000, (0, 0, 0.7071, 0.7071) | λmax = Σw for noise-free data |

## TRIAD covariance (Table 7.1, Fig 7.1)

σ1 = σ2 = 2° **[ASSUMPTION for the illustration]**; 20 000 Monte Carlo draws.

| Separation | RSS formula / MC | About b1 formula / MC |
|---|---|---|
| 90° | 3.46 / 3.45° | 2.00 / 2.00° |
| 30° | 6.00 / 5.94° | 5.29 / 5.23° |
| 10° | 16.41 / 16.38° | 16.17 / 16.14° |

Check: formula against Monte Carlo within 1 %; limiting case θ = 90° gives diag(σ2², σ1², σ1²).

| Quantity | Value | Inputs |
|---|---|---|
| TRIAD field first / Sun first, 60° | 2.31 / 3.06° | σ_B 0.1°, σ_s 2° |
| Optimal (Fisher) same case | 2.31° | P = (Σ(I − bbᵀ)/σ²)⁻¹ |
| TRIAD / optimal, 2° each at 30° | 6.00 / 5.83° | |
| Gate angle | 9.8° (asin 0.17) | aocs_basic._tick_estimator |

## WE7.1 / WE7.2 coarse path (Tables 7.2, Fig 7.2)

Inputs: CSS model (0.02 head noise), 50 nT magnetometer noise [config], tilted dipole as truth and reference, sun_frame_dcm attitude, 4 April.

| Quantity | Value | Check |
|---|---|---|
| TRIAD (field first) RMS / 95 % | 1.48 / 3.17° | CSS per-axis 1.36° / sin(60–90°) ≈ 1.4–1.6° |
| TRIAD (Sun first) | 1.78 / 3.49° | |
| q-method weighted | 1.48 / 3.17° | equals field-first TRIAD when σ_B ≪ σ_s |
| Sunlit fraction of orbit | 63.3 % | O1 eclipse 0.351–0.372 |
| Gate rejections (orbit, both day cases) | 0.0 %, 0.00 %, 0.00 % | |
| Sun–field angle, orbit | 21.7–161.4° | |
| Min angle over a day, 4 Apr / 10 Dec | 19.1 / 29.9° | |
| Eclipse fraction of day, 4 Apr / 10 Dec | 36.6 / 35.9 % | O1 range |
| 2L* mean / 95 % | 0.25 / 1.06 | predicted (1.35/√2/2)² = 0.23 for Sun on the +X face normal |
| LTAN 06:00: min angle, rejections | 59.9°, 0.00 % (sunlit 79.9 %) | |
| LTAN 12:00: min angle, rejections | 0.3°, 4.44 % of sunlit (sunlit 62.5 %) | |
| Skew error, 100 ms at 0.5 °/s | 0.050° | ωΔt |

## WE7.3 dual tracker (Table 7.3, 7.4, Fig 7.3)

NEA 6″/40″ [config]; ST1 +Z, ST2 (0, .707, .707) [config].

| Quantity | Value | Check |
|---|---|---|
| ST1 σ (X, Y, Z) | 6.00, 6.00, 40.00″ | |
| ST2 σ | 6.00, 28.60, 28.60″ | √((40²+6²)/2) |
| Fused σ | 4.24, 5.82, 9.79″; worst 10.42″; RSS 12.15″ | X = 6/√2 = 4.24″ exactly |
| Fused Monte Carlo | 4.28, 5.84, 9.78″; RSS within 0.2 % | 20 000 draws |
| Equal-weight average (MARKLEY-2007) | 4.28, 14.74, 24.62″; RSS 29.01″ | |
| Non-averaging floor per axis | 15.3″ | √(3²+15²) |
| Relative alignment per fix pair, worst axis | 52.4″ | P1 + P2 |
| Pairs for 1″ | 2742 | 52.4² |
| Cant limits | 24.2° (Sun, 45° excl., \|β\| 20.75°), 87.2° (25° Earth excl.) | |
| Worst-axis σ at cant 24/45/60/87/90° | 16.67 / 10.42 / 8.21 / 6.09 / 5.93″ | |

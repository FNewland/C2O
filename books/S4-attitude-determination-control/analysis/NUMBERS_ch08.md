# S4 Chapter 8 — Number log (MEKF)

Script: `analysis/ch08_mekf.py --runs 50` (imports `smo_simulator.models.aocs_estimator.MEKF6` read-only; full-model runs via `ch06_simrun.py`), run 2026-12-01, about 6 min. Monte Carlo seeds 800–803, vector tests 85 and `random.Random(5)`, full NOMINAL run `Random(81)`. Output `analysis/out/ch08.txt`, `.json`. Figures `fig_S4_08_{1..5}_*.py`.

Inputs [config aocs.yaml]: ARW 0.001 °/√s (σ_v 1.745e-5 rad s^-1/2), bias σ 2.8e-5 °/s, τ 1800 s (σ_u 1.629e-8 rad s^-1 s^-1/2), NEA 6″/40″, LF 3″, misalignment 15″ (R floor 15.30″); 1 Hz; n = 1 (NOMINAL), 4 (FINE).

## WE8.1 steady state (Table 8.1)

| Quantity | NOMINAL | FINE | Check |
|---|---|---|---|
| Per-fix σ cross / roll | 16.43 / 42.83″ | 15.59 / 25.18″ | √(NEA²/n + 15.30²) |
| Continuous closed form cross / roll | 7.71 / 12.48″ | 7.51 / 9.55″ | lies between DARE prior and posterior |
| DARE posterior cross / roll | 7.29 / 12.19″ | 7.08 / 9.20″ | scipy solve_discrete_are |
| DARE prior cross | 8.13″ | 7.95″ | equals MEKF6 after propagate |
| MEKF6 iterated σ (X, Y, Z) | 8.13, 8.13, 12.72″ | 7.95, 7.95, 9.89″ | |
| Knowledge 3σ (3√tr P) | 0.0143° | 0.0125° | DARE and MEKF6 identical; manual "~0.015°" |
| Bias knowledge | 0.0831 °/h | 0.0831 °/h | |
| Q cross term / ARW term | 4.4e-7 | | q_b h / 2σ_v² |
| Φ second/first order (P8.1) | 5.52e-4 | | ωh/2 |

Full AOCS model, NOMINAL, one orbit after 1500 s:

| Quantity | Value | Check |
|---|---|---|
| Reported knowledge 3σ (median) | 0.0143° | equals MEKF6 iterated |
| Actual error RMS / 99.73 % | 0.0090° / 0.0171° | budget 0.05° |
| Per-axis mean error | −15.8, 17.4, −7.3″ | misalignment vector 15(1, −0.7, 0.4)″, norm 19.3″ |
| Per-axis std | 9.6, 10.0, 16.0″ | |
| Axis samples outside 3σ | 15.0 % | 0.27 % if consistent |
| Knowledge with consider floor | 0.0263° | 3√(tr P + 3 × 15.30″²) |

## WE8.2 NEES (Table 8.2, Fig 8.2; Fig 8.3 full-model error bounds)

| Case | Mean NEES (50 runs) | Band 2.36–3.72 |
|---|---|---|
| A matched | 2.99 | in |
| B as coded | 10.45 | out |
| C no gyro floor | 9.00 | out |
| D floor only | 4.49 | out |

Check: single-axis fixed-gain propagation with truth ARW 1.5× gives true/reported variance 1.44 (→ NEES ≈ 4.3, against D's 4.49). Band from χ²(150)/50.

## WE8.3 gate

| Quantity | Value | Check |
|---|---|---|
| d² for the test's 45.8° fix | 7.67e7 | test fix sin(0.4)/cos(0.4) → 2 × 0.4 rad = 45.8° |
| d² for 0.01° / 0.02° | 3.86 / 15.4 | quadratic scaling (×4) |
| False rejection at 27 | 5.89e-6 (≈ once per 1.97 days at 1 Hz) | χ²₃ survival |
| 1 % threshold / error reaching it | 11.34 / 61.8″ | |
| Error reaching 27 | 95.3″ | |

## WE8.4 outage (Table 8.3, Fig 8.4)

| Quantity | Value | Check |
|---|---|---|
| 60 s / 300 s | 0.0435° / 0.0982° (6.9×) | sim test requires > 3× in 300 s |
| Time to exceed 0.05°: configured / datasheet | 81 s / 75 s | |
| 21.5 min: configured / datasheet | 0.236° / 0.805° | |
| 35.2 min: configured / ARW×1.5 / datasheet | 0.321° / 0.418° / 1.374° | datasheet bias 0.8 °/h as GM σ, τ 1800 s **[ASSUMPTION]** |
| Closed form (GM, exact moments) | 0.0647° per axis; 0.337° 3σ | 5 % above MEKF6 |
| Terms at 35.2 min: ARW / bias wander / initial bias | 0.0460 / 0.0523 / 0.0487° | |
| Random-walk bound | 0.0851° per axis; 0.442° | upper bound |

## WE8.5 vector update (Table 8.4, Fig 8.5)

| Test | As coded | Corrected | Check |
|---|---|---|---|
| (a) 1° about X, vector Z | correction (0, 1.000, 0)°; residual 1.414° | (1.000, 0, 0)°; 0.000° | algebra: [b×]ᵀ[b×]² = [b×]; residual √2 |
| (b) static, 600 s, from 4.4° | 137.286°; 1107 rejections | 0.022°; 0 | |
| (c) COARSE_SUN orbit: sunlit RMS | 1.90° | 1.90° | TRIAD snaps rescue sunlit arc |
| (c) eclipse RMS / max / rejections | 37.14° / 57.9° / 1281 | 1.05° / 13.4° / 0 | |

## Other

| Quantity | Value | Inputs |
|---|---|---|
| P8.5 time tag 50 ms | 11.4″ | 0.0632 °/s nadir rate |
| P8.3 datasheet eclipse coast | 1.374° | as WE8.4 |

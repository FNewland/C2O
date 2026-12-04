# S4 Chapter 13 — number log

Scripts run 2026-12-01 with Python 3, numpy, scipy and PyYAML as listed in NUMBERS.md, against `sim/configs/eosat1/` as frozen for this pass. Simulator runs use `analysis/ch13_sim_harness.py`, which imports the unmodified EOSAT-1 AOCS model (`AOCSBasicModel`, `MEKF6`) as a library, exactly as `sim/tests/test_simulator/test_aocs_dynamics.py` does; RNG seeds are fixed in each script. Logs in `analysis/out/ch13_*.log`.

Inputs: **[config]** from `aocs.yaml` unless stated; **[ASSUMPTION]** as marked.

## WE13.1 Model verification (`ch13_model_verification.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Free-body momentum drift, 10⁴ s, h = 0.5 s | 7.8 × 10⁻¹¹ | relative | ω₀ = (0.01, −0.005, 0.02) rad s⁻¹, config inertia, wheel bias | Energy drift 6.7 × 10⁻¹² (second conserved quantity). Test limit 10⁻⁶. |
| Constant torque 10⁻⁴ N m, 100 s: expected ω_x | 0.055556 | rad s⁻¹ | τt/I_xx, I_xx = 0.180 [config] | Measured 0.055556, error < 10⁻¹². |
| Rod torque, 1.6 A m² +X in 30 µT +Z | (0, −4.8 × 10⁻⁵, 0) | N m | m × B | Magnitude closed form 4.8 × 10⁻⁵. |
| Gravity gradient 45° off nadir, isolated, r = 6828.1 km | 2.2537 × 10⁻⁷ | N m | (3μ/r³)(I_xx − I_zz) sinθ cosθ; test stub 450 km | Full-tensor vector form gives the same to rounding (I_xz cos2θ = 0 at 45°). Model/closed form = 1.0000. |
| Unit-test band for gravity gradient | 6.76 × 10⁻⁸ to 1.127 × 10⁻⁶ | N m | 0.3× to 5× of expected | A factor-2 error (4.51 × 10⁻⁷) lies inside: finding S4-DR-13a. |

## WE13.2 Monte Carlo of FINE_POINT (`ch13_sim_fine_montecarlo.py`, 1350 s run)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Runs, FINE held | 299 of 299 | — | seeds 7000 + k; initial offset U[0,10]° random axis; rates U[±0.2] ° s⁻¹ per axis [ASSUMPTION: dispersion ranges]; NOMINAL 1200 s, FINE 400 s settle, 300 s sampled | — |
| Per-run mean error, median | 0.0100 | ° | true error `att_error` | 3-axis Gaussian σ = 0.007° [config FINE pointing_sigma] has mean magnitude σ√(8/π) = 0.0112° (`ch13_numbers.py`). |
| Per-run maximum: median, 95th percentile, largest | 0.0191, 0.0232, 0.0318 | ° | as above | No run above the 0.05° gate [config activity_types.yaml]. |
| 99 %/95 % bound on the per-run maximum | 0.0318 | ° | zero-failure order statistic, n = 299 | 1 − 0.99²⁹⁹ = 0.950. |

## Sample sizes and statistics (`ch13_numbers.py`)

| Quantity | Value | Check |
|---|---|---|
| Zero-failure n for 95/95, 99/95, 99/99, 99.73/95 | 59, 299, 459, 1109 | 1 − pⁿ = 0.9515, 0.9505, 0.9901, 0.9501. |
| n for 99/95 with one exceedance | 473 | binomial CDF P(X ≤ 1) ≤ 0.05. |
| Clopper–Pearson 95 % upper bound, 0 of 299 | 0.00997 | equals 1 − 0.05^(1/299). |
| FINE ω_n/2π | 0.0127 Hz | 0.080 rad s⁻¹ [config]. 2 Hz control is 157× this; ω_n h = 0.040. |
| Ratio guard / configured bias | 1.79 × 10⁴ | 0.5 ° s⁻¹ / 2.8 × 10⁻⁵ ° s⁻¹. |
| Problem 13.5 chain time | 1.688 ms per 500 ms, 0.34 % CPU | [ASSUMPTION: cycle counts 60k/20k/40k/15k at 80 MHz]. |
| SECULAR detumble 14 → 0.5 ° s⁻¹ | 500 s | 150 ln(28) [EOSAT1-SIM `_tick_secular`]; full model 3439–4322 s (ratio 6.9–8.6). |

## WE13.3 Detumble cross-check (`ch13_cross_check_detumble.py --spread`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Independent RK4 exit, equal split | 4086 (0.72 orbit) | s | k = 5 × 10⁵, m_max 1.6 A m², 14 ° s⁻¹, 513 km, tilted dipole, ideal B-dot | Reproduces NUMBERS H6 (4086 s). |
| Simulator exit, equal split | 3439 (0.61 orbit) | s | seed 20261201, 1 s ticks, orbit stub alt 513 km | −15.8 % vs independent. Config sweep (450 km) 4322 s. |
| True / guard rate at simulator exit | 0.605 / 0.439 | ° s⁻¹ | — | Guard reads bias-corrected estimate: finding S4-DR-13b. |
| Eight random directions: independent | 1440–4904 (mean 3185) | s | directions from rng(13) | Spread factor 3.4. |
| Eight random directions: simulator | 1295–3862 (mean 2847) | s | seeds 500–507 | Ratio sim/independent mean 0.930, range 0.773–1.172. |
| True rate at simulator exit, nine runs | 0.446–0.835 | ° s⁻¹ | — | Up to 67 % above the 0.5 ° s⁻¹ guard; two largest shortfalls coincide with 0.835 and 0.740. |
| Period used for orbit fractions | 5669.3 | s | TLE 15.24 rev/day [config] | NUMBERS H1. |

## WE13.4 Sub-step consistency (`ch13_model_verification.py`)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Final att_error, dt = 1 s / 60 s, 3600 s NOMINAL | 0.0949 / 0.0972 | ° | Test limits 0.12 / 0.2. |
| Final attitude difference | 0.0188 | ° | Test limit 0.5; of order the steady error. |
| Linear-phase B-dot time constant | 601 | s | NUMBERS H6, I/(ηkB²) at 30 µT. |

## WE13.5 Scripted disposal burn (`ch13_sim_burn.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Burn torque about Y, BOL / EOL | 1.65 / 0.70 | mN m | 0.33 / 0.14 N × 5 mm [config prop.yaml] | Chapter 4 S4-DR-05. |
| NOMINAL, BOL: att_error > 2°; DETUMBLE; peak rate | 3 s; 5 s; 32.23 ° s⁻¹ | — | [ASSUMPTION constant thrust 212 s], seed 505 | No wheel reached its limit. |
| NOMINAL, EOL | 4 s; 11 s; 19.25 ° s⁻¹ | — | — | — |
| FINE_POINT, BOL | 3 s; 5 s; 38.50 ° s⁻¹ | — | — | — |
| Saturated error NOMINAL / FINE | 8.75 / 4.69 | ° | 0.5 ° s⁻¹ × ζ/ω_n [config] | `_pd_torque`. |
| Max proportional torque about Y, NOMINAL / FINE | 73.3 / 157.1 | µN m | 2 I_yy ω_n² × θ_max | BOL torque 23× / 11× these. |
| Uncontrolled acceleration; time to 2 ° s⁻¹ | 0.630 ° s⁻²; 3.2 s | — | τ/I_yy | Matches observed emergency at 5 s within a tick. |

Final finding IDs: S4-DR-13a → S4-DR-22, 13b → 23, 13c → 24, 13d (WE13.5) → 25 (Appendix F).

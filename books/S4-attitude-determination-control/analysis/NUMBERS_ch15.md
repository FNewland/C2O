# S4 Chapter 15 — number log

Scripts run 2026-12-01; logs in `analysis/out/ch15_*.log`. Simulator runs through `analysis/ch13_sim_harness.py` (unmodified EOSAT-1 AOCS model as a library, fixed seeds).

## WE15.1 Commissioning order (`ch15_commissioning_order.py`)

| Quantity | Value | Check |
|---|---|---|
| Card chain | LEOP-001 → -002 → -004 → -007 → -005 → -006 → -003 → COM-001 → -002 → -004 → -003 → -005 → -006 … -012 → -011 → -013 | Read from `NEXT:` pointers; LEOP-003 → COM-001 from `procedure_index.yaml`. |
| Dependency edges violated | 0 of 10 | Topological order. |
| Manual §8 steps with no card | 2 (step 2 magnetometer calibration, step 8 rod sign check) | S4-DR-15b. |
| Manual step pairs flown in opposite order | 12 | Ruling Q16; S4-DR-15a. |
| Pre-Q16 statements found | 3 (manual §7 note 2; aocs.yaml calibration comment; LEOP-005 purpose) + COM-004 Step 8 "5–10 min" | String search in the configuration. |

## WE15.2 Gyro calibration (`ch15_bias_observability.py`, `ch15_gyro_cal.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Filter steady-state bias σ (6″ or 40″ NEA) | 2.305 × 10⁻⁵ / 2.310 × 10⁻⁵ (0.083 ° h⁻¹) | ° s⁻¹ | ARW 0.001 ° s⁻¹ᐟ², GM σ 2.8e-5, τ 1800 s [config]; 1 Hz ST | 400-run Monte Carlo 2.313 × 10⁻⁵ / 2.291 × 10⁻⁵. |
| Slowest error-mode time constant | 921 | s | eigenvalues of (I−KH)F | — |
| Arc-averaged (270 s) bias error | 2.2 × 10⁻⁵ | ° s⁻¹ | Monte Carlo | Correlated-noise estimate 2.30 × 10⁻⁵ (arc < τ_e, no averaging gain). |
| Case A (healthy): compensation |c|, residual before / after | 8.8 × 10⁻⁵; 2.3 × 10⁻⁵ / 8.2 × 10⁻⁵ | ° s⁻¹ | seed 42, NOMINAL 1200 s, 300 s arc | Residual 61× inside 0.005 limit. |
| Case B: per-axis estimate error | +0.06, −0.57, +1.01 | % | 0.01 ° s⁻¹ per axis [ASSUMPTION] | Residual 1.1 × 10⁻⁴ ° s⁻¹. |
| Eclipse coast 600 s, bias state reset: calibrated / uncalibrated | 0.042 / 10.15 | ° | ST off, CSS dark | |b|t = 10.39°; ratio 0.977. Sim test asserts > 20° for 0.05 ° s⁻¹. |
| Coast without reset: calibrated / uncalibrated | 0.035 / 0.078 | ° | — | Filter had learnt the offset. |
| Healthy coast (case A) | 0.102 | ° | — | — |
| Injected/GM ratio | 357 | — | 0.01 / 2.8e-5 | — |
| Arc for half the steady σ | 7368 (2.05 h) | s | T = 8τ_e | Problem 15.2. |

## §15.2.3–15.2.4 In-flight checks (`ch15_inflight_checks.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Rod pulse 60 s, 1.6 A m², 30 µT perpendicular: cluster Δh | 2.88 | mN m s | m × B T [ASSUMPTION: perpendicular field] | Single-wheel equivalent 529 rpm. |
| Per-wheel change | ±1.176 mN m s = ±216 rpm | — | pinv of simulator A | Patterns X(+,+,−,−), Y(−,+,+,−), Z(−,−,+,+). |
| Relative alignment white noise, 60 / 3600 / 21600 fixes | (1.10, 3.77, 6.35) / (0.14, 0.49, 0.82) / (0.06, 0.20, 0.34) | arcsec | NEA 6″/40″, ST2 canted 45° about X | 1/√N. |
| LF part, 1 / 4 / 16 orbits | 4.24 / 2.12 / 1.06 | arcsec | √2 × 3″ [config] | 1/√k. |
| Orbits for 1.5″ | 8 | — | — | `ch15_numbers.py`. |

## §15.3 Momentum and trending (`ch15_numbers.py`, `ch15_wheel_trend.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Orbits to 70 % of 59.9 mN m s | 11.4 | orbits | 3.67 mN m s/orbit (H4) | Per-wheel trigger 5.1 orbits (Chapter 6, S4-DR-61). |
| Dump duration as fraction of orbit | 26.5–50.8 | % | 25–48 min [config aocs.yaml], 94.49 min | — |
| Planner / mode power ratio | 5 | — | 30 W planner, 6 W DESAT [config] | S4-DR-15c. |
| Dumps in two weeks, body envelope / per-wheel | 18.7 (19) / 42 | — | 213.4 orbits | — |
| Baseline RW current at 1200 rpm | 0.0832 | A | sim current law | Hand calculation identical. |
| Level threshold, alarm day | 0.0910 A, day 15 (d = 0.025) | — | ref days 0–9, mean + 5σ; scatter 0.002 A [ASSUMPTION]; d linear 0 → 0.15 days 10–40 [ASSUMPTION] | Slope rule day 16 (d = 0.030). |
| Day-40 current rise, temperature | 0.045 A (54 %), 32.6 °C | — | — | d for 60 °C at 1200 rpm: 0.91. |
| Friction at 1200 rpm, healthy / day 40 | 3.26 / 6.26 | µN m | — | — |
| NOMINAL pointing offset, day 15 / day 40 / d = 0.5 (RW3) | 0.088 / 0.531 / 1.770 | ° | Kp⁻¹τ, Kp = 2Iω_n², ω_n 0.040 | Chapter 6 WE6.4 (RW1, d = 0.5): 1.78° predicted, 1.748° simulated. |
| d for 1° yellow offset | 0.283 | — | — | — |
| Day d reaches 0.91; days after alarm | 192; 177 | — | 0.005 per day | Problem 15.8. |

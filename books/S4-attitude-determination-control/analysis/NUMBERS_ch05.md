# S4 Chapter 5 — Number log (Attitude sensors)

Script: `analysis/ch05_sensors.py` (helpers in `analysis/ch05_env.py`), run 2026-12-01, Python 3, numpy 2.5.3, scipy 1.18.1; seeded `default_rng(505)`. Output: `analysis/out/ch05.txt`, `analysis/out/ch05.json`. Figures: `figures/scripts/fig_S4_05_{1..4}_*.py`.

Inputs are **[config]** (sim/configs/eosat1), **[datasheet]** (SOURCES.md key), **[calculated]** or **[ASSUMPTION]**.

## Orbit model check (`ch05_env.py`)

| Quantity | Value | Inputs | Independent check |
|---|---|---|---|
| β over a year | −31.17 to −20.75° (days 344 and 94) | circular orbit, TLE RAAN advanced at 0.9856°/day, low-precision Sun [config orbit.yaml] | O1 NUMBER_LOG −31.2 to −20.8° (sim/tools/power_budget.py, independent code) |
| Eclipse fraction, first orbit | 0.354 | cylindrical shadow | O1: 0.351–0.372 |
| \|B\| over a day | 24.7–49.5 µT | smo_common tilted dipole | dipole bounds B₀(R/r)³ and 2B₀(R/r)³ (H5) |

## WE5.3 Star-tracker blinding (text Worked Example 5.3, Table 5.2, Fig 5.2; Fig 5.3 shows the tracker error terms)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| ST1 blinded, 45°, β −20.8° | 22.7 % (21.5 min) | ST1 +Z [config geometry.yaml]; 45° [MDA-NST, E4] | closed form (1/π)acos(cos ε/cos β) = 22.7 % |
| ST1 blinded, 45°, β −31.2° | 19.0 % (18.0 min) | as above | closed form 19.0 % |
| ST1 / ST2 blinded, 15° | 0.0 % | 15° [config] | \|β\| > 15° so closed form gives 0 |
| ST1 min Sun angle | 20.8°, 31.2° | | equals \|β\| (geometry) |
| ST2 min Sun angle | 65.8°, 76.2° | ST2 (0, .707, .707) [config] | 45° + \|β\| |
| Earth angular radius | 67.8° | asin(R_E/r) | H7 |
| ST2 limb clearance | 67.2° | 180 − 45 − 67.8 | H7 |

## WE5.4 Gyro Allan deviation (Worked Example 5.4, Fig 5.4)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Configured ARW | 0.060 °/√h | 0.001 °/√s [config] | ×60 |
| Simulator effective ARW at 1 Hz | 0.0015 °/√s (1.50×) | ARW/√dt + noise_dps 0.0005 [config; aocs_basic._gyro_measurement] | read back from synthetic data 0.00150 |
| ARW read from synthetic configured record | 0.00100 °/√s (+0.1 %) | 400 000 s at 1 Hz | input value (check < 5 %) |
| GM Allan peak | 0.617 σ at 1.91 τ | analytic formula | synthetic data: 0.086 vs analytic 0.089 °/h near the peak |
| GM peak, configured | 0.062 °/h at 3434 s | σ 0.101 °/h, τ 1800 s [config] | |
| Equivalent B (peak/0.664) | 0.094 °/h | | E5 states 0.1 °/h |
| ARW term at the GM peak | 0.061 °/h | 0.001/√3434 | |
| Datasheet floor | 0.531 °/h | 0.664 × 0.8 °/h [EPSON-G370] | synthetic 5-term flicker 0.548 °/h (+3.2 %) |
| ARW meets floor (datasheet) | 46 s | (N/0.664B)² | |
| B ratio datasheet/configured | 8.5 | | E5 "about 8×" |
| Allan dev. at 1000 s, datasheet / configured | 0.543 / 0.124 °/h | | |
| Allan dev. at 10 000 s | 0.532 / 0.063 °/h | | |
| RRW equivalent of configured GM | 9.333 × 10⁻⁷ °/s/√s | σ√(2/τ) | dimensional |

## WE5.2 Coarse sun sensor (Worked Example 5.2, Fig 5.1)

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Median / RMS / 95 % / 99.73 % error | 1.57 / 1.93 / 3.38 / 4.96° | 0.02 head noise clipped at 0 [config aocs_basic._tick_css]; 200 000 directions | analytic per-axis √2·0.02 = 1.62° ignoring clipping |
| Per-axis RMS | 1.36° | RMS/√2 | filter assumes 2° |
| Sun on face normal / cube diagonal | 1.35 / 1.91° RMS | | |
| Dark-head mean reading | 0.0080 | 0.02/√(2π) | half-normal mean |
| Sky with < 2 heads lit (3σ) | 0.69 % | | |
| Sky with 3 heads lit | 82.7 % | | |

## WE5.1 Magnetometer calibration (Worked Example 5.1, Table 5.1)

Injected bias (300, −200, 150) nT **[ASSUMPTION]**; noise 50 nT [config AOCSState.mag_noise]; 10 s sampling.

| Arc | Estimate (nT) | 1σ (nT) | Max error/σ |
|---|---|---|---|
| 1 orbit nadir | 301, −236, 148 | 4, 65, 3 | 0.89 |
| 1 day nadir | 300, −206, 151 | 1, 4, 1 | 1.59 |
| 1 orbit tumble 1 °/s | 300, −200, 148 | 4, 4, 4 | 0.49 |
| Body-field RMS (nadir orbit) X/Y/Z | 17 523 / 1 103 / 34 851 nT | | explains Y observability |

Check: all estimates within 3σ of the injected bias (covariance honest).

## Other numbers in the text

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Residual dipole field at 0.3 m, axial | 83 nT | 0.0112 A m² [config] | 2×10⁻⁷ m/r³ |
| Rod field at 0.3 m, axial | 11.9 µT | 1.6 A m² [config] | same formula |
| Albedo/direct, subsolar | 0.257 (14.4°) | albedo 0.30 [ASSUMPTION], F = (R/r)² = 0.857 | |
| Albedo/direct, terminator (P5.5) | 0.064 (3.7°) | lit share 0.25 [ASSUMPTION] | |
| Tempco shift, 30 K | 0.216 °/h; 3.5× GM peak; 0.41× datasheet floor | 2×10⁻⁶ °/s/K [config] | |
| Tumble / gyro range | 3.5 % | 14 / 400 °/s [config] | |
| Nadir error for 10 m | 0.30″ | 10/6891 km | |
| Along-track per ms | 7.61 m | v = 7605 m/s (H1) | |
| Field direction for 10 km | ≤ 0.125° | 1.5 δr/r | dipole gradient bound |
| P5.1 conversions | 60″, 34.6″, 42.4″ | 0.05°/3, /√3, /√2 | |
| P5.2 boom | 0.342 m axial, 0.271 m equatorial | 0.01 A m², 50 nT | |
| P5.3 13:30 LTAN β | +17.5 to +28.7°; ST1 23.4 % / 20.2 %; ST2 29.8 % (min Sun 16.3°) | RAAN +52.5° | closed form for ST1; orbit model for ST2 |
| P5.7 field-direction noise | 0.058–0.116°; RSS 1.37° with 1.36° CSS | 50 nT / 49.5–24.7 µT | |

# S4 Chapter 14 — number log

Scripts run 2026-12-01: `analysis/ch14_helmholtz.py` (log `out/ch14_helmholtz.log`) and `analysis/ch14_unit_and_bench.py` (log `out/ch14_unit_and_bench.log`). Inputs **[config]** from `sim/configs/eosat1/` unless marked.

## WE14.1 Helmholtz cage (`ch14_helmholtz.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Square-loop on-axis field, a = 1 m, z = 0.3 m | 7.658171 × 10⁻⁷ | T A⁻¹ | Biot–Savart, 4 segments | Closed form 7.658171 × 10⁻⁷. |
| Circular-loop on-axis, R = 0.5, z = 0.3 | 7.923258 × 10⁻⁷ | T A⁻¹ | 360 segments | Closed form 7.923216 × 10⁻⁷. |
| Circular Helmholtz centre, R = 0.5 | 1.798371 × 10⁻⁶ | T A⁻¹ | — | (4/5)^1.5 μ0/R = 1.798353 × 10⁻⁶. |
| Square side for ±1 % over 6U box, worst orientation | 1.104 | m | box 0.100 × 0.226 × 0.366 m [config geometry.yaml]; spacing 0.5445a; 7³ grid | — |
| Circular radius for ±1 % | 0.586 | m | spacing R | Perimeter 3.68 m vs square 4.41 m. |
| Build size, spacing, non-uniformity | 1.15, 0.626, 0.84 % | m, m, — | rounded up to 0.05 m | On-axis 0.1 % / 1 % contours 0.109 / 0.197 m, ratio 0.55 vs 10^−0.25 = 0.56 (fourth-order limiting case). |
| Centre field per ampere-turn | 1.416 | µT (A turn)⁻¹ | a = 1.15 m | — |
| Ampere-turns for 120 µT | 84.7 | A turn | 60 µT range [config manual §2.1.1] + 60 µT [ASSUMPTION local field] | 1.69 A with 50 turns [ASSUMPTION]. |
| Field-vector rate for 2 ° s⁻¹ tumble | 1.75 | µT s⁻¹ | ω|B|, |B| = 50 µT [ASSUMPTION] | Orbital 2n|B| = 0.110 µT s⁻¹ (n NUMBERS H1). |

## WE14.2 Residual dipole (`ch14_unit_and_bench.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Dipole field at 1 m, axial / equatorial | 2.236 / 1.118 | nT | |m| = 0.0112 A m² [config] | Dimensions T. |
| At 2 m | 0.280 / 0.140 | nT | — | r⁻³ scaling (÷8). |
| Distance where axial field = 50 nT | 0.355 | m | 50 nT noise [config manual] | — |
| |m|B_pole | 5.534 × 10⁻⁷ | N m | 49.5 µT | Equals NUMBERS H3. |

## WE14.3 Air bearing (`ch14_unit_and_bench.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| CoM offset for 2 mN m | 17 | µm | m = 12.0 kg [config], g0 | — |
| CoM offset for 0.648 µN m | 0.005506 (5.5 nm) | µm | NUMBERS H3 RSS | — |
| CoM offset for 1 µN m | 0.008498 (8.50 nm) | µm | Problem 14.2 | — |
| 1 µm: torque, fill time, period | 0.1177 mN m, 509 s, 224.3 s | — | envelope 59.9 mN m s (H4), I_yy 0.150 | — |
| 10 µm | 1.1768 mN m, 51 s, 70.9 s | — | — | Numerical pendulum 70.9 s. |
| 100 µm | 11.768 mN m, 5 s, 22.4 s | — | — | — |

## Unit tests (`ch14_unit_and_bench.py`)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Run-down from 5500 rpm, healthy / d = 0.1 | 7050 / 4638 | s | I_w 5.2e-5, c_c 2e-6, c_v 1e-8 [config]; coulomb ×(1+10d) [EOSAT1-SIM] | Numerical integration identical. |
| Run-down from 1200 rpm, healthy / d = 0.1 | 2535 / 1421 | s | — | Numerical identical. |
| Viscous time constant I_w/c_v | 5200 | s | — | — |
| Spin-up 0 → 2000 rpm at 2 mN m | 5.45 | s | — | — |
| Torque for +2000 rpm in 60 s | 0.182 | mN m | COM-004 window | — |
| Friction at 4000 rpm | 6.189 µN m, 2.592 mW | — | — | — |
| Rod axial field at 0.5 / 1.0 m | 2.560 / 0.320 | µT | 1.6 A m² [config] | — |
| Allan minimum of GM bias | 3402 | s | 1.89 τ_c, τ_c 1800 s [config] | Standard GM result. |
| Record for ±25 % / ±10 % | 8.5 / 48.2 | h | K = 1 + 1/(2ε²) = 9 / 51 | — |
| Thermal bias, 10 K / 30 K | 2.0 × 10⁻⁵ / 6.0 × 10⁻⁵ ° s⁻¹ (0.072 / 0.216 ° h⁻¹) | — | tempco 2e-6 [config] | 30 K shift = 2.1 × GM σ. |

## Polarity (`ch14_unit_and_bench.py`)

| Quantity | Value | Check |
|---|---|---|
| Wheel axes a1…a4 | (±0.6124, ±0.6124, 0.5) per pyramid azimuth | cos30 cos45 = 0.6124, sin30 = 0.5. |
| RW1 positive acceleration reaction | (−0.6124, −0.6124, −0.5) | −a1. |
| Rod torques at 30 µT | X rod in +Z: −Y; Y rod in +Z: +X; Z rod in +X: +Y; each 4.8 × 10⁻⁵ N m | Simulator `_mtq_dipole_torque` returns the same (WE13.1). |

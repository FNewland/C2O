# NUMBERS — Chapter 6, Thermal mathematical models

Run 2026-12-01. Scripts: `analysis/ch06_network.py` (→ `ch06_network.json`; about 45 s, drives the simulator's
`thermal_network.py` for the second route), `analysis/ch06_stiffness.py`, `analysis/ch06_slab_benchmark.py`,
`analysis/ch06_problems.py`. WE6.1 values are NUMBERS.md H4 (`00_baseline_check.py`).

## Network model inputs (WE6.3)

| ID | Quantity | Value | Source |
|---|---|---|---|
| N1 | nodes / conductors / radiative couplings / surfaces | 16 / 18 / 7 / 10 | [Cfg] `tcs.yaml network` |
| N2 | β, environment | −30.44°; nominal 1361/0.30/237, hot 1414/0.35/261 | `network_summary.json` beta; [Cfg] / X4 |
| N3 | node loads nominal: obc 3, structure 3, ttc 5.75 (1.5 + 0.85 × 5), aocs 9, payload 2.4 | 23.15 W | [Cfg] `eps.yaml`, dissipation map; [ASSUMPTION: TX on at 5 W, inferred from engine P_int and ttc node rise] |
| N4 | hot loads: + payload 5.5, + cooler 15 on structure | 41.25 W | as N3 |
| N5 | engine P_int nominal / hot | 23.65 / 41.64 W | [Sim] |
| N6 | time step implicit Euler | 7.87 s (720/orbit) | — |

## Results

| ID | Quantity | Value | Check |
|---|---|---|---|
| R1 | orbits to periodic steady state (1e-3 K), nominal / hot | 9 / 10 | slowest eigenvalue: factor 0.497 per orbit |
| R2 | energy closure last orbit | 2.3e-9 J on 1.68 MJ | round-off |
| R3 | Newton iterations, steady state | 5 (to 1e-9 K) | — |
| R4 | Radau vs implicit Euler, max difference | 0.19 K (wing) | second integrator |
| R5 | vs simulator solver, identical inputs: worst node | 0.26 K (wings); body ≤ 0.07 K; battery duty 9.2 % both | target 0.5 K met |
| R6 | vs engine, nominal: mean differences | +0.34…+0.89 K body; aocs +1.58; battery −0.67; wing +1.73 | load allocation |
| R7 | vs engine, hot: mean differences | within ±0.6 K except aocs +0.82, battery −3.67, wing +1.24 | battery heat absent |
| R8 | battery heat implied by hot residual | 1.1 W (3.67 K × 0.30 W/K) | — |
| R9 | aocs rise above structure book / engine | 9.0 / 8.2 K → 0.8 W | G 1.0 W/K |
| R10 | Table 6.1 values | as printed (rounded from `ch06_network.json`) | — |
| R11 | steady orbit-average minus periodic mean | bus 0.3–0.9 K; wings 5.6 K | T⁴ nonlinearity (sign check: positive) |
| R12 | q_abs (after extraction) / extraction, nominal | 272.1 / 50.1 W | — |
| R13 | panel swings nominal: my 25.9, py 12.8, structure 13.8 K; OBC, AOCS above structure 4.6, 9.0 K | — | Fig 6.4 |

## Stiffness (WE6.2, `ch06_stiffness.py`, T_ref 288.15 K)

| ID | Quantity | Value | Check |
|---|---|---|---|
| S1 | τ_min (panel_mz) book / simulator definition | 80.9 / 80.1 s | — |
| S2 | simulator Δt (0.4 τ_min), cap | 32.1 s, capped 20 s | `tcs.yaml integration` |
| S3 | λ_max; exact explicit limit 2/λ_max | 0.01374 s⁻¹; 146 s | all eigenvalues real ✓ |
| S4 | Gershgorin bound | 83.7 s | ≤ S3 ✓ |
| S5 | λ_min; slowest time constant | 1.234e-4 s⁻¹; 8101 s | — |
| S6 | fastest mode | 72.8 s | < τ_min, island coupling |
| S7 | stiffness ratio; τ_max/τ_min | 111; 30.5 | — |
| S8 | steps/orbit: explicit sim rule / exact / implicit 60 s | 284 / 39 / 95 | — |
| S9 | two-node (panel_pz + structure): G (incl. rad), h1, Δt_crit, τ1 | 0.654 W/K, 0.106 W/K, 276 s, 142 s | single node 2τ recovered |
| S10 | single-node check τ 100 s → 200 s | 200 s | eigen formula |

## Slab benchmark (`ch06_slab_benchmark.py`)

| ID | Quantity | Value | Check |
|---|---|---|---|
| L1 | max error node 1, k = 1, 2, 4, 10 | 0.120, 0.034, 0.0091, 0.0015 | — |
| L2 | fitted order | −1.99 | second order expected |
| L3 | nodes for 1 % | 4 | — |
| L4 | k = 1 vs exp(−2 Fo) | 0 (machine) | closed form |
| L5 | time for Fo = 1: 10 mm Al; 1.6 mm FR-4 | 1.55 s; 8.7 s | [ASSUMPTION FR-4 k 0.6, ρ 1850, cp 1100] |

## Problems (`ch06_problems.py`)

| ID | Value |
|---|---|
| P6.1 | 162 s |
| P6.2 | iterates (281.29, 261.29), (270.89, 250.89), (270.21, 250.21), (270.204, 250.204) K; steps 38.7, 10.4, 0.68, 0.0028 K; closed form 270.20 / 250.20 K |
| P6.4 | in 296.0 W, out 291.0 W, imbalance 5.0 W = 1.7 % |
| P6.5 | merged: structure +7.6 [−1.4, +15.2] (base +10.7 [+3.0, +16.8]); OBC +12.2 (+15.3); battery duty 0 %, +5.0…+11.8 °C; px base −5.8…+22.0 |
| P6.6 | cooler on: structure +23.5 (+12.8 K, 0.85 K/W), OBC +28.0, battery +16.5 °C, duty 0 %; engine +23.1 |
| P6.7 | 284 vs 95 steps; error vs 1 s reference 0.34 K explicit, 1.13 K implicit 60 s; run-time ratio machine dependent (7 and 9 in two runs) |

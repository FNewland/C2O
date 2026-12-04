# S4 Chapter 6 — Number log (Reaction wheels and magnetorquers)

Script: `analysis/ch06_actuators.py` (helpers `ch05_env.py`, `ch06_simrun.py`), run 2026-12-01; LP by scipy `linprog` (HiGHS); random directions `default_rng(606)`; simulator runs seeded (`random.Random(63)` slew, `(64)` bearing). Output `analysis/out/ch06.txt`, `.json`. Figures `fig_S4_06_{1..5}_*.py`. Simulator runs use `AOCSBasicModel` configured from `aocs.yaml` with the ECI orbit of `ch05_env.py` (4 April); they are model runs of the program under test.

## WE6.1 envelopes (Table 6.1, Fig 6.3; Fig 6.1 wheel model, Fig 6.2 friction)

Inputs [config aocs.yaml reaction_wheels]: I_w 5.2e-5 kg m², 5500 rpm, 2 mN m, pyramid az 45/135/225/315°, el 30°; bias ±1200 rpm; trigger = most-loaded wheel at 70 % (aocs_basic._h_env_frac).

| Quantity | Value | Check |
|---|---|---|
| h per wheel / bias | 29.95 / 6.53 mN m s | datasheet anchor 30 |
| Envelope X, Y / Z | 73.4 / 59.9 mN m s | closed forms 4h cos e cos45, 4h sin e (identical) |
| Torque envelope X, Y / Z | 4.90 / 4.00 mN m | same closed forms with 2 mN m |
| Worst direction (inscribed) | 46.4 mN m s near (0.62, 0.01, 0.78) | 4000-direction LP search; max found 73.0 (≤ 73.4) |
| Trigger, no bias X, Y / Z | 51.4 / 41.9 mN m s | Z: 0.7 × 59.9 = 41.9 (pinv shares equally along Z) |
| Trigger, with bias X, Y / Z / worst | 35.3 / 28.9 / 18.9 mN m s | Z: 2(0.7h − h_b) = 28.9 |
| Orbits to trigger at 3.67 mN m s/orbit: Z / worst | 7.9 / 5.1 | H4 gives 11.4 for 0.7 × 59.9 |
| Orbits to trigger, aero only (1.30), worst | 14.5 | |
| Null vector check ‖A n‖ | 1.2e-16 | analytic null vector (1,−1,1,−1)/2 |
| Singular values (4 wheels), condition | 1.225, 1.225, 1.000; 1.225 | √(2cos²e), √(4sin²e) |
| P6.1 el 20°: X / Z / worst | 79.6 / 41.0 / 36.4 | closed forms |
| P6.1 el 45°: X / Z / worst | 59.9 / 84.7 / 42.4 | |
| Elevation with X = Z | 35.3° | tan e = cos 45° |

## Three of four (§6.2.4, Table 6.2)

| Quantity | Value | Check |
|---|---|---|
| Condition number, each subset | 2.175 | aocs.yaml note R3 states 2.175 |
| Singular values | 1.225, 1.088, 0.563 | |
| Envelope X, Y, Z / worst | 36.7, 36.7, 29.9 / 23.2 mN m s | half of 4-wheel along axes |
| Torque X, Y, Z | 2.45, 2.45, 2.00 mN m | |

## WE6.3 slew (model run)

| Quantity | Value | Check |
|---|---|---|
| Slew momentum | 1.31 mN m s | 0.150 kg m² × 0.5 °/s [config inertia] |
| Acceleration time at full torque | 0.27 s | 1.31/4.90 |
| Kp, Kd about Y (SLEW) | 1.080e-3 N m/rad, 1.620e-2 N m s/rad | 2Iωn², 2ζIωn with ωn 0.060, ζ 0.90 [config] |
| Completed (mode back to NOMINAL) | 59 s | kinematic 30/0.5 = 60 s |
| Error at completion | 0.094° | test requires < 0.5° |
| Peak wheel torque | 0.064 mN m (3.2 % of limit) | |
| Peak single-wheel Δh | 0.59 mN m s | < 1.31 (shared by four wheels) |
| Peak body rate | 0.590 °/s | 0.5 + orbit rate 0.063 + overshoot |

## WE6.4 bearing (model run, Fig 6.5)

| Quantity | Value | Check |
|---|---|---|
| RW1 current before / after | 0.083 / 0.228 A | current model 0.3 × d adds 0.15 A |
| RW1 temp start / end of orbit; RW2 end | 27.7 / 44.0 °C; 26.2 °C | |
| RW1 speed change | −268 rpm | |
| Attitude error before / peak / settled | 0.023 / 2.022 / 1.748° | analytic PD offset K_p⁻¹τ = 1.78° (axes 0.63, 0.71, 1.51°), 2 % agreement |
| Excess friction | 1.00e-5 N m (9× disturbance sum) | 10 × 0.5 × 2e-6 |

## WE6.2 rods (Table 6.3, Fig 6.4)

Inputs: 1.6 A m² [config]; tilted dipole; nadir; 4 April orbit.

| Quantity | Value | Check |
|---|---|---|
| One rod ⊥ B | 39.6–79.1 µN m | H5: 39.6–79.2 (1.6 × 24.7–49.5 µT) |
| About X: min / mean / B within 20° | 1.6 / 51.9 µN m / 11.3 % | |
| About Y | 39.6 / 75.5 µN m / 0.0 % | field near orbit plane |
| About Z | 1.1 / 26.9 µN m / 39.7 % | inclination > 70° above 53.9° magnetic latitude (tan I = 2 tan λ) |
| Mean / disturbance sum | 24.0 (Z) – 67.4 (Y) | |
| Rod field at 0.3 m | 11.9 µT (0.24–0.48 of Earth field) | |

## Friction, thruster and problems

| Quantity | Value | Inputs / check |
|---|---|---|
| Friction 200 / 1200 / 4000 / 5500 rpm | 2.21 / 3.26 / 6.19 / 7.76 µN m | c + vω [config] |
| Friction power same speeds | 0.046 / 0.409 / 2.592 / 4.469 mW | τω |
| Coulomb = viscous | 1910 rpm | c/v |
| Impulse per disposal burn | 70.1 N s | 12.255 kg (mass at start of disposal, as Chapter 4) × 5.72 m/s [config prop.yaml]; review 2026-12-03 replaced 12.40 kg (70.9 N s) |
| Thrust torque per mm, BOL / EOL | 330 / 140 µN m | 0.33 / 0.14 N [config] |
| Max offset: full Y env. / full Z env. / trigger Z / trigger Y | 1.05 / 0.85 / 0.41 / 0.50 mm | H/J; torque about Y in the simulator, so the Y values govern (review 2026-12-03) |
| Best rod torque / EOL thrust torque at 1 mm | 0.57 | |
| P6.3 spin-up | 3.27 s; axis inertia 0.1390 kg m²; 2.69 °/s | aᵀIa |
| P6.5 rod dipole | 0.235 A m² | 0.02/(30 µT × P/2) |
| P6.6 jitter (U_s = 1e-7 kg m **[ASSUMPTION]**) | 20 Hz; 1.579e-3 N; 1.579e-4 N m; 0.0138″; 8.33e-9 m | rigid body |
| P6.7 seizure at 5000 rpm | 27.23 mN m s; 11.22 °/s; 27.23 on one wheel | |
| P6.8 RWp015/050/100 [MDA-RW] | Z env. 30.0/100.0/200.0; orbits 5.7/19.1/38.1; 0.52/0.96/1.32 kg | configured 0.74 kg (185 g anchor) |

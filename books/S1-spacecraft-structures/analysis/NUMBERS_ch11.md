# NUMBERS_ch11 — Mechanisms and deployables

Every computed number in `chapters/11_mechanisms_deployables.md`. Run on 2026-12-01. Rerun (from `analysis/`, after
the ch09 scripts): `python3 ch11_spring_sizing.py; python3 ch11_deploy_dynamics.py; python3 ch11_burnwire.py;
python3 ch11_tipoff.py; python3 ch11_wing_loss.py; python3 ch11_deploy_tm.py; python3 ch11_problems.py`.
`ch11_wing_loss.py` and `ch11_deploy_tm.py` run the repository's `sim/tools/power_budget.py` and the production
`EPSBasicModel` on temporary copies of the configuration; nothing in `sim/` is modified.

## WE 11.1 springs (ch11_spring_sizing.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.1 | Friction per hinge line F_R | 3.0 | mN·m | A, C | 2 × 0.2 × 5 N × 1.5 mm | Arithmetic |
| M11.2 | Harness H_A root / fold | 5.0 / 3.0 | mN·m | A | | — |
| M11.3 | Adhesion H_D (first 5°) | 2.0 | mN·m | A | | — |
| M11.4 | Latch plunger S (last 5°) | 8.0 | mN·m | A | | — |
| M11.5 | T_D at 14 °/s tumble | 1.07 | mN·m | C | 0.535 kg, r = 0.322 m, arm 0.1045 m | m ω² r d by hand |
| M11.6 | T_min root: start / end | 61.3 / 68.5 | mN·m | C | ECSS-E-ST-33-01 4.7.5.3.1d, Table 4-2 | 2(1.2·8 + 3·3 + 3·5) + 1.25·1.07 = 68.5 |
| M11.7 | T_min fold: start / end | 49.3 / 56.5 | mN·m | C | | Same formula with H_A 3 |
| M11.8 | Unfactored resistance at end: root / fold | 17.1 / 15.1 | mN·m | C | | Sum |
| M11.9 | Spring rate per spring root / fold | 47.1 / 23.6 | mN·m/rad | C | E d⁴/(64 D N): 1.0 mm, 8 mm, N 8 / 16; E 193 GPa [A] | — |
| M11.10 | Spring torque, two springs, root start / end | 230.3 / 82.2 | mN·m | C | preload 50° | 2 × 47.1 × 0.873 = 82.2 |
| M11.11 | Same fold | 213.8 / 65.8 | mN·m | C | preload 80° | — |
| M11.12 | Motorisation margin root / fold (at end) | +0.20 / +0.16 | — | C | | — |
| M11.13 | Spring / unfactored resistance at end | 4.82 / 4.36 | — | C | | — |
| M11.14 | Inner-fibre factor K_i (C = 8) | 1.10 | — | C | (4C² − C − 1)/(4C(C − 1)) | — |
| M11.15 | Wire stress root / fold vs allowable | 1293 / 1201 vs 1425 MPa | MPa | C, A (UTS 1900, 75 %) | 32 T K_i/(π d³) | — |
| M11.16 | MoS stress root / fold | +0.10 / +0.19 | — | C | | — |
| M11.17 | T_min end with measured factors root / fold | 42.9 / 36.9 | mN·m | C | Table 4-2 measured | — |
| M11.18 | Margin root with measured factors | +0.92 | — | C | 82.2/42.9 − 1 | — |

## WE 11.3 dynamics (ch11_deploy_dynamics.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.19 | Fold latch time (friction / none) | 0.464 / 0.457 | s | C | travel 90°/180° [A] | — |
| M11.20 | Deployed (root latch) time | 0.688 / 0.672 | s | C | | — |
| M11.21 | Fold relative speed at latch | 25.6 / 26.2 | rad/s | C | | — |
| M11.22 | Root speed at latch | 1.75 / 1.80 | rad/s | C | | — |
| M11.23 | Energy absorbed fold latch | 0.558 / 0.584 | J | C | momentum rules | — |
| M11.24 | Energy absorbed root latch | 0.095 / 0.101 | J | C | | — |
| M11.25 | Fold latch at k_L 5 N·m/rad: peak torque; overtravel | 2.36 N·m; 27.1° (27.7° no friction) | — | C | Ch. 8 latched stiffness | √(2ΔE k), √(2ΔE/k) |
| M11.26 | Fold latch at k_L 50 N·m/rad | 7.47 N·m; 8.6° | — | C, A | | — |
| M11.27 | Root latch at 5 N·m/rad | 0.98 N·m; 11.2° | — | C | | — |
| M11.28 | Spring work, both lines | 0.685 | J | C | | — |
| M11.29 | Friction + harness work | 0.031 | J | C | (3 + 5)·π/2 + (3 + 3)·π mN·m·rad | — |
| M11.30 | Energy absorbed at latches | 0.653 | J | C | | Balance residual 1.2e-6 J |
| M11.31 | Single-body closed form: time to 90°; speed | 0.4902 s; 5.613 rad/s | — | C | 2 m L²/3, root springs | Integrator to 10 digits |
| M11.32 | Fold/root latch energy ratio | 5.9 | — | C | 0.558/0.095 | — |
| M11.33 | Configured deploy time | 30 | s | — | `eps.yaml` | — |
| M11.34 | Latch force at 5 mm (5 / 50 N·m/rad) | 472 / 1494 | N | C | T/r | — |

## WE 11.2 hold-down and burn wire (ch11_burnwire.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.35 | QS share per point | 14.9 | N | C | 1.07 × 17 × g0 / 12 | Arithmetic |
| M11.36 | Random 3σ per point, two panels (Q 10 / Q 25) | 57.7 / 91.5 | N | C | 2 × R9.19 / R9.20 | — |
| M11.37 | Required clamp per snubber (Q 10 / Q 25) | 103.9 / 164.6 | N | C, A (factors 1.5 × 1.2) | | — |
| M11.37b | Total clamp, 10 laced points | 1039 | N | C | | — |
| M11.38 | Line MoS on 450 N break with factor 2 (Q 10 / Q 25) | +1.17 / +0.37 | — | C, A | | — |
| M11.39 | Wire R(20 °C); power at 1.5 A; mass | 0.224 Ω; 0.504 W; 4.12e-6 kg | — | C, A | Ni80Cr20 0.25 mm × 10 mm | ρL/A |
| M11.39b | Lumped heating rate at 20 °C; time to 250 °C | 272 K/s; 0.85 s | — | C | | 230/272 |
| M11.39c | 1-D model time to 250 °C at 1.0 / 1.5 / 2.0 A | 2.25 / 0.87 / 0.48 | s | C | | Lumped 0.85 s at 1.5 A (2 % shorter, no conduction) |
| M11.39d | Steady conduction-only mid temperature at 1.5 A | 1156 | °C | C | q L²/(8k) | — |
| M11.39e | Thermal diffusion time over 5 mm | 8.4 | s | C | L²/α | — |
| M11.39f | Unregulated current at 24.0 / 28.8 / 33.6 V | 107 / 129 / 150 | A | C | `eps.yaml` | V/R |
| M11.39g | Linear regulator dissipation at 28.8 V | 42.7 | W | C | (V − IR) I | — |
| M11.39h | Energy per firing to cut, 1.5 A | 0.44 | J | C | I²R t | — |
| M11.39i | Protrusion allowance (EXOpod Nova Table 1): X / Y; stack 10 mm uses | 39.5 / 25.0 mm; 40 % of 25.0 | — | — | SOURCES_ch11 | — |

## WE 11.4 telemetry and power (ch11_deploy_tm.py, ch11_wing_loss.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.40 | Nominal, sunlit at t = 1390 s: wing currents; generation (BOL) | 0.947 / 0.944 A; 80.3 W | — | C | production EPS model | Symmetric |
| M11.41 | Failed −Y: currents; generation; status | 0.966 / 0.000 A; 45.9 W; 3 | — | C | solar_panel_loss face my | — |
| M11.42 | Both wings, nominal, worst β (EOL): gen / load / margin / ratio | 45.1 / 22.9 / +22.2 W / 1.97 | — | C | `power_budget.py` | Matches tool's own report |
| M11.43 | Both, imaging | 45.1 / 26.5 / +18.6 / 1.70 | — | C | | — |
| M11.44 | One wing, nominal | 27.7 / 22.9 / +4.8 / 1.21 | — | C | | — |
| M11.45 | One wing, imaging | 27.7 / 26.5 / +1.2 / 1.05 | — | C | | — |
| M11.46 | No wings, nominal: gen / load / margin / ratio / sheds | 10.3 / 15.7 / −5.5 / 0.65 / 13 | — | C | | SoC 0 |
| M11.47 | Generation lost with one wing | 17.4 W (39 %) | — | C | | Cell areas: wing 0.120, body 0.198 m² (`geometry.yaml`) |
| M11.48–55 | Max-eclipse epoch values (day 95): both 47.0/22.9; one 28.4/23.0 (ratio 1.24); none 9.9/15.6 | — | W | C | | — |

## WE 11.5 tip-off (ch11_tipoff.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.56 | H at 10 °/s about X / Y / Z | 0.0314 / 0.0262 / 0.0105 | N·m·s | C | `aocs.yaml` inertia | — |
| M11.57 | Lower bound H/(m B), 10 °/s, X | 654 | s | C | 1.6 A·m², 30 μT | — |
| M11.58 | Same at 14 °/s | 916 | s | C | | < 4322 s configured |
| M11.59 | Effective τ from configured sweep | 1297 | s | C | 4322/ln(28) | — |
| M11.60 | Detumble from 10 °/s; orbits | 3886 s; 0.68 | — | C | T_orb 5693 s | 4322 s = 0.76 orbit matches `aocs.yaml` comment |
| M11.61 | Saving vs 14 °/s | 436 | s | C | | — |
| M11.62 | Idealised τ; time from 10 °/s | 400 s; 1198 s | — | C | I/(k B²) | `aocs.yaml` comment 400 s |

## Problems (ch11_problems.py)

| # | Answer | Check |
|---|---|---|
| P11.1 | 42.9 mN·m; margin +0.92 | M11.17–18 |
| P11.2 | I 0.0156 kg·m²; net 1.96 mN·m; spring 9.96 mN·m vs 68.5 | θ = ½ (T/I) t² |
| P11.3 | 207 N (Q 10); 329 N (Q 25) | 2 × M11.37 |
| P11.5 | 0.558 J; 2.36 N·m; 472 N | M11.25, M11.34 |
| P11.7 | 3886 s; 654 s; 436 s | M11.57–61 |
| P11.8 | 0.548 N·m (6.7 × 82.2 mN·m); 2.19 N·m both panels | m g L/2 |

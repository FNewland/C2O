# D4 Chapter 13 — number log

Script: `analysis/ch13_harness.py` (run 2026-12-01, Python 3, PyYAML). Figures: `figures/scripts/fig_d4_13_1_joints.py`, `fig_d4_13_2_crimp.py`, `fig_d4_13_3_trip_coordination.py` (import the script's values).

Labels: [C] calculated, [P] published value, [A] assumption.

## Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Bus range | 24.0 / 28.8 / 33.6 V | `eps.yaml: battery` | config |
| Line powers | obc 6.0, ttc_rx 1.5, ttc_tx 11.0 (HIGH), payload 5.5, fpa_cooler 15.0, htr_bat 8.0, htr_obc 4.0, aocs_wheels 12.0, prop 14.0 W | `eps.yaml`, `simulation.yaml: eps.line_power_w` | config |
| Overcurrent trips | obc 2.0, ttc_rx 0.3, ttc_tx 1.0, payload 2.5, fpa_cooler 1.0, htr_bat 0.5, htr_obc 0.3, aocs_wheels 0.8, prop 0.8 A | `simulation.yaml: eps.overcurrent.thresholds_a` | config |
| Single-wire vacuum current, 200 °C wire | 26 AWG 3.4, 24 AWG 4.7, 22 AWG 6.5 A | MSFC-STD-3012A App. A | [P] |
| Bundle factor | (29 − N)/28 for N < 15; 0.5 for N ≥ 15 | MSFC-STD-3012A App. A note 1 | [P] |
| Wire temperature-rating factors (vacuum) | 150 °C 0.65; 135 °C 0.45 | MSFC-STD-3012A App. A note 3 | [P] |
| Crimp minimum strength | 28 AWG 35, 26 AWG 45, 24 AWG 60, 22 AWG 65, 20 AWG 110, 18 AWG 170, 16 AWG 250 N | ECSS-Q-ST-70-26C Rev.1 Table B-1 (typical, informative) | [P] |
| Crimp requirement | 75 % of intrinsic wire strength | ECSS-Q-ST-70-26C Rev.1 cl. 5.4.3.2 | [P] |
| Load model | `[ASSUMPTION: electronic loads (incl. prop line) constant power at their load-shed level, 24.0 V if never shed; heaters resistive, rated at 28.8 V, worst case at the 34.0 V OV flag; trip ratio at the 28 V reference of the config comment]` — same convention as `ch10_derating.py` | this chapter / Ch 10 | [A] |
| Load-shed levels | payload 28.4, fpa_cooler 27.8, ttc_tx 27.2, aocs_wheels 26.5, prop 26.1 V; OV flag 34.0 V | `simulation.yaml: eps.load_shed.levels_v; bus_protection.ov_v` | config |
| Harness layout | `[ASSUMPTION: one helical bundle, 9 supply/return pairs, N = 18, 24 AWG, 0.5 m one-way run]` | this chapter | [A] |
| Copper resistivity | 1.724e-8 Ω·m (standard annealed copper) | physical constant | [P] |

## Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Worst-case and 28 V line currents | Table 13.4 | A | [C] | Identical to `ch10_derating.py` line table (independent implementation) |
| Worst line current | 0.540 (fpa_cooler at 27.8 V) | A | [C] | 15/27.8 by hand |
| Trip / current at 28 V | 1.37 (prop) to 12.73 (payload); trip / worst 1.27 (prop) to 12.91 (payload) (values of Tables 10.2 and 13.x since the iodine baseline; 1.60 and 1.49 were the former module's) | — | [C] | 2.5/(5.5/28) = 12.73 by hand |
| 24 AWG derated, N = 18, 200 °C | 2.35 | A | [C] | 4.7 × 0.5 |
| 24 AWG derated, N = 18, 150 °C | 1.53 (1.5275) | A | [C] | 4.7 × 0.65 × 0.5 |
| 22 AWG derated, N = 18, 200 / 150 °C | 3.25 / 2.11 | A | [C] | 6.5 × 0.5; × 0.65 |
| 26 AWG derated, N = 18, 200 / 150 °C | 1.70 / 1.11 | A | [C] | 3.4 × 0.5; × 0.65 |
| Worst load / 150 °C rating | 0.35 | — | [C] | 0.540/1.5275 |
| Trips above wire rating | payload (200 °C); obc and payload (150 °C) | — | [C] | 2.5 > 2.35; 2.0 > 1.53 |
| 24 AWG resistance | 78.4 | mΩ/m | [C] | dimensional: ρ/A |
| Cooler loop drop (2 × 0.5 m) | 42 mV; 0.15 % of 27.8 V | mV | [C] | 0.540 × 0.0784 × 1.0 |
| All nine lines on, no shed, at 24.0 V | 3.21 | A | [C] | 77.0 W / 24.0 V |
| 24 AWG intrinsic strength / UTS | ≥ 80 N / ≥ 364 MPa | N, MPa | [C] | in range of high-strength Cu alloys (sanity) |
| 26 AWG intrinsic strength / UTS | 60 N / 400 MPa | N, MPa | [C] | 45/0.75; /0.15 |
| Success run, n = 3, C = 0.90 | R ≥ 0.464 | — | [C] | 0.1^(1/3) |
| Passes for R = 0.99, C = 0.90 | 230 | — | [C] | ln0.1/ln0.99 = 229.1 → 230 |
| P(≥1 defect in 40), q = 1e-3 / 1e-2 | 0.0392 / 0.331 | — | [C] | ≈ nq = 0.04 for small q (limiting case) |
| Bundle factor N = 10; 24 AWG 200 °C | 0.679; 3.19 A | — , A | [C] | 19/28 |
| Battery heater at 34.0 V | 11.15 | W | [C] | 8 × (34.0/28.8)²; equals Ch 10 `htr_P_max_W` |
| DWV rating ≥ 2 × highest application voltage | 68 | V | [C] | 2 × 34.0 V (OV flag) |

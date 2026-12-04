# S1 Chapter 8 — Number log (structural dynamics)

Run: `python3 books/S1-spacecraft-structures/analysis/ch08_dynamics.py` (needs `out/ch05_beams.json` and
`out/ch06_plates.json`; writes `analysis/out/ch08_dynamics.json`). Date run: 2026-12-01. Labels as `NUMBERS.md`.

| # | Quantity | Value | Unit | Label | Script block | Independent check |
|---|---|---|---|---|---|---|
| N8.1 | Transmissibility peak, Q = 5 / 10 / 25; at r | 5.12 / 10.06 / 25.02; 0.9903 / 0.9975 / 0.9996 | — | C | 8A | Numerical peak location equals closed form √(√(1+8ζ²) − 1)/(2ζ) to 7 figures |
| N8.2 | Transmissibility at r = 1, Q = 5 / 10 / 25 | 5.10 / 10.05 / 25.02 | — | C | 8A | √(1 + 4ζ²)/(2ζ) |
| N8.3 | Transmissibility magnitude at r = 2 (Q 10 / 25); at r = 0.8 and 1.2 (Q 10); damped-frequency shift ζ 0.05 | 0.34 / 0.33; 2.72 and 2.21; 0.13 % | — | C | 8A_extra | Formula |
| N8.4 | Inputs: box EI, GA from N5.4–N5.5; 6 elements; wing local f 127.97 Hz (N6.19); imager 300 Hz (E-13); prop module 462.5 Hz (N5.36) | — | — | C, X | 8B | — |
| N8.5 | X model: DOF free / condensed; free mass; support mass; Σ m_eff | 14 / 9; 11.265; 1.135; 11.265 | —, kg | C | 8B | Σ m_eff = free mass (identity); free + support = 12.40 kg |
| N8.6 | X mode 1: f; m_eff; % | 122.5; 3.157; 25.5 | Hz, kg, % | C | 8B | Rayleigh 140.1 ≥ f ≥ Dunkerley 79.7 |
| N8.7 | X mode 2 (wings antiphase): f; m_eff | 128.0; 0.000 | Hz, kg | C | 8B | Equals the wings' local frequency; zero participation by symmetry |
| N8.8 | X mode 3: f; m_eff; % | 268.8; 4.702; 37.9 | Hz, kg, % | C | 8B | — |
| N8.9 | X mode 4: f; m_eff; % | 327.3; 1.887; 15.2 | Hz, kg, % | C | 8B | — |
| N8.10 | X mode 5: f; m_eff; % | 567.4; 0.949; 7.6 | Hz, kg, % | C | 8B | — |
| N8.11 | X cumulative m_eff after modes 1–5 | 10.695 | kg | C | 8B | — |
| N8.12 | Y model: DOF free / condensed; free mass; support mass | 12 / 7; 10.908; 1.492 | —, kg | C | 8B | Σ m_eff = 10.908 |
| N8.13 | Y modes 1–3: f; m_eff | 290.8, 391.6, 649.2; 2.379, 4.411, 3.501 | Hz; kg | C | 8B | Rayleigh 348.2 ≥ f1 ≥ Dunkerley 210.4 |
| N8.14 | X mode 1 box amplitude relative to wings | 0.08 | — | C | 8B | — |
| N8.15 | Modal stiffness mode 1 X; bare box (12.40 kg at 290.5 Hz) | 1.87 × 10⁶; 4.13 × 10⁷ | N/m | C | 8B | m ω² |
| N8.20 | WE 8.2 Dunkerley single-mass frequencies X: wing (each); imager; prop; beam nodes | 125.5; 283.6; 363.4; 612–829 | Hz | C | 8B | f_j = 1/(2π√(F_jj m_j)) |
| N8.21 | WE 8.2 X: Dunkerley; Rayleigh; deviations from eigen | 79.7; 140.1; −35 % / +14 % | Hz | C | 8B | Bracket contains 122.5 Hz |
| N8.22 | WE 8.2 Y: Dunkerley; Rayleigh | 210.4; 348.2 | Hz | C | 8B | Bracket contains 290.8 Hz |
| N8.25 | Sensitivity, E-06 wing (13.98 Hz local): mode 1; m_eff | 13.97; 2.150 | Hz, kg | C | 8B | Below RPUG 40 Hz: confirms S1-DR-22 |
| N8.26 | Adopted wing (127.97 Hz): mode 1; m_eff | 122.5; 3.157 | Hz, kg | C | 8B | = N8.6 |
| N8.27 | Honeycomb wing on 6 points (267.3 Hz): mode 1; m_eff | 209.7; 7.586 | Hz, kg | C | 8B | — |
| N8.30 | WE 8.4 inputs: panel 0.535 kg, 0.209 m; hinge-line stiffness 5 N·m/rad; I0 | —; —; 0.00779 kg·m² | — | A, X | 8E | S1-X8-01 |
| N8.31 | Deployed wing modes | 1.36; 9.04 | Hz | C | 8E | Rigid-wing limit: model 1.4256 Hz = closed form 1.4256 Hz |
| N8.32 | Hinge-line stiffness for 1 Hz | 2.71 | N·m/rad | C | 8E | Bisection; f ∝ √k (5·(1/1.359)² = 2.71) |
| N8.33 | AOCS fastest mode; ratio of wing f1 to it | 0.0127; 107 | Hz; — | C | 8E | `aocs.yaml` FINE_POINT ω_n 0.080 rad/s |
| N8.40 | P8.2: f; m_eff; sum | 27.24, 65.76; 2.914, 0.086; 3.000 | Hz; kg; kg | C | 8F | Sum = total mass |
| N8.41 | P8.3: eigen f1, f2, f3; Dunkerley | 43.59, 212.2, 390.5; 42.44 | Hz | C | 8F | Dunkerley below f1 |
| N8.42 | P8.6 propellant spent: modes 1–5; Σ m_eff | 122.5, 128.0, 271.2, 339.5, 554.5; 10.865 | Hz; kg | C | 8F | Σ drops by 0.400 kg |

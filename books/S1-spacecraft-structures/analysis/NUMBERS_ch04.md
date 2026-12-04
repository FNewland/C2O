# S1 — Number log, Chapter 4 (Factors of safety, margins and the verification logic)

Script: `analysis/ch04_factor_chain.py` (writes `analysis/out/ch04_factor_chain.json`; console output in
`out/ch04_factor_chain.txt`). Run 2026-12-01.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N4.1 | ECSS Phase B multipliers DLL / DYL / DUL on LL | 1.500 / 1.650 / 1.875 | — | C | KQ 1.25, KP 1.0, KM 1.2, FOSY 1.1, FOSU 1.25 (ECSS-E-ST-32-10 Tables 4-1 to 4-3) | Equal NUMBERS H6.1–H6.2 |
| N4.2 | After correlation (KM 1.0) | 1.250 / 1.375 / 1.5625 | — | C | | Equal H6.3 |
| N4.3 | Analysis-only (KM 1.2; FOSY 1.25, FOSU 2.0) | 1.500 / 1.875 / 3.000 | — | C | | Equal H6.4 |
| N4.4 | Imager LL (10 g axial) | 107.9 | N | C | ch01 N1.6 | — |
| N4.5 | Imager DLL / DYL / DUL, Phase B | 161.8 / 178.0 / 202.3 | N | C | N4.1 × N4.4 | DYL and DUL equal ch01 N1.9, N1.10 |
| N4.6 | Imager DUL analysis-only | 323.6 | N | C | 3.0 × 107.9 | — |
| N4.7 | Imager qualification test load KQ × LL | 134.8 | N | C | | Ordering LL < test < DLL < DYL < DUL |
| N4.8 | KQ compounded over three levels (Problem 2) | 1.953 | — | C | 1.25³ | — |
| N4.9 | Per 100 N LL: ECSS B yield/ult/test | 165.0 / 187.5 / 125.0 | N | C | | — |
| N4.10 | ECSS correlated yield/ult | 137.5 / 156.25 | N | C | | — |
| N4.11 | GEVS protoflight yield/ult/test | 125.0 / 140.0 / 125.0 | N | C | GEVS Tables 2.2-2, 2.2-3 | Equal H6.5 |
| N4.12 | NASA-STD-5001B yield/ult/test | 125.0 / 140.0 / 120.0 | N | C | NASA-STD-5001B Table 1 | Equal H6.6 |
| N4.13 | Ratio ECSS B / GEVS at yield, ultimate | 1.32, 1.34 | — | C | | 1.25 × 1.2 × 1.1/1.25 = 1.32 |
| N4.14 | Ratio ECSS correlated / GEVS at yield, ultimate; ECSS test/DYL at Phase B | 1.10, 1.12; 0.76 | — | C | | 125/165 = 0.758 |
| N4.15 | Rail-end force; per end; bearing stress | 1216.0; 304.0; 7.20 | N; N; MPa | C | 12.40 kg, 10 g, 6.5 × 6.5 mm | Equal H6.7 |
| N4.16 | Typical 7075-T7351 σ_y, σ_u | 435, 505 | MPa | A | [ASSUMPTION: typical, E-09 temper; not allowables] | — |
| N4.17 | MoS_y, MoS_u Phase B | 35.6, 36.4 | — | C | N4.1, N4.15, N4.16 | With T6 typical 503 MPa: 41.4 (H6.7 reports 41) |
| N4.18 | MoS correlated | 43.0, 43.9 | — | C | | — |
| N4.19 | MoS analysis-only | 31.2, 22.4 | — | C | | — |
| N4.20 | Limit bearing stress at MoS_y = 0 (Phase B); ratio to actual | 263.6; 36.6 | MPa; — | C | 435/1.65 | Hand |
| N4.21 | GEVS margins on the same rail end | 47.4, 49.1 | — | C | 1.25 / 1.4 | — |
| N4.22 | Frequency margin of the stowed panel vs 40 Hz / 100 Hz; required prediction with u = 0.10 | +19 % / −52 %; 44.4 Hz | — | C | H4.5, E-07 | 40/0.9 = 44.4 |
| N4.23 | CBE sum of nodes | 11.23 | kg | C | `tcs.yaml` | Equals H1.5 |
| N4.24 | Maturity classification | 20 % structure; 10 % body panels, propulsion; 5 % others | — | A | [ASSUMPTION: classification under D1 Table 8.4] | — |
| N4.25 | MEV sum; equipment margin | 12.404; 1.174 | kg | C | | Hand addition of Table 4.4 |
| N4.26 | System margin 5 % (CDR) | 0.620 | kg | C | D1 Table 8.4 | 0.05 × 12.404 |
| N4.27 | Predicted dry / wet mass with margins | 13.024 / 13.424 | kg | C | | 12.404 × 1.05; + 0.400 |
| N4.28 | Margins required above CBE; unallocated share | 1.794; 42.9 % | kg; % | C | | 0.77/1.794 |
| N4.29 | Predicted dry minus configured dry | 1.024 | kg | C | | 13.024 − 12.0 |
| N4.30 | Margin to 6UXL / 6U with margins | 16.1 / 4.1 | % | C | 16.0 / 14.0 kg | (16 − 13.424)/16 |
| N4.31 | E-14 case: predicted wet; margin to 6UXL | 13.600; 15.0 % | kg; % | C | imager 1.26 kg, 5 % maturity | — |
| N4.32 | Structure node maturity margin | 0.640 | kg | C | 0.20 × 3.20 | — |
| N4.33 | Dry allocation in 6UXL | 15.6 | kg | C | 16.0 − 0.400 | — |
| N4.34 | Problem 1: DLL; DYL/DUL test; DYL/DUL analysis-only | 600; 792/900; 900/1440 | N | C | 400 N, KLD 1.2 | Hand |
| N4.35 | Problem 3: ECSS AO 1.875/3.0; GEVS AO 2.0/2.6 | — | — | C | | — |
| N4.36 | Problem 4: required P_cr (on limit / with Phase B DLL) | 1.923 / 2.885 | kN | C | γ = 0.65, FOSU 1.25 | 1.25/0.65; 1.875/0.65 |
| N4.37 | Interaction examples: linear (0.35, 0.40) / quadratic (0.5, 0.6) | 0.33 / 0.28 | — | C | | Hand |

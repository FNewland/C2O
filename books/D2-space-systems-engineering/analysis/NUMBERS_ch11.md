# Numbers for Chapter 11 — Cost, Schedule and Earned Value

Script: `analysis/ch11_cpm.py` (run 2026-12-01, `--json ch11_results.json`); reruns `00_baseline_check.py`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 11.1 | WBS roll-up: 1 / 2.1 / 2.2 / 2.3 / 2.4 / 3 / 4 / 5; total | 123 / 644 / 300 / 76 / 113 / 615 / 47 / 190; 2 108 | kCAD | A/C | X-06 | asserted = H4 total |
| 11.2 | Space segment; share; launch+ground+ops | 1 133; 53.7 %; 852 | kCAD | C | 11.1 | — |
| 11.3 | CPM check network: end; critical path; float C, E | 14; A-B-D-F; 4, 4 | weeks | C | hand network | solved by hand, asserted |
| 11.4 | EOSAT network milestone weeks SRR/PDR/CDR/QR/AR | 10/27/62/106/122 | weeks | C | E11-1 | = X-07 dates |
| 11.5 | Floats E, H, I, P, S | 17, 11, 4, 26, 2 | weeks | C | E11-1 | — |
| 11.6 | Prop ordered at CDR: finish; push on integration | 114; 18 | weeks | C | 62+52; 114−96 | — |
| 11.7 | Required delivery week; schedule margin; % of KO→AR | 130.0; 8.0; 6.6 % | weeks | A/C | delivery 2026-07-06 [A, E11-2] | — |
| 11.8 | R-04 expected draw | 4.6 | weeks | C | 0.35 × 3 months | — |
| 11.9 | Cost of using the full margin | 74.5 | kCAD | C | 1.84 months × 40.5 | — |
| 11.10 | CER per line (structure, EPS, TT&C, OBDH, AOCS, prop, payload) and ratios | 507/1 192/486/546/823/444/2 672; 25.4/10.8/6.9/14.4/4.4/2.2/8.9 | kCAD; — | C | D1 CERs, tcs masses | total 6 672, ratio 7.2 = H4 |
| 11.11 | MC independent P50/P70/P80 (H4) | 2 126/2 209/2 261 | kCAD | C | H4 | moments 2 265 |
| 11.12 | Copula ρ=0: P50/P70/P80, sd | 2 127/2 210/2 262, 158 | kCAD | C | same seed | agrees with H4 to 1 kCAD |
| 11.13 | Copula ρ=0.3: P50/P70/P80, sd; P80−P50; P80/P50 | 2 121/2 261/2 348, 263; 227; 1.107 | kCAD | C | ρ = 0.3 all pairs | analytic sd 265 |
| 11.14 | Independent P70 as percentile of ρ=0.3 run | 63 | % | C | — | — |
| 11.15 | PV/EV/AC; CV/SV; CPI/SPI | 691/603/703; −100/−88; 0.857/0.873 | kCAD; — | C | X-11 | = H5 |
| 11.16 | EAC (CPI, budget, composite); VAC; TCPI; TCPI/CPI | 1 465, 1 356, 1 576; −209; 1.182; 1.38 | kCAD; — | C | NASA-EVM formulas | identity AC+(BAC−EV)/CPI = BAC/CPI |
| 11.17 | PV curve beta(2, b): b | 2.358 | — | C | I(15/31) = 0.55 | — |
| 11.18 | Earned schedule; SPI(t); forecast | 13.62 months; 0.908; 34.1 months | — | C | 11.17 | second method vs T/SPI = 35.5 |
| 11.19 | Slip SPI$ / ES; margin; late by (ES) | 4.5 / 3.1; 1.8 months; 5.6 weeks | — | C | — | — |
| P2 | 12-activity network: duration; critical; J float | 31; A-B-D-G-I-K-L; 7 | weeks | C | problem | — |
| P3 | Expected draw; distribution | 1.45 months; 0:0.52, 2:0.13, 3:0.28, 5:0.07 | — | C | — | — |
| P4 | P50; P70 | 2 125; 2 182 | kCAD | C | numpy percentile (linear) | — |
| P5 | sd for ρ = 0, 0.3, 1 | 116.6, 131.1, 160.0 | kCAD | C | — | — |
| P6 | CV, SV, CPI, SPI, EAC, VAC, TCPI | −58, −38, 0.855, 0.900, 1 053, −153, 1.116 | — | C | — | — |
| P8 | Underfunding vs need / vs BAC | 14.3 % / 16.7 % | — | C | — | — |

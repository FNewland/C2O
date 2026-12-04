# Numbers for Chapter 10 — Risk Management through the Lifecycle

Script: `analysis/ch10_risk_reserve.py` (run 2026-12-01, `--json ch10_results.json`); reruns `00_baseline_check.py`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 10.1 | X-09 scores R-01…R-07 | 20, 12, 9, 12, 8, 6, 10 | — | C | X-09 L, C | L×C by hand |
| 10.2 | ECSS-M-ST-80C example cells (L1–5 → A–E, illustration) | E4 VH, C4 M, C3 L, C4 M, B4 L, B3 L, B5 M | — | C | ECSS-M-ST-80C Fig 5-5 | read from figure |
| 10.3 | Sum of scores PDR / CDR | 77 / 57 | — | C | X-09; E10-1 CDR scores | difference 20 = (20−6)+(12−6) |
| 10.4 | Likelihood midpoints L1–L5 | 0.025, 0.125, 0.35, 0.65, 0.90 | — | A | D1 Table 15.2.1 ranges | midpoints of stated ranges |
| 10.5 | Cost reserve P80−P50; P80−point | 135.4; 153.5 | kCAD | C | H4 | = NUMBERS 4.5 |
| 10.6 | Phase B–D burn rate | 40.5 | kCAD/month | C | BAC 1 256 / 31 | — |
| 10.7 | R-01 impact; EMV PDR / CDR | 92.2; 83.0 / 11.5 | kCAD | A/C | 15 % of 615 kCAD launch [A, E10-1] | p×C by hand |
| 10.8 | R-04 impact; EMV PDR / CDR | 181.5; 63.5 / 22.7 | kCAD | A/C | 60 kCAD + 3 × 40.5 [A, E10-1] | p×C by hand |
| 10.9 | Total discrete EMV PDR / CDR; share of reserve | 146.6 / 34.2; 108 % / 25 % | kCAD; % | C | 10.5, 10.7, 10.8 | MC mean 146.9 (200 000 draws) |
| 10.10 | Discrete-risk cost P80 (MC); P(both) | 273.8; 0.315 | kCAD; — | C | as 10.9 | limiting cases: both certain 273.8, both remote 6.8 |
| 10.11 | Proposed PDR reserve level P80 + EMV | 2 408 | kCAD | C | 2 261 + 146.6 | — |
| 10.12 | R-04 mitigation: cost; ΔEMV; net; slip removed | 45 [A]; 40.8; −4.2; 0.67 months | — | C | L3→L2 | (0.35−0.125)×181.5 by hand |
| 10.13 | Mass cut to avoid the RFD at PDR | 2.95 (25 % of dry) | kg | C | H1 Phase B 14.95 vs 12.00 | — |
| 10.14 | ΔV margin: design; ram-face area (×1.181); drag ×1.5 | +2.78; −0.38; −5.94 | m/s | C | prop.yaml lines, factor 1.155, cap 66.9 | design case = NUMBERS 3.4 |
| 10.15 | Lifetime factor with ram-face area; natural min; after burn min | 0.846; 12.0; 3.56 | —; yr | C | t ∝ B | analytic (t = B∫da/(ρva)) |
| 10.16 | Configured area from B, m, C_D | 0.0700 | m² | C | B 77.9, m 12.0, C_D 2.2 | = 0.07 configured |
| 10.17 | Drag device: target B; total area; device area; area ratio | 23.04; 0.243; 0.173; 3.47 | kg/m²; m²; m²; — | C | device 0.30 kg [A, E10-3] | t ∝ B exact in prop.yaml model |
| 10.18 | A2 lifetimes mean / min / F70 bound | 1.5 / 4.2 / 9.8 | yr | C | prop.yaml natural 5.0/14.2/33 × 0.296 | ratio = B ratio |
| 10.19 | ΔV margin without disposal line | +42.4 | m/s | C | (55.5−34.3)×1.155 vs 66.9 | — |
| P2 | Trigger rate; extra ΔV; ratio | 8.75; 2.41; 1.16 | m/s/yr; m/s; — | C | design 7.55 m/s/yr | — |
| P3 | Impact; EMV | 210; 73.5 | kCAD | C | burn 50 kCAD/month | — |
| P4 | R-08 EMV; total; share | 5.0; 151.6; 112 % | — | C | — | — |
| P5 | Area; device; wet | 0.247; 0.177; 12.90 | m²; m²; kg | C | device 0.50 kg | — |

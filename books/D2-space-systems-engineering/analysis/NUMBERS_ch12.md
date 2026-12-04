# Numbers for Chapter 12 — Technology, Manufacturing and Integration Readiness

Script: `analysis/ch12_readiness.py` (run 2026-12-01, `--json ch12_results.json`); imports `ch11_cpm.py`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.1 | System minimum TRL SRR / PDR / CDR | 4 / 5 / 6 | — | C | X-05 | — |
| 12.2 | Units below TRL 6 at PDR (NPR 7120.5F, ECSS-E-HB-11A); below TRL 7 (GAO) | imager; imager + propulsion | — | C | X-05 | — |
| 12.3 | Hold PDR for EM test: PDR/CDR/QR/AR weeks | 44/79/123/139 | weeks | C | Ch 11 network | slip = EF(D) − EF(PDR) = 17 |
| 12.4 | AR slip; margin; late by | 17; 8; 9 | weeks | C | — | — |
| 12.5 | Imager delta-PDR | week 44 (2024-11-11) | — | C | EF(D) | — |
| 12.6 | Propulsion total impulse (mean Isp) | 816 (0.82 kN s) | N s | C | 0.400 kg × 208 s × g0 | BOL Isp 220 s gives 863 N s (+5.8 %), consistent with H3 66.9 vs 70.7 m/s |
| 12.7 | Module wet mass; impulse per wet kg | 1.55; 526 | kg; N s/kg | C | 1.15 dry + 0.400 | — |
| 12.8 | Ratio of requirement to SST-SOA listed impulse: EPSS C1K, BGT-X5, Moog, MPS-130 | 2.04, 1.43, 1.63, 0.74 | — | C | SST-SOA Table 4-3 | — |
| 12.9 | Impulse per wet kg: C1K, BGT-X5, MPS-130 | >333, 380, 647 | N s/kg | C | SST-SOA Table 4-3 | — |
| P7 | Total impulse 0.50 kg at 215 s | 1 054 | N s | C | — | — |
| P8 | EM 20 wk, PDR held: PDR week; slip; late | 38 (2024-09-30); 11; 3 | weeks | C | Ch 11 network | — |

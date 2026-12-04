# NUMBERS — Chapter 7, Insulation

Run 2026-12-01. Script `analysis/ch07_mli.py` (→ `ch07_mli.json`, about 70 s: three network runs).

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| I1 | ideal ε*, N 20, ε 0.03 / 0.031 | 7.25e-4 / 7.50e-4 | 1/((N+1)(2/ε−1)) | N = 0 → 0.01523 = parallel plates ✓ (H7) |
| I2 | Lockheed Eq. 4-14, N_s 20, 290/250 K: q, solid share, ε* at 10/20/30/60 layers/cm | 0.149 W/m², 11 %, 8.28e-4; 0.230, 43 %, 1.28e-3; 0.410, 68 %, 2.28e-3; 1.77, 93 %, 9.87e-3 | C_s 8.95e-8, C_r 5.39e-10, ε_TR 0.031 [CR-134477]; [ASSUMPTION T_m mean of boundaries] | radiation term alone 7.35e-4 vs ideal 7.50e-4 (2 %) |
| I3 | seam 5 % at gap ε 0.667 | ε* 0.0346 (× 26.9) | area weighting | — |
| I4 | 10 mm hole in 0.01 m² | ε* 9.1e-3 | black aperture | — |
| W1 | −Z absorbed (β −31.2, nominal) | 222.8 W/m² | `ch06_network` fluxes | offsets 58 % of emission at 20 °C |
| W2 | −Z net rejection at +20 °C | 159.9 W/m² | ε 0.914 | — |
| W3 | blanketed area; leak at ε* 0.02 | 0.2612 m²; 1.03 W | [ASSUMPTION outer 250 K] | — |
| W4 | required radiator; ratio to −Z; −Z alone T | 0.155 m²; 6.8; +126 °C | load 24.7 W | ≈ half total face area |
| B1 | BPX area; εA; G_rad lin | 0.0307 m²; 0.0245 m²; 0.123 W/K (41 % of 0.30) | 93 × 86 × 41 mm [BPX]; [ASSUMPTION ε 0.80] | — |
| B2 | duty cold-season load shed: configured / + radiation / blanketed | 53.6 % / 68.9 % / 52.6 % | tumbling, cold env, heaters on | simulator 49.0 %; hand quasi-steady 52.1 % |
| B3 | configured run vs engine: battery, structure, +Y | +7.3 / −7.9 / −6.3 vs +7.4 / −8.0 / −6.6 °C | — | within 0.3 K |
| P7.1 | ε*, N 10, 0.85/0.05 boundaries | 1.48e-3 | — | symmetric reduction to 1e-19 |
| P7.2 | leak 0.01 m²: ε* 0.02; Lockheed | 0.0359 W; 0.0023 W | — | — |
| P7.5 | G at 280 K bare / tape 0.05 / blanket 0.02 | 0.122 / 0.0076 / 0.0031 W/K; tape 96 % of blanket reduction | — | — |
| P7.6 | solid term ×; ε* 20 → 60 layers/cm | 16.7; 1.28e-3 → 9.87e-3 | — | 3^2.56 = 16.7 ✓ |

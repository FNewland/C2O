# NUMBERS — Chapter 8 (Design definition, trades, TPMs)

Script: `analysis/ch08_disposal_trade.py` (run 2026-12-01 after ch05–ch07; output `ch08_disposal_trade.log`,
`ch08_results.json`). Inputs: prop.yaml decay and disposal figures; SpaceCDF `disposal.py` sail calibration
(effective area 0.38 × deployed, CanX-7); ch05–ch07 results.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 8.1 | Product tree nodes: system / level 2 / level 3 / total | 1 / 8 / 31 / 40 | — | C | subsystems/*.yaml | — |
| 8.2 | Natural B | 77.9 | kg/m² | K/C | 12.0/(2.2×0.07) | prop.yaml 77.9 |
| 8.3 | Sail: deployed area, mass, volume | 4.0 m², 0.80 kg, 0.5U | — | A | [ASSUMPTION: CanX-7-class sail; replace with a datasheet] | — |
| 8.4 | Sail effective area; B with sail; ratio | 1.59 m²; 3.66 kg/m²; 0.047 | — | C | 0.07 + 0.38 × 4.0; mass 12.80 kg | — |
| 8.5 | Lifetime with sail, mean / solar min | 0.23 / 0.67 | yr | C | t ∝ B (exact for fixed atmosphere) | limiting case B → 77.9 returns 5.0 yr (asserted) |
| 8.6 | Propulsive residual life margin at solar min | 16 % below 5 yr | — | C | 4.2 yr (prop.yaml) | — |
| 8.7 | Weighted scores prop / sail / natural | 3.05 / 3.60 / 4.00 (natural fails must) | — | C | Table 8.2 weights and scores | hand sum for prop 3.05 |
| 8.8 | Lead sail over prop; smallest under ±20 % | 0.55; 0.375 (launch mass ×1.2) | points | C | renormalised weights | closed-form ΔS' of §8.3.2 |
| 8.9 | Launch-mass weight at which decision flips | 0.297 | — | C | bisection | closed form: other criteria contribute 1.35 at weight 0.80; 1.6875(1−w) = 4w → w = 0.2967 |
| 8.10 | Smallest sail area meeting 5 yr at solar min (0.8 kg) | 0.374 | m² deployed | C | — | — |
| 8.11 | Sail mass at which 4 m² sail reaches 5 yr | 83.9 | kg | C | — | never binding |
| 8.12 | Propulsive option share of capability; propellant | 51 % (34.3/66.9); 211 g of 400 g | — | C | prop.yaml | — |
| 8.13 | Area-time product at solar min prop / sail / natural | 0.29 / 1.06 / 0.99 | m²·yr | C | A × life | — |
| 8.14 | TPM table by review (MEV wet, power, ΔV, link, GSD) | see Table 8.4 | — | C | ch05–ch07 | AR column = H1, H2, H3, 26.0 dB, 33.4 m |
| 8.15 | Alarm levels: power thr+5; ΔV 3.2 m/s; link 6 dB; GSD 33 m | — | — | A | [ASSUMPTION: D2 TPM policy] | — |
| 8.16 | GSD design-to value under SR-PL-001 (40 m) | 35 | m | A | [EXTENSION, EXTENSIONS_ch08.md] | GSD headroom 1.6 m at 513 km |
| P8.3 | Stakeholder weights: (prop, sail, natural) ops / mass / regulator | (2.65, 3.85, 4.20) / (3.65, 2.90, 4.20) / (2.85, 4.25, 3.00) | — | C | problem weights | — |
| P8.4 | TPM series first WATCH / RED | CDR / AR | — | C | problem data | — |

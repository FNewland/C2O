# NUMBERS — Chapter 7 (Budgets and margins)

Script: `analysis/ch07_margins.py` (run 2026-12-01 after `ch06_change_impact.py`; output `ch07_margins.log`,
`ch07_results.json`). Inputs: `sim/configs/eosat1`, O1 `numbers.json` (2373ae0, power profiles from
`sim/tools/power_budget.py`), `analysis/d2_extensions.yaml` (X-01, X-03), `analysis/baseline_results.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 7.1 | Dry MEV SRR/PDR; CDR | 13.218; 13.005 | kg | C | X-03 categories; 5/10/20 % | — |
| 7.2 | System margin SRR/PDR/CDR/AR | 2.644 / 1.322 / 0.650 / 0 | kg | C | D1 Table 8.4 | — |
| 7.3 | Wet predicted SRR/PDR/CDR/AR | 16.269 / 14.947 / 14.063 / 12.408 | kg | C | + 0.408 kg prop incl. 2 % residual | equal to 00_baseline_check.py H1 (asserted); AR by hand 12.00 + 0.408 |
| 7.4 | Margin vs 12.00 kg | −35.6 / −24.6 / −17.2 / −3.4 | % | C | CDS 14.1 | = NUMBERS 1.9 |
| 7.5 | Limiting cases Phase A all-A / all-D | 15.528 / 17.688 | kg | C | — | bracket 16.269 |
| 7.6 | Allocation for +10 % at CDR | 15.63 | kg | C | 14.063/0.90 | — |
| 7.7 | All-C at PDR; difference to EOSAT-1 mix | 14.928 kg (−24.4 %); 0.019 kg | — | C | — | — |
| 7.8 | Compound allowance (EOSAT-1 mix) SRR/PDR/CDR | 32.2 / 21.2 / 13.8 | % | C | — | all-A 26.0 / all-D 44.0 % at Phase A as D1 §8.4.2 |
| 7.9 | Power margin nominal imaging, worst β: vs capability / over load / ratio | 41.2 % / 70.2 % / 1.70 | — | C | gen 45.1, load 26.5 W | tool's margin ratio 1.70 |
| 7.10 | ESA rule required generation | 35.0 | W | C | 26.5 × 1.10 × 1.20 [ASSUMPTION: mean maturity 10 %] | = NUMBERS 2.5 |
| 7.11 | Max-eclipse β margin | 43.8 | % | C | 47.0 / 26.4 W | — |
| 7.12 | Continuous imaging margin | −2.2 | % | C | 45.1 / 46.1 W | = NUMBERS 2.6 |
| 7.13 | Sustainable imaging duty at 1.10; break-even | 78.0; 95.7 | % | C | nominal 22.9, continuous 46.1 W | tool (unrounded loads) 77.9 % |
| 7.14 | K BOL / ageing / K EOL | 291.2 / 0.9175 / 267.2 | W/m², —, W/m² | C | eps.yaml loss stack | eps.yaml quotes 292 / 267.9 |
| 7.15 | Wings-only lower bound; body share; body cell area | 35.6 W; 9.5 W; 0.198 m² | — | C | 0.240 m², cos 31.2°, 1 − 0.351 | = NUMBERS 2.1 check |
| 7.16 | ΔV capability mean / BOL / EOL / blowdown | 66.9 / 70.7 / 63.0 / 65.8 | m/s | C/K | prop.yaml | BOL = O1 log 70.7 |
| 7.17 | Lines calculated / maintenance / total | 38.9 / 16.6 / 55.5 | m/s | K | prop.yaml | — |
| 7.18 | Required EOSAT rule; margin; margin vs blowdown | 64.1; +2.8 (+4.3 %); +1.7 | m/s | C | ×1.05×1.10 | prop.yaml TOTAL 64.1 |
| 7.19 | Required ESA rule; margin | 74.0 (40.8 + 33.2); −7.2 | m/s | C | SRE-PA | hand arithmetic |
| 7.20 | Capability with 2 % residual unusable; margin | 65.5; +1.4 | m/s | C | 8 g unusable | — |
| 7.21 | Propellant for 64.1 m/s | 0.383 | kg | C | rocket equation | < 0.400 |
| 7.22 | Drag 1.5×: required; margin | 72.8; −5.9 | m/s | C | — | — |
| 7.23 | Drag factor for zero margin | 1.16 | — | C | (66.9/1.155 − 55.5)/15.1 + 1 | — |
| 7.24 | Disposal reserve 34.3 × 1.10 | 37.7 | m/s | C | — | prop.yaml policy ≥ 38 m/s |
| 7.25 | 1 / 2 images at 128 kbit/s; % of 450 s mean pass | 262.1 / 524.3 s; 58 / 117 % | — | C | O1 mean pass 7.5 min | O1 "58 %" in ttc.yaml comment |
| 7.26 | Store capacity; with 50 % margin | 5000; 3333 | images | C | 20 000 MB / 4 MB | — |
| 7.27 | Link margin above 3 dB requirement | 23.0 | dB | C | 26.0 − 3 | — |
| 7.28 | Pointing 0.020° from 513 km: 1σ / pixels / 3σ / swath fraction | 179 m / 5.4 / 537 m / 0.20 % | — | C | aocs.yaml NOMINAL σ | small-angle 513 km × 3.49e-4 = 179 m |
| 7.29 | Margin history (mass %, power %, ΔV m/s) SRR/PDR/CDR/QR/AR | −35.6/23.8/+10.6; −24.6/23.8/+42.4; −17.2/41.2/+42.4; −17.2/41.2/+2.8; −3.4/41.2/+2.8 | — | C | ch06 states S0, S2, S4, S5, S5 | AR = H1/H2/H3 |
| P7.8 | Burn-rate fit: slope; month 14; 10 % crossing | −0.738 %/month; 19.7 %; month 27.2 | — | C | teaching data | least squares by hand |

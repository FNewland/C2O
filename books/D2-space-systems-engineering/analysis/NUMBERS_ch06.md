# NUMBERS — Chapter 6 (Configuration management)

Script: `analysis/ch06_change_impact.py` (run 2026-12-01; output `ch06_change_impact.log`, `ch06_results.json`).
Inputs: `sim/configs/eosat1` (prop.yaml, eps.yaml, payload.yaml, tcs.yaml, aocs.yaml), `analysis/d2_extensions.yaml`,
O1 `numbers.json` (2373ae0), `sim/tools/power_budget.py` (cooler window 300–1600 s in nominal_imaging).
ECR dates are a D2 extension (`EXTENSIONS_ch06.md`).

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 6.1 | ΔV capability, mean Isp 208 s | 66.88 (66.9) | m/s | C | prop.yaml | = NUMBERS 3.1 |
| 6.2 | Drag make-up 2 yr at 513 km | 15.1 | m/s | K/C | ρ 6.45e-13, v 7605, B 77.9 | a_D = 2.394e-7 m/s² → 15.1 m/s (re-derived) |
| 6.3 | Circular speed 513 km | 7605 | m/s | C | μ, R_E | prop.yaml uses 7605 |
| 6.4 | Disposal 513 → 390 km perigee | 34.32 | m/s | C | vis-viva | prop.yaml 34.3 |
| 6.5 | Ballistic coefficient | 77.9 | kg/m² | C | 12.0/(2.2×0.07) | prop.yaml 77.9 |
| 6.6 | Cooler duty in nominal_imaging; 5 W under-billing | 0.2293; 1.15 W | — | C | 1300 s / 5669 s (T = 94.49 min) | — |
| 6.7 | S0 (SRR): ΔV req / margin; load / power margin; GSD / swath; dump; life | 56.2 / +10.6 m/s (+18.9 %); 34.35 W / 23.8 %; 9.0 m / 45.0 km; 50 000 s; 1.7/4.8 yr | — | C | 450 km drag 42.6 (prop.yaml comment); OBC 15 W; cooler 10 W; old imager 5000 px × 20 µrad; 800 MB | — |
| 6.8 | S1 (ECR-001) | GSD 29.3 m, swath 239.9 km, dump 262.1 s; other values as S0 | — | C | payload.yaml optics at 450 km | payload.yaml 29.3 m / 240 km |
| 6.9 | S2 (ECR-002) | ΔV req 24.5, margin +42.4 m/s (+173.2 %); GSD 33.4; swath 273.5; life 5.0/14.2 yr | — | C | 513 km | drag removed 27.5 m/s; margin ratio S2/S1 3.99 |
| 6.10 | S3 (ECR-003) | load 25.35 W, power margin 43.8 % | — | C | OBC −9 W | Δ = 9/45.1 = 20.0 points (asserted) |
| 6.11 | S4 (DCR-004) | load 26.50 W, power margin 41.2 % | — | C | cooler +5 W × 0.2293 | Δ = −2.54 points |
| 6.12 | S5 (ECR-005) | ΔV req 64.1, margin +2.8 m/s (+4.3 %); life 1.5/4.2 yr | — | C | +34.3 m/s | = NUMBERS 3.3/3.4 and 2.3 (asserted) |
| 6.13 | ECR-005 increase in required ΔV | 39.6 | m/s | C | 34.3 × 1.155 | arithmetic |
| 6.14 | Propellant split active / disposal / left | 0.145 / 0.211 / 0.044 | kg | K | prop.yaml blowdown comment | sums to 0.400 kg (asserted) |
| 6.15 | Sum of mass nodes; unallocated | 11.230; 0.770 (6.4 %) | kg | C | tcs.yaml nodes; battery/prop recovered from capacitance | = NUMBERS 1.2/1.3; prop dry 1.150 vs prop.yaml 1.15 |
| 6.16 | Structure node if it were the remainder | 3.97 | kg | C | 3.20 + 0.77 | — |
| 6.17 | Wet excess over SR-MASS-001 | 0.40 (3.3 %) | kg | C | — | = 5.20 |
| 6.18 | Manifest: controlled files; digest; YAML files in tree; "ruling" occurrences | 12; 6cf555907ed3…; 101; 26 | — | C | SHA-256 over subsystems/*.yaml, orbit, mission, simulation (2026-12-01) | reproducible on rerun; changes with any byte |
| P6.2 | Imager +0.2 kg at CDR | +0.231 kg → 14.294 kg; −19.1 % | — | C | cat C 10 %, system 5 % | 0.2 × 1.10 × 1.05 by hand |
| P6.7 | Reconciliation: item sum; weighed; unexplained | 11.96; 12.06; 0.10 | kg | A (teaching data) | problem data | — |

[ASSUMPTION] The six states hold generation at the as-built 45.1 W (worst beta, EOL) so that only the change under study moves the power margin; the non-drag ΔV lines (6.1 m/s) are assumed unchanged between 450 and 513 km.

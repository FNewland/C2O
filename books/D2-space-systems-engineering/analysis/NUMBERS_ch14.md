# NUMBERS — Chapter 14, Transition to Operations, In-Orbit SE and End of Life

Script: `analysis/ch14_operations_eol.py` (run 2026-12-01). Results: `ch14_results.json`. Inputs: `sim/configs/eosat1/subsystems/prop.yaml`, `orbit.yaml`, `analysis/d2_extensions.yaml` (milestones, ΔV lines, Isp 208 s). μ = 398 600.4418 km³/s², R_E = 6378.137 km, g0 = 9.80665 m/s².

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 14.1 | AR→ORR, ORR→FRR, FRR→LRR, LRR→T0, T0→CRR, CRR→ELR, ELR→MCR | 42, 35, 22, 2, 28, 704, 56 | days | C | X-07 dates | script asserts T0 = orbit.yaml t0_epoch (2026-08-20) |
| 14.2 | ORR→T0; T0→ELR | 59 d; 2.00 yr | — | C | X-07 | ELR = end of prop.yaml 2-year active phase |
| 14.3 | Decommissioning (assumed ELR + 28 d) | 2028-09-18 | date | A | [ASSUMPTION: six burns and passivation within 28 days] | — |
| 14.4 | Latest ISED notice (6 months before decommissioning); days before ELR | 2028-03-18; 156 | date, d | C | notice rule as summarised in O1 Table 19.2 | calendar subtraction |
| 14.5 | Final report due (60 d after decommissioning); MCR before that date | 2028-11-17; 32 | date, d | C | O1 Table 19.2 | — |
| 14.6 | Disposal ΔV, vis-viva 513 → 513 × 390 km | 34.32 | m/s | C | μ, R_E | equals prop.yaml 34.3 m/s |
| 14.7 | Perigee after burns 1–6 of 5.72 m/s | 492.3, 471.7, 451.2, 430.7, 410.3, 390.0 | km | C | vis-viva inverted | O1 Table 19.3: 492, 471, 451, 431, 410, 390 (within 1 km) |
| 14.8 | Perigee sensitivity (finite difference) / linear small-ΔV 4r/v | 3.58 / 3.62 | km per m/s | C | — | second method |
| 14.9 | Capability mean Isp / blowdown-integrated | 66.9 / 65.8 | m/s | C / K | prop.yaml | Chapter 13 series check |
| 14.10 | Active-phase lines (drag 15.1 + ecc 1.5 + SMA 3.0 + CAM 0.6 + cal 1.0) | 21.2 | m/s | K | prop.yaml | sum by hand |
| 14.11 | Remaining at month 12 | 54.3 | m/s | C | [ASSUMPTION: consumption timing, see script] | — |
| 14.12 | Remaining at ELR mean / blowdown; margin over 38 m/s | 45.7 / 44.6; 7.7 | m/s | C | — | 66.9 − 21.2 by hand |
| 14.13 | Remaining after disposal mean / blowdown | 11.4 / 10.3 | m/s | C | — | — |
| 14.14 | Remaining at ELR at 1.5 × design drag | 38.1 | m/s | C | — | 45.7 − 7.55 |
| 14.15 | Drag multiplier where reserve is just met, mean / blowdown | 1.51 / 1.44 | — | C | — | 1 + (45.7 − 38)/15.1 by hand |
| 14.16 | Reserve over disposal ΔV | 10.8 | % | C | 38/34.3 − 1 | — |
| 14.17 | Propellant left after all deterministic lines, mean-Isp rocket equation | 67 | g | C | — | prop.yaml blowdown figure 44 g (lower Isp late in blowdown) |
| 14.18 | Lifetime margin 4.2 yr vs 5 yr; NRLMSIS case over rule | 16 %; 2.2 yr | — | C | prop.yaml 4.2, 7.2 yr | — |
| 14.19 | Ram face / configured drag area | 1.18 (18 % larger) | — | C | 0.0827/0.07 m², series baseline | — |
| 14.20 | Telecommands: total; critical; caution; normal; unclassed; writers unclassed | 220; 5; 15; 1; 199; 6 | — | K | tc_catalog.yaml via ch16_lessons.py | counts sum to 220 |
| 14.21 | P14.3: remaining at ELR; spendable drag make-up | 37.9; 5.9 | m/s | C | problem data | — |
| 14.22 | P14.4: years of extension at 7.55 m/s/yr | 1.0 | yr | C | 7.7/7.55 | — |
| 14.23 | P14.8: ΔV to 405 km perigee; perigee after one 5.72 m/s burn | 30.1; 492.3 | m/s, km | C | vis-viva | prop.yaml quotes 30.1 m/s for 405 km |

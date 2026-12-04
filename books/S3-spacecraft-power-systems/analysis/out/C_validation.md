| Benchmark | Case and tolerance | Result in this volume | Status |
|---|---|---|---|
| Array 1 | 3G30-Adv MPP from the single-diode fit (Vmp 2.411 V, Jmp 16.71 mA/cm², Pmp 403 W/m²; 0.5 %) | Vmp 2.411 V, Jmp 16.71 mA/cm², Pmp 402.9 W/m² | pass (XTJ Prime not run) |
| Array 2 | single-diode solution against pvlib singlediode (1e-6 relative) | pvlib not installed; Lambert-W vs root finding 2.5e-13 A (A.4) | open (interim check passes) |
| Array 3 | β within 0.5° and eclipse fraction within 0.01 of power_budget.py over a year | β 0.54° (≤ 0.48° to day 330); fraction 0.0022 | fraction pass; β fails after day 330 |
| Array 4 | D1 EOSat-3U chain: 18.49 W EOL, 21.45 W BOL, 0.0704 m² | 18.48 W, 21.45 W, 0.0704 m² | pass |
| Array 5 | EOSAT-1 orbit-average generation within 2 % of power_budget.py | +1.09 to +1.67 % over 25 dates (ch13) | pass |
| Array 6 | DET bus behaviour of Rojas2020 at its published design point | not reproduced | open |
| Battery 1 | capacity fade of PCoE B0005/B0006/B0018 within data scatter | B0005 only: 101 cycles to 80 % at 100 % DoD (ch06 N6.12) | partial |
| Battery 2 | Preger2020 cycles to 80 % at 20/60/100 % DoD | D1 NMC fit / measured 1.18 / 0.59 / 1.44 (ch06 N6.26) | tolerance to be set (scatter ≈ 1.7×) |
| Battery 3 | GomSpace cell: 3500 mAh to 2.5 V and 3100 mAh to 2.95 V at 1.5 A | anchored OCV reproduces both by construction (residual < 1e-15 V, ch06) | pass by construction |
| Battery 4 | voltage response against PyBaMM SPM/DFN for a 1C pulse | not run | open |
| Battery 5 | EOSAT-1 per-orbit SoC minimum within 1 % of power_budget.py with the same R, OCV, η | replica difference 0.000 points over 3 orbits (ch13 WE13.2) | pass |

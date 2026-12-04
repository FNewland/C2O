# NUMBERS — Chapter 1 (The Sun, the solar cycle and space weather)

Script: `analysis/ch01_activity_cases.py` (output `ch01_activity_cases.out.json`), run 2026-12-01 with Python 3.13,
numpy 2.x. Data cached 2026-12-01 in `analysis/data/`: GFZ Kp/ap/Ap/SN/F10.7 file (to 2026-11-30), NRCan
`fluxtable.txt` (to 2026-12-01), SWPC `predicted-solar-cycle.json` (2026-05 to 2030-12) and
`observed-solar-cycle-indices.json`. Labels: C calculated, E estimated, A assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| F10.7 observed, 2026-08-20 (daily, 20 UT) | 124.7 | sfu | C | GFZ file | NRCan fluxtable 20:00 UT value 124.7 sfu (second archive) ✓ |
| F10.7 adjusted, 2026-08-20 | 127.7 | sfu | C | GFZ | ratio obs/adj 0.977, consistent with August Sun–Earth distance ✓ |
| 81-day centred mean F10.7 obs / adj at epoch | 116.4 / 119.0 | sfu | C | GFZ, 81 days, no gaps | adj/obs ratio over the window 1.022 ✓ |
| Obs/adj ratio, 1st and 99th percentiles of record | 0.967 / 1.034 | — | C | GFZ | theory $(1\pm e)^{-2}$ with e = 0.01671: 0.967 / 1.034 ✓ |
| Solar flux at perihelion / aphelion | 1407.7 / 1316.6 | W/m² | C | TSI 1361 W/m² (simulation.yaml; ECSS-E-ST-10-04 cl. 6.1.2.1), e = 0.01671 (perihelion 0.98329 AU, aphelion 1.01671 AU, as Ch. 12) | ECSS-E-ST-10-04 Table 6-2: 1407 / 1316 W/m² ✓ |
| Perihelion/aphelion change (Problem 1.8) | 6.9 | % | C | as above | $(1.01671/0.98329)^2 - 1$ = 6.9 % (hand) ✓ |
| Cycle 24 fit F10.7adj = a + b·SN (133 months) | a = 65.9, b = 0.649 | sfu, sfu | C | GFZ monthly means Dec 2008–Dec 2019 | r = 0.967, rms 7.1 sfu; intercept close to ECSS eq. 6-2 constant 63.7 ✓ |
| ECSS eq. 6-2 bias / rms vs Cycle 24 data (SN v2) | +5.4 / 11.7 | sfu | C | eq. 6-2, GFZ | at SN = 100: eq. 6-2 145.4, fit 130.8 sfu (hand check of eq. 6-2: 63.7 + 72.8 + 8.9) ✓ |
| Cycle 25 minimum (13-month smoothed SN v2) | 2019.96, 1.8 | yr, — | C | GFZ, standard 13-month smoothing | — |
| Cycle 25 maximum | 2024.79, 160.9 | yr, — | C | GFZ (smoothing centred to 2026.375) | ECSS eq. B-1 predicts 2024.5 ✓ (0.29 yr) |
| Cycles 17–24 mean amplitude ± sd | 200 ± 51 | — | C | GFZ smoothed SN v2 | Cycle 24 max 116.4 equals ECSS Table B-2 ✓ |
| Cycles 17–24 mean length ± sd, range | 10.8 ± 0.9; 9.7–12.6 | yr | C | GFZ | ECSS Table B-2: min dates within 0.29 yr, max dates within 0.31 yr (median 0.085), lengths within 0.2 yr ✓ |
| Active period, Cycle 25 (ECSS eq. B-1) | 2022.0–2029.0 | yr | C | ECSS-E-ST-10-04 Annex B.1 | observed peak gives 2022.29–2029.29 |
| Kp intervals 1957–2025 | 201 616 | — | C | GFZ | 69 yr × 2922 intervals/yr ≈ 201 600 ✓ |
| Kp ≥ 5− (G1+) share; per year | 6.46 %; 189 | %, yr⁻¹ | C | GFZ | class shares sum to 100 % ✓ |
| Kp ≥ 7− (G3+) share; per year | 0.77 %; 22.6 | %, yr⁻¹ | C | GFZ | — |
| Kp ≥ 9− (G5) share; per year | 0.049 %; 1.4 | %, yr⁻¹ | C | GFZ | — |
| Kp median | 2 | — | C | GFZ | — |
| Days Ap ≥ 50: Cycle 24 / Cycle 25 to 2026-11-30 | 20 of 4017 / 37 of 2557 | days | C | GFZ | — |
| Largest Ap in Cycle 25 | 271 (2024-05-11, Kp 9o) | — | C | GFZ | next: 2026-01-20 (144), 2025-11-12 (137), 2024-08-12 (127), 2024-10-11 (116) |
| Record daily Ap since 1932 | 280 (1960-11-13) | — | C | GFZ | — |
| Cycle 25 daily F10.7 max; days > 200 sfu; days < 70 sfu | 400.7; 7.2 %; 4.8 % | sfu, % | C | GFZ | — |
| Cycle 25 81-day mean range | 69.1–227.2 | sfu | C | GFZ | — |
| 81-day mean range since 1957; share > 200; share < 70 | 65.8–278.4; 9.6 %; 5.3 % | sfu, % | C | GFZ | — |
| Same-phase (max + 1.85 to 3.85 yr) highest 81-day mean, cycles 19–24 | 182.3, 159.9, 222.3, 227.5, 147.1, 98.8 | sfu | C | GFZ, Table 1.2 maxima | — |
| Observed monthly F10.7 Aug/Sep/Oct/Nov 2026 | 116.4 / 106.5 / 109.0 / 109.7 | sfu | C | GFZ | predicted 124.9 / 123.8 / 122.9 / 123.0; Sep below 75 % band (110.1–134.7) |
| Predicted F10.7, active phase Aug 2026–Jul 2028 | 124.9 → 88.8, mean 109.0 | sfu | C | SWPC JSON | — |
| 75 % band over active phase, min / max | 78.6 / 135.8 | sfu | C | SWPC | — |
| 3-month centred mean of prediction, active phase | 90.2–123.9 | sfu | C | SWPC | — |
| Predicted F10.7, design life Aug 2026–Jul 2029 | 124.9 → 77.1, mean 99.9; band min 68.1 | sfu | C | SWPC | — |
| Predicted F10.7, 2-yr slip Aug 2028–Jul 2030 | mean 77.8; 71.6–87.5; band 67.8–103.0 | sfu | C | SWPC | — |
| Problem 1.1: 81-day mean at 2024-05-11; daily; previous day | 177.1; 213.7; 223.4 | sfu | C | GFZ | — |
| Problem 1.2: fit at SN = 82.4; SWPC predicted | 119.4; 124.9 | sfu | C | fit, SWPC | difference 5.5 sfu < rms 7.1 ✓ |
| Problem 1.3: 81-day range and mean, Dec 2019–Nov 2022 | 69.1–137.1, 91.5 | sfu | C | GFZ | — |
| Problem 1.7: expected Kp ≥ 7− intervals in 2 yr | 45 | — | C | climatology | — |
| X-5 activity cases | 70 / 140 / 200, Ap 15 | sfu | A | series baseline | ECSS Table 6-3 long-term 65/140/250, Ap 0/15/45 → finding D3-DR-01 |
| prop.yaml drag design case | ≈150 | sfu | A (config) | prop.yaml | lies between mean and high case ✓ |

Notes. The F10.7 regression uses adjusted flux and SN version 2. Percentages of Kp classes use rounding of Kp to
the nearest integer (5−, 5o, 5+ → 5). "Same phase" windows are measured from the smoothed maxima of Table 1.2.

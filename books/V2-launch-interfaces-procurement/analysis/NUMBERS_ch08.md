# Numbers — Chapter 8 (Batteries for launch)

Script: `analysis/ch08_battery.py` (run 2026-12-03; output `ch08_results.json`; Monte Carlo seed 8, 400 000 phases).

Assumptions: **A8-1** self-discharge 1 % of capacity per 30.44-day month at 20 °C; **A8-2** protection-circuit quiescent
current 20 µA (both to be replaced by BPX datasheet values; together within X5's ≤ 3 %/60 d and ch12's 3 % bound).
Eclipse fraction 0.372 (O1 NUMBER_LOG worst case). Separation at the start of the sunlit arc for the "sun" traces.
Stowed principal-axis ratio from a uniform box [ESTIMATE; S4 owns the stowed inertia].

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Capacity | 3.47 | Ah | C | 100 Wh / 28.8 V | — |
| UV / load-shed SoC | 45.8 | % | C | uv_v 28.4 V on 24.0–33.6 V linear OCV | H3f basis |
| Short-circuit current | 576 | A | C | 28.8 V / 0.05 Ω | hand |
| Drain 60 d: self / quiescent / total | 1.97 / 0.83 / 2.8 | % SoC | C | A8-1, A8-2 | quiescent alone 0.829 Wh = 0.83 % |
| Final charge for 90 % at separation | 92.8 | % | C | 90 + 2.8 | hand |
| Separation SoC if charged to 90 % | 87.2 | % | C | 90 − 2.8 | hand |
| Drain 45 d (RPUG scenario A) | 2.1 | % SoC | C | A8-1, A8-2 | hand |
| K (BOL) | 291.2 | W/m² | C | eps.yaml loss stack | H3a; config comment 292 |
| Orbit period / eclipse | 94.49 / 35.15 | min | C | TLE n = 15.24 rev/d; 0.372 | 1440/15.24 |
| Sunlit power uniform tumble | 14.41 | W | C | K × 0.198/4 | MC 0.0495 m² (H3c) |
| Orbit-average balance without / with charge efficiency | −0.25 / −0.44 | W | C | 9.3 W load; η_c 0.94 | H3e |
| SoC at timer end / 6 h: sun-sim | 94.93 / 89.3 | % | C | 10 s stepping, CV taper ≥ 90 % | — |
| SoC at timer end / 6 h: sun-manual | 92.78 / 88.6 | % | C | 7.5 W during timer | — |
| SoC at timer end / 6 h: dark-sim | 90.0 / 38.8 | % | C | — | hand 90 − 9.3 × 5.5 |
| SoC at timer end / 6 h: dark-manual | 86.25 / 35.1 | % | C | — | timer drop 3.75 % by hand |
| SoC at 6 h, X-spin Sun ⟂ | 66.7 | % | C | area 0.0248 m² | — |
| Endurance dark from 90 % / from 87.2 % | 4.75 / 4.45 | h | C | (SoC − 45.8) × 100/9.3 | H3f |
| Endurance per 3 % SoC | 0.32 | h | C | 3 Wh / 9.3 W | hand |
| Break-even area | 0.0521 | m² | C | 9.3 (1 + 0.372/(0.628·0.94))/291.2 | dimensional |
| X spin: min/max area, frac negative, worst balance, worst endurance | 0.0248 (90°) / 0.0649, 0.513, −4.76 W, 9.28 h | – | C | analytic spin average | mean over sphere = 0.0495 = A/4; MC at 45° 0.0600 = analytic |
| Y spin: same | 0.030 (0°) / 0.0532, 0.661, −3.81 W, 11.58 h | – | C | — | mean = A/4 |
| Z spin: same | 0.0 (180°) / 0.0601, 0.424, −9.3 W, 4.75 h | – | C | −Z has no cells | limiting case: dark endurance |
| Box inertia ratio X:Y:Z | 1.0 : 0.778 : 0.33 | – | E | 100 × 226 × 366 mm uniform box | X major axis |
| P8.1 drain 90 d (self/quiescent), SoC, endurance, loss | 4.2 (2.96/1.24), 85.8 %, 4.30 h, 0.45 h | – | C | A8-1, A8-2 | hand |
| P8.2 cell energy / two packs | 12.5 Wh / 200 Wh | – | C | 3.47 Ah × 3.6 V | vs [CFR173185] 20 Wh, 100 Wh |
| P8.3 cell window / cell V at UV | 3.0–4.2 / 3.55 | V | C | /8 | hand |
| P8.4 SoC at first sun, sim / manual | 89.2 / 85.45 | % | C | separation at eclipse entry | trace check 85.45 % |
| P8.5 TX on / energy / SoC | 840 s / 1.17 Wh / 1.17 % | – | C | 9 × 60 + 300 s at 5 W | hand |
| P8.6 energy per wing / both wings | 1728 J / 0.96 % | – | C | 2 A × 28.8 V × 30 s | hand |
| P8.7 X-spin ⟂ generation / sunlit deficit | 7.23 / 2.07 | W | C | 0.078/π m² | hand |
| P8.8 sep SoC from 100 % / endurance / gain | 97.2 % / 5.52 h / 0.77 h | – | C | — | hand |

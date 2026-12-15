# S6 Chapter 13 — number log

Scripts: `ch13_junction_temp.py`, `ch13_derating.py`, `ch13_parts_count.py`, `ch13_heat_telemetry.py`, `ch13_problems.py`; results `results_ch13_*.json`. Run 2026-12-01.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| GR712RC core power, typ / max, one core, 80 MHz | 0.83 / 1.25 | W | C | 10 / 15 mW/MHz + 30 / 50 mW [GR712RC-DS] | plus 0.25 W I/O [A] = 1.08 / 1.50 W; product page 1.5 W |
| Board rise over structure; τ | 5.0; 525 | K; s | C | 3 W, 0.6 W/K, 0.35 kg × 900 J/(kg·K) (`tcs.yaml`) | explicit Euler 4.9998 K; `tcs.yaml` comment "~5 K"; H6a/H6b |
| Derated Tj limit | 110 | °C | C | min(110, 150 − 40, 0.8·150) | D4 Ch 10 same |
| Tj at +70 °C board, θcb 3 / 8 / 20 K/W | 80.5 / 88.0 / 106.0 | °C | C | P 1.5 W, θjc 4 K/W [GR712RC-DS], θcb [A] | limiting case θcb = 0: 76.0 °C |
| Tj at +60 °C, same | 70.5 / 78.0 / 96.0 | °C | C | | D4 90 °C at 20 K/W lumped lies between |
| Tj at +33 / +43 / +65 °C (pad 8 K/W) | 51.0 / 61.0 / 83.0 | °C | C | | |
| Largest θjb at +33/+43/+60/+65/+70 °C | 51.3 / 44.7 / 33.3 / 30.0 / 26.7 | K/W | C | (110 − Tb)/1.5 | |
| Board temp at Tj limit, leads only / pad | 74.0 / 92.0 | °C | C | | |
| Case margin to +125 °C (worst) | 25.0 | K | C | | |
| Protoflight range | −22.6 / +43.0 | °C | T | `tools/testlevels` GEVS ±10 K on −12.6/+33.0 | testlevels benchmark v1-obc-pf |
| Core current | 0.694 | A | C | 1.25 W / 1.8 V | |
| LDO dissipation | 1.04 | W | C | 1.5 V × 0.694 A | |
| Board input, LDO / buck core | 3.46 / 2.49 | W | C | η 0.85 [A], other loads 0.65 W [A] | energy balance; difference 0.97 W |
| LDO Tj at +70 °C | 101.3 (margin 8.8 K) | °C | C | θjb 30 K/W [A] | |
| Stress ratios (Table 13.1) | 0.54, 0.68, 0.57, 0.85, 0.94, 0.81, 0.94, 0.77, 0.46, 0.17, 0.26, 0.13, 0.54 | – | C | 34.0 V (`mcs/limits.yaml` 0x0105) | 63 V × 0.6 = 37.8 V > 34.0 V (D4 result) |
| Rail trip current | 1.29 | A | C | 2 × 0.643 A | |
| Heat telemetry 0x031F formula NOMINAL/SAFE/EMERG | 22.0 / 17.5 / 29.0 | W | C | `obdh_basic.py`, cpu 35 % | engine run 300 s: 22.05 / 17.51 / 28.98 W |
| Ratio to board / line / spacecraft load | 7.33 / 3.67 / 0.764 | – | C | 3 W, 6 W, 28.8 W | |
| Parts-count λ one OBC | 2.528 per 10^6 h = 2 528 FIT | – | C | MIL-HDBK-217F N2 App. A, S_F, parts list [A] | MTBF 45.1 y |
| R(3 y) single | 0.9357 | – | C | 26 298 h | exp(−0.0665) |
| Cold pair d = 0.1, c = 1 / 0.99 | 0.99768 / 0.99706 | – | C | | MC 0.99768 ± 0.00008; 1 500 FIT gives D4's 0.99917 |
| Contributors: ceramic caps / resistors / SDRAM / TCXO IC / each flash / processor | 28.2 / 19.2 / 13.1 / 6.7 / 4.7 / 1.9 | % | C | | sum check in script |
| Passives share; count | 47.5 %; 236 | – | C | 140 + 90 + 6 | |
| FIT if memories Class B / passives level S | 2 015 / 1 339 | FIT | C | | |
| Unit rating margins to PF range | 17.4 cold / 42.0 hot | K | C | −40…+85 °C [EXTENSION] | |
| Problem answers | see `results_ch13_problems.json` (13.7: 0.99851) | | C | | |

Added 2026-12-15 (S6-DR-23): rise 5.0 / 10.0 / 60.0 K and τ 525 / 1 050 / 6 300 s at 0.6 / 0.30 / 0.05 W/K; hot board 33 / 38 / 88 °C; pad-and-vias junction 51 / 56 / 106 °C (`ch13_junction_temp.py`, key `S6_DR_23_conductance_sensitivity`). See the volume `NUMBERS.md`, review block.

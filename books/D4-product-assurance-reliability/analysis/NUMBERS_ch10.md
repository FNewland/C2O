# D4 — Number log, Chapter 10 (derating and WCA)

Scripts: `analysis/ch10_derating.py`, `analysis/ch10_wca.py` (run 2026-12-01). Labels as NUMBERS.md.

## Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Battery OCV range, nominal | 24.0–33.6 V, 28.8 V | `eps.yaml: battery` | config |
| OV flag; protection ladder | 34.0 V; 28.4 / 27.7 / 26.1 / 25.9 V | `simulation.yaml: eps.bus_protection` | config |
| Shed levels | payload 28.4, cooler 27.8, ttc_tx 27.2, wheels 26.5, prop 26.1 V | `simulation.yaml: eps.load_shed.levels_v` | config |
| OC trips | obc 2.0, ttc_rx 0.3, ttc_tx 1.0, payload 2.5, cooler 1.0, htr_bat 0.5, htr_obc 0.3, wheels 0.8, prop 0.8 A | `simulation.yaml: eps.overcurrent.thresholds_a` | config |
| OBC bands | warn −10/+50, alarm −20/+60 °C; FDIR safe > 65 °C | `tcs.yaml`, `fdir.yaml` | config |
| Battery heater | 8.0 W | `tcs.yaml: heaters[0]` | config |
| Derating factors | listed in script docstring | EEE-INST-002 Table 4; ECSS-Q-ST-30-11C-R2 Tables 6-1, 6-2, 6-19, 6-30, 6-36 | published |
| Monitor CM ratings | 36 / 85 / 65 V | TI-INA226-Q1, TI-INA228-Q1, TI-INA901-SP | published |
| GR712RC power | 1.5 W @ 80 MHz | GR712RC-PAGE | published |
| MOSFET | 100 V, RDS(on) ≤ 15.1 mΩ | TI-CSD19534Q5A | published |
| θ junction-to-unit | 20 K/W | — | [A] A10-1 |
| GR712RC Tjmax | 150 °C | — | [A] A10-2 |
| Heaters resistive at 28.8 V; loads constant power | — | — | [A] A10-3 |
| Divider | R1 340 kΩ, R2 25.5 kΩ, 12-bit ADC, 2.500 V ref | — | [A] A10-4 (design choice) |
| Tolerance budget | resistors ±0.10 % + 25 ppm/K + 0.10 % EOL; ref ±0.20 % + 10 ppm/K + 0.05 %; ADC ±2.5 LSB | — | [A] A10-5 |

## Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Derating input voltage | 34.0 | V | [C] | max(33.6, 34.0) |
| Ceramic min rating / selected / stress | 56.7 / 63 / 0.54 | V, V, — | [C] | Reverse: 63 × 0.60 = 37.8 V > 34.0 V (H5) |
| ECSS ceramic ratio and min rating @ 95 °C, 105 °C | 0.52 → 65.4 V (100 V part); 0.44 → 77.3 V | — | [C] | Linear interpolation 60 %→40 % over 85–110 °C |
| Tantalum @ 60 °C: ratio, min rating | 0.50, 68.0 V | — | [C] | 34.0/0.50 |
| Monitor CM stress INA226-Q1 / INA228-Q1 / INA901-SP | 0.944 / 0.400 / 0.523 | — | [C] | Allowed 28.8 / 68.0 / 52.0 V (0.8 × rating) |
| OCV slope | 0.096 | V/% SoC | [C] | (33.6 − 24.0)/100 |
| Tj at 50 / 60 / 65 °C unit | 80 / 90 / 95 | °C | [C] | Tu + 1.5 × 20 |
| Tj limit (ECSS and EEE, Tjmax 150) | 110 | °C | [C] | min(110, 150 − 40) |
| Max θ for Tj ≤ 110 at 60 °C | 33.3 | K/W | [C] | (110 − 60)/1.5 |
| If Tjmax = 125: limit, margin, max θ (P10.7) | 85 °C, −5 K, 16.7 K/W | — | [C] | min(110, 85) |
| Heater R; I @ 28.8 / 34.0 V; P @ 34.0 V | 103.68 Ω; 0.278 / 0.328 A; 11.15 W | — | [C] | (34.0/28.8)² × 8.0 = 11.15 W |
| Heater trip / worst current | 1.52 | — | [C] | 0.5/0.328 |
| Heater trip voltage (P10.8) | 51.8 | V | [C] | 0.5 × 103.68 |
| MOSFET VDS stress; loss (heater) | 0.34; 1.62 mW | — | [C] | 0.328² × 0.0151 |
| Cooler line: I, loss, stress (P10.2) | 0.540 A, 4.4 mW, 0.34 | — | [C] | 15.0/27.8 |
| Line currents vs trips | Table 10.2; min margin 1.27 (prop, 82 W iodine line; 1.49 was the former 14 W line) | — | [C] | Constant-power I = P/V checked at 24 V gives larger currents, all still below trips |
| Divider k; full scale; LSB | 0.069767; 35.83 V; 8.75 mV | — | [C] | 25.5/365.5 |
| Resistor / reference worst tolerance | 0.3125 % / 0.295 % | — | [C] | Hand sums |
| WCA @ 26.1 V: EVA | −0.250 / +0.252 | V | [C] | Hand estimate 0.251 V |
| WCA @ 26.1 V: RSS 3σ | 0.232 | V | [C] | Lies between MC 99.73 % (0.204) and EVA (asserted) |
| WCA @ 26.1 V: MC σ, 99.73 %, extremes | 0.077; −0.202/+0.204; −0.243/+0.238 | V | [C] | Extremes inside EVA (asserted); 200 000 samples, seed 20261201 |
| WCA @ 28.8 V / 34.0 V EVA half-width | 0.275 / 0.321 | V | [C] | Scales with V |
| EVA half-width in SoC | 2.6 % (RSS 2.4 %) | % SoC | [C] | 0.252/0.096 |
| Uncommon error between two readings | 0.044 | V | [C] | 2 × 2.5 LSB × 8.75 mV |
| P10.3 variant (1 %, 100 ppm/K, 0.5 %): tolerance; EVA | 1.95 %; ±1.065 V (11.1 % SoC) | — | [C] | Same corner method |

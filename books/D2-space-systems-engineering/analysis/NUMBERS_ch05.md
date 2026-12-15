# NUMBERS — Chapter 5 (Interface management)

Script: `analysis/ch05_interfaces.py` (run 2026-12-01; output `ch05_interfaces.log`, `ch05_results.json`).
Inputs: `sim/configs/eosat1` (eps.yaml, ttc.yaml, payload.yaml, prop.yaml, simulation.yaml, mission.yaml,
planning/ground_stations.yaml) and O1 `numbers.json` (commit 2373ae0). Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 5.1 | Bus range (battery OCV 0–100 %) | 24.0–33.6 | V | K | eps.yaml battery | midpoint 28.8 V = datasheet nominal (asserted) |
| 5.2 | OCV slope | 0.096 | V/% | C | 5.1 | matches simulation.yaml comment "24.0 + 0.096 × SoC%" |
| 5.3 | Protection levels in SoC: UV 28.4 / EPS safe 27.7 / AOCS safe 26.1 / cascade 25.9 V | 45.8 / 38.5 / 21.9 / 19.8 | % | C | simulation.yaml bus_protection | equals the SoC rungs quoted in simulation.yaml comments |
| 5.4 | Shed levels in SoC: payload 28.4, cooler 27.8, TX 27.2, wheels 26.5, prop 26.1 V | 45.8 / 39.6 / 33.3 / 26.0 / 21.9 | % | C | O1 log; simulation.yaml load_shed | order asserted equal to simulation.yaml |
| 5.5 | Imager rail current, imaging / standby | 1.10 / 0.48 | A | C | 5.5 W, 2.4 W on 5.0 V | datasheet 1100 mA / 470 mA quoted in eps.yaml |
| 5.6 | Converter input current, 33.6 → 24.0 V | 193–270 | mA | C | [ASSUMPTION: η = 0.85] | ratio 1.40 = 33.6/24.0 (constant-power load) |
| 5.7 | Payload + cooler imaging power | 20.5 | W | C | 5.5 + 15.0 | — |
| 5.8 | v_ground / GSD / swath / matched line rate at 450 km | 7.137 km/s / 29.3 m / 239.9 km / 243.7 Hz | — | C | payload.yaml optics | payload.yaml derivation: 7.140, 29.3, 240, 243.8 |
| 5.9 | Same at 513 km | 7.039 km/s / 33.4 m / 273.5 km / 210.8 Hz | — | C | mission.yaml altitude | payload.yaml quotes 33.4 m, 273 km, ~211 Hz |
| 5.10 | Readout configured / matched at 513 km | 95.9 / 82.9 | Mbit/s | C | 244 Hz vs 210.8 Hz | 8192×4×12×244 = 95.9 (payload.yaml 96) |
| 5.11 | Along-track over-sampling; along-track sample | 15.7 %; 28.8 m | — | C | 244/210.8 | v_g/244 Hz by hand 7039/244 = 28.8 m |
| 5.12 | Physical raw frame vs ICD image | 100.7 MB vs 4 MiB (ratio 24) | — | C | 8192×4×12×2048 bit | payload.yaml quotes 100.7 MB |
| 5.13 | Slant range / FSPL at 5° | 2111.7 km / 165.79 dB | — | C | 513 km, 2200 MHz | link_budget_ladder.py prints the same |
| 5.14 | Atmospheric loss at 5° | 2.87 | dB | C | 0.5 × sin30/sin5 | ttc_basic docstring: 2.87 dB |
| 5.15 | C/N0, Eb/N0, required, margin (HIGH, Troll, 5°) | 80.64 / 29.57 / 3.60 / 26.0 | dB(Hz), dB | C | ttc.yaml, ground_stations.yaml | sim/tools/link_budget_ladder.py "26.0 dB"; O1 log 26.0 (asserted) |
| 5.16 | LOW rung margin at same geometry | 36.5 | dB | C | — | step 10.53 dB = 10log8 + 1.5 dB coding difference |
| 5.17 | HIGH margin at 450 km, slant range | 26.7 dB, 1944.5 km | — | C | — | +0.72 dB = 20log(2111.7/1944.5) − Δatm/derate unchanged |
| 5.18 | Margin after 10 dB power cut | 16.0 | dB | C | 26.0 − 10 | arithmetic |
| 5.19 | Dump time one 4 MiB image at 128 kbit/s | 262.1 | s | C | payload, ttc | O1 log 262.1 s |
| 5.20 | Wet-mass excess over CDS 12.00 kg | 0.378 (3.2 %) [0.40 (3.3 %) with the former module] | kg | C | prop.yaml; CDS Table 1 | by hand 12.0+0.378−12.00 |
| 5.21 | dΔv/dm_p at 1165 s, 12.378 kg [former: 208 s, 12.40 kg] | 923.0 m/s/kg (9.23 m/s per 10 g) [164.5 m/s/kg (1.64 m/s per 10 g)] | — | C | rocket equation derivative | finite difference of 7C capability agrees to 1 % |
| 5.22 | Interface register | 30 internal over 22/28 pairs (D 11, E 7, M 6, T 5, R 1); 7 external | — | C | REG/EXT lists from configs | D1 typical range 18–22 pairs |
| 5.23 | lbf→N factor; impulse missing | 4.4482; 77.5 % | — | C | 0.45359237 × 9.80665 | MCO-MIB: factor 4.45 |
| P5.1 | AOCS 15 W bus current | 0.625 / 0.446 | A | C | 24.0 / 33.6 V | — |
| P5.3 | UHF beacon at 5°: FSPL, C/N0, Eb/N0, margin | 151.76 / 63.64 / 33.64 / 31.5 | dB | C | ttc.yaml beacon block, flat 0.2 dB atm, no derate | — |
| P5.5 | Real-time HK share of LOW | 9.9 | % | C | 1588 bit/s (ttc.yaml) | ttc.yaml quotes 9.9 % |
| P5.6 | Impulse 0.80 mN × 1200 s; as lbf·s; error; Δv true/modelled | 0.960 N·s; 0.2158; 0.744 N·s; 77.6 / 17.4 mm/s | — | C | prop.yaml thrust; one 20-min arc | — |
| 5.24 | Thruster stated supply range against the bus; in-range band (rerun 2026-12-15) | 12–28 V on 24.0–33.6 V; line closed above 26.1 V (21.9 %), in range to 28.0 V (41.7 %); band 19.8 points; over-range up to 5.6 V | — | C | NPT30-SHEET [to be confirmed against the current datasheet]; simulation.yaml shed level | by hand (28.0 − 24.0)/0.096 = 41.7 % |
| 5.25 | S-band transceiver stated supply range against the bus; in-range band (rerun 2026-12-15) | 11–28 V on 24.0–33.6 V; line closed above 27.2 V (33.3 %), in range to 28.0 V (41.7 %); band 8.3 points | — | C | eps.yaml comment on the reference part [to be confirmed against the vendor datasheet]; simulation.yaml | 41.7 − 33.3 = 8.3 (rounded from 8.33) |
| 5.26 | Measured stack joint conductance quoted against the configured 0.6 W/K | about 0.04 W/K two-board stack; 0.0125 W/K per spacer; series range 0.0125–0.05 W/K per corner path | W/K | K (source) | PATADIA; EOSAT1_SERIES_BASELINE | not computed here; S2 owns the consequence |

# P2 Chapter 2 — number log

Scripts: `ch02_link_budget.py`, `ch02_cascade.py`, `ch02_doppler.py` (JSON alongside; Doppler curves in
`ch02_doppler_curves.npz`). Run 2026-12-01. Inputs: `orbit.yaml` (513.0 km, 6371.0 km, TLE), EXT E1–E3,
MC-PSA4 table, AD9361 NF 2 dB, [ASSUMPTION A1–A3] (ship 12.5 W, 3 dB feeder, 0 dBi; 3 dB polarisation;
required C/N 10 dB); [ASSUMPTION] cable 0.3 dB, SAW 2 dB, Class B 2 W, T_ant cases 1000/3000 K.

## Link budget and geometry (`ch02_link_budget.py`)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Earth central angle to horizon | 22.26 | deg | H2 |
| Ground radius / area / Earth fraction | 2475 / 1.901×10⁷ / 3.73 | km / km² / % | numerical cap integration (H2), 3×10⁻¹³ |
| Horizon slant range / nadir angle | 2608 / 67.74 | km / deg | tangent formula √((Re+h)²−Re²) identical |
| 5° elevation: ground radius / slant | 1978 / 2111 | km | — |
| 10° elevation: ground radius / slant | 1590 / 1726 | km | — |
| Area fraction inside 30° ring / below 10° | 9.2 / 58.4 | % | — |
| Outer 1500 km of ground range: nadir-angle span | 58.8–67.7 (8.9) | deg | — |
| T_LNA / T_sys / noise in 25 kHz | 54.7 / 344.7 / −129.2 | K / K / dBm | linear kTB: −129.2458 vs −129.2466 dBm |
| N₀; kT₀ | −173.2; −174.0 | dBm/Hz | — |
| Sensitivity (C/N 10 dB) | −119.2 | dBm | — |
| Budget rows (Table 2.3) | see script output | — | FSPL dB vs linear: 0.00 dB (H1) |
| Nadir − horizon | 14.12 | dB | 20 log(2608/513) = 14.12; same at 1090 MHz |
| Elevation 6 / 10 dB below nadir | 26.2 / 11.6 | deg | — |
| Class B horizon Pr / C/N / margin | −118.0 / 11.3 / 1.3 | dBm / dB / dB | 7.96 dB below Class A |
| Class B nadir Pr | −103.8 | dBm | — |
| Dynamic spread / strongest over noise / with pattern allowance | 22.1 / 33.4 / 37.7 | dB | — |
| Horizon C/N₀ / Eb/N₀ (9600 bit/s) | 63.2 / 23.4 | dB·Hz / dB | C/N + 10 log(B/R) = 23.4 |
| P2.6: −112 dBm → N, T_eq, NF_eq, C/N₀ | −122 dBm, 1828 K, 8.0 dB, 54.0 dB·Hz | — | — |
| T_ant 1000 K: margin; 3000 K: margin | 4.4; −0.2 | dB | — |
| T_ant for zero horizon margin | 2848 | K | — |
| LNA share of T_sys at 1000 K | 5.2 | % | — |
| M2084 benchmark (950 km, 1.6 dBi) | −111.2 vs −111.7 published | dBm | geometry and path chain |
| Horizon FSPL difference 505.8 vs 513 km | 0.06 | dB | — |

## Cascade (`ch02_cascade.py`)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| PSA4 at 161.975 MHz (log-f interpolation): gain / NF / OP1dB / OIP3 | 23.7 / 0.69 / 19.1 / 31.6 | dB / dB / dBm / dBm | data-sheet points 50 & 500 MHz bracket |
| Baseline T_sys / NF / noise / horizon C/N | 371.3 / 1.07 / −128.9 / 18.9 | K / dB / dBm / dB | noise-factor Friis = noise-temperature Friis (1.0734 dB) |
| Contributions cable / LNA / SAW / AD9361 | 20.7 / 58.6 / 0.8 / 1.2 | K | sum 81.3 K |
| SAW-first T_sys / NF / horizon C/N | 586.6 / 3.06 / 16.9 | K / dB / dB | — |
| SAW-first penalty | 1.99 | dB | ≈ insertion loss at T_ant = T₀ (limiting identity) |
| Ideal-filter T_sys | 370.1 | K | limiting case: filter behind LNA costs 1.2 K |
| Baseline vs LNA-only | 0.32 | dB | — |
| T_ant 100 K: baseline / SAW-first; penalty | 181.3 / 396.6; 3.40 dB | K | — |
| AD9361 behind LNA only | 0.72 | K | 169.6/235 |
| Cable 0.3 dB at 160 MHz, 290 K | 340.6 → 365.0 K, +0.30 dB | — | identity L·T_sys when T_ant=T₀ |
| Cable 0.3 dB at 1.6 GHz, 100 K | 172.7 → 198.6 K, +0.61 dB | — | — |

## Doppler (`ch02_doppler.py`)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| a / v | 6871.9 / 7.616 | km / km/s | O1 log a = 6871.9 km |
| ṙ_max | 7.048 | km/s | numeric pass: 5×10⁻¹⁰ |
| f_D max AIS / ADS-B | 3.81 / 25.6 | kHz | H3 |
| r̈ at TCA (overhead) | 0.1046 | km/s² | numeric pass: 5×10⁻⁷ |
| Doppler rate TCA AIS / ADS-B | 56.5 / 380 | Hz/s | — |
| 60° pass: f_D, rate (AIS) | 3.78 kHz, 49.5 Hz/s | — | — |
| 30° pass: f_D, rate (AIS / ADS-B) | 3.62 kHz, 30.9 / 208 Hz/s | — | — |
| 10° pass: f_D, rate (AIS) | 2.89 kHz, 16.3 Hz/s | — | — |
| Pass durations 90/60/30/10° | 702 / 698 / 671 / 544 | s | — |
| Doppler change in one AIS slot | 1.51 | Hz | 56.5 Hz/s × 26.67 ms |
| f_D / bit rate | 0.40 | — | — |
| SGP4 60°N 20°W: passes in 48 h / best elev / duration / f_D / rate | 20 / 69.4° / 679 s / ±3.85 kHz / 56.5 Hz/s | — | 1.1 % above closed form (rotation, altitude) |
| SGP4 mean pass / time in view per day | 491 s / 4909 s (5.7 %) | — | — |
| Earth surface speed equator / 60°N | 0.465 / 0.232 | km/s | — |

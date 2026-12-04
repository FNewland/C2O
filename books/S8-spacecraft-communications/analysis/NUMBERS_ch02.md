# S8 Chapter 2 — Numbers

Scripts (run 2026-12-01): `analysis/ch02_doppler.py` (SGP4 propagation of the `orbit.yaml` TLE, 48 h from epoch 2026-08-20 12:00 UTC, 2 s step, TEME → Earth-fixed by GMST, WGS-84 stations from `planning/ground_stations.yaml`; output `ch02_doppler.out`, series `ch02_doppler_series.npz`) and `analysis/ch02_frequency_plan.py` (output `ch02_frequency_plan.out`). Dependencies: numpy, pyyaml, sgp4 (MIT). No simulator code imported.

## Coherent turnaround (Worked Example 2.1)

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| 2025.0 × 240/221 | 2199.095 | MHz | C | matches NUMBERS.md N5 |
| 2200.0 × 221/240 | 2025.833 | MHz | C | N5 |
| Offset of configured downlink | −905 | kHz | C | ≫ TCXO error (±4.4 kHz), so not a tolerance |
| Ratio configured / 240/221 | 1.08642 / 1.08597 | — | C | by hand |

## Doppler (Worked Example 2.2)

| Quantity | Svalbard 85.5° | Inuvik 10.1° | Unit | Label |
|---|---|---|---|---|
| Passes above 5° in 48 h (five stations) | 103 | | — | C |
| Duration | 548 | 326 | s | C |
| Minimum range | 507.1 | 1706.3 | km | C |
| Max range rate | 7087 | 4249 | m/s | C |
| Max Doppler 2025.0 / 2200.0 / 437.5 MHz | 47.9 / 52.0 / 10.3 | 28.7 / 31.2 / 6.2 | kHz | C |
| Max Doppler rate 2200.0 / 2025.0 / 437.5 MHz | 790 / 728 / 157 | 235 / 217 / 47 | Hz/s | C |

Checks: (1) max range rate over all 103 passes 7094 m/s < orbital speed 7609 m/s; (2) closed-form overhead bound at 5° (non-rotating, 513 km) 7016 m/s → 51.5 kHz at 2200 MHz; propagated exceeds it by 1 % (TLE mean altitude ≈ 506 km per series baseline; Earth rotation); (3) closed-form zenith range acceleration v²R/((R+h)h) = 104.5 m/s² → 767 Hz/s at 2200 MHz; propagated 85.5° pass 790 Hz/s (+3 %, lower altitude and rotation); flat limit v²/h = 112.9 m/s²; (4) Doppler ratio between carriers equals frequency ratio.

## Bandwidth (Worked Example 2.4)

| Mode | Coded symbol rate | (1+α)Rs | 99 % bandwidth | Unit | Label |
|---|---|---|---|---|---|
| SAFE | 2304 | 3.11 | 2.69 | sym/s, kHz | C |
| LOW | 36 856 | 49.76 | 43.00 | sym/s, kHz | C |
| HIGH | 73 713 | 99.51 | 86.00 | sym/s, kHz | C |
| TC (assumed SRRC 0.35) | 4000 | 5.40 | 4.67 | sym/s, kHz | C, A |

99 %/(1+α)Rs = 0.864 (numerical integration of the raised-cosine PSD; check in ch04: Welch estimate of simulated QPSK 1.164 Rs vs analytic 1.167 Rs). Spectral efficiency 0.32 (SAFE, LOW), 1.29 (HIGH) bit/s/Hz. HIGH = 0.11 % of 90 MHz. Manual check: 3.1 / 49.8 / 99.5 kHz.

## Allocation edges and candidate pair (S8-DR-21)

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Downlink emission below 2200 MHz (HIGH) | 49.8 (54.2 with ±2 ppm TCXO) | kHz | C |
| Uplink emission below 2025 MHz (TC) | 2.7 (50.6 with Doppler pre-compensation) | kHz | C |
| Beacon clearance to 438 MHz edge (with TCXO) | 497.6 | kHz | C |
| Candidate pair | 2205.0 / 2030.4375 | MHz | C |
| Candidate clearances dl / ul | 4946 / 5387 | kHz | C |
| FSPL change of candidate dl / ul | 0.020 / 0.023 | dB | C |

## Oscillator budget (Worked Example 2.3)

| Quantity | Value | Unit | Label |
|---|---|---|---|
| TCXO ±2 ppm at 2025 / 2200 MHz | 4.05 / 4.40 | kHz | X (E5) |
| Ageing | 1 ppm/yr × 3 yr = 3 ppm → 6.08 / 6.60 kHz | — | A |
| Spacecraft receiver offset BOL / EOL | 51.9 / 58.0 | kHz | C |
| Margin to ±60 kHz BOL / EOL | 8.1 / 2.0 | kHz | C |
| Station search BOL / EOL | 56.4 / 63.0 | kHz | C |

## Beacon band move (S8-DR-23)

Path-loss change 20 log(437.5/f): +0.77 dB at 400.5 MHz, +0.75 dB at 401.5 MHz (C). UHF vs S-band FSPL difference 14.03 dB.

## Problem answers

2.2: 191.9 kHz, 2857 Hz/s; 2.3: ±11.2 kHz; 2.4: 2067.2708 MHz; 2.5: 1.0 Msym/s, 1.35 MHz, 1.17 MHz (script `problems` block).

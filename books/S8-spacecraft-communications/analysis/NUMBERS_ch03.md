# S8 Chapter 3 — Numbers

Scripts (run 2026-12-01; outputs `*.out` alongside): `ch03_downlink_budget.py` (core functions), `ch03_tsys_cascade.py`, `ch03_uplink_budget.py`, `ch03_pattern_margin.py`, `ch03_margin_statistics.py` (10⁶ samples, seeds fixed; samples `ch03_mc_samples.npz`), `ch03_problems.py`. Inputs: `ttc.yaml`, `ground_stations.yaml`, `orbit.yaml` (513 km, R 6371.0 km), manual/05_ttc.md §3.1, extensions E2, E4, E5. No simulator code imported.

## EIRP chain (WE 3.1)

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| PA output | 3.01 / 33.01 | dBW / dBm | C | 10 log 2 |
| After coax+SMA / switch / mismatch (E4) | 2.51 / 2.01 / 1.71 | dBW | X | E4 sums to 2.0 dB |
| Radiated EIRP (3.0 dBi) | 4.71 | dBW | C | — |
| Net incl. 0.7 dB modem loss vs config 6.0 − 2.0 | 4.01 vs 4.00 | dBW | C | agree to config rounding |
| Mismatch at VSWR 1.5 | 0.18 | dB | C | E4's 0.3 dB ↔ VSWR 1.70 (note to Ch 12) |

## Downlink (WE 3.3), 5° unless stated

| Quantity | Value | Unit |
|---|---|---|
| Slant range 5° / 10° / 90° | 2110.8 / 1726.3 / 513.0 | km |
| FSPL 2200 MHz 5° (handbook form) | 165.79 (165.79) | dB |
| FSPL 10°: 2200 / 2025 MHz | 164.04 / 163.32 | dB |
| Atmosphere 5° | 2.87 | dB |
| HIGH Troll: C/N0, Eb/N0, req, margin | 80.65, 29.57, 3.60, 25.97 | dB-Hz, dB |
| SAFE Iqaluit: C/N0, margin | 82.15, 50.05 | dB-Hz, dB |
| Margin table Table 3.2 | see `ch03_downlink_budget.out` `margins` | dB |
| Minimum over elevation, HIGH Troll | 5.0°, 25.97 | °, dB |
| Steps at 10° / 30° | 1.00 / 0.50 | dB |
| Nadir angle at 5°; Earth angular radius | 67.21; 67.74 | ° |

Checks: C/N0 route equals Eb/N0 route; manual tables (26.0/38.0/50.0 at 5°, 31.6 at 10°, 43.6 at 90°) reproduced to 0.05 dB (residual: manual tool uses R = 6378.137 km); rung differences 12.04 and 10.53 dB; manual's 164.0 dB at 10° correct for 2200 MHz, should be 163.3 dB at 2025 MHz.

## T_sys and G/T (WE 3.2)

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Nadir patch Earth fraction / T_A | 0.842 / 245.8 | — / K | C (A: T_Earth 290 K, T_sky 10 K) |
| Zenith patch Earth fraction / T_A | 0.030 / 18.3 | — / K | C |
| T_rx (NF 3.5 dB) | 359.2 | K | X (E5) |
| T_sys E5, receiver input / antenna port | 649.2 / 728.4 | K | C |
| G/T E5 | −25.62 | dB/K | C |
| T_sys with computed T_A, input / port; G/T | 609.9 / 684.3; −25.35 | K; dB/K | C |
| Manual 800 K: G/T | −26.03 | dB/K | C |
| E5 vs manual at port / naive | 0.41 / 0.91 | dB | C |
| Friis LNA 1.2 dB/18 dB + 10 dB stages | 133.7 K, NF 1.65 dB | — | A |
| With 1.8 dB ahead of LNA | 3.45 | dB | A |

Checks: zero loss gives T_A + T_rx; full Earth fill gives 290 K; pattern integral 1.05 × 4π (floor adds back power; ratio unaffected).

## Uplink (WE 3.6)

| Quantity | Value | Unit |
|---|---|---|
| FSPL 2025 MHz 5° | 165.07 | dB |
| C/N0, Eb/N0, margin (800 K) | 85.34, 49.31, 39.71 | dB-Hz, dB |
| Margin E5 T_sys (port) | 40.12 | dB |
| Margin zenith (800 K) | 54.37 | dB |
| Ground EIRP for 6 dB margin; gap to 53 dBW | 19.29; 33.71 | dBW; dB |
| 9 m / 7.3 m dish gain (η 0.55 A) | 43.02 / 41.21 | dBi |
| Full 200 W EIRP; implied back-off; HPA power for 53 dBW | 66.03; 13.03; 9.9 W | dBW; dB |
| Sensitivity (649.2 K, 4 kbit/s, 9.6 dB) | −124.86 | dBm |
| P_rx at receiver input 5° / zenith / zenith full HPA | −82.73 / −68.08 / −55.04 | dBm |
| Headroom to −50 dBm | 5.04 | dB |
| Above sensitivity at 5° | 42.12 | dB |
| Noise floor in 4 kHz | −134.46 | dBm |

Check: 42.1 dB above sensitivity = 40.1 dB margin (E5) + 2.0 dB implementation allowance; N3 (−84.2 dBm at port incl. implementation allowance) consistent.

## Pattern margin (WE 3.4, Fig 3.3)

q = 1.233; single patch 3.0 dBi at 58.6°. Nadir pass HIGH Troll: see Table 3.3 (`nadir_pass_high_troll`); min 24.39 dB at 5°; spread 16.16 (scalar) vs 21.24 dB (pattern). Sphere (switched pair): min −10 dBi near 87–93°; fraction < 3.0 dBi 0.521, < 0 dBi 0.297; worst margins Troll 5° HIGH/LOW/SAFE 12.97 / 23.51 / 35.55 dB; HIGH closes above −22.97 dBi. Check: q = 0 limit gives 3.01 dBi (N6).

## Statistics (WE 3.5)

| Case | Design | Worst | Design − RSS | Mean | σ | Mean − 2σ | Mean − 3σ | MC 2.275 % / 0.135 % |
|---|---|---|---|---|---|---|---|---|
| Downlink HIGH Troll 5° | 25.97 | 20.72 | 23.76 | 25.06 | 0.94 | 23.18 | 22.25 | 23.25 / 22.60 |
| Uplink 5° 800 K | 39.71 | 34.81 | 37.41 | 38.96 | 0.90 | 37.17 | 36.28 | 37.24 / 36.56 |

Tolerance values are [ASSUMPTION] (Tables 3.4, 3.5). Checks: MC mean and σ equal analytic to 0.01 dB; MC minimum of 10⁶ samples 21.71 dB > worst case. Correlated PA/feed case: σ 1.05 dB, mean − 2σ 22.92 dB.

## Beacon (WE 3.7)

EIRP 0.0 dBW; FSPL 151.76 dB; atm 1.15 dB; G/T −9.5 dB/K (with de-rate); C/N0 61.20 dB-Hz; margin 29.10 dB (30.60 without de-rate). Differences from SAFE Iqaluit: −6.00, +14.03, +1.72, −2.70, −28.00 → −20.95 dB; 50.05 − 20.95 = 29.10 (N4 check).

## Problem answers (`ch03_problems.py`)

3.1: 1726.3 km, C/N0 58.02 dB-Hz, margin 6.20 dB (A: G/T −15 dB/K, required 12.0 dB). 3.2: 917.1 K, −123.36 dBm. 3.3: −1.0 dB; −1.00 dB G/T (290 K), −1.50 dB (18.3 K). 3.4: 5.0°, 24.61 dB. 3.5: RSS 2.21 dB, worst −5.25 dB. 3.6: 64.8 % < 0 dBi, 76.0 % < 3.0 dBi. 3.7: 30.15 / 28.89 dB at 10°. 3.8: 29.96 dBi, 41.97 dBW, 28.68 dB. 3.9: σ 1.05 vs 0.94 dB; 22.92 vs 23.18 dB.

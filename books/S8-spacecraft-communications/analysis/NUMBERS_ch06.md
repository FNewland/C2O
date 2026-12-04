# S8 Chapter 6 — Numbers

Every computed number in `chapters/06_transceivers.md`. Scripts run 2026-12-01; outputs in `.out` / `.json`.

## Receiver — `ch06_receiver_spec.py`

Inputs: E5 (T_ant 290 K, front-end loss 0.5 dB, NF 3.5 dB, max input −50 dBm); `ttc.yaml` (2025.0 MHz, 4000 bit/s, 3.0 dBi, atm 0.5 dB at ≥ 30°, sin 30°/sin e below, pol 0.3, impl 2.0); `orbit.yaml` (513 km, 6371 km); N3 ground EIRP 53 dBW (66.0 dBW full); E2 peak 6.5 dBi; [ASSUMPTION] LNA input P1dB −20 dBm; [ASSUMPTION] line-up gains/NFs.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| T_rx | 359.2 | K | C | 290 (10^0.35 − 1) |
| T_sys at receiver input / antenna port | 649.2 / 728.5 | K | X/C | ratio = L = 1.122 |
| G/T at either plane | −25.62 | dB/K | C | two reference planes agree exactly |
| G/T with manual 800 K | −26.03 | dB/K | C | N3 −26.0 |
| Noise density / noise in 4 kHz | −170.48 / −134.46 | dBm/Hz, dBm | C | kT0 −174.0 dBm/Hz + 10 log(649.2/290) |
| Sensitivity (9.6 dB, 4 kbit/s) | −124.86 | dBm | C | N3/E5 −124.9 |
| Slant range 5°, FSPL 5° / zenith | 2110.8 km, 165.07 / 152.78 dB | — | C | N1 |
| Received power 5°, port / rx input | −84.23 / −84.73 | dBm | C | N3 −84.2 |
| Zenith nominal / full power + peak | −70.08 / −53.58 | dBm | C | — |
| Headroom to −50 dBm | 3.58 | dB | C | — |
| Dynamic range / signal span | 74.86 / 31.16 | dB | C | — |
| Margin over sensitivity at 5° | 40.12 | dB | C | equals Eb/N0 route margin 40.12 dB |
| Uplink C/N0 / Eb/N0 (cascade) | 85.74 / 49.72 | dB-Hz, dB | C | 800 K route 49.31 dB (diff 0.41 dB = G/T diff) |
| Line-up NF (LNA alone 1.60) | 2.11 | dB | A-based C | Friis, LNA dominates |
| Images (IF 70: 2165 / 1885; IF 140: 2305 / 1745) | — | MHz | C | f ± 2 IF |
| IF putting image on 2200 MHz | 87.5 | MHz | C | 175/2 |
| Diplexer rejection for blocking at 2 W | 63.0 | dB | C (A) | 33.0 − (−30) |

## Acquisition — `ch06_acquisition.py`

Inputs: orbit.yaml; 2025.0 / 2200.0 MHz; 5° mask; TCXO ±2 ppm (E5); [ASSUMPTION] ageing 1 ppm/yr; window ±60 kHz (E5); C/N0 85.7 dB-Hz; ζ = 0.707.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Orbital speed | 7609.4 | m/s | C | N5 7609 |
| Max Doppler 2025 / 2200 MHz | ±47.39 / ±51.48 | kHz | C | closed form = numerical; N5 47.4 / 51.5 |
| Max Doppler rate (overhead) | 705.6 | Hz/s | C | closed form v²R/(a h) = numerical derivative |
| Pass durations 90° / 30° / 10° | 562 / 521 / 338 | s | C | — |
| Max Doppler 30° / 10° passes | 43.76 / 27.89 | kHz | C | — |
| Max rate 30° / 10° passes | 386.0 / 203.2 | Hz/s | C | — |
| TCXO at 2025 / 2200 MHz | ±4.05 / ±4.40 | kHz | C | E5 quotes 4.4 at 2200 |
| TCXO after 3 y ageing | ±10.12 | kHz | C (A) | — |
| Window need BOL / EOL | ±51.44 / ±57.51 | kHz | C | — |
| Guard BOL / EOL | 8.56 / 2.49 | kHz | C | — |
| Pre-compensation residual, 1 s error | 706 | Hz | C (A) | 705.6 Hz/s × 1 s |
| Loop B_L 30 / 100 / 300: ωn | 56.6 / 188.6 / 565.7 | rad/s | C | 2B_L/(ζ+1/4ζ) |
| Phase error at 705.6 Hz/s | 79.38 / 7.14 / 0.79 | deg | C | ∝ 1/B_L² (ratio 100 between 30 and 300 Hz… 79.38/0.79 = 100) |
| Loop SNR | 70.9 / 65.7 / 60.9 | dB | C | 85.7 − 10 log B_L |
| Sweep time ±60 kHz | 471.2 / 42.4 / 4.7 | s | C (A: half max rate) | — |
| FFT: bin / bins / SNR / points | 100 Hz / 1200 / 65.7 dB / 2560 | — | C | — |
| Station surface speed max (O'Higgins) / Svalbard | 209 / 95 | m/s | C | ωE R cos(lat) |
| Rotation bound as % of max range rate | 2.97 | % | C | — |

## Phase noise, ranging, redundancy — `ch06_phase_noise.py`

Inputs: `rfsim.yaml` `phase_noise_linewidth_hz` 10; 4000 sym/s; C/N0 85.7 dB-Hz; `ttc.yaml` frequencies and `cmd_loss_switch_timeout_s`; [ASSUMPTION] λ = 2e-6/h; 51.5 contacts/day (power_budget.py); [ASSUMPTION] 1 Mchip/s.

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| Per-symbol phase step | 7.18 | deg rms | C | sqrt(2π·10/4000) |
| Required Eb/N0 with no phase error | 9.59 | dB | C | = ch05 uncoded |
| 10 Hz, B_L 100: rms / loss (small-angle) | 16.06° / 1.39 dB (0.34) | — | C | closed form var = numerical integral (0.0785) |
| 10 Hz, B_L 300: rms / loss | 9.27° / 0.15 dB (0.11) | — | C | var 0.0262 both routes |
| 1 Hz, B_L 300: loss | 0.012 | dB | C | — |
| 100 Hz at B_L ≤ 300 | error floor > 1e-5 | — | C | — |
| Coherent uplink for 2200 / DL from 2025 | 2025.833 / 2199.095 | MHz | C | N5 |
| Range-rate per Hz two-way at 2200 MHz | 68.1 | mm/s | C | c/(2f) |
| Range per ns delay | 0.150 | m | C | c/2 |
| One-way range per chip (1 Mcps) | 150 | m | C (A) | — |
| R single / cold pair (3 y) | 0.9488 / 0.99866 | — | C (A) | pair unreliability 1.34e-3 vs (λt)²/2 = 1.38e-3 |
| Contacts during 24 h timer | 51.5 | — | C | — |

## Problems and section estimates — `ch06_problems.py`

| Quantity | Value | Label |
|---|---|---|
| P1 IF 140: low LO 1885 / image 1745; high LO 2165 / image 2305 MHz | — | C |
| P2 NF with 1.2 dB diplexer / T_sys antenna port | 3.31 dB / 621 K | C |
| P3 rejection at 5 W | 67.0 dB | C |
| P4 sweep / FFT bins | 42.4 s / 1200 | C |
| P5 SDR extra energy | 3.16 Wh/orbit, 48 Wh/day | C |
| P6 range error 3 ns | 0.45 m | C |
| P7 5 y TCXO offset / window need / guard | 14.18 / 61.56 / −1.56 kHz | C |
| P8 λ = 5e-6/h: single / pair | 0.8768 / 0.9921 | C |
| Jitter SNR at 2025 MHz, 1 ps / 0.1 ps | 37.9 / 57.9 dB | C |
| Jitter SNR at 70 MHz, 1 ps / 0.1 ps | 67.1 / 87.1 dB | C |
| Processing gain 500 MHz → 4 kHz | 51.0 dB | C |
| Always-on receiver energy | 2.37 Wh/orbit | C (P5) |

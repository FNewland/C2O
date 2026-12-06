# P2 — RF Payloads: number log

Every computed number in the volume is produced by a script in `analysis/`, run, and recorded
here with its inputs and an independent check. Inputs are labelled **config** (read from
`sim/configs/eosat1/`), **O1 log** (read from `books/O1-spacecraft-mission-operations/NUMBER_LOG.md`),
**EXT** (EOSAT1_EXTENSIONS.md) or **[ASSUMPTION: …]**.

Run: `python3 analysis/00_baseline_check.py` (text) or `--json` (machine-readable; last output saved
as `analysis/00_baseline_check.json`). Date of run: 2026-12-01. C2O commit `77a9368`.

## Inputs read by 00_baseline_check.py

| Input | Value | Source |
|---|---|---|
| Mean geodetic altitude | 513.0 km | config `orbit.yaml` altitude_km |
| Earth radius (sim spherical) | 6371.0 km | config `orbit.yaml` earth_radius_km |
| Mean motion | 15.24 rev/day | config `orbit.yaml` tle_line2[52:63] |
| Semi-major axis (Kepler, from n, μ = 398 600.4418 km³/s²) | 6871.9 km | derived; O1 log gives 6871.9 km |
| Circular orbital speed | 7.616 km/s | derived |
| TM rungs | SAFE 1000, LOW 16 000, HIGH 128 000 bit/s | config `subsystems/ttc.yaml` tm_rate_tiers |
| Payload mass memory | 20 000 MB in 8 segments | config `subsystems/payload.yaml` |
| Passes per day, all stations | 51.5 | O1 log |
| Mean pass duration | 7.5 min | O1 log |
| Power, nominal worst-beta | gen 45.1 / load 22.9 / margin 22.2 W | O1 log |
| AIS frequency | 161.975 MHz (AIS 1) | EXT E1, ITU-M1371 |
| Spacecraft AIS antenna gain | 0 dBi | EXT E2 |
| LNA noise figure | 0.75 dB | EXT E3 (MC-PSA4) |
| Antenna temperature | 290 K | EXT E3 |
| Channel noise bandwidth | 25 kHz | EXT E3 |
| Ship transmitter | 12.5 W (40.97 dBm), 3 dB feeder loss, 0 dBi toward satellite | [ASSUMPTION: Class A at full power; feeder and gain chosen as typical, not from a standard] |
| Polarisation loss | 3 dB | [ASSUMPTION: linear ship whip vs linear spacecraft monopole of random relative orientation, same figure as EOSAT-1's UHF beacon budget in `ttc.yaml`] |
| Required C/N for AIS | 10 dB | [ASSUMPTION: GMSK at ~20 % PER, no collision; to be replaced by the PER curve of Ch. 14] |
| AIS payload DC power | 3.5 W | EXT E1 (estimated) |
| Decoded record size; messages per day | 48 B; 10⁶ /day | EXT E5; [ASSUMPTION: order of NorSat-class counts, not yet sourced] |
| IQ snapshot rate | 384 kB/s | EXT E5 |
| ADS-B what-if antenna | 3 dBi nadir patch | [ASSUMPTION: what-if only, not an extension] |

## Headline numbers

### H1 — AIS ship-to-EOSAT-1 link (Ch. 2, 6)

| Quantity | Value | Unit |
|---|---|---|
| Slant range to the horizon (0° elevation) | 2608 | km |
| Received power, nadir (513 km) | −95.9 | dBm |
| Received power, horizon | −110.0 | dBm |
| System noise temperature | 344.7 | K |
| Noise power in 25 kHz | −129.2 | dBm |
| C/N nadir / horizon | 33.4 / 19.3 | dB |
| Margin at horizon over 10 dB required C/N | 9.3 | dB |

*Method.* EIRP_ship − L_pol − FSPL(f, d) + G_sc; N = k + 10 log T_sys + 10 log B; T_sys = T_ant + 290(F − 1).
*Checks.* (a) FSPL computed in dB and by the Friis ratio in linear units: difference 0.00 dB.
(b) Limiting case: nadir − horizon = 14.12 dB = 20 log(2608/513), frequency-independent as expected.
(c) Benchmark: the same model on the ITU-M2084 geometry (950 km, 1.6 dBi at the horizon) gives
−111.2 dBm against the published −111.7 dBm (0.5 dB apart; M2084's line items are not reproduced one
by one, so this checks the geometry and path-loss chain, not the ship-side assumptions).

### H2 — EOSAT-1 footprint (Ch. 2, 6)

| Quantity | Value | Unit |
|---|---|---|
| Earth central angle to horizon | 22.26 | deg |
| Ground radius of footprint | 2475 | km |
| Footprint area | 1.901 × 10⁷ | km² |
| Fraction of Earth's surface | 3.73 | % |

*Method.* λ = arccos(Rₑ/(Rₑ + h)); A = 2πRₑ²(1 − cos λ), spherical Earth of the sim (6371 km).
*Check.* Numerical integration of the cap (200 001-point trapezoid): relative difference 3 × 10⁻¹³.

### H3 — Doppler (Ch. 2, 6, 7)

| Quantity | Value | Unit |
|---|---|---|
| Maximum range rate (horizon, overhead pass) | 7.048 | km/s |
| Maximum Doppler at 161.975 MHz | ±3.81 | kHz |
| Doppler span as a fraction of the 25 kHz channel | 30 | % |
| Maximum Doppler at 1090 MHz | ±25.6 | kHz |

*Method.* ṙ_max = v·Rₑ/(Rₑ + h), circular orbit, non-rotating Earth; f_D = f·ṙ/c.
*Check.* Simulated overhead pass with finite-difference range rate, visible arc only: 7.048 km/s,
relative difference 4 × 10⁻¹¹. Earth rotation (up to ±0.46 km/s at the equator, less at the high
latitudes where EOSAT-1 works) is neglected in both; Ch. 2 adds it with `smo_common`.

### H4 — ADS-B link and what-if footprint (Ch. 7)

| Quantity | Value | Unit |
|---|---|---|
| Noise in 2.6 MHz at 400 K (ITU-M2413 assumptions) | −108.4 | dBm |
| Aircraft EIRP implied by M2413 (25.7 dB C/N at 500 km, 11 dBi) | 53.45 | dBm |
| C/N at EOSAT-1 nadir with a 3 dBi patch [what-if] | 17.5 | dB |
| Largest slant range with C/N ≥ 9 dB | 1361 | km |
| Minimum ground elevation at that range | 16.6 | deg |
| Usable ground radius | 1215 | km |

*Method.* Back out EIRP from the published 500 km case, then apply the same chain at 513 km with 3 dBi.
*Check.* Benchmark: the model predicts 16.16 dB at 1500 km against the published 16.2 dB in ITU-M2413.
The noise floor −108.4 dBm also matches the published figure. Usable radius (1215 km) is about half the
AIS footprint radius (2475 km, H2).

### H5 — Payload data volume against the downlink (Ch. 5, 15)

| Quantity | Value | Unit |
|---|---|---|
| Contact time per day (51.5 × 450 s) | 23 175 | s |
| Daily downlink capacity at LOW | 46.4 | MB |
| Daily downlink capacity at HIGH | 370.8 | MB |
| Decoded AIS per day [ASSUMPTION rate] | 48.0 | MB |
| Decoded AIS as share of LOW / HIGH capacity | 104 / 13 | % |
| Raw IQ snapshot volume per orbit | 2177 | MB |
| Orbits of continuous IQ capture to fill the 20 000 MB store | 9.2 | orbits |

*Method.* passes × mean pass × rate / 8; capacity excludes RS(255,223) and frame overhead and assumes
every pass is used at the stated rung. HIGH is ground policy above 10° elevation (42.5 passes/day ≥ 10°
in the O1 log), so the HIGH figure is an upper bound; Ch. 5 refines it.
*Checks.* (a) Per-pass volume × passes gives the same 370.8 MB. (b) Independent: 23 175 s/day of
contact is 26.8 % of a day, the O1 log's contact duty for all stations (26.8 %), so overlapping passes
do not inflate the sum noticeably.
*Review note (2026-12-03).* Check (b) does not hold: Chapter 5 (WE5.1) finds 3015 s/day of station overlap, so the union of contacts at 5° is 19 775 s (22.9 %), and the O1 contact duty is itself a sum over stations. With overlap, the 10° HIGH policy and frame and housekeeping overhead the HIGH payload capacity is 196.4 MB/day and the LOW 30.9 MB/day; decoded AIS takes 24.4 % of HIGH. This is finding P2-DR-06 (Appendix F); the H5 values above are kept as the drafting record pending the author's ruling.

### H6 — Power with the AIS payload (Ch. 1, 15)

| Quantity | Value | Unit |
|---|---|---|
| Orbit-average margin, nominal worst-beta, with E1 continuous | 18.7 | W |
| Margin ratio (generation / load) with E1 | 1.71 | — |
| Energy per orbit drawn by the AIS payload | 5.51 | Wh |

*Method.* margin − P_AIS; ratio = gen / (load + P_AIS).
*Check.* Reference case in the O1 log: the existing `nominal_imaging` profile adds 3.6 W to `nominal`
and has ratio 1.70 with zero load-shed events; the AIS payload (3.5 W) sits at the same point.

## Supporting numbers

### S1 — Field-of-view clearance of the E2 monopoles (Ch. 3)

| Pair | Minimum angle from sensor boresight | Half-FOV |
|---|---|---|
| +X monopole vs st1 / st2 / imager | 124.1° / 117.9° / 93.7° | 6.0° / 6.0° / 14.9° |
| +Z monopole vs st1 / st2 / imager | 19.5° / 39.9° / 164.9° | 6.0° / 6.0° / 14.9° |
| Monopole length (λ/4 at 161.975 MHz) | 0.4627 m | |

*Method.* Sample 400 points along each monopole; angle between sensor boresight and the vector from
the sensor to each point (`geometry.yaml` positions and boresights). *Check.* By hand for the +Z
monopole tip against st1: lateral offset 0.163 m, height 0.463 m, atan(0.163/0.463) = 19.4°.

## Assumptions register

| ID | Assumption | Basis | Replace with |
|---|---|---|---|
| A1 | Ship EIRP 37.97 dBm (12.5 W, −3 dB feeder, 0 dBi) | Typical Class A installation | Measured ship antenna patterns from an open source |
| A2 | 3 dB polarisation loss | Same figure as EOSAT-1's UHF beacon budget | Ch. 3 pattern-and-polarisation analysis |
| A3 | Required C/N 10 dB | GMSK textbook figure at ~20 % PER | PER curve from `ch14_per_curve.py` (Ch. 14: 20 % PER at C/N 9.9 dB for the realistic demodulator, which supports the 10 dB figure) |
| A4 | 10⁶ decoded AIS messages per day | Order of magnitude for NorSat-class receivers | An open published daily count |
| A5 | 3 dBi ADS-B patch | What-if only | — |

## Chapter number logs (merged at review, 2026-12-03)

The per-chapter number logs written while drafting, appended by chapter. The files in `analysis/` remain the working copies; values were rerun at review on 2026-12-03 and agree with the scripts (see REVIEW.md). Worked-example labels follow the chapter numbering after review (REVIEW.md lists the renumbering).

<!-- merged from analysis/NUMBERS_ch01.md -->
### P2 Chapter 1 — number log

Script: `analysis/ch01_resource_envelope.py` (JSON: `ch01_resource_envelope.json`). Run 2026-12-01.
Inputs: O1 `NUMBER_LOG.md` power rows (from `sim/tools/power_budget.py`, EOL), `subsystems/eps.yaml`,
`payload.yaml`, `prop.yaml`, `ttc.yaml`, `geometry.yaml`, `simulation.yaml`, `orbit.yaml`; EXT E1 (3.5 W),
E4, E5 (48 B), E6 (0.30 kg); [ASSUMPTION A4] 10⁶ messages/day.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Margin / ratio, nominal worst-beta, with AIS | 18.7 / 1.71 | W / — | gen 45.1, load 22.9 (O1 log) + 3.5 (E1) | gen − (load + P) = 18.7 W directly; equals NUMBERS H6; flown `nominal_imaging` increment 3.6 W gives 1.70 |
| Margin / ratio, nominal worst-beta, bus only | 22.2 / 1.97 | W / — | O1 log | ratio printed in O1 log (1.97) |
| Margin / ratio, nominal max-eclipse, with AIS | 20.6 / 1.78 | W / — | gen 47.0, load 22.9 | direct gen − load |
| Margin / ratio, imaging + AIS, worst-beta | 15.1 / 1.50 | W / — | load 26.5 + 3.5 | direct |
| Imaging + AIS load, max-eclipse (P1.1) | 29.9 (margin 17.1, ratio 1.57) | W | load 26.4 + 3.5 | direct |
| Imaging increment flown | 3.6 | W | 26.5 − 22.9 | O1 log rows |
| AIS energy per orbit | 5.51 | Wh | 3.5 W × 94.49 min | equals H6 check value |
| Orbit period | 94.49 | min | 15.24 rev/day | 1440/15.24 |
| Largest added load at ratio 1.10 (P1.7) | 18.1 | W | 45.1/1.10 − 22.9 | five AIS payloads = 17.5 W < 18.1 W |
| Two LNAs (E1 bottom-up) | 0.56 | W | 2 × 5 V × 56 mA (MC-PSA4) | one LNA 0.28 W |
| Allowance left for RFIC + FPGA | 2.94 | W | 3.5 − 0.56 | Ch. 5 bottom-up (pending) |
| AIS / imager power | 0.64 | — | 3.5 / 5.5 W | — |
| Segment size | 2500 | MB | 20 000 / 8 | — |
| Decoded AIS per day / per orbit | 48.0 / 3.15 | MB | 48 B × 10⁶ [A4]; /15.24 | — |
| Days of AIS in segment 7 | 52.1 | days | 2500 / 48 | via per-orbit route: 52.08 |
| Variant dry / wet mass | 12.3 / 12.678 | kg | 12.0 / 12.378 + 0.30 (iodine baseline; 12.7 before 2026-12-04) | — |
| Excess over CDS 12.00 kg | 0.678 | kg | 12.678 − 12.00 | — |
| Unmodelled mass | 1.10 (0.77 + 0.33 saved by the iodine unit) | kg | 12.0 − 10.90 | iodine baseline note §3.3 |
| Face areas ±X / ±Y / ±Z | 0.0827 / 0.0366 / 0.0226 | m² | `geometry.yaml` bus size | 0.226×0.366 etc. |
| λ at 161.975 MHz; λ/4 | 1.851; 0.4627 | m | c/f | S1 in NUMBERS.md (0.4627 m) |
| Bus Z / λ (AIS) | 0.198 | — | 0.366/1.851 | — |
| Aperture limit at 1575.42 MHz, ±Z / ±X face | 8.9 / 14.6 | dBi | 4πA/λ² | Ch. 3 script gives same values |
| Daily capacity LOW / HIGH | 46.4 / 370.8 | MB | 51.5 × 450 s × rate / 8 | equals H5 |
| AIS share of LOW / HIGH | 104 / 13 | % | 48 / 46.35; 48 / 370.8 | H5 |
| Images per day at HIGH capacity | 92.7 | — | 370.8 / 4 MB | — |
| Contact duty | 26.8 | % | 51.5 × 7.5 / 1440 | O1 log 26.8 % |
| P1.5: rate filling one segment in 7 days | 357.1 MB/day; 7.44 × 10⁶ msg/day; 96 % of HIGH | — | 2500/7 | — |
| P1.8: equal-spacing cycle / gap / mean wait | 27.96 / 20.46 / 10.23 | min | 1440/51.5 | O1 median gap 33.3 min (clustered passes) |

<!-- merged from analysis/NUMBERS_ch02.md -->
### P2 Chapter 2 — number log

Scripts: `ch02_link_budget.py`, `ch02_cascade.py`, `ch02_doppler.py` (JSON alongside; Doppler curves in
`ch02_doppler_curves.npz`). Run 2026-12-01. Inputs: `orbit.yaml` (513.0 km, 6371.0 km, TLE), EXT E1–E3,
MC-PSA4 table, AD9361 NF 2 dB, [ASSUMPTION A1–A3] (ship 12.5 W, 3 dB feeder, 0 dBi; 3 dB polarisation;
required C/N 10 dB); [ASSUMPTION] cable 0.3 dB, SAW 2 dB, Class B 2 W, T_ant cases 1000/3000 K.

#### Link budget and geometry (`ch02_link_budget.py`)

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

#### Cascade (`ch02_cascade.py`)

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

#### Doppler (`ch02_doppler.py`)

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

<!-- merged from analysis/NUMBERS_ch03.md -->
### P2 Chapter 3 — number log

Scripts: `ch03_antennas.py` (footprint grids in `ch03_footprint.npz`), `ch03_fov_clearance.py`. Run 2026-12-01.
Inputs: `geometry.yaml`, `orbit.yaml`, `ttc.yaml` beacon, EXT E2, H1 link model; [ASSUMPTION] monopole
pattern = half-wave dipole along its axis (2.15 dBi peak); ship whip = vertical half-wave dipole (refinement
case only); 60 % aperture efficiency where stated; EOP-ICEYE panel 3.2×0.4 m at 9.65 GHz.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| λ/4 at 161.975 / 437.5 MHz | 0.4627 / 0.1713 | m | config UHF element 0.17 m (0.8 %) |
| AIS monopole in UHF / S-band wavelengths | 0.675 / 3.40 | λ | — |
| Short / half-wave dipole directivity | 1.76 / 2.15 | dBi | numerical integration = closed form |
| Polarisation: mean / median / mean-of-dB loss | 3.01 / 3.01 / 6.02 | dB | analytic E[cos²]=½, E[ln cos²]=−2 ln 2 |
| P(loss>10 dB) / P(>20 dB) | 20.5 / 6.4 | % | analytic 1−(2/π)acos√x |
| Both of two independent >10 / >20 dB | 4.2 / 0.41 | % | squares |
| Mismatch loss at RL 6 / 10 / 15 / 20 dB | 1.26 / 0.46 / 0.14 / 0.04 | dB | — |
| Effective area 0 dBi @162 MHz; 3 dBi @2200 MHz | 0.273 m²; 29.5 cm² | — | — |
| Aperture limit ±Z / ±X face at 1575.42 MHz | 8.9 / 14.6 | dBi | ch01 script |
| Half-λ spacing at 1575.42 MHz | 95.1 | mm | — |
| ICEYE panel gain / az / el beamwidth | 42.2 / 0.556 / 4.45 | dBi / deg / deg | beam solid angle 4π/(θθ) = 42.2 dBi |
| Half-λ at 9.65 GHz; elements full array | 15.5 mm; ≈5300 | — | — |
| End-fire length for 10 dBi at 1090 MHz | 0.688 (2.5 λ) | m | — |
| 0.10 m reflector at 183.31 GHz: gain / HPBW / footprint | 43.5 / 1.14 / 10.3 | dBi / deg / km | — |
| Isoflux requirement at limb | 14.12 | dB | = H1 nadir−horizon |
| +Z gain at limb; +X gain at along-track limb | 1.19; −8.07 | dBi | by hand from pattern at 112.26° and 22.26° |
| Footprint min Pr: iso / +X / diversity | −109.9 / −118.0 / −108.7 | dBm | grid to 0.99999 η_max; exact horizon −110.0 |
| Spread iso / +X / diversity | 14.1 / 24.3 / 15.0 | dB | — |
| Area ≥ iso horizon level: +X / +Z / diversity | 65.2 / 99.8 / 100 | % | area-weighted |
| Diversity worst vs iso horizon | +1.19 | dB | at along-track limb |
| Diversity min gain / location / area ≥ 0 dBi | −1.89 dBi / η 45.0°, φ 0°, 536 km / 95.3 % | — | both at 45° from axis: by hand −1.89 |
| Ship dipole gain at 10 / 30 / 60° elevation | 1.96 / 0.39 / −5.43 | dBi | — |
| Diversity + ship: max / min (elev < 85°) | −98.1 / −114.7 | dBm | — |
| Tilt −X 20°: div. min gain / worst vs iso horizon / area ≥0 dBi | −4.07 dBi / −1.39 dB / 71.4 % | — | — |
| Tilt +Y 12°: div. min gain / worst vs iso horizon / area ≥0 dBi | −1.89 dBi / +0.16 dB / 93.6 % | — | — |

#### FOV clearance (`ch03_fov_clearance.py`)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| +X monopole vs st1/st2/imager | 124.1 / 117.9 / 93.7 | deg | golden-section = sampled; = NUMBERS S1 |
| +Z monopole vs st1/st2/imager | 19.5 / 39.9 / 164.9 | deg | hand: atan(0.163/0.463) = 19.46° |
| +Z inside st1 25° cone: from / length | 0.351 / 0.112 | m | — |
| Lateral offset needed (vertical, 25°) / available on +Z face | 0.216 / 0.189 | m | — |
| Min tilt toward −X clearing 25° | 10.6 | deg | — |
| 20° tilt toward −X: st1 / st2 | 31.7 / 47.8 | deg | — |
| Min tilt toward +Y clearing 25° | 6.8 | deg | — |
| 12° tilt toward +Y: st1 / st2; wing-sweep clearance | 29.4 / 29.8; 0.123 m | deg | wing panels reach 0.171 m from Y axis |
| Nadir option vs imager | 12.0 (half-FOV 14.9) | deg | — |
| Monopole Z root to zenith S-band patch | 0.091 m (0.67 λ at 2200 MHz) | — | — |
| UHF dipole to monopole Z / X | 0.096 m (0.14 λ) / 0.316 m (0.46 λ) | at 437.5 MHz | λ/2π = 0.109 m |

<!-- merged from analysis/NUMBERS_ch04.md -->
### P2 Chapter 4 — number log

Script: `ch04_front_end.py` (JSON alongside). Run 2026-12-01. Inputs: `ttc.yaml` (beacon 437.5 MHz, 1.0 W,
1000 bit/s, SID 11 28 B / 30 s; S-band 2200 MHz, 2.0 / 5.0 W; band 435–438 MHz), MC-PSA4 table and absolute
maxima, series baseline OBC clock 80 MHz, `obdh.yaml` 12 ppm, ch02 baseline T_sys 371.3 K.
[ASSUMPTION] isolation beacon→LNA 20 dB, S-band→LNA 30 dB; SAW stopband 40 dB; LPF passband loss 0.3 dB,
stopband capped at 50 dB; LO phase noise −100 dBc/Hz at 25 kHz (P4.1), −150 dBc/Hz far-out; TCXO ±2 ppm;
image-band signal −60 dBm; LNA-B (P4.3) NF 1.5 dB, G 15 dB, OIP3 40 dBm.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| LNA @162 MHz: IP1dB / IIP3 | −3.6 / 7.8 | dBm | OP1dB−G+1; OIP3−G |
| LNA @437.5: gain / IP1dB | 22.3 / −2.0 | dB / dBm | — |
| LNA @2200: gain / IP1dB | 12.6 / 9.2 | dB / dBm | — |
| LNA @1090: NF / gain / OIP3 | 0.78 / 17.8 / 33.4 | — | — |
| Beacon key time / duty / keys per day / slots per key | 0.224 s / 0.75 % / 2880 / 8.4 (≤10) | — | 28×8/1000 |
| Beacon at LNA: level / over IP1dB / below abs max | +10.0 / +12.0 / 7.0 | dBm / dB / dB | — |
| S-band 2 W / 5 W at LNA, vs IP1dB | +3.0 (−6.2) / +7.0 (−2.3) | dBm (dB) | — |
| Isolation for 10 dB backoff: beacon / S-band 2 W / 5 W | 42.0 / 33.8 / 37.7 | dB | — |
| Pre-LNA rejection needed: beacon / S-band 5 W | 22.0 / 7.7 | dB | — |
| IM3 hand vs two-tone simulation (−60/−40/−30 dBm) | agree to 1×10⁻⁷ dB | — | numerical FFT of cubic amplifier |
| SFDR (25 kHz, floor −128.9 dBm) | 91.2 | dB | IM3 at Pin_SFDR = floor (0.0 dB) |
| Pin at SFDR / compression DR | −37.7 / 125.3 | dBm / dB | — |
| IM3 of two nadir ships | −303 (174 dB below floor) | dBm | — |
| IM product grid (gcd) | 12.5 | MHz | — |
| Spur hits order ≤7 in AIS/LR/ADS-B bands; within 25 MHz | 0; 0 | — | brute-force loop: 0 |
| Tunable-band hits (order ≤5, AIS 1/2) | 0 | — | — |
| Nearest grid points: 162.5 MHz (order 78), 1087.5 MHz (order 100) | 0.525 / −2.5 | MHz | Diophantine 35m+176n=k |
| OBC 2nd harmonic: to AIS 1 / AIS 2 / ch 76 | 1.975 / 2.025 / 3.175 (79 channels) | MHz | — |
| OBC 13th / 14th harmonic vs 1090 | −50 / +30 | MHz | — |
| P4.1 reciprocal mixing: rel / max blocker / nadir ship | −56.0 dB / −72.9 dBm / −151.9 dBm | — | — |
| P4.2 LO / image high; low | 172.675 / 183.375; 151.275 / 140.575 | MHz | f ± 2 IF |
| P4.2 rejection needed | 60.0 | dB | — |
| P4.3 PSA4: T_sys / floor / IIP3 / SFDR | 346.9 K / −109.0 / 15.6 / 83.1 | — | — |
| P4.3 LNA-B: T_sys / floor / IIP3 / SFDR | 409.6 K / −108.3 / 25.0 / 88.9; +0.72 dB | — | — |
| IRR 0.1 dB/0.5°; 0.2 dB/1°; 0.5 dB/3° | 42.8; 36.8; 28.2 | dB | small-error 4/(ε²+φ²): 36.7 dB |
| LPF (7th-order Butterworth, 230 MHz): att @162 / 437.5 / 2200 | 0.03 / 39.1 / 137 (cap 50) | dB | — |
| Order for 22 dB at beacon; its att @162 / @437.5 | 4; 0.26 / 22.4 | dB | — |
| With LPF: beacon at LNA / backoff | −29.1 / 27.1 | dBm / dB | — |
| With LPF: S-band 5 W at LNA / backoff | −43.0 / 52.3 | dBm / dB | — |
| With LPF: T_sys / penalty / horizon C/N / margin | 397.9 K / 0.30 dB / 18.6 / 8.6 | — | loss at T₀ costs its own value |
| P4.4 max LPF loss for 400 K / slope | 0.32 dB / 0.92 K per 0.01 dB | — | bisection |
| Level diagram beacon (no LPF): LNA in / out / RFIC | +9.7 / sat. 20.3 / −19.7 | dBm | crude saturation at P1dB+1 |
| Level diagram beacon (LPF): LNA in / out / RFIC | −29.4 / −7.1 / −47.1 | dBm | — |
| Reciprocal mixing of beacon (far-out −150 dBc/Hz): at RFIC / at antenna / below floor | −153.1 / −174.2 / 45.3 | dBm / dBm / dB | gain ahead 21.1 dB |
| TCXO ±2 ppm at 162 MHz; OBC 12 ppm at 162 MHz | 324 / 1944 | Hz | — |

<!-- merged from analysis/NUMBERS_ch05.md -->
### P2 Chapter 5 — number log

Script: `ch05_adc_sdr.py` (helper `ch05_orbit_util.py`: SGP4 from `orbit.yaml` TLE, GMST rotation, WGS-84 sites).
Output `ch05_adc_sdr.json`. Run 2026-12-01. Inputs: `orbit.yaml` (TLE, five stations, 5° masks); `subsystems/ttc.yaml`
(LOW 16 000, HIGH 128 000 bit/s, HIGH min elevation 10°, HK 1378.5 bit/s user / 1588 bit/s channel from the file's comment,
TC 4000 bit/s); `subsystems/payload.yaml` (20 000 MB, 8 segments); EXT E1, E4, E5, E7; NUMBERS H1, H3; AD9361 data sheet
Rev. G Table 5 (265 mA on 1.3 V, 2RX 5 MHz, 800 MHz); MC-PSA4 (56 mA at 5 V).

Assumptions: [ASSUMPTION A4] 10⁶ messages/day; headroom 12 dB; ENOB 10 for the non-ideal rows; RFIC interface 0.05 W;
FPGA 1.5 W active, 0.5 W idle; memory/TCXO/MCU 0.3 W; conversion efficiency 85 %; SEU: 30 Mbit configuration, 10 %
essential, 10⁻⁷ upsets/bit/day (D3 owns the physical value); 80 % usable SDR bandwidth (Ch 8 only).

#### A. Contacts and downlink capacity (WE5.1)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Passes per day, 5° masks | 51.5 | /day | O1 log 51.5; per-station counts equal O1 log exactly |
| Passes with max elevation ≥ 10° | 42.0 | /day | O1 log 42.5 (10 s step, window ends) |
| Mean pass | 7.38 | min | O1 log 7.5 |
| Sum of pass durations | 22 790 | s/day | — |
| Union contact ≥ 5° / ≥ 10° | 19 775 (22.9 %) / 14 320 (16.6 %) | s/day | overlap 3015 s/day = sum − union |
| Frame efficiency η | 0.868 | — | 1378.5/1588 |
| Payload user rate LOW / HIGH | 12.5 / 109.7 | kbit/s | ηR − 1378.5 |
| Capacity LOW (all contact) / HIGH (≥ 10°) | 30.9 / 196.4 | MB/day | per-pass route reproduces H5 370.8 MB upper bound |
| Data ladder: decoded / soft bits / snippets / continuous IQ | 48 / 256 / 5120 / 33 178 | MB/day | dimensional |
| Decoded share of LOW / HIGH | 155 / 24.4 | % | — |
| Soft bits / snippets / IQ share of HIGH | 130 % / 26× / 169× | — | — |
| IQ per orbit; orbits to fill 20 000 MB | 2177; 9.19 | MB; orbits | = H5 |
| Segment 2500 MB holds decoded AIS | 52.1 days / 794 orbits | — | 2500/48 |
| IQ seconds/day in 20 % of HIGH; duty | 102; 0.12 % | s; — | — |
| Snippet fraction affordable after decoded | 2.9 | % | — |
| Decoded duty fitting LOW | 64 | % | 30.9/48 |
| Image 4 MiB at 128 kbit/s / at user rate | 262.1 / 306 | s | config comment 262.1 s |
| AIS day in image equivalents | 11.4 | images | — |
| 32-byte record share of HIGH | 16.3 | % | — |
| 4 MB bitstream uplink; passes | 8000; 18.1 | s; passes | — |

#### B. Sampling and ADC (WE5.2)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Min complex / real rate, AIS 1+2 with Doppler | 82.6 / 165.2 | kS/s | 50 + 2(12.5+3.81) kHz |
| Bandpass windows (156–163 MHz): n=2, 3, 8, 21, 23 | 163–312; 108.67–156.0; 40.75–44.57; 15.52–15.60; 14.17–14.18 | MS/s | n_max = 23 |
| n=23 window width; half-width fraction | 7.9 kHz; 0.028 % | — | — |
| Chosen fs; aliases AIS1/AIS2/ch75/ch76 | 42.66; 8.668/8.618/13.868/13.818 | MS/s; MHz | direct aliasing |
| Sampled band edges; zone-7 / zone-9 overlay bands | 7.64–14.64; 135.6–142.6 / 178.3–185.3 | MHz | aliasing of overlay edges returns 7.64/14.64 MHz |
| Jitter-limited SNR at 162 MHz, 1 ps / 10 ps | 59.8 / 39.8 | dB | −20 log(2πfσ) |
| Noise in 25 kHz (344.7 K) | −129.2 | dBm | H1 |
| Strongest signal (nadir + 2.15 dBi); in-band spread | −93.75; 16.25 | dBm; dB | — |
| Required ADC SNR in 25 kHz | 57.5 | dB | limiting case 35.5 dB without headroom/margin |
| ADC SNR in 25 kHz: ideal 12b @61.44, ENOB10 @61.44, ENOB10 @1.92, ideal 8b @1.92, ideal 16b @10 | 104.9, 92.9, 77.8, 65.8, 121.1 | dB | 6.02N+1.76 = 74.0 dB for 12 bit |
| Processing gain 61.44 MS/s → 48 kS/s | 31.1 | dB | — |
| Min ENOB at 1.92 MS/s | 6.6 | bits | — |
| Noise rise, ADC 10 dB below | 0.41 | dB | 10 log 1.1 |

#### C. DDC, processing, power, SEU

| Quantity | Value | Unit | Check |
|---|---|---|---|
| CIC R=10, N=4 at 1.92 MS/s: droop at 12.5 kHz | −0.24 | dB | DTFT of 37-tap impulse response: equal to 2×10⁻¹⁵ dB |
| CIC worst alias band attenuation (179.5 kHz) | −92.3 | dB | — |
| CIC bit growth | 13.3 | bits | N log2 R |
| MAC/s per channel; 4 ch; 8 ch | 18.7 M; 74.9 M; 149.8 M | MAC/s | itemised sum |
| Power: LNAs / RFIC / IO / FPGA / mem | 0.56 / 0.34 / 0.05 / 1.50 / 0.30 | W | — |
| Sum; from EPS line at 85 % | 2.75; 3.24 | W | inside E1 class estimate |
| Margin to E1 3.5 W | 0.26 (8.0 %) | W | — |
| FPGA power reaching 3.5 W | 1.72 | W | — |
| STANDBY power | 0.94 | W | — |
| Upsets/day; essential/day; MTBF essential | 3; 0.3; 80 | /day; /day; h | — |
| Fraction corrupted, 60 s scrub; messages lost/day | 1.04×10⁻⁴; 104 | —; /day | λT/2 |
| Scrub read rate | 0.5 | Mbit/s | 30 Mbit/60 s |

<!-- merged from analysis/NUMBERS_ch06.md -->
### P2 Chapter 6 — number log

Script: `ch06_ais.py` (helper `ch05_orbit_util.py`). Output `ch06_ais.json`. Run 2026-12-01; seeded random numbers
(20261201) make Monte Carlo results reproducible. Inputs: `orbit.yaml` (513.0 km, 6371.0 km, TLE, stations); ITU-M1371 slot
structure (2250 slots/min, 256 bits, 24-bit buffer, 9600 bit/s, BT 0.4); ITU-M2084 (ΔT ≈ 7 s Class A mean, τ 26.7 ms,
k ≈ 1.6, 818 s visibility, 950 km, D/U 10 dB, 1420 ships at 80 %); H1 (EIRP 37.97 dBm, T_sys 344.7 K, 3 dB pol); Ch 3
half-wave monopole pattern (2.15 dBi); ERIKSEN2019 Table 3–4 values.

Assumptions: ship scenarios 150 / 1500 / 3000 in view; random independent polarisation per antenna per message (Faraday
rotation); message 27 at one per 3 min per long-range channel, 160 transmitted bits; target 70° N 135° W (choice).

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Slot / transmission / guard | 26.67 / 24.17 / 2.50 | ms | 256 bits at 9600 bit/s |
| Guard as range | 750 | km | — |
| Delay nadir / horizon / spread (513 km) | 1.71 / 8.70 / 6.99 (67 bits) | ms | — |
| Delay spread at 950 km | 8.86 | ms | — |
| Ships for full channel load at 7 s | 525 | ships | 2250/4.286 |
| M.2084 formula reproduction (80 %) | 1405 (−1.0 % vs 1420) | ships | published 1420 |
| This model at 950 km (80 %) | 1527 (+7.5 %) | ships | published 1420; geometric k 1.48 vs 1.6 |
| Swath-mean visibility 950 / 513 km; max 513 km | 821 / 559; 703 | s | M.2084 818 s |
| Overlap factor k at 513 km | 1.36 | — | — |
| 80 % capacity at 513 km; without capture | 1542; 1505 | ships | — |
| Single-message success, analytic vs Monte Carlo (40 000), 500 / 1500 ships | 0.2887 vs 0.2893; 0.0262 vs 0.0262 | — | Monte Carlo |
| Scenario Arctic 150: p_msg / P_d | 0.688 / > 0.9999 | — | limit N→1 gives 1 |
| Scenario N. Atlantic 1500: p_msg / P_d | 0.026 / 0.826 | — | — |
| Scenario 3000: p_msg / P_d | 0.0011 / 0.078 | — | — |
| Altitude where N. Atlantic density (7.9×10⁻⁵ km⁻²) hits 80 % | 528 | km | — |
| Footprint area ratio 950/513 | 1.74 | — | — |
| Message 27: transmission / guard | 16.7 / 10.0 | ms | guard > 6.99 ms spread |
| Message 27 p_msg / P_d at 1500; P_d at 3000 | 0.80 / > 0.9999; 0.998 | — | — |
| Diversity (MC 30 000): success X / Z / XZ at 150 | 0.636 / 0.654 / 0.752 (×1.18) | — | — |
| at 1500 | 0.0448 / 0.0348 / 0.0599 (×1.34) | — | fixed-pol case ×1.00 |
| at 3000 | 0.0028 / 0.0016 / 0.0038 (×1.33) | — | NorSat-1 msgs ×1.83 Med, ×1.64 N. Atl. |
| Ship ratio XZ/X at 1500 / 3000 (80 msgs/ship/pass) | 1.02 / 1.28 | — | NorSat-1 ships ×1.51 Med, ×1.01 N. Atl. |
| GMSK 99 % bandwidth BT 0.4 / 0.5 | 9.44 / 9.90 | kHz | MSK limit 1.18 Rb = 11.3 kHz; phase per bit π/2 exactly |
| With ±3.81 kHz Doppler | 17.1 | kHz | < 25 kHz |
| Beaufort target passes/day 0° / 5°; mean pass | 12.5 / 10.5; 9.4 min | — | Inuvik 5°: 10.5/day = O1 log |
| Coverage per day; median / max gap | 118 min (8.2 %); 83 / 383 min | — | — |
| Station in view while target in view | 81 % | — | — |
| Latency from target median / p95 | 0 / 41 | min | — |
| Latency from anywhere mean / median / max | 16.6 / 13.5 / 78.3 | min | O1 log max gap 79.3 min |
| Inuvik–target distance | 196 | km | — |
| Freq. resolution 1/T_tx; cells across 7.6 kHz | 41; 184 | Hz; — | — |
| Problem 6.1: messages per 12 h at 10 s / 7 s | 4320 / 6171 | — | — |

<!-- merged from analysis/NUMBERS_ch07.md -->
### P2 Chapter 7 — number log

Script: `ch07_adsb.py` (reads `ch05_adc_sdr.json` for the HIGH capacity). Output `ch07_adsb.json`. Run 2026-12-01;
seed 1090. Inputs: `orbit.yaml` (513.0 km, 6371.0 km); ITU-M2413 (400 K, 2.6 MHz, 11 dBi, 25.7 dB at 500 km, 16.2 dB at
1500 km, 9 dB required); example frames from SUN2021 / PYMODES; CRC generator 0x1FFF409; CPR NZ = 15.
Assumptions (what-if, not extensions): 3 dBi nadir patch; 6.2 transmissions/s per aircraft all treated as 120 µs frames;
2 position squitters/s; orbit-average 200 aircraft; 24-byte record.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Noise (400 K, 2.6 MHz) | −108.4 | dBm | published −108.4 |
| Implied aircraft EIRP | 53.45 (221 W) | dBm | — |
| C/N at 1500 km, 11 dBi | 16.16 | dB | published 16.2 |
| 500→1000 km | 6.02 | dB | inverse square |
| C/N at 2608 km, 11 / 21.5 dBi | 11.4 / 21.9 | dB | — |
| What-if C/N nadir / horizon (3 dBi) | 17.5 / 3.4 | dB | — |
| Usable slant range; nadir angle; elevation | 1361; 62.5; 16.6 | km; deg; deg | slant from elevation 1361.35 km (10⁻¹⁰) |
| Usable ground radius; area; fraction of horizon area | 1215; 4.62×10⁶; 24 % | km; km² | H4 |
| C/N at 1361 km with 11 dBi | 17.0 | dB | 8 dB above 3 dBi case |
| Gain needed at horizon | 8.65 | dBi | — |
| Doppler max; fraction of B; time-scale error per frame; range change per frame | 25.6 kHz; 2.0 %; 2.8 ns; 0.85 m | — | H3 |
| P_clean at 100/250/500/1000/2000 | 0.862/0.689/0.475/0.226/0.051 | — | small-load linear 0.98512 vs exact 0.98523 (10 aircraft) |
| Update ≤ 8 s at 1000 / 2000 | 0.983 / 0.567 | — | — |
| Aircraft for 95 % update in 8 s | 1188 | — | — |
| Density at capacity | one per 3890 km² | — | — |
| CRC remainders: 3 examples / one bit flipped | 0 / non-zero | — | single-error detection |
| Decoded example: ICAO / TC / call sign | 4840D6 / 4 / KLM1023 | — | published |
| CPR global decode (even newer) | 52.25720° N, 3.91937° E | — | published; odd-latitude variant 52.26578° |
| NL at 0/30/45/52/60/70/80/86/87° | 59/51/42/36/29/20/10/3/1 | — | — |
| CPR zone 6°; half zone; usable radius / half zone | 667; 334; 3.6 | km; km; — | — |
| AIS slot / ADS-B frame | 222 | — | — |
| Eb/N0 − C/N | 4.15 | dB | 10 log(2.6) |
| PPM frame success MC (3000) vs theory at 0/2/4/6 dB | 0.0023 vs 0.0021; 0.095 vs 0.091; 0.548 vs 0.551; 0.928 vs 0.930 | — | theory (1−Q(√Eb/N0))¹¹² |
| P_b and frame error at 9 dB | 2.8×10⁻⁶; 3.1×10⁻⁴ | — | — |
| Frames/day at 200 aircraft; volume; share of HIGH | 7.95×10⁷; 1909 MB; 9.7× | — | dimensional |
| Thinned (1 per 8 s): records; volume; share | 2.16×10⁶; 51.8 MB; 26 % | — | — |

<!-- merged from analysis/NUMBERS_ch08.md -->
### P2 Chapter 8 — number log

Script: `ch08_geoloc.py` (helper `ch05_orbit_util.py`; Monte Carlo arrays `ch08_doppler_mc.npy`, `ch08_tdoa_mc.npy`).
Output `ch08_geoloc.json`. Run 2026-12-01; seeds 8, 27, 3. Inputs: `orbit.yaml` TLE; H1 (C/N 19.3 dB at horizon, T_sys
344.7 K); AD9361 56 MHz bandwidth; BARNES2017 error levels (0.05°, 50 ns, 100 Hz); Ch 6 message success rates.
Assumptions: σ_f = 10 Hz per measurement; noise uncertainty ±0.5 dB; 80 % usable SDR bandwidth, 5 ms settle, 100 ms dwell
(choice); emitter 45° N 56° W (choice); twin 100 km behind (what-if); interferometer phase error 5°.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Min SNR, P_d 0.9, P_fa 10⁻⁶, 25 kHz: 26.7 ms / 100 ms / 10 s | −5.9 / −9.0 / −19.2 | dB | Gaussian approx −6.3 / −9.2 / −19.2 |
| Single sample (M = 1); gain of one burst | +13.2; 19.1 | dB | asymptotic 14.1 dB |
| SNR wall at ±0.5 dB | −6.4 | dB | ρ − 1/ρ |
| P_d at −10 dB, 100 ms, P_fa 10⁻³ | 0.956 | — | — |
| Horizon AIS excess over burst threshold / wall; 25 dB weaker power | 25.2 / 25.7 dB; 40 mW | — | — |
| Survey: tunings; revisit; bin width; data rate; looks per pass | 3; 0.315 s; 937.5 Hz; 1.25 MB/s; ~1800 | — | — |
| Noise per 1 kHz RBW | −143.2 | dBm | kTB |
| AOA σ, VHF 0.3 m / L-band 0.2 m (5° phase) | 4.9° (44 km) / 0.75° (6.7 km) | — | nadir 513 km; 0.05° → 0.45 km |
| Unambiguous baseline at 162 MHz | 0.93 | m | λ/2 |
| Doppler pass: max el; duration; measurements | 39.7°; 527 s; 264 | — | — |
| Doppler span; max rate | 7.35 kHz; 39.4 Hz/s | — | < 2 × 3.81 kHz |
| CRLB semi-axes; σ north / east; σ f0 | 0.54 × 0.35 km; 0.36 / 0.54 km; 0.93 Hz | — | MC (300): 0.40 / 0.54 km, 1.00 Hz (ratio 1.11 / 1.00) |
| MC median radial error | 0.57 | km | — |
| Mirror solution; RMS residual; Δχ² | 42.79° N 69.22° W; 10.9 Hz; 312 | — | cross-track offset 531 km |
| Major axis at σ_f 1 Hz | 54 | m | linear scaling |
| Bias from 0.01 ppm drift | 0.30 | km | — |
| AIS burst check: bursts all / Arctic; ellipses | 66 / 44; 1.08×0.70 / 1.34×0.84 km | — | √(264/66) = 2.0 |
| 10 km spoof offset in Arctic σ | 7.5 | — | — |
| N. Atlantic bursts surviving per pass | 1.7 | — | — |
| TDOA gradient under midpoint; range-difference per km | 663 ns/km; 199 m | — | — |
| Range-rate per 100 Hz at 162 MHz; 50 ns range error | 185 m/s; 15.0 m | — | — |
| Snapshot ellipse 50 ns/100 Hz @162 MHz; @1 GHz; 1 Hz | 164×0.088; 26.6×0.088; 1.64×0.088 | km | MC at 1 Hz: RSS 1.644 vs CRLB 1.643 km; frequency ratio 6.2 |
| 60 snapshots, both / TDOA only | 0.073×0.014 / 0.073×0.014 | km | — |
| GMSK RMS bandwidth; E/N0 of a burst | 1.91 kHz; 5.1×10⁴ | — | — |
| Burst timing σ one receiver / TDOA | 0.26 / 0.37 µs (7.3 × 50 ns) | — | — |
| FDOA error from 1 ppm at 162 MHz | 162 | Hz | — |

<!-- merged from analysis/NUMBERS_ch09.md -->
### P2 — Chapter 9 number log (microwave radiometry)

Every computed number in `chapters/09_microwave_radiometry.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

#### Script `analysis/ch09_radiometer.py`

Inputs: config `orbit.yaml` altitude_km 513.0, earth_radius_km 6371.0, TLE mean motion 15.24 rev/day; config `subsystems/aocs.yaml` rotor_inertia_kgm2 5.2e-5, 5500 rpm. [ASSUMPTION] T_sys 1500 K, B 2 GHz, D 4 cm, HPBW = 70 λ/D deg, scan ±45°, scanner inertia 5e-5 kg m², TROPICS Earth sector 120°. BLACKWELL2018 Table 2 (0.9 K, 2000 MHz, 1.5°), Table 3 (footprints), 2 s revolution, 81 footprints.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| hf/k at 183.31 GHz | 8.80 | K | CODATA constants | — |
| RJ brightness of 290 K blackbody, 183.31 GHz | 285.62 | K | Planck | first-order hf/2k gives 4.40 K offset vs 4.38 K exact |
| Planck − RJ offset at 290 K | 4.38 | K |  |  |
| RJ brightness of CMB at 183.31 GHz | 0.36 | K | T = 2.725 K | limit hf ≪ kT recovers 2.69 K at 1.4 GHz |
| RJ brightness of CMB at 1.4 GHz | 2.69 | K |  |  |
| RJ brightness of CMB at 23.8 GHz | 2.19 | K |  |  |
| kB for 1 K in 2 GHz | -105.6 | dBm | B 2 GHz | dimensional: W = J/K × K × Hz |
| Beamwidth, 4 cm at 183.31 GHz | 2.86 | deg | 70 λ/D | TROPICS 1.5° ⇒ 76 mm equivalent aperture |
| Equivalent aperture of TROPICS 1.5° beam | 76 | mm | same rule |  |
| Nadir footprint | 25.6 | km | h 513 km | between TROPICS 16.1 km (183 GHz, 1.5°) and 27.7 km (90 GHz, 2.8°) |
| Orbital speed | 7.616 | km/s | Kepler a 6871.9 km | O1 log a = 6871.9 km |
| Sub-satellite ground speed | 7.048 | km/s | v R_E/(R_E+h) | equals H3 max range rate 7.048 km/s (same expression) |
| Incidence at ±45° scan edge | 49.8 | deg | spherical | — |
| Slant range at edge | 757 | km |  |  |
| Swath (±45°) | 1072 | km | spherical | flat 2h tan45 = 1026 km, 4.3 % smaller (correct sign) |
| Flat-Earth swath | 1026 | km |  |  |
| Edge footprint along track | 37.8 | km |  |  |
| Edge footprint across track | 58.6 | km |  |  |
| Scan period | 3.64 | s | footprint / v_g |  |
| Scan rate | 16.5 | rpm |  |  |
| Integration time per beam-spaced sample | 0.0289 | s | T_scan θ/360 |  |
| Samples across ±45° | 31.4 | — |  |  |
| NEΔT total power | 0.197 | K | T_sys 1500 K, B 2 GHz | Monte Carlo of square-law detector: rel. std 0.022351 vs 0.022361 theory |
| Monte Carlo relative std (Bτ = 2000) | 0.022351 | — | 4000 × 4000 samples | 1/√2000 = 0.022361 |
| NEΔT Dicke | 0.395 | K |  | factor 2 limit |
| NEΔT with ΔG/G = 1e-3 | 1.51 | K |  |  |
| NEΔT with ΔG/G = 1e-4 | 0.248 | K |  |  |
| ΔG/G at which terms are equal | 0.000132 | — | 1/√(Bτ) |  |
| TROPICS implied dwell | 0.0082 | s | 2 s rev, 120° sector [ASSUMPTION], 81 samples |  |
| TROPICS implied T_sys from 0.9 K | 3651 | K | BLACKWELL2018 | benchmark: order of an uncooled 183 GHz receiver |
| What-if NEΔT with TROPICS-implied T_sys | 0.48 | K |  |  |
| Dwell ratio what-if / TROPICS | 3.5 | — |  |  |
| Scanner momentum | 0.0000864 | N m s | 5e-5 kg m² × 16.5 rpm |  |
| Wheel capacity (config) | 0.030 | N m s | aocs.yaml | matches 30 mN m s datasheet note in aocs.yaml |
| Scanner / wheel momentum | 0.0029 | — |  |  |
| 4 cm beam at 23.8 GHz | 22.0 | deg |  |  |
| 4 cm footprint at 23.8 GHz | 200 | km |  |  |
| Radiometer data rate, 1 channel | 17 | B/s | 31 samples × 2 B / 3.64 s |  |
| 0.1 % spillover on 250 K limb | 0.25 | K |  |  |
| P9.1 (a)/(b) | 0.42 | K | 0.6/√2 |  |
| P9.1 (c) | 0.30 | K |  |  |
| P9.2 total power | 0.84 | K | 800 K, 1 GHz, 10 ms, 1e-3 |  |
| P9.2 Dicke | 0.51 | K |  |  |
| P9.3 max land fraction | 0.0077 | — | 1/130 |  |
| P9.5 ENR at reference plane | 0.15 | dB | 300 K |  |
| P9.5 diode ENR | 20.15 | dB | 20 dB coupler |  |
| P9.6 τ for 0.3 K | 0.0125 | s |  |  |
| P9.8 beamwidth, 7.6 cm | 1.51 | deg |  |  |
| P9.8 footprint | 13.5 | km |  |  |
| P9.8 scan period | 1.91 | s |  |  |
| P9.8 scan rate | 31.4 | rpm |  |  |
| P9.8 dwell | 0.0080 | s |  |  |
| P9.8 NEΔT | 0.37 | K |  |  |

#### Script `analysis/ch09_calibration_rfi.py`

Inputs: [ASSUMPTION] noise diode 300 K excess; cold residual 0.25 K; diode drift 0.2 %; nonlinearity 0.30 K peak; beam correction 0.30 K; 32 calibration samples; scene 250 K. ITU-RS2017 Table 2 (ΔTe, reference bandwidth, published thresholds).

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Cold reference (RJ CMB, 183.31 GHz) | 0.36 | K |  |  |
| Hot reference | 300.36 | K |  |  |
| Cold term at 250 K | 0.042 | K | weight 0.168 |  |
| Diode term at 250 K | 0.499 | K | weight 0.832 |  |
| Nonlinearity term | 0.168 | K | 4x(1−x) |  |
| Beam term | 0.300 | K |  |  |
| Calibration-noise term | 0.030 | K |  |  |
| Total RSS at 250 K | 0.61 | K |  | limiting cases: at T_c cold term = 0.25 K and diode 0; at T_h diode 0.60 K and cold 0; TROPICS spec 1.0 K at G band |
| Bias if CMB taken as 2.725 K | 0.40 | K |  |  |
| Max |computed − published| RS.2017 threshold | 0.42 | dB | 0.2 k ΔTe B | published values are rounded to whole dB |
| ΔT equivalent of −163 dBW in 200 MHz | 0.018 | K |  | = 0.2 × 0.1 K by construction |

Table 9.2 values (computed thresholds −174.3, −165.6, −168.6, −162.6, −188.6 dBW) are in `ch09_calibration_rfi.json` key `rs2017`.

<!-- merged from analysis/NUMBERS_ch10.md -->
### P2 — Chapter 10 number log (GNSS radio occultation)

Every computed number in `chapters/10_gnss_radio_occultation.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

#### Script `analysis/ch10_occultation_count.py`

Inputs: config `orbit.yaml` TLE (epoch 2026-08-20T12:00Z), earth_radius_km 6371.0, altitude_km 513.0; SGP4 (`sgp4` package, same model as `smo_common.orbit.propagator`); 24 h at 5 s. [ASSUMPTION] GPS: 31 satellites, six planes 60° apart, 55°, a = 26 559.7 km, evenly phased (6,5,5,5,5,5). Aft window: azimuth ≥ 135° from velocity; fore: ≤ 45°.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Earth half-angle ρ at 513 km | 67.74 | deg | asin(R_E/(R_E+h)) |  |
| Limb dip below horizontal | 22.26 | deg |  | equals H2 Earth central angle 22.26° (same geometry) |
| Setting events / day | 473 | — |  | analytic uniform 437; see checks |
| Rising events / day | 476 | — |  |  |
| Aft settings within ±45° / day | 336 | — |  |  |
| Fore risings within ±45° / day | 336 | — |  |  |
| Fore + aft / day | 672 | — |  |  |
| Analytic settings, uniform sky | 437.2 | — | N n sinρ |  |
| Analytic aft ±45°, uniform sky | 309.2 | — | N n sinρ sin45° |  |
| Analytic settings, actual 31 directions | 457.2 | — |  | simulation with GPS frozen at 100× distance: 457 (exact agreement) |
| Analytic aft, actual 31 directions | 304.8 | — |  | frozen-infinity simulation: 306 |
| Simulation, GPS frozen at 100× distance | 457 | — |  |  |
|   … aft ±45° | 306 | — |  |  |
| Simulation, GPS frozen at true distance | 471 | — |  | parallax +14 |
| Full sim / uniform analytic (sets) | 1.082 | — |  |  |
| Full sim / uniform analytic (aft) | 1.087 | — |  |  |
| Aft events poleward of 60° | 0.205 | — |  |  |
| Aft events within 30° of equator | 0.339 | — |  |  |
| P10.2 aft/day at 400 km (analytic) | 321 | — |  |  |
| P10.2 aft/day at 800 km (analytic) | 278 | — |  |  |
| P10.4 receivers for 10 000/day | 15 | — | 672 per receiver |  |

#### Script `analysis/ch10_abel_limb.py`

Inputs: [ASSUMPTION] exponential refractivity N0 = 315, H = 7 km; ISGPS200 minimum −158.5 dBW (3 dBi linear ≈ 0 dBic); GPS a = 26 559.7 km; config altitude 513.0 km, R_E 6371.0 km; T_sys 344.7 K (NUMBERS H1); [ASSUMPTION] limb array 10 dBic, zenith patch −10 dBic at 112°, aperture efficiency 0.6; RO data 50 Hz × 2 freq × 4 B × 120 s.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Bending at 0 km (numerical) | 1.565 | deg |  | closed form 1.365° (−13 %, neglects x ≠ r) |
| Bending at 10 km | 0.337 | deg |  | closed form 0.327° (−3 %) |
| Bending at 20 km | 0.0790 | deg |  | closed form 0.0785° (−0.7 %) |
| Closed form at 0 km | 1.365 | deg |  |  |
| Closed form at 10 km | 0.327 | deg |  |  |
| Closed form at 20 km | 0.0785 | deg |  |  |
| a − r_t at surface | 2007 | m | N r_t 1e-6 |  |
| Abel round-trip max error (1–30 km) | 0.013 | % |  | second method: forward then inverse transform |
| Surface refractivity gradient | 45 | N/km | N0/H |  |
| Critical gradient | 157 | N/km | 1e6/R_E |  |
| Defocusing at 20 km | -1.67 | dB | μ = 1/(1 − L dα/da) | limit: → 0 dB as α → 0 aloft |
| Defocusing at 10 km | -5.03 | dB |  |  |
| Defocusing at 5 km | -7.91 | dB |  |  |
| Defocusing at 0 km | -9.19 | dB |  |  |
| LEO–tangent distance | 2608 | km |  |  |
| GPS–tangent distance | 25784 | km |  |  |
| Effective distance L | 2368 | km |  |  |
| Fresnel diameter (L1) | 1.34 | km | 2√(λL) |  |
| Horizontal averaging length | 262 | km | 2√(2R_E D_F) |  |
| σ_y for 1 mm in 60 s | 0.0000000 | — |  | dimensional: m / (m/s · s) |
| 12 ppm offset over 60 s, range equivalent | 216 | km | obdh.yaml 12 ppm |  |
| GPS to ground user at 5° | 25235 | km |  |  |
| GPS to EOSAT-1 via limb | 28392 | km |  |  |
| Extra spreading loss | 1.02 | dB |  |  |
| Off-boresight at GPS, ground user | 13.83 | deg |  |  |
| Off-boresight at GPS, limb ray | 13.88 | deg |  |  |
| Isotropic received power at limb | -159.5 | dBW |  |  |
| kT_sys | -203.2 | dBW/Hz | 344.7 K |  |
| C/N0, 10 dBic, above atmosphere | 53.7 | dB-Hz |  | linear-units recomputation 53.7 dB-Hz |
| C/N0, 10 dBic, 10 km | 48.7 | dB-Hz |  |  |
| C/N0, 10 dBic, surface | 44.5 | dB-Hz |  |  |
| C/N0, zenith patch, above atmosphere | 33.7 | dB-Hz |  |  |
| C/N0, zenith patch, 10 km | 28.7 | dB-Hz |  |  |
| Ground user C/N0 at spec minimum | 44.7 | dB-Hz |  | within ordinary 35–50 dB-Hz tracking range |
| Zenith patch angle to limb | 112 | deg |  |  |
| Area for 10 dBic at L1 | 0.048 | m² | η 0.6 |  |
| Side of square array | 0.22 | m |  |  |
| Fraction of −X face | 58 | % | 0.083 m² face |  |
| Bytes per occultation | 48000 | B |  |  |
| RO data per day (336) | 16.1 | MB |  |  |
| Share of LOW daily capacity (H5 46.4 MB) | 35 | % |  |  |
| P10.5 L_R at 800 km | 3291 | km |  |  |
| P10.5 L | 2919 | km |  |  |
| P10.5 D_F at L1 | 1.49 | km |  |  |
| P10.5 D_F at L2 | 1.69 | km |  |  |
| P10.6 gain for 35 dB-Hz at surface | 0.5 | dBic |  |  |

<!-- merged from analysis/NUMBERS_ch11.md -->
### P2 — Chapter 11 number log (GNSS reflectometry)

Every computed number in `chapters/11_gnss_reflectometry.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

#### Script `analysis/ch11_gnssr.py`

Inputs: config `orbit.yaml` TLE, altitude_km 513.0, earth_radius_km 6371.0; SGP4 one orbit (5669 s) at 10 s; GPS constellation as Chapter 10 [ASSUMPTION]; L1 1575.42 MHz, 1.023 Mchip/s (ISGPS200); P_inc −158.5 dBW (ISGPS200 minimum); [ASSUMPTION] nadir gain 6 dBi, |R|² 0.65, mss 0.02 (0.01, 0.03), T_coh 1 ms, 1000 looks (RUF2016 1 s), T_sys 344.7 K (H1); DDM grid 0.5 km over ±90 km, 0.25-chip and 250 Hz bins; DDM product 17 × 11 × 4 B × 4 SP at 1 Hz; CYGNSS 14 dBi, 510 km (RUF2016).

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| C/A chip length | 293.05 | m | c/1.023 MHz |  |
| Despreading gain, 1 ms | 30.1 | dB | 10 log 1023 |  |
| Max |θ_tx − θ_rx| at solved specular points | 0.0003 | deg |  | Snell check over 1 orbit |
| Zenith-GPS limiting case: offset from sub-satellite point | 0.02 | m |  | expected 0 |
| Mean SPs, incidence < 30° | 1.51 | — |  | analytic 1.52 |
| Mean SPs, incidence < 45° | 3.34 | — |  | analytic 3.52 |
| Mean SPs, incidence < 60° | 6.39 | — |  | analytic 6.55 |
| Min SPs < 45° | 2 | — |  |  |
| Max SPs < 45° | 5 | — |  |  |
| Analytic, < 30° | 1.52 | — | cap (1−cos(γ+ψ))/2 |  |
| Analytic, < 45° | 3.52 | — |  |  |
| Analytic, < 60° | 6.55 | — |  |  |
| SP ground distance, 30° | 271 | km |  |  |
| Off-nadir, 30° | 27.6 | deg |  |  |
| SP ground distance, 45° | 459 | km |  |  |
| Off-nadir, 45° | 40.9 | deg |  |  |
| SP ground distance, 60° | 748 | km |  |  |
| Off-nadir, 60° | 53.3 | deg |  |  |
| 1-chip iso-delay radius, flat | 17.34 | km |  | closed form √(2hδ+δ²) identical |
| 1-chip iso-delay radius, sphere | 16.09 | km |  |  |
| Area inside 1-chip contour (sphere) | 814 | km² |  |  |
| Ellipse semi-axes at 30° | 20.0, 17.3 | km | flat |  |
| Ellipse semi-axes at 60° | 34.7, 17.3 | km | flat |  |
| Glistening radius (1/e), mss 0.02 | 145 | km | 2h√mss |  |
| Equivalent GPS EIRP (zenith, 20 189 km) | 24.0 | dBW |  |  |
| Receiver speed | 7616 | m/s | TLE mean motion |  |
| Noise per correlator, 1 ms | -173.2 | dBW | kT/T_coh |  |
| DDM peak power | -178.8 | dBW |  |  |
| Peak delay | 0.25 | chip |  |  |
| Peak SNR, 1 ms | -5.6 | dB |  | energy check below; CYGNSS scaling below |
| Peak SNR after 1000 looks | 9.4 | dB | +15 dB |  |
| Peak SNR, mss 0.01 | -2.6 | dB |  |  |
| Peak SNR, mss 0.03 | -7.3 | dB |  |  |
| Wind sensitivity mss 0.01 vs 0.03 | 4.7 | dB |  |  |
| Flat-mirror limit P_inc G |R|² | -154.37 | dBW |  |  |
| Model total scattered power (1200 km square) | -154.19 | dBW |  |  |
| Model − mirror | 0.18 | dB |  | energy conservation limiting case |
| Peak SNR, 14 dBi at 510 km | 2.4 | dB | RUF2016 gain/altitude |  |
| CYGNSS-like − EOSAT-1 | 8.0 | dB |  | expected 8 dB + 0.03 dB |
| Delay-waveform peak, 800 vs 513 km | -1.91 | dB |  | 1/h predicts −1.93 dB |
| 10 log(513/800) | -1.93 | dB |  |  |
| DDM peak bin, 800 vs 513 km | -1.10 | dB |  |  |
| SNR after 1 s with 3 dBic | 6.4 | dB |  |  |
| First Fresnel radius (coherent), √(λh) | 312 | m |  |  |
| Effective area for 6 dBi at L1 | 0.019 | m² | η 0.6 |  |
| Fraction of −Z face | 85 | % | 0.0226 m² |  |
| Full DDMs per day | 258.5 | MB |  |  |
| Share of HIGH capacity (H5) | 70 | % |  |  |
| Share of LOW capacity (H5) | 557 | % |  |  |
| Share of refined HIGH payload capacity (196.4 MB/day, ch05 WE5.1) | 132 | % | added at review 2026-12-03 | 258.5/196.4 |
| Share of refined LOW payload capacity (30.9 MB/day, ch05 WE5.1) | 836 | % | added at review 2026-12-03 | 258.5/30.9 |
| Observables only per day | 2.8 | MB |  |  |
| mss error per dB of calibration error | 0.0042 | — | secant 0.01–0.03 |  |

<!-- merged from analysis/NUMBERS_ch12.md -->
### P2 — Chapter 12 number log (SAR fundamentals)

Every computed number in `chapters/12_sar_fundamentals.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

#### Script `analysis/ch12_sar.py`

Inputs: config `orbit.yaml` altitude_km 513.0, earth_radius_km 6371.0, TLE mean motion; EOP-ICEYE 9.65 GHz, 3.2 × 0.4 m, 4 kW, 100 MHz, 30 km stripmap swath; ESA-S1 693 km, 5.405 GHz, 12.3 × 0.821 m, IW 29.1–46.0°, 250 km. [ASSUMPTION] incidence 30°, duty 15 %, η 0.7, F 4 dB, L_s 3 dB, T0 290 K, oversampling ≥ 1.15, guards 5 % (transmit) and 2.5 % (nadir), B_perp 200 m.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Orbital speed | 7616 | m/s |  |  |
| Wavelength | 0.03107 | m |  |  |
| Look angle at 30° incidence | 27.56 | deg |  |  |
| Slant range | 585.2 | km |  |  |
| Ground distance from nadir | 271 | km |  |  |
| Slant-range resolution c/2B | 1.50 | m |  | sim 0.886 c/2B: 1.328 m |
| Ground-range resolution | 3.00 | m |  | ICEYE published 3.0 m |
| Footprint ground speed | 7042 | m/s |  |  |
| L/2 | 1.60 | m |  |  |
| (L/2) v_g/v_s | 1.48 | m |  | v_g/B_D gives the same 1.48 m |
| Spaceborne vs L/2 | 7.5 | % |  |  |
| Synthetic aperture λR/L | 5.68 | km |  |  |
| Illumination time | 0.807 | s |  |  |
| Doppler bandwidth 2v/L | 4760 | Hz |  |  |
| Azimuth PRF floor (1.15 B_D) | 5474 | Hz |  |  |
| Elevation beam λ/W | 4.45 | deg |  |  |
| Beam near incidence | 27.5 | deg |  |  |
| Beam far incidence | 32.5 | deg |  |  |
| Beam swath (sphere) | 52.5 | km |  | flat R θ/cos θ = 52.5 km (0.1 %) |
| 30 km swath near slant range | 577.8 | km |  |  |
| 30 km swath far slant range | 592.8 | km |  |  |
| Echo spread | 100.0 | µs |  |  |
| 30 km swath near incidence | 28.6 | deg |  |  |
| 30 km swath far incidence | 31.4 | deg |  |  |
| Clear PRF window used | 5500, 5545 | Hz |  | other window 5245–5295 Hz below floor |
| Selected PRF | 5520 | Hz |  |  |
| Oversampling at selected PRF | 1.16 | — |  |  |
| Pulse length (15 % duty) | 27.2 | µs |  |  |
| Range-ambiguity PRF limit | 6477 | Hz |  |  |
| Minimum antenna area | 1.07 | m² | 4vλR tanθ/c |  |
| Antenna area | 1.28 | m² |  |  |
| Area margin | 20 | % |  |  |
| Antenna gain | 40.7 | dBi |  |  |
| Average power | 600 | W |  |  |
| NESZ at 30° | -17.8 | dB |  | second route SNR = 1.000; ICEYE published better than −17 dB |
| SNR at σ0 = NESZ, second route | 1.000 | — | single-pulse × compression gains |  |
| NESZ at 15° | -22.0 | dB |  |  |
| NESZ at 35° | -16.6 | dB |  |  |
| NESZ change, half peak power | 3.01 | dB |  | limit: 10 log 2 |
| Range cell migration | 6.89 | m |  |  |
| RCM in resolution cells | 4.6 | — |  |  |
| Sentinel-1 IW swath (sphere) | 274.3 | km |  | published 250 km (+9.7 %) |
| Difference from published | 9.7 | % |  |  |
| Sentinel-1 IW swath (flat) | 331.9 | km |  |  |
| Sentinel-1 minimum area at 38° | 3.71 | m² |  |  |
| Sentinel-1 antenna area | 10.1 | m² |  |  |
| Sentinel-1 Doppler bandwidth | 1221 | Hz |  | inside published PRF 1000–3000 Hz |
| Height of ambiguity, B⊥ 200 m | 22.7 | m |  |  |
| LOS per fringe, X | 15.5 | mm |  |  |
| LOS per fringe, C | 27.7 | mm |  |  |
| P12.1 bandwidth for 1 m | 149.9 | MHz |  |  |
| P12.1 ground at 30° | 2.0 | m |  |  |
| P12.4 spotlight 1° | 0.89 | m |  |  |
| P12.5 rate in window | 1.92 | Gbit/s |  |  |
| P12.5 average | 384 | Mbit/s |  |  |
| P12.5 ratio to 128 kbit/s | 3000 | — |  |  |

#### Script `analysis/ch12_point_target.py`

Inputs: ch12_sar.json (τ, PRF, R0, λ, v); B 100 MHz, f_s 120 MHz, upsampling 16.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Time-bandwidth product | 2717 | — |  |  |
| Range −3 dB width (sim) | 1.328 | m |  | theory 0.886 c/2B = 1.328 m |
| Range PSLR | -13.29 | dB |  | sinc −13.26 dB |
| Pulses in synthetic aperture | 4118 | — |  |  |
| Azimuth −3 dB width (sim) | 1.418 | m |  | theory 0.886 L/2 = 1.418 m |
| Azimuth PSLR | -13.29 | dB |  |  |

<!-- merged from analysis/NUMBERS_ch13.md -->
### P2 — Chapter 13 number log (small-satellite SAR)

Script `analysis/ch13_sar_feasibility.py` (JSON `ch13_sar_feasibility.json`, timeline `ch13_take_timeline.npz`), run
2026-12-03. Inputs: **config** `subsystems/eps.yaml` battery (100 Wh, OCV 24.0–33.6 V linear, internal_r_ohm 0.05,
charge_efficiency 0.94); `simulation.yaml` eps.bus_protection (uv 28.4, eps_safe 27.7, aocs_safe 26.1, cascade 25.9 V);
`orbit.yaml` (513.0 km, 6371.0 km, mean motion 15.24 rev/day); **O1 log** nominal worst-beta gen 45.1 / load 22.9 /
margin 22.2 W, min SoC 86.9 %; nominal_imaging load 26.5 W; image dump 262.1 s; **ch12** `ch12_sar.json` (PRF 5520 Hz,
τ 27.2 µs, echo spread 100.0 µs, A_min 1.07 m², v_g 7042 m/s, NESZ −17.8 dB, Sentinel-1 areas); **ch05**
`ch05_adc_sdr.json` (HIGH user rate 109.7 kbit/s, 196.4 MB/day, union contact 14 320 s ≥10°, 19 775 s ≥5°);
**EOP-ICEYE** 4 kW peak, 3.2 × 0.4 m, ~85 kg, 100 MHz. [ASSUMPTION] PA efficiency 0.30; take 60 s at 15 % duty;
electronics 50 W during the take; take starts at SoC 86.9 %; scene 10 s; f_s = 1.2 B, 8+8 bit; BAQ ratio 2; thermal
mass 2 kg × 900 J/(kg K); buffer droop 10 % from 28.8 V; 64 T/R modules; 1 mm surface error; NESZ problem with
η_a 0.7, F 4 dB, L_s 3 dB (as ch12).

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Average RF / peak DC / average DC / take load | 600 / 13 333 / 2000 / 2050 | W | dimensional |
| Energy per take (PA only) | 34.2 (33.3) | Wh | limiting case zero duty 0.83 Wh |
| Take as fraction of capacity | 34 | % | — |
| Imaging-profile energy per orbit; ratio take / imaging | 5.67; 6.0 | Wh; — | plan check (ratio to imaging energy) |
| Surplus energy per orbit; recharge (energy only) | 35.0; 1.04 | Wh; orbits | numeric with I²R: 1.21 orbits (ratio = drawn/delivered) |
| Takes per day by energy | 14.7 | — | — |
| SoC at 28.4 V / 27.7 V (OCV) | 45.8 / 38.5 | % | linear OCV |
| Stored energy 86.9 % → 28.4 V | 41.1 | Wh | — |
| OCV at start; max transfer V²/4R start / at uv SoC | 32.34; 5230 / 4033 | V; W | — |
| Current, bus voltage, drop at start | 72.1 A; 28.74 V; 3.61 V | — | quadratic root check P = (V−IR)I |
| C-rate at start (3.47 Ah) | 20.8 | C | — |
| Bus crosses uv / eps_safe / aocs_safe / cascade | 5.0 / 14.5 / 36.5 / 39.0 | s | 0.5 s time step |
| Bus at end of take; SoC at end | 24.3 V; 47.2 % | — | — |
| Cell energy / load energy / I²R loss | 39.7 / 34.5 / 5.1 | Wh | balance 0.0 Wh (energy conservation) |
| Max take load for 60 s ≥ 28.4 V; duty | 1116 W; 8.0 % | — | bisection |
| NESZ at bus-limited duty; penalty | −15.1; 2.7 | dB | 10 log(0.15/0.080) |
| Longest 15 % take ≥ 28.4 V; ground length | 4.9 s; 34.5 km | — | bisection |
| Internal resistance for full take | 0.0078 | Ω | bisection |
| Pulse energy; buffer capacitance (10 % droop); pulses per take | 0.362 J; 4.6 mF; 331 200 | — | ½C(V1²−V2²) |
| Heat per take; ΔT of 2 kg; orbit-average | 84 kJ; 46.7 K; 14.8 W | — | — |
| A_min / largest face (0.0827 m²); array / face | 12.9; 15.5 | — | — |
| Incidence where A_min = face; frequency at 30° | 2.9°; 124 GHz | — | A_min recomputed 1.0666 m² = ch12 |
| Range-cubed advantage 500 vs 700 km | 4.4 | dB | 30 log(7/5) |
| 1 mm surface error: phase; gain loss each way | 0.20 rad; 0.18 dB | — | exp(−σ²) |
| Receive window; fraction of PRI (181 µs) | 127.2 µs; 70 % | — | echo spread + τ |
| Rate in window / average raw / after BAQ | 1.92 / 1.35 / 0.674 | Gbit/s | ratio to ch12 P5 (384 Mbit/s) = 0.70/0.20 |
| Scene (10 s, 70.4 km): raw / BAQ | 13.5 / 6.74 Gbit (843 MB) | — | — |
| 60 s take after BAQ; share of store | 5.06 GB; 25 % | — | — |
| Scene downlink at 128 / 109.7 kbit/s | 52 667 / 61 434 | s | — |
| Days of HIGH capacity per scene; ratio to image dump | 4.29; 201 | — | image dump recomputed 262.144 s = O1 |
| X-band for 20 scenes/day ≥10° / ≥5° | 9.4 / 6.8 | Mbit/s | — |
| Peak RF voltage, 4 kW / 62.5 W on 50 Ω | 632 / 79 | V | √(2PR) |
| Mass ratio ICEYE / EOSAT-1 wet | 6.9 | — | — |
| Sentinel-1 area / A_min | 2.7 | — | ch12 values |
| NESZ recomputed (ch12 case) | −17.81 | dB | ch12 −17.81 (0.004 dB from v_s definition) |
| P13.1 capacity for 60 % DoD / to uv | 56.9 / 63.1 | Wh | — |
| P13.2 NESZ at 500 km with 1.28 m²; area for −20 dB; 8:1 dims | −18.1 dB; 1.59 m²; 3.56 × 0.445 m | — | NESZ ∝ A⁻² |
| P13.8 energy at η 0.45; average / peak DC | 23.1 Wh; 1383 / 8889 W | — | — |

<!-- merged from analysis/NUMBERS_ch14.md -->
### P2 — Chapter 14 number log (calibration, test and verification)

Scripts `analysis/ch14_yfactor.py` (JSON `ch14_yfactor.json`; uses `tools/testlevels` for TVAC ranges) and
`analysis/ch14_per_curve.py` (JSON `ch14_per_curve.json`, seeded), run 2026-12-03. Inputs: ch02 cascade
T_sys 371.3 K (`ch02_cascade.json`), ch04 T_sys with LPF 397.9 K (`ch04_front_end.json`); T_ant 290 K (E3);
IR-RF-01 400 K, IR-THM-01 −20..+50 °C operating, −30..+60 °C non-operating (Ch. 1 Table 1.5); NUMBERS H3 Doppler
3.81 kHz; ch02 Doppler rate 56.5 Hz/s; ch04 TCXO 324 Hz, IQ imbalance 0.2 dB / 1°; ITU-M1371 framing as in Ch. 6
(BT 0.4). [ASSUMPTION] ENR 15 dB ± 0.2 dB; cold source 296 K case; 1 s per state in 25 kHz; spectrum analyser NF
25 dB; Gaussian pre-detection BT 0.5; 1500 packets per point; 1 m and 0.5 m trihedrals; VHF D = 0.829 m.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| T_e baseline / with LPF | 81.3 / 107.9 | K | inverse formula round trip exact |
| NF baseline / with LPF | 1.07 / 1.37 | dB | — |
| Y baseline / with LPF (ENR 15 dB) | 25.70 (14.10 dB) / 24.05 (13.81 dB) | — | — |
| NF for ENR error −0.2 / +0.2 dB | 1.57 / 1.17 | dB | slope 1.00 dB/dB (large-Y limit) |
| T_sys range for ±0.2 / ±0.1 dB ENR | 380.0–416.6 / 388.8–407.1 | K | 91.6 K per dB |
| Margin to 400 K; ENR uncertainty to show it | 2.13 K; 0.023 dB | — | — |
| Margin to 420 K | 22.1 | K | — |
| NF with 296 K source treated as 290 K | 1.44 (+0.07) | dB | corrected 1.37 |
| NF std, 1 s per state, 25 kHz | 0.0405 | dB | Monte Carlo 200 000 = linear propagation |
| Y at ENR 6 / 25 dB (LPF) | 5.91 / 23.65 | dB | — |
| Second stage: SA NF 25 dB behind 23.7 dB; with +20 dB preamp | 390 / 4.6 | K | Friis |
| Noise floor 25 kHz baseline / LPF | −128.9 / −128.6 | dBm | — |
| Cal source ENR 5 dB: floor rise | 5.19 | dB | — |
| Floor rise for T_ant 1000 K | 4.45 | dB | — |
| P14.1 T_e at NF 1.5 dB; Y at ENR 6 dB | 119.6 K; 3.82 (5.82 dB) | — | — |
| VHF far field: 2D²/λ; 10 λ | 0.74; 18.5 | m | — |
| 1:5 scale model frequency; monopole | 810 MHz; 92.5 mm | — | — |
| Trihedral RCS a = 1 m / 0.5 m at 9.65 GHz | 4340 m² (36.4 dBsm) / 24.3 dBsm | — | — |
| TVAC (tools/testlevels): GEVS protoflight / qual / acceptance | −30..+60 / −35..+65 / −25..+55 | °C | ECSS route protoflight −30..+60 (same) |
| Protoflight margin to non-operating limits | 0 / 0 | K | GEVS and ECSS |
| GEVS cycles system / total minimum; dwell system | 4 / 12; 24 h | — | ECSS cycles flagged [TO CONFIRM] by the tool |
| One unit TVAC cycle (90 K, 1 K/min, 2 h dwell + 1 h test) | 9 | h | — |
| C/N for PER 20 %: impaired diff / clean diff / coherent MSK ref | 9.87 / 9.98 / 2.34 | dB | — |
| C/N for PER 10 % / 1 % (impaired diff) | 10.76 / 12.37 | dB | — |
| E_b/N_0 − C/N | 4.16 | dB | 10 log(25000/9600) |
| Freq-estimate RMS error at C/N 10 dB | 23.2 | Hz | — |
| Sensitivity PER 20 % / 1 % (LPF floor) | −118.8 / −116.2 | dBm | vs ITU-M2084 −120 dBm: +1.2 dB |
| Horizon margin over PER 20 % | 8.7 | dB | Ch. 4 margin 8.6 dB with assumed 10 dB |
| Check CRC-16/X.25("123456789") | 0x906E | — | published check value |
| Check MSK decision error at Eb/N0 2/4/6/8 dB vs Q(√(2Eb/N0)) | 0.0377/0.0125/0.0023/0.00017 vs 0.0375/0.0125/0.0024/0.00019 | — | closed form |
| Check PER at 10 dB: measured / BER independent / BER paired | 0.182 / 0.331 / 0.182 | — | paired-error model |

The result closes NUMBERS assumption **A3** (required C/N 10 dB): 9.9 dB at 20 % PER for a one-bit differential
demodulator with impairments.

<!-- merged from analysis/NUMBERS_ch15.md -->
### P2 — Chapter 15 number log (operations) and appendices A–B

Script `analysis/ch15_day_plan.py` (JSON `ch15_day_plan.json`, NPZ `ch15_day_plan.npz`), run 2026-12-03. Inputs:
**config** `orbit.yaml` TLE and five stations (5° masks), `subsystems/ttc.yaml` HIGH min_elevation_deg 10.0;
**ch05** `ch05_orbit_util.py`, `ch05_adc_sdr.json` (user rates 109.7 / 12.5 kbit/s, standby 0.94 W, bottom-up 3.24 W,
LOW capacity 30.9 MB/day); **ch04** T_sys 397.9 K; **O1 log** margin 22.2 W; **EXT** E1 3.5 W, E4 2500 MB, E5 48 B;
`subsystems/payload.yaml` image_size_mb 4. [ASSUMPTION] receive when sub-satellite point ≥ 45° N; A4 rate per unit
receive time; 20 images/day; AIS first on HIGH; STANDBY outside; 24 h from the TLE epoch, 10 s step; HK limits
±3 dB / +6 dB, 150 % overcurrent rule (simulation.yaml comment).

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Receive duty | 25.0 | % | — |
| Contact ≥5° / ≥10° this day | 19 910 / 14 300 | s | ch05 48 h average 19 775 / 14 320 |
| AIS / imagery produced | 12.0 / 83.9 | MB/day | — |
| HIGH capacity this day | 196.2 | MB | ch05 196.4 MB/day (0.1 %) |
| AIS share; AIS + images share; continuous AIS + images | 6.1 / 48.9 / 67.2 | % | — |
| AIS downlinked / left | 11.97 / 0.02 | MB | closure 0.0 MB |
| Peak AIS in segment 7 | 0.43 MB (0.02 %) | — | — |
| Receive time with station ≥5° / ≥10° | 57 / 42 | % | — |
| Latency HIGH only: median / p95 / max | 1.5 / 43.5 / 81.2 | min | O1 max contact gap 79.3 min |
| Latency with LOW: median / p95 | 0.2 / 39.7 | min | — |
| Payload orbit-average power; margin with plan / continuous | 1.58; 20.6 / 18.7 | W | between 0.94 and 3.5 W limits |
| Energy per orbit with plan; ratio to continuous | 2.49 Wh; 0.45 | — | — |
| HK noise floor nominal / yellow / red | −128.6 / ±3 / +6 | dBm / dB | T_ant 686 K / 1476 K |
| Line current bottom-up / E1 / trip (150 %) | 0.112 / 0.122 / 0.182 | A | — |
| STANDBY current (card Step 1) | 0.033 | A | 0.94 W / 28.8 V |
| P15.1 duty for LOW only | 64.4 | % | ch05 decoded_duty_fitting_low |
| P15.4 Beaufort latency median / p95 | 0.2 / 0.2 | min | Ch. 6: station in view 81 % |
| P15.7 T_ant for +3.5 dB | 783 | K | — |
| P15.8 spare HIGH; extra 4 MB images | 64.3 MB; 15 | — | — |

#### Appendices A–B (`analysis/app_reference_tables.py`, JSON `app_reference_tables.json`)

Constants: k = 1.380649e-23 J/K (−228.6 dBW/K/Hz), kT0 −174.0 dBm/Hz; NF↔T_e tables; noise in payload bandwidths;
FSPL at 513 km and 2607.6 km for seven frequencies (check: AIS nadir–horizon 14.12 dB = 20 log(2607.6/513));
field-width sums AIS msg 1/2/3 168, msg 5 424, msg 18 168, msg 27 96, DF17 112, AIS slot 256 bits (internal
consistency of Appendix B tables only); GPS L1 C/A chip 0.978 µs / 293.1 m, 1.0 ms code, 2.046 MHz, 1540 cycles per
chip, C/N0 of −158.5 dBW into 0 dBi at 290 K 45.5 dB-Hz.

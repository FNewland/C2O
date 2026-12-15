# S8 — Numbers

Every computed or assumed number in S8, with the script that produces it. Script: `analysis/00_baseline_check.py` (run 2026-12-01, Python 3, PyYAML; full output in `analysis/00_baseline_check.out` and `analysis/00_baseline_check.json`). Inputs are read from `sim/configs/eosat1/` at the configuration on disk on 2026-12-01; the script imports no simulator code, so it is a second route to the numbers the simulator flies.

Labels: **C** calculated, **E** estimated (basis given), **A** assumed (`[ASSUMPTION: …]`), **X** proposed EOSAT-1 extension (see EOSAT1_EXTENSIONS.md).

## Inputs read from the configuration

| Input | Value | Source |
|---|---|---|
| Mean altitude | 513.0 km | orbit.yaml `altitude_km` |
| Earth radius (spherical) | 6371.0 km | orbit.yaml `earth_radius_km` |
| S-band downlink / uplink | 2200.0 / 2025.0 MHz | subsystems/ttc.yaml `dl_freq_mhz`, `ul_freq_mhz` |
| UHF beacon | 437.5 MHz, 1.0 W, 0 dBi, 1000 bit/s | ttc.yaml `beacon.*` |
| EIRP at antenna port, patch gain | 3.0 dBW, 3.0 dBi (EIRP 6.0 dBW at 2.0 W RF) | ttc.yaml `eirp_dbw`, `sc_gain_dbi`, `pa_ref_power_w` |
| Losses | atm 0.5 dB at and above 30° (scaled by sin 30°/sin e below 30°; the ttc.yaml comment calls it a zenith figure), pol 0.3 dB, impl 2.0 dB; G/T de-rate 1.5 dB below 10°, 0.5 dB below 30° | ttc.yaml |
| Required Eb/N0 (uncoded), coding gains | 9.6 dB; 7.5 dB conv+RS (SAFE, LOW), 6.0 dB RS (HIGH) | ttc.yaml |
| Station G/T | Iqaluit 20.0, Troll 18.5, Svalbard 21.5, Inuvik 22.0, O'Higgins 20.0 dB/K; 200 W HPA | planning/ground_stations.yaml |
| TC uplink rate | 4000 bit/s | ttc.yaml `tc_uplink_rate_bps` |
| Uplink budget figures | ground EIRP 53 dBW, S/C T_sys 800 K | manual/05_ttc.md §3.1 |
| UHF element length | 0.17 m | geometry.yaml `antennas[uhf_dipole].length_m` |
| Transmitter DC power | 5 W (LOW/SAFE), 11 W (HIGH) | subsystems/eps.yaml |

## Headline numbers

### N1 — Slant range and free-space path loss at the 5° mask

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Slant range at 5° (R = 6371.0 km) | 2110.8 | km | C |
| Slant range at 5° (R = 6378.137 km, as `sim/tools/link_budget_ladder.py`) | 2111.7 | km | C |
| FSPL downlink 2200 MHz at 5° | 165.79 | dB | C |
| FSPL uplink 2025 MHz at 5° | 165.07 | dB | C |
| FSPL UHF beacon 437.5 MHz at 5° | 151.76 | dB | C |
| FSPL downlink at zenith (513 km) | 153.50 | dB | C |

Checks: (1) the second formula 32.45 + 20 log f[MHz] + 20 log d[km] gives 165.79 dB, agreeing to 0.003 dB; (2) limiting case: range at 90° equals the altitude exactly; range at 0° equals the closed form √((R+h)² − R²) = 2607.6 km; (3) `rfsim.yaml` carries 153.5 dB at nadir, matching the zenith value. The 0.9 km difference between the two Earth radii moves FSPL by 0.004 dB; the text uses orbit.yaml's radius and notes the difference once.

### N2 — S-band downlink margin at 5° (NOMINAL 2 W, EIRP 6.0 dBW)

| Station | SAFE 1 kbit/s | LOW 16 kbit/s | HIGH 128 kbit/s |
|---|---|---|---|
| Iqaluit | 50.0 | 38.0 | 27.5 |
| Troll | 48.5 | 36.5 | **26.0** (worst) |
| Svalbard | 51.5 | 39.5 | 29.0 |
| Inuvik | 52.0 | 40.0 | 29.5 |
| O'Higgins | 50.0 | 38.0 | 27.5 |

All values dB, label C. Losses at 5°: 2.87 + 0.3 + 2.0 = 5.17 dB. C/N0 at Iqaluit, 5°: 82.1 dB-Hz.

Checks: (1) two routes inside the script (Eb/N0 − required, and C/N0 − required C/N0) agree to machine precision; (2) the published table in manual/05_ttc.md §3.2 and `sim/tools/link_budget_ladder.py` (run 2026-12-01) give 26.0 / 38.0 / 50.0 dB, agreeing to 0.03 dB (the residual is the Earth-radius difference); (3) the uncoded requirement of 9.6 dB gives BPSK BER = ½ erfc(√(Eb/N0)) = 9.7 × 10⁻⁶, confirming the "10⁻⁵ at 9.6 dB" design point; (4) rung steps are 10 log(16) = 12.04 dB and 10 log(8) = 9.03 dB, as the manual states.

### N3 — S-band uplink at 5°

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Spacecraft G/T (3 dBi, T_sys 800 K) | −26.0 | dB/K | C |
| Uplink C/N0 (ground EIRP 53 dBW) | 85.3 | dB-Hz | C |
| Uplink Eb/N0 at 4 kbit/s | 49.3 | dB | C |
| Uplink margin against 9.6 dB | 39.7 | dB | C |
| Received power at the spacecraft antenna port, 5° | −84.2 | dBm | C |
| T_sys from a noise-figure chain (T_ant 290 K, feed 0.5 dB, NF 3.5 dB) | 649 | K | X |
| Receiver sensitivity at 4 kbit/s, Eb/N0 9.6 dB, T_sys 649 K | −124.9 | dBm | X |

Checks: (1) a 9 m dish at 2025 MHz with aperture efficiency 0.55 `[ASSUMPTION: η = 0.55]` has 43.0 dBi, so a 200 W HPA at full power gives 66.0 dBW; the manual's 53 dBW therefore implies 13.0 dB of back-off, a conservative but plausible operating point; (2) the NF-chain T_sys of 649 K is 0.9 dB below the manual's 800 K, so the manual figure carries about 1 dB of margin on noise; (3) received power −84 dBm sits 41 dB above the sensitivity estimate, consistent with the 39.7 dB Eb/N0 margin. Finding: the manual states "> 6 dB at 5°" and `rfsim.yaml` sets `tc_uplink_eb_n0_db: 25.0`; both are far below the 49.3 dB the manual's own inputs give (open question Q6).

### N4 — UHF beacon margin at 5° (1 W, 0 dBi, −8.0 dB/K station, 1 kbit/s)

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Margin with the S-band G/T de-rate applied (as `ttc_basic` does) | 29.1 | dB | C |
| Margin without de-rate | 30.6 | dB | C |

Checks: (1) rebuilt by differences from the S-band SAFE rung at Iqaluit (50.05 dB): −6.0 dB EIRP, +14.03 dB path loss, +1.72 dB atmosphere (1.15 dB against 2.87 dB at 5°), −2.7 dB polarisation, −28.0 dB G/T, same rate and coding → 50.05 − 20.95 = 29.1 dB, identical; (2) Finding: the comment in ttc.yaml quotes "~27 dB" (and "~46 dB" for LOW S-band, which predates the 2026-11-28 EIRP correction); the computed value is 29.1 dB. The text uses 29.1 dB and the comment should be updated by the simulator owner (open question Q8).

### N5 — Frequency plan: coherent turnaround and Doppler

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Downlink a 221/240 coherent transponder would produce from 2025.0 MHz | 2199.095 | MHz | C |
| Uplink needed for a coherent 2200.0 MHz downlink | 2025.833 | MHz | C |
| Offset of configured downlink from coherent value | −905 | kHz | C |
| Circular orbital speed at 513 km | 7609 | m/s | C |
| Maximum range rate at 5° (overhead pass, non-rotating Earth) | 7016 | m/s | C |
| Maximum Doppler, uplink 2025 MHz | ±47.4 | kHz | C |
| Maximum Doppler, downlink 2200 MHz | ±51.5 | kHz | C |
| Maximum Doppler, UHF 437.5 MHz | ±10.2 | kHz | C |

Checks: (1) range rate is bounded by orbital speed (7016 < 7609 m/s) and equals v·R cos e /(R + h); (2) the rfsim `doppler_ramp` example uses 48 kHz at 550 km, same order; (3) the period from 513 km on a sphere is 94.74 min, against 94.49 min from the TLE mean motion (15.24 rev/day); the 0.25 min difference is the gap between mean geodetic altitude and the Brouwer semi-major axis (a − R = 497.9 km), immaterial for Doppler at the 1 % level. Finding: EOSAT-1's 2025.0/2200.0 MHz pair is not a CCSDS 221/240 coherent pair, so the transponder cannot do coherent two-way Doppler or turnaround ranging as configured (open question Q4).

### N6 — Antenna sizing and the hemispherical gain bound

| Quantity | Value | Unit | Label |
|---|---|---|---|
| UHF wavelength at 437.5 MHz | 0.685 | m | C |
| Quarter wave | 0.171 | m | C |
| Half-wave dipole tip to tip | 0.343 | m | C |
| geometry.yaml element length | 0.170 | m | config |
| S-band patch on RO4003C (εr 3.55, h 1.524 mm): width W | 45.2 | mm | X |
| Effective permittivity | 3.35 | — | X |
| Resonant length L | 35.8 | mm | X |
| Gain of an ideal uniform hemispherical radiator | 3.01 | dBi | C |
| Single-patch cos^q model with 6.5 dBi boresight: q | 1.23 | — | X |
| Angle off boresight where gain falls to 3.0 dBi | 58.6 | deg | X |
| Gain at 60° / 80° off boresight | 2.8 / −2.9 | dBi | X |
| Loss of a two-way equal splitter feeding both patches | 3.01 | dB | C |

Checks: (1) limiting case εr → 1 gives L → λ/2 = 68.1 mm; the computed ratio L/L_air = 0.525 is close to 1/√εeff = 0.546, the difference being the two fringing extensions ΔL; (2) the cos^q model with q = 0 returns 3.01 dBi, the uniform-hemisphere bound; (3) the geometry.yaml length of 0.170 m matches λ/4 = 0.171 m, so it is read as the length of one arm of a half-wave dipole (extension E8). Finding: the configured 3.0 dBi "attitude-independent" gain equals the best any antenna can do uniformly over a hemisphere; a real patch exceeds it only within about 59° of boresight and falls below it towards the spacecraft's equatorial belt, so S8 treats 3.0 dBi as a budget value inside a coverage cone and computes attitude-dependent margins elsewhere (open question Q2).

## Supporting numbers

### S1 — Occupied bandwidth per rung (SRRC α = 0.35)

| Rung | Coded symbol rate | Occupied bandwidth | Manual | Label |
|---|---|---|---|---|
| SAFE | 2304 sym/s | 3.11 kHz | 3.1 kHz | C |
| LOW | 36 856 sym/s | 49.76 kHz | 49.8 kHz | C |
| HIGH | 73 713 sym/s | 99.51 kHz | 99.5 kHz | C |

Method: bit rate × 255/223 (RS) × 1115/1107 (frame factor quoted in ttc.yaml) × 2 (r = ½ convolutional, SAFE/LOW) ÷ bits per symbol × (1 + α). Check: agrees with manual/05_ttc.md §2.4 to 0.05 kHz. Note for the text: the manual's "symbol rate" column (1 / 16 / 64 kBd) is the uncoded rate; the coded channel symbol rate is 2.3 / 36.9 / 73.7 ksym/s.

### S2 — Power amplifier efficiency and dissipation

| Quantity | Value | Unit | Label |
|---|---|---|---|
| DC-to-RF efficiency at 2.0 W RF / 11 W DC | 18.2 | % | C |
| Heat into the TT&C node at 2.0 W RF | 9.0 | W | C |
| Efficiency implied by the 5.0 W "HIGH" PA level on 11 W | 45.5 | % | C |
| Efficiency implied by eps.yaml's LOW comment (0.5 W RF on 5 W) | 10.0 | % | C |

Check: tcs.yaml bills 85 % of `ttc_tx` as heat, i.e. 9.35 W at 11 W; the 9.0 W here agrees within 0.35 W. The 45.5 % figure is outside the 20–35 % range ttc.yaml itself states for S-band SSPAs (open question Q7).

### S3 — Harmonic and two-tone intermodulation screen

All products m·f_S,TX + n·f_UHF,TX with |m| + |n| ≤ 5 were tested against the S-band receiver (2025.0 MHz) and GPS L1 (1575.42 MHz) within ±15 MHz. **No product falls within 15 MHz of either receiver.** Label C. Check by hand: the nearest UHF harmonic to the S-band receiver is 5 × 437.5 = 2187.5 MHz, 162.5 MHz above 2025 MHz; the nearest to GPS L1 is 4 × 437.5 = 1750 MHz. Chapter 13 extends the screen to seventh order and adds the GPS L2 and imager-clock frequencies.


# Chapter numbers (merged from `analysis/NUMBERS_chNN.md`, review pass 2026-12-03)

The per-chapter files stay in `analysis/` as the authors' working records; the sections below are verbatim copies with headings demoted one level. All scripts were rerun on 2026-12-03 from a clean shell and reproduced every recorded output bit for bit (REVIEW.md §1).

## S8 Chapter 1 — Numbers

Script: `analysis/ch01_requirements_table.py` (run 2026-12-01; output `analysis/ch01_requirements_table.out`). Reads `sim/configs/eosat1/subsystems/ttc.yaml`, `subsystems/eps.yaml`, `planning/ground_stations.yaml`, `rfsim.yaml`, `orbit.yaml`; imports no simulator code. Labels: C calculated, A assumed, X extension, cfg configured value. Margins quoted in Chapter 1 (26.0, 29.1 dB) come from Chapter 3 (`NUMBERS_ch03.md`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Uplink / downlink carriers | 2025.0 / 2200.0 | MHz | cfg | `ul_freq_mhz`, `dl_freq_mhz` | — |
| Carrier separation | 175.0 | MHz | C | as above | by hand |
| TC rate | 4000 | bit/s | cfg | `tc_uplink_rate_bps` | — |
| EIRP at 2.0 W | 6.0 | dBW | C | `eirp_dbw` 3.0 + `sc_gain_dbi` 3.0 | exact 10 log 2 + 3 = 6.010; config rounding −0.010 dB |
| PA output at nominal level | 3.01 dBW / 33.01 dBm | — | C | `pa_ref_power_w` 2.0 | 10 log 2 |
| EIRP at PA levels 1.0 / 2.0 / 5.0 W | 2.99 / 6.00 / 9.98 | dBW | C | `pa_*_power_w` | differences ±3.01 dB, +3.98 dB match ttc.yaml comment |
| DC-to-RF efficiency at 1.0 / 2.0 / 5.0 W on 11 W | 9.1 / 18.2 / 45.5 | % | C | eps `transponder_hi_power_w` | 45.5 % vs ttc.yaml "20–35 %" range (finding, Ch 7) |
| PA heat at 2.0 W RF | 9.0 | W | C | 11 − 2 | tcs.yaml 0.85 × 11 = 9.35 W, within 0.35 W |
| Receiver DC | 1.5 | W | cfg | `transponder_rx_power_w` | — |
| TLE period | 94.49 | min | C | mean motion 15.24 rev/day | sphere at 513 km: 94.74 min (0.25 min, altitude definition, D3) |
| Receiver energy per orbit / per day | 2.36 / 36.0 | Wh | C | 1.5 W × period, × 24 h | dimensional |
| Receiver energy per orbit as % of 100 Wh battery | 2.4 | % | C | eps `battery.capacity_wh` 100 | — |
| HK generation | 1759.4 | bit/s | C | Σ 8 L/T over the 11 structures of `telemetry/hk_structures.yaml`, packet = parameters + 19 octets (changed 2026-12-15; was 1378.5 from the `ttc.yaml` comment) | S7 NUMBERS H1a 1759.4 |
| HK channel rate | 2026 | bit/s | C | × 255/223 × 1115/1107 | S7 H1c 2026.4; the `ttc.yaml` comment's 1588 bit/s follows from its stale 1378.5 |
| LOW duty for real-time HK | 12.7 | % | C | 2026 / 16 000 | S7 H1d 12.67 %; `ttc.yaml` comment 9.9 % is stale |
| SID 11 rate | 7.47 | bit/s | C | 28 B / 30 s | manual 7.5 bps |
| SAFE headroom over SID 11 | 134 | × | C | 1000 / 7.47 | ttc.yaml "134x" |
| Beacon burst / duty | 0.224 s / 0.747 % | — | C | 28 B at 1 kbit/s per 30 s | ttc.yaml comment 0.75 % |
| Beacon orbit-average DC | 0.212 | W | C | 0.2 standby + 1.6 × duty | keying part 0.0134 W vs comment 0.013 W |
| Image dump at HIGH | 262.1 | s | C | 4 MiB / 128 kbit/s | ttc.yaml comment 262.1 s |
| Rung steps | 12.04 / 9.03 | dB | C | 10 log 16, 10 log 8 | manual §2.4 |
| Command-loss timeout | 24 | h | C | 86 400 s | — |
| Occupied bandwidths (RF-09) | 3.11 / 49.76 / 99.51 | kHz | C | see NUMBERS_ch02 | manual 3.1 / 49.8 / 99.5 |
| Margin policy (≥ 3 dB worst case; mean − 2σ TM, − 3σ TC) | — | — | X (proposed) | `EXTENSIONS_ch01.md` | YUEN82 §1.3.2.3 criterion |

Problem answers (Chapter 1): 1.4 duty 0.747 %, 0.212 W; 1.7 2.36 Wh, 36.0 Wh, 2.4 %; 1.8 2.99/6.00/9.98 dBW and 9.1/18.2/45.5 % — all from the script above.

## S8 Chapter 2 — Numbers

Scripts (run 2026-12-01): `analysis/ch02_doppler.py` (SGP4 propagation of the `orbit.yaml` TLE, 48 h from epoch 2026-08-20 12:00 UTC, 2 s step, TEME → Earth-fixed by GMST, WGS-84 stations from `planning/ground_stations.yaml`; output `ch02_doppler.out`, series `ch02_doppler_series.npz`) and `analysis/ch02_frequency_plan.py` (output `ch02_frequency_plan.out`). Dependencies: numpy, pyyaml, sgp4 (MIT). No simulator code imported.

### Coherent turnaround (Worked Example 2.1)

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| 2025.0 × 240/221 | 2199.095 | MHz | C | matches NUMBERS.md N5 |
| 2200.0 × 221/240 | 2025.833 | MHz | C | N5 |
| Offset of configured downlink | −905 | kHz | C | ≫ TCXO error (±4.4 kHz), so not a tolerance |
| Ratio configured / 240/221 | 1.08642 / 1.08597 | — | C | by hand |

### Doppler (Worked Example 2.2)

| Quantity | Svalbard 85.5° | Inuvik 10.1° | Unit | Label |
|---|---|---|---|---|
| Passes above 5° in 48 h (five stations) | 103 | | — | C |
| Duration | 548 | 326 | s | C |
| Minimum range | 507.1 | 1706.3 | km | C |
| Max range rate | 7087 | 4249 | m/s | C |
| Max Doppler 2025.0 / 2200.0 / 437.5 MHz | 47.9 / 52.0 / 10.3 | 28.7 / 31.2 / 6.2 | kHz | C |
| Max Doppler rate 2200.0 / 2025.0 / 437.5 MHz | 790 / 728 / 157 | 235 / 217 / 47 | Hz/s | C |

Checks: (1) max range rate over all 103 passes 7094 m/s < orbital speed 7609 m/s; (2) closed-form overhead bound at 5° (non-rotating, 513 km) 7016 m/s → 51.5 kHz at 2200 MHz; propagated exceeds it by 1 % (TLE mean altitude ≈ 506 km per series baseline; Earth rotation); (3) closed-form zenith range acceleration v²R/((R+h)h) = 104.5 m/s² → 767 Hz/s at 2200 MHz; propagated 85.5° pass 790 Hz/s (+3 %, lower altitude and rotation); flat limit v²/h = 112.9 m/s²; (4) Doppler ratio between carriers equals frequency ratio.

### Bandwidth (Worked Example 2.4)

| Mode | Coded symbol rate | (1+α)Rs | 99 % bandwidth | Unit | Label |
|---|---|---|---|---|---|
| SAFE | 2304 | 3.11 | 2.69 | sym/s, kHz | C |
| LOW | 36 856 | 49.76 | 43.00 | sym/s, kHz | C |
| HIGH | 73 713 | 99.51 | 86.00 | sym/s, kHz | C |
| TC (assumed SRRC 0.35) | 4000 | 5.40 | 4.67 | sym/s, kHz | C, A |

99 %/(1+α)Rs = 0.864 (numerical integration of the raised-cosine PSD; check in ch04: Welch estimate of simulated QPSK 1.164 Rs vs analytic 1.167 Rs). Spectral efficiency 0.32 (SAFE, LOW), 1.29 (HIGH) bit/s/Hz. HIGH = 0.11 % of 90 MHz. Manual check: 3.1 / 49.8 / 99.5 kHz.

### Allocation edges and candidate pair (S8-DR-21)

| Quantity | Value | Unit | Label |
|---|---|---|---|
| Downlink emission below 2200 MHz (HIGH) | 49.8 (54.2 with ±2 ppm TCXO) | kHz | C |
| Uplink emission below 2025 MHz (TC) | 2.7 (50.6 with Doppler pre-compensation) | kHz | C |
| Beacon clearance to 438 MHz edge (with TCXO) | 497.6 | kHz | C |
| Candidate pair | 2205.0 / 2030.4375 | MHz | C |
| Candidate clearances dl / ul | 4946 / 5387 | kHz | C |
| FSPL change of candidate dl / ul | 0.020 / 0.023 | dB | C |

### Oscillator budget (Worked Example 2.3)

| Quantity | Value | Unit | Label |
|---|---|---|---|
| TCXO ±2 ppm at 2025 / 2200 MHz | 4.05 / 4.40 | kHz | X (E5) |
| Ageing | 1 ppm/yr × 3 yr = 3 ppm → 6.08 / 6.60 kHz | — | A |
| Spacecraft receiver offset BOL / EOL | 51.9 / 58.0 | kHz | C |
| Margin to ±60 kHz BOL / EOL | 8.1 / 2.0 | kHz | C |
| Station search BOL / EOL | 56.4 / 63.0 | kHz | C |

### Beacon band move (S8-DR-23)

Path-loss change 20 log(437.5/f): +0.77 dB at 400.5 MHz, +0.75 dB at 401.5 MHz (C). UHF vs S-band FSPL difference 14.03 dB.

### Problem answers

2.2: 191.9 kHz, 2857 Hz/s; 2.3: ±11.2 kHz; 2.4: 2067.2708 MHz; 2.5: 1.0 Msym/s, 1.35 MHz, 1.17 MHz (script `problems` block).

## S8 Chapter 3 — Numbers

Scripts (run 2026-12-01; outputs `*.out` alongside): `ch03_downlink_budget.py` (core functions), `ch03_tsys_cascade.py`, `ch03_uplink_budget.py`, `ch03_pattern_margin.py`, `ch03_margin_statistics.py` (10⁶ samples, seeds fixed; samples `ch03_mc_samples.npz`), `ch03_problems.py`. Inputs: `ttc.yaml`, `ground_stations.yaml`, `orbit.yaml` (513 km, R 6371.0 km), manual/05_ttc.md §3.1, extensions E2, E4, E5. No simulator code imported.

### EIRP chain (WE 3.1)

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| PA output | 3.01 / 33.01 | dBW / dBm | C | 10 log 2 |
| After coax+SMA / switch / mismatch (E4) | 2.51 / 2.01 / 1.71 | dBW | X | E4 sums to 2.0 dB |
| Radiated EIRP (3.0 dBi) | 4.71 | dBW | C | — |
| Net incl. 0.7 dB modem loss vs config 6.0 − 2.0 | 4.01 vs 4.00 | dBW | C | agree to config rounding |
| Mismatch at VSWR 1.5 | 0.18 | dB | C | E4's 0.3 dB ↔ VSWR 1.70 (note to Ch 12) |

### Downlink (WE 3.3), 5° unless stated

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

### T_sys and G/T (WE 3.2)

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

### Uplink (WE 3.6)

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

### Pattern margin (WE 3.4, Fig 3.3)

q = 1.233; single patch 3.0 dBi at 58.6°. Nadir pass HIGH Troll: see Table 3.3 (`nadir_pass_high_troll`); min 24.39 dB at 5°; spread 16.16 (scalar) vs 21.24 dB (pattern). Sphere (switched pair): min −10 dBi near 87–93°; fraction < 3.0 dBi 0.521, < 0 dBi 0.297; worst margins Troll 5° HIGH/LOW/SAFE 12.97 / 23.51 / 35.55 dB; HIGH closes above −22.97 dBi. Check: q = 0 limit gives 3.01 dBi (N6).

### Statistics (WE 3.5)

| Case | Design | Worst | Design − RSS | Mean | σ | Mean − 2σ | Mean − 3σ | MC 2.275 % / 0.135 % |
|---|---|---|---|---|---|---|---|---|
| Downlink HIGH Troll 5° | 25.97 | 20.72 | 23.76 | 25.06 | 0.94 | 23.18 | 22.25 | 23.25 / 22.60 |
| Uplink 5° 800 K | 39.71 | 34.81 | 37.41 | 38.96 | 0.90 | 37.17 | 36.28 | 37.24 / 36.56 |

Tolerance values are [ASSUMPTION] (Tables 3.4, 3.5). Checks: MC mean and σ equal analytic to 0.01 dB; MC minimum of 10⁶ samples 21.71 dB > worst case. Correlated PA/feed case: σ 1.05 dB, mean − 2σ 22.92 dB.

### Beacon (WE 3.7)

EIRP 0.0 dBW; FSPL 151.76 dB; atm 1.15 dB; G/T −9.5 dB/K (with de-rate); C/N0 61.20 dB-Hz; margin 29.10 dB (30.60 without de-rate). Differences from SAFE Iqaluit: −6.00, +14.03, +1.72, −2.70, −28.00 → −20.95 dB; 50.05 − 20.95 = 29.10 (N4 check).

### Problem answers (`ch03_problems.py`)

3.1: 1726.3 km, C/N0 58.02 dB-Hz, margin 6.20 dB (A: G/T −15 dB/K, required 12.0 dB). 3.2: 917.1 K, −123.36 dBm. 3.3: −1.0 dB; −1.00 dB G/T (290 K), −1.50 dB (18.3 K). 3.4: 5.0°, 24.61 dB. 3.5: RSS 2.21 dB, worst −5.25 dB. 3.6: 64.8 % < 0 dBi, 76.0 % < 3.0 dBi. 3.7: 30.15 / 28.89 dB at 10°. 3.8: 29.96 dBi, 41.97 dBW, 28.68 dB. 3.9: σ 1.05 vs 0.94 dB; 22.92 vs 23.18 dB.

## S8 Chapter 4 — Numbers

Scripts (run 2026-12-01; outputs `*.out`): `ch04_occupied_bw.py` (independent numpy modulator: SRRC α 0.35 span 16 symbols, 16 samples/symbol, 40 000 symbols, GMSK BT 0.5 h 0.5; Welch PSD nperseg 4096, no detrend; spectra `ch04_psd.npz`), `ch04_pa_regrowth.py` (Rapp p = 2 [ASSUMPTION]; series `ch04_regrowth.npz`), `ch04_iq_imbalance.py`, `ch04_problems.py`. No simulator code imported.

### Envelopes and bandwidth (Table 4.2)

| Modulation | PAPR 99.99 % (dB) | Min envelope / rms | 99 % BW / Rs | Label |
|---|---|---|---|---|
| BPSK NRZ | 0.00 | 1.00 | 20.3 (closed-form sinc²; Welch capped at 11.1 by ±8 Rs sample band) | C |
| BPSK SRRC | 3.98 | 0.00 | 1.164 | C |
| QPSK SRRC | 3.75 | 0.00 | 1.164 | C |
| OQPSK SRRC | 3.41 | 0.43 | 1.164 | C |
| GMSK BT 0.5 | 0.00 | 1.00 | 1.03 (per bit rate) | C |

Checks: SRRC Welch 1.164 vs analytic raised-cosine 1.167 (0.3 %); GMSK envelope constant to machine precision.

Rungs: SAFE/LOW/HIGH (1+α)Rs 3.11/49.76/99.51 kHz; 99 % analytic 2.69/43.00/86.00 kHz (Welch 2.68/42.90/85.81); HIGH as BPSK 199.02 kHz; HIGH as GMSK 99 % 152.0 kHz; occupied Hz per bit/s 3.11 (SAFE, LOW), 0.78 (HIGH). 99 % bandwidth BPSK at 1e-5: required Eb/N0 9.59 dB.

PCM/PM (Table 4.1): β 0.8/1.0/1.1/1.2/1.3 rad → carrier −3.14/−5.35/−6.87/−8.82/−11.45 dB, data −2.89/−1.50/−1.00/−0.61/−0.32 dB (cos²β, sin²β).

PAPR → peak power for 2.0 W mean QPSK: 4.74 W.

### Spectral regrowth (Table 4.4)

| Point | QPSK ACPR | OQPSK ACPR | GMSK ACPR | Out-of-band power Q/OQ/G |
|---|---|---|---|---|
| IBO 20 (OBO 20.0) | −49.7 | −49.7 | −33.7 | 0.00/0.00/0.08 % |
| IBO 3 (OBO 3.68/3.66) | −33.8 | −33.0 | −33.7 | 0.08/0.10/0.08 % |
| IBO 0 (OBO 1.85/1.78) | −26.6 | −26.1 | −33.7 | 0.44/0.49/0.08 % |
| OBO 1.0 (IBO −2.35/−1.95) | −22.8 | −23.1 | −33.7 | 1.04/0.96/0.08 % |
| Hard limiter | −16.6 | −19.1 | −33.7 | 5.68/2.41/0.08 % |

ACPR ≤ −30 dB [ASSUMPTION criterion]: QPSK OBO 2.73 dB (IBO 1.6), OQPSK OBO 2.88 dB (IBO 1.9). E9 point (rating 33 dBm = 1 dB below saturation [ASSUMPTION]): output 31.27 dBm = 1.34 W; cost 1.74 dB; HIGH Troll 5° margin 25.97 → 24.24 dB. Checks: linear-limit ACPR equals unamplified waveform (−49.7 dB); GMSK invariant under AM/AM; hard-limit ordering QPSK > OQPSK > GMSK.

### I/Q imbalance (Table 4.5)

| Case | IRR (dB) | Small-angle IRR | EVM QPSK (%) | Loss QPSK / BPSK (dB) |
|---|---|---|---|---|
| 0.5 dB, 0° | 30.82 | 30.57 | 2.88 | 0.07 / 0.00 |
| 0 dB, 5° | 27.20 | 27.20 | 4.37 | 0.15 / 0.01 |
| 0.5 dB, 2° (rfsim example) | 29.46 | 29.27 | 3.37 | 0.09 / < 0.01 |
| 0.5 dB, 5° (CCSDS 401 §2.4.12A limit) | 25.63 | 25.56 | 5.23 | 0.22 / 0.01 |
| 1.0 dB, 2° | 24.42 | 23.95 | 6.01 | 0.28 / < 0.01 |

Checks: zero imbalance → infinite IRR and zero loss; ideal required Eb/N0 9.59 dB (= configured 9.6 dB). Modem allowance 0.7 dB (E4) − 0.22 dB = 0.48 dB left.

### Problem answers (`ch04_problems.py`)

4.1: 9.9 kHz. 4.2: 3.75 dB, 0, OQPSK 0.43. 4.4: 24.42 dB. 4.6: −6.87 / −1.00 dB. 4.7: 8PSK 44.4 Msym/s, 60.0 MHz; QPSK 66.7 Msym/s, 90.0 MHz; 12.97 vs 9.59 dB (penalty 3.38 dB).

## S8 Chapter 5 — Numbers

Every computed number in `chapters/05_coding_and_framing.md`. Scripts run 2026-12-01 (Python 3, numpy, scipy, PyYAML, reedsolo); outputs in the matching `.out` and `.json` files. Labels: C calculated, A assumed, X extension.

### Frame and expansion — `ch05_frame_expansion.py`

Inputs: `rfsim.yaml` `ccsds.tm_frame_length` 1115, `fecf_present`, `rs_enabled`; `ttc.yaml` `tm_rate_tiers`; SRRC 0.35 (`rfsim.yaml` `rrc_rolloff`); 6-byte header, 2-byte FECF, 4-byte ASM (CCSDS132/131); 1759.4 bit/s HK packets (summed from `telemetry/hk_structures.yaml`; changed 2026-12-15 from the 1378.5 of the `ttc.yaml` comment).

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Interleaving depth I | 5 | — | C | 1115 = 5 × 223 exactly (assert in script) |
| Data field | 1107 | B | C | 1115 − 8 |
| RS codeblock / CADU | 1275 / 1279 | B | C | smo_rfsim encoders measured 1275 / 1279 B (route 2) |
| Conv. channel bits per frame | 20 464 | bit | C | smo_rfsim conv output 2560 B incl. 6-bit tail; 2 × 1279 × 8 = 20 464 without tail |
| Channel bits per info bit, concat / RS only | 2.3107 / 1.1554 | — | C | NUMBERS S1 factor 2.3035 / 1.1518 + ASM 0.31 % |
| ASM overhead | 0.31 | % | C | 1279/1275 − 1 = 0.314 % |
| Symbol rate SAFE / LOW / HIGH | 2310.7 / 36 972.0 / 73 944.0 | sym/s | C | S1 2303.5 / 36 856.4 / 73 712.7 × 1.00314 |
| Occupied BW SAFE / LOW / HIGH | 3.12 / 49.91 / 99.82 | kHz | C | manual §2.4 3.1 / 49.8 / 99.5 (no ASM) |
| Frame period SAFE / LOW / HIGH | 8.856 / 0.553 / 0.069 | s | C | 1107 × 8 / rate |
| HK channel rate (S1 factor / with ASM) | 2026.4 / 2032.8 | bit/s | C | S7 H1c 2026.4 and Table 5.4 2032.8 |
| Transition density idle / randomised | 0.040 / 0.498 | — | C | random data limit 0.5 |
| Header+FECF overhead 1115 B / 223 B | 0.72 / 3.59 | % | C | 8/1115, 8/223 |

### Coding gain — `ch05_coding_gain.py` (seed 20261201)

Inputs: `ttc.yaml` `required_eb_n0_db` 9.6, `coding_gain_db` 7.5 / 6.0; target BER 1e-5; distance spectrum of the (171,133) code c_d = 36, 211, 1404, 11 633, 77 433, 502 690 (d = 10 … 20).

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Uncoded required Eb/N0 | 9.59 | dB | C | BER at 9.6 dB = 9.74e-6 (N2 check 3) |
| Conv. soft, union bound | 4.17 | dB | C | Monte Carlo 8.25e-5 vs UB 1.05e-4 at 3.5 dB; 1.30e-5 vs 1.84e-5 at 4.0 dB |
| Conv. hard, union bound | 6.52 | dB | C | soft − hard = 2.35 dB (textbook ~2 dB) |
| Concatenated (ideal interleaving) | 2.25 | dB | C | interpolated between MC-based points 2.33 dB (1.41e-6) and 2.08 dB (4.91e-4); right of capacity −0.09 dB |
| RS(255,223) alone, hard | 6.16 | dB | C | leading term carries 60.5 % (limit p→0); right of capacity 2.84 dB |
| RS rate penalty | 0.58 | dB | C | 10 log(255/223) |
| Capacity limits r = 1/2 / 0.437 / 0.875 | 0.19 / −0.09 / 2.84 | dB | C | r=1/2 BI-AWGN limit 0.19 dB published widely |
| Gains conv / concat / RS | 5.42 / 7.34 / 3.43 | dB | C | differences of the above |
| Configured − computed, concat / RS | 0.15 / 2.56 | dB | C | finding S8-DR-50 |
| HIGH margin Troll 5°, corrected | 23.4 | dB | C | 26.0 (N2) − 2.56 |

Not yet done: overlay of the concatenated curve on the CCSDS130_1 published I = 5 curve (published benchmark); listed in CHANGES_ch05.md.

### Telecommand — `ch05_cltu.py`

Inputs: CLTU format from CCSDS231 / `smo_rfsim/ccsds/tc_cltu.py`; 4000 bit/s; uplink Eb/N0 49.3 dB (N3).

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| 32 B frame: blocks / fill / CLTU / time / efficiency | 5 / 3 / 50 B / 0.100 s / 64 % | — | C | smo_rfsim encode_cltu gives 50 B |
| 1024 B frame: blocks / CLTU / time / efficiency | 147 / 1186 B / 2.372 s / 86.3 % | — | C | smo_rfsim gives 1186 B |
| 99 % acceptance 32 B, SEC / DET | 6.76 / 9.03 | dB | C | limit: acceptance → 1 as Eb/N0 → ∞ |
| 99.9 % acceptance 32 B, SEC | 7.65 | dB | C | — |
| 99 % acceptance 1024 B, SEC / DET | 8.01 / 10.50 | dB | C | — |
| Acceptance at 9.6 dB, 32 B SEC / DET | 0.99999907 / 0.99694 | — | C | DET < SEC as required |
| Margin over 99 % (32 B SEC) at 49.3 dB | 42.5 | dB | C | — |
| P(≥3 errors / block) at 9.6 / 6 dB | 3.66e-11 / 4.86e-4 | — | C | — |
| smo_rfsim single errors corrected | 64 / 64 | — | C | exhaustive test |

### Problems and estimates — `ch05_problems.py`

| Quantity | Value | Unit | Label |
|---|---|---|---|
| P1 frame / RS factor / channel bits per info bit | 1195 B / 1.0669 / 1.0775 | — | C |
| P2 BW BPSK concat / QPSK concat; gain difference | 399.3 / 199.6 kHz; 3.91 dB | — | C |
| P3 randomiser period | 255 | bit | C |
| P4 64 B: blocks / fill / CLTU / time / efficiency | 10 / 6 / 90 B / 180 ms / 71.1 % | — | C |
| P5 DET − SEC at 99 % | 2.27 | dB | C |
| P6 gain for 3 dB margin, RS / concat | −17.4 / −21.4 | dBi | C |
| P7 conv. bits / symbols affected; RS symbol errors | 6 / 12; 1 | — | C |
| P8 frame period 223 B at SAFE | 1.72 | s | C |
| Software RS load at 128 kbit/s on 80 MHz OBC | 2.58 Mcycle/s, 3.2 % | — | A (5 cycles per GF MAC) |
| Software conv. load at 16 kbit/s | 0.15 Mcycle/s | — | A (4 cycles per symbol) |

## S8 Chapter 6 — Numbers

Every computed number in `chapters/06_transceivers.md`. Scripts run 2026-12-01; outputs in `.out` / `.json`.

### Receiver — `ch06_receiver_spec.py`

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

### Acquisition — `ch06_acquisition.py`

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

### Phase noise, ranging, redundancy — `ch06_phase_noise.py`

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

### Problems and section estimates — `ch06_problems.py`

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

## S8 Chapter 7 — Numbers

Every computed number in `chapters/07_power_amplifiers.md`. Scripts run 2026-12-01; outputs in `.out` / `.json`.

### Operating point — `ch07_pa_operating_point.py` (seed 7)

Inputs: [ASSUMPTION] Rapp p = 2, AM/PM 8° at saturation drive; SRRC 0.35, 8 samples/symbol, 40 000 symbols; `ttc.yaml` PA levels and `pa_ref_power_w`; `eps.yaml` 5 / 11 W; [ASSUMPTION, E9] DC breakdown 2.0 / 1.0 / 8.0 W.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| P1dB input / output rel. saturation | −1.17 / −2.17 | dB | C | small-signal gain → 1.000 as r → 0 |
| AM/PM at P1dB | 6.93 | deg | C | — |
| PAPR peak / 99.99 % QPSK | 3.88 / 3.75 | dB | C | literature ~3.5–4 dB for α 0.35 |
| PAPR peak / 99.99 % OQPSK | 3.61 / 3.44 | dB | C | — |
| Min envelope QPSK / OQPSK | 0.000 / 0.430 | rms | C | OQPSK avoids origin |
| ACPR generator floor QPSK / OQPSK | −55.8 / −56.0 | dBc | C | — |
| OBO (IBO) for ACPR −30 dBc QPSK | 2.94 (1.92) | dB | C | monotonic sweep |
| OBO (IBO) for ACPR −30 dBc OQPSK | 3.07 (2.18) | dB | C | — |
| Hard-limit ACPR QPSK / OQPSK | −16.3 / −19.0 | dBc | C | OQPSK better in saturation (expected) |
| EVM QPSK at OBO 2.98 dB | 5.9 | % | C | — |
| Ideal class A / B efficiency at QPSK OBO | 25.4 / 56.0 | % | C | 0.5·10^(−OBO/10); (π/4)·10^(−OBO/20) |
| Chain efficiency 2 W / 11 W | 18.2 | % | C | S2 |
| Heat | 9.0 | W | C | tcs 9.35 W (0.85 × 11) |
| Final stage efficiency / dissipation | 25 / 6.0 | %, W | X | breakdown sums to 11.0 W |
| Implied efficiency 5.0 W level on 11 W | 45.5 | % | C | S2 |
| Implied LOW (1 W) on 5 W / NOMINAL on 5 W / eps comment 0.5 W on 5 W | 20 / 40 / 10 | % | C | — |
| EIRP at 1 / 2 / 5 W | 3.00 / 6.01 / 9.99 | dBW | C | 10 log P + 3 |
| 5 W at 25 % final: final DC / chain DC | 20 / 23 | W | C | — |

### Thermal and filter — `ch07_pa_thermal.py`

Inputs: `tcs.yaml` node ttc 0.30 kg, 900 J/(kg·K), G 0.8 W/K, fraction 0.85, default 1.5 W; `eps.yaml` 11 W; `mcs/limits.yaml` 0x050F 55 / 65 °C; [ASSUMPTION] sink 20 / 40 °C, θjc 6 K/W, θcn 2 K/W, derated Tj 150 °C, harmonics −25 / −30 dBc, requirement −60 dBc, fc 2500 MHz.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| C / τ | 270 J/K / 337.5 s | — | C | m cp, C/G |
| Rx-only node (sink 20) | 21.88 | °C | C | 20 + 1.5/0.8 |
| After 600 s pass / steady TX (sink 20) | 31.59 / 33.56 | °C | C | Euler route 31.59 |
| Three passes max (sink 20 / 40) | 31.64 / 51.64 | °C | C | Euler |
| After 600 s (sink 40) | 51.59 | °C | C | +20 K shift |
| Tj at node 55 / 65 °C | 103 / 113 | °C | C (A) | zero-dissipation limit = node |
| Tj margin to 150 °C | 47 / 37 | K | C (A) | — |
| Rejection needed 2nd / 3rd | 35 / 30 | dB | C (A) | — |
| Butterworth n = 8: 4400 / 6600 / 2200 / 2290 MHz | 39.28 / 67.46 / 0.53 / 0.95 | dB | C | formula |
| Chebyshev 0.1 dB n = 6: 4400 / 6600 MHz | 38.41 / 62.39 | dB | C | formula |

### Transmitter energy — `ch07_tx_energy.py`

Inputs: `sim/tools/power_budget.py --profile all --report json` (stored `ch07_power_budget_run.json`, worst-beta case); `eps.yaml`; `ttc.yaml`; period 94.74 min (N5).

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| Passes/day, mean pass, contact duty, TX duty | 51.5, 449 s, 26.8 %, 33.2 % | — | C (tool) | O1 NUMBER_LOG 33.2 % |
| ttc_tx average nominal / quiescent | 3.60 / 2.76 | W | C (tool) | — |
| Implied DC nominal / quiescent / manoeuvre | 10.84 / 8.32 / 11.86 | W | C | between 5 and 11 W except manoeuvre, worst |
| Duty × 5 W / × 11 W | 1.66 / 3.65 | W | C | — |
| Energy per orbit at 5 / 11 W | 2.62 / 5.77 | Wh | C | — |
| Implied efficiency LOW@NOMINAL / HIGH | 40.0 / 18.2 | % | C | S8-DR-71 |
| Under-billing TX / orbit average | 6.0 / 1.99 | W | C | — |
| DC by level 0.25 / 1 / 2 / 5 W (option a) | 4.0 / 7.0 / 11.0 / 23.0 | W | A (25 % final) | 2 W returns 11 W |

### Problems and text support — `ch07_problems.py`

| Quantity | Value | Label |
|---|---|---|
| P1 OBO QPSK / OQPSK; limiter ACPR | 2.94 / 3.07 dB; −16.3 / −19.0 dBc | C |
| P2 DC / dissipation for 1 W at 25 % | 4.0 / 3.0 W | C |
| P3 orders Butterworth / Chebyshev; Chebyshev attenuation | 9 / 7; 48.5 dB | C |
| P4 dissipation at Tj limit | 10.6 W | C |
| P5 EIRP −3.02 / 3.00 / 6.01 dBW; Δmargin −9.03 / −3.01 / 0 dB | — | C |
| P6 node after pass / margin to yellow | 31.59 °C / 23.41 K | C |
| P7 droop 12 → 10.8 V | −0.92 dB | C |
| P8 heat / after 600 s / steady at 5 W level | 18.0 W / 40.57 °C / 44.38 °C | C |
| 5 W, sink 40 °C: time to reach 55 °C | 295 s | C |
| Final-stage dissipation at 5 W | 15.0 W | C |
| HIGH margin at 0.25 W (corrected coding) | 14.4 dB | C |
| Passes 1200 s apart in time constants | 3.56 | C |

## S8 Chapter 8 — Numbers

Every computed number in `chapters/08_antenna_fundamentals.md`. Scripts run 2026-12-01; outputs in `.out` / `.json`.

### Directivity and aperture — `ch08_directivity.py`

Inputs: closed-form patterns; E2 (q = 1.23, −10 dBi floor); E1 patch 45.2 × 35.8 mm; `ttc.yaml` 2200.0 MHz, beacon 437.5 MHz, `sc_gain_dbi` 3.0; `geometry.yaml` bus 0.100 × 0.226 m face.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Short dipole D | 1.5000 (1.76 dBi) | — | C | closed form 3/2 |
| Half-wave dipole D | 1.6409 (2.15 dBi) | — | C | 4/Cin(2π), Cin(2π) = 2.4377 |
| Half-wave Rr | 73.08 | Ω | C | textbook 73.1 Ω |
| Short dipole Rr at 0.1 λ | 7.90 | Ω | C | 80π²(0.1)² |
| Uniform hemisphere | 2.0000 (3.01 dBi) | — | C | 4π/2π |
| cos^q patch D0 | 4.46 (6.49 dBi) | — | C | 2(q+1); q = 0 → 3.01 dBi |
| With −10 dBi floor | 4.2476 (6.28 dBi) | — | C | numerical; floor carries power |
| Gain at 30 / 45 / 60 / 70 / 80 / 85° | 5.72 / 4.64 / 2.79 / 0.76 / −2.86 / −6.54 | dBi | C | N6 (2.8, −2.9) |
| Angle where gain = 3.0 dBi | 58.67 | deg | C | N6 58.6 |
| HPBW | 110.6 | deg | C | 2 acos(2^(−1/q)) |
| Kraus estimate | 3.37 (5.28 dBi) | — | C | underestimates broad beam |
| Fraction of forward hemisphere ≥ 3 dBi / of sphere | 0.480 / 0.240 | — | C | 1 − cos θ3 |
| Angle where gain = −23 dBi | 89.77 | deg | C | E2 note |
| λ at 2200 / 437.5 MHz | 0.1363 / 0.6852 | m | C | c/f |
| Ae 3 dBi S / 6.49 dBi S / 0 dBi UHF | 29.48 / 65.91 / 373.66 | cm² | C | λ²G/4π |
| Ae ratio UHF / S (3 dBi) | 12.67 | — | C | (437.5/2200)^−2 / 2 |
| Patch area / aperture ratio | 16.18 cm² / 4.07 | — | C | — |
| Face in wavelengths | 0.73 × 1.66 | λ | C | — |
| Half-wave − short directivity | 0.39 | dB | C | — |

### Polarisation, Faraday, VSWR — `ch08_polarisation_loss.py`

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Linear vs circular | 3.01 | dB | C | Jones-vector route 3.01 at arbitrary tilt |
| AR_sc 1 / 3 / 6 dB vs AR_gs 1 dB, worst | 0.057 / 0.225 / 0.637 | dB | C | Jones route identical |
| Same, best | 0.000 / 0.055 / 0.305 | dB | C | — |
| AR (both) for 0.3 dB worst | 2.30 | dB | C | — |
| AR_sc for 0.3 dB with AR_gs 1 dB | 3.64 | dB | C | — |
| Cross-pol isolation 1 dB / 1 dB, axes aligned | 18.8 | dB | C | orthogonal axes → ∞ |
| Faraday 10 TECU: 437.5 / 2025 / 2200 MHz | 35.3 / 1.6 / 1.4 | deg | C | 1/f² scaling (25.3×) |
| Faraday 100 TECU | 353.2 / 16.5 / 14.0 | deg | C | — |
| Linear–linear loss at 35.3° | 1.77 | dB | C | −10 log cos² |
| VSWR 1.2 / 1.5 / 1.73 / 2.0 / 3.0: ML | 0.036 / 0.177 / 0.322 / 0.512 / 1.249 | dB | C | RL 20.83 / 13.98 / 11.46 / 9.54 / 6.02 dB |
| VSWR for 0.3 dB | 1.70 | — | C | E4 note |
| Two VSWR 1.5 worst phase | 0.695 | dB | C | — |

### Far field — `ch08_far_field.py`

| Structure | D (m) | NF (m) | 2D²/λ (m) | Practical (m) | Phase error at 2D²/λ (deg) |
|---|---|---|---|---|---|
| Patch alone | 0.058 | 0.023 | 0.049 | 1.36 | 20.82 |
| Patch on face | 0.247 | 0.206 | 0.896 | 2.47 | 22.39 |
| Patch on 6U | 0.442 | 0.493 | 2.862 | 4.42 | 22.47 |
| UHF dipole | 0.340 | 0.148 | 0.337 | 6.85 | 21.23 |
| UHF dipole on 6U | 0.442 | 0.220 | 0.569 | 6.85 | 21.71 |

Check: phase error at 2D²/λ tends to 22.5° (λ/16) as R/D grows. Practical rule max(2D²/λ, 10λ, 10D) is [ASSUMPTION].

### Patch bandwidth — `ch08_patch_bandwidth.py`

Inputs: E1 (εr 3.55, h 1.524 mm, W 45.2 mm, L 35.8 mm); transmission-line model; feed matched at resonance.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| εeff / line Z0 | 3.351 / 6.18 Ω | — | C | N6 εeff 3.35 |
| Resonance | 2219.96 | MHz | C | 0.91 % above N6 design 2200 MHz |
| Edge resistance | 179.3 | Ω | C | typical 150–250 Ω |
| BW (VSWR ≤ 2) | 34.6 MHz, 1.56 % | — | C | thickness scaling below |
| VSWR / ML at 2025 MHz | 73.4 / 12.75 dB | — | C | S8-DR-80 |
| VSWR / ML at 2200 MHz | 2.23 / 0.68 dB | — | C | — |
| Span needed | 8.28 | % | C | 175 / 2112.5 |
| Uplink margin after ML | 26.9 | dB | C | 39.7 (N3) − 12.75 |
| BW at h 1.524 / 3.048 / 3.175 / 6.35 mm | 1.54 / 2.91 / 3.02 / 5.48 | % | C | ≈ linear in h (check) |

### Problems — `ch08_problems.py`

| Quantity | Value | Label |
|---|---|---|
| P1 D / dBi / gain at η 0.85 | 6.0 / 7.78 / 7.08 dBi | C |
| P2 Ae 6.5 dBi at 2.2 GHz | 66.0 cm² | C |
| P3 RL / ML at VSWR 2 | 9.54 / 0.51 dB | C |
| P4 worst / best | 0.225 / 0.055 dB | C |
| P5 Fraunhofer / practical | 5.04 / 5.04 m | C |
| P6 Kraus / q / cos^q | 10.59 dBi / 4.82 / 10.66 dBi | C |
| P7 obliquity / zenith / 5° rotation | 3.04 / 35.3° / 107.4° | C |
| P8 efficiency / loss | 97.3 % / 0.12 dB | C |

## NUMBERS — Chapter 9 (Wire and deployable antennas)

Run 2026-12-01, Python 3, numpy/scipy. Labels: C calculated, A assumed, X extension. Scripts in `analysis/`; outputs in the matching `.json`.

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| λ 0.685, λ/4 0.171, λ/2 0.343 | m | C | ch09_dipole.py | 437.5 MHz (ttc.yaml beacon) | equals N6 |
| Induced-EMF Z at λ/2: 73.08 + j42.52 | Ω | C | ch09_dipole.py | thin wire | textbook 73.1 + j42.5 |
| MoM Z at 0.343 m: 87.8 + j44.2 (20/40/80 seg: 85.7/87.8/89.6) | Ω | C | ch09_dipole.py | a = 1.25 mm [A: tape 5 mm] | convergence; diverges at ≥160 seg (Δ ≲ a) |
| Resonant length MoM 0.3245 (0.4735λ); induced EMF 0.3251 (0.4744λ) | m | C | ch09_dipole.py | | two methods agree within 0.6 mm |
| R at resonance 72.1 (MoM); trim 9.3 per arm; free resonance of 0.343 m: 414.2 MHz | Ω, mm | C | ch09_dipole.py, ch09_body_dipole.py | | 437.5×0.3245/0.343 = 413.9 MHz |
| D 2.18 (0.343 m), short dipole 1.77, HPBW λ/2 78.1° | dBi | C | ch09_dipole.py | | limits 2.15 and 1.76 dBi |
| Prad/Pin 0.9998 (dipole), 0.987–1.002 (body cases) | — | C | ch09_dipole.py, ch09_body_dipole.py | | power balance |
| Yagi benchmark 6.4 dBi forward, −4.2 dBi back | dBi | C | ch09_dipole.py | 0.47/0.50λ, 0.15λ | published 6–7 dBi, F/B ~10 dB |
| VSWR 2.34 / 0.76 dB (0.343 m in 50 Ω); 1.44 / 0.14 dB resonant | —, dB | C | ch09_dipole.py | | |
| 2:1 BW 52.5 MHz (12 %), Q 5.9 | MHz | C | ch09_dipole.py | | Q = (S−1)/(BW√S) |
| Monopole 36.5 + j21.3 Ω, 5.16 dBi | | C | ch09_dipole.py | image theory | half / double of dipole |
| Dipole 0.095λ over infinite plane: 20.2 + j23.0 Ω, 8.8 dBi | | C | ch09_dipole.py | image pair | checks wings-0° case |
| On body (wings stowed, 15 mm): Z 10.3 − j5.1 (grid 0.02 m: 11.3 − j4.4); 25 mm: 14.6 + j11.9 | Ω | C | ch09_body_dipole.py | X9-1 | grid refinement ≤1 Ω, ≤0.2 dB |
| Body resonance 441.5 MHz | MHz | C | ch09_body_dipole.py | | |
| Gains (stowed): max 5.43, nadir 4.55, −X −6.6; wings 0°: 7.98 max, −X 7.9, nadir −2.6, Z 5.0 + j1.3; 45°: 2.54, nadir −1.0, Z 15.6 − j18.0; 90°: 7.79, zenith 7.6, nadir −14.7, Z 16.9 − j2.1 | dBi, Ω | C | ch09_body_dipole.py | [A: wing root at face centre] | power balance |
| Beacon margin 0 dBi: 29.1 (5°) … 43.8 (90°) | dB | C | ch09_beacon_coverage.py | ttc.yaml beacon | equals N4 29.1 |
| Worst nadir-attitude margin: body 21.3, wings 0° 14.9, 45° 20.0, 90° 22.5 | dB | C | ch09_beacon_coverage.py | | |
| Off-nadir 67.2° at 5°, 53.3° at 30° | deg | C | ch09_beacon_coverage.py | orbit.yaml | |
| Tumbling ≥ −10 dBi: dipole 95.2 %, into circular 90.5 %; turnstile into circular 76.4 %; turnstile Dmax 2.15 dBi | % | C | ch09_beacon_coverage.py | | dipole normalisation 0.99999 |
| Body cases ≥ −10 dBi into circular 93.6/85.4/98.2/81.3 % | % | C | ch09_beacon_coverage.py | | |
| Mismatch no match: 2.50 / 4.81 / 1.71 / 1.23 dB; VSWR 4.9 stowed | dB | C | ch09_body_match.py | | |
| L-section 9.22 nH, 14.3 pF, Q 1.97; VSWR ≤ 1.40 in 435–438 MHz; BW 10.3 MHz; antenna Q 30; loss 0.21 dB | | C | ch09_body_match.py | [A: inductor Q 50] | ABCD route gives 50.0 + j0.0 Ω |
| Matched net on other configs: VSWR 3.03 (1.27 dB) wings 0°, 2.85 (1.14) 45°, 1.72 (0.32) 90°, 3.79 (1.80) 25 mm | | C | ch09_body_match.py | | |
| Deployment 120 J/attempt, 240 J worst = 0.067 Wh = 0.067 % battery; wing 1728 J; knife 0.63 A, 3.16 V; first TX T+31.67 min, 13.33 min short of CDS (V2 H4b timeline; changed 2026-12-15) | | C | ch09_deploy_energy.py | ISIS_ANT 2 W, manual 09_leop, eps.yaml, [A: 5 Ω] | |
| Problems: see ch09_problems.json | | C | ch09_problems.py | | P9.5 closed form √(2/3) |

## NUMBERS — Chapter 10 (Patches, helices, horns, arrays)

Run 2026-12-01. [A] = assumption.

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| E1 closed form: W 45.2, εeff 3.351, ΔL 0.728, L 35.77; λ0 136.3, λg 74.4 | mm | C/X | ch10_patch_design.py | RO4003C εr 3.55, h 1.524 (E1), 2200 MHz | reproduces N6; L/Lair 0.525 vs 0.546 |
| TL-model resonance 2222.2 MHz (+1.0 %); R_edge 226 Ω (TL), 289 Ω (two-slot) | | C | ch10_patch_design.py | | two methods within 1 % |
| G1 1.138 mS (narrow-slot limit 1.221), G12 0.594 mS | mS | C | ch10_patch_design.py | | small-W limit |
| Inset 12.2 mm (cos² rule 12.3) | mm | C | ch10_patch_design.py | | |
| 2:1 BW 26.7 MHz (1.2 %); η 0.794 (TL), 0.787 (Q route: Qt 58.9, Qd 370, Qc 1087) | | C | ch10_patch_design.py | [A: tanδ 0.0027] | two efficiency routes |
| At 2025 MHz: VSWR 124 (rect.), 166 / 16.2 dB (square); separation 8.3 % | | C | ch10_patch_design.py | | |
| Orthogonal mode of E1 rectangle 1767 MHz (433 MHz low) | MHz | C | ch10_patch_design.py, ch10_apertures.py | | |
| Square patch 35.98 mm, εeff 3.313, TL res 2222.6 MHz, R_edge 331 Ω, inset 13.3 mm, BW 22.8 MHz (1.0 %), η 0.756 | | C | ch10_patch_design.py | | |
| Thickness study (square, centre 2112.5 MHz): 1.524/3.048/6.0 mm → 21.3/35.5/65.4 MHz | MHz | C | ch10_patch_design.py | | |
| Two-slot D 6.25 dBi, HPBW E 131°, H 83.8°; E2 q 1.233, HPBW 110.5°; realised ≈ 5.0 dBic | | C | ch10_patch_design.py | | E2 6.5 dBic comparison |
| 5.0 dBic cos^q: q 0.581, 3.0 dBi cone 63.1° | | C | ch10_apertures.py | | |
| Thermal drift −30 ppm/K; +4.0 MHz at −40 °C, −4.0 MHz at +80 °C | | C | ch10_patch_design.py | [A: TCεr +40 ppm/K, CTE 11 ppm/K, −40…+80 °C] | |
| Face in λ: 0.73 × 1.66; h/λ0 0.011 | | C | ch10_apertures.py | | |
| Helix 3 turns S: Ø 43.4, pitch 30.2, length 90.6 mm, 10.0 dBi, 63.8°, 140 Ω; 10 turns 302 mm, 15.2 dBi, 34.9°; UHF 3 turns Ø 218, 456 mm; N for 10 dBi 3.01; N for 7 dBi 1.5 | | C | ch10_helix.py | C = λ, α 12.5° | CASTRO23: bound 10.6 vs 7 dBi (3.6 dB) |
| Horn X 15 dBi 92.6 × 71.2 mm (R1 78); Ka 20 dBi 51.9 × 39.9; S 10 dBi 194 × 149 | mm | C | ch10_helix.py | G = 0.51·4πAB/λ² | |
| Arrays (8.2 GHz): 2×2 d0.5 11.2 dBi/53.8°; 2×2 d0.7 13.5/39.8°; 4×4 d0.5 17.1/26.0°; 4×4 d0.7 19.5/18.8° | | C | ch10_array.py | E2 element | N×element 12.5 / 18.5 dBi |
| Scan 45°: d0.5 peak 40.6°, loss 1.03 dB, other lobe −5.5 dB; d0.7 loss 3.69 dB, grating lobe −0.1 dB; limit 0.586λ; element loss 1.86 dB | | C | ch10_array.py | | 1/(1+sin θ0) |
| Pointing for 1 dB: 11.5° (2×2), 5.4° (4×4); AOCS σ 0.020° | deg | C | ch10_array.py | aocs.yaml | |
| X-band: FSPL 177.2 dB; 2×2 EIRP 15.5 dBW, C/N0 95.6 dB-Hz, 730 Mbit/s; 4×4 21.6 dBW, 101.6, 2.9 Gbit/s; BW limit 278 Mbit/s | | C | ch10_array.py | [A: feed 1.0, atm 1.0, G/T 30, Eb/N0 4.0, margin 3] | DEVARAJ19 >1 Gbit/s order |
| Aperture gains (η 0.55 [A]): ±Z face S 9.2, X 20.7; ±X face 14.9, 26.3; 0.5 m 18.6, 30.1; UHF ±Z −4.8; 25 dBi X needs 0.061 m² | dBi | C | ch10_apertures.py | | |
| Problems: ch10_problems.json (FR-4 W 41.5, L 32.1, BW 51.5 MHz, η 0.36; Q 69, split 32.2 MHz; etc.) | | C | ch10_problems.py | | |

## NUMBERS — Chapter 11 (Accommodation)

Run 2026-12-01. Element model E2; positions geometry.yaml; 2200 MHz.

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| Patch separation 0.3735 m = 2.74λ; XY projection 0.0743 m (0.545λ) | | C | ch11_two_patch.py, ch11_coverage_stats.py | geometry.yaml | |
| E2 normalisation 1.051 (+0.22 dB) | — | C | ch11_two_patch.py | | |
| Splitter mean / element mean 1.001; cross-pol 0 | — | C | ch11_two_patch.py | | energy conservation |
| Switch: boresight 6.50 dBic, belt min −10.0; splitter boresight 2.08–4.70, belt −87.8 to −2.8 | dBi | C | ch11_two_patch.py | | |
| Exceedance switch/splitter/single: ≥3 dBi 47.9/12.4/24.0 %; ≥0 70.1/49.1/35.1; ≥−10 100/93.0/100; ≥−23 100/99.0/100 | % | C | ch11_two_patch.py | | 2 × 24.0 ≈ 47.9 |
| Mean gain switch 2.00, splitter 1.05 | linear | C | ch11_two_patch.py | | |
| Margin check HIGH Troll 5° 3 dBi: 25.97 | dB | C | ch11_pass_switching.py | ttc.yaml, ground_stations.yaml | N2 26.0 |
| Nadir patch: 1.42 dBi at 5°, 3.00 at 22.7° (58.6°), 6.5 at 90°; zenith patch ≤ −10 dBi | dBi | C | ch11_pass_switching.py | | N6 cone 58.6° |
| Table 11.2 margins (budget/switch/splitter) 5° 26.0/24.4/18.7 … 90° 42.1/45.6/41.2 | dB | C | ch11_pass_switching.py | | |
| Overhead pass 560 s, min margin 24.5 (switch) 19.9 (splitter), ripple 4.3 dB pp; 10° pass 336 s, 24.4/18.8 | | C | ch11_pass_switching.py | non-rotating Earth | closed form 562 s (17.8° half-angle) |
| Coarse-Sun: ψ 0° −10 dBi; ψ 90° mean 4.2 dBi, 65 % ≥ 3 dBi; splitter HIGH dropout ≤ 2.2 % | | C | ch11_pass_switching.py | aocs.yaml | |
| Tumble P(close) switch 100 % all rungs; splitter HIGH 99.0, LOW 99.75, SAFE 99.94 % | % | C | ch11_pass_switching.py | thresholds −23.0/−33.5/−45.5 dBi | |
| Wing blockage: forward hemisphere 0 %, ≤ 1.1 % of power | | C | ch11_coverage_stats.py | [A: wing root at face centre] | |
| Wings 3.07 × 2.51 λ | | C | ch11_coverage_stats.py | | |
| Equator nulls (< −20 dBi) 4, expected 4.2 (2.2 path + 2 polarisation); depth −93 dBi; meridian lobe spacing 21.3°, 3 minima in ±30° | | C | ch11_coverage_stats.py | | |
| Dipole–zenith patch coupling at 2187.5 MHz: d 52 mm, 130°, −10 dBi, path 13.5 dB, −23.5 dB | | C | ch11_problems.py | [A: dipole 0 dBi at harmonic] | Ch 13 assumed 30 dB |
| Three switched patches ≥3 dBi 64.4 %, ≥−3 90.5 % | % | C | ch11_problems.py | | |

## NUMBERS — Chapter 12 (Feeds)

Run 2026-12-01. [A] = assumption pending datasheets (E10).

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| Patch mismatch 0.18 dB (VSWR 1.5); 0.3 dB ↔ VSWR 1.70 | dB | C | ch12_feed_cascade.py | E4 | closed form |
| Mismatch uncertainty source 1.3 / patch 1.5: −0.23 / +0.22 dB | dB | C | ch12_feed_cascade.py | [A: source VSWR 1.3] | |
| Dissipative 1.0 dB (coax 0.3 m × 1.0 dB/m [A], 2 SMA × 0.1 [A], switch 0.5) | dB | C | ch12_feed_cascade.py | E4, E10 | reference cascade 1.000 |
| T vs ABCD cascade difference 2 × 10⁻¹⁶ | — | C | ch12_feed_cascade.py | | second method |
| Monte Carlo (20 000): mean 1.31, p95 1.72, max 2.13, min 1.02 dB; 44 % > 1.3 dB | dB | C | ch12_feed_cascade.py | [A: switch 1.2, SMA 1.05] | min ≥ dissipative |
| Feed noise 75 K at 290 K | K | C | ch12_feed_cascade.py | | |
| Cable phase 1149°, 3.83°/mm | deg | C | ch12_feed_cascade.py | [A: εr 2.1] | |
| 50 Ω microstrip 3.44 mm (εeff 2.78); 128.5 Ω 0.42 mm (2.47), quarter wave 21.7 mm | mm | C | ch12_matching.py | RO4003C | synthesis re-analysed to 10⁻⁹ Ω |
| Closed-form square patch: TL res 2222.6 MHz, RL 4.85 dB, 1.72 dB loss at 2200 | | C | ch12_matching.py | | |
| Retuned side 36.35 mm (+0.37), R_edge 330 Ω, probe 13.4 mm | | C | ch12_matching.py | | |
| L-section 0.52 pF shunt, 8.56 nH series, Q 2.37 | | C | ch12_matching.py | | |
| BW RL10: 20.6/20.8/21.4 MHz; VSWR2 22.2/22.0/22.6 MHz (QW/L/probe) | MHz | C | ch12_matching.py | | ABCD vs line formula 7 × 10⁻¹⁵ dB |
| RX rejection 93 dB; TX noise −82.0 dBm/4 kHz; TX rejection 62.5 dB | dB | C | ch12_diplexer_isolation.py | Ch 13: −60 dBm, −118 dBm/Hz, −144.5 dBm | |
| Fixed channel N 4/3, IL 8.80/6.14 (Qu 500), 2.20/1.53 (Qu 2000); full band N 8/6, 2.73/1.93, 0.68/0.48 | dB | C | ch12_diplexer_isolation.py | [A: Qu 500, 2000] | g(N=3) = 1.0316, 1.1474 tabulated |
| Front-end 1.68 dB → −123.7 dBm (cavity); 3.73 dB → −121.7 dBm (ceramic) | | C | ch12_diplexer_isolation.py | E5 | |
| Multipactor coax gap 0.826 mm (b/a 2.30, Ø 2.92), fd 1.82 GHz·mm, Vmin 199 V (φ 32.5°), 236 V (0°), 76 eV; patch edge 1.524 mm, 3.35 GHz·mm, 678 V, 259 eV | | C | ch12_multipactor.py | 2.2 GHz | numerical transit = 1.000 half period; ratio 3.40 = (d ratio)² |
| V peak 14.1 / 17.0 V; patch edge 25.7 V; margins 21.4 / 28.4 dB; threshold power 275 W | | C | ch12_multipactor.py | 2 W, VSWR 1.5 | |
| Problems: 0.91–1.03 dB; 70.7 Ω, 1.86 mm, 20.9 mm; N 7, 0.58 dB; 2.81 dB; 3.83°/mm; 0.3 mm gap 26.3 V, 10 eV, 3.8 dB | | C | ch12_problems.py | | |

## S8 — Numbers, Chapter 13 (EMC, RFI and self-compatibility)

Scripts run 2026-12-01 (Python 3.11, numpy, scipy, PyYAML), reading `sim/configs/eosat1/` read-only. Output files: `ch13_desense.json/.out`, `ch13_spur_scan.json/.out`, `ch13_conducted_emission.json/.out`, `ch13_problems.json/.out`. Labels: C calculated, A assumed, X extension.

### Assumptions used in Chapter 13

| ID | Assumption | Value | Basis / what replaces it |
|---|---|---|---|
| A13-1 | Transmit-chain gain and noise figure, modulator to PA output | 50 dB, 6 dB | typical small-transceiver line-up; replace with supplier's measured output noise density at 2025 MHz |
| A13-2 | Transceiver DC/DC switching frequency | 500 kHz | common value for small converters; replace with supplier value |
| A13-3 | UHF dipole to S-band patch coupling at 2187.5 MHz (incl. dipole gain at the harmonic) | 30 dB | antennas on different faces; replace with Chapter 11 simulation or measurement |
| A13-4 | Out-of-band blocking criterion at LNA input | −60 dBm | 10 dB below E5 maximum input −50 dBm |
| A13-5 | Diplexer receive-arm rejection at 2187.5 MHz | 0 dB (worst) or 40 dB | bracketing cases; Chapter 12 filter class |
| A13-6 | Converter input ripple, peak-to-peak | 10 % of DC input current, triangular | typical; replace with supplier CE data |
| A13-7 | Differential-mode CE limit on `ttc_tx` at 500 kHz | 20 dBµA | placeholder until S3 allocates bus ripple |
| A13-8 | Bus source impedance at PCDU output | 0.05 Ω | placeholder; S3 owns |
| A13-9 | Noise bandwidth of TC channel | 4 kHz (= symbol rate) | BPSK 4 kBd |

### Results

| Quantity | Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| Receiver noise temperature $T_{rx}$ | 359.2 | K | C | ch13_desense | NF 3.5 dB (E5) | $T_0(F-1)$; Appendix A table |
| $T_{sys}$ at receiver input | 649.2 | K | C/X | ch13_desense | E5 | equals E5's 649 K; Ch 6 script gives 649.23 K |
| $T_{sys}$ at antenna port | 728.4 | K | C | ch13_desense | E5 | Ch 6 script 728.45 K |
| Noise density | −170.5 | dBm/Hz | C | ch13_desense | 649.2 K | $kT_0$ = −173.98 dBm/Hz closed form |
| Noise floor, 4 kHz | −134.5 | dBm | C | ch13_desense | A13-9 | Ch 6 script −134.46 dBm |
| Sensitivity, 4 kbit/s, 9.6 dB | −124.9 | dBm | C | ch13_desense | `required_eb_n0_db` | N3 route −228.6 + 10log649 + 30 + 9.6 + 36.0, agrees to 0.05 dB |
| Desense at I/N −10 / −6 / 0 dB | 0.41 / 0.97 / 3.01 | dB | C | ch13_desense | — | limiting cases: 0 at I/N → −∞; 3.01 at 0 dB |
| I/N for 0.1 / 0.5 / 1 / 3 dB desense | −16.3 / −9.1 / −5.9 / 0.0 | dB | C | ch13_desense | — | inverse function round-trips to 1e-9 |
| E11 criterion (corrected) | −144.5 | dBm in 4 kHz | C | ch13_desense | noise floor − 10 dB | — |
| E11 as quoted (−135 dBm): I/N, desense | −0.5, 2.7 | dB | C | ch13_desense | — | finding S8-DR-20 |
| Interference leaving 3 dB uplink margin | −97.8 (I/N 36.7 dB) | dBm | C | ch13_desense | 39.7 dB (N3) | — |
| PA output noise density | −118.0 | dBm/Hz | C/A | ch13_desense | A13-1 | dimensional: kT0 + NF + G |
| PA noise in 4 kHz | −82.0 | dBm | C | ch13_desense | A13-1 | — |
| TX-to-RX rejection needed at 2025 MHz | 62.5 | dB | C | ch13_desense | A13-1, criterion | Ch 6 blocking-isolation 63.0 dB is a different mechanism (2200 MHz) |
| Two-tone products, order ≤ 3/5/7/9 | 12/30/56/90 | — | C | ch13_spur_scan, ch13_problems | — | closed form $N^2+N$ |
| Products within ±15 MHz of 2025 MHz, L1, L2 (order ≤ 7) | 0 | — | C | ch13_spur_scan | ttc.yaml; IS-GPS-200N | NUMBERS S3 reproduced at order 5 |
| Nearest product to RX / L1 / L2 | 2187.5 (+162.5) / 1750.0 (+174.6) / 1312.5 (+84.9) | MHz | C | ch13_spur_scan | — | hand: 5×, 4×, 3× 437.5 |
| OBC clock harmonics nearest RX / L1 / L2 | 2000 (−25.0) / 1600 (+24.6) / 1200 (−27.6) | MHz | C | ch13_spur_scan | 80 MHz (S6 E1) | 2025/80 = 25.3 |
| Clock harmonic in preselector | 2080 (26th) | MHz | C | ch13_spur_scan | 2025–2110 MHz | — |
| 2200 − 2×80 product | 2040 (+15.0 from RX) | MHz | C | ch13_spur_scan | — | arithmetic |
| DC/DC sidebands on carrier | 2200 ± 0.5, 1.0, 1.5 | MHz | C | ch13_spur_scan | A13-2 | — |
| DC/DC harmonic order at 2025 MHz | 4050 | — | C | ch13_spur_scan | A13-2 | — |
| UHF H5 offset from RX / DL / preselector edge | +162.5 / −12.5 / +77.5 | MHz | C | ch13_spur_scan | — | arithmetic |
| UHF H5 suppression needed (0 / 40 dB preselector) | 60.0 / 20.0 | dBc | C | ch13_conducted_emission | A13-3..5 | level chain by hand |
| UHF H5 EIRP at 40 dBc | −40.0 | dBW | C | ch13_conducted_emission | 30 dBm, 0 dBi | — |
| `ttc_tx` current at 11 W / 5 W; `ttc_rx` at 1.5 W | 0.382 / 0.174; 0.052 | A | C | ch13_conducted_emission | eps.yaml, 28.8 V | P/V |
| Load step 5→11 W; off→11 W on 0.05 Ω | 10; 19 | mV | C | ch13_conducted_emission | A13-8 | — |
| Ripple p-p; fundamental rms | 38.2 mA; 10.9 mA (80.8 dBµA; 114.8 dBµV on 50 Ω) | — | C | ch13_conducted_emission | A13-6 | FFT 15.4796 mA peak = closed form 15.4796 mA |
| Filter attenuation at 500 kHz for 20 dBµA | 60.8 | dB | C | ch13_conducted_emission | A13-7 | reverse 40log(f/fc) returns 60.8 |
| LC corner: one / two sections | 15.1 / 86.9 | kHz | C | ch13_conducted_emission | — | — |

### Problem answers (ch13_problems.py)

13.1: I/N 4.5 dB, desense 5.8 dB, margin 33.9 dB. 13.2: GPS floor −108.9 dBm, criterion −118.9 dBm, suppression 108.9 dBc (assumptions in problem: NF 2 dB, 2.046 MHz). 13.3: 1325.0, 3075.0, 3962.5, 4837.5 MHz; 97.4 MHz from L2. 13.4: $A_e$ 3.48 × 10⁻³ m², −4.1 dBµV/m. 13.5: order 4050, roll-off 144.3 dB, −63.5 dBµA. 13.6: 44.5 dB. 13.7: FSPL 164.6 dB, I −107.6 dBm, I/N 26.9 dB, desense 26.9 dB, margin 12.8 dB. 13.8: 90 products, closed form 90, no hits.

## S8 — Numbers, Chapter 14 (RF verification)

Scripts run 2026-12-01: `ch14_test_uncertainty.py`, `ch14_chamber_size.py`, `ch14_problems.py` (outputs `.json`/`.out`). The Monte Carlo uses numpy's default generator with seed 42. Labels: C calculated, A assumed.

### Assumptions

| ID | Assumption | Value | Basis |
|---|---|---|---|
| A14-1 | Sensitivity chain: generator −19.9 dBm, cable 2.0 dB, two 30 dB pads, step 43 dB | — | test design |
| A14-2 | Calibration uncertainties: power meter ±0.15 dB (k=2), pads ±0.20 dB (k=2), step attenuator ±0.30 dB (rect.), cable ±0.05 dB (rect.), repeatability 0.05 dB | — | typical laboratory certificates; replace with actual certificates |
| A14-3 | Receiver input VSWR 1.5, pad output VSWR 1.1 | — | typical; replace with measured return loss |
| A14-4 | EIRP budget contributors (Problem 14.1) | as in chapter | typical gain-substitution set-up |
| A14-5 | Far-field test rule $r = \max(2D^2/\lambda, 10\lambda, 10D)$ | — | Chapter 8 rule (ch08_far_field.py) |
| A14-6 | Chamber clearance 1 m behind source and behind positioner | — | layout rule |
| A14-7 | Stowed/mock-up minimum gain −8 dBi (Problem 14.5); facility exposure figure 10 W/m² (Problem 14.6) | — | problem data |

### Results

| Quantity | Value | Unit | Label | Script | Independent check |
|---|---|---|---|---|---|
| Chain level at receiver | −124.9 | dBm | C | ch14_test_uncertainty | arithmetic −19.9 − 2 − 60 − 43 |
| Mismatch limit | ±0.082 | dB | C | ch14_test_uncertainty | 20log(1 + 0.200 × 0.0476) |
| Combined standard uncertainty (sensitivity) | 0.229 | dB | C | ch14_test_uncertainty | RSS by hand of Table 14.3 |
| Expanded uncertainty (k = 2) | ±0.46 | dB | C | ch14_test_uncertainty | — |
| Guard-banded test level for RF-08 (−120 dBm) | −120.5 | dBm | C | ch14_test_uncertainty | S − U |
| Guard-banded level for E5 design value | −125.3 | dBm | C | ch14_test_uncertainty | S − U |
| E5 design sensitivity margin on RF-08 | 4.9 | dB | C | ch14_test_uncertainty | −120 − (−124.86) |
| Bits for BER 10⁻⁶ at 90 %, k = 0 / 1 / 3 | 2.30 / 3.89 / 6.68 × 10⁶ | bit | C | ch14_test_uncertainty | k = 0 closed form −ln(0.1)/p = 2 302 585 |
| Time at 4 kbit/s, k = 0 / 1 / 3 | 576 / 972 / 1670 | s | C | ch14_test_uncertainty | bits / rate |
| Bits for 10⁻⁶ at 95 %, k = 0 | 3.00 × 10⁶ | bit | C | ch14_test_uncertainty | −ln(0.05)/p |
| EIRP measurement uncertainty, k = 1 / k = 2 | 0.28 / 0.55 | dB | C | ch14_test_uncertainty | RSS |
| TCXO ±2 ppm at 2025 / 2200 MHz | ±4.05 / ±4.40 | kHz | C | ch14_test_uncertainty | f × 2e-6 |
| Acquisition spare after Doppler and TCXO | 8.55 | kHz | C | ch14_test_uncertainty | 60 − 47.4 − 4.05 |
| BPSK MC errors at 2/4/6/8 dB (2e6 bits) | 74 851 / 24 791 / 4 860 / 398 | — | C | ch14_test_uncertainty | theory 3.75e-2, 1.25e-2, 2.39e-3, 1.91e-4; ratios 0.998, 0.992, 1.017, 1.042 within Poisson 1/√k |
| Far-field distance: patch / patch on face / whole 6U (S-band) | 1.36 / 2.47 / 4.42 | m | C | ch14_chamber_size | agrees with ch08_far_field.json to 1 mm |
| Far-field distance: UHF dipole / dipole on 6U | 6.85 / 6.85 | m | C | ch14_chamber_size | same |
| 2D²/λ: patch / face / 6U / dipole / dipole+6U | 0.049 / 0.896 / 2.862 / 0.337 / 0.569 | m | C | ch14_chamber_size | — |
| Phase error at 2D²/λ (exact) | 20.8–22.5 | deg | C | ch14_chamber_size | π/8 = 22.5° first order |
| Chamber inside length, S-band 6U / UHF | 6.4 / 8.9 | m | C | ch14_chamber_size | r + 2 m |
| Attenuation 33.0 dBm port to 9 m dish LNA level, 5° / zenith | 119.1 / 106.8 | dB | C | ch14_problems | from ch15_ops_dataset LNA levels |
| Coded symbol rates SAFE / LOW / HIGH | 2304 / 36 856 / 73 713 | sym/s | C | ch14_problems | NUMBERS S1 |

### Problem answers (ch14_problems.py)

14.1: 0.28 dB; ±0.55 dB. 14.2: 6.85 m (10λ), 2D²/λ 0.57 m, 10D 4.42 m, chamber 8.9 m. 14.3: 4.05 kHz; 8.55 kHz. 14.4: 2.30 × 10⁶ bits, 576 s; 3.89 × 10⁶ bits, 972 s. 14.5: 15.0 dB. 14.6: 0.32 W/m²; 0.18 m. 14.7: 119.1 / 106.8 dB; 2304 / 36 856 / 73 713 sym/s. 14.8: 7.7 × 10⁻⁴; 6.79 dB; 0.21 dB.

## S8 — Numbers, Chapter 15 (licensing and hand-over) and the appendices

Scripts run 2026-12-01: `ch15_pfd.py`, `ch15_ops_dataset.py`, `ch15_problems.py`, `a_units.py`, `b_datasheet.py`, `c_validation.py` (outputs `.json`/`.out`; `b_datasheet.py` writes `chapters/92_appendix_b_datasheet.md`). Labels: C calculated, A assumed, X extension.

### Assumptions

| ID | Assumption | Value | Basis |
|---|---|---|---|
| A15-1 | RR Table 21-4 (2200–2300 MHz, 4 kHz): −154 / −154 + 0.5(δ − 5) / −144 dB(W/m²) | — | ITU RR 2024, No. 21.16, as verified by L1 (ITU-RR-24) |
| A15-2 | Worst-4 kHz PSD = flat top of SRRC spectrum, P/Rs | — | conservative; same as L1 H3 |
| A15-3 | 9 m dish aperture efficiency | 0.55 | as NUMBERS N3 check |
| A15-4 | Stowed patch gain towards station (Problem 15.4) | −10 dBi | problem data |
| A15-5 | ES_SBAND minimum output 24 dBm | 24 dBm | ES_SBAND product page (24–33 dBm) |

### Results

| Quantity | Value | Unit | Label | Script | Independent check |
|---|---|---|---|---|---|
| Spreading loss 4πd², nadir / 5° | 125.19 / 137.48 | dB(m²) | C | ch15_pfd | d = 513.0 / 2110.8 km |
| PFD worst 4 kHz at nadir, 2.0 W: SAFE / LOW / HIGH | −119.2 / −128.8 / −131.8 | dB(W/m²) | C | ch15_pfd | hand: 6.0 − 125.19 (+ 10log(4000/Rs)) |
| PFD at 5°, 2.0 W: SAFE / LOW / HIGH | −131.5 / −141.1 / −144.1 | dB(W/m²) | C | ch15_pfd | — |
| PFD in 1 MHz at nadir (all rungs) | −119.2 | dB(W/m²) | C | ch15_pfd | all BW < 1 MHz |
| Worst excess over Table 21-4, 2.0 W: SAFE / LOW / HIGH (at nadir) | 24.8 / 15.2 / 12.2 | dB | C | ch15_pfd | L1 NUMBERS H3: 24.8 / 15.2 / 12.2, agrees to 0.03 dB |
| Excess at 5°: SAFE / LOW / HIGH | 22.5 / 12.9 / 9.9 | dB | C | ch15_pfd | — |
| Worst excess at 5.0 W: SAFE / LOW / HIGH | 28.8 / 19.2 / 16.1 | dB | C | ch15_pfd | +3.98 dB |
| Compliant RF power caps SAFE / LOW / HIGH | 6.6 / 60.8 / 121.6 mW (8.2 / 17.8 / 20.8 dBm) | — | C | ch15_pfd | L1 E-5: 6.6 / 60.4 / 120.5 mW (L1 rounded excess first) |
| Back-off below ES_SBAND 24 dBm minimum needed | 15.8 / 6.2 / 3.2 | dB | C | ch15_pfd | A15-5 |
| Margin left at Troll 5° after caps | 23.7 / 21.3 / 13.8 | dB | C | ch15_pfd | L1: worst 13.8 dB |
| Boresight EIRP at 2.0 W (E2 6.5 dBic) | 9.5 | dBW | C/X | ch15_pfd | 3.01 + 6.5 |
| Extra excess with boresight gain | 3.5 | dB | C | ch15_pfd | 6.5 − 3.0 |
| SAFE spread to HIGH Rs: PFD reduction | 12.7 | dB | C | ch15_pfd | −10log(4000/73 713) |
| UHF beacon PFD at nadir | −125.2 | dB(W/m²) | C | ch15_pfd | 0 dBW − 125.19 |
| Downlink margins Table 15.2 (5/10/30/90°) | see chapter | dB | C | ch15_ops_dataset | 5° = NUMBERS N2; 10° vs manual 05 §5.3 within 0.1 dB; `link_budget_ladder.py` run 2026-12-01 within 0.1 dB |
| RSSI (isotropic) at 5 / 10 / 30 / 90° | −129.8 / −128.0 / −122.7 / −117.5 | dBm | C | ch15_ops_dataset | O1 Table 10.5: −130 / — / −123 / −118 |
| AGC (RSSI + 60) at 5 / 90° | −69.8 / −57.5 | dB | C | ch15_ops_dataset | — |
| Elevation where AGC crosses −66 dB | 16.5 | deg | C | ch15_ops_dataset | bisection; RSSI −126 dBm |
| RSSI at zenith minus −105 dBm threshold | −12.5 | dB | C | ch15_ops_dataset | finding S8-DR-22 |
| 9 m dish gain at 2200 MHz | 43.7 | dBi | C/A | ch15_ops_dataset | N3: 43.0 dBi at 2025 MHz + 0.72 dB |
| LNA input level 5 / 10 / 30 / 90° | −86.0 / −84.3 / −78.9 / −73.8 | dBm | C | ch15_ops_dataset | — |
| COM-006 minus computed (Troll HIGH 5/30/90°; SAFE 5/90°; Iqaluit HIGH 5/30/90°) | +0.73 / +1.05 / +1.17; +0.75 / +1.10; +0.73 / +1.05 / +1.17 | dB | C | ch15_ops_dataset | finding S8-DR-23 |
| Stowed margins at Troll 5° (−10 dBi) | 35.6 / 23.5 / 13.0 | dB | C | ch15_ops_dataset | 13 dB below N2 |
| Image dump 4 MiB at HIGH | 262.1 | s | C | ch15_ops_dataset | ttc.yaml comment 262.1 s |

Problem answers (ch15_problems.py): 15.1 −125.2 dB(W/m²); 15.2 3K11 / 49K8 / 99K5; 15.3 −73.8 dBm, −148.7 dBm, never; 15.4 35.6 / 23.5 / 13.0 dB; 15.5 37.0 dB, +1.05 dB; 15.6 24.8 dB, 6.6 mW, 23.7 dB.

### Appendix A (a_units.py)

$10\log_{10}k$ = −228.60 dBW/(K·Hz); $kT_0$ = −203.98 dBW/Hz = −173.98 dBm/Hz; FSPL constants 32.448 (MHz, km), 92.448 (GHz, km), −147.552 (Hz, m); $E$(dBµV/m) = $S$(dBW/m²) + 145.76; dBm → dBµV (50 Ω) + 106.99; dBµA → dBµV (50 Ω) + 33.98; isotropic aperture at 2200 MHz −28.30 dB(m²); NF → $T_e$ and VSWR tables as printed (checked against closed forms in the script).

### Appendix C (c_validation.py)

All 21 cases PASS on 2026-12-01: dipole directivity 1.6409; radiation resistance 73.130 Ω by two routes; hemisphere 3.0103 dBi; cos^q angle 58.67°, boresight 6.493 dBi; phase error 22.47°; N2 against `link_budget_ladder.py` max 0.046 dB; BER at 9.6 dB 9.74 × 10⁻⁶; FSPL 165.785 dB; PFD excess 24.82 / 15.17 / 12.16 dB; zero-error bits 2.302585 × 10⁶; product counts 12 / 30 / 56; S3 hits 0; nearest harmonic 2187.5 MHz; triangle FFT 15.4796 mA.


# Review pass, 2026-12-03

## R1 — Independent recomputations (`analysis/rv_independent_checks.py`)

Written by the reviewer without reference to the authors' scripts; each takes a different route (numerical root or integral instead of closed form, SI linear quantities instead of dB sums, limiting cases). Run 2026-12-03; output `rv_independent_checks.out` / `.json`. Label C.

| Check | Book | Recomputed | Status | Route |
|---|---|---|---|---|
| slant range 5 deg (km) | 2110.8 | 2110.8401 | PASS | root of |station + d*u| = R+h (Brent), vs closed-form quadratic |
| FSPL 2200 MHz 5 deg (dB) | 165.79 | 165.7853 | PASS | (4*pi*d/lambda)^2 in SI, vs 32.45 + 20log f + 20log d |
| HIGH Troll 5 deg margin (dB) | 26.0 | 25.9733 | PASS | linear C/N0 = EIRP*G/T/(L*k), Boltzmann in SI |
| uplink margin 5 deg (dB) | 39.7 | 39.7138 | PASS | linear power ratios; same loss set as N3 |
| max range rate above 5 deg (m/s) | 7016 | 7015.51 | PASS | finite-difference d|r|/dt along a circular overhead pass |
| max uplink Doppler 2025 MHz (kHz) | 47.4 | 47.3875 | PASS | f*rdot/c from numerical rdot |
| Tsys at receiver input (K) | 649 | 649.2291 | PASS | antenna temp attenuated by loss + loss noise + LNA, per Friis |
| sensitivity 4 kbit/s, 9.6 dB (dBm) | -124.9 | -124.8546 | PASS | kTB in SI then +Eb/N0 |
| noise floor in 4 kHz (dBm) | -134.5 | -134.4546 | PASS | kTB in SI |
| desense at I/N = -10 dB (dB) | 0.41 | 0.4139 | PASS | linear noise addition |
| HIGH coded symbol rate (sym/s) | 73713 | 73712.7371 | PASS | frames per second x coded bits per frame / 2 |
| HIGH occupied BW (kHz) | 99.51 | 99.5122 | PASS | (1+alpha) Rs |
| uniform hemisphere gain (dBi) | 3.01 | 3.0103 | PASS | numerical solid-angle integral, q = 0 limit |
| cos^q exponent for 6.5 dBi | 1.23 | 1.2334 | PASS | root of numerical directivity = 6.5 dBi |
| 3.0 dBi cone half-angle (deg) | 58.6 | 58.6491 | PASS | root of pattern = 3.0 dBi |
| half-wave dipole R_rad (ohm) | 73.1 | 73.079 | PASS | Poynting integral, vs Cin(2pi)/4pi*eta |
| half-wave dipole directivity | 1.64 | 1.6409 | PASS | 4pi U_max / P from same integral |
| RS(255,223) hard-decision gain at 1e-5 (dB) | 3.43 | 3.4284 | PASS | binomial tail, bit errors from symbol errors |
| PFD excess over -144 dB(W/m2/4kHz), SAFE nadir (dB) | 24.8 | 24.8056 | PASS | EIRP/(4 pi d^2), SAFE 3.11 kHz < 4 kHz |
| patch width W (mm) | 45.2 | 45.1728 | PASS | c/(2f) sqrt(2/(er+1)) |
| PA chain efficiency (%) | 18.2 | 18.1818 | PASS | P_RF / P_DC |
| heat into TT&C node (W) | 9.0 | 9.0 | PASS | energy balance |
| RR Ap.3 spurious attenuation, S-band 2 W (dBc) | — | 46.01 | INFO | 43 + 10 log P (W), capped at 60 dBc (less stringent of the two) |
| RR Ap.3 spurious attenuation, UHF beacon 1 W (dBc) | — | 43.0 | INFO | 43 + 10 log P (W), capped at 60 dBc (less stringent of the two) |

## R2 — RR Appendix 3 spurious-domain limits (`analysis/ch13_spurious_limit.py`)

Space stations: 43 + 10 log₁₀ P (W) dB or 60 dBc, whichever is less stringent, in a 4 kHz reference bandwidth [ITU_RR, Appendix 3]. Run 2026-12-03. Label C. Check: limiting cases P = 1 W → 43 dBc, P ≥ 50.1 W → 60 dBc, asserted in the script.

| Quantity | Value | Unit | Used in |
|---|---|---|---|
| Limit, S-band at 2.0 W | 46.01 | dBc | Ch 7 §7.5, Ch 13 §13.5 |
| Limit, S-band at 5.0 W | 49.99 | dBc | — |
| Ch 7 project requirement −60 dBc is tighter by | 13.99 | dB | Ch 7 §7.5 |
| Limit, UHF beacon at 1.0 W | 43.0 | dBc | Ch 13 WE 13.3 |
| Governing beacon fifth-harmonic requirement (max of 26.5 dBc self-compatibility and the limit) | 43.0 | dBc | Ch 13 WE 13.3 |
| Shortfall of a 40 dBc harmonic against the limit | 3.0 | dB | Ch 13 WE 13.3 |

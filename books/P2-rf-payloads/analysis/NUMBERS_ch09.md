# P2 — Chapter 9 number log (microwave radiometry)

Every computed number in `chapters/09_microwave_radiometry.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

## Script `analysis/ch09_radiometer.py`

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

## Script `analysis/ch09_calibration_rfi.py`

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

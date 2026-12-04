# P2 — Chapter 10 number log (GNSS radio occultation)

Every computed number in `chapters/10_gnss_radio_occultation.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

## Script `analysis/ch10_occultation_count.py`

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

## Script `analysis/ch10_abel_limb.py`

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
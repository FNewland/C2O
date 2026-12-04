# P2 — Chapter 12 number log (SAR fundamentals)

Every computed number in `chapters/12_sar_fundamentals.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

## Script `analysis/ch12_sar.py`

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

## Script `analysis/ch12_point_target.py`

Inputs: ch12_sar.json (τ, PRF, R0, λ, v); B 100 MHz, f_s 120 MHz, upsampling 16.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Time-bandwidth product | 2717 | — |  |  |
| Range −3 dB width (sim) | 1.328 | m |  | theory 0.886 c/2B = 1.328 m |
| Range PSLR | -13.29 | dB |  | sinc −13.26 dB |
| Pulses in synthetic aperture | 4118 | — |  |  |
| Azimuth −3 dB width (sim) | 1.418 | m |  | theory 0.886 L/2 = 1.418 m |
| Azimuth PSLR | -13.29 | dB |  |  |
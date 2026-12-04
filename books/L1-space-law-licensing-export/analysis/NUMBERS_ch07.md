# L1 Chapter 7 — Numbers

Script: `analysis/ch07_rsssa.py` (run 2026-12-03; outputs `ch07_rsssa.json`, `ch07_footprint_samples.npz`). Inputs: `orbit.yaml` (TLE, stations), `payload.yaml`, `mission.yaml`; E-1 aperture 30 mm [EXTENSION, proposed].

| Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|
| GSD 29.29 / 33.39 / 39.05 at 450/513/600 km | m | C | pitch 5.5 µm, f 84.5 mm | IFOV 65.09 µrad × h; linear scaling with h; asserted = H1 at 513 km |
| Swath flat 239.9 / 273.5 / 319.9; spherical 240.6 / 274.3 / 321.0 | km | C | 8 192 px, R_E 6 378.137 | Spherical > flat as required; agree to 0.3 % (edge elevation ≈ 74°) |
| Edge elevation 74.0 / 73.8 / 73.6 | deg | C | as above | — |
| Edge across-track GSD 31.6 / 36.1 / 42.3 | m | C | slant range at edge / sin ε | Exceeds nadir GSD as required |
| Rayleigh limit at 865 nm 15.8 / 18.0 / 21.1 | m | C | D = 30 mm [E-1] | Ratio to GSD constant 0.54 (both ∝ h) |
| f-number 2.82; Airy blur 5.94 µm | — | C | f/D | Compare pitch 5.5 µm (E-1 pixel-matched design) |
| Courseware swath excess 14.0 % | % | C | 273.5 vs 240 | — |
| Store 5 000 images; physical raw frame 100.7 MB, 25.2× the 4 MB | — | C | payload.yaml | payload.yaml comment states 100.7 MB |
| RSSSA dates: application 2025-12-23; launch report 2026-07-06; operational report 2026-11-09 | date | C | [ASSUMPTION: commissioning ends T-0 + 60 d] | Day counts |
| Coarse outline areas: Canada 10.83, USA 9.72 | million km² | C | [ASSUMPTION: hand-coded outlines to ~1°, channels enclosed] | — (labelled approximate) |
| Imaging minutes/day, August: Canada nadir 47.2 (all), 23.1 (daylit), swath 27.6; USA 25.7 / 12.8 / 15.5 | min | C | SGP4, 7 days, 10 s; SZA < 80° | Analytic latitude-dwell estimate 47.0 (Canada) and 26.1 (USA) |
| December week: Canada 46.7 / 1.6 / 2.2; USA 26.3 / 9.7 / 10.9 | min | C | as above | — |
| Daylit 626.9 min/day (43.5 %) August | min | C | as above | — |
| Station passes/day: Svalbard 13.0, Troll 11.0, Inuvik 10.5, Iqaluit 9.0, O'Higgins 8.0; contact 99.8 / 85.2 / 76.8 / 59.0 / 58.9 min/day | — | C | 48 h from T-0, 5° mask | Pass counts equal O1 Table 10.1 at every station |
| Canada share of contact 35.8 % (135.8 min/day) | % | C | sum of Canadian stations | — |
| Problem 7.7: 4.4 %, 2.5 %, factor 12.5 | — | C | Table 7.3 ratios | by hand |

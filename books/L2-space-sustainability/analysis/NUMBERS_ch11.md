# Number log — Chapter 11 (dark and quiet skies)

Script: `analysis/ch11_brightness.py` (output `ch11_brightness.out.json` and
`ch11_brightness_samples.npz`), run 2026-12-03 (runtime about 4 min), uses `sgp4` and the orbit.yaml TLE.
Figures: `fig_l2_11_1_mag_alt.py` (same closed form as B5), `fig_l2_11_2_passes.py` (reads the samples).

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Sun V magnitude | −26.76 | source | Willmer2018 Table 3 (Johnson V) |
| Facets, areas, coatings, α | bus ±X 0.0827, ±Y 0.0366, ±Z 0.0226 m²; wings 0.143 m² front/back | [C] | geometry.yaml, tcs.yaml surfaces |
| Reflectance per coating | 1 − α; 20 % specular on cell areas | [X-8] | EOSAT1_EXTENSIONS |
| Phong exponent | 100 | [A] | — |
| Attitude | NOMINAL (+X ram, +Z zenith, wings Sun-tracking about +Y); tumbling, wings at 0° | [C]/[A] | geometry.yaml |
| Orbit | TLE, SGP4, 365 days, 30 s steps from 2026-08-20T12:00Z | [C] | orbit.yaml |
| Observatories | six ESA reference sites | source | ESADQS2026 slides 4–5 |
| Sample conditions | sunlit (cylindrical shadow), el ≥ 10°, Sun ≤ −12° | [A] | — |
| S-band EIRP | 6 dBW (3 + 3 dBi) | [C] | ttc.yaml |
| UHF beacon | 1.0 W, 0 dBi, 437.5 MHz, 0.224 s every 30 s | [C] | ttc.yaml beacon |
| RA.769-2 thresholds | −189 dB(W/m²) at 408.05 MHz (3.9 MHz); −177 at 2 695 MHz (10 MHz) | source | RA769 Table 1 |
| Average LEO payload area | 6 m² | source | ESASER2026 §3.5 |

## Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| B1a | 7 + 2.5 log(513/550) | 6.92 | Vmag | B1.formula_513 | hand: −0.0755 |
| B1b | Limit with floor at 513 km | 7.0 | Vmag | B1.limit_with_floor_513 | floor quoted in DQSCRP17 and ESSBSTU007 5.6a |
| B1c | Formula at 390 / 1 200 km | 6.63 / 7.85 | Vmag | B1.formula_* | hand |
| B2a | Total external area; area-weighted reflectance | 0.8558 m²; 0.223 | — | B2 | sum of tcs.yaml areas |
| B2b | Flat plate check (ρ 0.25, 1 m²) | 0.07958 | m²/sr | B2.check_flat_plate_* | closed form ρA/π |
| B2c | Lambert sphere at 60° | 0.0387 (MC) vs 0.03877 | m²/sr | B2.check_lambert_* | closed form |
| B2d | Zenith, nominal, phase 30 / 67.5 / 75° | 6.56 / 7.44 / 7.87 | Vmag | B2.zenith_mag_* | sphere at 67.5°: 7.46 |
| B3a | Minutes per year (el ≥ 10°): VLT, MKO, ORM, Yunnan, VBO, SALT | 9.5, 0, 2.0, 0, 0, 181.5 | min | B3.sites | dark-sky time (any illumination) 2 577–3 070 min/yr per site |
| B3b | Minutes per year (el ≥ 20°), SALT | 40.5 | min | B3.sites | — |
| B3c | Site medians/brightest (Table 11.1) | see table | Vmag | B3.sites | — |
| B3d | All sites nominal: median, p05, brightest | 11.51, 10.31, 9.62 | Vmag | B3.nominal_all_* | n = 386 |
| B3e | All sites tumbling: median, p05, brightest | 11.74, 9.30, 7.67 | Vmag | B3.tumble_all_* | n = 307 (non-zero samples) |
| B3f | Fraction brighter than 7.0 / 6.92 | 0 / 0 | — | B3.*_frac_* | — |
| B4a | pfd zenith / 30° / 5°, S-band | −119.2 / −124.4 / −131.5 | dB(W/m²) | B4 | spreading loss 125.2 dB at 513 km |
| B4b | pfd zenith / 30° / 5°, UHF | −125.2 / −130.4 / −137.5 | dB(W/m²) | B4 | — |
| B4c | Slant range 30° / 5° | 931.3 / 2 111.7 | km | B4 | spherical-Earth geometry |
| B4d | Attenuation needed, S into 2 690–2 700 MHz; UHF into 406.1–410 MHz | 57.8; 63.8 | dB | B4.required_* | pfd − threshold |
| B4e | Separation S to 2 690 MHz; UHF to 410 MHz | 490; 27.5 | MHz | B4.separation_* | hand (band edge 435 MHz is 25 MHz from 410) |
| B4f | Beacon duty in dB | −21.3 | dB | B4.check_duty_dB | 10 log(0.224/30) |
| B5a | Sphere 0.214 m², phase 75°, 513 km | 7.62 | Vmag | B5 | — |
| B5b | Sphere 6 m² at 513 km; difference | 4.0; 3.62 | Vmag | B5 | 2.5 log(6/0.214) = 3.62 |
| B5c | ESA screening bound (phase 0, d = h) | 6.78 | Vmag | B5.EOSAT1_sphere_phase0_h513_ESA_bound | — |
| B5d | Altitude where 0.214 m² sphere reaches 7.0 | 385 | km | B5.EOSAT1_equiv_crosses_7_at_km | brentq root |
| B5e | Max Sun depression overhead sunlit; min phase | 22.2°; 67.8° | — | B5, P.P6_* | arccos(R/(R+h)) |
| P3 | −Z face black: zenith phase 75° | 7.87 → 8.27 (0.40) | Vmag | P.P3_* | — |
| P7 | Glint f_s; magnitude at 600 km | 0.0244 m²/sr; 6.16 | — | P.P7_* | hand |
| P8 | UHF attenuation at 5° | 51.5 | dB | B4 | −137.5 + 189 |
| M1 | 5 log(1100/550) | 1.51 | mag | P.mag_gain_1100_vs_550 | hand |

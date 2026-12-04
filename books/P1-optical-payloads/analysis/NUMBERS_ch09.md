# NUMBERS — Chapter 9 (Ocean colour from a small satellite)

Run 2026-12-01. Scripts: `analysis/ch09_ocean_colour.py` (output `ch09_ocean_colour.out`, `.json`),
`analysis/ch09_glint.py` (output `ch09_glint.out`, `.json`), shared model `analysis/ch09_instrument.py`
(reproduces H1–H3 of `00_baseline_check.py` exactly: GSD 33.39 m, signals 11 374 / 17 946 / 8 334 / 2 044 e⁻,
SNR 103.8 / 131.7 / 88.0 / 39.5). Label key as in `NUMBERS.md`: C config, E extension, A assumption.

## Assumptions introduced in Chapter 9

| ID (chapter-local) | Assumption | Value | Used in |
|---|---|---|---|
| A9-1 | Water-leaving share of TOA radiance at 443 nm (design case; IOCCG-13 §4.10.1 "typically <10 %", §4.9 "0-15 %") | 0.10 (0.05, 0.15 sensitivity) | §9.1, WE 9.1, 9.3, §9.3.2 |
| A9-2 | Noise target on Lw(443) per product pixel | 5 % (1σ) | §9.1.1, WE 9.1 |
| A9-3 | Ångström exponent range | 0, 0.5, 1.0, 1.5 | §9.2.2, WE 9.1 |
| A9-4 | Solar irradiance band ratio from a 5772 K blackbody (total 1359 W m⁻² from the script; real spectrum differs by ~10–15 % in band ratio) | F0(443)/F0(865) = 1.727 | §9.2.2 |
| A9-5 | Aerosol share of Ltyp(865) for the bias case | 0.5 (La865 = 2.25) | §9.2.3 |
| A9-6 | Front contrast and detection threshold | 1 % TOA step at 443 nm, 3σ on the difference of two aggregates | WE 9.3 |
| A9-7 | Adjacency requirement and cloud radiance | stray ≤ 1 % of Lw(443); cloud = Lmax(443) = 664 | §9.3.2 |
| A9-8 | Wind speed; glint flag threshold | 5 m/s (10 m/s case); Lg(865) > 0.1 Ltyp(865) = 0.45 | WE 9.2 |

## Results

| Quantity | Value | Unit | Label | Script / section | Independent check |
|---|---|---|---|---|---|
| Lw(443) at fw 0.10 | 7.02 | W m⁻² µm⁻¹ sr⁻¹ | A | ocean_colour A | 0.10 × 70.2 |
| TOA SNR for 5 % Lw noise, fw 0.05 / 0.10 / 0.15 | 400 / 200 / 133 | — | A | A | 1/(0.05 fw) closed form |
| TOA accuracy for 5 % Lw accuracy, fw 0.10 | 0.50 | % | A | A | equals IOCCG-13 §4.8.4 goal |
| Direct Lw(443) noise at full resolution | 9.6 (9.63) | % | E,A | A, B | 100/(103.8 × 0.10) |
| ΔLt for 10 % change in Rrs(443) | 0.702 (1.0 %) | W m⁻² µm⁻¹ sr⁻¹ | A | P | fw × 0.1 × Ltyp |
| F0(443)/F0(865), blackbody | 1.727 | — | A | B | Planck integral 1359 W m⁻² vs solar constant ≈ 1361 |
| κ for α = 0 / 0.5 / 1.0 / 1.5 | 1.727 / 2.414 / 3.373 / 4.713 | — | A | B | (443/865)^-α × 1.727 |
| AC noise / direct noise, α = 0 / 0.5 / 1.0 / 1.5 | 0.29 / 0.41 / 0.57 / 0.79 | — | E,A | B | independent of aggregation (both ∝ n^-1/2) |
| Table 9.1 (α = 1.0): direct / AC / total, 1 px | 9.63 / 5.47 / 11.08 | % | E,A | B | √n scaling down the table |
| — 100 m (n 9) | 3.22 / 1.83 / 3.70 | % | | B | |
| — 300 m (n 81) | 1.07 / 0.61 / 1.23 | % | | B | |
| — 1 km (n 897) | 0.32 / 0.18 / 0.37 | % | | B | |
| Total / direct, α = 1.0 | 1.150 | — | | P | √(1 + 0.57²) |
| Side for 5 % total, α = 0 / 0.5 / 1.0 / 1.5 | 67 / 69 / 74 / 82 (4 / 4 / 5 / 6 px) | m | E,A | B | |
| Limiting case α = 0, F0 ratio 1: AC σ | 0.114 | W m⁻² µm⁻¹ sr⁻¹ | E | B | = NEΔL(865) of H3 |
| SNR(865) at which AC = direct (α = 1.0) | 22.4 | — | E,A | P | 43 % below 39.5; 2.0 ms value 24.7 is 1.10× it |
| Ltyp(443)/Ltyp(865) | 15.6 | — | C | P | 70.2/4.5 |
| Bias, α true 1.0 assumed 0.5 | −2.16 W, −30.7 % of Lw443 | — | A | C | symmetric case +30.7 % |
| Bias, α true 1.0 assumed 0.8 | −0.95 W, −13.5 % | — | A | C | |
| Aggregate for IOCCG SNR-spec: 443 / 560 / 665 / 865 | 322 / 254 / 379 / 507 m (n 93 / 58 / 129 / 231) | m | E | D | (spec/SNR₁)² |
| Coastal 300 m: fraction of spec, 443/560/665/865 | 0.93 / 1.18 / 0.79 / 0.59 | — | E | H3 | 933/1000 etc. |
| SNR 600 at 865 nm: n, side | 230.7, 15.19 px = 507 m; 16×16 = 534 m, SNR 632 | — | E | D, P | |
| Front detection: SNR needed, n, side | 424, 16.7, 4.09 px = 136 m | — | E,A | D | 3√2/0.01 |
| Front 0.5 % step: n, side | 66.8, 273 m | — | E,A | P | 4× pixels for half the step |
| Binning 4×4 / 5×5: side, SNR443 | 134 m 415 / 167 m 519 | — | E | D | k × SNR₁ |
| Front resolution vs 1 km | 7.3× (136 m), 6.0× (5×5) | — | | P | |
| Allowed stray radiance at 3 km | 0.0702 | W m⁻² µm⁻¹ sr⁻¹ | A | E | 0.01 × 7.02 |
| Edge-spread requirement | 1.057 × 10⁻⁴ | — | A | E | 0.0702/664 |
| 3 km in pixels / focal plane | 89.8 px / 494 µm | — | C | E, P | 3000/33.39 |
| Diffraction ESF tail at 1 / 3 / 4 km (443 nm, F/2.8) | 4.857 / 1.619 / 1.214 × 10⁻⁴ | — | E | E | asymptote 2λN/(π³d) agrees to 4 s.f.; tail(0) = 0.5000; tail·d constant (ratio 1.000) |
| Diffraction error in Lw443 at 1 / 3 / 4 km | 4.59 / 1.53 / 1.15 | % | E,A | E | tail × 664 / 7.02 |
| Tail / requirement at 3 km | 1.53 | — | | P | |
| Distance where diffraction meets 1 % | 138 px = 4.59 km | — | E,A | E | closed form inversion |
| Lmax/Ltyp at 443 | 9.46 | — | C | P | 664/70.2 |
| HawkEye: GSD ratio, n, SNR443, SNR865 at 120 m, pixel area ratio | 3.59, 12.9, 373, 142, 3.31 | — | E | F | (10/5.5)² |
| n for SNR 400 at 443 (Problem 8) | 14.85, side 129 m | — | E | P | |

## Glint (WE 9.2), `ch09_glint.py`

| Quantity | Value | Check |
|---|---|---|
| SZA at nadir, equator, equinox | 29.7° | hour angle 29.75° from noon at 10:01 |
| Glint angle at nadir = SZA (all rows) | yes (29.8 vs 29.7 at the grid point) | flat-sea specular geometry |
| Minimum glint angle in swath: equinox / June / December | 12.1° (5° S) / 12.8° (22.5° N) / 6.2° (30° S), east side | matches Chapter 2 `ch02_sun_glint.out` (12.1, 12.8, 6.2, east) |
| Mean flagged fraction of swath, W = 5 m/s, equinox / June / Dec | 37.1 / 41.2 / 54.1 % | latitude-band mean over sun-gate-OK rows, 70° S–70° N |
| Same, W = 10 m/s | 62.5 / 69.4 / 73.6 % | rougher sea spreads glint |
| Max Lg(865)/Ltyp(865), W = 5 | 9.01 (June) – 12.32 (Dec) | |
| Equator equinox: min glint angle, flagged | 13.1° at east edge, 85 % | |

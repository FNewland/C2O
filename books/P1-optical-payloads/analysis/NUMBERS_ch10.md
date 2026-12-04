# NUMBERS — Chapter 10 (Calibration)

Run 2026-12-01. Script `analysis/ch10_calibration.py` (output `ch10_calibration.out`, `.json`), using the
shared model `ch09_instrument.py` (H1–H3 reproduced exactly). Label key: C config, E extension, A assumption.

## Assumptions introduced in Chapter 10

| ID | Assumption | Value | Used in |
|---|---|---|---|
| A10-1 | Dark-signal doubling temperature (simulator comment "6-8 K"; same as Chapter 5 D4) | 7 K | §10.3.1 |
| A10-2 | Lamp level for flat field | 0.5 × full well = 20 000 e⁻ | §10.3.2 |
| A10-3 | Desert TOA reflectance; solar zenith | 0.40 flat; 30° and 45° | WE 10.4 |
| A10-4 | Per-view lunar repeatability | 0.5, 1.0, 2.0 % | §10.5.1 |
| A10-5 | Pre-flight component uncertainties (Table in WE 10.6) | 1.5/0.5/0.3/0.5/0.3/0.4/0.3/0.1 % | WE 10.6 |
| A10-6 | Per-match-up vicarious uncertainty; valid match-up probability | 3 %, 5 %; 0.30 | WE 10.5 |
| A10-7 | Moon mean radius and distance | 1737.4 km; 384 400 km | WE 10.2 |

## Results

| Quantity | Value | Unit | Label | Section | Independent check |
|---|---|---|---|---|---|
| Signal at Ltyp, 443/560/665/865 | 11 374 / 17 946 / 8 334 / 2 044 e⁻ = 1165 / 1838 / 853 / 209 DN | — | E | A | H3; ÷ 9.77 e⁻/DN |
| Radiance per DN | 0.0603 / 0.0184 / 0.0187 / 0.0215 | W m⁻² µm⁻¹ sr⁻¹ | E | A | Ltyp/DN |
| Saturation radiance | 246.9 / 75.6 / 76.8 / 88.1 | W m⁻² µm⁻¹ sr⁻¹ | E | A | Ltyp × FW/S |
| Saturation / Ltyp | 3.52 / 2.23 / 4.80 / 19.57 | — | E | A | |
| Saturation / Lhigh (IOCCG-13) | 2.44 / 1.45 / 2.02 / 5.50 | — | E | A | all > 1: meets §4.8.1 |
| Dark signal per line, −15 °C | 0.82 e⁻ (0.084 DN) | — | E | B, CHK | 200 × 4.098 ms |
| Dark at +5 K edge / uncooled +11.5 °C | 1.34 e⁻ / 11.3 e⁻ (shot 3.36 e⁻) | — | E,A | B | 2^(ΔT/7) |
| Dark slope | 10.4 | % per K | A | B | 2^(1/7) − 1 |
| Dark-sample noise | 25.17 e⁻ = 2.58 DN | — | E | B | ≈ read noise (shot 0.9 e⁻ = 3.6 %, Chapter 5) |
| Lines for 1 e⁻ DSNU knowledge | 634 | — | E | B | σ²/1² |
| Lines per 15 s phase at 244 Hz | 3660 | — | C | B | 15 × 244 |
| DSNU knowledge after 15 s | 0.416 e⁻ (0.043 DN) | — | E | B | 25.17/√3660 |
| COM-011 std limit 10 DN | 97.7 e⁻; 3.88 × expected; 3.91 × read noise | — | C,E | B, CHK | |
| Relative uncertainty of a std from 2048 lines | 1.56 % | — | | B | 1/√(2(n−1)) |
| Lamp: relative noise per line | 0.718 % | — | E,A | C | √(S+σr²+σq²)/S |
| Lines for 0.1 % / 0.02 % | 51.6 / 1290 | — | | C | |
| Flat-field knowledge after 15 s | 0.0119 % | — | | C | |
| Desert radiance (sza 30): 443/560/665/865 | 189.0 / 191.2 / 165.5 / 109.4 (2.69 / 5.64 / 10.34 / 24.31 Ltyp) | W m⁻² µm⁻¹ sr⁻¹ | A | D | ρF0μ/π |
| Fill at 1 / 2 / 4 ms, 443 | 0.19 / 0.37 / 0.75 | — | | D | linear in t |
| — 560 | 0.62 / 1.23 / 2.47 | — | | D | |
| — 665 | 0.53 / 1.05 / 2.10 | — | | D | |
| — 865 | 0.30 / 0.61 / 1.21 | — | | D | |
| t for 90 % fill (sza 30): 443/560/665/865 | 4.82 / 1.46 / 1.71 / 2.97 | ms | | D | |
| sza 45, 4 ms fills 560/665/865 | 2.02 / 1.72 / 0.99 | — | | D | |
| ND transmittance for 4 ms (560, sza 30) | 0.364 | — | | D | 0.9/2.47 |
| Proposed set 0.35/0.7/1.4 ms: max / min fill | 0.864 / 0.065 | — | | D | |
| Ocean TOA reflectance at 443 (Ltyp, sza 30, blackbody F0) | 0.149 | — | A | CHK | sanity for desert/ocean ratio |
| Moon angular diameter | 0.518° (9.04 mrad); range 0.509–0.527° | — | | E | 139 × 65.09 µrad |
| Moon pixels across / on disc | 139 / 15 149 | — | | E | π/4 × 139² |
| Moon fraction of line | 1.7 % | — | | CHK | 139/8192 |
| Scan rate for square sampling; crossing time | 0.910° s⁻¹; 0.57 s | — | C | E | IFOV × 244 Hz |
| Band-line offset in time on the Moon | 0.123 s | — | E (Ch. 8 spacing 30 px) | E | 30/244 |
| Months to 2σ detection of 0.5 %/yr, σ1 = 0.5/1/2 % | 20 / 31 / 49 | — | A | F | OLS slope variance |
| Slope σ after 3 yr | 0.096 / 0.193 / 0.385 | % per yr | A | F | |
| Pre-flight RSS | 1.79 % (without sphere 0.97 %) | — | A | G | between 1.5 (largest) and 3.9 (sum) |
| Vicarious N for 0.5 %: σ1 3 / 5 % | 36 / 100 | — | A | G | (σ1/0.5)² |
| Match-ups per year, one site | 11.7 | — | C(H5),A | G | 365.25/9.39 × 0.3 |
| Years, one site: 3 / 5 % | 3.1 / 8.6 (4 sites: 0.8 / 2.1) | yr | A | G | |
| Gain uncertainty after 3 yr, one site: 3 / 5 % | 0.51 / 0.85 | % | A | G | |

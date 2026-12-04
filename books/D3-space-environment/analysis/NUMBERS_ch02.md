# NUMBERS — Chapter 2 (Earth's magnetic field and the magnetosphere)

Script: `analysis/ch02_igrf_track.py` (output `ch02_igrf_track.out.json`), run 2026-12-01. Inputs: orbit.yaml TLE
(SGP4 2.27, 24 h at 30 s, WGS-84 geodetic conversion in `ch01_04_common.py`); IGRF-14 coefficients from the
`ppigrf` 2.1.0 package (`IGRF14.shc`); IRBEM through SpacePy 0.7.0 (`get_Lm`, IGRF internal field, extMag '0';
IRBEM's IGRF ends at 2025.0 and is used at 2025 for later dates); simulator dipole constants from NUMBERS.md H2.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| IGRF-14 g₁⁰, g₁¹, h₁¹ at 2026-08-20 | −29 329, −1394, 4510 | nT | C (interpolated in IGRF14.shc) | — |
| Dipole B₀ (6371.2 km); moment | 29.71; 7.68 × 10²² | µT; A m² | C | M = 4πa³B₀/µ₀ (hand) ✓ |
| North geomagnetic pole; tilt | 80.86° N, 72.83° W; 9.14° | deg | C | ECSS cl. 5.1.2 "around 11°" (older value); simulator 9.41° colatitude, −72.7° E |
| Moment 2000; decline 2000–2026 | 7.79 × 10²²; 0.52 % per decade | A m²; % | C | — |
| Dipole field at mean radius 6871.9 km: equator / pole | 23.66 / 47.32 | µT | C | ratio 2.000 ✓ (limiting case) |
| Attenuation of degree-13 field / dipole field at 513 km | 0.31 / 0.79 | — | C | $(a/r)^{n+2}$ (hand) ✓ |
| Track WGS-84 altitude min/mean/max | 495.9 / 505.8 / 523.0 | km | C | NUMBERS.md H1 ✓ |
| IGRF-14 \|B\| on track min/mean/max | 18.33 / 36.19 / 51.76 | µT | C | track min ≥ global min at 513 km (18.18) ✓ |
| Simulator dipole \|B\| on track min/max | 24.90 / 50.06 | µT | C | NUMBERS.md H2: 24.9 / 50.1 ✓; ratio 2.01 |
| Simulator dipole minus IGRF, rms; max (location) | 6.34; +18.19 at 54.7° S, 7.0° E (81 % of local field) | µT | C | — |
| Simulator B₀ scaled to 6371.2 km; excess over IGRF | 31.30; 5.4 % | µT; % | C | 31.2 × (6378.137/6371.2)³ (hand) ✓ |
| IRBEM vs ppigrf \|B\| on track, rms | 54 | nT | C | IGRF-13/2025 vs IGRF-14/2026 difference, 0.15 % |
| \|B\| at 513 km over sphere min/max | 18.18 / 51.88 | µT | C | — |
| SAA minimum 2026 (0.1° refine) | 22.2° S, 59.7° W, 18.18 µT | — | C | — |
| Area at 513 km with \|B\| < 23 µT | 13.2 | % | C | — |
| Time in SAA core (\|B\| < 23 µT); minutes per day | 9.3; 134 | %; min | C | — |
| SAA passes per day; mean, longest | 12; 11.2, 16.0 | —; min | C | ~15 orbits/day, SAA crossed on ~12 ✓ |
| Time L > 4 / L < 2 / 2–4 / > 10 | 33.1 / 47.7 / 19.2 / 16.8 | % | C | uniform magnetic latitude: 33.3 % for \|λ\| > 60° ✓ |
| High-latitude passes (L > 4) per day; mean duration | 31; 15.4 | —; min | C | 2 × 15.24 = 30.5 ✓ |
| IRBEM negative-Lm flag share | 27.8 | % | C | — |
| Minimum Lm on track | 0.97 | — | C | Lm < 1 possible where B exceeds dipole value |
| SAA drift 1900→2025 | 19.6° S 34.9° W → 22.3° S 59.3° W; −0.195°/yr lon | deg | C | NASA reports westward drift and splitting (EVANS2020) ✓ qualitative |
| SAA drift 2000–2025: lon, lat, Bmin rates | −0.244 °/yr, +0.008 °/yr, −23.8 nT/yr | — | C | ECSS 9.2.1.1e uses 0.3°/yr (first approximation) |
| SAA drift 1950–2025 | 43.6° W → 59.3° W (0.21°/yr) | deg | C | — |
| SAA movement in 5 yr: IGRF rate / ECSS rate | 136 / 167 | km | C | — |
| Station invariant latitude at 110 km: Iqaluit, Inuvik, Svalbard, Troll, O'Higgins | 70.6, 70.9, 76.1, 63.6, 51.4 | deg | C | field-line apex by tracing: 9.0, 9.4, 17.4, 5.0, 2.5 R_E vs Lm 9.07, 9.37, 17.44, 5.07, 2.57 (within 0.1) ✓ |
| 30 MeV p, L = 1.3: B_eq, r_g, T_g, T_b(45°), T_d | 13 522 nT, 59.0 km, 5.0 ms, 0.40 s, 65.8 s | — | C | small-α bounce 0.568 s vs limit 4LR_E·1.30/v = 0.582 s (2.3 %) ✓ |
| 10 MeV p, L = 1.2 | 17 192 nT, 26.7 km, 3.9 ms, 0.62 s, 211.6 s | — | C | — |
| 1 MeV e⁻, L = 4.5 | 326 nT, 14.5 km, 0.32 ms, 0.36 s, 839 s | — | C | — |
| Loss cone at 100 km: L = 1.3 / 1.2 | 37.5 / 45.1 | deg | C | surface values 36.3 / 43.4 (lower, as expected) ✓ |
| Mirror point of α_eq = 45° on L = 1.3: latitude, altitude | 23.1°, 633 km | — | C | — |
| Largest α_eq reaching EOSAT-1 mean radius on L = 1.3 | 43.0 | deg | C | between loss cone and 45° case ✓ |
| L = 2 foot latitude | 45.0 | deg | C | arccos √(1/2) exact ✓ |

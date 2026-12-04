# NUMBERS — Chapter 4 (Radiation and environmental degradation)

Script: `analysis/ch04_array_fluence.py`. Run 2026-12-01; output `analysis/out/ch04_array_fluence.log` and `.json`.
Data: Anspaugh (1996) JPL Publication 96-9 Tables 9-44..9-53 (annual fluences, read from the NTRS page images 9-49..9-58)
and Tables 6-1/6-2 (remaining-factor fits). Assumptions: wing rear 1.6 mm FR-4 at 1.85 g/cm³ [ASSUMPTION];
coverglass 100 µm CMG (EXT-S3-06).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Equivalent inclination | 82.61 | deg | C | 180 − 97.39 | — |
| Front equivalent fused silica | 116.1 | µm | C | 100 × 2.554/2.2 | Anspaugh's own 12 mil CMG → 13.9 mil example |
| Rear equivalent fused silica | 1.35 | mm | C | 1.6 × 1.85/2.2 | — |
| Interpolation benchmark | 1.338e16 | e/cm² | C | Anspaugh p. 9-8 example | handbook: 1.34e16 |
| Annual front: e max / e min / p Pmax / p Voc / p Isc | 1.13e11 / 5.59e10 / 2.88e11 / 4.02e11 / 1.02e11 | e/cm²/yr | C | 513 km, 82.6°, 116 µm | monotonic in altitude and thickness |
| Annual rear (wing) | 2.36e10 / 1.21e10 / 1.13e11 / 1.58e11 / 2.38e10 | e/cm²/yr | C | 1.35 mm | — |
| Annual bare front: e max / p Pmax | 1.72e11 / 4.61e14 | e/cm²/yr | C | t = 0 | proton ratio bare/shielded 1603 |
| 3-yr Pmp fluence: body / wing (e max) | 1.20e12 / 1.61e12 | e/cm² | C | sum × 3 | wing (e min) 1.40e12 |
| 3-yr Voc, Isc fluence (wing) | 2.09e12 / 7.89e11 | e/cm² | C | — | — |
| Linear-thickness interpolation (wing Pmp) | 1.68e12 (+4 %) | e/cm² | C | — | method sensitivity |
| At 494 km (TLE-implied) | 1.37e12 | e/cm² | C | — | altitude sensitivity |
| RF Pmp / Voc / Isc, ASEC floored at 1e13 | 0.987 / 0.990 / 0.985 | — | C | Table 6-1 | second cell: Spectrolab 0.983 / 0.988 / 0.994 |
| RF Pmp, Spectrolab at actual fluence | 0.996 | — | C | Table 6-2 extrapolated (monotonic) | — |
| RF at 1e15 (ASEC): Isc / Voc / Imp / Vmp / Pmp | 0.831 / 0.916 / 0.827 / 0.940 / 0.783 | — | C | Table 6-1 | Imp × Vmp = 0.777 vs Pmp 0.783 (second route, 0.8 %) |
| EOL cell at 1e15: Isc / Voc / Imp / Vmp / FF | 0.431 A / 2.473 V / 0.417 A / 2.265 V / 0.886 | — | C | ch03 cell × RF | — |
| Linear vs compounded age, 3 yr | 0.9175 vs 0.9198 (0.22 points) | — | C | 2.75 %/yr | second-order term t(t−1)a²/2 = 0.0023 |
| Generation EOL worst β, linear vs compounded | 45.67 vs 45.78 (0.11 W) | W | C | ch02 closed form | — |
| 5-yr age factors | 0.8625 / 0.8699 | — | C | — | — |
| Area ratio 5 yr vs 3 yr | 1.064 (linear), 1.057 (compounded) | — | C | — | — |
| Simulator rate per sunlit hour | 4.83e-6 | 1/h | C | 0.0275/(8760 × 0.65) | eps.yaml comment 4.83e-6 |
| Fluence implied by config 3-yr factor (ASEC Pmp) | 1.50e14 | e/cm² | C | root of fit = 0.9175 | 93 × trapped wing fluence |
| Non-radiation allowance in config factor | 0.929 (2.4 %/yr) | — | C | 0.9175/0.987 | — |
| Fluence for RF 0.95; additional | 6.02e13; 5.86e13 | e/cm² | C | root of fit | 36 × trapped |
| Coverglass trade 50/75/100/150/300 µm: fluence | 2.30e12 / 1.80e12 / 1.61e12 / 1.40e12 / 1.14e12 | e/cm² | C | wing, front+rear | monotonic |
| RF (Spectrolab) | 0.9942 / 0.9956 / 0.9961 / 0.9969 / 0.9979 | — | C | — | — |
| Coverglass mass on 0.438 m² | 55.9 / 83.9 / 111.9 / 167.8 / 335.6 | g | C | 2.554 g/cm³ | linear in thickness |
| Bare front 3-yr Pmp fluence; RF | 1.38e15; 0.747 | — | C | — | why coverglass is fitted |
| Altitude series (front, ∞ back) 277/400/463/513/555/700/800/833 km | 1.70e11 / 4.02e11 / 7.87e11 / 1.20e12 / 1.76e12 / 4.58e12 / 9.13e12 / 1.15e13 | e/cm² | C | 400, 700, 800 interpolated | 400→800: ×23 (e ×3.4, p ×49) |
| DDD of wing 3-yr fluence | 4.27e7 | MeV/g | C | × 26.5 eV cm²/g (Summers 1994) | dimensional |
| 2 MeV → 1 MeV electron factor: quadratic / linear | 2.78 / 1.67 | — | C | NIEL 44.2/26.5 | — |
| Cell Voc at −60 °C; 18-cell string | 3.228; 58.1 | V | C | EXT-S3-09 −6.0 mV/K, EXT-S3-07 | ch03 model gives 3.228 V |
| 18-cell string Vmp at 65 °C BOL | 39.3 | V | C | EXT-S3-02 | — |

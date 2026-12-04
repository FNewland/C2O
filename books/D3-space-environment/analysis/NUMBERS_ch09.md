# D3 Chapter 09 — number log (plasma and charging)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch09_charging.py` (main run, about 90 s; PyIRI, IRBEM via SpacePy, SGP4) and `analysis/ch09_problems.py`. Track: TLE epoch 2026-08-20T12:00Z, 24 h, 30 s, WGS-84.

Assumptions: [ASSUMPTION: Te = 0.2 eV, 0.1–0.3 eV sensitivity, top of NASA-HDBK-4006A range]; [ASSUMPTION: Ti = 0.1 eV for the stationary limit]; [ASSUMPTION: photoelectron current 2e-5 A/m² on 0.10 m²]; [ASSUMPTION: exposed interconnect area 0.5 % of cell area]; [ASSUMPTION: polymer relative permittivity 3]; Al density 2.70 g/cm³; isotropic electron flux, one-sided current = omni/4; CSDA range at normal incidence.

## §9a Plasma along the track

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-01 | ne median, F10.7=70 | 1.720e+10 | m⁻³ | C | Model output; F70<F140<F200 monotonic |
| N9-02 | ne min / max, F10.7=70 | 1.176e+09 | m⁻³ | C | max in next row |
| N9-02b | ne max, F10.7=70 | 1.536e+11 | m⁻³ | C |  |
| N9-03 | ne min, F10.7=140 | 8.710e+09 | m⁻³ | C | Within HDBK-4006A Table 1 envelope (≤1e12 m⁻³ at F2 peak) |
| N9-04 | ne median, F10.7=140 | 9.060e+10 | m⁻³ | C |  |
| N9-04b | ne mean, F10.7=140 | 1.414e+11 | m⁻³ | C |  |
| N9-05 | ne max, F10.7=140 | 7.099e+11 | m⁻³ | C | Below F2 peak 1e12 m⁻³ (HDBK) as expected above the peak |
| N9-05b | ne median sunlit / umbra, F140 | 8.599e+10 | m⁻³ | C | umbra next row |
| N9-05c | ne median umbra, F140 | 1.121e+11 | m⁻³ | C |  |
| N9-06 | ne min / median / max, F10.7=200 | 1.661e+11 | m⁻³ | C | median shown; min 1.4e10, max 1.43e12 in JSON |
| N9-06b | ne max, F10.7=200 | 1.427e+12 | m⁻³ | C |  |
| N9-07 | Density swing max/min, F140 | 81.5 | — | C |  |
| N9-08 | Median ratio F200/F70 | 9.661 | — | C |  |
| N9-09 | Umbra fraction of track | 0.3524 | — | C | O1 eclipse fraction 0.351–0.372 ✓ |
| N9-10 | Debye length, median F140, SI formula | 11.04 | mm | C | HDBK form next row (two routes) |
| N9-10b | Debye length, median F140, HDBK 743√(T/n) | 11.04 | mm | C | Agrees with SI to 0.05 % |
| N9-11 | Debye length at track max ne | 3.946 | mm | C |  |
| N9-11b | Debye length at track min ne | 35.62 | mm | C |  |
| N9-11c | Debye length median, Te 0.1 / 0.3 eV | 7.81 | mm | C | 0.3 eV: see JSON (13.5 mm) |
| N9-11d | Debye length median, Te 0.3 eV | 13.53 | mm | C |  |

## §9b Body floating potential

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-12 | Electron flux speed sqrt(kTe/2πme), 0.2 eV | 7.482e+04 | m/s | C | Dimensional check ✓ |
| N9-12b | Ram speed (track mean) | 7685 | m/s | C | = NUMBERS.md H1 7.685 km/s ✓ |
| N9-12c | Ram/total area ratio (body) | 0.2914 | — | C | 0.0827/0.2838 |
| N9-13 | Floating potential, dark (all densities) | -0.7018 | V | C | Closed form equal (density cancels) ✓ |
| N9-13b | Floating potential sunlit, min density | -0.4658 | V | C | photoemission assumed |
| N9-13c | Floating potential sunlit, median | -0.6625 | V | C |  |
| N9-13d | Floating potential sunlit, max | -0.6963 | V | C |  |
| N9-13e | Limit: stationary sphere O+, Te=Ti (closed form) | -1.028 | V | C | Numeric next row agrees ✓ |
| N9-13f | Limit: numeric solution | -1.028 | V | C |  |
| N9-13g | O+ thermal speed sqrt(2kT/m), 0.1 eV | 1098 | m/s | C |  |
| N9-13h | Mass ratio O+/e | 2.917e+04 | — | C |  |

## §9c Negatively grounded array

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-14 | Fraction ve/(v+ve), Te 0.2 eV | 0.9069 | — | C | HDBK-4006A rule 0.90 ✓ |
| N9-14b | Fraction, Te 0.1 eV | 0.8732 | — | C |  |
| N9-14c | Fraction, Te 0.3 eV | 0.9226 | — | C |  |
| N9-15 | Structure potential, numeric, ratio 0, 33.6 V | -30.65 | V | C | Closed form next row; differ 0.59 % |
| N9-16 | Structure potential, closed form, 33.6 V | -30.47 | V | C |  |
| N9-16b | Closed vs numeric difference | 0.5883 | % | C |  |
| N9-17 | Structure potential, closed form, 24.0 V | -21.76 | V | C |  |
| N9-18 | Sweep ratio 0.3 | -29.71 | V | C | Monotonic towards body float ✓ |
| N9-18b | Sweep ratio 1 | -27.52 | V | C |  |
| N9-18c | Sweep ratio 3 | -21.26 | V | C |  |
| N9-18d | Sweep ratio 10 | -1.261 | V | C |  |
| N9-18e | Sweep ratio 100 | -0.7219 | V | C | → body float −0.70 V limit ✓ |
| N9-19 | Max string voltage for −75 V | 82.7 | V | C | 75/0.907 |
| N9-20 | Margin factor vs −75 V at 33.6 V | 2.461 | — | C |  |
| N9-20b | Exposed interconnect area (assumed) | 2.190e-03 | m² | A | 0.5 % of 0.438 m² |

## §9d Auroral exposure

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-23 | Auroral crossings per day (60–75° inv. lat.) | 56 | — | C | Upper bound 4/orbit = 61 ✓ |
| N9-24 | Crossings mostly in umbra | 6 | — | C | August; seasonal |
| N9-25 | Auroral minutes in umbra per day | 47 | min | C |  |
| N9-26 | Time fraction auroral zone | 0.2087 | — | C |  |
| N9-27 | Time fraction polar cap | 0.1226 | — | C |  |
| N9-28 | Time fraction ≥60° | 0.3312 | — | C | = sum of two rows above ✓ |
| N9-29 | Mean crossing duration | 5.366 | min | C |  |
| N9-30 | Longest crossing | 15 | min | C |  |

## §9e Grounding limits (R < 2e9/A, NASA-HDBK-4002B Eq. 11)

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-31 | +X Z-93 area | 223.3 | cm² | C |  |
| N9-31b | +X Z-93 R_max | 8.957e+06 | Ω | C | 2e9/223 ✓ |
| N9-31c | Wing back R_max | 1.399e+06 | Ω | C |  |
| N9-31d | Wing cells R_max | 1.665e+06 | Ω | C |  |
| N9-31e | −Z baffle R_max | 5.900e+07 | Ω | C |  |
| N9-32 | Area where 1e7 Ω rule equals Eq. 11 | 200 | cm² | C |  |

## §9f Internal charging (AE-8 via IRBEM, ESTAR)

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-33 | ESTAR CSDA range at 1 MeV (reproduced) | 0.5546 | g/cm² | C | Table value 0.5546 exactly ✓ |
| N9-34 | Penetration energy, 2.5 mm Al | 1.18 | MeV | C | Between ESTAR 1.0 and 1.25 MeV ✓ |
| N9-35 | J orbit average, 2.5 mm, AE-8 MAX | 7.282e-05 | pA/cm² | C | AE-8 MIN lower ✓ |
| N9-36 | J peak, 2.5 mm | 2.482e-03 | pA/cm² | C |  |
| N9-37 | J worst 10-h, 2.5 mm | 9.122e-05 | pA/cm² | C | ≥ orbit average ✓ |
| N9-38 | Fluence worst 10 h, 2.5 mm | 2.050e+07 | cm⁻² | C |  |
| N9-39 | J orbit average AE-8 MIN, 2.5 mm | 3.871e-05 | pA/cm² | C |  |
| N9-40 | Time fraction flux>0 behind 2.5 mm | 0.2594 | — | C |  |
| N9-41 | J orbit average 0.5 mm | 6.180e-04 | pA/cm² | C | Monotonic in thickness ✓ |
| N9-41b | J peak 0.5 mm | 0.01646 | pA/cm² | C |  |
| N9-41c | J orbit average 1.0 / 1.5 mm | 2.603e-04 | pA/cm² | C | 1.5 mm: 1.52e-4 |
| N9-41d | J orbit average 1.5 mm | 1.521e-04 | pA/cm² | C |  |
| N9-42 | J orbit average 3.3 mm (130 mil) | 4.273e-05 | pA/cm² | C |  |
| N9-43 | J orbit average 5 mm | 1.350e-05 | pA/cm² | C |  |
| N9-44 | Guideline / mean, 2.5 mm | 1373 | — | C |  |
| N9-44b | Guideline / worst 10 h | 1096 | — | C |  |
| N9-44c | Guideline / peak | 40.3 | — | C |  |
| N9-44d | Fluence criterion / worst 10 h | 975.8 | — | C |  |
| N9-44e | AE-8 MAX >1.50 MeV orbit avg (this script) | 1067 | cm⁻² s⁻¹ | C | Ch. 3 run next row ✓ |
| N9-44f | AE-8 MAX >1.5 MeV orbit avg (Ch. 3 script) | 1068 | cm⁻² s⁻¹ | C | independent sampling |
| N9-45 | τ = ε0 εr ρ, ρ=1e16 Ω cm | 44.27 | min | C | 1e12: 0.27 s; 1e14: 27 s |
| N9-45b | τ, ρ=1e18 Ω cm | 73.78 | h | C |  |
| N9-45c | 0.1 pA/cm² as electron flux | 6.242e+05 | cm⁻² s⁻¹ | C |  |

## Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P9.1a | Debye night | 23.51 | mm | C |  |
| P9.1b | Debye day | 3.325 | mm | C |  |
| P9.2a | Fraction, 0.15 eV, 7.6 km/s | 0.895 | — | C |  |
| P9.2b | Structure potential 28.8 V | -25.78 | V | C |  |
| P9.3 | H+ sphere potential | -0.7516 | V | C |  |
| P9.4 | Auroral minutes per orbit | 19.72 | min | C |  |
| P9.5 | Thickness for 0.01 pA/cm² peak | 0.8278 | mm | C |  |
| P9.6a | R_max 100 cm² | 2.000e+07 | Ω | C |  |
| P9.6b | R_max 1 cm² | 2.000e+09 | Ω | C |  |
| P9.7 | τ, 1e15 Ω cm, εr 3.5 | 309.9 | s | C |  |
| P9.8 | V_max at Te 0.3 eV | 81.29 | V | C |  |
| P9.9 | E_pen 1.5 mm | 0.7767 | MeV | C |  |

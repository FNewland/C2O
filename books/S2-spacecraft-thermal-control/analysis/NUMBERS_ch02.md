# S2 number log — Chapter 2 (The orbital thermal environment)

Drafting pass 1, 2026-12-01. Scripts (run in this order; all < 5 s): `ch02_orbit_flux.py` (also the volume's flux module),
`ch02_solar_spectrum.py`, `ch02_eclipse_models.py` (needs `sgp4`), `ch02_environment_cases.py` (reads the other JSONs).
Inputs from `sim/configs/eosat1/` (orbit.yaml TLE, 513 km, R 6371 km; tcs.yaml surfaces; eps.yaml loss stack;
simulation.yaml nominal environment 1361 / 0.30 / 237) and from the open sources named.

## Solar flux and spectrum (`ch02_solar_spectrum.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Perihelion / aphelion flux (S0 1361, e 0.0167) | 1407.6 / 1316.7 W/m² | [Calc] S0/(1∓e)² | c2o_core Sun distance, 2027: 1407.7 (4 Jan) / 1316.6 (6 Jul); mean 1361.2 |
| Swing | 6.68 % (+3.43 / −3.26 %) | [Calc] | — |
| Same with S0 = 1367 | 1413.8 / 1322.5 W/m² | [Calc] | rounds to configured hot/cold 1414 / 1322 → S2-DR-03 |
| ΔS 1367 vs 1361 at perihelion; ΔT Sun-normal plate α/ε 0.817 | 6.2 W/m²; 0.42 K | [Calc] (`ch02_environment_cases.py` derived) | ΔT ≈ T/4 · ΔS/S = 374/4 × 0.0044 = 0.41 K |
| 5772 K fraction below 0.3 / 0.4 / 0.7 / 2.5 / 4 µm | 3.17 / 12.18 / 48.81 / 96.56 / 99.02 % | [Calc] numerical Planck integral | ∫M_λ = σT⁴ to 4 digits (6.2939e7) |
| 290 K fraction above 4 µm; below 2.5 µm | 99.85 %; 3.4e-6 | [Calc] | — |
| Wien peaks | 0.502 µm (5772 K), 9.99 µm (290 K) | [Calc] | — |
| Blackbody flux at 1 AU, σT⁴(R⊙/AU)² | 1361.2 W/m² | [Calc] IAU 2015 B3 constants | equals S0 = 1361 (IAU B3) |

## β and eclipse (`ch02_eclipse_models.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| SGP4 secular node rate | 0.98552 °/day | [Calc] sgp4 `nodedot` | SSO rate 0.98565 °/day (orbit.yaml comment) |
| β range (analytic) | −31.21 … −20.76° | [Calc] c2o_core Sun + SGP4 node rate | SGP4-propagated orbit normal −31.20 … −20.79°; NUMBER_LOG −31.2…−20.8 |
| Dates of \|β\| min / max | 2026-11-22 / 2027-07-30 | [Calc] | — |
| LTAN at epoch | 10.08 h | [Calc] c2o_core mean Sun | NUMBERS H1 10.02 h (true Sun); NUMBER_LOG 10:01 |
| β* cyl / umbra / penumbra (513 km) | 67.74 / 67.47 / 68.01° | [Calc] | β* = asin(R/r) |
| f cylindrical β 0, 20.8, 31.2 | 0.3763, 0.3672 (34.70 min), 0.3540 (33.45 min) | [Calc] closed form | brute force 200 000 pts: 0.37634, 0.36720, 0.35397; β=0 limit β*/π = 0.3763 |
| f umbra β 0, 20.8, 31.2 | 0.3749, 0.3656 (34.54), 0.3522 (33.28 min) | [Calc] | — |
| f umbra+penumbra | 0.3778, 0.3688 (34.85), 0.3558 (33.61 min) | [Calc] | — |
| Penumbra crossing | 9.1 s (20.8°), 10.1 s (31.2°) | [Calc] (f_pen − f_umb)/2 · P | — |
| SGP4 umbra fraction range | 0.3532 … 0.3673 | [Calc] finite-disc shadow, 2 s steps | — |
| SGP4 any-shadow range | 0.3567 … 0.3705 | [Calc] | — |
| SGP4 light-weighted dark fraction | 0.3552 … 0.3688 (33.56 … 34.85 min) | [Calc] | NUMBER_LOG 0.351…0.372: residuals −0.0042 / +0.0032 inside its 30 s sampling resolution 0.0053 |
| SGP4 height above 6371 km sphere | 492.2 / 502.2 / 509.1 km (min/mean/max) | [Calc] | configured 513 km is geodetic WGS-84 (D3 owns) |
| Eclipse change over the year | 1.29 min | [Calc] | — |
| Dawn-dusk problem (LTAN 18:00, 513 km, 97.39°) | β 59.2 … 90.0°; eclipses for δ > 14.87°; season 2027-05-01 … 2027-08-12 (104 days); longest 22.2 min | [Calc] β = asin(sin(i+δ)) | threshold δ = 180° − β* − i analytically = 14.87° |

## Face fluxes (`ch02_orbit_flux.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Body total, β −31.2 / −20.8 | 62.65 / 61.94 W | [Calc] 3600-point orbit average | equals pass-0 H3 to 0.01 W |
| Face nets, peaks, components | Table 2.3 of the chapter | [Calc] | +Z sun closed form 6.381 / 6.974 W = numeric; −Y closed form 12.950 / 8.695 vs 12.946 / 8.699 W |
| Body peak / eclipse | 95.8 / 17.2 W (β −31.2) | [Calc] | eclipse value = Σ εqF A (IR only) |
| K BOL | 291.2 W/m² | [Calc] eps.yaml loss stack | eps.yaml comment 292 |
| Circular speed at 513 km (R 6371) | 7.61 km/s | [Calc] √(μ/r) | — |

## Environments (`ch02_environment_cases.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| TM Table 4.2.3-3 (high incl.) | transcribed | page image of NASA/TM-2001-211221 p. 17 checked 2026-12-01 | TFAWS-2023 slide reprint agrees for albedo and combined columns; its min/max OLR columns differ (noted in text) |
| ⟨C⟩ at \|β\| 20.8 / 31.2 | 0.0508 / 0.0612 | [Calc] linear interpolation of TM Table 4.2.1-1 | table nodes returned exactly |
| SZA correction at 60° / 90° | 0.081 / 0.314 | [Calc] TM §4.2.1 polynomial | 90° value consistent with ⟨C⟩(90°) 0.31 |
| TOA factor at 513 km | 0.9913 | [Calc] TM §3.4.1 formula | TM quotes 0.9911 at 300 km; tends to 1 with altitude |
| (1−a)S/4 | 238.2 W/m² | [Calc] | configured OLR 237 |
| Node time constants at 283 K | Table 2.1 (81 s … 2467 s; body 7086 s) | [Calc] C/(ΣG + 4σεAT³ + Σ4σ(εA)T³) | OBC 484 s vs H5 481 s (288 K, conduction + rad) |
| Governing pairs and Q (Table 2.4) | hot 90 min combined 0.321/244, Q 65.14 W; cold 90 min min-OLR 0.311/193, Q 57.51 W; hot 896 s max-OLR 0.261/294; cold 896 s min-OLR 0.381/148 | [Calc] | — |
| Single node, configured vs TM 90 min (Table 2.5) | +23.7 vs +22.3 °C; −11.2 vs −11.9 °C | [Calc] | configured rows = NUMBERS H4 |
| Differences | 1.39 K hot, 0.75 K cold | [Calc] | — |
| Annual coupled body Q (nominal a/OLR) | max 63.94 W 2027-01-17 (β −25.9, S 1406); min 61.15 W 2027-07-06 (β −30.5, S 1317) | [Calc] 5-day steps | decoupled stack 64.21 / 60.48 W bounds them |
| Coupling effect | 0.28 W → 0.19 K (slope 0.70 K/W); 0.67 W → 0.64 K (slope 0.95 K/W) | [Calc] T/(4(Q+P)) | NUMBERS H4 slope 0.8 K/W nominal |
| Problem 2.7 albedos | 0.281, 0.431, 0.551; τ 300 s ratios 2.34 (128 s) vs 2.99 (896 s) | [Calc] | — |

Assumptions: [ASSUMPTION: sub-satellite cosine albedo model with the TM orbit-average correction added]; [ASSUMPTION:
TM high-inclination statistics (ERBE 1984–1987) still representative; CERES check left as an exercise].

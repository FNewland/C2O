# NUMBERS — Chapter 4 (Solar particle events and galactic cosmic rays)

Scripts: `analysis/ch04_cutoff_transmission.py` (output `ch04_cutoff_transmission.out.json`) and
`analysis/ch04_let_spectra.py` (`ch04_let_spectra.out.json`), run 2026-12-01. Inputs: orbit.yaml TLE (SGP4,
7 d at 60 s); IRBEM Lm; ECSS-E-ST-10-04C Rev.1 (PDF from ecss.nl, MD5 1e96f645a5e7806ca4b2c978ac2b38f2): eq. B-1,
B-10 to B-15, Tables B-8, B-9, B-10, B-11, I-4; SPENVIS solar-proton background page (JPL-type parameters, King
1972 spectrum, ESP worst event, rigidity formula, confidence levels); Corti et al. (2016) LIS Table 1 and φ values;
NIST PSTAR (Al, Si) and ASTAR (Si) tables cached in `analysis/data/nist/`.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Størmer M/4 = B₀R_Ec/4, 2026 / 1955 dipole | 14.19 / 14.86 | GV | C | PLAN.md quotes 14.9 GV, matching the 1955 value ✓; ECSS uses 16 (fit to observed cutoffs) |
| Vertical cutoff baseline | 16/L² | GV | A (ECSS eq. B-14) | — |
| Earth-shadow angle; visible fraction | 68.1°; 0.686 | deg; — | C | (1 + cos ρ)/2 (hand) ✓ |
| Track cutoff max / median | 16.96 / 3.48 | GV | C | 16/L² with L_min 0.97 → 17 ✓ |
| Time with Pc < 0.5 / < 1 GV | 26.4 / 33.2 | % | C | Pc < 1 ⇔ L > 4 → 33.2 % ✓ |
| Time L > 5 (Stassinopoulos & King) | 28.6 | % | C | — |
| Pc and proton energy at L = 4 / 5 / 10 | 1.0 GV, 433 MeV / 0.64 GV, 197 MeV / 0.16 GV, 13.5 MeV | — | C | rigidity formula inverted (hand) ✓ |
| Rigidity of 10 / 100 MeV proton | 0.137 / 0.445 | GV | C | SPENVIS formula ✓ |
| 51.6° orbit at 513 km: min Pc; energy; time Pc < 1 GV | 0.446 GV; 100.5 MeV; 3.7 % | — | C | — |
| Transmission EOSAT-1 at 10 / 30 / 100 / 1000 MeV | 0.159 / 0.198 / 0.253 / 0.393 | — | C | T → 1 above max Pc (17 GV) ✓ |
| Transmission 51.6° at 10 / 30 / 100 / 1000 MeV | 0 / 0 / 0.00015 / 0.093 | — | C | — |
| Storm (eq. B-15) transmission at 10 / 30 / 100 MeV | 0.210 / 0.254 / 0.303 | — | C | ΔPc/Pc at 1 GV 0.38, at 10 GV 0.017 (hand) ✓ |
| ECSS Cycle 25 max year; active period | 2024.5; 2022.0–2029.0 | yr | C | observed 2024.79 (Ch. 1) |
| Active years: 2-yr phase / 3-yr design life (observed peak) | 2.0 / 2.36 (2.65) | yr | C | ch06_orbit_spectra.py: 2.0 / 2.36 ✓ |
| ESP benchmark vs Table I-4 (8 entries), max error | 0.30 | % | C | Table I-4 ✓ |
| ESP 2 yr > 10 MeV at 50 / 90 / 95 / 97 / 99 % | 7.07e9 / 4.11e10 / 6.78e10 / 9.38e10 / 1.73e11 | cm⁻² | C | Table I-4 2 yr: 7.07e9 / 4.11e10 / 6.78e10 / — / 1.73e11 ✓ |
| ESP 2 yr 95 % > 1 / 30 / 50 / 100 / 200 / 300 MeV | 4.06e11 / 1.57e10 / 6.49e9 / 1.53e9 / 2.91e8 / 9.87e7 | cm⁻² | C | Table I-4: >1 4.06e11, >30 1.57e10, >100 1.53e9 ✓ |
| ESP 2 yr 50 % / 90 % at > 30, 50, 100 MeV | 9.11e8, 3.00e8, 5.58e7 / 8.36e9, 3.29e9, 7.34e8 | cm⁻² | C | Table I-4 ✓ (where tabulated) |
| ESP 3 yr (2.36 active) 95 % > 10 / 30 / 50 / 100 MeV | 7.88e10 / 1.86e10 / 7.73e9 / 1.83e9 | cm⁻² | C | between Table I-4 2- and 3-yr values ✓ |
| Transmitted 2 yr 95 % > 10 / 30 / 50 / 100 MeV | 8.64e9 / 2.40e9 / 1.09e9 / 2.87e8 | cm⁻² | C | limiting case T = 1, no shadow: ratio 1.000002 ✓ |
| Effective transmission > 10 / > 100 MeV (incl. shadow) | 0.127 / 0.188 | — | C | 0.159 × 0.686 = 0.109 at exactly 10 MeV; spectrum-weighted higher ✓ |
| Transmitted 2 yr 95 %, storm eq. B-15 / −1 GV / C = 14.19 | 1.11e10 (+28.7 %) / 1.64e10 (+90.0 %) / 9.06e9 (+4.9 %) | cm⁻² | C | — |
| Transmitted to 51.6° orbit, 2 yr 95 % (> 10 to > 100 MeV) | 8.25e6 | cm⁻² | C | ratio to EOSAT-1 ≈ 1050 |
| Transmitted 2 yr 90 % > 10 MeV | 5.19e9 | cm⁻² | C | — |
| Transmitted 3 yr 95 % > 10 / 30 / 50 / 100 MeV | 1.01e10 / 2.85e9 / 1.29e9 / 3.43e8 | cm⁻² | C | — |
| JPL-type MC 2 yr 95 % > 10 / > 30 MeV (200 000 trials, seed 20261201) | 1.15e11 / 4.00e10 | cm⁻² | C | 400 000 trials, other seed: ratios 0.997 / 1.007 ✓ |
| JPL/ESP ratio 2 yr 95 % > 10 / > 30 | 1.69 / 2.55 | — | C | model-to-model spread |
| Largest-event approximation, 95 % > 10 MeV | 9.37e10 (82 % of MC) | cm⁻² | C | second route ✓ |
| King (1972 AL event) > 10 / > 30 MeV | 1.68e10 / 7.9e9 | cm⁻² | C | SPENVIS formula (hand: 7.9e9·e^{20/26.5}) ✓ |
| King AL transmitted > 10 / trapped p > 10 per year | 2.30e9 / 7.92e8 (ratio 2.9) | cm⁻² | C | — |
| ESP worst single event > 30 MeV | 1.32e10 | cm⁻² | A (SPENVIS) | — |
| CREME-96 worst-day (Table B-11) > 10 MeV protons | 13 617 | pfu | C | S4 level (10⁴ pfu) ✓ |
| S3 event (10³ pfu): omni outside; orbit-avg transmitted; polar; 51.6° | 12 566; 1562; 8625; 0.83 | cm⁻² s⁻¹ | C | polar = omni × 0.686 ✓ |
| Shielding: proton energy to cross 2.5 mm Al (CSDA) | 21.9 | MeV | C | PSTAR range interpolation ✓ |
| Transmitted 2 yr fluence above 21.9 MeV: 90 % / 95 % | 2.00e9 / 3.64e9 | cm⁻² | C | — |
| Al thickness for 95 % = 90 % behind 2.5 mm; added mass on 0.284 m² | 1.48 g/cm² = 5.47 mm; 2.28 kg | — | C | 19 % of 12.0 kg dry mass |
| GCR p > 10 MeV outside: φ = 0 / 282.7 / 600 MV | 15.6 / 5.01 / 2.67 | cm⁻² s⁻¹ | C | ECSS cl. 9.1.2.3 "a few particles cm⁻² s⁻¹" ✓; φ = 0 equals LIS exactly ✓ |
| GCR orbit-avg transmitted at EOSAT-1: 282.7 / 600 MV | 1.48 / 0.875 | cm⁻² s⁻¹ | C | — |
| GCR 51.6° transmitted: 282.7 / 600 MV | 0.615 / 0.446 | cm⁻² s⁻¹ | C | — |
| GCR effective transmission 282.7 / 600 MV | 0.296 / 0.328 | — | C | — |
| GCR modulation ratio 282.7/600 MV; spectral peak | 1.88; 249 / 434 MeV | — | C | — |
| GCR 2-yr fluence > 10 MeV outside / transmitted (282.7 MV) / transmitted (600 MV) | 3.16e8 / 9.36e7 / 5.52e7 | cm⁻² | C | — |
| LET per pC/µm in Si | 96.5 | MeV cm²/mg | C | [ASSUMPTION: 3.6 eV per pair; ρ_Si 2.329 g/cm³] |
| Proton LET in Si: max (E) / 10 / 100 MeV / 1 GeV / min (E) | 0.549 (55 keV) / 0.0346 / 0.00584 / 0.00180 / 0.00166 (2.5 GeV) | MeV cm²/mg | C (PSTAR) | — |
| Alpha LET max in Si | 1.42 (0.5 MeV) | MeV cm²/mg | C (ASTAR) | — |
| ASTAR/PSTAR at same speed, 10 / 100 MeV/u | 3.999 / 3.997 | — | C | Z² = 4 ✓ |
| Fe LET by Z²: 10 / 100 / 1000 MeV/u; minimum | 23.3 / 3.93 / 1.22; 1.12 | MeV cm²/mg | C | — |
| Fe Barkas Z_eff at 1 / 10 MeV/u; LET; peak | 12.6 / 22.7; 27.5 / 17.8; 28.05 at 1.38 MeV/u | —; MeV cm²/mg | C | [ASSUMPTION: Barkas formula]; Fe peak ≈ 28 consistent with order of published values |
| O peak LET (Barkas) | 6.83 | MeV cm²/mg | C | — |
| Charge per µm: p max / p 10 MeV / α max / Fe 10 MeV/u (Z², Z_eff) | 5.69 / 0.358 / 14.7 / 241, 184 | fC/µm | C | — |
| Worst-day ion LET flux behind 1 g/cm² Al, orbit avg: > 1 / 10 / 20 MeV cm²/mg | 6.60e-2 / 2.74e-4 / 3.19e-5 | cm⁻² s⁻¹ | C | 6 species only (H, He, C, N, O, Fe) |
| Worst-day, polar | 2.48e-1 / 8.22e-4 / 9.58e-5 | cm⁻² s⁻¹ | C | polar ≥ orbit avg ✓ |
| Worst 5 min, orbit avg / polar (> 1, 10, 20) | 2.45e-1, 9.89e-4, 1.15e-4 / 9.19e-1, 2.96e-3, 3.45e-4 | cm⁻² s⁻¹ | C | — |
| Worst day > 10 MeV cm²/mg per day: orbit avg / polar | 23.7 / 71.0 | cm⁻² d⁻¹ | C | — |
| Maximum LET in ion set (Fe Bragg peak) | 28.0 | MeV cm²/mg | C | equals Fe Z_eff peak ✓ |

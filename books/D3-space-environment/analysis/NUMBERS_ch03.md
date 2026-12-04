# NUMBERS — Chapter 3 (Trapped radiation belts and the SAA)

Script: `analysis/ch03_trapped_spectra.py` (output `ch03_trapped_spectra.out.json`), run 2026-12-01. Inputs: orbit.yaml
TLE, SGP4 7 days at 60 s (10 080 points), WGS-84 geodetic; AP-8 MIN/MAX and AE-8 MAX/MIN through IRBEM
(SpacePy 0.7.0) `fly_in_nasa_aeap1` (field models of ECSS-E-ST-10-04 Table 9-1); orbit longitudes translated
0.3°/yr × (2026.64 − 1960) = 19.99° east (ECSS 9.2.1.1e); durations 2 yr (prop.yaml) and 3 yr (eps.yaml);
year = 365.25 d. SAA attribution box 60° S–10° N, 110° W–40° E [ASSUMPTION: attribution box only].

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| AP-8 MIN orbit-average flux > 1 / 10 / 30 / 50 / 100 / 200 / 300 MeV | 106.4 / 25.09 / 18.37 / 15.02 / 8.69 / 2.80 / 0.953 | cm⁻² s⁻¹ | C | `analysis/ch06_orbit_spectra.py` (independent implementation, same method): 106.449 / 25.093 / 18.371 / 15.022 / 8.695 / 2.796 / 0.953 ✓ |
| AP-8 MIN fluence > 1 / 10 / 30 / 50 / 100 / 200 MeV, 2 yr | 6.72e9 / 1.58e9 / 1.16e9 / 9.48e8 / 5.49e8 / 1.76e8 | cm⁻² | C | flux × 6.312e7 s (hand) ✓ |
| AP-8 MIN fluence > 1 / 10 / 30 / 50 / 100 / 200 MeV, 3 yr | 1.01e10 / 2.38e9 / 1.74e9 / 1.42e9 / 8.23e8 / 2.65e8 | cm⁻² | C | ch06 3-yr p > 10: 2.376e9 ✓ |
| AE-8 MAX orbit-average flux > 0.1 / 0.5 / 1 / 2 / 3 / 5 MeV | 83 509 / 7953 / 2465 / 461 / 81.5 / 0.87 | cm⁻² s⁻¹ | C | ch06: 83 508.8 / 7952.7 / 2465.1 / 461.3 / 81.5 / 0.9 ✓ |
| AE-8 MAX fluence > 0.1 / 0.5 / 1 / 2 / 3 / 5 MeV, 2 yr | 5.27e12 / 5.02e11 / 1.56e11 / 2.91e10 / 5.14e9 / 5.47e7 | cm⁻² | C | — |
| AE-8 MAX fluence, same thresholds, 3 yr | 7.91e12 / 7.53e11 / 2.33e11 / 4.37e10 / 7.72e9 / 8.21e7 | cm⁻² | C | ch06 3-yr e > 1: 2.334e11 ✓ |
| Ratio flux > 100 / > 10 MeV; > 200 / > 10 MeV | 0.35; 0.11 | — | C | — |
| AP-8 MAX > 10 MeV; ratio MAX/MIN | 15.75; 0.628 | cm⁻² s⁻¹; — | C | MAX < MIN at low altitude (ECSS Annex I.1.3.1) ✓ |
| AE-8 MIN > 1 MeV; ratio MAX/MIN | 1339.5; 1.840 | cm⁻² s⁻¹; — | C | MAX > MIN ✓ |
| Method A0 (no SAA translation) / A, p > 10 and e > 1 | 0.982; 0.999 | — | C | SSO samples all longitudes ✓ |
| Method B (IGRF-2025 B, L) / A, p > 10 and e > 1 | 3.15; 1.28 | — | C | weakened field → lower B/B₀ → higher flux (expected sign) ✓ |
| Flux-weighted SAA centroid, p > 10: A / A0 / B | 33.0° S 51.0° W / 32.9° S 30.9° W / 31.9° S 38.7° W | — | C | A − A0 ≈ translation 20.0° (20.1°) ✓ |
| Time in SAA box | 16.3 | % | C | — |
| SAA-box share of fluence: p > 10 / p > 1 / p > 30 / p > 100 | 99.998 / 98.7 / 100.0 / 100.0 | % | C | plan expectation > 90 % ✓ |
| SAA-box / outside share, e > 1 MeV | 21.5 / 78.5 | % | C | — |
| Time p > 10 MeV flux > 0 (and > 1 cm⁻² s⁻¹) | 6.8 | % | C | — |
| SAA passes per day with p > 10 flux > 1 | 10.3 | d⁻¹ | C | Ch. 2: 12 passes/day through \|B\| < 23 µT ✓ consistent |
| Peak p > 10 / e > 1 on track | 2442 / 81 864 | cm⁻² s⁻¹ | C | ch06: 2442.3 / 81 864 ✓ |
| Time e > 1 flux > 10³; outside SAA box | 16.0; 13.4 | % | C | — |
| Troll: passes in 7 d; touching e > 1 > 10³; visible time above 10³ | 77; 70 (91 %); 49.7 % | — | C | station mask 5° (orbit.yaml) |
| O'Higgins | 56; 56; 56.3 % | — | C | — |
| Svalbard | 89; 62; 17.9 % | — | C | — |
| Circular 97.39°: p > 10 at 400 / 513 / 600 / 800 km | 9.76 / 27.83 / 52.43 / 160.6 | cm⁻² s⁻¹ | C | circular 513 / TLE = 1.11 (higher mean geodetic altitude) ✓ |
| Circular 97.39°: e > 1 at 400 / 513 / 600 / 800 km | 1790 / 2606 / 3366 / 5531 | cm⁻² s⁻¹ | C | — |
| Circular 2-yr p > 10 fluence 400 / 513 / 800 km | 6.16e8 / 1.76e9 / 1.01e10 | cm⁻² | C | — |
| Circular 513 km: p > 10 at 0 / 15 / 30 / 45 / 51.6 / 60 / 75° | 0 / 7.90 / 47.1 / 55.0 / 44.0 / 34.6 / 28.8 | cm⁻² s⁻¹ | C | equatorial orbit misses SAA (limiting case) ✓ |
| Circular 513 km: e > 1 at 30 / 45 / 51.6 / 60 / 75° | 93 / 487 / 1514 / 2736 / 3246 | cm⁻² s⁻¹ | C | — |
| Check: batch vs SpacePy single point (method B max point) | 3706.8 = 3706.8 | cm⁻² s⁻¹ | C | implementation ✓ |
| Check: date independence (1970 vs 2026 input) | 0.0 | cm⁻² s⁻¹ | C | Table 9-1 fields fixed ✓ |
| Check: ∫ DIFF 10–30 MeV vs INT difference | 6.77 vs 6.74 (0.4 %) | cm⁻² s⁻¹ | C | trapezoid error ✓ |
| Problem 3.1: drifts of 10 MeV p (L = 1.2) in 11 min | 3.1 | — | C | 660 s / 211.6 s |
| Problem 3.5: twice 2-yr p > 10 fluence | 3.17e9 | cm⁻² | C | — |
| Problem 3.8: mean of 400 and 513 km fluxes; ratio to 513 km | 18.8; 0.68 | cm⁻² s⁻¹; — | E (crude average) | — |
| Model uncertainty AP-8; AE-8 | factor 2; factor 2 (up to 4.5 near L = 3) | — | A (ECSS Annex I.1.3.2) | — |

Open benchmark: SPENVIS run for the same TLE (plan, Appendix C, ±10 %) not yet made (account needed).

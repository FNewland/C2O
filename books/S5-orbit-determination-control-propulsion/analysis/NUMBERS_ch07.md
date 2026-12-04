# S5 Chapter 7 — numbers

Run 2026-12-01, `python3 -I`. Force model `ch07_odlib.py`: two-body + J2–J4 (WGS-84), drag with co-rotating
exponential atmosphere, ρ 6.45e-13 at 505.8 km mean WGS-84 geodetic altitude, H 63.8 km, B 77.9 × 1/k.
Truth for GPS cases: SGP4 of orbit.yaml TLE (simulator orbit). Noise: simulator GPS model (5 m × PDOP, PDOP 1.2+N(0,0.3)).

| Quantity | Value | Unit | Label | Script (item) | Independent check |
|---|---|---|---|---|---|
| Acceleration vs gradient of J2–J4 potential | ≤ 5.0e-9 | m/s² | C | ch07_problems.py T | – |
| STM variational vs finite-difference, 1 h | 4.38e-9 (relative) | – | C | ch07_batch_gps.py B6 | – |
| 6 h batch: fixes, iterations, post-fit RMS xyz, normalised RMS | 2701, 3, 6.71/7.57/7.28 m, 1.202 | – | C | B1 | – |
| Formal 1σ RIC epoch (3D) | 0.08/0.34/0.15 (0.38) | m | C | B2 | – |
| Actual error RIC epoch (3D) | −6.82/1.71/−0.51 (7.04) | m | C | B2 | ratio 18.5; B7 WGS-72 constants 5.26 m, nRMS 1.106 |
| Formal / actual 3D at arc end | 0.39 / 5.80 | m | C | B2 | – |
| Formal velocity 1σ RIC epoch | 0.36/0.08/0.17 | mm/s | C | B2 | – |
| Drag scale k (6 h) | 0.032 ± 0.008 (B 2465) | – | C | B3 | ch08_bstar.py ratio 25.8 |
| Prediction +24 h actual RIC vs formal | −8.0/−28.7/−9.9 vs 0.4/28.6/0.1 | m | C | B8 | overlap-type test |
| Prediction +72 h actual in-track vs formal | −195.0 vs 220.6 | m | C | B8 | – |
| Actual velocity error RIC at arc end | −3.32/13.31/−0.89 | mm/s | C | B8 | – |
| With 3 m Gauss–Markov [A]: nRMS, actual 3D, k | 1.282, 8.38 m, 0.106 ± 0.008 | – | C | B4 | – |
| 2 h / 12 h arcs: formal 3D epoch, actual 3D, k | 0.75 / 0.27 m; 8.22 / 7.16 m; 0.454±0.163 / 0.038±0.001 | – | C | B5 | – |
| EKF NEES bounds, M = 25 | 4.72–7.43 | – | C | ch07_ekf_gps.py K2 | scipy chi2 |
| EKF σ_a 5e-7/5e-6/8e-6/1.5e-5/5e-5: mean NEES | 1472.37/9.09/5.04/3.50/3.16 | – | C | K2 | truth A: numerical with drag |
| fraction inside bounds | 0/0/0.73/0/0 | – | C | K2 | – |
| mean NIS | 4.60/3.00/2.99/2.98/2.97 | – | C | K3 | expected 3 |
| position RMS per axis | 4.11/0.61/0.53/0.54/0.71 | m | C | K2 | – |
| along-track RMS | 6.60/0.68/0.62/0.64/0.69 | m | C | K2 | lag rule 8.13 / 0.81 / – / – / 0.08 m (K5) |
| Unmodelled drag a_u | 2.39e-7 | m/s² | C | K5 | baseline H3 2.39e-7 |
| K1 single run σ_a 5e-7: formal / actual RMS RIC | 0.16/0.43/0.22 vs 2.69/6.88/0.21 | m | C | K1 | – |
| SGP4 truth σ_a 5e-7 / 5e-5: NEES | 182270 / 304 | – | C | K4 | – |
| SGP4 truth σ_a 5e-5: actual vs formal RIC | 2.99/3.89/0.72 vs 0.88/0.77/0.72 | m | C | K4 | – |
| Covariance analysis, stations 1–5: passes/day; ranges; consider 3D end; along +24 h; with density (B 77.9 / 21.3) | see Table 7.3 (13.0…51.5; 606…2297; 10.9…3.9 m; 76.8…42.5 m; 542…538 m / 1964…1963 m) | – | C | ch07_covariance.py V1–V2 | density terms from ch05 E2 |
| Range-only 1 day: ranges; formal 3D; consider RIC (3D); k | 2297; 1.2 m; 3.3/1.8/1.1 (3.9) m; 1.304 ± 0.007 | – | C | ch07_range_only.py R1–R2 | truth k 1.3 |
| MC RMS RIC (3D), 5 runs | 4.1/1.1/1.3 (4.5) | m | C | R3 | consider 3.9 m |
| +24 h consider along-track; actual (run 1) | 42.5 / 27.3 | m | C | R4 | – |
| Range-only 3 days: ranges; formal; consider (3D); MC RMS (3D), 3 runs | 6742; 0.7 m; 2.1/1.8/1.0 (2.9) m; 2.6/2.4/1.0 (3.6) m | – | C | R1–R3 | – |
| Burn true Δv RIC; estimated; 1σ | 7.20/824.47/0 ; 6.93/824.47/0.39 ; 0.52/0.12/0.24 | mm/s | C | ch07_burn_calibration.py C1 | – |
| Scale factor; misalignment | 0.9700 ± 0.0001; 0.48 ± 0.04° | – | C | C2 | truth 0.97, 0.5° [A] |
| Δa vis-viva / Gauss / OD | 1481.0 / 1480.6 / 1481.0 | m | C | C3 | – |
| Along-track σ as fraction of burn | 0.015 | % | C | ch07_problems.py T | – |
| 13.3 mm/s / 850 mm/s | 1.6 | % | C | ch07_problems.py T | – |
| Problems P7.2–P7.9 | see chapter | – | C | ch07_problems.py | – |

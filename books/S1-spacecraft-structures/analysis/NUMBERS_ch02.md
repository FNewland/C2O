# S1 — Number log, Chapter 2 (Launch and deployer environments)

Script: `analysis/ch02_environments.py` (writes `analysis/out/ch02_environments.json`; console output in
`out/ch02_environments.txt`). Run 2026-12-01.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N2.1 | Axial QS limit force | 1216.0 | N | C, X (E-02) | 12.40 kg; 10 g (SPX-RPUG Table 4-1) | Dimensional; equals ch01 N1.11 |
| N2.2 | Lateral QS limit force | 2067.2 | N | C, X (E-02) | 17 g | Hand 12.4 × 17 × 9.80665 = 2067.2 (script field F_lat_check_hand_N) |
| N2.3 | Design yield loads (×1.65) axial / lateral | 2006 / 3411 | N | C | H6.2 | Product by hand |
| N2.4 | Lateral limit force / clamp force min / max | 1.44 / 0.47 | — | C | EXOPOD-NOVA §4.2.1, 1431–4365 N | Hand division |
| N2.5 | (reserved) | | | | | |
| N2.6 | SpaceX MPE segment slopes n (dB/oct) | 0.4425 (+1.33); 0; 5.1909 (+15.63); 0; −1.9954 (−6.01) | — | C | SPX-RPUG Table 4-6 breakpoints | n = log(W2/W1)/log(f2/f1); dB/oct = 3.0103 n |
| N2.7 | Segment areas | 0.3813; 9.7500; 2.1806; 3.7500; 14.9387 | g² | C | as N2.6 | Flat segments by hand (0.015 × 650; 0.03 × 125); 925–2000 Hz by n = −2 form 14.916 g² (0.155 % apart) |
| N2.8 | Total area; g_rms SpaceX MPE | 31.001; 5.568 | g²; g rms | C | as N2.6 | Numerical log-grid trapezoid (200 001 points) 5.568; published 5.57; equals H3.1 |
| N2.9 | g_rms with linear-coordinate trapezoid (error case) | 5.976 (+7.33 %) | g rms | C | as N2.6 | Overestimate expected on convex log-log segments |
| N2.10 | MPE + 3 dB | 7.874 | g rms | C | √2 × N2.8 | Equals H3.2 |
| N2.11 | GEVS workmanship | 6.789 | g rms | C | GEVS Table 2.4-4 | Published 6.8; D1 6.78; equals H3.3 |
| N2.12 | GEVS Table 2.4-3 qualification / acceptance; ratio | 14.125 / 9.988; 3.01 dB | g rms | C | GEVS Table 2.4-3 | Published 14.1 / 10.0; ratio of ASD = 2 exactly |
| N2.13 | EOSAT-1 protoflight envelope; workmanship governs between | 8.189 (8.19); 59.9–667.3 Hz | g rms; Hz | C, X (E-03) | max(2 × MPE, workmanship) on log grid | Bounds 7.87 < 8.19 < 10.40 (quadrature sum); equals H3.5 |
| N2.14 | ASD dB factors: 3 dB → 1.995; 6 dB → 3.981 on ASD | — | — | C | 10^(dB/10) | Definition |
| N2.15 | Sine crossover, 1.4 g axial, half-stroke 12.5 mm | 5.27 | Hz | C, A | E-04; [ASSUMPTION: 25 mm p-p stroke] | f_c = √(a/d)/2π; inverse-square scaling check |
| N2.16 | Displacement at 5 Hz, 1.4 g: peak / p-p | 13.91 / 27.82 | mm | C | a/(2πf)² | ×(1/400) gives N2.18 |
| N2.17 | Peak velocity at 5 Hz, 1.4 g | 0.437 | m/s | C | a/(2πf) | Dimensional |
| N2.18 | Displacement at 100 Hz, 1.4 g | 0.035 | mm | C | as N2.16 | 13.91/400 = 0.035 |
| N2.19 | Lateral 1.5 g crossover | 5.46 | Hz | C | as N2.15 | Scales as √a: 5.27 × √(1.5/1.4) = 5.46 |
| N2.20 | Problem 3: 1.5 g at 5 Hz p-p displacement; crossover with 25.4 mm stroke | 29.81; 5.42 | mm; Hz | C | | > 25.4 mm stroke |
| N2.21 | Signature survey 0.25 g at 5 Hz, peak displacement | 2.48 | mm | C | E-04 | Well inside a 12.5 mm half-stroke |
| N2.22 | SRS rising-segment slope | 1.5229 (9.17 dB/oct) | — | C, X (E-05) | 30 g at 100 Hz to 1000 g at 1000 Hz | log10(1000/30) = 1.5229 |
| N2.23 | Pseudo-velocity at 100 / 1000 / 10 000 Hz | 0.468 / 1.561 / 0.156 | m/s | C | V = A/(2πf) | Hand: 1000 × 9.80665/(2π × 1000) = 1.561 |
| N2.24 | SRS at 300 Hz (imager mode) | 159.9 | g | C | log-log interpolation | 30 × 3^1.5229 |
| N2.25 | Ratio SRS(300 Hz) / random 3σ (41.2 g, H5.3) | 3.88 | — | C | H5.3 | Hand division |
| N2.26 | Equivalent static force on imager, shock / random | 1724 / 444 | N | C | 1.10 kg | 444 equals H5.4 |
| N2.27 | SDOF relative displacement at 100 Hz, 30 g | 0.745 | mm | C | A/(2πf)² | Dimensional |
| N2.28 | (finding S1-DR-02 inputs: N2.24–N2.26) | | | | | |
| N2.29 | Problem 2: ASD at 2000 Hz; exact; linear; error | 0.00502; 5.443; 5.667; +4.1 % | g²/Hz; g rms | C | −6 dB/oct from 0.02 at 1000 Hz | Flat part alone √(0.02 × 980) = 4.43 g rms < 5.443 |
| N2.30 | Problem 5: p_rms at 139.3 dB | 184.5 | Pa | C | p_ref 20 µPa | 20e-6 × 10^(139.3/20) |
| N2.31 | Problem 7: MPE / +3 dB / envelope; change vs 8.19 | 8.90 / 12.59 / 12.59; +53.7 % | g rms | C | 0.04 g²/Hz flat 20–2000 Hz | √(0.04 × 1980) = 8.90 |
| N2.32 | Problem 8: separation velocity | 0.980 | m/s | C, A | [ASSUMPTION: 7.0 J, 85 % transfer] | √(2 × 0.85 × 7.0/12.40) |

# NUMBERS_ch09 — Random vibration, sine and shock response

Every computed number in `chapters/09_random_sine_shock.md`. Run on 2026-12-01 with Python 3.13, NumPy 2.x, SciPy 1.18.
Rerun (from `analysis/`): `python3 ch09_psd.py; python3 ch09_random_response.py; python3 ch09_fatigue.py;
python3 ch09_sine.py; python3 ch09_srs.py; python3 ch09_problems.py`. Outputs in `analysis/out/ch09_*.json`.
Labels as NUMBERS.md: C calculated, A assumed, X extension.

## Spectra (ch09_psd.py; reproduces NUMBERS H3)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.0a | SpaceX MPE g_rms | 5.568 | g rms | C | RPUG Table 4-6 | = H3.1 |
| R9.0b | GEVS workmanship g_rms | 6.789 | g rms | C | GEVS Table 2.4-4 | = H3.3 |
| R9.0c | Protoflight envelope g_rms (numeric) | 8.189 | g rms | C, X (E-03) | max(2 MPE, WM) | = H3.5 (8.19) |

## WE 9.1 and peak statistics (ch09_random_response.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.1 | Envelope ASD at 300 Hz | 0.0400 | g²/Hz | C | E-03 | = H3.6 |
| R9.2 | Imager response, Miles | 13.73 | g rms | C | 300 Hz, Q 10 [A, E-12, E-13] | Exact integral R9.3 |
| R9.3 | Imager response, exact SDOF integral 20–2000 Hz | 13.74 | g rms | C | 20 001-point log grid | Miles −0.08 %; = H5.2 |
| R9.4 | 3σ response; interface force | 41.2; 444 | g; N | C | 1.10 kg (`tcs.yaml`) | = H5.3, H5.4; dimensional |
| R9.5 | Force with E-14 mass 1.26 kg | 509 | N | C | E-14 | 444 × 1.26/1.10 = 508.6 |
| R9.6 | Response to MPE only; 3σ | 8.41; 25.2 | g rms; g | C | RPUG MPE 0.015 g²/Hz at 300 Hz | Miles by hand √(π/2·300·10·0.015) = 8.41 |
| R9.7 | Envelope/MPE response ratio | 1.63 | — | C | R9.2/R9.6 | √(0.0400/0.015) = 1.633 |
| R9.8 | Sensitivity table (Table 9.1): 150 Hz Q10 9.71/9.67 g, 29.1 g, 314 N; 150 Q25 15.35/15.31, 46.0, 497; 300 Q25 21.71/21.69, 65.1, 703; 600 Q10 (ASD 0.0334) 17.73/18.23, 53.2, 574; 600 Q25 28.03/28.33, 84.1, 907 | see row | g rms, g, N | C | as WE 9.1 | √(f Q) scaling on plateau: 9.69 × √2 = 13.70; 13.72 × √2.5 = 21.69 |
| R9.9 | Bracket allocation 384.7 Hz (Ch. 6/8): Miles/exact, 3σ, force | 15.54/15.56; 46.6; 503 | g rms; g; N | C | ASD 0.0400 | Agrees with Ch. 13 quoting 15.5 g rms, 46.6 g, 503 N |
| R9.10 | Rice ν0+ of imager response | 300.0 | Hz | C | Response moments | ≈ f_n for narrow-band response |
| R9.11 | Peaks in 60 s at 300 Hz: ν0T; expected max; > 3σ; > 4σ | 18 000; 4.56σ; 200; 6.0 | — | C | Rayleigh, Davenport | e^{−4.5} = 1.11 %, e^{−8} = 0.034 % |
| R9.12 | Miles error on MPE, 100–1500 Hz: max / min | +8.9 % at 804 Hz / −7.3 % at 700 Hz | % | C | Q 10 | |error| > 10 % only 20–21.9 Hz and at 2000 Hz (band edges) |
| R9.12b | Plateau rule coefficient √(π/2·0.04·10); 100/200/400 Hz | 0.793; 7.93/11.21/15.85 | g rms | C | Q 10, 0.04 g²/Hz | Miles by hand |

## WE 9.2 stowed wing panel (ch09_random_response.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.13 | Flexural rigidity D | 6.94 | N·m | C | FR-4 1.6 mm, 20 GPa, ν 0.13 [A, E-06] | = H4.4 |
| R9.14 | First mode, 12 rigid points (k 1e8 N/m), Ritz degree 14 | 127.96 | Hz | C | 3×4 grid, 10 mm inset (Ch. 6) | Ch. 6 separate implementation 127.97 Hz; degree 12: 128.05 Hz |
| R9.15 | First mode, 4 corner points | 13.98 | Hz | C | E-06 | Ch. 6 13.98 Hz (S1-DR-22) |
| R9.16 | Effective mass mode 1 | 0.062 (11.6 %) | kg | C | panel 0.535 kg | — |
| R9.17 | Mass-dominant mode; effective mass | 189.5; 0.364 (67.9 %) | Hz; kg | C | | Sum of 60 modes 87.7 % (rest at stiff supports / high modes) |
| R9.18 | Highest retained mode | 1563 | Hz | C | 60 modes | Above 2000 Hz/1.3 not needed; degree-12 basis gives same force within 0.2 % |
| R9.19 | Largest support force rms; 3σ | 9.62; 28.9 | N | C | envelope, Q 10 (rerun 2026-12-03, GEVS plateau fix) | Direct full-space solution (structural damping 2ζ): 9.63 N |
| R9.20 | Same at Q 25 | 15.2; 45.7 | N | C | | √2.5 scaling of resonant part: 9.62 × 1.58 = 15.2 |
| R9.21 | Same with snubber 1e6 N/m [A]; first mode | 9.74; 127.5 | N; Hz | C | | — |
| R9.22 | Same, MPE input | 5.91 | N rms | C | | — |
| R9.23 | Base reaction (sum of supports) rms; 3σ | 39.7; 119.0 | N | C | | Bound: whole panel in one mode at 189.5 Hz: 10.91 g rms → 57.2 N rms (upper bound) |
| R9.24 | Average per point | 3.30 | N rms | C | 39.7/12 | Arithmetic |
| R9.25 | Hinge-side row (4 points) rms | 7.88 | N | C | | — |
| R9.26 | Panel centre acceleration | 18.5 | g rms | C | | Same order as Miles at 189.5 Hz (10.9 g) times mode-shape amplification |
| R9.27 | Location of largest force | x = 104.5 mm, y = 224.7 mm (centre column, interior row) | mm | C | | — |

## WE 9.3 fatigue (ch09_fatigue.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.28 | Inputs | Φ 0.2; S–N N = 1e6 (100 MPa/S)^5; 4 × M2.5 (3.39 mm²); two panels; life factor 4 | — | A | Ch. 7 S1-X7-02 for bolt size | — |
| R9.29 | Hinge load rms (PF test / MPE) | 15.76 / 9.73 | N | C | 2 × hinge row R9.25 | 2 × 7.88 = 15.76 |
| R9.30 | Bolt stress rms (PF / MPE) | 0.232 / 0.144 | MPa | C | | 0.2 × 15.76/(4 × 3.39) = 0.232 |
| R9.31 | ν0+ (PF / MPE) | 221 / 231 | Hz | C | | Between panel modes 128 and 190 Hz and above |
| R9.32 | Cycles: PF 60 s / acceptance 60 s / flight 120 s | 13 280 / 13 862 / 27 725 | — | C, A (durations) | | ν0 T |
| R9.33 | Damage PF, Rayleigh / three-band | 1.69e-14 / 1.79e-14 | — | C | | Two methods within 6 % |
| R9.34 | Total damage, Rayleigh / three-band; × 4 | 2.17e-14 / 2.29e-14; 8.7e-14 | — | C | | — |
| R9.35 | Allowable PF rms stress for factored D = 1; factor over actual | 95.2; 410 | MPa; — | C | | Closed-form inversion |
| R9.36 | Gapped joint (Φ = 1) stress; factor | 1.16; 82 | MPa; — | C | | 15.76/(4 × 3.39) = 1.16 |

## Sine (ch09_sine.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.37 | Imager survey 0.25 g, 2 oct/min, 300 Hz Q10: peak/steady; cycles in half-power band; η | 1.0002; 1300; 0.0077 | — | C | E-04 | Steady 0.25 × 10.05 = 2.51 g |
| R9.38 | 100 Hz Q10, 1.75 g, 4 oct/min: steady; peak/steady; cycles; η | 17.59 g; 0.9997; 217; 0.046 | — | C | 1.25 × 1.4 g (ECSS Table 6-6 logic) | 1.75 × 10.05 = 17.59 |
| R9.39 | 100 Hz Q25: steady; ratio; cycles; η | 43.8 g; 0.987; 87; 0.289 | — | C | | 1.75 × 25.02 |
| R9.40 | 80 Hz Q25, 1 g, 4 oct/min: ratio; cycles; t_hp; η | 0.982; 69; 0.87 s; 0.361 | — | C | | η = Q² R ln2/f_n by hand: 625 × 0.0667 × 0.693/80 = 0.361 |
| R9.41 | Imager at 100 Hz sine: |H|; response to 1.5 g / 1.4 g | 1.125; 1.69 / 1.57 | —; g | C | r = 1/3, ζ 0.05 | 1/(1 − 1/9) = 1.125 |

## Shock (ch09_srs.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.42 | Half-sine 100 g, 1 ms, undamped SRS at 50 Hz; closed form; asymptote; Q10 | 19.953; 19.953; 20.0; 18.58 | g | C | | Closed-form residual spectrum |
| R9.43 | Half-sine undamped SRS at 1000 Hz | 173.2 (1.73 A) | g | C | | Primary-response regime |
| R9.44 | Synthetic shock vs E-05 SRS at 41 frequencies | −2.4 / +3.4 | dB | C | 25 wavelets, 20 iterations | — |
| R9.45 | Synthetic record peak acceleration; peak velocity; residual velocity | 517 g; 0.76 m/s; 6e-7 m/s | — | C | | Wavelets have zero net velocity |
| R9.46 | Damped-sine first attempt: residual velocity; max deviation | 1.20 m/s; +7.5 dB | — | C | | Explains low-frequency overshoot |
| R9.47 | Pseudo-velocity of E-05 SRS at 100 / 1000 Hz | 0.47 / 1.56 | m/s | C | 30 g, 1000 g | A g0/(2π f) by hand |

## Problems (ch09_problems.py)

| # | Answer | Check |
|---|---|---|
| P9.1 | Miles 13.73; infinite band 13.80; band-limited 13.77 g rms | Closed form √((π/2) f Q P (1+4ζ²)) = 13.798 and numeric to 60 kHz 13.798 |
| P9.2 | See R9.12 | — |
| P9.3 | 21.71 g rms; 65.1 g; 191.6 N | Miles by hand |
| P9.4 | D 2.89e-3 (Rayleigh), 3.05e-3 (three-band); life 20 800 s; 1.2 % used with factor 4 | Two methods |
| P9.5 | 0.87 s, 69 cycles, η 0.361, ratio 0.982 | = R9.40 |
| P9.6 | 19.95 g; 20.0 g; 18.58 g | = R9.42 |
| P9.7 | PV 1.56 m/s | = R9.47 |
| P9.8 | 190.9, 375.3 Hz; m_eff 1.053 + 0.447 = 1.500 kg; 15.62 g rms both routes | Effective-mass sum = free mass; modal = direct to 1e-15 |

# S8 — Numbers, Chapter 14 (RF verification)

Scripts run 2026-12-01: `ch14_test_uncertainty.py`, `ch14_chamber_size.py`, `ch14_problems.py` (outputs `.json`/`.out`). The Monte Carlo uses numpy's default generator with seed 42. Labels: C calculated, A assumed.

## Assumptions

| ID | Assumption | Value | Basis |
|---|---|---|---|
| A14-1 | Sensitivity chain: generator −19.9 dBm, cable 2.0 dB, two 30 dB pads, step 43 dB | — | test design |
| A14-2 | Calibration uncertainties: power meter ±0.15 dB (k=2), pads ±0.20 dB (k=2), step attenuator ±0.30 dB (rect.), cable ±0.05 dB (rect.), repeatability 0.05 dB | — | typical laboratory certificates; replace with actual certificates |
| A14-3 | Receiver input VSWR 1.5, pad output VSWR 1.1 | — | typical; replace with measured return loss |
| A14-4 | EIRP budget contributors (Problem 14.1) | as in chapter | typical gain-substitution set-up |
| A14-5 | Far-field test rule $r = \max(2D^2/\lambda, 10\lambda, 10D)$ | — | Chapter 8 rule (ch08_far_field.py) |
| A14-6 | Chamber clearance 1 m behind source and behind positioner | — | layout rule |
| A14-7 | Stowed/mock-up minimum gain −8 dBi (Problem 14.5); facility exposure figure 10 W/m² (Problem 14.6) | — | problem data |

## Results

| Quantity | Value | Unit | Label | Script | Independent check |
|---|---|---|---|---|---|
| Chain level at receiver | −124.9 | dBm | C | ch14_test_uncertainty | arithmetic −19.9 − 2 − 60 − 43 |
| Mismatch limit | ±0.082 | dB | C | ch14_test_uncertainty | 20log(1 + 0.200 × 0.0476) |
| Combined standard uncertainty (sensitivity) | 0.229 | dB | C | ch14_test_uncertainty | RSS by hand of Table 14.3 |
| Expanded uncertainty (k = 2) | ±0.46 | dB | C | ch14_test_uncertainty | — |
| Guard-banded test level for RF-08 (−120 dBm) | −120.5 | dBm | C | ch14_test_uncertainty | S − U |
| Guard-banded level for E5 design value | −125.3 | dBm | C | ch14_test_uncertainty | S − U |
| E5 design sensitivity margin on RF-08 | 4.9 | dB | C | ch14_test_uncertainty | −120 − (−124.86) |
| Bits for BER 10⁻⁶ at 90 %, k = 0 / 1 / 3 | 2.30 / 3.89 / 6.68 × 10⁶ | bit | C | ch14_test_uncertainty | k = 0 closed form −ln(0.1)/p = 2 302 585 |
| Time at 4 kbit/s, k = 0 / 1 / 3 | 576 / 972 / 1670 | s | C | ch14_test_uncertainty | bits / rate |
| Bits for 10⁻⁶ at 95 %, k = 0 | 3.00 × 10⁶ | bit | C | ch14_test_uncertainty | −ln(0.05)/p |
| EIRP measurement uncertainty, k = 1 / k = 2 | 0.28 / 0.55 | dB | C | ch14_test_uncertainty | RSS |
| TCXO ±2 ppm at 2025 / 2200 MHz | ±4.05 / ±4.40 | kHz | C | ch14_test_uncertainty | f × 2e-6 |
| Acquisition spare after Doppler and TCXO | 8.55 | kHz | C | ch14_test_uncertainty | 60 − 47.4 − 4.05 |
| BPSK MC errors at 2/4/6/8 dB (2e6 bits) | 74 851 / 24 791 / 4 860 / 398 | — | C | ch14_test_uncertainty | theory 3.75e-2, 1.25e-2, 2.39e-3, 1.91e-4; ratios 0.998, 0.992, 1.017, 1.042 within Poisson 1/√k |
| Far-field distance: patch / patch on face / whole 6U (S-band) | 1.36 / 2.47 / 4.42 | m | C | ch14_chamber_size | agrees with ch08_far_field.json to 1 mm |
| Far-field distance: UHF dipole / dipole on 6U | 6.85 / 6.85 | m | C | ch14_chamber_size | same |
| 2D²/λ: patch / face / 6U / dipole / dipole+6U | 0.049 / 0.896 / 2.862 / 0.337 / 0.569 | m | C | ch14_chamber_size | — |
| Phase error at 2D²/λ (exact) | 20.8–22.5 | deg | C | ch14_chamber_size | π/8 = 22.5° first order |
| Chamber inside length, S-band 6U / UHF | 6.4 / 8.9 | m | C | ch14_chamber_size | r + 2 m |
| Attenuation 33.0 dBm port to 9 m dish LNA level, 5° / zenith | 119.1 / 106.8 | dB | C | ch14_problems | from ch15_ops_dataset LNA levels |
| Coded symbol rates SAFE / LOW / HIGH | 2304 / 36 856 / 73 713 | sym/s | C | ch14_problems | NUMBERS S1 |

## Problem answers (ch14_problems.py)

14.1: 0.28 dB; ±0.55 dB. 14.2: 6.85 m (10λ), 2D²/λ 0.57 m, 10D 4.42 m, chamber 8.9 m. 14.3: 4.05 kHz; 8.55 kHz. 14.4: 2.30 × 10⁶ bits, 576 s; 3.89 × 10⁶ bits, 972 s. 14.5: 15.0 dB. 14.6: 0.32 W/m²; 0.18 m. 14.7: 119.1 / 106.8 dB; 2304 / 36 856 / 73 713 sym/s. 14.8: 7.7 × 10⁻⁴; 6.79 dB; 0.21 dB.

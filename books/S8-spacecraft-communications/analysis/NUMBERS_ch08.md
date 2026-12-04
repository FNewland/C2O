# S8 Chapter 8 — Numbers

Every computed number in `chapters/08_antenna_fundamentals.md`. Scripts run 2026-12-01; outputs in `.out` / `.json`.

## Directivity and aperture — `ch08_directivity.py`

Inputs: closed-form patterns; E2 (q = 1.23, −10 dBi floor); E1 patch 45.2 × 35.8 mm; `ttc.yaml` 2200.0 MHz, beacon 437.5 MHz, `sc_gain_dbi` 3.0; `geometry.yaml` bus 0.100 × 0.226 m face.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Short dipole D | 1.5000 (1.76 dBi) | — | C | closed form 3/2 |
| Half-wave dipole D | 1.6409 (2.15 dBi) | — | C | 4/Cin(2π), Cin(2π) = 2.4377 |
| Half-wave Rr | 73.08 | Ω | C | textbook 73.1 Ω |
| Short dipole Rr at 0.1 λ | 7.90 | Ω | C | 80π²(0.1)² |
| Uniform hemisphere | 2.0000 (3.01 dBi) | — | C | 4π/2π |
| cos^q patch D0 | 4.46 (6.49 dBi) | — | C | 2(q+1); q = 0 → 3.01 dBi |
| With −10 dBi floor | 4.2476 (6.28 dBi) | — | C | numerical; floor carries power |
| Gain at 30 / 45 / 60 / 70 / 80 / 85° | 5.72 / 4.64 / 2.79 / 0.76 / −2.86 / −6.54 | dBi | C | N6 (2.8, −2.9) |
| Angle where gain = 3.0 dBi | 58.67 | deg | C | N6 58.6 |
| HPBW | 110.6 | deg | C | 2 acos(2^(−1/q)) |
| Kraus estimate | 3.37 (5.28 dBi) | — | C | underestimates broad beam |
| Fraction of forward hemisphere ≥ 3 dBi / of sphere | 0.480 / 0.240 | — | C | 1 − cos θ3 |
| Angle where gain = −23 dBi | 89.77 | deg | C | E2 note |
| λ at 2200 / 437.5 MHz | 0.1363 / 0.6852 | m | C | c/f |
| Ae 3 dBi S / 6.49 dBi S / 0 dBi UHF | 29.48 / 65.91 / 373.66 | cm² | C | λ²G/4π |
| Ae ratio UHF / S (3 dBi) | 12.67 | — | C | (437.5/2200)^−2 / 2 |
| Patch area / aperture ratio | 16.18 cm² / 4.07 | — | C | — |
| Face in wavelengths | 0.73 × 1.66 | λ | C | — |
| Half-wave − short directivity | 0.39 | dB | C | — |

## Polarisation, Faraday, VSWR — `ch08_polarisation_loss.py`

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Linear vs circular | 3.01 | dB | C | Jones-vector route 3.01 at arbitrary tilt |
| AR_sc 1 / 3 / 6 dB vs AR_gs 1 dB, worst | 0.057 / 0.225 / 0.637 | dB | C | Jones route identical |
| Same, best | 0.000 / 0.055 / 0.305 | dB | C | — |
| AR (both) for 0.3 dB worst | 2.30 | dB | C | — |
| AR_sc for 0.3 dB with AR_gs 1 dB | 3.64 | dB | C | — |
| Cross-pol isolation 1 dB / 1 dB, axes aligned | 18.8 | dB | C | orthogonal axes → ∞ |
| Faraday 10 TECU: 437.5 / 2025 / 2200 MHz | 35.3 / 1.6 / 1.4 | deg | C | 1/f² scaling (25.3×) |
| Faraday 100 TECU | 353.2 / 16.5 / 14.0 | deg | C | — |
| Linear–linear loss at 35.3° | 1.77 | dB | C | −10 log cos² |
| VSWR 1.2 / 1.5 / 1.73 / 2.0 / 3.0: ML | 0.036 / 0.177 / 0.322 / 0.512 / 1.249 | dB | C | RL 20.83 / 13.98 / 11.46 / 9.54 / 6.02 dB |
| VSWR for 0.3 dB | 1.70 | — | C | E4 note |
| Two VSWR 1.5 worst phase | 0.695 | dB | C | — |

## Far field — `ch08_far_field.py`

| Structure | D (m) | NF (m) | 2D²/λ (m) | Practical (m) | Phase error at 2D²/λ (deg) |
|---|---|---|---|---|---|
| Patch alone | 0.058 | 0.023 | 0.049 | 1.36 | 20.82 |
| Patch on face | 0.247 | 0.206 | 0.896 | 2.47 | 22.39 |
| Patch on 6U | 0.442 | 0.493 | 2.862 | 4.42 | 22.47 |
| UHF dipole | 0.340 | 0.148 | 0.337 | 6.85 | 21.23 |
| UHF dipole on 6U | 0.442 | 0.220 | 0.569 | 6.85 | 21.71 |

Check: phase error at 2D²/λ tends to 22.5° (λ/16) as R/D grows. Practical rule max(2D²/λ, 10λ, 10D) is [ASSUMPTION].

## Patch bandwidth — `ch08_patch_bandwidth.py`

Inputs: E1 (εr 3.55, h 1.524 mm, W 45.2 mm, L 35.8 mm); transmission-line model; feed matched at resonance.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| εeff / line Z0 | 3.351 / 6.18 Ω | — | C | N6 εeff 3.35 |
| Resonance | 2219.96 | MHz | C | 0.91 % above N6 design 2200 MHz |
| Edge resistance | 179.3 | Ω | C | typical 150–250 Ω |
| BW (VSWR ≤ 2) | 34.6 MHz, 1.56 % | — | C | thickness scaling below |
| VSWR / ML at 2025 MHz | 73.4 / 12.75 dB | — | C | S8-DR-80 |
| VSWR / ML at 2200 MHz | 2.23 / 0.68 dB | — | C | — |
| Span needed | 8.28 | % | C | 175 / 2112.5 |
| Uplink margin after ML | 26.9 | dB | C | 39.7 (N3) − 12.75 |
| BW at h 1.524 / 3.048 / 3.175 / 6.35 mm | 1.54 / 2.91 / 3.02 / 5.48 | % | C | ≈ linear in h (check) |

## Problems — `ch08_problems.py`

| Quantity | Value | Label |
|---|---|---|
| P1 D / dBi / gain at η 0.85 | 6.0 / 7.78 / 7.08 dBi | C |
| P2 Ae 6.5 dBi at 2.2 GHz | 66.0 cm² | C |
| P3 RL / ML at VSWR 2 | 9.54 / 0.51 dB | C |
| P4 worst / best | 0.225 / 0.055 dB | C |
| P5 Fraunhofer / practical | 5.04 / 5.04 m | C |
| P6 Kraus / q / cos^q | 10.59 dBi / 4.82 / 10.66 dBi | C |
| P7 obliquity / zenith / 5° rotation | 3.04 / 35.3° / 107.4° | C |
| P8 efficiency / loss | 97.3 % / 0.12 dB | C |

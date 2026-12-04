# S8 — Numbers, Chapter 15 (licensing and hand-over) and the appendices

Scripts run 2026-12-01: `ch15_pfd.py`, `ch15_ops_dataset.py`, `ch15_problems.py`, `a_units.py`, `b_datasheet.py`, `c_validation.py` (outputs `.json`/`.out`; `b_datasheet.py` writes `chapters/92_appendix_b_datasheet.md`). Labels: C calculated, A assumed, X extension.

## Assumptions

| ID | Assumption | Value | Basis |
|---|---|---|---|
| A15-1 | RR Table 21-4 (2200–2300 MHz, 4 kHz): −154 / −154 + 0.5(δ − 5) / −144 dB(W/m²) | — | ITU RR 2024, No. 21.16, as verified by L1 (ITU-RR-24) |
| A15-2 | Worst-4 kHz PSD = flat top of SRRC spectrum, P/Rs | — | conservative; same as L1 H3 |
| A15-3 | 9 m dish aperture efficiency | 0.55 | as NUMBERS N3 check |
| A15-4 | Stowed patch gain towards station (Problem 15.4) | −10 dBi | problem data |
| A15-5 | ES_SBAND minimum output 24 dBm | 24 dBm | ES_SBAND product page (24–33 dBm) |

## Results

| Quantity | Value | Unit | Label | Script | Independent check |
|---|---|---|---|---|---|
| Spreading loss 4πd², nadir / 5° | 125.19 / 137.48 | dB(m²) | C | ch15_pfd | d = 513.0 / 2110.8 km |
| PFD worst 4 kHz at nadir, 2.0 W: SAFE / LOW / HIGH | −119.2 / −128.8 / −131.8 | dB(W/m²) | C | ch15_pfd | hand: 6.0 − 125.19 (+ 10log(4000/Rs)) |
| PFD at 5°, 2.0 W: SAFE / LOW / HIGH | −131.5 / −141.1 / −144.1 | dB(W/m²) | C | ch15_pfd | — |
| PFD in 1 MHz at nadir (all rungs) | −119.2 | dB(W/m²) | C | ch15_pfd | all BW < 1 MHz |
| Worst excess over Table 21-4, 2.0 W: SAFE / LOW / HIGH (at nadir) | 24.8 / 15.2 / 12.2 | dB | C | ch15_pfd | L1 NUMBERS H3: 24.8 / 15.2 / 12.2, agrees to 0.03 dB |
| Excess at 5°: SAFE / LOW / HIGH | 22.5 / 12.9 / 9.9 | dB | C | ch15_pfd | — |
| Worst excess at 5.0 W: SAFE / LOW / HIGH | 28.8 / 19.2 / 16.1 | dB | C | ch15_pfd | +3.98 dB |
| Compliant RF power caps SAFE / LOW / HIGH | 6.6 / 60.8 / 121.6 mW (8.2 / 17.8 / 20.8 dBm) | — | C | ch15_pfd | L1 E-5: 6.6 / 60.4 / 120.5 mW (L1 rounded excess first) |
| Back-off below ES_SBAND 24 dBm minimum needed | 15.8 / 6.2 / 3.2 | dB | C | ch15_pfd | A15-5 |
| Margin left at Troll 5° after caps | 23.7 / 21.3 / 13.8 | dB | C | ch15_pfd | L1: worst 13.8 dB |
| Boresight EIRP at 2.0 W (E2 6.5 dBic) | 9.5 | dBW | C/X | ch15_pfd | 3.01 + 6.5 |
| Extra excess with boresight gain | 3.5 | dB | C | ch15_pfd | 6.5 − 3.0 |
| SAFE spread to HIGH Rs: PFD reduction | 12.7 | dB | C | ch15_pfd | −10log(4000/73 713) |
| UHF beacon PFD at nadir | −125.2 | dB(W/m²) | C | ch15_pfd | 0 dBW − 125.19 |
| Downlink margins Table 15.2 (5/10/30/90°) | see chapter | dB | C | ch15_ops_dataset | 5° = NUMBERS N2; 10° vs manual 05 §5.3 within 0.1 dB; `link_budget_ladder.py` run 2026-12-01 within 0.1 dB |
| RSSI (isotropic) at 5 / 10 / 30 / 90° | −129.8 / −128.0 / −122.7 / −117.5 | dBm | C | ch15_ops_dataset | O1 Table 10.5: −130 / — / −123 / −118 |
| AGC (RSSI + 60) at 5 / 90° | −69.8 / −57.5 | dB | C | ch15_ops_dataset | — |
| Elevation where AGC crosses −66 dB | 16.5 | deg | C | ch15_ops_dataset | bisection; RSSI −126 dBm |
| RSSI at zenith minus −105 dBm threshold | −12.5 | dB | C | ch15_ops_dataset | finding S8-DR-22 |
| 9 m dish gain at 2200 MHz | 43.7 | dBi | C/A | ch15_ops_dataset | N3: 43.0 dBi at 2025 MHz + 0.72 dB |
| LNA input level 5 / 10 / 30 / 90° | −86.0 / −84.3 / −78.9 / −73.8 | dBm | C | ch15_ops_dataset | — |
| COM-006 minus computed (Troll HIGH 5/30/90°; SAFE 5/90°; Iqaluit HIGH 5/30/90°) | +0.73 / +1.05 / +1.17; +0.75 / +1.10; +0.73 / +1.05 / +1.17 | dB | C | ch15_ops_dataset | finding S8-DR-23 |
| Stowed margins at Troll 5° (−10 dBi) | 35.6 / 23.5 / 13.0 | dB | C | ch15_ops_dataset | 13 dB below N2 |
| Image dump 4 MiB at HIGH | 262.1 | s | C | ch15_ops_dataset | ttc.yaml comment 262.1 s |

Problem answers (ch15_problems.py): 15.1 −125.2 dB(W/m²); 15.2 3K11 / 49K8 / 99K5; 15.3 −73.8 dBm, −148.7 dBm, never; 15.4 35.6 / 23.5 / 13.0 dB; 15.5 37.0 dB, +1.05 dB; 15.6 24.8 dB, 6.6 mW, 23.7 dB.

## Appendix A (a_units.py)

$10\log_{10}k$ = −228.60 dBW/(K·Hz); $kT_0$ = −203.98 dBW/Hz = −173.98 dBm/Hz; FSPL constants 32.448 (MHz, km), 92.448 (GHz, km), −147.552 (Hz, m); $E$(dBµV/m) = $S$(dBW/m²) + 145.76; dBm → dBµV (50 Ω) + 106.99; dBµA → dBµV (50 Ω) + 33.98; isotropic aperture at 2200 MHz −28.30 dB(m²); NF → $T_e$ and VSWR tables as printed (checked against closed forms in the script).

## Appendix C (c_validation.py)

All 21 cases PASS on 2026-12-01: dipole directivity 1.6409; radiation resistance 73.130 Ω by two routes; hemisphere 3.0103 dBi; cos^q angle 58.67°, boresight 6.493 dBi; phase error 22.47°; N2 against `link_budget_ladder.py` max 0.046 dB; BER at 9.6 dB 9.74 × 10⁻⁶; FSPL 165.785 dB; PFD excess 24.82 / 15.17 / 12.16 dB; zero-error bits 2.302585 × 10⁶; product counts 12 / 30 / 56; S3 hits 0; nearest harmonic 2187.5 MHz; triangle FFT 15.4796 mA.

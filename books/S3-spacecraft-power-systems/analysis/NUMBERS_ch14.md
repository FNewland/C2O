# S3 — Number log, chapter 14 (Verifying the power system)

Pass 1, 2026-12-01. Every computed number in `chapters/14_verification_test.md`. Rerun from `analysis/`:

    python3 ch14_iv_translation.py
    python3 ch14_acceptance.py --pcoe "<dir with B0005.mat ... B0044.mat>"
    python3 ch14_ditl_profile.py      # reads out/ch08_det_vs_mppt.json
    python3 ch14_problems.py          # reads out/ch14_acceptance.json

The NASA PCoE battery data set (SOURCES key PCoE-battery) was unpacked outside the repository (`/tmp/pcoe/all`,
all six zips of "5. Battery Data Set"); no data are copied into the repository. Logs in `out/ch14_*.log`.

## Assumptions in force (chapter 14)

- [ASSUMPTION] WE14.2 synthetic test: wing current factor 0.96 (mismatch 1 %, interconnects 1 %, coverglass 2 %);
  flasher 1300 W/m², spectral mismatch 1.010, 25.0 °C, 0.1 % electrical noise (seed 20261201).
- [ASSUMPTION] uncertainty budget of Table 14.2 (reference cell 1.0 %, mismatch 0.7 %, non-uniformity 1.0 %,
  temperature 1 K, electrical 0.2 %, repeatability 0.3 %; orbit temperature σ 10 K, conversion 1.0 %, harness 1.5 %,
  age 3.0 %).
- [ASSUMPTION] WE14.3: matching band = half the sizing margin, rounded down to ±1.5 %; impedance band ±10 %;
  self-discharge screen sized for a 50 µA leak over 14 days.
- [ASSUMPTION] WE14.4: the wing thermal-network temperature history applied to every SAS channel (body panels pending S2).

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N14.1 | True wing at AM0, 28 °C: Pmp / Isc / Voc | 42.02 / 0.9967 / 48.60 | W / A / V | C | ch14_iv_translation.py; 2 × 18 cells (ch05_cell_model) × 0.96 | Voc = 18 × 2.700 V |
| N14.2 | Measured Isc / Pmp (1300 W/m², 25 °C) | 0.9595 / 40.86 | A / W | C | synthetic | — |
| N14.3 | Translated Pmp / Vmp at AM0, 28 °C | 42.05 / 43.23 | W / V | C | translation equations of §14.2.3 | true 42.02 W: error +0.07 % |
| N14.4 | Error with no correction | −2.75 | % | C | — | ≈ 1300/1361 × 1.010 − 1 = −3.5 %, partly offset by temperature (+3 K) |
| N14.5 | Wing coefficients: dIsc/dT, dVoc/dT; Rs | +0.58 mA/K, −108 mV/K; 0.92 Ω | — | C | EXT-S3-09 × 18 cells, × 2 strings; fit Rs × 18/2 | dimensional |
| N14.6 | Predicted delivered wing power BOL / EOL (normal incidence) | 35.88 / 32.92 | W | C | × 0.926 × 0.97 × 0.95 (× 0.9175) | second route: ch05 N5.15 × 0.96 = 35.45 W (1.2 %: diode-model vs linear temperature translation) |
| N14.7 | Configuration wing BOL / EOL | 34.95 / 32.06 | W | C | 0.120 m² × K | H3.5/2 |
| N14.8 | Prediction / configuration; implied inherent factor | 1.027; 0.964 | — | C | on 0.1086 m² of cells | config 0.85 on 0.120 m² |
| N14.9 | Uncertainty: measurement / BOL / EOL | 1.63 / 3.25 / 4.42 | % | E | RSS of Table 14.2 | — |
| N14.10 | k = 2 bands: Pmp at AM0 / BOL / EOL | 40.68–43.42 / 33.55–38.21 / 30.01–35.83 | W | E | ± 2u | config EOL 32.06 W inside |
| N14.11 | Cell energy / capacity minimum | 12.04 Wh / 3.344 Ah | — | C | ch14_acceptance.py; 96.3 Wh / 8 / 3.6 V (N7.11) | 8 × 3.344 × 3.6 = 96.3 Wh |
| N14.12 | Capacity minimum fraction; to 2.95 V | 0.955; 2.962 Ah | — | C | of 3.5 Ah / 3.1 Ah (GS-cell) | — |
| N14.13 | Sizing margin; half; rounded band | 3.84 %; 1.92 %; 1.5 % | — | C | 100/96.3 − 1 | — |
| N14.14 | Weakest cell DoD factor; cycle-life change | 1.0152; −2.80 % | — | C | D1 fit exponent −1.88 | — |
| N14.15 | Eclipse current; impedance-spread heat / voltage | 0.795 A; 2.53 mW / 3.18 mV | — | C | 10 % of 40 mΩ | I²ΔR, IΔR |
| N14.16 | OCV slope at 50 % SoC; 50 µA × 14 d; ΔV | 11.63 mV/%; 0.48 %; 5.58 mV | — | C | anchored OCV (ch06) | — |
| N14.17 | PCoE cells (7): capacity to 2.7 V range; spread; R range | 1.687–2.035 Ah; 19.1 %; 99.7–224.8 mΩ | — | R/C | B0005–7, B0018, B0042–44 first records | B0005 recomputed 1.8565 Ah vs dataset 1.857 Ah |
| N14.18 | PCoE passing capacity limit; largest matched set | 1; 2 (B0005, B0007) | — | C | exhaustive subsets | — |
| N14.19 | DITL: SAS orbit average at terminals; after 0.97; closed form | 47.05; 45.64; 45.67 | W | C | ch14_ditl_profile.py | 0.07 % (10 s discretisation) |
| N14.20 | SAS peak total | 75.9 | W | C | — | — |
| N14.21 | Channel peaks (Table 14.4): wing string Pmax / Isc / Voc | 14.22 W / 0.389 A / 54.07 V | — | C | EOL, worst β | +X 14.22 W, 0.378 A, 44.52 V; −X 14.22 W, 0.322 A, 54.07 V; −Y 4.21 W, 0.230 A, 27.03 V; +Z 4.26 W, 0.414 A, 14.06 V; +Y dark |
| N14.22 | Wing channel Vmp at exit (−49.0 °C) / hot minimum | 49.64 / 37.90 | V | C | cell model EOL | — |
| N14.23 | DITL per orbit: net simple; sunlit surplus; deficit energy | +35.80; 48.72; 12.91 | Wh | C | vs 22.9 W | H6.1 35.9 Wh |
| N14.24 | DITL: cycles in 24 h; share of 3-year need | 15.24; 0.091 % | — | C | 86 400 / T; / 16 699 | — |
| P14.1 | Corrected Isc; error | 0.4902 A; 2.0 % | — | C | ch14_problems.py | — |
| P14.2 | u with 2 % non-uniformity; k = 2 | 2.38 %; 4.76 % | — | C | — | — |
| P14.3 | Fraction ≥ 3.344 Ah; within ±1.5 %; cells to screen | 0.99998; 0.789; 11 | — | C | normal, σ 1.2 % | — |
| P14.5 | Trip energy; staircase energy | 4.2 J; 0.30 Wh | — | C | 2.5 A × 33.4 V × 0.05 s | — |
| P14.6 | Deficit; hours 90 % → 45.8 % | 10.95 W; 4.04 h | — | C | N5.34 11.95 W | — |
| P14.7 | Sun-pointed BOL / EOL; peak EOL | 87.4 / 80.2; 80.8 | W | C | 0.300 m² × K; 88.1 × 0.9175 | COM-001 states about 74 W (DR-25) |
| P14.8 | ΔV 25→28 °C; 28→65 °C; relative; share of 0.91 V headroom | 10.8 mV; 133 mV; 0.36 %; 14.6 % | — | C | 18 × 0.2 mV/K | — |

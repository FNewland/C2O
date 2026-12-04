# NUMBERS — Chapter 1 (EPS requirements)

Script: `analysis/ch01_requirements.py` (imports `ch02_geometry.py`). Run 2026-12-01; full output in
`analysis/out/ch01_requirements.log` and `.json`. Labels: C calculated, E estimated, A assumed, R read from config.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Peak bus power (imaging pass, HIGH-rate TX) | 62.0 | W | C | OBC 6 + RX 1.5 + TX HIGH 11 + payload imaging 5.5 + cooler 15 + AOCS FINE 15 + battery heater 8 (eps.yaml, aocs.yaml, simulation.yaml) | Sum checked by hand; every term is a config value |
| Peak / orbit-average | 2.71 | — | C | 62.0 / 22.9 | — |
| Peak current at 24.0 V / 33.6 V | 2.58 / 1.85 | A | C | P/V | dimensional |
| Load energy per orbit | 36.1 | Wh | C | 22.9 W × 94.49 min | NUMBERS H6.1 arithmetic |
| Eclipse energy, longest eclipse | 13.3 | Wh | C | 22.9 W × 34.9 min | NUMBERS H5.1; O1 ≈ 13 Wh |
| Wing string cell area | 0.0543 | m² | C | 18 × 30.18 cm² (EXT-S3-02/03 [ASSUMPTION]) | — |
| ΔP, one wing string lost (EOL, worst β) | 8.0 | W | C | 267.2 × 0.0543 × cos 30.66° × (1 − 0.3576) | wing term 35.4 W × 0.0543/0.240 = 8.0 W (second route) |
| EOL generation, one string lost | 37.6 | W | C | 45.67 − 8.02 | — |
| EPS-R1 ratio (nominal) / EPS-R2 (imaging) | 1.64 / 1.42 | — | C | 37.65/22.9; /26.5 | — |
| eps_basic "string A" (half array) lost | 23.5 W, ratio 1.03 | W | C | −Y wing + −Y body + −X wake | not used in R1 (section, not string) |
| 3-year cycles | 16 699 | cycles | C | 15.24 × 365.25 × 3 | GomSpace 5500/yr × 3 = 16 500 |
| DoD limit / actual | 2.62 | — | C | 0.35 / 0.1334 | — |
| Cycle-life screen at 13.3 % DoD | 27 285 | cycles | E | D1 fit N = 618 DoD^−1.88 (Preger 2020) | NUMBERS H5.5 (27 300) |
| SAFE load (bottom up) | 14.6 | W | E | 6 + 1.5 + 4 (COARSE_SUN) + 5 × 0.499 + 0.64 | manual "~20 W" (stale, like F4) |
| One cell shorted, full charge | 29.4 | V | C | 7 × 4.2 | NUMBERS H7.2 |
| Headroom to UV flag | 1.0 | V | C | 29.4 − 28.4 | — |
| SoC at UV flag, 7-cell pack | 88.1 | % | C | (28.4 − 21.0)/(29.4 − 21.0), linear OCV | limiting case: 8 cells gives 45.8 % (H7.4) |
| LEOP tumbling generation vs unswitched load | 9.26 vs 7.5; ratio 1.23 | W | C | ch02 Cauchy result | see NUMBERS_ch02 |
| Margin, GSFC form, EOL worst β / longest eclipse | 49.9 / 52.0 | % | C | (G − L)/G | NUMBERS H6.3 (49.9 %) |
| Margin, ratio form | 99.4 / 108.3 | % | C | G/L − 1 | limiting case: both forms → 0 as G → L |
| Energy margin per orbit | 35.9 / 39.1 | Wh | C | (G − L) × T | simulator 35.0 / 37.9 Wh |
| 5 % margin thresholds | 24.05 (ratio), 24.11 (GSFC) | W | C | 1.05 L; L/0.95 | — |
| GSFC margin, imaging profile | 42.0 | % | C | (45.67 − 26.5)/45.67 | — |
| 10-min peak in eclipse | 10.3 Wh, 10.3 % DoD; 19.9 Wh, 19.9 % with nominal eclipse | — | C | 62 W × 10 min; 13.34 + (62 − 22.9)/6 | — |
| OC trip / line current (24.0–33.6 V) | obc 8.0–11.2; ttc_rx 4.8–6.7; ttc_tx 2.2–3.1; payload 10.9–15.3; fpa_cooler 1.6–2.2; htr_bat 1.5–2.1; htr_obc 1.8–2.5; aocs 1.28–1.79; prop 1.37–1.92 | — | C | trips eps_basic OC_THRESHOLDS; max line powers from config | manual claim "150 % of nominal": contradicted (finding F8) |
| OBC trip power at 28.8 V | 57.6 | W | C | 2.0 A × 28.8 V | — |
| 150 % OBC trip at 24 V | 0.375 | A | C | 1.5 × 6/24 | — |
| Jacklin (2019) Appendix A entries | 199 | — | C | keyword parser on `analysis/data/jacklin2019_appendixA.txt` | Jacklin's own summary percentages quoted separately |
| Entries mentioning power | 30 (15.1 %) | — | C | regex in script | manual skim: ~6 entries are consequential mentions (e.g. BIRD, MAST, SwissCube) |
| No contact / unknown | 89 | — | C | regex | — |
| Power share of entries with a stated failure | 27.3 | % | C | 30/110 | — |
| Jacklin summary: failed or partial 2000–2016 | 41.3 (24.2 total, 11 partial, 6.1 launch) | % | R | Jacklin 2019 summary | sums: 24.2 + 11.0 + 6.1 = 41.3 |

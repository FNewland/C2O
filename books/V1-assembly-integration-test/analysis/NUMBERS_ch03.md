# V1 Chapter 3 — number log

Script: `analysis/ch03_test_levels.py` (run 2026-12-01). Reproduces NUMBERS H1–H4 of `00_baseline_check.py` exactly.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C3.1 | GEVS workmanship; generalised qual; generalised acc; SpaceX MPE | 6.79; 14.12; 9.99; 5.57 | grms | GEVS Tables 2.4-4, 2.4-3; SPX-RPUG Table 4-6 | published 6.8, 14.1, 10.0, 5.57 | calculated (benchmarks) |
| C3.2 | MPE + 3 dB | 7.87 | grms | C3.1 × √2 | lower bound of envelope | calculated |
| C3.3 | EOSAT-1 protoflight envelope (V1-X03) | 8.19 | grms | max(2 × MPE, workmanship), 200 001-pt grid | bounds [7.87, 10.40]; break-point table closed form 8.189 | calculated |
| C3.4 | Band where workmanship governs | 59.9–667 | Hz | crossings | 0.04 > 0.03 plateau check | calculated |
| C3.5 | Mean-square share of workmanship band | 35 | % | envelope integral | – | calculated |
| C3.6 | Envelope break points (Table 3.4) | 20/0.02, 50/0.03, 59.9/0.03, 80/0.04, 500/0.04, 667/0.03, 700/0.03, 800/0.06, 925/0.06, 2000/0.0129 | Hz / g²/Hz | parents' break points + crossings | closed-form grms 8.189 = numerical | calculated |
| C3.7 | D1 teaching level; envelope/D1 | 9.60; 0.853 (−1.38 dB in grms) | grms | workmanship × √2 | D1 quotes 9.6 | calculated |
| C3.8 | 3σ input | 24.6 | g | 3 × C3.3 | Gaussian bound | calculated |
| C3.9 | Qual/acc ratio; 10^(3/20); √2 | 1.4142; 1.4125; 1.4142 | – | C3.1 | identity | calculated |
| C3.10 | GEVS acceptance segment mean-squares (P3.1) | 1.25 + 60.0 + 38.5 = 99.75 | g² | GEVS Table 2.4-3 | √99.75 = 9.99 | calculated |
| C3.11 | P3.3: flat 7.0 grms MPE; +3 dB; envelope | 0.02475 g²/Hz; 9.90; 9.90 grms | – | 7²/1980 | 0.0495 > 0.04 everywhere | calculated |
| C3.12 | P95/50 example: k(95/50), k(95/90), s, mean log | 1.938; 5.311; 0.1281; −1.8662 | – | synthetic 0.010/0.014/0.018 g²/Hz `[ASSUMPTION: synthetic data]` | n = 10 000 gives k → 1.645 | calculated |
| C3.13 | Geometric mean; P95 (k = z); P95/50; P95/90 | 0.0136; 0.0221; 0.0241; 0.0652 | g²/Hz | C3.12 | P95/50 ÷ max observed = 1.34; P95/90 ÷ P95/50 = 2.70 | calculated |
| C3.14 | Damage ratio env 1 min / LSP 2 min, b = 4, 6, 8 | 0.58, 0.63, 0.68 (LSP/env 1.71, 1.58, 1.46) | – | t·G^b `[ASSUMPTION: b illustrative]` | b → 0 gives 0.5 (time ratio) | calculated |
| C3.15 | SpaceX PF damage / env, b = 4, 6, 8 | 0.214, 0.099, 0.046 | – | (5.57/8.19)^b | – | calculated |
| C3.16 | Minutes at MPE equivalent to 1 min at +3 dB, b = 4, 6, 8 | 4, 8, 16 | min | 2^(b/2) | – | calculated |
| C3.17 | Sine sweep 5–100 Hz: octaves; at 4 and 2 oct/min | 4.322; 1.08; 2.16 | oct; min | log2(20) | NUMBERS H2.1 | calculated |
| C3.18 | PF sine lateral/axial; disp at 5 Hz; crossover for 12.7 mm | 1.875/1.750 g; 18.6/17.4 mm; 6.06/5.85 Hz | – | SPX-RPUG Table 4-2 × 1.25 | v/ω route (NUMBERS H2.2) | calculated |
| C3.19 | Quasi-static on 12.378 kg: limit; ×1.25 | 1.21/2.06 kN; 1.52/2.58 kN (12.5/21.25 g) | kN | series baseline 10/17 g | F = m n g0 | calculated |
| C3.20 | TVAC battery: acceptance; PF; margins to rating | 0.0…+27.0; −5.0…+32.0 °C; −5.0 / +13.0 K | °C, K | V1-X06 predicted | GEVS ±10 = ECSS 5 + 5 | calculated |
| C3.21 | TVAC OBC: acceptance; PF; margins to rating; to MCS red | −17.6…+38.0; −22.6…+43.0 °C; +2.4/+22.0 K; −2.6/+27.0 K | °C, K | V1-X06; `mcs/limits.yaml`; OBC allowable −25…+65 °C (S2 X1; review 2026-12-03, was +85 °C assumed) | as above | calculated |
| C3.22 | If simulator ranges are "calculated" (+10 K uncertainty): PF ranges (V1-DR-04) | battery −15…+42 °C; OBC −32.6…+53.0 °C (7.6 K below −25 °C rating) | °C | ECSS-E-ST-31 uncertainty ≥ 10 K | – | calculated |
| C3.23 | TVAC span; cycle; 4-cycle campaign | 65.6 K; 12.19 h; 104.7 h = 4.4 d | – | NUMBERS H4.6–H4.8 assumptions | reproduces H4 | calculated |
| C3.24 | Model trade scores PFM / EM+PFM / QM+FM | 3.00 / 4.10 / 3.45 | – | Table 3.2 `[ASSUMPTION: scores and weights]` | hand weighted sum | calculated |
| C3.25 | Trade sensitivity: one-at-a-time ×0.5/×1.5/×2 flips; random weights wins (n = 10 000, seed 20261201); cost share for PFM-only to win | none; 580 / 6685 / 2735; 64 % | – | Dirichlet(1) | analytic: PFM-only minus EM+PFM = w_cost − (3 × 0.25 + 3 × 0.20) = w_cost − 1.35 with the other weights fixed (sum 0.75); break-even share 1.35/2.10 = 64 % | calculated |

# S1 — Number log, Chapter 13 (Structural test)

Run 2026-12-01. Scripts: `analysis/ch13_test_levels.py` (levels, tolerances, durations, sine burst, interface-force
prediction, notch), `ch13_signature.py` (synthetic signature sweeps, uses the model of `ch14_correlation.py`),
`ch13_problems.py` (problem answers and the sine-burst window; runs `ch13_test_levels.py`). Outputs in
`analysis/out/ch13_*.json`. Inputs from other chapters: Ch. 8 `out/ch08_dynamics.json` (WE 8.1 lateral modes and effective
masses); Ch. 9 (imager response, peak statistics, survey sweep) quoted from `NUMBERS.md` H5 and `out/ch09_*.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 13.1 | SpaceX MPE / MPE + 3 dB / GEVS workmanship | 5.57 / 7.87 / 6.79 | g rms | C | RPUG Table 4-6; GEVS Table 2.4-4 | NUMBERS H3.1–H3.3 |
| 13.2 | Envelope crossings (2 × MPE plateau vs workmanship) | 59.9 / 667.3 | Hz | C | 0.03 = 0.04 (f/80)^n; 0.03 = 0.04 (500/f)^n, n = 3/(10 log₁₀ 2) (rerun 2026-12-03, GEVS plateau fix) | Closed form on straight segments; numerical envelope agrees |
| 13.3 | EOSAT-1 protoflight envelope | 8.19 (8.1889) | g rms | C, X (E-03) | Breakpoints of 13.2 | Breakpoint integral 8.188901 vs trapezoid on the pointwise maximum (40 001 log points) 8.188901; bounds 7.87 < 8.19 < 10.40 (rerun 2026-12-03, GEVS plateau fix) |
| 13.4 | g rms at ECSS lower / upper band edge | 6.76 / 11.57 | g rms | C | ECSS-E-ST-10-03 Table 4-1: −1/+3 dB ≤ 1 kHz, ±3 dB above | Upper = 8.19 × √2 = 11.58 (all +3 dB) |
| 13.5 | Overall g rms tolerance ±10 % | 7.37–9.01 | g rms | C | Table 4-1 | Hand |
| 13.6 | Input velocity rms / displacement rms / 3σ p-p | 59.2 mm/s / 0.245 mm / 1.47 mm | — | C | Envelope ÷ ω², ÷ ω⁴ | Dimensional check |
| 13.7 | Survey duration 5–2000 Hz at 2 oct/min | 4.32 | min | C | E-04 | log₂(400)/2 |
| 13.8 | Survey displacement at 5 Hz, 0.25 g | 2.48 | mm peak | C | — | a/ω² |
| 13.9 | Sine protoflight axial / lateral (K_Q × MPE) | 1.75 / 1.875 | g | C | RPUG Table 4-2 (E-04), K_Q 1.25 | Product |
| 13.10 | Sine sweep 5–100 Hz at 4 oct/min | 1.08 | min | C | ECSS Table 6-6 | log₂(20)/4 |
| 13.11 | Sine displacement at 5 Hz, 1.75 g | 17.4 | mm peak | C | — | Ch. 2 WE 2.2: 1.4 g gives 13.91 mm; ratio 1.25 |
| 13.12 | Random run with ramp | 2.5 | min | C, A | [ASSUMPTION: −12/−6/−3 dB, 30 s each] | — |
| 13.13 | Shaker time per axis / campaign | 11.1 / 37.8 | min | C | 2 surveys + random; 3 axes + fixture survey | Hand: 3 × 11.14 + 4.32 |
| 13.14 | Imager cycles in 1 min | 18 000 | — | C | 300 Hz × 60 s | Ch. 9 ν₀T = 18 000; expected max 4.56σ, 200 peaks > 3σ (`ch09_random_response.json`) |
| 13.15 | Sine burst levels axial / lateral | 12.5 / 21.25 | g | C | K_Q × 10 g, × 17 g (E-02) | Product |
| 13.16 | Lateral amplification at 25 Hz (f₁ = 122.5 Hz, Q 10) | 1.043 → 22.2 g | — | C | Ch. 8 WE 8.1 | SDOF T(r) |
| 13.17 | Highest burst frequency for 5 % overshoot, lateral | 26.7 | Hz | C | f₁√(1 − 1/1.05) | Undamped approximation of T; Q-term negligible at r = 0.2 |
| 13.18 | Axial amplification at 25 Hz (300 Hz, Q 10) | 1.007 | — | C, A | [ASSUMPTION: lowest axial unit mode = imager mount 300 Hz, E-13] | — |
| 13.19 | Burst displacement axial / lateral at 25 Hz | 4.97 (9.94 p-p) / 8.4 | mm peak | C | — | a/ω² |
| 13.20 | Burst velocity axial | 0.78 | m/s | C | a/ω | — |
| 13.21 | Burst force axial / lateral | 2 501 / 4 251 | N | C, A | [ASSUMPTION: 8 kg test pod + adapter] | (12.40 + 8) × a |
| 13.22 | Stroke-limited lowest burst frequency, axial / lateral | 15.8 / 20.5 | Hz | C, A | 25 mm p-p stroke (Ch. 2 assumption) | √(a/d)/2π |
| 13.23 | Axial burst displacement at 10 Hz | 31.1 | mm peak | C | — | a/ω² |
| 13.24 | 3σ interface force SRSS, X Q10 / X Q25 / Y Q10 / Y Q25 | 2 233 / 3 515 / 2 943 / 4 631 | N | C | Ch. 8 modes; envelope; residual mass X 1.14, Y 1.51 kg | Effective masses + residual = 12.40 kg; Q25/Q10 modal ratio √2.5 = 1.58 |
| 13.25 | Lateral strength-test force | 2 584 | N | C | 1.25 × 17 g × 12.40 kg | Product |
| 13.26 | Ratios to 13.25 | 0.86 / 1.36 / 1.14 / 1.79 | — | C | — | — |
| 13.27 | Y notch (Q 10): bands / depth / notched g rms | 352–431 and 584–714 Hz / −1.33 dB / 8.07 g rms | — | C | Bisection on depth to SRSS = 2 584 N | Force factor 10^(−1.33/20) = 0.858 |
| 13.28 | Imager response (H5) | 13.73 g rms; 41.2 g 3σ; 444 N | — | C | NUMBERS H5 | Breakpoint envelope gives 13.73 at 300 Hz; H5 now uses the same flat 0.04 plateau (rerun 2026-12-03, GEVS plateau fix) |
| 13.28a | Imager response if the bracket meets the Ch. 8 allocation (384.7 Hz) | 15.5 g rms; 46.6 g 3σ; 503 N | — | C | Ch. 8 S1-X8-02; ASD 0.04, Q 10 | √(384.7/300) × 13.73 = 15.55 |
| 13.29 | Stiffness loss for 5 % frequency drop | 9.75 | % | C | 1 − 0.95² | — |
| 13.30 | Signature: imager mode before / after (15 % joint loss) | 294.9 → 280.9 Hz (−4.7 %); amplitude +41 % | — | C | Ch. 14 stick model, ζ = 0.05 | Rigid-base SDOF would shift 7.8 % (1 − √0.85) |
| 13.31 | Signature: largest-mass mode (49.8 % m_eff) | 219.4 → 216.3 Hz (−1.4 %); amplitude +11 % | — | C | Same | — |
| 13.32 | Imager-mode effective mass | 1.5 | % | C | `ch14_correlation.py` | Below the ECSS 10 % threshold |

Problems (`ch13_problems.py`): P1 8.90 / 8.90 / 6.29 g rms; P2 50 / 800 Hz; P3 survey 1.91 min, axis 4.82 min, total 16.4 min;
P4 −5.0 %, 9.8 %; P5 15 g, 32.7 Hz, 3.48 mm; P9 others 1 658 N, allowed 1 982 N vs 4 324 N, −6.8 dB.

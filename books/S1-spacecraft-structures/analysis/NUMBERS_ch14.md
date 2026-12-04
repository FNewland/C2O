# S1 — Number log, Chapter 14 (Correlation and close-out)

Run 2026-12-01. Scripts: `analysis/ch14_correlation.py` (WE 14.1–14.2), `ch14_final_margins.py` (WE 14.3),
`ch14_handover.py` (WE 14.4), `ch14_problems.py` (problems, identifiability scan). Outputs `analysis/out/ch14_*.json`.
Inputs from other chapters: `out/ch05_beams.json` (box-beam EI, κGA, margins), `out/ch08_dynamics.json` (wing, imager and
propulsion-module oscillator frequencies; fixed-base modes; WE 8.4), `out/ch04_factor_chain.json`, `out/ch06_plates.json`,
`out/ch07_joints.json`, `out/ch13_test_levels.json`, `out/ch12_mass_properties.json`. **The test data are synthetic**: the
analysis model with joint stiffness factors k_r 0.45, k_θ 0.40, k_im 0.80, k_w 1.10, 2 % shape noise, 0.3 % frequency
noise, random seed 12.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 14.1 | Box beam EI / κGA (lateral X) | 1.93e4 / 2.04e6 | N·m² / N | C | Ch. 5 `box_x` | — |
| 14.2 | Nominal rail-end springs | 5e7 N/m; 2e4 N·m/rad | — | A | [ASSUMPTION: analyst's estimate of test-pod contact] | — |
| 14.3 | Fixed-base limit, first five modes | 122.46, 127.97, 268.79, 327.25, 567.40 | Hz | C | Springs → 10¹⁴ | Equals Ch. 8 WE 8.1 X model to all digits |
| 14.4 | Analysis modes (springs) | 117.2, 128.0, 219.2, 304.3, 514.4 | Hz | C | — | Each ≤ fixed-base value (softer support lowers frequencies) |
| 14.5 | Synthetic test modes | 118.8, 134.6, 202.7, 277.1, 480.4 | Hz | C (synthetic) | Factors above | — |
| 14.6 | Δf before update | −1.3, −5.0, +8.1, +9.8, +7.1 | % | C | — | — |
| 14.7 | MAC diagonal before update | 0.989, 1.000, 0.977, 0.991, 0.925 | — | C | 9 measured DOFs | MAC of identical vectors = 1 (P1 check 0.000 for orthogonal) |
| 14.8 | Effective mass fractions (analysis) | 0.372, 0.000, 0.498, 0.015, 0.027; sum 0.913 | — | C | Total 12.40 kg | Sum over all modes = 1 (Appendix C.4) |
| 14.9 | Max off-diagonal XOR before / after | 0.114 / 0.028 | — | C | Guyan-reduced analysis mass matrix | Diagonal terms ≥ 0.957 before, ≥ 0.999 after |
| 14.10 | Updated scale factors k_r, k_θ, k_im, k_w | 0.470, 0.161, 0.803, 1.106 | — | C | `scipy.optimize.least_squares` on 5 frequencies | True values 0.45, 0.40, 0.80, 1.10: three recovered within 4.5 %; k_θ unidentified |
| 14.11 | Updated frequencies / max Δf / min MAC | 118.9, 134.6, 202.6, 277.2, 480.5 / 0.11 % / 0.998 | — | C | — | rms residual 0.068 %, consistent with 0.3 % frequency noise and one residual degree of freedom (expected order 0.3 × √(1/5) = 0.13 %) |
| 14.12 | Sensitivity ∂ln f/∂ln k (Table 14.3) | see table; k_θ column ≤ 0.019 | — | C | Jacobian at start | Identifiability scan: k_θ 0.05–0.4 gives max |Δf| ≤ 0.33 %; ×2.0 gives 2.14 %; ×5.0 gives 4.27 % |
| 14.13 | Updated rigid-base imager frequency | 268.9 | Hz | C | 300 × √0.803 | — |
| 14.14 | Imager load ratio r | 0.947 | — | C | √(268.9/300), flat 0.04 g²/Hz plateau | Miles ∝ √f at constant ASD and Q |
| 14.15 | Final margins (Table 14.4) | e.g. rail end 35.64 → 42.97; strut 3.88 → 4.86; imager joint separation 1.23 → 1.83 | — | C | (1 + MoS) × 1.2 / r − 1 | Rail end equals Ch. 4 correlated value 42.97 computed directly |
| 14.15a | Wing hold-down update → wing frequency ratio / load ratio; tie line | 1.0515 / 1.025; +1.17 → +1.12 | — | C | √1.106; √1.0515; factor 2 on break (Ch. 11), no K_M | Margin falls because no K_M is released |
| 14.16 | Rail Y case with random-derived load | 35.87 → 31.38 (Phase B); 37.85 correlated | — | C | Ch. 13 ratio 1.139 | — |
| 14.17 | Max body angular acceleration about Z, deployed | 0.0127 | rad/s² | C | 4.0 mN·m / 0.3153 kg·m² | — |
| 14.18 | Wing root moment / hinge deflection | 1.11 mN·m / 0.22 mrad | — | C, A | Ch. 8 k_hinge 5 N·m/rad [ASSUMPTION of Ch. 8] | Wing inertia about Z axis × α = 1.61 mN·m, larger as expected |
| 14.19 | Deployed-wing mode / AOCS mode | 1.36 / 0.0127 Hz; 2.03 decades | — | C | Ch. 8 WE 8.4; `aocs.yaml` | — |
| 14.20 | Wing settling time constant / 3τ | 11.7 / 35.1 | s | C, A | [ASSUMPTION: ζ = 0.01] | Scales as 1/ζ: ζ = 0.004 gives 29.3 / 87.8 s (P8) |

Problems (`ch14_problems.py`): P1 MAC 0.997 and 0.000; P3 model 262.4 Hz, updated k₁ 3.36e7 N/m (0.840); P5 +0.38 and +0.28;
P8 29.3 s, 87.8 s.

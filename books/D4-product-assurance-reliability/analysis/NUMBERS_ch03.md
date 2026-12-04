# NUMBERS — Chapter 3 (Reliability block diagrams and redundancy)

Scripts: `analysis/ch03_rbd_eosat1.py` (sections 3A–3J) and `analysis/ch03_one_wing_power.py` (runs `sim/tools/power_budget.py` externally; output `analysis/data/ch03_power_budget.json`). Run of 2026-12-01; Monte Carlo seed 20261201 (3A), 20261201 + N (3I). Inputs: EOSAT-1 configs, C2O planning rates [A, X2], dormant ratio 0.1 [A, X3], coverage 1 and β 0 baseline [A, X4]. Block assumptions as in NUMBERS.md (EPS split, magnetometer and gyro at default 1000 FIT, star cameras hot, wings 1-of-2, UHF/GPS/propulsion outside).

| # | Quantity | Value | Label | Section | Independent check |
|---|---|---|---|---|---|
| 3.1 | R(3 y), R(1 y) mission success | 0.830295, 0.929808 | [C] | 3A | Monte Carlo 0.8300 ± 0.0006 (4e5, −0.4σ); identical to 00_baseline_check.py H1 |
| 3.2 | Single string R(3 y), R(1 y) | 0.629318, 0.839842 | [C] | 3A | C2O table calibration band 0.8–0.9 first year for a 3U (table header) |
| 3.3 | t = 0 limit | 0.979902 | [C] | 3A | 0.98 × (1 − 0.01²) by hand |
| 3.4 | Sum of block unreliabilities vs 1 − R | 0.1841 vs 0.1697 | [C] | 3A | Rare-event approximation overestimates, as it must |
| 3.5 | Table 3.4 block values | see table | [C] | 3A | Each block by hand from its formula, e.g. patch 0.98 e^(−1e-7×26298) = 0.97743 |
| 3.6 | Gain if block perfect: mag, gyro, payload; patch; battery | 0.0221; 0.0192; 0.0177 | [C] | 3A | R_s/R_i − R_s |
| 3.7 | OBC single; cold d=0.1; d=0; d=1; hot | 0.96132; 0.999167; 0.999242; 0.998504; 0.998504 | [C] | 3B | Quadrature of conditioning integral 0.999167; d=1 equals hot parallel; NUMBERS.md H2 MC 0.99917 ± 0.00001 |
| 3.8 | OBC pair benefit (U ratio) | 46.5 | [C] | 3B | 0.03868/0.000833 |
| 3.9 | U(d=0), U(d=1) | 0.00076, 0.00150 | [C] | 3J | – |
| 3.10 | D1 benchmark series / 3-of-4 | 0.9412 / 0.9977 | [C] | 3C | D1 §15.4.6 values 0.941 / 0.9977 (published benchmark) |
| 3.11 | Wheels Table 3.2 | see table | [C] | 3C | k = n gives series, checked |
| 3.12 | Wheel unreliability series → 3-of-4 at 3 y; factor | 0.1116 → 0.0085; 13.1 | [C] | 3J | – |
| 3.13 | OBC c = 0.95: R, U; U factor; benefit | 0.99728, 0.00272; 3.27; 14.2 | [C] | 3D, 3J | c = 1 recovers 3.7 |
| 3.14 | OBC c = 0.90 / 0.99 | 0.99538 / 0.99879 | [C] | 3J | Between c=0 (0.96132) and c=1 |
| 3.15 | Half-rate single OBC; break-even coverage | 0.98047; 0.506 | [C] | 3D | brentq root; R_pair(c*) = 0.98047 |
| 3.16 | OBC benefit with β = 0.02 / 0.03 (c = 1) | 24.4 / 19.7 | [C] | 3J | Contours of Fig 3.3 |
| 3.17 | Transponder single U | 0.05124 | [C] | 3E | 1 − e^(−2e-6×26298) |
| 3.18 | Transponder pair Table 3.3 | see table | [C] | 3E | β = 0 equals plain cold pair 0.99853 |
| 3.19 | System R(3 y) with β = 0.05 on transponders | 0.8282 | [C] | 3E | Smaller than 0.8303 by U difference ≈ 0.0025 × 0.83 |
| 3.20 | Star hot pair U, β = 0 / 0.05 / 0.10 | 0.00150 / 0.00332 / 0.00515 | [C] | 3E | – |
| 3.21 | Success-run n for p ≥ 0.98 at 90 %; 10 deployments lower bound | 113.97 → 114; 0.794 | [C] | 3F | p^n = 1 − C |
| 3.22 | n for 0.995 at 90 % | 459.4 → 460 | [C] | 3J | – |
| 3.23 | MC histories for 1 % on OBC pair U | 1.20e7 | [C] | 3J | 1/(0.01² U) |
| 3.24 | Sensitivities: mag out; GPS in; EPS single 1500 | 0.8524; 0.8087; 0.8143 | [C] | 3G | NUMBERS.md / EOSAT1_EXTENSIONS X2 (0.814) and PLAN (0.852, 0.809) |
| 3.25 | Magnetometer duplicated (cold) | 0.8521 | [C] | 3G | Below the perfect-magnetometer ceiling 0.8524 |
| 3.26 | Wings 2-of-2: R(3 y), R(1 y) | 0.7972, 0.9051 | [C] | 3G | – |
| 3.27 | Wing one-shot for R(3 y) = 0.80 with 2-of-2; R with 0.995 | 0.9918; 0.8052 | [C] | 3G | brentq |
| 3.28 | Redundant blocks unreliability sum | 0.0129 | [C] | 3J | Sum of six rows of Table 3.4 |
| 3.29 | MC convergence 1e4 / 1e5 / 1e6 | 0.8289 ± 0.0038 / 0.8294 ± 0.0012 / 0.8300 ± 0.0004 | [C] | 3I | Error ∝ 1/√N |
| 3.30 | UHF beacon lifeline R(3 y), R(1 y) | 0.8787, 0.9452 | [C] | 3H | [A] blocks as listed in the script; includes OBC pair |
| 3.31 | Power, worst beta, both wings: generation; nominal / imaging / manoeuvre / continuous / worst loads and ratios | 45.07 W; 22.86/1.971, 26.47/1.702, 25.82/1.745, 46.10/0.978, 46.45/0.970 | [C] | ch03_one_wing_power.py | Matches TOOL_MAP / NUMBER_LOG 45.1 W EOL worst-beta generation |
| 3.32 | Power, worst beta, one wing: generation; loads and ratios; sheds | 27.67 W; 22.90/1.208, 26.47/1.045, 25.82/1.071, 30.55/0.906 (4 sheds), 32.39/0.854 (17 sheds) | [C] | ch03_one_wing_power.py | Planning-pass scaling estimate 27.3 W, +1.4 % (3J) |
| 3.33 | One-wing share of worst-beta generation | 0.614 | [C] | 3G | Lost share 0.386 exceeds the wing's share of deployed cell area (0.120/0.438 = 0.274) because the Sun-tracking wings collect more per m² than the body panels |

Assumptions specific to this chapter: undeployed wing generates nothing and does not shade the −Y body panel `[ASSUMPTION]`; UHF transmitter at the transceiver rate and UHF antenna release at the antenna rate with one-shot 0.98 `[ASSUMPTION]`; β-factor values are sensitivities per X4 `[ASSUMPTION]`.

- Review 2026-12-03: 3G adds the D4-DR-06 consequence, OBC and PDM switchover coverage 0: R(3 y) = 0.7834, R(1 y) = 0.9118 (each pair replaced by its primary alone). Check: 0.830295 × (0.96132/0.999167) × (0.98047/0.999791) = 0.7834 by hand.

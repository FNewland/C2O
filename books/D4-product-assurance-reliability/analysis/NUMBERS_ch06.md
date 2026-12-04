# NUMBERS — Chapter 6 (fault tree, command link)

Script: `analysis/ch06_fta.py` (run 2026-12-01; numpy, PyYAML; MC seed 20261206, 8 × 10⁶ histories). Rerun: `python3 analysis/ch06_fta.py` (`--json`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Top-event window | 48 | h | config | 2 × `cmd_loss_switch_timeout_s` | – |
| Minimal cut sets | 7: {CCF_X}, {XP,XR}, {XP,SW_X}, {OA,OB}, {OA,SW_O}, {PA,PB}, {PA,SW_P} | – | [C] | tree in script; MOCUS + absorption | hand expansion (Section 6.7.2) |
| q(XP) = q(XR) | 0.051237 | – | [C] | 2000 FIT, T | – |
| q(OA) = q(OB) | 0.038679 | – | [C] | 1500 FIT | – |
| q(PA) = q(PB) | 0.019530 | – | [C] | 750 FIT (X2) | – |
| Static rare-event | 4.502710e-3 | – | [C] | hot-spare static q | ≥ MCUB ≥ exact, as required |
| Static MCUB | 4.497212e-3 | – | [C] | | equals exact (disjoint event sets) |
| Static exact (2¹⁰ enumeration) | 4.497212e-3 | – | [C] | | equals RBD to 2e-17 |
| Rare-event excess | 0.122 | % | [C] | | Figure 6.2 curve n = 7 near q ~ 1e-3 |
| Dynamic exact (cold spares d = 0.1) | 2.508503e-3 | – | [C] | $1-\prod(1-Q_{CSP})$ | equals 1 − product of the three H1 RBD blocks; MC 2.476375e-3 ± 1.8e-5 (−1.8σ); further seeds 2.541, 2.490, 2.525e-3 |
| Group Q: transponder / OBC / PDM | 1.466614e-3 / 8.325674e-4 / 2.110279e-4 | – | [C] | | sum ≈ top (rare-event at group level) |
| Static / dynamic | 1.79 | – | [C] | | – |
| Sensitivity (β, c) grid | Table 6.2 (0.00251 … 0.01194) | – | [C] | X4 ranges | β = 0.10, c = 1 equals c = 0.90, β = 0 to 3 digits (both add ≈ λT×ε) |
| Worst/baseline | 4.76 | – | [C] | β 0.10, c 0.90 | – |
| Hidden SPF: OBC c = 0 / PDM c = 0 / both | 0.04029 / 0.02178 / 0.05884 | – | [C] | | MC (both) 0.058854 ± 0.000083; limits: single OBC 0.03868, single PDM 0.01953 |
| Hidden / baseline | 23.5 | – | [C] | | – |
| Coverage in 48 h, c = 0.9 | 0.99 random; 0.90 systematic | – | [C] | two attempts | – |
| Fussell–Vesely (β 0.05, c 0.95, static Q 0.00917) | XP 0.525, CCF 0.286, SW_X 0.266, XR 0.259, OA/OB 0.163, PA/PB 0.042 | – | [C] | static tree | – |
| Rare-event error n = 7: q = 1e-3 / 1e-2 | 0.30 / 3.04 | % | [C] | analytic | – |
| Rare-event error n = 18, q = 0.05 | 49.3 (rare 0.90, exact 0.603) | % | [C] | analytic | – |
| 2-of-3, q = 0.01 | rare 3.00e-4; exact 2.98e-4; error 0.67 % | – | [C] | | binomial |
| Wheels 3-of-4, 3 y: independent / β 0.10 | 0.00852 / 0.01087 (×1.276) | – | [C] | 1500 FIT | – |

Assumptions: X2 rates, X3 dormant ratio, X4 sensitivities; baseline perfect switching; exclusion of patch release based on S8's 39.7 dB uplink margin and the 6 dB stowed penalty in `ttc_basic.py`.

# NUMBERS — Chapter 5 (FMECA)

Script: `analysis/ch05_fmeca.py` (run 2026-12-01; Python 3, PyYAML; reads `sim/configs/eosat1/` and `design/configs/reliability_rates.yaml`). Rerun: `python3 analysis/ch05_fmeca.py` (add `--json`). Labels: [C] calculated, [E] estimated, [A] assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Exposure time $T$ | 26 298 | h | config | `eps.yaml: design_life_years` 3.0 × 8766 | same as NUMBERS.md |
| Worksheet rows | 27 | – | [C] | ROWS table in script | count |
| Critical items (ECSS clause 5.3a) | 17 | – | [C] | SN×PN ≥ 6 or catastrophic | hand check of Table 5.5 (each CN = SN×PN) |
| Single-point failures | 6 (EPS-02, EPS-05, TTC-04, AOCS-01, AOCS-04, PLD-01) | – | [C] | architecture | same six units are the six largest H1 contributors (NUMBERS.md H1) |
| Rows at PN 3 (ECSS example scale) | 25 of 27 | – | [C] | Table 5.2 levels | – |
| Critical items, tailored PN scale | 16 (TCS-02 drops) | – | [C] | levels 2e-2/2e-3/2e-4 anchored to X1 budget 0.20 [A] | – |
| Severity 1–2 rows without on-board detection | 4 (EPS-02, EPS-07, TTC-04, AOCS-01) | – | [C] | typed detection refs | – |
| Detection references missing from configs | 0 | – | [C] | fdir/s12/s19/fault_propagation/ttc lookups | every reference resolved against the YAML |
| FDIR rules not cited by any row | 8 of 17 | – | [C] | `fdir.yaml` rules | list printed |
| Example P values: EPS-02 / EPS-04 / EPS-07 / TTC-01 / TTC-04 / AOCS-01 / PLD-01 | 4.20e-3 / 2.10e-3 / 1.97e-3 / 3.11e-2 / 2.00e-2 / 2.60e-2 / 1.31e-2 | – | [C] | unit FIT (X2) × mode fraction [A] × T; one-shot 1 − 0.98 | $P \approx \alpha\lambda T$ agrees to <3 % for all fit rows (small-λT limit) |
| Spearman rank correlation CN vs RPN | 0.90 | – | [C] | RPN mapping S(5,4,3,1), O(1,2,3,5), D(1,3,5) [A] | – |
| RPN top five | EPS-07, EPS-02, TTC-04, AOCS-01, AOCS-02 | – | [C] | as above | – |
| PROP-02 RPN | 5 (rank 19.5 of 27) | – | [C] | sev 1, PN 1, D 1 | – |
| HSIA TTC: P(selected unit fails in 3 y) | 0.0512 | – | [C] | 2000 FIT, T | $1-e^{-\lambda T}$ |
| HSIA TTC: P(spare dead given primary fails) | 0.00260 | – | [C] | d = 0.1 (X3) | closed form and numerical integration (20 000 steps) agree to 5 digits |
| HSIA reboot: reboots to emergency | 5 | – | [C] | `fdir.yaml` > 4; S12 alarm > 3 | – |
| Months to emergency at 1 reboot/month | 5 | month | [A]/[C] | rate assumed | – |
| Ladder SoC: 28.4 / 27.7 / 26.1 / 25.9 V | 45.8 / 38.5 / 21.9 / 19.8 | % | [C] | linear OCV 24.0–33.6 V | reproduces the percentages in `simulation.yaml` comments |
| Ladder gaps (charge, time at 22.9 W) | 7.29 %, 1146 s; 16.67 %, 2620 s; 2.08 %, 328 s | %, s | [C] | 100 Wh; O1 nominal load | dimensional: Wh/W × 3600 = s |
| IR drop at load current | 0.044 (0.88 A) | V | [C] | 22.9 W / 25.9 V; 0.05 Ω | < 0.2 V rung gap |
| Cascade action times | 4, 5, 8 | s | [C] | persist 3 s + delays 1, 2, 5 s | read from YAML |
| Shorted cell (7S): SoC at 27.7 V / 28.4 V | 79.8 / 88.1 | % | [C] | 7/8 of OCV limits (21.0–29.4 V) | – |
| Process FMECA CN (crimp rows) | 18, 18, 12, 6, 2, 4 | – | [C] | scores [A] | critical rule clause 8.4 |
| Problem 5.6 | 0.0157 (PN 3); 0.00263 (PN 3) | – | [C] | 0.4 × 1500 FIT, 3 y / 0.5 y | – |
| Problem 5.3 | 10 | weeks | [C] | 5 reboots × 2 weeks | – |

Assumptions: mode fractions per row (stated in ROWS); TTC-03 P = 0.05 and OBDH-02 P = 0.5 (operational events); PROP-02 P = 1e-6 (design for minimum risk, not quantified); magnetometer boom one-shot 0.98 (C2O antenna value as proxy, EXTENSIONS_ch05.md); severity convention (architecture credited, FDIR not).

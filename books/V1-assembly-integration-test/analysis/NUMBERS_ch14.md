# V1 Chapter 14 — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch14_retest_cycles.py` (writes `ch14_retest_cycles.json`).
Run 2026-12-01 against the volume baseline.

Inputs: system cycle 21.68 h (rerun 2026-12-04; 22.04 h before the iodine network) read from `ch10_tvac.json` (`T.cycle_h`, Chapter 10 full-network transient with a
3 h CPT per plateau); OBC targets −25.0 to +48.0 °C (Chapter 10, V1-DR-04), ΔT = 73.0 K for the unit cycle; transition
1 °C/min; 24 h pump-down/bake + 8 h set-up per chamber entry (NUMBERS H4.8 assumptions);
`[ASSUMPTION: unit cycle with 1 h dwell + 1 h functional test per plateau; 8 h unit-chamber overhead]`;
`[ASSUMPTION: OBC supplier acceptance record of 8 cycles, the supplier-evidence option of V1-DR-14]`; four planned
system cycles; failure in cycle 2 (teaching case).

| ID | Quantity | Value | Unit | Independent check | Label |
|---|---|---|---|---|---|
| C14.1 | System TVAC cycle duration (Chapter 10 network) | 21.68 | h | linear formula with the V1-X06 span gives 12.19 h = NUMBERS H4.7 (formula check) | read from Ch. 10 |
| C14.2 | Unit TVAC cycle duration | 6.43 | h | 2 × 73.0/60 + 2 × (1 + 1) | calculated |
| C14.3 | GEVS minimum after system-level failure, testing remaining | 6 unit + 2 system | cycles | rule function reproduces the other GEVS §2.6.2.2.2 branches: unit-level failure → repeat all; subsystem → 4 + 2 (8 if none); system, none remaining → 10 | read/applied |
| C14.4 | OBC cycles before the failure (failed cycle excluded) | 9 | cycles | 8 assumed + 1 system | calculated |
| C14.5 | Option A (6 + 2): after rework, OBC total, rest of spacecraft, unit/system chamber, delta vs plan | 8 (short 4); 17; 3 (short of plan); 46.6 h / 75.4 h; 56.9 h (2.4 d) | – | – | calculated |
| C14.6 | Option B (6 + 3) | 9 (short 3); 18; 4; 46.6 h / 97.0 h; 78.6 h (3.3 d) | – | – | calculated |
| C14.7 | Option C (9 + 3), recommended | 12; 21; 4; 65.9 h / 97.0 h; 97.9 h (4.1 d); 0.8 d more than B | – | – | calculated |
| C14.8 | Option D (6 + 6) | 12; 21; 7; 46.6 h / 162.1 h; 143.6 h (6.0 d) | – | – | calculated |
| C14.9 | Vibration retest after rework | single axis, 6.8 grms, 1 min | – | GEVS §2.4.2.8, Table 2.4-4, Table 2.2-2 (NUMBERS H1.1: 6.79 grms) | read |
| C14.10 | Variant: failure on last cycle, no system retest | 10 unit cycles, 72.3 h unit chamber, 10 after rework (short 2) | – | – | calculated |
| C14.11 | Variant: 2 h test per plateau | cycle 19.68 h; delta A/B/C/D 58.9 / 78.6 / 97.9 / 137.6 h | – | B and C unchanged (run exactly the remaining plan) | calculated |
| C14.12 | OBC cold plateau below flight red-low; margin to the V1-X15 AIT red-low | −5.0; 0 | K | −25.0 − (−20); −25.0 − (−25) (Chapter 7 had 2.4 K at −22.6 °C) | calculated |
| C14.13 | TVAC chamber time, four cycles | 143 (5.9 d) | h | Chapter 10 Table 10.4 (quoted); supersedes NUMBERS H4.8 104.7 h | read |
| C14.14 | ECSS-E-ST-10-03 TRR topics | 14 (topic 1 with sub-items a–h) | – | §4.3.2.2b, read from the standard | read |

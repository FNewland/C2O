# NUMBERS — Chapter 16, Lessons from Documented Failures

Script: `analysis/ch16_lessons.py` (run 2026-12-01). Results: `ch16_results.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 16.1 | Causes; per case MCO/MPIAT/Genesis/Columbia/Hitomi | 14; 3/2/3/3/3 | — | A | typed from the reports as paraphrased in the chapter | — |
| 16.2 | Causes direct/contributing/organisational | 4/5/5 | — | A | as 16.1 | sum 14 |
| 16.3 | Causes per process: interfaces, verification, reviews, margins, CM, risk and culture, ops change | 2, 6, 4, 3, 2, 5, 3 | — | C | as 16.1 | — |
| 16.4 | 1 lbf·s in N·s; share of impulse missing if lbf·s read as N·s | 4.448222; 77.5 % | — | C | exact definition (0.45359237 kg × 9.80665 m/s²) | 1 − 1/4.448222 |
| 16.5 | Numeric leaf values in subsystems/*.yaml; identifiers; with unit in name; dimensionless by name; unknown | 614; 156; 300; 101; 57 | — | C | heuristic rules in script | classes sum to 614 |
| 16.6 | Share of non-identifier keys with unit; unknown | 65.5 %; 12.4 % (of 458) | — | C | — | spot check: fdir thresholds (17), battery.voltage_nom, surface normals |
| 16.7 | Telecommands total/critical/caution/normal/none | 220/5/15/1/199 | — | K | tc_catalog.yaml | sum 220 |
| 16.8 | Memory/parameter writers; unclassed | 7; 6 | — | C | service 6/20 loads, OBCP_LOAD, AOCS_SET_TORQUE_GAIN_* | listed by name |
| 16.9 | P16.7: 12.5 lbf·s in N·s; % low; factor high | 55.6; 77.5; 4.45 | — | C | — | — |
| 16.10 | STECKLEIN factors design/build/integration-test/operations | 3–8 / 7–16 / 21–78 / 29–>1500 | × | K | STECKLEIN-2004 | — |

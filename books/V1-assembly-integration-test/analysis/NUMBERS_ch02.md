# V1 Chapter 2 — number log

Script: `analysis/ch02_vcd_eosat1.py` (run 2026-12-01). `--md` prints Table 2.2.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C2.1 | Requirements; verification events | 30; 15 | – | requirement records in script (values read from configs) | – | read |
| C2.2 | Procedures in the index (R29) | 73 | – | `procedures/procedure_index.yaml` | O1 Table 2.1: 73 | read |
| C2.3 | Method assignments T / A / I / R; total | 24 / 10 / 8 / 7; 49 | – | Table 2.2 | column count by hand | calculated |
| C2.4 | Requirements with one method; with two or more | 12; 18 | – | Table 2.2 | 12 + 18 = 30 | calculated |
| C2.5 | Levels system / equipment | 27 / 3 | – | Table 2.2 | – | calculated |
| C2.6 | Stages PF / Acc / Pre-L / In-orbit | 10 / 7 / 10 / 3 | – | Table 2.2 | sum 30 | calculated |
| C2.7 | Requirements closed by V01 (CDR analyses) | 14 | – | matrix | Figure 2.2 column | calculated |
| C2.8 | Marked matrix cells | 58 of 450 | – | matrix | – | calculated |
| C2.9 | Coverage findings C1 / C2 / C3 / C4 / C5 | none / V09 / R05 / R18, R25 / R14, R15 | – | rules in script | inspection of Figure 2.2 (§2.5.2) | calculated |
| C2.10 | Revised plan (R31 added, illumination test in V05): C1–C3 | none | – | script | – | calculated |
| C2.11 | EOL orbit-average generation vs load | 45.1 W vs 28.8 W (×1.57) | W | `eps.yaml` comment (result of `sim/tools/power_budget.py`) | ratio 45.1/28.8 = 1.566 | read |
| C2.12 | Verification effort at T 4, A 3, R 1, I 0.5 person-days | 137.0 (T 96.0, A 30.0, R 7.0, I 4.0) | person-days | C2.3 `[ASSUMPTION: unit rates]` | hand sum | calculated |
| C2.13 | Problem 2.7: effort at T 5, A 2, R 1, I 0.5 | 151.0 (+14.0) | person-days | C2.3 | hand sum | calculated |
| C2.14 | Benchmark: D1 UniSat-1 matrix | 10 requirements, 0 without method, 2 need environmental facilities; A 3, T 4, I 2, R 1, D 3 | – | D1 §14.5 table | D1 text states the two environmental requirements | calculated (benchmark) |
| C2.15 | TriScape100 rating / EOSAT-1 envelope | 1.72 | – | 14.1 grms (SIMERA-TS100) ÷ 8.19 grms | – | calculated (from ch03 script) |

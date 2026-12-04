# S7 Chapter 15 — number log

Scripts (run 2026-12-01): `ch15_coverage_example.py`, `ch15_test_inventory.py`, `ch15_problems.py`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| S12 decision vectors total / feasible | 32 / 24 | — | C | D = E∧V∧(L∨H)∧C, ¬(L∧H) | 32 − 8 infeasible (L = H = 1) |
| Independence pairs E, V, L, H, C | 2, 2, 1, 1, 2 | — | C | unique-cause MC/DC | — |
| Minimal MC/DC set | 6 | tests | C | exhaustive subset search | lower bound n + 1 = 6 |
| P15.1 minimal set (4 conditions) / exhaustive | 5 / 16 | tests | C | A∧(B∨C)∧¬F | n + 1 = 5 |
| Test files | 358 | — | C | `sim/tests/` | NUMBERS inventory 358 |
| Test functions (`def test_`) | 5 355 | — | C | regex | parametrised cases expand at run time |
| Layers unit / content / integration / acceptance (files) | 294 / 38 / 15 / 11 | — | C | directory classification (author) | sum 358 |
| Shares (files) | 82.1 / 10.6 / 4.2 / 3.1 | % | C | — | sum 100 |
| Layers (functions) | 4 389 / 416 / 241 / 309 | — | C | — | sum 5 355 |
| Shares (functions) | 82.0 / 7.8 / 4.5 / 5.8 | % | C | — | — |
| P15.5 files mentioning S11 / S11 or scheduling | 36 / 83 (10.1 / 23.2 %) | — | C | regex over test text | — |
| P15.8 MC/DC vs exhaustive, n = 5, 10, 20 | 6/32, 11/1 024, 21/1 048 576 | tests | C | n + 1, 2^n | — |
| Coverage policy (Table 15.3) | B 100/100/MC/DC on FDIR chain; C 100/90; D 80 | % | A | this volume's policy | categories from `ch02_criticality.json` |

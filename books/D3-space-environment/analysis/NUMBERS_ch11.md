# D3 Chapter 11 — number log (vacuum, outgassing, contamination)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch11_contamination.py`, `analysis/ch11_problems.py`. Assumptions (all A): Ea 80 kJ/mol; τs(125 °C) 8 h; Ed 100 kJ/mol (90–110 sensitivity); τ0 1e-13 s; organic mass 100 g; CVCM 0.10 %; transport fraction 1e-3; window 6 cm²; film density 1 g/cm³; α443 1e4 cm⁻¹; window at FPA temperature. Config: FPA setpoint −15 °C (min −20 °C) from `subsystems/tcs.yaml`; imager +12 °C; decontamination +50 °C.

## §11a Kinetics

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N11-01 | E595 24 h extracted fraction | 0.9502 | — | C | 1−e⁻³ ✓ |
| N11-02 | τs at 80 °C | 174 | h | C | Arrhenius |
| N11-03 | τs at 60 °C | 892.9 | h | C |  |
| N11-04 | τs at 40 °C | 5648 | h | C |  |
| N11-05 | τs at 12 °C | 13.16 | yr | C |  |
| N11-06 | Fraction released in 2 yr at 12 °C | 0.141 | — | C |  |
| N11-07 | Bake time ratio 60 vs 40 °C | 6.325 | — | C |  |
| N11-08 | 72 h at 60 °C removes | 0.07747 | — | C |  |
| N11-09 | 72 h at 40 °C removes | 0.01267 | — | C |  |
| N11-10 | Hours at 60 °C for 90 % | 2056 | h | C |  |
| N11-11 | Hours at 40 °C for 90 % | 1.3e+04 | h | C |  |
| N11-12 | Remaining after 125 °C 24 h | 0.04979 | — | C |  |

## §11b Residence times

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N11-13 | τr FPA −15 °C, Ed 100 | 198.3 | d | C |  |
| N11-14 | τr +12 °C, Ed 100 | 2.407 | d | C |  |
| N11-15 | τr +50 °C, Ed 100 | 24.31 | min | C |  |
| N11-16 | Ratio τr(−15)/τr(12) | 82.39 | — | C |  |
| N11-17 | τr +50 °C, Ed 110 | 16.75 | h | C |  |
| N11-18 | Mean free path, 505.8 km F140 | 100.3 | km | C | n from ch10 NRLMSIS |
| N11-19 | Total number density used | 2.492e+13 | m⁻³ | C |  |

## §11c Budget

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N11-20 | Allocation max deposit | 10.05 | nm | C | Proposed X-8: 1 % at 443 nm |
| N11-21 | Loss per 10 nm | 9.950e-03 | — | C |  |
| N11-22 | Plan A peak deposit, Ed 100, −15 °C | 5.993 | nm | C |  |
| N11-23 | Plan A loss | 5.975e-03 | — | C |  |
| N11-24 | Plan A margin factor | 1.674 | — | C |  |
| N11-25 | Plan B peak deposit | 0.2984 | nm | C |  |
| N11-26 | Plan C peak deposit | 2.456 | nm | C |  |
| N11-27 | Plan A, Ed 100, −20 °C | 12.09 | nm | C |  |
| N11-28 | Plan B, Ed 100, −20 °C | 0.6021 | nm | C |  |
| N11-29 | Plan C, Ed 100, −20 °C | 2.792 | nm | C |  |
| N11-30 | Plan A, Ed 90 | 0.06493 | nm | C |  |
| N11-31 | Plan A, Ed 105 | 19.64 | nm | C |  |
| N11-32 | Plan B, Ed 105 | 0.978 | nm | C |  |
| N11-33 | Plan C, Ed 105 | 3.217 | nm | C |  |
| N11-34 | Plan A, Ed 110 | 23.06 | nm | C | ≤ mass-balance bound 23.5 nm ✓ |
| N11-35 | Plan B, Ed 110 | 1.148 | nm | C |  |
| N11-36 | Plan C, Ed 110 | 8.652 | nm | C |  |
| N11-37 | Ed threshold for Plan A at allocation | 101.4 | kJ/mol | C | bisection |
| N11-38 | No-re-evaporation closed form | 2.349 | µg/cm² | C | numeric next row ✓ |
| N11-39 | No-re-evaporation numeric | 2.348 | µg/cm² | C |  |
| N11-40 | Decon clear to 1e-3, Ed 100 / 110 | 2.799 | h | C | Ed 110: 116 h |
| N11-41 | Reservoir; released in 2 yr | 14.1 | mg | C | reservoir 100 mg |

## Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P11.2 | Time constant | 17.31 | h | C |  |
| P11.3 | Loss per 10 nm | 9.950e-03 | — | C |  |
| P11.4a | Ratio 60 vs 40 °C | 6.325 | — | C |  |
| P11.4b | Hours 90 % at 80 °C | 400.6 | h | C | 60 °C: 2056 h |
| P11.5 | τr ratio | 82.39 | — | C |  |
| P11.6 | Max deposit | 1.005 | µg/cm² | C | 10.05 nm |
| P11.7a | Decon Ed 100 | 2.799 | h | C |  |
| P11.7b | Decon Ed 110 | 115.7 | h | C |  |
| P11.8 | Mean free path | 100.3 | km | C | P11.1 RML values in ch11_problems.out.json |

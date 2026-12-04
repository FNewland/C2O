# V1 Appendix A — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch91_testlevels_validation.py` (exit 0 when all pass;
writes `ch91_testlevels_validation.json`). Imports the functions of `ch03_test_levels.py` and `ch14_retest_cycles.py`.
Run 2026-12-01: 14/14 pass.

| ID | Benchmark | Computed | Published | Tolerance | Source |
|---|---|---|---|---|---|
| A.1 | GEVS component workmanship random | 6.789 grms | 6.8 | ± 0.05 | GEVS Table 2.4-4 |
| A.2 | GEVS generalised qualification random | 14.12 grms | 14.1 | ± 0.05 | GEVS Table 2.4-3 |
| A.3 | GEVS generalised acceptance random | 9.988 grms | 10.0 | ± 0.05 | GEVS Table 2.4-3 |
| A.4 | SpaceX rideshare MPE | 5.568 grms | 5.57 | ± 0.005 | SPX-RPUG Table 4-6 |
| A.5 | D1 teaching protoflight level | 9.601 grms | 9.6 | ± 0.05 | D1 Ch. 14 |
| A.6 | Qual/acc ratio | 1.414 | √2 | ± 0.001 | identity |
| A.7 | Sine crossover 1.25 g, 12.5 mm | 4.984 Hz | 4.98 | ± 0.01 | D1 §14.3.2 |
| A.8 | Sweep 5–100 Hz at 4 oct/min | 1.08 min | 1.08 | ± 0.005 | log₂(20)/4 |
| A.9 | Envelope closed form vs numerical | 8.189 grms | 8.189 | ± 0.001 | internal |
| A.10–A.14 | GEVS §2.6.2.2.2 rework branches | repeat all; 4+2; 8; 6+2; 10 | same | exact | GEVS |
| A.15 | Cross-check prototype vs tools/testlevels (four spectra, EOSAT-1 envelope 8.1889 grms, Miles 9.7081 grms, crossover 4.984 Hz) | max relative difference 1.0 × 10⁻¹⁰ | – | – | package run from source, no bytecode written |
| A.16 | tools/testlevels own suite | 96 tests pass; 13 benchmark files | – | – | `pytest tools/testlevels/tests`, run 2026-12-01 |

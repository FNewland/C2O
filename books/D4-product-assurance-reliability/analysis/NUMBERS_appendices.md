# D4 Appendices A–F — number log

| Appendix | Script | What it produces | Independent check |
|---|---|---|---|
| A | `chA_tables.py` | Table A.1 Weibull median/mean/R(η) for β = 0.5–3; Table A.2 k-of-n values; Table A.3 success-run n; Table A.4 factors 2/χ²(C; 2r+2) | χ²(C;2) = −2 ln(1−C) to 1e-15; k = n gives Rⁿ, k = 1 gives 1−(1−R)ⁿ; β = 1 mean = η; 3-of-4 at 0.98 = 0.9977 (D1 §15.4.6); n(0.98, 0.90) = 114 (Ch 7), n(0.99, 0.90) = 230 (Ch 13) |
| A | (text) | 10 × 1000 h, 0 failures: MTBF ≥ 4343 h at 90 % | equals `ch07_life_test.py` (b) |
| B | `chB_fmeca_table.py` | Table B.1 (27 FMECA rows: 17 critical, 6 SPF, 3 catastrophic) from `ch05_fmeca.py`; Table B.2 (20-item CIL) from `ch15_ncr_cil.py` | rows diffed against the appendix file (identical); counts equal Ch 5 report |
| C | `chC_validation.py` | 20 validation cases, all pass (Table C.1) | each case is itself an independent check (closed form, benchmark, Monte Carlo or second implementation) |
| F | — | Register only; numbers quoted from the chapters' number logs | — |

# D4 Chapter 15 — number log

Script: `analysis/ch15_ncr_cil.py` (run 2026-12-01; imports `analysis/ch05_fmeca.py` silently so the CIL follows the Chapter 5 worksheet). Figures: `fig_d4_15_1_ncr_lifecycle.py` (diagram), `fig_d4_15_2_cil_burndown.py` (imports the script).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Critical items from the Ch 5 FMECA | 17 (6 SPF, 3 catastrophic) | — | [C] by Ch 5 | `ch05_fmeca.py` | Ch 5 report line "17 critical items; 6 SPF" |
| Added CIL candidates | 3 (HAR-01, LL-01, LL-02) | — | [A] this chapter | Ch 13 finding; ECSS-Q-ST-10-04C Annex C.2 | — |
| CIL size | 20 | — | [C] | 17 + 3 | — |
| Open at PDR / CDR / QR / AR | 20 / 18 / 7 / 0 | — | [C] on `[ASSUMPTION: close-out plan of Table 15.3]` | route per item | closures 2 + 11 + 7 = 20 |
| Same with second magnetometer at CDR | 20 / 17 / 6 / 0 | — | [C] | AOCS-01 moved to CDR | — |
| Battery cycles, 3.0 y | 16 699 | cycles | [C] | 15.24 rev/day (O1 NUMBER_LOG) × 365.25 × 3.0 | 1095.75 d × 1440 / 94.49 min = 16 699 |
| Battery cycles, 5 y | 27 832 | cycles | [C] | same × 5 | proportional |
| Depth of discharge, nominal, EOL, max eclipse | 14.7 | % | [C] | 100 − 85.3 % min SoC (O1 NUMBER_LOG) | `[ASSUMPTION: battery returns to ~100 % each orbit]` |
| Wheel operating hours, 3.0 y | 26 298 | h | [C] | 3 × 8766 | NUMBERS.md T |
| LLIS use, OIG survey | 16/28 = 0.57, Wilson 95 % [0.39, 0.73] | — | [C] from [P] counts | NASA-OIG-IG-12-012 | normal approx. 0.57 ± 0.18 |
| LLIS contribution | 12/28 = 0.43, [0.27, 0.61] | — | [C] | same | normal approx. 0.43 ± 0.18 |
| Major NCR customer notification | 5 working days | — | [P] | ECSS-Q-ST-10-09C Rev.1 cl. 5.2.2.5 | — |
| Battery heater band | ON +5 / OFF +10 °C, 8.0 W | — | config | `tcs.yaml` | manual 03_tcs.md |
| Old ON point vs coldest reachable | +1 °C vs +10 °C (9 K below) | °C | config comment | `tcs.yaml` | — |
| FDIR cold rule below ON point | 4.0 | K | [C] | 5.0 − 1.0 | `fdir.yaml` comment says "4 K under the ON point" |

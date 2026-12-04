# NUMBERS — Chapter 13 (Operating under licence and closing out)

Script: `analysis/ch13_ops_calendar.py` (run 2026-12-01; output `analysis/ch13_ops_calendar.json`). Reads `00_baseline_check.json` (H3) and `ch12_debris.json` (D1). All dates are arithmetic on T-0 = 2026-08-20 (orbit.yaml).

Assumptions: [A1] operational at T-0 + 28 d (O1 Ch 15: 2–4 weeks; equals D2 CRR 2026-09-17); [A2] end of operational life T-0 + 2 yr (prop.yaml active phase; D2 X-07/X-08); [A3] end-of-life planning decision 6 months before A2; [A4] decommissioning 14 days after A2; [A5] residual lifetimes from Ch 12 counted from decommissioning (365.25 d/yr).

| Quantity | Value | Rule / input | Check |
|---|---|---|---|
| ISED operational switch | 2026-06-21 | N2 s. 9, T-0 − 60 d | equals H5 |
| RSSSA launch report | 2026-07-06 | RSSSR s. 22, T-0 − 45 d | equals ch05 C5.4 |
| Operational (A1) | 2026-09-17 | T-0 + 28 d | equals D2 CRR |
| RSSSA operational report | 2026-10-08 | s. 23(1), +21 d | — |
| Annual reports and fees | 2027-03-31, 2028-03-31, 2029-03-31 | N2 ss. 19.2, 20 | — |
| ISED notice and RSSSA discontinuation notice | 2028-02-20 | N2 s. 19.3; RSSSR s. 12(f) | 182 days before EOO (≥ 6 calendar months) |
| End of operational life | 2028-08-20 | A2 | equals ch05 C5.4 end of active phase |
| Decommissioning | 2028-09-03 | A4 | — |
| ISED final report | 2028-11-02 | +60 d | 60-day check |
| Earliest raw-data notice / deletion (last scenes acquired 2028-08-20) | 2029-08-20 / 2029-11-20 | RSSSR s. 17 | 12 + 3 = 15 months |
| Command records may be discarded | 2029-09-03 | s. 16, 1 yr | — |
| Re-entry, mean / solar minimum | 2030-02-18 / 2032-11-04 | 1.459 / 4.169 yr after decommissioning | — |
| Five-year limit | 2033-08-20 | EOO + 5 yr | margin 289 d = 303 d (0.831 yr) − 14 d |
| Yearly decay reviews before solar-min re-entry | 4 (2029-09-03 … 2032-09-03) | EOL-003 Step 7 | — |
| Days from ISED notice to D2 ELR | 183 | D2 X-07 ELR 2028-08-21 | — |
| Days D2 MCR precedes final report due | 17 | D2 MCR 2028-10-16 | — |
| PFD excess at PA LOW (1 W): SAFE / LOW / HIGH rung | 21.8 / 12.2 / 9.2 dB | H3 rows, PA LOW | = NOMINAL excess − 3.0 dB (10 log 2) |
| Problem 1, 20 dB attenuator margins (1 / 2 / 5 W): SAFE | −1.8 / −4.8 / −8.8 dB | H3 + 20 dB | — |
| Problem 1: LOW rung | 7.8 / 4.8 / 0.8 dB | | |
| Problem 1: HIGH rung | 10.8 / 7.8 / 3.9 dB | | 5 W vs 2 W differs by 3.98 dB |
| Sixth station from 2027-06-01: RSSSA / ISED by | 2027-03-03 / 2027-01-26 | 90 d (s. 7); 126 d planning allowance | — |
| Problem 3 (from 2028-03-01): RSSSA / ISED by | 2027-12-02 / 2027-10-27 | same | — |
| Problem 6: notice days if decision 2028-05-20 | 92 (shortfall 90) | N2 s. 19.3 | earliest compliant disposal 2028-11-20 |
| Problem 7: notice / deletion earliest (catalogued 2028-08-22) | 2029-08-22 / 2029-11-22 | RSSSR s. 17 | — |

Sourced values (not computed): RSSSR Schedule 2 maximum penalties for a non-individual: s. 15(1)(b) $25 000; s. 23(2) $15 000 (CA-RSSSR, current to 2026-11-12).

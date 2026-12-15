# Numbers — Chapter 5 (ICDs and the launch documentation set)

Script: `analysis/ch05_icd.py` (run 2026-12-03, rerun 2026-12-15 on the 12.378 kg wet mass; output `ch05_results.json`, table `ch05_icd_table.md`). Inputs from
`sim/configs/eosat1/` and `00_baseline_check.py` (H1–H6). Labels: C calculated, A assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| ICD lines generated | 29 | lines | C | configs + X1–X10 | Count of Table 5.3 rows in chapter |
| Open items TBD / TBC / non-compliant | 4 / 6 / 1 | items | C | status column | Hand count of Table 5.3 |
| Wet mass | 12.378 | kg | C | prop.yaml 12.0 + 0.378 | O1 NUMBER_LOG 12.4 kg (before iodine); H1a |
| Battery capacity | 3.47 | Ah | C | 100 Wh / 28.8 V | 3.47 × 28.8 = 99.9 Wh |
| Cell window (8S) | 3.00–4.20 | V/cell | C | 24.0–33.6 V / 8 | Standard 18650 Li-ion window (limiting-case plausibility) |
| S-band EIRP LOW / NOM / HIGH | 3.0 / 6.0 / 10.0 | dBW | C | eirp_dbw 3.0 @ 2 W, 1/2/5 W, 3 dBi | Second route: 2 W × 1.995 = 3.99 W → 6.01 dBW |
| UHF beacon EIRP | 0.0 | dBW | C | 1.0 W, 0 dBi | 10 log10(1) = 0 |
| First RF after separation | 31.67 | min | C | H4b | baseline script |
| TBD closure rate L-12 M → L-6 M | 1.67 | items/month | C | 10 items / 6 months [ASSUMPTION: register opens at L-12 M] | dimensional |
| Deliverable dates | L-15, -14, -8, -3, -1 M | months | A | planning assumptions (undated in RPUG Table G-3) | — |
| Deliverable dates | L-6, -5, -2 M | months | C (read) | [SXRPUG] Table G-3, §9.5.7 | — |
| P5.2 EIRP 0.5 W, 0 dBi | −3.0 | dBW | C | — | 10 log10 0.5 = −3.01 |
| P5.3 new mass / margin 6UXL / margin CDS | 12.63 / 3.37 / −0.63 | kg | C | +0.25 kg | hand subtraction |
| P5.3 final tolerance ±1 % / ratio | 0.124 / 2.0 | kg / – | C | RPUG G-3 | 0.25/0.124 = 2.02 |
| P5.5 months to empty / rate for 9 months / open after 3 / target after 3 | 12 / 4.67 / 18 / 16.0 | – | C | 24 items, −4 +2 per month | closed form 24/(4−2) = 12 |
| P5.6 days before launch | 183 / 61 / 60 | days | C | 30.44 d/month | hand multiplication |

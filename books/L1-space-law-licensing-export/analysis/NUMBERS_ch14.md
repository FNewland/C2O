# NUMBERS — Chapter 14 (The EOSAT-1 compliance case) and Appendices B, E

Script: `analysis/ch14_compliance_case.py` (run 2026-12-03; outputs `ch14_compliance_case.json`, `ch14_register.md`, `ch14_register.csv`). Reads `00_baseline_check.json`, `ch03_registration.json`, `ch05_filing.json`, `ch12_debris.json`, `ch13_ops_calendar.json`. Review dates from D2 EOSAT1_EXTENSIONS X-07 [ASSUMPTION of D2].

| Quantity | Value | Method / input | Check |
|---|---|---|---|
| Register entries | 44 | data in script | class counts sum to 44 |
| By class: closed / planned / open / finding / n/a | 7 / 11 / 7 / 18 / 1 | counts | crosstab by area in `area_by_class` reproduces Table 14.1 rows |
| Entries closing at CDR | 15 | counts by gate | gate counts sum to 44 |
| Plan A: API / ISED application by | 2024-08-20 / 2025-02-19 | RR 9.1; +183 d | equals ch01 A1/A2 and ch05 text |
| Plan B: API no earlier than / ISED application by | 2025-08-16 / 2026-02-15 | H5 | API lead 1.01 yr (ch05) |
| Latest starts: RSSSA / ISED / op switch / launch report | 2025-12-23 / 2026-02-15 / 2026-06-21 / 2026-07-06 | H5; RSSSR s. 22 | earliest = RSSSA (critical) |
| Days after CDR (2025-03-17) | 281 / 335 / 461 / 476 | date difference | — |
| RSSSA before ISED application | 54 d | — | 240 − 186 = 54 |
| Plan A application before CDR | 26 d | — | equals ch01 finding |
| CDR slipped 10 months; RSSSA float | 2026-01-17; −25 d | calendar months | — |
| UniSat-1 entries remaining (no RSSSA) | 36 | 44 − 8 | — |
| Stale-rule flags (as-of year < 2025) | 7 (R02–R07, R09) | regex on as-of field | — |
| EIRP at NOMINAL | 6.01 dBW | H3 | 10 log 2 + 3.0 |
| EIRP at E-5 caps SAFE / LOW / HIGH | −18.8 / −9.2 / −6.2 dBW | 10 log P + 3 dBi | caps from H3 |
| ITU altitude range filed | 503–530 km | ch05 C5.1 | orbit.yaml comment |
| UN register apogee / perigee / period | 495 km / 493 km / 94.5 min | ch03 recommended | difference to ITU apogee 35 km |

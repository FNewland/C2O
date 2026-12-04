# L1 — Numbers, Chapter 11 (University compliance processes)

Script: `analysis/ch11_compliance.py` (run 2026-12-01; outputs `analysis/ch11_compliance.json`, `analysis/ch11_register.csv`). Stands in for `tools/compliance register` (TOOLS.md §2.4), which did not exist in `tools/` on 2026-12-01. Inputs: hand-coded register and RACI in the script; `ch08_export.json` (C8.6 shipment date), `ch13_ops_calendar.json` (EOO, re-entry), `00_baseline_check.json`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Register items | 26 | – | C | REG list | every source key found in SOURCES.md / SOURCES_ch*.md (missing list empty) |
| Items per review MDR/SRR/PDR/CDR/QR-AR/ORR/Ops/ELR | 3/2/6/8/2/1/2/2 | – | C | gate per item | sum = 26 asserted |
| Cumulative share by PDR / CDR | 42 / 73 | % | C | 11/26, 19/26 | by hand |
| Status open / finding | 23 / 3 | – | C | – | findings C-09, C-10, C-15 |
| Items per owner CE/ECO/SE/PI/Legal | 13/6/5/1/1 | – | C | – | sum 26 |
| RACI tasks passing (one A, ≥ 1 R) | 10 of 10 | – | C | RACI table | ECO accountable 5, PI 5 |
| Team flagged for individual ECO review | 10 of 24 (42 %) | – | C/A | [ASSUMPTION X11-1: 14 citizens, 3 PR, 7 international] | 3 + 7 |
| Problem 11.6 variant | 12 of 30 (40 %) | – | C | 18/4/8 | 4 + 8 |
| Shipment date | 2026-07-06 | date | R | ch08_export.json C8.6 | – |
| Retention end, from shipment (EAR §762.6, 5 yr) | 2031-07-06 | date | C | – | same day + 5 years; no 29 Feb start |
| End of operations; re-entry at solar minimum | 2028-08-20; 2032-11-04 | date | R | ch13_ops_calendar.json | Ch 13 |
| Retention end, from re-entry | 2037-11-04 | date | C | – | same day + 5 years |
| Span shipment → final retention date | 11.3 | yr | C | days / 365.25 | – |

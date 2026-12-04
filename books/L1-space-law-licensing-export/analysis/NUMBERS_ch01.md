# L1 — Numbers, Chapter 1 (Regulation as an engineering input)

Script: `analysis/ch01_authorisation_map.py` (run 2026-12-01; output `analysis/ch01_authorisation_map.json`). Inputs: `sim/configs/eosat1/orbit.yaml` (t0_epoch), D2 EOSAT1_EXTENSIONS X-07 review dates [ASSUMPTION of D2], NUMBERS H4 (1.46 yr residual life), rules as dated in the script docstring (all as of 1 December 2026). Labels: C calculated, A assumed, R read.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| T-0 (launch = bringing into use) | 2026-08-20 | date | R/A | orbit.yaml t0_epoch; [ASSUMPTION: BIU at launch] | NUMBERS H5 |
| ITU notification earliest (RR 11.25) | 2023-08-20 | date | C | T-0 − 3 yr | H5 identical |
| API preferably by (RR 9.1), plan A | 2024-08-20 | date | C | T-0 − 2 yr | 730 days, no 29 Feb in interval (asserted) |
| ISED application latest, plan A (API + 6 months, CPC s. 5.2) | 2025-02-19 | date | C | 2024-08-20 + 183 d | 547 d before T-0; 26 d before CDR 2025-03-17 |
| ISED licence operational by (N2 cond. 9) | 2026-06-21 | date | C | T-0 − 60 d | H5 identical (asserted) |
| ISED application latest, plan B (126 d) | 2026-02-15 | date | C | 2026-06-21 − 126 d | H5 identical (asserted); 186 d before T-0 |
| ITU filing via ISED earliest, plan B | 2025-08-16 | date | C | 2026-02-15 − 183 d | H5 identical (asserted); 12.1 months before T-0 |
| Plan A application earlier than plan B by | 361 | days | C | 2026-02-15 − 2025-02-19 | by hand |
| RSSSA complete application by (180 d) | 2025-12-23 | date | C | 2026-06-21 − 180 d [ASSUMPTION: decision by the operational-licence date] | H5 identical; 240 d before T-0 |
| Export permits / FAA payload data | 2026-05-11 | date | A | = D2 AR [ASSUMPTION] | – |
| Registration data to CSA | 2026-10-19 | date | A/C | T-0 + 60 d [ASSUMPTION] | – |
| First annual report | 2027-03-31 | date | R | N2 cond. 19.2 | – |
| Decommissioning notice | 2028-02-20 | date | C | ELR 2028-08-21 − 183 d | – |
| Final debris report | 2028-11-02 | date | C | decommissioning 2028-09-03 (ch13_ops_calendar.json, assumption A4) + 60 d | equals Ch 13 Table 13.2 event 15 |
| Phase F end (mean re-entry after disposal) | 2030-02-05 | date | C | ELR + 1.46 yr (H4; was 2030-02-24 before the review's integrator correction) | – |
| SMSE-013-24 to SMSE-009-26 | 474 / 557 | days | C | 2024-12-13 to 2026-04-01 (header, taken as first of month) / 2026-06-23 (metadata) | by hand |
| D19 binds satellites launched from | 2028-04-01 / 2028-06-23 | date | C | publication + 2 yr, two readings | H5 identical |
| D19 ambiguity window | 83 | days | C | difference | by hand |
| P1.7 (T-0 slips to 2027-03-15): ops licence / plan-B application / RSSSA / API preferred / plan-A application | 2027-01-14 / 2026-09-10 / 2026-07-18 / 2025-03-15 / 2025-09-14 | dates | C | same rules | same code path as the baseline, which reproduces H5 |

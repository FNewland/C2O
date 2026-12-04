# NUMBERS — Chapter 4 (Model-Based Systems Engineering with Open Tools)

Scripts (run 2026-12-01): `analysis/ch04_sysml_rollup.py` (parses the ```sysml listing in `chapters/04_mbse_open_tools.md`;
compares with tcs.yaml nodes and with `sim/tools/power_budget.py` lines run as a separate process) and
`analysis/ch04_exchange_audit.py` (4B chain numbers; 4C carriage audit with asserted source patterns in
`design/packages/spacecdf-agents/src/spacecdf_agents/exporters/`; stdlib ReqIF round trip of the Chapter 2 seed set; problem
answers). The SysML listing was not parsed by the SysML v2 pilot implementation in this pass (no network route to its
release); the numbers are checked by the regex parser. Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 4.1 | Parts parsed; parts named in dryMass and load sums | 11; 11 / 11 | — | C | listing | completeness asserted (no missing, no duplicates) |
| 4.2 | Model dry mass; wet mass | 12.00; 12.40 | kg | C | part masses + 0.400 kg | node sum 11.23 + unallocated 0.77 = 12.0 (tcs.yaml, prop.yaml); largest part difference 0.000 kg |
| 4.3 | Model load; generation; ratio | 26.49 W; 45.1 W; 1.70 | — | C | part powers; O1 log | largest difference to power_budget.py lines 0.003 W; tool load 26.47 W; tool ratio 1.70 |
| 4.4 | SR-MASS-001 evaluation; excess | FALSE; 0.40 kg | — | C | allocation 12.00 kg (CDS) | = Ch 2 trace FAIL |
| 4.5 | SR-PWR-001 evaluation; 1.10 × load | TRUE; 29.14 W | — | C | — | — |
| 4.6 | Imager +0.200 kg: wet mass; excess | 12.60; 0.60 | kg | C | 4.2 + 0.2 | arithmetic |
| 4.7 | Images in memory; dump at HIGH; at LOW | 5000; 262.1 s; 2097 s (35.0 min) | — | C | payload.yaml, ttc.yaml | 262.1 = O1 log |
| 4.8 | Derived raw frame; ratio to image_size_mb | 100.7 MB; 25.2 | — | C | 8192 × 4 × 12 × 2048 / 8 | payload.yaml comment 100.7 MB |
| 4.9 | Readout / HIGH downlink ratio | 750 | — | C | 96 Mbit/s / 128 kbit/s | — |
| 4.10 | Fields kept (of 12): ReqIF / Capella / SysML v2 / ECSS-E-TM-10-25; typed | 12 / 5 / 2 / 3; 2 / 3 / 2 / 3 | — | C | exporter source audit | every entry backed by an asserted source pattern |
| 4.11 | Stdlib ReqIF round trip of 47 reqs: changed fields (str / JSON) | 127 in 47 reqs / 0 | — | C | seed set | JSON round trip identity |
| 4.12 | MBSE break-even (300 h / (6 − 2) h) | 75 | changes | A→C | [ASSUMPTION: problem data] | — |
| 4.13 | Changes and updates (×3) at 25.5 % volatility: 47 / 200 requirements | 12, 36 / 51, 153 | — | C | NUMBERS_ch02 2.23 | — |
| P4.3 | Imager current, imaging / standby, 5.0 V | 1.10 / 0.48 | A | C | eps.yaml 5.5 / 2.4 W | = NUMBERS_ch05 5.5 |

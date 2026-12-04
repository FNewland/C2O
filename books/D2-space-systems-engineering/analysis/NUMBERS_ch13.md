# NUMBERS — Chapter 13, Verification Planning and Close-out

Script: `analysis/ch13_verification.py` (run 2026-12-01; `python3 ch13_verification.py` runs `sim/tools/power_budget.py --profile all --report json` and stores the raw output in `ch13_power_budget_run.json`; `--cached ch13_power_budget_run.json` reuses it). Results: `ch13_results.json`. Configuration: `sim/configs/eosat1` at O1 number-log commit 2373ae0. Labels: C calculated, K read from config/tool, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 13.1 | VCD sample size; lines by level M/S/SS/I/O | 30; 3/17/3/4/3 | lines | A | D2 VCD (X-04 seed + 13 lines, EXTENSIONS_ch13) | counts asserted to sum to 30 |
| 13.2 | Lines using T/A/D/I/R; lines with two methods | 17/16/7/4/3; 17 | lines | C | as 13.1 | method count ≥ line count (multi-method lines) |
| 13.3 | Planned closure at CDR/QR/AR/ORR/CRR; cumulative | 8/2/10/7/3; 8/10/20/27/30 | lines | A | D2 verification plan | sum 30 asserted |
| 13.4 | Closed at CDR/QR/AR (cumulative, status at AR) | 6/8/14 | lines | C | as 13.1 | 14 closed + 6 open = 20 due by AR |
| 13.5 | Closed by AR as share of lines due | 14 of 20 = 70.0 | % | C | — | — |
| 13.6 | Closed with RFD / by operating rule / open NCR or finding / in-orbit | 1 / 1 / 6 / 3 | lines | C | — | status counts sum to 30 |
| 13.7 | power_budget.py exit status (gate: `nominal` ratio ≥ 1.10, no shed) | 0 (pass) | — | K | tool run 2026-12-01 | script re-applies the gate to the JSON |
| 13.8 | Worst-beta day and β; deepest-eclipse day and β | 345, −31.2; 95, −20.8 | day, ° | K | tool | as O1 number log |
| 13.9 | Worst-beta generation; loads quiescent/nominal/nominal imaging/manoeuvre/continuous | 45.07; 19.81/22.86/26.47/25.82/46.10 | W | K | tool | ratio = gen/load recomputed, agreement 1e-9 |
| 13.10 | Worst-beta ratios quiescent/nominal/nominal imaging/manoeuvre/continuous | 2.275/1.971/1.702/1.745/0.978 | — | C | — | continuous < 1 with 12 shed events, SoC min 40.0 % (limiting case = R-06) |
| 13.11 | Deepest-eclipse generation; nominal/nominal imaging/continuous load; ratios | 46.99; 22.93/26.39/46.57; 2.049/1.780/1.009 | W, — | K/C | tool | continuous: 0 shed, SoC min 54.6 % |
| 13.12 | Imaging duty keeping ratio 1.10 at worst beta (design); breakeven | 77.9; 95.5 | % | C | tool | recomputed (45.07/1.10 − 22.86)/(46.10 − 22.86) |
| 13.13 | Requirement case (`nominal_imaging`) passes 1.10 rule | yes (1.70 worst) | — | C | — | finding: tool gate does not test this profile (D2-DR, Appendix G) |
| 13.14 | Procedures LEOP/commissioning/nominal/contingency/emergency; total | 7/13/17/30/6; 73 | — | K | procedure_index.yaml | sum = 73 = O1 card count |
| 13.15 | Static audit: procedures scanned; findings | 73; 0 | — | K | sim/tools/procedure_audit.py (report redirected to a temp dir) | — |
| 13.16 | Separation timer; command-loss timeout | 1800 s (30.0 min); 86 400 s (24.0 h) | s | K | simulation.yaml; ttc.yaml | — |
| 13.17 | Separation timer minus CDS 45-minute rule | −900 | s | C | CDS Rev 14.1 rule as recorded in the series baseline | — |
| 13.18 | Success-run n for (R, C) = (0.90, 0.90), (0.95, 0.90), (0.99, 0.90), (0.90, 0.50) | 21.85→22, 44.89→45, 229.11→230, 6.58→7 | trials | C | n = ln(1−C)/ln R | binomial: R^n ≤ 1−C < R^(n−1) asserted; R^n = 0.0985, 0.0994, 0.0991, 0.4783 |
| 13.19 | Lower reliability bound after 5 / 1 successes at 90 % | 0.631 / 0.100 | — | C | R_L = (1−C)^(1/n) | limiting case n = 1 gives 1−C |
| 13.20 | ΔV capability mean Isp / BOL / EOL Isp; required; margin | 66.9 / 70.7 / 63.0; 64.1; 2.8 (4.3 % of requirement) | m/s | C | prop.yaml masses, Isp 208/220/196 s | series expansion x − x²/2 + x³/3 = 66.88 m/s |
| 13.21 | P13.3: lines due; closed; closed share; departures share | 136; 125; 91.9 %; 10.4 % | — | C | problem data | — |
| 13.22 | P13.4: decibel headroom 26 − 3 | 23 | dB | C | — | — |
| 13.23 | P13.7: trials for R = 0.98, C = 0.90 | 113.97 → 114 | trials | C | — | — |
| 13.24 | FlatSat start (PDR + 3 months) | October 2024 | — | A | X-07 | PDR 2024-07-15 |

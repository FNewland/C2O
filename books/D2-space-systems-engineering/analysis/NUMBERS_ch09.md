# Numbers for Chapter 9 — Technical Reviews from SRR to End of Life

Script: `analysis/ch09_reviews.py` (run 2026-12-01: `python3 ch09_reviews.py --json ch09_results.json`). It reruns
`00_baseline_check.py` for H1–H3 and reads `ch13_results.json` (Chapter 13's VCD sample) for 9B.
Labels: C calculated, K from config/baseline, A `[ASSUMPTION]` (teaching data set, EXTENSIONS_ch09).

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 9.1 | Review intervals KO→SRR, SRR→PDR, PDR→CDR, CDR→QR, QR→AR, AR→ORR, ORR→FRR, FRR→LRR, LRR→T0, T0→CRR, CRR→ELR, ELR→MCR | 70, 119, 245, 308, 112, 42, 35, 22, 2, 28, 704, 56 | d | C | X-07 milestones | sum KO→T0 = 955 d = 31.4 months = H6 6.1 |
| 9.2 | PDR→CDR / CDR→QR | 35.0 (8.0 months) / 44.0 (10.1 months) | weeks | C | X-07 | = H6 6.2 |
| 9.3 | PDR wet mass, margin vs 12.00 kg | 14.95; −24.6 | kg; % | C | H1 | = NUMBERS 1.6, 1.9 |
| 9.4 | Power margin vs GSFC Phase B threshold | 41.2 vs 15 | % | C | H2 | = NUMBERS 2.3 |
| 9.5 | ΔV margin EOSAT rule; ESA rule | +2.8 (+4.3 %); −7.2 (req 74.0) | m/s | C | H3 | = NUMBERS 3.4, 3.6 |
| 9.6 | Requirements; SR allocated; with method; TBD/TBC; share | 205; 88 % (44/50); 95.6 % (196/205); 11/7; 8.8 % | — | A/C | E9-1, X-04 sizes | counts sum to 205 |
| 9.7 | Risk bands at PDR | 1 critical, 3 high, 3 medium | — | C | X-09, D1 bands | scores 20,12,12,10,9,8,6 |
| 9.8 | Scorecard: must-pass fail / partial; outcome | 1 / 2; GO WITH ACTIONS | — | C | D1 Table 16.5.2 rule | rule stated in text |
| 9.9 | RIDs raised, withdrawn, rejected, valid (major/minor), closed at collocation, with action, to board | 64, 5, 4, 55 (8/47), 21, 34, 3 | — | A | E9-2 | 64−9 = 55; 21+34 = 55 |
| 9.10 | Expected open actions at CDR (closed form / MC) | 0.73 / 0.74 | — | C | τ 6 and 14 wk [A], 26 minor + 8 major actions, 35.0 wk | Monte Carlo 20 000 runs |
| 9.11 | Time to 90 % of actions closed | 18.3 | weeks | C | as 9.10 | limiting case τ→0 closes at once |
| 9.12 | P(≥1 major action open at CDR) | 0.496 (MC 0.494) | — | C | as 9.10 | Monte Carlo |
| 9.13 | Genesis AU CDR rate | 1.62 | min/chart | C | 148 charts, 4 h (GENESIS-MIB RC 3.2) | 240/148 by hand |
| 9.14 | EOSAT-1 PDR reading effort single / double; per reviewer; per day | 82 / 164 h; 13.7 / 27.3 h; 1.8 h/day | — | C | 820 pages, 6 min/page, 6 reviewers, 15 days [A, E9-4] | dimensional: pages × min / 60 = h |
| 9.15 | NCRs raised (major); open at QR (major); open at AR (major) | 27 (5); 11 (3); 6 (2) | — | A | E9-3 | matches 6 open-NCR requirements of Ch 13 sample at AR |
| 9.16 | VCD sample closures QR / AR | 8 of 10 / 14 of 20 planned | — | K | ch13_results.json | Chapter 13 70 % |
| 9.17 | LEOP + commissioning duration; CRR slack worst case | 15–31 d; −3 d | d | C | O1 Table 12.2; CRR T0+28 d | 1+14, 3+28 by hand |
| P2 | Review reading hours; days | 280; 22.4 (→23) | h; d | C | problem data | — |
| P3 | Open actions at QR; P(major open) | 0.16; 0.144 | — | C | problem data | — |
| P5 | CDR mass margin vs 14.95 kg | 5.9 | % | C | H1 Phase C 14.06 kg | — |
| P7 | Genesis redesign reading | 90 | h | C | 3 × 300 × 6/60 | — |
| P8 | ΔV above policy / bare burn | +3 / +6.7 | m/s | C | 41, 38, 34.3 | — |
| 9.18 | P(one major action open at CDR) | 8.2 % | — | C | e^(−35/14) | — |

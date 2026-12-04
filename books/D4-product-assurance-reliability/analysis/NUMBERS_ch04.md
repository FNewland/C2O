# NUMBERS — Chapter 4 (Reliability prediction and its limits)

Script: `analysis/ch04_prediction.py` (imports `ch03_rbd_eosat1.py`; sections 4A–4H). Run of 2026-12-01.

| # | Quantity | Value | Label | Section | Independent check |
|---|---|---|---|---|---|
| 4.1 | Predicted R(1 y), R(3 y) | 0.930, 0.830 | [C] | 4A | ch03 3A |
| 4.2 | GSFC Weibull R(1 y); KM | 0.251; 0.34 | [C]/[S] | 4A | ch02 2C |
| 4.3 | Including launch success 0.646: Weibull, KM | 0.162, 0.220 | [C] | 4A | Products by hand |
| 4.4 | KM one-year unreliability / predicted | 9.4 | [C] | 4A | 0.66/0.070 |
| 4.5 | Jacklin 2009–2016: 163/383; Wilson; CP | 0.426; [0.377, 0.476]; [0.376, 0.477] | [C] | 4B | NUMBERS.md H4 (bisection CP) agrees; here CP via beta quantiles |
| 4.6 | Jacklin 2000–2008: 40/139; Wilson; CP | 0.288; [0.219, 0.368]; [0.214, 0.371] | [C] | 4B | 40/140 = 0.286 reproduces the published 28.6 % (count to be checked, CHANGES_ch04) |
| 4.7 | Rise; pooled; z; p; Fisher p | 0.138; 0.389; 2.85; 0.0043; 0.0045 | [C] | 4B | Two methods agree |
| 4.8 | Partial as success: 146/383; Wilson | [0.334, 0.431] | [C] | 4B | 0.382 × 383 = 146.3 |
| 4.9 | Equal apportionment target | 0.9635 | [C] | 4C | 0.80^(1/6) |
| 4.10 | Table 4.2 values | see table | [C] | 4C | Product of ARINC targets 0.8000; product of predictions 0.8303 = ch03 |
| 4.11 | Equal shortfalls EPS, AOCS | 0.0141, 0.0389 | [C] | 4H | – |
| 4.12 | Tier-2 chain: λ sum; MTBF; R(3 y); no prop; R(1 y) | 16.6 per 1e6 h; 60 241 h; 0.646; 0.718; 0.865 | [C] | 4D | Rates copied from design/.../tier2/reliability.py |
| 4.13 | RBD − Tier-2; without propulsion | 0.184; 0.112 | [C] | 4H | – |
| 4.14 | Table 4.1 acceleration factors | see table | [C] | 4E | AF = 1 at 25 °C; hand check 7.73 at 0.5 eV, 60 °C (4H) |
| 4.15 | PDM 750 FIT at 15 °C / 60 °C (0.5 eV) | 382 / 5794 FIT | [C] | 4E | – |
| 4.16 | R(3 y) with avionics at 60 °C, Ea 0.3 / 0.5 / 0.7 eV | 0.7724 / 0.6433 / 0.3567 | [C] | 4E, 4H | Monotonic in Ea |
| 4.17 | Exponential median matched to R(365) = 0.34 | 235 d | [C] | 4H | 365 ln2 / (−ln 0.34) |
| 4.18 | Gamma update: posterior mean; 90 % upper; prior 90 %; MLE | 2221; 3941; 3890; 2852 FIT | [C] | 4F | Mean between prior and MLE; scipy gamma quantiles |
| 4.19 | Posterior mean with prior shape 10 | 2056 FIT | [C] | 4H | – |
| 4.20 | 13 of 13 success lower bound 90 % / 60 % | 0.838 / 0.932 | [C] | 4G | (1 − C)^(1/13) |

Assumptions: planning rate reference temperature 25 °C `[ASSUMPTION]`; activation energies 0.3/0.5/0.7 eV as a sensitivity `[ASSUMPTION]`; gamma prior shape 2 and the 40 unit-year field record are illustrative `[ASSUMPTION]`; Jacklin 2000–2008 count 40 of 139 (see CHANGES_ch04.md).

- Review 2026-12-03: added 4B sensitivity `2009-2016 (Table 3)`: 160/383 = 0.418, Wilson [0.369, 0.468], Clopper–Pearson [0.368, 0.469]; rise test z = 2.70, p = 0.0069 (count from the report's Table 3 summed by period; text §4.5 and Problem 4.1). The `40/140` case is no longer quoted in the text (Table 3 confirms n = 139).

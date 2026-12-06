# L1 — Numbers, Chapter 9 (Launch licensing and national regimes compared)

Script: `analysis/ch09_regimes.py` (rerun 2026-12-04 on the iodine baseline; output `analysis/ch09_regimes.json`). Inputs: `sim/configs/eosat1/` (geometry.yaml, prop.yaml, mission.yaml), `analysis/00_baseline_check.json` (H3, H4, H5), `analysis/ch10_insurance_mpl.json` (E_c), `analysis/ch12_debris.json` (D3 disposal variants, D8), `analysis/ch13_ops_calendar.json`. Labels: C calculated, A assumed, R read.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Smallest dimension | 10.0 | cm | R | geometry.yaml bus size_m [0.100, 0.226, 0.366] | equals ISED D9 / §25.122(c)(11) limit exactly (ch12 D9 also 10.0) |
| Wet mass | 12.378 | kg | C | prop.yaml 12.0 + 0.378 iodine | series baseline 12.378 kg; ratio to 180 kg 0.0688 |
| Wet mass / 180 kg | 0.0689 (6.9 %) | – | C | as above | 12.4/180 by hand |
| Total in-orbit lifetime, 2-yr active, mean / solar min | 3.46 / 6.17 | yr | C | active 2.0 yr (prop.yaml dV budget) + H4 residual 1.46 / 4.17 | direct sum asserted in script; Ch 13 calendar gives 6.21 yr T-0→re-entry (solar min), the 0.04 yr difference = 14 days EOO→decommissioning |
| Total in-orbit lifetime, 3-yr design life, mean / solar min | 4.46 / 7.17 | yr | C | eps.yaml design_life_years 3.0 + H4 | direct sum |
| Failed disposal (natural decay) mean / solar min | 4.95 / 14.15 | yr | R | H4 | limiting case: exceeds disposal case, as it must |
| Max active phase for 6-yr total, solar min / mean | 1.83 / 4.54 | yr | C | 6 − 4.17; 6 − 1.46 | by hand |
| Overshoot of 6 yr, 2-yr active / 3-yr design | 0.17 / 1.17 | yr | C | 6.17 − 6; 7.17 − 6 | by hand |
| Margin to 5-yr rule after disposal, solar min | 0.83 | yr | C | 5 − 4.17 | matches H4 and ch12 D1 (0.831) |
| Disposal for 4.0-yr residual (solar min): perigee / dV | 386.5 / 35.31 | km / m/s | R | ch12_debris.json D3 | Ch 12 owns |
| dV increase over 34.32 m/s plan | 0.99 | m/s | C | 35.31 − 34.32 | by hand |
| Active phase allowed with 4.0-yr residual | 2.0 | yr | C | 6 − 4.0 | by hand |
| Casualty expectation (screening) | 2.686 × 10⁻⁵ (1 in 37 224) | – | C/A | ch10 / ch12 D8 (assumed component list) | second implementation in ch10 |
| Surviving mass; counted pieces; 0.36 m² floor | 0.325; 6; 2.16 | kg; –; m² | C | ch10 json | DCA 2.314 m² > 2.16 m² |
| Worst PFD excess at NOMINAL | 24.8 | dB | R | H3 | NUMBERS.md H3 |
| UK orbital application latest (6 mo / 12 mo) | 2026-02-20 / 2025-08-20 | date | C | T-0 2026-08-20, CAP2602 | 181 days / 365 days (Feb 2026 has 28 days; no 29 Feb in interval) |
| ISED / RSSSA application latest | 2026-02-15 / 2025-12-23 (186 / 240 days) | date | R | H5 | H5 |
| NOAA complete application (60 d) / FAA MPL request (90 d) | 2026-06-21 / 2026-05-22 | date | C | T-0 − 60 d, − 90 d | day subtraction |
| Payload data to provider (MPL request − 30 d) | 2026-04-22 | date | C/A | [ASSUMPTION: provider needs 30 days] | day subtraction |
| UK novel before UK standard; RSSSA before UK standard | 184; 59 | days | C | dates above | day subtraction |
| UK fees: one operator licence + procurer; per-satellite licences + procurer; single joint licence | 13 000; 19 500; 6 500 | GBP | C | CAP2602 £6 500 per licence | multiples of 6 500 |
| Bill C-28 first → second reading | 219 | days | C | LEGISinfo 2026-04-21, 2026-11-26 | month-by-month sum 9+31+30+31+31+30+31+26 = 219 |
| TC interim approach announced → 1 Dec 2026 | 1 411 (3.86) | days (yr) | C | TC-2023 2023-01-20 | /365.25 |
| Jurisdiction trade CA / US / UK | 3.95 / 2.70 / 2.65 | – | C/A | scores (book's judgement) and weights [ASSUMPTION] in script | weights sum to 1.00 asserted; sensitivity with eligibility weight 0: 3.50 / 3.43 / 3.36 |

§25.122 test results (Table 9.5): (b) pass; (c)(2) fail at 6.17 and 7.17 yr (solar min), pass at 4.46 yr (mean); (c)(3) pass; (c)(8) fail (E_c ≠ 0); (c)(11) pass at the limit; (c)(12) pass.

# Numbers — Chapter 13 (Responsible space and governance)

Script: `analysis/ch13_obligations.py` (output `ch13_obligations.json`), run 2026-12-03, Python 3, numpy/scipy;
imports the integrator and constants of `00_baseline_check.py` through `_l2base.py`. Reads
`ch03_lifetime.out.json` for the dated ensemble. Labels: [C] configuration, [D] derived, [A] assumption.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Launch date | 2026-08-20 | [A] X-ch13-1 | orbit.yaml `t0_epoch` taken as launch |
| Active phase | 2.0 yr | [C] | prop.yaml Δv budget |
| Design life | 3.0 yr | [C] | eps.yaml `design_life_years` |
| Disposal campaign | 10 days | [A] | six NOM-014 burns, depletion, GPS check |
| Passivation and shutdown | 2 days | [A] | EOL-001, EOL-002 |
| ISED notice / report | 6 months before / 60 days after decommissioning | quoted | O1 Table 19.2 |
| ISED D19 applicability | launches from 2028-04-01 (about April 2028) | quoted | O1 §19.4.1; ISEDSMSE00926 |
| FCC applicability | launches after 2024-09-29 | quoted | FCC2274 |
| Unit reliabilities | 0.960, 0.980, 0.990, 0.995, 0.995, 0.998 | [A] X-6 | Chapter 6 WE 6.5 |

## Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| ISED notice due | 2028-02-18 | date | timeline | EOOL − 182.6 days |
| End of operational life | 2028-08-19 | date | timeline | t0 + 2 × 365.25 days |
| Decommissioning | 2028-09-21 | date | timeline | EOOL + 33 days (31-day campaign + 2 days) |
| Final report due | 2028-11-20 | date | timeline | decommissioning + 60 days |
| Re-entry, mean / solar minimum (×0.35) | 2030-02-03 / 2032-10-20 | date | timeline | EOOL + 1.46 / 4.17 yr (H3) |
| Five-year deadline | 2033-08-19 | date | timeline | EOOL + 5 yr |
| Re-entry without disposal, mean / solar minimum | 2033-08-01 / 2042-10-12 | date | timeline | EOOL + 4.95 / 14.15 yr (H1) |
| Margin to deadline at solar minimum | 303 days = 0.83 yr | — | margin_to_5yr_deadline_* | 5 − 4.17 = 0.83 yr (same quantity from lifetimes) |
| Months between launch and D19 | 20 (1 April 2028) or 22 (23 June 2028) | months | eosat1_launch_months_before_d19, eosat1_launch_months_before_d19_late | calendar count; two candidate dates, L1 §12.2.4 |
| Dated ensemble re-entry p50 / p90 | 2033-03-26 / 2034-01-16; p90 150 days past deadline | date | ch03_ensemble_dates | EOOL + 4.60 / 5.41 yr (Ch 3 L7) |
| P(disposal), six-unit model | 0.92 (0.9203) | — | zero_debris | product by hand |
| Common unreliability reduction for 0.99 | 8.2 | × | zero_debris | product of new unit reliabilities = 0.9900 (check_product_needed) |
| Propulsion / AOCS reliability needed for 0.99 | 0.9951 / 0.9976 | — | units_needed_for_0p99 | 1 − 0.040/8.17; 1 − 0.020/8.17 |
| Passive backup reliability for 0.99 | 0.875 | — | backup_reliability_needed_for_0p99 | 1 − (1 − 0.92)(1 − 0.875) = 0.990 (check_backup) |
| Targeting burn, 390 → 50 km perigee from 513 km apogee | 99.0 | m/s | controlled_reentry | linearised 93.8 m/s (first-order, low as expected); 133.4 m/s from circular 513 km in Ch 6 |
| Ratio of targeting burn to capability; arcs | 0.28; about 1 320 (former 1.48 of 66.9 m/s) | — | controlled_reentry | 99.0/354.3; 99.0/(0.964 × 0.0776) |
| Altitude meeting 5 yr by natural decay at ×0.35 / mean (B 77.9) | 452.8 / 513.6 | km | natural_5yr_altitude_km | bisection on the H1 integrator; consistent with H1a 4.95 yr at 513 km |
| Propulsion module dry share | 9.6 | % | prop_dry_share | 1.15/12.0 |
| Problem 1: 3-yr EOOL / notice / deadline / re-entry | 2029-08-20 / 2029-02-18 / 2034-08-20 / 2033-10-21 | date | problems | t0 + 3 yr etc. |
| Problem 3: period from TLE / disposal orbit / circular 513 km | 94.49 / 93.62 / 94.88 | min | problems | 1440/15.24; Kepler |
| Problem 5: overrun of deadline, solar min / mean | 9.15 / −0.05 | yr | problems | 14.15 − 5; 4.95 − 5 |
| Problem 10: decommissioning to solar-min re-entry | 4.14 | yr | problems | dates |

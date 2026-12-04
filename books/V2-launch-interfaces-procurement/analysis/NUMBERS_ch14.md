# V2 Chapter 14 — numbers log

Script: `analysis/ch14_registration.py` (run 2026-12-03; Python 3, numpy, scipy, sgp4 2.27, PyYAML). Inputs from `sim/configs/eosat1/` unless stated. Every value below is printed by the script and matches the chapter text.

## Assumptions

- Heights above the 6378.137 km equatorial radius.
- [ASSUMPTION] ISED application at L-12 months; provider document deadline L-90 d; debris assessment L-180 d; CDR at L-285 d.
- Launch service agreement at L-15 months from Chapter 6.
- Residual lifetimes and natural decay quoted from `prop.yaml` comments (S5/L2 own them).

## Values

| Key | Value | Unit | Inputs / note | Independent check |
|---|---|---|---|---|
| A.EOSAT1.nodal_period_sgp4 | 94.55 | min | mean interval between ascending nodes, SGP4, 1 day |  |
| A.EOSAT1.period_from_n | 94.49 | min | 1440 / mean motion (TLE) |  |
| A.EOSAT1.nodal_period_J2_kozai_n | 94.61 | min | first-order J2 draconitic period, TLE n taken as the unperturbed mean motion (approximate check) |  |
| A.EOSAT1.nodal_period_secular | 94.55 | min | 2 pi /(Mdot + argp-dot), SGP4 secular rates (check, no periodic terms) |  |
| A.EOSAT1.inclination | 97.39 | deg | TLE |  |
| A.EOSAT1.apogee_sgp4 | 502 | km | max |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.EOSAT1.perigee_sgp4 | 485.5 | km | min |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.EOSAT1.apogee_mean_elem | 494.6 | km | a(1+e) - Re, Kepler a, TLE e |  |
| A.EOSAT1.perigee_mean_elem | 493 | km | a(1-e) - Re |  |
| A.EOSAT1.mean_radius_minus_6371 | 502.4 | km | mean |r| - 6371 km (spherical-Earth convention of orbit.yaml) |  |
| A.EOSAT1.mean_geodetic_alt | 505.8 | km | WGS-84 geodetic height averaged over 1 day (series baseline: 505.8 km) |  |
| A.EOSAT1.geodetic_alt_range | [495.9, 523.0] | km | min / max |  |
| B.disposal_dv[Re=6371.0] | 34.4 | m/s | prop.yaml formula, retrograde at r1 | small-burn approximation 34.0 m/s; prop.yaml 34.3 m/s |
| B.disposal_dv[Re=6378.137] | 34.3 | m/s | prop.yaml formula, retrograde at r1 | small-burn approximation 34.0 m/s; prop.yaml 34.3 m/s |
| B.disposal_dv_linear | 34 | m/s | dv ~ (v/4) * (ra - rp)/a for a small perigee drop (check) |  |
| B.disposal_dv_config | 34.3 | m/s | prop.yaml comment |  |
| B.residual_life_solmin | 4.2 | yr | prop.yaml comment (513 x 390 km, CIRA-72 x 0.35) |  |
| B.residual_life_sustained_F70 | 7.2 | yr | prop.yaml comment, NRLMSIS 2.1 sustained F10.7 = 70 |  |
| B.natural_decay_solmin | 14.2 | yr | prop.yaml comment, no disposal burn |  |
| C.RSSSA_decision_window | 180 | d | RSSSR s. 7 | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.ISED_operational | 60 | d before launch | N2 cl. 9 | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_launch_report | 45 | d before launch | RSSSR s. 22(1) | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_post_report | 21 | d after operational | RSSSR s. 23(1) | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.ISED_LEO_disposal | 5 | yr | N2 cl. 15: LEO NGSO re-entry no later than 5 years after end of life, >= 90 % success | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.ISED_decom_notice | 6 | months | N2 cl. 19.3 | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_latest_complete_application | -225 | d | licence must exist to file the s.22 launch report at L-45; s.7 decision window 180 d | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_latest_months | 7.4 | months before launch |  | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| A.EOSAT1.nodal_minus_1440_over_n | 3.6 | s | nodal period - 1440/n |  |
| A.P1.nodal_period_sgp4 | 92.84 | min | mean interval between ascending nodes, SGP4, 1 day |  |
| A.P1.period_from_n | 92.9 | min | 1440 / mean motion (TLE) |  |
| A.P1.nodal_period_J2_kozai_n | 92.83 | min | first-order J2 draconitic period, TLE n taken as the unperturbed mean motion (approximate check) |  |
| A.P1.nodal_period_secular | 92.84 | min | 2 pi /(Mdot + argp-dot), SGP4 secular rates (check, no periodic terms) |  |
| A.P1.inclination | 51.64 | deg | TLE |  |
| A.P1.apogee_sgp4 | 424.1 | km | max |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.P1.perigee_sgp4 | 407.4 | km | min |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.P1.apogee_mean_elem | 420.1 | km | a(1+e) - Re, Kepler a, TLE e |  |
| A.P1.perigee_mean_elem | 413.3 | km | a(1-e) - Re |  |
| A.P1.mean_radius_minus_6371 | 423.4 | km | mean |r| - 6371 km (spherical-Earth convention of orbit.yaml) |  |
| P7.RSSSA_complete | 2027-01-19 | date | L-225 d for launch 2027-09-01 | calendar arithmetic (datetime) |
| P7.ISED_operational | 2027-07-03 | date | L-60 d for launch 2027-09-01 | calendar arithmetic (datetime) |
| P7.RSSSA_launch_report | 2027-07-18 | date | L-45 d for launch 2027-09-01 | calendar arithmetic (datetime) |

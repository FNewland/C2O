# NUMBERS — Chapter 1 (V2)
Script(s): `analysis/ch01_launch_trade.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Assumptions: trade scores 1-5 are author judgement from the cited sources [ASSUMPTION, Table 1.5]; weights 0.25/0.15/0.20/0.20/0.10/0.10 agreed before scoring; schedule-risk p = 0.3 per quarter (problem only); 12U mass 24 kg (problem only). Constants: mu = 398600.4418 km3/s2, R_E = 6378.137 km, J2 = 1.08263e-3.
Independent checks: Hohmann vs linear dv = v dr/(2r) (63.1 = 63.1 m/s); node-rate sensitivities analytic vs finite difference (4.805 vs 4.804 deg/yr; -1.814 vs -1.808 deg/yr); LTAN of the configured TLE 10.078 h gives |beta| 20.7-31.2 deg against O1 NUMBER_LOG 20.8-31.2 deg (SGP4 + conical shadow); trade winner stable in 12/12 one-at-a-time +-20 % weight changes and in 93.4 % / 98.4 % of 20 000 random weight sets; expected slip truncated 1.28 vs untruncated closed form 1.29 months.

## Output of `ch01_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| orbit.v_circ_513 | 7605.4 | m/s | circular speed at 513 km |
| iss.hohmann_380_to_513 | 74.5 | m/s | [JSSOD] release orbit 380-420 km |
| iss.hohmann_400_to_513 | 63.1 | m/s | [JSSOD] release orbit 380-420 km |
| iss.hohmann_420_to_513 | 51.8 | m/s | [JSSOD] release orbit 380-420 km |
| iss.check_linear_400 | 63.1 | m/s | dv ~ v dr/(2r) at mean radius |
| iss.plane_change_513 | 5918.0 | m/s | 2 v sin(di/2), di = 45.79 deg at 513 km |
| iss.plane_change_ratio_to_vcirc | 0.778 | - |  |
| prop.capability_ideal | 354.3 | m/s | Isp g0 ln(m_wet/m_dry), prop.yaml isp_s 1165 s; header quotes 354 m/s |
| prop.capability_usable | 326.9 | m/s | prop.yaml header: after a 5 % residual and 848 x 12 mg start-up losses |
| prop.total_required | 65.76 | m/s | prop.yaml header |
| prop.disposal | 35.6 | m/s | prop.yaml header: 513 km -> 390 km perigee, 34.32 / 0.964 |
| prop.margin_usable | 261.1 | m/s | usable capability - total required |
| prop.biasing_line | 3.0 | m/s | SMA/LTAN biasing allocation, prop.yaml header |
| prop.dv_per_20min_arc | 0.0776 | m/s | 0.8 mN x 1200 s / 12.378 kg; prop.yaml quotes 0.078 |
| prop.cycles_budgeted | 848 | - | prop.yaml header (109 in the published ground qualification) |
| iss.raise400_fraction_of_capability | 19.3 | % | of the usable 326.9 m/s |
| iss.raise400_arcs | 814 | arcs | 20-min arcs, one per orbit; arc efficiency not applied (lower bound) |
| iss.raise400_days | 54.0 | days | at one arc per orbit of the 513 km period |
| iss.plane_change_over_capability | 18.0 | x | against the usable capability |
| sso.node_rate | 0.9776 | deg/day | J2 secular, circular; Sun 0.9856 |
| sso.node_drift_per_0.1deg_inc | 4.805 | deg/yr | d(Omega_dot)/di = 1.5 n J2 (R/a)^2 sin i |
| sso.ltan_drift_per_0.1deg_inc | 19.2 | min/yr | 15 deg of node = 1 h |
| sso.ltan_drift_per_0.1deg_inc_3yr | 57.7 | min | design life 3 yr |
| sso.node_drift_per_10km | -1.814 | deg/yr | Omega_dot ~ a^-7/2 |
| sso.ltan_drift_per_10km | -7.3 | min/yr |  |
| sso.ltan_drift_per_10km_3yr | -21.8 | min | design life 3 yr |
| sso.check_fd_inc | 4.804 | deg/yr | finite difference |
| sso.check_fd_alt | -1.808 | deg/yr | finite difference |
| sso.dv_fix_0.1deg_inc | 13.3 | m/s | 2 v sin(0.05 deg) |
| sso.dv_fix_10km | 5.52 | m/s | Hohmann 503 -> 513 km |
| sso.arcs_fix_0.1deg_inc | 171 | arcs | 20-min arcs; lower bound, cross-track arcs centred on the nodes |
| sso.arcs_fix_10km | 71 | arcs | 20-min arcs; lower bound |
| sso.dv_fix_0.1deg_inc_pct_usable | 4.1 | % | of 326.9 m/s |
| sso.dv_fix_10km_pct_usable | 1.7 | % | of 326.9 m/s |
| sso.arcs_fix_0.1deg_inc_pct_cycles | 20.0 | % | of the 848 budgeted firing cycles |
| beta.ltan_of_config_tle | 10.078 | h | RAAN 120.0 deg vs mean-Sun RA 148.84 deg |
| beta.shadow_limit | 67.8 | deg | beta* = asin(R/r): no eclipse above |
| beta.range_LTAN_9.0 | [34.8, 46.5] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.314-0.347 |
| beta.range_LTAN_9.5 | [28.4, 39.4] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.337-0.358 |
| beta.range_LTAN_10.0 | [21.8, 32.3] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.352-0.366 |
| beta.range_LTAN_10.078 | [20.7, 31.2] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.354-0.367 |
| beta.range_LTAN_10.5 | [15.0, 25.2] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.363-0.372 |
| beta.range_LTAN_11.0 | [8.1, 18.1] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.370-0.375 |
| beta.range_LTAN_12.0 | [0.0, 6.0] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.376-0.376 |
| beta.check_O1_10h | [20.8, 31.2] | deg | O1 NUMBER_LOG (SGP4 + conical): 20.8-31.2 |
| price.reference_per_kg | 7000 | USD/kg | [SOA26]: from about $350k for about 50 kg |
| price.eosat1_at_ref_rate | 86.6 | kUSD | 12.378 kg x reference rate |
| price.slot_16kg_at_ref_rate | 112.0 | kUSD | if priced on the 6UXL slot allowance, not the actual mass |
| prob.price_6U_12kg | 84.0 | kUSD |  |
| prob.price_12U_24kg | 168.0 | kUSD |  |
| trade.score[Rideshare] | 4.25 | of 5 |  |
| trade.score[Dedicated] | 3.5 | of 5 |  |
| trade.score[ISS] | 2.2 | of 5 |  |
| trade.score[Rideshare+OTV] | 3.45 | of 5 |  |
| trade.score[Secondary] | 2.95 | of 5 |  |
| trade.winner | Rideshare | - |  |
| trade.margin_to_second | 0.75 | points | second: Dedicated |
| trade.oat_flips | 0 | of 12 | [] |
| trade.win_fraction_dirichlet20 | {'Rideshare': 0.984, 'Dedicated': 0.016, 'ISS': 0.0, 'Rideshare+OTV': 0.0, 'Secondary': 0.0} | - |  |
| trade.win_fraction_uniform | {'Rideshare': 0.934, 'Dedicated': 0.064, 'ISS': 0.0, 'Rideshare+OTV': 0.002, 'Secondary': 0.0} | - |  |
| trade.price_weight_breakeven_vs_dedicated | 0.015 | - | below this price weight the dedicated launcher outscores the rideshare |
| trade.orbit_weight_where_winner_changes | 0.572 | - | new winner Dedicated |
| prob.3U_scores | {'Rideshare': 4.4, 'Dedicated': 3.0, 'ISS': 3.2, 'Rideshare+OTV': 3.5, 'Secondary': 3.25} | of 5 | ISS gate removed (3U fits J-SSOD, 1.33 kg/U), orbit score 2 |
| prob.sched_P_on_time | 0.7 | - | p = 0.3 per quarter |
| prob.sched_P_slip_ge_2q | 0.09 | - |  |
| prob.sched_expected_slip_untruncated | 1.29 | months | dT p/(1-p) |
| prob.sched_expected_slip | 1.28 | months | truncated at 4 quarters |
| prob.ltan_tolerance_note | see beta.range_LTAN_* | - |  |

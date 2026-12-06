# EOSAT-1 wing and battery sizing with the arc-campaign load

## Wing sizing

| load | W | case | P_SA sunlit W | body sunlit W | wing area m2 | configured/required |
|---|---|---|---|---|---|---|
| nominal | 22.90 | worst_beta | 36.46 | 15.93 | 0.0893 | 2.686 |
| nominal | 22.90 | max_eclipse | 37.20 | 15.69 | 0.0860 | 2.791 |
| nominal_imaging | 26.50 | worst_beta | 42.19 | 15.93 | 0.1143 | 2.100 |
| nominal_imaging | 26.50 | max_eclipse | 43.04 | 15.69 | 0.1094 | 2.194 |
| arc_campaign | 39.20 | worst_beta | 62.41 | 15.93 | 0.2022 | 1.187 |
| arc_campaign | 39.20 | max_eclipse | 63.67 | 15.69 | 0.1919 | 1.251 |

## Battery sizing

| case | P_ecl W | t_ecl min | DoD % | fade | E Wh |
|---|---|---|---|---|---|
| A_dod35 | 22.90 | 34.94 | 35.00 | 0 | 38.10 |
| B_cycle_life | 22.90 | 34.94 | 17.32 | 0 | 77.02 |
| B_cycle_life_fade20 | 22.90 | 34.94 | 17.32 | 0.2 | 96.27 |
| C_safe_cold | 19.50 | 34.94 | 35.00 | 0 | 32.45 |

## Methods

- `wing_sizing`: benchmarked (see VALIDATION.md)
- `battery_sizing`: benchmarked (see VALIDATION.md)
- `cycle_life`: benchmarked (see VALIDATION.md)

## Checks

- **pass** configured wing area / required: 1.187 vs 1.0

## Values

```yaml
wing_area_worst_beta_nominal_m2: 0.0893356431608552
configured_ratio_worst_beta_nominal: 2.6864977013470748
wing_area_max_eclipse_nominal_m2: 0.0860048465229084
configured_ratio_max_eclipse_nominal: 2.790540413743697
wing_area_worst_beta_nominal_imaging_m2: 0.11427311582877821
configured_ratio_worst_beta_nominal_imaging: 2.1002315221683934
wing_area_max_eclipse_nominal_imaging_m2: 0.10938828627018567
configured_ratio_max_eclipse_nominal_imaging: 2.194019196966003
wing_area_worst_beta_arc_campaign_m2: 0.20224697774061776
configured_ratio_worst_beta_arc_campaign: 1.1866679180135913
wing_area_max_eclipse_arc_campaign_m2: 0.191879865378636
configured_ratio_max_eclipse_arc_campaign: 1.2507826161249835
max_load_worst_beta_W: 44.650066329640445
max_load_max_eclipse_W: 46.608340539679645
battery_A_dod35_Wh: 38.10385035787128
battery_B_cycle_life_Wh: 77.01648620230661
battery_B_cycle_life_fade20_Wh: 96.27060775288325
battery_C_safe_cold_Wh: 32.446510130065064
cycles_required: 16699.23
dod_allowed_NMC: 0.17316224464231048
```

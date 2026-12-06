# EOSAT-1 energy balance over the year, end of life, nominal operations

## Sizing cases

| case | beta deg | f_ecl | gen EOL W | gen/load | margin Wh/orbit | eclipse DoD % | SoC min % | V min | wing area needed m2 | note |
|---|---|---|---|---|---|---|---|---|---|---|
| worst_beta | -30.66 | 0.3576 | 45.67 | 1.994 | 35.86 | 12.89 | 86.95 | 32.31 | 0.0893 | day 343 (2027-07-29) |
| max_eclipse | -20.62 | 0.3698 | 47.71 | 2.083 | 39.07 | 13.34 | 86.61 | 32.28 | 0.0860 | day 95 (2026-11-23) |

## Energy balance over the year

| quantity | value |
|---|---|
| generation EOL, minimum over the year (W) | 45.67 (day 343) |
| closure ratio gen/load, minimum | 1.994 |
| GSFC power margin (available - load)/available, minimum | 49.9 % |
| eclipse DoD, maximum (with fade) | 13.34 % (13.34 %) |
| cycles per year / required over 3 yr | 5566 / 16699 |
| NMC cycle life at max DoD / ratio to required | 27285 / 1.63 |
| NMC allowable DoD for the required cycles | 17.32 % |
| OCV at end of longest eclipse from the taper knee | 31.36 V |

## Methods

- `k_stack`: benchmarked (see VALIDATION.md)
- `orbit_average`: benchmarked (see VALIDATION.md)
- `soc_stepping`: benchmarked (see VALIDATION.md)
- `cycle_life`: benchmarked (see VALIDATION.md)

## Checks

- **pass** generation/load ratio over the year: minimum 1.994 vs 1.1
- **pass** eclipse depth of discharge: 13.34 % vs 35 %
- **pass** NMC cycle life against the mission: 1.63 vs 1.0 (screening fit, engineering estimate)
- **pass** minimum battery voltage: 32.28 vs 28.40

## Values

```yaml
period_min: 94.48818897637794
K_EOL_W_m2: 267.18462671278064
load_W: 22.9
eclipse_load_W: 22.9
gen_EOL_min_W: 45.66910652920668
gen_EOL_min_day: 343.0
margin_ratio_min: 1.9942841279129555
margin_Wh_orbit_min: 35.85686067591603
gsfc_margin_min: 0.49856693637404964
dod_max: 0.13336347625254946
dod_max_faded: 0.13336347625254946
eclipse_energy_max_Wh: 13.336347625254946
cycles_per_year: 5566.41
cycles_required: 16699.23
cycle_life_at_dod: 27284.69411860055
cycle_life_ratio: 1.6338893540960002
dod_allowed: 0.17316224464231048
ocv_eclipse_end_from_taper_V: 31.359710627974426
gen_EOL_worst_beta_W: 45.66910652920668
margin_W_worst_beta: 22.76910652920668
margin_Wh_orbit_worst_beta: 35.85686067591603
gsfc_margin_worst_beta: 0.49856693637404964
dod_worst_beta: 0.12894590912214457
wing_area_required_worst_beta_m2: 0.0893356431608552
soc_min_worst_beta: 0.8695155032652181
v_min_worst_beta_V: 32.31195180372662
soc_swing_worst_beta: 0.1291305555555451
gen_EOL_max_eclipse_W: 47.708516592209506
margin_W_max_eclipse: 24.808516592209507
margin_Wh_orbit_max_eclipse: 39.068530066471666
gsfc_margin_max_eclipse: 0.5200018437852788
dod_max_eclipse: 0.13336347625254946
wing_area_required_max_eclipse_m2: 0.0860048465229084
soc_min_max_eclipse: 0.8660763381567796
v_min_max_eclipse_V: 32.278899653070184
soc_swing_max_eclipse: 0.13294722222221145
```

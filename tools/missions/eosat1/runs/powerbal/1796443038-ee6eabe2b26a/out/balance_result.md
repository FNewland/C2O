# EOSAT-1 energy balance during a disposal campaign: one 20 min arc per orbit

## Sizing cases

| case | beta deg | f_ecl | gen EOL W | gen/load | margin Wh/orbit | eclipse DoD % | SoC min % | V min | wing area needed m2 | note |
|---|---|---|---|---|---|---|---|---|---|---|
| worst_beta | -30.66 | 0.3576 | 45.67 | 1.165 | 10.19 | 22.07 | 75.94 | 31.23 | 0.2022 | day 343 (2027-07-29) |
| max_eclipse | -20.62 | 0.3698 | 47.71 | 1.217 | 13.40 | 22.83 | 75.91 | 31.22 | 0.1919 | day 95 (2026-11-23) |

## Energy balance over the year

| quantity | value |
|---|---|
| generation EOL, minimum over the year (W) | 45.67 (day 343) |
| closure ratio gen/load, minimum | 1.165 |
| GSFC power margin (available - load)/available, minimum | 14.2 % |
| eclipse DoD, maximum (with fade) | 22.83 % (22.83 %) |
| cycles per year / required over 3 yr | 5566 / 16699 |
| NMC cycle life at max DoD / ratio to required | 9932 / 0.59 |
| NMC allowable DoD for the required cycles | 17.32 % |
| OCV at end of longest eclipse from the taper knee | 30.45 V |

## Methods

- `k_stack`: benchmarked (see VALIDATION.md)
- `orbit_average`: benchmarked (see VALIDATION.md)
- `soc_stepping`: benchmarked (see VALIDATION.md)
- `cycle_life`: benchmarked (see VALIDATION.md)

## Checks

- **pass** generation/load ratio over the year: minimum 1.165 vs 1.1
- **pass** eclipse depth of discharge: 22.83 % vs 35 %
- **FAIL** NMC cycle life against the mission: 0.59 vs 1.0 (screening fit, engineering estimate)
- **pass** minimum battery voltage: 31.22 vs 28.40

## Values

```yaml
period_min: 94.48818897637794
K_EOL_W_m2: 267.18462671278064
load_W: 39.2
eclipse_load_W: 39.2
gen_EOL_min_W: 45.66910652920668
gen_EOL_min_day: 343.0
margin_ratio_min: 1.1650282277858846
margin_Wh_orbit_min: 10.187569337333349
gsfc_margin_min: 0.1416516989459713
dod_max: 0.22829031742794498
dod_max_faded: 0.22829031742794498
eclipse_energy_max_Wh: 22.829031742794495
cycles_per_year: 5566.41
cycles_required: 16699.23
cycle_life_at_dod: 9931.892041721187
cycle_life_ratio: 0.5947514970283772
dod_allowed: 0.17316224464231048
ocv_eclipse_end_from_taper_V: 30.448412952692422
gen_EOL_worst_beta_W: 45.66910652920668
margin_W_worst_beta: 6.469106529206677
margin_Wh_orbit_worst_beta: 10.187569337333349
gsfc_margin_worst_beta: 0.1416516989459713
dod_worst_beta: 0.2207283684536274
wing_area_required_worst_beta_m2: 0.20224697774061776
soc_min_worst_beta: 0.7593867860280745
v_min_worst_beta_V: 31.227473551347668
soc_swing_worst_beta: 0.22104444444445015
gen_EOL_max_eclipse_W: 47.708516592209506
margin_W_max_eclipse: 8.508516592209503
margin_Wh_orbit_max_eclipse: 13.399238727888982
gsfc_margin_max_eclipse: 0.17834376752763864
dod_max_eclipse: 0.22829031742794498
wing_area_required_max_eclipse_m2: 0.191879865378636
soc_min_max_eclipse: 0.7590575879255903
v_min_max_eclipse_V: 31.22430692232501
soc_swing_max_eclipse: 0.22757777777778365
```

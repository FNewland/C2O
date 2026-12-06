# EOSAT-1 hot case during a disposal campaign: one 20 min arc per orbit, orbit-average loads

## Node temperatures

| node | q_abs W | mean C | min C | max C | limits C | cold margin K | hot margin K |
|---|---|---|---|---|---|---|---|
| structure | 0.00 | +25.87 | +18.26 | +32.00 | - | - | - |
| obc | 0.00 | +30.41 | +24.53 | +35.67 | -25.0 .. +85.0 | +39.5 | +39.3 |
| battery | 0.00 | +18.91 | +16.09 | +21.50 | +0.0 .. +45.0 | +6.1 | +13.5 |
| payload | 0.00 | +20.53 | +19.60 | +21.45 | -20.0 .. +40.0 | +29.6 | +8.5 |
| aocs | 0.00 | +37.87 | +33.22 | +42.35 | - | - | - |
| prop | 0.00 | +33.85 | +25.35 | +47.08 | -40.0 .. +50.0 | +55.4 | -7.1 |
| thruster | 0.00 | +89.46 | +87.25 | +91.92 | - | - | - |
| panel_mx | 19.92 | +24.28 | +13.21 | +43.65 | - | - | - |
| wing_py | 111.52 | +20.59 | -41.52 | +62.95 | - | - | - |

## Heaters

| heater | node | power W | ON/OFF C | duty | Wh/orbit |
|---|---|---|---|---|---|
| battery | battery | 8 | +5.0/+10.0 | 0.000 | 0.000 |
| obc | obc | 4 | -10.0/-5.0 | 0.000 | 0.000 |

## Method status

- orbit_loads: validated (loads-zenith-sun-average, loads-nadir-ir, loads-sun-side-average, eosat1-h3-body-q-31p2)
- transient.implicit: validated (solver-two-node-implicit, solver-radiative-cooling-implicit, eosat1-we63-structure-nominal)
- thermostat: validated (eosat1-we73-battery-duty)

## Checks

- **pass** periodic steady state reached: 9 orbits, last-orbit change below 0.001 K
- **pass** payload within limits with 10 K uncertainty: cold margin +29.6 K, hot margin +8.5 K (limits -20.0 .. +40.0 C)
- **pass** battery within limits with 10 K uncertainty: cold margin +6.1 K, hot margin +13.5 K (limits +0.0 .. +45.0 C)
- **pass** obc within limits with 10 K uncertainty: cold margin +39.5 K, hot margin +39.3 K (limits -25.0 .. +85.0 C)
- **FAIL** prop within limits with 10 K uncertainty: cold margin +55.4 K, hot margin -7.1 K (limits -40.0 .. +50.0 C)

## Result

```yaml
network:
  nodes: 16
  conductors: 18
  radiative: 7
  surfaces: 10
  heaters:
  - battery
  - obc
  C_total_J_per_K: 9859.2
  epsA_total_m2: 0.73324118
links:
  nodes:
  - structure
  - panel_px
  - panel_mx
  - panel_py
  - panel_my
  - panel_pz
  - panel_mz
  - wing_py
  - wing_my
  - obc
  - battery
  - ttc
  - payload
  - aocs
  - prop
  - thruster
  conductive:
  - - panel_px
    - structure
    - 1.5
  - - panel_mx
    - structure
    - 1.5
  - - panel_py
    - structure
    - 1.0
  - - panel_my
    - structure
    - 1.0
  - - panel_pz
    - structure
    - 0.6
  - - panel_mz
    - structure
    - 0.04
  - - wing_py
    - panel_py
    - 0.05
  - - wing_my
    - panel_my
    - 0.05
  - - obc
    - structure
    - 0.6
  - - battery
    - panel_py
    - 0.25
  - - battery
    - structure
    - 0.05
  - - ttc
    - structure
    - 0.8
  - - payload
    - panel_mz
    - 1.5
  - - payload
    - structure
    - 0.02
  - - aocs
    - structure
    - 1.0
  - - prop
    - structure
    - 0.4
  - - prop
    - panel_mx
    - 1.0
  - - thruster
    - prop
    - 0.057
  radiative:
  - - panel_px
    - structure
    - 0.03
  - - panel_mx
    - structure
    - 0.03
  - - panel_py
    - structure
    - 0.015
  - - panel_my
    - structure
    - 0.015
  - - panel_pz
    - structure
    - 0.01
  - - panel_mz
    - structure
    - 0.003
  - - obc
    - structure
    - 0.01
environment:
  name: hot
  S_w_m2: 1414.0
  albedo: 0.35
  olr_w_m2: 261.0
  source: docs/plan_2026-11/THERMAL_MODEL.md section 4 (hot case); books/S2 NUMBERS.md
    pass 0 inputs [cfg-doc]
orbit:
  altitude_km: 513.0
  earth_radius_km: 6371.0
  period_s: 5669.291338582677
  beta_deg: -30.44
  n_phase: 720
  sunlit_fraction: 0.6458333333333334
  eclipse_fraction_cylindrical: 0.35520553997510573
  attitude: nadir
periodic:
  method: implicit
  orbits: 9
  converged: true
  substeps: 1
  duty:
    battery: 0.0
    obc: 0.0
  heater_energy_Wh:
    battery: 0.0
    obc: 0.0
  energy_closure_J: 4.423782229423523e-09
  throughput_J: 1866192.3619009273
  nodes_c:
    structure:
      mean: 25.87176962089393
      min: 18.25541773013174
      max: 31.99815447972736
    panel_px:
      mean: 19.758797368619412
      min: 7.330250251486802
      max: 34.976240167844935
    panel_mx:
      mean: 24.276213307124294
      min: 13.205421059139496
      max: 43.64946741027012
    panel_py:
      mean: 17.51277124996642
      min: 9.754139561455531
      max: 22.255851283887864
    panel_my:
      mean: 24.91328745858516
      min: 8.581911514908086
      max: 34.26134897788745
    panel_pz:
      mean: 21.050892235540175
      min: 8.037852773282339
      max: 36.27133365117868
    panel_mz:
      mean: 18.86291489493493
      min: 17.445350357013524
      max: 20.794549117217684
    wing_py:
      mean: 20.588956810786442
      min: -41.52069888165386
      max: 62.94956225623986
    wing_my:
      mean: 20.799995130821287
      min: -41.523416811597
      max: 63.24938633161429
    obc:
      mean: 30.405066402420005
      min: 24.529553026218935
      max: 35.66998530836128
    battery:
      mean: 18.906003465823915
      min: 16.09272330728504
      max: 21.504114230987057
    ttc:
      mean: 33.059279825112355
      min: 26.5797396982573
      max: 38.65329265478039
    payload:
      mean: 20.534143130232735
      min: 19.59980429097004
      max: 21.452704688274252
    aocs:
      mean: 37.87179606513985
      min: 33.22317411099431
      max: 42.352323304926585
    prop:
      mean: 33.84639435247806
      min: 25.352319098190208
      max: 47.083212610161524
    thruster:
      mean: 89.46065527251335
      min: 87.2537171128842
      max: 91.92239762596455
  steady_with_mean_heater_c:
    structure: 26.577095630168913
    panel_px: 20.413047778503824
    panel_mx: 24.974966815505297
    panel_py: 18.33364603397291
    panel_my: 25.787676594709865
    panel_pz: 21.74757444483879
    panel_mz: 19.14069028482635
    wing_py: 26.484062383565174
    wing_my: 26.726847596737457
    obc: 31.105594592086845
    battery: 19.70755430000554
    ttc: 33.76459563016891
    payload: 20.817485092001903
    aocs: 38.57709563016891
    prop: 34.54700361969492
    thruster: 90.1610387074141
limits_c:
  payload:
    low: -20.0
    high: 40.0
    cold_margin_k: 29.59980429097004
    hot_margin_k: 8.547295311725748
    uncertainty_k: 10.0
  battery:
    low: 0.0
    high: 45.0
    cold_margin_k: 6.092723307285041
    hot_margin_k: 13.495885769012943
    uncertainty_k: 10.0
  obc:
    low: -25.0
    high: 85.0
    cold_margin_k: 39.529553026218935
    hot_margin_k: 39.33001469163872
    uncertainty_k: 10.0
  prop:
    low: -40.0
    high: 50.0
    cold_margin_k: 55.35231909819021
    hot_margin_k: -7.0832126101615245
    uncertainty_k: 10.0
```

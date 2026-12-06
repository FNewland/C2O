# EOSAT-1 hot case, imaging with the cooler on, iodine configuration

## Node temperatures

| node | q_abs W | mean C | min C | max C | limits C | cold margin K | hot margin K |
|---|---|---|---|---|---|---|---|
| structure | 0.00 | +27.58 | +19.98 | +33.70 | - | - | - |
| obc | 0.00 | +32.10 | +26.24 | +37.36 | -25.0 .. +85.0 | +41.2 | +37.6 |
| battery | 0.00 | +20.38 | +17.58 | +22.97 | +0.0 .. +45.0 | +7.6 | +12.0 |
| payload | 0.00 | +38.00 | +37.08 | +38.91 | -20.0 .. +40.0 | +47.1 | -8.9 |
| aocs | 0.00 | +36.58 | +31.94 | +41.05 | - | - | - |
| prop | 0.00 | +23.50 | +14.97 | +36.79 | -40.0 .. +50.0 | +45.0 | +3.2 |
| thruster | 0.00 | +23.50 | +21.28 | +25.97 | - | - | - |
| panel_mx | 19.92 | +21.86 | +10.74 | +41.34 | - | - | - |
| wing_py | 111.52 | +20.64 | -41.45 | +62.99 | - | - | - |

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

- **pass** periodic steady state reached: 8 orbits, last-orbit change below 0.001 K
- **FAIL** payload within limits with 10 K uncertainty: cold margin +47.1 K, hot margin -8.9 K (limits -20.0 .. +40.0 C)
- **pass** battery within limits with 10 K uncertainty: cold margin +7.6 K, hot margin +12.0 K (limits +0.0 .. +45.0 C)
- **pass** obc within limits with 10 K uncertainty: cold margin +41.2 K, hot margin +37.6 K (limits -25.0 .. +85.0 C)
- **pass** prop within limits with 10 K uncertainty: cold margin +45.0 K, hot margin +3.2 K (limits -40.0 .. +50.0 C)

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
  orbits: 8
  converged: true
  substeps: 1
  duty:
    battery: 0.0
    obc: 0.0
  heater_energy_Wh:
    battery: 0.0
    obc: 0.0
  energy_closure_J: -3.4924596548080444e-09
  throughput_J: 1879458.5036332132
  nodes_c:
    structure:
      mean: 27.57577842109248
      min: 19.97879162476636
      max: 33.698830452044376
    panel_px:
      mean: 21.134734932280594
      min: 8.755727049871666
      max: 36.300320473928934
    panel_mx:
      mean: 21.86373206777739
      min: 10.739353446384655
      max: 41.3425747643592
    panel_py:
      mean: 18.942143194541188
      min: 11.208870788943557
      max: 23.674144403706634
    panel_my:
      mean: 26.31201776795058
      min: 10.033631577222934
      max: 35.63384514559897
    panel_pz:
      mean: 22.510475956618734
      min: 9.545361753122052
      max: 37.67040605108667
    panel_mz:
      mean: 34.47722838343441
      min: 33.07552406284674
      max: 36.381435158073884
    wing_py:
      mean: 20.639963056289275
      min: -41.44707785221331
      max: 62.98651293008845
    wing_my:
      mean: 20.849980115959113
      min: -41.45023037202472
      max: 63.285058122070836
    obc:
      mean: 32.1018795810287
      min: 26.240852059978693
      max: 37.36058908221702
    battery:
      mean: 20.38122188123782
      min: 17.57873046186245
      max: 22.97081278512138
    ttc:
      mean: 34.76329961286126
      min: 28.30208243827144
      max: 40.35031247497943
    payload:
      mean: 38.00492566229627
      min: 37.08417583625226
      max: 38.91030472441605
    aocs:
      mean: 36.575833588483704
      min: 31.942086288410337
      max: 41.04814589601273
    prop:
      mean: 23.495793627339538
      min: 14.974193557438753
      max: 36.78866140225182
    thruster:
      mean: 23.496309066093374
      min: 21.28063888268383
      max: 25.96717157664881
  steady_with_mean_heater_c:
    structure: 28.27649244399629
    panel_px: 21.78388508856591
    panel_mx: 22.56305585489605
    panel_py: 19.75746265266929
    panel_my: 27.180815532017277
    panel_pz: 23.202006490899862
    panel_mz: 34.72522500733396
    wing_py: 26.530481631513908
    wing_my: 26.772160300602764
    obc: 32.79776891676977
    battery: 21.1773009512238
    ttc: 35.46399244399629
    payload: 38.25879431571104
    aocs: 37.27649244399629
    prop: 24.195466308924722
    thruster: 24.195466308924722
limits_c:
  payload:
    low: -20.0
    high: 40.0
    cold_margin_k: 47.08417583625226
    hot_margin_k: -8.91030472441605
    uncertainty_k: 10.0
  battery:
    low: 0.0
    high: 45.0
    cold_margin_k: 7.578730461862449
    hot_margin_k: 12.029187214878618
    uncertainty_k: 10.0
  obc:
    low: -25.0
    high: 85.0
    cold_margin_k: 41.24085205997869
    hot_margin_k: 37.63941091778298
    uncertainty_k: 10.0
  prop:
    low: -40.0
    high: 50.0
    cold_margin_k: 44.97419355743875
    hot_margin_k: 3.211338597748181
    uncertainty_k: 10.0
```

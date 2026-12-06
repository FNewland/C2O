# EOSAT-1 cold-season load shed, tumbling, battery and OBC heaters, iodine configuration

## Node temperatures

| node | q_abs W | mean C | min C | max C | limits C | cold margin K | hot margin K |
|---|---|---|---|---|---|---|---|
| battery | 0.00 | +7.37 | +4.95 | +10.01 | +0.0 .. +45.0 | -5.0 | +25.0 |
| structure | 0.00 | -7.90 | -14.08 | -2.52 | - | - | - |
| obc | 0.00 | -3.23 | -8.08 | +1.56 | -25.0 .. +85.0 | +6.9 | +73.4 |
| payload | 0.00 | -26.86 | -28.09 | -25.49 | -20.0 .. +40.0 | -18.1 | +55.5 |
| prop | 0.00 | -9.15 | -14.97 | -3.86 | -40.0 .. +50.0 | +15.0 | +43.9 |
| thruster | 0.00 | -9.15 | -10.37 | -7.82 | - | - | - |
| panel_mz | 2.92 | -27.11 | -29.19 | -25.38 | - | - | - |

## Heaters

| heater | node | power W | ON/OFF C | duty | Wh/orbit |
|---|---|---|---|---|---|
| battery | battery | 8 | +5.0/+10.0 | 0.558 | 7.034 |
| obc | obc | 4 | -10.0/-5.0 | 0.000 | 0.000 |

## Heater sizing

| node | target C | free C | P req W | P at duty limit W | installed W | authority K | tau s |
|---|---|---|---|---|---|---|---|
| battery | +5.0 | -11.95 | 3.58 | 5.12 | 8 | 26.7 | 1800 |
| obc | -10.0 | -6.87 | 0.00 | 0.00 | 4 | 6.1 | 481 |

## Method status

- orbit_loads: validated (loads-zenith-sun-average, loads-nadir-ir, loads-sun-side-average, eosat1-h3-body-q-31p2)
- transient.implicit: validated (solver-two-node-implicit, solver-radiative-cooling-implicit, eosat1-we63-structure-nominal)
- thermostat: validated (eosat1-we73-battery-duty)
- steady: validated (solver-single-node-steady, solver-heater-rise-fixed, eosat1-h4-teq-nominal)
- heater.authority: validated (eosat1-h5-battery-authority)

## Checks

- **FAIL** payload within limits with 10 K uncertainty: cold margin -18.1 K, hot margin +55.5 K (limits -20.0 .. +40.0 C)
- **FAIL** battery within limits with 10 K uncertainty: cold margin -5.0 K, hot margin +25.0 K (limits +0.0 .. +45.0 C)
- **pass** obc within limits with 10 K uncertainty: cold margin +6.9 K, hot margin +73.4 K (limits -25.0 .. +85.0 C)
- **pass** prop within limits with 10 K uncertainty: cold margin +15.0 K, hot margin +43.9 K (limits -40.0 .. +50.0 C)
- **pass** battery: installed 8 W covers the need at 70 % duty: needs 3.58 W to hold +5.0 C, 5.12 W at 70 % duty
- **pass** obc: installed 4 W covers the need at 70 % duty: needs 0.00 W to hold -10.0 C, 0.00 W at 70 % duty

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
  name: cold
  S_w_m2: 1322.0
  albedo: 0.25
  olr_w_m2: 218.0
  source: docs/plan_2026-11/THERMAL_MODEL.md section 4 (cold case); books/S2 NUMBERS.md
    pass 0 inputs [cfg-doc]
orbit:
  altitude_km: 513.0
  earth_radius_km: 6371.0
  period_s: 5669.291338582677
  beta_deg: -30.44
  n_phase: 720
  sunlit_fraction: 0.6458333333333334
  eclipse_fraction_cylindrical: 0.35520553997510573
  attitude: tumble
periodic:
  method: implicit
  orbits: 80
  converged: false
  substeps: 1
  duty:
    battery: 0.5583333333333348
    obc: 0.0
  heater_energy_Wh:
    battery: 7.034120734908155
    obc: 0.0
  energy_closure_J: 0.0
  throughput_J: 1147248.9162802363
  nodes_c:
    structure:
      mean: -7.8984371088801595
      min: -14.083439599669703
      max: -2.5205149347106044
    panel_px:
      mean: -9.93090629350695
      min: -20.238632066857207
      max: -3.140501248154294
    panel_mx:
      mean: -9.656350837051662
      min: -18.311125163727837
      max: -3.670870354322062
    panel_py:
      mean: -6.31322296306854
      min: -15.296883717501373
      max: -0.08426123643721439
    panel_my:
      mean: -9.062695862010969
      min: -19.760485235063385
      max: -1.9200163726900428
    panel_pz:
      mean: -9.048692015886786
      min: -18.414157184133586
      max: -2.786131338832206
    panel_mz:
      mean: -27.111673081483474
      min: -29.194698643151128
      max: -25.382103737715568
    wing_py:
      mean: -11.674391287349863
      min: -54.60046499823946
      max: 16.79320885238684
    wing_my:
      mean: -11.81335511353251
      min: -54.807730706456056
      max: 16.704197992352476
    obc:
      mean: -3.2321432065284057
      min: -8.079308639824944
      max: 1.5551189591187722
    battery:
      mean: 7.366975449731285
      min: 4.952039595542999
      max: 10.0100359675032
    ttc:
      mean: -6.0210909269881085
      min: -11.359777761253326
      max: -0.9498941508679195
    payload:
      mean: -26.858710290873233
      min: -28.091959435727375
      max: -25.49053340237586
    aocs:
      mean: -7.894653774626363
      min: -11.850590968143592
      max: -3.7854676049337854
    prop:
      mean: -9.15221357535296
      min: -14.973459358168896
      max: -3.864972452789914
    thruster:
      mean: -9.150538398290053
      min: -10.369590372822472
      max: -7.817974073952371
  average_over_orbits: 20
  duty_average:
    battery: 0.5284722222222236
    obc: 0.0
  mean_average_c:
    structure: -7.894895516677025
    panel_px: -9.92926397931899
    panel_mx: -9.655148057065219
    panel_py: -6.2794870989658875
    panel_my: -9.060680343135346
    panel_pz: -9.046685475428376
    panel_mz: -27.11197629374243
    wing_py: -11.67359050013215
    wing_my: -11.813370757119628
    obc: -3.231474964296808
    battery: 7.530687459752471
    ttc: -6.019893163771826
    payload: -26.85911786562545
    aocs: -7.894890640543508
    prop: -9.152213092771206
    thruster: -9.152189200116084
  duty_history:
    battery:
    - 0.8013888888888911
    - 0.5027777777777791
    - 0.5708333333333349
    - 0.5152777777777792
    - 0.5347222222222237
    - 0.5375000000000014
    - 0.5069444444444458
    - 0.5611111111111127
    - 0.4819444444444457
    - 0.5763888888888905
    - 0.48888888888889015
    - 0.5527777777777793
    - 0.516666666666668
    - 0.530555555555557
    - 0.5375000000000014
    - 0.5097222222222235
    - 0.555555555555557
    - 0.48472222222222344
    - 0.5777777777777794
    - 0.48333333333333456
    - 0.5583333333333348
    - 0.5152777777777792
    - 0.5277777777777791
    - 0.5388888888888903
    - 0.5083333333333346
    - 0.5583333333333348
    - 0.4819444444444457
    - 0.5763888888888905
    - 0.48888888888889015
    - 0.5527777777777793
    - 0.516666666666668
    - 0.530555555555557
    - 0.5375000000000014
    - 0.5097222222222235
    - 0.555555555555557
    - 0.48472222222222344
    - 0.5777777777777794
    - 0.48333333333333456
    - 0.5583333333333348
    - 0.5152777777777792
    - 0.5277777777777791
    - 0.5388888888888903
    - 0.5083333333333346
    - 0.5583333333333348
    - 0.4819444444444457
    - 0.5763888888888905
    - 0.48888888888889015
    - 0.5527777777777793
    - 0.516666666666668
    - 0.530555555555557
    - 0.5375000000000014
    - 0.5097222222222235
    - 0.555555555555557
    - 0.48472222222222344
    - 0.5777777777777794
    - 0.48333333333333456
    - 0.5583333333333348
    - 0.5152777777777792
    - 0.5277777777777791
    - 0.5388888888888903
    - 0.5083333333333346
    - 0.5583333333333348
    - 0.4819444444444457
    - 0.5763888888888905
    - 0.48888888888889015
    - 0.5527777777777793
    - 0.516666666666668
    - 0.530555555555557
    - 0.5375000000000014
    - 0.5097222222222235
    - 0.555555555555557
    - 0.48472222222222344
    - 0.5777777777777794
    - 0.48333333333333456
    - 0.5583333333333348
    - 0.5152777777777792
    - 0.5277777777777791
    - 0.5388888888888903
    - 0.5083333333333346
    - 0.5583333333333348
    obc:
    - 0.12361111111111106
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
    - 0.0
  steady_with_mean_heater_c:
    structure: -7.253128178440363
    panel_px: -9.353022303482533
    panel_mx: -9.081601393849212
    panel_py: -5.436566616935124
    panel_my: -8.360707416771106
    panel_pz: -8.457955134139354
    panel_mz: -26.782844580476848
    wing_py: -8.515963214627675
    wing_my: -8.652468134024389
    obc: -2.593104217555833
    battery: 9.149562011702926
    ttc: -5.378128178440363
    payload: -26.525874627818496
    aocs: -7.253128178440363
    prop: -8.559180475160929
    thruster: -8.559180475160929
labels:
- not converged in 80 orbits
limits_c:
  payload:
    low: -20.0
    high: 40.0
    cold_margin_k: -18.091959435727375
    hot_margin_k: 55.49053340237586
    uncertainty_k: 10.0
  battery:
    low: 0.0
    high: 45.0
    cold_margin_k: -5.047960404457001
    hot_margin_k: 24.9899640324968
    uncertainty_k: 10.0
  obc:
    low: -25.0
    high: 85.0
    cold_margin_k: 6.920691360175056
    hot_margin_k: 73.44488104088123
    uncertainty_k: 10.0
  prop:
    low: -40.0
    high: 50.0
    cold_margin_k: 15.026540641831104
    hot_margin_k: 43.864972452789914
    uncertainty_k: 10.0
heater_sizing:
- node: battery
  target_c: 5.0
  T_free_c: -11.947456062089714
  P_required_W: 3.584550558739579
  duty_limit: 0.7
  P_installed_needed_W: 5.120786512485114
  G_W_per_K: 0.3
  tau_s: 1800.0
  heater: battery
  P_heater_W: 8.0
  authority_K: 26.666666666666668
  authority_cond_only_K: 26.666666666666668
- node: obc
  target_c: -10.0
  T_free_c: -6.874912532341057
  P_required_W: 0.0
  duty_limit: 0.7
  P_installed_needed_W: 0.0
  G_W_per_K: 0.6542659736621907
  tau_s: 481.45557415559585
  heater: obc
  P_heater_W: 4.0
  authority_K: 6.113721576578995
  authority_cond_only_K: 6.666666666666667
```

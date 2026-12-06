# EOSAT-1 part stress on the unregulated bus (books/D4 H5 and Chapter 10)

| Part | Family | Parameter | Applied | Rated | Stress ratio | Allowed ratio | Allowed applied | Result | Source |
|---|---|---|---|---|---|---|---|---|---|
| C-bus (63 V ceramic) | capacitor_ceramic | voltage | 34 | 63 | 0.540 | 0.600 | 37.8 | pass | NASA/TP-2003-212242 (EEE-INST-002) Table 4, C1 (CCR, CKS, CKR, CDR) |
| INA226-Q1 | microcircuit_linear | voltage | 34 | 36 | 0.944 | 0.800 | 28.8 | FAIL | NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, linear) |
| INA228-Q1 | microcircuit_linear | voltage | 34 | 85 | 0.400 | 0.800 | 68 | pass | NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, linear) |
| INA901-SP | microcircuit_linear | voltage | 34 | 65 | 0.523 | 0.800 | 52 | pass | NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, linear) |
| CSD19534Q5A heater switch | mosfet_power | vds | 34 | 100 | 0.340 | 0.750 | 75 | pass | NASA/TP-2003-212242 (EEE-INST-002) Table 4, S1 (power MOSFET) |
| GR712RC | microcircuit_digital | Tj (degC) | 90 | Tjmax 150 | - | - | 110 | pass | NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, digital) |
| CSD19534Q5A (ECSS) | mosfet_power | vds | 34 | 100 | 0.340 | 0.800 | 80 | pass | ECSS-Q-ST-30-11C Rev.2 Table 6-36 |

| Name | Family | Parameter | Applied | Temperature (degC) | Allowed ratio | Minimum rating | Selected rating | Stress ratio | Source |
|---|---|---|---|---|---|---|---|---|---|
| bus ceramic (EEE-INST-002) | capacitor_ceramic | voltage | 34 | 60 | 0.600 | 56.67 | 63 | 0.540 | NASA/TP-2003-212242 (EEE-INST-002) Table 4, C1 (CCR, CKS, CKR, CDR) |
| bus ceramic (ECSS 60 C case) | capacitor_ceramic | voltage | 34 | 60 | 0.600 | 56.67 | 63 | 0.540 | ECSS-Q-ST-30-11C Rev.2 Table 6-1 |
| bus ceramic (ECSS 95 C case) | capacitor_ceramic | voltage | 34 | 95 | 0.520 | 65.38 | 100 | 0.340 | ECSS-Q-ST-30-11C Rev.2 Table 6-1 |
| bus ceramic (ECSS 105 C case) | capacitor_ceramic | voltage | 34 | 105 | 0.440 | 77.27 | 100 | 0.340 | ECSS-Q-ST-30-11C Rev.2 Table 6-1 |
| bus tantalum at OBC alarm (EEE-INST-002) | capacitor_tantalum_solid | voltage | 34 | 60 | 0.500 | 68 | 100 | 0.340 | NASA/TP-2003-212242 (EEE-INST-002) Table 4, C1 (solid tantalum) |

## Methods used

- `derating`: benchmarked (see VALIDATION.md)

## Checks

- **pass** C-bus (63 V ceramic) voltage within its derating limit: 0.540 vs 0.600 (NASA/TP-2003-212242 (EEE-INST-002) Table 4, C1 (CCR, CKS, CKR, CDR))
- **FAIL** INA226-Q1 voltage within its derating limit: 0.944 vs 0.800 (NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, linear))
- **pass** INA228-Q1 voltage within its derating limit: 0.400 vs 0.800 (NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, linear))
- **pass** INA901-SP voltage within its derating limit: 0.523 vs 0.800 (NASA/TP-2003-212242 (EEE-INST-002) Table 4, M3 (monolithic microcircuits, linear))
- **pass** CSD19534Q5A heater switch vds within its derating limit: 0.340 vs 0.750 (NASA/TP-2003-212242 (EEE-INST-002) Table 4, S1 (power MOSFET))
- **pass** GR712RC junction temperature within its derating limit: Tj 90.0 C vs limit 110.0 C (60 + 1.5 W x 20 K/W)
- **pass** CSD19534Q5A (ECSS) vds within its derating limit: 0.340 vs 0.800 (ECSS-Q-ST-30-11C Rev.2 Table 6-36)

## Result

```yaml
numbers:
  env:bus_v_max: 34.0
  env:obc_alarm_hot: 333.15
  ratio:C-bus (63 V ceramic):voltage: 0.5396825396825397
  allowed:C-bus (63 V ceramic):voltage: 0.6
  ratio:INA226-Q1:voltage: 0.9444444444444444
  allowed:INA226-Q1:voltage: 0.8
  ratio:INA228-Q1:voltage: 0.4
  allowed:INA228-Q1:voltage: 0.8
  ratio:INA901-SP:voltage: 0.5230769230769231
  allowed:INA901-SP:voltage: 0.8
  ratio:CSD19534Q5A heater switch:vds: 0.34
  allowed:CSD19534Q5A heater switch:vds: 0.75
  tj:GR712RC: 90.0
  tj_limit:GR712RC: 110.0
  tj_margin:GR712RC: 20.0
  theta_max:GR712RC: 33.333333333333336
  ratio:CSD19534Q5A (ECSS):vds: 0.34
  allowed:CSD19534Q5A (ECSS):vds: 0.8
  min_rating:bus ceramic (EEE-INST-002): 56.66666666666667
  selected:bus ceramic (EEE-INST-002): 63.0
  ratio:bus ceramic (EEE-INST-002): 0.5396825396825397
  allowed:bus ceramic (EEE-INST-002): 0.6
  min_rating:bus ceramic (ECSS 60 C case): 56.66666666666667
  selected:bus ceramic (ECSS 60 C case): 63.0
  ratio:bus ceramic (ECSS 60 C case): 0.5396825396825397
  allowed:bus ceramic (ECSS 60 C case): 0.6
  min_rating:bus ceramic (ECSS 95 C case): 65.38461538461539
  selected:bus ceramic (ECSS 95 C case): 100.0
  ratio:bus ceramic (ECSS 95 C case): 0.34
  allowed:bus ceramic (ECSS 95 C case): 0.52
  min_rating:bus ceramic (ECSS 105 C case): 77.27272727272727
  selected:bus ceramic (ECSS 105 C case): 100.0
  ratio:bus ceramic (ECSS 105 C case): 0.34
  allowed:bus ceramic (ECSS 105 C case): 0.44
  min_rating:bus tantalum at OBC alarm (EEE-INST-002): 68.0
  selected:bus tantalum at OBC alarm (EEE-INST-002): 100.0
  ratio:bus tantalum at OBC alarm (EEE-INST-002): 0.34
  allowed:bus tantalum at OBC alarm (EEE-INST-002): 0.5
standard:
  id: eee-inst-002
  document: NASA/TP-2003-212242 (EEE-INST-002), NASA Goddard Space Flight Center, May 2003 (with Addendum 1, April
    2008), Table 4 (derating)
  url: https://everyspec.com/NASA/NASA-General/NASA-TP-2003-212242_9495/
environment:
  bus_v_max: 34.0
  obc_alarm_hot: 333.15
```

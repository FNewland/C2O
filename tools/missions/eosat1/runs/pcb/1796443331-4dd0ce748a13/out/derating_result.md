# EOSAT-1 PDM-A part stress analysis (books/D4 Ch. 9 DCL, Ch. 10 rules)

| ref | parameter | applied | rating | stress ratio | allowed (eee-inst-002 / ecss) | result (eee-inst-002 / ecss) |
|---|---|---|---|---|---|---|
| C1-C20 | voltage | 34 V | 63 | 0.540 | 0.6 / 0.6 | pass / pass |
| U1 | supply | 34 V | 80 | 0.425 | 0.8 / 1 | pass / pass |
| Q1 | vds | 34 V | 100 | 0.340 | 0.75 / 0.8 | pass / pass |
| U2-U8 | supply | 34 V | 60 | 0.567 | 0.8 / 1 | pass / pass |
| U9-U17 | input_cm | 34 V | 65 | 0.523 | 0.8 / 1 | pass / pass |
| RS5 | power | 0.00587 W | 1 | 0.006 | 0.6 / 0.5 | pass / pass |

## Methods

- `derating`: benchmarked (see VALIDATION.md)

## Checks

- **pass** every parameter within derating (eee-inst-002): 6

## Result

```yaml
rows:
- ref: C1-C20
  part: MLCC 1 uF 63 V X7R 1210 (MIL-PRF-55681 style)
  family: capacitor_ceramic
  parameter: voltage
  applied: 34.0
  rating: 63.0
  unit: V
  stress: 0.5396825396825397
  limits:
    eee-inst-002: 0.6
    ecss: 0.6
  passes:
    eee-inst-002: true
    ecss: true
  sources:
    eee-inst-002: EEE-INST-002 Table 4, C1 (CCR, CKS, CKR, CDR)
    ecss: ECSS-Q-ST-30-11C Rev.2 Table 6-1
  pass_policy: true
  temperature_c: 60.0
- ref: U1
  part: LM5069 hot-swap controller
  family: ic_linear
  parameter: supply
  applied: 34.0
  rating: 80.0
  unit: V
  stress: 0.425
  limits:
    eee-inst-002: 0.8
    ecss: 1.0
  passes:
    eee-inst-002: true
    ecss: true
  sources:
    eee-inst-002: EEE-INST-002 Table 4, M3 (monolithic microcircuits, linear)
    ecss: ECSS-Q-ST-30-11C Rev.2 Table 6-19 rule set as applied to linear and mixed-signal
      ICs in books/S6 Ch. 13 WE13.1
  pass_policy: true
  temperature_c: null
- ref: Q1
  part: CSD19534Q5A N-MOSFET 100 V
  family: transistor_mosfet
  parameter: vds
  applied: 34.0
  rating: 100.0
  unit: V
  stress: 0.34
  limits:
    eee-inst-002: 0.75
    ecss: 0.8
  passes:
    eee-inst-002: true
    ecss: true
  sources:
    eee-inst-002: EEE-INST-002 Table 4, S1 (power MOSFET)
    ecss: ECSS-Q-ST-30-11C Rev.2 Table 6-36
  pass_policy: true
  temperature_c: null
- ref: U2-U8
  part: TPS2663 eFuse
  family: ic_linear
  parameter: supply
  applied: 34.0
  rating: 60.0
  unit: V
  stress: 0.5666666666666667
  limits:
    eee-inst-002: 0.8
    ecss: 1.0
  passes:
    eee-inst-002: true
    ecss: true
  sources:
    eee-inst-002: EEE-INST-002 Table 4, M3 (monolithic microcircuits, linear)
    ecss: ECSS-Q-ST-30-11C Rev.2 Table 6-19 rule set as applied to linear and mixed-signal
      ICs in books/S6 Ch. 13 WE13.1
  pass_policy: true
  temperature_c: null
- ref: U9-U17
  part: INA901-SP current-shunt monitor (QML-V)
  family: ic_linear
  parameter: input_cm
  applied: 34.0
  rating: 65.0
  unit: V
  stress: 0.5230769230769231
  limits:
    eee-inst-002: 0.8
    ecss: 1.0
  passes:
    eee-inst-002: true
    ecss: true
  sources:
    eee-inst-002: EEE-INST-002 Table 4, M3 (monolithic microcircuits, linear)
    ecss: ECSS-Q-ST-30-11C Rev.2 Table 6-19 rule set as applied to linear and mixed-signal
      ICs in books/S6 Ch. 13 WE13.1
  pass_policy: true
  temperature_c: null
- ref: RS5
  part: metal-strip shunt 20 mohm 1 W, fpa_cooler line (largest line current)
  family: resistor_chip
  parameter: power
  applied: 0.00587
  rating: 1.0
  unit: W
  stress: 0.00587
  limits:
    eee-inst-002: 0.6
    ecss: 0.5
  passes:
    eee-inst-002: true
    ecss: true
  sources:
    eee-inst-002: EEE-INST-002 Table 4, R2 (RM chip)
    ecss: ECSS-Q-ST-30-11C Rev.2 Table 6-30
  pass_policy: true
  temperature_c: 60.0
policy:
- eee-inst-002
overstressed: []
rating_series:
- 6.3
- 10
- 16
- 25
- 35
- 50
- 63
- 100
- 200
- 250
- 500
provenance:
  parts[0].temperature: subsystems/tcs.yaml:event_thresholds.temperature_alarm.obc[1]
    (blob a9f0c70300)
  parts[0].applied.voltage: simulation.yaml:eps.bus_protection.ov_v (blob 8e4c5b8304)
  parts[1].applied.supply: simulation.yaml:eps.bus_protection.ov_v (blob 8e4c5b8304)
  parts[2].applied.vds: simulation.yaml:eps.bus_protection.ov_v (blob 8e4c5b8304)
  parts[3].applied.supply: simulation.yaml:eps.bus_protection.ov_v (blob 8e4c5b8304)
  parts[4].applied.input_cm: simulation.yaml:eps.bus_protection.ov_v (blob 8e4c5b8304)
```

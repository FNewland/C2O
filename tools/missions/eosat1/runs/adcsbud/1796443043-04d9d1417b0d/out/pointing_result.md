# EOSAT-1 FINE_POINT knowledge and pointing budget (books/S4 Chapter 11, NUMBERS_ch11)

## Method status

- Pointing error budget: reproduces a published open benchmark (VALIDATION.md)
- Stability helpers (deadband drift, imbalance allocation): engineering estimate

Engineering estimate: no published open benchmark is reproduced for this method yet, so its numbers may not close a verification item (TOOL_MAP principle 6).

| Index | Mean (arcsec) | Sigma (arcsec) | n_P | Per axis (arcsec) | Line of sight (arcsec) | Requirement (arcsec) | Margin |
|---|---|---|---|---|---|---|---|
| APE | 0 | 28.78 | 3 | 86.34 | 122.1 | 360 | +195 % |
| AKE | 0 | 22.6 | 3 | 67.81 | 95.89 | 180 | +88 % |
| MPE | 0 | 21.21 | 3 | 63.64 | 90.01 |  |  |
| MKE | 0 | 21.21 | 3 | 63.64 | 90.01 |  |  |
| RPE | 0 | 6.269 | 3 | 18.81 | 26.6 |  |  |
| RKE | 0 | 6.269 | 3 | 18.81 | 26.6 |  |  |
| PRE | 0 | 6.269 | 3 | 18.81 | 26.6 |  |  |

| Contributor | Class | Sigma (arcsec, first index) | Share of variance |
|---|---|---|---|
| Estimator noise (ST NEA + gyro ARW) | random | 4.810 | 2.8 % |
| ST low-frequency error | periodic | 3.000 | 1.1 % |
| ST mounting misalignment | bias | 15.000 | 27.2 % |
| Imager-to-ST alignment knowledge | bias | 15.000 | 27.2 % |
| Thermoelastic ST-imager | periodic | 3.536 | 1.5 % |
| Orbit knowledge (GPS) | random | 4.021 | 2.0 % |
| Time-tag mismatch | bias | 0.228 | 0.0 % |
| Control error (FINE_POINT) | random | 17.819 | 38.3 % |

## Checks

- **pass** FINE cross-boresight: APE within the requirement: 122.1 vs 360 arcsec
- **pass** FINE cross-boresight: AKE within the requirement: 95.89 vs 180 arcsec

## Result

```yaml
unit: arcsec
FINE cross-boresight:
  APE:
    index: APE
    mean: 0.0
    sigma: 28.781493148085307
    n_p: 3.0
    total: 86.34447944425592
    confidence: 0.9973
    radial: 122.10953386611163
    radial_method: sqrt2
    requirement: 360.0
    margin: 237.89046613388837
    margin_pct: 194.8172747876722
    passed: true
    lines:
    - name: Estimator noise (ST NEA + gyro ARW)
      kind: random
      mean: 0.0
      sigma: 4.81
      group: null
      basis: books/S4 ch11 Riccati, NEA 6 arcsec at 4 Hz
      variance_share: 0.027929522516619943
    - name: ST low-frequency error
      kind: periodic
      mean: 0.0
      sigma: 3.0
      group: null
      basis: aocs.yaml 1 sigma
      variance_share: 0.010864653189153728
    - name: ST mounting misalignment
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: aocs.yaml
      variance_share: 0.27161632972884314
    - name: Imager-to-ST alignment knowledge
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: X11-1 [ASSUMPTION]
      variance_share: 0.27161632972884314
    - name: Thermoelastic ST-imager
      kind: periodic
      mean: 0.0
      sigma: 3.535533905932737
      group: null
      basis: X11-2 [ASSUMPTION], 5 arcsec amplitude
      variance_share: 0.015089796096046836
    - name: Orbit knowledge (GPS)
      kind: random
      mean: 0.0
      sigma: 4.020756456549134
      group: null
      basis: 5 m x PDOP 2 (X11-3)
      variance_share: 0.019515913940559654
    - name: Time-tag mismatch
      kind: bias
      mean: 0.0
      sigma: 0.22752000000000006
      group: null
      basis: X11-4
      variance_share: 6.249028659011338e-05
    - name: Control error (FINE_POINT)
      kind: random
      mean: 0.0
      sigma: 17.819090885900998
      group: null
      basis: aocs.yaml pointing_sigma 0.007 deg total / sqrt 2
      variance_share: 0.3833049645133435
  AKE:
    index: AKE
    mean: 0.0
    sigma: 22.602087245059504
    n_p: 3.0
    total: 67.80626173517851
    confidence: 0.9973
    radial: 95.89253495970928
    radial_method: sqrt2
    requirement: 180.0
    margin: 84.10746504029072
    margin_pct: 87.71012787974554
    passed: true
    lines:
    - name: Estimator noise (ST NEA + gyro ARW)
      kind: random
      mean: 0.0
      sigma: 4.81
      group: null
      basis: books/S4 ch11 Riccati, NEA 6 arcsec at 4 Hz
      variance_share: 0.04528903414080468
    - name: ST low-frequency error
      kind: periodic
      mean: 0.0
      sigma: 3.0
      group: null
      basis: aocs.yaml 1 sigma
      variance_share: 0.017617546054315213
    - name: ST mounting misalignment
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: aocs.yaml
      variance_share: 0.44043865135788024
    - name: Imager-to-ST alignment knowledge
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: X11-1 [ASSUMPTION]
      variance_share: 0.44043865135788024
    - name: Thermoelastic ST-imager
      kind: periodic
      mean: 0.0
      sigma: 3.535533905932737
      group: null
      basis: X11-2 [ASSUMPTION], 5 arcsec amplitude
      variance_share: 0.024468813964326673
    - name: Orbit knowledge (GPS)
      kind: random
      mean: 0.0
      sigma: 4.020756456549134
      group: null
      basis: 5 m x PDOP 2 (X11-3)
      variance_share: 0.03164597218649398
    - name: Time-tag mismatch
      kind: bias
      mean: 0.0
      sigma: 0.22752000000000006
      group: null
      basis: X11-4
      variance_share: 0.00010133093829886275
  MPE:
    index: MPE
    mean: 0.0
    sigma: 21.214423521519503
    n_p: 3.0
    total: 63.64327056455851
    confidence: 0.9973
    radial: 90.00517638617904
    radial_method: sqrt2
    lines:
    - name: ST mounting misalignment
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: aocs.yaml
      variance_share: 0.4999424895596624
    - name: Imager-to-ST alignment knowledge
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: X11-1 [ASSUMPTION]
      variance_share: 0.4999424895596624
    - name: Time-tag mismatch
      kind: bias
      mean: 0.0
      sigma: 0.22752000000000006
      group: null
      basis: X11-4
      variance_share: 0.00011502088067513016
  MKE:
    index: MKE
    mean: 0.0
    sigma: 21.214423521519503
    n_p: 3.0
    total: 63.64327056455851
    confidence: 0.9973
    radial: 90.00517638617904
    radial_method: sqrt2
    lines:
    - name: ST mounting misalignment
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: aocs.yaml
      variance_share: 0.4999424895596624
    - name: Imager-to-ST alignment knowledge
      kind: bias
      mean: 0.0
      sigma: 15.0
      group: null
      basis: X11-1 [ASSUMPTION]
      variance_share: 0.4999424895596624
    - name: Time-tag mismatch
      kind: bias
      mean: 0.0
      sigma: 0.22752000000000006
      group: null
      basis: X11-4
      variance_share: 0.00011502088067513016
  RPE:
    index: RPE
    mean: 0.0
    sigma: 6.269177177499576
    n_p: 3.0
    total: 18.80753153249873
    confidence: 0.9973
    radial: 26.597866168019344
    radial_method: sqrt2
    lines:
    - name: Estimator noise (ST NEA + gyro ARW)
      kind: random
      mean: 0.0
      sigma: 4.81
      group: null
      basis: books/S4 ch11 Riccati, NEA 6 arcsec at 4 Hz
      variance_share: 0.5886661521562113
    - name: Orbit knowledge (GPS)
      kind: random
      mean: 0.0
      sigma: 4.020756456549134
      group: null
      basis: 5 m x PDOP 2 (X11-3)
      variance_share: 0.41133384784378857
  RKE:
    index: RKE
    mean: 0.0
    sigma: 6.269177177499576
    n_p: 3.0
    total: 18.80753153249873
    confidence: 0.9973
    radial: 26.597866168019344
    radial_method: sqrt2
    lines:
    - name: Estimator noise (ST NEA + gyro ARW)
      kind: random
      mean: 0.0
      sigma: 4.81
      group: null
      basis: books/S4 ch11 Riccati, NEA 6 arcsec at 4 Hz
      variance_share: 0.5886661521562113
    - name: Orbit knowledge (GPS)
      kind: random
      mean: 0.0
      sigma: 4.020756456549134
      group: null
      basis: 5 m x PDOP 2 (X11-3)
      variance_share: 0.41133384784378857
  PRE:
    index: PRE
    mean: 0.0
    sigma: 6.269177177499576
    n_p: 3.0
    total: 18.80753153249873
    confidence: 0.9973
    radial: 26.597866168019344
    radial_method: sqrt2
    lines:
    - name: Estimator noise (ST NEA + gyro ARW)
      kind: random
      mean: 0.0
      sigma: 4.81
      group: null
      basis: books/S4 ch11 Riccati, NEA 6 arcsec at 4 Hz
      variance_share: 0.5886661521562113
    - name: Orbit knowledge (GPS)
      kind: random
      mean: 0.0
      sigma: 4.020756456549134
      group: null
      basis: 5 m x PDOP 2 (X11-3)
      variance_share: 0.41133384784378857
stability:
  deadband RSS torque:
    accel_rad_s2: 4.32e-06
    exit_time_s: 6.356189117109507
    drift_in_window_rad: 0.0001524096
    rate_gate_time_s: 8.080228018492267
    drift_in_window: 31.43673661419746
  deadband aero torque:
    accel_rad_s2: 1.5266666666666667e-06
    exit_time_s: 10.692187651186615
    drift_in_window_rad: 5.3860800000000004e-05
    rate_gate_time_s: 22.864575353637505
    drift_in_window: 11.109587476313608
  imbalance 2 arcsec allocation:
    dynamic_kgm2: 1.4544410433286078e-06
    static_kgm: 2.9088820866572154e-05
  rate_gate_motion: 151.20000000000002
```

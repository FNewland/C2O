# EOSAT-1 protoflight random vibration (books/V1 NUMBERS H1.5, V1-X03; S1 E-03)

| model | margin dB | duration s/axis | g_rms | workmanship floor | workmanship governs (Hz) | source |
|---|---|---|---|---|---|---|
| protoflight | +3 | 60 | 8.19 | yes | 59.9-667 | gevs Table 2.2-2 (limit level + 3 dB, 1 min/axis) (V); gevs Table 2.4-4 (component minimum workmanship random vibration test levels) (V) |

## Checks

- **pass** MPE g_rms reproduces the published value: 5.568 vs 5.57 grms (-0.04 %, tolerance 1.0 %)
- **pass** protoflight: 3-sigma peak-to-peak input displacement within the stroke: 1.47 mm vs 25.4 mm
- **pass** protoflight: level within the shaker rating: 8.19 vs 14.1 grms

## Result

```yaml
mpe:
  grms: 5.567822766518718
  grms_numeric: 5.567822767073175
  source: SpaceX Rideshare (containerised CubeSat dispenser) Table 4-6 (random vibration
    MPE, P95/50)
  grms_published: 5.57
  segments:
  - f1_hz: 20.0
    f2_hz: 50.0
    asd1: 0.01
    asd2: 0.015
    db_per_oct: 1.3320789514703935
    mean_square_g2: 0.38128063238784443
  - f1_hz: 50.0
    f2_hz: 700.0
    asd1: 0.015
    asd2: 0.015
    db_per_oct: 0.0
    mean_square_g2: 9.75
  - f1_hz: 700.0
    f2_hz: 800.0
    asd1: 0.015
    asd2: 0.03
    db_per_oct: 15.62614518259295
    mean_square_g2: 2.180622383240118
  - f1_hz: 800.0
    f2_hz: 925.0
    asd1: 0.03
    asd2: 0.03
    db_per_oct: 0.0
    mean_square_g2: 3.75
  - f1_hz: 925.0
    f2_hz: 2000.0
    asd1: 0.03
    asd2: 0.00644
    db_per_oct: -6.006746668351766
    mean_square_g2: 14.938747343736189
  breakpoints:
  - - 20.0
    - 0.01
  - - 50.0
    - 0.015
  - - 700.0
    - 0.015
  - - 800.0
    - 0.03
  - - 925.0
    - 0.03
  - - 2000.0
    - 0.00644
protoflight:
  model: protoflight
  grms: 8.188900853081334
  duration_s: 60.0
  margin_db: 3.0
  workmanship_floor: true
  workmanship_governs_hz:
  - - 59.9407669997136
    - 667.3254614875231
  breakpoints:
  - - 20.0
    - 0.02
  - - 50.0
    - 0.029999999999999995
  - - 59.9407669997136
    - 0.029999999999999995
  - - 80.0
    - 0.03999999999999999
  - - 500.0
    - 0.04000000000000001
  - - 667.3254614875231
    - 0.03000000000000001
  - - 700.0
    - 0.029999999999999995
  - - 800.0
    - 0.06000000000000005
  - - 925.0
    - 0.06
  - - 2000.0
    - 0.012880000000000003
  sources:
  - gevs Table 2.2-2 (limit level + 3 dB, 1 min/axis) (V)
  - gevs Table 2.4-4 (component minimum workmanship random vibration test levels)
    (V)
  confirmed: true
  grms_numeric: 8.188900853928333
  velocity_rms_m_s: 0.05919379247430303
  displacement_rms_mm: 0.24513171709734272
  displacement_3sigma_pp_mm: 1.4707903025840563
  input_3sigma_g: 24.566702559244
  tolerance:
    grms: 8.188900853081334
    grms_lower_curve: 5.7972978376786255
    grms_upper_curve: 11.567129904170686
    grms_overall_min: 7.3700107677732
    grms_overall_max: 9.007790938389467
    source: gevs §1.13 test tolerances (V)
  runup:
  - - -12.0
    - 2.056958894183223
  - - -6.0
    - 4.104172565003844
  - - -3.0
    - 5.797297837678601
  - - 0.0
    - 8.188900853081334
  shaker_force_3sigma_kN: 6.022926341315254
  responses:
  - fn_hz: 122.5
    q: 10.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 8.773198961208502
    sdof_grms: 8.720096662126132
    miles_error_pct: 0.6089645693150292
    peak_3sigma_g: 26.319596883625508
    rel_disp_3sigma_mm: 0.43568037189587705
  - fn_hz: 100.0
    q: 25.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 12.533141373155004
    sdof_grms: 12.465540434321394
    miles_error_pct: 0.542302511389603
    peak_3sigma_g: 37.59942411946501
    rel_disp_3sigma_mm: 0.9339897972517863
  - fn_hz: 200.0
    q: 10.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 11.209982432795858
    sdof_grms: 11.197615659212032
    miles_error_pct: 0.11044113282860923
    peak_3sigma_g: 33.62994729838758
    rel_disp_3sigma_mm: 0.2088464676946241
  - fn_hz: 300.0
    q: 10.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 13.729368492956537
    sdof_grms: 13.74079476566568
    miles_error_pct: -0.0831558356267248
    peak_3sigma_g: 41.18810547886961
    rel_disp_3sigma_mm: 0.11368161787432891
  - fn_hz: 300.0
    q: 25.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 21.70803763674803
    sdof_grms: 21.689628318800263
    miles_error_pct: 0.08487613377778924
    peak_3sigma_g: 65.1241129102441
    rel_disp_3sigma_mm: 0.1797464202878943
  envelope_bounds_grms:
  - 7.874090469300459
  - 10.396881383869848
```

# EOSAT-1 protoflight sine (books/V1 NUMBERS H2, Ch. 9 section S)

| model | axis | limit g | factor | level g | oct/min | sweep min | disp. at f_lo mm 0-pk | crossover Hz | source |
|---|---|---|---|---|---|---|---|---|---|
| protoflight | axial | 1.4 | 1.25 | 1.750 | 4 | 1.08 | 17.4 | 5.85 | gevs Table 2.2-2 (1.25 x limit, 4 oct/min) (V) |
| protoflight | lateral | 1.5 | 1.25 | 1.875 | 4 | 1.08 | 18.6 | 6.06 | gevs Table 2.2-2 (1.25 x limit, 4 oct/min) (V) |

## Result

```yaml
band_hz:
- 5
- 100
protoflight:
  axial:
    model: protoflight
    axis: axial
    limit_g: 1.4
    level_g: 1.75
    factor: 1.25
    rate_oct_per_min: 4.0
    band_hz:
    - 5.0
    - 100.0
    sweep_time_s: 64.82892142331043
    displacement_at_f_lo_mm: 17.388374247407306
    velocity_at_f_lo_m_s: 0.5462718879352473
    breakpoints:
    - - 5.0
      - 1.27815284418058
    - - 5.850562636549378
      - 1.7500000000000002
    - - 100.0
      - 1.75
    sources:
    - gevs Table 2.2-2 (1.25 x limit, 4 oct/min) (V)
    confirmed: true
    stroke_0pk_mm: 12.7
    crossover_hz: 5.850562636549379
    modes: []
  lateral:
    model: protoflight
    axis: lateral
    limit_g: 1.5
    level_g: 1.875
    factor: 1.25
    rate_oct_per_min: 4.0
    band_hz:
    - 5.0
    - 100.0
    sweep_time_s: 64.82892142331043
    displacement_at_f_lo_mm: 18.63040097936497
    velocity_at_f_lo_m_s: 0.5852913085020508
    breakpoints:
    - - 5.0
      - 1.27815284418058
    - - 6.055907667386887
      - 1.8749999999999998
    - - 100.0
      - 1.875
    sources:
    - gevs Table 2.2-2 (1.25 x limit, 4 oct/min) (V)
    confirmed: true
    stroke_0pk_mm: 12.7
    crossover_hz: 6.055907667386888
    modes:
    - fn_hz: 100.0
      q: 10.0
      input_g: 1.875
      response_g: 18.84351678960167
      halfpower_time_s: 2.165848640027624
      notch_db: 0.0
    - fn_hz: 100.0
      q: 25.0
      input_g: 1.875
      response_g: 46.91248501198802
      halfpower_time_s: 0.8657324678443115
      notch_db: -6.8785900856524425
sine_test_needed:
  first_mode_hz: 100
  threshold_hz: 150.0
  needed: true
  source: gevs App. B §2.4.3 (sine test when the first mode is below 1.5 x the upper
    sine frequency) (V)
quasi_static:
  protoflight:
    axial: 12.5
    lateral: 21.25
    source: gevs Table 2.2-2 (1.25 x limit) (V)
```

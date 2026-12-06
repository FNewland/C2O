# EOSAT-1 protoflight TVAC with the predicted ranges from the thermal cases

| unit | route | acceptance | protoflight | qualification | limits | PF margin cold/hot K | source |
|---|---|---|---|---|---|---|---|
| battery (BPX) | gevs | -0.1 .. +28.0 C | -5.1 .. +33.0 C | -10.1 .. +38.0 C | +0 .. +45 C | -5.1 / +12.0 | gevs §2.6.1 (V) |
| on-board computer | gevs | -13.1 .. +42.4 C | -18.1 .. +47.4 C | -23.1 .. +52.4 C | -25 .. +85 C | +6.9 / +37.6 | gevs §2.6.1 (V) |
| imager | gevs | -33.1 .. +43.9 C | -38.1 .. +48.9 C | -43.1 .. +53.9 C | -20 .. +40 C | -18.1 / -8.9 | gevs §2.6.1 (V) |
| iodine thruster module | gevs | -20.0 .. +52.1 C | -25.0 .. +57.1 C | -30.0 .. +62.1 C | -40 .. +50 C | +15.0 / -7.1 | gevs §2.6.1 (V) |

## Checks

- **FAIL** battery (BPX) (gevs): protoflight range inside limits: cold -5.1 K, hot +12.0 K to +0 .. +45 C
- **pass** on-board computer (gevs): protoflight range inside limits: cold +6.9 K, hot +37.6 K to -25 .. +85 C
- **FAIL** imager (gevs): protoflight range inside limits: cold -18.1 K, hot -8.9 K to -20 .. +40 C
- **FAIL** iodine thruster module (gevs): protoflight range inside limits: cold +15.0 K, hot -7.1 K to -40 .. +50 C

## Result

```yaml
units:
  battery (BPX):
    gevs:
      route: gevs
      ranges_c:
        predicted:
        - 4.949999999999989
        - 23.0
        aft:
        - 4.949999999999989
        - 23.0
        qualification:
        - -10.050000000000011
        - 38.0
        protoflight:
        - -5.050000000000011
        - 33.0
        acceptance:
        - -0.05000000000001137
        - 28.0
      sources:
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      notes:
      - AFT taken equal to the predicted range (no uncertainty margin)
      confirmed: true
      limits_c:
      - 0.0
      - 45.0
      margins_to_limits_K:
        qualification:
        - -10.050000000000011
        - 7.0
        protoflight:
        - -5.050000000000011
        - 12.0
        acceptance:
        - -0.05000000000001137
        - 17.0
      protoflight_capped_c:
      - 0.0
      - 33.0
      protoflight_shortfall_K:
      - 5.050000000000011
      - 0.0
  on-board computer:
    gevs:
      route: gevs
      ranges_c:
        predicted:
        - -8.079999999999984
        - 37.39999999999998
        aft:
        - -8.079999999999984
        - 37.39999999999998
        qualification:
        - -23.079999999999984
        - 52.39999999999998
        protoflight:
        - -18.079999999999984
        - 47.39999999999998
        acceptance:
        - -13.079999999999984
        - 42.39999999999998
      sources:
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      notes:
      - AFT taken equal to the predicted range (no uncertainty margin)
      confirmed: true
      limits_c:
      - -25.0
      - 85.0
      margins_to_limits_K:
        qualification:
        - 1.920000000000016
        - 32.60000000000002
        protoflight:
        - 6.920000000000016
        - 37.60000000000002
        acceptance:
        - 11.920000000000016
        - 42.60000000000002
      protoflight_capped_c:
      - -18.079999999999984
      - 47.39999999999998
      protoflight_shortfall_K:
      - 0.0
      - 0.0
  imager:
    gevs:
      route: gevs
      ranges_c:
        predicted:
        - -28.099999999999994
        - 38.89999999999998
        aft:
        - -28.099999999999994
        - 38.89999999999998
        qualification:
        - -43.099999999999994
        - 53.89999999999998
        protoflight:
        - -38.099999999999994
        - 48.89999999999998
        acceptance:
        - -33.099999999999994
        - 43.89999999999998
      sources:
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      notes:
      - AFT taken equal to the predicted range (no uncertainty margin)
      confirmed: true
      limits_c:
      - -20.0
      - 40.0
      margins_to_limits_K:
        qualification:
        - -23.099999999999994
        - -13.899999999999977
        protoflight:
        - -18.099999999999994
        - -8.899999999999977
        acceptance:
        - -13.099999999999994
        - -3.8999999999999773
      protoflight_capped_c:
      - -20.0
      - 40.0
      protoflight_shortfall_K:
      - 18.099999999999994
      - 8.899999999999977
  iodine thruster module:
    gevs:
      route: gevs
      ranges_c:
        predicted:
        - -15.0
        - 47.10000000000002
        aft:
        - -15.0
        - 47.10000000000002
        qualification:
        - -30.0
        - 62.10000000000002
        protoflight:
        - -25.0
        - 57.10000000000002
        acceptance:
        - -20.0
        - 52.10000000000002
      sources:
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      - gevs §2.6.1 (V)
      notes:
      - AFT taken equal to the predicted range (no uncertainty margin)
      confirmed: true
      limits_c:
      - -40.0
      - 50.0
      margins_to_limits_K:
        qualification:
        - 10.0
        - -12.100000000000023
        protoflight:
        - 15.0
        - -7.100000000000023
        acceptance:
        - 20.0
        - -2.1000000000000227
      protoflight_capped_c:
      - -25.0
      - 50.0
      protoflight_shortfall_K:
      - 0.0
      - 7.100000000000023
cycle:
  hot_plateau_c: 57.10000000000002
  cold_plateau_c: -38.099999999999994
  span_K: 95.20000000000002
  rate_K_per_min: 1.0
  dwell_h: 2.0
  test_h: 3.0
  cycle_h: 13.173333333333334
  n_cycles: 4
  n_cycles_source: case file
  overhead_h: 56.0
  campaign_h: 108.69333333333333
  campaign_d: 4.528888888888889
```

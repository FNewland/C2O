# EOSAT-1 wheel momentum over three orbits, worst-case physical model (arms across the flow, IGRF-14) (books/S4 WE4.3, model W)

## Method status

- Momentum accumulation: engineering estimate

Engineering estimate: no published open benchmark is reproduced for this method yet, so its numbers may not close a verification item (TOOL_MAP principle 6).

| Source | Peak \|tau\| (N m) | RMS \|tau\| (N m) | \|h\| after 1 orbit (mN m s) | \|h\| after 3 orbits (mN m s) | Peak \|h\| (mN m s) |
|---|---|---|---|---|---|
| Gravity gradient | 1.17e-08 | 1.16e-08 | 0.0626 | 0.1878 | 0.1878 |
| Aerodynamic | 2.3e-07 | 2.29e-07 | 1.3012 | 3.9014 | 3.9014 |
| Solar pressure | 1.16e-07 | 7.76e-08 | 0.0945 | 0.2828 | 0.2873 |
| Residual dipole | 5.19e-07 | 3.43e-07 | 0.2332 | 0.7122 | 1.1078 |
| Gyroscopic (nominal frame rate) | 2.72e-09 | 2.72e-09 | 0.0001 | 0.0002 | 0.0049 |
| Total | 7.41e-07 | 4.38e-07 | 1.3899 | 3.8860 | 3.8860 |

## Checks

- **pass** momentum threshold not reached too early: 32.4 orbits vs 15

## Result

```yaml
per_source:
  gg:
    h_1orbit_Nms: 6.263827205462905e-05
    h_end_Nms: 0.00018780448902757437
    h_peak_Nms: 0.00018780448902757437
    tau_peak_Nm: 1.1694914900330661e-08
  aero:
    h_1orbit_Nms: 0.0013012232235580712
    h_end_Nms: 0.003901372789890125
    h_peak_Nms: 0.003901372789890125
    tau_peak_Nm: 2.2988470113397845e-07
  srp:
    h_1orbit_Nms: 9.446719773026974e-05
    h_end_Nms: 0.0002827511945123855
    h_peak_Nms: 0.0002873180910058141
    tau_peak_Nm: 1.1576507473800941e-07
  mag:
    h_1orbit_Nms: 0.00023323653450816188
    h_end_Nms: 0.0007122103444201963
    h_peak_Nms: 0.0011077587471381828
    tau_peak_Nm: 5.192264100261216e-07
  gyro:
    h_1orbit_Nms: 6.2547247149972e-08
    h_end_Nms: 2.1481610640736046e-07
    h_peak_Nms: 4.935690097144336e-06
    tau_peak_Nm: 2.723642647015085e-09
  total:
    h_1orbit_Nms: 0.0013899402511463772
    h_end_Nms: 0.0038860190607734302
    h_peak_Nms: 0.0038860190607734302
    tau_peak_Nm: 7.412699563899674e-07
total_h_body_Nms:
- 9.798185407711794e-05
- 0.003841343778017407
- 0.0005793286425276929
orbits: 2.9986111111111113
growth_per_orbit_Nms: 0.0012959396589888232
period_s: 5669.291338582677
model: worst
track: sgp4
step_s: 10.0
field: igrf14
field_year: 2026.634
eclipse_fraction: 0.35802469135802467
torque_stats:
  gg:
    peak_Nm: 1.1694914900330661e-08
    rms_Nm: 1.164491878340731e-08
    mean_body_Nm:
    - -3.682434277829065e-09
    - -1.1047302833487191e-08
    - 1.173414662683464e-26
  aero:
    peak_Nm: 2.2988470113397845e-07
    rms_Nm: 2.2949301692933107e-07
    mean_body_Nm:
    - -1.057353210633829e-26
    - -2.2949263744609205e-07
    - 0.0
  srp:
    peak_Nm: 1.1576507473800941e-07
    rms_Nm: 7.764432592857475e-08
    mean_body_Nm:
    - -3.7691402708635505e-08
    - -1.5391118042500736e-10
    - 0.0
  mag:
    peak_Nm: 5.192264100261216e-07
    rms_Nm: 3.434876946546212e-07
    mean_body_Nm:
    - 3.07436988915361e-08
    - 1.4784340164796235e-08
    - -2.8671315051384678e-08
  gyro:
    peak_Nm: 2.723642647015085e-09
    rms_Nm: 2.7236426470150856e-09
    mean_body_Nm:
    - -1.2180500210286105e-09
    - 0.0
    - 2.436100042057221e-09
  total:
    peak_Nm: 7.412699563899674e-07
    rms_Nm: 4.3750414473057014e-07
    mean_body_Nm:
    - -1.1848188115957029e-08
    - -2.2590951129520818e-07
    - -2.623521500932735e-08
threshold_Nms: 0.04193
orbits_to_threshold: 32.35490148724712
days_to_threshold: 2.1230250319715958
```

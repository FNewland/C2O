# EOSAT-1 wheels, magnetorquers, slew and thrust misalignment (books/S4 H4, H5, WE6.1-6.3, Ch. 4 S4-DR-05)

## Method status

- Reaction-wheel envelope and desaturation trigger: engineering estimate
- Slew time: engineering estimate
- Magnetorquer sizing: reproduces a published open benchmark (VALIDATION.md)

Engineering estimate: no published open benchmark is reproduced for this method yet, so its numbers may not close a verification item (TOOL_MAP principle 6).

| Axis | Envelope (mN m s) | Linear-programme check (mN m s) | Torque (mN m) | Trigger at 70 % (mN m s) |
|---|---|---|---|---|
| X | 73.36 | 73.36 | 4.899 | 35.35 |
| Y | 73.36 | 73.36 | 4.899 | 35.35 |
| Z | 59.90 | 59.90 | 4.000 | 28.86 |
| worst direction | 46.40 |  |  | 18.90 |

| Slew | Angle (deg) | Torque (mN m) | Time (s) | Peak rate (deg/s) | Peak momentum (mN m s) |
|---|---|---|---|---|---|
| 30 deg about Y (WE6.3) | 30.0 | 4.899 | 60.27 | 0.500 | 1.309 |

## Checks

- **pass** desaturation interval, RSS bound (H4): 5.1 orbits against at least 1
- **pass** desaturation interval, RSS bound (H4): 7.9 orbits against at least 1
- **pass** desaturation interval, aerodynamic only (H4): 14.5 orbits against at least 1
- **pass** magnetorquer dipole covers the disturbance: 1.6 vs 0.09053 A m2
- **pass** slew 30 deg about Y (WE6.3): momentum within the wheel envelope: 1.31 mN m s
- **pass** thrust misalignment: one burn fits in 70 % of the Y envelope: 4.8 vs 51.4 mN m s

## Result

```yaml
wheels:
  capacity_per_wheel_Nms: 0.029949849964222692
  envelope_xyz_Nms:
  - 0.0733618502852586
  - 0.07336185028525861
  - 0.05989969992844538
  torque_xyz_Nm:
  - 0.004898979485566356
  - 0.004898979485566357
  - 0.003999999999999999
  inscribed_Nms: 0.04639810805313811
  inscribed_direction:
  - 0.6324555320336758
  - -1.146633409319802e-16
  - 0.7745966692414834
  trigger_fraction: 0.7
  trigger_xyz_Nms:
  - 0.035347073319260965
  - 0.03534707331926094
  - 0.028860764510978205
  trigger_worst_Nms: 0.018895614899701398
  trigger_worst_direction:
  - -0.5247984053261233
  - -0.5323143538053037
  - -0.66425
  singular_values:
  - 1.2247448713915892
  - 1.224744871391589
  - 0.9999999999999997
  condition: 1.2247448713915896
  lp_envelope_xyz_Nms:
  - 0.07336185028525863
  - 0.07336185028525863
  - 0.05989969992844538
  bias_per_wheel_Nms: 0.006534512719466769
  subsets:
  - wheels:
    - 1
    - 2
    - 3
    condition: 2.1753277471610755
    singular_values:
    - 1.224744871391589
    - 1.0876638735805373
    - 0.5630162503052469
    envelope_xyz_Nms:
    - 0.036680925142629314
    - 0.03668092514262932
    - 0.02994984996422269
    inscribed_Nms: 0.023199054026569056
  - wheels:
    - 1
    - 2
    - 4
    condition: 2.1753277471610755
    singular_values:
    - 1.2247448713915894
    - 1.0876638735805375
    - 0.5630162503052472
    envelope_xyz_Nms:
    - 0.03668092514262931
    - 0.036680925142629314
    - 0.02994984996422269
    inscribed_Nms: 0.02319905402656906
  - wheels:
    - 1
    - 3
    - 4
    condition: 2.175327747161075
    singular_values:
    - 1.224744871391589
    - 1.0876638735805375
    - 0.563016250305247
    envelope_xyz_Nms:
    - 0.03668092514262932
    - 0.036680925142629314
    - 0.02994984996422269
    inscribed_Nms: 0.02319905402656906
  - wheels:
    - 2
    - 3
    - 4
    condition: 2.175327747161075
    singular_values:
    - 1.224744871391589
    - 1.0876638735805375
    - 0.563016250305247
    envelope_xyz_Nms:
    - 0.036680925142629314
    - 0.03668092514262932
    - 0.02994984996422269
    inscribed_Nms: 0.02319905402656906
desaturation_interval:
- name: RSS bound (H4)
  per_orbit_Nms: 0.003675
  direction: worst
  threshold_Nms: 0.018895614899701398
  orbits: 5.141663918286095
  days: 0.3373788474382059
- name: RSS bound (H4)
  per_orbit_Nms: 0.003675
  direction: Z
  threshold_Nms: 0.028860764510978205
  orbits: 7.853269254687947
  days: 0.5153053509284408
- name: aerodynamic only (H4)
  per_orbit_Nms: 0.0013000000000000002
  direction: worst
  threshold_Nms: 0.018895614899701398
  orbits: 14.53508838438569
  days: 0.9537440494887743
magnetorquers:
  max_dipole_Am2: 1.6
  b_range_T:
  - 2.473793661273064e-05
  - 4.947587322546128e-05
  torque_range_Nm:
  - 3.958069858036903e-05
  - 7.916139716073806e-05
  dump_time_lower_bound_s: 416.6666666666667
  desat_gain_over_2n: 0.9060818649958251
  dipole_needed_Am2: 0.09052631578947369
slews:
- theta_deg: 29.999999999999996
  inertia_kgm2: 0.15
  torque_Nm: 0.004898979485566357
  rate_max_deg_s: 0.5
  time_s: 60.267197881283714
  peak_rate_deg_s: 0.5
  peak_momentum_Nms: 0.001308996938995747
  accel_time_s: 0.2671978812837216
  rate_limited: true
  name: 30 deg about Y (WE6.3)
  simulated_time_s: 60.267197881283735
thrust:
  torque_Nm: 4.000000000000001e-06
  angular_impulse_Nms: 0.00482742
  impulse_Ns: 0.965484
  burn_time_s: 1206.855
  envelope_axis_Nms: 0.07336185028525861
  ratio_to_envelope: 0.06580286594775303
  saturation_time_s: 18340.46257131465
  max_offset_m: 0.053189172684043474
```

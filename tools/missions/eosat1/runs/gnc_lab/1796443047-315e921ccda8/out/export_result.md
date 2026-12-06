# EOSAT-1 AOCS controller and estimator export for the simulator

## Checks

- **pass** Overlay uses only keys the simulator accepts: all keys known

## Result

```yaml
overlay:
  control:
    modes:
      NOMINAL:
        omega_n_rad_s: 0.04
        zeta: 0.7
        pointing_sigma_deg: 0.02
      FINE_POINT:
        omega_n_rad_s: 0.08
        zeta: 0.75
        pointing_sigma_deg: 0.007
    transitions:
      detumble_exit_rate_dps: 0.5
      detumble_exit_hold_s: 30.0
  magnetorquers:
    bdot_gain_am2_per_tps: 500000.0
    desaturation:
      gain_per_s: 0.002
      deadband_nms: 0.0005
  sensors:
    gyro:
      arw_dps_rtsec: 0.001
      bias_tau_s: 1800.0
      bias_ss_dps: 2.8e-05
    star_tracker:
      nea_cross_arcsec: 6.0
      nea_roll_arcsec: 40.0
errors: []
gains_in_simulator:
  NOMINAL:
    kp:
    - 0.000576
    - 0.00048
    - 0.000192
    kd:
    - 0.01008
    - 0.0084
    - 0.0033599999999999997
  FINE_POINT:
    kp:
    - 0.002304
    - 0.00192
    - 0.000768
    kd:
    - 0.0216
    - 0.018
    - 0.0072
```

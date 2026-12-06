# EOSAT-1 battery through one firing orbit: arc in sunlight, then the longest eclipse

## Battery state of charge

| quantity | value |
|---|---|
| profile | segments |
| SoC min % | 77.050 |
| SoC max % | 90.328 |
| V min | 31.360 |
| V max | 32.701 |

## Methods

- `soc_stepping`: benchmarked (see VALIDATION.md)

## Checks

- **pass** minimum battery voltage: 31.360 V vs 28.4 V

## Values

```yaml
soc_min: 0.7704984902136914
soc_max: 0.9032792302136303
soc_end: 0.7704984902136914
v_min_V: 31.360476056481186
v_max_V: 32.7011001143114
swing: 0.1327807399999389
discharge_energy_per_profile_Wh: 19.211407333333337
```

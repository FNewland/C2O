# EOSAT-1 stowed stick model in X with the iodine thruster module

*Method status: validated against a published open benchmark*

**Modes and effective masses**

| mode | f Hz | m_eff kg | % total | cumulative kg |
|---|---|---|---|---|
| 1 | 122.5 | 3.131 | 25.3 | 3.131 |
| 2 | 128.0 | 0.000 | 0.0 | 3.131 |
| 3 | 270.0 | 4.359 | 35.2 | 7.489 |
| 4 | 335.7 | 2.163 | 17.5 | 9.652 |
| 5 | 548.6 | 0.954 | 7.7 | 10.606 |

**First mode by three routes**

| route | f1 Hz |
|---|---|
| eigen | 122.5 |
| Rayleigh (1 g static shape) | 139.8 |
| Dunkerley | 79.7 |

## Notes

- [TYPICAL, NOT AN ALLOWABLE] Al7075-T7351: books/S1-spacecraft-structures/analysis/ch05_common.py MAT (S1 E-09 temper) [ASSUMPTION: typical, not an allowable]

## Checks

- **pass** Dunkerley <= first mode <= Rayleigh (79.7 <= 122.5 <= 139.8 Hz)
- **pass** sum of effective masses = free mass (11.1880 vs 11.1880 kg)
- **pass** first mode above 100 Hz (122.5 Hz)

## Result

```yaml
EI_Nm2: 19267.704000000005
GA_N: 2042345.8646616545
bc: fixed
n_el: 6
modes:
- mode: 1
  f_hz: 122.47807444802157
  meff_kg: 3.130589192296417
  meff_pct_total: 25.291559155731274
  cum_meff_kg: 3.130589192296417
- mode: 2
  f_hz: 127.97000000000008
  meff_kg: 6.650728646756101e-28
  meff_pct_total: 5.3730236280143e-27
  cum_meff_kg: 3.130589192296417
- mode: 3
  f_hz: 269.9908067324228
  meff_kg: 4.358633978398936
  meff_pct_total: 35.21274825011259
  cum_meff_kg: 7.489223170695354
- mode: 4
  f_hz: 335.6682026230406
  meff_kg: 2.162746424952628
  meff_pct_total: 17.47250302918588
  cum_meff_kg: 9.651969595647982
- mode: 5
  f_hz: 548.6193373412798
  meff_kg: 0.9543702809123384
  meff_pct_total: 7.710213935307307
  cum_meff_kg: 10.60633987656032
mass_free_kg: 11.188
mass_support_kg: 1.19
sum_meff_kg: 11.188000000000002
rayleigh_hz: 139.7832846327005
dunkerley_hz: 79.73211812118028
dunkerley_terms:
- dof: wing +X
  mass_kg: 1.07
  f_hz: 125.47525207624051
- dof: wing -X
  mass_kg: 1.07
  f_hz: 125.47525207624054
- dof: imager
  mass_kg: 1.1
  f_hz: 283.60056892711543
- dof: propulsion module (wet)
  mass_kg: 1.198
  f_hz: 380.31506674520335
```

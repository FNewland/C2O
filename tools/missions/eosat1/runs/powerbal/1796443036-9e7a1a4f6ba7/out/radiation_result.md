# EOSAT-1 wing radiation degradation over 3 years with the radenv fluence

## Radiation degradation

| parameter | fluence e/cm2 | cell | remaining factor | source |
|---|---|---|---|---|
| pmax | 5.254e+12 | ASEC | 0.98731 | given (T10 radenv or user) |
| pmax | 5.254e+12 | Spectrolab | 0.98289 | given (T10 radenv or user) |
| voc | 5.254e+12 | ASEC | 0.99020 | given (T10 radenv or user) |
| voc | 5.254e+12 | Spectrolab | 0.98813 | given (T10 radenv or user) |
| isc | 5.254e+12 | ASEC | 0.98521 | given (T10 radenv or user) |
| isc | 5.254e+12 | Spectrolab | 0.99374 | given (T10 radenv or user) |

## Methods

- `fluence_tables`: benchmarked (see VALIDATION.md)
- `remaining_factor`: engineering estimate

Engineering estimate: this method has no passing open benchmark. Its numbers may not be used to close a verification item.

## Values

```yaml
front_equiv_fused_silica_um: 116.09090909090905
years: 3.0
rear_equiv_fused_silica_mm: 1.3454545454545455
fluence_pmax: 5254000000000.0
RF_pmax_ASEC: 0.9873075613374453
RF_pmax_Spectrolab: 0.9828862366639584
fluence_voc: 5254000000000.0
RF_voc_ASEC: 0.9901961043782599
RF_voc_Spectrolab: 0.9881322786315536
fluence_isc: 5254000000000.0
RF_isc_ASEC: 0.9852086471367469
RF_isc_Spectrolab: 0.9937438161637715
K_EOL_radiation_only_W_m2: 287.5132449336797
config_age_factor: 0.9175
nonradiation_allowance: 0.9292950200412916
```

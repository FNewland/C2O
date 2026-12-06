# Technical budgets and margins

| Review | Phase | Policy | CBE (kg) | MEV (kg) | System margin | Total (kg) | Allocation (kg) | Margin (kg) | Margin (% of allocation) |
|---|---|---|---|---|---|---|---|---|---|
| SRR | A | d1_table_8_4 | 12.000 | 13.251 | 20 % | 16.286 | 12.00 | -4.286 | -35.7 % |
| PDR | B | d1_table_8_4 | 12.000 | 13.251 | 10 % | 14.961 | 12.00 | -2.961 | -24.7 % |
| CDR | C | d1_table_8_4 | 12.000 | 13.055 | 5 % | 14.093 | 12.00 | -2.093 | -17.4 % |
| AR | D | d1_table_8_4 | 12.000 | 12.000 | 0 % | 12.386 | 12.00 | -0.386 | -3.2 % |

## Checks

- **FAIL** mass at SRR under d1_table_8_4: margin not negative: -4.286 kg (-35.7 %)
- **FAIL** mass at PDR under d1_table_8_4: margin not negative: -2.961 kg (-24.7 %)
- **FAIL** mass at CDR under d1_table_8_4: margin not negative: -2.093 kg (-17.4 %)
- **FAIL** mass at AR under d1_table_8_4: margin not negative: -0.386 kg (-3.2 %)

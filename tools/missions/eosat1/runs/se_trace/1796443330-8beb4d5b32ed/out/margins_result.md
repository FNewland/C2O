# Technical budgets and margins

| Review | Phase | Policy | Capability (W) | Demand (W) | Required (W) | Margin (W) | Margin (% of required) | (C - D)/C | Notes |
|---|---|---|---|---|---|---|---|---|---|
| CDR | C | gsfc_std_1000_rev_i | 45.67 | 39.20 | 39.20 | +6.47 | +16.5 % | 14.2 % | preA >25 %: NOT met, A >20 %: NOT met, B >15 %: NOT met, C >10 %: met, D >5 %: met |
| AR | D | gsfc_std_1000_rev_i | 45.67 | 39.20 | 39.20 | +6.47 | +16.5 % | 14.2 % | preA >25 %: NOT met, A >20 %: NOT met, B >15 %: NOT met, C >10 %: met, D >5 %: met |
| CDR | C | esa_sre_pa_2011_097 | 45.67 | 39.20 | 51.74 | -6.07 | -11.7 % | 14.2 % | - |
| AR | D | esa_sre_pa_2011_097 | 45.67 | 39.20 | 51.74 | -6.07 | -11.7 % | 14.2 % | - |

## Checks

- **pass** power at CDR under gsfc_std_1000_rev_i: margin above the policy threshold: +6.47 W; (C - D)/C = 14.2 %
- **pass** power at AR under gsfc_std_1000_rev_i: margin above the policy threshold: +6.47 W; (C - D)/C = 14.2 %
- **FAIL** power at CDR under esa_sre_pa_2011_097: margin not negative: -6.07 W; (C - D)/C = 14.2 %
- **FAIL** power at AR under esa_sre_pa_2011_097: margin not negative: -6.07 W; (C - D)/C = 14.2 %

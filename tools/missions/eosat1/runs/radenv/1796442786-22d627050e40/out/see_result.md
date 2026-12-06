# EOSAT-1 OBC SDRAM upset rate and EDAC scrubbing (books/D3 Ch. 7, NUMBERS 7-4 to 7-22)

| term | spectrum | rate (bit^-1 day^-1) | upsets per day |
|---|---|---|---|
| p (AP-8) | AP8MIN orbit average (EOSAT-1 TLE) | 1.77e-09 | 3.79 |
| ions + p | GCR LIS (upper bound) | 5.02e-09 | 10.8 |
| ions + p | GCR force field 400 MV | 2.47e-09 | 5.31 |

## Methods and validation status

- `see`: **engineering estimate** (closed-form step cross section and Monte Carlo only; CREME96/OMERE case (D3 R13) open)
- `range_energy`: **validated** (NIST PSTAR/ESTAR published tables (benchmarks nist_*))
- `trapped_spectra`: **engineering estimate** (AP-8/AE-8 model output through IRBEM; SPENVIS comparison (D3 Appendix C R2) open)

Rows from a method marked 'engineering estimate' have no passing published benchmark yet and may not close a verification item (TOOL_MAP principle 6).

## Checks

- **pass** simulator / GCR LIS (upper bound) within [0.5, 4.0]: 12.96 / 10.8 = 1.20
- **pass** simulator / GCR force field 400 MV within [0.5, 4.0]: 12.96 / 5.31 = 2.44

## Result

```yaml
device:
  name: generic commercial SDRAM, 256 MB per OBC
  source: '[ASSUMPTION, D3 PLAN Q4] per-bit Weibull parameters for teaching; X-12 proposed'
  bits: 2147483648
  devices: 2
  heavy_ion:
    sigma_sat_cm2: 1.0e-10
    L0: 0.5
    W: 15.0
    s: 1.5
  proton:
    sigma_sat_cm2: 2.0e-15
    E0_MeV: 5.0
    W: 30.0
    s: 1.2
  sel:
    sigma_sat_cm2: 1.0e-05
    L0: 8.0
    W: 30.0
    s: 2.0
seed: 7
trapped_proton:
  rate_per_bit_day: 1.7669990386121827e-09
  shield: 300 sector rays (seed 7), mean 6.73 g/cm2
  upsets_per_day: 3.794601541451383
heavy_ion:
  GCR LIS (upper bound):
    rate_per_bit_day: 3.2548936482453858e-09
    flux_LET_gt_1: 0.004748443880771238
    flux_LET_gt_10: 7.347729364749556e-05
    flux_LET_gt_30: 6.312152163943791e-06
    total_per_bit_day: 5.021892686857568e-09
    upsets_per_day: 10.784432427037412
    sel_rate_per_day: 6.191267360110939e-05
    sel_p_at_least_one:
      2 yr: 0.04421970383137419
    ratio_reference_over_this: 1.201732227234163
  GCR force field 400 MV:
    rate_per_bit_day: 7.062005473829814e-10
    flux_LET_gt_1: 0.0015278317363910888
    flux_LET_gt_10: 5.654586687797954e-06
    flux_LET_gt_30: 4.860824127058477e-07
    total_per_bit_day: 2.4731995859951643e-09
    upsets_per_day: 5.311155669164985
    sel_rate_per_day: 9.154754611311469e-06
    sel_p_at_least_one:
      2 yr: 0.006665236357784932
    ratio_reference_over_this: 2.4401468921805414
edac:
  words: 67108864
  per_year:
    GCR LIS (upper bound):
      1 h: 1.318753687912008e-05
      24 h: 0.00031650088509888193
      7 d: 0.0022155061956921737
      30 d: 0.00949502655296646
      no_scrub_2yr: 0.46240779312946656
      scrub_h_for_target: 75.82917182838798
    GCR force field 400 MV:
      1 h: 3.1985059385198018e-06
      24 h: 7.676414252447524e-05
      7 d: 0.0005373489976713267
      30 d: 0.0023029242757342575
      no_scrub_2yr: 0.11215241222825834
      scrub_h_for_target: 312.64597259518547
    simulator:
      1 h: 1.904491782188416e-05
      24 h: 0.0004570780277252198
      7 d: 0.0031995461940765384
      30 d: 0.013712340831756594
      no_scrub_2yr: 0.6677909985065461
      scrub_h_for_target: 52.50744630942533
```

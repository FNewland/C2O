# EOSAT-1 collision exposure (books/L2 Chapter 9, C2 and C4)

*Method status: validated against closed forms only (Poisson, kinetic flux); no published numerical case yet. Fluxes are inputs (ORDEM/MASTER output or a calibrated screening value).*

**Collision exposure by phase**

| Phase | Measure | Flux (1/m²/yr) | Area (m²) | Duration (yr) | Expected impacts | Probability |
|---|---|---|---|---|---|---|
| operations catalogued 10 cm | collision_probability_large_ops | 1.2e-05 | 2.139 | 2 | 5.13e-05 | 5.13e-05 |
| operations 1 cm | collision_probability_small_ops | 0.000415 | 0.214 | 2 | 0.000178 | 0.000178 |
| post-EOL disposal mean | cumulative_pc_1cm_post_eol | 0.000415 | 0.214 | 1.46 | 0.00013 | 0.00013 |
| post-EOL disposal solar minimum | cumulative_pc_1cm_post_eol | 0.000415 | 0.214 | 4.17 | 0.000371 | 0.000371 |
| post-EOL natural mean | - | 0.000415 | 0.214 | 4.95 | 0.00044 | 0.00044 |
| post-EOL natural solar minimum | - | 0.000415 | 0.214 | 14.1 | 0.00126 | 0.00126 |

## Result

```yaml
phases:
  operations catalogued 10 cm:
    name: operations catalogued 10 cm
    measure: collision_probability_large_ops
    flux_per_m2_yr: 1.1991887999999998e-05
    area_m2: 2.1392026804976303
    years: 2.0
    expected_impacts: 5.1306157907654725e-05
    probability: 5.130484176924387e-05
    probability_linear: 5.1306157907654725e-05
    flux_basis: S v = 5e-08 /km3 x 7.6 km/s
    area_basis: (sqrt 0.214 + sqrt 1)^2
    duration_basis: given
  operations 1 cm:
    name: operations 1 cm
    measure: collision_probability_small_ops
    flux_per_m2_yr: 0.0004154200218222685
    area_m2: 0.214
    years: 2.0
    expected_impacts: 0.00017779976933993092
    probability: 0.0001777839638976908
    probability_linear: 0.00017779976933993092
    flux_basis: -ln(1 - 0.00012) / (0.112 m2 x 2.58 yr)
    area_basis: given
    duration_basis: given
  post-EOL disposal mean:
    name: post-EOL disposal mean
    measure: cumulative_pc_1cm_post_eol
    flux_per_m2_yr: 0.0004154200218222685
    area_m2: 0.214
    years: 1.45921
    expected_impacts: 0.0001297236007092603
    probability: 0.00012971518696679407
    probability_linear: 0.0001297236007092603
    flux_basis: -ln(1 - 0.00012) / (0.112 m2 x 2.58 yr)
    area_basis: given
    duration_basis: lifetime disposal, mean (eosat1_lifetime.yaml)
  post-EOL disposal solar minimum:
    name: post-EOL disposal solar minimum
    measure: cumulative_pc_1cm_post_eol
    flux_per_m2_yr: 0.0004154200218222685
    area_m2: 0.214
    years: 4.169171
    expected_impacts: 0.00037063882106936464
    probability: 0.00037057014298670605
    probability_linear: 0.00037063882106936464
    flux_basis: -ln(1 - 0.00012) / (0.112 m2 x 2.58 yr)
    area_basis: given
    duration_basis: lifetime disposal, solar minimum (eosat1_lifetime.yaml)
  post-EOL natural mean:
    name: post-EOL natural mean
    measure: ''
    flux_per_m2_yr: 0.0004154200218222685
    area_m2: 0.214
    years: 4.950824
    expected_impacts: 0.00044012768262129706
    probability: 0.00044003084064092547
    probability_linear: 0.00044012768262129706
    flux_basis: -ln(1 - 0.00012) / (0.112 m2 x 2.58 yr)
    area_basis: given
    duration_basis: lifetime natural, mean (eosat1_lifetime.yaml)
  post-EOL natural solar minimum:
    name: post-EOL natural solar minimum
    measure: ''
    flux_per_m2_yr: 0.0004154200218222685
    area_m2: 0.214
    years: 14.145209
    expected_impacts: 0.0012575074487325573
    probability: 0.0012567171175579077
    probability_linear: 0.0012575074487325573
    flux_basis: -ln(1 - 0.00012) / (0.112 m2 x 2.58 yr)
    area_basis: given
    duration_basis: lifetime natural, solar minimum (eosat1_lifetime.yaml)
measures:
  collision_probability_large_ops:
    probability: 5.130484176924387e-05
    phase: operations catalogued 10 cm
  collision_probability_small_ops:
    probability: 0.0001777839638976908
    phase: operations 1 cm
  cumulative_pc_1cm_post_eol:
    probability: 0.00037057014298670605
    phase: post-EOL disposal solar minimum
```

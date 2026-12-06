# EOSAT-1 meteoroid and debris flux at reference sizes (books/D3 R15.1-R15.6)

## Cumulative flux

| d (mm) | debris, tumbling plate (m⁻² yr⁻¹) | debris, stream-normal (m⁻² yr⁻¹) | Grün, plate at 1 AU (m⁻² yr⁻¹) | Grün × G × ξ (m⁻² yr⁻¹) |
|---|---|---|---|---|
| 0.1 | 3.132 | 12.53 | 4.669 | 6.064 |
| 1 | 0.009909 | 0.03964 | 0.00135 | 0.001753 |
| 10 | 4.277e-05 | 0.0001711 | 4.169e-07 | 5.414e-07 |
| 100 | 4.78e-06 | 1.912e-05 | 4.132e-11 | 5.367e-11 |

## Face factors

| face | area (m²) | meteoroid unblocked fraction | debris face factor |
|---|---|---|---|
| +X | 0.0827 | 0.7112 | 0.6364 |
| -X | 0.0827 | 0.7112 | 0.0000 |
| +Y | 0.0366 | 0.7112 | 0.3184 |
| -Y | 0.0366 | 0.7112 | 0.3184 |
| +Z | 0.0226 | 1.0000 | 0.0000 |
| -Z | 0.0226 | 0.1144 | 0.0000 |

## Notes

- [SCREENING] NASA-90 engineering estimate: use ORDEM 3.x or MASTER-8 to close a requirement
- speed 10 km/s is above the 8 km/s validated for the Cour-Palais equation (JSC-64399 Table 4-1): extrapolated
- speed 20 km/s is above the 8 km/s validated for the Cour-Palais equation (JSC-64399 Table 4-1): extrapolated

## Checks

- **pass** particle-in-a-box flux within a factor of 3 of the debris model: ratio 1.74

## Result

```yaml
orbit:
  altitude_km: 505.8
  altitude_source: case file
  inclination_deg: 97.39
  year: 2027.0
  S_sfu: 139.31898734177216
meteoroid_factors:
  focusing: spenvis
  G: 1.9410500014526861
  xi_mean: 0.6691337449815232
  eta_deg: 70.22864469787116
  xi_mean_sphere_grid: 0.6691316543417283
  ecss_table_j6:
    G_bar: 1.979685977779931
    sf: 0.6536996925900805
    K: 1.0866143296299886
sizes:
- d_mm: 0.1
  debris_stream_normal_per_m2_yr: 12.52630538615364
  debris_tumbling_per_m2_yr: 3.13157634653841
  grun_plate_per_m2_yr: 4.668508896785533
  met_corrected_per_m2_yr: 6.063562326897835
- d_mm: 1.0
  debris_stream_normal_per_m2_yr: 0.039637307695998096
  debris_tumbling_per_m2_yr: 0.009909326923999524
  grun_plate_per_m2_yr: 0.0013499116262697215
  met_corrected_per_m2_yr: 0.0017532949947522607
- d_mm: 10.0
  debris_stream_normal_per_m2_yr: 0.0001710683973421649
  debris_tumbling_per_m2_yr: 4.276709933554122e-05
  grun_plate_per_m2_yr: 4.1685893416104985e-07
  met_corrected_per_m2_yr: 5.414255782076631e-07
- d_mm: 100.0
  debris_stream_normal_per_m2_yr: 1.911801793268836e-05
  debris_tumbling_per_m2_yr: 4.77950448317209e-06
  grun_plate_per_m2_yr: 4.132430686198807e-11
  met_corrected_per_m2_yr: 5.367292122888454e-11
faces:
  +X:
    area_m2: 0.082716
    unblocked: 0.7111673735825874
    unblocked_grid: 0.7111672457310246
    debris_factor: 0.6364429422602572
    debris_factor_closed: 0.6366197723675814
  -X:
    area_m2: 0.082716
    unblocked: 0.7111673735825874
    unblocked_grid: 0.7111672457310246
    debris_factor: 0.0
    debris_factor_closed: 0.0
  +Y:
    area_m2: 0.0366
    unblocked: 0.7111673735825874
    unblocked_grid: 0.7111672457310246
    debris_factor: 0.3183603214494844
    debris_factor_closed: 0.3183098861837907
  -Y:
    area_m2: 0.0366
    unblocked: 0.7111673735825874
    unblocked_grid: 0.7111672457310246
    debris_factor: 0.31836032144948434
    debris_factor_closed: 0.3183098861837907
  +Z:
    area_m2: 0.022600000000000002
    unblocked: 1.0
    unblocked_grid: 1.0
    debris_factor: 0.0
    debris_factor_closed: 0.0
  -Z:
    area_m2: 0.022600000000000002
    unblocked: 0.11442489476589968
    unblocked_grid: 0.11474337861210544
    debris_factor: 0.0
    debris_factor_closed: 0.0
wings:
  area_m2: 0.285912
  debris_factor: 0.4052847345693511
  debris_factor_grid: 0.4051722124527241
geometry:
  from: 'EOSAT-1 geometry.yaml (NOMINAL attitude: +X ram, -Z nadir)'
  bus_size_m:
  - 0.1
  - 0.226
  - 0.366
  source: geometry.yaml
  wings:
  - wing_py
  - wing_my
particle_in_box:
  objects: 1200000.0
  source: 'ESA Space Environment Report 2025: more than 1.2 million objects larger
    than 1 cm'
  flux_per_m2_yr: 0.00029793685891456274
  model_per_m2_yr: 0.0001710683973421649
  ratio: 1.7416241897598426
```

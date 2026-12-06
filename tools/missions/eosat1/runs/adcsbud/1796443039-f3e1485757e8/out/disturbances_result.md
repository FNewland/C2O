# EOSAT-1 worst-case disturbance torques at 513 km with orbenv densities

## Method status

- Gravity-gradient torque: engineering estimate
- Momentum accumulation: engineering estimate
- Aerodynamic torque: reproduces a published open benchmark (VALIDATION.md)
- Solar radiation pressure torque: reproduces a published open benchmark (VALIDATION.md)
- Residual-dipole torque: reproduces a published open benchmark (VALIDATION.md)

Engineering estimate: no published open benchmark is reproduced for this method yet, so its numbers may not close a verification item (TOOL_MAP principle 6).

| Source | Torque (N m) | Status |
|---|---|---|
| Gravity gradient | 2.198e-07 | engineering estimate |
| Aerodynamic | 2.291e-07 | benchmarked |
| Solar pressure | 1.158e-07 | benchmarked |
| Residual dipole | 5.532e-07 | benchmarked |
| sum of magnitudes | 1.118e-06 |  |
| RSS | 6.482e-07 |  |

| Case | Density (kg/m3) | Aerodynamic torque (N m) | Momentum (mN m s/orbit) |
|---|---|---|---|
| NRLMSIS 2.0 F10.7 70 | 7.623e-14 | 8.73e-09 | 0.0495 |
| NRLMSIS 2.0 F10.7 140 | 4.689e-13 | 5.37e-08 | 0.3045 |
| NRLMSIS 2.0 F10.7 200 | 1.114e-12 | 1.276e-07 | 0.7233 |

## Checks

- **pass** gravity gradient: closed form equals the vector-form search: 2.19781e-07 vs 2.19780e-07 N m

## Result

```yaml
gravity_gradient: 2.1978112770869061e-07
aerodynamic: 2.290562137319284e-07
solar_pressure: 1.1576508705899468e-07
magnetic: 5.531570788914661e-07
total: 1.1177595073910796e-06
rss: 6.481934915251979e-07
dominant: magnetic
r_m: 6891137.0
v_m_s: 7605.424262664998
n_rad_s: 0.0011036530347118332
period_s: 5669.291338582677
period_source: EOSAT-1 TLE mean motion 15.24 rev/day
b_equator_T: 2.473793661273064e-05
b_pole_T: 4.947587322546128e-05
b_used_T: 4.947587322546128e-05
gg_search_Nm: 2.1978025518392452e-07
gg_comment_formula_Nm: 4.3956225541738123e-07
momentum_per_orbit:
  bound_rss_x_period_Nms: 0.003674797747229468
  aero_secular_per_orbit_Nms: 0.0012985864085589642
  magnetic_cyclic_amplitude_Nms: 0.0002506027988388112
density_cases:
- name: NRLMSIS 2.0 F10.7 70
  rho_kg_m3: 7.623e-14
  aero_torque_Nm: 8.730477586392452e-09
  aero_momentum_per_orbit_Nms: 4.949562096222492e-05
- name: NRLMSIS 2.0 F10.7 140
  rho_kg_m3: 4.689e-13
  aero_torque_Nm: 5.3702229309450607e-08
  aero_momentum_per_orbit_Nms: 0.0003044535834866491
- name: NRLMSIS 2.0 F10.7 200
  rho_kg_m3: 1.114e-12
  aero_torque_Nm: 1.2758431104868415e-07
  aero_momentum_per_orbit_Nms: 0.0007233126295673432
```

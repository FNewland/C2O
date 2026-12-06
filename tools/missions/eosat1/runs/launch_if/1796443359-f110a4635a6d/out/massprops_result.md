# EOSAT-1 mass properties at the dispenser interface with the iodine load and the weighed dry mass

| Quantity | Value | Note |
|---|---|---|
| Centre of gravity | (0.00, -5.10, 0.40) mm |  |
| CG shift on moving battery moved 30 mm in -Y (Problem 4.2) | 1.45 mm | (0.00, -6.55, 0.40) mm |
| CG box use (wet) | X 0.0 %, Y 11.3 %, Z 0.6 % | exopod-nova Table 2 (6U, 6UXL; a guideline, not a hard limit) (V) |
| CG box use (battery moved 30 mm in -Y (Problem 4.2)) | X 0.0 %, Y 14.6 %, Z 0.6 % | exopod-nova Table 2 (6U, 6UXL; a guideline, not a hard limit) (V) |
| Uniform box inertia (12.00 kg) | (0.185, 0.144, 0.061) kg m² | config (0.180, 0.150, 0.060) |
| Unguided tip-off bound (offset 5.10 mm) | 30.3 deg/s | m v e / I_xx = 30.2 deg/s; engineering estimate (no published benchmark; may not close a verification item) |
| Guided fraction for 10 deg/s | 0.33 | H = I_xx w = 0.0314 N m s |
| Tip-off for 5 mm offset in Y (Problem 4.3), about X (rate; guided fraction) | 29.7 deg/s | 0.34 |
| Tip-off for 5 mm offset in X (Problem 4.3), about Y (rate; guided fraction) | 35.6 deg/s | 0.28 |

*Method: validated (3 published benchmarks pass)*

## Result

```yaml
provenance:
  mass[1]: subsystems/prop.yaml:propellant_mass_kg (blob 1790206b02)
  cg[0]: v2_extensions.yaml
    [V2]:v2.s1e10.cg_wet_x (blob bce4a8a452) [EXTENSION]
  cg[1]: v2_extensions.yaml
    [V2]:v2.s1e10.cg_wet_y (blob bce4a8a452) [EXTENSION]
  cg[2]: v2_extensions.yaml
    [V2]:v2.s1e10.cg_wet_z (blob bce4a8a452) [EXTENSION]
  inertia: subsystems/aocs.yaml:mass_properties.inertia_kgm2 (blob cf4d115830)
  envelope: geometry.yaml:bus.size_m (blob 883a5e0e06)
  box_inertia_mass: subsystems/aocs.yaml:mass_properties.mass_kg (blob cf4d115830)
  ejection.velocity: v2_extensions.yaml
    [V2]:v2.a5.ejection_velocity (blob bce4a8a452) [EXTENSION]
mass_kg: 12.408
cg_mm:
- 0.0
- -5.1
- 0.4
moves:
- name: battery moved 30 mm in -Y (Problem 4.2)
  shift_mm: 1.4506769825918762
  cg_mm:
  - 0.0
  - -6.550676982591876
  - 0.4
cg_box:
  source: exopod-nova Table 2 (6U, 6UXL; a guideline, not a hard limit) (V)
  wet:
    x: 0.0
    y: 11.333333333333332
    z: 0.5714285714285714
  battery moved 30 mm in -Y (Problem 4.2):
    x: 0.0
    y: 14.55705996131528
    z: 0.5714285714285714
inertia_diag_kgm2:
- 0.18
- 0.15
- 0.06
box_inertia_kgm2:
- 0.185032
- 0.143956
- 0.061076000000000005
box_inertia_max_dev_pct: 4.19850509878017
tipoff:
  momentum_kg_m_s: 18.612
  kinetic_energy_j: 13.959
  offset_xy_mm: 5.1
  unguided_rate_deg_s: 30.28521590536
  unguided_rate_vector_deg_s:
  - -30.2442679124249
  - 0.41338425972088705
  - -1.5191031332832592
  closed_form_about_x_deg_s: 30.214356368428827
  method: engineering estimate (no published benchmark; may not close a verification
    item)
  rate_limit_deg_s: 10.0
  guided_fraction: 0.3301941129047774
  h_at_limit_x_nms: 0.03141592653589793
  h_over_wheel_capacity: 0.8490790955648089
  offsets:
  - name: 5 mm offset in Y (Problem 4.3)
    rate_deg_s: 29.651243051396953
    about: x
    closed_form_deg_s: 29.621918008263563
    guided_fraction: 0.3372539890710879
  - name: 5 mm offset in X (Problem 4.3)
    rate_deg_s: 35.55579106207629
    about: y
    closed_form_deg_s: 35.54630160991627
    guided_fraction: 0.28124813711896207
method: validated (3 published benchmarks pass)
```

# EOSAT-1 rail-end bearing under the axial limit load at the iodine wet mass

*Method status: validated against a published open benchmark*

**Factor sets**

| factor set | DLL | yield | ultimate | test | source |
|---|---|---|---|---|---|
| ECSS Phase B | 1.5 | 1.65 | 1.875 | 1.25 | ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one); ecss Table 4-2 (global flight loads, satellite); ecss Table 4-2 (qualification test KQ x limit); ecss Table 4-3 (metallic parts); ecss clause 4.1.4.2 (typical 1.2 before model correlation) |
| ECSS correlated | 1.25 | 1.375 | 1.562 | 1.25 | ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one); ecss Table 4-2 (global flight loads, satellite); ecss Table 4-2 (qualification test KQ x limit); ecss Table 4-3 (metallic parts); ecss clause 4.1.4.2 (typical 1.2 before model correlation) |
| ECSS analysis only | 1.5 | 1.875 | 3 | 1.25 | ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one); ecss Table 4-2 (global flight loads, satellite); ecss Table 4-2 (qualification test KQ x limit); ecss Table 4-3 (metallic parts); ecss clause 4.1.4.2 (typical 1.2 before model correlation) |
| GEVS protoflight | 1 | 1.25 | 1.4 | 1.25 | gevs Table 2.2-2 (protoflight structural load 1.25 x limit); gevs Table 2.2-3 (metallic, static); Table 2.2-2 note 1 (analysis only) |
| NASA-STD-5001B protoflight | 1 | 1.25 | 1.4 | 1.2 | nasa-std-5001 Table 1 (metallic); nasa-std-5001 Table 1 (metallic); prototype yield 1.0 with the footnote on detrimental yielding; nasa-std-5001 Table 1 (qualification test factor) |

**Margins of safety**

| element | case | factor set | force N | stress MPa | yield / ult. factor | MoS yield | MoS ult. |
|---|---|---|---|---|---|---|---|
| rail end 7075-T7351 | axial limit | ECSS Phase B | 303.5 | 7.183 | 1.65 / 1.875 | +35.70 | +36.50 |
| rail end 7075-T7351 | axial limit | ECSS correlated | 303.5 | 7.183 | 1.375 / 1.562 | +43.05 | +44.00 |
| rail end 7075-T7351 | axial limit | ECSS analysis only | 303.5 | 7.183 | 1.875 / 3 | +31.30 | +22.44 |
| rail end 7075-T7351 | axial limit | GEVS protoflight | 303.5 | 7.183 | 1.25 / 1.4 | +47.45 | +49.22 |
| rail end 7075-T7351 | axial limit | NASA-STD-5001B protoflight | 303.5 | 7.183 | 1.25 / 1.4 | +47.45 | +49.22 |
| rail end 7075-T6 | axial limit | ECSS Phase B | 303.5 | 7.183 | 1.65 / 1.875 | +41.44 | +41.47 |
| rail end 7075-T6 | axial limit | ECSS correlated | 303.5 | 7.183 | 1.375 / 1.562 | +49.93 | +49.97 |
| rail end 7075-T6 | axial limit | ECSS analysis only | 303.5 | 7.183 | 1.875 / 3 | +36.35 | +25.55 |
| rail end 7075-T6 | axial limit | GEVS protoflight | 303.5 | 7.183 | 1.25 / 1.4 | +55.02 | +55.88 |
| rail end 7075-T6 | axial limit | NASA-STD-5001B protoflight | 303.5 | 7.183 | 1.25 / 1.4 | +55.02 | +55.88 |

## Notes

- [TYPICAL, NOT AN ALLOWABLE] Al7075-T7351: books/S1-spacecraft-structures/analysis/ch05_common.py MAT (S1 E-09 temper) [ASSUMPTION: typical, not an allowable]
- [TYPICAL, NOT AN ALLOWABLE] Al7075-T6: books/S1 analysis/ch04_factor_chain.py (typical 7075-T6, NUMBERS H6.7) [ASSUMPTION: typical, not an allowable]

## Checks

- **pass** rail end 7075-T7351, axial limit, ECSS Phase B: MoS >= 0 (yield +35.70, ultimate +36.50)
- **pass** rail end 7075-T7351, axial limit, ECSS correlated: MoS >= 0 (yield +43.05, ultimate +44.00)
- **pass** rail end 7075-T7351, axial limit, ECSS analysis only: MoS >= 0 (yield +31.30, ultimate +22.44)
- **pass** rail end 7075-T7351, axial limit, GEVS protoflight: MoS >= 0 (yield +47.45, ultimate +49.22)
- **pass** rail end 7075-T7351, axial limit, NASA-STD-5001B protoflight: MoS >= 0 (yield +47.45, ultimate +49.22)
- **pass** rail end 7075-T6, axial limit, ECSS Phase B: MoS >= 0 (yield +41.44, ultimate +41.47)
- **pass** rail end 7075-T6, axial limit, ECSS correlated: MoS >= 0 (yield +49.93, ultimate +49.97)
- **pass** rail end 7075-T6, axial limit, ECSS analysis only: MoS >= 0 (yield +36.35, ultimate +25.55)
- **pass** rail end 7075-T6, axial limit, GEVS protoflight: MoS >= 0 (yield +55.02, ultimate +55.88)
- **pass** rail end 7075-T6, axial limit, NASA-STD-5001B protoflight: MoS >= 0 (yield +55.02, ultimate +55.88)

## Result

```yaml
mass_kg: 12.378
cases:
  axial limit:
    axial_N: 1213.867137
    lateral_N: 0.0
factor_sets:
- label: ECSS Phase B
  standard: ecss
  dll: 1.5
  yield: 1.6500000000000001
  ultimate: 1.875
  test: 1.25
  sources:
  - ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one)
  - ecss Table 4-2 (global flight loads, satellite)
  - ecss Table 4-2 (qualification test KQ x limit)
  - ecss Table 4-3 (metallic parts)
  - ecss clause 4.1.4.2 (typical 1.2 before model correlation)
- label: ECSS correlated
  standard: ecss
  dll: 1.25
  yield: 1.375
  ultimate: 1.5625
  test: 1.25
  sources:
  - ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one)
  - ecss Table 4-2 (global flight loads, satellite)
  - ecss Table 4-2 (qualification test KQ x limit)
  - ecss Table 4-3 (metallic parts)
  - ecss clause 4.1.4.2 (typical 1.2 before model correlation)
- label: ECSS analysis only
  standard: ecss
  dll: 1.5
  yield: 1.875
  ultimate: 3.0
  test: 1.25
  sources:
  - ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one)
  - ecss Table 4-2 (global flight loads, satellite)
  - ecss Table 4-2 (qualification test KQ x limit)
  - ecss Table 4-3 (metallic parts)
  - ecss clause 4.1.4.2 (typical 1.2 before model correlation)
- label: GEVS protoflight
  standard: gevs
  dll: 1.0
  yield: 1.25
  ultimate: 1.4
  test: 1.25
  sources:
  - gevs Table 2.2-2 (protoflight structural load 1.25 x limit)
  - gevs Table 2.2-3 (metallic, static); Table 2.2-2 note 1 (analysis only)
- label: NASA-STD-5001B protoflight
  standard: nasa-std-5001
  dll: 1.0
  yield: 1.25
  ultimate: 1.4
  test: 1.2
  sources:
  - nasa-std-5001 Table 1 (metallic)
  - nasa-std-5001 Table 1 (metallic); prototype yield 1.0 with the footnote on detrimental
    yielding
  - nasa-std-5001 Table 1 (qualification test factor)
margins:
- element: rail end 7075-T7351
  case: axial limit
  factors: ECSS Phase B
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.6500000000000001
  ultimate_factor: 1.875
  mos_yield: 35.70463108891748
  mos_ultimate: 36.49778863428719
  material: Al7075-T7351
- element: rail end 7075-T7351
  case: axial limit
  factors: ECSS correlated
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.375
  ultimate_factor: 1.5625
  mos_yield: 43.04555730670098
  mos_ultimate: 43.99734636114463
  material: Al7075-T7351
- element: rail end 7075-T7351
  case: axial limit
  factors: ECSS analysis only
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.875
  ultimate_factor: 3.0
  mos_yield: 31.300075358247383
  mos_ultimate: 22.436117896429494
  material: Al7075-T7351
- element: rail end 7075-T7351
  case: axial limit
  factors: GEVS protoflight
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.25
  ultimate_factor: 1.4
  mos_yield: 47.450113037371075
  mos_ultimate: 49.22025263520606
  material: Al7075-T7351
- element: rail end 7075-T7351
  case: axial limit
  factors: NASA-STD-5001B protoflight
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.25
  ultimate_factor: 1.4
  mos_yield: 47.450113037371075
  mos_ultimate: 49.22025263520606
  material: Al7075-T7351
- element: rail end 7075-T6
  case: axial limit
  factors: ECSS Phase B
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.6500000000000001
  ultimate_factor: 1.875
  mos_yield: 41.44236652350688
  mos_ultimate: 41.4727427699253
  material: Al7075-T6
- element: rail end 7075-T6
  case: axial limit
  factors: ECSS correlated
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.375
  ultimate_factor: 1.5625
  mos_yield: 49.930839828208256
  mos_ultimate: 49.96729132391035
  material: Al7075-T6
- element: rail end 7075-T6
  case: axial limit
  factors: ECSS analysis only
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.875
  ultimate_factor: 3.0
  mos_yield: 36.349282540686055
  mos_ultimate: 25.545464231203308
  material: Al7075-T6
- element: rail end 7075-T6
  case: axial limit
  factors: GEVS protoflight
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.25
  ultimate_factor: 1.4
  mos_yield: 55.023923811029086
  mos_ultimate: 55.88313763829281
  material: Al7075-T6
- element: rail end 7075-T6
  case: axial limit
  factors: NASA-STD-5001B protoflight
  force_N: 303.46678425
  stress_MPa: 7.182645781065089
  yield_factor: 1.25
  ultimate_factor: 1.4
  mos_yield: 55.023923811029086
  mos_ultimate: 55.88313763829281
  material: Al7075-T6
```

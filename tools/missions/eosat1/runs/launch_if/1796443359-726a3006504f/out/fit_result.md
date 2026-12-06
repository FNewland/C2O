# EOSAT-1 against a CDS Rev. 14.1 6U slot, weighed mass and the iodine thruster length

| No. | Requirement | Source clause (status) | Value | Limit | Margin | Verdict | Note |
|---|---|---|---|---|---|---|---|
| LI-01 | Launch mass within the slot allowance | cds-14.1 2.2.10, Table 1 (V) | 12.41 kg | 12.00 kg | -0.41 kg (-3.4 %) | FAIL |  |
| LI-02 | Envelope X within the specified size | cds-14.1 Appendix B 6U drawing, as read for SpaceCDF cubesat_standards.py (F1, Nov 2026); drawing dimensions not readable in the text extraction of 2026-12-04 (C) [TO CONFIRM] | 226.0 mm | 226.3 mm | +0.3 mm | pass |  |
| LI-03 | Envelope Y within the specified size | cds-14.1 Appendix B 6U drawing, as read for SpaceCDF cubesat_standards.py (F1, Nov 2026); drawing dimensions not readable in the text extraction of 2026-12-04 (C) [TO CONFIRM] | 113.0 mm | 100.0 mm | -13.0 mm | FAIL |  |
| LI-04 | Envelope Z within the specified size | cds-14.1 Appendix B 6U drawing, as read for SpaceCDF cubesat_standards.py (F1, Nov 2026); drawing dimensions not readable in the text extraction of 2026-12-04 (C) [TO CONFIRM] | 366.0 mm | 366.0 mm | -0.0 mm | pass |  |
| LI-05 | Centre of gravity inside the allowed box | cds-14.1 Table 2 (6U: X +-4.5 cm, Y +-2 cm, Z +-7 cm from the geometric centre) (V) | (0.0, -5.1, 0.4) mm | ±(20, 45, 70) mm | X 0.0 %, Y 11.3 %, Z 0.6 % | pass |  |

Compliance lines: 3 pass, 2 fail, 0 open, 0 for information.

[TO CONFIRM] a row of a data file has status C: confirm the clause before a volume cites this value.

*Method: validated (9 published benchmarks pass)*

## Result

```yaml
dispenser: cds-14.1
slot: 6U
rules_from:
- cds-14.1
provenance:
  spacecraft.mass[1]: subsystems/prop.yaml:propellant_mass_kg (blob 1790206b02)
  spacecraft.envelope[1]: geometry.yaml:bus.size_m[1] (blob 883a5e0e06)
  spacecraft.envelope[2]: geometry.yaml:bus.size_m[2] (blob 883a5e0e06)
  spacecraft.cg[0]: v2_extensions.yaml
    [V2]:v2.s1e10.cg_wet_x (blob bce4a8a452) [EXTENSION]
  spacecraft.cg[1]: v2_extensions.yaml
    [V2]:v2.s1e10.cg_wet_y (blob bce4a8a452) [EXTENSION]
  spacecraft.cg[2]: v2_extensions.yaml
    [V2]:v2.s1e10.cg_wet_z (blob bce4a8a452) [EXTENSION]
mass:
  mass_kg: 12.408
  limit_kg: 12.0
  margin_kg: -0.4079999999999995
  margin_pct_of_limit: -3.3999999999999955
  source: cds-14.1 2.2.10, Table 1 (V)
envelope_mm:
- 113.0
- 226.0
- 366.0
cg:
  cg_mm:
  - 0.0
  - -5.1
  - 0.4
  box_mm_spacecraft_axes:
  - 20.0
  - 45.0
  - 70.0
  use_pct:
    x: 0.0
    y: 11.333333333333332
    z: 0.5714285714285714
  guideline: false
matrix_counts:
  pass: 3
  fail: 2
  open: 0
  info: 0
method: validated (9 published benchmarks pass)
```

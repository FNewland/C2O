# EOSAT-1 against NASA LSP-REQ-317.01 Rev. B, configured design (timer and RF inhibits as built)

| No. | Requirement | Source clause (status) | Value | Limit | Margin | Verdict | Note |
|---|---|---|---|---|---|---|---|
| LI-01 | Launch mass within the slot allowance | cds-14.1 2.2.10, Table 1 (V) | 12.41 kg | 12.00 kg | -0.41 kg (-3.4 %) | FAIL |  |
| LI-02 | Deployables wait after separation | cds-14.1 2.4.4 (deployables wait at least 30 min after the deployment switches are activated) (V) | 30.00 min | ≥ 30 min | +0.00 min | pass |  |
| LI-03 | No RF emission before the minimum delay after separation | lsp-317 6.2.10 (no RF from delivery to the LV through 45 min after on-orbit deployment) (V) | 31.67 min | ≥ 45 min | -13.33 min | FAIL |  |
| LI-04 | Independent RF inhibits (timer and software not counted) | lsp-317 6.2.11 (at least 3 independent inhibits against inadvertent RF transmission) (V) | 1 | ≥ 3 | -2 | FAIL | smallest counted cut set: LIGHT |
| LI-05 | Propulsion system allowed | lsp-317 6.2.5 (propulsion systems prohibited) (V) | True | False | - | FAIL |  |
| LI-06 | Pressure vessel allowed | lsp-317 6.2.4 (pressurised vessels prohibited, non-ventable containers excepted; <= 1 atm on orbit, 6.2.4.1) (V) | False | False | - | pass |  |

Compliance lines: 2 pass, 4 fail, 0 open, 0 for information.

*Method: validated (9 published benchmarks pass)*

## Result

```yaml
dispenser: cds-14.1
slot: 6U
rules_from:
- lsp-317
- cds-14.1
provenance:
  spacecraft.mass[1]: subsystems/prop.yaml:propellant_mass_kg (blob 1790206b02)
mass:
  mass_kg: 12.408
  limit_kg: 12.0
  margin_kg: -0.4079999999999995
  margin_pct_of_limit: -3.3999999999999955
  source: cds-14.1 2.2.10, Table 1 (V)
timers:
  design: configured
  deploy_s: 1800.0
  first_rf_s: 1900.0
inhibit_paths:
  inhibits:
    name: eosat1_inhibits.yaml:rf_as_written
    events:
    - SWA
    - SWB
    - SWC
    - LIGHT
    - PA_SW
    not_credited:
    - PA_SW
    cut_sets:
    - - LIGHT
      - PA_SW
    - - PA_SW
      - SWA
      - SWB
      - SWC
    min_order: 2
    counted_cut_sets:
    - - LIGHT
    - - SWA
      - SWB
      - SWC
    inhibit_count: 1
    fault_tolerance: 0
matrix_counts:
  pass: 2
  fail: 4
  open: 0
  info: 0
method: validated (9 published benchmarks pass)
```

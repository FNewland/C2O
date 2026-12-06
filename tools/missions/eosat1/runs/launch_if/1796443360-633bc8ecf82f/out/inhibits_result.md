# EOSAT-1 hazard paths with the iodine thruster (V2 Ch. 7 H-03, H-03a; X2/X4 RF architecture)

| Path | Hazard | Min cut order | Min cut sets | Lowest-order sets | Not credited | Inhibit count | Fault tolerance | Required | Stages claimed |
|---|---|---|---|---|---|---|---|---|---|
| rf_as_written | inadvertent RF emission | 2 | 2 | LIGHT PA_SW | PA_SW | 1 | 0 | 3 | 3 |
| rf_corrected | inadvertent RF emission (switch placement of V2-DR-12, proposed) | 4 | 1 | PA_SW SWA SWB SWC | PA_SW | 3 | 2 | 3 | 3 |
| deploy_corrected | early deployment (UHF antenna burn wire) | 4 | 1 | BW_ANT SWA SWB SWC | BW_ANT | 3 | 2 | - | - |
| iodine_heating | inadvertent iodine heating and vapour release in the dispenser (H-03, critical) | 2 | 1 | HTR_CMD PROP_LINE | - | 2 | 1 | - | 2 |
| thruster_firing | inadvertent thruster firing in the dispenser (H-03a) | 3 | 1 | ARM_CMD PPU_EN PROP_LINE | - | 3 | 2 | 3 | 3 |

*Method: validated (3 published benchmarks pass)*

## Checks

- **FAIL** rf_as_written: inhibit count meets the requirement: 1 vs 3 (cds-14.1 2.3.7 (at least three independent RF inhibits) (V))
- **pass** rf_corrected: inhibit count meets the requirement: 3 vs 3 (cds-14.1 2.3.7 (at least three independent RF inhibits) (V))
- **pass** thruster_firing: inhibit count meets the requirement: 3 vs 3 (cds-14.1 2.1.4 (at least 3 inhibits to activation) (V))

## Result

```yaml
paths:
  rf_as_written:
    name: rf_as_written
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
    hazard: inadvertent RF emission
    n_min_cut_sets: 2
    lowest_order_sets:
    - - LIGHT
      - PA_SW
    required: 3
  rf_corrected:
    name: rf_corrected
    events:
    - SWA
    - SWB
    - SWC
    - LIGHT
    - PA_SW
    not_credited:
    - PA_SW
    cut_sets:
    - - PA_SW
      - SWA
      - SWB
      - SWC
    min_order: 4
    counted_cut_sets:
    - - SWA
      - SWB
      - SWC
    inhibit_count: 3
    fault_tolerance: 2
    hazard: inadvertent RF emission (switch placement of V2-DR-12, proposed)
    n_min_cut_sets: 1
    lowest_order_sets:
    - - PA_SW
      - SWA
      - SWB
      - SWC
    required: 3
  deploy_corrected:
    name: deploy_corrected
    events:
    - SWA
    - SWB
    - SWC
    - LIGHT
    - BW_ANT
    not_credited:
    - BW_ANT
    cut_sets:
    - - BW_ANT
      - SWA
      - SWB
      - SWC
    min_order: 4
    counted_cut_sets:
    - - SWA
      - SWB
      - SWC
    inhibit_count: 3
    fault_tolerance: 2
    hazard: early deployment (UHF antenna burn wire)
    n_min_cut_sets: 1
    lowest_order_sets:
    - - BW_ANT
      - SWA
      - SWB
      - SWC
  iodine_heating:
    name: iodine_heating
    events:
    - PROP_LINE
    - HTR_CMD
    not_credited: []
    cut_sets:
    - - HTR_CMD
      - PROP_LINE
    min_order: 2
    counted_cut_sets:
    - - HTR_CMD
      - PROP_LINE
    inhibit_count: 2
    fault_tolerance: 1
    hazard: inadvertent iodine heating and vapour release in the dispenser (H-03,
      critical)
    n_min_cut_sets: 1
    lowest_order_sets:
    - - HTR_CMD
      - PROP_LINE
  thruster_firing:
    name: thruster_firing
    events:
    - PROP_LINE
    - PPU_EN
    - ARM_CMD
    not_credited: []
    cut_sets:
    - - ARM_CMD
      - PPU_EN
      - PROP_LINE
    min_order: 3
    counted_cut_sets:
    - - ARM_CMD
      - PPU_EN
      - PROP_LINE
    inhibit_count: 3
    fault_tolerance: 2
    hazard: inadvertent thruster firing in the dispenser (H-03a)
    n_min_cut_sets: 1
    lowest_order_sets:
    - - ARM_CMD
      - PPU_EN
      - PROP_LINE
    required: 3
method: validated (3 published benchmarks pass)
```

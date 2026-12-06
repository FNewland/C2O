# EOSAT-1 separation timeline against CDS 2.4.4 and 2.4.5 (books/V2 Ch. 10, H4)

| Design | Deploy (s) | First RF (s) | First RF (min) | RF margin (min) | Extra silence (min) | Deploy tolerance covered (%) | RF tolerance covered (%) |
|---|---|---|---|---|---|---|---|
| configured | 1800 | 1900 | 31.67 | -13.33 | +0.00 | 0.00 | -42.11 |
| X8 | 1800 | 2700 | 45.00 | +0.00 | +13.33 | 0.00 | 0.00 |
| X8b | 1860 | 2760 | 46.00 | +1.00 | +14.33 | 3.23 | 2.17 |

| Timer tolerance | Minimum deploy timer (s) | Minimum transmitter timer (s) |
|---|---|---|
| 0.1% | 1801.8 | 2702.7 |
| 1% | 1818.2 | 2727.3 |
| 2% | 1836.7 | 2755.1 |
| 5% | 1894.7 | 2842.1 |

*Method: engineering estimate (no published benchmark; may not close a verification item)*

## Checks

- **FAIL** configured: deployables and first RF meet the delays: deploy 30.00 min (≥ 30), first RF 31.67 min (≥ 45)
- **pass** X8: deployables and first RF meet the delays: deploy 30.00 min (≥ 30), first RF 45.00 min (≥ 45)
- **pass** X8b: deployables and first RF meet the delays: deploy 31.00 min (≥ 30), first RF 46.00 min (≥ 45)

## Result

```yaml
provenance:
  designs[0].deploy_timer: simulation.yaml:phases.separation_timer_s (blob 8e4c5b8304)
  designs[0].rf_steps[0].dt: v2_extensions.yaml
    [V2]:v2.leop.power_stabilize (blob bce4a8a452) [EXTENSION]
  designs[0].rf_steps[1].dt: v2_extensions.yaml
    [V2]:v2.leop.antenna_deploy (blob bce4a8a452) [EXTENSION]
  designs[0].rf_steps[2].dt: v2_extensions.yaml
    [V2]:v2.leop.beacon_start (blob bce4a8a452) [EXTENSION]
  designs[1].deploy_timer: simulation.yaml:phases.separation_timer_s (blob 8e4c5b8304)
  designs[1].tx_timer: v2_extensions.yaml
    [V2]:v2.x8.tx_timer (blob bce4a8a452) [EXTENSION]
  designs[2].deploy_timer: v2_extensions.yaml
    [V2]:v2.x8b.deploy_timer (blob bce4a8a452) [EXTENSION]
  designs[2].tx_timer: v2_extensions.yaml
    [V2]:v2.x8b.tx_timer (blob bce4a8a452) [EXTENSION]
rf_rule: cds-14.1 2.4.5 (no signal earlier than 45 min after on-orbit deployment)
  (V)
deploy_rule: cds-14.1 2.4.4 (deployables wait at least 30 min after the deployment
  switches are activated) (V)
configured:
  deploy_s: 1800.0
  first_rf_s: 1900.0
  first_rf_min: 31.666666666666668
  rf_margin_min: -13.333333333333334
  deploy_margin_min: 0.0
  extra_silence_min: 0.0
  deploy_tol_covered_pct: 0.0
  rf_tol_covered_pct: -42.10526315789473
X8:
  deploy_s: 1800.0
  first_rf_s: 2700.0
  first_rf_min: 45.0
  rf_margin_min: 0.0
  deploy_margin_min: 0.0
  extra_silence_min: 13.333333333333334
  deploy_tol_covered_pct: 0.0
  rf_tol_covered_pct: 0.0
X8b:
  deploy_s: 1860.0
  first_rf_s: 2760.0
  first_rf_min: 46.0
  rf_margin_min: 1.0
  deploy_margin_min: 1.0
  extra_silence_min: 14.333333333333334
  deploy_tol_covered_pct: 3.2258064516129004
  rf_tol_covered_pct: 2.1739130434782594
single_timer_for_rf_s: 2600.0
rf_shortfall_min: 13.333333333333334
tolerances:
  0.1%:
    deploy_nominal_s: 1801.8018018018017
    rf_nominal_s: 2702.7027027027025
    fast_deploy_at_baseline_min: 29.970000000000002
  1%:
    deploy_nominal_s: 1818.1818181818182
    rf_nominal_s: 2727.2727272727275
    fast_deploy_at_baseline_min: 29.7
  2%:
    deploy_nominal_s: 1836.734693877551
    rf_nominal_s: 2755.1020408163267
    fast_deploy_at_baseline_min: 29.4
  5%:
    deploy_nominal_s: 1894.7368421052633
    rf_nominal_s: 2842.105263157895
    fast_deploy_at_baseline_min: 28.5
method: engineering estimate (no published benchmark; may not close a verification
  item)
```

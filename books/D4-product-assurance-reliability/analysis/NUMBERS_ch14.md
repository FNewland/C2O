# D4 Chapter 14 — number log

Script: `analysis/ch14_sw_audit.py` (run 2026-12-01). Figures: `fig_d4_14_1_sw_category.py` (logic diagram, no numbers), `fig_d4_14_2_upload_chain.py` (diagram), `fig_d4_14_3_s19_history.py` (imports the script).

| Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|
| FDIR rules | 17 (levels 1: 8, 2: 7, 3: 2) | — | [C] count | `subsystems/fdir.yaml` | `grep -c "parameter:"` = 17 |
| Rules with min_phase / persist_s / on_clear | 2 / 1 / 1 | — | [C] | same | read by eye in the file (wheels_enabled, att_error; att_error; battery > 42 °C) |
| Field/threshold discrepancies | none | — | [C] | same | engine start-up check and `test_sim_consistency.py` assert the same |
| threshold_ref resolution | eps_safe_v 27.7 = 27.7; aocs_safe_v 26.1 = 26.1 | V | [C] | `simulation.yaml: eps.bus_protection` | second implementation (engine) agrees |
| Minimum decision-coverage cases, table logic | 41 | cases | [C] | 2×17 + 2×1 + 2×2 + 1 | hand count |
| Same, every level-2 rule persistent | 53 | cases | [C] | 2×17 + 2×7 + 2×2 + 1 | hand count |
| S12 monitors | 41 | — | [C] | `monitoring/s12_definitions.yaml` | — |
| S19 rules / enabled / event / param | 30 / 29 / 10 / 20 | — | [C] | `monitoring/s19_rules.yaml` | 10 + 20 = 30 |
| S19 actions corrected (rules still in table) | 14 of 30 = 0.47 | — | [C] | header comments: 8 (2026-10-30) + 1 (2026-11-03) + 5 (2026-11-28) | content test `KNOWN_MISROUTED` now empty, consistent |
| Including 1004/1005 (corrected, deleted) | 16 of 32 = 0.50 | — | [C] | same | — |
| Namespace defect 70 | 17 of 26 = 0.65 | — | [P] from file header | `s19_rules.yaml` header | — |
| Open trigger drift | 1001, 2004 | — | config | `KNOWN_TRIGGER_DRIFT` | matches file header |
| OBCP steps | 1: 6, 2: 5, 3: 5, 4: 8 | — | [C] | `obcp/*.yaml` | — |
| CRC-16 undetected random error | 2^-16 = 1.53e-5 (1 in 65 536) | — | [C] | ideal 16-bit check | definition |
| P(≥1 of 100 corrupted loads escapes) | 0.00152 | — | [C] | 1 − (1 − 2^-16)^100 | ≈ 100 × 2^-16 = 0.00153 (rare-event limit) |

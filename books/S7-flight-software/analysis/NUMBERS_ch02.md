# S7 Chapter 2 — number log

Script: `analysis/ch02_criticality.py` (run 2026-12-01). Output: `analysis/ch02_criticality.json`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Fault cascades / cascade entries commanding safe mode | 9 / 7 | — | C (count) | `fdir/fault_propagation.yaml` | listed in JSON by fault_id and target |
| Steps of OBCP 2 and their S8 functions | 5; 83, 16, 20, 20, 0 | — | C (count) | `obcp/02_safe_mode_entry.yaml` | — |
| S19 rules / rules commanding a mode | 30 / 3 (ea 2004, 3003, 5004) | — | C (count) | `monitoring/s19_rules.yaml` action_func_id ∈ {0, 50} | rule comments name the modes (COARSE_SUN, SAFE, SAFE) |
| Components classified | 16 | — | A (engineering judgement per ECSS-Q-ST-80C Rev.2 consequence categories) | Table 2.1 | — |
| Category B / C / D / A | 9 / 6 / 1 / 0 | — | A | — | check: every safe-chain component is B (pass); no A (pass) |
| Share of components in category B | 56.2 | % | C | 9/16 | P2.7: 100 % if propagation rule applied to all |

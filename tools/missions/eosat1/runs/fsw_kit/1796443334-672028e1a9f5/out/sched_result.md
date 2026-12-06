# EOSAT-1 rate groups (S7 extension E-3): utilisation, RTA, sensitivity, watchdog (WE3.2)

| task | T (ms) | C (ms) | D (ms) | B (ms) | R (ms) | R sim (ms) | schedulable |
|---|---|---|---|---|---|---|---|
| RG-A | 500 | 70 | 500 | 0 | 70 | 70 | yes |
| RG-1 | 1000 | 120 | 1000 | 0 | 190 | 190 | yes |
| RG-S | 10000 | 300 | 10000 | 0 | 490 | 490 | yes |

## Checks

- **pass** every task meets its deadline (RTA): RG-A 70.0, RG-1 190.0, RG-S 490.0
- **pass** RTA equals the simulated worst case (second route): [70.0, 190.0, 490.0] vs [70.0, 190.0, 490.0]

## Result

```yaml
utilisation:
  n: 3
  u: 0.29
  ll_bound: 0.7797631496846196
  ll_pass: true
  hyperbolic: 1.3151040000000003
  hyperbolic_pass: true
  harmonic: true
  harmonic_pass: true
  necessary_pass: true
rta:
- name: RG-A
  priority_rank: 0
  wcet: 0.07
  period: 0.5
  deadline: 0.5
  blocking: 0.0
  response: 0.07
  iterations:
  - 0.07
  schedulable: true
  slack: 0.43
  response_ms: 70.0
  iterations_ms:
  - 70.0
- name: RG-1
  priority_rank: 1
  wcet: 0.12
  period: 1.0
  deadline: 1.0
  blocking: 0.0
  response: 0.19
  iterations:
  - 0.12
  - 0.19
  schedulable: true
  slack: 0.81
  response_ms: 190.0
  iterations_ms:
  - 120.0
  - 190.0
- name: RG-S
  priority_rank: 2
  wcet: 0.3
  period: 10.0
  deadline: 10.0
  blocking: 0.0
  response: 0.49
  iterations:
  - 0.3
  - 0.49
  schedulable: true
  slack: 9.51
  response_ms: 490.0
  iterations_ms:
  - 300.0
  - 490.0
simulation:
  horizon_s: 10.0
  worst_response_ms:
    RG-A: 70.0
    RG-1: 190.0
    RG-S: 490.0
  misses:
    RG-A: 0
    RG-1: 0
    RG-S: 0
  busy_fraction: 0.29
breakdown:
  factor: 3.4482758620689653
  utilisation: 0.9999999999999999
max_wcet:
- task: RG-A
  keep:
  - RG-1
  max_wcet_ms: 440.0
- task: RG-A
  keep:
  - RG-S
  max_wcet_ms: 425.0
scale:
- factor: 2.896551724137931
  response_ms:
    RG-A: 202.758621
    RG-1: 753.103449
    RG-S: 3881.379313
  schedulable: true
watchdog:
  task: RG-1
  timeout_s: 30.0
  kick_interval_max_ms: 1130.0
  kick_interval_if_bcet_eq_wcet_ms: 1070.0
  missed_kicks_tolerated: 25
  detection_latency_worst_s: 31.13
```

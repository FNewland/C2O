# S7 Chapter 9 — number log (FDIR in software)

Run 2026-12-01: `python3 ch10_contacts.py` (first), then `python3 ch09_fdir_latency.py`. Configuration as in NUMBERS.md. Labels C calculated, E estimated, A assumed.

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| On-board cycle | 1.0 | s | C | `ch09_fdir_latency.py` | mission.yaml sim_tick_hz | mission.yaml sim_tick_hz = 1.0 |
| Repetition count, bus ALARM monitor | 1 | samples | C | `ch09_fdir_latency.py` | repetition (default 1) | default 1 (no field in s12_definitions.yaml) |
| Worst detection latency, R = 1 | 1.0 | s | C | `ch09_fdir_latency.py` | RT | Monte Carlo 20 000 phases: max 1.0 s |
| Mean detection latency (MC) | 0.502 | s | C | `ch09_fdir_latency.py` | uniform phase; closed form (R-1/2)T | closed form (R - 1/2)T = 0.5 s |
| EPS SAFE after crossing | 1.0 | s | C | `ch09_fdir_latency.py` | legacy rule acts in the detection tick | threshold rule acts in detection cycle (engine _tick_fdir) |
| Crossing to AOCS COARSE_SUN via OBCP 2 | 6.0 | s | C | `ch09_fdir_latency.py` | detection + 1 tick + sum(delays) | sum of delays 4 s + 1 tick + 1 s; inside manual's 10-60 s level-2 class |
| Worst ground-loop wait, routine network | 78.5 | min | C | `ch09_fdir_latency.py` | worst wait for the next contact, routine network (merged gaps) | merged-gap route of ch10_contacts.py; O1 convention gives 79.3 |
| Worst ground-loop wait, LEOP pair | 146.7 | min | C | `ch09_fdir_latency.py` | LEOP network | O1 pass count 40/48 h reproduced |
| False triggers/day, p = 0.02, R = 1 | 1690.0 | 1/day | C | `ch09_fdir_latency.py` | p = 0.02 | = 86400 x 0.98 x 0.02 = 1693.4 (3 s.f.) |
| False triggers/day, R = 3 | 0.677 | 1/day | C | `ch09_fdir_latency.py` | p = 0.02 | Monte Carlo 1e8 samples: 0.666/day (771 triggers, sd 3.6 %) |
| False triggers/day, R = 5 | 0.000271 | 1/day | C | `ch09_fdir_latency.py` | p = 0.02 | each extra sample divides by 1/p = 50: R4/R5 = 50 |
| Smallest R for < 1/year at p = 0.02 | 5 | samples | C | `ch09_fdir_latency.py` | p = 0.02 | R = 4 gives 4.95/year (row p2a) |
| Per-sample exceedance, 0.10 V margin, sigma 0.05 V | 0.0228 | - | A | `ch09_fdir_latency.py` | sigma 0.05 V | Q(2) = 0.02275 tabulated |
| Per-sample exceedance, 0.15 V margin | 0.00135 | - | A | `ch09_fdir_latency.py` | sigma 0.05 V | Q(3) = 0.00135 tabulated |
| Per-sample exceedance, 0.20 V margin | 3.17e-05 | - | A | `ch09_fdir_latency.py` | sigma 0.05 V | Q(4) = 3.17e-5 tabulated |
| Hang to boot-loader lock-up, 3 resets | 110.0 | s | C | `ch09_fdir_latency.py` | 3 x 30 + 2 x 10 | 1 s discrete trace gives 110 s; limit T_ab -> 0 gives 90 s |
| Hang to 5th reboot (model) | 190.0 | s | C | `ch09_fdir_latency.py` | 5th reboot: 5 x 30 + 4 x 10 | discrete trace 190 s |
| S19 rules | 30 | rules | C | `ch09_fdir_latency.py` |  | inventory agrees with NUMBERS.md (30) |
| S19 rules enabled | 29 | rules | C | `ch09_fdir_latency.py` |  | O1: 29 enabled |
| S19 rules recording a correction | 22 | rules | C | `ch09_fdir_latency.py` | at least one recorded defect | keyword census of comments; spot-checked by listing rule names |
| S19 rules that start an OBCP | 0 | rules | C | `ch09_fdir_latency.py` | action is always an S8 function id | schema: action_func_id only (S8) |
| Threshold rules in fdir.yaml | 17 | rules | C | `ch09_fdir_latency.py` | subsystems/fdir.yaml | count of rules list |
| P9.2(a) false triggers/year, R = 5 | 0.099 | 1/year | C | `ch09_fdir_latency.py` |  | closed form |
| P9.2(c) 4 s sampling, R = 5 | 0.0247 | 1/year | C | `ch09_fdir_latency.py` | 4 s sampling, p = 0.02 | closed form; R = 4 gives 1.24/year |
| P9.3 margin for < 1/year at R = 1 | 0.27 | V | C | `ch09_fdir_latency.py` |  | bisection on Q(k)(1-Q)N = 1; k = 5.41 |
| P9.3 R = 5 at 0.10 V margin | 0.19 | 1/year | C | `ch09_fdir_latency.py` |  | closed form |
| P9.4 starting states | 420 | states | C | `ch09_fdir_latency.py` |  | 5 x 3 x 2 x 2 x 7 |
| P9.8(b) lock-up with image fallback | 150.0 | s | C | `ch09_fdir_latency.py` | A twice, B twice | 4 x 30 + 3 x 10 |

## Assumptions in force

- [ASSUMPTION: bus-voltage telemetry noise 0.05 V 1 sigma] for the false-alarm illustration of WE9.1; the configuration states no noise figure.
- Per-sample exceedances independent (white noise); correlated noise gives clustered exceedances and is handled with delta checks or validity conditions.
- Worst-case hang immediately after each boot and just after a kick (WE9.2).
- FPGA watchdog 60 s per extension E-5 [ASSUMPTION].

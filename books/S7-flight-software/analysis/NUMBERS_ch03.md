# S7 Chapter 3 — number log

Scripts: `analysis/ch03_rta.py` (output `ch03_rta.json`, `ch03_gantt.json`) and `analysis/ch03_inversion.py`
(output `ch03_inversion.json`), run 2026-12-01. Times in integer milliseconds for the RTA simulation (exact);
0.1 ms steps for the inversion simulation.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Periods RG-A / RG-1 / RG-S | 500 / 1000 / 10 000 | ms | C | `aocs.yaml` integration.h_s = 0.5; `mission.yaml` sim_tick_hz = 1.0; E-3 | harmonic |
| WCETs | 70 / 120 / 300 | ms | A | E-3 [ASSUMPTION] | sum of utilisations 0.29 + background ≈ 0.06 ≈ 35 % config baseline |
| U | 0.29 (0.14 + 0.12 + 0.03) | — | C | — | simulated busy fraction over hyperperiod 0.29 |
| Liu–Layland bound n = 2 / 3 / 1000 / limit | 0.828 / 0.7798 / 0.6934 / 0.6931 | — | C | closed form | n = 2 also derived analytically (2(√2 − 1)); limit by series expansion |
| Response times RG-A / RG-1 / RG-S | 70 / 190 / 490 | ms | C | RTA | discrete-time simulation over 10 s hyperperiod: 70 / 190 / 490 (identical) |
| R/T | 14.0 / 19.0 / 4.9 | % | C | — | — |
| Max C_A keeping RG-1 schedulable | 440 | ms | C | search | closed form (1000 − 120)/2 = 440; U_A + U_1 = 1.0 there |
| Max C_A keeping RG-S schedulable | 425 | ms | C | search | RG-S fails first |
| Breakdown factor / U | 3.448 / 0.9999 | — | C | uniform WCET scaling | harmonic set reaches U ≈ 1 (theory); first to fail RG-S |
| P3.5 factor for 90 % load (6 % background) | 2.897 | — | C | (90 − 6)/(100 × 0.29) | responses 202.8 / 753.1 / 3881.4 ms, all within deadlines |
| P3.1 four-task set U / bound / RTA | 0.80 / 0.7568 / 4, 14, 47, 95 ms | — | C | (20,4), (50,10), (100,25), (200,30) | simulation identical |
| P3.4 cyclic executive busiest frame | 370 ms (74.0 %) | ms | C | 500 ms minor, 20 frames | mean load over major frame 0.29 = U |
| Stack model at 35 % / 90 % CPU | 40.5 / 57.0 | % | C | `obdh_basic.py` 30 + 0.3 × cpu_load | — |
| Worst kick interval | 1130 (1070 if BCET = WCET) | ms | C + A | T_1 + R_1 − BCET; BCET 60 ms [ASSUMPTION: 50 % of WCET] | bounded by T_1 + R_1 = 1190 ms |
| Missed kicks tolerated | 25 | — | C | 30 000 // 1130 − 1 | — |
| Worst hang detection latency / AOCS cycles lost | 31.13 / 62 | s / — | C | 30 s + 1.13 s; / 0.5 s | — |
| Limiting cases C_A = 440 / 460 / 500 ms | U_A+U_1 = 1.00 / 1.04 / 1.12 | — | C | — | at 460 RG-1 completes every 1500 ms = 120/(1 − 0.92): kicks continue |
| P3.6 kick interval / ratio for 500 ms timeout | 140 / 3.57 | ms / — | C + A | 100 + 60 − 20 | — |
| Inversion: H response none / PIP / IPCP | 34.0 / 9.0 / 9.0 | ms | C | illustrative task set [ASSUMPTION] | closed form: C_H + B_H = 4 + 5 = 9; none: 4 + 5 + 25 = 34 |
| Inversion: M response none / PIP | 25.0 / 33.0 | ms | C | — | — |
| P3.8: M = 50 ms, H none / PIP | 59.0 / 9.0 | ms | C | — | 4 + 5 + 50 = 59 |

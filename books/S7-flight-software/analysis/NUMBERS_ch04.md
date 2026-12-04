# S7 Chapter 4 — number log

Scripts: `analysis/ch04_platform_trade.py`, `analysis/ch04_service_map.py`, `analysis/ch04_boot_timeline.py`
(run 2026-12-01; the last also runs the simulator from `sim/packages/*/src` as its independent check).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Trade weights | 25/20/15/10/10/10/10 | % | A (fixed before scoring) | Table 4.1 | sum 100 (assert) |
| Trade scores | Table 4.1 | 1–5 | A [ASSUMPTION: engineering judgement from SOA-2026, FREERTOS-BOOK, RTEMS-DOC, CFS-ETD] | — | — |
| Weighted scores bare metal / FreeRTOS / RTEMS / Linux | 3.40 / 3.55 / 4.25 / 2.80 | — | C | — | equal weights give column means 3.286 / 3.714 / 4.143 / 3.000 (script check) |
| RTEMS lead | 0.70 | — | C | — | — |
| ± 20 % one-at-a-time: winner changes / smallest lead | 0 / 0.604 | — | C | 14 cases | — |
| Dirichlet win shares (N = 20 000, seed 7) | 4.1 / 20.1 / 74.4 / 1.5 | % | C | flat Dirichlet weights | — |
| Service map fits, cFS | 8 full, 5 partial, 2 gap | — | A (mapping judgement from CFS, FPRIME-UM) | `pus_services.yaml` 15 services | every service once (script check) |
| Service map fits, F Prime | 6 full, 5 partial, 4 gap | — | A | — | — |
| TCs in gap services cFS / F Prime | 49 / 69 | — | C | `tc_catalog.yaml` | 69 = 49 + 8 + 7 + 5 |
| Separation timer | 1800 | s | C | `simulation.yaml` | — |
| Commanded boot / reboot to application (manual) | 10 | s | C | `obdh_basic.py` boot_app_timer; manual §3.1 | simulator engine: 10 s (run) |
| Single watchdog reset to application (30 s) | 41.13 | s | C | 1.13 + 30 + 10 | — |
| Persistent hang resets (30 s) | 31.13, 71.13, 111.13 | s | C | manual three-reset rule | closed form: Δkick + T_wd + 2(T_CRC + T_wd) |
| Persistent hang resets (manual 10 s) | 11.13, 31.13, 51.13 | s | C | — | — |
| CRC fail / with E-7 fallback | 10 / 20 | s | C | E-7 | — |
| Engine: worst time in boot loader after reset | 4768 | s | C | 79.3 min max gap (O1 NUMBER_LOG) + 10 s | simulator engine: 0 s in application in the 200 s after an injected watchdog reset |
| Model-only reboot cycle with 30 s hang / per orbit | 40 / 141.7 | s / — | C | 94.49 min orbit (O1 NUMBER_LOG) | model run with immediate re-injection: resets at 0, 11, 22 … s, 28 in 300 s, no lockout |
| P4.7 resets (20 s watchdog, 5 s CRC) / single reset | 21.13, 46.13, 71.13 / 26.13 | s | C | — | same closed form |

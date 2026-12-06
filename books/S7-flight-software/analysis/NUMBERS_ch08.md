# S7 Chapter 8 — Number log (On-board autonomy)

Script: `analysis/ch08_autonomy.py` (run 2026-12-01; flies the simulator engine as reference model).
Output: `analysis/ch08_autonomy.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 8-1 | S12 defs / repetition-1 / delta | 38 / 36 / 0 | — | C | `s12_definitions.yaml` (iodine baseline; was 41 / 39 / 1) | NUMBERS.md 38 |
| 8-2 | S19 rules / enabled / event / param triggers | 30 / 29 / 10 / 20 | — | C | `s19_rules.yaml` | O1: 29 enabled |
| 8-3 | WE8.1 SoC trace; first below 10 %; latency | 10.3, 10.1, 9.9, 9.7, 9.5; cycle 3; 0 cycles | | C | engine; 0.2 %/s forced | Code reading of `_tick_once` order; sim test of rule 1001 |
| 8-4 | WE8.1 rules fired (order) | 1001, 1002, 1003, 8006 | — | C | event 0x0102 | Table order |
| 8-5 | OBCP 4 step times; total | 0, 2, 842, 962, 972, 982, 2302, 2307, 2309; 2309 s | s | C | `04_orbit_manoeuvre.yaml` (iodine, nine steps) | Engine: cycles 1, 2, 842 … 2309 |
| 8-6 | Set→arm; execute→disarm; disarm margin | 10; 1320; 53 | s | C | arm window 300 s; arc 60 s ignition + 1207 s firing (0.078 m/s × 12.378 kg / 0.80 mN, `prop.yaml`) | |
| 8-7 | Arc Δv in step data | 0.078 | m/s | C | 0x3D9FBE77 float32 | Comment says 0.078 |
| 8-8 | OBCP 2 total | 4 | s | C | `02_safe_mode_entry.yaml` | Engine: steps at cycles 1,1,2,3,4 |
| 8-9 | WE8.2 engine outcomes | OBCP 4: ARM refused 0x0B04, EXECUTE refused 0x0B11, COMPLETED, no STEP_FAILED; OBCP 2: AOCS step TM[1,2] 0x0004, COMPLETED, no STEP_FAILED | — | C | | S7-DR-81 |
| 8-10 | Rule graph edges; cycle | 3003→8005, 5004→8005; none | — | C | action→event table from code reading | DFS |
| 8-11 | Multi-monitor bindings | 3001 (0x0408: 14 / 17.5 °C), 8002 (0x0B04: 2 monitors, 105 / 110 °C) | — | C | | S7-DR-82 |
| 8-12 | False reports/day at 1 Hz, p=0.02, N=1…5 | 1693.4, 33.87, 0.677, 0.0135, 2.71e-4 | /day | C | $86400(1-p)p^N$ | Limiting case N→∞ → 0 |
| 8-13 | p=0.05, N=1…5 | 4104, 205.2, 10.26, 0.513, 0.0257 | /day | C | | |
| 8-14 | N for <1/yr at p=0.02; rate | 5; 0.099/yr | | C | | |
| 8-15 | Problem 8.1 per month, p=0.05, N=3/4/5 | 312.3 / 15.6 / 0.78 | /month | C | 30.44 days | |
| 8-16 | Problem 8.5 total | 452 | s | C | delays 0,30,120,1,300,1 | |

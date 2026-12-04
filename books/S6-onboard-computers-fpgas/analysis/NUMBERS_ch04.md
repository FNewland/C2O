# S6 — Number log, Chapter 4 (Inside the OBC board)

Script: `analysis/ch04_boot_timeline.py` (output `analysis/ch04_boot_timeline_output.txt`), run 2026-12-01. The script imports the simulator's `OBDHBasicModel` for the timeline check.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Watchdog timeout config / manual | 30 / 10 | s | C / M | `obdh.yaml` 30 ticks at 1 Hz; manual 04 §2.2 | = NUMBERS.md H4a |
| Auto-boot timer = CRC window | 10 | s | C | `obdh_basic.py` `boot_app_timer = 10.0` | simulator run: outage after reset 10 s |
| Hang to application, config / manual | 40 / 20 | s | C/M | timeout + 10 s | simulator: obc_crash reset tick 1, app tick 10; watchdog_reset reset tick 1, app tick 11. **Corrects H4b (50 / 30 s): S6-DR-05** |
| Boot loop period config / manual | 40 / 20 | s | C/M | — | arithmetic |
| 3rd reset, 5th reboot (config) | 110, 190 | s | C | first hang at 0 | arithmetic; manual: 50, 90 s |
| P4.2 (5 s run before each hang) resets | 30, 75, 120, 165, 210 | s | C | config | arithmetic |
| Boot steps on hardware: POR / copy / CRC / total | 200 / 9.8 / 52 / 262 | ms | A | 512 KiB, 6 cycles/word at 80 MHz; 10 instr/byte at 100 DMIPS | dimensional |
| Copy with 32 wait states (P4.5) | 55.7 | ms | A | 34 cycles/word | arithmetic |
| Longest kick gap at 85 % / 98 % | 3.01 / 3.10 | s | A | P_k 1 s, C_k 2 ms, B 2 s | B dominates; limiting case U→0 gives 3.002 s |
| Watchdog lower bound (factor 2) | 6.20 | s | A | — | ratios: 10 s → 1.61, 30 s → 4.84 |
| Lower bound with B = 5 s (P4.7) | 12.20 | s | A | gap 6.10 s | arithmetic |
| Stale wheel acceleration | 1.910 | °/s² | C | 0.002 N·m / 0.060 kg·m² (`aocs.yaml`) | dimensional |
| Stale wheel rate after 20 s / 40 s (unsaturated) | 38.20 / 76.39 | °/s | C | — | capped: wheel saturates after h/τ = 15 s; body-rate ceiling h_Z/I = 57.3 °/s |
| Stale MTQ acceleration | 0.076 | °/s² | C/A | 1.6 A·m² × 50 µT (assumed) / 0.060 | dimensional |
| Stale MTQ rate after 20 s / 40 s | 1.53 / 3.06 | °/s | C/A | — | arithmetic |
| Time to 0.5 °/s: wheel / MTQ | 0.26 / 6.5 | s | C/A | detumble exit 0.5 °/s (`aocs.yaml` comment) | outage/MTQ = 6.1 |
| Windowed watchdog jitter allowance | 0.5 early / 1.0 late | s | A | window 0.5–2.0 s, period 1 s | arithmetic |
| Hold-up capacitance 10 ms / 20 ms | 280 / 560 | µF | A | P_in 3.53 W (3 W / 0.85), V1 24.0 V (`eps.yaml` min), V2 18.0 V | energy check 35.3 mJ = 35.3 mJ |
| Hold-up with V2 = 12 V (P4.3) | 163 | µF | A | — | arithmetic |
| Brown-out window (example) | 3.135–3.234 V; threshold 3.18 V ±1 % = 3.148–3.212 V | V | A | device ±5 %, regulator ±2 % | inside window: True; 3.0 V threshold 0.135 V below device minimum |
| Heat telemetry at 35 % NOMINAL | 22.0 W vs 3.0 W (×7.3) | W | C | `obdh_basic.py` formula | option (a) 3.05 W; S6-DR-04 |

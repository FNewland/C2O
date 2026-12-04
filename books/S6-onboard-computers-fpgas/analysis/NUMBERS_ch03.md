# S6 — Number log, Chapter 3 (Processors for small spacecraft)

Scripts: `analysis/ch03_cpu_budget.py`, `analysis/ch03_processor_trade.py` (outputs `*_output.txt`), run 2026-12-01. `tools/obc-budget` does not exist (`tools/TOOL_MAP.md`), so the budget is computed directly.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| DMIPS/MHz per GR712RC core | 1.25 | DMIPS/MHz | X (E1) | 250 DMIPS / (2 × 100 MHz) [ESA-uP] | between UT699 1.14 and LEON3 non-FT 1.4 |
| Capacity, one core at 80 MHz | 100 | DMIPS | X | manual 04 §2.1 | = NUMBERS.md H8 |
| Capacity, two cores at 80 MHz | 200 | DMIPS | X | — | arithmetic |
| Load by mode (boot, SAFE, NOMINAL, EMERGENCY) | 15, 25, 35, 55 | % | C | `obdh.yaml` 35 %; offsets −10/+20 and boot 15 parsed from `obdh_basic.py` | NOMINAL equals cpu_baseline_pct (asserted) |
| Margin to 50 % target | +35, +25, +15, −5 | points | C/A | target assumed 50 % | S6-DR-03 for EMERGENCY |
| Margin to yellow 85 % | +70, +60, +50, +30 | points | C | `mcs/limits.yaml` 0x0302 | absolute route: 85 DMIPS / 35 DMIPS = 2.43 |
| Growth allowed before yellow | 467, 240, 143, 55 | % | C | (85−u)/u | as above |
| Task split (NOMINAL) | Table 3.3, sum 35.0 DMIPS | DMIPS | A | representative split | sum asserted equal to baseline |
| 4 Hz loop | +18 DMIPS; NOMINAL 53 %, EMERGENCY 73 % | — | A | 6 of 10 AOCS DMIPS scale | arithmetic |
| One core at 100 MHz | 125 DMIPS; NOMINAL 28 % | — | X | — | arithmetic |
| One core at 66 MHz (P3.1) | 82.5 | DMIPS | X | — | arithmetic |
| WCET model, miss rate 0 / 0.02 / 0.10 | 3.50 / 4.50 / 8.50 ms (×1.00, 1.29, 2.43) | ms | A | N = 2e5, CPI0 1.4, P = 20, 80 MHz | dimensional |
| DMIPS per W (2 cores / 1 core) | 133 / 67 | DMIPS/W | X | 1.5 W at 80 MHz [GR712RC] | arithmetic |
| LEON DMIPS/MHz: UT699, LEON3FT-RTAX | 1.14, 0.80 | DMIPS/MHz | C | [ESA-uP] | arithmetic |
| TID screen margin on 6 krad | A 5 (est.), B 50, C TBD | — | X (E4) | Table 8-4; [GR712RC] | E4 requirement 12 krad |
| Weighted scores A / B / C | 3.80 / 3.95 / 3.25 | — | A | Table 3.5 | ±20 %: 1 of 12 flips (radiation ×0.8); radiation-weight break-even 0.211; Dirichlet(50) B 67.6 %, A 32.4 %, C 0.0 % |

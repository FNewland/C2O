# V1 Chapter 15 — Number log

Scripts (in this order):

    python3 books/V1-assembly-integration-test/analysis/ch15_soc_budget.py
    python3 books/V1-assembly-integration-test/analysis/ch15_launch_timeline.py

Run 2026-12-01 against the volume baseline. Inputs: `eps.yaml` (capacity 100 Wh, OBC 6.0 W, receivers 1.5 W, body
panel cell areas, array loss stack), `simulation.yaml` (initial SoC 90 %, separation timer 1800 s), GomSpace BPX
datasheet DS 1076870 v1.1.0 Table 2.2 [GS-BPX], SpaceX RPUG v11 Table 4-12, §§7.6, 9.5, 10 [SPX-RPUG], O1 Ch. 14 LEOP
thresholds (60 %, 50 %), eclipse fraction 0.372 (sim/tools/power_budget.py year sweep, via tools/TOOL_MAP.md).
Assumptions: `[ASSUMPTION: cell self-discharge 2 %/month (1 and 3 % sensitivity); no drain behind actuated deployment
switches; 3 h launch to deployment; 7.5 W from separation; random tumble (mean projected area A/4 per face);
launch-site activity durations and arrival at L−26 d; hazardous-operation notice sent 3 days before arrival]`.

| ID | Quantity | Value | Unit | Independent check | Label |
|---|---|---|---|---|---|
| C15.1 | Battery capacity | 3.472 | Ah | 100 Wh / 28.8 V | calculated |
| C15.2 | Standby drain at BPX maximum (120 µA) | 0.0829 | %/day | Ah and Wh routes agree (60 d: 0.1728 Ah = 4.98 Wh = 4.98 %) | calculated |
| C15.3 | SoC at launch, 30 / 60 / 90 days, 120 µA, 2 %/month | 95.5 / 91.1 / 86.6 | % | zero drain and zero self-discharge give 100 % | calculated |
| C15.4 | Same, 50 µA, 2 %/month | 97.0 / 94.0 / 91.0 | % | – | calculated |
| C15.5 | Same, 120 µA, 1 %/month and 3 %/month | 96.5/93.1/89.6 and 94.6/89.1/83.7 | % | – | calculated |
| C15.6 | 90-day drain and self-discharge terms (120 µA, 2 %/month) | 7.46; 5.91 | % | – | calculated |
| C15.7 | Charge needed for 90 % after 90 days (base / worst) | 103.4 / 106.3 | % | > 100 %: impossible | calculated |
| C15.8 | Latest last charge for 90 % at launch (2 %/month / 3 %/month) | 67.3 / 55.1 | days | 10 % / daily rate | calculated |
| C15.9 | Enable line active: rate (typ / max) | 3.46 / 5.53 | %/day | 5.0 / 8.0 mA × 24 h / 3.472 Ah | calculated |
| C15.10 | Enable line active: days 100 → 60 % (typ / max) | 11.6 / 7.2 | days | – | calculated |
| C15.11 | Enable line active: days 100 → 0 % (typ / max) | 28.9 / 18.1 | days | – | calculated |
| C15.12 | SoC at separation after 90 days + 3 h | 86.6 | % | deployment drain 0.01 % | calculated |
| C15.13 | Hours to 60 % / 50 % at 7.5 W, no generation, from 86.6 % | 3.55 / 4.88 | h | from the simulator's 90 %: 4.00 h to 60 % | calculated |
| C15.14 | Array constant K at BOL from the eps.yaml loss stack | 291.2 | W/m² | eps.yaml comment rounds to 292 | calculated |
| C15.15 | Body cell area; mean projected area (A/4) | 0.198; 0.0495 | m² | sum of px, mx, py, my, pz, mz | calculated |
| C15.16 | Tumbling orbit-average generation (eclipse 0.372) | 9.05 | W | below the 10.97 W bound of the largest face held normal | estimated |
| C15.17 | Net power while tumbling | +1.55 | W | 9.05 − 7.5 | estimated |
| C15.18 | Timer setting for "no earlier than" T with tolerance δ = 10⁻⁴ / 1 % / 5 % | 30 min: 1800.2 / 1818.2 / 1894.7 s; 45 min: 2700.3 / 2727.3 / 2842.1 s | s | T/(1 − δ) | calculated |
| C15.19 | Margin of the configured timer on the CDS 30 min rule | 0 | s | 1800 − 1800 (V1-DR-07) | calculated |
| C15.20 | Extra energy for a 45 min timer instead of 30 min | 1.875 (1.9 %) | Wh (% of capacity) | 7.5 W × 0.25 h | calculated |
| C15.21 | Customer PPF days in the plan | 6.0 | days | ≤ 45 (RPUG Table 4-12) | calculated |
| C15.22 | Days from last charge to launch in the plan | 23.0 | days | ≤ 55.1 (C15.8) | calculated |
| C15.23 | SoC at launch in the plan (2 % / 3 %/month, 120 µA) | 96.6 / 95.8 | % | – | calculated |
| C15.24 | Slip tolerated after the last charge (3 %/month) | 32.1 | days | 55.1 − 23.0 | calculated |
| C15.25 | Planned encapsulated period | 7.0 | days | ≤ 40 | calculated |
| C15.26 | Hazardous operations; all with procedure and safe state; 72 h notice met | 3 (A3, A5, A6); yes; yes | – | timeline checks in the script | calculated |
| C15.27 | Open-circuit voltage at 96.6 % SoC; SoC at which the linear OCV reaches 30 V | 33.27 V; 62.5 % | – | eps.yaml soc_0_v 24.0 V, soc_100_v 33.6 V; Chapter 5 quotes 62.5 % | calculated |

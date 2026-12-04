# S3 — Number log, chapter 11 (Fault management)

Pass 1, 2026-12-01. Rerun from `analysis/`:

    python3 ch11_fmeca.py; python3 ch11_ladder.py; python3 ch11_safe_mode.py
    python3 ch11_sim_failure_runs.py     # drives the production EPS+TCS models, ~4 s
    python3 ch11_problems.py

## Assumptions in force (chapter 11)

- [ASSUMPTION: FMECA severity/probability ranks and the critical-item rule CN ≥ 6 or S = 4] (teaching values).
- [ASSUMPTION: cold-case battery heater 50 % of 8 W] (as O1 problem 17.3); warm case = simulator orbit average 0.64 W.
- [ASSUMPTION: battery resistance doubles to 0.64 Ω at 0 °C] (problem 11.3 only).
- Shorted cell modelled as 7 identical cells at the same SoC (7/8 of the 8S OCV); simulator model −3.7 V (eps_basic).

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N11.1 | FMECA critical items before / after | 9 / 5 of 17 | — | C | ch11_fmeca.py | count by rule |
| N11.2 | SoC at rungs, open circuit 8S (28.4 … 25.9 V) | 45.8, 39.6, 38.5, 33.3, 26.0, 21.9, 19.8 | % | C | ch11_ladder.py; simulation.yaml | config comment 45.8 % at 28.4 V |
| N11.3 | SoC at rungs, loaded 22.9 W, R 0.05 / 0.32; 46.5 W, 0.32 | Table 11.2 | % | C | ch11_ladder.py bisection | each > open-circuit value |
| N11.4 | Restore level and SoC | 28.9 V, 51.0 % | | C | 28.4 + 0.5 | — |
| N11.5 | Nominal orbit-minimum SoC worst β / longest eclipse | 86.86 / 85.25 | % | R | power_budget.py nominal EOL | ch09_cccv model A 86.97 % |
| N11.6 | OCV and headroom at nominal minimum (worst β) | 32.34 V; 3.94 V; 41.0 points | | C | ch11_ladder.py | — |
| N11.7 | Same, longest eclipse | 32.18 V; 3.78 V; 39.4 points | | C | ch11_ladder.py | — |
| N11.8 | Per-line shed spread | 2.3 V = 23.96 points | | C | ch11_problems.py aux | — |
| N11.9 | Safe-mode sunlit generation: Sun-pointing wings EOL / tumbling wings EOL / Sun +X stowed BOL / tumbling stowed BOL / nominal EOL | 80.16 / 29.26 / 17.47 / 14.41 / 71.09 | W | C | ch11_safe_mode.py | Sun-pointing area 0.300 m² × 267.18 |
| N11.10 | Loads: survival warm / cold; EPS safe | 12.14 / 15.50; 20.5 | W | C | ch11_safe_mode.py | — |
| N11.11 | ΔE per orbit and recovery times (Table 11.3) | +57.85 … −4.67 Wh | | C | ch11_safe_mode.py | simulator deep run (N11.12) |
| N11.12 | Simulator deep recovery from 12 %: 30 / 45.8 / 51 % reached at | 0.20 / 0.38 / 0.43 orbits; load 12.96 W | | C | ch11_sim_failure_runs.py | closed form, starting in sunlight: 20 points in 0.366 h at 54.64 W |
| N11.13 | Arrays lost: 45.8 → 10 % | 2.95 h warm, 2.31 h cold | | C | ch11_safe_mode.py | 35.8 Wh / 12.14 W |
| N11.14 | Passes per orbit (contact analysis) | 3.38 | — | R | power_budget.py contact_stats | O1 number log |
| N11.15 | String group A lost (simulator): gen, load, orbit minima range, bus min | 23.20 W, 20.72 W, 84.1–85.2 %, 32.03 V | | C | ch11_sim_failure_runs.py | gen ≈ half of 45.07 W |
| N11.16 | Nominal profile minus string-run load | 2.14 | W | C | 22.86 − 20.72 | — |
| N11.17 | Group B orbit average; yield after one wing string lost | 23.49 W; 65.9 % | | C | ch11_problems.py (P11.6) | — |
| N11.18 | 7S rungs SoC (28.4 … 25.9 V) | 88.1, 81.0, 79.8, 73.8, 65.5, 60.7, 58.3 | % | C | ch11_ladder.py | 28.4 = 7/8 (24 + 9.6 s) → s = 88.1 % |
| N11.19 | Simulator −3.7 V model rung SoC | 84.4 … 58.3 | % | C | ch11_ladder.py | equals 7S at 58.3 % where OCV/8 = 3.7 V |
| N11.20 | 7S bus at nominal minimum: worst β / longest eclipse; sim model | 28.30 / 28.16 V; 28.64 / 28.48 V | | C | ch11_ladder.py | — |
| N11.21 | Simulator cell-failure run: UV events, bus min (4 orbits) | 0; 28.77 V | | C | ch11_sim_failure_runs.py | above the 28.4 V flag, consistent with N11.20 sim model |
| N11.22 | Cell voltage if pack held at 33.6 / 32.0 V with 7 cells | 4.80 / 4.57 | V | C | ch11_ladder.py | > 4.2 V safe max (GS-cell) |
| N11.23 | Cell-count-aware 7S rungs | 24.85, 24.32, 24.24, 23.80, 23.19, 22.84, 22.66 | V | C | × 7/8 | — |
| N11.24 | 7S capacity / eclipse energy | 6.56 | — | C | 87.5 / 13.34 | — |
| N11.25 | −Y body panel loss; margin left | 2.63 W; 20.1 W | | C | ch11_problems.py | — |
| P11.2–P11.8 | Answers | see out/ch11_problems.json | | C | ch11_problems.py | — |

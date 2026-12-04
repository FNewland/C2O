# S3 — Number log, chapter 12 (Energy balance and power budgets)

Pass 1, 2026-12-01. Rerun from `analysis/`:

    python3 ch12_sim_export.py   # runs sim/tools/power_budget.py EOL and BOL, ~40 s
    python3 ch12_budget.py; python3 ch12_phases.py; python3 ch12_duty_cycle.py; python3 ch12_problems.py

The simulator run of 2026-12-01 in this pass gave nominal worst-β 45.07 W / 22.86 W / 34.97 Wh, identical to the
pass-0 run recorded in NUMBERS.md H3/H6.

## Assumptions in force (chapter 12)

- [ASSUMPTION: LEOP load 13.16 W = OBC 6 + RX 1.5 + DETUMBLE 4 + TX 5 × 0.332; heater idle].
- [ASSUMPTION: unit maturity classes for §12.1.4] 5 % OBC, RX; 10 % AOCS, payload, TX; 20 % heater.
- [ASSUMPTION: passivation 2 h at 7.5 W] (problem 12.7).

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N12.1 | Nominal load, bottom up | 22.87 | W | C | ch12_budget.py | simulator 22.86 W |
| N12.2 | Imaging increments: FINE, payload, cooler, heater | 0.381, 0.197, 3.440, −0.370 | W | C | duty from power_budget timelines (capture fraction 0.0635) | simulator line averages: aocs 9.38, cooler 3.41, payload 2.60 |
| N12.3 | Nominal + three captures | 26.52 | W | C | ch12_budget.py | simulator 26.47 W |
| N12.4 | Manoeuvre increments; total | 2.540, 0.435, 0.017, 0.340, −0.370; 25.83 | W | C | ch12_budget.py | simulator 25.82 W; prop line 2.98 W |
| N12.5 | GSFC margin / ratio / Wh per orbit: nominal, imaging, manoeuvre | 49.9 % / 2.00 / 35.91; 41.9 % / 1.72 / 30.16; 43.4 % / 1.77 / 31.24 | | C | gen 45.67 W (H3.2) | simulator nominal 34.97 Wh |
| N12.6 | Max load meeting GSFC thresholds pre-A / D | 34.25 / 43.39 | W | C | 45.67 (1 − m) | — |
| N12.7 | CBE / MEV; maturity allowance; GSFC margin on MEV; with 20 % Phase A; margin | 22.87 / 24.82 W; 8.5 %; 45.7 %; 29.78 W; 34.8 % | | C | ch12_budget.py maturity_and_year | — |
| N12.8 | LEOP tumbling stowed: gen, ΔE, orbits/hours to 50 % | 9.26 W; −6.22 Wh; 6.4; 10.1 h | | C | ch12_phases.py | simple balance −6.14 Wh |
| N12.9 | LEOP +X Sun stowed | 11.23 W; −3.31 Wh; 12.1; 19.0 h | | C | ch12_phases.py | — |
| N12.10 | LEOP no generation 90 → 50 % | 3.04 | h | C | 40 / 13.16 | — |
| N12.11 | LEOP deployed Sun-pointing | 56.13 W; +63.16 Wh | | C | ch12_phases.py | — |
| N12.12 | Phase table rows (Table 12.3) | as table | | C | ch12_phases.py with ch12_power_budget_*.json | simple vs η-aware both listed |
| N12.13 | Nominal sunlit surplus per orbit; η effect | 47.85 Wh; 2.87 Wh = 8.2 % | | C | ch12_problems.py aux | — |
| N12.14 | Cooler / (FINE + payload) increments | 5.95 | — | C | ch12_problems.py aux | — |
| N12.15 | Imaging orbit + preheat | 29.48 | W | C | 26.52 + 2.96 | — |
| N12.16 | Imaging duty worst β: break-even / design (bottom-up ΔP 24.1 W) | 94.5 / 77.3 | % | C | ch12_duty_cycle.py | simulator 95.5 / 77.9 %; planner 77 % |
| N12.17 | Longest eclipse: break-even (uncapped) / design | 102.9 / 84.9 | % | C | ch12_duty_cycle.py | simulator 100 / 83.7 % |
| N12.18 | Five-year worst-β gen; nominal ratio; design duty | 42.93 W; 1.87; 66.9 % | | C | ch12_duty_cycle.py | age factor 0.8625 |
| N12.19 | Year surplus range (sim β sweep, closed-form gen) | 35.70 (day 345) – 39.08 (day 95) | Wh | C | ch12_budget.py maturity_and_year | H6.1 35.9 / H6.2 39.1 at analytic extremes |
| N12.20 | One string area; loss; gen | 0.0543 m²; 8.02 W; 37.65 W | | C | ch12_budget.py | 17.6 % of gen for 12.4 % of area (cos β 0.860, lit all arc) |
| N12.21 | Failure-case margins: load-referenced nominal / GSFC / imaging | 64.6 / 39.3 / 42.0 | % | C | ch12_budget.py | ≥ 5 % ECSS |
| N12.22 | One cell shorted: capacity; DoD | 87.5 Wh; 15.2 % | | C | 13.34/87.5 | — |
| N12.23 | Closed form − simulator, generation | +1.3 % (worst β), +1.5 % (longest eclipse), +1.3 % (BOL) | | C | 00_baseline vs ch12_power_budget_* | NUMBERS H3 |
| P12.1–P12.9 | Answers | see out/ch12_problems.json | | C | ch12_problems.py | 12.4: wings cos 75° = 0.259 |

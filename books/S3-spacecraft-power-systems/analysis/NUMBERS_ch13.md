# S3 — Number log, chapter 13 (Modelling and simulating the power system)

Pass 1, 2026-12-01. Every computed number in `chapters/13_modelling_simulation.md`. Rerun from `analysis/`:

    python3 ch13_sim_runs.py          # drives the production EPS (+TCS) models read-only, ~10 s
    python3 ch13_validation.py; python3 ch13_battery_models.py; python3 ch13_k_budget.py

`ch13_k_budget.py` reads `out/ch08_det_vs_mppt.json` (run ch08 first) and `out/ch13_validation.json`;
`ch13_battery_models.py` reads `out/ch06_ocv_compare.json`. Logs in `out/ch13_*.log`, data in `out/ch13_*.json`.
Labels: C calculated, E estimated, A assumed, R read from config or simulator.

## Assumptions in force (chapter 13)

- [ASSUMPTION] relative 1σ uncertainties of the K factors (Table 13.1): cell efficiency 1.0 %, inherent factor 2.0 %,
  array temperature σ 10 K, tracking/conversion 1.0 %, harness 1.5 %, age factor 3.0 %; TSI 0.5 W/m² [KoppLean2011].
- [ASSUMPTION] battery model E: one RC pair 0.08 Ω / 300 s (as ch09_cccv), coulombic efficiency 1.0 with resistive
  loss explicit, CC 3.4 A / CV 33.6 V, termination C/20; R0 0.32 Ω is EXT-S3-05; OCV is the anchored curve of ch06.
- The `worst` profile run disables the protection ladder and load shed in an in-memory copy of the configuration only.
- WE13.3 uses the simulator thermal network's wing temperature (provisional, EXT-S3-07, pending S2).

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N13.1 | K_BOL / K_EOL | 291.21 / 267.18 | W/m² | C | ch13_k_budget.py (ch02_geometry loss stack) | simulator attribute value 267.18 at EOL (ch13_validation) |
| N13.2 | K uncertainty, RSS BOL / EOL | 3.59 / 4.68 | % | E | ch13_k_budget.py, Table 13.1 | Monte Carlo 200 000 draws: 4.68 % |
| N13.3 | σ of K_EOL; σ of EOL worst-β generation | 12.5; 2.14 | W/m²; W | E | × 267.18; × 45.67 W | dimensional |
| N13.4 | Monte Carlo 5th percentile | −7.57 | % | E | seed 20261201 | ≈ −1.645 σ = −7.7 % (normal limit) |
| N13.5 | EOL margin in σ of generation | 10.65 | — | C | (45.67 − 22.9)/2.14 | — |
| N13.6 | K σ / model-to-model difference | 3.37 | — | C | 4.68 % / 1.39 % | — |
| N13.7 | Best-estimate K_EOL; ratio to design | 299.77; 1.122 | W/m²; — | E | T 31.6 °C (N8.1), conversion 0.981 (N9.30), harness 0.983 (N10.14), age as config | each factor ratio: 0.9928/0.926 × 0.981/0.97 × 0.983/0.95 = 1.122 |
| N13.8 | Closed form − simulator over 25 dates | +1.09 to +1.67 (mean +1.45) | % | C | ch13_validation.py | NUMBERS H3 (+1.3 to +1.6 % at the extremes) |
| N13.9 | Same at the simulator's own β | +1.08 to +1.57 | % | C | ch13_validation.py | — |
| N13.10 | Day 345: closed form / simulator / total | 45.67 / 45.04 / +0.63 (+1.39 %) | W | C | β analytic −30.66°, simulator −31.17° | H3.2 45.67 W |
| N13.11 | Day 345 terms: β / shadow / drive / noise | +0.13 / −0.14 / +0.63 / −0.00 | W | C | replicas with logged and perfect tracking | sum = total |
| N13.12 | Day 90: closed form / simulator / total | 47.70 / 47.00 / +0.70 (+1.49 %) | W | C | β −20.67° / −20.80° | H3.4 47.71 W |
| N13.13 | Day 90 terms: β / shadow / drive / noise | +0.02 / −0.05 / +0.73 / −0.01 | W | C | as N13.11 | sum = total |
| N13.14 | Term ranges over 25 dates: β / shadow / drive / noise | 0.00 to +0.14 / −0.16 to −0.03 / +0.62 to +0.78 / −0.01 to +0.01 | W | C | ch13_validation.py | — |
| N13.15 | Drive term as % of simulator generation | 1.37 to 1.66 | % | C | ch13_validation.py | — |
| N13.16 | Drive share of total difference, day 345 / day 90 | 1.01 / 1.05 | — | C | — | — |
| N13.17 | Sun bearing change in eclipse; catch-up time | 127.75; 127.75 | deg; s | C | 360 f (f 0.35485), 1°/s | — |
| N13.18 | Equivalent full-wing seconds lost; closed-form drive loss | 70.45; 0.68 | s; W | C | ∫(1 − max(0, cos ε)) dε / rate; × K A_w cos β / T | replica 0.63 W (7 % apart: 10 s step) |
| N13.19 | Simulator eclipse fraction at day 345 / cylindrical at its β | 0.35485 / 0.35675 | — | C | sun-fraction mean | — |
| N13.20 | Penumbra per orbit in the simulator | 20.0 | s | C | ticks with 0 < sun fraction < 1 | ch02: 10.0 s per crossing |
| N13.21 | β analytic − simulator over the year | −0.01 to +0.54 | deg | C | — | grows linearly from the epoch |
| N13.22 | Simulator generation range over the year (EOL) | 44.99 to 47.00 | W | R | 25 dates | power_budget sweep 45.07 / 46.99 W |
| N13.23 | Residual with the drive term removed | −0.30 to +0.22 | % | C | ch13_k_budget.py (problem 13.6) | — |
| N13.24 | Replica S vs simulator: SoC max abs difference; voltage r.m.s. | 0.000; 0.020 | points; V | C | ch13_battery_models.py | simulator voltage noise 0.02 V |
| N13.25 | Nominal: lowest SoC in orbit 4: simulator / S / E / E0 | 88.29 / 88.29 / 88.87 / 89.83 | % | C | 4-orbit nominal run, EOL, day 345 | — |
| N13.26 | Nominal: last complete eclipse, end voltage simulator / S / E / E0 | 32.44 / 32.46 / 32.42 / 32.75 | V | C | t = 17 040 s | — |
| N13.27 | Nominal: SoC swing S / E | 11.30 / 9.90 | points | C | Wh vs Ah definitions | ch09 C9-5: ≈ 1.5 points difference |
| N13.28 | Nominal eclipse mean discharge; E mean current | 20.34; 0.619 | W; A | C | — | 20.34/0.619 = 32.9 V (plausible pack voltage) |
| N13.29 | Worst unshed: time to 28.4 V simulator / S / E / E0 | 6.25 / 6.25 / 7.76 / 9.38 | h | C | 16-orbit run, shed disabled | S equals simulator (replica) |
| N13.30 | Worst unshed: SoC at the flag simulator / S / E / E0 | 46.7 / 46.8 / 46.5 / 40.8 | % | C | — | E0 near anchored OCV value 40.1 % (N6.16) |
| N13.31 | Worst: mean eclipse voltage E0 − E; E0 − S | 0.66; 0.89 | V | C | eclipses before S reaches the flag | — |
| N13.32 | Worst: mean net power; mean eclipse discharge | −4.82; 49.02 | W | C | — | power_budget worst load 46.4 W with shed; 49.9 W unshed |
| N13.33 | WE13.3 wing temperature, illumination-weighted; range lit | 31.5; −49.0 to 56.9 | °C | R | ch08 trace (TCS wing_py) | N8.1 31.6 °C mean |
| N13.34 | Wing energy ratio network / 65 °C; first 10 min | 1.072; 1.196 | — | C | −0.0020 /K | — |
| N13.35 | Wings EOL worst β: 65 °C / network; gain; total | 35.44 / 38.00; 2.56; 48.23 | W | C | ch02 closed form wing term | ch08 N8.8: MPPT string energy 8 % lower at 65 °C |
| P13.1 | f_umbra / f_total / f_cyl / f_eff; ΔP | 0.35579 / 0.35933 / 0.35756 / 0.35756; 0.0001 | —; W | C | ch13_k_budget.py | ch02 N2 conical values |
| P13.2 | RSS EOL with σ_T 5 K | 4.29 | % | C | — | — |
| P13.3 | σ load / σ gen per orbit; σ margin | 0.042 / 0.011; 0.068 | W; Wh | E | 1 W per tick, 0.5 % per face | — |
| P13.4 | K change for a 0.5 K edit | 0.31 | W/m² | C | — | — |
| P13.5 | K-model loss; ratios bypass / no bypass | 2.78 %; 2.59 / 10.87 | — | C | ch05 N5.18, N5.20 | — |
| P13.6 | Residual without drive term | −0.30 to +0.22 | % | C | — | — |

# S3 — Number log, chapter 15 (From design to operations)

Pass 1, 2026-12-01. Every computed number in `chapters/15_design_to_operations.md`. Rerun from `analysis/`, after
`ch13_sim_runs.py` (which writes the commissioning telemetry, runs `comm` and `comm_weak`) and the ch06, ch11 and
ch12 scripts:

    python3 ch15_baseline_fit.py; python3 ch15_capacity_estimation.py; python3 ch15_trending.py
    python3 ch15_planning.py          # reads the outputs of the three above and of ch12/ch13

Logs in `out/ch15_*.log`. Labels: C calculated, E estimated, A assumed, R read from config or simulator.

## Assumptions in force (chapter 15)

- [ASSUMPTION] WE15.1 weak-string run: string group A 4 % weak (`solar_array_partial`, magnitude 0.04), standing in
  for a flight array that differs from design; 1 % gain uncertainty per string-current channel for detectability.
- [ASSUMPTION] trending: true degradation 1.0 %/yr; day-to-day scatter 0.3 %; commissioning ratio 0.9876 (WE15.1).
- [ASSUMPTION] WE15.2: true capacity faded 10 % (3.125 Ah); current-sensor offset +10 mA; ground knows the anchored OCV
  curve and R_DC = 0.40 Ω from acceptance; telemetry noise as eps_basic (0.02 V, 0.1 A).
- WE15.3 OCV-curve margin = the largest linear-vs-anchored difference of ch06 (N6.15, 6.0 points).
- Passivation: discharge from 70 Wh on the energy (linear) model; loads 12.5 W (computer, receiver, transmitter LOW)
  and 7.5 W.

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N15.1 | Fitted K from power_gen; from strings × bus | 291.18 ± 0.03; 291.21 ± 0.03 | W/m² | C | ch15_baseline_fit.py; BOL, 2026-08-26, orbits 2–3, 730 samples | design K_BOL 291.21 (ratio 0.99991) |
| N15.2 | Fit residual r.m.s. | 0.22 | W | C | — | panel noise 0.5 % × ~80 W / √3 faces ≈ 0.23 W |
| N15.3 | Simulator β on the day | −30.01 | deg | R | — | — |
| N15.4 | Measured / predicted orbit-average generation | 49.33 / 49.95 (−1.24 %) | W | C | closed form at BOL, day's β | drive term of WE13.1 (1.4–1.7 %) |
| N15.5 | Measured load; margin measured / predicted | 22.93; 41.6 / 42.6 | W; Wh | C | — | — |
| N15.6 | Measured / closed ratio; EOL projection; EOL margin | 0.9876; 45.10 W; 35.0 Wh | — | C | K_fit × 0.9175 at β −30.66°, × ratio | simulator EOL 45.07 W, 34.97 Wh (N12.5) |
| N15.7 | COM-001 eclipse SoC rate at 22.9 W | 0.38 | %/min | C | 22.9/100 × 100/60 | card limit 1.5 %/min |
| N15.8 | COM-001 Sun-pointed EOL | 80.2 | W | C | 0.300 m² × 267.18 | card: about 74 W (DR-25) |
| N15.9 | Weak run: K_A / K_B; ratio | 279.59 / 291.17; 0.960 | W/m² | C | string-by-string fit | injected 4 % |
| N15.10 | Weak deficit in statistical σ; with 1 % gains | 187; 2.8 | — | C | — | — |
| N15.11 | Weak run generation drop | 1.95 | % | C | 48.37 vs 49.33 W | ≈ half of 4 % (group A ≈ half the array) |
| N15.12 | Sun-distance factor peak to peak | 6.91 | % | C | ch15_trending.py | (1.0167/0.9833)² − 1 = 6.9 % |
| N15.13 | Rate fits, model with distance: 90 / 180 / 365 d | 0.79 ± 0.45 / 0.83 ± 0.17 / 0.98 ± 0.05 | %/yr | C | true 1.0 %/yr | converges to the truth |
| N15.14 | Same without distance; raw | −19.4 / −11.4 / +5.3; −40.1 / −13.4 / +8.2 | %/yr | C | — | — |
| N15.15 | 5 % string-A loss: total step; in daily σ; group channel σ | 2.5 %; 8.3; 16.7 | — | C | — | — |
| N15.16 | Projected 3-yr age factor; 2σ low; gain over config | 0.971; 0.967; +5.8 % | — | C | vs 0.9175 | — |
| N15.17 | Capacity method A: single-orbit σ; mean error after 40 orbits; SE | 3.13 %; −0.34 %; 0.50 % | — | C | ch15_capacity_estimation.py | error budget 3.07 % (voltage 2.86 %, current 1.14 %) |
| N15.18 | Method A: no offset; R 10 % low; cold (R doubled) | +0.14 %; −4.47 %; −23.9 % | — | C | — | budget: offset −1.6 %, R term 2.7 % |
| N15.19 | True SoC swing A; B | 11.0; 29.3 | % | C | charge basis | ratio 2.65 |
| N15.20 | Method B: mean error; σ; minimum SoC; end voltage | −1.12 %; 1.29 %; 69.7 %; 30.72 V | — | C | 200 realisations | offset alone −1.4 % (10 mA × 79 min / 0.91 Ah) |
| N15.21 | Noise ratio A/B | 2.42 | — | C | — | swing ratio 2.65 |
| N15.22 | OCV slope near full charge | 8.20 | V/unit SoC | C | anchored curve at 88 % | — |
| N15.23 | Imaging duty BOL / EOL / 5 yr (measured basis) | 90.4 / 75.1 / 64.9 | % | C | ch15_planning.py; gen × 0.9876 | ch12: 92.7 % BOL, 77.3 % EOL without the ratio |
| N15.24 | Planner 77 % minus measured-basis EOL duty | 1.9 | points | C | — | — |
| N15.25 | Current at the UV flag (22.9 W); OCV; SoC | 0.806 A; 28.66 V; 48.5 % | — | C | linear OCV, R0 0.32 Ω | ch11 loaded rungs |
| N15.26 | Survival eclipse energy | 7.07 | Wh | C | 12.14 W × 34.94 min | — |
| N15.27 | Floor BOL; rounded; EOL with 20 % fade | 61.6; 62; 63.4 | % | C | 48.5 + 6.0 + 7.1 | — |
| N15.28 | Floor − COM-001 50 %; COM-001 over open-circuit flag | 12; 4.2 | points | C | — | — |
| N15.29 | Nominal minimum over floor; max single-eclipse load from full | 24.9 points; 65.3 W | — | C | N11.5 86.86 % | peak bus 62.0 W (ch01) |
| N15.30 | Continuous imaging orbits above floor (EOL, from 90 %) | 4 | orbits | R | ch12 simulator run | — |
| N15.31 | Passivation hours, TX on / off | 5.6 / 9.3 | h | C | 70 Wh / 12.5 W, / 7.5 W | — |
| N15.32 | Anchored SoC at 24.0 V; energy below | 11.1 %; 8.63 Wh | — | C | ch06 OCV | — |
| P15.2 | Reported capacity, cold battery uncorrected | 2.38 | Ah | C | 3.125 × (1 − 0.239) | — |
| P15.3 | Apparent rate from raw generation, day 90 → 345 | −6.0 | %/yr | C | 47.00 → 45.04 W over 255 d | true degradation in the simulator: 0 |
| P15.6 | Implied generation; ratio to 45.67 W; in σ_K | 38.86 W; 0.851; −3.19 | — | C | 22.9 + 0.7 × 35.9 Wh / T | — |

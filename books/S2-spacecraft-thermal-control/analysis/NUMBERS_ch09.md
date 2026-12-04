# S2 number log — Chapter 9 (heaters, thermostats, thermal control software)

Scripts: `analysis/ch09_harness.py` (network harness shared by ch09–ch12; writes `ch09_harness.json`) and
`analysis/ch09_heater_duty.py` (writes `ch09_heater_duty.json`). Run 2026-12-01 with numpy 2.5, scipy 1.18.
Rerun: `cd analysis && python3 ch09_harness.py && python3 ch09_heater_duty.py`. Config paths relative to
`sim/configs/eosat1/`. Labels: [Calc] script; [Cfg] configuration; [Sim] simulator engine quoted from
`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`; [ASSUMPTION] stated.

## Harness (method used by ch09–ch12)

Network built with the simulator's own `build_network` and `absorbed_flux` (`thermal_network.py`, loaded by path);
independent explicit integrator (sub-step ≤ 0.4 τ_min), thermostats, 600 s duty window, duty limits, stuck-on/open
heaters, soak leaks. Orbit: 513 km circular, R_E 6378.137 km (as `tcs_basic._geometry`), cylindrical shadow,
360 steps per 5669.3 s orbit. Attitudes: nadir (body Sun vector of `00_baseline_check.py`), sun_x
[ASSUMPTION: orbit-normal component on body +Z], sun_my, tumble (orientation averages). Wings deployed, SADA tracking.
Array electrical extraction: K_BOL = 291.2 W/m² × S/1361 × A_cell × cos i; convention "sim" = full MPP removed
(reproduces the engine); "physical" = scaled so orbit-average delivered = load [Calc].
Loads per case [ASSUMPTION: eps.yaml/tcs.yaml line loads; residual of measured P_int on the structure]:
nominal 23.14 W, safe 16.5 W, shed 7.7 W, hot 41.25 W heat + 0.75 W RF. Battery I²R/charge heat omitted.

**Independent check (harness vs engine, sim convention, β −30.4°)** — orbit means, harness − engine (K):
nominal +0.8/+1.0/−0.6/+0.4 (structure/OBC/battery/imager); safe +8.4/+8.6/−0.2/−8.1; shed −0.2/−0.2/−1.2/−1.8;
shed lines on +0.3/+0.4/−0.1/−1.2; cold −0.1/−0.1/−1.1/−2.0; cold lines on +0.4/+0.5/+0.3/−1.4;
hot 0.0/+0.2/−3.6/+0.2. Six of seven within 1 K on structure and OBC. Residuals explained: safe-mode roll
(attitude law), battery I²R + charge heat (hot), tumble vs drift (imager).

## Numbers used in Chapter 9

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Battery G, authority, τ | 0.30; 26.7; 1800 | W/K; K; s | tcs.yaml conductors, heater 8 W, C 540 J/K | NUMBERS H5 (26.67 K); network with neighbours fixed gives exactly P/G |
| OBC G (0.600 cond + 0.054 rad), authority, τ | 0.654; 6.1 (6.7 cond only); 481 | W/K; K; s | εA 0.01 m² at 288.15 K | tcs.yaml quotes 6.7 K (conduction only) |
| Catbed authority, τ | 287.8; 1199 | K; s | 12 W, 0.0417 W/K, 50 J/K | tcs.yaml "~288 K" |
| Network rise, battery heater (cold shed) | 37.6 (panel_py +11.6) | K | orbit-average Newton steady state, sim conv. | > P/G as §9.1.1 predicts; = P/G with fixed neighbours |
| Network rise, OBC heater; structure | 10.5; 4.4 | K | same | same logic |
| Voltage derating at 24.0 V | 0.69 | — | (24.0/28.8)² | dimensional |
| Fig 9.2 sinks (battery, OBC) | −11.5; −11.1 | °C | conductance-weighted neighbours, heater off, cold shed, β −30.4° | — |
| Battery P_req for +5 °C; installed at 70 % | 4.96; 7.09 | W | G(T−T_s) | ≤ configured 8 W |
| OBC P_req for −10 °C | 0.74 | W | same | — |
| Battery duty, cold shed lines on, sim conv.: β −30.4 / −20.8 / −31.2 | 51.8 / 54.4 / 52.1 | % | 16 orbits, last 3 averaged | engine 49 % at −30.4° (OBC_THERMAL_ANALYSIS §8.1) |
| Same, physical conv. | 36.0 / 37.6 / 35.6 | % | — | — |
| Hand duty, fixed sink | 72 (5.7 W) | % | 0.30 × (7.5 − (−11.5)) / 8 | conservative upper bound vs 51.8 % |
| Battery min/max under thermostat | +4.9 / +10.1 | °C | — | thermostat band |
| Fig 9.1: +Y panel, structure ranges | −15.3…+0.8; −13.8…−2.2 | °C | sim conv., β −30.4° | — |
| Heating / cooling rate max at battery | 0.68 / 0.80 | K/min | trace gradient | P/C = 0.89 K/min upper bound |
| Cycles per orbit; heater energy per orbit; in eclipse | 3–4; 6.26; 2.97 (22.3 min on) | —; Wh; Wh | last orbit | E = P × t_on |
| Eclipse length (fig case) | 33.3 | min | harness, β −30.4° | NUMBERS H1 33.4 min at |β| 31.2 |
| Load-shed eclipse drain | 4.3 | Wh | 7.7 W × 0.556 h | — |
| Minimum hysteresis (±0.5 K, 60 s) | 2.5 | K | 2u + (0.68+0.80)×1 min | — |
| 6 W BPX heater: authority; duty sim/phys (β −20.8) | 20.0; 70.0 / 53.3 | K; % | heater_power override | 54.4 × 8/6 = 72.5 % (1/P scaling) |
| FDIR duty limits → battery min (100/50/30/10/0 %) | +4.9 / +2.5 / −3.6 / −11.1 / −15.4 | °C | β −20.8, sim conv. | monotone; 0 % ≈ unheated |
| Battery mean at those limits | +7.7 / +4.8 / −0.7 / −8.2 / −12.6 | °C | — | — |
| Band lowering 3 K | 0.9 W, 11 pp | W; % | 0.30 × 3 | — |
| Catbed: t to 190 °C from +10 closed / two-node | 1178 (19.6 min) / 1170 | s | τ ln form; solve_ivp, module free | agree 0.7 % |
| Catbed from 0 °C / −10 °C | 1294 / 1424 | s | closed form | — |
| Catbed: module rise at 190; hold duty at 210 °C; energy to 190 | 2.4 K; 69.5 %; 3.93 Wh | — | — | initial slope 0.24 K/s |
| Stuck-on (nominal): start; t to 40 °C; final mean/max | +8.1; 126 min; +41.2/+43.8 | °C; min; °C | sim conv. | initial rate 0.89 K/min |
| Stuck-on (hot): start; t to 40 / 45 °C; final mean/max | +19.4; 28 / 42 min; +56.0/+58.7 | — | — | hand 28.8 min to 45 °C (rate only) |
| Open-circuit battery heater, cold shed β −20.8 | mean −11.9, min −14.7, duty 100 % | °C | — | vs 0 % limit −15.4 (OBC heater difference) |
| Problems: P1 4.0 / 5.7 W; P5 −5.7 °C; P8 t 23.7 min, P = 15.8 W | — | — | `problems`, `text_checks` keys | closed forms |

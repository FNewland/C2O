# S2 number log — Chapter 12 (the OBC thermal case)

Scripts: `analysis/ch12_obc_zone.py` (→ `ch12_obc_zone.json`), `analysis/ch12_obc_modes.py` (→ `ch12_obc_modes.json`;
needs `00_baseline_check.json`, `ch09_harness.json`, `ch10_pcm.json`), `analysis/ch12_obc_soak.py`
(→ `ch12_obc_soak.json`). Run 2026-12-01. Simulator values quoted from `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Zone UA; τ_eff; orbit-average sink | 0.889; 809; 11.27 | W/K; s; °C | C 800, τ 900, G 0.1, f_ecl 0.363 | study §2 (809 s) |
| Zone heater authority (with / without battery path) | 4.04 / 4.5 | K | 4 W | study 4.0 / 4.5 K |
| Six-case hand T_ss vs simulator | max |Δ| 0.24 | K | Table 12.1 | study §4.1 (0.25 K) |
| Zone orbit swing closed form / integrated | 1.639 / 1.639 | K | square-wave response | study's 1.8 K estimate (no battery path) |
| R1 deepest soak (zone) | −9.4 | K | battery +7.5 °C | study −9.4 K |
| R2 heater power (zone) | 17.9 (72 % of 25 W) | W | — | study 17.9 W |
| Single-node slope hot / nominal / cold | 0.68 / 0.81 / 0.99 | K/W | T/(4(Q+P)), NUMBERS H4 | — |
| Network slope structure (fit; low end; high end); OBC | 0.86 (0.95; 0.79); 1.06 | K/W | nadir, nominal env, β −30.4, 8–45 W, lines off | falls with T as single-node predicts |
| Engine mode-to-mode slope structure / OBC | 0.99 / 0.99 | K/W | 38.5 → 7.7 W | study "about 1 K/W" |
| OBC offset over structure: hand / network | 4.6 / 5.2 | K | 3 W / 0.654 W/K | engine 4.5–4.6 K |
| Harness − engine table (Table 12.2) | see NUMBERS_ch09 | K | — | — |
| Surplus array power discarded (sim conv.): nominal / safe / shed / hot | 27.1 / 40.0 / 12.9 / 11.0 | W | MPP capability − load | — |
| Structure, physical − sim conv. | +4.1 … +5.8 (cold/nominal), +1.6 (hot) | K | ch09_harness | — |
| Default OBC soak: leak; zone move factor | −12 W; 1.44× | — | G 0.6 W/K × −20 K | engine "~1.4×" |
| Soak harness vs engine (pre; off mean/min; on mean/min; duty; after) | +15.4 vs +14.9; −13.4/−19.8 vs −13.6/−20.4; −8.3/−11.9 vs −8.6/−12.8; 52 vs 55 %; +14.3 vs +12.6 | °C | 3 orbits off (4.7 h), 4 on (6.3 h) vs engine 4 h / 6 h | ≤ 0.3 K on means |
| Soak scan (−10/−15/−20/−25/−30 K): OBC mean; min; duty | +1.2/−4.4/−8.3/−10.7/−17.9; −4.9/−10.0/−11.9/−16.8/−24.0; 0/17/50/100/100 % | °C | lines on from start | deepest recoverable −20 K |
| Network dT/dP at OBC | 2.44 | K/W | orbit-average Newton | 4 W × 2.44 = 9.8 K recovery vs 36 K soak impact |
| WE12.4 power for +6.5 °C under −25 K soak (network) | 11.1 | W | — | zone model 17.9 W |
| Power for −5 °C under −20 K soak | 3.5 | W | — | 4 W heater cycles (Table 12.3) |
| OBC limits: red-high over AFT; proposed red/yellow high; design max; gap | 5; +60/+55; +50.2; 9.8 | K; °C | iOBC +65 °C | — |
| Problem 3: safe +X vs −Y (cold env): OBC mean; array capability | +10.8 vs −6.5 °C; 53.5 vs 5.4 W | — | sun_x / sun_my | power-negative at −Y |
| Problem 4: OBC on +Y: nominal mean/min; hot max | +15.4→+11.3 / +9.3→+5.5; +37.7→+30.6 | °C | conductor moved | — |
| Hot-season FPA: island idle; floor idle; floor end of 10-min pass; setpoint proposal | +21.2; −11.7; −9.1; −8 | °C | ch10 island + cooler model | — |
| Continuous hot imaging until floor reaches −3 °C | 66 | min | sink 29.3 °C, τ 1.73 h | — |
| Safe vs nominal (engine) structure; cooler effect; shed cost | 9.3; 13.2; 17–31 | K | §8.1 | — |
| Network OBC orbit swing (nominal / shed / cold) | 11.4 / 9.8 / 9.3 | K | fig 12.1 traces | zone 1.6 K |

# S3 — Number log, Chapter 7 (Battery design, sizing and safety)

Pass 1, 2026-12-01. Rerun (from `analysis/`, after the ch05 and ch06 scripts):

    python3 ch07_battery_sizing.py; python3 ch07_cell_failure.py; python3 ch07_heater.py; python3 ch07_problems.py

`ch07_heater.py` runs the production simulator (`sim/tools/power_budget.py` run_profile, nominal profile, EOL, 12 orbits,
worst-β and longest-eclipse days) read-only, logging the TCS nodes through a subclass. Logs `analysis/out/ch07_*.log`.

## Sizing (WE7.1) — `ch07_battery_sizing.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N7.1 | Longest eclipse | 34.94 | min | C | f 0.3698 × 94.49 min | H1.7 |
| N7.2 | Case A: 13.34 Wh / 0.35 | 38.1 | Wh | C | manual DoD limit 35 % (R) | — |
| N7.3 | Case B: 13.34 Wh / 0.1732; with 20 % fade | 77.0; 96.3 | Wh | C | N6.25 | D1 EOSat-3U method (cycle life governs) |
| N7.4 | Safe load; with heater | 11.5; 19.5 | W | C | OBC 6 + RX 1.5 + COARSE_SUN 4 (+8) | manual SAFE ~20 W |
| N7.5 | Case C: 19.5 W × 34.94 min / 0.35 | 32.5 | Wh | C | — | — |
| N7.6 | One orbit with no generation at 11.5 / 19.5 W | 18.1 / 30.7 | Wh | C | — | — |
| N7.7 | Tumbling body generation, BOL, longest eclipse / worst β | 9.08 / 9.26 | W | C | 0.198/4 × 291.2 × (1 − f) (Cauchy) | simulator law with cos β: 8.50 / 7.97 W |
| N7.8 | LEOP net power: 7.5 / 11.5 / 15.5 W loads | +1.58 / −2.42 / −6.42 | W | C | N7.7 | — |
| N7.9 | Time from 90 % to 50 % SoC (40 Wh): 11.5 W / 15.5 W | 16.6 / 6.2 | h | C | — | — |
| N7.10 | Nameplate for 24 h at 11.5 W within 90→50 % | 145 | Wh | C | 2.42 × 24 / 0.40 | — |
| N7.11 | Governing case | 96.3 (B′) | Wh | C | — | 100 Wh fitted, margin 4 % |

## One failed cell (WE7.2) — `ch07_cell_failure.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N7.12 | 7S full charge; at 4.0 V/cell | 29.4; 28.0 | V | C | — | H7.2, H7.3 |
| N7.13 | UV 28.4 V as SoC: 8S lin / 7S lin / 7S anchored | 45.8 / 88.1 / 86.0 | % | C | — | — |
| N7.14 | EPS safe 27.7 V: 7S lin / anchored | 79.8 / 76.3 | % | C | — | — |
| N7.15 | AOCS safe 26.1 V; cascade 25.9 V (7S lin / anchored) | 60.7/55.0; 58.3/52.5 | % | C | — | — |
| N7.16 | 7S end of eclipse from 100 %: lin / anchored | 28.28 / 28.45 | V | C | DoD 13.34 % | — |
| N7.17 | 7S end of eclipse from 90 %: lin / anchored | 27.44 / 27.72 | V | C | — | — |
| N7.18 | Simulator injection (8S − 3.7 V) vs true 7S at 100 / 90 / 50 % | 29.9/29.4; 28.94/28.56; 25.10/25.20 | V | C | eps_basic | within 0.5 V |
| N7.19 | Cell-count-aware ladder (× 7/8) | 24.85 / 24.24 / 22.84 / 22.66 | V | C | simulation.yaml levels | same per-cell voltage |

## Heater (WE7.3) — `ch07_heater.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N7.20 | Heater authority 8 W / 6 W | 26.7 / 20.0 | K | C | G = 0.30 W/K (tcs.yaml) | — |
| N7.21 | Lowest sink holding 5 °C: 8 W / 6 W | −21.7 / −15.0 | °C | C | — | — |
| N7.22 | Node time constant | 30 | min | C | 540 / 0.30 | — |
| N7.23 | +Y wall mean / min / max (worst β, last 2 orbits) | 4.4 / −4.1 / 9.6 | °C | R | simulator TCS | — |
| N7.24 | Structure mean | 10.1 | °C | R | simulator | — |
| N7.25 | Battery range (simulator) | 4.96–10.1 | °C | R | — | thermostat 5/10 °C |
| N7.26 | Heater duty, last 2 orbits: book / simulator | 6.8 % (0.54 W) / 7.0 % (0.56 W) | – | C | worst β | r.m.s. temperature difference 0.57 K (0.04 K longest eclipse) |
| N7.27 | Simulator 12-orbit heater line average, worst β / longest eclipse | 0.37 / 0.46 | W | R | includes warm start | NUMBERS H4.3 0.37 W |
| N7.28 | Cold case (−10 K) heater average, R 0.05 / 0.32 Ω | 3.14 / 2.98 | W | C | [ASSUMPTION −10 K] | steady estimate 0.30 × 10 = 3.0 W |
| N7.29 | Cold case battery minimum | 4.9 | °C | C | — | — |

## Problems — `ch07_problems.py`

P1 1.59/0.795 A, 50 Wh, 12.6 V; P2 28.7 V, 0.56 W; P3 24 µA, 2.7 s; P4 1.33 atm; P5 35.6 K, −30.6 °C; P6 31.7 %.

## Assumptions in force (Chapter 7)

- `[ASSUMPTION]` 20 % fade at EOL; heater 50 % duty in the LEOP case; cold case boundaries −10 K (pending S2).

#### Added 2026-12-15 (review against launch specifications and bought-unit data)

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N7.30 | Pack nameplate energy by cell arithmetic; excess over 100 Wh | 100.8; 0.8 (0.8 %) | Wh | C | 8 × 3.5 Ah × 3.6 V [GS-cell] | EOSAT1_EXTENSIONS consistency check gives the same 100.8 Wh |
| N7.31 | 100 Wh figure: note in CDS Rev 14.1 §2.1.5; requirement in the 6U specification §3.1.5 | 100 | Wh | R | [CDS14.1]; [CDS-6U] read by text extraction in the research pass | to be confirmed in the specification and with the launch provider (S3-DR-30) |
| N7.32 | JSC-20793 propagation-evaluation trigger: battery energy; cell specific energy | 80; 80 | Wh; Wh/kg | R | [JSC-20793D] clause 5.1.5.1, read by text extraction | to be confirmed against Rev. D |
| N7.33 | Inhibits in the series baseline | RBF pin + 3 separation switches (2 positive, 1 return) | — | R | V2 extension X2; ruling of 2026-12-15 | [NR-NRCSD-S0003] asks three with one in the negative leg (to be confirmed) |

# S3 — Number log, Chapter 8 (Power architectures)

Pass 1, 2026-12-01. Rerun (from `analysis/`): `python3 ch08_det_vs_mppt.py; python3 ch08_trade.py; python3 ch08_problems.py`.
`ch08_det_vs_mppt.py` runs the production simulator (nominal profile, EOL, 8 orbits, worst-β day) read-only and logs
the TCS wing nodes and the EPS bus voltage. Logs `analysis/out/ch08_*.log`.

## DET vs MPPT (WE8.1) — `ch08_det_vs_mppt.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N8.1 | Simulator wing temperature: eclipse min / sunlit mean / max | −49.3 / 31.6 / 57.0 | °C | R | TCS wing_py/wing_my | config array_temp_sunlit_c 65 °C |
| N8.2 | Simulator bus voltage min / max / sunlit mean | 32.37 / 33.43 / 33.26 | V | R | EPS | bus cap 33.4 V |
| N8.3 | Energy per string per orbit, EOL: MPPT 18 / DET 18 / DET 16 | 16.32 / 14.46 / 14.16 | Wh | C | cell model, cos β 0.860, drops 0.75 V [A], η 0.97 | limiting case below |
| N8.4 | MPPT gain vs DET 18; vs best DET per cell (16) | 12.8 %; 2.4 % | – | C | — | — |
| N8.5 | BOL: MPPT gain vs DET 18; vs best DET (15) | 19.5 %; 2.3 % | – | C | — | — |
| N8.6 | Bus held 28.8 V: DET 16 energy; gain; best N | 12.53 Wh; 15.7 %; 14 | – | C | — | — |
| N8.7 | Bus held 26.0 V: DET 16 energy; gain; best N | 11.32 Wh; 28.2 %; 14 | – | C | — | — |
| N8.8 | Wing at constant 65 °C: MPPT / DET 16 / gain | 15.02 / 13.37 Wh / −0.1 % | – | C | — | MPPT 8 % lower than with network temperatures (≈ −0.2 %/K × 34 K) |
| N8.9 | Limiting case DET/MPPT at bus = Vmp − drops | 1.031 | – | C | — | 1/0.97 = 1.0309 |
| N8.10 | First sunlit sample: MPPT / DET 18 / DET 16 scaled | 19.05 / 13.28 / 14.93 | W | C | ch08_problems.py | gains 43 % / 28 % |
| N8.11 | Crossover (DET 16 scaled ≥ MPPT) after eclipse exit; wing temperature | 21 min; 33.6 °C | – | C | — | — |
| N8.12 | DET shunt at BOL, full battery: wings at 33.4 V; shunt upper bound | 59.35; 36.45 | W | C | 4 strings × 16 cells | — |
| N8.13 | Cold Voc 18 cells: simulator minimum / −60 °C | 56.95 / 58.1 | V | C | — | N5.10 |

## Trade (WE8.2) — `ch08_trade.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N8.14 | String voltages 7/15/16/18 cells (hot EOL Vmp; cold Voc) | 14.40/22.60; 30.85/48.42; 32.91/51.65; 37.02/58.10 | V | C | cell model | — |
| N8.15 | Simulator 32.4 V string = cells at 65 °C BOL / 28 °C | 14.9 / 13.4 | – | C | eps_basic _SA_MPP_V | finding F6 |
| N8.16 | Eclipse share of load energy | 0.370 | – | C | 13.34 / (13.34 + 22.9 × sunlit h) | — |
| N8.17 | Energy per cell per orbit A/B/C/D/E | 0.796/0.907/0.888/0.878/0.874 | Wh | C | η buck 0.97 (sim), boost 0.95, buck-boost 0.94, BCR/BDR 0.95 [A] | — |
| N8.18 | Weighted totals A/B/C/D/E | 3.05/3.85/3.18/2.85/2.95 | – | C | weights 0.25/0.15/0.15/0.20/0.15/0.10 | — |
| N8.19 | One-at-a-time ±20 % flips; Monte-Carlo win share of B | 0; 100 % | – | C | 20 000 draws, seed 20261201 | — |
| N8.20 | User-rail weight at which E wins | 0.35 | – | C | others rescaled | — |

## Problems — `ch08_problems.py`

P1 46.45 W, 281 W, 16.5 %; P2 13.33 W, 19.15 W, 1.44; P3 25.25 V; P4 9 / 3 cells; P5 0.118 / 0.781 W (×6.6);
P6 28.8 V, 33.6 V, 5.21 / 14.16 Wh; P7 2.65 / 3.95.

## Assumptions in force (Chapter 8)

- `[ASSUMPTION]` converter efficiencies other than the simulator's 0.97; judgement scores of Table 8.3 (reasons in text);
  drops 0.75 V; wing temperature history from the simulator thermal network (provisional, pending S2).

#### Added 2026-12-15 (review against bought-unit data)

Rerun: `python3 ch08_rail_users.py` (reads `simulation.yaml` load-shed levels; writes `out/ch08_rail_users.json`).

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N8.21 | State of charge at which the open-circuit bus is 28.0 V | 41.67 | % | C | ch08_rail_users.py; OCV 24.0 + 9.6 SoC (eps.yaml) | (28.0 − 24.0)/9.6; below the 28.4 V flag at 45.83 % |
| N8.22 | Bus at the nominal eclipse minimum (13.34 % DoD); excess over 28 V in normal operation; at 33.6 V | 32.32 V; 4.3 to 5.4 V; 5.6 V (20 %) | | C | ch08_rail_users.py | 24.0 + 9.6 × 0.8666 = 32.32 |
| N8.23 | Thruster line powered and in range: volts; state of charge | 26.1–28.0; 21.88–41.67 | V; % | C | shed level `prop` 26.1 V (simulation.yaml) | (26.1 − 24)/9.6 = 21.9 % |
| N8.24 | Transmitter line powered and in range: volts; state of charge | 27.2–28.0; 33.33–41.67 | V; % | C | shed level `ttc_tx` 27.2 V | (27.2 − 24)/9.6 = 33.3 % |
| N8.25 | 28.0 V terminal crossing on nominal discharge (0.795 A × 0.32 Ω = 0.254 V) | 44.3 | % | C | ch08_rail_users.py; EXT-S3-05 | (28.254 − 24)/9.6 |
| N8.26 | Published input ranges: thruster; S-band transceiver; wheel; tracker (wide-input build); GNSS board | 12–28; 11–28; 3.5–6.0 (abs. max 7); 9–34; 3.3 ± 5 % | V | R | [THRUSTME-NPT30] (S5); eps.yaml comment and [ES-SBAND]; [RL-RW-ICD]; [RL-ST16-ICD]; [NOVATEL-OEM719]; read by text extraction in the research pass, not re-opened | to be confirmed against the current datasheet of the unit selected |
| N8.27 | Battery rails of catalogue power units by class | 2S about 6.4–8.4; 4S about 12.8–17.5; 8S 24.0–33.6 | V | R | Table 8.2 sources, read by text extraction | 2 × and 4 × (3.2 to 4.2 V) = 6.4–8.4, 12.8–16.8 |
| P8.8 | 82 W line on a 12.8 V rail; ratio to 3.417 A | 6.41 A; 1.9 | | C | 82/12.8 | — |

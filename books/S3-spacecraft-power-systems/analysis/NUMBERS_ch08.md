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

- `[ASSUMPTION]` converter efficiencies other than the simulator's 0.97; judgement scores of Table 8.2 (reasons in text);
  drops 0.75 V; wing temperature history from the simulator thermal network (provisional, pending S2).

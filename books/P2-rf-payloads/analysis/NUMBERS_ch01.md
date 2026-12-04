# P2 Chapter 1 — number log

Script: `analysis/ch01_resource_envelope.py` (JSON: `ch01_resource_envelope.json`). Run 2026-12-01.
Inputs: O1 `NUMBER_LOG.md` power rows (from `sim/tools/power_budget.py`, EOL), `subsystems/eps.yaml`,
`payload.yaml`, `prop.yaml`, `ttc.yaml`, `geometry.yaml`, `simulation.yaml`, `orbit.yaml`; EXT E1 (3.5 W),
E4, E5 (48 B), E6 (0.30 kg); [ASSUMPTION A4] 10⁶ messages/day.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Margin / ratio, nominal worst-beta, with AIS | 18.7 / 1.71 | W / — | gen 45.1, load 22.9 (O1 log) + 3.5 (E1) | gen − (load + P) = 18.7 W directly; equals NUMBERS H6; flown `nominal_imaging` increment 3.6 W gives 1.70 |
| Margin / ratio, nominal worst-beta, bus only | 22.2 / 1.97 | W / — | O1 log | ratio printed in O1 log (1.97) |
| Margin / ratio, nominal max-eclipse, with AIS | 20.6 / 1.78 | W / — | gen 47.0, load 22.9 | direct gen − load |
| Margin / ratio, imaging + AIS, worst-beta | 15.1 / 1.50 | W / — | load 26.5 + 3.5 | direct |
| Imaging + AIS load, max-eclipse (P1.1) | 29.9 (margin 17.1, ratio 1.57) | W | load 26.4 + 3.5 | direct |
| Imaging increment flown | 3.6 | W | 26.5 − 22.9 | O1 log rows |
| AIS energy per orbit | 5.51 | Wh | 3.5 W × 94.49 min | equals H6 check value |
| Orbit period | 94.49 | min | 15.24 rev/day | 1440/15.24 |
| Largest added load at ratio 1.10 (P1.7) | 18.1 | W | 45.1/1.10 − 22.9 | five AIS payloads = 17.5 W < 18.1 W |
| Two LNAs (E1 bottom-up) | 0.56 | W | 2 × 5 V × 56 mA (MC-PSA4) | one LNA 0.28 W |
| Allowance left for RFIC + FPGA | 2.94 | W | 3.5 − 0.56 | Ch. 5 bottom-up (pending) |
| AIS / imager power | 0.64 | — | 3.5 / 5.5 W | — |
| Segment size | 2500 | MB | 20 000 / 8 | — |
| Decoded AIS per day / per orbit | 48.0 / 3.15 | MB | 48 B × 10⁶ [A4]; /15.24 | — |
| Days of AIS in segment 7 | 52.1 | days | 2500 / 48 | via per-orbit route: 52.08 |
| Variant dry / wet mass | 12.3 / 12.7 | kg | 12.0 / 12.40 + 0.30 | — |
| Excess over CDS 12.00 kg | 0.7 | kg | 12.7 − 12.00 | — |
| Unmodelled mass (series baseline) | 0.77 | kg | 12.0 − 11.23 | baseline register |
| Face areas ±X / ±Y / ±Z | 0.0827 / 0.0366 / 0.0226 | m² | `geometry.yaml` bus size | 0.226×0.366 etc. |
| λ at 161.975 MHz; λ/4 | 1.851; 0.4627 | m | c/f | S1 in NUMBERS.md (0.4627 m) |
| Bus Z / λ (AIS) | 0.198 | — | 0.366/1.851 | — |
| Aperture limit at 1575.42 MHz, ±Z / ±X face | 8.9 / 14.6 | dBi | 4πA/λ² | Ch. 3 script gives same values |
| Daily capacity LOW / HIGH | 46.4 / 370.8 | MB | 51.5 × 450 s × rate / 8 | equals H5 |
| AIS share of LOW / HIGH | 104 / 13 | % | 48 / 46.35; 48 / 370.8 | H5 |
| Images per day at HIGH capacity | 92.7 | — | 370.8 / 4 MB | — |
| Contact duty | 26.8 | % | 51.5 × 7.5 / 1440 | O1 log 26.8 % |
| P1.5: rate filling one segment in 7 days | 357.1 MB/day; 7.44 × 10⁶ msg/day; 96 % of HIGH | — | 2500/7 | — |
| P1.8: equal-spacing cycle / gap / mean wait | 27.96 / 20.46 / 10.23 | min | 1440/51.5 | O1 median gap 33.3 min (clustered passes) |

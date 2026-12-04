# S8 Chapter 7 — Numbers

Every computed number in `chapters/07_power_amplifiers.md`. Scripts run 2026-12-01; outputs in `.out` / `.json`.

## Operating point — `ch07_pa_operating_point.py` (seed 7)

Inputs: [ASSUMPTION] Rapp p = 2, AM/PM 8° at saturation drive; SRRC 0.35, 8 samples/symbol, 40 000 symbols; `ttc.yaml` PA levels and `pa_ref_power_w`; `eps.yaml` 5 / 11 W; [ASSUMPTION, E9] DC breakdown 2.0 / 1.0 / 8.0 W.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| P1dB input / output rel. saturation | −1.17 / −2.17 | dB | C | small-signal gain → 1.000 as r → 0 |
| AM/PM at P1dB | 6.93 | deg | C | — |
| PAPR peak / 99.99 % QPSK | 3.88 / 3.75 | dB | C | literature ~3.5–4 dB for α 0.35 |
| PAPR peak / 99.99 % OQPSK | 3.61 / 3.44 | dB | C | — |
| Min envelope QPSK / OQPSK | 0.000 / 0.430 | rms | C | OQPSK avoids origin |
| ACPR generator floor QPSK / OQPSK | −55.8 / −56.0 | dBc | C | — |
| OBO (IBO) for ACPR −30 dBc QPSK | 2.94 (1.92) | dB | C | monotonic sweep |
| OBO (IBO) for ACPR −30 dBc OQPSK | 3.07 (2.18) | dB | C | — |
| Hard-limit ACPR QPSK / OQPSK | −16.3 / −19.0 | dBc | C | OQPSK better in saturation (expected) |
| EVM QPSK at OBO 2.98 dB | 5.9 | % | C | — |
| Ideal class A / B efficiency at QPSK OBO | 25.4 / 56.0 | % | C | 0.5·10^(−OBO/10); (π/4)·10^(−OBO/20) |
| Chain efficiency 2 W / 11 W | 18.2 | % | C | S2 |
| Heat | 9.0 | W | C | tcs 9.35 W (0.85 × 11) |
| Final stage efficiency / dissipation | 25 / 6.0 | %, W | X | breakdown sums to 11.0 W |
| Implied efficiency 5.0 W level on 11 W | 45.5 | % | C | S2 |
| Implied LOW (1 W) on 5 W / NOMINAL on 5 W / eps comment 0.5 W on 5 W | 20 / 40 / 10 | % | C | — |
| EIRP at 1 / 2 / 5 W | 3.00 / 6.01 / 9.99 | dBW | C | 10 log P + 3 |
| 5 W at 25 % final: final DC / chain DC | 20 / 23 | W | C | — |

## Thermal and filter — `ch07_pa_thermal.py`

Inputs: `tcs.yaml` node ttc 0.30 kg, 900 J/(kg·K), G 0.8 W/K, fraction 0.85, default 1.5 W; `eps.yaml` 11 W; `mcs/limits.yaml` 0x050F 55 / 65 °C; [ASSUMPTION] sink 20 / 40 °C, θjc 6 K/W, θcn 2 K/W, derated Tj 150 °C, harmonics −25 / −30 dBc, requirement −60 dBc, fc 2500 MHz.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| C / τ | 270 J/K / 337.5 s | — | C | m cp, C/G |
| Rx-only node (sink 20) | 21.88 | °C | C | 20 + 1.5/0.8 |
| After 600 s pass / steady TX (sink 20) | 31.59 / 33.56 | °C | C | Euler route 31.59 |
| Three passes max (sink 20 / 40) | 31.64 / 51.64 | °C | C | Euler |
| After 600 s (sink 40) | 51.59 | °C | C | +20 K shift |
| Tj at node 55 / 65 °C | 103 / 113 | °C | C (A) | zero-dissipation limit = node |
| Tj margin to 150 °C | 47 / 37 | K | C (A) | — |
| Rejection needed 2nd / 3rd | 35 / 30 | dB | C (A) | — |
| Butterworth n = 8: 4400 / 6600 / 2200 / 2290 MHz | 39.28 / 67.46 / 0.53 / 0.95 | dB | C | formula |
| Chebyshev 0.1 dB n = 6: 4400 / 6600 MHz | 38.41 / 62.39 | dB | C | formula |

## Transmitter energy — `ch07_tx_energy.py`

Inputs: `sim/tools/power_budget.py --profile all --report json` (stored `ch07_power_budget_run.json`, worst-beta case); `eps.yaml`; `ttc.yaml`; period 94.74 min (N5).

| Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|
| Passes/day, mean pass, contact duty, TX duty | 51.5, 449 s, 26.8 %, 33.2 % | — | C (tool) | O1 NUMBER_LOG 33.2 % |
| ttc_tx average nominal / quiescent | 3.60 / 2.76 | W | C (tool) | — |
| Implied DC nominal / quiescent / manoeuvre | 10.84 / 8.32 / 11.86 | W | C | between 5 and 11 W except manoeuvre, worst |
| Duty × 5 W / × 11 W | 1.66 / 3.65 | W | C | — |
| Energy per orbit at 5 / 11 W | 2.62 / 5.77 | Wh | C | — |
| Implied efficiency LOW@NOMINAL / HIGH | 40.0 / 18.2 | % | C | S8-DR-71 |
| Under-billing TX / orbit average | 6.0 / 1.99 | W | C | — |
| DC by level 0.25 / 1 / 2 / 5 W (option a) | 4.0 / 7.0 / 11.0 / 23.0 | W | A (25 % final) | 2 W returns 11 W |

## Problems and text support — `ch07_problems.py`

| Quantity | Value | Label |
|---|---|---|
| P1 OBO QPSK / OQPSK; limiter ACPR | 2.94 / 3.07 dB; −16.3 / −19.0 dBc | C |
| P2 DC / dissipation for 1 W at 25 % | 4.0 / 3.0 W | C |
| P3 orders Butterworth / Chebyshev; Chebyshev attenuation | 9 / 7; 48.5 dB | C |
| P4 dissipation at Tj limit | 10.6 W | C |
| P5 EIRP −3.02 / 3.00 / 6.01 dBW; Δmargin −9.03 / −3.01 / 0 dB | — | C |
| P6 node after pass / margin to yellow | 31.59 °C / 23.41 K | C |
| P7 droop 12 → 10.8 V | −0.92 dB | C |
| P8 heat / after 600 s / steady at 5 W level | 18.0 W / 40.57 °C / 44.38 °C | C |
| 5 W, sink 40 °C: time to reach 55 °C | 295 s | C |
| Final-stage dissipation at 5 W | 15.0 W | C |
| HIGH margin at 0.25 W (corrected coding) | 14.4 dB | C |
| Passes 1200 s apart in time constants | 3.56 | C |

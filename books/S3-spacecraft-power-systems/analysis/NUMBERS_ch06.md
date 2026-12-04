# S3 — Number log, Chapter 6 (Lithium-ion cells)

Pass 1, 2026-12-01. Rerun (from `analysis/`):

    python3 ch06_cell_fit.py --b0005 "<path>/5. Battery Data Set/fy08/B0005.mat"
    python3 ch06_ocv_compare.py; python3 ch06_cycle_life.py; python3 ch06_problems.py

The NASA PCoE Battery Data Set (SOURCES key PCoE-battery) was downloaded on 2026-12-01 from the PCoE repository's
zip ("5. Battery Data Set", 209.7 MB) and unpacked outside the repository; the scripts read it by path and the
repository holds no copy. Logs `analysis/out/ch06_*.log`.

## Equivalent circuit from open data (WE6.1) — `ch06_cell_fit.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N6.1 | B0005 first discharge current; capacity to 2.7 V | 2.0126; 1.857 | A; Ah | R | PCoE data | dataset field "Capacity" |
| N6.2 | Relaxation time constant | 85.8 | s | C | least squares on rest after cut-off | r.m.s. residual 5.4 mV |
| N6.3 | R0 and R1 at end of discharge | 0.162; 0.167 | Ω | C | extrapolation to cut-off | — |
| N6.4 | EIS Re, Rct (first record); sum | 0.0447, 0.0695; 0.114 | Ω | R | PCoE data | start-of-discharge step over 18.9 s: 0.107 Ω (−6 %) |
| N6.5 | Start-of-discharge model r.m.s. error (10 samples) | 8.7 | mV | C | step I(Re+Rct) + fitted OCV slope | — |
| N6.6 | OCV slope at full charge: fitted / from pseudo-OCV | −5.48e-4 / −4.71e-4 | V/s | C | two routes | agree to 16 % |
| N6.7 | Transfer check: fraction above 2.95 V at 1.5 A, R 40 / 102 mΩ | 99.3 / 98.7 | % | C | B0005 curve shifted to 4.2 V | datasheet 88.6 % → transfer FAILS |
| N6.8 | Mean OCV of borrowed curve | 3.78 | V | C | — | datasheet 3.6 V → fails |
| N6.9 | EOSAT-1 pack DC resistance range | 0.32–0.82 | Ω | E | 8 × 40 mΩ (EXT-S3-05) to 8 × 40 mΩ × (Re+Rct)/Re | config 0.05 Ω (finding F2) |
| N6.10 | Sag at 0.795 A: 0.05 / 0.32 / 0.82 Ω | 0.040 / 0.254 / 0.650 | V | C | I = 22.9/28.8 | — |
| N6.11 | I²R at 0.795 A: same three | 0.032 / 0.202 / 0.517 | W | C | — | — |
| N6.12 | B0005 cycles to 80 %; capacity after 168 cycles | 101; 71.4 % | –; – | C | 100 % DoD, 2 A, 24 °C | NMC fit 618 at 100 % (ratio 0.16) |

## Linear vs curved OCV (WE6.2) — `ch06_ocv_compare.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N6.13 | Anchored OCV parameters a, b, σ | 1.013 V, 0.628 V, 0.150 | – | C | mean 3.6 V; 2.5 V and 2.95 V loaded at 1.5 A, R 40 mΩ [A: functional form] | residuals < 1e-15 V; monotonic |
| N6.14 | Pack OCV at 0 % (anchored) | 20.48 | V | C | — | linear model 24.0 V |
| N6.15 | Linear-model SoC error, 20–100 % | +6.0 (at 46.7 %) / −1.3 (at 20 %) | points | C | — | — |
| N6.16 | UV flag 28.4 V as SoC: linear / anchored / B0005 | 45.8 / 40.1 / 9.2 | % | C | simulation.yaml | linear value = simulation.yaml comment 45.8 % |
| N6.17 | EPS safe 27.7 V: same | 38.5 / 33.7 / 6.0 | % | C | — | — |
| N6.18 | AOCS safe 26.1 V; cascade 25.9 V (linear / anchored) | 21.9/21.9; 19.8/20.6 | % | C | — | — |
| N6.19 | End-of-eclipse pack OCV from 90 %, DoD 13.34 %: anchored / linear | 31.68 / 31.36 | V | C | — | H5.6 31.36 V |
| N6.20 | SoC at 4.0 V per cell (anchored) | 80.5 | % | C | — | — |
| N6.21 | Energy in the 2.95–4.0 V window (anchored): loaded / OCV bottom | 69.4 / 71.0 | Wh | C | — | datasheet 87 Wh → check FAILS (finding F3 extended) |
| N6.22 | Energy below the window; SoC at 4.0 V implied by 87 Wh | 9.0; 95.8 % | Wh; – | E | mean 4.1 V above 4.0 V [A] | — |

## Cycle life (WE6.3) — `ch06_cycle_life.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N6.23 | Required cycles 3 yr / 5 yr | 16 699 / 27 832 | – | C | 15.24 × 365.25 × years | H5.4 |
| N6.24 | NMC / NCA / LFP cycles at 13.34 % DoD | 27 285 / 18 364 / 61 346 | – | E | D1 fits to Preger2020 | H5.5 ≈27 300 |
| N6.25 | Allowable NMC DoD 3 yr / 5 yr | 17.32 / 13.20 | % | C | inverse fit | — |
| N6.26 | NMC fit / measured at 100, 60, 20 % DoD | 1.44 / 0.59 / 1.18 | – | C | Preger points 430, 2750, 10 750 | scatter factor ≈1.7 |
| N6.27 | Variations: window 15.33 %, fade 16.67 %, both 19.16 %, no TX 11.0 % → cycles | 21 000 / 17 936 / 13 805 / 39 190 | – | E | — | ratios 1.26 / 1.07 / 0.83 / 2.35 |
| N6.28 | Battery energy needed for 3-yr life; with 20 % fade | 77.0; 96.3 | Wh | C | 13.34 Wh / 0.1732 (/0.8) | used in Ch. 7 |

## Problems — `ch06_problems.py`

P1 12.6 Wh, 9.80 Wh (mean 3.48 V); P2 80 mΩ, 30.8 mΩ; P3 0.49/1.25 W per cell, 3.9/10.0 W pack; P4 2.0 h;
P5 3.5 %, 16.5 points; P6 13.2 %, 101 Wh; P7 78.4 Wh, 17.0 %, 17 250 cycles (1.03); P8 9S, 61 346 cycles, 3P, 27 cells, 130 Wh.

## Assumptions in force (Chapter 6)

- `[ASSUMPTION]` OCV functional form (three parameters). `[ASSUMPTION]` 20 % fade at EOL (conventional). Cell DC resistance
  40 mΩ for the OCV anchoring (EXT-S3-05). Mean 4.1 V above 4.0 V per cell in N6.22.

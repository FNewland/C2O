# P1 Ch. 12 — Numbers

Run 2026-12-01. Scripts in `analysis/`: `ch12_thermal_interface.py`, `ch12_defocus.py`, `ch12_contamination.py`,
`ch12_baffle.py`, `ch12_structure.py` (uses `tools/testlevels`), `ch12_problems.py`. Each writes a JSON of the same
name. Inputs from `sim/configs/eosat1/` (working tree 2026-12-01). C = config, E = extension, A = assumption.

## T — Focal-plane thermal interface (`ch12_thermal_interface.py`)

| ID | Quantity | Value | Inputs | Independent check |
|---|---|---|---|---|
| T1.1 | Lift / floor / margin, sink +12 °C idle | 32.35 K / −20.35 °C / +5.35 K | C: tcs.yaml (15 W, 0.23, UA 100/120) | residual of heat balance < 1e-14 W; equals tcs.yaml comment |
| T1.2 | Same, sink +12 °C imaging (2 W) | 31.24 K / −19.24 °C / +4.24 K | C | as T1.1 |
| T1.3 | Same, sink +20 °C idle | 32.83 K / −12.83 °C / −2.17 K | C | as T1.1 |
| T1.4 | S2 sinks +10.9 / +16.5 / +37.9 °C, imaging: floor | −20.28 / −15.01 / +5.14 °C | C; sinks from S2 NUMBERS_ch08 I3–I5 | S2 I6 quotes −16.1 and +5.3 at its own sinks |
| T1.5 | Sink at which −15 °C holds, idle / imaging | +17.69 / +16.51 °C | C | bisection; floor at that sink = −15.00 |
| T1.6 | Lift cost of imaging load at +12 °C | 1.11 K | C | COM-011 text "about 1.1 K" |
| T2.1 | COP required, 27 K lift; parasitic heat | 1.50; 22.5 W | C | tcs.yaml comment 1.50 / 22.5 W |
| T2.2 | Carnot COP; fraction of Carnot | 9.561; 0.1569 | C | tcs.yaml comment 9.56 / 15.7 % |
| T2.3 | TEC optimum COP, ZT 0.73 | 0.870 | ZT from tcs_basic docstring | limit ZT→∞: ratio to Carnot 0.998; tcs_basic quotes 0.88 (rounding of Tm convention) |
| T3.1 | Cold-stage radiation, exact / linearised | 0.0148 / 0.0147 W | A: A 2.4e-3 m², ε 0.05 | two routes agree < 1 % |
| T3.2 | Posts / flex / bottom-up G | 6.1e-4 / 1.12e-3 / 2.28e-3 W/K | A: 3 G10 posts, 40 Cu traces | dimensional k A / L |
| T3.3 | Design G; ratio to bottom-up | 0.05 W/K; 21.9 | A (same as S2 C3) | — |
| T3.4 | Heat to pump, imaging; Stirling input; TEC input; with 80 % driver | 3.35 W; 1.52 W; 3.85 W; 4.81 W | A, C | input × COP = heat |
| T3.5 | 15 W over TEC need; UA config / design | 3.1; 16.7 | — | — |
| T4 | Chain at setpoint: bracket / finger / die; ready band | −15.0 / −15.5 / −15.0 °C; −16 … −10 °C | C: fpa_envelope | manual 06 §3.1 |
| T5 | Dark per 4.098 ms line at −15 / −10 / −3 / +11.5 °C | 0.82 / 1.34 / 2.69 / 11.30 e⁻ | E: X-04; A: Td = 7 K (as ch05) | shot/read 0.036 … 0.134; ch10 B gives 0.82 and 11.30 e⁻ |
| T5.1 | d(dark)/dT at −15 °C; offset change for +5 K at −15 / +11.5 °C; slope ratio | 19.8 e⁻/s/K; 0.53 / 7.24 e⁻; 13.8 | as T5 | — |

## D — Thermal defocus (`ch12_defocus.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| D0 | Depth of focus ±2λN² | 6.95 / 8.78 / 10.43 / 13.56 µm | E: N 2.8 | H4 (6.9 … 13.6) |
| D1 | Fixed RSS (focus set 1.74, launch 2.0, flatness 3.0, curvature 2.0 µm) | 4.47 µm | A except focus set (DoF/4) | recombined with remainder = 6.946 µm |
| D1.1 | Thermal remainder | 5.31 µm | — | — |
| D2 | Defocus per K, Al / Ti / Invar (κ = 3.812 ppm/K from the Ch. 4 singlet) | +1.672 / +0.405 / −0.212 µm/K | A: CTE 23.6/8.6/1.3 ppm/K; n 1.517, α_g 7.1, dn/dT 1.7 ppm/K (Ch. 4 WE 4.4) | matched barrel → 0; Ch. 4 gives 1.67 / 0.40 µm/K |
| D2.1 | Defocus at ±13.5 K; allowed half-range | 22.57 / 5.46 / 2.87 µm; 3.2 / 13.1 / 25.0 K | S2 imager range +10.9…+37.9 °C | κ = 0, 3 and 6 sensitivity in JSON |
| D4 | Ch. 4 allocation (half DoF); Ti allowed half-range with it; Ti residual | 3.473 µm; 8.6 K; 4.79 ppm/K | — | Ch. 4 WE 4.4 ±8.6 K |
| D3 | Max residual coefficient \|α_b − κ\| | 4.66 ppm/K | — | independent of κ |

## K — Contamination (`ch12_contamination.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| K1 | Film for 1 % loss at 443 nm; areal mass | 35.4 nm; 3543 ng/cm² | A: k 0.01, ρ 1 g/cm³ | first order 0.01005 = −ln 0.99 |
| K1.1 | Same film at 560 / 665 / 865 nm | 0.792 / 0.667 / 0.513 % | — | ∝ 1/λ |
| K2 | 2 % over two surfaces: per surface; SNR443 103.8 → 102.7 | 1.005 %, 35.6 nm; −1.06 % | H3 signal 11 374 e⁻ | shot limit −1.01 % |
| K3 | Particulate PAC for 1 % | 10 000 ppm | geometric | — |

## B — Baffle (`ch12_baffle.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| B1 | Front element diameter | 56.3 mm | E: D 30.2 mm; entrance pupil 49.0 mm behind group 1 (ch03_first_order.json) | = Ch. 3 ray-traced clear aperture 56.3 mm |
| B2 | Earth disc radius from 513 km; with 100 km atmosphere | 67.74°; 70.05° | C: orbit.yaml | — |
| B3 | Baffle length at 30 / 45 / 60 / 67.74° | 181.2 / 76.8 / 38.4 / 25.9 mm (apertures 152.9 / 97.2 / 76.8 / 70.1 mm) | — | ray sampling lit at 0.99 L, dark at 1.01 L |
| B4 | Sun angle during 14.928° roll; baffle; aperture; exclusion of 25 mm baffle | 52.81°; 53.6 mm; 84.9 mm; 68.3° | C: planner.yaml | — |

## S — Structure (`ch12_structure.py`, `tools/testlevels`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| S1 | MPE; protoflight (GEVS +3 dB, workmanship envelope) | 5.57; 8.19 grms, 60 s | SPX RPUG v11 via testlevels example | series baseline 8.19 |
| S2 | Miles / exact SDOF / 3σ / load at 100, 200, 300 Hz (Q 10) | 7.93/7.84/23.8 g/257 N; 11.21/11.20/33.6/363; 13.73/13.74/41.2/444 | C: 1.1 kg; A: Q 10 | Miles vs exact ≤ 1.2 % |
| S2.1 | Quasi-static lateral load | 183 N | baseline 17 g | — |
| S3 | IFOV; 0.25 IFOV; allowable differential (80 mm base) | 65.09; 16.27 µrad; 1.302 µm | A: base 80 mm, feet 20 mm | — |
| S3.1 | Allowed foot ΔT Al / Ti; tilt per K | 2.8 / 7.6 K; 5.9 / 2.15 µrad/K | A: CTE | — |

## P — Problems (`ch12_problems.py`)

P12.1 (a) 3.35 W, COP 0.223, 2.34 % Carnot; (b) 24.5 W, 1.633, 17.08 %. P12.2 181.2 mm, 152.9 mm, does not fit.
P12.3 35.4 nm / 3543 ng cm⁻²; 118.1 nm / 11 810. P12.4 r ≤ 0.5007, f_n ≥ 199.7 Hz (transmissibility 1.3333).
P12.6 21.4 / 9.9; uncooled shot 4.18 / 2.85 e⁻. P12.7 5.66 / 4.03 µm / 3.53 ppm/K. P12.8 11.4 K.

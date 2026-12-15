# NUMBERS — Chapter 5, Conduction and contact conductance

Run 2026-12-01. Scripts: `analysis/ch05_conductance.py` (→ `ch05_conductance.json`), `analysis/ch05_fin_panel.py`
(→ `ch05_fin_panel.json`), time constants from `analysis/ch06_stiffness.py` (→ `ch06_stiffness.json`, using
`ch06_network.Model.taus`). Rerun: `cd analysis && python3 ch05_conductance.py && python3 ch05_fin_panel.py`.
Labels: [Calc] computed; [Cfg] configuration; [Src] from a cited source; [ASSUMPTION] chosen without better basis.
Text values are the script outputs rounded to the digits shown.

## Materials (NIST cryogenic material property fits, [NIST-CRYO], evaluated by `k_poly`, `k_cu`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| M1 | k Al 6061-T6, 293 K / 300 K | 154.4 / 155.3 W/(m·K) | NIST coefficients a–h | plausibility: familiar room-temperature handbook value ≈ 150–170 W/(m·K); fit error 0.5 % |
| M2 | k Ti-6Al-4V, 293 / 300 K | 7.37 / 7.56 W/(m·K) | NIST fit | room-temperature value ≈ 7 W/(m·K) in common references; fit 2 % |
| M3 | k Cu OFHC RRR 50, 293 / 300 K | 392.8 / 392.4 W/(m·K) | NIST rational fit | ≈ 390–400 W/(m·K) at room temperature; fit 2 % |
| M4 | k G-10 CR normal / warp, 293 K | 0.596 / 0.851 W/(m·K) | NIST fits | normal < warp, as expected for woven laminate; fit 5 % |
| M5 | ratio Al/Ti; Al/G-10 normal | 21.0; 259 | M1–M4 | arithmetic |
| M6 | through-thickness G, 1 mm Al, 0.01 m² | 1544 W/K | kA/t | dimensional |
| M7 | kt two 1 oz Cu planes; laminate; copper share | 0.0275; 0.0013 W/K; 95 % | 35 µm Cu, 1.53 mm G-10 warp | sum = 0.0288 W/K |
| M8 | kt 1 mm Al | 0.154 W/K | M1 | — |

## Board spreading (WE in §5.1.3 and §5.5.3)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| B1 | G/kt, PC/104 90.2 × 95.9 mm, 6 mm corner pads | 4.57 (n 121), 4.71 (181), 4.79 (241); Richardson p = 1: 5.01 | 2-D FD | second Richardson pair (181/241) 5.01; first-order convergence consistent with corner singularity |
| B2 | 1-D edge-cooled bound 12 kt W/L | 0.367 W/K | kt 0.0288 | must exceed corner-cooled value: 0.367 > 0.144 ✓ |
| B3 | G_spread two-plane board | 0.144 W/K | B1 × M7 | — |
| B4 | board + 4 corner joints (4 × 0.26) | 0.127 W/K | series | — |
| B5 | boards for 0.6 W/K: two-plane; four-plane | 4.7; 2.7 (0.222 W/K each) | B4 | — |

## Fin / panel (WE5.3, `ch05_fin_panel.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| F1 | +X face α, ε (area-weighted) | 0.710, 0.869 | `tcs.yaml` coatings [Cfg] | Chapter 3 face table |
| F2 | absorbed peak sun / eclipse | 810 / 54.5 W/m² | α·1361 − K·f_cell + ε·237·F_side; K 292 W/m², f_cell 0.726, F_side 0.2647 | components summed |
| F3 | N_c, mL, η (1 mm Al) [ASSUMPTION skin 1 mm] | 0.0925, 0.608, 0.897 (linear 0.893) | L 113 mm, T_rail +10 °C | nonlinear BVP vs tanh(mL)/mL |
| F4 | centre − rail, sun / eclipse (1 mm Al) | +17.5 / −9.4 K (linear +17.7 / −9.4) | F2 | two routes agree to 0.2 K |
| F5 | mean − rail, sun (1 mm Al) | 11.7 K | — | ≈ 2/3 of centre rise as for parabolic profile |
| F6 | PCB-only N_c, η; centre − rail sun/eclipse | 0.496, 0.665 (linear 0.630); +52.5 / −33.9 K | kt 0.0288 | linearisation error grows with range, as expected |
| F7 | lumped panel spreading 6 kt W/L | 3.00 W/K | W 366 mm | limits: G→joints when kt→∞ |
| F8 | series with 12 × 0.132; with 12 × 0.26 | 1.04; 1.53 W/K | SOA Table 7-3 | — |
| F9 | kt needed for 1.5 W/K with 12 thin joints | 1.46 W/K (≈ 9.4 mm Al) | — | — |
| F10 | Problem 5.4 wing: h_r, m, mL, η at −45 °C | 4.58 W/(m²K), 5.45 m⁻¹, 1.86, 0.51 | two faces ε 0.85, L 342 mm [ASSUMPTION 1 mm Al] | — |

## Joints and mounts (WE5.1, WE5.2, §5.5.3)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| J1 | per-fastener G, 4-40: stiff / thin | 0.26 / 0.132 W/K | [SOA-2026 Table 7-6; 2022 edition Table 7-3] [Src] | inside 0.1–0.5 W/K of THERMAL_MODEL.md |
| J2 | panel fastener counts (exact), pitch | ±X 6 (5.77) / 12 (11.36), 197 / 99 mm; ±Y 4 (3.85) / 8 (7.58), 233 / 117 mm; +Z 3 (2.31) / 5 (4.55), 217 / 130 mm | G_cfg 1.5/1.0/0.6 [Cfg] | pitches typical of CubeSat panels |
| J3 | Ti standoff 5.0/3.2 mm × 15 mm: G; path | 0.00569; 0.00545 W/K | M2, area 11.59 mm² [ASSUMPTION dims] | joints change path < 5 % |
| J4 | Ti standoffs for 0.04 W/K; eight give; four give; length for four | 7.3; 0.0436; 0.0218 W/K; 7.9 mm | J3 | — |
| J5 | Al standoff 15 mm: G; path; four paths; ratio Al/Ti path | 0.119; 0.0622; 0.249 W/K; 11.4 | M1 | — |
| J6 | G-10 washer 8/3.2 × 2 mm: area; G; path; count for 0.02 | 42.2 mm²; 0.0126; 0.0115 W/K; 1.74 (two give 0.023) | M4 | — |
| J7 | battery Al standoff 10 mm; path; four paths | 0.179; 0.0753; 0.301 W/K | — | vs configured 0.30 W/K [Cfg] |
| J8 | filler bulk h and G (30 × 30 mm): 5 W/mK 0.25 mm; 6 W/mK 2 mm | 20 000 W/(m²K), 18 W/K; 3000 W/(m²K), 2.7 W/K | [SOA-2026 §7.2.4; 2022 edition §7.2.5] material classes | upper bound (no interface resistance) |
| J9 | radiative short, 0.01 m², ε_eff 0.5, 293 K | 0.0286 W/K | 4σεAT³ | ≈ 5 × J3 |
| J10 | OBC stack readings (WE5.2d, added 2026-12-15): boards from mass; handbook 3.5 boards; measured board (0.144 in series with 0.05); measured 3.5 boards; boards for 0.6 at measured | 3.5; 0.443 W/K; 0.0371 W/K; 0.130 W/K; 16.2 | 0.35 kg node [Cfg] / 0.100 kg board (S1 WE 6.1) [ASSUMPTION]; 0.05 W/K board path [PATADIA-TUD; MASON-MINXSS] | 3.5 × 0.1266 = 0.443; 1/(1/0.1442 + 1/0.05) = 0.0371 |
| J11 | Rise at 3 W with G_rad 0.0543: configured; handbook 3.5; measured 3.5 | 4.59; 6.03; 16.3 K | T5 | 3/(0.130 + 0.0543) = 16.3 |
| J12 | Series ladder, four boards on rods, spacer Al 5.0/3.2 × 13.64 mm 0.131 W/K: level conductance handbook / measured | 0.349 / 0.050 W/K | 4 × series(0.131, 0.26); 4 × 0.0125 [PATADIA-TUD] [ASSUMPTION spacer section] | — |
| J13 | Series ladder, handbook contacts: both ends G, mean (max) rise; one end | 0.284 W/K, 8.9 (9.7) K; 0.143 W/K, 15.2 (18.5) K | J12, 0.144 W/K spreading per board, G_rad/4 per board | rigid levels return 4 × 0.144 (ratio 1.000); one board, one level returns the series formula (ratio 1.000) |
| J14 | Series ladder, measured contacts: both ends; one end | 0.072 W/K, 23.8 (27.3) K; 0.029 W/K, 36.1 (44.1) K | J12 | — |
| J15 | Battery at a fifth of the configured coupling: steady heater power at +5 °C against −11.6 °C; rise per watt at 0.06 and 0.30 W/K | 1.0 W (4.97 W configured); 16.7 and 3.3 K/W | 0.06 × 16.6; 1/G; [MASON-MINXSS] for the direction | hand |
| J16 | Interface materials, 30 × 30 mm pad from per-area values (Table 5.5) | 1.0 to 4.9 W/K | [SOA-2026 Table 7-7], 0.75 to 3.5 W/(in²·°C) ÷ 6.4516 × 9 cm² | 3.5/6.4516 × 9 = 4.88 |
| J17 | Class capacities T0 to T3 (Table 5.4) | 1 W; 4 W; 4 W per 1U face; heater ≥ GΔT/0.7 | GenCube research synthesis [Est]; 0.01 × 0.85 × 545 W/m² = 4.6 W | EOSAT-1 battery 0.30 × 16.6/0.7 = 7.1 W = Figure 9.2 |

## Capacitance and time constants (WE5.4)

| ID | Quantity | Value | Check |
|---|---|---|---|
| T1 | τ panels: mz, py, my, pz, mx, px | 81, 110, 131, 142, 161, 184 s | — |
| T2 | τ structure, ttc, obc, payload, wings, aocs | 314, 338, 481, 651, 703, 810 s | — |
| T3 | τ thruster, battery, prop | 1199, 1800, 2467 s | battery 540/0.30 = 1800 exact; OBC 315/(0.6 + 0.0543) = 481 |
| T4 | slowest network mode (from Ch. 6) | 8101 s | eigenvalue |
| T5 | OBC rise 3 W; with filler (G doubled) | 4.59 K; 2.39 K | simulator 4.5–4.6 K (OBC_THERMAL_ANALYSIS §8.1) |
| T6 | panel swings, nominal case (Ch. 6) | sunlit faces 13–32 K; −Z 3.1 K | `ch06_network.json` |

## Problems

| ID | Value |
|---|---|
| P5.1 | Ti standoff 5.0/2.5 × 10 mm: 0.0108 W/K; path 0.0100 W/K |
| P5.2 | kt 2 × 2 oz = 0.0562 W/K; G_spread 0.282 W/K |
| P5.3 | 3.32 paths → 4, 0.301 W/K |
| P5.4 | η 0.51 (F10) |
| P5.5 | 4.59 → 2.39 K |
| P5.6 | τ 1199 s; authority 288 K; t(10→190 °C) 1178 s |
| P5.8 | measured joints: board 0.0371 W/K; 16.2 boards for 0.6 W/K; 3.5 boards 0.130 W/K, rise 16.3 K |
| P5.7 | paths 0.00545 / 0.0115 / 0.0833; total 0.100 W/K; without bracket 0.0169 W/K |

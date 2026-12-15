# S1 — Number log

Every computed or assumed number used in *Spacecraft Structures: Design, Analysis and Test*. Each row gives the value, the
script that produces it, its inputs, the date it was run, and the independent check. Configuration paths are relative to
`sim/configs/eosat1/`. Rerun: `python3 books/S1-spacecraft-structures/analysis/00_baseline_check.py` (writes
`analysis/out/00_baseline_check.json`).

Labels: **C** calculated; **E** estimated (basis given); **A** assumed (`[ASSUMPTION: …]`); **X** taken from an
`[EXTENSION]` in `EOSAT1_EXTENSIONS.md`.

## Baseline pass, 2026-12-01 (script `analysis/00_baseline_check.py`; H1, H1b and H6.7 rerun 2026-12-04 on the iodine baseline)

### H1 — Mass against deployer limits

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| H1.1 | Wet mass at BOL | 12.378 | kg | C | `subsystems/prop.yaml` `sc_dry_mass_kg` 12.0 + `propellant_mass_kg` 0.378 (iodine; rerun 2026-12-04, was 12.40 with 0.400) | Equals O1 NUMBER_LOG "Wet mass at BOL" 12.4 kg; `aocs.yaml` `mass_properties.mass_kg` = 12.0 dry agrees |
| H1.2 | Excess over CDS Rev 14.1 6U typical maximum (12.00 kg) | 0.378 (3.2 %) | kg | C | CDS Rev 14.1 Table 1 | CDS 2.2.10.1–2 allows larger masses by dispenser agreement; checked by reading the clause (`SOURCES.md` CDS-14.1) |
| H1.3 | Margin to EXOpod Nova 6U limit (14.0 kg) | 11.6 | % | C, X (E-01) | EXOpod Nova UM Rev 1.2 Table 1 | Hand: (14.0 − 12.378)/14.0 = 0.116 |
| H1.4 | Margin to EXOpod Nova 6UXL limit (16.0 kg) | 22.6 | % | C, X (E-01) | Same table; EOSAT-1 Z = 0.366 m (`geometry.yaml`) matches the Nova 6UXL rail length 365.9 mm | Hand: 3.622/16.0 = 0.226 |
| H1.5 | Sum of TCS node dry masses | 10.90 | kg | C | `subsystems/tcs.yaml` `network.nodes` (battery 0.5 + 0.1 kg and the iodine thruster 0.82 kg taken from the comments; 11.23 kg with the former 1.15 kg module) | Capacitance cross-check: battery 0.5×900 + 0.1×896 = 539.6 J/K vs 540 in file; prop 1.15×896 + 0.4×2000 = 1830 J/K vs 1830 in file |
| H1.6 | Dry mass not allocated to any TCS node | 1.10 | kg | C | 12.0 − 10.90 (0.77 kg before the iodine change; the 0.33 kg saved is held as margin by `prop.yaml`) | The `structure` node comment says it is "the 12 kg budget minus every unit below"; that rule would give 3.97 kg, so the 0.77 kg gap is real. Reported to the editor (EOSAT1_EXTENSIONS.md E-08, PLAN.md open question 5) |

### H1b — Centre of gravity from the proposed unit layout

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| H1b.1 | CG, wet, body frame (origin at geometric centre) | (0.0, −5.2, −1.1) | mm | C, X (E-10) | Layout table in E-10; masses from `tcs.yaml`, `prop.yaml`; payload position and thruster position from `geometry.yaml` | Moment balance by hand on Y: (−0.075·0.60 − 0.075·0.90 + 0.075·0.35 + 0.075·0.30)·1000/12.40 = −5.1 mm (wings and panels symmetric) |
| H1b.2 | CG, dry | (0.0, −5.3, −2.7) | mm | C | Same, iodine removed | Shift = −m_p·z_p/(M − m_p) for z: −0.378·52/12.0 = −1.6 mm, matches the 1.67 mm computed |
| H1b.3 | CDS 6U CG box mapped to EOSAT-1 axes (X, Y, Z) | ±20, ±45, ±70 | mm | C | CDS Table 2 (6U: X ±4.5, Y ±2, Z ±7 cm); CDS X (226.3 mm) = EOSAT-1 Y, CDS Y (100 mm) = EOSAT-1 X | Within: yes (largest use 11 % of the Y allowance) |
| H1b.4 | CG offset from the thrust line (thruster on −X at y = z = 0, thrust +X) | 5.3 | mm | C | As H1b.1 | `prop.yaml` `thrust_offset_mm` = 5.0 mm; the layout reproduces the configured disturbance-torque arm within 0.2 mm |

### H2 — Mass properties

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| H2.1 | Inertia of a uniform 12.0 kg box 0.100 × 0.226 × 0.366 m (Ixx, Iyy, Izz) | 0.185, 0.144, 0.061 | kg·m² | C | `geometry.yaml` `bus.size_m`; `prop.yaml` dry mass | Compared with `aocs.yaml` `inertia_kgm2` diagonal 0.180, 0.150, 0.060: deviations −2.7, +4.2, −1.8 % |
| H2.2 | Deployed-wing inertia estimate (Ixx, Iyy, Izz) | 0.426, 0.139, 0.303 | kg·m² | C, E | Wings 1.07 kg each (`tcs.yaml`) as uniform plates spanning y = 0.113–0.531 m, height 0.342 m (`geometry.yaml`); core box 9.86 kg | Limiting case: wing span → 0 returns H2.1. Ratios to `aocs.yaml`: 2.37, 0.93, 5.05. The configured tensor matches the **stowed** box, although its comment says "with deployed wings" (E-15, open question 4) |

### H3 — Random-vibration levels

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| H3.1 | SpaceX rideshare random MPE, all axes | 5.568 | g rms | C | RPUG v11 Table 4-6 breakpoints (20–2000 Hz) | Published 5.57 g rms; numerical log-grid trapezoid gives 5.568 |
| H3.2 | SpaceX MPE + 3 dB | 7.874 | g rms | C | H3.1 inputs × 2 on ASD | √2 × 5.568 = 7.874 |
| H3.3 | GEVS component minimum workmanship | 6.789 | g rms | C | GSFC-STD-7000B Table 2.4-4; plateau 0.04 g²/Hz 80–500 Hz, ±3 dB/oct exactly from it (end values 0.01005), as `tools/testlevels` (rerun 2026-12-03, GEVS plateau fix) | Published 6.8 g rms; `tools/testlevels` benchmark 6.789; D1 Ch. 14 hand computation from rounded end values 6.78 |
| H3.4 | GEVS generalised component levels, qualification / acceptance | 14.12 / 9.99 | g rms | C | GSFC-STD-7000B Table 2.4-3, ±6 dB/oct from the plateaus (rerun 2026-12-03, GEVS plateau fix) | Published 14.1 / 10.0 g rms; `tools/testlevels` benchmarks 14.12 / 9.99; with the rounded end values as breakpoints 14.14 / 10.00 |
| H3.5 | EOSAT-1 protoflight random test envelope: max(MPE + 3 dB, GEVS workmanship), 1 min/axis | 8.19 | g rms | C, X (E-03) | H3.1–H3.3 | Bounds: must exceed both 7.87 and 6.79 and be below their quadrature sum 10.40; 8.19 satisfies both. Unrounded 8.189 (rerun 2026-12-03, GEVS plateau fix) |
| H3.6 | Envelope ASD at 300 Hz | 0.0400 | g²/Hz | C | H3.5 | At 300 Hz the workmanship plateau (0.04) governs over MPE+3 dB (0.03): matches |

### H4 — First mode of one stowed wing panel (simply supported idealisation)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| H4.1 | Panel size | 0.209 × 0.342 | m | C | `geometry.yaml` `wings[0].panel_size_m` | Endurosat 6U double-deployable datasheet: 209 × 342 mm |
| H4.2 | Panel mass (half a wing, hinge and HDRM share included) | 0.535 | kg | C | `tcs.yaml` wing 1.07 kg / 2 panels | Endurosat datasheet: 1065 g per double-deployable wing |
| H4.3 | Substrate thickness, modulus, Poisson | 1.6 mm, 20 GPa, 0.13 | — | A | [ASSUMPTION: FR-4 PCB substrate typical of CubeSat panels; replace with the selected laminate's datasheet values] | — |
| H4.4 | Flexural rigidity D | 6.94 | N·m | C | E h³ / 12(1 − ν²) | Dimensional check: Pa·m³ = N·m |
| H4.5 | First mode, closed form (SSSS) | 47.6 | Hz | C | f₁₁ = (π/2)(1/a² + 1/b²)√(D/ρh), ρh = 7.48 kg/m² | Finite-difference eigen-solve of D∇⁴w = ρhω²w: 47.50, 47.55, 47.57 Hz on 20, 40, 80-point grids; Richardson 47.572 Hz (agrees to 0.001 %) |
| H4.6 | Margin to the 40 Hz launcher minimum | +19 | % | C | RPUG v11 §4.1.1 | Shows that an unsupported stowed panel sits close to the limit; the design needs hold-down points (E-06, E-07) |

### H5 — Random response of the imager on its bracket

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| H5.1 | Imager bracket mode and amplification | 300 Hz, Q = 10 | — | A | [ASSUMPTION: design target for the imager mount, E-13; Q = 10 per RPUG §4.1.1 lower bound and GEVS SRS practice] | — |
| H5.2 | Response, Miles' equation | 13.73 | g rms | C | √(π/2 · f_n · Q · ASD(f_n)), ASD from H3.5 | Exact SDOF integration of \|H\|² × envelope over 20–2000 Hz: 13.74 g rms (0.08 % apart, the envelope is flat near 300 Hz) (rerun 2026-12-03, GEVS plateau fix) |
| H5.3 | 3σ peak response | 41.2 | g | C | 3 × H5.2 | GEVS Table 2.2-3 note 4 requires at least 3σ peaks |
| H5.4 | Equivalent static interface force, 3σ | 444 | N | C | 1.10 kg (`tcs.yaml` payload node) × 41.2 × g₀ | Dimensional check; order of magnitude matches Miles example in the final-year skill reference (35 g rms at 200 Hz, Q 10, 0.04 g²/Hz) scaled by √(300/200) |

### H6 — Factor chain on limit loads

| # | Quantity | Value | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| H6.1 | ECSS design factor, satellite, Phase B (KQ 1.25 × KP 1.0 × KM 1.2) | 1.500 | C | ECSS-E-ST-32-10C Rev.2 Corr.1 Tables 4-1, 4-2; clause 4.1.4.2 (KM typical 1.2) | Product by hand |
| H6.2 | Yield / ultimate multipliers on limit load, Phase B, metallic, test-verified (FOSY 1.1, FOSU 1.25) | 1.650 / 1.875 | C | Table 4-3 | Product by hand |
| H6.3 | Same after model correlation (KM 1.0) | 1.375 / 1.5625 | C | Clause 4.1.4.2 | Product by hand |
| H6.4 | Same for analysis-only verification (FOSY 1.25, FOSU 2.0), KM 1.2 | 1.875 / 3.000 | C | Tables 4-1, 4-3 (satellite Coef A = KQ·KP·KM in every case) | Compare GEVS analysis-only 2.0 / 2.6 (Table 2.2-2 note 1): same order |
| H6.5 | GEVS protoflight comparison | test 1.25; FoS 1.25 / 1.4 | C | GSFC-STD-7000B Tables 2.2-2, 2.2-3 | Read from the standard |
| H6.6 | NASA-STD-5001B protoflight comparison | test 1.2; FoS 1.25 / 1.4 | C | NASA-STD-5001B w/Change 3 Table 1 | Read from the standard |
| H6.7 | Rail-end bearing stress at 10 g axial limit (12.378 kg on four 6.5 × 6.5 mm ends) | 7.18 MPa; MoS_y = 41 | C, A | RPUG Table 4-1 (10 g axial, E-02); CDS rail-end minimum; [ASSUMPTION: σ_y = 503 MPa, typical 7075-T6, not an allowable] | Same conclusion as D1 Ch. 12 §12.1.6 (MoS ≫ 0): QS rail stress never sizes a CubeSat |

---

## Chapter number logs (merged at review, 2026-12-03)

The per-chapter number logs in `analysis/NUMBERS_ch*.md` are kept and remain the working copies; they are merged here by chapter. Values changed at review by the GEVS-plateau fix are marked "rerun 2026-12-03". `analysis/review_independent_checks.py` (REVIEW.md) recomputes 24 key values by independent routes.

### Number log — Chapter 1 (`analysis/NUMBERS_ch01.md`)

### S1 — Number log, Chapter 1 (Structures in the life of a spacecraft)

Script: `analysis/ch01_mass_breakdown.py` (writes `analysis/out/ch01_mass_breakdown.json`; console output in
`out/ch01_mass_breakdown.txt`). Run 2026-12-01. Shared helpers in `analysis/_s1common.py` (config loader, g0 = 9.80665 m/s²,
`tcs.yaml` node masses exactly as `00_baseline_check.py` H1.5). Labels as NUMBERS.md: C calculated, E estimated,
A assumed, X extension.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N1.1 | Dry / wet mass | 12.0 / 12.40 | kg | C | `prop.yaml` | Equals NUMBERS H1.1 |
| N1.2 | Sum of `tcs.yaml` node masses; unallocated | 11.23; 0.77 | kg | C | `tcs.yaml` | Equals H1.5, H1.6; dry groups of Fig. 1.3 sum to 12.00 kg |
| N1.3 | Body panels total; wings total | 1.49; 2.14 | kg | C | `tcs.yaml` panel_* and wing_* nodes | Hand sum 0.42+0.42+0.19+0.19+0.12+0.15 = 1.49 |
| N1.4 | Structure node fraction of dry mass; frame-and-rails fraction | 26.7; 10.0 | % | C, X (E-08) | 3.20/12.0; 1.20/12.0 | Hand division |
| N1.5 | E-08 breakdown sum | 3.20 | kg | X | E-08 items | Equals `tcs.yaml` structure node |
| N1.6 | Imager axial limit force (10 g) | 107.9 | N | C | 1.10 kg (`tcs.yaml`), E-02 | Dimensional; 8.9 % of 1216.0 N equals the imager mass share 1.10/12.40 = 8.9 % |
| N1.7 | Per-fastener axial / lateral limit load, 4 fasteners, equal share | 27.0 / 45.8 | N | C, A | E-13 four M3; equal sharing assumed | N1.6/4, N1.8/4 |
| N1.8 | Imager lateral limit force (17 g) | 183.4 | N | C | as N1.6 | Ratio to N1.6 = 17/10 |
| N1.9 | Imager design yield loads, axial / lateral (×1.65) | 178.0 / 302.6 | N | C | H6.2 | Product by hand |
| N1.10 | Imager design ultimate loads, axial / lateral (×1.875) | 202.3 / 343.8 | N | C | H6.2 | Product by hand |
| N1.11 | Spacecraft axial / lateral limit force | 1216.0 / 2067.2 | N | C | 12.40 kg, E-02 | Equals ch02 N2.1, N2.2 (separate script) |
| N1.12 | Rail-end force and bearing stress (4 ends, 6.5 × 6.5 mm) | 304.0; 7.20 | N; MPa | C | CDS minimum rail end | Equals NUMBERS H6.7 (baseline script) |
| N1.12a | Imager CG height above the −Z deck | 88 | mm | C, X (E-10) | 176 mm imager length / 2 | Half of the E-10 envelope length |
| N1.12b | Random 3σ load 444 N (H5.4) over lateral limit / over lateral ultimate | 2.42 / 1.29 | — | C | H5.4, N1.8, N1.10 | 444/183.4; 444/343.8 |
| N1.13 | SpaceCDF frame / fasteners / mechanisms | 0.70 / 0.36 / 0.08 | kg | C | `estimate_structure_mass(12.0, "nano")` imported from `design/packages/spacecdf-common` | Formula by hand: 6U frame 0.70; 0.03 × 12.0; 2 × 0.03 + 0.02 |
| N1.14 | SpaceCDF total and fraction | 1.14; 9.5 | kg; % | C | as N1.13 | 1.14/12.0 |
| N1.15 | SpaceCDF empirical f₁ | 90 | Hz | C | as N1.13 | Read from function (dry mass < 20 kg branch) |
| N1.16 | Ratio structure node / parametric total | 2.81 | — | C | 3.20/1.14 | Hand division |
| N1.17 | Like-for-like bottom-up (frame + fasteners + hinges) | 1.65 | kg | C, X | E-08 | 1.20 + 0.35 + 0.10 |
| N1.18 | Structure-node mass with no parametric counterpart | 1.55 | kg | C | 3.20 − 1.65 | Decks 0.80 + harness 0.60 + balance 0.15 = 1.55 |
| N1.19 | `launch_loads("falcon_9")` | (6.0, 2.0) | g | C | SpaceCDF | Read from function; contrast E-02 (10, 17 g) |
| N1.20 | Problem 1: battery 17 g lateral force; per fastener | 100.0; 25.0 | N | C | 0.60 kg (`tcs.yaml` battery 0.5 + 0.1 kg) | 0.60 × 17 × 9.80665 |
| N1.21 | Problem 4: wet mass with imager 1.26 kg (E-14) | 12.56 | kg | C | E-14 | 12.40 + 0.16 |
| N1.22 | Problem 4: CG with imager 1.26 kg | (0.0, −5.1, −0.8) | mm | C | E-10 layout, imager centroid unchanged | Moment check on Z: (12.40 × 0.41 + 0.16 × (−95))/12.56 = −0.80 mm |
| N1.23 | Problem 4: Z use of CDS allowance; margins to 6UXL / 6U | 1.1; 21.5 / 10.3 | % | C | ±70 mm; 16.0, 14.0 kg | Hand: 3.44/16.0 = 0.215 |
| N1.24 | Problem 4: share of unallocated mass consumed by E-14 | 20.8 | % | C | 0.16/0.77 | Hand division |
| N1.25 | Problem 5: SpaceCDF 12U at 24 kg: frame / fasteners / mechanisms / total | 1.20 / 0.72 / 0.08 / 2.00 | kg | C | `estimate_structure_mass(24.0, "nano")` | 0.03 × 24 = 0.72 |
| N1.26 | Problem 8: offset for double torque | 10.0 | mm | C | `prop.yaml` 5.0 mm, 1.65 mN·m | Torque linear in offset |
| N1.27 | Stowed wing stacks on ±X instead of ±Y: CG change | 0 | mm | C | Symmetric pair (S1-DR-01) | Both placements symmetric about the origin in X and Y |

Assumptions used: equal fastener sharing (N1.7) [ASSUMPTION: first pass; Chapter 7 adds overturning and stiffness].

### Number log — Chapter 2 (`analysis/NUMBERS_ch02.md`)

### S1 — Number log, Chapter 2 (Launch and deployer environments)

Script: `analysis/ch02_environments.py` (writes `analysis/out/ch02_environments.json`; console output in
`out/ch02_environments.txt`). Run 2026-12-01.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N2.1 | Axial QS limit force | 1216.0 | N | C, X (E-02) | 12.40 kg; 10 g (SPX-RPUG Table 4-1) | Dimensional; equals ch01 N1.11 |
| N2.2 | Lateral QS limit force | 2067.2 | N | C, X (E-02) | 17 g | Hand 12.4 × 17 × 9.80665 = 2067.2 (script field F_lat_check_hand_N) |
| N2.3 | Design yield loads (×1.65) axial / lateral | 2006 / 3411 | N | C | H6.2 | Product by hand |
| N2.4 | Lateral limit force / clamp force min / max | 1.44 / 0.47 | — | C | EXOPOD-NOVA §4.2.1, 1431–4365 N | Hand division |
| N2.5 | (reserved) | | | | | |
| N2.6 | SpaceX MPE segment slopes n (dB/oct) | 0.4425 (+1.33); 0; 5.1909 (+15.63); 0; −1.9954 (−6.01) | — | C | SPX-RPUG Table 4-6 breakpoints | n = log(W2/W1)/log(f2/f1); dB/oct = 3.0103 n |
| N2.7 | Segment areas | 0.3813; 9.7500; 2.1806; 3.7500; 14.9387 | g² | C | as N2.6 | Flat segments by hand (0.015 × 650; 0.03 × 125); 925–2000 Hz by n = −2 form 14.916 g² (0.155 % apart) |
| N2.8 | Total area; g_rms SpaceX MPE | 31.001; 5.568 | g²; g rms | C | as N2.6 | Numerical log-grid trapezoid (200 001 points) 5.568; published 5.57; equals H3.1 |
| N2.9 | g_rms with linear-coordinate trapezoid (error case) | 5.976 (+7.33 %) | g rms | C | as N2.6 | Overestimate expected on convex log-log segments |
| N2.10 | MPE + 3 dB | 7.874 | g rms | C | √2 × N2.8 | Equals H3.2 |
| N2.11 | GEVS workmanship | 6.789 | g rms | C | GEVS Table 2.4-4 | Published 6.8; D1 6.78; equals H3.3 |
| N2.12 | GEVS Table 2.4-3 qualification / acceptance; ratio | 14.125 / 9.988; 3.01 dB | g rms | C | GEVS Table 2.4-3 | Published 14.1 / 10.0; ratio of ASD = 2 exactly |
| N2.13 | EOSAT-1 protoflight envelope; workmanship governs between | 8.189 (8.19); 59.9–667.3 Hz | g rms; Hz | C, X (E-03) | max(2 × MPE, workmanship) on log grid | Bounds 7.87 < 8.19 < 10.40 (quadrature sum); equals H3.5 |
| N2.14 | ASD dB factors: 3 dB → 1.995; 6 dB → 3.981 on ASD | — | — | C | 10^(dB/10) | Definition |
| N2.15 | Sine crossover, 1.4 g axial, half-stroke 12.5 mm | 5.27 | Hz | C, A | E-04; [ASSUMPTION: 25 mm p-p stroke] | f_c = √(a/d)/2π; inverse-square scaling check |
| N2.16 | Displacement at 5 Hz, 1.4 g: peak / p-p | 13.91 / 27.82 | mm | C | a/(2πf)² | ×(1/400) gives N2.18 |
| N2.17 | Peak velocity at 5 Hz, 1.4 g | 0.437 | m/s | C | a/(2πf) | Dimensional |
| N2.18 | Displacement at 100 Hz, 1.4 g | 0.035 | mm | C | as N2.16 | 13.91/400 = 0.035 |
| N2.19 | Lateral 1.5 g crossover | 5.46 | Hz | C | as N2.15 | Scales as √a: 5.27 × √(1.5/1.4) = 5.46 |
| N2.20 | Problem 3: 1.5 g at 5 Hz p-p displacement; crossover with 25.4 mm stroke | 29.81; 5.42 | mm; Hz | C | | > 25.4 mm stroke |
| N2.21 | Signature survey 0.25 g at 5 Hz, peak displacement | 2.48 | mm | C | E-04 | Well inside a 12.5 mm half-stroke |
| N2.22 | SRS rising-segment slope | 1.5229 (9.17 dB/oct) | — | C, X (E-05) | 30 g at 100 Hz to 1000 g at 1000 Hz | log10(1000/30) = 1.5229 |
| N2.23 | Pseudo-velocity at 100 / 1000 / 10 000 Hz | 0.468 / 1.561 / 0.156 | m/s | C | V = A/(2πf) | Hand: 1000 × 9.80665/(2π × 1000) = 1.561 |
| N2.24 | SRS at 300 Hz (imager mode) | 159.9 | g | C | log-log interpolation | 30 × 3^1.5229 |
| N2.25 | Ratio SRS(300 Hz) / random 3σ (41.2 g, H5.3) | 3.88 | — | C | H5.3 | Hand division |
| N2.26 | Equivalent static force on imager, shock / random | 1724 / 444 | N | C | 1.10 kg | 444 equals H5.4 |
| N2.27 | SDOF relative displacement at 100 Hz, 30 g | 0.745 | mm | C | A/(2πf)² | Dimensional |
| N2.28 | (finding S1-DR-02 inputs: N2.24–N2.26) | | | | | |
| N2.29 | Problem 2: ASD at 2000 Hz; exact; linear; error | 0.00502; 5.443; 5.667; +4.1 % | g²/Hz; g rms | C | −6 dB/oct from 0.02 at 1000 Hz | Flat part alone √(0.02 × 980) = 4.43 g rms < 5.443 |
| N2.30 | Problem 5: p_rms at 139.3 dB | 184.5 | Pa | C | p_ref 20 µPa | 20e-6 × 10^(139.3/20) |
| N2.31 | Problem 7: MPE / +3 dB / envelope; change vs 8.19 | 8.90 / 12.59 / 12.59; +53.7 % | g rms | C | 0.04 g²/Hz flat 20–2000 Hz | √(0.04 × 1980) = 8.90 |
| N2.32 | Problem 8: separation velocity | 0.980 | m/s | C, A | [ASSUMPTION: 7.0 J, 85 % transfer] | √(2 × 0.85 × 7.0/12.40) |

### Number log — Chapter 3 (`analysis/NUMBERS_ch03.md`)

### S1 — Number log, Chapter 3 (Materials and processes)

Script: `analysis/ch03_materials.py` (writes `analysis/out/ch03_materials.json`; console output in
`out/ch03_materials.txt`). Run 2026-12-01.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N3.1 | Typical properties of Table 3.1 (ρ, E, σ_y, σ_u, α, k for 7075-T7351, 7075-T6, 6061-T6, 6082-T6, 5052-H32, Ti-6Al-4V, A286, SS 304, FR-4) | Table 3.1 | — | A | [ASSUMPTION: typical room-temperature values for each alloy and temper, not allowables; A286 σ_u 1103 MPa = 160 ksi grade per NASA-RP-1228; FR-4 E 20 GPa, ν 0.13 per E-06 / H4.3; FR-4 density 1850 kg/m³ assumed. Appendix A to replace with a controlled source] | — |
| N3.2 | E/ρ of the metals | 24.1–26.2 | MJ/kg | C | N3.1 | Aluminium 25.5–26.2, Ti 25.7, steels 24.1–25.3 |
| N3.3 | σ/ρ | Table 3.1 | kN·m/kg | C | N3.1 | e.g. 435e6/2810 = 154.8e3 |
| N3.4 | E^(1/3)/ρ (Pa^(1/3)·m³/kg) | Al 1.48–1.54; Ti 1.09; A286 0.74; SS 0.72; FR-4 1.47 | — | C | N3.1 | Ratio 7075-T7351/SS 304 = 2.05 |
| N3.5 | α/k | Al 0.138–0.180; Ti 1.284; FR-4 46.7 | 10⁻⁶ m/W | C | N3.1 | Hand: 23.4/155 = 0.151 |
| N3.6 | CFRP density / Al 7075 density | 0.57 | — | C, A | 1600/2810 | Hand |
| N3.7 | T7351 yield reduction vs T6 | 13.5 | % | C | 435 vs 503 MPa (typical) | Hand |
| N3.8 | CFRP point in Fig. 3.1 strength | 600 | MPa | A | [ASSUMPTION: quasi-isotropic laminate strength for plotting only] | — |
| N3.9 | Ply properties | E₁ 135, E₂ 10, G₁₂ 5 GPa, ν₁₂ 0.30, ρ 1600 kg/m³ | — | A | [ASSUMPTION: typical T300-class/epoxy UD ply, Vf ≈ 0.6] | — |
| N3.10 | [0/90/0/90]s, 8 × 0.2 mm: D₁₁, D₂₂, D₁₂, D₆₆ | 32.966, 16.859, 1.031, 1.707 | N·m | C | N3.9 | Isotropic limit: all plies FR-4 gives 6.9440 N·m = Eh³/12(1−ν²) |
| N3.11 | Coupling matrix B, largest term | 1.5 × 10⁻¹¹ | N | C | symmetric laminate | Zero by symmetry |
| N3.12 | In-plane E_x = E_y | 72.86 | GPa | C | 1/(h a₁₁) | Rule of mixtures for 50 % 0° and 50 % 90°: ≈ (135+10)/2 = 72.5 GPa |
| N3.13 | FR-4 D | 6.944 | N·m | C | E-06 | Equals H4.4 |
| N3.14 | D₁₁ per areal mass, CFRP / FR-4; ratio | 12.878 / 2.346; 5.49 | N·m per kg/m² | C | areal 2.56 / 2.96 kg/m² | Hand division |
| N3.15 | FR-4 substrate mass per panel; non-substrate mass | 0.2116; 0.3234 | kg | C | 1850 × 1.6e-3 × 0.209 × 0.342; 0.535 − 0.2116 | Hand |
| N3.16 | Panel mass with CFRP substrate | 0.5064 | kg | C | | Hand |
| N3.17 | f₁₁ SSSS, FR-4 | 47.57 | Hz | C | orthotropic formula with isotropic D | Equals H4.5 closed form and FD (47.572 Hz) |
| N3.18 | f₁₁ SSSS, CFRP, 0° along 209 mm | 83.98 | Hz | C | | Short-span stiffness dominates (higher than N3.19) |
| N3.19 | f₁₁ SSSS, CFRP, 0° along 342 mm | 67.25 | Hz | C | D₁₁ ↔ D₂₂ | — |
| N3.20 | Rise still needed from 83.98 to 100 Hz | 19.1 | % | C | E-07 | Hand |
| N3.21 | Trade weights | 0.30 / 0.25 / 0.15 / 0.15 / 0.15 | — | A | [ASSUMPTION: trade weights] | Sensitivity by equal weights (N3.27) |
| N3.22 | Judgement scores (SCC, machinability, cost) | see Table 3.3 | — | A | [ASSUMPTION: engineering judgement; SCC per ECSS-Q-ST-70-36 class] | — |
| N3.23 | Specific-strength scores (linear 1–5 between min and max σ_y/ρ) | 3.83, 5.00, 1.29, 1.00 | — | C | N3.3 | Endpoints 1 and 5 by construction |
| N3.24 | Spread of E/ρ among the four candidates | 1.6 | % | C | 25.5–25.9 MJ/kg | Non-discriminating; all score 3 |
| N3.25 | Weighted totals 7075-T7351 / 7075-T6 / 6061-T6 / 6082-T6 | 3.90 / 3.40 / 3.44 / 3.20 | — | C | N3.21–N3.24 | Hand: 0.3×3.83+0.25×5+0.15×(4+3+3) = 3.90 |
| N3.26 | 7075-T6 gate | fails SCC gate | — | C | ECSS-Q-ST-70-36 | — |
| N3.27 | Equal-weight totals | 3.77 / 3.40 / 3.66 / 3.40 | — | C | | Ranking of first place unchanged |
| N3.28–29 | (reserved) | | | | | |
| N3.30 | Non-metallic inventory | 1.622 | kg | A | [ASSUMPTION: estimated inventory, Worked example 3.2] | Sum of items |
| N3.31 | Fraction of dry mass; FR-4 share of inventory | 13.5; 86 | % | C | | Hand |
| N3.32 | TML bound at 1.0 % | 16.22 | g | C | CDS 2.1.7 | 1622 g × 0.010 |
| N3.33 | CVCM bound at 0.1 % | 1.622 | g | C | CDS 2.1.7 | 1622 g × 0.001 |
| N3.40 | Joint data (M3 A286; 6.0 mm grip; 5.5 mm head bearing; 3.2 mm hole; D_eff = d_w + L_g/2) | — | — | A | [ASSUMPTION: example joint; Chapter 7 replaces] | — |
| N3.41 | Temperatures: assembly 20 °C; −20 °C and +60 °C | — | °C | A | [ASSUMPTION: survival range for the example, S2 to confirm] | — |
| N3.42 | k_b; k_c; A_c | 2.37e8; 5.84e8; 48.70 | N/m; N/m; mm² | C | E_b A_nom/L_g; E_c A_c/L_g | Dimensional |
| N3.43 | Δα; mismatch strain over ±40 K | −6.9e-6; 2.76e-4 | 1/K; — | C | N3.1 | Hand |
| N3.44 | Preload change | ±279.1 | N | C | series springs | Rigid-clamp limit 392 N > 279 N |
| N3.45 | Nominal preload F₀ = T/(K d), 1.0 N·m, K 0.2 | 1667 | N | C, A | [ASSUMPTION: torque and nut factor; RP-1228 cautions on K = 0.2] | Hand |
| N3.46 | Cold loss as fraction of F₀ | 16.7 | % | C | | 279.1/1666.7 |
| N3.47 | Bolt stress at F₀ on 5.03 mm² | 331.3 (40 % of 827) | MPa | C | | Hand |
| N3.48 | Problem 5: Ti vs Al 6061 over 80 K: strain; σ in Al; σ in Ti | 1.20e-3; 82.7; 136.8 | —; MPa; MPa | C | α 23.6, 8.6; E 68.9, 114 GPa | Hand |
| N3.49 | Problem 2: QI [0/45/−45/90]s, 0.125 mm plies: A₁₁, A₁₂, A₆₆; E_x; ν | 57.99, 18.01, 19.99 MN/m; 52.40 GPa; 0.311 | — | C | N3.9 | Isotropy check A₆₆ = (A₁₁ − A₁₂)/2 = 19.99 |
| N3.50 | Problem 2: D₁₁, D₂₂, D₁₂, D₆₆, D₁₆ | 8.017, 2.118, 1.267, 1.432, 0.492 | N·m | C | | Stacking-order dependence |
| N3.51 | E_x of [±θ]s at θ = 30° | 47.8 | GPa | C | Fig. 3.2 data | Between 0° (135) and 90° (10) limits |

### Number log — Chapter 4 (`analysis/NUMBERS_ch04.md`)

### S1 — Number log, Chapter 4 (Factors of safety, margins and the verification logic)

Script: `analysis/ch04_factor_chain.py` (writes `analysis/out/ch04_factor_chain.json`; console output in
`out/ch04_factor_chain.txt`). Run 2026-12-01.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N4.1 | ECSS Phase B multipliers DLL / DYL / DUL on LL | 1.500 / 1.650 / 1.875 | — | C | KQ 1.25, KP 1.0, KM 1.2, FOSY 1.1, FOSU 1.25 (ECSS-E-ST-32-10 Tables 4-1 to 4-3) | Equal NUMBERS H6.1–H6.2 |
| N4.2 | After correlation (KM 1.0) | 1.250 / 1.375 / 1.5625 | — | C | | Equal H6.3 |
| N4.3 | Analysis-only (KM 1.2; FOSY 1.25, FOSU 2.0) | 1.500 / 1.875 / 3.000 | — | C | | Equal H6.4 |
| N4.4 | Imager LL (10 g axial) | 107.9 | N | C | ch01 N1.6 | — |
| N4.5 | Imager DLL / DYL / DUL, Phase B | 161.8 / 178.0 / 202.3 | N | C | N4.1 × N4.4 | DYL and DUL equal ch01 N1.9, N1.10 |
| N4.6 | Imager DUL analysis-only | 323.6 | N | C | 3.0 × 107.9 | — |
| N4.7 | Imager qualification test load KQ × LL | 134.8 | N | C | | Ordering LL < test < DLL < DYL < DUL |
| N4.8 | KQ compounded over three levels (Problem 2) | 1.953 | — | C | 1.25³ | — |
| N4.9 | Per 100 N LL: ECSS B yield/ult/test | 165.0 / 187.5 / 125.0 | N | C | | — |
| N4.10 | ECSS correlated yield/ult | 137.5 / 156.25 | N | C | | — |
| N4.11 | GEVS protoflight yield/ult/test | 125.0 / 140.0 / 125.0 | N | C | GEVS Tables 2.2-2, 2.2-3 | Equal H6.5 |
| N4.12 | NASA-STD-5001B yield/ult/test | 125.0 / 140.0 / 120.0 | N | C | NASA-STD-5001B Table 1 | Equal H6.6 |
| N4.13 | Ratio ECSS B / GEVS at yield, ultimate | 1.32, 1.34 | — | C | | 1.25 × 1.2 × 1.1/1.25 = 1.32 |
| N4.14 | Ratio ECSS correlated / GEVS at yield, ultimate; ECSS test/DYL at Phase B | 1.10, 1.12; 0.76 | — | C | | 125/165 = 0.758 |
| N4.15 | Rail-end force; per end; bearing stress | 1216.0; 304.0; 7.20 | N; N; MPa | C | 12.40 kg, 10 g, 6.5 × 6.5 mm | Equal H6.7 |
| N4.16 | Typical 7075-T7351 σ_y, σ_u | 435, 505 | MPa | A | [ASSUMPTION: typical, E-09 temper; not allowables] | — |
| N4.17 | MoS_y, MoS_u Phase B | 35.6, 36.4 | — | C | N4.1, N4.15, N4.16 | With T6 typical 503 MPa: 41.4 (H6.7 reports 41) |
| N4.18 | MoS correlated | 43.0, 43.9 | — | C | | — |
| N4.19 | MoS analysis-only | 31.2, 22.4 | — | C | | — |
| N4.20 | Limit bearing stress at MoS_y = 0 (Phase B); ratio to actual | 263.6; 36.6 | MPa; — | C | 435/1.65 | Hand |
| N4.21 | GEVS margins on the same rail end | 47.4, 49.1 | — | C | 1.25 / 1.4 | — |
| N4.22 | Frequency margin of the stowed panel vs 40 Hz / 100 Hz; required prediction with u = 0.10 | +19 % / −52 %; 44.4 Hz | — | C | H4.5, E-07 | 40/0.9 = 44.4 |
| N4.23 | CBE sum of nodes | 11.23 | kg | C | `tcs.yaml` | Equals H1.5 |
| N4.24 | Maturity classification | 20 % structure; 10 % body panels, propulsion; 5 % others | — | A | [ASSUMPTION: classification under D1 Table 8.4] | — |
| N4.25 | MEV sum; equipment margin | 12.404; 1.174 | kg | C | | Hand addition of Table 4.4 |
| N4.26 | System margin 5 % (CDR) | 0.620 | kg | C | D1 Table 8.4 | 0.05 × 12.404 |
| N4.27 | Predicted dry / wet mass with margins | 13.024 / 13.424 | kg | C | | 12.404 × 1.05; + 0.400 |
| N4.28 | Margins required above CBE; unallocated share | 1.794; 42.9 % | kg; % | C | | 0.77/1.794 |
| N4.29 | Predicted dry minus configured dry | 1.024 | kg | C | | 13.024 − 12.0 |
| N4.30 | Margin to 6UXL / 6U with margins | 16.1 / 4.1 | % | C | 16.0 / 14.0 kg | (16 − 13.424)/16 |
| N4.31 | E-14 case: predicted wet; margin to 6UXL | 13.600; 15.0 % | kg; % | C | imager 1.26 kg, 5 % maturity | — |
| N4.32 | Structure node maturity margin | 0.640 | kg | C | 0.20 × 3.20 | — |
| N4.33 | Dry allocation in 6UXL | 15.6 | kg | C | 16.0 − 0.400 | — |
| N4.34 | Problem 1: DLL; DYL/DUL test; DYL/DUL analysis-only | 600; 792/900; 900/1440 | N | C | 400 N, KLD 1.2 | Hand |
| N4.35 | Problem 3: ECSS AO 1.875/3.0; GEVS AO 2.0/2.6 | — | — | C | | — |
| N4.36 | Problem 4: required P_cr (on limit / with Phase B DLL) | 1.923 / 2.885 | kN | C | γ = 0.65, FOSU 1.25 | 1.25/0.65; 1.875/0.65 |
| N4.37 | Interaction examples: linear (0.35, 0.40) / quadratic (0.5, 0.6) | 0.33 / 0.28 | — | C | | Hand |

### Number log — Chapter 5 (`analysis/NUMBERS_ch05.md`)

### S1 Chapter 5 — Number log (beams, columns and frames)

Run: `python3 books/S1-spacecraft-structures/analysis/ch05_beams.py` (writes `analysis/out/ch05_beams.json`). Shared inputs
in `analysis/ch05_common.py`. Date run: 2026-12-01. Labels as `NUMBERS.md`: C calculated, A assumed, X extension.

Common inputs: wet mass 12.40 kg (`prop.yaml`, H1.1); bus 0.100 × 0.226 × 0.366 m (`geometry.yaml`); E-10 layout; limit
loads 10 g axial / 17 g lateral (E-02); Phase B multipliers 1.65 / 1.875 (H6.2). [ASSUMPTION: typical material values,
not allowables] 7075-T7351 E 72.0 GPa, ν 0.33, σy 435 MPa, σu 505 MPa, ρ 2810 kg/m³; 6061-T6 E 68.9 GPa, σy 276 MPa,
σu 310 MPa. Frame S1-X5-01 (EXTENSIONS_ch05): rail angle 8.5 × 8.5 × 2.0 mm, walls 1.0 mm at 40 % shear effectiveness,
ribs at 122 mm.

| # | Quantity | Value | Unit | Label | Script block / inputs | Independent check |
|---|---|---|---|---|---|---|
| N5.1 | Corner rail: area, centroid from heel, I about parallel axes, I_min, I_max, r_min, J | 30.0; 2.84; 184.5; 82.7; 286.3; 1.66; 40.0 | mm², mm, mm⁴, mm⁴, mm⁴, mm, mm⁴ | C, X | 5A `angle_props` | Hand: A = 2·8.5·2 − 4 = 30; I_max + I_min = I_u + I_v (369.0 = 369.0) |
| N5.2 | Channel 20 × 10 × 1.5 shear-centre offset; mid-line I | 3.47; 3166 | mm; mm⁴ | C | 5A | Second formula e = b²h²t/(4I) gives 3.47 mm (identical) |
| N5.3 | Tube 8 × 1: A, I, r; J closed (exact / thin); J slit; ratio | 22.0; 137.4; 2.50; 274.9 / 269.4; 7.33; 37.5 | mm², mm⁴, mm, mm⁴ | C | 5A | Ratio = 3(r_m/t)² = 3·3.5² = 36.75 with thin J; 37.5 with exact J |
| N5.4 | Box, load along X: I, d, EI, GA | 2.676 × 10⁵; 47.16; 19 268; 2.04 × 10⁶ | mm⁴, mm, N·m², N | C, X | 5A `box_props` | Parallel-axis by hand: 4(184.5 + 30·47.16²) = 2.676 × 10⁵ |
| N5.5 | Box, load along Y: I, d, EI, GA | 1.457 × 10⁶; 110.16; 104 898; 4.77 × 10⁶ | mm⁴, mm, N·m², N | C, X | same | same |
| N5.6 | WE 5.2 lateral limit load; line load; M (SS); M (fixed ends); V | 2067; 5648; 94.6; 63.1; 1034 | N, N/m, N·m, N·m, N | C | 5B | 12.40·17·9.80665 = 2067 N; wL²/8 by hand |
| N5.7 | WE 5.2 X: rail stress; web shear flow; web τ (eff.); MoS_y rail; MoS_u rail; MoS_y web | 16.7; 5.48; 13.7; 14.8; 15.2; 10.1 | MPa, N/mm, MPa, —, —, — | C | 5B | Dimensional; σ = Md/I by hand 94.6e3·47.16/2.676e5 = 16.7 MPa |
| N5.8 | WE 5.2 Y: rail stress; MoS_u | 7.15; 36.7 | MPa; — | C | 5B | σ_Y = σ_X·(d_y/I_x)/(d_x/I_y) = 16.67·(110.16/1.457e6)/(47.16/2.676e5) = 7.15 MPa |
| N5.8a | P5.7 rail wall for MoS_u = 0 (X) | 0.108 | mm | C | 5B bisection | Limit: MoS falls monotonically with t; t = 2 mm recovers N5.7 |
| N5.9 | WE 5.3 axial limit load; per rail; axial stress; required at ultimate | 1216; 304; 10.1; 570 | N, N, MPa, N | C | 5C | 12.40·10·9.80665 = 1216 |
| N5.10 | Johnson–Euler transition slenderness, 7075-T7351 | 57.2 | — | C | 5C | √(2π²E/σy) by hand |
| N5.11 | Braced rail (L_e 122 mm): slenderness; σ_Euler; σ_Johnson; P_cr; MoS | 73.5; 131.7; 75.8; 3951; +5.93 | —, MPa, MPa, N, — | C | 5C | Euler applies (73.5 > 57.2) |
| N5.12 | Unbraced rail (L_e 366 mm): slenderness; σ_cr; P_cr; MoS | 220.4; 14.6; 439; −0.23 | —, MPa, N, — | C | 5C | σ scales with (122/366)² = 1/9: 131.7/9 = 14.6 MPa |
| N5.13 | Rail flange b/t; local buckling stress (k = 0.43) | 3.75; 2032 | —; MPa | C | 5C | Above yield: crippling capped at σy (no local buckling) |
| N5.14 | Formed 0.8 mm angle: b/t; local buckling stress | 10.1; 279 | —; MPa | C | 5C `WE5.2_sheet` | Scales with (t/b)²: 2032·(3.75/10.125)² = 279 |
| N5.15 | MoS yield of the axial stress alone | 25.0 | — | C | 5C | 435/(1.65·10.1) − 1 |
| N5.16 | WE 5.4 X: f bending fixed / pinned (closed form) | 633.9 / 279.6 | Hz | C | 5D | FE with GA × 10⁶ gives 633.92 Hz |
| N5.17 | WE 5.4 X: f shear beam (closed form) | 335.4 | Hz | C | 5D | FE with EI × 10⁶ gives 335.41 Hz |
| N5.18 | WE 5.4 X: combined (Dunkerley) fixed / pinned | 296.5 / 214.8 | Hz | C | 5D | FE uniform mass 297.1 / 214.8 Hz |
| N5.19 | WE 5.4 X: Timoshenko FE, uniform mass, fixed / pinned; Rayleigh | 297.1 / 214.8; 299.3 / 215.5 | Hz | C | 5D | Rayleigh ≥ eigenvalue (upper bound) |
| N5.20 | WE 5.4 X: FE with E-10 layout, fixed / pinned | 290.5 / 209.8 | Hz | C | 5D | Rayleigh 291.5 / 210.1 Hz; mesh 6/12/24/61/122 el: 289.4/290.6/290.7/290.5/290.5 Hz |
| N5.21 | WE 5.4 X: margin of pinned layout value on 100 Hz goal | 110 | % | C | 5D | 209.8/100 − 1 |
| N5.22 | WE 5.4 Y: bending fixed / pinned; shear; combined fixed / pinned | 1479.1 / 652.5; 512.6; 484.4 / 403.1 | Hz | C | 5D | FE uniform 485.0 / 403.1 |
| N5.23 | WE 5.4 Y: FE E-10 layout fixed / pinned; Rayleigh | 472.5 / 392.9; 473.9 / 393.7 | Hz | C | 5D | Rayleigh upper bound |
| N5.24 | Box torsion: enclosed area; J (Bredt); GJ; Izz (stowed box); f torsion fixed | 0.02078; 1.098 × 10⁶; 29 717; 0.0631; 567 | m², mm⁴, N·m², kg·m², Hz | C, X | 5D | Izz = 12.40(0.1² + 0.226²)/12 by hand |
| N5.25 | Same box without a closed cell: J; f | 173.4; 7.1 | mm⁴; Hz | C | 5D | f ratio = √(J ratio) = √(1.098e6/173.4) = 79.6; 567/79.6 = 7.1 |
| N5.30 | Layout vs uniform frequency drop (X fixed) | 2.2 | % | C | 5D | 290.5/297.1 |
| N5.31 | WE 5.1 inputs | strut 8 × 1 mm 6061, L 30 mm, square 70 mm, CG 50 mm above tops; module 1.55 kg | — | A, X | 5E | S1-X5-02 |
| N5.32 | WE 5.1 lateral load per plane | 129.2 | N | C | 5E | 1.55·17·9.80665/2 |
| N5.33 | Sway stiffness per plane: DS (load at plate) / hand 2·12EI/L³ / DS (load at CG, at plate) | 8.29 / 8.42 / 7.90 × 10⁶ | N/m | C | 5E `frame2d` | Limit case: rigid top, axial strain only difference (1.5 %) |
| N5.34 | Worst strut: N; V; M | 119.4; 64.6; 0.990 | N, N, N·m | C | 5E | Shear = half the plane load (64.6 = 129.2/2) |
| N5.35 | Strut stresses: bending; axial; total; MoS_y; MoS_u | 28.8; 5.43; 34.2; 3.88; 3.83 | MPa, MPa, MPa, —, — | C | 5E | σ_b = Mc/I = 0.990·4/137.4 = 28.8 MPa |
| N5.36 | Module lateral stiffness at CG (both planes); f; hand (no tilt) | 1.309 × 10⁷; 462.5; 524.5 | N/m, Hz, Hz | C | 5E | Hand overestimates by 13 % (tilt neglected) |
| N5.37 | Axial load per strut (10 g) | 38.0 | N | C | 5E | 1.55·10·9.80665/4 |
| N5.40 | P5.3: slenderness; 6061 transition; σ_Euler; P_cr | 120; 70.2; 47.2; 1038 | —, —, MPa, N | C | 5F | Euler regime |
| N5.41 | P5.4 truss bar forces (stiffness / statics); apex displacement | +100.0, −141.4 / same; 0.0143, −0.0547 | N; mm | C | 5F | Two routes identical |
| N5.42 | P5.6 SP-8007: φ; γ; design σ/E | 0.884; 0.471; 1.43 × 10⁻³ | — | C | 5F | Formula from NASA-SP-8007 |
| N5.43 | P5.8 struts 45 mm: hand; DS at CG | 285.5; 265.3 | Hz | C | 5F | Hand: 524.5·(30/45)^1.5 = 285.5 |

### Number log — Chapter 6 (`analysis/NUMBERS_ch06.md`)

### S1 Chapter 6 — Number log (plates, panels and sandwich structures)

Run: `python3 books/S1-spacecraft-structures/analysis/ch06_plates.py` (writes `analysis/out/ch06_plates.json`; about 12 s).
Date run: 2026-12-01. Shared inputs in `ch05_common.py`. Labels as `NUMBERS.md`.

| # | Quantity | Value | Unit | Label | Script block / inputs | Independent check |
|---|---|---|---|---|---|---|
| N6.1 | Wing panel: size; mass; D; ρh | 0.209 × 0.342; 0.535; 6.94; 7.48 | m, kg, N·m, kg/m² | C, A | 6A; `geometry.yaml`, `tcs.yaml`, E-06 FR-4 1.6 mm, 20 GPa, 0.13 | Same as NUMBERS H4.1–H4.4 |
| N6.2 | SSSS f11 closed form | 47.57 | Hz | C | 6A | FD 47.50 / 47.55 / 47.57 Hz (20/40/80), Richardson 47.572; Ritz 47.5726245 (same as closed form to 10 figures); reproduces H4.5 |
| N6.3 | Margin to 40 Hz | 19 | % | C | 6A | H4.6 |
| N6.4 | Ritz free-free: first six frequencies | 0, 0, 0, 29.10, 31.71, 70.45 | Hz | C | 6B | Three rigid-body modes at zero: correct count |
| N6.5 | SSSS + centre point: Ritz; FD 21/41/81; Richardson | 86.38; 85.64 / 86.33 / 86.37; 86.38 | Hz | C | 6B | Two independent methods agree to 0.001 % |
| N6.6 | Ritz convergence, 6-point panel, degree 8/10/12/14/16 | 39.28 / 39.17 / 39.05 / 39.02 / 38.99 | Hz | C | 6B | Monotone from above (Ritz upper bound); degree 14 within 0.1 % of 16 |
| N6.12 | Hold-down inset | 10 | mm | A | 6C | — |
| N6.13 | 4 corners: f1, f2, f3 | 13.98, 36.93, 46.24 | Hz | C | 6C | Mode 2 of the 4-corner case has zero displacement at the centre, so it reappears unchanged as mode 1 of the 4 + centre case (36.93 Hz): symmetry check |
| N6.14 | 4 + centre | 36.93, 46.24, 55.48 | Hz | C | 6C | — |
| N6.15 | 6 (2 × 3) | 39.02, 46.24, 85.67 | Hz | C | 6C | — |
| N6.16 | 7 (2 × 3 + centre) | 46.24, 58.91, 85.67 | Hz | C | 6C | 46.24 Hz mode has node lines on both centrelines: unaffected by supports on them |
| N6.17 | 8 (2 × 4) | 41.59, 54.42, 86.49 | Hz | C | 6C | — |
| N6.18 | 9 (3 × 3) | 57.67, 86.55, 87.89 | Hz | C | 6C | — |
| N6.19 | 12 (3 × 4) | 127.97, 151.40, 152.10 | Hz | C | 6C | Only pattern ≥ 100 Hz |
| N6.20 | Hinge edge + 2 / + 3 / + 3 + centre: f1 | 21.24 / 36.87 / 46.96 | Hz | C | 6C | Bounded above by SSSS 47.57 Hz |
| N6.21 | D for 100 Hz at 7.48 kg/m²: 4 corners / 2 × 3 / 3 × 3 | 355.5 / 45.6 / 20.9 | N·m | C | 6C | f ∝ √D at fixed ρh |
| N6.22 | FR-4 thickness for 100 Hz on 4 corners | 5.94 | mm | C | 6C | D ∝ h³ |
| N6.23 | Honeycomb substrate 0.3/5/0.3 mm 6061/5052: D; f on 4 / 6 / 9 points (ρh held 7.48) | 325.8; 95.7 / 267.3 / 395.0 | N·m; Hz | C, A | 6C | Scaling √(325.8/6.94) = 6.85 × FR-4 values |
| N6.24 | Substrate areal density: FR-4 1.6 mm / honeycomb 0.3/5/0.3 incl. 2 × 0.15 adhesive | 2.96 / 2.17 | kg/m² | C, A | 6C | Hand |
| N6.27 | Deck inputs: clear span 210 × 92 mm SS; patches 8 × 8 mm on 70 mm square; 3σ load 444 N (H5.4) | — | — | A, X | 6D | S1-X6-01 |
| N6.28 | Design ultimate per patch | 208.3 | N | C | 6D | 1.875·444.3/4 (rerun 2026-12-03, GEVS plateau fix) |
| N6.30 | Plain 3 mm: mass; translation k; f translation; rocking about body Y / X; σ_u; MoS_u; MoS_y | 0.156; 1.253 × 10⁷; 487.6; 290.1 / 229.1; 36.1; +7.58; +7.68 | kg, N/m, Hz, Hz, MPa | C | 6D Navier 151 × 151 | σ = 6M/t² |
| N6.33 | Ribbed 1.5 + 6.5: mass; f translation; rocking Y / X; σ_u; MoS_u | 0.112; 648.3; 384.0 / 265.8; 70.8; +3.38 | kg, Hz, Hz, MPa | C | 6D | — |
| N6.36 | Ribbed 1.5 + 10.5: mass; D11; k; f translation; rocking Y / X; σ_u; MoS_u | 0.133; 1316; 6.94 × 10⁷; 1164.0; 697.6 / 479.3; 31.9; +8.72 | kg, N·m, N/m, Hz, Hz, MPa | C, X | 6D | Deflection at foot 14 nm/N of imager load |
| N6.40 | Sandwich 0.5/8/0.5: mass; D; f translation; rocking Y / X | 0.066; 1397; 556.4; 202.1 / 194.8 | kg, N·m, Hz | C, A | 6D with shear term S = G_c d²/t_c | Limit: S → ∞ would recover the bending-only plate |
| N6.41 | Sandwich: face σ_u; MoS; core τ_u; MoS; wrinkling σ; MoS; intracell σ; MoS | 12.8; +23.3; 0.210; +3.29; 919; +71; 3775; +295 | MPa, — | C, A | 6D; core G_c 0.15 GPa, τ 0.90 MPa, E_c 0.60 GPa, cell 3.2 mm | Formulas in §6.3.1 |
| N6.42 | Insert load at ultimate (K_LD 1.2); assumed allowable; MoS | 249.9; 1000; +3.00 | N, N, — | C, A | 6D | 2.25·444.3/4 |
| N6.45 | Bracket frequency needed for 300 Hz with the 12 mm ribbed deck | 384.7 | Hz | C | 6D Dunkerley | 1/300² − 1/479.3² |
| N6.46 | Translation / rocking frequency ratios | 2.13, 2.44, 2.43, 2.86 | — | C | 6D | — |
| N6.50 | OBC board: 90.17 × 95.89 × 1.6 mm, 0.100 kg, ρh 11.57, D 6.94, pinned at the PC/104 holes (5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805) mm (rerun 2026-12-15; was a symmetric 5 mm inset) | — | — | A, X | 6E | S1-X6-02; hole pairs 80.01 and 73.66 mm apart |
| N6.51 | 4 standoffs: f1; Γ at centre; m_eff fraction; ASD at f1 | 139.8; 1.398; 0.823; 0.0400 | Hz, —, —, g²/Hz | C | 6E | ASD on envelope plateau (0.04); symmetric 5 mm inset gave 134.1 Hz |
| N6.52 | 4 standoffs: Miles; 3σ accel; 3σ deflection; 3σ strain | 9.37; 39.3; 0.499; 2.98 × 10⁻⁴ | g rms, g, mm, — | C | 6E | z = a/ω²: 39.3·9.807/(2π·139.8)² = 0.50 mm |
| N6.53 | 4 + centre (project-designed board only): f1; dominant mode f; m_eff fraction; 3σ accel; deflection; strain | 292.8; 431.6; 0.777; 101.6; 0.136; 2.30 × 10⁻⁴ | Hz, Hz, —, g, mm, — | C | 6E | Modes at 292.8, 301.6, 330.3 Hz carry 0.0, 0.5, 5.4 % of the mass; response point at the middle of the connector-end edge |
| N6.60 | P6.1 SSSS 200 × 300 × 2 6061 closed form; CCCC FD 20/40/80; Richardson; ratio | 175.3; 329.0 / 331.2 / 331.8; 332.0; 1.89 | Hz | C | 6F | Ghost-node clamped operator converges O(h²) |
| N6.61 | P6.2 modal mass at centre; Rayleigh; Ritz with point mass | 0.134; 30.1; 29.1 | kg, Hz, Hz | C | 6F | Rayleigh ≥ Ritz (3 % high) |
| N6.62 | P6.3 face thickness required (factor 2.25, M 50 N·m/m, d 8.5 mm) | 0.043 | mm | C | 6F | Hand |
| N6.63 | P6.7 intracell 0.3 mm face, 6.4 mm / 9.5 mm cell | 340 / 154 | MPa | C | 6F | ∝ (t/s)² |

### Number log — Chapter 7 (`analysis/NUMBERS_ch07.md`)

### S1 Chapter 7 — Number log (joints)

Run: `python3 books/S1-spacecraft-structures/analysis/ch07_joints.py` (needs `out/ch06_plates.json`; writes
`analysis/out/ch07_joints.json`). Date run: 2026-12-01. Labels as `NUMBERS.md`.

Inputs [ASSUMPTION unless stated]: A286 strength class 1100 MPa, typical yield 880 MPa, E 201 GPa, α 16.5 × 10⁻⁶/K;
6061-T6 E 68.9 GPa, σu 310 MPa, α 23.6 × 10⁻⁶/K; Ti washer α 8.6 × 10⁻⁶/K. Preload variation Γ = 35 % and relaxation 5 %
(NASA-STD-5020B Tables 3 and 1); friction 0.10 for coated faying surfaces (NASA-STD-5020B §4.4.6). Factors: gapping/sliding
1.5 × 1.1 × 1.2 = 1.98 (ECSS-E-ST-32-10 Table 4-4 "other" cell, to confirm; KLD clause 4.1.5.2); ultimate 1.5 × 1.25 × 1.2
= 2.25. Joint S1-X7-01: M3, 1.2 N·m, K 0.20, grip 4.5 mm, D_w 5.5 mm, hole 3.4 mm, cone 30°, n 0.5, 70 mm square, CG 88 mm.

| # | Quantity | Value | Unit | Label | Script block | Independent check |
|---|---|---|---|---|---|---|
| N7.1 | M3 × 0.5: d2; d3; A_s; A_minor | 2.675; 2.387; 5.03; 4.47 | mm, mm, mm², mm² | C | 7A | Published ISO stress area for M3 is 5.03 mm² (matches the formula) |
| N7.2 | M2.5 × 0.45: A_s | 3.39 | mm² | C | 7A | Same formula |
| N7.3 | Nominal torque split at 2000 N: thread torque; fraction; helix term; fraction | 0.623; 52 %; 0.159; 13 % | N·m, —, N·m, — | C | 7D | Helix term = P·p/2π by hand |
| N7.4 | Preload nominal; max initial; min (separation) after relaxation; min (slip, Γ/√4) after relaxation | 2000; 2700; 1235; 1567.5 | N | C | 7B | 1.2/(0.2·0.003); 1.35·2000; 0.65·2000·0.95; 0.825·2000·0.95 |
| N7.5 | Thermal ΔP at −20 / +60 °C (assembly +20 °C) | −131.0 / +131.0 | N | C | 7E | δ = 6.31e-6·40·4.5 mm = 1.14 µm; × 115.3 kN/mm = 131 N |
| N7.6 | Working P_min sep; P_min slip; P_max | 1104; 1436.5; 2831 | N | C | 7B, 7E | Sums of N7.4 and N7.5 |
| N7.7 | L_eff; k_b; k_c; φ; nφ; k_c/k_b | 6.9; 146.6; 540.9; 0.213; 0.107; 3.69 | mm, kN/mm, kN/mm, —, —, — | C | 7C | φ = 1/(1 + 3.69) = 0.213 |
| N7.8 | 3σ interface load (H5.4) | 444 | N | C | 7D | NUMBERS H5.4 |
| N7.9 | Loads per bolt: axial T; lateral T; lateral V; moment | 111.0; 279.1; 111.0; 39.1 | N, N, N, N·m | C | 7D | 444·0.088/(2·0.070) = 279.1 |
| N7.10 | Bolt capacities: P_u; P_y; V_u (0.6 σu A_minor) | 5534; 4427; 2952 | N | C, A | 7D | A_s·1100 MPa |
| N7.11 | Axial case: MoS sep; bolt load at ult; MoS_u; MoS_y; interaction | +4.62; 2858; +0.94; +0.55; +0.94 | —, N | C | 7D | Not separated at ultimate (checked in script) |
| N7.12 | Lateral case: MoS sep; MoS slip (μ 0.10); bolt load at ult; MoS_u; MoS_y; R_t; R_s; interaction | +1.24; −0.57; 2898; +0.91; +0.53; 0.524; 0.085; +0.89 | — | C | 7D | Slip by hand: 0.1(1436.5 − 0.893·1.98·279.1) = 94.3 N vs 1.98·111.0 = 219.8 N |
| N7.13 | External tension that separates at P_min (limit) | 1236 | N | C | 7D | 1104/(1 − 0.107) |
| N7.14 | Bolt share of ultimate external tension (lateral) | 66.9 | N | C | 7D | 0.107·2.25·279.1 |
| N7.15 | Slip MoS with μ 0.20 | −0.14 | — | C | 7D | Same formula |
| N7.16 | Tightening at 2831 N: thread torque; σ; τ; von Mises; fraction of yield | 0.881; 563; 277; 739; 0.84 | N·m, MPa, MPa, MPa, — | C | 7D | — |
| N7.17 | Thread strip, L_e 4.5 mm: parent area; strip load; insert area; strip load; ratios to P_u | 37.1; 6902; 45.2; 8398; 1.25 / 1.52 | mm², N, mm², N, — | C, A | 7D (insert OD 3.65 mm; τ_u 0.6σu) | Geometric fraction 0.5 + (d − d2)/(√3 p) = 0.875 |
| N7.18 | Bearing in 4 mm foot at ultimate shear | 20.8 | MPa | C | 7D | 2.25·111/(3·4) |
| N7.19 | Dowel pins 2 × Ø3: total ult shear; per pin; τ; bearing in foot | 999; 500; 70.7; 41.6 | N, N, MPa, MPa | C, X | 7D | 2.25·444 = 999 |
| N7.20 | P7.4 three bolts: T; V; MoS sep; MoS slip | 526; 148; +0.19; −0.83 | N, N, — | C | 7D | Heel-line lever 1.5 r, r = 49.5 mm |
| N7.21 | WE 7.2 stack α; series stiffness; ΔP (A286 washer); ΔP (Ti washer) | 22.81 × 10⁻⁶; 115.3; ±131.0; ±112.8 | 1/K, kN/mm, N, N | C | 7E | Ti washer lowers mean α to 21.93e-6 |
| N7.25 | WE 7.3 M2.5, 0.5 N·m: P_nom; P_max; P_min sep; P_min slip | 1000; 1350; 617.5; 783.75 | N | C, A | 7F | Same rules as N7.4 |
| N7.26 | WE 7.3 wing 17 g load; shear/bolt; tension/bolt; MoS slip μ 0.10 / 0.20; MoS shear ult; MoS sep; V_u; bearing | 178.4; 44.6; 22.3; −0.11 / +0.78; +18.6; +13.0; 1967; 20.1 | N, N, N, —, —, —, N, MPa | C, A | 7F | 1.07·17·9.80665 = 178.4 |
| N7.30 | WE 7.4 board 3σ accel (WE 6.1); F on 2 g part; unstaked lead σ; bond τ; peel σ; MoS bond; cycles per axis | 39.3; 0.771; 164; 0.024; 0.036; +60; 8391 | g, N, MPa, MPa, MPa, —, — | C, A | 7G | Lead: M = 0.385·9 mm; σ = Mc/I, I = π·0.6⁴/64; rerun 2026-12-15 with the board of N6.50 |
| N7.40 | P7.1 preload range 1.0 N·m, K 0.15–0.25; ratio | 1333–2222; 1.67 | N | C | 7H | Hand |
| N7.41 | P7.2 separation load / preload (φ 0.2, n 0.5) | 1.11 | — | C | 7H | 1/(1 − 0.1) |
| N7.42 | P7.8 torque for 65 % yield; nominal P; P_max | 1.73; 2878; 3885 | N·m, N, N | C | 7H | 0.2·0.003·2878 |

### Number log — Chapter 8 (`analysis/NUMBERS_ch08.md`)

### S1 Chapter 8 — Number log (structural dynamics)

Run: `python3 books/S1-spacecraft-structures/analysis/ch08_dynamics.py` (needs `out/ch05_beams.json` and
`out/ch06_plates.json`; writes `analysis/out/ch08_dynamics.json`). Date run: 2026-12-01. Labels as `NUMBERS.md`.

| # | Quantity | Value | Unit | Label | Script block | Independent check |
|---|---|---|---|---|---|---|
| N8.1 | Transmissibility peak, Q = 5 / 10 / 25; at r | 5.12 / 10.06 / 25.02; 0.9903 / 0.9975 / 0.9996 | — | C | 8A | Numerical peak location equals closed form √(√(1+8ζ²) − 1)/(2ζ) to 7 figures |
| N8.2 | Transmissibility at r = 1, Q = 5 / 10 / 25 | 5.10 / 10.05 / 25.02 | — | C | 8A | √(1 + 4ζ²)/(2ζ) |
| N8.3 | Transmissibility magnitude at r = 2 (Q 10 / 25); at r = 0.8 and 1.2 (Q 10); damped-frequency shift ζ 0.05 | 0.34 / 0.33; 2.72 and 2.21; 0.13 % | — | C | 8A_extra | Formula |
| N8.4 | Inputs: box EI, GA from N5.4–N5.5; 6 elements; wing local f 127.97 Hz (N6.19); imager 300 Hz (E-13); prop module 462.5 Hz (N5.36) | — | — | C, X | 8B | — |
| N8.5 | X model: DOF free / condensed; free mass; support mass; Σ m_eff | 14 / 9; 11.265; 1.135; 11.265 | —, kg | C | 8B | Σ m_eff = free mass (identity); free + support = 12.40 kg |
| N8.6 | X mode 1: f; m_eff; % | 122.5; 3.157; 25.5 | Hz, kg, % | C | 8B | Rayleigh 140.1 ≥ f ≥ Dunkerley 79.7 |
| N8.7 | X mode 2 (wings antiphase): f; m_eff | 128.0; 0.000 | Hz, kg | C | 8B | Equals the wings' local frequency; zero participation by symmetry |
| N8.8 | X mode 3: f; m_eff; % | 268.8; 4.702; 37.9 | Hz, kg, % | C | 8B | — |
| N8.9 | X mode 4: f; m_eff; % | 327.3; 1.887; 15.2 | Hz, kg, % | C | 8B | — |
| N8.10 | X mode 5: f; m_eff; % | 567.4; 0.949; 7.6 | Hz, kg, % | C | 8B | — |
| N8.11 | X cumulative m_eff after modes 1–5 | 10.695 | kg | C | 8B | — |
| N8.12 | Y model: DOF free / condensed; free mass; support mass | 12 / 7; 10.908; 1.492 | —, kg | C | 8B | Σ m_eff = 10.908 |
| N8.13 | Y modes 1–3: f; m_eff | 290.8, 391.6, 649.2; 2.379, 4.411, 3.501 | Hz; kg | C | 8B | Rayleigh 348.2 ≥ f1 ≥ Dunkerley 210.4 |
| N8.14 | X mode 1 box amplitude relative to wings | 0.08 | — | C | 8B | — |
| N8.15 | Modal stiffness mode 1 X; bare box (12.40 kg at 290.5 Hz) | 1.87 × 10⁶; 4.13 × 10⁷ | N/m | C | 8B | m ω² |
| N8.20 | WE 8.2 Dunkerley single-mass frequencies X: wing (each); imager; prop; beam nodes | 125.5; 283.6; 363.4; 612–829 | Hz | C | 8B | f_j = 1/(2π√(F_jj m_j)) |
| N8.21 | WE 8.2 X: Dunkerley; Rayleigh; deviations from eigen | 79.7; 140.1; −35 % / +14 % | Hz | C | 8B | Bracket contains 122.5 Hz |
| N8.22 | WE 8.2 Y: Dunkerley; Rayleigh | 210.4; 348.2 | Hz | C | 8B | Bracket contains 290.8 Hz |
| N8.25 | Sensitivity, E-06 wing (13.98 Hz local): mode 1; m_eff | 13.97; 2.150 | Hz, kg | C | 8B | Below RPUG 40 Hz: confirms S1-DR-22 |
| N8.26 | Adopted wing (127.97 Hz): mode 1; m_eff | 122.5; 3.157 | Hz, kg | C | 8B | = N8.6 |
| N8.27 | Honeycomb wing on 6 points (267.3 Hz): mode 1; m_eff | 209.7; 7.586 | Hz, kg | C | 8B | — |
| N8.30 | WE 8.4 inputs: panel 0.535 kg, 0.209 m; hinge-line stiffness 5 N·m/rad; I0 | —; —; 0.00779 kg·m² | — | A, X | 8E | S1-X8-01 |
| N8.31 | Deployed wing modes | 1.36; 9.04 | Hz | C | 8E | Rigid-wing limit: model 1.4256 Hz = closed form 1.4256 Hz |
| N8.32 | Hinge-line stiffness for 1 Hz | 2.71 | N·m/rad | C | 8E | Bisection; f ∝ √k (5·(1/1.359)² = 2.71) |
| N8.33 | AOCS fastest mode; ratio of wing f1 to it | 0.0127; 107 | Hz; — | C | 8E | `aocs.yaml` FINE_POINT ω_n 0.080 rad/s |
| N8.40 | P8.2: f; m_eff; sum | 27.24, 65.76; 2.914, 0.086; 3.000 | Hz; kg; kg | C | 8F | Sum = total mass |
| N8.41 | P8.3: eigen f1, f2, f3; Dunkerley | 43.59, 212.2, 390.5; 42.44 | Hz | C | 8F | Dunkerley below f1 |
| N8.42 | P8.6 propellant spent: modes 1–5; Σ m_eff | 122.5, 128.0, 271.2, 339.5, 554.5; 10.865 | Hz; kg | C | 8F | Σ drops by 0.400 kg |

### Number log — Chapter 9 (`analysis/NUMBERS_ch09.md`)

### NUMBERS_ch09 — Random vibration, sine and shock response

Every computed number in `chapters/09_random_sine_shock.md`. Run on 2026-12-01 with Python 3.13, NumPy 2.x, SciPy 1.18.
Rerun (from `analysis/`): `python3 ch09_psd.py; python3 ch09_random_response.py; python3 ch09_fatigue.py;
python3 ch09_sine.py; python3 ch09_srs.py; python3 ch09_problems.py`. Outputs in `analysis/out/ch09_*.json`.
Labels as NUMBERS.md: C calculated, A assumed, X extension.

#### Spectra (ch09_psd.py; reproduces NUMBERS H3)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.0a | SpaceX MPE g_rms | 5.568 | g rms | C | RPUG Table 4-6 | = H3.1 |
| R9.0b | GEVS workmanship g_rms | 6.789 | g rms | C | GEVS Table 2.4-4 | = H3.3 |
| R9.0c | Protoflight envelope g_rms (numeric) | 8.189 | g rms | C, X (E-03) | max(2 MPE, WM) | = H3.5 (8.19) |

#### WE 9.1 and peak statistics (ch09_random_response.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.1 | Envelope ASD at 300 Hz | 0.0400 | g²/Hz | C | E-03 | = H3.6 |
| R9.2 | Imager response, Miles | 13.73 | g rms | C | 300 Hz, Q 10 [A, E-12, E-13] | Exact integral R9.3 |
| R9.3 | Imager response, exact SDOF integral 20–2000 Hz | 13.74 | g rms | C | 20 001-point log grid | Miles −0.08 %; = H5.2 |
| R9.4 | 3σ response; interface force | 41.2; 444 | g; N | C | 1.10 kg (`tcs.yaml`) | = H5.3, H5.4; dimensional |
| R9.5 | Force with E-14 mass 1.26 kg | 509 | N | C | E-14 | 444 × 1.26/1.10 = 508.6 |
| R9.6 | Response to MPE only; 3σ | 8.41; 25.2 | g rms; g | C | RPUG MPE 0.015 g²/Hz at 300 Hz | Miles by hand √(π/2·300·10·0.015) = 8.41 |
| R9.7 | Envelope/MPE response ratio | 1.63 | — | C | R9.2/R9.6 | √(0.0400/0.015) = 1.633 |
| R9.8 | Sensitivity table (Table 9.1): 150 Hz Q10 9.71/9.67 g, 29.1 g, 314 N; 150 Q25 15.35/15.31, 46.0, 497; 300 Q25 21.71/21.69, 65.1, 703; 600 Q10 (ASD 0.0334) 17.73/18.23, 53.2, 574; 600 Q25 28.03/28.33, 84.1, 907 | see row | g rms, g, N | C | as WE 9.1 | √(f Q) scaling on plateau: 9.69 × √2 = 13.70; 13.72 × √2.5 = 21.69 |
| R9.9 | Bracket allocation 384.7 Hz (Ch. 6/8): Miles/exact, 3σ, force | 15.54/15.56; 46.6; 503 | g rms; g; N | C | ASD 0.0400 | Agrees with Ch. 13 quoting 15.5 g rms, 46.6 g, 503 N |
| R9.10 | Rice ν0+ of imager response | 300.0 | Hz | C | Response moments | ≈ f_n for narrow-band response |
| R9.11 | Peaks in 60 s at 300 Hz: ν0T; expected max; > 3σ; > 4σ | 18 000; 4.56σ; 200; 6.0 | — | C | Rayleigh, Davenport | e^{−4.5} = 1.11 %, e^{−8} = 0.034 % |
| R9.12 | Miles error on MPE, 100–1500 Hz: max / min | +8.9 % at 804 Hz / −7.3 % at 700 Hz | % | C | Q 10 | |error| > 10 % only 20–21.9 Hz and at 2000 Hz (band edges) |
| R9.12b | Plateau rule coefficient √(π/2·0.04·10); 100/200/400 Hz | 0.793; 7.93/11.21/15.85 | g rms | C | Q 10, 0.04 g²/Hz | Miles by hand |

#### WE 9.2 stowed wing panel (ch09_random_response.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.13 | Flexural rigidity D | 6.94 | N·m | C | FR-4 1.6 mm, 20 GPa, ν 0.13 [A, E-06] | = H4.4 |
| R9.14 | First mode, 12 rigid points (k 1e8 N/m), Ritz degree 14 | 127.96 | Hz | C | 3×4 grid, 10 mm inset (Ch. 6) | Ch. 6 separate implementation 127.97 Hz; degree 12: 128.05 Hz |
| R9.15 | First mode, 4 corner points | 13.98 | Hz | C | E-06 | Ch. 6 13.98 Hz (S1-DR-22) |
| R9.16 | Effective mass mode 1 | 0.062 (11.6 %) | kg | C | panel 0.535 kg | — |
| R9.17 | Mass-dominant mode; effective mass | 189.5; 0.364 (67.9 %) | Hz; kg | C | | Sum of 60 modes 87.7 % (rest at stiff supports / high modes) |
| R9.18 | Highest retained mode | 1563 | Hz | C | 60 modes | Above 2000 Hz/1.3 not needed; degree-12 basis gives same force within 0.2 % |
| R9.19 | Largest support force rms; 3σ | 9.62; 28.9 | N | C | envelope, Q 10 (rerun 2026-12-03, GEVS plateau fix) | Direct full-space solution (structural damping 2ζ): 9.63 N |
| R9.20 | Same at Q 25 | 15.2; 45.7 | N | C | | √2.5 scaling of resonant part: 9.62 × 1.58 = 15.2 |
| R9.21 | Same with snubber 1e6 N/m [A]; first mode | 9.74; 127.5 | N; Hz | C | | — |
| R9.22 | Same, MPE input | 5.91 | N rms | C | | — |
| R9.23 | Base reaction (sum of supports) rms; 3σ | 39.7; 119.0 | N | C | | Bound: whole panel in one mode at 189.5 Hz: 10.91 g rms → 57.2 N rms (upper bound) |
| R9.24 | Average per point | 3.30 | N rms | C | 39.7/12 | Arithmetic |
| R9.25 | Hinge-side row (4 points) rms | 7.88 | N | C | | — |
| R9.26 | Panel centre acceleration | 18.5 | g rms | C | | Same order as Miles at 189.5 Hz (10.9 g) times mode-shape amplification |
| R9.27 | Location of largest force | x = 104.5 mm, y = 224.7 mm (centre column, interior row) | mm | C | | — |

#### WE 9.3 fatigue (ch09_fatigue.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.28 | Inputs | Φ 0.2; S–N N = 1e6 (100 MPa/S)^5; 4 × M2.5 (3.39 mm²); two panels; life factor 4 | — | A | Ch. 7 S1-X7-02 for bolt size | — |
| R9.29 | Hinge load rms (PF test / MPE) | 15.76 / 9.73 | N | C | 2 × hinge row R9.25 | 2 × 7.88 = 15.76 |
| R9.30 | Bolt stress rms (PF / MPE) | 0.232 / 0.144 | MPa | C | | 0.2 × 15.76/(4 × 3.39) = 0.232 |
| R9.31 | ν0+ (PF / MPE) | 221 / 231 | Hz | C | | Between panel modes 128 and 190 Hz and above |
| R9.32 | Cycles: PF 60 s / acceptance 60 s / flight 120 s | 13 280 / 13 862 / 27 725 | — | C, A (durations) | | ν0 T |
| R9.33 | Damage PF, Rayleigh / three-band | 1.69e-14 / 1.79e-14 | — | C | | Two methods within 6 % |
| R9.34 | Total damage, Rayleigh / three-band; × 4 | 2.17e-14 / 2.29e-14; 8.7e-14 | — | C | | — |
| R9.35 | Allowable PF rms stress for factored D = 1; factor over actual | 95.2; 410 | MPa; — | C | | Closed-form inversion |
| R9.36 | Gapped joint (Φ = 1) stress; factor | 1.16; 82 | MPa; — | C | | 15.76/(4 × 3.39) = 1.16 |

#### Sine (ch09_sine.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.37 | Imager survey 0.25 g, 2 oct/min, 300 Hz Q10: peak/steady; cycles in half-power band; η | 1.0002; 1300; 0.0077 | — | C | E-04 | Steady 0.25 × 10.05 = 2.51 g |
| R9.38 | 100 Hz Q10, 1.75 g, 4 oct/min: steady; peak/steady; cycles; η | 17.59 g; 0.9997; 217; 0.046 | — | C | 1.25 × 1.4 g (ECSS Table 6-6 logic) | 1.75 × 10.05 = 17.59 |
| R9.39 | 100 Hz Q25: steady; ratio; cycles; η | 43.8 g; 0.987; 87; 0.289 | — | C | | 1.75 × 25.02 |
| R9.40 | 80 Hz Q25, 1 g, 4 oct/min: ratio; cycles; t_hp; η | 0.982; 69; 0.87 s; 0.361 | — | C | | η = Q² R ln2/f_n by hand: 625 × 0.0667 × 0.693/80 = 0.361 |
| R9.41 | Imager at 100 Hz sine: |H|; response to 1.5 g / 1.4 g | 1.125; 1.69 / 1.57 | —; g | C | r = 1/3, ζ 0.05 | 1/(1 − 1/9) = 1.125 |

#### Shock (ch09_srs.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R9.42 | Half-sine 100 g, 1 ms, undamped SRS at 50 Hz; closed form; asymptote; Q10 | 19.953; 19.953; 20.0; 18.58 | g | C | | Closed-form residual spectrum |
| R9.43 | Half-sine undamped SRS at 1000 Hz | 173.2 (1.73 A) | g | C | | Primary-response regime |
| R9.44 | Synthetic shock vs E-05 SRS at 41 frequencies | −2.4 / +3.4 | dB | C | 25 wavelets, 20 iterations | — |
| R9.45 | Synthetic record peak acceleration; peak velocity; residual velocity | 517 g; 0.76 m/s; 6e-7 m/s | — | C | | Wavelets have zero net velocity |
| R9.46 | Damped-sine first attempt: residual velocity; max deviation | 1.20 m/s; +7.5 dB | — | C | | Explains low-frequency overshoot |
| R9.47 | Pseudo-velocity of E-05 SRS at 100 / 1000 Hz | 0.47 / 1.56 | m/s | C | 30 g, 1000 g | A g0/(2π f) by hand |

#### Problems (ch09_problems.py)

| # | Answer | Check |
|---|---|---|
| P9.1 | Miles 13.73; infinite band 13.80; band-limited 13.77 g rms | Closed form √((π/2) f Q P (1+4ζ²)) = 13.798 and numeric to 60 kHz 13.798 |
| P9.2 | See R9.12 | — |
| P9.3 | 21.71 g rms; 65.1 g; 191.6 N | Miles by hand |
| P9.4 | D 2.89e-3 (Rayleigh), 3.05e-3 (three-band); life 20 800 s; 1.2 % used with factor 4 | Two methods |
| P9.5 | 0.87 s, 69 cycles, η 0.361, ratio 0.982 | = R9.40 |
| P9.6 | 19.95 g; 20.0 g; 18.58 g | = R9.42 |
| P9.7 | PV 1.56 m/s | = R9.47 |
| P9.8 | 190.9, 375.3 Hz; m_eff 1.053 + 0.447 = 1.500 kg; 15.62 g rms both routes | Effective-mass sum = free mass; modal = direct to 1e-15 |

### Number log — Chapter 10 (`analysis/NUMBERS_ch10.md`)

### NUMBERS_ch10 — Finite element modelling with open solvers

Every computed number in `chapters/10_finite_element_modelling.md`. Run on 2026-12-01 with Gmsh 4.15.2 (Python
module), CalculiX ccx 2.21 (Ubuntu package; manual cited is 2.24), Python 3.13, NumPy, SciPy. Rerun (from
`analysis/`, solvers needed for the first three): `python3 ch10_fe_benchmarks.py` (about 2 min);
`python3 ch10_eosat1_fe.py` (about 20 min on two cores; three meshes, two boundary conditions, checks);
`python3 ch10_fe_modeshapes.py` (about 1 min); then, without solvers, `python3 ch10_eosat1_post.py;
python3 ch10_wall_variant.py; python3 ch10_problems.py`. Outputs: `analysis/out/ch10_*.json`,
`analysis/out/ch10_eosat1_mesh.npz` (mesh and mode shapes for Figs 10.2–10.3). Scratch files in
`$S1_FE_WORK` (default `/tmp/s1_fe_work`).

#### WE 10.1 benchmarks (ch10_fe_benchmarks.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| F10.1 | SSSS panel closed form f11 / f12 | 47.57 / 86.38 | Hz | C | H4 inputs | = H4.5; Leissa SP-160 formula |
| F10.2–5 | S4, 4/8/16/32 across short side (28/104/416/1664 el.) | 123.28 / 56.41 / 48.13 / 47.57 | Hz | C | ccx *FREQUENCY | Errors +159 / +18.6 / +1.17 / −0.007 % |
| F10.6–9 | S8R, same meshes | 47.23 / 47.42 / 47.45 / 47.45 | Hz | C | | Errors −0.72 / −0.33 / −0.26 / −0.26 % |
| F10.10 | S8R second mode, finest | 86.11 | Hz | C | | −0.31 % vs 86.38 |
| F10.11 | Cantilever closed form: tip deflection 1 N; f1; f2; stiff-axis f1 | 34.19 mm; 12.18; 76.35; 60.92 Hz | — | C | 7075, 366 × 10 × 2 mm | Euler–Bernoulli |
| F10.12 | B32 (10 el.): deflection; f1; f2 | 33.06 mm (−3.29 %); 12.46 (+2.25 %); 79.05 Hz (+3.54 %) | — | C | | — |
| F10.13 | B32 stiff-axis | 61.35 | Hz | C | | 60.92 closed form |
| F10.14 | S8R strip (20 × 2): deflection; f1; f2 | 33.76 mm (−1.24 %); 12.29 (+0.84 %); 76.99 Hz (+0.84 %) | — | C | | — |
| F10.15 | S8R stiff-axis | 60.96 | Hz | C | | — |
| F10.16 | Software versions | ccx 2.21, Gmsh 4.15.2 | — | — | | — |

#### WE 10.2 model and checks (ch10_eosat1_fe.py, ch10_eosat1_post.py, ch10_wall_variant.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| F10.17 | Rails: equal-area square 5.48 mm; mass | 30 mm²; 0.123 kg | — | C, X (S1-X5-01) | | 4 × 0.366 × 30e-6 × 2810 |
| F10.18 | Wall: equivalent thickness; modulus | 3.0 mm; 9.56 GPa | — | A, C | 40 % × 71.7 GPa × 1.0/3.0 | E t = 0.4 × E × 1 mm |
| F10.19 | −Z deck equivalent thickness (D 1316 N·m) | 5.89 | mm | C | S1-X6-01 | t³ = 12 D (1 − ν²)/E |
| F10.19b | Mid and +Z deck mass each | 0.3335 | kg | C | (0.80 − 0.133)/2 | — |
| F10.19c | Oscillator springs: wing, imager, prop | 6.92e5; 6.43e6; 1.31e7 | N/m | C | m (2π f)² with 127.97, 384.7, 462.5 Hz | — |
| F10.19d | Wall variant 1 mm / 40 %: first elastic free-free modes | 56.1, 59.4, 63.7 | Hz | C | nx 5 | Adopted wall: 127.8 Hz |
| F10.19e | Mesh sizes nx 5 / 10 / 15 | 2194 / 9135 / 20 371 nodes; 741 / 3066 / 6822 S8R; 72 / 144 / 216 B32 | — | C | | — |
| F10.19f | Free-free: rigid modes; largest; first elastic | 6 below 1.28 Hz; 0.001 Hz; 127.8 Hz | — | C | nx 10 | First version (shared spider nodes) gave 8 zero modes |
| F10.19g | Rigid translation: max strain energy; residual | 7.6e-16 J; 8.3e-5 N | — | C | 3-2-1 enforced on deck nodes | ECSS-E-ST-32-03 typical 1E-3 J, 0.1 N |
| F10.19h | Rigid rotation 1e-3 rad scaled to 1 rad: energy; residual; ref-node deviation | 2.3e-18 J; 5.7e-6 N; < 1e-11 m | — | C | | Linear scaling |
| F10.19i | Unit-g reactions each axis | 121.602 N = 12.4000 kg | — | C | g0 9.80665 | = H1.1 |
| F10.19j | Model mass, free-free | 12.4002 | kg | C | | 0.002 % from budget |
| F10.19k | CG from reaction moments | (0.00, −5.14, +3.37) | mm | C | | H1b (0.0, −5.1, 0.4); deck-split shift +2.96 mm gives (0.0, −5.1, 3.36); residual 0.04 mm |
| F10.19l | Model inertia about origin | 0.155, 0.124, 0.064 | kg·m² | C | free-free total effective mass | `aocs.yaml` 0.180, 0.150, 0.060; Ch. 12 0.197, 0.159, 0.077 |
| F10.19m | Rib recovery: neutral axis; I_w; c; factor; D | 2.31 mm; 19.1 mm³; 9.69 mm; 2.93; 1477 N·m | — | C | Ch. 6 rib geometry | D 12 % above Ch. 6 smeared 1316 N·m |

#### WE 10.3 modes (BC A rail ends / BC B rails held; nx 10)

| # | Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|---|
| F10.20 | Mode 1 BC A: f; m_eff X | 123.5; 3.163 | Hz; kg | C | Ch. 8 lumped 122.5 Hz, 3.157 kg (+0.8 %) |
| F10.21 | Mode 2 (antiphase wings) | 127.8 | Hz | C | Ch. 8 128.0 Hz; zero effective mass in both |
| F10.22 | Modes 3–6 (local) | 150.9–186.8, m_eff < 0.11 kg | Hz | C | Structure carries 91–99 % of kinetic energy |
| F10.23 | Mode 5 | 180.1 Hz, 1.900 kg X | — | C | — |
| F10.24 | Mode 7 (AOCS 76 %) | 191.5 Hz, 0.967 kg Y, 0.182 kg Z | — | C | Below Ch. 8 200 Hz allocation: S1-DR-32 |
| F10.25 | Mode 8 (prop 90 %) | 239.0 Hz, 1.642 kg X | — | C | Strut 462.5 Hz on rigid base (Ch. 5) |
| F10.26 | Mode 9 (prop 77 %) | 265.6 Hz, 2.180 kg Z | — | C | — |
| F10.27 | Mode 10 (imager 72 %, battery 19 %) | 281.8 Hz | — | C | — |
| F10.28 | Mode 11 | 283.4 Hz, 2.104 kg Y | — | C | — |
| F10.29 | Mode 13 (imager 98 %, X) | 307.3 Hz | — | C | E-13 target 300 Hz; Ch. 6 Dunkerley design point |
| F10.30 | Mode 14 (imager 50 %, Z) | 316.5 Hz | — | C | — |
| F10.31 | Sum of m_eff, 60 modes, BC A (to 864 Hz) | 10.99 / 11.41 / 5.83 | kg | C | Remainder at supports/high modes |
| F10.32 | Same BC B (to 980 Hz) | 6.75 / 5.33 / 11.10 | kg | C | — |
| F10.33 | Sum of first 12 X effective masses | 6.71 | kg | C | Arithmetic |
| F10.34 | BC B mode 1: f; m_eff X | 127.4; 2.218 | Hz; kg | C | — |
| F10.35 | BC B: 151.0, 157.5, 187.0, 187.3 (1.317 kg X), 193.7 (0.813 Y), 255.8 (1.614 X), 265.9 (2.160 Z), 283.4, 289.9, 309.1, 319.7 | — | Hz | C | — |
| F10.36 | Convergence first X mode nx 5/10/15 | 123.86 / 123.54 / 123.44 | Hz | C | Richardson: 123.27 Hz, order 1.15; nx 10 +0.22 % |
| F10.37 | First Z mode nx 5/10/15 | 271.1 / 265.6 / 265.5 | Hz | C | — |
| F10.38 | First Y mode (> 0.5 kg) nx 5/10/15 | 198.2 / 191.5 / 184.9 | Hz | C | Different mode at nx 15 (mode 5); spider stiffening |
| F10.39 | Kinetic-energy shares | see `out/ch10_fe_modeshapes.json` | — | C | Shares + structure = 1 |
| F10.40 | Bare box (Ch. 5/8) | 290.5 | Hz | — | Quoted from Ch. 8 Table 8.3 |

#### WE 10.4 random and stress

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| F10.41 | Imager X, BC A: rms; dominant mode; peak |H| | 13.44 g; 13 (307.3 Hz); 9.58 at 307.1 Hz | — | C | envelope, ζ 0.05, 60 modes | WE 9.1 13.73 (−2.1 %) (rerun 2026-12-03, GEVS plateau fix) |
| F10.42 | Imager Y, BC A | 10.10 g; mode 10 (281.8 Hz); 4.18 at 277.5 Hz | — | C | | — |
| F10.43 | Imager Z, BC A | 13.20 g; mode 14 (316.5 Hz); 6.16 at 313.7 Hz | — | C | | — |
| F10.44–46 | BC B: X / Y / Z | 13.38 / 9.63 / 13.84 | g rms | C | | Z +0.8 % vs WE 9.1 |
| F10.47 | Ratio FE X / SDOF | 0.979 | — | C | | — |
| F10.48 | Peak |H| of pure oscillator Q 10 | 10.05 | — | C | √(1 + 4ζ²)/(2ζ) | — |
| F10.49 | −Z deck limit von Mises (shell surface) axial / lateral | 2.89 / 5.42 | MPa | C | BC B, 10 g / 17 g swept | — |
| F10.50 | −Z deck design yield (× 1.65 × 2.93) ; MoS | 26.2; +8.19 | MPa | C, A (241 MPa) | | Ch. 6 ribbed deck MoS +8.72 (ultimate, 444 N) |
| F10.51 | Mid deck limit axial / lateral | 3.89 / 13.57 | MPa | C | | — |
| F10.52 | Mid deck design yield; MoS | 22.4; +9.76 | MPa | C | | 241/22.4 − 1 |
| F10.53 | Problem 10.6: −Z axial design yield (rib); MoS | 14.0; +16.25 | MPa | C | 1.65 × 2.89 × 2.93 | — |
| F10.54 | 6061-T6 yield used | 241 | MPa | A | typical minimum | Not an allowable |

#### Problems (ch10_problems.py)

| # | Answer | Check |
|---|---|---|
| P10.1 | = F10.2–9 | — |
| P10.3 | Deck effective 511.0 Hz; with 300 Hz bracket 258.7 Hz | Dunkerley from F10.29 and 384.7 Hz |
| P10.4 | 0.248 kg | 2 % of 12.40 |
| P10.5 | 123.5 vs 122.5 (+0.8 %); bare box 290.5 Hz | — |
| P10.6 | 14.0 MPa; MoS +16.2 | F10.53 |
| P10.8 | Order 1.15; 123.27 Hz; +0.22 % | F10.36 |
| P10.9 | 13.44 / 10.10 / 13.20 g rms; X −2.1 %; Z (BC B) +0.8 % | F10.41–47 |

### Number log — Chapter 11 (`analysis/NUMBERS_ch11.md`)

### NUMBERS_ch11 — Mechanisms and deployables

Every computed number in `chapters/11_mechanisms_deployables.md`. Run on 2026-12-01. Rerun (from `analysis/`, after
the ch09 scripts): `python3 ch11_spring_sizing.py; python3 ch11_deploy_dynamics.py; python3 ch11_burnwire.py;
python3 ch11_tipoff.py; python3 ch11_wing_loss.py; python3 ch11_deploy_tm.py; python3 ch11_problems.py`.
`ch11_wing_loss.py` and `ch11_deploy_tm.py` run the repository's `sim/tools/power_budget.py` and the production
`EPSBasicModel` on temporary copies of the configuration; nothing in `sim/` is modified.

#### WE 11.1 springs (ch11_spring_sizing.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.1 | Friction per hinge line F_R | 3.0 | mN·m | A, C | 2 × 0.2 × 5 N × 1.5 mm | Arithmetic |
| M11.2 | Harness H_A root / fold | 5.0 / 3.0 | mN·m | A | | — |
| M11.3 | Adhesion H_D (first 5°) | 2.0 | mN·m | A | | — |
| M11.4 | Latch plunger S (last 5°) | 8.0 | mN·m | A | | — |
| M11.5 | T_D at 14 °/s tumble | 1.07 | mN·m | C | 0.535 kg, r = 0.322 m, arm 0.1045 m | m ω² r d by hand |
| M11.6 | T_min root: start / end | 61.3 / 68.5 | mN·m | C | ECSS-E-ST-33-01 4.7.5.3.1d, Table 4-2 | 2(1.2·8 + 3·3 + 3·5) + 1.25·1.07 = 68.5 |
| M11.7 | T_min fold: start / end | 49.3 / 56.5 | mN·m | C | | Same formula with H_A 3 |
| M11.8 | Unfactored resistance at end: root / fold | 17.1 / 15.1 | mN·m | C | | Sum |
| M11.9 | Spring rate per spring root / fold | 47.1 / 23.6 | mN·m/rad | C | E d⁴/(64 D N): 1.0 mm, 8 mm, N 8 / 16; E 193 GPa [A] | — |
| M11.10 | Spring torque, two springs, root start / end | 230.3 / 82.2 | mN·m | C | preload 50° | 2 × 47.1 × 0.873 = 82.2 |
| M11.11 | Same fold | 213.8 / 65.8 | mN·m | C | preload 80° | — |
| M11.12 | Motorisation margin root / fold (at end) | +0.20 / +0.16 | — | C | | — |
| M11.13 | Spring / unfactored resistance at end | 4.82 / 4.36 | — | C | | — |
| M11.14 | Inner-fibre factor K_i (C = 8) | 1.10 | — | C | (4C² − C − 1)/(4C(C − 1)) | — |
| M11.15 | Wire stress root / fold vs allowable | 1293 / 1201 vs 1425 MPa | MPa | C, A (UTS 1900, 75 %) | 32 T K_i/(π d³) | — |
| M11.16 | MoS stress root / fold | +0.10 / +0.19 | — | C | | — |
| M11.17 | T_min end with measured factors root / fold | 42.9 / 36.9 | mN·m | C | Table 4-2 measured | — |
| M11.18 | Margin root with measured factors | +0.92 | — | C | 82.2/42.9 − 1 | — |

#### WE 11.3 dynamics (ch11_deploy_dynamics.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.19 | Fold latch time (friction / none) | 0.464 / 0.457 | s | C | travel 90°/180° [A] | — |
| M11.20 | Deployed (root latch) time | 0.688 / 0.672 | s | C | | — |
| M11.21 | Fold relative speed at latch | 25.6 / 26.2 | rad/s | C | | — |
| M11.22 | Root speed at latch | 1.75 / 1.80 | rad/s | C | | — |
| M11.23 | Energy absorbed fold latch | 0.558 / 0.584 | J | C | momentum rules | — |
| M11.24 | Energy absorbed root latch | 0.095 / 0.101 | J | C | | — |
| M11.25 | Fold latch at k_L 5 N·m/rad: peak torque; overtravel | 2.36 N·m; 27.1° (27.7° no friction) | — | C | Ch. 8 latched stiffness | √(2ΔE k), √(2ΔE/k) |
| M11.26 | Fold latch at k_L 50 N·m/rad | 7.47 N·m; 8.6° | — | C, A | | — |
| M11.27 | Root latch at 5 N·m/rad | 0.98 N·m; 11.2° | — | C | | — |
| M11.28 | Spring work, both lines | 0.685 | J | C | | — |
| M11.29 | Friction + harness work | 0.031 | J | C | (3 + 5)·π/2 + (3 + 3)·π mN·m·rad | — |
| M11.30 | Energy absorbed at latches | 0.653 | J | C | | Balance residual 1.2e-6 J |
| M11.31 | Single-body closed form: time to 90°; speed | 0.4902 s; 5.613 rad/s | — | C | 2 m L²/3, root springs | Integrator to 10 digits |
| M11.32 | Fold/root latch energy ratio | 5.9 | — | C | 0.558/0.095 | — |
| M11.33 | Configured deploy time | 30 | s | — | `eps.yaml` | — |
| M11.34 | Latch force at 5 mm (5 / 50 N·m/rad) | 472 / 1494 | N | C | T/r | — |

#### WE 11.2 hold-down and burn wire (ch11_burnwire.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.35 | QS share per point | 14.9 | N | C | 1.07 × 17 × g0 / 12 | Arithmetic |
| M11.36 | Random 3σ per point, two panels (Q 10 / Q 25) | 57.7 / 91.5 | N | C | 2 × R9.19 / R9.20 | — |
| M11.37 | Required clamp per snubber (Q 10 / Q 25) | 103.9 / 164.6 | N | C, A (factors 1.5 × 1.2) | | — |
| M11.37b | Total clamp, 10 laced points | 1039 | N | C | | — |
| M11.38 | Line MoS on 450 N break with factor 2 (Q 10 / Q 25) | +1.17 / +0.37 | — | C, A | | — |
| M11.39 | Wire R(20 °C); power at 1.5 A; mass | 0.224 Ω; 0.504 W; 4.12e-6 kg | — | C, A | Ni80Cr20 0.25 mm × 10 mm | ρL/A |
| M11.39b | Lumped heating rate at 20 °C; time to 250 °C | 272 K/s; 0.85 s | — | C | | 230/272 |
| M11.39c | 1-D model time to 250 °C at 1.0 / 1.5 / 2.0 A | 2.25 / 0.87 / 0.48 | s | C | | Lumped 0.85 s at 1.5 A (2 % shorter, no conduction) |
| M11.39d | Steady conduction-only mid temperature at 1.5 A | 1156 | °C | C | q L²/(8k) | — |
| M11.39e | Thermal diffusion time over 5 mm | 8.4 | s | C | L²/α | — |
| M11.39f | Unregulated current at 24.0 / 28.8 / 33.6 V | 107 / 129 / 150 | A | C | `eps.yaml` | V/R |
| M11.39g | Linear regulator dissipation at 28.8 V | 42.7 | W | C | (V − IR) I | — |
| M11.39h | Energy per firing to cut, 1.5 A | 0.44 | J | C | I²R t | — |
| M11.39i | Protrusion allowance (EXOpod Nova Table 1): X / Y; stack 10 mm uses | 39.5 / 25.0 mm; 40 % of 25.0 | — | — | SOURCES_ch11 | — |

#### WE 11.4 telemetry and power (ch11_deploy_tm.py, ch11_wing_loss.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.40 | Nominal, sunlit at t = 1390 s: wing currents; generation (BOL) | 0.947 / 0.944 A; 80.3 W | — | C | production EPS model | Symmetric |
| M11.41 | Failed −Y: currents; generation; status | 0.966 / 0.000 A; 45.9 W; 3 | — | C | solar_panel_loss face my | — |
| M11.42 | Both wings, nominal, worst β (EOL): gen / load / margin / ratio | 45.1 / 22.9 / +22.2 W / 1.97 | — | C | `power_budget.py` | Matches tool's own report |
| M11.43 | Both, imaging | 45.1 / 26.5 / +18.6 / 1.70 | — | C | | — |
| M11.44 | One wing, nominal | 27.7 / 22.9 / +4.8 / 1.21 | — | C | | — |
| M11.45 | One wing, imaging | 27.7 / 26.5 / +1.2 / 1.05 | — | C | | — |
| M11.46 | No wings, nominal: gen / load / margin / ratio / sheds | 10.3 / 15.7 / −5.5 / 0.65 / 13 | — | C | | SoC 0 |
| M11.47 | Generation lost with one wing | 17.4 W (39 %) | — | C | | Cell areas: wing 0.120, body 0.198 m² (`geometry.yaml`) |
| M11.48–55 | Max-eclipse epoch values (day 95): both 47.0/22.9; one 28.4/23.0 (ratio 1.24); none 9.9/15.6 | — | W | C | | — |

#### WE 11.5 tip-off (ch11_tipoff.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| M11.56 | H at 10 °/s about X / Y / Z | 0.0314 / 0.0262 / 0.0105 | N·m·s | C | `aocs.yaml` inertia | — |
| M11.57 | Lower bound H/(m B), 10 °/s, X | 654 | s | C | 1.6 A·m², 30 μT | — |
| M11.58 | Same at 14 °/s | 916 | s | C | | < 4322 s configured |
| M11.59 | Effective τ from configured sweep | 1297 | s | C | 4322/ln(28) | — |
| M11.60 | Detumble from 10 °/s; orbits | 3886 s; 0.68 | — | C | T_orb 5693 s | 4322 s = 0.76 orbit matches `aocs.yaml` comment |
| M11.61 | Saving vs 14 °/s | 436 | s | C | | — |
| M11.62 | Idealised τ; time from 10 °/s | 400 s; 1198 s | — | C | I/(k B²) | `aocs.yaml` comment 400 s |

#### Problems (ch11_problems.py)

| # | Answer | Check |
|---|---|---|
| P11.1 | 42.9 mN·m; margin +0.92 | M11.17–18 |
| P11.2 | I 0.0156 kg·m²; net 1.96 mN·m; spring 9.96 mN·m vs 68.5 | θ = ½ (T/I) t² |
| P11.3 | 207 N (Q 10); 329 N (Q 25) | 2 × M11.37 |
| P11.5 | 0.558 J; 2.36 N·m; 472 N | M11.25, M11.34 |
| P11.7 | 3886 s; 654 s; 436 s | M11.57–61 |
| P11.8 | 0.548 N·m (6.7 × 82.2 mN·m); 2.19 N·m both panels | m g L/2 |

### Number log — Chapter 12 (`analysis/NUMBERS_ch12.md`)

### S1 — Number log, Chapter 12 (Accommodation)

Run 2026-12-01. Scripts: `analysis/ch12_tank.py`, `ch12_mass_properties.py`, `ch12_thermoelastic.py`, `ch12_problems.py`
(the last runs the other three). Outputs in `analysis/out/ch12_*.json`. Labels as in `NUMBERS.md`: C calculated, E
estimated, A assumed, X extension.

#### WE 12.1 — Tank (ch12_tank.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.1 | Liquid volume / ullage at loading | 322.6 / 237.4 | cm³ | C | `prop.yaml` 0.400 kg, 1240 kg/m³, 560 cm³ | `prop.yaml` comment states 323 cm³ load, 237 cm³ ullage |
| 12.2 | Hot-case pressure, gas term only (20 → 50 °C) | 24.25 | bar | C, A | [ASSUMPTION: loading 20 °C; maximum non-operating 50 °C, S2 to confirm] | Hand: 22.0 × 323.15/293.15 = 24.25 |
| 12.3 | Hot-case pressure with liquid expansion | 24.76 | bar | C, A | [ASSUMPTION: β = 0.5e-3 /K for the blend]; ullage 232.6 cm³ | Limiting case β = 0 returns 12.2 |
| 12.4 | MDP adopted | 26.0 | bar | X (E-C12-1) | `monitoring/s12_definitions.yaml` 0x0B01 alarm high 26.0 bar | Envelopes 12.3 by 5 % |
| 12.5 | Tank proof / design burst | 32.5 / 39.0 | bar | C | ECSS-E-ST-32-02C Rev.2 Table 4-1 PV 1.25/1.5 | Product by hand |
| 12.6 | Lines < 38 mm proof / burst | 39.0 / 104.0 | bar | C | Table 4-1, 1.5/4.0 | Product by hand |
| 12.7 | Other components proof / burst | 39.0 / 65.0 | bar | C | Table 4-1, 1.5/2.5 | Product by hand |
| 12.8 | Ullage gas energy, BOL / MDP | 764 / 914 | J | E | Isentropic expansion to 1 atm, [ASSUMPTION: N₂, γ = 1.4] | Below the 19 310 J threshold; vessel class set by pressure (2.6 MPa > 0.69 MPa), clause 3.2.36 |
| 12.9 | Sphere of 560 cm³: radius / diameter | 51.13 / 102.3 | mm | C | — | (4/3)π(0.05113)³ = 560 cm³ |
| 12.10 | Sphere burst-critical wall | 0.105 | mm | C | σ_u = 950 MPa typical Ti-6Al-4V (Ch. 3) | Dimensional check |
| 12.11 | Cylinder (r = 40 mm) cylindrical length / overall | 58.1 / 138.1 | mm | C | — | Volume recomputed: π r² L + (4/3) π r³ = 560 cm³ |
| 12.12 | Cylinder burst-critical wall | 0.164 | mm | C | hoop p r / t | Twice the sphere value × r_c/r_s: 2 × 0.105 × 40/51.13 = 0.164 |
| 12.13 | Adopted wall | 0.8 | mm | A | [ASSUMPTION: minimum machined/spun gauge] | — |
| 12.14 | Hoop stress at proof / burst | 162.5 / 195.0 | MPa | C | 0.8 mm wall | Hand: 3.25e6 × 0.04 / 0.8e-3 |
| 12.15 | MoS ultimate at burst / yield at proof | 3.87 / 4.42 | — | C | σ_u 950, σ_y 880 MPa | Hand |
| 12.16 | Cylinder shell mass | 0.123 | kg | C | ρ 4430 kg/m³ | Area × t × ρ by hand: 0.0347 m² × 0.8 mm × 4430 |
| 12.17 | Clear tank envelope in the 1U module | 90 × 90 × 80 (648 cm³) | mm | A | [ASSUMPTION] | — |
| 12.18 | Fill fraction needed | 86.4 | % | C | 560/648 | Hand |
| 12.19 | Largest sphere / cylinder that fit | 268 / 318 | cm³ | C | d = 80 mm limits | Sphere: π/6 × 80³ mm³ |
| 12.20 | Clamped square plate edge-moment coefficient β | 0.05078 / 0.05118 / 0.05129 → 0.05133 | — | C | FD, 21/41/81 interior nodes, Richardson | Monotone second-order convergence; bounded by clamped-strip limit 1/12 = 0.0833; centre deflection coefficient 0.00126 |
| 12.21 | Flat-wall thickness for 90 mm span at 39.0 bar | 3.20 | mm | C | σ_u 950 MPa | Ratio to 12.12 = 19.5 |
| 12.22 | Flat-walled box tank mass | 0.638 | kg | C | 90 × 90 × 80 mm, 3.20 mm | Hand |

#### WE 12.2–12.3 — Mass properties and thrust line (ch12_mass_properties.py)

Unit envelopes assumed for own inertias (m): imager 0.098 × 0.098 × 0.176 (datasheet envelope); prop module
0.09 × 0.09 × 0.10; battery 0.09 × 0.06 × 0.09; OBC 0.09 × 0.06 × 0.06; TT&C 0.09 × 0.06 × 0.05; AOCS 0.09 × 0.07 × 0.09;
stowed wing 0.010 × 0.209 × 0.342 on ±X (Ch. 1 S1-DR-01); structure + unallocated as a thin closed shell over the envelope. [ASSUMPTION]

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.23 | CG wet / dry | (0.00, −5.14, +0.41) / (0.00, −5.31, −1.31) | mm | C, X (E-10) | E-10 layout | Equals NUMBERS H1b.1–H1b.2 |
| 12.24 | Largest CDS box use | 11.4 (Y) | % | C | H1b.3 box | Equals H1b.3 |
| 12.25 | Stowed dry inertia, diagonal | 0.1968, 0.1590, 0.0765 | kg·m² | C, A | Envelopes above | Sensitivity: structure as solid box gives 0.1739, 0.1411, 0.0640; uniform box 0.185, 0.144, 0.061 (H2.1) |
| 12.26 | I_yz stowed | 0.0029 | kg·m² | C | — | Sign and order from unbalanced units on ±Y at ±Z |
| 12.27 | Deviation from `aocs.yaml` diagonal (shell / solid structure) | +9.3, +6.0, +27.6 / −3.4, −5.9, +6.7 | % | C | `aocs.yaml` 0.180, 0.150, 0.060 | Wing contribution to I_zz on ±X: 2 × 1.07 × 0.055² = 0.0065 kg·m² (0.032 if on ±Y) |
| 12.28 | Deployed dry inertia, diagonal | 0.442, 0.153, 0.315 | kg·m² | C | Wings 113–531 mm in Y–Z plane | Baseline simpler model 0.426, 0.139, 0.303 (H2.2); ratios to config 2.46, 1.02, 5.26 |
| 12.29 | z_G zero crossing | 75 | % propellant remaining | C | Linear interpolation of the 11-point sweep | — |
| 12.30 | Thrust-line offset wet / half / dry | 5.16 / 5.24 / 5.47 | mm | C | thruster (−50, 0, 0) mm | H1b.4 5.2 mm; `prop.yaml` 5.0 mm |
| 12.31 | Liquid-slosh CG shift bound | ±0.37 (at 50 % fill) | mm | E | 90 mm tank, liquid centroid travel (1 − φ) × 45 mm | Zero at φ = 0 and φ = 1 |
| 12.32 | EOL thrust | 0.140 | N | C | F₀ p/p₀ = 0.33 × 9.33/22.0 | `prop.yaml` header 0.14 N |
| 12.33 | Torque BOL / EOL | (0, −0.136, −1.697) / (0, +0.183, −0.743) | mN·m | C | r × F | `prop.yaml` 1.65 mN·m at 5.0 mm, 0.33 N: 0.33 × 5.14 = 1.70 |
| 12.34 | Wheel Z momentum / torque authority | 0.060 / 4.0 | N·m·s / mN·m | C | `aocs.yaml` 4 × 30 mN·m·s, 2 mN·m, el 30° | `aocs.yaml` comment "Z ≈ 0.060 N·m·s" |
| 12.35 | Time to saturate Z, BOL / EOL | 35 / 81 | s | C | 0.060 / τ_z | — |
| 12.36 | Disposal burn duration at EOL | 490 | s | C | 12.0 kg × 5.72 m/s / 0.140 N | `prop.yaml` comment "320–480 s at end-of-life thrust" |
| 12.37 | Momentum per disposal burn / per 300 s BOL burn | 0.365 / 0.509 | N·m·s | C | τ × t | Ratio 6.1 to authority |
| 12.38 | Allowable offset (half authority) EOL 490 s / BOL 300 s | 0.44 / 0.30 | mm | C, A | [ASSUMPTION: half the Z authority available to the burn] | Scales as 1/(F t) |
| 12.39 | Torque and 300 s momentum per mm offset at 0.33 N | 0.33 / 0.099 | mN·m / N·m·s | C | — | — |
| 12.40 | Balance mass at y = +90 mm to null y_G | 0.67 | kg | C | — | 0.15 kg (E-08) gives 1.14 mm |
| 12.41 | Nozzle misalignment 0.5° / 0.3° at 50 mm | 0.44 / 0.26 | mm | C | — | Hand: 50 tan θ |

#### WE 12.4 — Thermo-elastic tilt (ch12_thermoelastic.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.42 | Pixel IFOV | 65.09 | µrad | C | `payload.yaml` 5.5 µm, 84.5 mm | — |
| 12.43 | GSD at 513 km | 33.4 | m | C | `orbit.yaml` 513 km | `payload.yaml` comment 33.4 m |
| 12.44 | FINE_POINT 1σ | 122.2 | µrad | C | `aocs.yaml` 0.007° | — |
| 12.45 | Case A tilt (10 K, H 20 mm, w 70 mm) | 67.4 µrad; 1.04 px; 34.6 m; 0.55 σ | — | C, A | [ASSUMPTION: H and ΔT; S2 to confirm]; w = 70 mm bolt square (Ch. 7 S1-X7-01); CTE 23.6e-6 (Ch. 3) | Dimensionless check; ΔT → 0 gives 0 |
| 12.46 | Case B tilt (1 K through the 12 mm ribbed deck, 70 mm span) | 68.8 µrad; 1.06 px; 35.3 m; 0.56 σ | — | C, A | [ASSUMPTION: ΔT]; deck depth Ch. 6 | κ = αΔT/t limiting case of bimetal bending; 3 mm plain deck gives 275.3 µrad, 4.23 px (ratio 4 = 12/3) |
| 12.47 | Case C tilt (30 K soak, 1 % standoff asymmetry) | 2.02 µrad; 0.03 px | — | C, A | [ASSUMPTION] | Symmetric bracket gives 0 |
| 12.48 | ΔT for one pixel, case A, H = 20 mm | 9.65 | K | C | — | Inverse of 12.45 |

#### §12.5 — Board stack and unit tray (ch12_stack_mount.py, added 2026-12-15)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.60 | PC/104 hole pairs: far end / connector end | 80.01 / 73.66 | mm | C | Hole coordinates of N6.50 [PC104-SPEC; LIBRECUBE-BOARD] | Hand: 85.09 − 5.08; 82.55 − 8.89 |
| 12.61 | Largest hole shift of the LibreCube metric rounding | 0.22 | mm | C | (9, 91) against (8.89, 90.805) | Hand: √(0.11² + 0.195²) = 0.224 |
| 12.62 | Free height between board faces at 15 / 15.24 / 16 mm pitch | 13.4 / 13.64 / 14.4 | mm | C | 1.6 mm board | Pitch − 1.6 |
| 12.63 | WE 12.5 OBC stack limit loads, axial / lateral / lateral per rod | 34.3 / 58.3 / 14.6 | N | C | 0.35 kg (`tcs.yaml`); 10 g, 17 g (E-02); four rods | 58.3/2 063.6 = 2.8 % = 0.35/12.378 |
| 12.64 | Ultimate lateral load; clamp force at μ = 0.10; per rod minimum / nominal | 109.4; 1094; 273.5 / 442.9 | N | C, A | × 1.875 (H6.2); [ASSUMPTION: μ 0.10, one slip plane]; scatter 35 %, relaxation 5 % (WE 7.1) | 273.5/(0.65 × 0.95) = 442.9 |
| 12.65 | Nut torque against slip; ratio of the vendor M3 torque (1.22 N·m) to it | 0.27; 4.6 | N·m; — | C, A | P = T/(K d), K 0.20 [ASSUMPTION], d 3 mm; [GOMSPACE-6U-MK2] | 442.9 × 0.2 × 0.003 = 0.266 |
| 12.66 | Unit tray, 6061-T6, PC/104 outline pinned at the four holes, 0.150 kg unit at the centre: f1 at 1.5 / 2.0 / 3.0 mm; plate mass | 124.7 / 189.5 / 339.5; 0.035 / 0.047 / 0.070 | Hz; kg | C, A | [ASSUMPTION: unit mass, illustrative]; Ritz solver of ch06_plates.py | Bare plate 426.1 / 568.1 / 852.2 Hz scales with thickness (ratio 1.333, 1.500) |

#### Problems (ch12_problems.py)

P1 37.5/45.0 bar, lines 45.0/120.0 bar. P2 23.50 bar gas, 234.2 cm³, 23.82 bar. P3 Δz 11.6 mm, z 12.0 mm, 17 % of Z
allowance. P4 5.24 mm, 1.73 mN·m. P5 0.060 N·m·s. P6 0.26 mm. P7 (80 mm bolt lines, as stated in the problem) 15.1 K Ti vs 5.5 K Al, ratio 2.7. P8 0.53 mm.

### Number log — Chapter 13 (`analysis/NUMBERS_ch13.md`)

### S1 — Number log, Chapter 13 (Structural test)

Run 2026-12-01. Scripts: `analysis/ch13_test_levels.py` (levels, tolerances, durations, sine burst, interface-force
prediction, notch), `ch13_signature.py` (synthetic signature sweeps, uses the model of `ch14_correlation.py`),
`ch13_problems.py` (problem answers and the sine-burst window; runs `ch13_test_levels.py`). Outputs in
`analysis/out/ch13_*.json`. Inputs from other chapters: Ch. 8 `out/ch08_dynamics.json` (WE 8.1 lateral modes and effective
masses); Ch. 9 (imager response, peak statistics, survey sweep) quoted from `NUMBERS.md` H5 and `out/ch09_*.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 13.1 | SpaceX MPE / MPE + 3 dB / GEVS workmanship | 5.57 / 7.87 / 6.79 | g rms | C | RPUG Table 4-6; GEVS Table 2.4-4 | NUMBERS H3.1–H3.3 |
| 13.2 | Envelope crossings (2 × MPE plateau vs workmanship) | 59.9 / 667.3 | Hz | C | 0.03 = 0.04 (f/80)^n; 0.03 = 0.04 (500/f)^n, n = 3/(10 log₁₀ 2) (rerun 2026-12-03, GEVS plateau fix) | Closed form on straight segments; numerical envelope agrees |
| 13.3 | EOSAT-1 protoflight envelope | 8.19 (8.1889) | g rms | C, X (E-03) | Breakpoints of 13.2 | Breakpoint integral 8.188901 vs trapezoid on the pointwise maximum (40 001 log points) 8.188901; bounds 7.87 < 8.19 < 10.40 (rerun 2026-12-03, GEVS plateau fix) |
| 13.4 | g rms at ECSS lower / upper band edge | 6.76 / 11.57 | g rms | C | ECSS-E-ST-10-03 Table 4-1: −1/+3 dB ≤ 1 kHz, ±3 dB above | Upper = 8.19 × √2 = 11.58 (all +3 dB) |
| 13.5 | Overall g rms tolerance ±10 % | 7.37–9.01 | g rms | C | Table 4-1 | Hand |
| 13.6 | Input velocity rms / displacement rms / 3σ p-p | 59.2 mm/s / 0.245 mm / 1.47 mm | — | C | Envelope ÷ ω², ÷ ω⁴ | Dimensional check |
| 13.7 | Survey duration 5–2000 Hz at 2 oct/min | 4.32 | min | C | E-04 | log₂(400)/2 |
| 13.8 | Survey displacement at 5 Hz, 0.25 g | 2.48 | mm peak | C | — | a/ω² |
| 13.9 | Sine protoflight axial / lateral (K_Q × MPE) | 1.75 / 1.875 | g | C | RPUG Table 4-2 (E-04), K_Q 1.25 | Product |
| 13.10 | Sine sweep 5–100 Hz at 4 oct/min | 1.08 | min | C | ECSS Table 6-6 | log₂(20)/4 |
| 13.11 | Sine displacement at 5 Hz, 1.75 g | 17.4 | mm peak | C | — | Ch. 2 WE 2.2: 1.4 g gives 13.91 mm; ratio 1.25 |
| 13.12 | Random run with ramp | 2.5 | min | C, A | [ASSUMPTION: −12/−6/−3 dB, 30 s each] | — |
| 13.13 | Shaker time per axis / campaign | 11.1 / 37.8 | min | C | 2 surveys + random; 3 axes + fixture survey | Hand: 3 × 11.14 + 4.32 |
| 13.14 | Imager cycles in 1 min | 18 000 | — | C | 300 Hz × 60 s | Ch. 9 ν₀T = 18 000; expected max 4.56σ, 200 peaks > 3σ (`ch09_random_response.json`) |
| 13.15 | Sine burst levels axial / lateral | 12.5 / 21.25 | g | C | K_Q × 10 g, × 17 g (E-02) | Product |
| 13.16 | Lateral amplification at 25 Hz (f₁ = 122.5 Hz, Q 10) | 1.043 → 22.2 g | — | C | Ch. 8 WE 8.1 | SDOF T(r) |
| 13.17 | Highest burst frequency for 5 % overshoot, lateral | 26.7 | Hz | C | f₁√(1 − 1/1.05) | Undamped approximation of T; Q-term negligible at r = 0.2 |
| 13.18 | Axial amplification at 25 Hz (300 Hz, Q 10) | 1.007 | — | C, A | [ASSUMPTION: lowest axial unit mode = imager mount 300 Hz, E-13] | — |
| 13.19 | Burst displacement axial / lateral at 25 Hz | 4.97 (9.94 p-p) / 8.4 | mm peak | C | — | a/ω² |
| 13.20 | Burst velocity axial | 0.78 | m/s | C | a/ω | — |
| 13.21 | Burst force axial / lateral | 2 501 / 4 251 | N | C, A | [ASSUMPTION: 8 kg test pod + adapter] | (12.40 + 8) × a |
| 13.22 | Stroke-limited lowest burst frequency, axial / lateral | 15.8 / 20.5 | Hz | C, A | 25 mm p-p stroke (Ch. 2 assumption) | √(a/d)/2π |
| 13.23 | Axial burst displacement at 10 Hz | 31.1 | mm peak | C | — | a/ω² |
| 13.24 | 3σ interface force SRSS, X Q10 / X Q25 / Y Q10 / Y Q25 | 2 233 / 3 515 / 2 943 / 4 631 | N | C | Ch. 8 modes; envelope; residual mass X 1.14, Y 1.51 kg | Effective masses + residual = 12.40 kg; Q25/Q10 modal ratio √2.5 = 1.58 |
| 13.25 | Lateral strength-test force | 2 584 | N | C | 1.25 × 17 g × 12.40 kg | Product |
| 13.26 | Ratios to 13.25 | 0.86 / 1.36 / 1.14 / 1.79 | — | C | — | — |
| 13.27 | Y notch (Q 10): bands / depth / notched g rms | 352–431 and 584–714 Hz / −1.33 dB / 8.07 g rms | — | C | Bisection on depth to SRSS = 2 584 N | Force factor 10^(−1.33/20) = 0.858 |
| 13.28 | Imager response (H5) | 13.73 g rms; 41.2 g 3σ; 444 N | — | C | NUMBERS H5 | Breakpoint envelope gives 13.73 at 300 Hz; H5 now uses the same flat 0.04 plateau (rerun 2026-12-03, GEVS plateau fix) |
| 13.28a | Imager response if the bracket meets the Ch. 8 allocation (384.7 Hz) | 15.5 g rms; 46.6 g 3σ; 503 N | — | C | Ch. 8 S1-X8-02; ASD 0.04, Q 10 | √(384.7/300) × 13.73 = 15.55 |
| 13.29 | Stiffness loss for 5 % frequency drop | 9.75 | % | C | 1 − 0.95² | — |
| 13.30 | Signature: imager mode before / after (15 % joint loss) | 294.9 → 280.9 Hz (−4.7 %); amplitude +41 % | — | C | Ch. 14 stick model, ζ = 0.05 | Rigid-base SDOF would shift 7.8 % (1 − √0.85) |
| 13.31 | Signature: largest-mass mode (49.8 % m_eff) | 219.4 → 216.3 Hz (−1.4 %); amplitude +11 % | — | C | Same | — |
| 13.32 | Imager-mode effective mass | 1.5 | % | C | `ch14_correlation.py` | Below the ECSS 10 % threshold |

Problems (`ch13_problems.py`): P1 8.90 / 8.90 / 6.29 g rms; P2 50 / 800 Hz; P3 survey 1.91 min, axis 4.82 min, total 16.4 min;
P4 −5.0 %, 9.8 %; P5 15 g, 32.7 Hz, 3.48 mm; P9 others 1 658 N, allowed 1 982 N vs 4 324 N, −6.8 dB.

### Number log — Chapter 14 (`analysis/NUMBERS_ch14.md`)

### S1 — Number log, Chapter 14 (Correlation and close-out)

Run 2026-12-01. Scripts: `analysis/ch14_correlation.py` (WE 14.1–14.2), `ch14_final_margins.py` (WE 14.3),
`ch14_handover.py` (WE 14.4), `ch14_problems.py` (problems, identifiability scan). Outputs `analysis/out/ch14_*.json`.
Inputs from other chapters: `out/ch05_beams.json` (box-beam EI, κGA, margins), `out/ch08_dynamics.json` (wing, imager and
propulsion-module oscillator frequencies; fixed-base modes; WE 8.4), `out/ch04_factor_chain.json`, `out/ch06_plates.json`,
`out/ch07_joints.json`, `out/ch13_test_levels.json`, `out/ch12_mass_properties.json`. **The test data are synthetic**: the
analysis model with joint stiffness factors k_r 0.45, k_θ 0.40, k_im 0.80, k_w 1.10, 2 % shape noise, 0.3 % frequency
noise, random seed 12.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 14.1 | Box beam EI / κGA (lateral X) | 1.93e4 / 2.04e6 | N·m² / N | C | Ch. 5 `box_x` | — |
| 14.2 | Nominal rail-end springs | 5e7 N/m; 2e4 N·m/rad | — | A | [ASSUMPTION: analyst's estimate of test-pod contact] | — |
| 14.3 | Fixed-base limit, first five modes | 122.46, 127.97, 268.79, 327.25, 567.40 | Hz | C | Springs → 10¹⁴ | Equals Ch. 8 WE 8.1 X model to all digits |
| 14.4 | Analysis modes (springs) | 117.2, 128.0, 219.2, 304.3, 514.4 | Hz | C | — | Each ≤ fixed-base value (softer support lowers frequencies) |
| 14.5 | Synthetic test modes | 118.8, 134.6, 202.7, 277.1, 480.4 | Hz | C (synthetic) | Factors above | — |
| 14.6 | Δf before update | −1.3, −5.0, +8.1, +9.8, +7.1 | % | C | — | — |
| 14.7 | MAC diagonal before update | 0.989, 1.000, 0.977, 0.991, 0.925 | — | C | 9 measured DOFs | MAC of identical vectors = 1 (P1 check 0.000 for orthogonal) |
| 14.8 | Effective mass fractions (analysis) | 0.372, 0.000, 0.498, 0.015, 0.027; sum 0.913 | — | C | Total 12.40 kg | Sum over all modes = 1 (Appendix C.4) |
| 14.9 | Max off-diagonal XOR before / after | 0.114 / 0.028 | — | C | Guyan-reduced analysis mass matrix | Diagonal terms ≥ 0.957 before, ≥ 0.999 after |
| 14.10 | Updated scale factors k_r, k_θ, k_im, k_w | 0.470, 0.161, 0.803, 1.106 | — | C | `scipy.optimize.least_squares` on 5 frequencies | True values 0.45, 0.40, 0.80, 1.10: three recovered within 4.5 %; k_θ unidentified |
| 14.11 | Updated frequencies / max Δf / min MAC | 118.9, 134.6, 202.6, 277.2, 480.5 / 0.11 % / 0.998 | — | C | — | rms residual 0.068 %, consistent with 0.3 % frequency noise and one residual degree of freedom (expected order 0.3 × √(1/5) = 0.13 %) |
| 14.12 | Sensitivity ∂ln f/∂ln k (Table 14.3) | see table; k_θ column ≤ 0.019 | — | C | Jacobian at start | Identifiability scan: k_θ 0.05–0.4 gives max |Δf| ≤ 0.33 %; ×2.0 gives 2.14 %; ×5.0 gives 4.27 % |
| 14.13 | Updated rigid-base imager frequency | 268.9 | Hz | C | 300 × √0.803 | — |
| 14.14 | Imager load ratio r | 0.947 | — | C | √(268.9/300), flat 0.04 g²/Hz plateau | Miles ∝ √f at constant ASD and Q |
| 14.15 | Final margins (Table 14.4) | e.g. rail end 35.64 → 42.97; strut 3.88 → 4.86; imager joint separation 1.23 → 1.83 | — | C | (1 + MoS) × 1.2 / r − 1 | Rail end equals Ch. 4 correlated value 42.97 computed directly |
| 14.15a | Wing hold-down update → wing frequency ratio / load ratio; tie line | 1.0515 / 1.025; +1.17 → +1.12 | — | C | √1.106; √1.0515; factor 2 on break (Ch. 11), no K_M | Margin falls because no K_M is released |
| 14.16 | Rail Y case with random-derived load | 35.87 → 31.38 (Phase B); 37.85 correlated | — | C | Ch. 13 ratio 1.139 | — |
| 14.17 | Max body angular acceleration about Z, deployed | 0.0127 | rad/s² | C | 4.0 mN·m / 0.3153 kg·m² | — |
| 14.18 | Wing root moment / hinge deflection | 1.11 mN·m / 0.22 mrad | — | C, A | Ch. 8 k_hinge 5 N·m/rad [ASSUMPTION of Ch. 8] | Wing inertia about Z axis × α = 1.61 mN·m, larger as expected |
| 14.19 | Deployed-wing mode / AOCS mode | 1.36 / 0.0127 Hz; 2.03 decades | — | C | Ch. 8 WE 8.4; `aocs.yaml` | — |
| 14.20 | Wing settling time constant / 3τ | 11.7 / 35.1 | s | C, A | [ASSUMPTION: ζ = 0.01] | Scales as 1/ζ: ζ = 0.004 gives 29.3 / 87.8 s (P8) |

Problems (`ch14_problems.py`): P1 MAC 0.997 and 0.000; P3 model 262.4 Hz, updated k₁ 3.36e7 N/m (0.840); P5 +0.38 and +0.28;
P8 29.3 s, 87.8 s.


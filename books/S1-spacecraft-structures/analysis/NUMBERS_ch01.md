# S1 — Number log, Chapter 1 (Structures in the life of a spacecraft)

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

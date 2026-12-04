# D3 Chapter 5 — number log

Script: `analysis/ch05_range_energy.py` (run 2026-12-01; output `analysis/ch05_range_energy.out.json`).
Data: NIST PSTAR/ESTAR/ASTAR tables fetched 2026-12-01 into `analysis/data/nist/` (default energy grids).
Labels: C calculated, E estimated, A assumed.

| # | Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|---|
| 5-1 | Bethe proton stopping, Al, 10 MeV (no shell/density corrections) | 34.28 (PSTAR 33.75, +1.6 %) | MeV cm²/g | I = 166 eV, Z/A = 0.4818 | Second route: PSTAR table value; difference consistent with the omitted shell correction (C) |
| 5-2 | Bethe, Al, 100 MeV | 5.687 (PSTAR 5.676, +0.19 %) | MeV cm²/g | as above | PSTAR (C) |
| 5-3 | Bethe, Si, 10 / 100 MeV | 35.16 / 5.849 (PSTAR 34.58 / 5.836; +1.7 % / +0.22 %) | MeV cm²/g | I = 173 eV | PSTAR (C) |
| 5-4 | EOSAT-1 wall areal density | 0.675 | g/cm² | 2.5 mm × 2.70 g/cm³ [X-1] | Dimensional (C) |
| 5-5 | Minimum proton energy to cross the wall (CSDA) | 21.9 | MeV | PSTAR Al range inverted at 0.675 g/cm² | Route 2: numerical integration of dE/dx from 21.9 MeV stops at 0.67497 g/cm² (C) |
| 5-6 | Same, projected range | 21.9 (R_p/R = 0.996) | MeV | PSTAR projected range | Detour factor ≈ 1 at this energy (C) |
| 5-7 | Minimum electron energy to cross the wall (CSDA) | 1.18 | MeV | ESTAR Al | CSDA overstates penetration (no scattering): upper bound on transmission (C) |
| 5-8 | Proton thresholds for 1 / 2.5 / 5 mm Al | 13.0 / 21.9 / 32.4 | MeV | PSTAR | Monotonic, range ∝ E^~1.75 (C) |
| 5-9 | Electron thresholds for 1 / 2.5 / 5 mm Al | 0.57 / 1.18 / 2.19 | MeV | ESTAR | (C) |
| 5-10 | Residual energy of a 50 MeV proton after the wall | 43.16 | MeV | range–energy | Route 2: step integration 43.157 MeV (C) |
| 5-11 | LET in Si: 50 MeV proton / residual 43.2 MeV | 0.00985 / 0.0110 | MeV cm²/mg | PSTAR electronic | Order check: 1/β² scaling (C) |
| 5-12 | Peak proton LET in Si | 0.549 at 0.055 MeV | MeV cm²/mg | PSTAR | (C) |
| 5-13 | Peak alpha LET in Si | 1.417 at 0.5 MeV | MeV cm²/mg | ASTAR | (C) |
| 5-14 | Charge per µm per unit LET in Si | 0.01037 | pC/µm per MeV cm²/mg | 3.6 eV/pair, ρ = 2.329 g/cm³ | ECSS-E-HB-10-12 eq. 15 gives 22.5 MeV/pC; ours 22.47 MeV/pC (C) |
| 5-15 | 40 MeV cm²/mg as charge density | 0.415 | pC/µm | 5-14 | (C) |
| 5-16 | Dose from 10¹⁰ p/cm² at 50 MeV in Si | 1579 (15.8 Gy) | rad(Si) | S_tot(Si, 50 MeV) = 9.86 MeV cm²/g | 1.602 × 10⁻⁸ × Φ × S hand calculation (C) |
| 5-17 | Same at 10 MeV | 5542 | rad(Si) | PSTAR | (C) |
| 5-18 | Energy absorbed by a 1 g die for 5-16 | 0.0158 | J | | (C) |
| 5-19 | Electron radiation yield in Al at 1 / 2 / 5 MeV | 0.0076 / 0.0145 / 0.0368 | — | ESTAR | (C) |
| 5-20 | Same in W | 0.060 / 0.099 / 0.190 | — | ESTAR | Ratio ≈ Z ratio (74/13 ≈ 5.7) at 5 MeV: 5.2 (C) |
| 5-21 | Critical energy (S_rad = S_col), Al / W | 50.8 / 10.6 | MeV | ESTAR | Scaling check: critical energy ∝ ~1/Z; Al/W ratio 4.8 against Z ratio 5.7 (C) |
| 5-22 | Energy stopped by 1 g/cm² of Al / W (CSDA), protons | 27.3 / 19.3 | MeV | PSTAR | Z/A lower in W (C) |
| 5-23 | Same, electrons (CSDA) | 1.66 / 1.26 | MeV | ESTAR | CSDA ignores scattering; real transmission through W is lower (C) |
| 5-24 | 50 MeV proton CSDA range in Al | 2.928 g/cm² (10.85 mm) | | PSTAR | (C) |
| 5-25 | Bragg peak / entry stopping ratio, CSDA | 45.4 | — | | CSDA artefact; with straggling 6.5 (5-26) |
| 5-26 | Same with Gaussian straggling σ = 1.2 % of range | 6.5 | — | figure script `fig_d3_05_3_bragg.py` | [ASSUMPTION: straggling width 1.2 % of range] (E) |
| 5-27 | Geometric nuclear mean free path, protons in Al | 110 | g/cm² | σ = π r₀² A^(2/3), r₀ = 1.2 fm | (E) |
| 5-28 | Probability of a nuclear interaction within the wall / within the 100 MeV range | 0.0061 / 0.087 | — | 5-27 | (E) |
| 5-29 | Residual energy and LET after the wall: 30 MeV | 18.6 MeV, 0.0214 MeV cm²/mg | | problem 5.7 | (C) |
| 5-30 | Same, 100 MeV | 96.1 MeV, 0.00601 MeV cm²/mg | | problem 5.7 | (C) |
| 5-31 | CSDA ranges in Al: protons 10/30/50/100 MeV | 0.1705 / 1.18 / 2.928 / 10.01 | g/cm² | PSTAR | (C) |
| 5-32 | CSDA ranges in Al: electrons 0.5/1/2/5 MeV | 0.226 / 0.555 / 1.224 / 3.092 | g/cm² | ESTAR | (C) |

# S1 — Number log, Chapter 3 (Materials and processes)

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

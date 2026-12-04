# S2 number log — Chapter 3 (Surfaces: absorptance, emittance and coatings)

Drafting pass 1, 2026-12-01. Scripts: `ch03_face_properties.py` → `ch03_face_properties.json`; `ch03_wing_plate.py` →
`ch03_wing_plate.json` (both import `ch02_orbit_flux.py`; < 5 s). Figure 3.1's schematic band averages are computed in
`figures/scripts/fig_S2_03_1_spectral.py`.

## Face properties and cells (`ch03_face_properties.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| ᾱ/ε̄ ±X, ±Y, +Z, −Z, wing front, wing back | 0.7102/0.8689, 0.7768/0.8626, 0.7620/0.8640, 0.2795/0.9140, 0.8844/0.85, 0.75/0.85 | [Calc] area weighting of tcs.yaml coatings | rounds to THERMAL_MODEL.md §3 table |
| Loaded-cell ᾱ_eff (BOL) ±X, ±Y, +Z, wing front | 0.554, 0.601, 0.591, 0.705 | [Calc] ᾱ − f_cell K/S | — |
| Temperature factor | 0.926 | [Calc] 1 − 0.002 (65 − 28) | — |
| K BOL / EOL / at cell terminals | 291.2 / 267.2 / 316.0 W/m² | [Calc] | K recomputed from factors 291.2; eps.yaml comments quote 292 and 267.9 (= 292 × 0.9175); the script's 267.2 = 291.2 × 0.9175 |
| η_el = K/S BOL / EOL / terminal | 0.2140 / 0.1963 / 0.2322 | [Calc] | — |
| α_eff cell BOL / EOL / terminal | 0.6960 / 0.7137 / 0.6778 | [Calc] | manual 03 "about a fifth": share 0.235 |
| Terminal − delivered Δα; extra heat per ±X face | 0.0182; 0.29 W | [Calc] | — |
| Two-wing BOL power at normal incidence | 69.9 W | [Calc] 2 × 0.120 × 291.2 | eps.yaml comment 70.1 W vs published 72 W class |
| Sun-normal plate T at α/ε = 1 | +120.46 °C (393.6 K) | [Calc] | exact (S/σ)^¼ |
| α/ε for +20 °C Sun-normal | 0.3077 | [Calc] σT⁴/S | −Z face 0.306, difference 0.0019 |
| Plate temperatures (marks in Fig 3.2) | Z-93 −15.1 / −11.0 °C; cells open 127.2 / 44.5; loaded 101.3 / 31.6; −Z face 19.5 / −1.2 (Sun-normal / nadir subsolar) | [Calc] | limiting cases α→0, ε→0 |
| Z-93 nadir plate orbit average | 209.4 W/m², −21.4 °C (β −31.2); 210.4 W/m², −21.2 °C (β −20.8) | [Calc] orbit flux routine | — |
| Net capacity at +20 °C (BOL; EOL α 0.22) | 175.8; 169.2 W/m² (−3.79 %) | [Calc] | — |
| EOL bracket (Table 3.2) | Δα 0.02/0.05/0.10 → ΔT island 0.485/1.208/2.402 K, ΔT body 0.338/0.843/1.678 K | [Calc] [ASSUMPTION: Δα bracket, X3 unsourced] | linearised ΔT body 0.339/0.847/1.693 K |
| Sensitivities | 0.240 K and 0.168 K per 0.01 Δα (island, body) | [Calc] | — |
| Baseline isolated island / body | +9.1 / +7.1 °C | [Calc] | simulator uncooled imager +10.9 °C [Sim] |
| MPPT outage +X | 3.431 W; G_local 2.024 W/K; ΔT 1.70 K local; 5.57 K body (both faces) | [Calc] | — |
| Problem 3.1 two-band α | 0.5095 | [Calc] Planck fractions from ch02 | — |

## Wing plate (`ch03_wing_plate.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Wing C, τ at 280 K | 963 J/K, 764 s | [Cfg]/[Calc] | — |
| Table 3.3 (q avg, steady noon/midnight, eq, min/mean/max) | nominal −31.2: 104.03 W, +62.1/−67.5, +20.8, −45.0/+15.3/+55.5; nominal −20.8: 110.24, +68.6/−67.5, +25.0, −45.5/+18.6/+62.2; hot −20.8: 117.41, +75.2/−62.4, +29.7, −43.1/+22.9/+68.8; cold −20.8: 104.53, +62.8/−71.7, +21.2, −47.6/+15.1/+56.6 °C | [Calc] explicit integration, 12 orbits × 3600 steps | exact radiative cooling 203.875 K vs numeric 203.863 K (0.012 K) |
| Electrical per wing | 19.30 W (β −31.2), 20.68 W (−20.8) | [Calc] | — |
| cos β | 0.855 / 0.935 | [Calc] | — |
| Sunlit arc at β −31.2 | 61.0 min | [Calc] | — |
| Mean below equilibrium (6 cases) | 5.2 … 6.8 K | [Calc] | sign expected from T⁴ convexity |
| Min vs simulator −52 °C | +7.0 K (nominal −31.2), +4.4 K (cold −20.8); 6.5 % / 4.1 % of 107.7 K swing | [Calc] | [Sim] range −52…+63 °C |
| Back-ε sensitivity (β −20.8) | ε_b 0.60/0.70/0.85/0.90 → min −35.9/−40.0/−45.5/−47.2, max +71.6/+67.6/+62.2/+60.5 °C | [Calc] | monotonic |

Assumptions: [ASSUMPTION: hinge boundary at 0 °C]; [ASSUMPTION: Δα bracket 0.02–0.10 for Z-93 pending X3].

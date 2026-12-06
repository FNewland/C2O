# NUMBERS — Chapter 8 (re-entry, demise and casualty risk)

Script: `analysis/ch08_demise_screen.py` (output `ch08_demise_screen.out.json` / `.out.txt`). Run 2026-12-03; about 12 s.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Atmosphere 0–120 km | CIRA-72 exponential table, mean | [C] | 00_baseline_check.py |
| Parent B for the final decay | 25.5 kg/m² (tumbling) | [D] | NUMBERS.md S1b |
| Start | 120 km, local circular speed, γ from circular decay rate | [D] | method |
| Break-up altitude | 78 km | [C] | ESSBHBU003 (Phase 0 assumption; observed 75–85 km) |
| Stagnation heating | q = k√(ρ/R_n) v³, k = 1.7415e-4 kg^0.5/m | [E] | form: SuttonGraves1971; constant: commonly used value for air `[ESTIMATE]` |
| Heat averaging | q_s × S/4 | [A] | `[ASSUMPTION: tested ×0.6 and ×1.4]` |
| Hot-wall factor | 1 − c_p,air T/h₀, h₀ = v²/2 + c_p,air × 250 K | [E] | method |
| Fragment C_D | 1.0 on S/4 | [A] | tumbling bluff body |
| Materials (ρ, c_p, T_m, h_f, ε) | Al 2700, 960, 855 K, 390 kJ/kg, 0.30; stainless 7900, 500, 1700 K, 270 kJ/kg, 0.35; Ti-6Al-4V 4430, 560, 1900 K, 390 kJ/kg, 0.30; glass 2500, 840, 1500 K, 0, 0.85; soft iron 7870, 450, 1810 K, 250 kJ/kg, 0.35 | [E] | rounded handbook values; glass treated with a single softening temperature |
| Former tank (WE 8.3 only; not in the baseline screen) | Al, 0.18 kg, 560 cm³ sphere | [A]/[C] | X-3; former prop.yaml |
| Flywheels | 4 × 0.10 kg steel discs; r from I = mr²/2 | [A]/[C] | X-5; aocs.yaml |
| Optics | 3 × 0.10 kg glass discs, 50 mm dia. | [A] | X-4 split `[ASSUMPTION]` |
| MTQ cores | 3 × 0.03 kg soft iron, 8 mm dia. | [A] | `[ASSUMPTION]` (EXTENSIONS_ch08 X-ch8-1) |
| Cells | 8 × 0.045 kg, steel can 0.008 kg, c_p 1000 | [A] | `[ASSUMPTION]` (X-ch8-2) |
| Ti tank variant | 1.0 mm (0.146 kg) and 2.0 mm (0.291 kg) walls | [A] | `[ASSUMPTION]` WE 8.3 |
| Population density | 8.2e9 / 5.10e8 km² = 16.08 /km² | [A] | `[ASSUMPTION: world mean; tools use gridded projections]` |
| Al mass for alumina bound | 4 kg | [A] | `[ASSUMPTION]` |

## Results

| Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|
| Speed at 120 km; γ₀; sink rate; ρ(120 km) | 7 832.0 m/s; −0.356°; 48.7 m/s; 2.44e-8 kg/m³ | — | `breakup_state`, `text_checks` | arcsin(48.7/7832) = −0.356° |
| State at 78 km; time 120 → 78 km | 6 725.8 m/s; −1.675°; 611.3 s | — | `breakup_state` | plausibility (shallow entry steepens) |
| Tank radius; Al wall | 51.1 mm; 2.03 mm | — | `geometry` | (3V/4π)^(1/3) by hand |
| Flywheel r; t; I check | 32.2 mm; 3.87 mm; 5.2e-5 kg·m² | — | `geometry` | reproduces aocs.yaml rotor inertia |
| Lens thickness; MTQ length | 20.4 mm; 75.8 mm | — | `geometry` | hand |
| Demise altitudes: tank, flywheel, glass, MTQ, cell, rail | 74.2, 68.7, 70.0, 75.0, 73.1, 75.0 | km | `screen` | — |
| β of parts (Table 8.1) | 21.9, 54.7, 56.1, 59.8, 42.0, 67.2 | kg/m² | `screen.*.beta_kg_m2` | m/(S/4) by hand |
| Heat to demise (Table 8.1) | 166.1, 97.0, 100.8, 27.9, 65.2, 184.6 | kJ | `screen.*.Q_demise_kJ` | m[c_p(T_m−300)+h_f] by hand (flywheel: 0.1 × (500 × 1400 + 270e3) = 97.0 kJ) |
| Nominal casualty area / E_c | 0 / 0 | — | `casualty` | — |
| Heating ×0.6: flywheel ratio; KE; A_c (4); E_c | 0.90; 43.7 J; 1.65 m²; 2.66e-5 | — | `heat_factor_sensitivity_*` | 26.6 % of limit |
| Heating ×1.4 | all demise | — | as above | monotonic |
| Benchmark steel flywheel threshold | demise ≤ 0.5 kg; survive ≥ 1.0 kg | — | `benchmark_steel_flywheel` | ESSBHBU003 "above 1 kg may survive" |
| Spheres Al: largest demising / smallest surviving | 15 cm, 4.77 kg (34.3 km) / 20 cm, 11.31 kg | — | `spheres` | ESSBHBU003 Al balance masses > 20 kg survive (screen more conservative) |
| Spheres steel / Ti: largest demising; smallest surviving | 6 cm (0.893 / 0.501 kg, 46.3 km); 8 cm (2.118 / 1.188 kg) | — | `spheres` | ordering Al > Ti ≈ steel as expected from T_m and ρ |
| WE 8.1 A_c; naive; 0.2 m² term | 2.265; 0.62; 1.097 | m² | `WE8_1` | A→0 limit 0.36 m² |
| Ti tank 1.0 mm: mass; ratio; v_t; KE; A_proj; A_c; E_c | 0.146 kg; 0.72; 16.8 m/s; 20.6 J; 0.00821 m²; 0.477 m²; 7.67e-6 | — | `WE8_3` | (0.6+√0.00821)² = 0.477; E = m²g/(ρ₀C_D A) = 20.6 J |
| Ti tank 2.0 mm: mass; ratio; KE; E_c | 0.291 kg; 0.82; 82.6 J; 7.67e-6 | — | `WE8_3.Ti_2mm` | KE ∝ m²: 20.6 × (0.291/0.146)² = 82 J |
| Ti E_c / 1e-4; / 1e-6 | 0.077; 7.67 | — | `text_checks` | hand |
| A_c limit for 1e-4; 1e-6; point fragments at 1e-4 | 6.22 m²; 0.0622 m²; 17.3 | — | `text_checks` | hand |
| P1: 1 kg flywheel r; t; S; A_proj; A_c | 69.4 mm; 8.4 mm; 0.0339 m²; 0.0085 m²; 0.479 m² | — | `P8_1`, `text_checks.P8_1_surface_m2` | hand |
| P6: A_c; E_c | 27.13 m²; 4.36e-4 | — | `P8_6` | 40 × 0.678 |
| Latitude: max; time / area poleward 60°; within 30°; 30–60° | 82.61°; 0.33 / 0.134; 0.333 / 0.500; 0.337 / 0.366 | — | `latitude`, `text_checks` | pdf normalisation 1.009 (numerical, singular end points) |
| Alumina upper bound per 4 kg Al | 7.56 | kg | `alumina_upper_bound_kg_per_4kg_Al` | 4 × 101.96/53.96 |

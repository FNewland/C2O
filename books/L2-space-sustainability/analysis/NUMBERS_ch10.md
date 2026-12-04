# Number log — Chapter 10 (capacity and footprint)

Script: `analysis/ch10_footprint.py` (output `ch10_footprint.out.json`), run 2026-12-03 (runtime about
3.5 min), imports `00_baseline_check.py` and `ch09_collision.py`. Figures: `fig_l2_10_2_footprint.py`,
`fig_l2_10_1_index.py` (both read the output JSON).

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| B (compliance lifetimes) | 77.9 kg/m² | [C] | prop.yaml |
| Drag area / collision area | 0.07 m² / 0.214 m² | [C] / [X-1] | NUMBERS N-1, S1a |
| Active phase | 2 yr | [C] | prop.yaml |
| Disposal perigee options | 390 km (NOM-014), 300 km | [C] / [A] | prop.yaml; option |
| Drag sail | 2.2 m², 0.285 kg | source | SSTSOA2026 (ARTICA class) |
| Sail mean projected area | half its area (tumbling) | [A] | random-orientation plate |
| Fragment B | 10 kg/m² | [A] | representative fragment |
| Horizon | 200 yr | source | ESAHealthIndex2025 |
| Effective >1 cm flux | 4.15 × 10⁻⁴ m⁻² yr⁻¹ | [E] | Chapter 9, C4a |
| P_disposal | 0.92 (0.90, 0.95, 0.99) | [X-6] / sensitivity | EOSAT1_EXTENSIONS |
| Constellation sizes | 100; 1 000 | [A] | examples |

## Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| F1a | ATP, A 0.07: natural mean/solmin; disposal mean/solmin | 0.487 / 1.130; 0.242 / 0.432 | m²·yr | F1_F2.ATP_A0p07_m2yr | reproduces NUMBERS H6a/H6b |
| F1b | ATP, A 0.214: natural; p390 | 1.487 / 3.455; 0.740 / 1.320 | m²·yr | F1_F2.ATP_A0p214_m2yr | hand 0.214 × (2 + L) |
| F1c | Reduction factors | 2.0 (mean); 2.6 (solmin) | — | ratios | independent of area |
| F1d | Post-mission ATP (0.214): natural; p390 | 1.059 / 3.027; 0.312 / 0.892 | m²·yr | F1_F2.post_mission_ATP | factor 3.4 = H6c |
| F1e | Active-phase ATP; share of p390 mean | 0.428; 57.8 % | — | derived.active_* | hand |
| F1f | Lifetimes p300; sail | 0.45 / 1.28; 0.27 / 0.77 | yr | F1_F2.lifetimes_yr | p300 matches ch06 perigee table (0.448/1.28) |
| F1g | Δv p390 / p300; difference | 34.32 / 59.93; 25.61 | m/s | F1_F2.dv_*, derived | p390 = H2; p300 = ch06 table 59.93 |
| F1h | B with sail | 4.25 | kg/m² | F1_F2.B_sail | 12.285/(2.2 × 1.314) |
| F1i | Sail mean area; ratio to bare | 1.31 m²; 6.1 | — | derived.sail_* | hand |
| F1j | ATP p300 mean/solmin; sail counted; not counted | 0.524 / 0.702; 0.783 / 1.442; 0.486 / 0.593 | m²·yr | F1_F2.ATP_A0p214_m2yr | hand |
| F1k | 1 cm impacts over life (Table 10.3) | 6.17 × 10⁻⁴; 3.07 × 10⁻⁴; 2.17 × 10⁻⁴; 3.25 × 10⁻⁴; 2.02 × 10⁻⁴ | — | F1_F2.expected_1cm_impacts | F × ATP |
| F1l | Tumbling disposal (B 25.5) solmin life; ATP | 1.36 yr; 0.72 m²·yr | — | F1_F2.tumbling_* | = NUMBERS S1d |
| F2 | Expected ATP with P_d 0.90/0.92/0.95/0.99, mean | 0.815 / 0.800 / 0.777 / 0.747 | m²·yr | F1_F2.expected_ATP_A0p214 | linear mix by hand; solmin 0.92: 1.491 |
| F3a | Fragment lifetime 513 / 390 / 800 km | 0.64 / 0.07 / 42.0 | yr | F3.tau_frag_* | 1/B scaling of circular lifetime |
| F3b | Index natural; disposal; ratio | 0.958; 0.491; 0.512 | m²·yr | F3.I_* | C ≡ 1 limit: 1.487 = F1b (check_C1_index_natural_mean) |
| F3c | Relative index P_d 0.90/0.92/0.95/0.99 | 0.561 / 0.551 / 0.537 / 0.517 | — | F3.relative_index_* | linear in P_d |
| F3d | Gain 0.90 → 0.99 | 7.8 % | — | derived | hand |
| F3e | flux × index natural | 3.98 × 10⁻⁴ | — | F3.flux_x_I_natural | — |
| F3f | Map (450–850 km): index natural, disposal, Δv to 390 km | see JSON (e.g. 800 km: 1 979, 34.2, 110.4 m/s) | — | F3.map_* | Δv at 513 interpolates 34.3 |
| F3g | 800 km vs 513 km: natural; P_d 0.92 vs baseline | 2 065; 359 | — | F3.map_ratio_* | — |
| F3h | 800 km, index P_d 0.90 / 0.99 | 4.26 | — | derived.index800_* | — |
| F3i | P_d for relative index 0.53 | 0.963 | — | derived | (1 − 0.53)/(1 − 0.512) |
| F4 | Constellation (Table 10.2) | derelicts 10/8/5/1 per 100; ATP 81.5/80.0/77.7/74.7; index sums 56.1/55.1/53.7/51.7; 1 000: 815/747, 561/517 | — | F4 | N × single values |
| F4b | 100-satellite 1 cm impacts, P_d 0.92 | 0.0332 | — | F4.N100_expected_1cm_impacts | 100 × F × 0.800 |
| D1 | Area ratio 0.214/0.07; solmin/mean natural ATP | 3.06; 2.32 | — | derived | hand |

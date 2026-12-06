# Number log — Chapter 12 (launch and life-cycle impacts)

Script: `analysis/ch12_lca_screen.py` (output `ch12_lca_screen.out.json`), run 2026-12-03, uses `sgp4`.
Figures: `fig_l2_12_1_boundary.py` (diagram), `fig_l2_12_2_screening.py` (reads the output JSON).
Data provenance is stated in the script header (Barker2024 Zenodo dataset 10.5281/zenodo.13136857;
GCAT satcat file dated 2026 Nov 27). The script embeds the extracted values so it runs offline.

## Inputs

| Input | Value | Label | Source |
|---|---|---|---|
| Falcon 9 propellant, stage 1 / 2 | 414 850 / 109 500 kg | source | Barker2024 dataset rocket_attributes |
| Falcon 9 stage 2 dry mass | 4 250 kg | source | same |
| Electron propellant (S1, S2, Curie) | 9 250, 2 100, 245 kg | source | same |
| Kerosene primary EIs | H₂O 340, CO 318, CO₂ 637, BC 22 g/kg | source | Barker2024 Table 1 |
| Transporter-4…-8 payload mass / count | 1 629/38; 1 698/51; 2 762/104; 2 167/48; 3 269/72 | source | GCAT2026 (sum of Mass, type P, per launch tag) |
| EOSAT-1 wet / dry | 12.378 / 12.0 kg | [C] | prop.yaml |
| Dispenser share | 5 kg (0, 10) | [A] | — |
| Ablation, Al fraction, NO fraction | payload 80 %, 40 %; upper stage 65 %, 70 %; NO 40 % of mass | source | Barker2024 Methods |
| Station power / control-centre share | 1, 2, 4 kW / 0.2, 0.5, 1.0 kW | [A] | — |
| Grid intensity | 0.03, 0.15, 0.5 kg CO₂e/kWh | [A] | bracket |

## Results

| ID | Quantity | Value | Unit | Key | Independent check |
|---|---|---|---|---|---|
| L1a | Falcon 9 propellant total | 524 350 | kg | L1.F9_propellant_kg | sum |
| L1b | EOSAT-1 mass share (5 kg dispenser) | 0.532–1.067 | % | L1.per_launch | T-6 by hand 17.40/2 762 = 0.630 % |
| L1c | Share with dispenser 0–10 kg | 0.379–1.38 | % | L1.mass_share_all_* | — |
| L1d | Allocated propellant | 2 787–5 594 (1 985–7 203) | kg | L1.prop_share_kg_* | share × 524 350 |
| L1e | CO₂ / CO / H₂O / BC (primary) | 1 776–3 563 / 886–1 779 / 948–1 902 / 61.3–123.1 | kg | L1.*_kg_nominal_range | EI × propellant by hand |
| L1f | Table 12.2 rows | see table | — | L1.per_launch | — |
| L1g | Per-payload propellant; ratio to mass allocation | 5 042–13 799 kg; 1.53–2.61 | — | L1.equal_* | ratio = EOSAT-1 mass / mean payload mass |
| L1h | Electron propellant; kerosene; CO₂ | 11 595; 11 350; 7 230 | kg | L1.electron_* | — |
| L1i | Electron / rideshare share | 2.1–4.2 | — | L1.electron_vs_rideshare_prop_ratio_range | — |
| L2a | EOSAT-1 ablated / Al / Al₂O₃ / NO / unablated | 9.6 / 3.84 / 7.26 / 4.8 / 2.4 | kg | L2 | stoichiometry 1.889 |
| L2b | Upper-stage share mass; Al₂O₃; NO | 22.6–45.4; 19.4–39.0; 9.0–18.1 | kg | L2.upper_stage_* | share × 4 250 |
| L2c | Upper-stage / EOSAT-1 alumina; total alumina | 2.7–5.4; 26.7–46.3 kg | — | P.upper_stage_over_*, P.alumina_total_* | — |
| L3a | Passes in 48 h | 103 | — | L3.passes_48h | orbit.yaml records 103 from sim/tools/pass_gap_analysis.py (independent code) |
| L3b | Passes per day; mean duration | 51.5; 7.4 min | — | L3 | — |
| L3c | Station-hours per year; any-station contact fraction | 2 312; 0.229 | — | L3 | — |
| L3d | Two-year energy low / mid / high | 8 131 / 18 015 / 36 030 | kWh | L3.ops_energy_kWh_2yr | hand: 2 × (2 312 × 2 + 8 766 × 0.5) |
| L3e | CO₂e range; mid | 244–18 015; 2 702 | kg | L3.ops_CO2e_* | — |
| L4 | Ops range factor; launch range factor | 73.8; 2.01 | — | P.ops_range_factor, P.launch_range_factor | — |
| P2 | Volume-allocated propellant (0.25 %); ratio to T-6 mass allocation | 1 311 kg; 0.40 | — | P.P2_* | — |
| P3 | Alumina from 100 kg demisable satellite | 75.6 | kg | P.P3_* | 100 × 0.4 × 1.889 |
| P8 | Tracking / control-centre kWh; CO₂e at 0.03 / 0.5; halving passes saves; grid factor | 9 248 / 8 766; 540 / 9 008; 4 624 kWh; 16.7 | — | P.P8_* | — |

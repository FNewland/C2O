# Changes — Chapters 13–16, appendices A–G, front and back matter (drafting pass, 2026-12-01)

One pass by the last drafting agent of the volume. Files written only under `books/D3-space-environment/` as listed;
no git operations; `sim/` and `books/kit/` read only.

## Written

| File | Words (wc) | Worked example and headline result |
|---|---|---|
| `chapters/13_geomagnetic_field_attitude.md` | ≈ 6 400 | IGRF-14 |B| 18.33–51.76 µT on the track; simulator dipole reversed in sign (mean angle 171.3°), 5.37 % strong, direction error 8.73° mean / 35.08° max (= degree-1 truncation); MTQ 2.93–8.28 × 10⁻⁵ N·m; residual torque ≤ 5.20 × 10⁻⁷ N·m; Z-axis momentum hardest to dump (field within 30° of Z 55 % of the day) |
| `chapters/14_drag_lifetime.md` | ≈ 6 100 | NRLMSIS 2.1 lifetimes from 505.8 km: 24.09 / 4.70 / 2.12 yr (F70/140/200), 9.91 yr on the SWPC forecast, 2.37 yr with S5's B = 21; drag make-up 7.50 m/s (median) / 10.65 m/s (upper quartile) over 2 yr vs 15.1 budgeted; May 2024 storm density × 2.83, 6.55 km along-track in 24 h; disposal 513 × 390 km from Aug 2028: 5.00 / 5.19 / 5.81 yr (median / low quartile / weak Cycle 26) |
| `chapters/15_meteoroids_debris.md` | ≈ 5 200 | Grün + NASA-90 screening, Cour-Palais BLE: PNP 0.938 (1.5 mm), 0.965 (1.88 mm), 0.983 (2.5 mm) over 2 yr; 3.11 mm for 0.99; ram face 61 % of risk; P(debris ≥ 1 mm) 0.0151 |
| `chapters/16_environment_specification_operations.md` | ≈ 5 300 | Space-weather response table; synthetic one-week SEU capture: SAA 2.29 % of time holds 34 % of upsets (z = 13.1 vs 0.6 for the simulator's uniform rate); memory-error FDIR chain 37.7 scrubs/day (52 %) at the worst-week rate |
| `chapters/00_front_matter.md` | ≈ 1 700 | Title page, preface, using the book with the C2O tools, conventions |
| `chapters/91_appendix_a_constants.md` … `97_appendix_g_findings_register.md` | ≈ 9 800 | A constants; B derivations; C tool validation cases (9 benchmarks open); D environment specification (generated); E glossary; F open data; G findings register |
| `chapters/99_back_matter.md` | ≈ 1 700 | About, Licence, Acknowledgement of generative AI, Colophon (modelled on O1) |

## Scripts (all run 2026-12-01)

`ch13_orbitlib.py` (shared: SGP4 track, WGS-84, own IGRF-14 synthesis, simulator dipole, NOMINAL frame, GFZ/SWPC
readers), `ch13_igrf14_coeffs.py` (data, from the NOAA coefficient file), `ch13_igrf_vs_dipole.py`,
`ch13_mtq_authority.py`, `ch13_problems.py`, `ch14_lifetime.py` (density cache `ch14_density_table.npz`),
`ch14_disposal.py`, `ch14_storm_drag.py`, `ch14_problems.py`, `ch15_mmod.py`, `ch15_problems.py`,
`ch16_swx_attribution.py`, `ch16_problems.py`, `ch16_spec_table.py` (writes Appendix D and the Figure 16.1 data),
`ch91_constants.py` (Appendices A and B values). Data used from `analysis/data/` (cached by Chapter 1): GFZ Kp/ap/F10.7
file, SWPC predicted solar cycle JSON.

Number logs: `NUMBERS_ch13.md`, `NUMBERS_ch14.md`, `NUMBERS_ch15.md` (tables generated from the JSON outputs by a
one-off generator run in this pass; rows R14.60 and R15.T1.88 appended after the final runs), `NUMBERS_ch16.md`.
New sources: `SOURCES_ch14.md` (ISED-SMSE-009-26 fetched; US-FCC-22-74 from L1/L2 verification;
EOSAT1_SERIES_BASELINE), `SOURCES_ch15.md` (NASA-MMOD-HB fetched and read; SPENVIS-ECSS-MET and SPENVIS-METDEB
fetched). Two web searches and five page fetches used in total.

Figures (200 dpi, `figures/out/`, scripts in `figures/scripts/`, style `tools/c2o_core` plotting):
fig_d3_13_1_igrf_vs_dipole, fig_d3_13_2_direction_error, fig_d3_13_3_mtq, fig_d3_14_1_decay,
fig_d3_14_2_lifetime_alt, fig_d3_14_3_storm, fig_d3_15_1_flux, fig_d3_15_2_faces, fig_d3_15_3_png,
fig_d3_16_1_trace, fig_d3_16_2_swx_timeline, fig_d3_16_3_attribution.

## Independent checks run

- Ch 13: own IGRF vs ppigrf (0.11 nT); −∇V vs B (< 10⁻⁶ nT); div B; degree-1 vs closed-form dipole (ratio 2);
  residual torque vs aocs.yaml comment and bound; MTQ torque at 30 µT vs aocs.yaml.
- Ch 14: CIRA-72 method reproduces prop.yaml (4.955 vs 5.0 yr; disposal 1.46/4.17 vs 1.5/4.2 yr); eccentric
  integrator at e = 0 vs circular (4.951 vs 4.955 yr); closed form +6.7 %; NRLMSIS 2.1 vs NRLMSISE-00 (0.894);
  LTAN-orbit average vs global mean over four seasons (0.949); along-track error closed form vs numerical.
- Ch 15: Earth-shielding sphere average vs closed form; Cour-Palais t/d = 3.2 vs handbook t/d = 3; ESA-SER2025
  particle-in-a-box vs NASA-90 (factor 1.74); t^-2.4 scaling.
- Ch 16: Poisson counts vs integrated rates; null case (uniform rate) shows no location signal; FDIR replay ratio.

## Design-review findings: final register (Appendix G)

Final identifiers D3-DR-01 … D3-DR-15 in chapter order. Mapping from provisional numbers:
01 ← 01 (Ch 1), 02 ← 21 (Ch 6), 03 ← 22 (Ch 7), 04 ← 23 (Ch 7), 05 ← 24 (Ch 8), 06 ← 40 (Ch 9), 07 ← 41 (Ch 9),
08 ← 50 (Ch 10), 09 ← 60 (Ch 11), 10 ← 61 (Ch 13, simulator field sign and B0), 11 ← 62 (Ch 13, aero density),
12 ← 64 (Ch 14, disposal perigee meets the 5-yr rule only on the median forecast), 13 ← 63 (Ch 14, prop.yaml NRLMSIS
cross-checks not reproducible), 14 ← 65 (Ch 15, small-debris collision probability vs ISED D6), 15 ← 66 (Ch 16,
memory-error FDIR chain). Chapters 13–16 use the final numbers; Chapters 1–11 still print their provisional numbers
(outside this agent's write permission) — the editor should apply the mapping.

## Plan deviations

- Ch 13: an own IGRF-14 implementation (`ch13_orbitlib.py`) is used, checked against ppigrf; no IRBEM needed.
  Problem on "500 nT storm perturbation" kept as an assumption, now supported by the ECSS electrojet statement that
  Chapter 2 cites.
- Ch 14: lifetimes start from the WGS-84 mean altitude 505.8 km and from 513 km side by side; Cycle 26 analogue
  (Cycle 24 shifted +22 yr) is an assumption; a 250 sfu sensitivity added for D3-DR-01. Figure 14.3 uses the May 2024
  storm. CelesTrak was unreachable (proxy); GFZ indices used throughout.
- Ch 15: ORDEM/MASTER not available; flux from the analytic Grün (ECSS) and NASA-90 (SPENVIS) models as screening
  tools, stated as such. Figure 15.1 shows NASA-90 debris vs Grün meteoroids instead of ORDEM vs MASTER; Figure 15.2
  shows perforations per face instead of impact directions. Directional model (horizontal, ±90° about ram) is an
  assumption. Wall material properties (6061-T6 BHN 95, Ct 5.1 km/s) are assumptions.
- Ch 16: simulator capture replaced by a synthetic Poisson capture built from the Chapter 7 rate (the simulator cannot
  produce position-dependent upsets, X-6). Appendix D generated by `ch16_spec_table.py`: 18 lines read from script
  outputs, 24 quoted from chapter text where no JSON key was readable.
- Appendix G (findings register) added; PLAN lists appendices A–F only. Appendix B is about 1 800 words (plan
  3 500).
- Figure file names use the PLAN's lowercase `fig_d3_…` (c2o_core's strict name check is uppercase-only; saved with
  `strict=False`).

## Observations for the editor (not findings)

- `obdh_basic.py` names the scrub command `OBDH_MEMORY_SCRUB` (func 60) while `tc_catalog.yaml` and `s19_rules.yaml`
  use `OBC_MEMORY_SCRUB` (func 51) — noted inside D3-DR-15.
- Ch 9 text says Chapter 2 explains the 513 / 505.8 km difference; it is Chapter 1 (§1.1.2).
- aocs.yaml gravity-gradient comment uses 3μ/R³·ΔI (4.5 × 10⁻⁷ N·m); the standard form 3μ/(2r³)ΔI sin 2θ gives
  2.2 × 10⁻⁷ N·m at 45°.
- X-9 is supported by D3-DR-11; X-6 by D3-DR-03 and the Chapter 16 attribution exercise.

## Open items

- Nine validation benchmarks open (Appendix C §C.7): SPENVIS trapped and SHIELDOSE-2, CRÈME/OMERE SEE rate, OMERE
  solar cells, WMM2025 test values, decay hindcast, DRAMA, ORDEM and MASTER sample cases.
- ISED's lower size bound for "small debris" (D3-DR-14) needs L1's interpretation.
- The disposal result (D3-DR-12) must be rerun after S5's drag-area ruling.

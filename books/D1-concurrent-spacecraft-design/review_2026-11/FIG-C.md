# FIG-C — print legibility of 25 matplotlib figures (antenna_pattern … mode_state_machine), EN + FR

Reviewer: FIG-C, 2026-11-27. Page: 6.14 × 9.21 in, 4.42 in text width. Every PNG is scaled to that width.
**Printed pt = fontsize × 4.42 / (PNG px / 200).** Targets: smallest text ≥ 6.5 pt, titles and axis labels ≥ 7.5 pt.
All of FIG-A's fixes are kept: no engineering number, gate position, curve or label meaning was changed.

**Method.** `review_2026-11/measure_fonts.py <names>` runs each generator (EN and FR). It records every `Text` actually drawn during `savefig`, reads the final PNG width after `bbox_inches="tight"`, and prints the printed size of the smallest text and of the titles and axis labels. It writes its PNGs to a temp dir. All 50 runs regenerate cleanly with `python3 make_all.py <25 names>` (50/50, no FR-MISSING). I looked at every final EN and FR PNG: no overlaps, nothing clipped, all text inside its box.

## The 25 figures

Widths are EN / FR in inches. "Min pt" is the smallest printed text over both languages, before → after. "Title pt" is the smallest printed axis label or plot title. Where marked \*, it is the figure title drawn as text. "—" means there is no title.

| Figure | Old width | New width | Min pt (old → new) | Title pt | Verdict |
|---|---|---|---|---|---|
| antenna_pattern | 7.82 / 8.02 | 5.20 / 5.20 | 4.7 → **7.2** | 8.5 | PASS |
| aocs_loop | 6.56 / 6.24 | 5.40 / 5.40 | 4.5 → **7.0** | — (box titles 7.8) | PASS |
| battery_dod | 7.46 / 7.46 | 5.06 / 5.24 | 5.0 → **7.2** | 8.4 | PASS |
| beta_eclipse | 8.16 / 8.16 | 4.99 / 4.99 | 4.3 → **7.5** | 8.9 | PASS |
| bom_tree | 7.45 / 7.45 | 5.72 / 5.72 | 4.8 → **6.6** | — (table, all text 6.6) | PASS |
| canadian_sector | 8.21 / 8.21 | 5.40 / 5.40 | 4.4 → **7.0** | 9.0\* | PASS |
| cds_envelope | 7.42 / 7.53 | 5.40 / 5.40 | 4.4 → **7.0** | — (view titles 7.8) | PASS |
| conops_timeline | 7.12 / 7.39 | 5.46 / 5.46 | 4.3 → **6.9** | 8.9\* | PASS |
| cost_funnel | 6.54 / 6.54 | 4.76 / 4.76 | 5.7 → **7.9** | 9.3 | PASS |
| cost_scurve | 6.62 / 6.62 | 4.99 / 4.99 | 4.5 → **7.1** | 8.9 | PASS |
| data_pipeline | 6.15 / 6.33 | 5.40 / 5.40 | 4.7 → **7.0** | — (segment labels 7.4) | PASS |
| data_volume | 7.68 / 7.76 | 5.44 / 5.51 | 3.9 → **6.8** | 8.0 | PASS |
| fdir_hierarchy | 7.42 / 8.40 | 5.40 / 5.40 | 4.2 → **7.0** | — (column heads 7.4) | PASS |
| fspl | 7.39 / 7.68 | 4.99 / 4.99 | 4.6 → **7.5** | 8.9 | PASS |
| ground_segment | 7.90 / 7.90 | 5.40 / 5.40 | 4.5 → **7.0** | — (block titles 7.4) | PASS |
| ground_track | 7.19 / 7.19 | 5.10 / 5.10 | 4.9 → **7.4** | 8.7 | PASS |
| gsd | 7.43 / 7.43 | 5.03 / 5.03 | 5.1 → **7.5** | 8.8 | PASS |
| hohmann | 5.72 / 5.72 | 5.72 / 5.72 | 7.0 → 7.0 (unchanged) | 9.3 | PASS (no edit) |
| j2_nodal | 7.59 / 7.59 | 5.03 / 5.03 | 5.2 → **7.5** | 8.8 | PASS |
| kepler_proof | 7.33 / 7.33 | 4.93 / 4.93 | 5.1 → **7.6** | 9.0 | PASS |
| licensing_timeline | 7.45 / 7.86 | 5.15 / 5.15 | 4.2 → **7.3** | 8.6 | PASS |
| lifecycle | 7.12 / 7.12 | 5.40 / 5.40 | 4.7 → **7.0** | 9.0\* | PASS |
| link_budget | 7.19 / 7.85 | 5.36 / 5.58 | 4.5 → **6.7** | 7.9 | PASS |
| mass_budget | 8.14 / 8.19 | 5.32 / 5.32 | 4.0 → **7.1** | 8.3 | PASS |
| mode_state_machine | 7.45 / 7.45 | 5.40 / 5.40 | 4.5 → **7.0** | — (state names 7.8) | PASS |

### What changed (layout only)
- **Plots** (antenna_pattern, battery_dod, beta_eclipse, cost_funnel, cost_scurve, data_volume, fspl, gsd, ground_track, j2_nodal, kepler_proof, link_budget, mass_budget):
  - figsize is now ≈ 5–5.3 in wide; annotations are 8.5 pt.
  - Long titles are wrapped onto two lines.
  - Some legends moved outside the axes (battery_dod, j2_nodal).
  - Two-panel figures are now stacked vertically: antenna_pattern, beta_eclipse, mass_budget.
  - cost_scurve: the distribution list now sits below the plot. The CBE call-out moved to the top left, and the reserve label sits right of P80.
  - data_volume: one label row per payload line.
  - link_budget: the minimum drawn bar is 2.5 dB wide so the 0.3–1.0 dB losses stay visible (values unchanged).
- **Diagrams** are redrawn on an inch grid with 8.5 pt text and `save(..., pad=0.05)`:
  - aocs_loop: same topology, re-flowed.
  - bom_tree: column grid tightened.
  - canadian_sector: two columns plus a full-width "End users" box.
  - cds_envelope: one axes. The side-view call-outs are in a right-hand column, with the end view below them. Both views are at the same scale.
  - conops_timeline: vertical list. data_pipeline: vertical flow with segment brackets.
  - fdir_hierarchy: narrower pyramid.
  - ground_segment: two columns on a vertical data bus.
  - licensing_timeline: task names written above the bars.
  - lifecycle: vertical, NASA gates on the left and ECSS gates on the right. The gate positions are identical to FIG-A's.
  - mode_state_machine: diamond layout; every transition and condition is kept. The Detumble and Nominal fault paths now share the right-hand rail.
- **French shrink factors removed.** I deleted the `(…, 0.9)` scale tuples in aocs_loop, canadian_sector, cost_scurve, conops_timeline, data_pipeline, data_volume and mode_state_machine. The French strings were shortened or wrapped instead.
- **English strings changed** (the French keys were updated to match, as single-entry edits):
  - Line breaks added in titles and notes: antenna_pattern, fspl, gsd, ground_track, j2_nodal, kepler_proof, data_volume, link_budget, cds_envelope note, fdir footnote, aocs footnote, bom notes, mode_state_machine Safe/Nominal texts and "station in view,\nlink up".
  - New box line breaks in aocs_loop: "Spacecraft\ndynamics", the actuator list and the sensor list.
  - bom_tree: "Electrical power (EPS)" → "Electrical power". The EPS prefix is already in the item ID. Headers "Lowest TRL" / "Longest lead (wk)" → "TRL (min)" / "Lead (wk)"; the footnote still states min/max.
- **French wording shortened** (same meaning):
  - fdir: three lines.
  - link_budget: three row labels.
  - cost_scurve: "réserve P50 → P80", "queue étirée à droite".
  - mode_state_machine: "télécommande sol seule".
- **Chapter captions and alt text updated for the new layouts (EN + FR):**
  - ch07: Fig 7.2 caption Left/Right → Top/Bottom, and the lead-in sentence at l.105 "(left)/(right)" → "(top)/(bottom)".
  - ch08: Fig 8.4 caption Left/Right → Top/Bottom.
  - ch04: Fig 4.4 alt text "Horizontal" → "Vertical", and the caption "written beneath it" → "written beside it".
  - Fig 12.1 ("Left, side view … Right, end view") is still correct.
- No ground-station dish is drawn in these 25 figures.

## Measurement of the other 25 (not edited)

Same method. Widths are EN / FR in inches; min printed pt is EN / FR.

| Figure | Width | Min printed pt | Flag |
|---|---|---|---|
| moe_mop_tpm | 6.47 / 6.47 | 5.81 / 5.81 | **< 6 pt** |
| n2_matrix | 5.29 / 5.38 | 6.01 / 5.92 | **< 6 pt (FR)** |
| ops_timeline | 6.64 / 6.73 | 5.99 / 5.91 | **< 6 pt** |
| orbital_lifetime | 5.85 / 5.85 | 6.80 / 6.80 | ok |
| pass_geometry | 5.46 / 5.46 | 7.29 / 7.29 | ok |
| pointing_tree | 6.41 / 6.66 | 6.21 / 5.97 | **< 6 pt (FR)** |
| power_modes | 5.44 / 5.44 | 7.31 / 7.31 | ok |
| propulsion_map | 5.74 / 5.71 | 6.55 / 6.57 | ok |
| rbd_wheels | 5.30 / 5.30 | 7.09 / 7.09 | ok |
| regulatory_framework | 6.43 / 6.43 | 5.84 / 5.84 | **< 6 pt** |
| requirement_hierarchy | 6.54 / 6.54 | 5.75 / 5.75 | **< 6 pt** |
| risk_matrix | 5.84 / 6.05 | 6.05 / 5.84 | **< 6 pt (FR)** |
| rw_momentum | 6.70 / 6.67 | 5.94 / 5.96 | **< 6 pt** |
| rw_pyramid | 6.18 / 6.18 | 6.08 / 6.08 | 6.0–6.5 |
| seh_processes | 6.18 / 6.18 | 6.44 / 6.44 | 6.0–6.5 |
| signal_noise | 5.61 / 5.61 | 6.70 / 6.70 | ok |
| solar_array | 5.35 / 5.35 | 7.44 / 7.44 | ok |
| system_v | 6.76 / 6.76 | 5.55 / 5.55 | **< 6 pt** |
| test_flow | 6.30 / 6.30 | 6.31 / 6.31 | 6.0–6.5 |
| thermal_balance | 5.62 / 5.62 | 6.69 / 6.69 | ok |
| thermal_schematic | 6.63 / 6.63 | 5.66 / 5.66 | **< 6 pt** |
| tid_altitude | 5.35 / 5.35 | 7.02 / 7.02 | ok |
| trl | 6.76 / 6.76 | 5.88 / 5.88 | **< 6 pt** |
| tsiolkovsky | 5.59 / 5.59 | 6.72 / 6.72 | ok |
| wbs_tree | 6.60 / 6.60 | 5.69 / 5.69 | **< 6 pt** |

**Below 6 pt (12):** moe_mop_tpm, n2_matrix (FR), ops_timeline, pointing_tree (FR), regulatory_framework, requirement_hierarchy, risk_matrix (FR), rw_momentum, system_v, thermal_schematic, trl, wbs_tree.
Another three are between 6.0 and 6.5 pt: rw_pyramid, seh_processes, test_flow.

The snapshot was taken at about 15:47. Several of these generators were being edited by another agent at the time.

## For the lead
1. My first measurement run of the other 25 wrote their PNGs in place from their generators as they stood then; `measure_fonts.py` no longer touches the book. Please rerun `make_all.py` for those 25, or have their owner do it, before the build.
2. The new layouts are taller. beta_eclipse, mass_budget, cds_envelope, mode_state_machine and ground_segment each print at about 5–5.4 in high, against a text block of about 7.6 in. Please check page breaks after the build.
3. bom_tree is the tightest figure at 6.6 pt. A wider column grid would need shorter item IDs.

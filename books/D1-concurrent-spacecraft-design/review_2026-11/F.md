# F — print legibility of the last 12 figures + Fig 5.1 alignment (EN + FR)

Agent F, 2026-11-27. The text width is 4.42 in. **Printed pt = fontsize × 4.42 / final PNG width (in).** Targets: smallest text ≥ 6.5 pt; titles and axis labels ≥ 7.5 pt.
I first ran `python3 make_all.py` for all 50 figures (100/100 OK). The 12 were then regenerated with `make_all.py <names>` (24/24 OK, no FR-MISSING) and measured with `review_2026-11/measure_fonts.py`. I looked at every EN and FR PNG: no overlaps, nothing clipped, all text inside its box. FIG-B's content fixes are kept, and no engineering number changed (except Fig 5.1, see below). `oer_style.py` was not touched.

## Results

Widths are EN / FR in inches. Min pt is the smallest printed text, EN / FR. "Title pt" is the smallest axis label or plot title. Where marked \*, it is the largest heading drawn as text.

| Figure | Old width | New width | Min pt old (EN / FR) | Min pt new (EN / FR) | Title pt new | Verdict |
|---|---|---|---|---|---|---|
| moe_mop_tpm | 6.47 / 6.47 | 5.45 / 5.40 | 5.81 / 5.81 | **6.90 / 6.96** | 7.7\* | PASS |
| n2_matrix | 5.29 / 5.38 | 5.00 / 5.00 | 6.01 / 5.92 | **7.51 / 7.51** | 8.8 | PASS |
| ops_timeline | 6.64 / 6.73 | 4.94 / 4.94 | 5.99 / 5.91 | **8.05 / 8.05** | 8.5 | PASS |
| pointing_tree | 6.41 / 6.66 | 5.33 / 5.58 | 6.21 / 5.97 | **7.46 / 7.14** | 7.9 / 7.5 | PASS |
| regulatory_framework | 6.43 / 6.43 | 5.40 / 5.40 | 5.84 / 5.84 | **6.96 / 6.96** | 7.8\* | PASS |
| requirement_hierarchy | 6.54 / 6.54 | 5.40 / 5.40 | 5.75 / 5.75 | **6.96 / 6.96** | 7.8\* | PASS |
| risk_matrix | 5.84 / 6.05 | 4.83 / 4.92 | 6.05 / 5.84 | **7.78 / 7.63** | 8.7 / 8.5 | PASS |
| rw_momentum | 6.70 / 6.67 | 4.34 / 4.34 | 5.94 / 5.96 | **9.16 / 9.16** | 9.7 | PASS |
| system_v | 6.76 / 6.76 | 5.41 / 5.41 | 5.55 / 5.55 | **6.94 / 6.94** | 8.2\* | PASS |
| thermal_schematic | 6.63 / 6.63 | 5.40 / 5.40 | 5.66 / 5.66 | **6.96 / 6.96** | 7.8\* | PASS |
| trl | 6.76 / 6.76 | 5.40 / 5.40 | 5.88 / 5.88 | **6.96 / 6.96** | 8.2\* | PASS |
| wbs_tree | 6.60 / 6.60 | 5.40 / 5.40 | 5.69 / 5.69 | **6.96 / 6.96** | 7.8\* | PASS |

## What changed (layout only, unless stated)

Most diagrams are now drawn on an inch grid at 5.3 in. Body text is 8.5 pt, headings 9–9.5 pt, and the figures are saved with `pad=0.05`.

- **moe_mop_tpm**: the same vertical chain, narrower. The examples and owners are rewrapped to 3–4 lines.
- **n2_matrix**:
  - The row labels at the left are removed; the diagonal names each row. The title now says "read from row → to column".
  - The matrix is larger, the diagonal text is 8.5 pt, and the legend is in 3 columns.
  - FR: "Payload" is now "Charge\nutile".
  - Caption 8.3 is still correct.
- **ops_timeline**:
  - The phase names are written in bold beside their bars, so the y tick labels are gone. The nominal bar is taller so that it holds its own 3-line label.
  - The month marks are kept.
- **pointing_tree**: the group RSS values moved from inside the plot to a legend below it. The x range is now 0–64 (it was 0–94). The values are unchanged: 13.3 / 24.3 / 39.1 / 47.9 m°.
- **regulatory_framework**: the same hub-and-spoke layout and the same six federal and three international bodies. Only the box text is rewrapped.
- **risk_matrix**:
  - The risk key is now one column. The band legend is one row.
  - The R-ID discs are larger (8.5 pt).
  - FR: "Catastro-\nphique".
- **rw_momentum**: the disturbance names are now written above the bars instead of as y tick labels, so both panels share a narrow left margin.
  - Caption 10.4 changed: **Left/Right → Top/Bottom** (EN + FR). FIG-B had already stacked the panels; the caption was stale.
- **system_v**: the same V layout, redrawn at 5.3 in. The traceability note sits under the title.
- **thermal_schematic**: the hot-case and cold-case boxes moved from the right to below the Earth, and the Earth is clipped at the frame. The fluxes are unchanged (1361 / 1408 / 240 / 200 W/m², albedo 0.30 / 0.35).
- **trl**: the ladder labels are wrapped. The group notes are rewrapped, and their FR text is shortened, e.g. "En exploitation : l'héritage en vol guide le choix".
- **wbs_tree**: redrawn as an **indented tree**. Each Level-1 element has a bar for its cost share, and 5.1–5.8 are listed under 5.0. The percentages are unchanged and still sum to 100 %. Caption 16.2 ("as a tree… expanded") is still correct.
- **i18n_fr_strings.py**: each edit replaced only the entries of one of these figures. Every new English key has a French entry.

## Fig 5.1 ↔ §5.6.1 (DECISIONS ruling 12)

I changed the figure, not the text, so that it matches the §5.6.1 worked example:

- **Need:** "Monitor crop health across the Canadian prairies with weekly updates".
- **MR-001:** NDVI-capable imagery, GSD ≤ 10 m, revisit ≤ **7 days** over 49–54° N, 100–115° W. It was 5 days.
- **SR-PL-001:** RED (630–690 nm) and NIR (760–900 nm) bands. It said GSD at nadir.
- **SR-AOCS-001:** ≤ **0.5°** (3σ). It was 0.1°.
- **SR-LINK-001:** ≥ **2 GB per day** to a Canadian ground station. It was 5 GB/day.
- **SSR-AOCS-001a:** ≤ **30 arcsec**, with no 3σ, as in the text. It was 5 arcsec (3σ).
- **SSR-PL-001a** (≥ 80 mm) and **SSR-LINK-001a** (≥ 2 W X-band) were already correct.
- A footnote now says that SR-PWR-001 is not drawn.

The Fig 5.1 caption is updated in EN and FR (only that line): it now names the §5.6.1 3U EO CubeSat, says the IDs and values are the same, and says SR-PWR-001 is not drawn. The level labels are now "Mission/System/Subsystem/Component level", following §5.4.2.

## For the author / lead

1. **§5.6.1 has one internal inconsistency in the text.** SSR-PL-001a (aperture ≥ 80 mm) is tagged "[Derived from GSD + altitude]". But its parent, SR-PL-001, is now a spectral-band requirement; GSD appears only in MR-001. The figure follows the text, so the arrow runs SR-PL-001 → SSR-PL-001a. Two possible fixes: add a GSD system requirement such as "SR-PL-002: GSD ≤ 10 m at nadir", or re-tag the derivation. This is R1's chapter, so I did not edit it.
2. **Taller figures — please check page breaks after the build.**
   - requirement_hierarchy, moe_mop_tpm, wbs_tree, risk_matrix and thermal_schematic now print at about 5.0–6.3 in high.
   - The tallest is risk_matrix: about 6.4 in printed, because of the one-column risk key.
   - The text block is about 7.6 in.

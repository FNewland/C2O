# FIG-B — figure review (matplotlib moe_mop_tpm … wbs_tree; inline SVGs ch 01–11)

Size criterion used: the book trim in `build_oer.py` is now 6.14 in with 0.86 in margins, so the text width is **112 mm** (narrower than the brief's 125 mm). Every figure was resized and/or restyled so its smallest text is ≈ 6.5 pt or more at 125 mm (≈ 6 pt at 112 mm); most are 7–8 pt. The inline SVGs were redrawn on viewBoxes ≤ 574 units wide with fonts ≥ 12 units (about 7.3 pt at 112 mm). Before this, fonts were 4–6 pt.

## A. Matplotlib figures (both languages regenerated with `make_all.py`; 50/50 runs OK, no FR-MISSING)

| Figure | Problem found | Evidence / check | Action |
|---|---|---|---|
| moe_mop_tpm | 5.3 pt text; heading ran past the axes | audit | FIXED: re-laid-out at 6.3 in, wrapped text, owner line placed under each example; FR wraps |
| n2_matrix | 4.9 pt text; legend beside the matrix; FR column headers collided, "Télécom" ran past its cell | render | FIXED: legend moved below, headers rotated 35°, diagonal text 7.2 pt. Interface content checked against Table 8.2 and the text: OK |
| ops_timeline | grid lines ran through the annotations; 5.3 pt text | render | FIXED: x-grid off, text wrapped with white backing, 6 in wide |
| orbital_lifetime | **Wrong physics.** It plotted the linear rule of thumb (h−200)/30·(m/A)/50: about 6.7 yr at 400 km and only 27 yr at 1000 km. That contradicts §7.3.3, which gives about 0.76 yr at 400 km and about 5 yr at 500 km. The labels also sat on the legend and curves | recomputed with the §7.3.3 drag method, τ = ∫B/(ρ√(μa))dh, mean solar activity (2.8e-12 at 400 km, 5e-13 at 500 km). For B = 60: 0.67 yr at 400 km, 4.1 yr at 500 km, 21 yr at 600 km, 90 yr at 700 km. This matches the §7.3.2 table | FIXED: new model and curves for B = 15/30/60/120 kg/m²; caption 3.2 updated EN+FR |
| pass_geometry | **Wrong shape.** Elevation was drawn as a cosine of time, so the ≥ 30° window was about 5.7 min. AOS sat at t = 0.25 min on a "time from AOS" axis. The legend crossed the LOS line | spherical-Earth geometry for 450 km with a 60° peak: 8.5 min above 5°, **2.9 min** above 30° | FIXED: true profile, AOS at 0, labelled 2.9 min window |
| pointing_tree | 4.4 pt text; a grid line ran through the group labels | RSS values recomputed: 13.3 / 24.3 / 39.1 / 47.9 m° (OK) | FIXED: 5.4 in, shorter row names (EN+FR) |
| power_modes | 5.2 pt text; the legend sat on the generation fill | energy balance checked: 28 W × 60 min covers about 1200 W·min of load. OK | FIXED: in-plot labels, legend below, 6 in |
| propulsion_map | annotations overlapped the warm-gas and green-monoprop regions; 5.5 pt text | propellant masses recomputed: 1.05 / 0.249 / 0.048 kg (OK) | FIXED: relabelled, 6 in; FR "kg de gaz / d'ergol" |
| rbd_wheels | 5.7 pt text | 0.98³ = 0.941; 3-of-4 = 0.9977 (OK) | FIXED: stacked vertically, 5 in |
| regulatory_framework | **Content errors:** the RSSSA was shown under ISED, but GAC administers it ([GAC RSSSA guide](https://international.gc.ca/world-monde/issues_development-enjeux_developpement/peace_security-paix_securite/RSSSA-guide-LSTS.aspx?lang=eng)). The Controlled Goods Program was shown under GAC, but PSPC runs it (as the chapter's own table says). Transport Canada was "no statute yet" although Bill C-28 is in the text. Text was 5.6 pt | §2.5 table | FIXED: new layout with six federal bodies; caption and alt text 2.2 updated EN+FR ("six federal bodies") |
| requirement_hierarchy | connector labels were cut by lines; the note crowded the level labels; 5.6 pt text | — | FIXED: new layout with level headings in the gaps |
| risk_matrix | 5 colour tiers versus the 4 bands in §15.2.3; white text on yellow; plotted R1–R6 risks that appear nowhere in the text | §15.2.3/§15.2.4 | FIXED: 4 bands, dark text on light cells, plots the 9 risks of the §15.2.4 table; caption 15.1 updated EN+FR |
| rw_momentum | 4.1 pt text (10.3 in wide); the micro-wheel label sat on the curve | 1.5 µN m × 5677 s = 8.5 mN m s per orbit (OK); torques match §10.2 | FIXED: stacked panels, shorter labels |
| rw_pyramid | Greek letters showed as tofu (fixed by the lead in oer_style); 4.7 pt text; "w4" label sat on its arrowhead | D-matrix columns and pyramid geometry checked | FIXED |
| seh_processes | 5.3 pt text | 17 processes and grouping match NPR 7123.1 | FIXED: auto-height bands; System Design in one column so FR fits |
| signal_noise | the coded curve was labelled "conv + RS ≈ 5 dB", but §11.6.2 gives 7.5 dB for concatenated coding (5.5 dB convolutional) at 1e-6; the legend covered curves | BPSK 1e-6 at 10.5 dB; 8-PSK (Gray, factor 2/3) 1e-5 at 13.0 dB; NC-FSK 13.4 dB (OK) | FIXED: convolutional (5.5 dB) and concatenated (7.5 dB) curves, gain arrows that end on the curves, legend below; caption 11.4 updated EN+FR |
| solar_array | 4.4 pt text; raw "η_cell" strings | 16.0 W → 0.0525 m² at 23° (OK) | FIXED: stacked panels, mathtext |
| system_v | 4.5 pt text; trace lines stuck out past the boxes; the integrate arrowhead was hidden | left/right level pairing OK | FIXED: 6.6 in redraw |
| test_flow | 5.3 pt text | levels match §14.2.2 / §14.3.4 | FIXED: 6 in redraw |
| thermal_balance | caption said white paint is "well below" the band, but it sits at −39 °C, at the band's edge; coatings did not match the §9.4.6 table (Chemglaze 0.95/0.85, machined Al 6061, aluminised Kapton); the note said polished Al α/ε 5–9, while the table says 2.5–4; Earth IR was 230 versus 240 W/m² in §9.4.2 | recomputed T for each table coating | FIXED: table coatings incl. gold tape (x-axis to 7), q_IR = 240 (eclipse line −59 °C); caption 9.6 rewritten EN+FR |
| thermal_schematic | Earth-IR arrow and albedo arrow ran into the labels; 6.1 pt text; perihelion flux | lead/REF-2: 1408 W/m² | FIXED: layout and fonts; **1414 → 1408 W/m²** EN+FR (no 1322 in my figures) |
| tid_altitude | the title said "trapped-proton" dose although behind 1 mm Al it is a total dose; the legend lay over the 600 km line | curve matches the §7.6.1 table by construction | FIXED: title "Total ionising dose … (illustrative)", framed legend |
| trl | 5.2 pt text | definitions match NPR 7123.1 App. E | FIXED: 6.6 in redraw |
| tsiolkovsky | **"LEO → GTO injection ≈ 1.5 km/s" is wrong** (≈ 2.4 km/s from 300 km); 1.5 km/s is GTO → GEO circularisation; legend sat over the 100 m/s line | vis-viva | FIXED: relabelled "GTO → GEO circularisation (~1.5 km/s)"; legend below; mathtext m₀/m_f |
| wbs_tree | Level-2 labels overflowed their boxes and overlapped the numbers | Level-1 shares sum to 100 % | FIXED: Level-2 shown as a two-column panel |

## B. Inline SVGs (EN + FR, edited only inside `<svg>` and captions)

The book CSS rule `.inline-svg svg text { font-family: Montserrat }` **does not reach SVG text in WeasyPrint**. The renders came out in the system fallback font (Inter). I now set `font-family: Montserrat, sans-serif` on each `<svg>`. All nine diagrams were rebuilt at width 540–574 with Montserrat and fonts ≥ 12.

| Diagram | Problem | Action |
|---|---|---|
| Ch 01 Fig 1.3 recursion | 4.6 pt text; "17 SE processes" text overlapped the oversized arrowhead | FIXED: redrawn |
| Ch 03 Fig 3.1 ECSS hierarchy | 3–4 pt text; **"ECSS-E-ST-10C = … Level C" is wrong**: the final letter is the issue; ST/HB shown under some branches only; M-ST-10C title wrong (it is "Project planning and implementation") | FIXED: four branch columns, a document-types box (ST/HB/TM/AS, final letter = issue); caption 3.1 EN+FR |
| Ch 04 Fig 4.2 need → design | arrow markers rendered as half-triangles; 5 pt text | FIXED: redrawn (content unchanged) |
| Ch 06 Fig 6.1 decomposition | "Bridges the gap" floated loose; child links missed their boxes | FIXED: redrawn, "TTC" → "TT&C" |
| Ch 07 Fig 7.1 orbit geometry | **Geometrically wrong:** *i* drawn as a vertical line from Earth's centre; Ω arc not measured from the vernal equinox; satellite off the orbit; labels overlapped | FIXED: computed 3-D projection (i = 52°): equatorial plane, γ direction, line of nodes, AN/DN, Ω arc from γ to AN in the equatorial plane, *i* arc at AN between the planes, direction of motion; caption 7.1 EN+FR |
| Ch 08 Fig 8.1 segments | link labels sat on the lines; no arrow directions | FIXED: arrows deploy/RF ↔/data |
| Ch 08 Fig 8.2 block diagram | EPS had no data link to the OBC; no legend; structure label crossed the frame | FIXED: EPS–OBC link, legend (power bus / feed / data / structure) |
| Ch 09 Fig 9.1 EPS | "switched lines" header overlapped the loads; 4.6 pt text | FIXED: redrawn |
| Ch 11 Fig 11.1 link chain | 3.5 pt text in a 800 × 200 strip | FIXED: two-row chain with real subscripts |

## C. Text impact — for the lead to reconcile (not edited by me)

1. Ch 3 §3.6.4: the "Key equation" rule of thumb is still given (§7.3.3 already calls it wrong by more than 10×). Fig 3.2 no longer uses it. Problem 6(c) answer is now ≈ 515 km for the 3U case (B ≈ 61). Ch 21 l.124 calls "the lifetime chart of Figure 3.2" a first screen alongside the rule; the chart is now physics-based.
2. Ch 3 §3.6.4 says "B ≈ 61 kg/m² … re-enter within ~1–3 years" at 400 km, but §7.3.3 gives 3 months to 2 years.
3. Ch 9 l.214 says the nomograph gives the "required EOL array area"; it gives array area from BOL power.
4. Ch 7 §7.6.1 TID table (5–10 krad/yr at 500 km behind 2 mm Al) looks high next to typical AP-8/AE-8 estimates (≈ 1–3 krad/yr). Fig 7.5 follows the table. Author's call.
5. Ch 5: Fig 5.1 uses different values (0.1°, 5″, 5 GB/day, 5 days) from the §5.6.1 worked example (0.5°, 30″, 2 GB, 7 days) for the same requirement IDs.
6. Ch 4 Fig 4.2 and §4.2 table: a 15 cm aperture cannot fit a 3U (and §5.6.1 asks ≥ 80 mm). This is fine if the "dedicated CubeSat" is 6U/12U; otherwise use 9 cm.

## D. Tooling notes

- `render_svg.py` tags French output with `/fr/` only when given absolute paths; with relative paths the FR renders overwrite the EN ones.
- `oer_style.py`: no further change needed (the lead's DejaVu fallback fixed the Greek tofu).
- `build_oer.py`: the `.inline-svg svg text` font rule is ineffective (see B).

## Author judgement

- Fig 7.1 is drawn for i = 52° for clarity (SSO is 97.4°); swap if preferred.
- Fig 10.3 keeps a "thruster minimum impulse" term although EOSat-3U has no propulsion (the caption says generic small satellite).
- TRL 7 wording follows NASA ("in space"); ISO 16290/ECSS allows "operational environment" on the ground.
- Fig 15.1 now shows the §15.2.4 risks R1–R9; the old R1–R6 set had no counterpart in the text.

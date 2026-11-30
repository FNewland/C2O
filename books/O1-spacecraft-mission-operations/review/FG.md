# FG — figure agent report (Book 2, *Spacecraft Mission Operations*)

Agent FG, 28–29 Nov 2026. Scope: the 42 `**Figure N.M**` slots and the one PHOTO slot in `chapters/01–19`. Chapters were not edited (E1 owns them); insertion instructions are in `figures/MAP.md`.

## Summary

| Item | Result |
|---|---|
| Figures drawn | 41 of 42 (Fig 6.2 is a screenshot composite: author to supply) |
| Photo slot | Author to supply (Cyber Range photos); shot list in MAP.md |
| Outputs | 82 PNGs at 300 dpi in `figures/out/` (EN + `_fr`), 18 MB |
| Scripts | `figures/fig_b2_NN_M_*.py` (one per figure), shared `figures/b2_common.py`, runner `figures/make_all_b2.py`, French strings `figures/i18n_fr_b2.py` |
| House style | Book 1's `oer_style.apply_style()` (Montserrat, DejaVu Sans fallback for Greek and symbols, Okabe–Ito palette) and the `oer_diagram` convention (5.3 in drawing width, printed at 4.42 in, scale 0.834; body 8.5 pt → 7.1 pt) |
| Smallest printed text | 6.5 pt in every figure, EN and FR (no text below the floor) |
| Automatic audit | 82/82 runs clean: no text below 6.5 pt, no text–text overlap, no text out of its box or crossing a box edge, nothing off the canvas |
| French | European French, glossary of App D and the card renderer's position names; 654 strings, all translated (the runner fails on any FR-MISSING) |
| Data | Config read-only; geometry from the repository propagator; Fig 8.2 from a real run of the simulator's planner |

## How the checks were done

**Size.** Every figure is drawn exactly 5.3 in wide and saved without a tight bounding box, so the printed scale is exactly 4.42/5.3 for all of them (Book 1's `measure_fonts.py` computes the same factor from the PNG width). `b2_common.save()` asserts the width.

**Smallest text, overlaps, boxes.** `b2_common.check()` records every Text actually drawn (the same draw-hook method as Book 1's `measure_fonts.py`) and, for each figure and language, tests: printed size of the smallest string ≥ 6.5 pt; pairwise intersection of all drawn string boxes; each string that sits in a box lies at least 4 px inside it (300 dpi); no string straddles the edge of a box it is not in; nothing leaves the canvas. Results per run are in `figures/out/checks/<name>[_fr].json`; any failure prints `CHECK-FAIL` and fails `make_all_b2.py`. Background bands, map discs and visibility circles are exempted explicitly (`_no_contain`).

**Looking.** Every English figure was rendered and inspected by eye after its last change; French was inspected for the denser figures (2.1, 2.2, 2.4, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 7.1, 12.1, 17.2, 17.3, 18.1, 19.3) and the rest rely on the automatic audit. Things the audit cannot see (a leader line crossing a label, an arrow passing behind text) were fixed by eye.

**Dish orientation.** No figure draws a ground-station dish. Stations appear as labelled boxes (2.4, 4.1), triangles pointing up on the maps (9.1, 10.1), or names on timelines. The rule is therefore met trivially; if a later edit adds dish icons they must open upward.

**Numbers.** Every number in a figure is either read from the configuration at run time (and asserted where the chapter quotes it), computed with the repository's own code, or copied from a chapter table that cites the configuration. Per figure:

| Fig | Numbers | Source (all paths under `sim/configs/eosat1/` unless stated) | Matches chapter |
|---|---|---|---|
| 1.1 | none (reviews, phases) | Table 1.1, Table 12.3 | yes |
| 2.1 | bus 0.100×0.226×0.366 m (drawn to scale), ST2 45°, β −21° to −31° | geometry.yaml; NUMBER_LOG β −31.2 to −20.8 | yes (§2.1.1) |
| 2.2 | phases 0–6, 0.5°/s for 30 s, 15° for 60 s | Table 2.8; aocs.yaml control.transitions | yes (§2.4.2) |
| 2.3 | 51 passes in the day (13/10/9/11/8 by station), 15 eclipses, gridlines 94.5 min, longest gap 78.5 min (day) / 79 min (48 h), highest pass 85° | propagator, 24 h and 48 h from t0, 10 s step | yes; 79 min = Ch 2 summary and NUMBER_LOG |
| 2.4 | 2025 / 2200 MHz, 437.5 MHz, seven consoles, five stations | ttc.yaml; orbit.yaml; mcs/positions.yaml (count asserted) | yes |
| 3.1 | 1115 octets, VC 0/1/7, 4 kbit/s, 1/16/128 kbit/s, services list | §3.3; Table 3.1; ttc.yaml | yes at time of run (see MAP note 8) |
| 3.2 | 4 kbit/s, 3–22 ms, 300 s, 8 s | §3.5; simulation.yaml ttc.auto_tx_hold_s; hk_structures.yaml TTC (read at run time) | yes |
| 3.3 | 12 ppm ≈ 1.0 s/day, 1 s and 10 s, −26.6 years (J2000 to t0) | obdh.yaml (read); §3.6.4; orbit.yaml t0 | yes; −26.6 y derived, text says "January 2000" |
| 4.1–4.3 | none | Tables 4.2, 4.3 | yes (illustrative) |
| 5.1 | nine loops | voice/voice_loops.yaml (parsed; count asserted) | yes, Table 5.1 |
| 5.3 | 28.4 / 27.7 V, 28.3 V at 0 s, call times 0–34 s, 5 min 42 s → 4 min 50 s to LOS | mcs/limits.yaml (read, asserted); Table 5.6 (LOS 5 min at 30 s) | yes; trace schematic |
| 5.4 | passes in a computed 3-h stretch, gap 46 min, 1 h overlap | propagator; §5.8.4 | gap is figure-only (computed) |
| 6.4 | 60 s, 54 s, 90 s | mcs/staleness.yaml + hk_structures.yaml TCS (read, asserted) | yes, Table 6.7 |
| 6.7 | 300 s, 180 °C | commands/tc_catalog.yaml | yes, §6.8.4; arm code not printed |
| 8.2 | 51 contacts, 8 dumps, SoC from 80 % (planner model), 2 images | smo-planner run of standard_plans.yaml `nominal_ops_day` at t0 | yes ("8 dumps"); see MAP note 7 |
| 8.3 | Svalbard pass AOS 20 Aug 2026 21:49:30 UTC, 9.0 min, 41°, 7.0 min above 10°, dump 360 s, HK 60 s | propagator; activity_types.yaml; ttc.yaml HIGH gate (read) | consistent with §8.3.4 (327.7 s per image inside the 360 s activity) |
| 9.1 | 94.5 min, 17.8° circle (5° mask, 513 km), Svalbard pass max 20° | propagator; orbit.yaml | 51 passes/day in caption = Fig 2.3; 17.8° figure-only (derived) |
| 9.2 | 1 × 10⁻⁴ (example), one orbit | §9.6 | yes |
| 10.1 | passes/day 13.0, 11.0, 10.5, 8.0, 9.0; 17.8°; 513 km | propagator 48 h (asserted equal to Table 10.1) | yes |
| 10.2 | 300 s | simulation.yaml (read) | yes |
| 12.1 | card order | cards/*.yaml next_card (followed and asserted) | yes; see MAP note 4 |
| 17.2 | 11 rungs, 28.4/27.8/27.7/27.2/26.5/26.1/25.9 V, SoC 30/20/15/10 %, SoC equivalents 46…10 %, 28.9 V restore, OCV 24.0–33.6 V | simulation.yaml eps.bus_protection, eps.load_shed (read); eps.yaml battery; equivalents asserted equal to Table 17.6 | yes |
| 17.3 | 28.4/27.8/27.7/27.2 V, SoC 32 % | simulation.yaml (read); §17.8.1 | yes |
| 18.1 | nodes and edges | parsed from Table 18.1 at run time | yes |
| 19.1 | T − 6 months, ≤ 60 days, 21 days, 1.5 / 4.2 years, five years | Table 19.2; Table 19.3 | yes |
| 19.2 | perigees 513…390 km, 5.0/14.2 y, 1.5/4.2 y, 7.2 y, 5 y and 25 y limits | Table 19.3, §19.5.1 (prop.yaml text asserted to contain "1.5 yr (mean), 4.2 yr (solar min)") | yes |
| 19.3 | leads PROP, SYS, TT&C, FD | cards/NOM-014, EOL-001…003 `lead` | yes; durations from the FIG note (card `duration` fields are empty) |

Illustrative schematics, labelled as such on the figure: 1.1 ("Not to scale"), 3.2 ("Not to time scale"), 3.3 ("Schematic: the timing of events is illustrative"), 4.1 ("Plan view; illustrative, not to scale"), 5.3 (voltage trace labelled schematic), 8.4 ("Illustrative clock times"), 17.3 ("Illustrative scenario"), 19.1 ("Not to scale"). Captions 3.3 and 17.3 already say so; for 1.1, 4.1 and 19.1 the captions say "not to scale" or "generic".

## Copyright

No figure reproduces a figure or table from an all-rights-reserved source. All diagrams are drawn from the chapters' own text and tables and from the simulator's configuration. Standards (ECSS, CCSDS, ISA-18.2) are cited by number in script docstrings only; the alarm-state diagram (6.5) is drawn from the open MCS's `alarm_state.py` and Table 6.8, the verification ladder (6.6) from §6.8.3, the conjunction flow (9.2) from §9.6. Map land outlines are Natural Earth 110 m (public domain), read from the repository's own `shared/ui-viz/land110m.js`. Fonts are the bundled SIL-OFL Montserrat and DejaVu Sans.

## Smallest text and audit, per figure

| Figure script | Width drawn / printed | Smallest text EN (pt printed) | Smallest text FR | Strings EN/FR | Problems |
|---|---|---|---|---|---|
| `fig_b2_01_1_ops_lifecycle` | 5.30 / 4.42 in | 6.5 | 6.5 | 25/25 | 0 |
| `fig_b2_02_1_eosat1_axes` | 5.30 / 4.42 in | 7.09 | 7.09 | 16/16 | 0 |
| `fig_b2_02_2_mode_levels` | 5.30 / 4.42 in | 6.5 | 6.5 | 40/40 | 0 |
| `fig_b2_02_3_contact_day` | 5.30 / 4.42 in | 6.5 | 6.5 | 39/39 | 0 |
| `fig_b2_02_4_ground_segment` | 5.30 / 4.42 in | 6.5 | 6.5 | 25/25 | 0 |
| `fig_b2_03_1_link_layers` | 5.30 / 4.42 in | 6.5 | 6.5 | 14/14 | 0 |
| `fig_b2_03_2_tc_life` | 5.30 / 4.42 in | 6.5 | 6.5 | 20/20 | 0 |
| `fig_b2_03_3_clock_offset` | 5.30 / 4.42 in | 6.5 | 6.5 | 30/30 | 0 |
| `fig_b2_04_1_moc_layout` | 5.30 / 4.42 in | 6.5 | 6.5 | 23/23 | 0 |
| `fig_b2_04_2_consoles_roles` | 5.30 / 4.42 in | 6.5 | 6.5 | 26/26 | 0 |
| `fig_b2_04_3_authority` | 5.30 / 4.42 in | 6.5 | 6.5 | 15/15 | 0 |
| `fig_b2_05_1_voice_loops` | 5.30 / 4.42 in | 6.5 | 6.5 | 23/23 | 0 |
| `fig_b2_05_2_gonogo_poll` | 5.30 / 4.42 in | 6.5 | 6.5 | 17/17 | 0 |
| `fig_b2_05_3_anomaly_callout` | 5.30 / 4.42 in | 6.5 | 6.5 | 27/27 | 0 |
| `fig_b2_05_4_handover` | 5.30 / 4.42 in | 6.5 | 6.5 | 20/20 | 0 |
| `fig_b2_06_1_tm_chain` | 5.30 / 4.42 in | 6.5 | 6.5 | 28/28 | 0 |
| `fig_b2_06_3_display_hierarchy` | 5.30 / 4.42 in | 6.5 | 6.5 | 15/15 | 0 |
| `fig_b2_06_4_freshness` | 5.30 / 4.42 in | 6.5 | 6.5 | 19/19 | 0 |
| `fig_b2_06_5_alarm_states` | 5.30 / 4.42 in | 6.5 | 6.5 | 15/15 | 0 |
| `fig_b2_06_6_tc_verification` | 5.30 / 4.42 in | 6.5 | 6.5 | 16/16 | 0 |
| `fig_b2_06_7_burn_two_step` | 5.30 / 4.42 in | 6.5 | 6.5 | 23/23 | 0 |
| `fig_b2_07_1_runner_states` | 5.30 / 4.42 in | 6.5 | 6.5 | 21/21 | 0 |
| `fig_b2_07_2_procedure_lifecycle` | 5.30 / 4.42 in | 6.5 | 6.5 | 15/15 | 0 |
| `fig_b2_08_1_planning_cycle` | 5.30 / 4.42 in | 6.5 | 6.5 | 10/10 | 0 |
| `fig_b2_08_2_resource_day` | 5.30 / 4.42 in | 6.5 | 6.5 | 25/25 | 0 |
| `fig_b2_08_3_pass_plan` | 5.30 / 4.42 in | 6.5 | 6.5 | 24/24 | 0 |
| `fig_b2_08_4_daily_cycle` | 5.30 / 4.42 in | 6.5 | 6.5 | 15/15 | 0 |
| `fig_b2_09_1_pass_eclipse_polar` | 5.30 / 4.42 in | 6.5 | 6.5 | 23/23 | 0 |
| `fig_b2_09_2_conjunction_flow` | 5.30 / 4.42 in | 6.5 | 6.5 | 17/17 | 0 |
| `fig_b2_10_1_station_network` | 5.30 / 4.42 in | 6.5 | 6.5 | 9/9 | 0 |
| `fig_b2_10_2_silent_pass_triage` | 5.30 / 4.42 in | 6.5 | 6.5 | 19/19 | 0 |
| `fig_b2_11_1_archive_to_trend` | 5.30 / 4.42 in | 6.5 | 6.5 | 15/15 | 0 |
| `fig_b2_11_2_anomaly_ticket` | 5.30 / 4.42 in | 6.5 | 6.5 | 13/13 | 0 |
| `fig_b2_12_1_card_chains` | 5.30 / 4.42 in | 6.5 | 6.5 | 64/64 | 0 |
| `fig_b2_17_1_anomaly_method` | 5.30 / 4.42 in | 6.5 | 6.5 | 16/16 | 0 |
| `fig_b2_17_2_power_ladder` | 5.30 / 4.42 in | 6.5 | 6.5 | 48/48 | 0 |
| `fig_b2_17_3_cascade` | 5.30 / 4.42 in | 6.5 | 6.5 | 16/16 | 0 |
| `fig_b2_18_1_contingency_graph` | 5.30 / 4.42 in | 6.5 | 6.5 | 44/44 | 0 |
| `fig_b2_19_1_eol_timeline` | 5.30 / 4.42 in | 6.5 | 6.5 | 18/18 | 0 |
| `fig_b2_19_2_disposal` | 5.30 / 4.42 in | 6.5 | 6.5 | 44/44 | 0 |
| `fig_b2_19_3_eol_chain` | 5.30 / 4.42 in | 6.5 | 6.5 | 18/18 | 0 |

## Unresolved / for the lead

1. **Insertion.** Image lines are in `figures/MAP.md`; the lead or E1 inserts them. French: `build_ops.py` lacks Book 1's `_prefer_fr_figures()`; port it or use `_fr.png` paths in `fr/chapters/` (MAP.md, "French").
2. **Fig 6.2 and the photo** are author-supplied (shot lists in MAP.md). The composite will not meet 6.5 pt for UI text unless the panels are tight crops or captured at 150–200 % zoom.
3. **Caption wording** for 5.1, 8.2 and 9.1 should be adjusted to match what the figures show (MAP.md notes 1, 2, 7). The figures are correct against the configuration.
4. **Chapter inconsistencies found while drawing** (not edited): phase-5 declaration card (Ch 2 Table 2.8 says end of LEOP-007; Ch 12 and the cards say LEOP-003); Fig 18.1 FIG note names two chains that are not edges of Table 18.1; Fig 17.3 FIG note card path differs from §17.8.1.
5. **Simulator-side** (for the ruling-3 backport): `manual/02_aocs.md` §3.1 gives 10° for COARSE_SUN → NOMINAL, config 15°; the magnetometer boom's mounting face is not in `geometry.yaml`.
6. **Baseline moves.** After the ECSS renumbering and EIRP fix, rerun `make_all_b2.py`: data-driven figures follow the config automatically, and the assertions (Table 10.1 pass counts, Table 17.6 SoC equivalents, staleness 54/90 s, limits 28.4/27.7 V, 300 s, card chain order, Table 18.1 parse) will fail loudly if a chapter table and the config diverge. Fig 3.1's service list is a fixed string (MAP note 8).
7. **Fig 8.2** depends on the planner package importing cleanly from `sim/packages/smo-planner`; it imports `PlannerServer` without starting it.
8. A harmless matplotlib warning ("findfont: semibold for DejaVu Sans") appears for Fig 19.2's panel titles; the glyphs are Montserrat.

## Files

- `design/docs/ops_book/figures/fig_b2_*.py` (41), `b2_common.py`, `make_all_b2.py`, `i18n_fr_b2.py`
- `design/docs/ops_book/figures/out/*.png` (82), `figures/out/checks/*.json` (82)
- `design/docs/ops_book/figures/MAP.md`
- `design/docs/ops_book/review/FG.md` (this file)

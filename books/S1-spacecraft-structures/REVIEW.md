# S1 — Review and integration report, 2026-12-03

Independent review of *Spacecraft Structures: Design, Analysis and Test* by the integrating editor (agent). Nothing outside
`books/S1-spacecraft-structures/` was edited; no git commit was made. Skills loaded: `anthropic-skills:systems-engineering`,
`anthropic-skills:aerospace-finalyear-space-uk`.

## 1. Scripts rerun

All scripts were run from a clean shell (`env -i`, fresh `HOME`) in dependency order: **44 of 44 analysis scripts and 58 of
58 figure scripts pass** (final run 2026-12-03). The first rerun of the unchanged scripts reproduced every existing JSON
output exactly. A second full run after the fixes below was repeated and matched to within 1e-6 (FE outputs differ only in
round-off of near-zero effective masses).

Failures and fixes:
- Run order: `chApp_B_validation_report.py` needs `chApp_C`'s output, `ch10_wall_variant.py`, `ch10_eosat1_post.py` and
  `ch10_problems.py` need `ch10_eosat1_fe.py` and `ch10_fe_modeshapes.py`; alphabetical order fails. Required order:
  ch09_psd, random_response, sine, srs, fatigue, problems; ch10_fe_benchmarks, eosat1_fe, fe_modeshapes, eosat1_post,
  wall_variant, problems; ch11 spring_sizing, deploy_dynamics, burnwire, tipoff, wing_loss, deploy_tm, problems; ch12
  mass_properties, tank, thermoelastic, problems; ch13 test_levels, signature, problems; ch14 correlation, final_margins,
  handover, problems; chApp A, C, B_validation, B_write, D.
- Writes outside the volume: Gmsh's FLTK layer wrote `~/.fltk/fltk.org/fltk.prefs`. `ch10_eosat1_fe.py` and
  `ch10_fe_benchmarks.py` now point `HOME` at `analysis/out/fe_work/home` before `gmsh.initialize()`; verified with a fresh
  HOME. matplotlib still creates its font cache under `~/.cache/matplotlib` (a library cache, not a script output).
  `ch11_wing_loss.py` and `ch11_deploy_tm.py` already used temporary configuration copies inside `analysis/out/tmp`;
  no file in `sim/`, `tools/`, `books/kit/` or the repository root changed.
- Hard-coded values: `ch10_eosat1_post.py` and `ch10_problems.py` carried WE 9.1's 13.72 g rms as a literal; they now read it
  from `ch09_random_response.json`. `ch10_eosat1_fe.py` carried the envelope ASD 0.0399 as a literal; now 0.04.

## 2. Numbers

**Script defect found and fixed (with every dependent number).** The GEVS workmanship spectrum (Table 2.4-4) and the
generalised spectra (Table 2.4-3) were built in `00_baseline_check.py`, `ch02_environments.py`, `ch05_common.py` and
`ch09_psd.py` by stepping ±3/±6 dB/oct from the 20 Hz end value, so the "plateau" sloped from 0.0398 to 0.0400 g²/Hz.
`ch13_test_levels.py` used a third convention. Chapter 9 even described the artefact as a real "slight rise" of the
plateau, and Chapters 2 and 13 gave different crossing frequencies (60.2 vs 60 Hz). All scripts now use the
plateau-anchored convention of the series tool `tools/testlevels` (exact ±3 dB/oct from 0.04 g²/Hz). The effects are in
the third and fourth figure. The headline values are unchanged: 8.19 g rms, 444 N, 41.2 g. Changed values: workmanship 6.787→6.789; GEVS
qualification/acceptance 14.14/10.00→14.12/9.99; envelope ASD at 300 Hz 0.0399→0.0400; imager Miles 13.72→13.73 (exact
13.73→13.74); crossings →59.9/667.3 Hz; Table 9.1 (5 rows), Table 9.2, Table 9.3, OBC board (WE 6.1), Table 6.2 margins,
WE 7.1 (separation +1.24→+1.23), WE 7.4 (159→160 MPa), WE 11.2 clamp 103.7→103.9 N, Table 13.3, Table 14.4 (3 rows),
Chapter 10 random responses, App. C, NUMBERS.md and NUMBERS_ch02/06/09/10/11/13/14, extension S1-X11-02. Each changed row is marked "rerun
2026-12-03" in the number logs.

**Scripted checks** (`/tmp` review tools, results recorded here):
- NUMBERS_ch*.md vs script outputs: 1 349 value tokens, 1 346 found in the JSON outputs; the 3 others are parsing
  artefacts (multi-value cells) or inputs.
- Chapter text vs outputs/number logs: 3 734 decimal numbers in chapter prose and tables, 3 729 traced; the 5 untraced are
  constants (22.373, 0.5772, 1.2269, 0.9966, 98.07).
- Chapter summaries: 211 of 211 numbers traced.
- Other mismatches found and fixed: NUMBERS H3.5 quadrature bound 10.3→10.40 (and Ch13 text); Ch5 rail-end MoS "41" (7075-T6) vs
  Ch4's 35.6 (T7351) → 35.6; Ch10 Table 10.3 row "3–6" overlapped mode 5; Ch13 2 942→2 943 N; App. D Izz 0.076→0.077;
  NUMBERS_ch14 37.86→37.85; Ch9 claim "Miles error below 0.5 % on the 80–500 Hz plateau" was false before and after the fix
  (2.8 % at 81 Hz) and now gives the computed band (below 0.4 % for 150–450 Hz).

## 3. Independent recomputations

`analysis/review_independent_checks.py` (writes `analysis/out/review_independent_checks.json`) recomputes 24 values by
routes different from the authors': adaptive quadrature of the SpaceX MPE (5.568) and envelope (8.189) with root-found
crossings (59.9, 667.3 Hz); quadrature of the imager SDOF integral (13.74 g rms) and force (444 N); separable
finite-difference plate eigenvalues with Richardson (47.57 Hz); Timoshenko SS frequency equation (214.8 Hz); rail-end MoS
(35.6); two-mass chain by characteristic polynomial (27.24 Hz, 2.914 kg); deployed wing by det(K−ω²M) (1.36, 9.04 Hz);
thermal preload by compatibility (131.0 N); sine-burst transmissibility and 5 % limit (1.043, 26.7 Hz); tank sphere radius
and cylinder MoS (51.13 mm, 3.87); disposal-burn momentum by r×F (0.365 N·m·s); burn-wire ODE with R(T) and radiation
(0.85 s); wet mass and CG from Table 1.1; SRS at 300 Hz. **24 of 24 agree** within tolerances of 0.1 % to 3 %.

## 4. Consistency

- EOSAT-1 values checked against `sim/configs/eosat1/` (prop, aocs, geometry, eps, tcs, payload, simulation, orbit) and the
  series baseline: all agree. The config comment gives disposal burns of 320–480 s; Ch12 computes 490 s from 12.0 kg dry
  mass (noted for the author).
- Cross-references: figures and tables now first-cited in numerical order in every chapter; 19 uncited figures/tables
  given citations; captions added to the summary tables of Ch9–11 (Tables 9.6, 10.6, 11.7); wrong reference
  fixed (Ch6 "Table 6.2"→6.1). All 58 figure files exist. Worked examples renumbered in order of appearance in Ch5, 6 and 11
  (164 references updated across chapters, appendices, number logs, PLAN, scripts and two figure titles).
- Other corrections: STR-05 cited for frequency in Ch10 (→STR-06); STR-11/12 attributed to Ch14 (→Ch1); STR-13–15 attributed
  to Ch12 (→Ch14); "about X/Y" for translational modes (→"along") in Ch13–14; "Section 1.2.3"→1.2.4; Ch1–4 titles changed to
  sentence case; tool names aligned with `tools/TOOL_MAP.md` (`struct`, `fe_bridge`, `testlevels`), including the
  statement that no tool existed (`tools/testlevels` is released).

## 5. Findings

Final identifiers S1-DR-01…10 applied throughout: S1-DR-22→04 (Ch6, 8, 9, 11), S1-DR-32→05 (Ch10), S1-DR-31→06 and
S1-DR-13→08 (Ch11), E-14→S1-DR-10 (Ch1, 4, 9); all "(provisional number)" markers removed. Every ID in the text is in the
register and every register entry appears in the text. Appendix E intro, Table E.1 source and DR-10 row updated; Table E.2 now
cited; reference to SIMERA-TRISCAPE100 added. EOSAT1_EXTENSIONS.md E-14/E-15 linked to S1-DR-10/08.

## 6. Merges

NUMBERS_ch01–14 → NUMBERS.md, SOURCES_ch03/11/12/13 → SOURCES.md (section I), EXTENSIONS_ch* → EOSAT1_EXTENSIONS.md,
CHANGES_ch01–14 and chFM → CHANGES.md; per-chapter files kept. PLAN.md: new "Status at review" section (chapters and word
counts as written, Appendix E, script and tool names, deviations); appendix list and E-14 entry updated. TOOLS.md: note
on tool-map names.

## 7. Sources

All 57 keys cited in the chapters are in SOURCES.md and marked checked. Re-verified at review by fetching the record:
PERUMAL-2021, CARDIN-2021 (paper number SSC21-XI-08 added), TULLINO-2021, FLORIO-2024, LISY-2023, PIGNATELLI-2018,
NASA-STD-5002 Rev. B, MIL-HDBK-5J, SIMERA-TRISCAPE100, ENDUROSAT-6UDSA: all match. No entry was marked unverified or
RECHECK, so no citation was removed. The "Not yet verified" list remains uncited. NASA-STD-7001 is listed but not cited.

## 8. House style

Scripted scan of all chapters. Fixed about 15 reversal frames (", not …", "not … but", "is not … simply not") in Ch1, 3, 4, 5,
7, 8, 9, 10, 11, 13, 14. Also fixed about 16 announced counts (Ch1, 4, 9 ×8, 10, 11 ×2, 12, 14), the summary-table
captions and a typo ("can short circuits"). Remaining scan hits are technical idioms ("not to be exceeded", "not to scale").
Stock-word list: no hits. Em dashes in prose: 0–1.8 per 1 000 words in the chapters; the higher counts in front matter and
App. A come from title and label dashes. Every US-spelling hit is a proper name ("Center", "Canisterized"). Equations use no `\text{}`. Figure, table and source-line formats are consistent.

## 9. Technical corrections

- Ch3: removed the unsupported claim that the imager has a cryocooled focal plane.
- Ch4: corrected the wording that unequal rail-end sharing "divides the margin by four". It now gives the computed values
  (28.8 MPa, MoS 8.2).
- Ch11: a summary-table row said losing the wings was "none fatal", contradicting the analysis (two lost wings end the
  mission).
- Ch9: corrected the Miles-error claim (see §2).
- Ch10: explained the 1.28 Hz rigid-mode threshold.
- Front matter: margin rounding convention aligned with Ch4.

Front matter, back matter (About, Licence, AI statement, Colophon) and Appendices A–E exist and agree with the chapters.

## 10. Open items for the author

1. Editor rulings pending: E-10 amendment (S1-DR-01), S1-X6-03 twelve-point hold-down (S1-DR-04), imager mass (S1-DR-10),
   mass-margin basis (S1-DR-03); plan open questions 1–7.
2. ECSS-E-ST-32-10 Table 4-4 joint factor 1.1 (Ch7) was flagged by its author as read from an ambiguous text extraction.
   Confirm it against the published table, and confirm the ECSS-E-ST-33-01 clause numbers cited in Ch11 (4.7.5.4.3i,
   4.7.5.4.4c, 4.8.3.3.5).
3. EXOpod Nova Table 1 protrusion column (39.5 vs 25.0 mm) to confirm in the ICD (Ch11 uses the smaller value).
4. Worked-example layout differs between chapters (blockquote in Ch1–4, subsection headings in Ch5–11, bold paragraphs in
   Ch12–14). This is presentational; choose one style for the build.
5. Disposal-burn duration 490 s (Ch12) vs 320–480 s in the `prop.yaml` comment.
6. SARAFIN-SSM (closed, further reading) edition and year not confirmed.
7. Script run order (§1) should be encoded in a driver script or Makefile.

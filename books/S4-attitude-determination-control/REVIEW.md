# S4 — Independent review and integration log

Reviewer: independent editor agent (did not draft any chapter). Started 2026-12-01, resumed 2026-12-03 after a usage-limit stop (the first script run was cut off after `ch09_desat_gain.py`; the run was restarted from that point and the Monte Carlo from the beginning).
Scope: everything inside `books/S4-attitude-determination-control/`. Nothing outside the volume was edited; no git commit.
Skills loaded: `anthropic-skills:systems-engineering`, `anthropic-skills:aerospace-finalyear-space-uk`.

## Log by step

### Step 4 (done early, because later steps search the renumbered text) — finding identifiers

- Chapters 5, 6, 8, 9, 10, 11 and 12 still carried provisional numbers. Renumbered with a scripted map (Table F.2): 51→06, 52→07, 53→08, 61→09, 62→05 (merged), 63→10, 81→11, 82→12, 31→13, 32→14, 33→15, 34→16, 35→17, 36→18, 37→19, 38→20, 39→21. The words "(provisional)" / "(provisional number)" removed from 15 finding headings.
- Appendix F intro rewritten: the chapters now all use final IDs; §F.2 kept as the key to the drafting logs.

### Step 3 (part) — numbering and cross-references

- Figures were numbered out of placement order in Chapters 1, 3, 10 and 11 (for example 10.5, 10.3, 10.1, 10.2, 10.4). Renumbered to order of placement and first reference; the figure files and their scripts renamed to match (`fig_S4_01_2_arch_map`, `fig_S4_01_3_unit_layout`, `fig_S4_03_1_norm_drift`, `fig_S4_03_2_polhode`, `fig_S4_03_3_tennis_racket`, `fig_S4_03_4_gg_stability`, `fig_S4_10_1_kick`, `fig_S4_10_2_slew`, `fig_S4_10_3_loop`, `fig_S4_10_4_bode`, `fig_S4_10_5_fine_three_wheels`, `fig_S4_11_2_interpretations`, `fig_S4_11_3_budget`); docstrings and the `ch03_rigid_body.py` labels updated.
- Appendix A: Table A.2 appeared before Table A.1; swapped, and the introduction now points to Section A.10.
- Appendix F: Table F.2 was referenced before F.1; reference reworded.
- Cross-volume titles corrected to the plans of the volumes concerned: S1 *Spacecraft Structures* (was "…and Mechanisms" once), S5 *Orbit Determination, Orbit Control and Propulsion* (was "Propulsion and Orbit Control" and "Spacecraft Propulsion"), S6 *On-board Computers* (was "…and FPGAs").

### Step 1 — Scripts rerun from a clean shell

Each script was run with `env -i PATH=… HOME=… LANG=C.UTF-8 MPLBACKEND=Agg python3 <script>` from its own folder, stdout and stderr captured, return code logged.

- **analysis/: 43 runs, 43 pass** (all 42 scripts, plus `ch12_sim_fdir.py` once in full; `ch06_actuators.py` run twice, before and after the fix below). Longest: `ch13_sim_fine_montecarlo.py` (299 runs, 1645 s), `ch08_mekf.py` (245 s), `ch12_sim_fdir.py` (204 s), `ch06_actuators.py` (201 s). No script wrote to stderr.
- **figures/scripts/: 59 runs, 59 pass**; all 59 PNGs regenerated in `figures/out/`. Only warnings: matplotlib font-weight fallback ("semibold" → 700) in eight scripts.
- **Reproducibility.** Every JSON/CSV in `analysis/out/` is byte-identical to the pre-review copy except `ch06.json` (changed on purpose, below). Five stdout captures in `analysis/out/` were stale against their scripts (`ch10_sim.log`, `ch12_sim.log`, `ch13_detumble_xcheck.log`, `ch13_fine_mc.log` elapsed time only, `ch09_sim_csm.log`); the chapters already used the current values (they were written from the JSON), so the logs were replaced with the fresh output. `ch12_sim_st.log` (superseded by `ch12_sim.log`) and the drafting marker `s4b_done.log` were removed.
- **Writes outside the volume.** None found: no file outside `books/S4-…` newer than the run marker (sim/, tools/, /tmp checked); the scripts import `sim/` read-only. No script needed changing for this.
- **Script changes.** `ch06_actuators.py`: disposal-burn impulse now uses the mass at the start of disposal, 12.255 kg, as `ch04_disturbances.py` does (it used the 12.40 kg wet mass: 70.9 against 70.1 N s), and records the Y-envelope limit, since the simulator applies the misalignment torque about Y. `ch92_datasheet.py`: table captions in the brief's `**Table B.n** — caption.` form. Figure-script docstrings renumbered (step 3).

### Step 2 — Numbers

- **Scripted sample.** A reviewer's checker (not kept in the volume; it only reads) took every number with three or more significant figures in Chapters 1–15 (2 448 numbers) was searched for in the chapter's own script output and in its `NUMBERS_chNN.md`, at the printed precision. 2 358 matched. The 90 unmatched were inspected by hand: section and problem numbers, SP and DOI numbers, configuration inputs (for example 26.1 V, 0.0188°/0.0208° quoted from `aocs.yaml`), constants (GMST and solar-position coefficients), values computed in another chapter's script (for example 2.175, 18.9 mN m s from Chapter 6 in Chapters 12 and 15; 45.1 W from S3's power tool), and closed-form arithmetic (170.2° = 180° − asin 0.17; 3.5 = 10.45/2.99). No number contradicting its script was found in the sample.
- **Chapter summaries.** All 164 numbers in the fifteen chapter summaries matched script output or the number log (strict pool: the chapter's own scripts only).
- **Mismatches fixed.** (1) Chapter 6 §6.4, its S4-DR-05 entry and summary, `NUMBERS_ch06.md`: 70.9 → 70.1 mN m s per mm per burn (mass at disposal); offset limits now 1.05 mm (Y envelope, the axis the simulator uses), 0.85 mm (Z), 0.50/0.41 mm (per-wheel trigger, Y/Z); the old "0.84 mm against the Z envelope" compared a Y torque with the Z envelope. Register row S4-DR-05 updated. (2) Chapter 9 §9.4 and Problem 9.6: dump frequency was given only for the body-envelope trigger (11.4 orbits, 1.34 dumps a day); Chapter 6 (S4-DR-09) shows the simulator's per-wheel trigger fires at 18.9 mN m s. The text now gives both: 5.15 orbits, 2.96 dumps a day, 8.1 h covered by one daily dump; 14.5 orbits with drag only. (3) Chapter 9 §9.1.3: the η = 2/3 factor was described as "the fraction of the rate perpendicular to the field" and used for both phases; 2/3 is the mean of sin², right for the linear (energy) phase; the saturated phase's exact factor is π/4 (657 s against 775 s). Text corrected and the effect stated; book numbers unchanged.
- **Independent recomputations** (`analysis/review_independent_checks.py`, log in `analysis/out/review_independent_checks.log`): 17 of 17 agree. Gravity-gradient worst case by numerical maximisation with the full tensor (2.198 × 10⁻⁷ N m); pyramid envelope by convex hull of the 16-vertex zonotope with ray casting (73.36, 59.90, inscribed 46.40 mN m s; author used LP and closed forms); roll–yaw divergence by eigenvalues of Hughes's linearised state matrix (1469.5 s); ST1 blinded fraction by direct sampling of the orbit (22.70 %, 19.02 %); effective NOMINAL overshoot by integrating the step response (16.70 %); planar dump optimum and decay rate by integrating the rotating-field law (optimum 0.00425 s⁻¹ on a 2.5 × 10⁻⁴ grid against 4n = 0.00441; rate 0.000984 s⁻¹ against k/2 = 0.001); explicit-Euler norm drift by stepping (105 steps); burn angular impulse and saturation time; Helmholtz centre field by quadrature (1.7984 µT A⁻¹); scene drift at the rate gate (151.08″); B-dot saturation rate (6.11 ° s⁻¹); geolocation (447.7 m). Also checked by hand: the NEES 95 % band for 50 runs × 3 dof (χ²₁₅₀: 2.36–3.72), the MEKF continuous steady-state formula (re-derived from the Riccati equation), the IGRF-14 north geomagnetic pole (80.9° N, 72.8° W at 2026.6), the air-bearing pendulum periods (224.3 s, 70.9 s) and the PD effective-loop algebra behind S4-DR-16.

### Step 3 — Consistency

- **EOSAT-1 values.** Appendix B's 99 table rows are reproduced verbatim by `ch92_datasheet.py` from the configuration. Altitude 513 km, inclination 97.39°, LTAN 10:00, period 94.49 min, mass 12.0/12.40 kg and the disposal mass 12.255 kg are used consistently; the only other altitudes are the series-baseline 505.8 km (SGP4 mean) and D1's 500 km comparisons.
- **Same quantity, same value.** Envelope 73.4/59.9/46.4 mN m s, detumble 4086 s (independent) and 3439–4322 s (simulator), knowledge 0.0143°/0.0125°, accumulation 3.67 and 1.30 mN m s per orbit, dump 25–48 min, ST1 blinding 19.0–22.7 % analytic and 22.8 % simulated agree across chapters; the two inconsistencies found (disposal mass, dump frequency) are fixed above.
- **Numbering and references.** Figures renumbered (above). Scripted checks now pass: every image has its caption, every caption has the brief's form, every table has a caption directly before it (Appendix B captions reformatted), every Figure/Table/Section/Worked example/Problem reference resolves, figures and tables are numbered in order of first reference, all 59 figure files exist and all are used. Problem labels unified to bold `**N.M**` in Chapters 9–15 (they were plain numbered lists, so "Problem 13.5" could not be found); answers likewise. "Worked Example" unified to "Worked example"; numbered "9.6/10.6/11.7/12.7 Summary" headings unified to "Summary" as in the other chapters. Assumption IDs (E1–E6, X11-1…5, B1–B8) checked against their subjects.

### Step 4 — Findings (details above)

After renumbering: 29 findings in the register, S4-DR-01…29; every ID in the text is in the register and every register entry is presented in a chapter. One merge (provisional 62 into S4-DR-05) as the drafting agent proposed; S4-DR-01/18 and S4-DR-07/20 are related pairs (requirement vs performance; parameter vs operational consequence) and stay separate with cross-references. Chapters 1 and 3 said the finding was "recorded in this chapter's change log"; now "in the register of Appendix F".

### Step 5 — Merges

`analysis/NUMBERS_ch*.md` (16 files) appended to `NUMBERS.md` by chapter; `SOURCES_ch02/ch04` into `SOURCES.md` §12; `EXTENSIONS_ch01/04/05/11` into `EOSAT1_EXTENSIONS.md` §C with a status note; `CHANGES_ch*.md` (16 files) into `CHANGES.md`. Per-chapter files left in place. `PLAN.md` updated: header, chapter table with words planned and as written, headline H4 restated, appendix list A–F with actual script names, and a closing section of deviations. `NUMBERS.md` H4 row marked superseded for the simulator. `TOOLS.md` carries a note that TOOL_MAP now assigns T8 `adcsbud`.

### Step 6 — Sources

- All 65 keys cited in the chapters are in `SOURCES.md`; none is undefined. Unused entries: D1, O1 (cited by title in prose), ECSS-TREES-2025 (supports other entries), MIT-16851-2003, PYMSIS (used by scripts).
- Rechecked 2026-12-03: six ECSS entries marked "[date to confirm]" (identifier and title reconfirmed in the ECSS tree, which gives no issue dates; no chapter cites a date, so they stand without one); KENNEALLY-2020 (JAIS 17(9) 496–507, doi:10.2514/1.I010762, from the University of Colorado Experts record; marked closed, cited only to identify Basilisk); MDA-RW (RWp015/050/100 values re-read from the product page). All now marked verified.
- Added PETERS-2023 (the AIA label in the back matter; page fetched, author, year and licence confirmed), which the back matter cited without a SOURCES entry.
- Further reading: Markley and Crassidis (2014) and Schwartz, Peck and Hall (2003) verified (DOIs confirmed) and given full citations in Chapters 7, 8 and 14. **Removed** as unverifiable on this pass: the mentions of Lefferts, Markley and Shuster (1982) in Chapter 8 and of "the original papers on Wahba's problem, TRIAD and QUEST" in Chapter 7. No content in the book is drawn from a closed source.

### Step 7 — House style

- Scripted scan (series `kit/style/ai_tells_scan.py` plus a reviewer scan with a wider reversal, count and closer list and an em-dash count that excludes headings, captions, tables and mathematics). Before: 3 "not … but", 1 + 10 announced counts, 4 + 1 summary closers ("This is what…", "That is precisely…", "which is why…"), 2 "What matters is"/"The trick is". All rewritten, with two ", not" phrasings in the Chapter 7 and 8 reference lists (21 sentences in Chapters 1, 4, 5, 7, 8, 11, 13, 14 and Appendices C, D, F). After: zero hits in every category of the series scan; the remaining reviewer-scan hits are "robustness" in its control-theory sense and "Three options follow." before a numbered list, both allowed.
- Em dashes outside headings, captions and tables: 45 in 90 300 words, 0.5 per 1 000 (target about 1).
- UK spelling: no US forms in running text; "Characterizing" and "Standardization" occur only in titles of cited works and the ECSS organisation's name.
- Caption and heading formats checked by script (above).

### Step 8 — Subject review

Read as an examiner: the derivations behind the main results (gravity-gradient torque and stability, gyrostat equations, B-dot energy proof, cross-product dump, MEKF error-state model, measurement matrices, Joseph update, continuous steady state, NEES test, quaternion PD and its effective loop, ECSS-E-ST-60-10C indices) and the worked examples of Chapters 1, 4, 6, 8, 9, 10, 11 and 14. Technical corrections made: the burn-momentum axis and mass (Chapter 6), the dump-frequency statement (Chapter 9), the η factor of the detumble estimate (Chapter 9). Every problem has an answer (Chapters 1–4 inline, 5–15 in an Answers section). Front matter (title block, How to Use This Book, Using This Book with the C2O Tools), back matter (About, Licence, Acknowledgement of Generative AI, Colophon) and Appendices A–F exist and agree with the chapters; the AI statement now mentions this independent review pass.

## Summary of the review

| Item | Result |
|---|---|
| Scripts rerun | analysis 43/43 pass; figures 59/59 pass; outputs reproduce byte for byte except the deliberately changed `ch06.json`; no writes outside the volume |
| Numbers checked | 2 448 numbers (≥ 3 significant figures) searched by script, 90 unmatched inspected by hand, none wrong; all 164 summary numbers matched |
| Mismatches fixed | 3 (disposal-burn mass and axis, Ch 6; dump frequency with the per-wheel trigger, Ch 9; η in the detumble estimate, Ch 9) |
| Independent recomputations | 17 by script, all agree; 5 more by hand |
| Sources | 65 cited keys, all defined and verified; 8 markers resolved by fetching; 1 entry added (PETERS-2023); 2 unverified further-reading mentions removed |
| Style hits fixed | 21 sentences; em dashes 0.5 per 1 000 words |
| Findings | 17 provisional IDs renumbered in Chapters 5–12; 29 findings, register and text agree |
| Numbering | figures renumbered in 4 chapters (13 files renamed); 2 appendix table orders fixed; problem labels unified |

## Open items for the author

1. Rulings on PLAN open questions 1 (deployed inertia, S4-DR-02), 2 (sun exclusion, S4-DR-07/20), 3 (gyro part), 4 (wheel and rod datasheets), 6 (RPE window, S4-DR-01/18) and 8 (real test facility).
2. E6 (wheel imbalance) is still unsourced; Chapter 11 carries the jitter line as an allocation.
3. E3 densities (NRLMSIS 2.0 via pymsis) must be agreed with D3 and S5 so the three volumes quote one set; the simulator keeps 2.0 × 10⁻¹² kg m⁻³.
4. The simulator-model findings (S4-DR-03, -04, -08 to -12, -16, -21 to -24) are for the simulator owner; S4-DR-12 (vector update) has the largest operational effect.
5. `adcsbud` (T8) is not built; Appendix C lists the validation it needs (IGRF test values, a handbook budget example and PEET, Basilisk scenarios), which this review could not run.
6. The Basilisk cross-checks were replaced by independent models throughout; if Basilisk becomes available, WE9.4, WE10.x and WE13.2 should be rerun against it.
7. The six ECSS standards without a confirmed issue date are cited without one; add dates if the author wants them in the reference lists.
8. The Chapter 13 Monte Carlo varies seeds and initial conditions only (stated in the text); a parameter-dispersion campaign is left to Problem 13.2 and a later edition.
9. Problem formats differ slightly between Chapters 1–4 (answer under each problem) and 5–15 (answers grouped at the end); harmonise if the build needs one form.

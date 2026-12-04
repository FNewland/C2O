# L1 — Integrating review, 2026-12-03

Independent review and integration of volume L1, *Space Law, Licensing and Export Control*, drafted in parallel passes on 2026-12-01 to 2026-12-03. Read first: `books/kit/DRAFTING_BRIEF.md`, `books/kit/EOSAT1_SERIES_BASELINE.md`, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS and every per-chapter CHANGES/NUMBERS/SOURCES/EXTENSIONS file. Skills used for the subject checks: systems-engineering and aerospace-finalyear-space-uk (guidance only). Nothing outside this folder was edited; no commit was made. The shared `/tmp/figgen` folder was not used.

## 1. Scripts rerun

Every script in `analysis/` and `figures/scripts/` was run from a clean shell (`env -i`, no working-directory dependence).

| Run | Scripts | Pass | Fail |
|---|---|---|---|
| First run, as drafted | 15 analysis + 31 figure | 46 | 0 |
| Final run, after review changes | 16 analysis (incl. `review_independent_checks.py`) + 31 figure | 47 | 0 |

- **Writes outside the volume.** None. Every script writes under `analysis/` or `figures/out/` (paths built from `__file__`). A file-system diff after the first run showed new files only inside the volume (the `/tmp/v2rev` files that appeared belong to another reviewer's run).
- **Stray figure-builder scripts.** None remain: `figures/scripts/` holds exactly 31 scripts, one per figure, and `figures/out/` exactly the 31 PNGs the chapters reference. No hidden or temporary files.
- **Reproducibility.** Outputs were identical between runs apart from the `generated` time stamps.
- **Run order.** Some scripts read others' JSON. Order used: `00_baseline_check` → `ch12_debris` → `ch02`…`ch08` → `ch10` → `ch09` → `ch13` → `ch11` → `ch14` → `ch01` → `review_independent_checks`; figures after. `ch12_debris.py` now takes about 4–5 minutes (adaptive integrator inside bisections).

## 2. Numbers

### 2.1 The 0.06-year lifetime difference with L2 (found and fixed)

L1's lifetimes (5.01 / 14.22 yr natural, 1.51 / 4.23 yr after disposal) ran 0.06–0.07 yr longer than L2's (4.95 / 14.15, 1.46 / 4.17) for the same model (CIRA-72, ×0.35 at solar minimum, B = 77.9 kg/m², stop at 120 km). Cause: `00_baseline_check.py` and `ch12_debris.py` integrated the orbit-averaged Gauss equations with an explicit Euler step of 0.2 % of the semi-major axis, which evaluates density at the top of each step and so under-predicts decay. Evidence: (i) the time-rescaling limit requires t(k = 0.35)/t(k = 1) = 1/0.35 = 2.857 exactly, and the script gave 2.836; (ii) shrinking the step (0.0005, 0.0001) moved the result monotonically towards 4.95; (iii) an adaptive ODE solve and a trapezoid quadrature of t = ∫B/(ρ√(μa))da both give 4.951 / 14.145 yr.

Fix: both scripts now use `scipy.integrate.solve_ivp` (RK45, rtol 1e-8) on the same orbit-averaged equations, with a terminal event at 120 km perigee. Results now equal L2's to the second decimal and still reproduce prop.yaml's rounded values. Dependent numbers changed and were corrected everywhere (chapters 1, 5, 9, 11, 12, 13; Appendices B, C, E, F; NUMBERS.md and NUMBERS_ch01/09/11/12/13; PLAN):

| Quantity | Was | Now |
|---|---|---|
| Natural decay, mean / solar min | 5.01 / 14.22 yr | 4.95 / 14.15 yr |
| Residual after disposal, mean / solar min | 1.51 / 4.23 yr | 1.46 / 4.17 yr |
| Margin to five years | 0.77 yr (15 %) | 0.83 yr (17 %) |
| FCC §25.122 total lifetime (2-yr / 3-yr) | 6.23 / 7.23 yr | 6.17 / 7.17 yr (still fails) |
| Max active phase for 6 yr, solar min / mean | 1.77 / 4.49 yr | 1.83 / 4.54 yr |
| Perigee, Δv for 5.0 yr | 404.7 km, 30.17 m/s | 405.8 km, 29.87 m/s |
| Perigee, Δv for 4.0 yr | 385.3 km, 35.65 m/s | 386.5 km, 35.31 m/s (+0.99 m/s) |
| Altitude for 5 yr, mean / solar min | 512.8 / 452.1 km | 513.6 / 452.8 km |
| Residual after a 30 m/s campaign | 5.03 yr (non-compliant) | 4.97 yr (compliant by 0.03 yr) |
| Re-entry dates (Ch 13), mean / solar min | 2030-03-07 / 2032-11-25 | 2030-02-18 / 2032-11-04 |
| Margin to the five-year limit (Ch 13) | 268 days | 289 days |
| Export-file retention end (Ch 11) | 2037-11-25, 11.4 yr | 2037-11-04, 11.3 yr |
| SpaceCDF disposal-orbit estimate, nominal / weak | 4.60 / 4.94 yr | 4.59 / 4.93 yr |

The 30 m/s result reverses a conclusion: §12.4.3 and Answer 12.8 were rewritten (compliant, but inside the model spread).

### 2.2 Scripted comparison

- A script extracted every decimal number from the chapters and appendices (2 133) and looked for each among all values in the analysis JSON/CSV outputs within the number's own rounding: 1 697 matched script output, 299 matched only NUMBERS files (problem givens, hand checks, regulation values), 137 matched neither. All 137 were inspected: regulation and section numbers (21.17, 25.283, 734.13 …), ground-station coordinates from `orbit.yaml`, numbers given in problem statements, and two derived values (64.2 % = 100 − 35.8 %; 28.6 m/s = 5 × 5.72 m/s). None was a mismatch.
- Each chapter summary was checked against that chapter's own script outputs (75 decimals; the 24 not matched automatically are clause numbers or values in scientific notation, all checked by hand).
- Targeted checks of more than 60 headline values against their JSON keys (PFD excesses, caps, designators, GSD/swath, filing dates, casualty expectation, reliability, lifetimes, export margins, register counts): all agree after the corrections above.
- Other mismatches fixed: Ch 1 Table 1.5 row A12 (final debris report) gave 2028-10-20 on an "ELR = decommissioning" assumption while Ch 13 gives 2028-11-02; `ch01_authorisation_map.py` now takes decommissioning from Chapter 13's calendar, so both chapters give 2028-11-02. `ch01_authorisation_map.py` and `ch09_regimes.py` no longer hard-code lifetimes (they read H4).

### 2.3 Independent recomputations

`analysis/review_independent_checks.py` (new; output `review_independent_checks.json`): 25 checks, 25 pass. Each uses a different route from the chapter script.

| Check | Chapter | Independent | Route |
|---|---|---|---|
| Natural lifetime, mean / solar min | 4.95 / 14.15 yr | 4.95 / 14.15 | Trapezoid quadrature of the decay integral |
| Residual lifetime 513 × 390 km, mean / solar min | 1.46 / 4.17 yr | 1.46 / 4.17 | Mean-anomaly averaging with Kepler solve, LSODA |
| Disposal Δv | 34.32 m/s | 34.32 | Specific orbital energy |
| Period from mean motion | 94.49 min | 94.49 | Round trip through Kepler's third law |
| GSD, swath flat / spherical | 33.39 m; 273.5 / 274.3 km | same | IFOV route; law of sines |
| Diffraction limit at 865 nm, 30 mm | 18.0 m | 18.0 | Rayleigh |
| Article 21 excess at nadir, SAFE / LOW / HIGH at 2 W | 24.8 / 15.2 / 12.2 dB | same | Closed form, flat-top PSD |
| Necessary bandwidths | 3 110 / 49 756 / 99 512 Hz | same | (1 + α)Rs from the coding chain |
| Slant range at 5° | 2 111.7 km | 2 111.7 | Law of sines |
| API date, latest ISED application | 730 d; 2026-02-15 | same | Ordinal days |
| P(N ≥ 2), Poisson | 5.245 × 10⁻¹⁰ | 5.245 × 10⁻¹⁰ | Exact Poisson tail |
| Disposal probability | 0.8552 | 0.8549 (σ 0.0006) | Monte Carlo, 4 × 10⁵ trials |
| 150 lbf; total impulse | 667.23 N; 816 N·s | same | Unit definition; m·Isp·g₀ |
| Max ground-track latitude; B | 82.61°; 77.9 kg/m² | same | 180° − i; m/(C_D A) |

## 3. Consistency

- **EOSAT-1 values** checked against `sim/configs/eosat1/` (orbit, ttc, payload, prop) and the series baseline: 513 km, 97.39°, TLE n = 15.24 rev/day, 12.0 / 12.40 kg, 1/2/5 W PA, 3 dBi, 2 025/2 200 MHz, 437.5 MHz beacon, 8 192 px × 5.5 µm at 84.5 mm, 0.400 kg, Isp 220–196 s, 0.33 N, T-0 2026-08-20, B = 77.9 kg/m², five stations. No contradiction found. The baseline's shared findings (PFD, UHF beacon, 45-minute rule, drag area, 505.8 km) are cited to their owner volumes as the baseline asks.
- **Cross-references.** A script checked every Figure/Table reference, numbering, order of first reference and figure files. Fixed: Chapter 2 figures out of order (2.2 cited before 2.1) and Chapter 12 (12.3 before 12.2) — swapped numbers, renamed scripts and PNGs (`fig_L1_02_1_launching_state`, `fig_L1_02_2_treaties`, `fig_L1_12_2_model_spread`, `fig_L1_12_3_disposal_decay`) and docstrings; Chapter 6's service-test table had no caption (now Table 6.1; the others renumbered 6.2, 6.3); twelve tables were never cited in text (2.4, 6.x, 7.1, 9.5, 12.6, 12.7, 14.2, 14.3, 14.5, A.1, B.1, C.1) — lead-in sentences added. Ch 5's "(§5.1.x)" references to CPC-2-6-02 were disambiguated from the book's own §5.1. All figure files referenced exist; no orphans.
- **Filing plan (L1-DR-01).** Chapter 1 recommended the hybrid while Chapter 5 adopted plan B. Chapters 1, 5, 14 and Appendix F now present the choice consistently as open for the author: the hybrid works only if the radio baseline, including the L1-DR-03 fix, can be frozen at PDR; otherwise plan B; Chapters 5 and 14 draw plan B for illustration.
- **Assumption tags.** In-text `[ASSUMPTION: …]` tags (10) were converted to plain words as the brief asks; the tags remain in NUMBERS files.

## 4. Findings

Final identifiers L1-DR-01 to L1-DR-20 applied throughout. Chapters 1–11 carried provisional IDs; they were mapped per chapter with placeholders (provisional and final numbers overlap) and every "(provisional number)" label removed. Mapping used: Ch 1 and 4: 01→01, 04→03; Ch 3: 03→02; Ch 5: 51→04; Ch 6: 61/62/63→05/06/07; Ch 7: 71/72→08/09; Ch 8: 81/82→10/11; Ch 9: 09→12; Ch 10: 10→13; Ch 11: 10→13, 11→14; Ch 12–14 were already final. Ch 13's "no compliant PA setting" is merged into L1-DR-03. Appendix F's provisional-to-final table was removed (the register is now Table F.1). Check: every ID in the chapters is in the register and every register entry appears in a chapter; Appendix B equals the script-generated register line for line.

## 5. Merges and plan

- `analysis/NUMBERS_ch*.md` → NUMBERS.md, `SOURCES_ch*.md` → SOURCES.md (§H), `EXTENSIONS_ch*.md` → EOSAT1_EXTENSIONS.md, `CHANGES_ch*.md` → CHANGES.md, each by chapter with final finding IDs; per-chapter files left in place (the CHANGES_ch files keep their drafting-time IDs and numbers as history).
- PLAN.md: structure table with as-written word counts, a "volume as written" section (deviations and a generated chapter record of sections, figures, tables, scripts and findings), Appendix F added, Appendix C redefined, stale lifetime and cap numbers superseded, open-question status.

## 6. Sources

- 78 keys are cited in the chapters; all are in SOURCES.md (§A–§H).
- Entries still at status I and cited were re-checked (SOURCES.md §I): ECSS-U-AS-10C, NASA-CA-HB, NASA-STD-8719.14 fetched and confirmed; ESA-SDM-REQ, ESA-SDM-CVG and ISO-24113 confirmed through ESA's space-debris-mitigation page and the ECSS notice; CA-RADIO-ACT title and citation confirmed by web search. Citations updated in Ch 12's reference list (NASA-CA-HB is Volume 1, Rev. 2, 1 August 2026; ESSB-ST-U-007 Issue 1 now at Rev. 1, October 2025; NASA-STD-8719.14C dated 5 November 2021).
- Fetches blocked in this session (re-try before publication): laws-lois.justice.gc.ca/eng/acts/r-2/, technology.esa.int (ESSB-ST-U-007 PDF), sdup.esoc.esa.int (ESSB-HB-U-002 PDF), iso.org/standard/83494.
- Removed citations: none (nothing found unverifiable). Content correction: Chapter 10 said ISED's debris decision asks for a re-entry assessment; the decision (D1–D19, Ch 12 Table 12.2) sets no casualty requirement, so the sentence now cites RSSSR Sch. 1 item 12 and NASA-STD-8719.14 instead. ISO 24113 (closed) is further reading only; no content drawn.

## 7. House style

Scripted scan (body text, headings/captions/tables excluded) for reversal frames, label-colon reveals, announced counts, summary closers, the stock-word list and em-dash density. Hits fixed by rewriting (16): "quietly" (front matter, back matter), "silently" (App A), "robust" non-technical (Ch 12), "not a ruling" and "for MEO and HEO, not for LEO" (Ch 1), "quoted, not recomputed" (Ch 12), "not only the time" (Ch 13), announced counts "Two points…", "Two things…", "Two features…", "Two lessons… First… Second" and "Three things stand out" (Ch 4, 9, 12, 13), the label-colon "The rule this book follows:" (App A), and the reversal frames "engineering guide, not legal advice" in a front-matter heading, the back matter, Ch 13 and App B. Seven remaining hits are literal factual contrasts (definitions quoted from statutes, "not subject to Section II … but …") and were left. Em dashes: 16 in 87 400 words of body text (0.18 per 1 000), all in labels. No summary closers or stock words remain. UK spelling: no US forms outside quotations and proper names ("authorization" in quoted treaty text; Defense, Center, Program, License in names).

## 8. Technical corrections (subject review)

1. Lifetime integrator (§2.1), and the reversed 30 m/s conclusion in §12.4.3 and Answer 12.8.
2. Chapter 4 §4.3.3: added the "for all conditions and all methods of modulation" case. An unmodulated carrier or unscrambled idle data concentrates power; an unmodulated carrier would give LOW and HIGH the SAFE excess (24.8 dB at 2 W). Design rules added: scramble the data and never radiate an unmodulated carrier, or cap that mode separately.
3. Figure 3.2 caption explained the two geodetic-height maxima wrongly (bulge argument inverted); now: maxima near the polar crossings because the WGS-84 surface is 21.4 km closer to the centre at the poles.
4. Chapter 10 L1-DR-13 basis corrected (§6).
5. Chapter 1/13 final-report date made one value (§2.2).
6. Checked and found sound: PFD derivation and Table 21-4 mask; RRC η₄ cases; Ch 3 J₂ nodal period and Problem 3.3 answer (a = 6 914 km, 544/528 km); Ch 6 beacon budget (29.09 dB at 5° reproduced by hand); Ch 8 CE90 = 2.146σ and the 35.8 m and 384.3 m values; Ch 10 casualty areas, Poisson thresholds 4.472 × 10⁻⁴ and 8.434 × 10⁻³; Ch 12 block reliability. Every chapter has learning outcomes, worked examples with checks, a summary, problems and answers (7–8 per chapter, all answered).

## 9. Open items for the author

1. PLAN questions Q1–Q8 remain open, notably Q2 (PFD design fix, L1-DR-03), Q3 (beacon band, L1-DR-05), Q7 (simulator export statement, L1-DR-14) and Q8 (legal review before publication).
2. Filing plan (L1-DR-01): choose plan B or the hybrid; the hybrid needs the PFD fix by PDR.
3. Lifetime margin: with the corrected integrator the solar-minimum margin is 0.83 yr; SpaceCDF's weak-cycle estimate (4.93 yr) still sits at the limit, so L1-DR-15 stands. L1 and L2 now quote one set of lifetimes; D3/S5 should confirm they use the same.
4. A 30 m/s campaign is now just compliant (4.97 yr); the success criterion of the disposal campaign is 29.87 m/s. O1's problem 19.5 may state otherwise and should be checked by the editor.
5. Re-fetch the four blocked sources (§6) and re-read the *Radiocommunication Act* text before publication.
6. Summary tables in Chapters 12–14 and the glossary tables carry no caption, unlike the rest of the book; decide whether summaries stay tabular.
7. Part III is about 8 000 words under plan (Chapter 9 is the comparison chapter); decide whether Denmark/ESA should be added (Q6).
8. `ch12_debris.py` takes 4–5 minutes; acceptable, but a precomputed curve cache would help the build.
9. The `tools/compliance` package proposed in TOOLS.md was not built; Appendix C documents the scripts instead.

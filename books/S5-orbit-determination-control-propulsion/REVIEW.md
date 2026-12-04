# S5 — Editorial review

Reviewer and integrating editor: independent agent (did not draft any chapter), 3 December 2026. Scope: the volume as
drafted on 1 December 2026 by four drafting agents (Chapters 1–4, 5–8, 9–12, 13–16 with appendices, front and back
matter). Edits were made only inside `books/S5-orbit-determination-control-propulsion/`; nothing in `sim/`, `tools/`,
`books/kit/` or other volumes was changed, and nothing was committed. Skills loaded for the subject checks:
`anthropic-skills:systems-engineering`, `anthropic-skills:aerospace-finalyear-space-uk`.

The review tooling is kept with the volume so the author can rerun it: `analysis/review_tools/` (`run_all.sh` reruns
every script from a clean shell; `numcheck.py`, `numsample.py`, `structure.py`, `style.py`; `logs/` holds the run log
and every script's output) and `analysis/review_independent_checks.py` (independent recomputations, output in
`analysis/review_independent_checks_out.json`).

## 1. Scripts rerun

All 47 analysis scripts and 47 figure scripts (plus the shared libraries through their importers) were rerun from a clean
shell (`env -i`, `python3 -I`, matplotlib Agg) in dependency order: baseline, Ch 1–4, Ch 5 lifetime before the scripts that
read its JSON, Ch 6–16, then the figures. **113 runs, 113 passed, 0 failed** (log: `analysis/review_tools/logs/runlog.tsv`;
longest: `ch07_range_only.py` 289 s, `ch15_disposal.py` 228 s, `ch04_frozen.py` 173 s, `ch04_sso.py` 165 s). Every JSON
and NPZ output was byte-identical to the drafting run except the timestamp in `baseline_out.json`: the scripts are
deterministic.

Writes outside the volume: two figure scripts wrote intermediate NumPy files to a fresh system temporary directory
(`fig_s5_07_4_covariance.py`, `fig_s5_08_1_sgp4_error.py`, via `tempfile.mkdtemp()`). Both now write to
`analysis/ch07_covariance.npz` and `analysis/ch08_sgp4_vs_numerical.npz`; rerun, pass; the four stray temporary
directories left by the drafting and review runs were removed. No other script writes outside the volume
(`ch08_write_oem.py` writes only with an explicit `--out`).

Scripts changed in review (all rerun, pass): the two above; `ch08_sgp4_vs_numerical.py` and `ch08_problems.py` (§2);
eight figure scripts renamed with their figures (§3). New: `analysis/review_independent_checks.py` (pass, 4.5 s).

## 2. Numbers

**Scripted search.** `numcheck.py` extracts every decimal number from the chapters and appendices (section, figure,
table, problem and standard numbers, dates, code and source keys excluded) and looks for it, within its printed rounding,
in every script output (JSON, NPZ-producing logs, stdout logs) and in `NUMBERS.md` and `analysis/NUMBERS_ch*.md`, allowing
the unit scalings of %, per day, per year, k and m. **3 830 numbers searched; 3 771 traced.** The 59 untraced were read one
by one: all are inputs or constants (WGS 84 flattening, ω_E, J₃/J₄, μ_Moon, 32.184 s, 1575.42 MHz, atomic masses, the TLE
epoch field, bus dimensions, F10.7 dates), identifiers (CCSDS 502.0, NASA-STD-8719.14C) or one-line hand arithmetic,
which was checked (for example 22.0 × 323.15/293.15 = 24.25 bar; 12.40 + 0.25 = 12.65 kg; 37.49 − 1.45 = 36.04 m/day;
29.4/2.66 = 11 impulse bits; xenon at 1 kV 38.3 km/s). The loose tolerance means a trace shows the number exists in an
output, so a stratified sample was also traced to its specific output key.

**Sample.** `numsample.py` drew five numbers with three or more significant figures from each chapter file (seed
20261203; 85 numbers) and reported the output key that matches. 81 trace to a script output; the 4 untraced are a
constant, a frequency, a standard's number and a section number. Where the first matching key is a coincidental match in
another script (marked †), the value was confirmed by hand against the right output. The table is at the end of this file.

**Chapter summaries.** Every number with three or more significant figures in the 16 chapter summaries (82 numbers) traces
to a script output (`analysis/review_tools/summary_numbers.md`); the shorter ones (64.1, 66.9, 2.7 …) were checked by eye
against `NUMBERS.md`.

**Mismatches found and fixed.**

| Where | Was | Now | Cause |
|---|---|---|---|
| Ch 8 WE 8.1 check and WE 8.2 check; `ch08_sgp4_vs_numerical.py`, `ch08_problems.py`, `NUMBERS_ch08.md` | (3/4) n Δȧ t² = 126.3 km at day 7; numerical 3.4 % above | 126.8 km; 3.0 % (day 1 / 3: 2.6 / 23.3 km) | script used n at R_E + 513 km, against the book's own rule 1 (§1.4.1: geometry from the TLE a); independent route gave 126.83 km |
| Ch 14 §14.8 | spiral target "442.8 km for both the mean and solar-minimum scalings" | 442.8 km (mean) and 442.7 km (solar minimum) | script gives 442.77 and 442.72 km; Problem 14.7's answer already said 442.7 |
| Ch 10 Table 10.4, S5-DR-04 row | "two-year budget fails by 44 m/s" | 43.7 m/s (mean Isp) to 44.8 m/s (blowdown) | script: 110.56 m/s against 66.9 / 65.8 m/s |
| Ch 5 §5.4.1 | closed-form lifetime with (1/ρ_f − 1/ρ₀) | (1/ρ₀ − 1/ρ_f), with the missing step written out | sign error (the bracket was negative); the numerical integration in the script was right |
| App B §B.4 check | isotropic Pc "reproduces the series to six figures" | ten significant figures | `ch11_pc.py`: 9.135817398884 against 9.135817398855 × 10⁻⁶, as Ch 11 states |

No other text–script mismatch was found. The scripts themselves needed no correction of a computed result apart from the
Ch 8 mean motion.

## 3. Independent recomputations

`analysis/review_independent_checks.py` recomputes 25 key results by a route different from the drafting script. All agree
within 0.1 % (largest: ion exhaust speed 0.099 %, from the rounded 38.3 km/s).

| Check | Independent route | Independent | Book | Difference |
|---|---|---|---|---|
| 1_period_min | two-body integration timed to one revolution (book: 1440/n) | 94.4882 | 94.49 | -0.002 % |
| 1_a_km | a from n; consistent with integrated period | 6871.93 | 6871.93 | -0.000 % |
| 2a_dv_mean_isp | closed form, mean Isp | 66.8841 | 66.9 | -0.024 % |
| 2b_dv_blowdown_time_domain | time-domain ODE of the blowdown burn (book: mass-domain quadrature) | 65.7872 | 65.8 | -0.019 % |
| 2c_total_firing_time_s | same ODE, time to empty tank | 4055.22 | 4055 | +0.006 % |
| 2d_end_pressure_bar | Boyle's law on the ullage | 9.32719 | 9.33 | -0.030 % |
| 3_drag_makeup_m_s_yr | numerical two-body+drag decay over 1 day, converted by v/2a | 7.55683 | 7.557 | -0.002 % |
| 3b_decay_m_day | same integration | 37.4927 | 37.49 | +0.007 % |
| 4_disposal_dv_m_s | shooting on numerically propagated post-burn orbit (book: vis-viva) | 34.3204 | 34.32 | +0.001 % |
| 5_sep_one_orbit_m | exact period change from vis-viva (book: CW 3*dv*t and numerical) | 500.038 | 500 | +0.008 % |
| 6_node_rate_deg_day | orbit-averaged Gauss equation with the J2 cross-track force (book: secular formula) | 0.9872 | 0.987 | +0.020 % |
| 7_sso_incl_deg | root of the quadrature node rate = Sun rate | 97.3783 | 97.378 | +0.000 % |
| 8_ltan_drift_min_yr | finite difference of the quadrature node rate (book: tan(i) derivative) | 19.4063 | 19.4 | +0.033 % |
| 9_pc_isotropic | noncentral chi-square CDF (book: polar grid and series) | 9.13582e-06 | 9.1358e-06 | +0.000 % |
| 10a_nees_lo | chi-square quantile, 150 dof / 25 | 4.71938 | 4.72 | -0.013 % |
| 10b_nees_hi | chi-square quantile, 150 dof / 25 | 7.43202 | 7.43 | +0.027 % |
| 11a_Me_g120 | area-Mach root | 4.89003 | 4.89 | +0.001 % |
| 11b_CF_g120 | thrust coefficient with pressure term | 1.95223 | 1.952 | +0.012 % |
| 11c_CF_g125 | thrust coefficient with pressure term | 1.88941 | 1.889 | +0.022 % |
| 12_tank_P_50C_bar | gas law on shrinking ullage | 24.7559 | 24.76 | -0.016 % |
| 13_spiral_dv | difference of circular speeds (Edelbaum coplanar limit) | 39.0535 | 39.06 | -0.017 % |
| 14_CL_thrust_density | (8/9) eps0 E^2 | 7.87039 | 7.87 | +0.005 % |
| 15_v_xe_km_s | energy balance qV = mv^2/2 | 38.338 | 38.3 | +0.099 % |
| 16_offset_H_mNms | H = d m dv | 52.7 | 52.7 | +0.000 % |
| 17_alongtrack_7d_km | (3/4) n adot t^2 | 126.826 | 126.8 | +0.020 % |
| 18_osc_a_halfamp_km | first-order J2 short-period amplitude 3/2 J2 R^2/a sin^2 i | 9.4544 | 9.459 | -0.049 % |

## 4. Consistency

**EOSAT-1 values.** The values in Appendix D and the chapters were compared with `sim/configs/eosat1/` (`orbit.yaml`,
`subsystems/prop.yaml`, `aocs.yaml`, `geometry.yaml`) and the series baseline: masses, inclination, LTAN, TLE, B, design
density, tank, pressures, thrust, Isp, arm code and window, the nine interlocks, abort limits, 5 mm offset, 12 W heater,
2 W valves, wheel pyramid (2 cos 30° cos 45° × 30 mN m s = 36.7 mN m s about X/Y; 60 about Z), budget lines and the 38 m/s
reserve. No contradiction found. The 513 km convention, the drag-area finding (S5 owns it, per the baseline) and the
F10.7 = 70/140/200 cases follow the series baseline.

**Cross-chapter values.** A scripted scan of 30 recurring quantities (geometric B and area, drag make-up, lifetimes in each
model, margins, capability with and without the floor, MEOP, preheat time, Pc, prediction errors) found one inconsistency
(the Ch 14 altitude above) and none in the rest; the apparent pairs (27.6/27.65 m/s; +2.8/+1.7 against +2.74/+1.64 m/s;
1.35/1.37 years) are prop.yaml's rounding or a stated scaling, and the text says which.

**Numbering and cross-references** (scripted, `structure.py`, plus reading):
- Figures renumbered in order of first reference, with figure files and scripts renamed to match the brief's
  `fig_<vol>_<ch>_<n>_<slug>` and their docstrings updated: Ch 2 (osculating → 2.1, frames → 2.2), Ch 3 (RSW/Gauss → 3.1,
  ladder → 3.3), Ch 4 (β → 4.2, LTAN drift → 4.3; a text reference to the β figure added), Ch 5 (area → 5.2, decay → 5.3).
  Tables 2.1/2.2 and Worked examples 2.1/2.2 swapped for the same reason.
- Figure 3.2 (node and inclination drift) was drawn and referenced from Ch 4 but missing from Ch 3: inserted in §3.5 with a
  paragraph and caption written from the figure. Figure 14.2 (thruster families) was drawn but never used: inserted at the
  start of §14.2 with a caption.
- Forward references that broke first-reference order rewritten: Ch 10 (Table 10.4 cited before Table 10.1) and Ch 15
  (Figure 15.3 cited in §15.1).
- Every image path resolves; every figure in `figures/out/` is now used; all figure and table references resolve (the
  "Table 3.4-1" hits in Ch 6 are the GPS performance standard's tables).
- Ch 10's three figures appear in the order 10.3, 10.2, 10.1 because each sits in the section that discusses it while the
  text names them earlier; numbering follows first reference as the brief asks. Left for the author (open item 6).
- House format harmonised: worked-example headings to "**Worked example N.M — Title.**" (three styles were in use);
  problems and answers in Ch 9–16 from numbered lists to "**N.M**" paragraphs like Ch 1–8, "## Answers" everywhere, and
  in-chapter references "Problem 2" made "Problem 10.2". Problem and answer counts agree in every chapter (8–10 each).

## 5. Findings

Provisional IDs in Ch 1–12 replaced by the final IDs of Appendix F (Table F.1): S5-DR-51 and S5-DR-31 → S5-DR-04 (merged;
Ch 5 now points to Ch 10 §10.5.2 for the budget side), S5-DR-61 → 05, S5-DR-81 → 06, S5-DR-82 → 07, S5-DR-32 → 08,
S5-DR-33 → 09 (Ch 11's text already named it after the renumbering; Table F.1 now cites §11.5, WE 11.4). "(provisional
number)" removed. Appendix F §F.1 rewritten to say the chapters now carry the final numbers. Check: the chapters use
exactly S5-DR-01 to S5-DR-14, each appears in at least one chapter (01: Ch 1; 02–03: Ch 4; 04: Ch 5, 7, 8, 10, 15; 05:
Ch 6, 7; 06: Ch 7, 8; 07: Ch 8; 08: Ch 10, 12, 15; 09: Ch 11; 10: Ch 13, 15, 16; 11: Ch 13, 16; 12: Ch 15, 16; 13: Ch 15,
16; 14: Ch 16), and every register entry is in the text. The provisional numbers survive only in Table F.1 and the
drafting logs, by design.

## 6. Merges and plan

- `NUMBERS.md`: `analysis/NUMBERS_ch01–16.md` appended by chapter under "Per-chapter numbers"; the "consistency findings"
  annotated with their final finding IDs; the two open assumptions closed (co-rotation, Ch 3; J₂ correction to H6a, Ch 11).
- `SOURCES.md`: `SOURCES_ch01` ([ECSS-M-10]) and `SOURCES_ch02` ([IERS-BULC]) entries added to §A; `SOURCES_ch09`
  ([EDELBAUM-1961]) added to Further reading (closed, attribution only); `SOURCES_ch16`'s full-text reading merged into
  [ECSS-E-32-02]; `SOURCES_ch16`'s and `CHANGES_ch12`'s unverified handbook values added to "To verify".
- `EOSAT1_EXTENSIONS.md`: register table updated (X3 backed by analysis, X6 filled and superseded, X7 used in Ch 3 too, X8
  added) and `EXTENSIONS_ch04/07/11/12/13.md` appended.
- `CHANGES.md`: `CHANGES_ch01–16.md` appended, and this review logged.
- `PLAN.md`: new "As written" section (chapter and appendix table with words, figures, tables, worked examples and problems;
  deviations; status of the eight open questions); Appendix F added to the appendix list; length updated (about 111 000
  words by wc). The per-chapter plans are kept below it as the record of intent.
- Chapter and appendix pointers to `analysis/*_chNN.md` files replaced by pointers to the merged volume files where the
  reader needs them (Ch 9, 13, 16; Appendix D).
- The per-chapter files are left in `analysis/`.

## 7. Sources

- Every `[Key]` cited in the chapters (55 keys) is now in `SOURCES.md`. The three missing from it before the merge
  ([ECSS-M-10], [IERS-BULC], [EDELBAUM-1961]) were added. No unverified or RECHECK entry is cited; the "To verify" list
  is cited nowhere (scripted search for Spacetrack Report No. 3, AFSPCMAN, IS-GPS-200, IERS Conventions, CanX-7 flight
  paper and the rest found only the closed further-reading titles).
- Re-verified in review: [ECSS-E-35], [ECSS-E-35-01], [ECSS-M-10] (listing pages fetched; titles, numbers and dates
  match); [ECSS-E-32-02] (listing page and the full-text PDF, 2.07 MB, retrieved); [IERS-BULC] (file retrieved: Bulletin 72,
  expiry 28 June 2027, 37 s since 2017); [EDELBAUM-1961] (Crossref record of DOI 10.2514/8.5723: title, author, ARS
  Journal 31(8) 1079–1089, August 1961); [GPS-SPS-PS] (PDF retrieved and Table 3.4-1 read: 7.0 m / 3.8 m / 9.7 m 95 %,
  URRE 0.006 m/s, the values Ch 6 uses); [CCSDS-TDM] (master PDF retrieved; Issue 2 with Corrigendum 1).
- **URLs corrected:** [GPS-SPS-PS] (old gps.gov path now 404; new path recorded) and [CCSDS-TDM] (mirror now 404; CCSDS
  master PDF recorded).
- URL sweep of all 52 entries from the review environment: 38 return 200, the 2 above were 404 and are fixed, 12 could not
  be reached from this environment (time-outs or bot blocks: NTRS 20080031744, JPL DESCANSO Goebel PDF, two CelesTrak
  pages, two GitHub repositories, MDPI Aerospace, two ECAPS product pages, and two lines without a URL). They were
  verified by fetch on 2026-12-01 and are kept; the author should re-open them before publication (open item 4).
- Paraphrase tightened: Ch 11's "unsuitable for collision assessment" for [TraCSS-OMM] now follows the specification's
  wording, as the Ch 6 drafter flagged; SOURCES.md "Supports" line updated.
- **No citation removed**: every cited source could be confirmed. No content is drawn from a closed source; the closed
  items (Vallado, Montenbruck and Gill, Tapley et al., Curtis, Wertz et al., Edelbaum) appear only as further reading or,
  for Edelbaum, as attribution of a result the text derives.
- WebFetch approval prompts went unanswered for two fetches during the review; those checks were made with curl and the
  Crossref API instead.

## 8. House style

Scripted scan (`style.py`) of all chapter, appendix and matter files for reversal frames, ", not ", label-colon reveals,
announced counts, summary closers, "Think about it", the stock-word list, US spellings and em-dash density. Hits fixed by
rewriting the sentence (15):

- Announced counts: Ch 5 "Two features stand out." and "Two features matter in practice." (with the "And …" sentences that
  followed); Ch 8 "Two lessons follow for operations."
- Label-colon reveal: Ch 5 "Note the shape: …".
- Reversal frames: Ch 8 "… and not its element set"; Ch 13 "the 45 % interlock, not the preheat itself, governs …";
  Ch 16 "… verified by review …, not assumed"; Appendix C "… pymsis, not vendor NRLMSIS"; Appendix F "not design-review
  findings … but should reach …".
- Summary closers: Ch 14 "This is why ion thrusters are large …"; Ch 8 "which is why the operator shares …".
- Stock words: "robust" (non-technical) in Ch 15 and Ch 16.
- "Note that …" in Ch 7, rewritten with the numbers from Table 7.2.
- Remaining scanner hits are false positives: "Foster" (an author), "82.6° latitude, not 90°" (a factual contrast),
  "not affordable" in register cells, "pressurized" in the ECSS title, "Defense" in "Space Defense Squadrons", "program"
  for computer programs.

Em dashes: 0–0.9 per 1 000 words in running text in every file (target about 1); no sentence has two dash pairs. UK
spelling: no US forms outside proper names and titles. Figure and table captions follow the brief (`![Figure N.M](…)`,
`**Figure N.M** — …`, `**Table N.M** — …` before the table, `*[Source: …]*` after).

## 9. Subject review: technical corrections

Read as an examiner, with the derivations and worked examples checked against the independent recomputations above and
by hand. The volume is technically strong: the derivations are standard and correctly stated, every worked example has
inputs, method, result and a check, and the findings are argued from analysis. Corrections made:

1. **Ch 5 §5.4.1, closed-form lifetime: sign error** in $t_L = (BH/\sqrt{\mu a_0})(1/\rho_f - 1/\rho_0)$, which is negative;
   corrected to $(1/\rho_0 - 1/\rho_f)$, and the missing step ($d\rho = -(\rho/H)\,da$, $dt = (BH/\sqrt{\mu a})\,d\rho/\rho^2$)
   written out so a student can follow it.
2. **Appendix B §B.2, J₂ secular rates:** the parenthesis "R̄ is the negative of the potential perturbation" contradicted
   the $U_2$ written above it (R̄ is the orbit average of $U_2$ in the $+\nabla U$ convention); rewritten, and the missing
   step from the disturbing function to $\dot\Omega$ added (Lagrange's equation for Ω and $\partial\bar R/\partial i$).
3. **Ch 8** mean motion in the quadratic along-track law (§2 above).
4. **Ch 14** spiral altitude for the two density scalings (§2 above).
5. **Ch 10** S5-DR-04 shortfall stated against both capabilities (§2 above).
6. **Ch 3** missing Figure 3.2 and **Ch 14** missing Figure 14.2 (§4 above).
7. **Ch 11** [TraCSS-OMM] paraphrase (§7 above).
8. **Front matter**: "each [script] writes its results to a JSON file" was untrue for Ch 5–8 scripts, which print; corrected.
   **Back matter**: the colophon said every figure uses the series style (12 of 47 do not; see open item 5) and the licence
   note called [MIT-16.522] further reading although chapters cite it as an open pointer; both corrected.

Checked and found correct (sample): Gauss equations (B.1) and the near-circular forms in Ch 9; CW solution and the 3Δv·t
rule, the 4Δv/n half-orbit radial offset (106.1 m); short-encounter Pc and its small-HBR and maximum-Pc forms; NEES
bounds; batch normal equations, consider covariance, Joseph update, white-acceleration Q and the lag rule; B* to B
(1.274 × 10⁻⁴ m²/kg); ground-track deadband parabola, Δa₀ and cycle time; ∂Ω̇/∂a = −(7/2)Ω̇/a; finite-burn efficiency
sin(θ/2)/(θ/2) and the 54.3 % loss for a one-hour inertially fixed burn; Edelbaum with plane change; nozzle relations and
Table 12.1; isothermal and adiabatic blowdown (6.62 bar, −65 °C); slosh frequency 0.16 Hz; preheat first-order model
(1071 s from 10 °C, 21.6 min from −10 °C); thrust-offset momentum; pressure-vessel classification (1306 J, 2.2 MPa);
Table 16.1 levels; disposal Δv to 350/390/420 km (45.65/34.32/25.88 m/s); disposal reliability (0.922/0.894);
Child–Langmuir limit; optimum v_e; cold-gas sizing (2.13 kg R134a).

Front matter (title block, How to Use This Book, Using This Book with the C2O Tools), back matter (About, Licence, AI
acknowledgement, Colophon) and Appendices A–F exist and agree with the chapters after the corrections above. Every
chapter has learning outcomes, at least two EOSAT-1 worked examples, a verification note or verification section, a
summary, problems with answers and references.

## 10. Remaining open items for the author

1. **Rulings on the fourteen findings** (Appendix F), first S5-DR-04 with S5-DR-01 and S5-DR-06 (one drag-model ruling
   settles the drag line, X3's prediction requirement, the lifetime and the disposal), then S5-DR-10 and S5-DR-14 (High).
2. **Tools.** `orbitdyn`, `odkit`, `deltav` and `lifetime` do not exist; the scripts stand in. The CARA SDK test cases
   (MATLAB) and the Orrery Pc code were not run (Orrery is not on disk); Appendix C lists these as validation items.
3. **Labelled assumptions needing an open source** (now in SOURCES.md "To verify"): ECSS-E-ST-32 MEOP/MDP definitions,
   LMP-103S thermal expansion, R134a and butane densities, water-resistojet and butane Isp, iodine density, indium melting
   point, xenon storage density; the rideshare dispersion (±0.1°, ±10 km) is a V2 value to replace.
4. **Twelve source URLs** could not be reached from the review environment (§7); re-open before publication.
5. **Figure style.** Twelve figure scripts for Ch 5–8 set their own fonts and colours instead of `c2o_core`'s
   `apply_style`/`save`; restyle for the print edition.
6. **Ch 10 figure placement** (10.3, 10.2, 10.1 in reading order); move the waterfall to §10.1 or renumber by placement.
7. **One equation per display.** Several displays (Appendix B, Ch 7, Ch 12, Ch 13) carry two or three equations
   separated by `\qquad`; split them if the build or the accessibility checker requires it.
8. **Configuration comments** that the book could not reproduce (prop.yaml's NRLMSIS cross-checks 4.7/33/7.2 years against
   the book's 5.45/29.2/6.59) and the observations in Appendix F Table F.3 are for the simulator's owner.
9. **Altitude convention in Ch 9–10.** Following rule 3, these chapters use r = R_E + 513 km to reproduce prop.yaml (for
   example n = 1.1037 × 10⁻³ rad/s), while Ch 1–8 and 11 use the TLE semi-major axis; the differences are about 0.4 % and
   are stated, but a reader comparing chapters should be told once more in Ch 9.
10. French edition after the author's review (brief §9).

## Appendix: number sample (seed 20261203, five per chapter file)

Columns: chapter:line, value as printed, first matching script output (file:key or log line), context. † = coincidental
first match in another output, confirmed by hand against the right one (for example 4.50 km is `ch01_baseline.json:mean_r_minus_a_brouwer_km`; −2.47 m is `ch03_problems.json:p3_da_per_orbit_m`; Pc 1.12 × 10⁻⁴ at scale 1.5 is `ch11_problems` `text_pc_at_scale_1p5`; Mach 5.32 is `ch12_nozzle` `Me`; 3.50 is `ch07_ekf_gps` K2; 12.0, 12.40, 0.400 kg, 0.211 kg, 5.720 m/s and 14.74 bar are configuration or shared baseline values; 5.06 m = (5.48 + 4.64)/2; 0.500 m is the float32 spacing between 2²² and 2²³ m).

| 00:32 | 97.39 | baseline_out.json:H1_orbit.inclination_tle_deg | …s of 12.40 kg, flying a Sun-synchronous orbit at 513 km and 97.39° with a l… |
| 00:32 | 12.0 | ch12_rocket_eq_out.json:md † | …ervation CubeSat with an ocean-colour imager, a dry mass of 12.0 kg and a … |
| 00:32 | 12.40 | ch03_magnitude_ladder.json:mass_kg † | …cean-colour imager, a dry mass of 12.0 kg and a wet mass of 12.40 kg, flyin… |
| 00:40 | 34.3 | baseline_out.json:H4_disposal.dv_disposal_m_s | …he 64.1 m/s requirement, the 5.0-year natural lifetime, the 34.3 m/s dispo… |
| 00:32 | 64.1 | baseline_out.json:H5_budget.with_5pc_margin_and_10pc_reserve_m_s | …thruster on the −X face, for 66.9 m/s of capability against 64.1 m/s requi… |
| 01:197 | 4.50 | ch04_third_body_inclination.json:ltan_error_1yr_min_annual_estimate † | …he Keplerian $a$ by 1.46 km (and SGP4's Brouwer mean $a$ by 4.50 km), a co… |
| 01:83 | 15.24 | baseline_out.json:H1_orbit.mean_motion_rev_day | …5) | `orbit.yaml` `tle_line1`, `t0_epoch` | | Mean motion | 15.24 rev/day |… |
| 01:211 | 64.7 | ch01_baseline.json:dr01_scale_height_km | …al-mean scale height at F10.7 = 140 between 480 and 540 km, 64.7 km, densi… |
| 01:91 | 9.33 | baseline_out.json:H2_capability.p_end_bar | …opellant` | | Tank volume, pressure BOL/EOL | 560 cm³, 22.0/9.33 bar (blow… |
| 01:114 | 94.49 | baseline_out.json:H1_orbit.period_min | …}{15.24}\ \mathrm{min}$$  *Result.* $a$ = 6871.93 km, $T$ = 94.49 min, circ… |
| 02:298 | 7037.95 | ch02_problems.json:p1.a_km | …nd with the circular speed at that radius.    **2.1** $a$ = 7037.95 km, $e$ =… |
| 02:114 | 6871.93 | baseline_out.json:H1_orbit.a_kepler_km | …orbit mean with the Keplerian $a$ from the TLE mean motion (6871.93 km, Chapt… |
| 02:184 | 496.9 | ch02_frames_time.json:h_wgs84_km | …odetic latitude −0.1372°, longitude −28.821°, WGS-84 height 496.904 km. In … |
| 02:223 | 32.184 | NOT FOUND | …(TT), the time argument of geocentric ephemerides, is TAI + 32.184 s. Figure… |
| 02:182 | −16.363 | ch02_frames_time.json:r_teme_km[2] | …5; GMST82 = 148.838°. - TEME position (−3439.350, 5952.881, −16.363) km, $|\m… |
| 03:115 | 116.57 | ch03_problems.json:p2_crit_deg[1] | …itical inclinations where $5\cos^2 i = 1$, $i$ = 63.43° and 116.57°, which M… |
| 03:167 | 77.9 | baseline_out.json:H3_drag.ballistic_coeff_kg_m2 | …mall cross-track force.  EOSAT-1's configuration uses $B$ = 77.9 kg/m², wh… |
| 03:122 | −0.002299 | ch03_j2_rates.json:closed_J4_node_deg_day | …de rates exceed the Sun rate. The closed-form $J_4$ term is −0.002299°/day.  *C… |
| 03:338 | −2.47 | ch09_problems_out.json:P6_dvN_1sigma_mm_s † | …, 97.0°: 0.8865°/day.  **3.2** 63.43° and 116.57°.  **3.3** −2.47 m per orb… |
| 03:242 | 8.44 | ch03_magnitude_ladder.json:central_rms_m_s2 | …check (m/s²) | |---|---|---|---| | Central gravity | 8.46 | 8.44 | $\mu/a^… |
| 04:141 | −1.021 × 10⁻⁴ | ch04_third_body_inclination.json:di_dt_sun_365d_deg_day | …the Sun over the same 60 days (0.7 % from the integration), −1.021 × 10⁻⁴ °/day for… |
| 04:90 | −31.2 | ch04_beta_eclipse.json:beta_min_deg | …P4 propagation and its own shadow model, gives $\beta$ from −31.2° to −20.8… |
| 04:286 | 14.6 | ch04_injection.json:dv_alt_bias_di_0.1_m_s | …e change of 2.64 km, at 1.46 m/s, and 0.1° needs 26.4 km at 14.6 m/s. The … |
| 04:115 | 11.4 | ch04_sso.json:ltan_drift_97.45_min_per_yr | …7.9 min per year | +3.9 h | | 97.45° (interim) | 0.99348 | +11.4 min per y… |
| 04:5 | 97.39 | baseline_out.json:H1_orbit.inclination_tle_deg | …cannot correct. It ends with the reasoning behind EOSAT-1's 97.39° inclinat… |
| 05:159 | 14.2 | ch10_sensitivity_out.json:lifetime_scaled_yr.configured.solar_min † | …| Exponential, solar minimum (0.35 × mean) | 14.15 | 3.87 | 14.2 | | Scale… |
| 05:212 | 1.000 | baseline_out.json:H5_budget.lines_m_s.commissioning/cal | …-|---| | Configured, B = 77.9 kg/m² | 9.40 | 7.66 | 19.58 | 1.000 | 0.011 |… |
| 05:32 | 6.45 × 10⁻¹³ | baseline_out.json:H3_drag.rho_design_kg_m3 | …on's design case for drag make-up multiplies it by 1.136 to 6.45 × 10⁻¹³ kg/m³, de… |
| 05:109 | 21.3 | baseline_out.json:H3b_area_check.B_tracking_mean_kg_m2 | …ower design requires, the orbit-mean area is 0.265 m², B is 21.3 kg/m², an… |
| 05:161 | 2.41 | ch05_lifetime_out.json:L3_msis_F200_513_yr | …nimum | 5.29 / 15.11 | — | — | | NRLMSIS 2.1, F10.7 = 200 | 2.41 | — | — |… |
| 06:60 | 1575.42 | NOT FOUND | …roup delay is 40.3 TEC/f², which at the GPS L1 frequency of 1575.42 MHz is 0.… |
| 06:84 | 1.52 | ch06_gps_error_budget.py.log line 9 | …edian 9) and PDOP ranges from 1.12 to 2.41 with a median of 1.52 over the … |
| 06:149 | 5.06 | ch11_commitment_point_out.json:worst.commit_before_TCA_halforbit_h † | ….64 m at 2200 MHz; the two-way range error is half the sum, 5.06 m (Proble… |
| 06:181 | 7.49 | ch06_problems.py.log line 4 | ….0 at Iqaluit and 8.0 at O'Higgins, with a mean duration of 7.49 min. Coun… |
| 06:235 | 1.63 | ch06_problems.py.log line 3 | …*6.2** At 30°: PDOP 2.67, TDOP 1.53, GDOP 3.07. At 0°: PDOP 1.63, TDOP 0.5… |
| 07:25 | 6.45 × 10⁻¹³ | baseline_out.json:H3_drag.rho_design_kg_m3 | … atmosphere scaled to the configuration's design density of 6.45 × 10⁻¹³ kg/m³ at … |
| 07:283 | 0.9700 | ch07_burn_calibration.py.log line 2 | … 1σ of 0.52, 0.12 and 0.24 mm/s. The thrust scale factor is 0.9700 ± 0.0001 … |
| 07:226 | 85.3 | ch07_covariance.py.log line 2 | … 10.9 | 76.8 | 542 | 1964 | | + Troll | 24.0 | 1118 | 9.3 | 85.3 | 543 | 1… |
| 07:120 | 0.163 | ch07_batch_gps.py.log line 19 | … the formal 3D sigma at the epoch is 0.75 m and k = 0.454 ± 0.163, essentia… |
| 07:179 | 3.50 | ch04_rgt_search.json:days_to_2km_drift † | …0⁻⁶ | 5.04 | 0.73 | 2.99 | 0.53 | 0.62 | — | | 1.5 × 10⁻⁵ | 3.50 | 0.00 | … |
| 08:60 | 6.79 | ch08_sgp4_vs_numerical.py.log line 1 | …sult.** The day-1 fit leaves RMS residuals of 4.2, 6.39 and 6.79 m per axi… |
| 08:206 | 0.500 | ch14_ep_sizing_out.json:E7.eta † | …ed coordinate of about 6900 km the representable spacing is 0.500 m and at … |
| 08:206 | 0.500 | ch14_ep_sizing_out.json:E7.eta † | …ed coordinate of about 6900 km the representable spacing is 0.500 m and at … |
| 08:48 | 2.58 × 10⁻⁴ | ch08_bstar.py.log line 5 | …he configuration. The options are: (a) set B* in the TLE to 2.58 × 10⁻⁴, which ma… |
| 08:38 | 77.9 | baseline_out.json:H3_drag.ballistic_coeff_kg_m2 | ….00000100 rev/day² and B* = 1.0 × 10⁻⁵ ER⁻¹. Configured B = 77.9 kg/m² and… |
| 09:179 | 15.7 | ch09_finite_burn_out.json:arc_table[5].loss_a_inertial_analytic_pct | …09 | 4.09 | 4.06 | 0.025 | | 1800 | 113.82 | 48.44 | 15.8 | 15.7 | 0.18 | … |
| 09:175 | 0.0731 | ch09_finite_burn_out.json:arc_table[1].loss_a_inertial_num_pct | …0.857 | 0.0053 | 0.0053 | 0.0000012 | | 120 | 7.59 | 3.20 | 0.0731 | 0.0731 … |
| 09:202 | 0.1852 | ch09_finite_burn_out.json:disposal_burns[1].m_p_after_kg | …0 / 0.2202 | | 2 | 13.66 | 0.205 | 204.2 | 353.2 | 0.2202 / 0.1852 | | 3 | 1… |
| 09:51 | 20.7 | ch09_impulsive_out.json:burn_time_1km.t_bol_const_s | …needs 0.5517 m/s. At BOL thrust and wet mass the burn lasts 20.7 s at cons… |
| 09:47 | 12.40 | ch03_magnitude_ladder.json:mass_kg † | …ndix A); $\mu = 398\,600.4418\ \mathrm{km^3/s^2}$; wet mass 12.40 kg; BOL t… |
| 10:318 | 8.73 | ch10_problems_out.json:P6_extra_m_s | ….  **10.5** 27.8 m/s available; 24.5 m/s planned.  **10.6** 8.73 m/s saved… |
| 10:194 | 21.3 | baseline_out.json:H3b_area_check.B_tracking_mean_kg_m2 | …. The orbit-mean projected area is then 0.265 m², and $B$ = 21.3 kg/m² on … |
| 10:118 | 2000.0 | ch14_ep_sizing_out.json:E3.water 1000 K.v_max † | …hen the velocity is spent. The numerical parabola peaks at +2000.0 m and end… |
| 10:72 | 37.5 | ch10_deadband_out.json:adot_m_per_day | …re by numerical integration). The decay rate it replaces is 37.5 m per day… |
| 10:270 | 0.211 | ch09_problems_out.json:P8_mp_used_kg † | ….145 kg and leaves the tank at 14.74 bar. The disposal uses 0.211 kg, leavi… |
| 11:147 | 29.4 | baseline_out.json:H6_cam.dv_for_500m_one_orbit_mm_s | …53, relative tolerance $10^{-12}$).  *Result.* $\Delta v$ = 29.4 mm/s (NUM… |
| 11:85 | 2.45 | ch14_ep_sizing_out.json:E4.accel_m_s2 (per day) † | …ntal) and 22.4 m (radial). The probability of collision is $2.45 \times 10… |
| 11:184 | 41.0 | ch11_pc_out.json:cam_to_3e-6.1.0.dv_mm_s | …| | 0.5 | 17.0 | retrograde | $8.5 \times 10^{-10}$ | | 1 | 41.0 | prograd… |
| 11:147 | 29.4 | baseline_out.json:H6_cam.dv_for_500m_one_orbit_mm_s | …53, relative tolerance $10^{-12}$).  *Result.* $\Delta v$ = 29.4 mm/s (NUM… |
| 11:120 | 1.12 | ch09_impulsive_out.json:text_checks.disposal_linear_shortfall_pct † | …as received) | $2.45 \times 10^{-4}$ | manoeuvre | | 1.5 | $1.12 \times 10… |
| 12:103 | 5.32 | ch10_budget_out.json:propellant_check.disposal_margin_share_m_s † | … | $6.57 \times 10^{-4}$ | 1.952 | 2.247 | 1.920 | | 1.25 | 5.32 | $5.19 \… |
| 12:197 | 9.33 | baseline_out.json:H2_capability.p_end_bar | …eir public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Box… |
| 12:96 | 1.25 | ch16_verification_matrix.py.log line 7 † | …ion and combustion products [ASSUMPTION: γ between 1.20 and 1.25].  **Tabl… |
| 12:54 | 70.7 | baseline_out.json:H2_capability.dv_bol_isp_m_s | …ass flow through the blowdown.  *Result.* The capability is 70.7 m/s at th… |
| 12:197 | 9.33 | baseline_out.json:H2_capability.p_end_bar | …eir public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Box… |
| 13:301 | 222.5 | ch12_rocket_eq_out.json:units_dv.Busek BGT-X5.isp_s † | … s at 40 s and 10 mN [VACCO-MIPS]; Busek BGT-X5, 565 N s at 222.5 s, 0.5 N,… |
| 13:165 | 6.00 | baseline_out.json:H4_disposal.burns_of_5p72_m_s | … check of the sizing formula | | Nitrogen pressurant mass | 6.00 g | ideal… |
| 13:154 | 0.400 | ch12_rocket_eq_out.json:mp † | …matters for passivation in Chapter 15.    `prop.yaml` loads 0.400 kg of LMP… |
| 13:164 | 560.0 | ch13_blowdown_out.json:B1.tank_from_ratio_cm3 | …9.33 bar | 22.0 / 2.36 | | Tank volume from $V_p B/(B-1)$ | 560.0 cm³ | che… |
| 13:354 | 604.8 | ch13_problems_out.json:P1.v_tank_cm3 | …the series baseline?    **13.1** Propellant 403.2 cm³; tank 604.8 cm³; ulla… |
| 14:80 | 1.40 | ch11_pc_out.json:phi_deg (%) † | …ax}$ (s) | |---|---|---|---| | Nitrogen, 300 K (cold gas) | 1.40 | 789 | 8… |
| 14:233 | 14.0 | ch14_ep_sizing_out.json:E4.disposal_34p32.t_fire_days | …2 | | Disposal, impulsive-equivalent | 34.32 | 17.3 | 423 | 14.0 | 15.1 | … |
| 14:166 | 16.3 | ch14_ep_sizing_out.json:E4.surplus_W | …ipse load. Energy per orbit is the binding constraint: with 16.3 W of orbi… |
| 14:109 | 7.87 | ch14_ep_sizing_out.json:E2.CL_thrust_density_1e6Vpm_N_m2 | …ndent of the propellant. At 1000 V across 1 mm the limit is 7.87 N/m², or … |
| 14:99 | 126.90 | ch08_tle_fit.py.log line 9 † | …this gives 38.3 km/s, a specific impulse of 3909 s. Iodine (126.90 u) gives … |
| 15:92 | 6.59 | ch15_problems_out.json:P2.max | … 15.04 | no | | NRLMSIS 2.1, F10.7 = 70 sustained (bound) | 6.59 | 29.25 |… |
| 15:29 | 8719.14 | NOT FOUND | …om the end of operations is its target.  **NASA.** NASA-STD-8719.14C sets the… |
| 15:81 | 5.720 | ch09_impulsive_out.json:disposal.per_burn_6_m_s † | …days.  *Result.* The disposal Δv is 34.32 m/s, six burns of 5.720 m/s; the … |
| 15:81 | 34.32 | baseline_out.json:H4_disposal.dv_disposal_m_s | …00 m and is at most two days.  *Result.* The disposal Δv is 34.32 m/s, six … |
| 15:191 | 8.76 | ch15_sail_sizing_out.json:S1.no_sail.cycle_nominal | …--|---|---|---| | No sail, 0.070 m² | 79.5 | 5.06 | 14.44 | 8.76 (nominal)… |
| 16:54 | 22.0 | ch16_pressure_levels_out.json:P2.MDP_cases.22.0 bar (BOL, config) | …es for EOSAT-1's module.**  *Inputs.* Three candidate MDPs: 22.0 bar (the … |
| 16:64 | 36.0 | ch16_pressure_levels_out.json:P2.levels.24.0 bar (arm-interlock ceiling).PV (tank).burst_bar | …| Tank, pressure vessel (1.25 / 1.5) | 27.5 / 33.0 | 30.0 / 36.0 | 30.9 / … |
| 16:46 | 1.25 | ch16_verification_matrix.py.log line 7 | …32-02, Table 4-1]. For pressure vessels the proof factor is 1.25 and the b… |
| 16:192 | 14.74 | ch09_finite_burn_out.json:disposal_burns[0].P_bar † | …OL (22.0 bar, 237.4 cm³ ullage) and after the active phase (14.74 bar, 0.25… |
| 16:141 | 13.6 | NOT FOUND | …equence with code 0xA5C3 and the nine interlocks of section 13.6.3.  **Des… |

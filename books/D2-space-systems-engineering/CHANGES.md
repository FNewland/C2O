# D2 change log

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **D2-DR-24.** Appendix G: the 5.0 V imager rail that D2 registers (IF-EPS-PL-01, ICD line E-2) rests on a datasheet comment in `eps.yaml`, while P1-DR-18 finds no rail defined (P1-DR-19 is P1's record). Chapter text unchanged.

## 2026-12-15 — GenCube review applied (owner rulings of 15 December 2026)

Findings of `15a_books_D1_D2_D3_D4.md` (review of 15 December 2026) applied to D2. English only; no French copy of
this volume exists yet.

- **Legal notice.** New `# Notice` section in the front matter between the `legal-notice:v1` markers; one-line
  pointers at §14.5.1 and §15.2.
- **EEE parts tailoring brought into line with D4 (ruling 4).** Table 3.1: ECSS-Q-ST-60C moves from N to M (Level 2
  with derating for OBC, PDM and battery protection; dossier for bought units); the dependability row keeps
  derating. Counts 9 / 23 / 0 (were 9 / 22 / 1); §3.3.2, worked example 3A, summary, `ch03_tailoring.py`,
  `ch03_results.json`, Figure 3.1 and NUMBERS 3.1 updated. Worked example 3A and Table 3.1 now describe the iodine
  baseline (12.378 kg, no pressure vessel), since they were not labelled as a PDR-state example.
- **Two supply-voltage findings (rulings 1 and the earlier thruster ruling).** New §5.3.3 (interfaces of bought
  units) and Worked Example 5D (§5.6.5, Table 5.5): thruster 12–28 V and S-band transceiver 11–28 V on the
  24.0–33.6 V bus. New findings D2-DR-21 and D2-DR-22; register rows IF-EPS-PROP-01 and IF-EPS-TTC-01 annotated in
  Appendix A; `ch05_interfaces.py` §5D added and rerun (NUMBERS 5.24, 5.25). No design fix.
- **Stack conductance (0.6 W/K kept).** IF-TCS-OBC-01 taught as an assumed thermal ICD line; new finding D2-DR-23;
  measured range quoted with its source (NUMBERS 5.26).
- **Bought units.** Table 5.2 (address, pull-ups, terminations, hole tie, option sheet); §5.2.1 (vendor ICD plus
  option sheet as the IDD; ISO 11892); §5.6.1 (grounding, inhibit-chain and stack-connector lines missing from the
  generated register, count of 30 unchanged); §6.1.1 and Table 6.1 (as-ordered configuration and firmware as
  configuration identity); §7.2.1 (5 % class only for confirmed data) and a note after Table 7.3 (node masses
  against datasheet masses, to be confirmed); §12.2 (option-sheet variants and heritage category); §13.2.2
  (provider limit on similarity, to be confirmed).
- **New Chapter 17, Product Lines and Repeatable Builds** (about 2 000 words, first version; no fleet qualification
  route). Not yet written: a worked example on the second, buildable example; figures; a script. Lessons chapter
  keeps its number 16. Front matter Part IV, PLAN and §15.3.1 point to it. New §3.1.3 cites ISO 17981, ISO 11892
  and ISO 19683 as standards to obtain.
- **Stale values.** 0.40 kg → 0.378 kg in the Chapter 5 summary; 12.40 kg → 12.378 kg at §6.2.3 (deviation row),
  §13.5.2 and Problem 13.2; quiet period of 1800 s marked non-compliant in §5.4.1 and answer 5.4. NUMBERS 5.20, 5.21
  and P5.6, which still showed the former module, corrected from the rerun log.
- **Tools.** Front-matter note, TOOLS.md and Appendices B to D: `tools/se_trace` and `tools/review_pack` exist;
  the appendices are their pre-build specification.
- **Findings register.** Appendix G: D2-DR-21 to -23 in Table G.1; four series findings added to Table G.2; note
  on the reuse of the provisional numbers 21 and 22.
- **To be confirmed (listed in SOURCES.md section J2).** ISO titles and content; NPT30-I2 range against the current
  datasheet; transceiver range against the vendor datasheet; datasheet masses for Table 7.3; the rideshare
  guide's rule on similarity; all sources taken from the GenCube research files.
- **Scripts run.** `analysis/ch05_interfaces.py` (0.1 s, wrote `ch05_results.json`, log saved);
  `analysis/ch03_tailoring.py --json ch03_results.json`; `figures/scripts/fig_d2_03_1_ecss_tree.py`. Other scripts
  and figures were not rerun; Figure 5.1 is unchanged.

- **Second pass, 15 December: register lines.** Appendix G, Table G.2: the four series rows added earlier now
  carry the owners' finding numbers, assigned the same day in the other volumes (thruster range S5-DR-20 and
  S3-DR-28; transceiver range S8-DR-24 and S3-DR-29; stack conductance S2-DR-20 and S6-DR-23; battery energy
  S3-DR-30 with V2-DR-21 and V1-DR-20). External register line IF-SC-LV-03 in `analysis/ch05_interfaces.py` now
  states the three-switch inhibit chain and marks the 1800 s quiet period non-compliant against 2700 s, as §5.4.1
  and answer 5.4 already do (rerun, exit 0; only that line of `ch05_results.json` and the log changed; the line is
  not printed in a chapter table). `PLAN.md`: finding range to D2-DR-23. Appendix A's tables were compared with
  `analysis/appA_tables.md` line by line and agree. Left for the owner: IF-EPS-PL-01 and §5.2 to §5.6 give the
  imager a regulated 5.0 V rail from the `eps.yaml` datasheet comment, while P1-DR-18 says the configuration
  defines no payload rail; the two volumes should say the same thing.

## 2026-12-04 — Iodine propulsion baseline (revision pass, prose and scripts)

EOSAT-1 replaced the LMP-103S monopropellant module with an NPT30-I2-class iodine gridded-ion thruster
(`docs/compliance/EOSAT1_IODINE_BASELINE.md`). This pass brings D2 onto that baseline. The change itself is taught
as configuration change ECR-006 (Chapter 6), dated inside the X-07 schedule like ECR-001 to ECR-005.

- **Scripts.** All analysis scripts read the live `prop.yaml` (`isp_s`, `thrust_n`, `propellant_mass_kg`,
  `residual_propellant_kg`) and the low-thrust ΔV lines now in `d2_extensions.yaml` (eccentricity 1.62, disposal
  35.60 m/s); `isp_mean_s` removed; new `prop_unit_wet_mass_kg` (1.2 kg, brochure) and an `iodine:` block (arc
  length, life ratings, reserve rule, simulator power profile). `_former_prop.py` is kept only for passages that
  show the former design on purpose: Ch 1 WE 1B (the disposal change as decided), Ch 3 D2-DR-02 as raised at PDR,
  Ch 6 states S0–S5, Ch 7 comparison line, Ch 12 §12.6.2. New computations: starts, firing hours, impulse and power
  ratio (H3, 7C), start reserve and its drag break point (7C, 10, 14B), ECR-006 state S6 and iodine split (6A),
  iodine TRA (12C), three-reserve ELR analysis (14B). Decommissioning moved to ELR + 35 d for the 30.1-day campaign.
  Every script and figure script rerun 2026-12-04; `review_independent_checks.py` 46/46 (new checks: iodine
  capability, starts by variable-mass simulation, start-reserve factor).
- **Numbers that moved** (NUMBERS.md H1, H3 and the new revision table): wet 12.378 kg; unallocated 1.10 kg;
  wet by review 16.29 / 14.96 / 14.09 / 12.39 kg, margins −35.7 / −24.7 / −17.4 / −3.2 %; ΔV 354.3 m/s against
  65.75 (own rule) and 75.67 m/s (ESA), margins +288.6 / +278.7 m/s; 848 starts (7.8 × the 109 qualified),
  283 h, 814 N·s; start reserve met to 1.38 × design drag; ELR 575 starts (+75); trade 3.00 / 3.60; CER 6 573 kCAD;
  ISED notice 149 d before the ELR; unit audit 623 / 58 unknown.
- **Chapters.** Front matter; Ch 1 (WE 1B reading on the iodine baseline); Ch 2 (traces 31 pass, two fail;
  volatility with ECR-006; Table 2.3; answers); Ch 3 (D2-DR-02 as raised and its closure; SEP line for starts);
  Ch 4 (SysML listing and roll-up); Ch 5 (mass, ∂Δv/∂mp, problem 5.6); Ch 6 (ECR-006, state S6, 6B 1.10 kg, 6C,
  digest); Ch 7 (mass tables, new §7.5 with Table 7.5 life budget, history, Table 7.7; tables renumbered); Ch 8
  (product tree, trade rescored with three changes marked, TPMs); Ch 9 (PDR pack, problems 9.5, 9.8); Ch 10 (R-02 on
  starts, D2-DR-11, Table 10.5, problem 10.2); Ch 11 (CER table); Ch 12 (new §12.6.3 iodine TRA); Ch 13 (SR-DV-001
  closure, problem 13.1); Ch 14 (§14.5.1–14.5.3 rewritten, Table 14.4, D2-DR-16, -17, problems); Ch 15, 16;
  Appendices A (regenerated), B, C, D, E, G.
- **Findings.** D2-DR-02 closed for ΔV and re-scoped to thruster life; D2-DR-04, -06, -07, -11, -14, -16, -17, -19
  updated with the new numbers; new **D2-DR-20** (SSR-PROP-001/002 still describe the former module; the
  requirement texts are left unchanged for the author). Table G.2 lists the S5, S2, S1, V2, S3 and D4 propulsion
  findings D2 cites.
- **Tools.** `tools/se_trace`: D2 cases read live keys; new `examples/eosat1/d2_prop_unit.yaml`
  (`ext:d2.prop_unit.wet_mass_kg`); `d2_former_prop.yaml` kept (still read by `tools/missions`, not touched); four
  xfails removed from `tests/test_book.py`; trace, budget and CLI tests, nine benchmarks, VALIDATION.md and the
  validation notes updated: 74 passed, 2 skipped. `tools/review_pack`: two xfails removed, D-6 benchmarks and
  README updated, VALIDATION.md regenerated: 54 passed.
- **Sources.** RAFALSKYI-2021, THRUSTME-NPT30, EOSAT1-IODINE added (entries as verified for S5). The ThrustMe 2021
  SmallSat paper's test-hours figure quoted in the design note could not be confirmed from its abstract and is not
  used.
- **Open for the author.** The 200 kCAD propulsion cost line was estimated for the former module and is carried
  unchanged [ASSUMPTION]. ECR-006 is dated 2025-06-23 inside the teaching schedule; the as-flown ruling is
  2026-12-04. The trade-score changes in Table 8.2 are D2's judgement and are marked.

## 2026-12-01 — Integrating review (independent reviewer)

- Reran all 21 analysis and 42 figure scripts from a clean shell, twice: all pass, none writes outside the volume.
- Checked 884 number-log values, 2 783 text decimals and 158 summary numbers against the rerun output; 40 independent
  recomputations (`analysis/review_independent_checks.py`). Fixed: Ch 10 device-area ratio (2.47, total 3.47);
  Ch 9 requirement IDs; Ch 7 GSFC margin-definition statement; Ch 8 GSD threshold recast under SR-PL-001.
- Final finding IDs applied in Chapters 2–12 (39 occurrences, three duplicate pairs merged); Appendix G updated.
- Nine table captions added, tables of Ch 9–12 renumbered; Ch 9–12 problems renumbered; references added to Ch 1–4.
- Merged per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files into the volume files; PLAN.md "As written".
- Sources: 11 entries upgraded to verified, ECSS-S-ST-00 and -00-01 added, MarCO section rewritten from the paper.
- House-style scan and fixes; X-07 aligned with the series model philosophy. Full log in REVIEW.md.

## 2026-12-01 — Research plan pass (no chapters drafted)

- Read the drafting brief, the series README, O1 front and back matter and phase/readiness chapters, D1 Chapters
  1, 3, 5, 6, 8, 14, 15, 16, the EOSAT-1 configuration (mission.yaml, subsystems/*.yaml, procedure index, O1
  number log) and SpaceCDF (`design/`) routers, services and configs.
- Loaded the systems-engineering, aerospace PhD and final-year skills and read the listed on-disk references.
  Where the skill files disagree with primary sources (e.g. ECSS review placement, ECSS margin numbers), the plan
  follows the primary source (ECSS-M-ST-10C §4.4.3; ECSS-E-ST-10C Rev.1 §5.4.1.2; ESA SRE-PA/2011.097).
- Wrote PLAN.md (16 chapters in four parts, six appendices, ≈ 105 000 words), SOURCES.md (50 verified entries,
  further reading, and an unverified-candidates list), TOOLS.md (SpaceCDF and sim/ reuse; three proposed tools:
  reqtrace, margintrack, reviewpack), EOSAT1_EXTENSIONS.md (X-01…X-11), analysis/d2_extensions.yaml,
  analysis/00_baseline_check.py (run; output in analysis/baseline_results.json) and NUMBERS.md (H1–H6 with checks).
- Findings for the editor: (1) wet mass 12.40 kg exceeds the CDS Rev 14.1 6U typical maximum of 12.00 kg;
  (2) tcs.yaml node masses sum to 11.23 kg, not the configured 12.0 kg dry mass (0.77 kg unallocated);
  (3) the ΔV budget closes under EOSAT-1's own rule (+2.8 m/s) but not under ESA's assessment-study rule
  (−7.2 m/s); (4) design life is 2 years in prop.yaml and 3 years in eps.yaml.
- Limits of this pass: the web search quota ran out before all candidate sources were checked; the unverified
  ones are listed at the end of SOURCES.md and are not cited. Nine ECSS entries (marked † in SOURCES.md) were confirmed
  from ecss.nl search-result titles and file names only, because ecss.nl was unavailable at the end of the pass;
  open them in the next pass.

---

# Per-chapter drafting logs (merged 2026-12-01)

The drafting logs of each chapter pass, merged in chapter order; the files remain in `analysis/`. They print the provisional finding numbers used during drafting; Appendix G, Table G.3, maps them to the final D2-DR-nn identifiers.

<!-- merged from analysis/CHANGES_ch00.md -->

## CHANGES — Front matter, back matter and appendices (agent D2d, 2026-12-01)

- Wrote `chapters/00_front_matter.md` (title page, preface, "Using this book with the C2O tools"), made to agree with Chapters 1–16 as drafted: Part structure 1–4 / 5–8 / 9–13 / 14–16; tools T1 `se_trace` and T2 `review_pack` named as planned (TOOLS.md names reqtrace/margintrack/reviewpack); Chapter 4's SysML listing stated as not run in the kernel (per CHANGES_ch04).
- Wrote `chapters/99_back_matter.md` modelled on O1's (About, Licence, Generative AI, Colophon); figure fonts stated as Montserrat or DejaVu Sans (the scripts use both).
- Appendices: A data pack (`91_…`, tables generated by `analysis/appA_datapack.py` → `analysis/appA_tables.md`), B se_trace requirements (`92_…`), C margin tracker (`93_…`), D review_pack and EVM (`94_…`), E review cross-reference (`95_…`), F glossary EN/FR (`96_…`; French terms not in O1's glossary marked † for the translator), G register of design-review findings (`97_…`).
- Plan deviation: Appendix G (findings register) added to the six planned appendices, as the task asks for one register.
- Final finding IDs D2-DR-01…19 assigned in chapter order with merges: Ch2 DR-21 + Ch5 DR-52 → 01; Ch3 DR-22 + Ch7 DR-72 → 02; Ch5 DR-53 + Ch7 DR-71 → 04. Chapters 2–12 still print provisional IDs; Appendix G Table G.3 maps them (editor to replace). Chapter 9 §9.8.2 prints SR-PNT-001/SR-GSD-001 (now SR-AOCS-001/SR-PL-001).
- Inconsistency noted for the editor (not mine to fix): Chapter 2 counts TBD/TBC on its 47-requirement seed set (9/5/2) while Chapter 9 counts 11 TBD + 7 TBC on the 205-requirement baseline at PDR; Appendix A prints both, labelled.
- Process notes: other agents overwrote `/tmp/pb.json` and ran `sim/tools/procedure_audit.py`, which rewrites the tracked files `sim/workspace/audit/procedure_audit.{html,json}`; my first run of the auditor did the same and I restored those two files with `git checkout`; later runs of `ch13_verification.py` redirect the report. At the end of the pass the two files were unmodified.

<!-- merged from analysis/CHANGES_ch01.md -->

## CHANGES — Chapter 1 (drafting pass 2026-12-01)

- Wrote `chapters/01_lifecycle.md` (about 6 800 words): ECSS Phases B–F and reviews from ECSS-M-ST-10C §4.4.3 (opened,
  31 July 2008 issue), NASA KDPs and life-cycle reviews (NPR 7120.5F Tables 2-5/2-6), NPR 7123.1D processes, technical
  review purposes and App. F maturity terms, NASA SEH baselines, ECSS-E-ST-10C Table A-1, Stecklein cost factors;
  worked examples 1A (lifecycle map) and 1B (cost of the disposal change); 6 problems with answers.
- Script `analysis/ch01_schedule.py`; numbers in `NUMBERS_ch01.md`. Figures: fig_d2_01_1_lifecycle, fig_d2_01_2_eosat_gantt,
  fig_d2_01_3_error_cost (scripts in figures/scripts/).
- Plan deviations: script named ch01_schedule.py (task naming) instead of 01_schedule.py. Problem 1.5 classifies activities
  against NPR 7123.1D's 17 processes instead of ISO 15288 (ISO 15288 is closed; mentioned once as further reading).
- Placement note for the editor: D1 Table 1.2 puts SRR in NASA Phase A; ECSS-M-ST-10C puts SRR during Phase B and PRR at the
  end of Phase A. Chapter 1 states this once and follows ECSS.
- Cross-check with Ch 9: CRR at T0 + 28 d is inside O1's planning range except the worst case (31 d); text points to Ch 9's
  D2-DR-31. Disposal change dated as in Ch 6 (ECR-005, CDR RID, CCB April 2025).
- No new design-review finding in this chapter.

<!-- merged from analysis/CHANGES_ch02.md -->

## CHANGES — Chapter 2 (drafting pass 2026-12-01)

- Wrote `chapters/02_requirements_traceability.md` (about 7 700 words): spec tree (ECSS-E-ST-10C Annex J), TS
  (ECSS-E-ST-10-06C Annex A, §6.2), requirement characteristics and 27 forbidden terms (§8.2–8.3), NASA SEH App. C, allocation
  and derived requirements, budget allocation, RJF (Annex O), RTM (Annex N) with coverage metrics, config traces, TBD/TBC
  register and volatility. Worked examples 2A (audit), 2B (power allocation), 2C (trace to config, failing in a temp copy),
  2D (volatility); 8 problems with answers.
- Scripts: `ch02_requirements_metrics.py` (seed set of 47 requirements, metrics, traces through `c2o_core.eosat1` with
  provenance, volatility, finding, problem answers), `ch02_power_allocation.py` (runs sim/tools/power_budget.py as a
  separate process), `ch02_dv_trace.py` (perturbs a temporary copy of sim/configs/eosat1; asserts sim/ unchanged).
  Numbers in `NUMBERS_ch02.md`. Figures fig_d2_02_1_spec_tree, fig_d2_02_2_rtm, fig_d2_02_3_tbd.
- Extensions: `EXTENSIONS_ch02.md` E2-1 (phase of each X-10 change, adopting Ch 6's ECR dates) and E2-2 (seed set).
- Plan deviations: seed set has 47 requirements instead of ~200 (the metrics scale; X-04's ~200 left for se_trace). The tool
  is called T1 `se_trace` as in tools/TOOL_MAP.md (TOOLS.md says `reqtrace`); not built yet, so the chapter's script does
  the work and says so. Plan's `02_requirements_metrics.py` / `02_dv_trace.py` renamed to the ch02_ convention.
- Design-review finding **D2-DR-21** (provisional): SR-DAT-001/MR-005 rest on `image_size_mb` = 4.0 MB while the focal
  plane gives a 100.7 MB raw frame (25.2×); at HIGH the raw frame needs 6291 s (14.0 mean passes), 1573 s (3.5 passes) at
  compression 4; 24.7 % of a frame fits one pass. Options: define a region-of-interest/binned product as a payload
  requirement (recommended engineering fix); raise downlink capacity (O2); keep the 4 MiB abstraction and mark the trace as
  resting on an assumption. Owner P1 with O2. **Duplicate of Ch 5 D2-DR-52** (same gap on the data ICD): editor to merge.
- Other observations (not findings): SR-MASS-001 trace fails (existing X-02 finding, handled in Ch 6/7); the impact set of
  MR-002 misses SR-EOL-001 and SR-PL-001, used to teach the limit of declared traces.

<!-- merged from analysis/CHANGES_ch03.md -->

## CHANGES — Chapter 3 (drafting pass 2026-12-01)

- Wrote `chapters/03_standards_tailoring_plans.md` (about 7 600 words): ECSS branches from the March 2025 Trees (five
  branches including I), document types and DRDs, NASA directive/standard/handbook layers, ECSS-E-ST-10C clause 7
  pre-tailoring matrix (nine product types, codes X, –, //, >>), EARM, NPR 7123.1D App. H (FC/T/NA) and the
  tailoring/customisation distinction, SEP DRD (Annex D) with margin policy, NASA SEMP and HDBK-1009A modelling plan, PA plan
  DRD (ECSS-Q-ST-10C Annex A) and PA manager organisation (§5.1.1.1), PM–SE–PA roles. Worked examples 3A (32-standard
  applicability matrix), 3B (17 App. H rows), 3C (SEP margin policy); 7 problems with answers.
- Script `ch03_tailoring.py`; numbers in `NUMBERS_ch03.md`. Figures fig_d2_03_1_ecss_tree, fig_d2_03_2_org.
- Correction to skill guidance: the PA manager reports to the project manager with unimpeded access to higher management
  (ECSS-Q-ST-10C §5.1.1.1b); the text does not claim PA cannot be overruled. D1 §3.2.2 lists four ECSS branches; the March
  2025 Trees show a fifth (industrialisation); flag for D1 errata.
- Standard issues: where the Trees show both an issue and a revision in progress (E-ST-40C, E-ST-70-41C, Q-ST-60C,
  Q-ST-80C), the matrix names the standard without revision suffix and says the issue is fixed in the applicable-documents
  list.
- Design-review finding **D2-DR-22** (provisional): the SEP's ΔV rule decides closure: +2.8 m/s (EOSAT-1 rule) vs −7.2 m/s
  (ESA SRE-PA). Option 2 (ESA rule) needs 0.4436 kg propellant (+44 g, 358 of 560 cm³, end-of-blowdown 7.95 bar, wet 12.44
  kg); option 3 (405 km perigee) still −2.8 m/s under ESA; break-even maintenance margin 57 %. Recommended option 1 with an
  R-02 drag trigger, noting Ch 10 D2-DR-33 (ram-face drag area). **Same conflict as Ch 7 D2-DR-72**: editor to merge.

<!-- merged from analysis/CHANGES_ch04.md -->

## CHANGES — Chapter 4 (drafting pass 2026-12-01)

- Wrote `chapters/04_mbse_open_tools.md` (about 6 650 words including a 78-line SysML v2 listing): documents vs models
  and authoritative source, NASA-HDBK-1009A model planning/set-up/metamodel/pillars, SysML v2 concepts (OMG adoption
  21 July 2025), pilot implementation, EOSAT-1 textual model, Arcadia perspectives and Capella, SpaceCDF exporters
  (Capella, ReqIF 1.2, SysML v2, ECSS-E-TM-10-25), model-to-configuration direction by phase, CubeSat reference model and
  MBSE break-even. Worked examples 4A (model check), 4B (functional chain), 4C (exchange loss audit); 7 problems.
- Scripts `ch04_sysml_rollup.py` (parses the listing from the chapter file, the single source of the model) and
  `ch04_exchange_audit.py`; numbers in `NUMBERS_ch04.md`. Figures fig_d2_04_1_sysml, fig_d2_04_2_arcadia,
  fig_d2_04_3_exchange. New source OMG-REQIF in `SOURCES_ch04.md`.
- Plan deviations / unresolved:
  - The SysML v2 listing was **not run in the pilot implementation's Jupyter kernel** in this pass: GitHub release downloads
    are blocked from this environment. The listing uses a conservative subset of the textual notation; the chapter says the
    script checks its numbers without a SysML tool and makes running it Problem 4.1. Action for the next pass: parse it with
    the 2026-09.1 kernel and fix any syntax the release rejects (the chapter text and the regex script read the same block).
  - Worked example 4B describes SpaceCDF's Capella export from the exporter source; no Capella project was generated or
    opened (SpaceCDF server and Capella not run here). The plan's `models/eosat1.sysml` file is not created: the model lives
    in the chapter (files outside the named set were not written).
  - Loss audit 4C is a source-code audit with asserted patterns plus a stdlib ReqIF round trip; the SpaceCDF ReqIF adapter
    itself was not executed (its `reqif` dependency is not installed).
- Model findings shown in the text (not new DR numbers): the zero-mass `pcdu` part (no thermal node for the power
  conditioning unit; mass inside the X-01 unallocated line) and the unallocated 0.77 kg; the image-size gap D2-DR-21.
- Process note: while checking figures I ran every script in figures/scripts/, which regenerated the other chapters' PNGs
  from their own scripts (no script or source edited).

<!-- merged from analysis/CHANGES_ch05.md -->

## CHANGES — Chapter 5 (Interface Management and ICDs)

### 2026-12-01 — first draft
- Wrote `chapters/05_interface_management.md` (≈7 300 words): sections 5.1–5.6 per PLAN, worked examples 5A
  (EPS–payload ICD), 5B (space–ground link, 26.0 dB at 5°), 5C (launch mass line), 7 problems with answers.
- Analysis `analysis/ch05_interfaces.py` (results `NUMBERS_ch05.md`); figures `fig_d2_05_1_n2`, `fig_d2_05_2_icd_life`,
  `fig_d2_05_3_mco` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).
- Link budget recomputed by hand-coded equations and checked against `sim/tools/link_budget_ladder.py` (run
  2026-12-01): 26.0 dB both ways. MCO facts re-read from the MIB Phase I report (WebFetch, 2026-12-01).
- No new references; all citations are SOURCES.md keys. The series baseline file is cited as an internal document.
- Plan deviations: script named `ch05_interfaces.py` (task naming) instead of a PLAN name; the N² figure uses the
  `IF-` register derived from the configs (PLAN said "reqtrace IR-xxx", tool not built).
- Design-review findings (provisional IDs, to be renumbered):
  - **D2-DR-51** imager line rate/readout (244 Hz, 95.9 Mbit/s) not re-derived at 513 km (matched 210.8 Hz,
    82.9 Mbit/s; 15.7 % over-sampling). Options in §5.6.2. Owner payload/P1.
  - **D2-DR-52** 4 MiB image on the data ICD is 1/24 of the 100.7 MB physical frame (known config abstraction). Owner payload/O1.
  - **D2-DR-53** launch mass line controlled against CDS 12.00 kg, not the 6UXL slot; 0.40 kg excess. Owner V2.

<!-- merged from analysis/CHANGES_ch06.md -->

## CHANGES — Chapter 6 (Configuration Management and Change Control)

### 2026-12-01 — first draft
- Wrote `chapters/06_configuration_management.md` (≈6 600 words): sections 6.1–6.6 per PLAN; worked examples 6A
  (five config rulings as ECRs with budget replay), 6B (0.77 kg status-accounting finding), 6C (RFD on SR-MASS-001),
  6D (baseline manifest digest, number log); Hitomi case from the JAXA report (re-read via WebFetch 2026-12-01);
  8 problems with answers.
- Analysis `analysis/ch06_change_impact.py` (PLAN name `06_change_impact.py`; renamed to the task's `chNN_` form);
  results `NUMBERS_ch06.md`; ECR dating in `EXTENSIONS_ch06.md`.
- Figures `fig_d2_06_1_change_flow`, `fig_d2_06_2_change_timeline`, `fig_d2_06_3_baselines`.
- Plan deviation: the disposal reversal (as-flown 2026-10-30, after T0) is re-dated as ECR-005 after CDR; the text
  states the as-flown date. Chapter 1 (1B) should use the same ECR numbering if it re-dates the same change.
- Findings (provisional IDs):
  - **D2-DR-61** ECR-002 impact analysis missed the disposal analysis (natural life 4.8 → 14.2 yr at solar
    minimum, SR-EOL-001 lost for nine months) and the imager line rate. Owner system engineer.
  - **D2-DR-62** mass items sum to 11.23 kg vs 12.0 kg (= X-01). Owner system engineer with S1/S2.

<!-- merged from analysis/CHANGES_ch07.md -->

## CHANGES — Chapter 7 (Technical Budgets and Margins)

### 2026-12-01 — first draft
- Wrote `chapters/07_budgets_margins.md` (≈6 200 words): sections 7.1–7.8 per PLAN; worked examples 7A (mass at
  SRR/PDR/CDR/AR), 7B (power 41.2 %, continuous −2.2 %, duty 77.9 %), 7C (ΔV +2.8 vs −7.2 m/s), 7D (margin
  history); data/link/pointing in brief; 9 problems with answers.
- Analysis `analysis/ch07_margins.py` (PLAN: `07_margin_history.py`), asserting agreement with
  `00_baseline_check.py` H1–H3; results `NUMBERS_ch07.md`. `margintrack` not built (TOOL_MAP: `se_trace`), so own scripts.
- Figures `fig_d2_07_1_mass_envelope`, `fig_d2_07_2_power`, `fig_d2_07_3_dv`, `fig_d2_07_4_history`.
- The skill reference's ECSS margin table (20 % at PDR etc.) disagrees with the primary sources; the chapter follows
  ESA SRE-PA/2011.097 and D1 Table 8.4 (GSFC Rule 1.06) as recorded in SOURCES.md.
- Findings (provisional IDs):
  - **D2-DR-71** mass margin negative at every review vs 12.00 kg (−35.6/−24.6/−17.2/−3.4 %). Owner SE with V2.
  - **D2-DR-72** ΔV closes only under the project rule (+2.8 m/s; ESA −7.2 m/s; zero at 1.16 × design drag).
    Owner SE with S5/O3. Note the series finding that the configured drag area 0.07 m² is below the ram face (S5).

<!-- merged from analysis/CHANGES_ch08.md -->

## CHANGES — Chapter 8 (Design Definition, Justification and TPMs)

### 2026-12-01 — first draft
- Wrote `chapters/08_design_definition_tpm.md` (≈5 500 words): sections 8.1–8.5 per PLAN; worked examples 8A
  (product tree, 40 nodes), 8B (disposal trade with exact B-scaling of lifetimes, sensitivity, threshold weight),
  8C (five TPMs with planned profiles and alarm levels); 6 problems with answers.
- Analysis `analysis/ch08_disposal_trade.py`; results `NUMBERS_ch08.md`; extensions `EXTENSIONS_ch08.md`
  (CI numbering, SR-IMG-002 GSD ≤ 35 m, TPM alarm policy, drag-sail assumptions).
- Figures `fig_d2_08_1_product_tree`, `fig_d2_08_2_tornado`, `fig_d2_08_3_tpm`.
- Result differs from the as-flown choice: the scored trade prefers a drag sail (3.60 vs 3.05). Presented as a
  finding with options, not adjusted.
- Findings (provisional IDs):
  - **D2-DR-81** disposal approach adopted without a recorded trade; flips if launch-mass weight > 0.297, if the
    sail cannot be accommodated, or if area-time product is counted (0.29 vs 1.06 m²·yr). Owner SE with S5/L2.
  - **D2-DR-82** GSD TPM in its watch band since PDR (33.4 m vs proposed 35 m threshold); threshold is an owner
    decision (payload.yaml). Owner P1.

<!-- merged from analysis/CHANGES_ch09.md -->

## Changes — Chapter 9 (2026-12-01, drafting pass)

- Wrote `chapters/09_technical_reviews.md` (≈ 8 900 words): ECSS-M-ST-10-01C review conduct, review objectives SRR→MCR with NPR 7123.1D App. G equivalents, review sizing and RID-closure model, Genesis case, worked examples 9A (PDR pack → GO WITH ACTIONS), 9B (QR/AR NCR status, PFM case), 9C (CRR criteria from COM-013); 8 problems with answers.
- Scripts: `analysis/ch09_reviews.py` (+ `ch09_results.json`); figures `fig_d2_09_1_review_flow`, `fig_d2_09_2_crosswalk`, `fig_d2_09_3_rids` (scripts in figures/scripts).
- Numbers in `NUMBERS_ch09.md`; teaching data E9-1…E9-5 in `EXTENSIONS_ch09.md`; source verification updates in `SOURCES_ch09.md`.
- Plan deviation: ECSS SRR placed during Phase B (ECSS-M-ST-10C Rev.1 §4.4.3.4), with D1's end-of-Phase-A SRR mapped to the ECSS PRR; QR/AR treated for the PFM model philosophy of the series baseline.
- 9B reads Chapter 13's VCD sample from `ch13_results.json`; if Chapter 13 changes, rerun ch09_reviews.py and update §9.8.2.
- Design-review finding **D2-DR-31** (provisional): CRR fixed at T0 + 28 d precedes the worst-case end of LEOP + commissioning (31 d, O1 Table 12.2) by 3 d. Options: schedule the CRR on the closure of COM-013 (+7 d for the report) with T0 + 28 d as planning date (recommended); or move the planning date to T0 + 38 d.
- House-style pass done (reversal frames, announced counts, stock words, em dashes in prose: none).

<!-- merged from analysis/CHANGES_ch10.md -->

## Changes — Chapter 10 (2026-12-01, drafting pass)

- Wrote `chapters/10_risk_management.md` (≈ 6 500 words): ECSS-M-ST-80C steps/tasks and example index; NPR 8000.4C RIDM/CRM; mitigation plans, triggers, waterfalls; acceptance; EMV vs reserve; margins as risk buffers; Columbia/MPIAT organisational risk; worked examples 10A (register PDR→CDR), 10B (EMV vs P80−P50), 10C (RIDM on disposal); 8 problems.
- Script `analysis/ch10_risk_reserve.py` (+ `ch10_results.json`); figures `fig_d2_10_1_matrix`, `fig_d2_10_2_waterfall`.
- Design-review findings (provisional numbers):
  - **D2-DR-32**: at PDR the expected cost of the two cost-bearing discrete risks (R-01, R-04) is 146.6 kCAD, 108 % of the P80−P50 estimating reserve (135.4 kCAD). Options: hold reserve = P80 + discrete EMV (2 408 kCAD) and release as risks retire (recommended); or fund mitigations that cut EMV (R-04 EM test: net −4.2 kCAD on cost, but 0.67 months of expected slip removed); or accept P80 only and document the exposure.
  - **D2-DR-33**: with the drag area at the body ram-face value (0.0827 m², series-baseline finding owned by S5) the ΔV margin under EOSAT-1's own rule becomes −0.38 m/s (design +2.78 m/s); drag 1.5× design gives −5.94 m/s. Recommend raising R-02 to likelihood 4 until S5 rules; trigger at measured drag make-up > 8.75 m/s/yr.
- Cross-chapter: Chapter 8's disposal trade sizes a drag sail for fastest decay; Chapter 10's RIDM sizes a device for equal solar-minimum lifetime (0.173 m² added). Editor to cross-reference.
- House-style pass done.

<!-- merged from analysis/CHANGES_ch11.md -->

## Changes — Chapter 11 (2026-12-01, drafting pass)

- Wrote `chapters/11_cost_schedule_evm.md` (≈ 6 700 words): WBS from product tree (ECSS, NASA standard Level 2), CPM with hand-checked solver, schedule margin (NASA SCHED §5.7), CER failure at CubeSat mass line by line, S-curve with correlation (Gaussian copula), JCL policy, EVM indicators and earned schedule; worked examples 11A–11D; 9 problems.
- Script `analysis/ch11_cpm.py` (+ `ch11_results.json`; `cpm()` and `eosat_network()` reused by ch12); figures `fig_d2_11_1_wbs`, `fig_d2_11_2_cpm`, `fig_d2_11_3_scurve`, `fig_d2_11_4_evm`.
- Plan deviations: the planned name `11_cpm.py` became `ch11_cpm.py` (volume convention); earned schedule added as second forecasting method (not in NASA-EVM core set; labelled as such); correlation run added to 11C.
- Design-review finding **D2-DR-34** (provisional): at month 15 the EVM forecast slip (3.1 months by earned schedule, 4.5 by SPI$) exceeds the 1.8-month schedule margin to the launch delivery date (2026-07-06, assumed); TCPI 1.182 (38 % above CPI) is not credible. Options: add effort on the imager/integration critical path from reserve; compress test or post-test functional testing (not recommended, Genesis); re-manifest to a later launch (~92 kCAD, Ch 10 assumption); descope.
- `tools/review_pack` / EVM tool (T2) does not exist yet; all EVM computed in the chapter script.
- House-style pass done.

<!-- merged from analysis/CHANGES_ch12.md -->

## Changes — Chapter 12 (2026-12-01, drafting pass)

- Wrote `chapters/12_readiness.md` (≈ 6 400 words): TRL scales (ISO 16290/ECSS-E-AS-11C, NPR 7123.1D App. E, ECSS-E-HB-11A), PDR thresholds (NPR 7120.5F, ECSS-E-HB-11A, GAO-20-48G), TRA (GAO five steps, heritage categories A–D), technology plan/matrix, MRL and an interface maturity ladder (this book's working scale), readiness vs model philosophy; worked examples 12A (TRL table, imager options priced on the Ch 11 network) and 12B (TRA of the propulsion module using SST-SOA 2026 Table 4-3); 8 problems.
- Script `analysis/ch12_readiness.py` (+ `ch12_results.json`); figures `fig_d2_12_1_trl`, `fig_d2_12_2_models`.
- Plan deviation: no IRL scale adopted (no verified open source defining one); an ICD-based interface maturity ladder is used and labelled as the book's own. Model philosophy follows the series baseline (no imager QM) where X-07 mentions one.
- Design-review findings (provisional numbers):
  - **D2-DR-35**: imager at TRL 5 at PDR, below TRL 6 required by NPR 7120.5F's technology plan and ECSS-E-HB-11A for Phase C entry (GAO prefers 7). Holding PDR for the EM test costs 17 weeks against 8 weeks of margin (delivery 9 weeks late); the scaling clause does not apply to a new cooled optical design. Recommended: delta-PDR for the imager at week 44 (2024-11-11) with a pre-agreed off-ramp to a catalogue imager documented in the technology plan before PDR.
  - **D2-DR-36**: X-05 propulsion ratings (TRL 6 at PDR, 7 at CDR) not supported: the unit is heritage category C (modified), requires 0.82 kN s in 1U (2.04 × the listed lower bound of the only flight-demonstrated 1U-class product in SST-SOA 2026), and EOSAT-1 builds no QM. Proposed X-05 correction: TRL 5–6 at PDR, 6 at CDR, until supplier qualification data covering ≥ 0.82 kN s are assessed; add a delta qualification of mounting/thermal interface.
- House-style pass done.

<!-- merged from analysis/CHANGES_ch13.md -->

## CHANGES — Chapter 13 (Verification Planning and Close-out)

### 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/13_verification.md` (about 7 900 words incl. tables): §13.1–13.6 per PLAN; worked examples 13A (30-line VCD, roll-up at AR), 13B (`sim/tools/power_budget.py` as verification by analysis, run 2026-12-01, exit status 0), 13C (OR-001…003 by demonstration; procedure audit 73 scanned, 0 findings), plus a success-run derivation and the ΔV closure as a CI check; 8 problems with answers.
- Script `analysis/ch13_verification.py` (stores the tool's raw output in `ch13_power_budget_run.json`; `--cached` reuses it); results `ch13_results.json`, `NUMBERS_ch13.md`. The procedure auditor is run in-process with its report redirected to a temporary folder (nothing written in sim/).
- Figures `fig_d2_13_1_vflow`, `fig_d2_13_2_vcd`.
- Extensions: `EXTENSIONS_ch13.md` (nine new requirement IDs for the VCD sample; closure stages).
- Plan deviations: VCD computed by the chapter script (tool T1 `se_trace` not built; TOOLS.md's `reqtrace`). The VCD uses Chapter 2's IDs SR-AOCS-001 and SR-PL-001 for pointing and GSD; an earlier draft used SR-PNT-001/SR-GSD-001, which Chapter 9 §9.8.2 still prints (editor: replace).
- Finding **D2-DR-15** (final; provisional D2-DR-13): the power CI gate checks the `nominal` profile, SR-PWR-001 names `nominal_imaging`. Options (a)–(c); (a) recommended.
- Cross-volume findings shown as open VCD lines (not D2's): SR-THM-001 (S2), SR-WDG-001 and SR-CLK-001 (S6/S7), SR-ITU-001 (L1/S8), SR-CDS-001 (V2/V1), SR-DRAG-001 (S5).
- Cites the series baseline file as `[EOSAT1_SERIES_BASELINE]` (internal document, not in SOURCES.md).
- House-style pass done (reversal frames, stock words, em dashes in prose: none).

<!-- merged from analysis/CHANGES_ch14.md -->

## CHANGES — Chapter 14 (Transition to Operations, In-Orbit SE and End of Life)

### 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/14_operations_eol.md` (about 7 000 words): §14.1–14.6 per PLAN; worked examples 14A (ORR evidence, O1 Table 12.4 + three SE lines), 14B (ELR ΔV: vis-viva 34.32 m/s, six-burn perigees, reserve 45.7 m/s at ELR, break at 1.51× design drag), 14C (nine-step in-flight parameter change procedure against the Hitomi findings); 8 problems with answers.
- Script `analysis/ch14_operations_eol.py`; results `ch14_results.json`, `NUMBERS_ch14.md`; extensions `EXTENSIONS_ch14.md` (decommissioning date assumption, ΔV timing, review split, reserve trigger).
- Figures `fig_d2_14_1_handover`, `fig_d2_14_2_dv_reserve`.
- Reconciled with Ch 7 (1.16× is the budget-margin break point; 1.51× the reserve break point; both stated), Ch 9 (CRR finding D2-DR-09 cited), Ch 10 (drag-area finding D2-DR-11 cited). Perigee after burn 2 is 471.7 km; O1 Table 19.3 prints 471 (rounding; not a finding).
- Findings (final IDs; provisional 14/15/16): **D2-DR-16** reserve vs drag; **D2-DR-17** ISED six-month notice 156 d before the ELR; **D2-DR-18** parameter- and memory-writing telecommands without criticality class (Hitomi pattern; owner S7/O1).
- ISED/IADC obligations taken from O1 Chapter 19 (cited as [O1]); no new external source.

<!-- merged from analysis/CHANGES_ch15.md -->

## CHANGES — Chapter 15 (Tailoring SE for CubeSats and University Teams)

### 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/15_tailoring_cubesats.md` (about 6 100 words): §15.1–15.6 per PLAN; worked examples 15A (tailored plan: 35 → 12 documents, 11 reviews → 4 boards + 3 polls), 15B (turnover: 24-month membership; 0 of the launch team at SRR/PDR, 0.29 at CDR; 7 term boundaries), 15C (SE effort 1 004–1 506 h); 8 problems with answers.
- Script `analysis/ch15_tailoring.py` (closed form checked by Monte Carlo); results `ch15_results.json`, `NUMBERS_ch15.md`; extensions `EXTENSIONS_ch15.md`.
- Figures `fig_d2_15_1_tailoring`, `fig_d2_15_2_turnover`.
- Plan deviation: worked examples numbered 15A–15C (plan: 15A, 15B; turnover added as 15B, effort moved to 15C).
- Unresolved: the 10–15 % SE share and the 24-month membership remain [ASSUMPTION]; no verified source found in this pass (search quota). MarCO (MARCO-2019) not used here.
- No D2 finding raised; D2-DR-17 (ISED notice) applied to the university plan's end-of-life poll.

<!-- merged from analysis/CHANGES_ch16.md -->

## CHANGES — Chapter 16 (Lessons from Documented Failures)

### 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/16_lessons_failures.md` (about 5 200 words): §16.1–16.8 per PLAN; MCO, MPIAT, Genesis, Columbia, Hitomi, MarCO; worked example 16A (cause→process→check, 14 causes × 7 processes) with two checks run on the EOSAT-1 configuration; Table 16.2 reads D2's own findings against the six cases; 8 problems with answers.
- Script `analysis/ch16_lessons.py` (cause matrix; unit audit of subsystems/*.yaml; telecommand criticality audit); results `ch16_results.json`, `NUMBERS_ch16.md`.
- Figure `fig_d2_16_1_causes`.
- Finding **D2-DR-19** (final; provisional D2-DR-17): 57 of 458 non-identifier numeric keys without machine-readable unit. The telecommand audit reproduces D2-DR-18 (Chapter 14).
- Unresolved: the MarCO paper's full text could not be retrieved (WebFetch and direct download refused); the chapter cites only the title and authors and leaves the lessons to Problem 16.5. Next pass: read the PDF and summarise two lessons.
- Causes are paraphrased from the reports as listed in SOURCES.md; the unit-audit heuristic is approximate and says so.

## 2026-12-04 — Iodine propulsion baseline (scripts; prose largely not yet revised)

- Worked example 2C now runs on the live iodine baseline: `analysis/ch02_dv_trace.py` reads `isp_s`; SR-DV-001 threshold 65.76 m/s (prop.yaml TOTAL REQUIRED); live 1165 × 9.80665 × ln(12.378/12.0) = 354.3 m/s, PASS, margin +288.6 m/s; perturbed copy 0.378 → 0.068 kg gives 64.6 m/s, FAIL; propellant for exactly 65.76 m/s 0.0693 kg; sensitivity 923 m/s per kg. Chapter 2 WE 2C, Table 2.3 row SR-DV-001 and answer 2.8 updated, with the former module's 66.9 / 63.6 m/s kept in the reading. The se_trace test for this worked example was updated to the live numbers and its xfail removed.
- The other scripts listed in the design note §11.6 (`00_baseline_check.py`, `ch02_requirements_metrics.py`, `ch03_tailoring.py`, `ch05_interfaces.py`, `ch07_margins.py`, `ch12_readiness.py`, `ch13_verification.py`) and `ch14_operations_eol.py`, which ran but mixed 0.378 kg with the former Isp, now overlay the former LMP-103S values held in the new `analysis/_former_prop.py` (including the former 1830 J/K propulsion-node capacitance from which D2 derives the 1.15 kg module). All run; their outputs equal the committed ones apart from run dates, so the book's numbers stand as former-module numbers.
- Not yet revised: D2's prose, tables, NUMBERS and requirement set still describe the former module in about 150 passages (`docs/compliance/EOSAT1_IODINE_PASSAGES.md`, D2 section): the 64.1 m/s requirement and 66.9 m/s capability (now 65.76 and 354.3 m/s), the 0.400 kg load in the mass budget (12.378 kg wet, 1.10 kg unallocated), the tailoring example on the tank, the ICD propulsion rows (82 W line), margins, readiness and verification tables, and the end-of-life review (remaining Δv). When they are revised, `_former_prop.py` should be retired and the se_trace overlay `examples/eosat1/d2_former_prop.yaml` replaced by live keys, after which the four remaining D2 xfails in `tools/se_trace/tests/test_book.py` can be removed. Draft PDF rebuilt 2026-12-04.

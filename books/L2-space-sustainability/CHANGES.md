# L2 *Space Sustainability* — change log

## 2026-12-01 — Planning pass (no chapters written)

- Read `books/kit/DRAFTING_BRIEF.md`, `books/README.md`, O1 front and back matter and
  Chapter 19 (end of life and disposal), D1 Chapter 7, O3's brief, series note and chapter
  list, the EOSAT-1 configuration (orbit.yaml, mission.yaml, geometry.yaml,
  subsystems/prop.yaml, aocs.yaml, manual/07_orbit_ops.md, NOM-014) and O1's NUMBER_LOG.md.
  Loaded the systems-engineering, aerospace-phd-space-uk and aerospace-finalyear-space-uk
  skills and read the on-disk references named in the task (impact assessment, doughnut and
  circular economy, phase disposal, frontier research, space environment).
- **PLAN.md**: 15 chapters in five parts plus appendices A–E (≈98 500 words), with learning
  outcomes, outlines to ### level, EOSAT-1 worked examples and their inputs, figures and their
  scripts, problems, source keys and word estimates; interfaces with every volume; eight open
  questions.
- **SOURCES.md**: 56 external references checked on 2026-12-01 (46 open, 10 closed further
  reading) plus three series volumes; a list of items still to verify, none of which is cited
  in the plan. The shared web-search budget ran out during the pass; remaining checks used
  direct fetches of known URLs and Crossref metadata.
- **TOOLS.md**: existing `sim/` modules and Orrery modules to use; five proposed C2O tools
  (T1 lifetime and disposal compliance, shared with S5 and D3; T2 demise screening; T3
  footprint and SSR self-assessment; T4 brightness; T5 screening LCA) with benchmarks. No
  `tools/TOOL_MAP.md` exists, so ownership is unallocated.
- **EOSAT1_EXTENSIONS.md**: nine proposed extensions (X-1 tumbling cross-section computed
  from geometry; X-2 hard-body radius; X-3 to X-5 demise-relevant materials and masses,
  assumed; X-6 disposal probability 0.92, assumed pending D4; X-7 no retroreflector; X-8
  surface optics for brightness; X-9 LCA launch allocation).
- **analysis/00_baseline_check.py** written and run; output in
  `analysis/00_baseline_check.out.txt` and `.out.json`. It reproduces every configuration
  value it checks: natural lifetime 4.95/14.15 yr, disposal 34.32 m/s, residual lifetime
  1.46/4.17 yr, capability 66.9 m/s, disposal propellant 0.207–0.217 kg, drag make-up
  7.56 m/s per year. New numbers: disposal is 51 % of capability; area-time product falls by
  a factor of 2.0–2.6; tumbling cross-section 0.214 m².
- **NUMBERS.md**: inputs, headline numbers H1–H6 and sensitivities S1 with independent checks;
  note N-1 records that the 0.07 m² drag area behind B = 77.9 kg/m² is smaller than the bus's
  own ram face (0.0827 m²), raised as open question 1.
- Nothing outside `books/L2-space-sustainability/` was edited; no git operations.

## 2026-12-01 to 2026-12-03 — Drafting passes, by chapter (merged from `analysis/CHANGES_chNN.md`)

### Chapter 1

- Wrote `chapters/01_shared_environment.md` (≈6 200 words): UN LTS definition (A/74/20 Annex II read in full),
  three dimensions, commons and externality argument with a computed example, planetary-boundary analogy and its
  limits, actors and instruments (Table 1.1), EOSAT-1 description, WE 1.1 data sheet (Table 1.2), life-cycle
  decision points, links to D1/O1/O3/L1/S5/D3; 7 problems with answers.
- Script `ch01_datasheet.py` (data sheet values and Problem 1.2); figures `fig_l2_1_1_dimensions.py`,
  `fig_l2_1_2_lifecycle.py` with shared style `figures/scripts/l2_fig_early_common.py` (same palette and fonts as
  the late-chapter style file).
- Plan deviation: §1.4.3 (where decisions are made) added to carry Figure 1.2; Problem 2 recast as a computed
  externality problem.
- The doughnut framing is described without citing Raworth (not in SOURCES.md); Rockström 2009 is further
  reading only. Outer Space Treaty principles are cited through the UN LTS guidelines' own recital (the treaty
  page was not verified) and handed to L1.
- No new extensions; uses X-1 and X-7.

### Chapter 2

- Wrote `chapters/02_debris_environment.md` (≈6 300 words): population by size class (DISCOS2026, dated),
  open-catalogue counts, residence-weighted density derivation, flux with finite-size cross-section and
  inclination-dependent relative speed, Poisson probability, one-shell source–sink model with critical density,
  ESA trend indicators, WE 2.1 (Table 2.1) and WE 2.2; 8 problems with answers.
- Data: Orrery is not on this machine, so shell densities come from GCAT (McDowell, CC BY 4.0). First run used
  `satcat.tsv`, whose orbits are registration/injection orbits; the comparison with O3's published 450–475 km
  value (6 226 objects) exposed a factor-10 error. Switched to `tsv/derived/currentcat.tsv` (1 Dec 2026):
  5 707 objects, −8 % against O3's 13 Nov value. Extract committed as `data/gcat_inorbit_20261201.csv` (1.6 MB).
  New source GCAT2026 in `SOURCES_ch02.md` (verified by WebFetch of the catalogue page).
- Plan deviation: WE 2.1 uses finite-size cross-sections (√a + √A_j)²; the plan's N = S·v·A·t is shown as the
  point-target limit, two to three orders of magnitude lower. Intact-object area 10 m² [ASSUMPTION], with 1 and
  30 m² sensitivity.

### Design-review finding L2-DR-01 (provisional number; editor to renumber)

ESSB-ST-U-007 5.4.2.3 a.2 (cumulative collision probability with objects > 1 cm, end of life to re-entry,
< 10⁻³) is not assessed in the configuration or O1. Screening estimate (catalogue + 1–10 cm population scaled
from catalogued fragments by 140.4, tumbling area 0.214 m², intact objects 10 m²): disposal orbit 5.30 × 10⁻⁴
(CIRA mean) and 1.51 × 10⁻³ (× 0.35); natural decay 3.67 × 10⁻³ and 1.04 × 10⁻². Dominated by the intact
constellation population below 513 km; sensitive to the assumed intact area (2.80 × 10⁻⁴ to 3.99 × 10⁻³ for
the disposal orbit at × 0.35). Options in §2.5: MASTER/DRAMA assessment (Ch 5), agree counting of manoeuvrable
objects, shorter post-mission phase (Ch 6, propellant-limited), or record for non-ESA licences. Ch 9 should take
this up.

### Chapter 3

- Wrote `chapters/03_orbital_lifetime.md` (≈5 700 words): drag and B; circular decay by energy method and
  closed form; orbit-averaged Gauss equations; CIRA/NRLMSIS/JB2008; solar indices and cycle; percentiles and
  what ESA/ISED/FCC ask; WE 3.1–3.4; cooling thermosphere; verification checklist; 8 problems with answers.
- Scripts `ch03_lifetime.py` (≈5 min) and `ch03_text_values.py`; figures 3.1–3.3. Uses pymsis 0.13 (NRLMSIS 2.1)
  and SpaceCDF `physics/disposal.py` (MIT) for the NOAA prediction, cycle-26 scenarios and density table.
- **NRLMSIS figures of prop.yaml not reproduced** (NUMBERS.md N-3): global-mean NRLMSIS 2.1 (Ap 12) gives 5.45 yr
  (F 140), 29.24 yr (F 70 held) and 6.59 yr (disposal orbit, F 70 held) against prop.yaml's 4.7/33/7.2
  (+16.0/−11.4/−8.5 %). The text quotes L2's values and flags the configuration's. Chapter 5's script gets
  5.45/29.23/6.58 with the same model (rounding). The author should record how prop.yaml's figures were made.
- The CIRA × 0.35 "solar minimum" is equivalent to a constant F10.7 of 94.7 sfu (mean table ≡ 146.1 sfu).
- Plan deviation: WE 3.4 is a schedule-conditional ensemble (EOM 2028-08 to 2029-08, NOAA prediction + 3
  cycle-26 amplitudes, 5 B multipliers, 195 members); ESA's full-cycle method is left to Chapter 5 (which finds
  disposal p50 1.63 yr, natural p50 4.83 yr) and referred to in the text.

### Design-review finding L2-DR-02 (provisional number; editor to renumber)

EOSAT-1's disposal orbit decays through the cycle-25 minimum (~2031). From its own end of mission the residual
lifetime is p50 4.60 yr, p90 5.41 yr, 74.4 % of members ≤ 5 yr; nominal B, EOM 2028-08: 5.19 / 4.93 / 4.71 yr for
weak / nominal / strong cycle 26. The 16.6 % margin of NUMBERS.md H3b (× 0.35 case) is therefore optimistic;
compliant under ESA's full-cycle median, not demonstrable for an ISED licence that names no percentile without
stating the method. Options (§3.5.1): adopt ESA's median method with p90 reported; lower perigee (Δv does not
close, Ch 6); shift the end of mission; backup drag device; accept and record.

### Chapter 4

- Wrote `chapters/04_mitigation_rules.md` (≈6 500 words): lineage and binding routes; measures one by one with
  clause numbers (IADC Rev. 4 and ESSB-ST-U-007 Issue 1 Rev. 0 read in full from local copies; ESA policy read in
  full); protected regions; GEO re-orbit formula and WE 4.1; Zero Debris changes; compliance-matrix method;
  WE 4.2 (Tables 4.1, 4.2); 8 problems with answers.
- Script `ch04_rules_matrix.py`; figures 4.1 (dated list of instruments), 4.2 (protected regions to scale),
  4.3 (lifetimes against limits).
- Limits of the sources: ISO 24113 (closed) and ECSS-U-AS-10C described only as summarised in O1 Ch. 19;
  NASA-STD-8719.14C used as comparator without quoting clause values; FCC and ISED content limited to what
  SOURCES.md and O1 Ch. 19 confirm. ESSB-ST-U-007 Issue 1 Rev. 1 (Oct 2025) change log still not read; clause
  numbers are Rev. 0.
- Brightness: ESSB-ST-U-007 5.6 NOTE gives a floor of 7 Vmag, so the governing target at 513 km is 7.0, not the
  6.92 of the bare formula (NUMBERS.md N-4); Chapter 11 should note this.
- ISED D19 (as read in O1): a 2026 launch would formally fall under the earlier conditions; EOSAT-1 is still
  planned against five years.
- Table 4.2 natural-decay row aligned with Chapter 5's full-cycle median (4.83 yr, model-dependent).

### Design-review finding L2-DR-03 (provisional number; editor to renumber)

Series baseline design life 3 years vs prop.yaml Δv budget sized for a 2-year active phase. With one more year
of design-case drag make-up (7.56 m/s, H5) and prop.yaml's own 5 % + 10 % margins: 72.8 m/s required vs 66.9 m/s
capability (−5.9 m/s; −7.0 m/s against the 65.8 m/s blowdown-integrated value). Closes only if the third year's
drag make-up is ≤ 2.4 m/s. Options (§4.6): two-year active phase in the mission requirements; let the orbit decay
in year 3; reduce margins with justification; more propellant (ullage-limited); extension decision at two years
with disposal reassessment. Owner: Chapter 6 / S5.

### Chapter 5

- Wrote `chapters/05_sdmp_compliance.md` (about 7 300 words): learning objectives, §5.1–5.7 following PLAN.md (5.1–5.5 as planned; the probabilistic-lifetime worked example given its own §5.5; §5.6 EOSAT-1's SDMP; §5.7 added on reading an SDMR critically), summary, 8 problems with answers.
- Worked examples: WE 5.1 (EOSAT-1 SDMP content and status by DRD item, Table 5.3); WE 5.2 (probabilistic lifetime, 11 epochs × 2 density models: disposal p50 1.63 yr, p90 3.49 yr; natural p50 4.83 yr, model A 4.71 / model B 5.43).
- Script `analysis/ch05_lifetime_compliance.py` (new), helper `analysis/ch05to08_common.py` (new, imports `00_baseline_check.py` and SpaceCDF's NRLMSIS 2.1 table). Checks: limiting cases reproduce H1/H3 exactly; manual percentile; constant-activity brackets; model B against prop.yaml's NRLMSIS quotes (10–16 % agreement, recorded, not quoted as L2 results per N-3).
- Figures: `fig_l2_5_1_sdmp_reviews` (deliverables vs reviews), `fig_l2_5_2_vflow` (verification flow), `fig_l2_5_3_epoch_sweep` (added; lifetime vs cycle phase).
- Sources: used only SOURCES.md keys. Read ESSBSTU007 (Issue 1 Rev. 0) Table 7-1, Annexes A/B and clauses 3.2.x, 5.x, 6.2 by WebFetch; ESACubeSatSDM2025 by WebFetch. Rev. 1 (Oct 2025) change log still unchecked (stated in the text).
- Plan deviations: ESA template ESA-TECQI-RP-2026-002391 not opened; the chapter follows the ESSB-ST-U-007 DRDs and says so. Tool T1 not built; worked examples use analysis scripts (stated in §5.3.1). Fig 5.3 added.
- Design-review finding **L2-DR-51 (provisional)**: natural-decay compliance depends on the density model (p50 4.83 yr pooled; model B 5.43 yr) and the disposal margin depends on the end-of-mission date (Chapter 3 dated forecast p50 4.6 yr, p90 5.41 yr). Recommendation: claim compliance for the disposal orbit only; evaluate NOM-014's trim criterion against the dated forecast.
- Note for the editor: Chapters 3/4 use a dated forecast (EOM 2028.6–2029.6, NOAA cycle 25 + cycle 26 scenarios) and Chapter 5 the ESA full-cycle sweep; both are presented as answering different questions (§5.5.5). Keep both in Chapter 15.

### Chapter 6

- Wrote `chapters/06_design_for_disposal.md` (about 6 600 words), sections 6.1–6.6 as PLAN.md, summary, 9 problems with answers.
- Worked examples: WE 6.1 (34.32 m/s; linearised 33.94; 3.58/3.62 km per m/s); WE 6.2 (1.46/4.17 yr; 5 yr at solar minimum needs 405.8 km / 29.87 m/s); WE 6.3 (51.3 % of capability, 0.207–0.217 kg, 37.8 m/s reserve; 20 % drag overrun 3.02 m/s exceeds the 2.8 m/s margin); WE 6.4 (drag-sail trade; 0.264 m² tumbling sail meets 5 yr; area-time product invariant to drag area, derived and shown: 0.99 natural vs 1.01 sail vs 0.29 m²·yr propulsive); WE 6.5 (P_disposal 0.920 at 2 yr, 0.883 at 3 yr, 0.90 at 2.54 yr). Weighted decision matrix with a must-pass gate (Table 6.2).
- Script `analysis/ch06_disposal_trade.py` (new). Checks: H2/H3/H4 reproduced; linearisation; single-impulse vs six burns; brackets; 1/B scaling; log-sum reliability; NOM-014 perigee list.
- Figures: `fig_l2_6_1_dv_perigee`, `fig_l2_6_2_burns` (adds the depletion burn from Chapter 7), `fig_l2_6_3_sail`, `fig_l2_6_4_rbd`.
- Plan deviations: sail products named only as SSTSOA2026 classes (datasheets not fetched; search quota); sail effective-area factor 0.38 taken from SpaceCDF's disposal.py calibration, flagged as unverified primary source. T1 not built.
- Design-review findings: **L2-DR-61 (provisional)** P_disposal crosses 0.90 at 2.54 yr (extension gives 0.883); **L2-DR-62 (provisional)** Δv margin (2.8 m/s) smaller than a 20 % drag make-up overrun (3.02 m/s). Options and recommendations in §6.6.1.
- Extension X-6 refined with explicit unit reliabilities (EXTENSIONS_ch06.md).

### Chapter 7

- Wrote `chapters/07_passivation.md` (about 5 900 words), sections 7.1–7.5 as PLAN.md, summary, 8 problems with answers.
- Worked examples: WE 7.1 (stored-energy inventory: battery 252 kJ at 70 %; propellant ≥ 81.3 kJ after disposal, ≥ 9.24 kJ residue; pressurant 1.31 kJ N₂ bound, pV invariant at 522 J; wheels 1.64 J); depletion burn 6.23 m/s → perigee 368.0 km, residual 1.12/3.19 yr; WE 7.2 (battery discharge: 25.9 h at 7.5 W and 10.0 h at 19.5 W when discharging in eclipse only; eclipse fraction 0.354–0.367 vs simulator 0.351–0.372).
- Script `analysis/ch07_passivation.py` (new). Checks: EOL pressure from isothermal blowdown; pV invariance; dimensional; sensitivity route for the depletion perigee; hand vs time-stepped discharge; cylindrical vs simulator eclipse fraction; Coulomb-only coast-down bound.
- Figures: `fig_l2_7_1_energy`, `fig_l2_7_2_discharge`, `fig_l2_7_3_sequence`.
- Plan deviation: planned Fig 7.1 (fragmentation events by cause, ESASER2026) not drawn because no dated cause breakdown is verified in SOURCES.md; replaced by the stored-energy chart (planned Fig 7.2) and a new battery-discharge figure. The `sim/tools/power_budget.py` profile was not run; the discharge is a hand budget plus a time-stepped check using the simulator's EPS charge-gate behaviour (read from eps_basic.py).
- Design-review findings: **L2-DR-71 (provisional)** transmitters' power-on state after reset undefined while arrays may re-energise the bus every sunlit pass after passivation (UHF beacon is a bootloader beacon); **L2-DR-72 (provisional)** pressurant cannot be vented (9.33 bar, ≤ 1.31 kJ); **L2-DR-73 (provisional)** battery not disconnectable and at the 100 Wh ESA structural-analysis threshold. Options and recommendations in §7.5.6. DR-71 concerns S8/S6 and O1 (EOL-002 listening passes); DR-73 concerns S3/S2.
- New assumption: pressurant gas N₂ (EXTENSIONS_ch07.md).
- Consistency note for O1: O1 §19.6 says the loads empty the battery "within hours"; with the simulator's EPS model (arrays feed loads in sunlight) it takes about 10–26 h. Not a contradiction of the card, which only needs EOL-002 in the same or next pass (70 % → 40 % takes 2.4–6.65 h at 12.5 W).

### Chapter 8

- Wrote `chapters/08_reentry_casualty.md` (about 5 500 words), sections 8.1–8.6 as PLAN.md plus §8.3.4 (probabilistic assessment) and §8.3.5 (reading a tool's output) and §8.6.4 (re-entry notification), summary, 8 problems with answers.
- Worked examples: WE 8.1 (casualty area 2.265 m² for three fragments; A→0 limit 0.36 m²); WE 8.2 (EOSAT-1 demise screen from 78 km: no survivor at nominal heating; at 0.6× heating four flywheels survive, 43.7 J, E_c 2.66 × 10⁻⁵); WE 8.3 (titanium tank survives with 20.6 J, A_c 0.477 m², E_c 7.67 × 10⁻⁶, 7.7 × the constellation limit).
- Script `analysis/ch08_demise_screen.py` (new; a screening model, the T2 tool is not built). Checks/benchmarks: reproduces ESSBHBU003's ~1 kg steel-flywheel survival threshold; aluminium survival threshold more conservative than the handbook's 20 kg (compact spheres); X-5 inertia reproduced; casualty-area algebra and impact-energy formula by hand; heat-factor sensitivity ×0.6/×1.4.
- Figures: `fig_l2_8_1_demise` (sphere demise altitude vs diameter), `fig_l2_8_2_latitude` (analytic dwell vs area; Orrery weights not available), `fig_l2_8_3_budget` (demise ratio by component).
- Sources: one new reference, SuttonGraves1971 (NTRS record verified; air constant used as an estimate) in SOURCES_ch08.md. Material properties are rounded handbook values, labelled [E] in NUMBERS_ch08.md; population density is an assumption (world mean, 16.08 /km²) because no open gridded dataset is held by the volume and Orrery is not on disk.
- Plan deviations: T2 and Orrery `risk.ground.casualty` unavailable; latitude weighting shown analytically and world-mean density used. Ferreira2024 and Murphy2023 cited qualitatively only.
- Design-review finding **L2-DR-81 (provisional)**: demise case rests on assumed masses/materials (X-3 to X-5, X-ch8-1 to X-ch8-3); flywheels survive at 0.6× heating. Recommendation: datasheet values from S4/S5/P1 and a DRAMA/SARA run before CDR. Note for S5: check the thruster's catalyst bed and nozzle materials (not screened).
- New assumptions: EXTENSIONS_ch08.md (X-ch8-1 to X-ch8-4).

### Chapter 9

- Wrote `chapters/09_collision_avoidance.md` (about 8 500 words): sections 9.1–9.6 as planned, WE 9.1
  (sample Pc and dilution), WE 9.2 (CAM capability and 12-hour timeline), WE 9.3 (untracked >1 cm exposure
  and ESA's 10⁻³ cumulative criterion), plus §9.6 (alert bound, burden on others, missed CAMs); 10 problems
  with answers.
- New analysis: `analysis/ch09_collision.py` → `ch09_collision.out.json`; numbers in `NUMBERS_ch09.md`.
  Derived closed forms used in the text: risk removed by a threshold η = 1 − Pth/Pc,max and alert-rate bound
  N ≤ λ/(e·Pth) (checked by Monte Carlo); area-independence of decay-integrated Pc (cumulative Pc ∝ mass).
- Figures: fig_l2_9_1_pc, fig_l2_9_2_cam, fig_l2_9_3_swimlane (diagram), fig_l2_9_4_shells (added; not in
  PLAN).
- Plan deviations: WE 9.3's 1 cm flux, which PLAN left "to be fixed with O3", is derived by inverting ESA's
  published small-satellite cumulative-Pc curve (ESACubeSatSDM2025 slide 16, read by eye) and cross-checked
  with DISCOS ratios; catalogued densities are O3 Ch 5's 13 Nov 2026 values (Orrery not on disk). The 2-D Pc
  is computed by the chapter script, not Orrery's `pc_circle_2d`. No C2O tool is built for this subject
  (TOOL_MAP T12 `mmod`, T20 `compliance` are plans), so all numbers come from the script.
- Clause text of ESSB-ST-U-007 5.3.3 and 6.2 was read from the Issue 1 PDF (30 Oct 2023); Issue 1 Rev. 1
  (Oct 2025) change log still not checked.
- Design-review findings (provisional numbers; the last agent renumbers):
  - **L2-DR-09** EOSAT-1 cannot manoeuvre within 2 days of injection (ESSB-ST-U-007 5.3.3.3 h): propulsion
    is armed only after the phase-6 declaration at the end of commissioning (2–4 weeks; prop.yaml
    `min_phase: 6`), while natural decay is 4.95 / 14.15 yr and Chapter 5's p50 is 4.83 yr. Options:
    non-applicability argument, accelerated propulsion-commissioning card with FD phase override (recommended),
    waiver. Owners O1, S7.
  - **L2-DR-10** Pc threshold not fixed in the operations plan; ESSB 5.3.3.3 b applies (effective >1 cm
    density 1.73 × 10⁻⁶ km⁻³ > 10⁻⁷) and a bare 10⁻⁴ removes no risk when σ > 35.4 m (HBR 0.5 m). Options:
    per-event 0.1·Pc,max threshold with 10⁻⁵ floor; fixed 10⁻⁵; better covariance via GNSS ephemeris sharing.
- Data note for the Chapter 2 agent and the editor: GCAT `satcat.tsv` perigee/apogee are epoch-dated and put
  manoeuvred satellites (e.g. Starlink) at insertion orbits; `currentcat` should be used for densities.
- Style pass done against DRAFTING_BRIEF §6 (reversal frames, "That is why", stock words, em dashes).

### Chapter 10

- Wrote `chapters/10_capacity_footprint.md` (about 5 400 words): §10.1–10.6 as planned; WE 10.1 (ATP,
  reproduces H6), WE 10.2 (simplified index), WE 10.3 (constellation scaling), WE 10.4 (four end-of-life
  options, added); 8 problems with answers.
- New analysis: `analysis/ch10_footprint.py` → `ch10_footprint.out.json` (runtime about 3.5 min);
  `NUMBERS_ch10.md`. The simplified index uses constant >1 cm flux (from Ch 9) and fragment residual lifetime
  (B_f = 10 kg/m², assumption) as consequence, 200-yr horizon; checked by the C ≡ 1 limit (= ATP, 1.487).
- Figures: fig_l2_10_1_footprint (bar), fig_l2_10_2_index (line plot vs altitude in place of the planned
  contour, since the index is linear in P_d).
- Plan deviations: T3 `tools/footprint/` does not exist; script used. ESA's environmental/health index is
  described from ESASER2026 §7 (read in full) and ESAHealthIndex2025; not reproduced.
- Footprints use the tumbling collision area 0.214 m² (X-1) with B = 77.9 kg/m² lifetimes; the 0.07 m²
  H6 values are reproduced alongside.
- No design-review finding raised; the analysis confirms the NOM-014 design. Noted that a 300 km perigee
  (59.93 m/s) is unaffordable within the prop.yaml budget (2.8 m/s margin).
- Style pass done.

### Chapter 11

- Wrote `chapters/11_dark_quiet_skies.md` (about 5 300 words): §11.1–11.5; WE 11.1 (limit), WE 11.2
  (facet-model magnitude, screening bound, physical bound, one-year statistics from ESA's six reference
  observatories), WE 11.3 (carrier pfd and unwanted-emission attenuation vs ITU-R RA.769-2); 8 problems.
- New analysis: `analysis/ch11_brightness.py` → `ch11_brightness.out.json`, `ch11_brightness_samples.npz`
  (SGP4 on the orbit.yaml TLE, 365 days at 30 s); `NUMBERS_ch11.md`.
- Figures: fig_l2_11_1_mag_alt, fig_l2_11_2_passes (histogram of yearly samples in place of a single night,
  because EOSAT-1 is almost never sunlit against a dark sky from the reference sites).
- Correction to NUMBERS N-4: the governing brightness limit at 513 km is 7.0 Vmag (floor in DQSCRP17 and
  ESSB-ST-U-007 5.6 a Note), not 6.92 (formula only). Editor to update N-4 and PLAN WE 11.1.
- New sources (SOURCES_ch11.md): RA769 (ITU-R RA.769-2, fetched and read), Willmer2018 (Sun V magnitude).
- Plan deviations: T4 `tools/brightness/` does not exist; script used. Cultural/Indigenous sky content left
  out pending open question 6 (stated in §11.1).
- Design-review finding: **L2-DR-11** radio-astronomy protection unverifiable (unwanted-emission levels of the
  S-band and UHF transmitters not in the configuration; 57.8 and 63.8 dB needed at zenith) and no 5.6 d
  data-sharing/radio-quiet-zone provision; options: datasheet + EMC test (S8/V1), nominal-phase beacon masking
  (O1), SDMP data-sharing statement (L2). The ITU Art. 21 S-band pfd and UHF band findings remain with L1/S8.
- Style pass done.

### Chapter 12

- Wrote `chapters/12_lifecycle_impacts.md` (about 5 100 words): §12.1–12.7; WE 12.1 (goal, scope, FU,
  boundary), WE 12.2 (launch share over five Transporter missions, two allocation rules, dedicated Electron),
  §12.7.3 re-entry products, WE 12.3 (ground segment energy; reproduces the 103 passes in 48 h of orbit.yaml);
  8 problems.
- New analysis: `analysis/ch12_lca_screen.py` → `ch12_lca_screen.out.json`; `NUMBERS_ch12.md`. Launch data
  from the Barker2024 Zenodo dataset (Falcon 9 / Electron propellant, kerosene primary EIs); payload masses
  from GCAT (new source GCAT2026 in SOURCES_ch12.md).
- Figures: fig_l2_12_1_boundary (diagram), fig_l2_12_2_screening (ranges by phase).
- Plan deviations: T5 `tools/lca_screen/` does not exist; script used. Launcher fixed to the series
  baseline (Falcon 9 Transporter rideshare) pending V2. X-9 dispenser share assumed 5 kg (0–10 kg sensitivity);
  no new extension proposed. Manufacturing not quantified (no open inventory; open question 5 stands).
  Ferreira2024, Gainska2026 and Zabeo2025 could not be fetched (publisher blocks) and are cited only for what
  SOURCES.md records; ISO 14040/14044 named as further reading only, not verified.
- No design-review finding raised.
- Style pass done.

### Chapter 13

- Wrote `chapters/13_responsible_space_governance.md` (≈7 800 words): treaty-to-licence chain (OST Arts VI–IX,
  Registration Convention Art. IV), Figure 13.1; Canada, US and ESA compared (Table 13.1) and the direction of
  change (Figure 13.2); ESA's policy and board; Zero Debris Charter (text now fetched) and the UN LTS guidelines;
  equity and access; university responsibility; WE 13.1 (obligations timeline, Table 13.2), WE 13.2 (published
  commitments); 10 problems with answers.
- Script `ch13_obligations.py`; figures `fig_l2_13_1_treaty_flow.py`, `fig_l2_13_2_limits.py` (shared style
  `figures/scripts/l2_fig_late_common.py`).
- New sources OST1967 and ZDCText in `SOURCES_ch13.md` (verified; one WebSearch used). New extension X-ch13-1
  (launch date = TLE epoch) in `EXTENSIONS_ch13.md`.
- Reconciled with Chapters 3–6, 8, 10, 11: margin caveat from L2-DR-02 (dated ensemble re-entry 2033-03-26 p50,
  2034-01-16 p90, 150 days past the deadline); Zero Debris reliability computed with Chapter 6's six unit
  reliabilities (factor 8.2; propulsion 0.9951); brightness target 7.0 Vmag (ESA floor, Chapter 4) and
  Chapter 11's results in the commitments; post-mission collision estimates from Chapters 2/4 and 10.
- Plan deviations: NASA-STD-8719.14C left out of Figure 13.2 (numerical requirements not read); the Liability
  Convention is not cited (not verified), liability is taken from OST Art. VII.
- Design-review finding **L2-DR-13** (final number): ISED's condition of licence §15 asks for a controlled
  re-entry; EOSAT-1 cannot target one (99.0 m/s from the disposal orbit, 1.48 × capability). Recommended: ask
  ISED to confirm that uncontrolled re-entry within 5 yr with casualty risk < 10⁻⁴ satisfies it. Owner L1.
- Style pass done (reversal frames, stock words, em dashes, summary closers).

### Chapter 14

- Wrote `chapters/14_rating_reporting.md` (≈5 300 words): why rate; the SSR framework from SSR2021 (Mission
  Index formulae, DIT, CA levels, data-sharing points, standards, external services, verifiability, tiers);
  compliance vs ESA health index vs rating (Table 14.1); writing an auditable report; WE 14.1 (unofficial
  self-assessment, Table 14.2, Figure 14.2) and WE 14.2 (raising verifiability); 8 problems with answers.
- Script `ch14_ssr_self_assessment.py`; figures `fig_l2_14_1_ssr.py`, `fig_l2_14_2_eosat1_ssr.py`.
- Results: 0.362 (assertion), 0.435 (documentation), 0.614 (public release, wider data sharing), 0.767
  (independent review). No tier given: SSR2021 publishes no thresholds. Labelled unofficial throughout (PLAN open
  question 7 answered provisionally: publish, clearly labelled; the author should confirm).
- Second route: Chapter 10's fragmentation-weighted relative index 0.551 against the area-time proxy 0.538.
- Assumptions that replace rating-body computations are listed in the text and in NUMBERS_ch14.md. SSR2021's
  text/table discrepancy on the CA "Low" level (2 vs 1 points) is noted in the text.
- Plan deviation: the plan's Mission Index via T3 is replaced by the area-time proxy with a stated capacity
  share (Î = 10⁻⁴); no capacity model exists in the volume.
- No design-review finding. Style pass done.

### Chapter 15 (with appendices, front and back matter)

### Chapter 15
- Wrote `chapters/15_sustainability_case.md` (≈6 300 words): the case as claims–arguments–evidence (Figure 15.1);
  WE 15.1 trace table (Table 15.1, 23 requirements: 10 closed, 3 on assumption/residue, 4 conditional, 6 open);
  operations NOM-014 → EOL-003 with the volume's numbers (Figure 15.2); WE 15.2 extend or dispose (Table 15.2);
  finding L2-DR-03 confirmed; successor changes (Table 15.3); the drag-area question (S5-DR-04); the long tail;
  8 problems with answers.
- Scripts `ch15_extend_or_dispose.py` (≈2 min) and `ch15_successor.py`; figures `fig_l2_15_1_case.py`,
  `fig_l2_15_2_timeline.py`.
- WE 15.2 result: one-year extension fails ISED D11 (P 0.883) with or without drag make-up; make-up also breaks
  the 38 m/s reserve (33.44 m/s left); extension without make-up preserves the reserve (30.08 m/s needed from
  497.6 km). Recommendation: dispose at 2 yr, or extend ≤ 0.5 yr without make-up (P 0.901).

### Appendices and front/back matter
- `00_front_matter.md` (How to use this book; Using this book with the C2O tools), `91_appendix_a_datasheet.md`
  (generated tables from `appA_datasheet.py`, extensions table A.3), `92_appendix_b_sdmp.md` (SDMP by ESA
  template items 1–11, life-cycle table, SDMR outline), `93_appendix_c_tools.md` (capabilities mapped to the
  tool map; validation cases, `appC_validation.py`), `94_appendix_d_notation.md`, `95_appendix_e_glossary.md`
  (EN/FR; French terms proposals to confirm), `96_appendix_f_findings_register.md`, `99_back_matter.md`.
- Plan deviation: a sixth appendix (F, findings register) added, as S5 does. Book subtitle "An Open Textbook on
  Designing, Operating and Disposing of Spacecraft Responsibly" is a proposal: `books/series.yaml` has no L2 entry.

### Findings register (final numbers)
Provisional → final: 01→01 (Ch 2); 02 + 51→02 (Ch 3, 5, merged); 03→03 (Ch 4, with Ch 15); 61→04, 62→05 (Ch 6);
71→06, 72→07, 73→08 (Ch 7); 09→09, 10→10 (Ch 9); 11→11 (Ch 11); 81→12 (Ch 8); 13→13 (Ch 13). Numbers already
used by drafts were kept where free, so Chapters 2–4, 9 and 11 need no edit; Chapters 5–8 still print their
provisional numbers (51, 61, 62, 71, 72, 73, 81) and the editor should replace them using Table F.1.

### Cross-chapter inconsistencies left for the editor (not in files this agent may edit)
- Chapter 5 Table 5.3 marks item 4 (impact break-up) "C", while Chapter 2's L2-DR-01 finds it unverified (Appendix
  B and F use "open"); Chapter 5 item 10 cites 6.92 Vmag, Chapter 4/11 use the 7.0 floor.
- Post-mission > 1 cm estimates differ between Chapter 2/4 (5.30 × 10⁻⁴ / 1.51 × 10⁻³) and Chapter 10
  (3.07 × 10⁻⁴ / 5.48 × 10⁻⁴ expected impacts), from different flux assumptions.
- Chapter 4's ensemble values (natural p50 8.26, disposal p50 4.6, p90 5.41 yr) are the dated forecast, Chapter 5's
  (4.83 / 1.63 / 3.49 yr) the full-cycle method; both are kept and labelled in Chapters 13 and 15 and Appendix B.
- Chapter headings 5–8 use sentence case ("Design for disposal"), the others title case.
- O1 §19.4.1 and Chapter 13 both rely on O1's reading of ISED D19; SOURCES.md flags D19 to be re-read.
- `ch03_lifetime.py` and `ch15_extend_or_dispose.py` are slow (minutes); the build should allow for it.

### Checks
- All numbers in Chapters 13–15 and the appendices come from the scripts named in NUMBERS_ch13/14/15.md, each with
  an independent check. Style pass on all files written (reversal frames, label-colon reveals, stock words, em
  dashes ≤ 1 per 1 000 words, summary closers). No git operations; no files outside those assigned were edited.

## 2026-12-03 — Independent review and integration (reviewer)

- All 61 scripts rerun from a clean shell (20 analysis, the GCAT extract, 40 figures): all pass, outputs
  byte-identical. 18 independent recomputations agree (`analysis/review_independent_checks.py`).
- Final finding IDs applied in all chapters (51→02, 61→04, 62→05, 71→06, 72→07, 73→08, 81→12); "provisional"
  removed; Appendix F Table F.1 rewritten as a section map.
- Cross-chapter conflicts resolved: Ch 5 Table 5.3 items 4 (now open, L2-DR-01) and 10 (7.0 Vmag); NUMBERS N-4
  corrected; post-mission collision estimates of Ch 2/4 and Ch 9/10 reconciled as two routes (§9.5.2, §10.4.1,
  App B, Table 15.1, App F).
- Figure order fixed in Ch 3, 5 (missing Figure 5.2 placed; 5.1/5.2 swapped) and 10 (10.1/10.2 swapped, scripts
  renamed); Ch 8 subsections 8.6.3/8.6.4 swapped; Ch 9 table reference corrected; Ch 5–8 headings title case.
- Extensions renumbered X-10 to X-13; per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files merged into
  the volume files; PLAN.md "As written" section added.
- Sources: ISED D19 and the controlled re-entry condition read; Sutton–Graves constant derived from the report;
  ISO 14040/14044 citation removed. Sun magnitude −26.74 → −26.76 in Appendices C and D.
- 44 house-style rewrites. Details and open items in REVIEW.md.

## 2026-12-04 — Iodine propulsion baseline

EOSAT-1 now flies an NPT30-I2-class iodine gridded-ion thruster (0.80 mN at 60 W, 1165 s, 0.378 kg of solid iodine, wet mass 12.378 kg; `prop.yaml`, design note `docs/compliance/EOSAT1_IODINE_BASELINE.md`). The former LMP-103S blowdown module is kept only where a passage teaches with it, labelled as the former module; its values are held as constants in the new `analysis/_prop_baselines.py` (copied from prop.yaml at commit 300f32c, the same values as S5's `FORMER_MONOPROP`), and no script reads a retired key.

- Scripts retargeted and rerun: `00_baseline_check.py` (H4 now capability 354.3 m/s, disposal 35.60 m/s as 459.1 arcs over 30.1 days and 153 h, 38.4 g of iodine by the rocket equation and 97.8 g at the simulator's 213 mg per arc, share 10.0 % of capability and 54.1 % of the 65.76 m/s budget, reserve 1.1 × 35.60 = 39.16 m/s against the 40 m/s policy; former values under `H4.former`), `appA_datasheet.py`, `ch01_datasheet.py` (wet 12.378 kg, propellant 3.05 %, iodine vapour 0.041 kPa at 25 °C), `ch04_rules_matrix.py` and `ch15_extend_or_dispose.py` (three-year budget 74.5 m/s against 354.3 m/s; 112.5 more arcs, 961 starts), `ch06_disposal_trade.py` (new `arcs` block; six-burn plan kept as `burns` for the former module), `ch07_passivation.py` (new `iodine` block: 0.28 kPa at 50 °C, 10.0 kPa at 110 °C, 12.1 kPa at the melting point; 178–297 g left after disposal; pressurant and propellant blocks labelled former), `ch08_demise_screen.py` (tank removed from the baseline list; WE 8.3 tank kept; casualty result unchanged), `ch09_collision.py` (0.1 m/s takes 1547 s; 12-hour lead 5.75 h, 6.49 km, 15.4 mm/s; t_C 17.75 h), `ch12_lca_screen.py` (wet mass 12.378 kg: launch share 2 787–5 594 kg of propellant, 1 776–3 563 kg CO₂, 61.3–123.1 kg black carbon), `ch13_obligations.py` (31-day campaign: decommissioning 2028-09-21, final report due 2028-11-20; targeting burn 0.28 of capability, about 1 320 arcs), `ch14_ssr_self_assessment.py`.
- Figures rerun: 1.2, 4.3, 6.1 (reserve line replaces the 66.9 m/s capability line), 6.2 (redrawn as the 30-day arc campaign), 7.1 (former stores labelled), 7.3, 8.1, 8.2, 8.3 (tank row removed; Ti variant labelled former), 9.4, 12.2, 13.2, 14.2, 15.1, 15.2.
- Chapters: front matter; 1 (§1.5 description and Table 1.2); 3 (option (b) for a lower perigee); 4 (passivation and reserve rows; L2-DR-03 re-scoped to the thruster's demonstrated life; Problems 4, 7, 8); 5 (reserve, design description, extension, compliance matrix rows 3, 6, 7, 9, configuration items); 6 (campaign of 459 arcs, Worked Example 6.3, reserve and overrun paragraphs, reliability inputs, triggers, summary, Problems 1, 4, 5, 8, 9); 7 (iodine store, passivation actions, Worked Example 7.1 table and checks, depletion burn as former example, residue paragraph, summary table, Problems 2, 6, 7); 8 (tank removed from the baseline screen, thruster not screened, WE 8.3 as the former tank); 9 (avoidance timing with a 25.8-minute arc and 13-minute warm-up); 10; 12 (on-board propellant, LCA numbers, Problems 5–6); 13 (cost of the rules, timeline, controlled re-entry, published commitments); 14; 15 (NOM-014 campaign, WE 15.2 marked as former-module example with an iodine reading, L2-DR-03, trace rows DISP-03, PASS-01, PASS-02 and counts, successor changes); Appendices A (regenerated), B, C, E, F.
- Findings: L2-DR-05 and L2-DR-07 closed (kept as worked findings); L2-DR-03 re-scoped from a Δv shortfall to the start count (about 961 starts for three years against 109 qualified; see S5-DR-16). S5-DR-15 and S5-DR-16 added to the cross-reference table; the catalyst-bed observation replaced by the unscreened iodine thruster (materials not published).
- NUMBERS.md and `analysis/NUMBERS_ch01/04/06/07/08/09/12/13/15.md` updated; EOSAT1_EXTENSIONS X-3 and X-10 annotated; SOURCES.md entry 69 (Rafalskyi et al. 2021, verified).
- Left as historical: PLAN.md, REVIEW.md and the per-chapter `analysis/CHANGES_chNN.md` logs.
- For the author: the extend-or-dispose example (WE 15.2) still uses the former module's 41 m/s scenario, because with the iodine thruster Δv is no longer scarce; a version posed in thruster starts would need a scenario value for the starts remaining. Worked Example 6.5's reliability of 0.960 for the propulsion is the former module's placeholder and needs a basis for a 30-day, 460-start campaign.

## 2026-12-15 — GenCube review, findings L2-101 to L2-108 and the shared legal notice

Applied from `research/15d_books_V1_V2_L1_L2_P1_P2_O1.md` under the change brief of 15 December 2026. English only (no French copy of this draft volume exists). ISED's decision SMSE-009-26 was read first-hand on 2026-12-15 (SOURCES.md entry 16).

- **Notice (L2-108, ruling 2).** Front matter, "Sources": the shared legal notice between `<!-- legal-notice:v1 -->` markers, after the existing sentence that nothing in the book is legal advice.
- **L2-101 (missing; inconsistent with L1).** Chapter 4: the Canada paragraph of §4.2 now lists D1, D3, D6 to D9, D14 and D15; Table 4.1's ISED column is filled for collision avoidance and trackability and gains rows for collision probability over the operational life (D6, D7), the orbital neighbourhood (D1, D2) and change control (D3); Table 4.2 gains the matching EOSAT-1 rows, with positions taken from L1 Table 12.2 and §12.5.1. Cells of the other five instruments on the three new rows are marked "n.r." (not read), to be confirmed. `analysis/ch04_rules_matrix.py` gains block R6 (margins against D6, D9, D15); rerun.
- **Collision-probability statement corrected.** Table 4.1 no longer shows ISED as silent on collision: D6 sets limits over the operational life. The row for cumulative probability after end of life stays "—" for ISED, since D6's period ends with operations.
- **L2-102.** Table 4.2: new "Minimum size" row, 0.100 m against D9, compliant with no margin; the discussion explains the difference from the ESA trackability row.
- **L2-103 (check).** §9.6.4 (L2-DR-09 closing paragraph) reworded: ISED sets no manoeuvre timing but asks for the capability (D14) and the procedure with thresholds (D8). Appendix F §F.3 brought into line.
- **L2-104.** "As read for O1 Chapter 19" and "check the decision text" removed in Chapters 3, 4 and 13; the decision is cited first-hand with L1 Chapter 12. Problem 4.5 answer extended with D18.
- **L2-105.** §13.2.1: paragraph on ISED's Space Act consultation (SPB-007-26, comments by 21 December 2026).
- **L2-106.** "About April 2028" replaced by L1's two candidate dates (1 April or 23 June 2028) in Chapters 4 and 13.
- **L2-107.** Note under Table 4.1: no casualty limit in the decision as read; the RSSSA disposal analysis (L1 §12.3) is where a Canadian Earth-observation mission meets it.
- Appendix B (SDMP) collision-avoidance requirement line extended with D6 to D9 and D14.

To be confirmed: the "n.r." cells of Table 4.1; which date ISED treats as the decision's publication. The three items first listed here for a next pass (Chapter 15's trace table, Figure 13.2 with `ch13_obligations.py`, Chapter 5's matrix) were done the same day; see the next entry.

## 2026-12-15 — Second pass: Chapter 15 trace, Chapter 5 matrix, Figure 13.2

- **Chapter 15, Table 15.1.** Three rows added after CA-04: CA-05 (ISED D6, D7: collision probability over the operational life; open until the tool run, screening values from Chapter 4), CA-06 (D8, D14: avoidance procedure, thresholds and capability; open on L2-DR-10) and CA-07 (D9: 0.100 m smallest dimension; closed with no margin). Counts in the discussion and the summary: twenty-six rows, twelve closed, three closed on assumption or with a residue, four conditional, seven open (counted from the table). A doubled comma in the sanity check removed. The `ch15` scripts do not hold the table and were not touched.
- **Chapter 5, Table 5.3.** Item 4 carries D6 and D1 (open until the tool run); item 5 carries D8, D14 and D9 and its status goes from C to PC, since the procedure and threshold are not written (L2-DR-10), as Table 4.2 says. The check paragraph places each ISED row of the Chapter 4 matrix, with D3 under the reissue rule of §5.4.
- **Chapter 13 and Figure 13.2.** `analysis/ch13_obligations.py` keeps both candidate dates of D19 (1 April and 23 June 2028, L1 §12.2.4) and gives 20 or 22 months between EOSAT-1's assumed launch and D19; rerun, exit 0, other outputs unchanged. Figure 13.2 redrawn with a bar joining the two dates (script and caption). Text: §13.2.3 "Who is caught", the summary bullet and answer 4. `NUMBERS.md` and `analysis/NUMBERS_ch13.md` updated.

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **L2-DR-14.** Appendix F (Tables F.1 and F.2, and the collision-avoidance group of F.3): L1's row R20 marks the D8 avoidance procedure closed while this volume holds it open (with L1-DR-22). Chapter text unchanged.

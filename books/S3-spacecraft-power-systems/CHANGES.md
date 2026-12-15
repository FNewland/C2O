# S3 — Changes

## 2026-12-01 — Pass 0: research plan

- Read books/kit/DRAFTING_BRIEF.md, books/README.md, O1 front and back matter, D1 chapters 8 and 9, O1 power-related
  chapters (14, 15, 17, 18) and the O1 number log; loaded the systems-engineering, aerospace-phd-space-uk and
  aerospace-finalyear-space-uk skills and read the V&V, specialty-engineering and prototyping-simulation references
  and the final-year spacecraft-systems, space-environment and analytical-checks references.
- Studied the EOSAT-1 EPS baseline: subsystems/eps.yaml, simulation.yaml (eps section), aocs.yaml, tcs.yaml,
  ttc.yaml, prop.yaml, orbit.yaml, manual/01_eps.md, sim/docs/plan_2026-08b/POWER_SIZING.md, the simulator model
  `smo_simulator/models/eps_basic.py` and `sim/tools/power_budget.py`. Re-ran `power_budget.py --profile all
  --orbits 12` (EOL); output identical to the O1 number log.
- Wrote **PLAN.md**: 15 chapters + 4 appendices (≈114 000 words) with learning outcomes, section outlines, EOSAT-1
  worked examples and inputs, figures with scripts, analysis scripts, problems, source keys; interfaces with all
  other volumes; 8 open questions.
- Wrote **SOURCES.md**: 63 references (60 open), each checked on 2026-12-01 against ecss.nl listings and documents,
  NTRS records, standards.nasa.gov PDFs, Crossref DOIs or the downloaded datasheet. The web-search allowance ran out
  during the pass; unfound items are listed in SOURCES.md §E and are not cited.
- Wrote **TOOLS.md**: simulator modules used and their limits; two proposed C2O tools (`tools/eps_sizing/`,
  `tools/battery_cycling/`) with inputs, methods and open validation benchmarks.
- Wrote **EOSAT1_EXTENSIONS.md**: 8 proposed extensions (cell type and parameters, cell area and temperature
  coefficients, string design, battery window, battery ECM, radiation fluence, array temperatures, POL efficiency)
  and 7 findings for the editor (single-cell-failure ladder, battery resistance, usable capacity, stale manual load
  table, heater power, string MPP voltage vs bus, TLE altitude).
- Wrote and ran **analysis/00_baseline_check.py**; results and independent checks in **NUMBERS.md** (orbit-average
  generation 49.8 W BOL / 45.7 W EOL at worst β, within 1.6 % of the simulator; nominal load 22.9 W; eclipse DoD
  13.3 %; energy margin 35.9 Wh/orbit EOL; one-cell-failure bus voltage 29.4 V against a 28.4 V UV flag).
- No chapter written. Nothing outside books/S3-spacecraft-power-systems/ was changed. No git commit.

## 2026-12-01 to 2026-12-03 — Review pass (independent reviewer)

- Reran all 117 analysis and figure scripts from a clean shell: all pass, deterministic, no writes outside the volume.
- Numbers: scripted cross-check of NUMBERS logs, chapter text and summaries against script output; no mismatches.
  23 independent recomputations in `analysis/R_review_checks.py`, all agree.
- Figures renumbered in order of first reference (chapters 1, 3, 4, 5, 6; Chapter 8 text reordered); files renamed.
- Findings: final identifiers S3-DR-01 to S3-DR-26 applied throughout; Appendix E register updated.
- Merged per-chapter NUMBERS, CHANGES and EXTENSIONS logs into the volume files; PLAN.md "Volume as written" added.
- Sources: Peters2023 added; 21 listing-only entries verified by fetch; none removed.
- Style and technical fixes listed in REVIEW.md. Full log: REVIEW.md.

---

## Chapter drafting logs (merged in the review pass, 2026-12-01)

Copied from analysis/CHANGES_chNN.md and CHANGES_appendices.md, which stay in place; the chapter files are the record of each drafting pass. Finding labels F*n*, C*n*-*m* and chapter-local numbers in these logs are provisional; Appendix E, Table E.1 maps each to its final S3-DR-nn identifier. Figure numbers in the chapter 1, 3, 4, 5 and 6 logs predate the review renumbering (see REVIEW.md).

### CHANGES — Chapter 1 drafting pass (2026-12-01)

- Wrote `chapters/01_eps_requirements.md` (≈7200 words): functions and boundaries, power vs energy on EOSAT-1,
  ECSS E-20 family and NASA practice, margin definitions, requirement writing, WE1.1 (eight requirements with check
  values and T/A/R/I), Jacklin failure data, EOSAT-1 configuration, telemetry, simulator scope; 8 problems with answers.
- Scripts: `analysis/ch01_requirements.py` (imports `ch02_geometry.py`); data file `analysis/data/jacklin2019_appendixA.txt`
  (text of Appendix A of NASA/TM-2018-220034, US Government work, extracted from the NTRS PDF).
- Figures: fig_s3_01_1_eps_blocks, fig_s3_01_3_eosat1_topology, fig_s3_01_2_failures (helper `figures/scripts/s3a_style.py`).
- Plan deviations: script named `ch01_requirements.py` (brief) instead of `01_requirements_table.py` (plan).
  Figure 1.3 uses Jacklin (2019) only; Langer (2016) could not be downloaded (DigitalCommons blocked the fetch), so
  it is cited qualitatively as in SOURCES.md and no number is drawn from it.
- **Design-review findings raised:**
  - F1 (confirmed, EPS-R6): one shorted cell leaves the 8S bus 1.0 V above the UV flag at full charge and in load shed
    below 88.1 % SoC; options in §1.3.3 (cell-count-aware ladder, bypass device, 4S-2P); worked in Ch. 7/11.
  - **F8 (new):** over-current trip levels are not "150 % of nominal at 28 V" as the manual states. Trip / line-current
    ratios range from 1.28 (aocs_wheels at 24 V, FINE pointing 15 W) to 15.3 (payload at 33.6 V); the OBC line
    (2.0 A) lets a fault dissipate 57.6 W before tripping. Recommend Ch. 10 re-derive trips from inrush and fault
    current at the 24.0 V bus minimum and correct the manual sentence.
  - SAFE-mode load bottom-up 14.6 W vs manual "~20 W": same staleness class as F4.

### CHANGES — Chapter 2 drafting pass (2026-12-01)

- Wrote `chapters/02_sunlight_orbit_eclipse.md` (≈5600 words): TSI and distance, AM0 spectrum and reference
  irradiance, SSO geometry and β, cylindrical and conical shadow, projected area for nadir/tracked/parked/tumbling,
  closed-form orbit-average generation (WE2.1), LEOP (WE2.2), albedo; 8 problems with answers.
- Script `analysis/ch02_geometry.py` (shared geometry module, imported by ch01/ch04 scripts and figure 2.4).
- Figures fig_s3_02_1..4. Plan deviations: Figure 2.1 uses the Willson (1985) AM0 composite as tabulated in
  Anspaugh (1996) Table 3-1 (transcribed to `analysis/data/am0_willson1985_anspaugh1996_table3-1.csv`), because the
  NREL E-490 data file could not be downloaded from this environment. Figure 2.4 shows the closed-form trace with the
  simulator's orbit averages, not a simulator time trace (power_budget.py was not re-run for a trace).
  Worked examples renumbered: plan WE2.2/WE2.3 became WE2.1 (generation) and WE2.2 (LEOP); the β/eclipse sweep is
  presented in §2.2.3/§2.3.1 without a WE number.
- **Findings:**
  - **F9 (new):** `eps_basic` tumbling fallback multiplies the Cauchy mean projected area by |cos β|; the Cauchy
    average already covers all orientations, so the factor understates tumbling generation by 1/cos β (14 % at the
    worst β: 7.97 W vs 9.26 W). Conservative; recommend either removing the factor or documenting it as a planar-tumble
    assumption.
  - Observation: the worst-generation β (29 July 2027 in the sweep) falls three weeks after aphelion; with the
    distance correction EOL worst-β generation is 44.2 W, not 45.7 W. Margins still close; budgets claiming worst case
    should include it (Ch. 12).

### CHANGES — Chapter 3 drafting pass (2026-12-01)

- Wrote `chapters/03_solar_cells.md` (≈5500 words): absorption, junction, diode equation, single-diode model and
  Lambert-W solution, WE3.1 fit of the 3G30-Adv cell, fill factor and SoA table reading, sensitivities, reverse bias,
  current matching from the AM0 table, temperature theory and WE3.2, qualification and calibration, datasheet reading;
  7 problems with answers.
- Script `analysis/ch03_cell.py`. pvlib is not installed in this environment, so the independent check of the solver is
  Newton iteration against the explicit Lambert-W form (agreement 2.5e-15 A); pvlib remains the tool benchmark (TOOLS.md).
- Figures fig_s3_03_1..4.
- **Notes for the editor (cross-chapter consistency):**
  - The four-point single-diode fit is sensitive to the assumed shunt: with the 500 Ω used by `ch05_cell_model.py` and
    `ch09_cell_model.py` the fitted ideality is 0.59 per junction (unphysical); Chapter 3 uses 1e5 Ω cm² (3.3 kΩ,
    n = 0.85 per junction). MPP-region results of Ch. 5/9 are unaffected; temperature translation via I0 is.
  - EXT-S3-09 dVoc/dT is −6.0 mV/K in ch05 and −6.2 mV/K in ch09; Ch. 3 uses −6.0 and reports the ideal-physics
    estimate −4.93 mV/K. Reconcile when merging EOSAT1_EXTENSIONS.md.
  - SoA2026 Table 3-1 entries for 3G28C and ITJ list Pmp > 1350 W/m² (irradiance in the power column), Z4J implies
    1301 W/m² reference irradiance, TASC mixes per-cell and per-area figures: noted in §3.2.4.

### CHANGES — Chapter 4 drafting pass (2026-12-01)

- Wrote `chapters/04_array_degradation.md` (≈6500 words): environment, displacement damage, annealing, JPL
  equivalent-fluence method, NRL DDD method, WE4.1 (EOSAT-1 fluence from the open JPL tables), coverglass trade,
  EOL I–V, non-radiation losses, charging and secondary arcing, WE4.2 (ageing laws), EOL factor build-up; 7 problems
  with answers.
- Script `analysis/ch04_array_fluence.py`. Table values transcribed from Anspaugh (1996) (NTRS 19970010878, already
  in SOURCES.md): Tables 9-44..9-48 (80°) and 9-49..9-53 (90°) at 277/463/555/833 km, eight shield thicknesses, read
  from the page images 9-49 to 9-58; Tables 6-1 and 6-2 fit coefficients (page 6-3). No new reference added.
- Figures fig_s3_04_1..4. Plan deviation: Figure 4.1 shows fluence versus altitude from the JPL tables instead of
  AE9/AP9 spectra (AE9/AP9 and SPENVIS were not available in this environment; open question 7 remains).
  Figure 4.2 redraws the JPL fits rather than digitised plots.
- **Design-review finding (new, F10):** the configuration's 2.75 %/yr array degradation is not supported by the
  trapped-radiation environment of EOSAT-1's orbit: three years of AE8/AP8 trapped radiation give at most 1.3 % Pmp
  loss (1.61e12 e/cm² on the wings); the config factor would need 1.5e14 e/cm² (93×). Options (§4.6.2): keep as a
  documented conservative allowance (recommended now), build up from D3 solar-proton fluence + manufacturer
  remaining factors + explicit UV/contamination allowances (recommended Phase C), or lower the rate. Book keeps
  2.75 %/yr pending the author's ruling.
- Requests: D3 to supply the solar-proton fluence for the mission dates through the geomagnetic cutoff of a 97.4°
  orbit; S2 to supply wing eclipse-exit temperature (EXT-S3-07) used in the arcing voltage.

### S3 — Changes, Chapter 5

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/05_solar_array_design.md` (≈7 000 words): sections 5.1–5.5 as PLAN.md, four worked examples
  (WE5.1 string design, WE5.2 inverse sizing, WE5.3 one string lost / stuck SADA, WE5.4 mass), summary, 8 problems with answers.
- Scripts: `ch05_cell_model.py` (single-diode fit, shared with ch08; Rsh aligned with ch03_cell.py at 1e5 Ω cm², fixed-ideality
  temperature translation), `ch05_orbit_power.py` (closed form and quadrature by component, stuck-wing laws),
  `ch05_string_design.py`, `ch05_inverse_sizing.py`, `ch05_string_loss_sada.py` (runs `sim/tools/power_budget.py`
  read-only with failure injections by monkey-patching `_make_models`), `ch05_mass.py`, `ch05_problems.py`.
  Also stored the simulator closure run `out/ch05_power_budget_all.json`. Numbers: `NUMBERS_ch05.md`.
- Figures: fig_s3_05_1_layout, fig_s3_05_2_shading, fig_s3_05_4_sada, fig_s3_05_3_nomograph (scripts in figures/scripts).
- Extensions: EXT-S3-09 (dVoc/dT, dJsc/dT), EXT-S3-10 (body-face strings and channel types). Findings: F8 (simulator
  frozen-wing law and manual's 36 %), F8b (stuck SADA below load for 51 % of seize angles; attitude response).
- Design-review findings presented in the text: stuck-drive case (WE5.3); thin buck headroom (0.91 V, wing < 76 °C).
- Plan deviations: answered open question 1 provisionally as buck MPPT (with Ch. 8); the simulator's "string A" loss
  was analysed as a section loss, the ECSS string case as one 18-cell wing string. No new references (SOURCES_ch05 not needed).
- Running the scripts re-executes 00_baseline_check.py (imported by ch05_orbit_power.py), which rewrites
  out/00_baseline.json with identical values and a new timestamp.
- Finding IDs F8–F11 are provisional; the editor should renumber when merging with other chapters' findings.

### S3 — Changes, Chapter 6

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/06_lithium_ion_cells.md` (≈6 100 words): sections 6.1–6.5, WE6.1 (ECM from NASA PCoE B0005 and
  transfer to the GomSpace cell), WE6.2 (linear vs datasheet-anchored OCV), WE6.3 (cycle-life screen), 8 problems.
- Downloaded the NASA PCoE Battery Data Set zip (cited as PCoE-battery) outside the repository; `ch06_cell_fit.py`
  reads B0005.mat by path (`--b0005`). No data copied into the repository.
- Scripts: `ch06_cell_fit.py`, `ch06_ocv_compare.py`, `ch06_cycle_life.py`, `ch06_problems.py`; `NUMBERS_ch06.md`.
- Figures: fig_s3_06_1_cell (schematic), fig_s3_06_3_ocv, fig_s3_06_2_ecm, fig_s3_06_4_cycle_life.
- Results that differ from the plan's expectations, reported honestly in the text: the borrowed B0005 OCV curve fails
  the GomSpace capacity check (98.7–99.3 % vs 88.6 %); the datasheet-anchored OCV curve fails the 87 Wh window check
  (69.4–71.0 Wh), extending finding F3; cycle-life ratio falls to 0.83 with the 87 Wh window plus 20 % fade (F9).
- Plan deviation: WE6.1's planned "discharge capacities to the two cut-offs within 3 %" check could not be met by any
  transferred curve; the chapter shows the failure and builds the EOSAT-1 curve from the datasheet instead. Temperature
  sensitivity of cycle life (10/25/35 °C Sandia sets) not computed: the Sandia data were not downloaded in this pass;
  discussed qualitatively.
- ECSS-E-HB-20-02 is cited only for its existence and scope (SOURCES records a listing check only).
- No new references.

### S3 — Changes, Chapter 7

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/07_battery_design_safety.md` (≈5 750 words): sections 7.1–7.6, WE7.1 (four sizing cases; governing
  case cycle life with fade, 96.3 Wh), WE7.2 (one failed cell against the ladder), WE7.3 (battery heater duty against
  the simulator's thermal network), 8 problems.
- Scripts: `ch07_battery_sizing.py`, `ch07_cell_failure.py`, `ch07_heater.py` (simulator run read-only, TCS nodes logged
  through a subclass), `ch07_problems.py`; `NUMBERS_ch07.md`.
- Figures: fig_s3_07_1_sizing, fig_s3_07_2_cell_failure, fig_s3_07_3_inhibits (schematic), fig_s3_07_4_heater.
- Design-review finding F1 worked in full with three options (cell-count-aware ladder recommended); carried to Ch. 11.
  New minor finding F10 (simulator tumbling branch's cos β factor, conservative).
- Plan deviation: the LEOP case is presented as a time limit (16.6 h / 6.2 h to the 50 % abort rule) rather than a
  battery size; the safe-mode load was recomputed from aocs.yaml (11.5 W; 19.5 W with heater), matching the manual's ~20 W.
- No new references.

### S3 — Changes, Chapter 8

#### 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/08_power_architectures.md` (≈5 400 words): sections 8.1–8.4, WE8.1 (DET vs MPPT over one orbit
  with the simulator's wing temperatures and bus voltage), WE8.2 (five-option weighted trade with one-at-a-time and
  Monte-Carlo weight sensitivity), 7 problems.
- Scripts: `ch08_det_vs_mppt.py` (simulator run read-only), `ch08_trade.py`, `ch08_problems.py`; `NUMBERS_ch08.md`.
- Figures: fig_s3_08_1_blocks (schematic), fig_s3_08_2_det_point, fig_s3_08_3_det_vs_mppt, fig_s3_08_4_trade.
- Open question 1 answered provisionally: buck MPPT on a battery-clamped 24.0–33.6 V bus (EXTENSIONS_ch08.md), for the
  author's ruling. Finding F6 worked with a recommendation (publish 18 × Vmp(T), correct the "DET" comment). New
  finding F11: the simulator's thermal network puts the sunlit wing mean at 31.6 °C while generation uses 65 °C.
- Plan deviations: the trade has five options (buck-boost added, because the simulator's 32.4 V string needs one); the
  boost option uses 7-cell strings (cold Voc below the bus minimum). Rojas2020 cited for architecture description only;
  its numerical results were not reproduced (the TOOLS benchmark 6 remains open).
- No new references.

### S3 — Changes, chapter 9 (pass 1, 2026-12-01)

- Wrote `chapters/09_power_conditioning.md` (about 7 500 words): buck/boost/buck-boost analysis and loss model;
  MPPT algorithms (P&O, incremental conductance, fractional Voc) and partial shading; CC–CV charge control and
  temperature inhibits; bus impedance and constant-power-load stability. Worked examples WE9.1 (buck MPPT design),
  WE9.2 (P&O through a sunlit arc), WE9.3 (CC–CV vs simulator taper), WE9.4 (input filter). 8 problems with answers.
- Scripts: ch09_cell_model.py (single-diode fit, independent of chapter 3's), ch09_buck_design.py, ch09_mppt_sim.py,
  ch09_cccv.py, ch09_stability.py, ch09_problems.py. Numbers and checks in NUMBERS_ch09.md.
- Figures: fig_s3_09_1_buck, fig_s3_09_2_po, fig_s3_09_3_cccv, fig_s3_09_4_impedance (scripts in figures/scripts/).
- No new extension. Uses chapter 5's EXT-S3-09 (dVoc/dT −6.0 mV/K; an earlier draft of ch09_cell_model.py used
  −6.2 mV/K and was aligned in this pass) and EXT-S3-10 (one buck channel per 18-cell string). See EXTENSIONS_ch09.md.
- No new references (all keys from SOURCES.md).

#### Plan deviations
- Script names follow the task's `chNN_<topic>.py` convention instead of PLAN.md's `09_<topic>.py`.
- WE9.4 (input filter) added; plan's figure 9.2 extended with a partial-shading panel.
- WE9.1/9.2 designed for one wing-string channel (EXT-S3-10), so the plan's 'wing current at MPP' input is a string
  current here.

#### Findings for the editor / design review
- C9-1. Combined converter × tracking efficiency from the analysis is 0.981 against the simulator constant 0.97
  (mildly conservative, keep).
- C9-2. The hot-EOL headroom of the 18-cell string at the 33.4 V bus cap is only 2.15 V (Dmax 0.95), and rests on
  the 5 % EOL voltage-loss assumption of EXT-S3-03; re-run when chapter 4's radiation result is final.
- C9-3. Cold open-circuit voltage 58.10 V needs a 100 V-class switch at 0.75 derating unless S2 shows the wing stays
  above −42.8 °C at eclipse exit (EXT-S3-07 dependency).
- C9-4. Converter sized on the configured area share (0.060 m² per wing string) rather than chapter 5's 0.0543 m² of
  active cells: conservative for current ratings by about 10 %.
- C9-5. The simulator's state of charge is energy-based (Wh/100 Wh) while a real BMS counts charge; the two differ
  by about 1.5 points per eclipse swing near full charge (WE9.3). Teaching note, no change requested.

### S3 — Changes, chapter 10 (pass 1, 2026-12-01)

- Wrote `chapters/10_distribution_protection_emc.md` (about 6 500 words): distribution architecture, fuses, LCLs,
  trip coordination, inrush, harness sizing, battery-side faults, grounding and bonding, conducted emission,
  susceptibility, magnetic moment of current loops, EOSAT-1 PDM summary table. Worked examples WE10.1–WE10.5.
  8 problems with answers.
- Scripts: ch10_trip_levels.py, ch10_harness.py, ch10_battery_fault.py, ch10_emc.py, ch10_problems.py.
  Numbers in NUMBERS_ch10.md.
- Figures: fig_s3_10_1_pdm, fig_s3_10_2_trip, fig_s3_10_3_grounding, fig_s3_10_4_ce.
- No new references. The conducted-emission limit line in figure 10.4 is labelled illustrative (ECSS-E-ST-20-07's
  limit was not quoted).

#### Plan deviations
- WE10.4 (POL conducted emission) and WE10.5 (loop magnetic moments) added. Figure 10.2 uses an illustrative fuse
  I²t curve, labelled as such.

#### Findings for the editor / design review
- C10-1. Configured over-current trips do not follow their own "150 % of nominal at 28 V" comment: ratios to the
  worst-case current at 24 V range from 1.28 (AOCS) to 10.9 (payload). A payload fault could draw 83.5 W without
  tripping. Proposed uniform rule 1.5 × Pmax / 24 V (Table 10.1); AOCS and propulsion trips to be confirmed against
  S4/S5 transient current profiles (the simulator's 1 Hz tick cannot show them).
- C10-2. No protection against a fault upstream of the line LCLs: the BPX has no internal over-current protection;
  hard short 96 A (420 A with the config's 0.05 Ω). Recommend a 5 A fuse pair at the battery terminal and a main-bus
  limiter set between 3.33 and 6 A. A soft short (simulator `bus_short`, 80 W) drains the battery in about 1.8 h even
  after full shed; recommend an unaccounted-current monitor (battery current minus sum of line currents).
- C10-3. Array-side `harness_efficiency` 0.95 is conservative against a bottom-up 0.983 (blocking diode dominant);
  keep until measured.
- C10-4. Cold-redundant PDM switchover: 220 µF of bus capacitance droops 3.6 V per ms at nominal load; lifelines
  need make-before-break switching or the computer must tolerate a reset.

### S3 — Changes, chapter 11 (pass 1, 2026-12-01)

- Wrote `chapters/11_fault_management.md` (about 7 000 words): EPS FMECA (17 modes), propagation and detection,
  voltage vs SoC ladders, EOSAT-1 ladder in SoC terms, shed order, hysteresis, safe-mode energy balance and recovery,
  negative balance in sunlight, ECSS one-string and one-cell rules, card trace to O1. Worked examples WE11.1 (ladder),
  WE11.2 (safe mode), WE11.3a (string loss), WE11.3b (one cell shorted), WE11.4 (card trace). 8 problems with answers.
- Scripts: ch11_fmeca.py, ch11_ladder.py, ch11_safe_mode.py, ch11_sim_failure_runs.py (imports
  sim/tools/power_budget.py read-only and ticks the production EPS+TCS models with failure injections),
  ch11_problems.py. Numbers in NUMBERS_ch11.md.
- Figures: fig_s3_11_1_fmeca, fig_s3_11_2_ladder, fig_s3_11_3_recovery, fig_s3_11_4_cards.

#### Plan deviations
- Worked examples renumbered (11.2 safe mode, 11.3a/b fault-tolerance rules) to follow the section order.
- The deep-discharge simulator run uses the nominal-attitude sun vector (the budget harness has no Sun-pointing law);
  stated in the text as a conservative stand-in.

#### Findings for the editor / design review (open question 3 addressed as a finding, not resolved)
- C11-1. One shorted cell (7S) puts the UV flag at 88.1 % SoC, above the nominal eclipse minimum (86.9 %): payload
  shed every orbit; at 4.0 V/cell EOCV the full pack (28.0 V) sits below the flag. A charger still regulating 33.6 V
  drives the seven remaining cells to 4.80 V (4.57 V at 32.0 V), above the 4.2 V cell maximum: an overcharge hazard.
  Recommended: cell-count-aware ladder and EOCV (× 7/8), plus a per-cell over-voltage charge cut-off in the BMS.
  Needs the author's ruling (PLAN open question 3); confirms and extends F1.
- C11-2. The simulator's cell-failure model (fixed −3.7 V) is exact only at 58.3 % SoC; at the nominal minimum it
  leaves the bus 0.24 V above the UV flag and the production models show no shed (bus min 28.77 V), so students will
  not see the physical behaviour. Suggest modelling the failed cell as a 7/8 scaling (simulator request).
- C11-3. The AOCS line (wheels, magnetorquers and all AOCS sensors) is shed at 26.5 V, before AOCS safe mode at
  26.1 V, so safe mode would run without sensors or actuators on hardware. Suggest splitting the line or reordering.
- C11-4. SoC stage 2 sets the heater duty to 0 at 20 % and stage 3 restores only 10 %; a cold battery could then be
  charged at up to 68 W of surplus. Recommend a temperature charge inhibit in the charge controller, independent of
  the FDIR stage.
- C11-5. Cell failure and soft short have cards (CTG-013; CTG-001/023) but no on-board monitor; two cheap software
  monitors recommended (battery-voltage step; unaccounted current).

### S3 — Changes, chapter 12 (pass 1, 2026-12-01)

- Wrote `chapters/12_energy_budgets.md` (about 5 400 words): peak vs energy budgets, mode tables, margin definitions
  (GSFC, load-referenced, ratio, ECSS failure case), maturity margins, budgets by phase (LEOP, commissioning, routine,
  manoeuvre, safe, passivation), sustainable imaging duty, seasons and ageing, ECSS failure case, three-way
  reconciliation. Worked examples WE12.1–WE12.6. 9 problems with answers.
- Scripts: ch12_sim_export.py (runs sim/tools/power_budget.py EOL and BOL, stores JSON in out/), ch12_budget.py,
  ch12_phases.py, ch12_duty_cycle.py, ch12_problems.py. Numbers in NUMBERS_ch12.md. The 2026-12-01 simulator run
  reproduced NUMBERS.md H3/H6 exactly.
- Figures: fig_s3_12_1_load_stack (constructed timeline from power_budget conventions), fig_s3_12_2_phases,
  fig_s3_12_3_duty, fig_s3_12_4_margins (plan's 12.3/12.4 swapped to follow the text order).

#### Plan deviations
- Chapter length 5 400 words against the plan's 8 000; the plan's content is covered, with WE12.2 (LEOP) and
  WE12.5 (duty) carrying the depth. Worked examples renumbered to follow section order.
- Figure 12.1 is built from the simulator's timeline conventions instead of a simulator time-series export
  (power_budget.py exports only averages).

#### Findings for the editor
- C12-1. Energy budget closes with one wing string lost and one cell shorted at a 39.3 % GSFC margin (ECSS asks
  ≥ 5 %); the failure that matters is the protection logic (chapter 11, C11-1).
- C12-2. The imaging power limit (77 % at 1.10 ratio, EOL worst β) is recovered bottom-up to within 0.6 points of
  the simulator and planner; thermal (32 %) and illumination (64 %) bind first.
- C12-3. Passivation needs a battery-isolation switch and a way to hold the bus in the receiver's range on array power
  alone; the battery-clamped bus as configured has neither (links to chapter 10's main-bus limiter, L2, chapter 15).
- C12-4. Manual 01_eps.md §3 mode table (~29 W) remains stale (F4); chapter uses 22.9 W.

### S3 — Changes, chapter 13 (pass 1, 2026-12-01)

- Wrote `chapters/13_modelling_simulation.md` (about 7 200 words): purposes and fidelity levels of EPS models; array
  K constant with an uncertainty budget (Table 13.1) and a best-estimate K; converter and battery model levels; the
  structure, illumination authority, failure injections and known limits of the simulator's `eps_basic` (Tables 13.2,
  13.3); WE13.1 closed form vs simulator over a year with the difference attributed term by term; WE13.2 three battery
  models (simulator replica, ECM with 0.32 Ω + RC, ECM with 0.05 Ω) on the same simulator power profile; comparisons
  with open data; configuration-control tests; WE13.3 cost of the constant 65 °C array temperature. 6 problems with
  answers.
- Scripts: `ch13_sim_runs.py` (drives the production EPS/TCS models read-only through power_budget.py's harness:
  25-date year sweep with per-tick logging, nominal and unshed worst profiles, commissioning runs for ch15),
  `ch13_validation.py`, `ch13_battery_models.py`, `ch13_k_budget.py`. Numbers in `NUMBERS_ch13.md`.
- Figures: fig_s3_13_1_fidelity (schematic), fig_s3_13_2_dataflow (schematic from eps_basic.py),
  fig_s3_13_3_validation, fig_s3_13_4_battery_models.
- No new references; no new EOSAT-1 values (EXTENSIONS_ch13.md).

#### Plan deviations
- Script names follow `chNN_<topic>.py` (plan: `13_validation.py`, `13_battery_models.py`).
- WE13.2 uses a replica of the simulator battery plus two ECM variants driven by the simulator's logged power, rather
  than tools/battery_cycling, which does not exist; the series tool map has merged the two proposed S3 tools into
  T7 `powerbal` (plan only). Section 13.5 and Appendix C say so.
- WE13.3 (temperature coupling) added as the "design question where they disagree".
- The plan's "against open data" is a short section collecting earlier chapters' comparisons (no new data).

#### Findings
- **DR-23 (new):** the simulator's SADA parks through eclipse (the harness zeroes the sun vector, the generation then
  takes the non-slewing branch) and reacquires at 1°/s: 0.62–0.78 W per orbit, 1.4–1.7 % of generation, which is
  the whole closed-form–simulator offset of chapter 12 (101 % at day 345, 105 % at day 90). Chapter 12's attribution
  to the cylindrical shadow and noise is corrected here: the shadow term is small and of opposite sign, noise is zero.
  Flight-software requirement for S7: keep the drive turning at orbital rate in eclipse.
- DR-24 (with ch02 and ch15): the simulator has no Sun-distance factor.
- K uncertainty (4.7 % EOL, 1σ) is 3.4 times the model-to-model agreement; not a finding, a teaching point.
- The simulator's energy-bucket battery reaches the 28.4 V flag 1.5 h earlier than the ECM on the unshed worst
  profile (conservative); depends on DR-2 and DR-3.

#### Notes for the editor
- Chapter 12 (§12.5) states that the offset comes from the cylindrical shadow, the SADA reacquisition and noise, and
  that "Chapter 13 quantifies each"; chapter 13 finds the SADA term alone explains it. Consider a one-line edit to
  §12.5 when merging.

### S3 — Changes, chapter 14 (pass 1, 2026-12-01)

- Wrote `chapters/14_verification_test.md` (about 7 400 words): verification matrix (WE14.1, Table 14.1), model
  philosophy, test flow; cell lot acceptance, simulators and AM0 calibration, panel tests; WE14.2 flasher measurement
  translated to AM0/28 °C and to orbit power with an uncertainty budget (Table 14.2); deployment tests; WE14.3 cell
  screening and matching criteria derived from the battery sizing (Table 14.3) with an illustrative screening of
  seven NASA PCoE cells; battery acceptance, safety tests, AIT handling; unit and protection tests; SAS and battery
  simulators; WE14.4 SAS programme for a day-in-the-life test (Table 14.4); EMC; environmental sequence; test as you
  fly and the in-orbit baseline. 8 problems with answers.
- Scripts: `ch14_iv_translation.py`, `ch14_acceptance.py` (reads the PCoE data set from outside the repository,
  `--pcoe`), `ch14_ditl_profile.py`, `ch14_problems.py`. Numbers in `NUMBERS_ch14.md`.
- Figures: fig_s3_14_1_test_flow (schematic), fig_s3_14_2_iv_cal, fig_s3_14_3_acceptance, fig_s3_14_4_sas.
- No new references (all keys from SOURCES.md); no new EOSAT-1 values.

#### Plan deviations
- WE14.2 is a synthetic measurement (no flight data exist); assumptions stated in the text and NUMBERS_ch14.
- Figure 14.3 uses seven PCoE cells tested at 22–24 °C with ~2 A CC discharges (capacity recomputed to a common
  2.7 V cut-off, EIS Re + Rct), not a flight lot; labelled illustrative.
- WE14.4 applies the wing thermal-network temperature history to every SAS channel (body-panel temperatures pending
  S2).

#### Findings
- **DR-25 (new):** COM-001 step 3 expects about 74 W Sun-pointed at end of life; the configuration gives 80.2 W
  (0.300 m² × K_EOL), peak 80.8 W. Card correction for O1.
- WE14.2 implies an inherent factor of 0.964 on the 0.1086 m² actually laid out, against 0.85 on 0.120 m² in
  eps.yaml (same wing power within 2.7 %); noted in Appendix B, not a finding.
- WE14.3: capacity criterion ≥ 3.34 Ah (95.5 % of datasheet), matching ±1.5 %: ties screening to DR-17's 4 % margin.

#### Notes for the editor
- Chapters 1 and 3 refer to the verification chapter as "Chapter 15"; it is chapter 14 in the final plan.

### S3 — Changes, chapter 15 (pass 1, 2026-12-01)

- Wrote `chapters/15_design_to_operations.md` (about 5 900 words): what operations need from design; EPS limits and
  their origin (Table 15.1); COM-001 checked against the design; WE15.1 commissioning baseline by least-squares fit of
  K to simulated telemetry, including a 4 %-weak string group (Table 15.2); array trending with and without the
  Sun-distance factor (Table 15.3); WE15.2 in-orbit capacity estimation, routine and planned deep discharge
  (Table 15.4); seasonal effects; planner constraints and imaging duty as a function of measured K; WE15.3
  end-of-eclipse state-of-charge floor; passivation (EOL-001) and disposal. 6 problems with answers.
- Scripts: `ch15_baseline_fit.py`, `ch15_capacity_estimation.py`, `ch15_trending.py`, `ch15_planning.py`; telemetry
  from `ch13_sim_runs.py` (runs `comm`, `comm_weak`). Numbers in `NUMBERS_ch15.md`.
- Figures: fig_s3_15_1_commissioning, fig_s3_15_2_yield, fig_s3_15_3_capacity.
- No new references; no new EOSAT-1 values.

#### Plan deviations
- WE15.2 uses an own ECM (chapter 13 model E) as the faded "truth" instead of tools/battery_cycling (not built).
- WE15.3 is the end-of-eclipse SoC floor plus the imaging duty as a function of measured K; the derivation of the
  planner's 77 % itself is chapter 12's WE12.5 and is not repeated.

#### Findings
- **DR-26 (new):** COM-001 step 6's end-of-eclipse SoC > 50 % is 4.2 points above the open-circuit UV flag, inside the
  6-point OCV-curve uncertainty; derived planning floor 62 % (63.4 % with 20 % fade). Operations and card correction.
- **DR-22 (extended):** EOL-001 opens the charge path through the charge regulator; if that state is volatile the
  battery recharges after brown-out. Passivation needs a non-volatile (latching or fused) charge inhibit in addition
  to chapter 12's isolation and receiver-supply points.
- DR-24 (with ch02, ch13): trending without the Sun-distance factor gives meaningless rates for windows shorter than
  several years (−19 %/yr apparent in the first 90 days).
- Teaching results: commissioning measured generation −1.24 % from the closed form with K exactly as designed (the
  drive term, DR-23); telemetry calibration (1 % per channel) limits a 4 % string deficit to 2.8σ; capacity estimate
  biased −24 % by an uncorrected cold battery.

### S3 — Changes, appendices, front and back matter (pass 1, 2026-12-01)

- Wrote `chapters/91_appendix_a_derivations.md` (A.1–A.8: cylindrical and conical shadow, face averages, single-diode
  fit and Lambert-W solution, buck ripple and losses, ECM step response, rainflow counting with Miner damage, duty
  and capacity-estimator formulas), each with a numerical check from `analysis/A_derivations.py`.
- Wrote `chapters/92_appendix_b_datasheet.md`: Table B.1 (42 rows) generated by `analysis/B_datasheet.py` from the
  configuration, the extensions and the chapter outputs, pasted verbatim from `out/B_datasheet.md`, with notes.
- Wrote `chapters/93_appendix_c_tool_validation.md`: status of the 11 validation benchmarks of TOOLS.md §2, computed
  by `analysis/C_validation.py` (D1 EOSat-3U chain reproduced: 18.48 W / 21.45 W / 0.0704 m²). Array benchmark 3
  fails its 0.5° β tolerance after day 330 (0.54° at day 360: analytic node rate vs SGP4); recorded, not a design
  finding.
- Wrote `chapters/94_appendix_d_glossary.md` (glossary, symbols, ECSS/NASA term pairs; French to follow).
- Wrote `chapters/95_appendix_e_findings.md`: the register of design-review findings DR-1 to DR-26 with the
  provisional labels each chapter log used, kind, severity, chapters, and one entry per finding; plus notes that are
  not findings. Plan deviation: Appendix E added (the plan had A–D); the task asked for a single register.
- Wrote `chapters/00_front_matter.md` (How to use this book, EOSAT-1, numbers, findings, conventions, Using this book
  with the C2O tools) and `chapters/99_back_matter.md` (About, Licence, Acknowledgement of generative AI, Colophon),
  modelled on O1 and adapted (no cards; tool T7 `powerbal` planned under MIT; simulator GPL-3.0). The Peters (2023)
  AIA logo reference is carried over from O1's back matter, where it was verified; it is not in S3's SOURCES.md.

#### Finding numbering (for the editor)
- DR-1..DR-11 = F1..F11 as cited in chapters 1–12 (ch05 F8 stuck SADA; ch02 F9 tumbling cos β; ch04 F10 degradation;
  ch08 F11 wing temperature). Colliding provisional labels in chapter logs are mapped in Appendix E, Table E.1:
  ch01 "F8 (OC trips)" → DR-12 (with C10-1); ch06 "F9 (cycle life)" → DR-17; ch07 "F10 (tumbling)" → DR-9;
  C10-2 → DR-13; C10-4 → DR-14; ch05/C9-2 → DR-15; C9-3 → DR-16; C11-1 → DR-1; C11-2 → DR-18; C11-3 → DR-19;
  C11-4 → DR-20; C11-5 → DR-21; C12-3 → DR-22; C12-4 → DR-4. DR prefix chosen because chapter 11's FMECA uses F01–F17.
- Chapters 1–12 text was not edited (their F1–F11 citations stay valid).

#### Plan updates suggested for PLAN.md (not edited by this agent)
- Chapter 13–15 script names as written; Appendix E added; tools: T7 `powerbal` replaces eps_sizing/battery_cycling.



## 2026-12-04 — Iodine propulsion baseline (partial revision)

- `analysis/ch10_trip_levels.py` no longer reads `catbed_heater_w` / `valve_power_w`: the `prop` line is `simulation.yaml` `eps.line_power_w.prop` = 82 W (60 W firing, 20 W reservoir heater, 2 W PPU standby). Rerun: prop row 82.0 W, 3.417 A, trip 4.00 A, ratio 1.17, fault power 133.6 W, proposed 5.15 A; sums 148.0 W, 6.17 A, trips 12.40 A.
- `analysis/ch10_harness.py`: prop line 82 W (former 14 W). Rerun: 3.417 A; drop 673.5 / 423.5 / 266.4 mV in AWG 28 / 26 / 24; total loss 1.559 W (AWG 26).
- Chapter 10: Table 10.1 row 8, Table 10.2 prop row, "two trips are tight", proposed trips, sanity check, harness paragraph. New finding S3-DR-27 (Appendix E): trip ratio 1.17, AWG 24 single pair over the 240 mV allocation (three paralleled pairs 88.8 mV), worst-case line sum 6.17 A above the 6 A pin rating.
- `analysis/ch12_budget.py`: manoeuvre case is now one 20-minute iodine arc per orbit (27.1 Wh, 17.21 W orbit average): 40.05 W, ratio 1.14, GSFC margin 12.3 %, surplus 8.85 Wh; former case kept as `former_manoeuvre_W`. Chapter 12 WE 12.4, Tables 12.2 and 12.3, summary and answer 12.8 updated. The simulator export behind the 'simulator' column (`ch12_sim_export.py`) is still the former run and is marked to rerun; S5's 39.2 W is quoted meanwhile.
- Appendix B trip row already reads 4.0 A (82 W line). Second pass (2026-12-04): Chapter 7 problem 7 (inhibits for an iodine thruster: no valves or pressure vessel, heater and high-voltage supplies), Chapter 12 opening (peak draw 148.0 W; 80.0 W with the former line), Chapter 13 (propulsion model bills reservoir heater, ignition and firing), Chapter 15 (manoeuvre-scheduling rule: an arc orbit with the FPA cooler is 40.05 + 15 × 1300/5669.3 = 43.49 W, ratio 1.04; disposal as 459 arcs over 30 days at 17.18 W above nominal). Still marked to rerun: `ch12_sim_export.py`. Draft PDF rebuilt 2026-12-04.


## 2026-12-15 — Review against the GenCube research (round 2, findings S3-R2-01 to S3-R2-14)

Owner rulings of 15 December 2026 applied. The configuration (`sim/`) is untouched. No French copy of this volume exists, so the changes are in English only.

- **Legal notice.** `chapters/00_front_matter.md`: series notice under `## Notice`, between the `legal-notice:v1` markers, before the preface. Finding range in the front matter updated to S3-DR-30.
- **S3-R2-01, ruling 2 and ruling 1 of 15 December (teach, two findings).** New §8.4.4 "Checking every user against the bus" with Worked example 8.3 and Table 8.6; findings **S3-DR-28** (thruster 12 to 28 V) and **S3-DR-29** (S-band transceiver 11 to 28 V) against the 24.0–33.6 V bus. From the book's own voltage model the bus exceeds 28.0 V above 41.7 % state of charge; the lines are powered and in range only from 26.1 to 28.0 V and 27.2 to 28.0 V. New script `analysis/ch08_rail_users.py` (run: 0.3 s). Cross-references in §8.4.1 item 3, §10.2.5, Table 10.3, Table 1.2 (EPS-R5) and the verification matrix of Chapter 14. No design fix proposed.
- **S3-R2-02, S3-R2-03 (missing).** New §8.2.5 "Battery voltage classes of bought power systems" with Table 8.5; §8.2.3 reworded; problem 8 added to Chapter 8.
- **S3-R2-04, ruling 3 (inconsistent, missing).** §7.4.3 and Figure 7.3 now show the series inhibit chain of V2 (RBF pin and three separation switches, two in the positive line and one in the return, placed after the battery–array junction as V2-DR-12 asks). `figures/scripts/fig_s3_07_3_inhibits.py` rewritten and rerun. New §7.4.5 "High side against ground leg" with Table 7.3; the chapter summary table is now Table 7.4. Problem 7 answer and the Chapter 14 matrix row aligned.
- **S3-R2-05 (missing).** New §10.4.4 "Grounding a stack of bought boards" with Table 10.4; §10.4.2 points to it.
- **S3-R2-06 (check).** §10.4.1: marker "to be confirmed against NASA-HDBK-4001A Rev A, sections 4.1 and 5.1"; no term changed.
- **S3-R2-07 (missing).** §10.3.3: paragraph on stack-connector current (two pins per rail; 6.3 to 2.3 A per contact by the maker's test report; 2 to 3 A in vendor documents; vacuum derating not found).
- **S3-R2-08, S3-R2-09 (inconsistent).** §10.3.1 no longer says every line is below 0.65 A; WE 10.1 inputs name the 82 W line.
- **S3-R2-10 (inconsistent).** WE 10.3 reworked: the 3.33 A / 5 A fuse case is labelled as the former module, and the 82 W case is worked (6.17 A; 8.22 A minimum rating; 10 A next standard value, above the 6 A pins; a 5 A fuse leaves 8 W beside the thruster line; the pins leave 62 W against 66 W). S3-DR-13, Table 10.3, the summary, Figure 10.1's caption, problem and answer 10.4 follow. `analysis/ch10_battery_fault.py` now computes both cases and reads the line sum from `out/ch10_trips.json`. The figure itself (`fig_s3_10_1_pdm.png`) still draws the former values and is to be redrawn when S3-DR-27 is ruled.
- **Also corrected in Chapter 10 while finishing it for the 82 W line:** the loss in three paralleled AWG 24 pairs was printed as 0.48 W, which is the value for three AWG 26 pairs; it is 0.303 W (88.8 mV × 3.417 A). `analysis/ch10_harness.py` now prints it. Table 10.3's harness row (72.3 mV, 0.16 W) was the former module's and is replaced. `analysis/NUMBERS_ch10.md` and `NUMBERS.md` rows N10.1, N10.4, N10.7, N10.10, N10.11, N10.19, N10.20 were still the former module's and are updated; N10.19a–c and N10.28–N10.30 added.
- **S3-R2-11, ruling 5 (teach).** Finding **S3-DR-30**: 100.8 Wh by nameplate arithmetic against the 100 Wh figure of the 6U specification, in §7.1.5, with pointers in §6.2.4, §7.6 item 5, the summary and problem 8. The battery and the budgets are unchanged. Cross-cites V1-DR-20.
- **S3-R2-12 (missing).** §7.4.2: the 80 Wh and 80 Wh/kg trigger of JSC-20793, marked to be confirmed against Rev. D.
- **S3-R2-13 (missing).** New §5.3.4 "Bought panels and their interfaces".
- **S3-R2-14 (fine, data point added).** §10.5.3: measured residual dipoles of two nanosatellites.
- **Appendix E.** Rows and entries S3-DR-28 to S3-DR-30; new kind "Interface"; S3-DR-13 updated.
- **Sources.** `SOURCES.md` section F: 25 entries read by text extraction in the research pass and not re-opened here; each use in the text carries a "to be confirmed" marker. No vendor pin table is printed.
- **Scripts run:** `ch10_trip_levels.py`, `ch10_harness.py`, `ch10_battery_fault.py`, `ch10_problems.py`, `ch08_rail_users.py`, `figures/scripts/fig_s3_07_3_inhibits.py`. Outputs changed: `out/ch10_battery_fault.json` (new keys), `out/ch10_harness.json` (new keys), `out/ch10_problems.json` (P10.4 was stale: 3.33 → 6.17 A), `out/ch08_rail_users.json` (new).
- **For the editor.** Tables 8.5 and 8.6 sit before Table 8.4 (the summary); renumber in the next pass. `PLAN.md` and `REVIEW.md` still say 26 findings. Draft PDF not rebuilt.
- **Not changed, for the owner.** the comments of `eps.yaml` give the pack capacity three ways (3 Ah, 3.5 Ah and 3.47 Ah × 28.8 V = 100 Wh, lines 13, 20 and 24); under ruling 6 this is a configuration contradiction, so nothing is changed and it is listed for the owner. It is the origin of S3-DR-30's 0.8 Wh. The front matter's wet mass is corrected from 12.40 to 12.378 kg (`prop.yaml`; ruling 6).
- **Second pass, 15 December: figure and table numbers.** Figure 10.1 redrawn by `figures/scripts/fig_s3_10_1_pdm.py` (unchanged script; it reads `analysis/out/ch10_trips.json`): the propulsion line now shows 82.0 W, trip 4.00 A, ratio 1.2. The figure draws no fuse or limiter rating, so nothing in it waits for S3-DR-27; the caption says so. Tables renumbered in order of appearance. Chapter 8: battery voltage classes 8.5 → 8.2, evaluation matrix 8.2 → 8.3, string voltages 8.3 → 8.4, rail users 8.6 → 8.5, chapter summary 8.4 → 8.6, with every reference in the chapter, `NUMBERS.md`, `analysis/NUMBERS_ch08.md`, `EOSAT1_EXTENSIONS.md` and `analysis/EXTENSIONS_ch08.md` (references to D1's Table 8.4 are untouched). Chapter 10: grounding practices 10.4 → 10.3, distribution summary 10.3 → 10.4. A scan of every chapter found no other table or figure out of order. Entries of this log above this one keep the numbers the tables had when they were written.

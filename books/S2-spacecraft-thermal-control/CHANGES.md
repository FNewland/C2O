# S2 — change log

## 2026-12-03 — Independent review and integration

See `REVIEW.md` for the full log. All 97 scripts rerun from a clean shell (all pass, outputs reproducible);
byte-code writes into `sim/` and `tools/` stopped (`sys.dont_write_bytecode`); `ch08_imager_radiator.py` solver
tolerance fixed. Numbers scanned (1 293 log values against JSON, 2 285 text values against JSON/logs/configuration,
no mismatch) and 13 key results recomputed independently (`analysis/review_independent_checks.py`). Final finding
IDs S2-DR-01…18 applied in all chapters. Per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files merged into the
volume files; PLAN.md given a *Plan as written* section. NREL-E490 re-verified, PETERS-2023 added, KOPP-2011 left
unverified and uncited. House-style hits rewritten; chapter structure (Learning outcomes, Summary, Problems,
Answers) and title case made uniform; Chapter 7's 1/N statement corrected to 1/(N+1); AIA-logo licence exception
added to the back matter.

## 2026-12-01 — Pass 0: research plan

Created the planning set for *Spacecraft Thermal Control: Design, Analysis and Test*. No chapters written; no files
outside this folder touched; nothing committed.

- `PLAN.md`: purpose and audience; 15 chapters in four parts plus five appendices (about 118 500 words); for each
  chapter, outcomes, sections to ### level, EOSAT-1 worked examples with config inputs, figures with scripts,
  analysis scripts, problems, source keys and word targets; interfaces with all other volumes; eight open questions.
- `SOURCES.md`: 48 references verified by WebFetch on 2026-12-01 (19 ECSS, 12 NASA/government, 5 other open
  technical, 5 SmallSat papers, 7 datasheets), one carried from D1 to re-verify, gaps listed. The shared web-search
  allowance was used up before this volume's searches started, so sources were reached by direct fetches of known
  pages and repository listings.
- `TOOLS.md`: existing `sim/` modules reused; two new tools proposed (`tools/thermnet`, `tools/viewfactor`) with
  benchmarks; ownership questions; SpaceCDF/simulator model mismatch noted.
- `EOSAT1_EXTENSIONS.md`: seven proposed extensions (X1 AFTs, X2 uncertainty and margins, X3 EOL properties, X4
  re-sourced environments, X5 sensors, X6 joint basis of conductances, X7 test campaign), each with a consistency
  check against the configuration.
- `analysis/00_baseline_check.py` (run; output `analysis/00_baseline_check.json`) and `NUMBERS.md`: β and eclipse,
  Earth view factors, per-face absorbed heat, single-node hot/nominal/cold temperatures and orbit swing, heater
  authority, FPA cooler COP, and a D1 MLI cross-check, each with an independent check.
- Findings for the author (PLAN.md open questions): the OBC red-high limit exceeds the iOBC rating; the simulator's
  cold-season load shed takes the imager below its survivable limit; the BPX datasheet's integrated 6 W heater
  differs from the configured 8 W battery heater; D1 §9.4.7's MLI number does not follow from its formula.

---

## Chapter drafting passes (merged 2026-12-03 by the volume review)

Drafting logs of the parallel chapter passes, copied from `analysis/CHANGES_chNN.md` (left in place). Provisional finding numbers quoted in these logs were replaced by the final S2-DR-nn identifiers of Appendix F in the review.

### Chapter 1 (from `analysis/CHANGES_ch01.md`)

### Chapter 1 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/01_thermal_control_lifecycle.md` (≈6 900 words), script
`analysis/ch01_aft_bands.py`, figures `fig_S2_01_1_temperature_chain`, `fig_S2_01_2_lifecycle`, `fig_S2_01_3_architecture`,
`NUMBERS_ch01.md`, `SOURCES_ch01.md` (adds ECSS-M-ST-10C). GEVS §2.6 read from the PDF to confirm every margin quoted.

Plan deviations
- Figure order: the lifecycle figure appears before the architecture figure in the text, so it is Figure 1.2
  (`fig_S2_01_2_lifecycle`) and the architecture is Figure 1.3 (`fig_S2_01_3_architecture`); PLAN.md lists them the other way.
- Script named `ch01_aft_bands.py` (task naming) instead of `01_aft_bands.py`.
- Problems 1.7 (mass accounting) and 1.8 (GEVS system-level protoflight) added to the six planned.
- Section 1.2.4–1.2.5 added for the worked example and the findings; §1.4.4 holds WE1.2.

Design-review findings (provisional numbers; the last agent renumbers)
- **S2-DR-01** OBC red-high limit +70 °C is 5.0 K above the iOBC +65 °C AFT; yellow-high +60 °C is 5.0 K below. Options:
  lower to red +65 / yellow +55–60 °C (recommended), name a higher-rated OBC, or accept. (Series baseline: S2 owns.)
- **S2-DR-02** Unpowered imager −26.7 °C [Sim] in the cold-season load shed, 1.7 K below its −25 °C survivable AFT and
  11.7 K below the pre-correlation band. Options: survival heater, raise island minimum (low-ε radiator state or more
  bus coupling), operational time limit. Carried to Ch. 8, 10, 12. (Series baseline: S2 owns.)
- Shared mass-accounting finding (series baseline) taught in §1.4.2: 0.77 kg (6.42 %) unmodelled; 7.65 % of body C if Al.

Notes for the editor
- The battery thermostat ON +5 °C meets the GEVS fixed-setpoint cold margin exactly (5.0 K), leaving nothing for sensor
  error; flagged for Chapter 9.
- Unresolved: AFTs for the S-band transceiver, AOCS units and wings remain TBD in X1.

### Chapter 2 (from `analysis/CHANGES_ch02.md`)

### Chapter 2 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/02_orbital_thermal_environment.md` (≈7 900 words);
scripts `ch02_orbit_flux.py` (also the flux module imported by ch03/ch04), `ch02_solar_spectrum.py`,
`ch02_eclipse_models.py`, `ch02_environment_cases.py`; six figures `fig_S2_02_1…6`; `NUMBERS_ch02.md`,
`SOURCES_ch02.md` (adds IAU-2015-B3), `EXTENSIONS_ch02.md` (X4 values).

Reconciliations closed
- Eclipse residual in NUMBERS H1: the SGP4 + finite-disc route gives a light-weighted dark fraction 0.3552–0.3688
  (33.56–34.85 min); O1 NUMBER_LOG 0.351–0.372 comes from `power_budget.py` 30 s sampling (resolution 0.0053), which
  explains the −0.0042 / +0.0032 residuals. The SGP4 orbit's mean height above the 6371 km sphere is 502.2 km
  (configured 513 km is geodetic); D3 owns the explanation.
- TM-2001-211221 high-inclination table transcribed and checked against the page image; X4 now has numbers.

Plan deviations
- Figure 2.2 uses a 5772 K blackbody scaled to 1361 W/m², because NREL E-490 data could not be downloaded (host
  unreachable). Replace with E-490 data when available; the band fractions in the text are from the blackbody.
- PLAN problem 6 (pull a month of CERES OLR) replaced by computable problems (penumbra, SZA correction, band fractions,
  coupling effect); CERES kept in §2.2.4 as a suggested exercise. Ten problems in total.
- KOPP-2011 (unverified) replaced by IAU-2015-B3 for S0 = 1361 W/m².
- Additional scripts beyond the plan: `ch02_orbit_flux.py`, `ch02_solar_spectrum.py`.

Design-review finding (provisional number)
- **S2-DR-03** Simulator hot/cold environment sets (1414/0.35/261, 1322/0.25/218) come from a closed handbook, use
  S0 = 1367 W/m² (1361 elsewhere; perihelion/aphelion should be 1407.6/1316.7), and are single orbit-average values.
  TM 90-min sets change body T by 1.4 K hot / 0.8 K cold; panel and radiator extremes change much more (896 s cold OLR
  148 vs 218 W/m²). Options: keep in sim, use TM sets for design (book's choice); replace in sim; add short-averaging
  pulses. Author's open question 1.

Note: `simulation.yaml` comment says "~1322 W/m2 July, ~1414 January" for 1/r² scaling of 1361; the correct values are
1316.7 and 1407.6 (the simulator's code scales correctly; only the comment is wrong). Not edited (outside the volume).

### Chapter 3 (from `analysis/CHANGES_ch03.md`)

### Chapter 3 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/03_surfaces_coatings.md` (≈6 100 words); scripts
`ch03_face_properties.py`, `ch03_wing_plate.py`; figures `fig_S2_03_1_spectral`, `fig_S2_03_2_alpha_eps`,
`fig_S2_03_3_wing`; `NUMBERS_ch03.md`, `EXTENSIONS_ch03.md` (no new value).

Plan deviations
- WE3.4 (EOL radiator): X3's Δα could not be read from NASA/TP-2005-212792 (PDF not text-extractable), so the chapter
  brackets Δα = 0.02/0.05/0.10 and states the assumption; results 0.24 K (isolated radiator) and 0.17 K (body) per 0.01.
- Worked example order: WE3.3 (wing) placed last, as §3.6, after degradation and measurement, because it uses all of
  them; the figure numbering follows the text.
- Problem 3.5 answer is qualitative with supporting numbers (the plan's "choose a finish" problem).

Unresolved
- Wing plate minimum −45.0 … −47.6 °C vs simulator −52 °C (4.4–7.0 K, 4–6.5 % of the swing); maximum agrees within
  1 K. Candidate causes listed in §3.6 (hinge boundary, eclipse Earth view, case set); to be resolved by the
  independent network run of Chapter 6.
- K: script gives 291.2 W/m² BOL from the eps.yaml loss stack; eps.yaml comments say 292 (and 267.9 EOL = 292 × 0.9175).
- The simulator subtracts delivered power (K) from the panels; terminal power would move 0.29 W per ±X face from panel
  to body (noted, not a finding).

### Chapter 4 (from `analysis/CHANGES_ch04.md`)

### Chapter 4 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/04_view_factors_radiative_exchange.md` (≈5 800 words);
scripts `ch04_viewfactors.py` (closed forms + Monte Carlo ray tracer, standing in for the unbuilt `tools/viewfactor`),
`ch04_internal_exchange.py`, `ch04_wing_body_vf.py`; figures `fig_S2_04_1_plate_sphere`, `fig_S2_04_2_radiosity`,
`fig_S2_04_3_mc_conv`, `fig_S2_04_4_wing_body`; `NUMBERS_ch04.md`, `EXTENSIONS_ch04.md` (interior ε assumptions).

Plan deviations
- Figure order: the radiosity schematic appears before the Monte Carlo convergence plot, so they are Figures 4.2 and
  4.3 respectively (PLAN lists them the other way).
- WE4.3 computes with `ch04_wing_body_vf.py`; `tools/viewfactor` does not exist (TOOLS.md).
- Problem 4.8 added (Earth view factor at 60°).

Design-review findings (provisional numbers)
- **S2-DR-04** The configured internal coupling of the −Z radiator back (0.003 m², "low-e VDA") implies an inner ε ≈ 0.20;
  a VDA back (ε 0.05) gives 0.0008 m². Leak at ΔT 20 K: 0.28 W vs 0.07 W (conduction 0.8 W). Options: set ≈0.001 m², or
  describe the back as ε ≈ 0.2. Small effect on the FPA cooler sink (Ch. 8, 10).
- **S2-DR-05** The simulator omits wing–body radiation. The ±Y faces see their wing with F = 0.33–0.40 (orbit mean
  0.356); net +2.92 W on the +Y panel orbit-averaged (irradiation 4.06 W less 1.14 W hidden Earth load): +2.0 K local,
  ≈ +4.7 K body with both wings. Options: add drive-angle-dependent couplings and Earth blocking to the simulator; carry
  as a known bias (book's choice for Ch. 6–12); correlate in test. Author's open question 7.

Also: the configured ±X/±Y/+Z internal couplings correspond to an interior ε of 0.57–0.71 in the enclosure model and are
accepted as engineering estimates; panel-to-panel exchange (23–49 % of panel-to-core) is absent from the simulator.

### Chapter 5 (from `analysis/CHANGES_ch05.md`)

### CHANGES — Chapter 5, Conduction and contact conductance

#### 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/05_conduction_contact.md` (≈ 6 200 words): sections 5.1–5.7 as PLAN.md, plus §5.1.3 (board spreading,
  added because the OBC decomposition needs it). Worked examples WE5.1–WE5.4 as planned; 7 problems with answers.
- Scripts: `ch05_conductance.py`, `ch05_fin_panel.py` (run; JSON outputs). Numbers: `NUMBERS_ch05.md`. Time constants
  come from `ch06_network.Model.taus` via `ch06_stiffness.py` so Chapters 5 and 6 share one model.
- Figures: `fig_S2_05_1_network_graph`, `fig_S2_05_2_fin`, `fig_S2_05_3_tau` (scripts in `figures/scripts/`, PNG 200 dpi).
- Sources: new key NIST-CRYO (`SOURCES_ch05.md`); SOA-2022-TH Table 7-3 read and used for per-fastener conductance,
  closing the SOURCES.md gap on joint conductance.
- Extension: X6 basis refined (`EXTENSIONS_ch05.md`); no configured value changed.
- Plan deviations: script names follow the brief's `chNN_` form (plan had `05_conductance.py`); WE5.3 adds a PCB-only
  contrast and a lumped spreading conductance; X6's "six joints at 0.25 W/K" reading replaced by twelve fasteners in series
  with panel spreading.
- Findings (not numbered as design-review findings; conditions passed to the mechanical design): the ±X panel's 1.5 W/K
  needs stiff-surface joints (else ≈ 1.0 W/K); the OBC's 0.6 W/K needs a stack of ≈ 5 boards (or ≈ 3 four-plane boards)
  each with its own path. Both listed for Chapter 11's Monte Carlo and Chapter 14's correlation.

### Chapter 6 (from `analysis/CHANGES_ch06.md`)

### CHANGES — Chapter 6, Thermal mathematical models

#### 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/06_thermal_models.md` (≈ 6 200 words): sections 6.1–6.8 as PLAN.md; WE6.1 (from NUMBERS H4), WE6.2,
  WE6.3; 7 problems with answers.
- Scripts: `ch06_network.py` (the book's reference network solver: tcs.yaml loader, orbit fluxes, Newton steady state,
  backward-Euler transient with thermostats, Radau check, drive of the simulator's own solver), `ch06_stiffness.py`,
  `ch06_slab_benchmark.py`, `ch06_problems.py`. Numbers: `NUMBERS_ch06.md`.
- Figures: `fig_S2_06_1_node`, `fig_S2_06_2_stability`, `fig_S2_06_3_slab`, `fig_S2_06_4_vs_sim`.
- Results: book solver vs simulator solver with identical inputs within 0.26 K on every node (target 0.5 K met); vs the
  engine's `network_summary.json` within ≈ 1 K (body) with independently built loads; residuals attributed (AOCS load,
  battery self-heating absent from the book's loads, shadow/wing geometry).
- Plan deviations: `tools/thermnet` does not exist, so WE6.3 uses `analysis/ch06_network.py` written to the TOOLS.md spec
  (stated in §6.6); script name `ch06_network.py` replaces the plan's `06_network_vs_sim.py`. The comparison uses the
  simulator's `thermal_network.py` module directly (imported by file path, read only) rather than re-running the engine.
- Load assumption: the transmitter at 5 W in the nominal and hot engine cases, inferred from the engine's P_int and the ttc
  node's rise (labelled in NUMBERS_ch06 N3).
- Problem 6.7's run times are machine dependent; the text gives the step counts and accuracies (deterministic) and the
  timing only as a qualitative ratio.
- No design-review finding.

### Chapter 7 (from `analysis/CHANGES_ch07.md`)

### CHANGES — Chapter 7, Insulation: MLI and low-emittance finishes

#### 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/07_insulation_mli.md` (≈ 5 300 words): sections 7.1–7.7 as PLAN.md plus §7.2.1 (representing a blanket
  in a network). WE7.1–WE7.3; 6 problems with answers.
- Script `ch07_mli.py`; numbers `NUMBERS_ch07.md`. Figures `fig_S2_07_1_blanket`, `fig_S2_07_2_eps_eff`,
  `fig_S2_07_3_battery_duty`.
- Sources: CR-134477 Eq. (4-14) and TP-1999-209263 read in full (`SOURCES_ch07.md`).
- **Design-review finding S2-DR-51 (provisional nn; to be renumbered by the volume's last agent): battery radiative coupling
  missing from `tcs.yaml`.** With the BPX's own radiation (εA ≈ 0.0245 m², ε 0.80 assumed) the cold-season load-shed heater
  duty rises from 53.6 % to 68.9 % against the GEVS 70 % worst-cold limit. Options in §7.5.2: add the coupling; low-ε
  finish on the battery (recommended, with the coupling added to the model); blanket (52.6 %); more heater power.
  Proposed extension X8 in `EXTENSIONS_ch07.md`. Configuration not changed.
- Interface item (already in PLAN.md): D1 §9.4.7 ε* 0.002 vs ideal 7.25e-4; noted that 0.002 is close to the correlated
  value at ≈ 30 layers/cm.
- Plan deviation: Problem 4 (vent area on ascent) replaced by a penetration problem, because no open source read in this
  pass gives vent-sizing data beyond TP-1999-209263's 48 h requirement; a vent problem can return when a source is found.
- The book's configured battery duty (53.6 %) differs from the simulator's 49.0 %: same origin as the Chapter 6 residuals
  (array extraction under the tumbling model); stated in the text.

### Chapter 8 (from `analysis/CHANGES_ch08.md`)

### CHANGES — Chapter 8, Radiators and heat transport

#### 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/08_radiators_heat_transport.md` (≈ 6 000 words): sections 8.1–8.7 as PLAN.md. WE8.1 (with an added
  heat-pipe example WE8.1a), WE8.2, WE8.3; 7 problems with answers.
- Script `ch08_imager_radiator.py`; numbers `NUMBERS_ch08.md`. Figures `fig_S2_08_1_radiator`, `fig_S2_08_2_hp_limits`,
  `fig_S2_08_3_island`.
- Island model reproduces the simulator's imager and −Z panel within 0.15 K in three cases; lift law reproduces the three
  values quoted in tcs.yaml.
- **Design-review finding S2-DR-52 (provisional): imager below its −25 °C survival limit in the cold-season load shed**
  (simulator mean −26.7 °C, min −30.8 °C; book network −29.0 °C). This is the S2-owned finding named in the series baseline.
  Options: 1.89 W survival heater (holds −15 °C); keep the imager in standby during load shed (2.4 W, −11.4 °C;
  recommended); couple to frame (0.64 W/K); variable-ε radiator (Ch. 10); waiver. Configuration not changed.
- **Design-review finding S2-DR-53 (provisional): FPA cooler heat not routed in the thermal network.** The FPA node exchanges
  only C dT/dt with the imager, while the lift law assumes 26.2 W pumped through UA 0.833 W/K. Routed physically the imager
  would sit at −10.0 °C (26 K colder); with a physical parasitic (0.05 W/K, assumed) at +9.3 °C. Options: keep as a
  documented teaching abstraction (recommended now); route with configured UA; physical cold-finger model (P1 to own).
- Assumptions: ammonia properties at 20 °C rounded and unsourced (labelled in text and NUMBERS; a property source is a
  SOURCES gap); X3 EOL Δα still the +0.05 placeholder, used only as a labelled sensitivity (Problem 8.4).
- Open: ECSS-E-ST-31-02C Rev.1 (2015) page not checked; text cites the listed edition and says Rev.1 replaces it.

- Note for the renumbering agent: S2-DR-52 is the same finding as Chapter 1's provisional S2-DR-02 and Chapter 11's
  S2-DR-94 (imager survival); merge them under one number. Chapter 8 holds the sizing of the options.

### Chapter 9 (from `analysis/CHANGES_ch09.md`)

### S2 Chapter 9 — change log

#### 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/09_heaters_thermostats.md` (about 7 100 words): sizing, authority and time constant, thermostats
  and hysteresis, duty and eclipse energy, software/mechanical control, FDIR and load shed, heater hardware,
  EOSAT-1's three heaters; WE9.1–WE9.4 plus FDIR duty-limit, stuck-on and open-circuit examples; 8 problems.
- New scripts: `analysis/ch09_harness.py` (shared network harness for ch09–ch12; simulator parser and flux routine,
  independent integrator) and `analysis/ch09_heater_duty.py`. Numbers in `analysis/NUMBERS_ch09.md`.
- Figures: `fig_S2_09_1_thermostat`, `fig_S2_09_2_sizing`, `fig_S2_09_3_catbed` (scripts in `figures/scripts/`).
- `tools/thermnet` does not exist yet (TOOLS.md, tools/TOOL_MAP.md "plan only"); the harness stands in and the text says so.
- Plan deviations: script names follow the brief (`chNN_<topic>.py`) instead of PLAN.md's `09_heater_duty.py`;
  extra worked examples (FDIR duty limits, stuck-on/open-circuit) added to §9.3–9.5.

##### Design-review findings (provisional numbers; last agent renumbers)

- **S2-DR-91 — FDIR heater duty limits starve the battery heater.** `fdir/fault_propagation.yaml` load-shed stage 1
  (50 %), undervoltage cascade (30 %), stage 2 (0 %) and stage 3 (10 %) apply to all three heaters including the
  battery. In the cold-season load shed (β −20.8°) the battery minimum becomes +2.5 / −3.6 / −15.4 / −11.1 °C
  against the 0 °C charge limit. Stage 3 re-enables 10 % after stage 2 set 0 %. Options: exempt the battery heater
  (recommended); lower the battery band in load shed (e.g. +2/+5 °C); inhibit charging below 0 °C (moves the problem
  to S3). Owner: S2 with S3, S7, O1.
- **S2-DR-92 — BPX integrated 6 W heaters vs configured 8 W (PLAN.md Q2).** With 6 W the conservative worst-cold duty
  is 70.0 %, exactly the GEVS limit, with no reserve for the 24 V derating (0.69 of rating). Options: confirm the 8 W
  heater; reduce the battery mount leak; accept the energy-conserving convention after correlation.
- **S2-DR-99 (minor) — simulator duty limit switches off a stuck-on heater.** In `tcs_basic.tick` the duty-limit rule
  is applied after the stuck-on state, so a 0 % limit stops a "stuck" heater; real hardware would need line 5 opened.
  Teaching risk only.
- Minor documentation note (not numbered): `manual/03_tcs.md` §3.1 says the battery heater is "the only active thermal
  control element", contradicting §3.1's own note on the OBC and catalyst-bed heaters.

### Chapter 10 (from `analysis/CHANGES_ch10.md`)

### S2 Chapter 10 — change log

#### 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/10_variable_storage_devices.md` (about 5 500 words): PCM energy balance and melt fraction,
  enhancers and cycling, louvres and variable-emittance radiators with the emittance-ratio equation, thermal switches,
  cooler COP/Carnot/TEC limit and the lift quadratic, the cooler's bus cost, and the imager device trade;
  WE10.1–WE10.3, survival-heater sizing, weighted trade with weight sensitivity; 6 problems.
- New scripts: `analysis/ch10_cooler.py`, `analysis/ch10_pcm.py`, `analysis/ch10_vardevice.py`; numbers in
  `analysis/NUMBERS_ch10.md`. Figures `fig_S2_10_1_cooler`, `fig_S2_10_2_pcm`, `fig_S2_10_3_trade`.
- Source use: SSC21-P2-06 re-fetched (one WebFetch of the open PDF) to read the PCM melt temperatures and latent heats;
  no new reference added (see `SOURCES_ch10.md`).
- Plan deviations: WE10.2 uses octadecane/eicosane published latent heats quoted by SSC21-P2-06 and concludes no PCM
  is needed; WE10.3 is a parametric emittance study (device-specific ε values were not taken from SSC19-Carvey,
  whose page was not re-read; only its ~25 °C switching temperature is used).
- Findings: the imager survival trade feeds S2-DR-94 (Ch 11). Design guidance (not a baseline problem): a passive
  variable-emittance radiator switching near 25 °C would be closed in nominal operations and cost the FPA cooler its
  setpoint (floor −11.3 °C at ε_white 0.5).

### Chapter 11 (from `analysis/CHANGES_ch11.md`)

### S2 Chapter 11 — change log

#### 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/11_worst_cases_margins.md` (about 5 900 words): case construction (environment, season/β,
  attitude, dissipation, array convention, BOL/EOL), uncertainty sources, tornado / deterministic stack / Monte Carlo
  with binomial percentile CIs, ECSS chain and GEVS margins, EOSAT-1 margin table and findings; WE11.1–WE11.3; 8 problems.
- New scripts: `analysis/ch11_cases.py`, `analysis/ch11_margins.py`, `analysis/ch11_monte_carlo.py` (2000 runs per case,
  seed 20261201, 379 s). Numbers in `analysis/NUMBERS_ch11.md`. Figures `fig_S2_11_1_cases` … `fig_S2_11_4_mc`.
- X3 EOL Δα is still the provisional +0.05; the chapter applies it and reports its effect separately (+0.9 K imager,
  +0.8 K OBC) so the final value can be substituted. X1 has no verified ratings for TT&C, AOCS units or wings, so
  they are predicted (Table 11.1) but not margined.
- Plan deviations: Monte Carlo uses 120 orbit steps (resolution error 0.2–0.3 K, recorded); dissipation per case
  from line loads with the measured residual on the structure, not yet the bottom-up EPS budget.

##### Design-review findings (provisional numbers)

- **S2-DR-94 — imager survival in cold safe mode and load shed** (series-baseline item "imager survival in the cold
  load-shed case (S2)"; PLAN.md Q4). Unpowered TriScape100 minimum −28.3 to −30.7 °C vs −25 °C survivable; margin
  −13.3 to −15.7 K with U = 10 K, −3.3 to −5.7 K without. Options: 1.5 W payload survival heater on a line kept
  powered in load shed (min −18.8 °C); operational time limit with payload line off in the cold season; both.
- **S2-DR-95 — imager hot margin and FPA in continuous hot-case imaging.** Imager +40.6 °C max (margin −0.6 K EOL,
  +0.4 K BOL); FPA achievable +6.7 °C vs −15 °C setpoint. Options: hot-season imaging constraint and setpoint
  (Ch 12 §12.7: setpoint −8 °C, continuous imaging ≤ ~66 min); larger radiator (not available on the −Z face);
  accept warm detector in long hot-season acquisitions.
- S2-DR-91 (Ch 9) carried into the margin table (battery −15.4 °C with heater lines shed).
- Model issue for CDR (not numbered): the 10 K pre-correlation allowance does not cover the 8 K safe-mode
  attitude-law difference between the harness and the engine; resolve the COARSE_SUN roll and rerun SAFE-C.

### Chapter 12 (from `analysis/CHANGES_ch12.md`)

### S2 Chapter 12 — change log

#### 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/12_obc_thermal_case.md` (about 6 200 words): the OBC study as a design story — zone model and hand
  checks, single-node mode balance, the network and an independent check of it, re-based limits, survival heater,
  cold soak and heater authority, operations consequences, lessons for simulator fidelity; WE12.1–WE12.4; 7 problems.
- New scripts: `analysis/ch12_obc_zone.py`, `analysis/ch12_obc_modes.py`, `analysis/ch12_obc_soak.py`; numbers in
  `analysis/NUMBERS_ch12.md`. Figures `fig_S2_12_1_obc_models`, `fig_S2_12_2_k_per_w`, `fig_S2_12_3_soak`.
- Fig 12.1 uses this volume's harness traces (independent reproduction) instead of the study's `summary.json`
  traces; the zone-model trace is recomputed from its equation.
- Soak sequence uses whole orbits (3 off = 4.7 h, 4 on = 6.3 h) vs the study's 4 h / 6 h; stated in the text.
- The zone-model orbit swing is 1.64 K by closed form and integration; the study's 1.8 K was an estimate.

##### Design-review findings (provisional numbers)

- **S2-DR-93 — the simulator discards the array's surplus electrical power.** `tcs_basic` subtracts each face's full
  MPP output (published by `eps_basic`) from its absorbed heat regardless of load; orbit-average surplus leaving the
  model: 27.1 W nominal, 40.0 W safe, 12.9 W shed, 11.0 W hot. An energy-conserving convention makes the structure
  4.1–5.8 K warmer (cold/nominal cases) and 1.6 K (hot). The engine's energy check closes because it counts absorbed
  heat after the subtraction. Options: curtail array output in EPS and leave the remainder as panel heat (physical
  fix); document as a deliberate cold bias; use sim convention for cold and energy-conserving for hot cases (as Ch 11)
  until TB correlation. Owner S2 with S3; relevant to PLAN.md Q7.
- **S2-DR-96 — OBC red-high limit above the iOBC rating** (series-baseline item; PLAN.md Q3). Red +70 / yellow +60 °C
  vs +65 °C AFT; worst design temperature +50.2 °C (pred +40.2 + 10 K). Recommended red +60 / yellow +55 °C
  (affects `mcs/limits.yaml` 0x0406, S12 0x0406, `tcs.yaml event_thresholds.obc`, manual 03/08, EN/FR cards); or
  name a part rated ≥ +75 °C and re-base the envelope.
- Open item (not numbered): harness vs engine safe-mode difference of 8 K (structure/OBC warmer, imager colder in the
  harness) attributed to the COARSE_SUN roll; to be resolved from `aocs_basic` before SAFE-C is used at CDR.

### Chapter 13 (from `analysis/CHANGES_ch13.md`)

### CHANGES — Chapter 13 (and appendices, front and back matter, by the same agent)

#### 2026-12-01 — Draft pass 1

- Wrote `chapters/13_thermal_testing.md` (about 7 500 words): TB vs TVAC, ECSS-E-ST-10-03C and GEVS §2.6 / App. B
  parameters (Table 13.2, read from GEVS on 2026-12-01), chamber environment simulation with per-face equivalent
  sinks, flight-vs-chamber error, instrumentation, stabilisation (WE13.1), campaign duration (WE13.2), unit test
  levels and system plateaus (WE13.3), EOSAT-1 campaign; 9 problems with answers; figures 13.1–13.3.
- Scripts: `ch13_netlib.py` (independent network model, shared by Ch. 13–15 and App. B), `ch13_test_levels.py`,
  `ch13_stabilisation.py`, `ch13_chamber.py`, `ch13_problems.py`; figure scripts `fig_S2_13_1_profiles.py`,
  `fig_S2_13_2_chamber.py`, `fig_S2_13_3_stability.py`. Numbers in `NUMBERS_ch13.md`.
- Plan deviations: script names follow the drafting instruction (`ch13_*.py`) rather than PLAN.md's `13_*.py`; an
  extra script `ch13_chamber.py` (equivalent sinks and the flight-vs-chamber comparison). The tool `tools/thermnet`
  does not exist; all numbers come from `ch13_netlib.py`, checked against the simulator's measured cases.
- Assumptions: LN2 shroud 100 K; plate conductance 1.0 W/K; 10 K overdrive; 2 h functional test per plateau;
  pump-down 8 h, bakeout 24 h, return 6 h; hot-case AOCS line 8.6 W and battery heat 0.7 W (to match the simulator's
  41.6 W).

#### Design-review findings raised (provisional IDs)

- **S2-DR-13** (provisional) — X1 AFTs equal the datasheet ratings, so GEVS protoflight levels lie 10 K outside the
  ratings (Table 13.6). Options: re-base X1 inside the ratings; obtain supplier qualification data; test inside the
  ratings and record the reduced margin as a deviation. Analysis: `ch13_test_levels.py`.
- Supporting evidence for the baseline imager-survival finding (owned in Ch. 8): the imager limits the system cold
  plateau to −12.8 °C on the structure, 5.8 K warmer than the structure's cold-season minimum.

#### 2026-12-01 — Last-agent pass: front and back matter, appendices, findings register

- Waited for the other chapter files (all of 01–12 present by 16:07); read their CHANGES and the parts of Chapters 1,
  2, 5, 6, 8, 11 and 12 my chapters depend on, and aligned:
  - environment: Chapters 13–15 use the simulator's hot/cold sets for comparability with [Sim], stated in the text;
    Chapter 2's TM 90-min hot set added to WE15.2 (`ch15_fpa_duty.py`; hold 10.0 %, ready 26.9 %);
  - seasons: WE15.4 corrected to read NUMBER_LOG days 345/95 as days from the TLE epoch (31 July 2027, 23 November
    2026), matching Chapter 2; seasonal result changed (−Y +0.71 K, others −1.0…−2.2 K) and text, problem 15.5,
    NUMBERS_ch15 updated;
  - conductivity: App. B fin check uses Chapter 5's NIST value 154.4 W/m·K;
  - solver: Chapters 13–15 state that `ch13_netlib.py` is a second implementation beside Chapter 6's reference solver,
    with its load convention (AOCS 12 W; hot case 8.6 W).
- Wrote `00_front_matter.md`, `91_appendix_a_constants.md`, `92_appendix_b_derivations.md` (checks in
  `appB_checks.py`), `93_appendix_c_tools.md`, `94_appendix_d_eosat1_model.md` (tables from `appD_model_tables.py`),
  `95_appendix_e_glossary.md`, `96_appendix_f_design_review_register.md`, `99_back_matter.md` (modelled on O1's).
- Renumbered all findings into Appendix F (final IDs S2-DR-01 … S2-DR-18). Map from provisional IDs:
  01/96/15a → 01 (OBC red-high); 02/52/94 → 02 (imager survival); 03 → 03 (environment sets); 04 → 04 (−Z back
  coupling); 05 → 05 (wing–body radiation); 51 → 06 (battery radiative coupling); 53 → 07 (FPA heat routing);
  91 → 08 (FDIR duty limits on battery heater); 92 → 09 (6 W vs 8 W); 99 → 10 (sim duty limit stops stuck heater);
  95 → 11 (imager hot margin, continuous hot imaging); 93 → 12 (array surplus discarded); 13 → 13 (AFT = ratings);
  15b → 14 (limits inconsistent); 15c → 15 (rate monitor); 15d → 16 (heater-power limit); 15e → 17 (imaging duty);
  15f → 18 (stuck battery heater protection).
  Chapters 13–15 and the appendices use the final IDs. **Chapters 1–12 still carry their provisional IDs** (this agent
  may not edit them): the editor should apply the map above to Chapters 1, 2, 4, 7, 8, 9, 10, 11, 12.
- Plan deviation: an Appendix F (findings register) was added to the five appendices of PLAN.md, as the drafting
  instruction requires; PLAN.md itself not edited (outside the files assigned).

### Chapter 14 (from `analysis/CHANGES_ch14.md`)

### CHANGES — Chapter 14

#### 2026-12-01 — Draft pass 1

- Wrote `chapters/14_correlation.md` (about 5 050 words): meaning and limits of correlation, GEVS §2.6.4.5 criteria,
  sensitivity-guided parameter choice, weighted least squares and identifiability, designed separating case,
  transient correlation, test-to-flight model, in-orbit correlation and trending; WE14.1 synthetic balance
  correlation, WE14.2 flight-prediction uncertainty, WE14.3 in-orbit fit; 7 problems; figures 14.1–14.3.
- Scripts: `ch14_simarticle.py` (simulator network loaded read-only as the test article), `ch14_correlation.py`,
  `ch14_inflight.py`, `ch14_problems.py`; figure scripts `fig_S2_14_1_scatter.py`, `fig_S2_14_2_sensitivity.py`,
  `fig_S2_14_3_inflight.py`. Numbers in `NUMBERS_ch14.md`.
- Plan deviation: the plan's "simulator as test article" is realised with the simulator's network module and the
  book's own flux and dissipation inputs, not the full engine (`thermal_network_runs.py`); this keeps the test
  deterministic and makes the code-to-code check exact. WE14.2 of the plan became WE14.3; a new WE14.2 propagates the
  fitted covariance to flight predictions.
- No design-review findings. Observation for the editor: the internal (εA)_eff couplings cannot be identified from
  three steady balance cases (factor-of-two uncertainty) but do not affect flight predictions; recommend a designed
  fourth case with a heater on the −Z face in X7.

### Chapter 15 (from `analysis/CHANGES_ch15.md`)

### CHANGES — Chapter 15

#### 2026-12-01 — Draft pass 1

- Wrote `chapters/15_operations.md` (about 5 600 words): limit derivation rule, limits audit (WE15.1), rate and
  heater-power monitoring, imaging duty vs FPA readiness (WE15.2), preheat, safe mode and load shed rules,
  decontamination, heater FDIR, stuck-heater timeline (WE15.3), anomaly signatures behind CTG-004/EMG-006, seasonal
  trend and coating-degradation signature (WE15.4), hand-over package; 7 problems; figures 15.1–15.3.
- Scripts: `ch15_limits_audit.py`, `ch15_fpa_duty.py`, `ch15_stuck_heater.py`, `ch15_trends.py`, `ch15_problems.py`;
  figure scripts `fig_S2_15_1_limits.py`, `fig_S2_15_2_fpa_duty.py`, `fig_S2_15_3_stuck_heater.py`.
- Plan deviation: extra figure 15.3 and extra scripts (stuck heater, trends) for plan problems 2 and 5.

#### Design-review findings raised (provisional IDs)

- **S2-DR-15a** — OBC MCS red-high +70 °C exceeds the iOBC +65 °C rating (series baseline finding owned by S2).
  Proposed red −20/+60, yellow −10…−15/+55.
- **S2-DR-15b** — Thermal limits written inconsistently across `mcs/limits.yaml`, S12 definitions, TCS event
  thresholds and the CTG-004 card (OBC +55 vs +60; battery +42/+45/+50; FPA −45/−15 vs −22/+14; TCS battery alarm
  −10/+50 outside red). Proposed: one derived source, as `fpa_envelope`.
- **S2-DR-15c** — Runaway rate threshold 2.0 °C/min exceeds the stuck-heater rate bound of battery (0.89) and OBC
  (0.76 K/min) and is exceeded by every catbed preheat (14.4 K/min).
- **S2-DR-15d** — Ground limit on total heater power 0x0411 (red 14 W) is below a routine preheat with the battery
  heater on (20 W); onboard S12 limit 24.5 W.
- **S2-DR-15e** — Thermally sustainable imaging duty (hot: 2.8 % at setpoint, 18.3 % ready; nominal 15.5 %/33.3 %)
  is far below the power-sustainable 77.9–83.7 %; planner needs a seasonal thermal imaging budget.
- **S2-DR-15f** — A stuck-on battery heater in the hot case passes red in 34 min and +50 °C in 86 min; no onboard
  action removes heater power (FDIR only commands the heater off, then TX off at 45 °C and payload off at 50 °C).
  Options: onboard line-5 shed; series mechanical thermostat; both.

- Final IDs (Appendix F): 15a → S2-DR-01 (merged with Ch 1 and Ch 12), 15b → S2-DR-14, 15c → S2-DR-15, 15d → S2-DR-16,
  15e → S2-DR-17, 15f → S2-DR-18. WE15.2 extended with Chapter 2's TM 90-min hot set; WE15.4 dates corrected (see
  CHANGES_ch13.md last-agent pass).


## 2026-12-04 — Iodine propulsion baseline (second pass: network and heater scripts)

- `analysis/ch06_network.py` rerun on the iodine `tcs.yaml` network (module 600 J/K on 0.4 + 1.0 W/K; reservoir 200 J/K on 0.057 W/K; 20 W heater at 85/95 °C). Table 6.1 book columns updated and a reservoir row added; the propulsion module's nominal range widens from 6.5–12.5 to −0.2 to +21.2 °C; other table nodes moved ≤ 0.3 K (the −X panel up to 1.2 K at its maximum). Battery heater duty 9.0 % (was 9.2 %); energy closure 1.4 × 10⁻⁹ J. The engine columns are the November run on the former network and are marked to rerun. Figure 6.4 rerun.
- `analysis/ch09_heater_duty.py`: WE9.4 recast as the iodine reservoir warm-up (τ 3509 s, authority 350.9 K, 15 → 80 °C in 719 s closed form and 729 s two-node, simulator 800 s; 4.6 W, 22.8 % hold at 90 °C); Table 9.1 and 9.5 rows; §9.5.1 heater list; problem 8 (1040 s from −10 °C; 27.7 W for 12 min). Figure 9.3 redrawn (file name kept). Small shifts in WE9.1–9.3 numbers (≤ 0.1 K, duties ≤ 2 points) from the changed network are not yet carried into the prose.
- `analysis/ch15_stuck_heater.py` rerun: Table 15.x stuck-heater rows and answer 15.2 updated (shifts ≤ 0.6 min, ≤ 0.4 K). `ch15_limits_audit.py` rerun: reservoir 6.0 K/min; installed heater power 32 W; warm-up with the battery heater 28 W, above the onboard S12 limit of 24.5 W: **S2-DR-16 re-scoped** (Appendix F). §15.2 warm-up paragraph (806 s, 4.5 Wh from +8 °C; 17.7 min, 5.9 Wh from −11.7 °C), answers 15.3 and 15.6.
- Catalyst-bed passages replaced in Chapters 1, 2 (Table 2.x node time constants), 5 (problem and answer 6), 14 (thermocouple list) and Appendix A.
- Not rerun in this pass: the other network-based scripts of Chapters 10–14, whose printed values may move by tenths of a kelvin with the new propulsion nodes; the engine comparison of Table 6.1. Draft PDF rebuilt 2026-12-04.

## 2026-12-04 — Iodine propulsion baseline (third pass: Chapters 9–14 scripts)

- WE9.1–9.3 prose carried onto the rerun of `analysis/ch09_heater_duty.py`: WE9.1 inputs name the iodine reservoir (20 W, 200 J/K, 0.057 W/K), OBC-heater structure rise 4.3 K, reservoir interpretation; Figure 9.2 caption (battery sink −11.6 °C; 4.97 W and 7.10 W; OBC 0.75 W); hysteresis rates 0.70 / 0.77 K/min (§9.2.1, problem 2); Table 9.2 (simulator 52.0 / 52.3 / 52.6 %, energy-conserving 35.8 / 40.9 / 35.9 %); Figure 9.1 caption ranges; sanity checks (hand estimate 5.75 W at +7.6 °C) and check (3) rewritten, since on the simulator convention β −31.2° now gives 52.6 % against 52.3 % at β −20.8° (within 0.6 points) while the energy-conserving convention still puts the cold case at β −20.8°; verdict 52.6 %, 6.96 Wh per orbit, 3.08 Wh (3.1 %) in eclipse; Table 9.3 (52.3 / 40.9 %, 70.2 / 53.6 %) and its check; §9.3.3 duty-limit table; §9.5.3 stuck-on times (40 °C after 127 min nominal, 29 and 43 min hot; peaks +43.7 and +58.5 °C); §9.5.4 open circuit −14.6 °C; Table 9.5; problems 3 and 4. Chapter 11 answer 1 rewritten for the two conventions.
- Rerun one at a time on the iodine network (they were "not rerun" in the second pass): `ch10_cooler`, `ch10_pcm`, `ch10_vardevice`, `ch11_cases`, `ch11_margins`, `ch11_monte_carlo` (99 s), `ch12_obc_modes`, `ch12_obc_soak`, `ch12_obc_zone`, `ch13_chamber`, `ch13_problems`, `ch13_stabilisation`, `ch13_test_levels`, `ch14_correlation`, `ch14_inflight`, `ch14_problems`, `ch14_simarticle`; all exit 0 and their JSON is committed. Figures 9.1, 9.2 and the Chapter 10–14 figures were redrawn from the new JSON.
- **Not yet carried into the Chapter 10–14 prose and tables** (the printed values are the pre-iodine run). The propulsion rows move most: Table 11.1 hot-operational prop node 24.5 / 27.3 / 31.0 → 16.7 / 25.8 / 40.0 °C, cold-operational 3.6 / 6.2 / 9.6 → −2.9 / 5.4 / 19.0 °C, survival-off −14.3 / −12.7 / −10.8 → −18.9 / −13.0 / −7.6 °C (the 600 J/K body and its 1.0 W/K link to the −X panel swing more than the former 1830 J/K module). Elsewhere: OBC hot maximum 40.2 → 40.0 °C (design maximum 50.2 → 50.0 °C, Monte Carlo 95th percentile 42.8 → 42.6 °C); Chapter 13 chamber heat capacity 10 940 → 9 859 J/K, single-node τ 7060 → 6370 s, numerical stabilisation 7.95 → 7.26 h, tailored four-cycle campaign 137 → 131.3 h (5.71 → 5.47 days), twelve cycles 261.7 → 248.8 h, largest chamber-minus-flight unit error 1.53 → 3.11 K (now the thruster nodes); Chapter 14 condition number 1236 → 1220, nodes over 5 K before correlation 19 → 20. Most other unit temperatures move by 0.1–0.3 K. The JSON files are the reference until the prose pass is made.
- Draft PDF rebuilt 2026-12-04.

## 2026-12-04 — Iodine propulsion baseline (fourth pass: Chapters 10–14 prose and tables)

- **Run order corrected.** The third pass ran the Chapter 11 and 13 scripts alphabetically. `ch11_margins.py` read the Monte Carlo before `ch11_monte_carlo.py` had rerun (its text checks only), and `ch13_chamber.py` and `ch13_problems.py` read the pre-iodine `ch13_stabilisation.json`. The three were rerun in the order their number logs give (each under a second). The third pass's "largest chamber-minus-flight unit error 1.53 → 3.11 K (now the thruster nodes)" was that artefact: the corrected value is 1.50 K (propulsion module), 1.71 K on the panels. Its "tailored four-cycle campaign 137 → 131.3 h" and the other `ch13_stabilisation.json` values stand.
- **Chapter 10.** Imager island imaging equilibrium +38.3 °C (was +38.4), PCM heat-flow check 0.24 W, melt fraction after 12 h 79 % (was 82 %); Table 10.1 nominal imager mean at ε 0.70 +15.5 °C, hot imager mean at ε 0.15 +72.6 °C; survival heater for −25 °C 0.69 W. Conclusions unchanged.
- **Chapter 11.** Table 11.1 rebuilt from `ch11_cases.json`: propulsion module +16.7 / +25.8 / +40.0 °C hot, −2.9 / +5.4 / +19.0 °C cold operational, −5.7 / +1.1 / +6.6 SAFE-C, −15.2 / −9.3 / −3.8 SURV-ON, −18.9 / −13.0 / −7.6 SURV-OFF; other nodes by 0.1–0.4 K; SURV-ON battery duty 53 %. New paragraph after the table explains the swing (600 J/K body on its 1.0 W/K doubler follows the −X panel; 23.3 K hot swing against 6.5 K for the former module). Table 11.3 from the rerun Monte Carlo (OBC max nominal +39.7, P95 +42.6, stack +48.2 °C; battery duty stack 76 %, 14 points over P95) and the sensitivity text (means within 0.13 K, RSS 2.06 / 2.46 K, stack 8.6 / 9.1 K beyond nominal, duty tornado at most 9 points). Table 11.4: imager hot margin −0.5 K (BOL +0.5 K), OBC +15.0 K hot, SURV-OFF battery −5.3 K, SURV-OFF OBC +2.8 K, SAFE-C battery shown at +4.9 °C (0.1 K below the ON point between samples, now said in sanity check 1). ECSS chain OBC −12.2 … +40.0 °C predicted, design to +50.0 °C; battery design maximum +35.1 °C. Problems 3, 4, 6, 7 and 8 answers updated; problem 3's former "0.95 K" EOL shift did not match the case maxima and is now 1.03 K; problem 8 asks for six lines.
- **Chapter 11, conclusion that moved.** The iodine unit has a published operating range (−40 to +50 °C, satsearch listing) that `ch11_margins.py` does not carry, so §11.4.1 now margins it by hand from Table 11.1: design range −28.9 to +50.0 °C, cold margin +11.1 K, hot margin +0.0 K (+0.02 K) in HOT-OP before any firing; acceptance and qualification maxima +55.0 / +60.0 °C lie outside the range. With the former module the same case peaked at +31.0 °C. The design range stops at the limit; the simulator's 20-minute arc (50.6 °C) goes past it. Recorded as a re-scope of **S2-DR-19** in §11.4.2, the summary and Appendix F (finding text, analysis column, new option (d): a network hot case with a 20-minute arc before CDR). Appendix F's S2-DR-11 row now gives +40.5 °C and −0.5 K, and S2-DR-19 attributes the range to the satsearch listing (the brochure gives none).
- **Chapter 12.** Network slopes 0.86 (0.95 / 0.78) K/W structure, 1.05 K/W OBC; Table 12.3 harness +15.3; −13.9 / −19.9; −8.3 / −11.6 (duty 53 %); +14.7 °C, zone move 1.46×, sanity check now "within 0.4 K"; soak scan duties 15 / 50 %, minima −11.6 and −16.5 °C; S2-DR-01 passage +40.0 / +50.0 / +42.6 °C and a 10.0 K gap to the proposed red limit (problem 5); safe-mode attitude +10.7 / −6.6 °C (problem 3); problem 4 +15.3 → +11.3, +9.6 → +5.8, +37.5 → +30.4 °C; SURV-OFF OBC −12.2 °C, battery −15.3 °C. Table 12.2 did not move.
- **Chapter 13.** Table 13.4 from the corrected `ch13_chamber.json`, with a propulsion-module row (+15.0 … +36.8 °C in flight, +25.0 °C in the chamber) and a paragraph on why its orbital maximum needs transient correlation; chamber offset 1.1–1.7 K. WE13.1: C 9859 J/K, 302.3 K, G_rad 1.548 W/K, τ 6370 s (1.77 h), t* 5.91 h; eigenmodes 7909, 5386, 3605, 2143 s with the reasoning rewritten (the 3605 s mode is the iodine reservoir; the 600 J/K body follows the structure; the former 1830 J/K module had made τ₁ 9014 s); t*(τ₁) 6.87 h, numerical 7.26 h, about 11.3 h per balance case. WE13.2 and Table 13.5: 131.3 / 248.8 / 280.8 / 697.2 h, transitions 1.76 / 2.30 h, dwells 4.94 / 5.68 h, plateau τ 0.97 / 1.38 h, 5.5 days; Figure 13.1 caption 137.3 h; §13.7.3 and summary "about five and a half days". §13.6 and campaign item 2: the bake-out ceiling now includes the iodine unit's +50 °C operating maximum and sublimation, with V1-DR-19's recommendation (bake the bus without the thruster). Problems 13.2, 13.4, 13.5, 13.9 answers updated.
- **Chapter 14.** WE14.1 duties 9.99 / 45.54 %, code check 2.8 × 10⁻¹² K, before +4.89 / 1.82 / 9.86 K, 20 of 42 above 5 K, after −0.0006 K; Table 14.1 refitted values; sanity check now says eleven of twelve within 2σ (the AOCS mount is 2.4σ away, as it already was in the pre-iodine run, where the text said all twelve); emittance recovered to 0.07 % (σ 0.10 %), internal radiation 10 %, factor 2.05; condition 1220; Table 14.2 (the OBC pair leaves the top six, ±X/±Y enters at +0.871); four-case fit 0.262 → 0.167 and 0.718 → 0.590, condition 1098; WE14.2 errors −0.05 / −0.12 / −0.17 and +4.31 / +5.25 / +7.57 K. WE14.3: before +0.19 / 1.55 / 5.26 K, −Y RMS 1.94 K, 29 evaluations, fitted 1.000 / 0.995 / 0.994 / 1.011, +Z and OBC 4.3σ from 1. The rerun's covariance gives a +Z/OBC correlation of +1.000 (−0.07 before); a Jacobian recomputed at the solution gives −0.03 to −0.06, so the chapter now explains the figure as an artefact of the optimiser's last finite-difference Jacobian instead of quoting a correlation bound. Problems 14.2, 14.3, 14.6 and §14.6's "about 11 chamber hours" updated.
- NUMBERS.md Chapter 10–14 logs updated to the rerun, with the run-order notes above. The per-chapter `analysis/NUMBERS_ch10.md` … `NUMBERS_ch14.md` were not edited and still hold the pre-iodine values.
- Not changed: Appendix D still gives 9013 / 10 939 J/K for the model's capacitance (now 7933 / 9859 J/K with the iodine nodes); `ch11_margins.py` does not margin the propulsion unit; `ch14_inflight.py` takes its covariance from `fit.jac`; Chapter 15 was not part of this pass.
- Draft PDF rebuilt.

## 2026-12-04 — Iodine propulsion baseline (finding only)

- New finding S2-DR-19 (Appendix F): the iodine thruster reaches 50.6 °C in a 20-minute arc against its +50 °C operating limit (raised in S5 as S5-DR-18; S2 owns it).
- Not yet revised: `analysis/ch06_network.py` and the heater scripts still run but now read the iodine `tcs.yaml` propulsion nodes (prop 600 J/K, reservoir 200 J/K, links 1.0 and 0.057 W/K, heater 20 W at 85/95 °C), so their printed book numbers no longer reproduce; they need a rerun and the Chapter 6 and heater passages listed in `docs/compliance/EOSAT1_IODINE_PASSAGES.md` (S2 section) a revision. Draft PDF not rebuilt.

## 2026-12-15 — GenCube research review (findings S2-R2-01 to S2-R2-15)

Applied the round-2 review of 15 December 2026 (`15b_books_S1_S2_S3_S4.md`) under the change brief of the same day. `sim/configs/eosat1/subsystems/tcs.yaml` is unchanged: the OBC conductor stays at 0.6 W/K.

- **Front matter.** Series legal notice between `legal-notice:v1` markers.
- **Stack conductance example reworked (S2-R2-02, -03, -04; inconsistent, missing, finding).** §5.5.3 now closes the 0.6 W/K reading on the node's own mass (3.5 boards of 0.100 kg in 0.35 kg, 0.443 W/K with handbook joints, against the 4.7 boards the reading needed) and points to the new §5.6. `analysis/ch05_conductance.py` has a new section WE5.2d: the parallel readings, and a ladder model of four boards in series on rods, tied at one or both ends, with handbook and measured contacts; two limiting-case checks pass (ratio 1.000). Results in the new Table 5.3: 0.600, 0.443, 0.130 W/K in parallel; 0.284, 0.143, 0.072, 0.029 W/K in series; rises 4.59 to 36.1 K at 3 W. Problem 5.8 added.
- **New finding S2-DR-20 (S2-R2-01; owner ruling 1 of the review brief).** The gap between the configured 0.6 W/K, the handbook 0.26 W/K per screw and the measured 0.0125 to 0.05 W/K, taught in §5.6.1 and registered in Appendix F; the former observation in F.3 is replaced. Extension X6 carries a note. Chapter 11's uncertainty paragraph and Chapter 14 (text and new Problem 14.8) point to it.
- **New §5.6 "Thermal interface classes for a stack, and the 0.6 W/K gap" (S2-R2-15; missing).** Classes T0 to T4 in Table 5.4, every capacity marked as an estimate to be measured, with the measurement that would confirm it; EOSAT-1 sorted by class; Table 5.5 of interface materials per unit area with outgassing where retrieved (S2-R2-07; missing). About 1 950 words with its three tables.
- **Citation updated (S2-R2-06; outdated).** Chapter 5 cites the 2026 edition of the NASA report for the joint and filler data: §7.2.3 and Table 7-6 (was §7.2.4 and Table 7-3 of the 2022 chapter), §7.2.4 and Table 7-7 for interface materials. The section and table numbers and the 2-56 and 4-40 values were read on the NASA web edition on 15 December 2026.
- **Battery joint (S2-R2-05; check).** §5.5.3 says where the handbook joint value holds and gives the heater power and the rise per watt at a fifth of the configured coupling, marked to be confirmed; no number of the configuration or of Chapter 9 changes.
- **Straps (S2-R2-08; missing).** §8.2: the three efficiency factors and a measured strap as the check; Problem 8.2 extended (764 mm², 0.684 kg at an overall efficiency of 0.5).
- **Uncertainty before test (S2-R2-09; check).** Chapter 11 §11.2 wording with the MinXSS example, marked; Chapter 14 notes that a ±30 % start is mild and adds Problem 14.8. The correlation exercise itself was not rerun from a second starting set.
- **Unit temperature limits (S2-R2-13; missing).** New Table A.7: operating ranges by unit type from ten published datasheets, marked representative and to be confirmed; Table A.6 and §1.4.3 point to it. Observation recorded in F.3: representative trackers are rated to +40 °C, below the AOCS node's +43.6 °C hot-case maximum.
- **Iodine baseline (S2-R2-14; inconsistent).** §1.4.2 mass accounting, answer 1.7, F.2 and Table A.5 now give the iodine figures (node sum 10.90 kg, 1.10 kg unmodelled, 12.378 kg wet) beside the former module's.
- **Fine, no change:** S2-R2-10 (bus rejection), S2-R2-12 (thermostat and duty rule). **No change proposed by the review:** S2-R2-11 (BPX heater); see below.
- **Logs.** `NUMBERS.md` and `analysis/NUMBERS_ch05.md` (J1, J8, new J10–J17, P5.8), `analysis/NUMBERS_ch08.md` (P8.2b); `SOURCES.md` (section of 15 December); `EOSAT1_EXTENSIONS.md` and `analysis/EXTENSIONS_ch05.md`.

**For the owner.**
- `analysis/ch05_conductance.json` was written with the new keys only (`WE5_2d`, `battery_low_G`). A full rerun also changes the stored time constants of the −X panel, the propulsion module and the reservoir (161 → 124 s, 2467 → 412 s, 1199 → 3509 s), because the script now reads the iodine `tcs.yaml`; §5.4 and Figure 5.3 still print the former values. That refresh was left for the iodine pass.
- `analysis/ch01_aft_bands.py` still hard-codes the 1.15 kg module; the iodine figures in §1.4.2 are hand arithmetic.
- S2-R2-11: if the BPX manual's low-voltage heater cut-off is confirmed, it belongs in S2-DR-08. Not added.
- To be confirmed against primary documents and marked in the text: the TU Delft and MinXSS values, AFRL Table 3.22, the strap chapter, the outgassing list, and the ten datasheets of Table A.7.
- The class capacities of Table 5.4 are estimates from the GenCube research; two vacuum measurements (one stack joint, one bracket) would replace the first two.
- No French copy of this volume exists; English only. Figures were not regenerated.

Nothing outside `books/S2-spacecraft-thermal-control/` was changed. No git commit.

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **OBC hot limit (ruling).** `tcs.yaml` owns it: +50 °C warning, +60 °C limit. New finding **S2-DR-21** in Appendix F with the files and values that disagree (`mcs/limits.yaml` yellow +60 / red +70 °C; `fdir.yaml` `obdh.temp > 65`; S12 and S19 agree at +60 °C; card CTG-004 +55 °C); S2-DR-01's recommended option now carries the ruled values. One sentence each in §1.2.5 (S2-DR-01 paragraph), §12.5.2 and the S2-DR-01 paragraph of Chapter 15; answer to problem 12.5 now proposes yellow +50 °C. No script changed or rerun; `ch15_limits_audit.py` and Table 15.1 keep the rule's +55 °C as the rule's result. Nothing under `sim/` changed.

## 2026-12-15 — Third pass: stale body heat capacity recorded (finding S2-DR-22)

- **New finding S2-DR-22** in Appendix F. The stored `analysis/00_baseline_check.json` holds a body heat capacity of 9013.2 J/K; the present `tcs.yaml` gives 7933.2 J/K. The 1080 J/K is the change of the `prop` node from 1830 to 600 J/K and of the `thruster` node from 50 to 200 J/K with the iodine baseline of 4 December 2026 (read in `sim/configs/eosat1/subsystems/tcs.yaml`, which was not edited). The entry names where the former value is printed: Chapter 1 §1.4.2 and answer 1.7 (both already labelled), Chapter 2 Table 2.1, Figure 2.3, §2.2.3 and the body table of WE 2.3, Chapter 5 §5.4, Chapter 6 WE 6.1, Appendix D opening paragraph and Table D.1; and the stored files that hold it (`00_baseline_check.json`, `ch01_aft_bands.json`, `ch02_environment_cases.json`, `appD_model_tables.json`).
- **Not done, by instruction.** No analysis was rerun; the stored JSON files are as committed; no chapter text, table, figure or NUMBERS row was changed. `NUMBERS.md` H4 and `analysis/NUMBERS_ch01.md`, `NUMBERS_ch13.md` still carry 9013 J/K and change with the rerun that the finding recommends.
- No French copy of this volume exists; English only.

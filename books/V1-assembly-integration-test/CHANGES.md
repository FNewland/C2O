# V1 — Changes

## 2026-12-01 — Research plan (pass 0)

- Read `books/kit/DRAFTING_BRIEF.md`, the series README, O1 front and back matter, O1 Ch. 12–15, D1 Ch. 13–15, the
  EOSAT-1 configuration (`subsystems/*.yaml`, `geometry.yaml`, `mission.yaml`, `mcs/limits.yaml`, telemetry, commands,
  procedures), O1 `NUMBER_LOG.md`, `docs/plan_2026-11/THERMAL_MODEL.md`, and the `sim/` package layout.
- Loaded the systems-engineering, aerospace-phd and aerospace-finalyear skills and read the on-disk references named in
  the task (verification-validation, phase-integration, phase-vv, configuration-management, specialty-engineering,
  prototyping-simulation, review-gates-ecss, ecss-se; spacecraft-systems-engineering, design-project,
  spacecraft-structures-propulsion, spacecraft-thermal). Factual claims were checked against primary sources; the
  skill files were not quoted.
- Wrote `PLAN.md` (15 chapters, 5 appendices, interfaces with all volumes, 8 open questions), `SOURCES.md`
  (67 verified references and a list of wanted but unverified ones), `TOOLS.md` (existing `sim/` EGSE capabilities;
  proposed `tools/testlevels`, `tools/vcd`, optional `tools/aitplan`), `EOSAT1_EXTENSIONS.md` (V1-X01 to V1-X16),
  `analysis/00_baseline_check.py` and `NUMBERS.md` (35 results, all checks pass).
- Findings recorded for the editor: wet mass 12.40 kg above the CDS 6U typical 12.00 kg; thermal-network masses sum
  to 11.29 kg dry against the 12.0 kg budget; a 70 °C system bake-out exceeds the battery's 45 °C red limit by
  25 K; the TVAC cold plateaus fall below the battery charge limit and the OBC MCS red-low; D1's 9.6 grms teaching
  level differs from the launcher-derived 8.19 grms.
- The shared web-search budget ran out during source research; remaining wanted sources are listed in
  `SOURCES.md` under "Not yet verified" and are not cited.
- No chapters written. Nothing outside this folder was changed. No git commit.

## V1 Chapter 1 — changes log

### 2026-12-01 — first draft (pass 1)

- Wrote `chapters/01_ait_life_cycle.md` (about 6 450 words): sections 1.1–1.5 per PLAN.md, worked example 1.1 (EOSAT-1 inventory and mass roll-up), Tables 1.1–1.3, Figures 1.1–1.3, summary, 8 problems with numerical answers.
- Script `analysis/ch01_equipment_inventory.py`; numbers in `NUMBERS_ch01.md`. Figures `figures/scripts/fig_v1_01_{1_vmodel,2_eosat1_units,3_reviews}.py` → `figures/out/` (200 dpi, Montserrat, series style via `c2o_core.plotting`).
- **Design-review finding V1-DR-01 (provisional): unallocated dry mass.** 11.23 kg identified against 12.0 kg dry; 0.77 kg (6.4 %) unallocated; AOCS node leaves 0.16 kg after four wheels; transponder and OBC nodes read as single units although O1 describes cold-redundant pairs. Options in §1.4.2.
- **Deviation from PLAN.md.** The plan's worked example quoted the 0.71 kg / 11.29 kg roll-up of NUMBERS H6.3 (which adds a 0.056 kg catbed estimate). The chapter uses the series-baseline figures 11.23 kg / 0.77 kg and explains the 0.06 kg difference; PLAN and NUMBERS H6.3 should be aligned by the editor.
- **Deviation from PLAN.md, outcome 4.** No published small-mission AIT schedule share could be verified (the KLESH-2019 full text did not download and the search budget was exhausted). The chapter estimates the environmental share from the EOSAT-1 schedule of Ch. 4 (22 of 85 working days, 26 %) and argues the LEOP risk transfer from EOSAT-1 cases. KLESH-2019 remains in a problem only.
- Figure 1.3 is drawn on the Ch. 4 schedule (days from `ch04_ait_schedule.py`) instead of a static table.
- New extension V1-X17 (heritage categories for units not in V1-X01) in `EXTENSIONS_ch01.md`.
- Nothing outside the named files was changed. No git commit.

## V1 Chapter 2 — changes log

### 2026-12-01 — first draft (pass 1)

- Wrote `chapters/02_verification_planning.md` (about 7 000 words): sections 2.1–2.6, worked example 2.1 (30-requirement EOSAT-1 VCD, coverage rules C1–C5, UniSat-1 benchmark), Tables 2.1–2.2, Figures 2.1–2.3, 8 problems with answers.
- Script `analysis/ch02_vcd_eosat1.py` (prototype of `tools/vcd` / TOOL_MAP T1, which is not built); `--md` prints Table 2.1. Numbers in `NUMBERS_ch02.md`.
- **Deviation from PLAN.md.** Requirements are held in the script, not in `analysis/data/eosat1_requirements.yaml`, because the task limited the files this pass may create; the editor may move them to a data file when `tools/vcd` exists.
- **Design-review finding V1-DR-02 (provisional): first RF transmission at about 31 min, before the CDS 45 min rule** (series-baseline shared finding, V2/V1; V1-X16). V1 position: flight-software beacon inhibit verified in V13; waiver as fallback.
- **Design-review finding V1-DR-03 (provisional): LSP 70 °C bake-out against the battery limits** (−25 K to red-high, −10 K to BPX discharge max; V1-X08). Chapter 5 owns the plan.
- Coverage findings recorded for the plan: thermal balance test traces to no requirement (proposed R31, model correlation); end-of-life power closed by an unvalidated model (proposed solar-array illumination test in the initial CPT).
- Nothing outside the named files was changed. No git commit.

## V1 Chapter 3 — changes log

### 2026-12-01 — first draft (pass 1)

- Wrote `chapters/03_model_philosophy_test_levels.md` (about 7 100 words): sections 3.1–3.5, worked example 3.1 (protoflight random envelope 8.19 grms with break-point table), worked example 3.2 (model philosophy trade with sensitivity), P95/50 tolerance-factor derivation, Tables 3.1–3.6, Figures 3.1–3.3, 8 problems with answers.
- Script `analysis/ch03_test_levels.py` (prototype of `tools/testlevels`, TOOL_MAP T5, not built); it reproduces NUMBERS H1–H4 exactly. Numbers in `NUMBERS_ch03.md`.
- **Design-review finding V1-DR-04 (provisional): status of the predicted temperature ranges.** If the simulator-network ranges are treated as ECSS "calculated" ranges (uncertainty ≥ 10 K before correlation), the OBC protoflight cold plateau becomes −32.6 °C, 7.6 K below its −25 °C rating, and the battery range −15…+42 °C. V1 position: run thermal balance first in the single chamber run and set cycling plateaus from the correlated model; adopt S2 ranges when published.
- Plan open question Q1 (model philosophy) answered for the baseline by the trade (EM/FlatSat + PFM, 4.10 vs 3.45 vs 3.00; insensitive to single weight changes); the QM + FM case is left to Problem 3.6.
- The fatigue exponent b in the time–level equivalence (§3.2.3) is illustrative (4–8), labelled as an assumption; no source value is claimed.
- ECSS-E-ST-10-03 durations and cycle numbers were not quoted (only margins), because the document text was not re-read in this pass; GEVS values are used for durations.
- Nothing outside the named files was changed. No git commit.

## V1 Chapter 4 — changes log

### 2026-12-01 — first draft (pass 1)

- Wrote `chapters/04_ait_flow_facilities.md` (about 5 800 words): sections 4.1–4.5, worked example 4.1 (shaker sizing: 2.01 kN rms / 6.02 kN 3σ random; sine displacement-limited below 6.06 Hz on a 25.4 mm stroke), worked example 4.2 (CPM schedule: 85 working days, critical path through FlatSat and flight software then the environmental chain), Tables 4.1–4.3, Figures 4.1–4.3, 8 problems with answers.
- Scripts `analysis/ch04_shaker_sizing.py` and `analysis/ch04_ait_schedule.py` (prototype of optional `tools/aitplan`); numbers in `NUMBERS_ch04.md`.
- **Deviation from PLAN.md.** The plan gave the shaker result as "≥ 6 kN, ≥ 25.4 mm p-p". The chapter confirms ≥ 6 kN (3σ random, governing) and shows that 25.4 mm p-p suffices for random (1.47 mm p-p at 3σ) but a full 5 Hz sine needs 37.3 mm p-p; with 25.4 mm the sine is displacement-limited below 6.06 Hz.
- Activity durations are stated planning assumptions; the TVAC activity uses the 104.7 h chamber time of Ch. 3.
- Integration tree data are held in `ch04_ait_schedule.py` (`INTEGRATION_TREE`), not in `analysis/data/eosat1_integration.yaml`.
- Facilities kept generic (PLAN.md Q7 open).
- Nothing outside the named files was changed. No git commit.

## V1 — Changes, Chapter 5 (Cleanliness, contamination control and ESD)

### 2026-12-01 — First draft (pass 1)

- Read DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, an O1 chapter for voice;
  loaded the systems-engineering, aerospace-phd and aerospace-finalyear skills and read `se-skill/references/lifecycle/phase-integration.md` and the space-environment reference. Configs used: `mcs/limits.yaml`, `subsystems/tcs.yaml` (fpa_envelope), `eps.yaml`, `simulation.yaml`, `mission.yaml`, `payload.yaml`, `commands/tc_catalog.yaml` (TCS_DECONTAMINATION_START), `manual/03_tcs.md`.
- Wrote `chapters/05_cleanliness_contamination_esd.md` (≈ 6 800 words), sections 5.1–5.6 as planned; three worked
  examples (molecular deposit budget, bake-out plan, ESD-test decision); 8 problems with answers.
- Analysis: `analysis/ch05_contamination.py` → `analysis/NUMBERS_ch05.md` (bake margins, Arrhenius equivalence with
  closed-loop check, deposit budget with limiting case, thin-film check and sensitivity, HBM values, bus-voltage
  threshold). Shared helper `analysis/v1b_common.py`.
- Figures: `fig_v1_05_1_contam_paths.py`, `fig_v1_05_2_bakeout.py` (data from the script's JSON), `fig_v1_05_3_epa.py`;
  PNGs at 200 dpi in `figures/out/`; shared style `figures/scripts/_v1b_style.py` (bundled Montserrat).
- Plan deviations: worked example numbering puts the molecular budget (5.1) before the bake-out (5.2) to follow the
  section order; a third worked example (ESD-test decision) added for learning outcome 4. Clause readings of GEVS
  App. B §§2.6.1, 2.6.2, 2.8.1 verified this pass (see SOURCES_ch06.md notes).
- Design-review findings (provisional numbers, last agent renumbers):
  - **V1-DR-51** — 70 °C battery-out bake (V1-X08) exceeds the imager's 65 °C survival rating by 5 K and PA/gyro
    MCS red-high by 5/10 K; recommended 60 °C / 6 h battery-out with TQCM (EXTENSIONS_ch05).
  - **V1-DR-52** — battery-direct bus exceeds the ECSS-E-ST-20 30 V ESD-test omission threshold above 62.5 % SoC
    (32.64 V at separation); recommended S3 arc-free justification, else test.
- House-style pass done (reversal frames, colon reveals, stock words, em dashes, repeated lines).

## V1 — Changes, Chapter 6 (Handling, storage and transport)

### 2026-12-01 — First draft (pass 1)

- Wrote `chapters/06_handling_storage_transport.md` (≈ 6 100 words), sections 6.1–6.5 plus §6.2.4 (hazardous
  procedure writing, learning outcome 5); two worked examples (hoisting with sling-loss case; transport shock with
  and without isolators); 7 problems with answers.
- Analysis: `analysis/ch06_handling_transport.py` → `analysis/NUMBERS_ch06.md` (closed-form sling-loss tension
  checked by numerical pendulum integration; SDOF base-excitation shock response checked against the impulsive
  bound; Magnus dew point with the 100 % RH check; inhibit timing; battery drain).
- Figures: `fig_v1_06_1_inhibits.py` (separation timer read from `simulation.yaml`), `fig_v1_06_2_transport_log.py`
  (SYNTHETIC data, labelled on the figure and in the caption), `fig_v1_06_3_shock_response.py`.
- Sources: ECSS-E-ST-32-10 Table 4-2 and clause 4.1.2a read from the open PDF (factors apply to the flight structure,
  not GSE); NOAA-N Prime MIB report verified and added (`SOURCES_ch06.md`, key NOAA-NP-MIB-2004), closing the
  "not yet verified" item. No UN 38.3 / dangerous-goods source was verified (search budget); §6.4.2 states the
  requirement in general terms and assigns it to V2 and L1.
- Plan deviation: the plan's "hoisting factor 2 on limit load; bolt sizing" became a two-question treatment (flight
  structure KQ vs GSE rules) because the standard excludes GSE; the planned propellant question (PLAN Q5) is handled
  by stating the assumption (module loaded and sealed by its supplier) and the effect of the alternative.
- Design-review findings (provisional):
  - **V1-DR-61** — separation timer 1800 s equals the CDS 30 min deployable minimum (zero margin); options
    lengthen to 31 min, demonstrate and accept, or a single ≥ 45 min timer that also removes the RF deviation.
  - Carried, not new: UHF beacon ≈ 31 min, 14 min before the CDS 45 min RF limit (V1-X16, series baseline finding).
- New extension proposed: V1-X61 (provisional) battery storage SoC 50 %, S3 owner (`EXTENSIONS_ch06.md`).
- House-style pass done.

## V1 — Changes, Chapter 7 (EGSE and test software)

### 2026-12-01 — First draft (pass 1)

- Wrote `chapters/07_egse_test_software.md` (≈ 6 000 words), sections 7.1–7.7 (7.4 added for the procedure
  conversion; the plan's 7.4 SVF and 7.5 configuration control became 7.5 and 7.6; 7.6 Yamcs/COSMOS became 7.7).
  Two worked examples (COM-001 converted to AIT-EPS-001; AIT limit set for TVAC); 8 problems with answers.
- Analysis: `analysis/ch07_egse.py` → `analysis/NUMBERS_ch07.md`. Uses the MCS's own `markdown_steps` adapter, parses
  the Verify lines and asserts every name–ID pair against `parameters.yaml`; runs `sim/tools/procedure_audit.py`
  with its output directory redirected to `analysis/out_v1b/procedure_audit/`; checks the committed XTCE export
  against the catalogues (220/220 commands; 471 = 458 + 13 header parameters).
- Incident and correction: a first exploratory run of `procedure_audit.py` with its default settings overwrote the
  tracked files `sim/workspace/audit/procedure_audit.{html,json}`; they were restored with `git checkout` at once and
  `git status` showed `sim/` clean afterwards. The analysis script now always redirects the output.
- Figures: `fig_v1_07_1_egse.py`, `fig_v1_07_2_dataflow.py`, `fig_v1_07_3_procedure.py` (rendered from the conversion
  JSON).
- Design-review findings (provisional):
  - **V1-DR-71** — COM-001 step 6 requests 0x0108 (`eps.eclipse_flag`) as "total load power"; should be 0x0106
    (`eps.power_cons`); procedure_audit does not detect semantic mislabels. Owners O1/simulator.
  - **V1-DR-72** — 7 of 14 COM-001 verifications are not machine-convertible and the Markdown adapter converts none;
    conversion loses intra-step order and turns "≈ 0" into "== 0". Recommend a constrained verify-line form and
    adapter support.
- Not run: the procedure on the simulator (needs a running simulator/MCS); the chapter describes the conversion and
  the static checks only and says so. `tm_report.py` and `generate_xtce.py` not run (the latter would write into
  `sim/`).
- House-style pass done.

## V1 — Changes, Chapter 8 (Electrical integration and functional tests)

### 2026-12-01 — First draft (pass 1)

- Wrote `chapters/08_electrical_integration_functional_tests.md` (≈ 6 800 words), sections 8.1–8.7 as planned; two
  worked examples (sequential power-on current profile; ground coverage of COM-001…COM-013 as the CPT); 7 problems
  with answers.
- Analysis: `analysis/ch08_electrical.py` → `analysis/NUMBERS_ch08.md`. Power-on profile from `eps.yaml` and
  `aocs.yaml control.modes`, checked against `sim/tools/power_budget.py --profile nominal` (22.6 W orbit average;
  run read-only, output not saved inside `sim/`); line currents against `mcs/limits.yaml`; AWG 24 resistance from
  first principles; CPT coverage parsed from the 13 commissioning files with an assertion on step counts; operating
  hours against GEVS §2.3.4 (clauses read this pass).
- Figures: `fig_v1_08_1_safe_to_mate.py`, `fig_v1_08_2_power_on.py`, `fig_v1_08_3_cpt.py`.
- Plan deviation: the plan's power-on check "sum against power_budget.py nominal load 28.8 W" was changed: 28.8 W is
  the `eps.yaml` sizing load; the tool's nominal orbit-average is 22.6 W, which the ground steady state (23.9 W with
  continuous TX) reproduces once the TX duty is applied. Table 8.2 uses a notional connector pin-out (no supplier
  pin-out verified).
- Design-review findings (provisional):
  - **V1-DR-81** — AOCS suite line yellow-high 0.7 A leaves 12 % at 24.0 V (29 % at 27.7 V) above FINE_POINT average
    current; transients not covered. Recommend measurement on FlatSat and a persistence filter. Owners S4/S3.
  - **V1-DR-82** — planned campaign 302 powered hours vs GEVS 1000 h / 350 h failure-free / 200 h in vacuum; no
    tailoring rationale recorded. Recommend class D tailoring with final 100 h failure-free plus 500 h burn-in for
    category C units. Owner D4 / project PA.
- New extension proposed: V1-X81 (provisional) bonding and isolation criteria (`EXTENSIONS_ch08.md`).
- House-style pass done.

## V1 Chapter 9 — changes log

### 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/09_mechanical_tests.md` (about 7 950 words before references): sections 9.1–9.8 per PLAN, three worked
  examples (signature judgement on synthetic SDOF data; sine displacement limit; random responses by Miles' equation with
  numerical SDOF check), summary, 8 problems with answers.
- Script `analysis/ch09_mechanical.py` (73 numbers → `NUMBERS_ch09.md`, `ch09_mechanical.json`). Checks: envelope grms by
  two routes (8.19 / 8.189); Miles vs numerical SDOF within 1.0 % at 100, 200, 300 Hz; sine crossover by velocity route;
  synthetic signature shifts against the SDOF closed-form peak; input displacement integral against a lumped 20 Hz bound.
- Figures: `fig_v1_09_1_setup.png` (schematic), `fig_v1_09_2_random_tol.png`, `fig_v1_09_3_signature.png` (synthetic,
  labelled), `fig_v1_09_4_sine.png`; scripts in `figures/scripts/`.
- No new references; only SOURCES.md keys cited. Cross-volume values used from S1 E-07, E-12, E-13 and S1 NUMBERS H5.2.

#### Design-review finding (provisional number; the last agent renumbers)

- **V1-DR-91 — Sine test returns to the baseline.** V1-X04 deleted the sine test on the condition f₁ > 150 Hz (GEVS
  App. B §2.4.3, 1.5 × 100 Hz). S1 E-07 sets only a 100 Hz design goal (40 Hz hard), and EOSAT-1 uses a rail-style
  dispenser, for which GEVS App. B asks that a sine test be considered regardless. Options: keep (recommended), delete on
  S1 analysis, or decide at the test from the first low-level signature (the procedure adopts this). Analysis: response at
  100 Hz is 18.84 g (Q 10, no notch against 21.25 g) and 46.91 g (Q 25, notch −6.9 dB).

#### Plan deviations

- Title follows PLAN ("Mechanical test campaign"); file slug `09_mechanical_tests`. Analysis script named per the task
  brief (`ch09_mechanical.py`) instead of PLAN's `09_random_response.py` / `09_signature_shift.py` (one script holds both).

## V1 Chapter 10 — changes log

### 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/10_thermal_vacuum.md` (about 7 830 words): sections 10.1–10.6 per PLAN, two worked examples
  (plateau settings from the 16-node `tcs.yaml` network placed in a chamber, single and two-zone; one full-network cycle
  transient), seven problems with answers.
- Script `analysis/ch10_tvac.py` (about 96 numbers → `NUMBERS_ch10.md`; also `ch10_tvac_profile.json`,
  `ch10_tvac_table.json`). Reads `tcs.yaml` as data, imports no simulator code. Checks: global energy balance residual
  ~1e-14 W; one-node hand balance +28.6 °C against network skin +28.3 °C; time constant reproduces H4.4 (2.15 h); linear vs
  nonlinear settling (Fig. 10.3). Runtime about 8 minutes.
- Figures: `fig_v1_10_1_profile.png` (computed cycle), `fig_v1_10_2_unit_ranges.png`, `fig_v1_10_3_settling.png`.
- Supersedes NUMBERS H4.7/H4.8 (12.2 h cycle, 104.7 h campaign) with 22.0 h per cycle and 144 h (4 cycles) / 320 h
  (12 cycles); supersedes H3.2's assumed OBC +85 °C rating with S2 X1's +65 °C. The editor should update NUMBERS.md and
  V1-X06 accordingly (see EXTENSIONS_ch10.md).
- PLAN worked example 1 quoted "battery −5…+32 °C, OBC −22.6…+43 °C" and "ECSS route gives the same plateaus"; the
  analysis shows the ECSS route gives ±20 K on uncorrelated predictions, not ±10 (finding V1-DR-101). PLAN updated in
  spirit by the chapter (chapter wins, per brief §9); PLAN.md itself not edited (other agents writing).

#### Design-review findings (provisional numbers)

- **V1-DR-101 — TVAC plateaus omit the uncertainty allowance.** V1-X06 applies ±10 °C to uncorrelated simulator
  predictions. GEVS Table 2.6-1 note 5 defines system protoflight as ≥ 10 °C beyond margined predictions (5 °C
  uncertainty included), i.e. ±15 °C; ECSS gives ±20 K. Recommended: ±15 °C capped at the unit AFT (S2 X1). OBC cold
  target −25 °C (12.4 K margin, 2.6 K short), hot +48 °C; battery heater-controlled cold, +37 °C hot, −10 °C non-op.
- **V1-DR-102 — Single-zone chamber cannot test the bus; imager governs.** In a single-zone chamber the imager reaches
  +50 °C at +16.6 °C and −25 °C at −29.1 °C, leaving the OBC 14.8 K and 14.9 K short. A second shroud zone or plate at
  the −Z face lets the OBC govern (+32.4/+5.1 °C hot; −45.3/−14.6 °C cold), with battery charging inhibited at the cold
  plateau (both heaters saturate). TT&C and AOCS reach +50.7/+52.5 °C and have no AFT yet (S2 X1 TBD); the propulsion
  tank has no limit band (S5).
- **V1-DR-103 — Four system TVAC cycles meet a third of the GEVS 12-cycle goal.** Options: supplier cycle evidence,
  12 system cycles (13.4 days of chamber time), or 4 cycles plus burn-in (GEVS App. B).
- **V1-DR-104 — FPA cooler cannot regulate at the hot plateau.** With the imager body at +50 °C the extrapolated floor is
  about +15.4 °C (estimate from `tcs.yaml` measured lifts); FPA criteria moved to the hot balance case. Feeds P1/S2.

#### Notes for the editor

- The 70 °C battery-out bake also exceeds the TriScape100 +65 °C survival limit by 5 K; Chapter 5 already raised this as
  V1-DR-51 and Chapter 10 cites it (no new finding).
- Proposed simulator feature (TOOLS.md request list): chamber boundary mode for `thermal_network.py`.

## V1 Chapter 11 — changes log

### 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/11_emc_magnetics.md` (about 6 330 words): sections 11.1–11.5 per PLAN plus a polarity-test
  subsection, two worked examples (receiver desensitisation against the uplink budget; dipole measurement by
  least-squares fit and the disturbance torque), seven problems with answers.
- Script `analysis/ch11_emc_magnetic.py` (72 numbers → `NUMBERS_ch11.md`). Checks: zero interference returns the
  clear-sky margin; received power minus sensitivity equals the margin; noise-free dipole fit error 2.6e-18 A·m²;
  equatorial field half the axial; torque inside the `aocs.yaml` bound.
- Figures: `fig_v1_11_1_desense.png` (schematic), `fig_v1_11_2_dipole.png`, `fig_v1_11_3_ripple.png` (synthetic,
  labelled).
- No new references.

#### Cross-volume notes for the editor (no finding raised)

- Uplink margin at 5°: V1 computes 42.1 dB with the manual's EIRP 53 dBW and T_sys 800 K and `ttc.yaml` losses; S8 N3
  gives 39.7 dB with its own loss set. Conclusions unaffected; S8 owns the budget.
- S8 E11 states the desense criterion as "≤ −10 dB relative to receiver noise floor, i.e. ≤ −135 dBm in the 4 kHz TC
  bandwidth". With S8's own T_sys of 649 K the floor in 4 kHz is about −134.4 dBm, so −10 dB is about −144.4 dBm; with
  the manual's 800 K V1 gets −133.5 dBm floor and a −143.5 dBm limit. The S8 figure of −135 dBm appears to be the floor,
  not the −10 dB limit. Editor to reconcile with S8.
- The −10 dB limit lies below kT₀ per hertz (−179.6 vs −174.0 dBm/Hz); the chapter specifies a 1 dB-NF preamplifier,
  10 Hz RBW for spurs and a terminated-port reference for broadband noise, or a receiver-threshold test as the
  alternative.

## V1 Chapter 12 — changes log

### 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/12_deployments_mass_alignment.md` (about 6 610 words): sections 12.1–12.4 per PLAN, four worked
  examples (test-verified torque margin with GEVS §2.4.5.3; torsion-pendulum design and error budget; the EOSAT-1 mass
  case with CG in the CDS box; alignment knowledge budget), seven problems with answers.
- Script `analysis/ch12_mass_deploy_align.py` (69 numbers → `NUMBERS_ch12.md`). Checks: S1 E-10 layout reproduces S1's
  CG to 0.1 mm and sums to 12.00 kg; roll-up 11.23 kg matches EOSAT1_SERIES_BASELINE (H6.3's 11.29 kg included a
  0.06 kg catbed estimate); deployed inertia derived from the stowed tensor within 7 % of S4 E1; pendulum period ratio
  check; RSS budget dominated by its largest term.
- Figures: `fig_v1_12_1_offload.png` (schematic), `fig_v1_12_2_cg_box.png`, `fig_v1_12_3_alignment.png`.
- Uses the series baseline mass values (11.23 kg / 0.77 kg) in place of PLAN's 11.29 / 0.71 kg.
- No new references.

#### Design-review findings (provisional numbers)

- **V1-DR-121 — First transmission before the 45-minute rule** (series finding shared with V2; V1-X16). Beacon at about
  31 min (O1 Ch. 14), 14 min early against CDS §2.4.5 and LSP §6.2.10. Options: ≥ 45 min transmitter inhibit timer,
  launch-provider waiver, or longer separation timer. The timer and inhibit test of §12.1.3 verifies whichever is chosen.
- **V1-DR-122 — Unallocated mass must be located by measurement.** 0.77 kg (6.2 % of wet mass) at an assumed position;
  up to 2.8 mm of CG uncertainty in CDS X. Recommended: weigh units and harness during integration and reconcile with the
  measured mass properties before the CG and inertia are used for separation analysis or control gains.

#### Note

- GEVS App. B hopes CubeSat deployments can be tested without gravity negation; for EOSAT-1's 0.535 kg panels the
  gravity torque (0.548 N·m) is about nine times an illustrative 60 mN·m spring, so an off-loading rig is required.

## V1 — Changes, Chapters 13–15, appendices, front and back matter (last agent of the volume)

### 2026-12-01 — First draft (pass 1)

#### Written
- `chapters/13_end_to_end_validation.md` (≈ 7 700 words incl. tables/references): §13.1–13.6 per PLAN; worked examples
  13.1 RF compatibility test matrix (Doppler 52.06 kHz / 790.7 Hz/s DL, 47.92 kHz / 727.8 Hz/s UL; 60 test points,
  5.2 h), 13.2 SVT of the seven LEOP cards (50 steps: 30 as flown, 17 with stimuli, 3 orbit only; closes ORR lines 2
  and 5 with the compatibility test), 13.3 software upload (512 KiB at 4000 bit/s: 23.95 min, five passes, 16 CRC
  checks of 32 KiB); 9 problems with answers.
- `chapters/14_anomalies_nonconformances_reviews.md` (≈ 7 000 words): §14.1–14.6; worked example 14.1 OBC watchdog reset at
  the TVAC cold plateau (teaching case: fault tree, NCR, GEVS rework rule; option C, 9 unit + 3 system cycles, 97.9 h),
  14.2 TRR package from the 14 ECSS-E-ST-10-03 topics; 8 problems with answers.
- `chapters/15_shipping_launch_site_handover.md` (≈ 6 000 words): §15.1–15.5; worked example 15.1 SoC budget (86.6 % at
  launch after 90 days; last charge ≤ 55.1–67.3 days before launch; enable-line error empties the battery in
  18.1–28.9 days), 15.2 launch-site timeline (PPF 6.0 days, last charge L−23 d, 96.6 % at launch); 8 problems with answers.
- Appendices: `91_appendix_a_test_level_tool.md`, `92_appendix_b_vcd.md`, `93_appendix_c_templates.md`,
  `94_appendix_d_derivations.md`, `95_appendix_e_glossary.md`, `96_appendix_f_design_review_register.md` (new, not in PLAN:
  the volume's finding register). `00_front_matter.md`, `99_back_matter.md` (modelled on O1, facts adapted).
- Scripts: `ch13_doppler.py` (SGP4, five stations, 48 h), `ch13_rf_test_matrix.py` (re-implements the ladder link equation;
  checked against `sim/tools/link_budget_ladder.py` run as a separate process, max 0.048 dB over 60 cases),
  `ch13_svt_coverage.py`, `ch13_upload.py`, `ch14_retest_cycles.py`, `ch15_soc_budget.py`, `ch15_launch_timeline.py`,
  `ch91_testlevels_validation.py` (14/14 benchmarks; cross-check against `tools/testlevels`, max rel. diff 1e-10),
  `ch92_vcd_status.py`, `ch94_derivations.py`. Number logs `NUMBERS_ch13/14/15/91/92/94.md`.
- Figures (200 dpi, Montserrat): fig_v1_13_1_e2e, 13_2_doppler, 14_1_ncr_flow, 14_2_fault_tree, 14_3_documents,
  15_1_soc, 15_2_launch_site, 15_3_handover.
- Source added (verified, `SOURCES_ch13.md`): CCSDS 231.0-B-4 (CLTU structure). Clauses read this pass listed there.

#### Agreement with the other chapters (made in my files)
- Ch. 14 follows Ch. 10: OBC targets −25.0/+48.0 °C, two-zone chamber, 22.0 h network cycle (read from `ch10_tvac.json`),
  144 h for four cycles; CPT first cycle, reduced test others. Ch. 15 follows Ch. 6 (propulsion module delivered loaded and
  sealed; storage SoC 50 %; top-up at the launch site) and Ch. 12 (timer/inhibit test, ground-commanded deployables).
- FFT/RFT (ECSS) paired with CPT/LPT (GEVS) as Ch. 8 does; glossary pairs them.

#### Design-review findings: final register (Appendix F)
- Eighteen findings, final IDs V1-DR-01…18. Merged: Ch. 3 DR-04 + Ch. 10 DR-92 → V1-DR-04; Ch. 2 DR-02 + Ch. 12 DR-96 →
  V1-DR-02; Ch. 1 DR-01 + Ch. 12 DR-97 → V1-DR-01. Mapping table in Appendix F §F.3.
- New from this pass: **V1-DR-16** (provisional 13a) uplink baselines spread over 35.5 dB (manual 49.3 dB Eb/N0 at 5°,
  S8 50.2, planning file 60.5, simulator constant 25.0; no receiver noise temperature in `ttc.yaml`), owner S8 and simulator;
  **V1-DR-17** AIT red-low −25 °C (Ch. 7, V1-X15) equals the Ch. 10 cold target, zero margin; **V1-DR-18** (provisional
  15a) UHF beacon on the non-switchable line has two physical RF inhibits where CDS/LSP ask for three, owners S3/S8/V2.
- My chapters, appendices and `ch92_vcd_status.py` use the final IDs. **Chapters 2, 3, 5–10 and 12 still carry
  provisional numbers** (DR-51, 52, 61, 71, 72, 81, 82, 91–97); I could not edit them; the editor should apply Table F.2.

#### Inconsistencies found for the editor (not fixed: outside my files)
- Ch. 7 Table 7.2 and V1-X15 use the V1-X06 plateaus (OBC −22.6 °C); Ch. 10 recommends −25.0 °C → V1-DR-17.
- Ch. 11 uplink margin 42.1 dB uses 0.5 dB atmosphere at 5°; the configured cosec rule gives 39.7 dB (= S8 N3).
- EPS manual §2.5 says the OBC commands antenna deployment at timer expiry and that OBC + RX are on during the timer;
  O1 Ch. 14 and Ch. 12 say everything is off during the timer and deployables are ground-commanded. Affects V1-DR-07.
- NUMBERS.md H3.2, H4.7, H4.8 are superseded by Ch. 10 (as Ch. 10's log says); PLAN Ch. 13–15 worked examples hold.
- `tools/testlevels/` appeared during this pass (built by another agent); Appendix A now documents it and cross-checks it.

#### Plan deviations
- Appendix F added. Ch. 13 adds the software-upload worked example and a third script; Ch. 15 adds Figure 15.1 (SoC) and a
  timeline script; the SVT check uses parsed card counts and a per-step G/S/O classification (author judgement, stated
  per step in the script). PLAN's "expected BER via smo-rfsim" computed with the same uncoded-BPSK-plus-coding-gain
  convention, re-implemented (no GPL import).
- Teaching anomaly (Ch. 14) is a constructed case and says so; its 38 s outage and CPU-load figure are scenario inputs.

#### Incident
- An early run of `sim/tools/procedure_audit.py` (default output) overwrote the tracked `sim/workspace/audit/procedure_audit.{html,json}`;
  restored at once with `git checkout`; `git status sim/` clean afterwards. Not re-run.

#### House style
- Scanned with `books/kit/style/ai_tells_scan.py`; all reversal frames, colon reveals, stock words and summary closers in
  my files removed; no prose em dashes (format-mandated heading and caption dashes only).
- Nothing outside the named files changed apart from the restored audit files. No git commit.

## 2026-12-03 — Independent review and integration (review pass)

Full log in `REVIEW.md`. Summary:

- All 69 analysis and figure scripts rerun from a clean shell: all pass; none writes outside the volume (`sim/` stays
  clean; `ch07_egse.py` redirects the procedure audit into `analysis/out_v1b/`). Added
  `analysis/review_independent_checks.py` (21 independent recomputations, all agree).
- Chamber time unified on Chapter 10 (144 h, 22.0 h cycle): `ch04_ait_schedule.py`, `ch07_egse.py` and
  `ch08_electrical.py` now read `ch10_tvac.json`; Chapters 3, 4, 5, 7, 8 and Appendix F updated (TVAC shifts 19/38,
  archive 1038/8303 MB, powered hours 337 h, V1-DR-11).
- OBC allowable range +65 °C (S2 X1) in `ch03_test_levels.py`, Table 3.5 and Figure 3.3; Chapter 3's claim that the
  GEVS and ECSS routes give the same plateaus corrected and tied to V1-DR-04 and Chapter 10.
- Chapter 11 uplink budget now uses the configured cosecant atmospheric loss: margin 39.7 dB (was 42.1 dB), equal to
  Chapter 13 and S8 N3; dependent values and Problem 11.6 updated.
- Final finding identifiers V1-DR-01…18 applied in every chapter (14 provisional IDs replaced, "(provisional)" labels
  removed); Appendix F §F.3 rewritten; every ID in the text is in the register and vice versa.
- Extensions V1-X61 → V1-X18, V1-X81 → V1-X19. Figures renumbered to follow first reference in Chapters 1, 2, 10, 11
  (files and scripts renamed); Table 2.1 captioned (old 2.1, 2.2 → 2.2, 2.3).
- Per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files merged into the volume files; PLAN.md gains "The book as
  written" and Appendix F.
- House style: 11 hits rewritten; citation keys normalised (15 bracket citations); answer outlines added for 30
  discussion problems in Chapters 1–4, 13–15.

## 2026-12-04 — Iodine propulsion baseline (revision pass)

EOSAT-1 replaced the LMP-103S monopropellant module with an NPT30-I2-class iodine gridded-ion thruster
(`docs/compliance/EOSAT1_IODINE_BASELINE.md`; `prop.yaml` and `tcs.yaml` after commit 5cc6af0). This pass brings V1
onto that baseline. The former module survives only as a comparison value in the mass roll-up (11.23 kg).

- **Scripts.** `ch01_equipment_inventory.py` and `ch12_mass_deploy_align.py`: iodine unit 0.82 kg dry (category B),
  roll-up 10.90 kg, unallocated 1.10 kg; the catbed estimate is gone (both thruster nodes sit inside the 0.82 kg);
  the CG layout carries 0.82 kg and 1.10 kg unallocated. `00_baseline_check.py` H6 on 12.378 kg and 10.90 kg (35/35
  pass). `ch03_test_levels.py`, `ch06_handling_transport.py` (masses from `prop.yaml`), `ch02_vcd_eosat1.py` (R01
  12.378 kg; R30 "iodine on board as delivered, propulsion inhibits in place", I and T), `ch10_tvac.py` (iodine heat
  capacity 55 J/K of the 200 J/K reservoir), `ch07_egse.py` (parameter count read from the audit),
  `review_independent_checks.py` (21/21). New block in `ch05_contamination.py` (C5.22–C5.25): the unit's listed
  +50 °C limit against the bakes, iodine vapour pressure and an upper-bound release by the simulator's open-orifice
  law. All analysis scripts rerun one at a time on 2026-12-04; figures 10.2, 10.3 and 12.2 changed on rerun.
- **Numbers that moved.** Wet 12.40 → 12.378 kg; roll-up 11.23 → 10.90 kg; unallocated 0.77 → 1.10 kg (9.2 % of dry,
  8.9 % of wet); heritage B 9.45 kg (87 %), C 1.45 kg (13 %); CG wet (0.0, −5.2, −1.1) mm, dry (0.0, −5.3, −2.7) mm;
  iodine shift −1.22 mm; quasi-static 1.21 / 2.06 kN; hoisting 16.38 kg, 160.6 N, 92.7 / 185.5 / 203.6 N. The
  thermal network lost 1080 J/K with the change (prop node 1830 → 600 J/K, reservoir 50 → 200 J/K): heat capacity
  10 939 → 9 859 J/K, τ 2.15 → 1.94 h (0.89 → 0.80 h with the baseplate), settling 4.57 → 4.12 h, TVAC cycle
  22.04 → 21.68 h, four cycles 144 → 143 h (5.9 days), twelve 320 → 316 h; reservoir node in Table 10.3 +27.2 / +42.0 /
  −21.7 / −36.7 °C; balance rates 0.45 / 0.13 K/h; shifts 18; TM archive 1028 MB; powered hours 336; Chapter 14
  retest options A–D recomputed. TM parameter count 458 → 459 and HK 323 → 324 (five retired, six added).
- **Chapters.** Front matter; Ch 1 (Table 1.3, roll-up, V1-DR-01, heritage, problems 6–7); Ch 2 (R01, R30); Ch 3 (loads,
  cycle); Ch 4 (hazards, S3 stage, shifts, facility rules, problem 8); Ch 5 (new iodine paragraph, problem 3); Ch 6
  (§6.2.3 rewritten as "Propellant and high voltage"; Q5 settled: no loading operation); Ch 7 (archive, counts); Ch 8
  (Table 8.9, V1-DR-11); Ch 10 (Table 10.3 rows, §10.3.3, WE 10.2, Table 10.4, §10.4.2–10.4.3, run sequence, summary,
  problems); Ch 11 (EMC mode row); Ch 12 (WE 12.3, Table 12.2, problems 1 and 7); Ch 13 (validation gap row); Ch 14
  (Table 14.1, TRR row, answer 7); Ch 15 (§15.2, §15.3.4, last look, summary); Appendices B, D, F.
- **Findings.** V1-DR-01 restated at 1.10 kg (0.33 kg of it is the saving held as margin). New **V1-DR-19**: the iodine
  thruster in bake-out and TVAC (bakes 20 K and 10 K above the listed +50 °C operating limit; up to 0.24 g of iodine over
  the 60 °C bake and 11 mg/h at the hot plateau as upper bounds). Recommendation: bake the bus without the thruster
  until the supplier states the non-operating range and iodine retention; reservoir heater off and inhibited in TVAC;
  witness plate at the exit plane.
- **Sources.** SATSEARCH-NPT30 added (operating −40 to 50 °C, > 20 krad, fetched 2026-12-04); ThrustMe's brochure was
  fetched the same day and gives no temperature range, so the design note's attribution of that row to the brochure
  is not followed. EOSAT1-IODINE added as a series-internal key.
- **Not changed.** PLAN.md carries a status note instead of line edits; REVIEW.md and the per-chapter CHANGES logs are
  dated records. `analysis/out_v1b/procedure_audit/` was regenerated by `ch07_egse.py` (0 findings).
- Draft PDF rebuilt 2026-12-04.

## 2026-12-15 — GenCube review applied (findings V1-101 to V1-113 of research file 15d; owner rulings of 15 December)

- **Legal notice.** Series notice added to `chapters/00_front_matter.md` under `# Notice`, between the
  `legal-notice:v1` markers, before "How to Use This Book" (ruling 2).
- **V1-101, isolation criteria (check).** §8.2 no longer states that every unit isolates its return. Table 8.3 keeps the
  EOSAT-1 design intent with its 1 MΩ lines conditioned on the isolated class and RF cables removed, and gains two
  lines (reading with RF cables fitted; battery negative to structure with every inhibit open). New §8.2.1 and
  Table 8.3a: the grounding class is measured on receipt (isolated, RC-tied, hard-tied, RF-bonded, not stated) and the
  stack reading is compared with the value computed from the boards fitted. V1-X19 extended. New numbers C8.20.
- **V1-102, shield termination (check).** Table 8.1 criterion is now "terminated as drawn", with a to-be-confirmed
  marker against NASA-HDBK-4001A §5.2.6 and §5.2.8 and a paragraph on when both-end termination applies.
- **V1-103, shock (ruling 11).** "Verified by analysis and similarity" replaced in Ch. 3 §3.4.4, Ch. 9 Table 9.1, §9.6
  and the summary, Ch. 2 answer 5 and V1-X05: no system shock test; the basis is the random test's equivalent SRS
  compared with the provider's spectrum, with deployment releases observed. No test added. Marked to be checked
  against the SpaceX guide (§6.1, Table 6-2).
- **V1-104, Problem 6 answer (ruling 14).** "where the launch provider accepts it" added, with the provider's
  test-approach clause named as the thing to read. Nothing about the fleet route added.
- **V1-105.** One paragraph in §2.2.2: unit-level similarity does not carry to the provider's system test.
- **V1-106, 100 Wh (ruling 5).** New design-review finding **V1-DR-20** (Ch. 8 §8.1.4; Appendix F; noted in Ch. 2,
  Ch. 12, Appendix B R04 through `ch92_vcd_status.py`): R04 is a floor at 100 Wh, the 6U specification's clause 3.1.5
  a ceiling, S3 computes 100.8 Wh. Battery unchanged; the clause is to be read and confirmed with the launch
  provider. Finding count 19 → 20 in the front matter and Appendix F. C8.22, C8.23.
- **V1-107, battery acceptance (missing).** New §8.1.4: supplier evidence, the project's own measurements, what JSC
  20793 Rev. D adds on the ISS route.
- **V1-108, incoming acceptance (missing).** New §8.1.3 and Table 8.2a; pointer from Ch. 4 Table 4.3. No supplier pin
  table. C8.21.
- **V1-109.** FlatSat motherboard sentences in §3.1.3, pointing to S6.
- **V1-110.** ISO 19683:2026 named in §3.3 as a document to obtain (preview only read).
- **V1-111.** The provider's advised thermal figures (−24 to +61 °C, 14 cycles) added to §10.3.1 beside the GEVS ones.
- **V1-112 (check).** To-be-confirmed marker on the GEVS Appendix B 30-minute RF figure in Ch. 15, with the 45-minute
  rule of the CubeSat specification and LSP-REQ-317.01 stated beside it.
- **V1-113.** Fine; no change.
- **Ruling 3, inhibit chain.** V1-DR-18's first option (Ch. 15, Appendix F) now places the three switches as the
  series chain does: two in the positive line and one in the return (V2 Chapter 10).
- **Scripts run.** `python3 ch08_electrical.py` (from `analysis/`): wrote `NUMBERS_ch08.md` and `out_v1b/ch08.json`;
  only the date and rows C8.20 to C8.23 differ. `python3 ch92_vcd_status.py --md`: counts unchanged (18 closed, 3
  launch site, 4 in orbit, 6 findings); R04 note added.
- **Records.** `NUMBERS.md` (C8.20 to C8.23 and a table of quoted values with reading status), `SOURCES.md` (seven
  entries, read by text extraction, to be checked against the PDFs). No French copy of this volume exists; English
  only. PDFs and `pdf/` not touched. REVIEW.md, PLAN.md and the per-chapter logs are dated records and were left.
- **To be confirmed before publication.** NASA-HDBK-4001A §5.2.5, §5.2.6, §5.2.8; ECSS-E-ST-20C §5.7.5; SpaceX guide
  §6.1 and Table 6-2; CP-6UCDS-1.0 §3.1.5; GEVS Appendix B §2.4.3; JSC 20793 Rev. D clauses; the four option sheets.

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **OBC hot limit.** Chapters 5 (bake worked example, inputs) and 7 (limit-set worked example, inputs): one sentence each stating that the `mcs/limits.yaml` values for 0x0406 disagree with `tcs.yaml`, which owns the limit at +50 / +60 °C (S2-DR-21). Worked numbers, NUMBERS rows and scripts unchanged.

# D4 — Changes

## 2026-12-01 — Planning pass (no chapters drafted)

- Read the drafting brief, the series README, O1 front and back matter, D1 Chapters 13–15, O1 Chapters 11 and 17 (records, NCR/ARB, lessons learned, anomaly method), the EOSAT-1 configs (`subsystems/*.yaml`, `fdir/`, `simulation.yaml`, `mission.yaml`, flight manual §§ on redundancy) and O1's `NUMBER_LOG.md`; loaded the systems-engineering, aerospace-phd-space-uk and aerospace-finalyear-space-uk skills and read the specified on-disk references.
- Wrote `PLAN.md`: 16 chapters in five parts plus appendices A–E (about 118 000 words), with outcomes, section outlines, EOSAT-1 worked examples and inputs, figures and scripts, problems, sources per chapter, the interface table for all volumes and eight open questions.
- Wrote `SOURCES.md`: 49 verified references (27 ECSS, 15 NASA/US government, 7 other), 4 closed further-reading items, and 22 needed items not yet verified because the session's web-search budget ran out (notably MIL-HDBK-217F, FIDES, NASA Fault Tree Handbook, NASA PRA guide, NIST/SEMATECH, AFSPCMAN 91-710, UN 38.3).
- Wrote `TOOLS.md`: existing `sim/` and `design/` modules used, and three proposed tools (`tools/c2o-rbd`, `tools/c2o-fmeca`, `tools/c2o-derate`) with validation benchmarks. Noted that `tools/TOOL_MAP.md` does not exist.
- Wrote `EOSAT1_EXTENSIONS.md` with nine proposed extensions (X1–X9).
- Wrote and ran `analysis/00_baseline_check.py`; results and checks in `NUMBERS.md` (H1–H6): EOSAT-1 $R(3\,\mathrm{y})$ = 0.830 (single string 0.629; Monte Carlo 0.8300 ± 0.0006); cold OBC pair 0.99917; GSFC Weibull first-year survival 0.251; Jacklin 2009–2016 failure fraction 0.426 [0.377, 0.476]; 63 V minimum ceramic capacitor rating on the 34.0 V worst bus; battery 360 kJ vs pressurant 764–1608 J.
- Findings for the editor: five ECSS standards cited by this volume were reissued in 2025 (Q-ST-60C Rev.4, Q-ST-60-13C Rev.2, Q-ST-60-15C Rev.1, Q-ST-80C Rev.2, E-ST-40C Rev.1); ECSS's 2023 training marks Q-HB-30-08 obsolete; SpaceCDF's `fmeca.py` uses a 1–5 S×O×D RPN scheme that differs from the ECSS-Q-ST-30-02C criticality number.

## 2026-12-01 — Chapter drafting passes (merged 2026-12-03)

Merged from `analysis/CHANGES_ch*.md` and `analysis/CHANGES_appendices_front_back.md` by the editorial review; the per-chapter files are kept. Provisional finding numbers in these logs map to the final IDs by Appendix F, Table F.3. Figure numbers of Chapters 11 and 12 were swapped by the review (Figure 11.1 is now the RHA flow, 11.2 the dose–depth plot; Figure 12.1 is now the galvanic chart, 12.2 the outgassing plot), so the logs' figure names refer to the drafting numbering.

### CHANGES — Chapter 1 (What product assurance is for)

*From `analysis/CHANGES_ch01.md`.*

#### 2026-12-01 — first drafting pass

- Wrote `chapters/01_what_pa_is_for.md` (≈7 500 words): §1.1 why PA (field record, Hitomi read through the JAXA report with slide references), §1.2 ECSS-Q branch and NASA equivalents (Tables 1.1, 1.2), §1.3 organising PA (ECSS-Q-ST-10C Rev.1 §5.1.1–5.2.6, Annexes A, D), §1.4 PA on a small team, §1.5 EOSAT-1 PA plan outline (Table 1.3 product tree, critical-item screen, ten-part outline, checks); summary; 8 problems with answers.
- Script `analysis/ch01_pa_plan.py`; data `analysis/data/pa_deliverables.yaml`; numbers in `NUMBERS_ch01.md`.
- Figures: `fig_d4_01_1_q_branch`, `fig_d4_01_2_pa_reviews`, `fig_d4_01_3_pa_org` (scripts in `figures/scripts/`, shared helper `d4_fig_common_ch01_04.py`).
- **Plan deviations.** (1) Figure numbers 1.2 and 1.3 swapped relative to PLAN.md (deliverables-vs-reviews is Fig 1.2, PA organisation Fig 1.3) so that figures appear in text order; PLAN.md should be updated. (2) §1.2.3 cites only the NASA documents verified in SOURCES.md; the NPD/NPR 8730 and 8739 families named in PLAN.md are not cited because they were not verified. (3) Added a short analysis script although PLAN.md says "none", so that the few computed numbers (Hitomi arithmetic, critical-item shares, deliverable counts) are traceable.
- **Open point recorded (not a new finding).** Manual 00 §4.3 vs 04 §2.2/08 OBDH-02 on OBC switchover: worked as D4-DR-02 in Chapter 3. Watchdog 10 s (manual) vs 30 s (config) noted as the known series-baseline mismatch (owner S6/S7).
- Sources: added `SOURCES_ch01.md` (ECSS-M-ST-80C, relying on D2's verification; ecss.nl was down at recheck). ECSS-Q-ST-10C Rev.1 and JAXA-HITOMI-2016 read in full.
- House-style pass: no prose em dashes; stock-word, reversal-frame, label-colon and closer checks run (`/tmp/stylecheck.py`, not committed) and fixed.

### CHANGES — Chapter 2 (Probability of failure: the reliability functions)

*From `analysis/CHANGES_ch02.md`.*

#### 2026-12-01 — first drafting pass

- Wrote `chapters/02_reliability_functions.md` (≈5 200 words): four functions and their relations; time base, duty cycle and dormant hazard; events on demand (§2.1.3, added); exponential, MTBF and FIT; Weibull; lognormal wear-out; bathtub and the CubeSat evidence; EOSAT-1 worked examples (OBC single unit, GSFC survival curve, S-band transmitter duty from `sim/tools/power_budget.py`, planning table as MTBF and R(3 y), Table 2.1); summary; 8 problems with answers.
- Script `analysis/ch02_distributions.py` (2A–2H, 2R); numbers in `NUMBERS_ch02.md`.
- Figures: `fig_d4_02_1_reliability_functions`, `fig_d4_02_2_bathtub` (constant branch = EOSAT-1 single-string prediction, wear-out branch illustrative), `fig_d4_02_3_obc_rt`.
- **Plan deviations.** (1) Analysis script named `ch02_distributions.py` (task instruction) instead of PLAN.md's `02_distributions.py`. (2) Added worked example on transmitter duty cycle using power_budget.py contact statistics. (3) Problem 7 uses the three Kaplan–Meier points of the GSFC report as real data instead of invented points; the fit gives β = 0.329, which the text discusses against the GSFC 0.54.
- **New source detail** (KAMINSKIY-GSFC-2015 KM values at 30/365/1000 d) recorded in `SOURCES_ch04.md` notes.
- No design-review finding in this chapter.

### CHANGES — Chapter 3 (Reliability block diagrams and redundancy)

*From `analysis/CHANGES_ch03.md`.*

#### 2026-12-01 — first drafting pass

- Wrote `chapters/03_rbd_redundancy.md` (≈7 200 words): mission-success definition and boundary; arrangements and their implementing FDIR mechanisms (Table 3.1); series/parallel and rare-event approximation; k-of-n and the wheel pyramid (Table 3.2); cold standby derivation, limits, coverage; one-shot events; β-factor CCF (Table 3.3); Monte Carlo; EOSAT-1 RBD (Table 3.4), contributions, sensitivities, magnetometer decision, one-wing power check (Table 3.5), UHF beacon lifeline; summary; 10 problems with answers.
- Scripts `analysis/ch03_rbd_eosat1.py` (importable module; 3A–3J) and `analysis/ch03_one_wing_power.py` (runs `sim/tools/power_budget.py` as an external program on the flying config and on a temporary copy with `wing_my_area_m2: 0.0`); data `analysis/data/ch03_power_budget.json`; numbers in `NUMBERS_ch03.md`. H1 and H2 of NUMBERS.md reproduced exactly.
- Figures: `fig_d4_03_1_rbd_eosat1`, `fig_d4_03_2_standby`, `fig_d4_03_3_coverage_ccf`, `fig_d4_03_4_pareto`.
- **Plan deviations.** (1) Figures 3.3 and 3.4 swapped relative to PLAN.md (coverage/CCF is 3.3, Pareto 3.4) to follow text order. (2) The RBD block list is reproduced in `ch03_rbd_eosat1.py` instead of a separate `analysis/eosat1_rbd.py`, to avoid a shared file written by several agents; other chapters may import `ch03_rbd_eosat1` (it has no side effects on import). (3) The one-wing estimate of PLAN.md (c) is replaced by the power_budget.py run: 27.67 W vs the 27.3 W estimate (+1.4 %). (4) UHF beacon lifeline includes the OBC pair, because `ttc.yaml` states the beacon carries HK SID 11.

##### Design-review findings (provisional numbers; the last agent of the volume renumbers)

- **D4-DR-01 — 1-of-2 solar wing assumption vs mission-success definition.** With one wing, worst-beta EOL generation is 27.67 W; margin ratio 1.208 nominal but 1.045 with planned imaging and 1.071 for manoeuvres, below the 1.10 design margin of power_budget.py. Counting wings 2-of-2 gives R(3 y) = 0.7972 < X1 (0.80); restoring needs per-wing deployment ≥ 0.9918. Options: degraded-imaging clause in mission success (recommended), 2-of-2 with deployment margin evidence, more array area (S3). Proposed X1 amendment in `EXTENSIONS_ch03.md`. Owners: D2 (requirement wording), S3 (power).
- **D4-DR-02 — OBC switchover authority inconsistent in the flight manual.** `00_mission_overview.md` §4.3: "ground command or FDIR after 3 watchdog resets"; `04_obdh.md` §2.2 and `08_fdir.md` OBDH-02: OBC stays in bootloader after 3 resets awaiting ground; unit switch is the ground command `OBC_SWITCH_UNIT`; `fdir.yaml` reboot_count > 4 raises an emergency without switching. RBD coverage c = 1 overstates the pair if switchover is ground-dependent (c = 0.90–0.99 → 0.99538–0.99879). Options: correct manual and model ground coverage (recommended), add autonomous bootloader switchover (study false-switch risk in the Ch. 5 HSIA), leave open (not acceptable past CDR). Owners: S6/S7 (OBC, FSW), O1 (procedures).

### CHANGES — Chapter 4 (Reliability prediction and its limits)

*From `analysis/CHANGES_ch04.md`.*

#### 2026-12-01 — first drafting pass

- Wrote `chapters/04_reliability_prediction.md` (≈6 350 words): why predict; data sources (MIL-HDBK-217F Notice 2, supplier/heritage/field, ECSS-Q-HB-30-08A status, C2O table vs SpaceCDF Tier-2 heritage chain); parts count and parts stress; Arrhenius temperature factor with EOSAT-1 worked example (Table 4.1); allocation, equal and ARINC (Table 4.2); prediction against the record (Jacklin with Wilson/Clopper–Pearson and significance test; GSFC survival; causes); EOSAT-1 gap, Bayesian gamma-Poisson update, when prediction is worth doing; summary; 8 problems with answers.
- Script `analysis/ch04_prediction.py` (4A–4H); numbers in `NUMBERS_ch04.md`.
- Figures: `fig_d4_04_1_allocation`, `fig_d4_04_2_jacklin`, `fig_d4_04_3_prediction_vs_field`.
- **Plan deviations.** (1) PLAN.md worked example (c), a parts-stress estimate for the EPS distribution board with handbook factors, is replaced by a temperature adjustment of the PDM planning rate with a physics-based Arrhenius factor and an activation-energy sensitivity: MIL-HDBK-217F Notice 2 was verified as a document (SOURCES_ch04.md) but its factor tables were not read, and FIDES remains unverified, so no handbook constants are used. (2) PLAN.md Fig 4.3 (failure attribution by subsystem) is replaced by an allocation figure, and the figures are renumbered in text order (4.1 allocation, 4.2 Jacklin, 4.3 prediction vs field): no verified open attribution data were available (the GSFC report defines categories without counts; the "Small Satellite Trending 2009–2018" item is unverified; the Langer–Bouwmeester full text could not be fetched). (3) Script named `ch04_prediction.py` (one script for prediction and field data) instead of `04_prediction.py` + `04_field_data.py`. (4) Problem 7 of PLAN.md (supplier MTBFs) dropped for lack of verified supplier data; replaced by the Arrhenius problem. Problem 6 (Alanazi–Straub) reworded as a 13-of-13 success-run problem because the survey's content was not read.
- **Source query.** Jacklin 2000–2008: 28.6 % of 139 is not an integer count; 40/140 gives exactly 28.6 %. Chapter uses 40/139 and flags it; check the report's table and correct SOURCES.md if n = 140.

##### Design-review finding (provisional number)

- **D4-DR-03 — basis of the reliability requirement X1.** R(3 y) ≥ 0.80 closes with 0.030 margin on unverified planning rates, under boundary assumptions each worth ~0.02 (Ch. 3 §3.8.3), at an unstated reference temperature (avionics at 60 °C would give 0.643–0.772 for Ea 0.5–0.3 eV); the field record is ~9× worse in one-year unreliability. Options: label X1 prediction-basis in the requirement text; add process requirements (functional test hours, Ch. 7; screening of critical items, Ch. 9; workmanship certification, Ch. 13); replace planning rates for the six dominant blocks with supplier/heritage data before PDR and use S2 temperatures. Recommendation: all three. Proposed X2 reference-temperature note in `EXTENSIONS_ch04.md`. Owners: D4 (PA plan), D2 (requirement), S2 (temperatures).

### CHANGES — Chapter 5 (drafting pass 2026-12-01)

*From `analysis/CHANGES_ch05.md`.*

- Wrote `chapters/05_fmeca.md` (≈8 400 words incl. tables; 10 problems with answers), `analysis/ch05_fmeca.py`, `analysis/NUMBERS_ch05.md`, `analysis/EXTENSIONS_ch05.md`, figures `fig_d4_05_1_fmeca_flow`, `fig_d4_05_2_cascade`, `fig_d4_05_3_crit_matrix` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).
- Verified the content of ECSS-Q-ST-30-02C (severity Table 4-1, SN Table 5-1, PN Table 5-2, CN = SN × PN, critical-item rules 4.3a/5.3a, process FMECA DN and clause 8.4 criteria, HSIA clause 7, worksheet Annex B) by fetching the standard PDF from ecss.nl on 2026-12-01. No new reference keys.
- Plan deviations: script named `ch05_fmeca.py` (plan: `05_fmeca_eosat1.py`); worksheet data embedded in the script instead of `analysis/data/eosat1_fmeca.yaml`; figure order changed (cascade is Fig 5.2, criticality matrix Fig 5.3); the C2O FMECA tool does not exist, so the chapter's script performs the traceability check. PLAN.md not edited (outside this agent's files): the editor should update the figure list and script name.
- Design-review findings (provisional numbers; last agent renumbers):
  - **D4-DR-51** OBC switchover logic: mission overview (switch after 3 WD resets), OBDH manual (stay in bootloader), `fdir.yaml` (`reboot_count > 4` → emergency) and the simulator (switch by command only) disagree; `obdh.reboot_count` is cumulative and cleared only by ground command. Options in §5.7.5.
  - **D4-DR-52** Non-switchable `obc`/`ttc_rx` lines: OC thresholds defined in `simulation.yaml` but not applied by the model; no protection against propagation defined. Category 1 (propagation). Options in §5.7.5.
  - **D4-DR-53** Magnetometer: single string, no on-board detection, mounted on a deployed boom absent from the Chapter 3 RBD. Options in §5.7.5.
- Other observations: `ttc_basic.py` labels the S-band patch deployment failure "UHF antenna deployment failure" (label mismatch, for S8/O1); OBC overtemperature limits differ across `fdir.yaml` (65 °C), S12 (60 °C) and manual TCS-02 (70 °C) (S2 owns the OBC limit finding per series baseline).
- Shorted-cell threshold effect (7S: EPS safe at 79.8 % SoC) quoted as an S3-owned finding, not re-raised.

### CHANGES — Chapter 6 (drafting pass 2026-12-01)

*From `analysis/CHANGES_ch06.md`.*

- Wrote `chapters/06_fault_tree_analysis.md` (≈5 900 words; 9 problems with answers), `analysis/ch06_fta.py`, `analysis/NUMBERS_ch06.md`, figures `fig_d4_06_1_ft_cmd_link`, `fig_d4_06_2_rare_event`, `fig_d4_06_3_ccf_coverage` (Fig 6.3 added to the plan's two).
- Sources: only keys in SOURCES.md. The ECSS-L2-Q40-2023 slides were read on 2026-12-01 (failure-tolerance rules, CCF counted as single failure, hazard-control precedence); SOURCES.md listed them as "not yet read". NASA Fault Tree Handbook remains unverified and is not cited.
- Plan deviations: tree data embedded in the script (plan: `analysis/data/ft_cmd_link.yaml`); the RBD cross-check is to 2e-17 (static) and exact identity (dynamic) rather than "4 significant figures"; UHF beacon and patch release explicitly excluded with reasons (beacon is TX-only; stowed patch −6 dB against S8's 39.7 dB uplink margin, with S8's open question on the manual's "> 6 dB" noted).
- Design-review finding (provisional): **D4-DR-61** OBC A/B and PDM A/B switchovers need ground commands that the primary's failure prevents from being executed (OBC) or received (PDM, if non-switchable lines run through the failed path). Command-link loss by 3 y rises from 0.00251 to 0.05884. Options: autonomous OBC switch, hardware-decoded commands, diode-ORed non-switchable lines, or accept and correct the RBD. Affects H1 (Chapter 3 RBD credits perfect switching) — editor to coordinate with the Chapter 3 author.
- Monte Carlo of the baseline is −1.8σ from the closed form with the chosen seed; three further seeds scatter on both sides (reported in the text).

### CHANGES — Chapter 7 (drafting pass 2026-12-01)

*From `analysis/CHANGES_ch07.md`.*

- Wrote `chapters/07_life_testing.md` (≈5 200 words; 9 problems with answers), `analysis/ch07_life_test.py` (one script for the plan's three: `07_weibull_fit.py`, `07_demo_test.py`, `07_test_time.py`), `analysis/NUMBERS_ch07.md`, `analysis/EXTENSIONS_ch07.md`, figures `fig_d4_07_1_success_run`, `fig_d4_07_2_weibull_plot`, `fig_d4_07_3_test_hours` (plan order of 7.1/7.2 swapped to match first citation).
- Sources: KAMINSKIY-GSFC-2015, LANGER-BOUWMEESTER-2016, LANGER-ET-AL-2017 (cited only for its existence and aim; the full text was not available, so its method is not used), ECSS-Q-ST-30C-R1. NIST/SEMATECH and GEVS not verified and not cited; statistical results derived from first principles.
- Plan deviation: worked example (c) uses this chapter's own equivalent-age conditional-Weibull model with a stated test effectiveness k instead of the Langer et al. (2017) Bayesian approach, because that paper's content could not be checked. Result: 500 h at k = 0.5 moves first-month survival 0.699 → 0.804; 0.95 needs >12 000 h even at k = 1, i.e. not reachable by test hours.
- No design-review finding. Observation for V1: a 20-deployment qualification campaign demonstrates R ≥ 0.891 at 90 %, below the 0.98 RBD planning value (the RBD value rests on heritage and margins, not test).

### CHANGES — Chapter 8 (drafting pass 2026-12-01)

*From `analysis/CHANGES_ch08.md`.*

- Wrote `chapters/08_safety.md` (≈5 900 words; 8 problems with answers), `analysis/ch08_safety.py`, `analysis/NUMBERS_ch08.md`, figures `fig_d4_08_1_precedence`, `fig_d4_08_2_tank_energy`, `fig_d4_08_3_inhibits` (plan order of 8.2/8.3 swapped to match first citation).
- Sources: CDS-R14.1 content read on 2026-12-01 (clauses 2.1.3, 2.1.4 propulsion three inhibits, 2.1.5 note, 2.1.6, 2.1.7, 2.3.1, 2.3.2/2.3.2.2, 2.3.5/2.3.5.2, 2.3.6, 2.3.7/2.3.7.2 timer not an inhibit, 2.3.8, 2.4.3.1, 2.4.4, 2.4.5/2.4.5.1); ECSS-L2-Q40-2023 read (precedence, fault tolerance, hazard-report fields, SDP contents). AFSPCMAN 91-710, UN 38.3, JSC-20793 and LSP-REQ-317 remain unverified and are named only where the CDS names them, with no content drawn. SOURCES.md should add CDS 2.1.3/2.1.4/2.3.7.2/2.4.4/2.4.5 to the CDS "supports" column and mark ECSS-L2-Q40-2023 as read.
- Plan deviation: no hazardous-severity "marginal/negligible" scale is quoted (only the catastrophic and critical safety definitions were verified).
- Design-review finding (provisional): **D4-DR-81** UHF beacon RF inhibits: on the non-switchable `ttc_rx` line with `beacon_tx_on` default true, the beacon has two hardware inhibits in the dispenser (X8's two deployment switches) against CDS 2.3.7's three (timer excluded by 2.3.7.2). Options: third deployment switch; beacon on its own switchable line held off until the 45-minute mark; hardware transmit-enable. Linked to the series-baseline finding (V1/V2) that the 30-minute separation timer precedes the CDS 45-minute RF rule.
- Recommendation for X8: list the UHF beacon explicitly in the RF inhibit chain (X8 currently counts the `ttc_tx` default as the third RF inhibit, which does not apply to the beacon).

### D4 — Changes, Chapter 9 drafting pass (2026-12-01)

*From `analysis/CHANGES_ch09.md`.*

- Wrote `chapters/09_eee_parts.md` (Chapter 9, EEE parts: selection, grades and COTS), about 6 200 words: outcomes and sections as PLAN.md §9.1–9.7, worked example (PDM DCL check), 2 figures, 2 tables, summary, 8 problems with answers.
- Scripts: `analysis/ch09_parts.py` (part level/risk class, DCL policy check, Arrhenius activation energy implied by the EEE-INST-002 PEM burn-in table with least-squares second method, PDM lot common-cause comparison, ECSS pure-tin power-function check). Data: `analysis/data/ch09_pdm_dcl.yaml`. Figures: `figures/scripts/fig_d4_09_1_part_levels.py`, `fig_d4_09_2_cots_flow.py` (style module `style_ch09_12.py`) → `figures/out/*.png` at 200 dpi.
- Numbers in `analysis/NUMBERS_ch09.md`; new sources in `analysis/SOURCES_ch09.md` (TI product pages, GR712RC page); extensions note in `analysis/EXTENSIONS_ch09.md`.
- Plan deviations: the planned `09_dcl_check.py` is `ch09_parts.py` (naming per drafting instruction). MSFC grades kept as a subsection. Problem 9.5 (cost of Level 2 vs 3) became a screening-effort comparison because no open cost data were verified.
- Findings: none raised to design-review level; the DCL check result (18 of 90 parts below the X5 Level 2 policy; one unselected part) is presented as a parts-control-board action list.
- House-style pass done (reversal frames, announced counts, stock words, dashes).

### D4 — Changes, Chapter 10 drafting pass (2026-12-01)

*From `analysis/CHANGES_ch10.md`.*

- Wrote `chapters/10_derating_wca.md` (Chapter 10, Derating, part stress and worst-case analysis), about 6 400 words: §10.1–10.6, worked examples (a) bus ceramic capacitor (H5 reproduced, ECSS comparison), (b) GR712RC junction temperature, (c) battery heater circuit, plus all nine lines against their trips and (d) WCA of the bus-voltage telemetry by EVA, RSS and Monte Carlo; 3 figures, 2 tables, 8 problems with answers.
- Scripts: `analysis/ch10_derating.py`, `analysis/ch10_wca.py` (writes `analysis/data/ch10_wca_samples.npy` for Fig 10.3). Figures: `fig_d4_10_1_derating_curves.py`, `fig_d4_10_2_bus_envelope.py`, `fig_d4_10_3_wca.py`.
- The C2O derating checker proposed in TOOLS.md (`tools/c2o-derate`) does not exist (`tools/TOOL_MAP.md` lists no built tool), so the checks are computed by the chapter scripts.
- **Design-review finding D4-DR-91 (provisional):** `aocs_safe_v` 26.1 V and `cascade_v` 25.9 V are 0.2 V apart while a realistic bus-voltage telemetry chain has ±0.25 V worst-case error (±2.6 % SoC). Options and recommendation in §10.4.3. Owner S3 with D4.
- Observation for Chapter 13 / S3: `obc`, `ttc_rx` and `payload` overcurrent trips are 9.3, 5.6 and 12.7 times nominal at 28 V, not the ~150 % stated in the `simulation.yaml` comment (Table 10.2). Chapter 13 owns the wire-protection consequence; Chapter 11 uses it in D4-DR-93.
- Overlap note: Chapter 13's `ch13_harness.py` (another agent) also computes line currents; Chapter 10's Table 10.2 uses shed levels as the worst-case voltage for constant-power loads. The editor should check that the two tables agree in method.
- House-style pass done.

### D4 — Changes, Chapter 11 drafting pass (2026-12-01)

*From `analysis/CHANGES_ch11.md`.*

- Wrote `chapters/11_radiation_hardness_assurance.md` (Chapter 11), about 6 300 words: §11.1–11.5; worked examples (a) dose bracket, (b) RDMs, (c) SEL detectability, (d) EDAC scrubbing, (e) SEFI and the reboot counter; 2 figures, 1 table, 8 problems with answers.
- Script: `analysis/ch11_rha.py`, which uses the SpaceCDF screening model `spacecdf_common.physics.radiation.estimate_radiation` (MIT) as the Phase A tool, cross-checked against ALENA2022 and STEINER2025. Figures: `fig_d4_11_1_dose_depth.py`, `fig_d4_11_2_rha_flow.py`.
- **Plan deviations:** D3's dose–depth table does not exist yet, so the planned `11_rdm.py` from D3 output was replaced by a bracket (screening model and published points). The planned `11_see_rate.py` figure-of-merit estimate was not done: no verified open source for the FOM constants was available within the search budget; the SEE work is done parametrically over the uncertainty range instead. Shielding follows the series baseline (2.5 mm) instead of X9 (2 mm); see EXTENSIONS_ch11.md.
- **Design-review findings (provisional numbers):**
  - D4-DR-92: D3 proposed X-4 COTS level 20 krad(Si) gives RDM 1.197 < 1.2 (ECSS MRDM) against the upper-bound dose 16.71 krad(Si); closes if D3's computed 3-y dose behind 2.5 mm is ≤ 10 krad(Si). Owners D3, D4.
  - D4-DR-93: PDM line overcurrent trips cannot detect SEL behind converters (0.040 A against 2.309 A headroom on the payload line). Owners unit designers, S6, D4.
  - D4-DR-94: `fdir.yaml` rule `obdh.reboot_count > 4 → spacecraft_emergency` counts lifetime reboots; P(emergency within 3 y) = 0.984 at one SEFI reboot per 100 days. Owners S7, O1, D4. Coordinate with Chapter 5 (HSIA problem on the same rule).
- House-style pass done.

### D4 — Changes, Chapter 12 drafting pass (2026-12-01)

*From `analysis/CHANGES_ch12.md`.*

- Wrote `chapters/12_materials_processes.md` (Chapter 12, Materials, mechanical parts and processes), about 5 600 words: §12.1–12.6; worked example screening 15 payload-compartment materials with real GSFC database records against CDS and ECSS limits, condensable inventory, decontamination requirements; 2 figures, 1 table, 8 problems with answers.
- Script: `analysis/ch12_materials.py`; data `analysis/data/ch12_eosat1_dml.yaml` (record IDs kept) and `analysis/data/ch12_galvanic_subset.json`. Figures: `fig_d4_12_1_outgassing.py`, `fig_d4_12_2_galvanic.py`.
- Plan deviations: the galvanic figure uses ECSS-Q-ST-70C Rev.2 Table 5-1 (a subset of 8 metal families) as its verified source, which resolves the "data source to be verified" note in PLAN.md. The planned `12_dml_check.py` is `ch12_materials.py`. A contamination deposit prediction was deliberately not made, because ECSS-Q-ST-70-02C cl. 5.1d forbids using screening data for predictions; the chapter ranks the condensable inventory instead.
- **Design-review finding D4-DR-95 (provisional):** the radiator white (nearest record GSFC32464, RML 4.09 %) and baffle black (GSFC33016, RML 1.32 %) named in `tcs.yaml` fail both CDS and ECSS mass-loss screens; options in §12.6.2. Owners S2, P1, D4.
- House-style pass done.

### Chapter 13 — changes log

*From `analysis/CHANGES_ch13.md`.*

#### 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/13_workmanship.md` (≈7 900 words; 10 problems with answers): §13.1 workmanship as a reliability driver (Swartwout 2013 causes), §13.2 soldering (ECSS-Q-ST-70-61C facility, alloys, gold, inspection 4–10× / ≥ 20×, defects, rework), §13.3 crimping and harness (ECSS-Q-ST-70-26C Rev.1 tool control, 75 % pull test, success-run limits of a 3-sample test, MSFC-STD-3012A wire and bundle derating), §13.4 polymerics, §13.5 ESD, §13.6 training and certification on a small team, §13.7 EOSAT-1 PDM harness worked example and inspection checklist.
- Script `analysis/ch13_harness.py`; numbers in `NUMBERS_ch13.md`; sources read listed in `SOURCES_ch13.md` (no new keys).
- Figures: `fig_d4_13_1_joints`, `fig_d4_13_2_crimp`, `fig_d4_13_3_trip_coordination` (13.3 added to the plan's two).
- **Plan deviations.** (1) The plan's "current at 24.0 V minimum OCV" became the Chapter 10 worst-case convention (constant-power loads at their load-shed level, heaters at the 34.0 V OV flag) so that Tables 10.2 and 13.4 agree line by line; the script reproduces `ch10_derating.py` exactly. (2) Crimp pull-force data source (plan: "to be verified") resolved: ECSS-Q-ST-70-26C Rev.1 Table B-1 (typical values) and cl. 5.4.3.2. (3) Wire derating taken from MSFC-STD-3012A (already in SOURCES.md); the ECSS-Q-ST-30-11C Rev.2 wire table was not read.
- **Design-review finding D4-DR-13** (final number; provisional P13A): the payload line's 2.5 A trip exceeds the derated 24 AWG bundle current (2.35 A at 200 °C, 1.53 A at 150 °C); trip/load ratios 1.60–12.73 against the config comment's "about 150 %". The OBC line's 2.0 A threshold is not enforced at all by `eps_basic.py` (non-switchable lines), which is D4-DR-04 (Chapter 5); SEL visibility on the payload line is D4-DR-10 (Chapter 11). Options and recommendation in §13.7.6. Owner S3 with D4.
- Observation for S3: a resistive heater rated 8 W at 28.8 V dissipates 11.15 W at 34.0 V; the simulator bills a constant 8 W.
- House-style pass: reversal frames, label colons, closers, stock words and dashes checked with a script and by reading; fixed.

### Chapter 14 — changes log

*From `analysis/CHANGES_ch14.md`.*

#### 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/14_software_pa.md` (≈6 700 words; 8 problems with answers): software as a failure source and configuration data as configurable code (ECSS-Q-ST-80C Rev.2 cl. 3.2.6, 6.2.6.6); Hitomi parameter chain from the JAXA report §5.1.4; Q-ST-80C Rev.2 / E-ST-40C Rev.1 structure; Table D-1 category logic with compensating provisions; E-ST-40C Rev.1 coverage table; verification evidence; single-source pattern and an eight-step upload chain; software problem reports and metrics; EOSAT-1 S19 correction history as a nonconformance record; EOSAT-1 category assignment, FDIR table audit, verification plan and SPAP summary.
- Script `analysis/ch14_sw_audit.py`; numbers in `NUMBERS_ch14.md`; new source NASA-STD-8739.8B verified (`SOURCES_ch14.md`, moves a SOURCES.md §C item to verified); amendment to X6 in `EXTENSIONS_ch14.md`.
- Figures: `fig_d4_14_1_sw_category`, `fig_d4_14_2_upload_chain`, `fig_d4_14_3_s19_history` (14.3 added).
- **Plan deviations.** (1) `14_fdir_table_audit.py` became `ch14_sw_audit.py` and also audits the S19 table and the OBCPs. (2) X6 assignment refined (OBCP 2 and S19 rules 8001–8006 to category B).
- **Design-review findings** (final numbers): **D4-DR-14** OBCP 2 and S19 propulsion rules are compensating provisions → category B under Table D-1 (provisional P14A); **D4-DR-15** S19 rules 1001 and 2004 keep triggers that contradict their descriptions (provisional P14B). Owners S7, O1.
- House-style pass done.

### Chapter 15 — changes log

*From `analysis/CHANGES_ch15.md`.*

#### 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/15_nonconformances_records.md` (≈6 700 words; 8 problems with answers): NCR process of ECSS-Q-ST-10-09C Rev.1 (detection, Annex A fields, internal/customer NRB, major/minor, five dispositions, corrective/preventive action, close-out, NCTS); critical items (ECSS-Q-ST-10-04C Annex C, lifecycle PDR→AR, retention rationale); alerts (Q-ST-10C Rev.1 cl. 5.2.9); lessons learned (NASA OIG IG-12-012 with Wilson intervals); OTS items (Q-ST-20-10C); logbook and EIDP (Q-ST-20C Rev.2 Annex B); link to O1; EOSAT-1 NCRs from the configuration history (battery heater thermostat; `wheels_enabled` latch) and the 20-item CIL with burn-down.
- Script `analysis/ch15_ncr_cil.py` (imports `ch05_fmeca.py` so the CIL follows the FMECA); numbers in `NUMBERS_ch15.md`; sources read in `SOURCES_ch15.md` (no new keys).
- Figures: `fig_d4_15_1_ncr_lifecycle`, `fig_d4_15_2_cil_burndown`.
- **Plan deviations.** (1) `analysis/data/eosat1_cil.yaml` not created (the CIL is built in the script from the Chapter 5 worksheet, avoiding a second copy). (2) Three CIL candidates added beyond the FMECA (Ch 13 harness item, battery and wheel limited life). (3) The NCRs are presented as illustrative flatsat NCRs; dates and people are not given.
- No new design-review finding.
- House-style pass done.

### Chapter 16 — changes log

*From `analysis/CHANGES_ch16.md`.*

#### 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/16_tailoring_cubesats.md` (≈6 000 words; 8 problems with answers): census and survival evidence (Swartwout 2013 read in full; Jacklin, Kaminskiy, Villela, Langer & Bouwmeester from SOURCES.md), limits of the evidence with Wilson intervals and a two-proportion test, what to keep and drop, the redundancy-or-test trade on EOSAT-1, SSRI, the tailoring matrix for all ECSS-Q standards used, and eight tailored PA requirements.
- Script `analysis/ch16_redundancy_vs_test.py` (imports the Chapter 7 test-hours model and asserts it reproduces it); numbers in `NUMBERS_ch16.md`.
- Figures: `fig_d4_16_1_census`, `fig_d4_16_2_redundancy_vs_test`.
- **Assumption A16-1** (composite measure): field Weibull × ratio of RBD reliabilities. Result: a second magnetometer equals about 11 h of powered system test at k = 0.5; all EOSAT-1 redundancy equals about 1 062 h. The text flags that the small-hour region sits where the β < 1 hazard is unbounded.
- **Finding:** the chapter's provisional P16A duplicated Chapter 4's provisional D4-DR-03; merged as **D4-DR-03** (final), which Chapter 16 quantifies and turns into requirement PA-03 (500 h powered system test plus an end-to-end run from bootloader start). PA-06 implements D4-DR-13.
- **Plan deviation.** The Langer et al. (2017) Bayesian method is cited for existence only (full text not checked), consistent with Chapter 7.
- House-style pass done.

### Front matter, appendices and back matter — changes log

*From `analysis/CHANGES_appendices_front_back.md`.*

#### 2026-12-01 — drafting pass (last agent of the volume)

- Waited for Chapters 1–12 (all present by 16:44), read their CHANGES files and design-review findings, and aligned Chapters 13–16 with them (Chapter 10 line-current convention; Chapter 7 test-effectiveness model; Chapter 5 critical items and finding on non-switchable lines; Chapter 11 SEL finding; Chapter 4 finding on X1).
- `00_front_matter.md`: title page, preface (audience, argument, what the reader does, organisation, EOSAT-1, extensions, findings, numbers and sources, conventions), "Using this book with the C2O tools" (simulator data and tools, SpaceCDF, the planned `tools/dependability` T13, running the scripts). Subtitle chosen for this edition: "An Open Textbook on Dependability, Safety and Quality for Small Spacecraft" (series.yaml has no D4 entry yet; AUTHOR TBC).
- Appendices: A reliability mathematics with tables from `chA_tables.py`; B FMECA worksheet summary and CIL generated by `chB_fmeca_table.py` from the Chapter 5 and 15 scripts; C 20 validation cases run by `chC_validation.py` (all pass); D templates (PA plan, NCR, declared lists, CI sheet, OTS dossier, SPR); E glossary and acronyms; F register of design-review findings with final IDs and the provisional-to-final map.
- Plan deviation: Appendix F (findings register) added to the plan's A–E. File numbering 91–96.
- `99_back_matter.md` modelled on O1's: About This Book, Licence, Acknowledgement of Generative AI, Colophon (no cover script exists for D4 yet, so the colophon does not describe one).

##### Findings renumbering (final IDs D4-DR-01 to D4-DR-15)

Provisional → final: 01→01; 02 and 51→02 (merged, same OBC switchover problem); 03 and P16A→03 (merged); 52→04; 53→05; 61→06; 81→07; 91→08; 92→09; 93→10; 94→11; 95→12; P13A→13; P14A→14; P14B→15. Chapters 13–16 and the appendices use the final IDs. **Chapters 1–12 still carry provisional IDs** (this agent may not edit them): the editor should apply Table F.3. Chapter 5's text cites D4-DR-52 in the FMECA row EPS-07; Appendix B prints it as D4-DR-04.

##### Items for the editor

- Chapter title capitalisation is inconsistent (Chapters 9–12 use sentence case; others title case).
- X9 (2 mm) is superseded by the series baseline 2.5 mm (Chapter 11's EXTENSIONS note); the front matter states 2.5 mm.
- Chapter 4 queries Jacklin's 2000–2008 count (40/139 vs 40/140); Chapter 16 uses 40/139 (0.288) and quotes the published 28.6 %.
- EEE-INST-002's SOURCES.md URL serves only the 24-page Addendum 1.


## 2026-12-03 — Editorial review and integration

Independent review against the drafting brief and the series baseline; full log in `REVIEW.md`.

- Reran all 22 analysis and 44 figure scripts from a clean shell (all pass). Fixed: one script wrote a scratch config copy outside the volume (`ch03_one_wing_power.py`); module-level `--json` handling broke `--json` for three importing scripts; bytecode writes outside the volume prevented; cut-set print order made deterministic.
- Numbers: 1 509 decimal values matched against script output; five text corrections (Ch 3 Fig 3.2 caption, Ch 4 summary, Ch 10 hand check and summary, Ch 4 Jacklin counts). Added `analysis/review_independent_checks.py` (21 independent recomputations, all agree), 3G coverage-zero case in `ch03_rbd_eosat1.py` and a Table 3 sensitivity in `ch04_prediction.py`.
- Consistency: Chapter 3/6 contradiction on OBC switchover coverage reconciled (R(3 y) 0.783 with zero coverage, below X1); Figures 11.1/11.2 and 12.1/12.2 renumbered and files renamed to follow first reference; 16 uncited tables given text references; Chapters 9–12 titles in title case.
- Findings: final IDs D4-DR-01 to D4-DR-15 applied throughout; no provisional ID remains.
- Merged the per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files into the volume files (per-chapter files kept); X9 superseded by the series baseline; PLAN.md given an "As written" section.
- Sources: ECSS-M-ST-80C re-verified; Jacklin Table 3 read (40/139 and 160/383); EEE-INST-002 base document record added; ECSS-L2-Q40-2023 marked read. No citation removed.
- House style: eleven sentences rewritten; `\text{}` replaced by `\mathrm{}` in six equations; reader-facing pointers to drafting logs replaced.


## 2026-12-04 — Iodine propulsion baseline (partial revision)

- `analysis/00_baseline_check.py` (H6) and `analysis/ch08_safety.py` (b): the former LMP-103S tank values (560 cm³, 0.400 kg, 1240 kg/m³, 22.0 / 9.33 bar) are held as constants `FORMER_TANK`; no retired key is read. Reran both; tank outputs unchanged. `ch08_safety.py` (c): the propulsion inhibit list is now the line switch, reservoir heater and PPU high-voltage enable besides the two deployment switches; three counted until S5-DR-14 shows the heater and HV enable independent (former list counted five, including the two parallel latch valves).
- `analysis/ch13_harness.py` and `analysis/ch10_derating.py` rerun (they already read the 82 W line): prop 3.142 A at 26.1 V, 2.929 A at 28 V, trip 4.0 A, ratios 1.37 and 1.27; 2.06 of the 150 °C 24 AWG rating; all lines 6.04 A at 24 V.
- Chapter 8: hazard list (HZ-03 tank rupture retired, HZ-04 iodine release, HZ-05 controls, HZ-08 reservoir heater and grid voltage), Table 8.2 propulsion inhibits, §8.5.1 and §8.5.2 (former tank and LMP-103S kept as worked examples), safety data package items 1 and 5, summary.
- Chapter 10: Table row and margin paragraph for the 82 W line. Chapter 13: Table 13.4 prop row, load-against-wire and trip paragraphs, bound; new finding D4-DR-16 (Appendix F): one 24 AWG pair cannot carry the line, the trip exceeds the wire rating, and the PDM input is about 1.19 of the J1 rating with every line on (from the design note's PCB-tool case; not recomputed in D4).
- Figure 13.3 rerun with the 82 W line.
- Second pass (2026-12-04): Figure 8.2 caption (former tank labelled); Table 8.3 (no pressure system, iodine declared, former tank row in italics); §8.5.1 battery/tank comparison; problems and answers 8.1, 8.3, 8.5. FMECA rows PROP-01/02 now describe the iodine reservoir and its heater (`analysis/ch05_fmeca.py`, as `tools/dependability` eosat1_fmeca.yaml; scores unchanged: CN 6 and 4, RPN 9 and 5), Chapter 5 Table and text, Appendix B Tables B.1 and B.2 regenerated (`chB_fmeca_table.py`), close-out routes in `ch15_ncr_cil.py`. Chapter 1 product table, Chapter 13 harness inputs (82 W line, trips to 4.0 A), front matter. Chapter 9 (EEE parts) has no propulsion passage; nothing to change. Draft PDF rebuilt 2026-12-04.

## 2026-12-15 — GenCube review applied (owner rulings of 15 December 2026)

Findings of `15a_books_D1_D2_D3_D4.md` applied to D4. English only; no French copy exists yet.

- **Legal notice** in the front matter (`# Notice`, between the `legal-notice:v1` markers).
- **Inhibit chain brought into line with V2 and the series baseline (ruling 3).** X8 is now three separation
  switches, SW-A and SW-B in the positive line and SW-C in the return, with the RBF pin in series (was two switches
  in the positive line). §8.3.2, §8.7.2, Table 8.2, Figure 8.3 (script and image), `ch08_safety.py` audit, X8 in
  EOSAT1_EXTENSIONS, NUMBERS. The UHF beacon now meets the count with three; **D4-DR-07 restated** (no barrier of
  another kind behind the switches; common cause per V2-DR-08). New §8.3.3, inhibits when the power system is
  bought.
- **100 Wh statement corrected (ruling 5).** §8.4.2 no longer says the figure "sets no limit on CubeSats": the 6U
  specification's clause is to be read and confirmed with the launch provider. Nameplate 100.8 Wh by S3's
  arithmetic; new finding **D4-DR-19**; battery not changed. JSC 20793 Rev D acceptance items and the 80 Wh trigger
  added.
- **Radiation dose restated on D3's computed values.** New §11.2.6 and Table 11.2 (6.82, 2.91 and 10.6 krad(Si);
  margins 2.93, 6.88 and 1.88 for a 20 krad(Si) part); **D4-DR-09 restated**: the level is confirmed at 2.5 mm and
  the open part moves to the 1.88 mm minimum of D3-DR-02. `ch11_rha.py` reads D3's result files. The bracket of
  §11.2.4 is kept as the method. §11.4 gains the bought board with a vendor statement.
- **Two supply-voltage findings.** §10.6 item 6 (unit-level rating); new findings **D4-DR-17** (thruster 12–28 V)
  and **D4-DR-18** (S-band transceiver 11–28 V); `ch10_derating.py` computes the ratios (1.214, 1.200, 1.029). No
  design fix. Summary of Chapter 10 corrected from 1.49 to 1.27 for the smallest trip margin.
- **New sections.** §5.3.1 FMECA of a bought unit (Table 5.3a, two example rows outside the 27-row worksheet);
  §13.8 grounding and bonding as product assurance; §15.5.1 incoming inspection and acceptance of a catalogue
  board; §12.5.4 materials a launch provider prohibits; §12.2 paragraph on the DML line of a bought board;
  Appendix D.5 dossier fields extended.
- **Stale monopropellant wording.** §8.2.1 energy list, the PA plan outline of §1.5, Table 16.3 safety row, the
  front-matter extension list and the S19 rule description in §14.7.2 (now as `s19_rules.yaml`).
- **Tools.** Front matter and TOOLS.md: `tools/dependability` exists. Findings count in the front matter corrected
  (nineteen). NUMBERS rows that still gave 1.49 and 1.60 for the propulsion line corrected to 1.27 and 1.37;
  Appendix F D4-DR-13 text corrected to 1.37–12.73.
- **§12.6.2** the mass-loss criterion of the launch provider (TML or RML) marked to be confirmed; on RML the two
  CDS-only failures need no waiver.
- **To be confirmed (SOURCES.md section C2).** 6U specification clause 3.1.5 and which document the dispenser
  provider invokes; JSC 20793; NASA-STD-4003A; the ECSS-E-ST-20-07C Rev.2 bonding values (from a 2021 draft); the
  thruster and transceiver input ranges; the rideshare guide's materials clause and mass-loss criterion; the
  station deployer's negative-leg inhibit; vendor option-sheet statements.
- **Scripts run.** `analysis/ch08_safety.py`, `analysis/ch10_derating.py`, `analysis/ch11_rha.py` (each under 1 s);
  `figures/scripts/fig_d4_08_3_inhibits.py`. Not rerun: the other scripts and figures; `review_independent_checks.py`.
- Not done: Figures 11.2 and 10.2 were not redrawn with D3's doses or the unit ranges; Appendix B's worksheet and
  the tailoring matrix of Chapter 16 were not extended (D4-29: no fleet text, by ruling).

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **OBC hot limit.** §10.3.2: one sentence stating that `fdir.yaml` (65 °C) and `mcs/limits.yaml` (yellow +60, red +70 °C) disagree with `tcs.yaml`, which owns the OBC hot limit by the ruling (S2-DR-21). The chapter already used the `tcs.yaml` bands; no number changed.

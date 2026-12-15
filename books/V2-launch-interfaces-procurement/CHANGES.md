# V2 — Changes

## 2026-12-01 — Research plan (pass 0)

- Read `books/kit/DRAFTING_BRIEF.md`, `books/README.md`, O1 front and back matter, O1 ch. 12 and 14, D1 ch. 12 and
  16, the EOSAT-1 configs (`geometry.yaml`, `mission.yaml`, `orbit.yaml`, `simulation.yaml`,
  `subsystems/eps.yaml`, `prop.yaml`, `ttc.yaml`, `aocs.yaml`, `fdir.yaml`), `manual/00_mission_overview.md`,
  `manual/09_leop.md`, `engine.py` phase logic, and O1 `NUMBER_LOG.md`. Loaded the systems-engineering,
  aerospace-phd-space-uk and aerospace-finalyear-space-uk skills and read the requested reference files.
- Wrote `PLAN.md` (14 chapters, 5 appendices, about 113 500 words; interfaces with all volumes; 8 open questions).
- Wrote `SOURCES.md`: 49 references verified by direct fetch on 2026-12-01, plus a pending list (LSP-REQ-317.01,
  AFSPCMAN 91-710, JSC 20793, UN 38.3, NRCSD IDD, CSD data sheet, several ECSS pages during an ecss.nl outage).
  The shared WebSearch budget was exhausted before this pass began, so no search-engine queries were made.
- Wrote `TOOLS.md` (simulator modules reused; proposed `tools/launchkit/` with four modules and benchmarks).
  `tools/TOOL_MAP.md` does not exist yet.
- Wrote `EOSAT1_EXTENSIONS.md` (X1–X10), including two config discrepancies found (initial SoC 90 % vs 95 %;
  separation-sequence power-on in manual vs engine) and one proposed config change for the author (X8 timer).
- Wrote and ran `analysis/00_baseline_check.py`; results in `NUMBERS.md` and `analysis/baseline_results.json`.
- No chapters drafted. Nothing written outside this folder; no git operations.

---

# Drafting passes by chapter (merged 2026-12-03 from `analysis/CHANGES_ch*.md` and `CHANGES_appendices.md`)

These logs are dated records and keep the provisional finding numbers they were written with; each is followed here by its final identifier in square brackets (Appendix F, Table F.2). Chapter 14's own draft number V2-DR-13 is final V2-DR-19.

<!-- merged from analysis/CHANGES_ch01.md -->
## CHANGES — Chapter 1, Getting a small spacecraft to orbit

**2026-12-03, first drafting pass.** Wrote `chapters/01_getting_to_orbit.md` (about 6 350 words) to the PLAN outcomes and sections 1.1–1.7, with two added sections (1.7 injection accuracy and its cost; 1.10 broker questions) and the trade as 1.8–1.9. Script `analysis/ch01_launch_trade.py` (results `ch01_results.json`, numbers `NUMBERS_ch01.md`). Figures 1.1–1.3 (`figures/scripts/fig_v2_01_*.py`).

Plan deviations: the plan names the script `01_launch_trade.py`; it is `ch01_launch_trade.py` per the drafting instructions. Trade has five routes (rideshare, dedicated, ISS, rideshare + OTV, secondary payload) with explicit gates. No prices other than the SOA26 reference are used; dedicated-launcher prices are scored qualitatively.

Design-review findings (provisional numbers; last agent renumbers):
- **V2-DR-02 [= V2-DR-01] — Injection accuracy is a launch-contract requirement.** EOSAT-1's Δv margin (1.7 m/s) and SMA/LTAN biasing line (3.0 m/s) cannot absorb a 10 km altitude error (5.52 m/s) or any inclination error (0.1° costs 13.3 m/s; LTAN drift 19.2 min/yr, 57.7 min over 3 yr). Options: injection limits in the contract; accept drift and rerun the power budget; dedicated/OTV route. Analysis: Table 1.2, `prop.yaml` budget.

Notes for the editor: circular-orbit J2 node rate at 513 km gives 0.9776°/day, not 0.9856°/day; the chapter explains this as formula vs TLE Brouwer elements (orbit.yaml ruling). LTAN of the configured TLE computed as 10.078 h (10:05), reproducing O1's beta range 20.8–31.2° to 0.1°.

<!-- merged from analysis/CHANGES_ch02.md -->
## CHANGES — Chapter 2, Reading a launch vehicle user's guide

**2026-12-03, first drafting pass.** Wrote `chapters/02_reading_a_users_guide.md` (about 5 600 words), sections 2.1–2.8 as planned plus the worked example 2.9. Script `analysis/ch02_users_guide.py` generates the 20-line compliance matrix (Table 2.1) from `sim/configs/eosat1/` and all checks. Figures 2.1, 2.2.

Sources: no new reference. Additional clauses of [SXRPUG] v11 were read on 2026-12-01/03 by WebFetch and used: 3.3.2 (separation 0.3–1.0 m/s, MicroSat tip-off 5°/s), 3.3.4 (120 s, hard-body radius within 24 h, 7 days), 4.1.8 (2.8 / 4.5 kPa/s), Table 4-10 1 W rows and Bands 1–6 (2206–2387.5 MHz), Tables 4-11, 4-12, 6-2, 6.7.7, 5.5.7. The editor may wish to add these to the SXRPUG "supports" column of SOURCES.md. The column mapping of Table 6-2 (qualification MPE+3 dB 2 min; flown unit MPE 1 min) should be confirmed against the PDF table.

Design-review findings (provisional):
- **V2-DR-01 [= V2-DR-02] — Propulsion phase gate does not enforce the 7-day rule.** `prop.yaml interlocks.min_phase` = 6 (NOMINAL) is reached at T+48–72 h, leaving 96–120 h before the RPUG 3.3.4 seven-day limit with no on-board block. Options: flight rule (interim), time-since-separation arm interlock in FSW (recommended, S7), or delaying NOMINAL. 
- The CDS 45-min RF non-compliance (H4) appears as line L-20 and is left to Chapter 10 to number.

Other results: deployed hard-body radius 564 mm (UHF dipole to be added); UHF beacon delay 4.5 s (6 s conservative) vs 1 900 s actual; S-band upper edge 5.95 MHz below RPUG Band 1.

<!-- merged from analysis/CHANGES_ch03.md -->
## CHANGES — Chapter 3, The launch environment as an interface

**2026-12-03, first drafting pass.** Wrote `chapters/03_launch_environment.md` (about 6 350 words), sections 3.1–3.7 and worked example 3.8. Script `analysis/ch03_env_levels.py` uses the C2O tool `tools/testlevels` (T5) for PSD integration, the protoflight envelope, Miles/exact SDOF and spectrum enveloping, with an independent log-log integration of its own. Figures 3.1–3.3.

Series baseline applied: protoflight random level is the 8.19 grms envelope of MPE + 3 dB and GEVS workmanship (series baseline / S1 E-03), which supersedes the plan's headline "7.87 grms protoflight" (H6c); 7.87 grms is kept as the MPE + 3 dB component. Plan's H6d location corrected: the worst shortfall (−4.43 dB) is at exactly 925 Hz (break point); the volume NUMBERS.md 924 Hz is a frequency-grid artefact — editor to update H6d.

Added content not in the plan: venting under the RPUG pressure-decay rate (compressible orifice model, Table 3.4) with a 50 % free-volume assumption; acoustic rms pressure; shock pseudo-velocity; lateral QSL against EXOpod clamping force (question for the dispenser provider, recorded in text).

Design-review finding (provisional):
- **V2-DR-04 [= V2-DR-03] — Bought units with GEVS-workmanship-only evidence do not cover the rideshare protoflight level** below 60 Hz and above 667 Hz (−4.43 dB at 925 Hz). Options: specify the envelope in unit procurement (Ch 6); accept by analysis with S1 transmissibility; delta-test.

<!-- merged from analysis/CHANGES_ch04.md -->
## CHANGES — Chapter 4, Dispensers and separation systems

**2026-12-03, first drafting pass.** Wrote `chapters/04_dispensers_separation.md` (about 5 600 words), sections 4.1–4.8 and worked example 4.9. Scripts `analysis/ch04_dispenser_fit.py` (mass, envelope, CG, inertia, ejection, tip-off) and `analysis/ch04_detumble.py` (independent rigid-body B-dot model; it does not import `sim/` code — the plan asked to run `aocs_basic`, replaced by this model to keep the MIT/GPL boundary and checked against the `aocs.yaml` simulator sweep value 4 322 s). Figures 4.1–4.3. The `launchkit dispenser` tool named in PLAN/TOOLS does not exist (TOOL_MAP names it T19 `launch_if`, not built), so the chapter uses its own script.

No CSD or NRCSD numbers used (sources still pending in SOURCES.md). CG and stowed-wing geometry taken from S1 E-10.

Design-review findings (provisional):
- **V2-DR-03 [= V2-DR-04] — EOSAT-1 depends on a dispenser-specific mass and length allowance** (−0.40 kg vs CDS 6U; 25.5 mm too long for a 340.5 mm rail). Options: EXOpod 6UXL with allowance in the ICD and CDS waiver (reference); mass reduction; redesign to 340.5 mm.
- **V2-DR-05 [= V2-DR-05] — Stowed-wing protrusion (14.85 mm outboard of the ±Y rail planes per S1 E-10) must be confirmed against the 6UXL envelope drawing**; EXOpod Table 1 tabulates 39.5 mm in its X (= EOSAT-1 Y), face assignment unconfirmed. Also: `geometry.yaml` Y = 226 mm is rounded; the rail drawing must call 226.3 ± 0.1 mm.

Notes for the editor: unguided tip-off bound 30.2°/s for the 5.1 mm CG offset vs EXOpod's < 10°/s expectation; detumble from 10°/s 3 248 s mean (0.57 orbit). PyYAML parses `5.0e5` in aocs.yaml as a string (YAML 1.1); scripts cast to float.

<!-- merged from analysis/CHANGES_ch05.md -->
## Changes — Chapter 05

### 2026-12-03 — Drafting pass (agent V2b)

- Chapter 5 — ICDs and the launch documentation set (chapters/05_interface_control_documents.md, 7 027 words). Script ch05_icd.py generates the 29-line EOSAT-1 ICD (Table 5.3) from configs: 4 TBD, 6 TBC, 1 non-compliance; closure rate 1.67 items/month. Figures fig_v2_05_1_document_tree, fig_v2_05_2_deliverables. Finding **V2-DR-51 [= V2-DR-06]** (provisional): configuration states separation SoC twice (simulation.yaml 90 % vs engine.py 95 %) and the timer-period power state twice (simulator all off vs manual OBC+RX on), so two ICD lines cannot be filled with one value; options in §5.7.6. Plan deviation: none of substance; IID expanded as Interface Identification Document after checking the ECSS page.
- Read DRAFTING_BRIEF, series baseline, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 ch. 12; loaded the three skills and the SE references (requirements, configuration management, specialty engineering, cost estimation, ECSS SE). Verified against [SXRPUG] v11 and [CDS14] text by WebFetch on 2026-12-01.
- Numbers in NUMBERS_ch05.md; text checked against script output. House-style pass done (reversal frames, announced counts, stock words, em dashes ≤ 1 per 1 000 words in prose).
- No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_ch06.md -->
## Changes — Chapter 06

### 2026-12-03 — Drafting pass (agent V2b)

- Chapter 6 — Procurement and contracts (chapters/06_procurement_and_contracts.md, 5 811 words; plan said about 7 500, within the 5 000–9 000 brief). Script ch06_procurement.py: SOA26 price point 7000 USD/kg, pro-rata 86 800 USD, assumed slot price 300k USD, payment schedule (180k paid by shipment), Monte Carlo of readiness/rebooking/LV slip. Figures fig_v2_06_1_procurement_routes, fig_v2_06_2_payments, fig_v2_06_3_slip_cdf (third figure added to the plan). Finding **V2-DR-61 [= V2-DR-07]** (provisional, programmatic): readiness at L-4 M gives P(meet delivery) 0.679; recommend L-6 M (0.876). All commercial terms are labelled assumptions A6-1..A6-5 (open question 8 of PLAN.md).
- Read DRAFTING_BRIEF, series baseline, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 ch. 12; loaded the three skills and the SE references (requirements, configuration management, specialty engineering, cost estimation, ECSS SE). Verified against [SXRPUG] v11 and [CDS14] text by WebFetch on 2026-12-01.
- Numbers in NUMBERS_ch06.md; text checked against script output. House-style pass done (reversal frames, announced counts, stock words, em dashes ≤ 1 per 1 000 words in prose).
- No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_ch07.md -->
## Changes — Chapter 07

### 2026-12-03 — Drafting pass (agent V2b)

- Chapter 7 — Launch safety and the safety data package (chapters/07_launch_safety.md, 6 335 words). Script ch07_safety.py: stored energies, minimum-cut-set fault tolerance with brute-force check, RF power density. Figures fig_v2_07_1_hazard_chain, fig_v2_07_2_hazard_matrix. Finding **V2-DR-71 [= V2-DR-08]** (provisional): all three X2 separation switches on the −Z rail feet form a common cause that could reduce RF and deployment fault tolerance from 2 to 0; options in §7.7.6; proposed X2a in EXTENSIONS_ch07.md. Q40 severity definitions paraphrased from memory of the standard (ecss.nl page not re-read for clause text): editor to check wording.
- Read DRAFTING_BRIEF, series baseline, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 ch. 12; loaded the three skills and the SE references (requirements, configuration management, specialty engineering, cost estimation, ECSS SE). Verified against [SXRPUG] v11 and [CDS14] text by WebFetch on 2026-12-01.
- Numbers in NUMBERS_ch07.md; text checked against script output. House-style pass done (reversal frames, announced counts, stock words, em dashes ≤ 1 per 1 000 words in prose).
- No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_ch08.md -->
## Changes — Chapter 08

### 2026-12-03 — Drafting pass (agent V2b)

- Chapter 8 — Batteries for launch (chapters/08_batteries_for_launch.md, 6 476 words). Script ch08_battery.py: storage drain, final charge, 10 s SoC stepping with charge efficiency and CV taper, flat-spin generation model with Monte Carlo check. Figures fig_v2_08_1_soc, fig_v2_08_2_spin_area (Fig 8.2 redefined from the plan's projected-area-vs-attitude Monte Carlo to an analytic spin-average-vs-Sun-angle plot with MC check). New source [CFR173185] (SOURCES_ch08.md) used for §8.3/§8.5 instead of the still-unverified UN Manual; §8.5 written on it, air-transport SoC limits left unverified. Findings **V2-DR-81 [= V2-DR-09]** (final charge 92.8 % needed for 90 % at separation; X5a proposed) and **V2-DR-82 [= V2-DR-10]** (stowed spacecraft power-negative in a major-axis flat spin for 51 % of Sun directions, worst −4.76 W, 9.28 h endurance; Z-spin worst case no generation, 4.75 h). Refines H3e: with charge efficiency 0.94 the uniform-tumble balance is −0.44 W.
- Read DRAFTING_BRIEF, series baseline, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 ch. 12; loaded the three skills and the SE references (requirements, configuration management, specialty engineering, cost estimation, ECSS SE). Verified against [SXRPUG] v11 and [CDS14] text by WebFetch on 2026-12-01.
- Numbers in NUMBERS_ch08.md; text checked against script output. House-style pass done (reversal frames, announced counts, stock words, em dashes ≤ 1 per 1 000 words in prose).
- No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_ch09.md -->
## V2 Chapter 9 drafting pass, 2026-12-01 to 2026-12-03

- Wrote `chapters/09_pressure_systems_propellants.md` (about 7 400 words): MEOP with ullage compression, stored energy (isentropic, isothermal, vacuum), RPUG classification and factors, propellant restrictions, fuelling, leak tests and leak budget, EOSAT-1 worked example, 8 problems with answers.
- Scripts: `analysis/ch09_pressure.py` (+ `ch09_pressure.json`); figures `fig_v2_09_1_meop.py`, `fig_v2_09_2_energy.py`. Numbers in `analysis/NUMBERS_ch09.md`.
- Sources: only keys already in SOURCES.md ([SXRPUG], [CDS14], [E3202], [NSTD5001]); RPUG v11 clauses re-read from the PDF (sections 4.1.9-4.1.11, 4.3, 5.5, 6.8, 9.5.3, 11.2, App. I). [MASSE15] not used (abstract mismatch noted in SOURCES). No new references; no SOURCES_ch09.md needed.
- Design-review finding **V2-DR-31 [= V2-DR-11]** (provisional number): X3 hot case 50 °C not bounded against the RPUG Table 4-11 hot conductive boundary (69 °C from T+3000 s); at 69 °C tank pressure 26.75 bar > MCS red 26.0 bar, proof/burst 40.1/53.5 bar. Options: S2 transient analysis (preferred); raise MEOP; change loading; relief valve at 1.1 x MEOP (new release path). VCD line L-16 open.
- Other results flagged to other volumes: arm interlock (24.0 bar) reached at 41.1 °C (harmless, phase-gated); a fuelled tank taken to 61 °C in TVAC reaches 25.94 bar > MEOP, so V1 must test the tank unfuelled/inert (V1); leak at the RPUG criterion could cost ~1.35 bar over 90 days (operations leak-check use, O1).
- Plan deviation: none of substance; the plan's "loading sequence" problem is kept, and the 100 psid redesign became problem 9.5.

<!-- merged from analysis/CHANGES_ch10.md -->
## V2 Chapter 10 drafting pass, 2026-12-01 to 2026-12-03

- Wrote `chapters/10_inhibits_switches_timers.md` (about 7 600 words): inhibit vs control, minimal-cut-set counting, switches/RBF, RTC and quiescent budget, RF rules (CDS 45 min vs RPUG Table 4-10 interpolated), deployables, propellant path, debounce/reset logic, timer tolerance, DITL and vibration inhibit checks, EOSAT-1 worked example with a simulator run, 8 problems with answers.
- Scripts: `analysis/ch10_inhibits.py`, `analysis/ch10_sim_timeline.py` (runs the open simulator from `configure_separation_state()` for 2400 s); figures `fig_v2_10_1_inhibits.py`, `fig_v2_10_2_timeline.py`. Numbers in `analysis/NUMBERS_ch10.md`; extensions in `analysis/EXTENSIONS_ch10.md`.
- Sources: [CDS14] (re-read 2.1.x, 2.3.x, 2.4.x, 3.5), [SXRPUG] (3.3.4, 4.1.7.3, 5.5.7, 6.1.2, 6.7.7, 9.5.2), [EXONOVA] (4.1.5, 4.2.5, 5.1), [CS101] 6.9.1, [MCDONALD22]. Correction to PLAN: the CDS deployables-inhibit clause is 2.3.8 (three inhibits); 2.4.4 is the 30-minute wait.
- Design-review findings (provisional numbers):
  - **V2-DR-32 [= V2-DR-14]** propellant path is order 2 (single fault tolerant) against valve-seat leakage, order 6 against activation; three-inhibit compliance under RPUG 5.5.7 rests on a non-catastrophic severity ruling. Options: severity argument (preferred), third seal, launch-site fuelling (does not close alone), fly unfuelled (rejected).
  - **V2-DR-33 [= V2-DR-12]** X2 as written isolates only the battery; body cells bypass the switches (RF/deploy cut set order 1). Fix: switches downstream of the battery/array junction (EXTENSIONS_ch10 X2 refinement).
  - **V2-DR-34 [= V2-DR-15]** 1800 s deployment timer and X8's 2700 s TX timer have zero tolerance margin; proposed X8b 1860 s / 2760 s.
  - **V2-DR-35 [= V2-DR-17]** SIMULATOR: the UHF beacon radiates during the separation timer. Run from t0_epoch: beacon_active = 1 from 840 s to 1640 s in phase 1 (800 s). Cause: TTC ticks in phases 0-1 (`engine.py` `_ALWAYS_ON`) and `ttc_basic.py` sets beacon_active from beacon_tx_on (default on) + station in view, with no phase or antenna check. Options: gate on phase >= 3 and TX timer (preferred); gate on antenna_deployed (needs the automatic burn-wire step modelled; the sim leaves the antenna stowed until TTC_DEPLOY_ANTENNA); document as simplification. Not fixed (sim/ is outside this volume).
  - **V2-DR-36 [= V2-DR-13]** manual 09_leop "timer circuit live in PRE_SEPARATION" needs a CDS 2.3.3 RTC; a 10 mA RTC would drain 415 % of capacity in 60 days; X5 allows 72 µA. Recommend the simulator's arrangement (timer starts at switch release).
- Cross-references: Chapter 2's findings on the 45-minute rule and the 7-day rule (provisionally V2-DR-02 [= V2-DR-01] and V2-DR-01 [= V2-DR-02] in ch02 files) are cited by description, not number.

<!-- merged from analysis/CHANGES_ch11.md -->
## V2 Chapter 11 drafting pass, 2026-12-01 to 2026-12-03

- Wrote `chapters/11_launch_verification_reviews.md` (about 7 200 words): VCD and ECSS/NASA methods, RPUG deliverables (App. G), CDS testing minimum, RPUG Tables 6-1/6-2, random-level choice, fit check/inhibit/pressure/mass evidence, CG by weighing with uncertainty, MRR/FRR/LRR, readiness letters (App. D), waiver rules, EOSAT-1 VCD extract (20 lines) and waiver W-01, 6 problems with answers.
- Script `analysis/ch11_vcd.py` (+ json; prints Table 11.2 with `--table`); uses `tools/testlevels` (C2O T5) for grms and the exact envelope as the second method. Figures `fig_v2_11_1_vflow.py`, `fig_v2_11_2_vibe_margin.py`. Numbers in `analysis/NUMBERS_ch11.md`.
- Sources: [SXRPUG] (6.4, 6.6, Tables 6-1/6-2, App. D, App. G), [CDS14] 3, 2.1.7, 2.4.7, [EXONOVA] 2.3.1, 3.5, Table 2, [CS101] 2.11-2.12, 6, 6.4, [E1002], [NASASEH], [GEVS]. No new references.
- Plan deviation: the plan's 7.87 grms protoflight is MPE + 3 dB (RPUG Table 6-1); the chapter uses the series-baseline 8.19 grms (envelope of MPE + 3 dB and GEVS workmanship; testlevels exact 8.189) and notes that RPUG Table 6-2 (fully containerized CubeSat) sets protoflight random at MPE (5.57 grms). GEVS workmanship alone is -1.42 dB below MPE and -4.43 dB below MPE + 3 dB at 925 Hz.
- Design-review finding **V2-DR-37 [= V2-DR-18]** (provisional): whether the EXOpod Nova slot (removable access windows) is "fully containerized" under RPUG 6.6 (holes <= 6.35 mm, < 10 % area) is unresolved; decides Table 6-1 vs 6-2 (and a required QSL test under 6-1). The 8.19 grms baseline test closes L-06 either way.
- VCD status at FRR: 16 closed, 3 open (VC-12 first RF, VC-16 MEOP / V2-DR-31 [= V2-DR-11], VC-20 seven-day rule / OC-01), 1 waiver (VC-02 CDS mass, W-01). VC-09 assumes V2-DR-33 [= V2-DR-12] implemented.

<!-- merged from analysis/CHANGES_ch12.md -->
## V2 Chapter 12 drafting pass, 2026-12-01 to 2026-12-03

- Wrote `chapters/12_launch_campaign.md` (about 5 700 words): campaign plan and roles, X7 timeline with the regulatory deadlines inside it, shipping (container, monitoring, dangerous goods, export, packing list), arrival test, fit check, fuelling and mass properties, final charge through an access window, integration, close-out checklist, storage drain, separation-SoC floor, recharge rule; worked example (45-day slip), 8 problems with answers.
- Script `analysis/ch12_campaign.py` (+ `ch12_results.json`), reads `ch08_results.json` (drain model) and `ch13_results.json` (floor). Figures `fig_v2_12_1_campaign_gantt.py`, `fig_v2_12_2_soc_storage.py`. Numbers `NUMBERS_ch12.md`; extensions `EXTENSIONS_ch12.md`.
- Reconciled with Chapter 8: drain model 2.8 % in 60 d (A8-1, A8-2) replaces the earlier X5 3 %/60 d bound; campaign planned on V2-DR-09 option 1 (93 % final charge), with the 90 % of X5 as written carried as the alternative. An earlier provisional finding on the unmeasured drain was folded into V2-DR-09 as an action (measure the drain on the flight pack before shipping).
- Clarified X5: the final charge is at close-out (L-30) through an access window [EXONOVA 4.2.5, 5.4]; "L-14 d or close-out, whichever later" reduces to close-out.
- Results: 26 days on site; separation SoC 91.6 % nominal (93 % charge); floor 84 % reached after 193/96/64 d (×1/×2/×3 drain) from 93 %, 129/64/43 d from 90 %; 45-day slip needs only a waiver from 93 % but a recharge (6.0 Wh, 0.22 h at 1 A) from 90 %.
- Plan deviations: fuelling assumed at the integrator after the arrival test (ship empty); not stated in X7. Air-transport SoC limits for lithium-ion shipments remain unverified (Chapter 8 deferred them to this chapter): the text says so and directs the team to the forwarder's current rule set. UN 38.3 cited through [CFR173185] (SOURCES_ch08).
- House-style pass done. No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_ch13.md -->
## V2 Chapter 13 drafting pass, 2026-12-01 to 2026-12-03

- Wrote `chapters/13_separation_first_contact.md` (about 7 600 words): separation event, CW derivation and EOSAT-1 ranges, recontact, drift and period change, state-vector formats and error growth vs dish beamwidth, identification (SSO-A, Doppler, UHF listening), first-contact passes and a one-day separation-time sweep for both timer designs, energy in the first hours, missed-first-pass case, hand-over package; worked example; 10 problems with answers.
- Script `analysis/ch13_separation.py` (+ `ch13_results.json`, `ch13_stdout.txt`): CW vs two-body (scipy), SGP4 passes with own WGS-84 station geometry, cross-checked by running the simulator's `smo_common` propagator as a separate process (27 passes each in 12 h, max AOS difference 12 s; no GPL import). Figures 13.1–13.3. Numbers `NUMBERS_ch13.md`; extensions `EXTENSIONS_ch13.md`.
- Results: ranges at 30 min 4 962 / 4 015 / 1 234 m (along/radial/cross, 1.5 m/s), two-body within 4 m; radial return to 2.5 m after one orbit; drift 25.51 km/orbit; 2.23 s per m/s; stage-vector error 27.0 km at 2 h (1.55° at 1 000 km vs 1.06° Iqaluit beamwidth) and 383.4 km at 24 h; first usable LEOP contact Troll at 69.7 min (Iqaluit pass at 14 min is silent); sweep medians 72.7 min (configured) / 85.8 min (X8), X8 loses a pass for 14.9 % of separation times; wings out while tumbling 20.03 W, repay deployment in 5.4 min.
- Finding: a missed first pass on the two-station LEOP network needs 98.0 % SoC under the battery-only bound; five stations need 67.8 %. Recorded as the answer to Chapter 8's V2-DR-10 (provisional V2-DR-82), not as a separate finding. Simulator beacon behaviour (V2-DR-17) noted in §13.4.2.
- Plan deviations: Fig 13.2 adds the one-day sweep panel; registration data moved to `ch14_registration.py` (plan put it in `07_separation.py`); script names follow the chNN convention.
- [NEWMAN22] listed as further reading only (its content was not checked in the PDF). House-style pass done. No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_ch14.md -->
## V2 Chapter 14 drafting pass, 2026-12-01 to 2026-12-03

- Wrote `chapters/14_licensing_registration_insurance.md` (about 5 800 words): why providers ask for licences; spectrum (ISED N2 conditions); RSSSA/RSSSR and the L-225 d latest application; launching State and registration, nodal-period derivation and EOSAT-1 registration data; insurance types, cross-waivers, third-party liability; debris rules as launch conditions and EOSAT-1's disposal case; licensing schedule and the hand-over to L1; worked example; 8 problems with answers.
- Script `analysis/ch14_registration.py` (+ `ch14_results.json`). Figures 14.1, 14.2. Numbers `NUMBERS_ch14.md`; source notes `SOURCES_ch14.md` (ISEDN2 and RSSSR clauses re-read 2026-12-01; no new keys).
- Results: nodal period 94.55 min by SGP4 node crossings, checked by SGP4 secular rates (94.55) — 3.6 s longer than 1440/n = 94.49 min (the plan's "nodal period 94.49 min" corrected); apogee/perigee 494.6/493.0 km (mean elements, above 6378.137 km), osculating 502.0/485.5 km; WGS-84 mean geodetic altitude 505.8 km reproduces the series baseline; disposal Δv 34.3 m/s reproduced (equatorial radius; 34.0 m/s small-burn check).
- Finding V2-DR-19 (drafted as V2-DR-13): the debris case at the launch interface needs a disposal-burn reliability figure (ISED N2 cl. 15 asks ≥ 90 % within 5 yr; residual life 4.2 yr / 7.2 yr bound; Δv margin 2.6 %). Owners D4, S5, L2.
- Insurance: no open source on market terms or premiums verified, so none quoted; the section rests on [LIAB], [UKSIA], [UKSIR] and the contract structure of Chapter 6.
- House-style pass done. No files outside the volume touched; no git operations.

<!-- merged from analysis/CHANGES_appendices.md -->
## V2 front matter, appendices, back matter and finding register, 2026-12-03 (last agent of the volume)

- Waited for chapters 1–11 and their CHANGES files, read them, and reconciled: protoflight random level 8.19 grms (series baseline) in the front matter and Appendix A instead of the plan's 7.87 grms; H6d worst shortfall placed at 925 Hz (Chapter 3); Chapter 8's drain model and V2-DR-09 adopted in Chapter 12; Chapter 8's V2-DR-10 answered in Chapter 13.
- Wrote `chapters/00_front_matter.md` (title page, how to use the book, series links, parts, EOSAT-1 and the headline findings, numbers, C2O tools, conventions) and `chapters/99_back_matter.md` (About, Licence, Acknowledgement of generative AI, Colophon, adapted from O1).
- Appendices: A launch ICD and compliance matrix (`91_…`, generated by `analysis/appA_icd.py` from `ch05_icd.py` and `ch02_users_guide.py` with later-chapter values: 36 ICD lines, 22 value / 11 TBC / 2 TBD / 1 non-compliant); B deliverables against L-x (`92_…`); C derivations with numeric checks (`93_…`, `analysis/appC_checks.py`); D launchkit validation (`94_…`, `analysis/appD_validation.py`, 20/20 cases pass, `levels` run through `tools/testlevels`); E glossary (`95_…`); F register of design-review findings (`96_…`).
- Plan deviation: added Appendix F (finding register) as instructed; appendix files numbered 91–96 per the brief's 9N_ convention.
- **Final finding IDs (editor to apply in chapters 1–11 and their logs; chapters 12–14 and appendices already use them):** V2-DR-01 ← 02 (ch1 injection accuracy); 02 ← 01 (ch2 seven-day rule); 03 ← 04 (ch3 workmanship-only evidence); 04 ← 03 (ch4 dispenser allowance); 05 ← 05 (ch4 stowed protrusion); 06 ← 51 (ch5/8 duplicate SoC and timer-state definitions); 07 ← 61 (ch6 readiness date); 08 ← 71 (ch7 switch common cause); 09 ← 81 (ch8 final charge; ch12 drain action); 10 ← 82 (ch8 flat spin; ch13 missed first pass, five stations); 11 ← 31 (ch9 hot-case MEOP); 12 ← 33 (ch10 switch placement); 13 ← 36 (ch10 RTC/quiescent); 14 ← 32 (ch10 two seals); 15 ← 34 (ch10 timer tolerance); 16 ← unnumbered H4 first RF 31.67 min vs CDS 45 min; 17 ← 35 (ch10 simulator beacon during timer); 18 ← 37 (ch11 containerised status); 19 ← 13 (ch14 disposal reliability).
- Items for the editor: Chapter 5's ICD table still carries 7.87 grms (Appendix A corrects it); NUMBERS.md H6c/H6d and PLAN headline "7.87 grms protoflight" and "924 Hz" to update; PLAN's "nodal period 94.49 min" should read 94.55 min; SOURCES_ch08 [CFR173185] and SOURCES_ch14 to merge.
- No files outside the volume touched; no git operations.

---

## 2026-12-03 — Independent review and integration (reviewer pass)

- Reran all 53 scripts from a clean shell (all pass, deterministic). Fixed: simulator dump written to `/tmp` (now `analysis/_smo_dump/`); H6d grid (925 Hz); Chapter 5 ICD protoflight level 8.19 grms read from Chapter 3; first-RF finding labels in the Chapter 2 and 5 scripts; Appendix A generator typography; "DR81" result keys renamed "DR09".
- Numbers: 547 logged values matched to script output (0 mismatches), 492 found verbatim in the text; 31 independent recomputations by different routes, all agree.
- Applied final finding IDs V2-DR-01…19 across Chapters 1–11, scripts and logs; numbered V2-DR-16 where it was unnumbered; register and text agree.
- Renumbered Figures 3.1–3.3, 4.1–4.2, 14.1–14.2 to order of appearance (scripts and PNGs renamed); added in-text references for 47 figures and tables; captioned summary and glossary tables; title-cased Chapters 1–4, unnumbered their summaries and added their reference lists; harmonised problem numbering.
- Merged per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files into the volume files; rewrote `PLAN.md` to the chapters as written; status note in `TOOLS.md`.
- Sources: E3202 and NEWMAN22 re-verified; an unsupported E3202 content claim removed from Chapter 9; Chapter 7's ECSS safety-severity paraphrase corrected.
- House style: 13 sentences rewritten (announced counts, reversal frames, a summary closer), UK spelling of "containerised".
- Full log and open items: `REVIEW.md`. Nothing outside the volume edited; no git operations.

## 2026-12-04 — Iodine propulsion baseline (partial revision)

- New `analysis/_former_prop.py` holds the former LMP-103S module's values (prop.yaml at commit 300f32c). `00_baseline_check.py` (H2 tank), `ch02_users_guide.py` (MEOP) and `ch09_pressure.py` read the former tank from it; no V2 script reads a retired key. `ch05_icd.py`: propulsion rows are now "iodine (solid), 0.378 kg" and "pressure vessel: none (iodine vapour ≤ 12.1 kPa at 113.7 °C)". `appD_validation.py`: the dispenser margin expectations follow the 12.378 kg wet mass (−0.378, +3.622, −5.578 kg); the 9.33 bar case is labelled as the former tank. All five rerun; all validation cases pass.
- Chapters: wet mass 12.378 kg throughout (Chapters 1, 2, 3 quasi-static loads 1 214 / 2 064 N, 4 momentum 18.57 kg m/s, 5, 6 launch price US$86 646, 11 tolerance band 12.254–12.502 kg, 12, Appendices A, B, F); Chapter 9 status note (no pressure system; former tank kept as worked example); Chapter 12 (no fuelling at the site). New finding V2-DR-20: the 113 mm thruster on the 100 mm −X face (with S1-DR-11).
- Second pass (2026-12-04): Chapter 9 body labels the tank, Figure 9.1, Tables 9.2 and 9.3, §9.7 and problems 9.6–9.7 as the former module's; V2-DR-11 closed for EOSAT-1 (no pressure vessel) and pointed at the module's +50 °C limit (S2-DR-19). V2-DR-02 re-read: the iodine interlocks are listed and the 13-minute warm-up is commanded, so it adds no time-based protection; the finding stands. Chapter 7 safety data package on the iodine baseline: inputs, Table 7.1 (H-02 retired; H-03 iodine heating, critical, fault tolerance 1; new H-03a inadvertent firing, critical, 2; H-07 handling), §7.7.4, hazard report HR-EOSAT-02 (Table 7.3), checks and summary; `analysis/ch07_safety.py` gains the two iodine release paths (X4 counting, brute-force check agrees) and Figure 7.2 is redrawn. The grading of iodine vapour release as critical is this volume's and the safety data package asks the provider to confirm it. Chapter 12: hazardous-materials declaration for 0.378 kg of iodine shipped on board; no fuelling slot. Draft PDF rebuilt 2026-12-04.

## 2026-12-15 — GenCube review applied (findings V2-101 to V2-117 of research file 15d; owner rulings of 15 December)

- **Legal notice (V2-117, ruling 2).** Series notice in `chapters/00_front_matter.md` under `# Notice`, between the
  `legal-notice:v1` markers. Chapter 14's own disclaimer sentence is replaced by the same marked text. Chapters 6 and
  12 point to the notice.
- **J-SSOD W6U limit (ruling 12).** 6.8 kg replaced by 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm), JX-ESPC-101133
  Rev E clause 2.1.5, in Chapters 1 and 4, Table 4.2, Appendix D, X1, NUMBERS H1d and the chapter blocks, SOURCES,
  and in `00_baseline_check.py`, `ch01_launch_trade.py`, `ch04_dispenser_fit.py`, `appD_validation.py`. EOSAT-1's
  margin is −1.578 kg (−14.6 %) at its 366 mm length; the route still fails on mass and on orbit, and the trade
  result is unchanged (rideshare 4.25, dedicated 3.50). New independent check: the clause's 115 kg/m² rule gives
  10.89 and 10.25 kg. Appendix D now has 21 cases, all passing.
- **Rail length (ruling 12).** CDS Rev. 14.1 6U and 12U length 366.0 mm stated in §4.2.3, §4.9 and V2-DR-04;
  Exolaunch's 340.5 mm "6U" and 365.9 mm "6UXL" described as that provider's naming.
- **V2-101, wet mass.** Table 4.2, NUMBERS H1 and Appendix D regenerated from 12.378 kg (−0.378, +1.622, +3.622 kg).
  Other values that still rested on 12.40 kg corrected: kinetic energy 13.93 J, tip-off bound 30.1°/s, CG shift
  −1.64 mm, quasi-static forces 1 214 and 2 064 N and rail-end stress 7.18 MPa in the Chapter 3 check, pro-rata
  price 86 600 USD, problem answers 3.x, 4.5, 4.8 and 5.3, the waiver numbers of §11.7.4 (0.254 kg, 3.498 kg),
  weight 121.4 N, Appendix A mass row. `ch06_procurement.py` no longer hard-codes 12.40.
- **V2-102, iodine conversion.** Front matter, §1.4, §1.7.3, V2-DR-01, Table 1.4, the gates, Table 1.5, problems
  1.1, 1.7 and 1.8, Tables 5.3 and A.1 (propulsion rows regenerated by `ch05_icd.py` and `appA_icd.py`; the MEOP row
  is replaced by the thruster's temperature limit), §11.7.4, Chapter 14 point 3, Appendix B.3, register rows
  V2-DR-01 and V2-DR-19, X3 and X4 labelled as the former module. `ch01_launch_trade.py` now uses 326.9 m/s usable
  against a 65.76 m/s budget, 0.0776 m/s per 20-minute arc and 848 budgeted cycles: the plane change is 18 times the
  capability, the 400 km raise 19.3 % and about 814 arcs, 0.1° of inclination 171 arcs.
- **V2-105, 100 Wh (ruling 5).** New finding **V2-DR-21** (§8.5.2, Appendix F, front matter count 19 → 21 with
  V2-DR-20): 100 Wh as configured, 100.8 Wh by S3's arithmetic, against the 6U specification's clause 3.1.5 and the
  transport threshold. Battery unchanged; clause to be read and confirmed with the launch provider. §7.2.1 reworded.
- **V2-110 and ruling 3, inhibit chain.** §10.2.3 states the chain as the series reference and adds the return-leg
  condition (single-point ground on the load side of SW-C) with a test line in §10.7.1 and its pass criteria; X2 note.
- **V2-106, ISS variant.** New §4.4.1 and Table 4.4 (Nanoracks and J-SSOD side by side; what a rideshare design
  covers and what cannot be enveloped).
- **V2-104, CSD.** Tab length 361 to 366 mm cited from the payload specification; other tables not used.
- **V2-115, buying units.** New §6.6.4 (option sheets, end-user and mission statements, licence refusal in the
  contract, lead time and interface-data status as schedule lines), with the notice; summary row.
- **V2-113, shock (ruling 11).** "Analysis and similarity" replaced in Table 2.1 and A.2 line L-15 (through
  `ch02_users_guide.py`), Table 3.1, §3.5 and Table 3.3; no test added; marked to be checked against the guide.
- **V2-107, V2-108, V2-109, V2-116.** Appendix B: Class column (hybrid or per mission) with its explanation; the
  guide's L-2 M date for the environmental verification report marked to be confirmed; the ISED date points to L1
  §1.6, as does Chapter 14. Chapter 12 §12.2.3 cross-refers to L1 §8.6 and §8.6.1.
- **V2-103, V2-111, V2-112, V2-114.** Fine; no change.
- **Scripts run (from `analysis/`, one at a time, all exit 0).** `00_baseline_check.py`; `ch01_launch_trade.py`;
  `ch03_env_levels.py`; `ch04_dispenser_fit.py`; `ch05_icd.py --md ch05_icd_table.md --json ch05_results.json`;
  `ch06_procurement.py`; `ch11_vcd.py`; `appA_icd.py`; `appD_validation.py` (21/21 pass).
- **Records.** NUMBERS.md and the per-chapter number files for Chapters 1, 3, 4, 11 and the appendices synchronised
  with the results; a table of quoted values with reading status added. SOURCES.md: ten entries added, four items
  moved off the pending list. No French copy of this volume exists; English only. PDFs and figures not rebuilt.
- **Second pass, 15 December: the items listed below as not converted.**
  - Chapter 10: Table 10.1 has three iodine rows (reservoir heating under the counting rule, order 3; with
    commanded switches, order 5; firing, order 6) and keeps the former module's three valve rows, labelled, as the
    parallel-branch and shared-command cases. §10.5.1 is now the iodine thruster (cut sets, the more conservative
    count that Chapter 7 claims, the state after separation, the cold reservoir at the 69 °C boundary: 1.0 kPa
    from the `prop.yaml` fit). §10.5.2 keeps V2-DR-14 as the former module's finding, closed for EOSAT-1, with the
    severity question passed to H-03. Table 10.4, §10.8.5 and the summary follow. `analysis/ch10_inhibits.py`
    gains the iodine paths and the vapour-pressure values and was rerun (exit 0; the earlier keys are unchanged).
    Figure 10.1 redrawn with the iodine thruster on the propulsion line (script and caption).
  - Chapter 11: VCD lines VC-14 to VC-17 converted, since VC-15 could not change alone: VC-14 evidence is the power
    schematic; VC-15 the classification of the reservoir as not a pressure vessel (analysis, closed); VC-16 the
    stowed thruster against the 69 °C hot boundary (analysis, open; replaces the MEOP derivation); VC-17 the
    propulsion line and heater held off through environments (test, closed). Counts are now 13 T, 5 A, 4 I, 1 R;
    16 closed, 3 open, 1 waiver, as before. §11.3 (mass after fuelling), the VC-16 disposition, the summary and
    problem 11.1(c) follow. `analysis/ch11_vcd.py` rerun (exit 0). The supplier's non-operating temperature
    limit for the thruster is not published; VC-16 says so.
  - Chapter 9: §9.6.1 to §9.6.3 and problem 9.5 with its answer now say "the former EOSAT-1 tank" throughout.
  - Appendix F rows V2-DR-14 and the pressure-and-propellant paragraph; `EOSAT1_EXTENSIONS.md` X4 note.
  - `PLAN.md`: 12.378 kg, 3.622 kg margin, the pressure-vessel headline, open question 5, the S2 and S5 interface
    rows, finding range to V2-DR-21. `analysis/NUMBERS_ch05.md` and `NUMBERS_ch06.md` synchronised with
    `NUMBERS.md` (12.378 kg, P5.3, 86 600 USD). `NUMBERS.md` and `analysis/NUMBERS_ch10.md`, `NUMBERS_ch11.md`:
    iodine rows added, VCD method counts updated.
  - Figures 1.3 and 4.2: scripts rerun; the images are pixel-identical to the committed ones, so they were
    already current and their captions stand.
- **Still open, for the owner.** The wet CG (0.0, −5.1, +0.4) mm and the propellant position z = +52 mm come from
  S1 E-10 and predate the iodine thruster; V1 quotes (0.0, −5.2, −1.1) mm. Chapter 10's order-5 and order-6 counts
  include commanded switches; the hazard report claims Chapter 7's count (fault tolerance 1 and 2).

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **Register.** Three entries added to Appendix F, none resolved in the text: **V2-DR-22** (Chapters 7 and 10 count the iodine heating and firing inhibits on different bases), **V2-DR-23** (the wet centre of gravity of the launch ICD predates the iodine unit; with S1-DR-13), **V2-DR-24** (thruster non-operating limit unpublished; verification line VC-16 open). Finding range in the front matter and Appendix F now V2-DR-01 to V2-DR-24; group lists of F.2 extended.

## 2026-12-15 — Third pass: verification lines renumbered VC-01 to VC-20

- **Two lists shared the prefix L.** The compliance lines of Table 2.1 and Appendix A (L-01 to L-20, clauses of the guide against the design) and the verification control document lines of Table 11.2 were separate lists from the first draft: no number meant the same requirement in both (L-16 was the venting line in one and the MEOP derivation, now the stowed thruster temperature, in the other). Table 11.2's lines now carry the prefix VC. The compliance lines keep L.
- **Places changed.** Chapter 11: Table 11.2, §11.3, §11.7.3 (open lines and the two closed lines with findings behind them), the heading and text of §11.7.4, problem 11.2 and answer 11.1, and one added paragraph before Table 11.2 that says the two lists are different. `analysis/ch11_vcd.py`: the twenty IDs; run with `--table`, exit 0, the printed table is identical to Table 11.2 and the counts are unchanged (13 T, 5 A, 4 I, 1 R; 16 closed, 3 open, 1 waiver). `analysis/ch11_vcd.json` holds no line IDs and was not rewritten. Chapter 9, §9.8: the sentence that had V2-DR-11 keeping "L-16 (MEOP derivation)" open now says that this was the former tank's line and that VC-16 holds the stowed thruster temperature. Appendix F: V2-DR-16 (VCD line VC-12) and V2-DR-24 (VC-16; the remark about the shared number removed). V2-DR-11 names no line and is unchanged.
- **Records.** Earlier entries of this file and of `analysis/CHANGES_ch11.md` that named Chapter 11's lines (the first-draft VCD status, the second-pass conversion of lines 14 to 17, the V2-DR-24 entry) now use VC, so that a search for a label finds one list. No counts, numbers or figures changed. PDFs not rebuilt.

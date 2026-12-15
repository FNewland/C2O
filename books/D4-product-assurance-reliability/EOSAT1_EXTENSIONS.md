# D4 — EOSAT-1 extensions

Values this volume needs that `sim/configs/eosat1/` does not define. Each is marked `[EXTENSION]` where first used in a chapter. Kept to nine; the editor reconciles them across volumes. Status of every entry: **proposed** (planning pass, 2026-12-01). The editorial review of 2026-12-03 merged the chapter-level proposals at the end of this file, applied the series baseline to X9, and recorded the amendments to X1, X4, X6 and X8 that the chapters propose; all remain AUTHOR TBC.

| ID | Quantity | Proposed value | Used in |
|---|---|---|---|
| X1 | Mission-success horizon and reliability requirement | $R \ge 0.80$ at 3.0 years (prediction basis) | Ch. 3, 4, 16 |
| X2 | Unit failure rates for the baseline RBD | C2O planning FITs (`design/configs/reliability_rates.yaml`), plus magnetometer 1000 FIT, gyro unit 1000 FIT, EPS split 750 + 750 FIT | Ch. 2–6 |
| X3 | Dormant failure ratio of cold spares | 0.1 | Ch. 3, 6 |
| X4 | Switching coverage and common-cause factors | baseline 1.0 and 0; sensitivity $c$ = 0.90–1.00, β = 0–0.10 | Ch. 3, 6 |
| X5 | EEE parts policy | EEE-INST-002 Level 2 for OBC, PDM and battery protection; Level 3 with upscreening elsewhere | Ch. 9–11 |
| X6 | Software criticality categories | FDIR tables and safe-mode logic: category B; OBCPs and payload processing: C; ground tools: D | Ch. 14 |
| X7 | Propellant-tank pressurant | Nitrogen, γ = 1.4 | Ch. 8 |
| X8 | Hardware inhibit chain | RBF pin + 3 dispenser separation switches in the battery-to-bus path (SW-A and SW-B in the positive line downstream of the battery/array junction, SW-C in the return), as the series baseline and V2 extension X2; line default (`ttc_tx: false`) and burn-wire enable switch as further barriers. Until 15 Dec 2026: 2 switches, both in the positive line | Ch. 6, 8 |
| X9 | Shielding for RHA | **Superseded (review 2026-12-03):** 2.5 mm Al-equivalent minimum around the avionics per the series baseline (D3 X-1), with D4 sensitivity at 1, 2.5 and 4 mm; the planning value 2 mm is withdrawn | Ch. 11 |

## X1 — Reliability requirement

- **Value.** Mission success = the imaging and downlink functions available; requirement $R(3.0\,\mathrm{y}) \ge 0.80$ by prediction with the X2 rates.
- **Reasoning.** 3.0 years is the design life already used for EOL power sizing (`eps.yaml: array_losses.design_life_years: 3.0`), so the reliability horizon matches the sizing horizon. 0.80 is a round requirement that the redundant architecture meets with 0.03 margin (H1: 0.830) and the single-string architecture fails (0.629), so the requirement is what justifies EOSAT-1's cold spares in the book's argument.
- **Source.** Method: ECSS-Q-ST-30C Rev.1 (dependability requirements and allocation). The value itself is a design choice, not taken from a source.
- **Consistency check.** No config defines a reliability or lifetime requirement. `prop.yaml` sizes the disposal burn for end of life, consistent with a multi-year mission; the O1 number log does not fix a mission duration.

## X2 — Unit failure rates

- **Value.** As in `design/configs/reliability_rates.yaml` (FIT, operating) with: magnetometer 1000 FIT and gyro unit 1000 FIT (the file's `default_fit` for types it does not list); the EPS rate of 1500 FIT split into 750 FIT (control/MPPT, single) and 750 FIT per PDM path (cold pair).
- **Reasoning.** The C2O table is the planning table SpaceCDF already uses, so the book and the design tool give the same answer for the same design. The file itself states its values are order-of-magnitude planning rates, not handbook or supplier figures; Chapter 4 makes that limitation a teaching point and replaces selected rates with supplier data.
- **Source.** `design/configs/reliability_rates.yaml` (C2O). No external source claimed.
- **Consistency check.** Uses the unit counts of the flight manual (`00_mission_overview.md` §4, `02_aocs.md` §2.1) and `aocs.yaml: reaction_wheels.count: 4`. The 50/50 EPS split is an assumption with no config basis: moving it to 1000/500 or 500/1000 FIT changes H1 by ∓0.005, and treating the whole EPS as one single-string 1500 FIT block lowers H1 by 0.016 (to 0.814).

## X3 — Dormant ratio 0.1

- **Value.** A switched-off spare fails at 0.1 of its operating rate.
- **Reasoning.** Same value as the SpaceCDF reliability model (`dormant_ratio: 0.1`), so results agree between tool and book. H2 shows the result is insensitive in the range that matters (0.99924 at 0 to 0.99850 at 1).
- **Source.** `design/configs/reliability_rates.yaml`.
- **Consistency check.** OBC-B, transponder R and PDM-B are cold (`manual/00_mission_overview.md` §4.3; `manual/04_obdh.md` §2.1: "OBC-B is normally off").

## X4 — Coverage and common cause

- **Value.** Baseline coverage 1.0 and β = 0; chapters study $c$ from 0.90 to 1.00 and β from 0 to 0.10.
- **Reasoning.** The configs describe the switching mechanisms (OBC switchover after 3 watchdog resets, `04_obdh.md` §2.2; transponder blind toggle every 24 h, `ttc.yaml: cmd_loss_switch_timeout_s: 86400`) but give no probability that the switch works. Treating it as a sensitivity avoids inventing a number.
- **Source.** Method only (ECSS-Q-ST-30C Rev.1; FTA per ECSS-Q-ST-40-12C).
- **Consistency check.** The 24 h toggle "goes both ways" (`ttc.yaml`), so a failed switch to a dead unit is retried; the FTA in Chapter 6 models this as repeated attempts.

## X5 — EEE parts policy

- **Value.** EEE-INST-002 Level 2 parts (or ECSS-Q-ST-60C equivalent class) for the OBC, the PDM and battery protection; Level 3 commercial parts with upscreening per ECSS-Q-ST-60-13C Rev.2 elsewhere.
- **Reasoning.** EEE-INST-002 ties Level 2 to missions of roughly 1–5 years and Level 3 to under 1–2 years; EOSAT-1's 3-year life sits in Level 2. Applying Level 2 everywhere is not credible for a 6U budget, so it goes where H1 and the FMECA show a failure ends the mission and no spare can help (battery protection) or where the unit already uses rad-tolerant parts (the LEON3-FT OBC of `04_obdh.md`). The NESC finding that part quality dominates long-mission reliability supports spending the parts budget on these units.
- **Source.** EEE-INST-002 (level definitions); NASA/TM-2014-218261; ECSS-Q-ST-60-13C Rev.2.
- **Consistency check.** The manual's OBC (LEON3-FT, EDAC RAM) is consistent with a Level 2 policy. Commercial reference products named in the configs (EnduroSat S-band and UHF radios, GomSpace BPX battery, Simera Sense TriScape100 power analogue) are supplier units whose internal part grades are outside EOSAT-1's control; Chapter 9 treats them as off-the-shelf items under ECSS-Q-ST-20-10C.

## X6 — Software criticality categories

- **Value.** Category B: `fdir.yaml` rule logic, S12/S19 monitoring and event-action tables, safe-mode logic. Category C: OBCPs (`configs/eosat1/obcp/`), payload processing. Category D: ground tools.
- **Reasoning.** Categories follow the severity of the worst failure the software can cause or fail to prevent (FMECA, Chapter 5). The FDIR tables protect the battery and the spacecraft; a wrong entry can cause mission loss (the `wheels_enabled` latch recorded in `fdir.yaml` held the spacecraft in SAFE indefinitely). No EOSAT-1 software function protects human life, so category A is not used.
- **Source.** ECSS-Q-ST-80C Rev.2 (category scheme). Assignment is this volume's.
- **Consistency check.** Consistent with the FDIR hierarchy in `manual/08_fdir.md` §2 and the phase gating in §10.1.

## X7 — Pressurant

- **Value.** Nitrogen, γ = 1.4.
- **Reasoning.** `prop.yaml` defines a 560 cm³ blowdown tank at 22.0 bar BOL with LMP-103S/ADN propellant but does not name the pressurant. Nitrogen is a common blowdown pressurant; γ affects only the adiabatic energy bound (H6: 764 J for γ = 1.4; helium, γ = 1.67, would give a different adiabatic value, while the isothermal bound of 1608 J is independent of γ).
- **Source.** None needed for the value; the choice is to be confirmed with S5.
- **Consistency check.** Isothermal blowdown with the computed ullage reproduces `tank_pressure_eol_bar: 9.33`.

## X8 — Hardware inhibit chain

- **Value (revised 15 December 2026 to the series inhibit chain, owner ruling; identical to V2 extension X2 with its placement refinement).** Battery and array junction → RBF pin → separation switches SW-A and SW-B in series in the positive line → bus, with separation switch SW-C in the common return (ground leg). All three switches are on the −Z rail feet and are held open by the dispenser. RF: SW-A, SW-B and SW-C are the three inhibits; the `ttc_tx` line default OFF is a further barrier for the S-band transmitter. The earlier value was two switches in the positive line with the `ttc_tx` default as the third RF inhibit, which left the UHF beacon with two (D4-DR-07 as first raised). Deployables: RBF/switches, a burn-wire enable switch on the PDM, and the `TTC_DEPLOY_ANTENNA` / wing-release commands, which the bootloader does not issue before the separation timer.
- **Reasoning.** CDS Rev. 14.1 requires three independent RF inhibits (2.3.7), three independent deployable inhibits (2.3.8), at least one deployment switch actuated while in the dispenser (2.3.2) and an RBF pin that cuts all power (2.3.5). The configs model the software side (`mission.yaml: start_in_bootloader: true`; `eps.yaml: power_lines` defaults; mission phases 0–3 in `fdir.yaml`) but no hardware switches.
- **Source.** CDS-R14.1.
- **Consistency check.** The UHF beacon is on the non-switchable `ttc_rx` line (`ttc.yaml: beacon.eps_line`), so a hardware inhibit upstream of the bus is the only thing that can keep it silent in the dispenser; with three switches it meets the CDS count (D4-DR-07 restated). The return-leg switch requires the single tie between power return and structure to be on the load side of SW-C (Chapter 8 §8.3.3, Chapter 13 §13.8). Coordinate with S3, S8 and V2.

## X9 — Shielding for RHA (superseded by the series baseline)

- **Value.** 2.5 mm aluminium-equivalent minimum around the avionics, as fixed by `books/kit/EOSAT1_SERIES_BASELINE.md` (D3 X-1); D4 reports the RDM at 1, 2.5 and 4 mm. The planning-pass value of 2 mm is withdrawn.
- **Reasoning.** The series register overrides a volume extension; Chapter 11 uses 2.5 mm throughout and checks it against the `tcs.yaml` face-panel masses (1.88–2.46 mm equivalent from the panels alone).
- **Source.** Series baseline; method ECSS-Q-ST-60-15C Rev.1.
- **Consistency check.** No config defines shielding.

## Chapter-level proposals and amendments (merged 2026-12-03)

Merged from `analysis/EXTENSIONS_ch*.md` by the editorial review; the per-chapter files are kept. Summary of what they change: X1 gains a degraded-imaging clause (Ch. 3, finding D4-DR-01); X2 gains a 25 °C reference temperature (Ch. 4); X4 is read for the OBC pair as ground-switchover coverage until D4-DR-02 is resolved (Ch. 3); X6 moves OBCP 2 and S19 rules 8001–8006 to category B (Ch. 14, D4-DR-14); X8 should list the UHF beacon explicitly in the RF inhibit chain (Ch. 8, D4-DR-07; the `ttc_tx` default does not inhibit the beacon); X9 is superseded (above). The remaining items are analysis assumptions or teaching design data, not EOSAT-1 configuration values.

### EOSAT-1 extensions proposed by Chapter 3 (for merge into EOSAT1_EXTENSIONS.md)

*From `analysis/EXTENSIONS_ch03.md`.*

#### X1 amendment (proposed) — degraded-imaging clause in the mission-success definition

- **Value.** Mission success = imaging and downlink available at 3.0 years; after the loss of one solar wing, imaging continues at the reduced duty that keeps the worst-beta EOL generation-to-load ratio at or above 1.10 (the `sim/tools/power_budget.py` default design margin).
- **Reasoning.** `power_budget.py` with one wing (−Y area set to zero) gives 27.67 W worst-beta EOL generation: nominal ratio 1.208, nominal-with-imaging 1.045, manoeuvre 1.071 (analysis/ch03_one_wing_power.py). Without the clause the wings must be counted 2-of-2 and R(3 y) = 0.7972 < 0.80. With it the 1-of-2 block of the baseline RBD is valid and R(3 y) = 0.830. Design-review finding D4-DR-01.
- **Source.** Analysis in this volume; method ECSS-Q-ST-30C Rev.1.
- **Consistency.** No config defines mission success. The planner's `planning/planner.yaml imaging.sustainable_duty_pct` is the natural place for the reduced duty; owner S3/D2.

#### X4 note — coverage of the OBC pair

- The OBC switchover is a ground command (`04_obdh.md` §2.2, `08_fdir.md` OBDH-02, `OBC_SWITCH_UNIT`), contrary to `00_mission_overview.md` §4.3 ("FDIR after 3 watchdog resets"). Until resolved (D4-DR-02), the X4 coverage sensitivity for the OBC pair should be read as the probability of successful ground diagnosis and switchover: c = 0.90–0.99 gives R(3 y) = 0.99538–0.99879 for the pair.

#### Assumptions introduced (not new EOSAT-1 values)

- UHF beacon lifeline: UHF transmitter at the C2O transceiver rate (2000 FIT); UHF antenna release at the antenna rate with one-shot 0.98; OBC pair included because the beacon carries HK SID 11.
- Undeployed wing generates nothing and does not shade the −Y body panel.

### EOSAT-1 extensions proposed by Chapter 4 (for merge into EOSAT1_EXTENSIONS.md)

*From `analysis/EXTENSIONS_ch04.md`.*

#### X2 note (proposed) — reference temperature of the planning rates

- **Value.** The C2O planning rates are taken to apply at an avionics temperature of 25 °C.
- **Reasoning.** `design/configs/reliability_rates.yaml` states no reference temperature. A temperature-adjusted prediction (Chapter 4 §4.3.3) needs one; 25 °C is the conventional reference of handbook temperature factors and lies above the avionics-stack nominal range (+10 to +20 °C, `tcs.yaml` obc node), so the unadjusted planning rates are mildly conservative at nominal temperature.
- **Source.** Assumption of this volume; to be agreed with S2 (avionics temperature predictions) and replaced by supplier data where available.
- **Consistency.** `mcs/limits.yaml` 0x0406 yellow-high 60 °C, red-high 70 °C used only as sensitivity points.

### Proposed EOSAT-1 extensions — Chapter 5

*From `analysis/EXTENSIONS_ch05.md`.*

Status: proposed, 2026-12-01. For the editor to merge into EOSAT1_EXTENSIONS.md.

| ID (provisional) | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X5-a (ch05) | Failure-mode fractions of the units in the FMECA | Per row in `analysis/ch05_fmeca.py` (e.g. battery: 30 % cell short, 20 % cell open, 40 % capacity fade, 10 % overtemperature; transponder: 60 % receiver chain, 40 % transmitter/PA) | Needed to turn unit FIT into mode probabilities; planning estimates only | None (assumption); replace with supplier failure-mode data | Fractions per unit sum to ≤ 1; unit FITs are X2 |
| X5-b (ch05) | Magnetometer boom deployment one-shot reliability | 0.98 | `manual/02_aocs.md` §2.1.1 places the magnetometer on a deployed boom; no config or RBD block models the deployment. The C2O planning value for a deployable antenna (0.98) is used as a proxy | `design/configs/reliability_rates.yaml` (antenna one_shot) | Not in the H1 RBD; adding it would lower H1 by about 2 % (relative). See D4-DR-05 |
| X5-c (ch05) | FMECA severity convention | Severity of the end effect with the redundant architecture credited; FDIR and operator actions recorded as compensating provisions and not credited | Book convention, stated in §5.2.1 | ECSS-Q-ST-30-02C leaves it to the project | Consistent with the H1 RBD |

### Proposed EOSAT-1 extensions — Chapter 7

*From `analysis/EXTENSIONS_ch07.md`.*

Status: proposed, 2026-12-01. Coordinate with V1 (test programme owner).

| ID (provisional) | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X7-a (ch07) | Deployment qualification campaign | 20 failure-free deployments of the EM release mechanism and its spare (demonstrates R ≥ 0.891 at 90 %) | Order of a CubeSat qualification budget; used to show the gap to the planning value 0.98 | Assumption | X2 one-shot 0.98 remains the RBD value |
| X7-b (ch07) | Powered system test before launch | ≥ 500 h on the flight model, part in thermal vacuum | Conditional-Weibull model of §7.7 (first-month survival 0.699 → 0.804 at k = 0.5) | Model on KAMINSKIY-GSFC-2015 fit | To be agreed with V1's test plan |
| X7-c (ch07) | Avionics burn-in temperature (example) | 50 °C ambient against 15 °C use (AF 21.2 at 0.7 eV) | Illustrative accelerated burn-in | OBC band +10..+20 °C from `tcs.yaml` | Must stay inside unit qualification limits (S2/V1) |

### D4 — EOSAT-1 extensions, Chapter 9 pass

*From `analysis/EXTENSIONS_ch09.md`.*

- **X5 (EEE parts policy) — used as proposed, no change.** Chapter 9 §9.7.1 applies it and adds one clarification for the editor: supplier units named in the configs (EnduroSat S-band and UHF radios, GomSpace BPX, imager analogue) are off-the-shelf items under ECSS-Q-ST-20-10C, outside the Level 2/3 split.
- **New design data, not an extension of the configs:** a reference PDM board implementation (`analysis/data/ch09_pdm_dcl.yaml`): LM5069 inrush controller + CSD19534Q5A pass FET, 7 × TPS2663 eFuses (lines 2–8), 9 × INA901-SP current monitors with 20 mΩ shunts (lines 0–8), 63 V MLCCs, RM chip resistors, two Micro-D connectors, and an unselected OBC interface (U18). Proposed as the D4 teaching implementation of `manual/01_eps.md` §2.3; coordinate with S3, which owns the PDM design.
- **Assumption A9-1:** PDM unit temperature band = OBC alarm band, −20 to +60 °C (`tcs.yaml`). To be replaced by an S2 prediction for the PDM location.

### D4 — EOSAT-1 extensions, Chapter 10 pass

*From `analysis/EXTENSIONS_ch10.md`.*

No new EOSAT-1 configuration values. Analysis assumptions (A10-1 to A10-5) are logged in NUMBERS_ch10.md: θ junction-to-unit 20 K/W and Tjmax 150 °C for the GR712RC (replace from the data sheet and the S2 board model); heaters resistive at 28.8 V; a reference bus-voltage telemetry divider (340 kΩ / 25.5 kΩ, 12-bit ADC, 2.500 V reference) with a stated tolerance budget. The divider is a teaching design; S3 owns the real EPS telemetry chain, and finding D4-DR-08 asks S3 to write the measurement accuracy into the EPS requirements.

### D4 — EOSAT-1 extensions, Chapter 11 pass

*From `analysis/EXTENSIONS_ch11.md`.*

- **X9 (shielding for RHA) — superseded.** The series baseline register (`books/kit/EOSAT1_SERIES_BASELINE.md`, "Radiation shielding for RHA") fixes 2.5 mm Al-equivalent minimum around the avionics (D3 X-1) with sensitivity at 1, 2.5 and 4 mm; it overrides the planning-pass X9 value of 2 mm. Chapter 11 uses 2.5 mm throughout. **Proposed edit for the editor:** change X9 in `EOSAT1_EXTENSIONS.md` to "2.5 mm per series baseline (D3 X-1); D4 sensitivity 1, 2.5, 4 mm" and update PLAN.md Ch. 11 accordingly.
- **Dose bracket (interim, not an extension):** 3-year TID behind 2.5 mm between 5.4 krad(Si) (SpaceCDF screening) and 16.71 krad(Si) (STEINER2025 800 km polar, upper bound), pending D3's dose–depth calculation.
- **Assumptions A11-1 to A11-3** (SEL case, SEC-DED model, SEFI intervals) in NUMBERS_ch11.md; none is a configuration value.

### D4 — EOSAT-1 extensions, Chapter 12 pass

*From `analysis/EXTENSIONS_ch12.md`.*

- **Assumption A12-1 (payload-compartment material masses):** FR-4 150 g, conformal coat 10 g, epoxy 8 g, potting 15 g, silicones 2 g and 5 g, baffle black 6 g, radiator white 12 g, wire insulation 40 g, standoffs 10 g, backshells 12 g, isolators 8 g, hook-and-loop 3 g, tape 1 g. Order-of-magnitude allocations used only to rank the condensable inventory; no config defines them. To be replaced from the P1/S1 mass breakdown.
- **Open configuration gap (not filled here):** the structural alloy, its temper and finish, and the fastener/insert materials are not defined in `sim/configs/eosat1/`. Chapter 12 §12.5 shows that the choice changes the galvanic code from 2 (Al-Cu alloy with stainless or titanium) to 3 (7000-series with stainless). Owner: S1.
- **Coatings:** the thermal model names a Z-93 white radiator (α 0.17, ε 0.92) and a black aperture/baffle (α 0.90) without products; Chapter 12 uses GSFC records GSFC32464 (Z93C55 dissipative white) and GSFC33016 (Aeroglaze Z306 over 9924 primer) as the nearest matches. Finding D4-DR-12.

### EOSAT-1 extension amendments proposed in Chapter 14

*From `analysis/EXTENSIONS_ch14.md`.*

#### X6 (amendment) — Software criticality categories

- **Proposed value.** Category B: FDIR engine and rule table (`subsystems/fdir.yaml`), S12 and S19 tables, safe-mode logic, **OBCP 2 safe-mode entry** and **S19 propulsion rules 8001–8006**. Category C: OBCP 1 (pass preparation), OBCP 3 (payload checkout), OBCP 4 (orbit manoeuvre), payload processing. Category D: ground tools, except tools that generate on-board data, which take the category of the data they generate.
- **Reasoning.** ECSS-Q-ST-80C Rev.2 Annex D Table D-1: software that is itself the compensating provision for a category II function is category B. OBCP 2 and rules 8001–8006 compensate for failures of the power, attitude and manoeuvre functions, which are category II (loss of mission). OBCP 4 serves a category II function with a software compensating provision (the S19 aborts, category B), so it is C. The Hitomi investigation (JAXA 2016, §5.1.4) supports the rule for data-generating tools.
- **Consistency check.** No config defines categories. OBCP contents read from `obcp/*.yaml`; rules from `monitoring/s19_rules.yaml`. Linked to finding D4-DR-14 (Chapter 14, OBCP 2 category).

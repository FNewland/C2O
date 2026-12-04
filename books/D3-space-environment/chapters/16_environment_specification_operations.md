# Chapter 16 — Environment Specification, Verification and Space-Weather Operations

> **Recommended background.** All of Parts I–IV. Open references used throughout: ECSS-E-ST-10-04C Rev.1, *Space environment* [ECSS-E-ST-10-04]; ECSS-E-ST-10-12C, *Methods for the calculation of radiation received and its effects, and a policy for design margins* [ECSS-E-ST-10-12]; ECSS-Q-ST-60-15C Rev.1, *Radiation hardness assurance* [ECSS-Q-ST-60-15]; ECSS-E-ST-10-03C Rev.1, *Testing* [ECSS-E-ST-10-03]; the NOAA space-weather scales [SWPC-SCALES]; the F10.7 and Kp services of Natural Resources Canada and GFZ [NRCAN-F107, GFZ-KP]. The requirements and verification process is the subject of D2, *Space Systems Engineering*; testing is the subject of V1, *Assembly, Integration and Test*; operations are the subject of O1, *Spacecraft Mission Operations*.

Fifteen chapters have computed what the environment does to EOSAT-1. This chapter turns those results into project documents and practices: the environment specification that every subsystem designs to, the requirements that flow from it, the evidence that shows they are met, and the space-weather plan that keeps the environment in view once the spacecraft is flying. The worked example builds EOSAT-1's space-weather response table and attributes a burst of memory upsets to its cause using archived indices, the Chapter 7 upset model and the simulator's telemetry definitions.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write a mission environment specification in the ECSS-E-ST-10-04 structure with traceable models and margins.
2. Allocate environment requirements to subsystems and plan their verification (analysis, test, review).
3. Build a space-weather operations plan: data sources, thresholds, actions, and their place in the operations centre.
4. Analyse an environment-induced anomaly using archived indices and spacecraft telemetry.

---

## 16.1 The environment specification

### 16.1.1 What it is for

A spacecraft is designed against requirements, and every requirement that depends on the environment needs the same environment behind it. If the power engineer sizes the array for one solar-cell degradation, the avionics engineer buys parts against a dose computed from a different trapped-particle model and the flight dynamics team budgets drag with a third set of activity indices, the design will not be consistent and no reviewer will be able to tell. The environment specification removes that freedom. It states, once, for each mission phase, which models are used, with which inputs and at which confidence level, and which margins are applied, and it gives the resulting environment values that subsystems use directly.

ECSS-E-ST-10-04 is organised by environment: solar and geomagnetic activity, electromagnetic radiation, the neutral atmosphere, plasma, energetic particles, the geomagnetic field, gravitation, meteoroids and debris, and contamination [ECSS-E-ST-10-04]. For each it names the models to use and the conditions of their use, and it asks the project to specify the environment for its own mission. ECSS-E-ST-10-12 adds the methods for computing radiation effects and a margin policy in which the minimum radiation design margin is set by the customer [ECSS-E-ST-10-12]. A project environment specification therefore follows the standard's order, applies its models (or records a justified tailoring), and adds what the standard cannot know: the orbit, the dates, the geometry and the margins.

### 16.1.2 Content

A specification that can be audited carries, for each environment:

1. **Applicability**: the mission phases and orbits it covers, with dates.
2. **Model and version**: for example NRLMSIS 2.1, IGRF-14, AP-8 MIN via IRBEM, with the release used.
3. **Inputs**: the activity indices, the confidence level or percentile, the orbit propagation and its sampling.
4. **Values**: the environment numbers the subsystems use, in a form they can use (a dose–depth curve, a fluence, a density range, a flux above a size).
5. **Margins**: the factors applied, and whether they are already included in the values.
6. **Traceability**: the analysis that produced each value, so it can be rerun when the orbit or the dates change.

The last item is the one most often missing. A dose figure copied from an earlier mission's specification, or from a textbook table, may be correct, but it cannot be rerun, and the first change to the orbit invalidates it without anyone noticing.

### 16.1.3 The EOSAT-1 environment specification

Appendix D assembles EOSAT-1's specification from the chapters of this volume in the ECSS-E-ST-10-04 order. Each line gives the value, the model and inputs, the margin and the chapter and script that produced it. Table 16.1 summarises its structure.

**Table 16.1** — Structure of the EOSAT-1 environment specification (Appendix D) and the chapters that supply each part.

| Section | Content | Chapters |
|---|---|---|
| D.1 Mission and orbit | Phases and dates, orbit and its altitude reference, attitude modes | 1, 2, 14 |
| D.2 Solar and geomagnetic activity | F10.7 and Ap cases, forecast product, storm case | 1 |
| D.3 Electromagnetic radiation and thermal | Solar constant, albedo, Earth IR, β and eclipse, hot and cold cases, UV | 10, 12 |
| D.4 Geomagnetic field | Model, field range, residual-dipole and storm allowances | 2, 13 |
| D.5 Neutral atmosphere | Density model and cases, AO fluence, drag and lifetime | 10, 14 |
| D.6 Plasma | Ionospheric density and temperature, auroral exposure, internal charging | 9 |
| D.7 Energetic particles | Trapped, solar and cosmic-ray models and fluences; dose–depth; LET spectra; DDD | 3–8 |
| D.8 Meteoroids and debris | Models, fluxes, impact probabilities | 15 |
| D.9 Contamination | Outgassing limits, contamination allocation, bake-out | 11 |
| D.10 Margins and verification | RDM, confidence levels, model-uncertainty factors, verification methods | 6, 7, 16 |
| Appendix G | Register of every design-review finding raised by the volume, with its final identifier | all |

### 16.1.4 Margins and confidence levels

A specification has to say where its margins sit, because a margin applied twice wastes mass and a margin applied nowhere is a hidden risk. EOSAT-1's specification uses margins of different kinds. **Statistical confidence** is built into the environment value itself where the model is statistical: the solar-proton fluence is quoted at 95 % confidence from the ESP model (Chapter 4), and AE9/AP9 would supply percentiles for the trapped belts. **Model uncertainty** is stated but not applied where the model is deterministic: AP-8 and AE-8 carry a factor of about two (Chapter 3), NRLMSIS an uncertainty of at least the 11 % spread between its two most recent versions (Chapter 14), and the analytic debris model an underestimate of order two (Chapter 15). **Design margins** are applied once, by the requirement that uses the environment: the radiation design margin of 2 on the local dose (Chapter 6), the thermal margins that S2 adds to the environmental cases of Chapter 12, and the margin in the disposal requirement, which asks for compliance in the lower-quartile forecast rather than the median (Chapter 14).

The rule that keeps them apart is simple to state and often broken: the environment lines carry confidence levels and uncertainty statements, the design lines carry margins, and no value in the specification carries a margin that is not written next to it. When a subsystem engineer finds a dose of 2.9 krad(Si) at the OBC and a requirement of 5.8 krad(Si) for its parts, both numbers and the factor between them are visible, and a reviewer can check that the factor was applied once. Finding D3-DR-01 is a reminder that the choice of activity cases is itself a margin decision: the standard's 250 sfu high case is a bound, the series' 200 sfu is a judgement about EOSAT-1's dates, and the specification must record which one a given result used.

---

## 16.2 From environment to requirements

### 16.2.1 Three kinds of line

An environment specification gives environment values. The requirements that subsystems design to are a different thing, and the step from one to the other has to be visible. Three kinds of line come out of the chapters:

- **Environment lines** state the environment itself (ENV-...), for example the two-year atomic-oxygen fluence on the ram face (Chapter 10) or the IGRF-14 field range along the orbit (Chapter 13). They are owned by the environment engineer and change only when the mission or the models change.
- **Design requirements** (DES-..., MAT-..., CON-...) state what a subsystem shall do or be so that it survives that environment, for example that every external conductor be bonded to structure (Chapter 9) or that organic materials meet the outgassing screening limits (Chapter 11). They are allocated to a subsystem and verified by that subsystem.
- **Operational requirements** state what operations shall do in response to the environment, for example refreshing the orbit determination after a severe storm (Chapter 14) or keeping the FPA cooler off during early outgassing (Chapter 11). They go to the operations concept and to O1's procedures.

### 16.2.2 Allocation

Table 16.2 shows the allocation of EOSAT-1's environment-driven requirements to the volumes of the series that own the corresponding subsystems. The full lines are in Appendix D.

**Table 16.2** — Allocation of EOSAT-1 environment-driven requirements.

| Environment | Requirement (summary) | Owner volume |
|---|---|---|
| Total ionising dose | Part tolerance at least the local dose × RDM 2; COTS level 20 krad(Si) `[EXTENSION X-4]` | D4, S6 |
| Single-event effects | EDAC on all volatile memory, background scrub every 24 h `[EXTENSION X-3]`; latch-up protection | S6, S7 |
| Displacement damage | Solar-cell end-of-life factor documented; CCD proton test | S3, P1 |
| Charging | String voltage limit; bonding of external conductors; dielectric resistivity | S3, S1 |
| Atomic oxygen and UV | Erosion-yield limit for external materials; end-of-life absorptance to S2 | S1, S2 |
| Contamination | Outgassing screening; bake-out; contamination allocation at 443 nm | P1, V1 |
| Thermal | Hot and cold environmental cases | S2 |
| Geomagnetic field | IGRF-14 model; residual dipole limit; magnetometer FDIR tolerance | S4 |
| Drag and lifetime | Disposal residual lifetime below five years in the lower-quartile forecast | S5, L1, L2 |
| MMOD | ORDEM or MASTER for design; PNP of critical enclosures; string-loss tolerance | S1, S3 |
| Space weather | Response table and anomaly attribution in operations | O1 |

Figure 16.1 draws the same allocation as a traceability diagram, from environment through specification lines to the owner volumes.

![Figure 16.1](figures/out/fig_d3_16_1_trace.png)

**Figure 16.1** — Traceability of EOSAT-1's environment specification: the environments of Parts I–IV (left), the number of specification lines each contributes to Appendix D (centre) and the volumes that own the resulting design and operational requirements (right).

*[Source: computed, `figures/scripts/fig_d3_16_1_trace.py` from the Appendix D table produced by `analysis/ch16_spec_table.py`.]*

---

## 16.3 Verification of environment requirements

### 16.3.1 Analysis and its validation

Most environment requirements are verified by analysis, because the natural environment cannot be reproduced on the ground in full. An analysis is evidence only if its tools have been shown to give correct answers for problems with known solutions. This volume does that in three ways, which Appendix C lists case by case: each script checks a limiting case or a second method (the IGRF synthesis against an independent library, the decay integrator against the configuration's own CIRA-72 results, the eccentric integrator at zero eccentricity); each environment model is used through an open, versioned implementation; and where an established tool exists (SPENVIS, OMERE, CRÈME, ORDEM), the corresponding benchmark run is defined so that the book's results can be compared with it. A project carries the same three steps into its verification control document: an analysis report states its tools, their validation cases and the configuration of the inputs, and a reviewer can rerun it.

### 16.3.2 Tests

Some environment effects are verified by test because analysis alone cannot predict them:

- **TID and SEE of parts.** Device response depends on the process, the lot and the bias, so tolerance comes from test data on the same part type, and from lot tests where margins are thin, under the RHA process of ECSS-Q-ST-60-15 (Chapter 8) [ECSS-Q-ST-60-15]. The environment side of that process is the local dose and the LET and proton spectra at each part's location.
- **Outgassing.** Materials are screened by the ECSS-Q-ST-70-02 thermal-vacuum test or by data from the GSFC database (Chapter 11) [ECSS-Q-ST-70-02, GSFC-OUTGAS], and the integrated payload is baked with a quartz-crystal microbalance to confirm the contamination budget.
- **Thermal vacuum.** The thermal cases of Chapter 12 become the hot and cold plateaux of the thermal-vacuum test, whose levels and margins follow ECSS-E-ST-10-03 and the S2 and V1 volumes [ECSS-E-ST-10-03].
- **Charging.** NASA-STD-4005A requires arc thresholds to be determined by test rather than analysis for arrays within its scope (Chapter 9) [NASA-STD-4005].
- **Magnetic cleanliness.** The residual dipole is measured in a swing or coil test (Chapter 13).
- **Materials.** UV and particle exposure of coatings follows ECSS-Q-ST-70-06 where flight data are not available (Chapter 10) [ECSS-Q-ST-70-06].

### 16.3.3 Reviews

Design reviews judge whether the environment has been specified and applied correctly. At a preliminary design review (PDR) a panel expects the environment specification to be baselined, every environment-driven requirement to have a verification method, the radiation analysis to identify the parts that drive margins, and the open findings to have owners and dates. At a critical design review (CDR) it expects the analyses rerun on the final geometry, the RHA evidence for each part in place or planned with a date, and the residual risks accepted explicitly. A review is itself a verification method for requirements whose evidence is a document (the RHA plan, the space-weather plan); ECSS calls it review of design.

### 16.3.4 A verification matrix

Table 16.3 assigns verification methods to the principal environment requirements.

**Table 16.3** — Verification of EOSAT-1's principal environment requirements. A analysis, T test, I inspection, R review of design, D demonstration.

| Requirement | Method | Level | Evidence |
|---|---|---|---|
| Part TID ≥ local dose × 2 | A, T | Part | Sector dose (Ch. 6); test reports or lot tests (Ch. 8) |
| SEU mitigation: EDAC and 24 h scrub | A, D | Unit, system | Rate and scrub analysis (Ch. 7); scrub demonstrated on the engineering model and the simulator |
| SEL protection | T, A | Unit | Latch-up test data or current-limit test; SEL probability (Ch. 7) |
| Solar-array EOL factor | A | Subsystem | DDD analysis (Ch. 8) against `eps.yaml` |
| External conductor bonding ≤ 10⁶ Ω | I, T | System | Resistance measurement at integration (Ch. 9) |
| External material AO and UV limits | A, I | Material | Materials list against erosion yields; coating data (Ch. 10) |
| Outgassing RML ≤ 1.0 %, CVCM ≤ 0.10 % | T, I | Material | ECSS-Q-ST-70-02 or GSFC data (Ch. 11) |
| Payload bake-out to half allocation | T | Unit | TQCM record (Ch. 11) |
| Thermal cases | A, T | System | Thermal model and thermal-vacuum test (Ch. 12, S2, V1) |
| Residual dipole ≤ 0.011 A·m² | T | System | Swing or coil test (Ch. 13) |
| Disposal lifetime < 5 yr (lower quartile) | A | System | Lifetime analysis rerun at CDR (Ch. 14) |
| PNP ≥ 0.99 for critical enclosures | A | System | ORDEM or MASTER analysis (Ch. 15) |
| Space-weather plan | R, D | Operations | Plan reviewed at ORR; response rehearsed on the simulator (§16.5) |

---

## 16.4 Space-weather operations

### 16.4.1 Data feeds

An operations centre that wants to act on the environment needs a small number of reliable feeds and a rule for each. For EOSAT-1 the open sources of this volume are sufficient:

- **NOAA SWPC** issues alerts, watches and warnings against its G, S and R scales and publishes the real-time proton flux, X-ray flux and estimated Kp on which they are based [SWPC-SCALES].
- **Natural Resources Canada** publishes the daily Penticton F10.7, which sets the atmosphere for the next day's orbit prediction [NRCAN-F107].
- **GFZ Potsdam** publishes the definitive Kp and ap with their nowcast, under CC BY 4.0 [GFZ-KP].
- **SWPC solar-cycle progression** gives the monthly F10.7 forecast for medium-term drag and lifetime updates [SWPC-CYCLE].

The three NOAA scales map onto three physical channels, each with its own lead time. An X-ray flare (R scale) reaches Earth with the light that shows it, about eight minutes after the event, and affects HF radio on the dayside but not the spacecraft. Solar energetic protons (S scale) arrive from tens of minutes to hours after the flare or shock that accelerates them, and raise upset rates and dose on the polar parts of the orbit (Chapters 4 and 7). A coronal mass ejection that drives a geomagnetic storm (G scale) arrives one to three days later and heats the thermosphere, raising drag (Chapter 14), and disturbs the field (Chapter 13). Figure 16.2 lays out the channels and EOSAT-1's actions against time.

![Figure 16.2](figures/out/fig_d3_16_2_swx_timeline.png)

**Figure 16.2** — EOSAT-1 space-weather response timeline: the three NOAA channels, their typical delay after a solar event and the actions of Table 16.4.

*[Source: drawn by `figures/scripts/fig_d3_16_2_swx_timeline.py`; delays as described in Chapter 1 and §16.4.1.]*

### 16.4.2 Thresholds and actions

A response table turns an alert into an action and names the card that carries it out. The thresholds come from the analysis: a level is worth acting on when it changes a number the operators care about.

**Table 16.4** — EOSAT-1 space-weather response table.

| Trigger | What changes for EOSAT-1 | Action | Card or command |
|---|---|---|---|
| R1–R5 | Dayside HF radio and low-frequency navigation effects [SWPC-SCALES]; no direct spacecraft effect | Note in the log; no spacecraft action | — |
| S1 | Upset rate rises on polar segments | Monitor `obdh.seu_count` (0x0319) trend | NOM-009 routine health check |
| S2 or higher | Upset rate on polar segments well above quiet; risk to software loads | Suspend software uploads and patching; flag imager data for radiation hits | NOM-006 held; NOM-002 annotation |
| S3 or higher | Up to the Chapter 7 worst-week rate, about 248 upsets per day in 256 MB, 23 times quiet | Command an extra memory scrub after each polar pass block; Flight Director on call for OBC watchdog or reboot | `OBC_MEMORY_SCRUB` (S8 function 51); CTG-010, EMG-003 ready |
| G1–G2 | Small increase in drag; magnetometer noise in auroral crossings | None beyond trending | — |
| G3 or higher | Density up to about three times quiet (May 2024: 2.83); along-track error of order 6.5 km per day of storm; magnetometer errors up to about 1.6° | Refresh orbit determination within 24 h after the storm; update pass and conjunction predictions; tolerate magnetometer–star-tracker disagreements of several degrees | NOM-004 orbit products; CTG-002 thresholds |
| Forecast F10.7 change > 20 % (monthly) | Lifetime and drag make-up change | Rerun lifetime and ΔV budget; report to the mission manager | NOM-004, NOM-014 planning |

*[Sources: rates from Chapter 7 and `analysis/ch16_swx_attribution.py`; drag from Chapter 14; magnetometer from Chapter 13; scales [SWPC-SCALES]; cards from `procedures/procedure_index.yaml` and `commands/tc_catalog.yaml`.]*

On the Cycle 24 analogue of its active phase (Chapter 13), EOSAT-1 would meet a G1-or-stronger day about every ten days, 17 days at G2 or above, three at G3 or above and one at G4 in two years. The S-level frequencies are lower, and the S3 column of the table may not be exercised at all in a declining-phase mission, which is a reason to rehearse it on the simulator rather than wait for it.

### 16.4.3 The environment as suspect

When something goes wrong in orbit the environment is always a suspect, and often a convenient one. An attribution has to show more than coincidence. Four tests are useful:

1. **Location.** Do the events cluster where the relevant environment is concentrated? Upsets from trapped protons cluster in the SAA, upsets from cosmic rays and solar protons on the polar segments, surface-charging discharges in eclipse auroral crossings. A binomial test of the number of events inside a region against the share of time spent there gives a quantitative answer.
2. **Time.** Do the events follow an index (a proton-flux enhancement, a Kp rise) with the right delay?
3. **Rate.** Is the observed rate consistent with the predicted rate for that environment, within Poisson statistics?
4. **Mechanism.** Is there a physical path from that environment to that symptom in that unit? A single-bit memory error fits an upset; a permanent current increase fits latch-up or TID damage.

A result that passes the location and rate tests and has a mechanism is an attribution. One that passes only the time test is a hypothesis.

---

## 16.5 Worked example: an EOSAT-1 space-weather response and anomaly attribution

### 16.5.1 Inputs

- Upset model: Chapter 7's position-dependent rate for the 256 MB OBC memory (`manual/04_obdh.md`), trapped-proton and cosmic-ray parts sampled every minute along one day of the EOSAT-1 track, and its CREME96 worst-week rate (`analysis/ch07_see_rate.out.json`).
- Simulator model: the uniform 1.5 × 10⁻⁴ upsets per second of `obdh_basic.py`, 12.96 per day.
- Telemetry and FDIR: `obdh.seu_count` (0x0319) and `obdh.mem_errors` (0x031E); the S12 monitor that warns when `mem_errors` exceeds 5 (`monitoring/s12_definitions.yaml`); the S19 rule that answers it with `OBC_MEMORY_SCRUB` (`monitoring/s19_rules.yaml`); the scrub model, about 20 minutes per scrub and three errors cleared (`obdh_basic.py`).
- Indices: the GFZ Kp series and the NOAA scales.

### 16.5.2 A synthetic capture

The simulator cannot yet produce position-dependent upsets (EOSAT1_EXTENSIONS X-6), so the script `analysis/ch16_swx_attribution.py` builds a one-week capture with the Chapter 7 rate and a fixed random seed. Days 1–3 and 5–7 are quiet: the one-day rate profile, which integrates to 9.73 upsets per day, is repeated. Day 4 is a solar-particle day on which the high-latitude part of the rate is scaled so that the day's total equals the Chapter 7 worst-week rate of 248 per day, an assumption standing in for a large S-level event. The same week is generated with the simulator's uniform rate.

The capture holds 309 upsets against 306.8 expected; the uniform week holds 96 against 90.7. The daily counts are 4, 7, 8, 259, 13, 11 and 7 for the physical model, and 15, 11, 10, 16, 14, 19 and 11 for the uniform one. Figure 16.3 shows the first day.

![Figure 16.3](figures/out/fig_d3_16_3_attribution.png)

**Figure 16.3** — Anomaly attribution for the synthetic EOSAT-1 capture, first (quiet) day. Upper: the Chapter 7 upset rate for 256 MB along the orbit, with the simulator's uniform rate dashed. Middle: upsets drawn from the Chapter 7 rate. Lower: upsets drawn from the simulator's rate. Orange bands mark the SAA (trapped rate above ten times its mean), blue bands the polar low-cutoff segments (cosmic-ray rate above twice its mean).

*[Source: computed, `figures/scripts/fig_d3_16_3_attribution.py` from `analysis/ch16_swx_attribution.py`.]*

### 16.5.3 Attribution

**Location test, quiet days.** The SAA mask covers 2.29 % of the time but, in the Chapter 7 model, 34.4 % of the upset rate; the polar mask covers 29.5 % of the time and 51.2 % of the rate. In the six quiet days of the capture, 15 of 50 upsets fall inside the SAA (z = 13.1 against the time share) and 27 of 50 inside the polar mask (z = 3.8). In the uniform-rate week the same masks hold 1 of 80 (z = −0.6) and 24 of 80 (z = 0.1): no location signal at all.

**Time and rate test, day 4.** Day 4 has 259 upsets, 31.1 times the mean of the quiet days, and 84.2 % of them fall in the polar mask. An S-level proton event in the SWPC record on that day, together with the polar concentration and a rate consistent with the worst-week prediction, attributes the burst to solar protons. A burst of the same size without the polar concentration would point elsewhere, to a failing memory device or software, and would send the team to CTG-016.

**Mechanism.** All events are single correctable errors counted by EDAC; none produced a reboot. That fits upsets in SDRAM and excludes latch-up, which would show as a current step and a functional loss.

**What the simulator cannot show.** With a uniform rate the location test returns nothing, so a team trained only on the simulator would never learn to separate SAA, polar and anomalous upsets. X-6 proposes driving the simulator's rate from position; this example is the exercise it would enable.

### 16.5.4 The memory-error FDIR chain under each rate

Replaying the S12 and S19 chain against the event streams over 30 days gives the counts in Table 16.5.

**Table 16.5** — Scrubs triggered by the configured memory-error FDIR chain.

| Rate model | Upsets per day | Scrubs triggered per day | Scrub time per day |
|---|---|---|---|
| Simulator, uniform | 12.3 | 4.03 | 5.6 % |
| Chapter 7, quiet | 9.23 | 3.03 | 4.2 % |
| Chapter 7, worst week | 246.7 | 37.7 | 12.6 h (52 %) |

*[Source: computed, `analysis/ch16_swx_attribution.py`, `analysis/ch16_problems.py`.]*

In quiet conditions the chain runs a scrub three or four times a day, which is harmless. In a solar-particle event of worst-week intensity the chain would keep the OBC scrubbing for more than half of each day, because the monitor counts every corrected upset as an error and each scrub clears only three. Meanwhile the analysis of Chapter 7 shows that a single daily background scrub already keeps uncorrectable words to 3.2 × 10⁻³ expected over a worst week (against 2.3 × 10⁻² with no scrub). The chain responds to the wrong quantity.

### 16.5.5 Sanity checks

- Event counts match the integrated rates within Poisson scatter (309 against 306.8; 96 against 90.7).
- In the null case (uniform rate) the share of events in each mask equals the share of time within one standard deviation.
- The quiet profile's daily total, 9.73, lies inside Chapter 7's range of 5.2 to 10.7 upsets per day.
- The FDIR replay at the simulator's rate gives 12.3 upsets and 4.03 scrubs per day; with each scrub clearing three of the six counted errors, about one scrub per three upsets is the expected ratio.

### 16.5.6 Design-review finding

**D3-DR-15: the memory-error monitor triggers scrubs on corrected upsets and would keep the OBC scrubbing for half of each day in a severe solar-particle event.** The S12 monitor on `obdh.mem_errors` (0x031E, warning above 5) and the S19 rule that commands `OBC_MEMORY_SCRUB` count correctable single-bit errors, and each scrub clears three. At the Chapter 7 worst-week rate the chain commands 37.7 scrubs per day, 52 % of the time, while a daily background scrub already holds uncorrectable words to 3.2 × 10⁻³ over the week. Options: (a) implement the background scrub of X-3 on board and change the S12 monitor to count uncorrectable errors or the corrected-error rate per hour, with a threshold set from the Chapter 7 rate; (b) keep the chain and add a minimum interval between triggered scrubs (for example one per orbit); (c) keep it unchanged and document the duty cycle as acceptable. Recommendation: (a), with (b) as an interim change to the S19 rule. A related documentation mismatch: `obdh_basic.py` names the command `OBDH_MEMORY_SCRUB`, function 60, while the telecommand catalogue and the S19 rule use `OBC_MEMORY_SCRUB`, function 51. Owner: S6 and S7 for the flight design, the simulator for the model, O1 for the monitoring tables.

### 16.5.7 Requirements written from the analysis

- The operations concept shall include a space-weather response table equivalent to Table 16.4, reviewed at the operational readiness review and rehearsed on the simulator.
- Memory-error monitoring shall distinguish corrected from uncorrectable errors, and automatic scrubs triggered by monitoring shall not exceed one per orbit.
- Anomaly reports that attribute a failure to the environment shall record the location, time, rate and mechanism tests of §16.4.3.

---

## 16.6 Summary

The environment specification states once, for every mission phase, the models, inputs, confidence levels, margins and resulting values that all subsystems design to, in the order of ECSS-E-ST-10-04, with each value traced to the analysis that produced it; EOSAT-1's is Appendix D. From it come environment lines, design requirements allocated to the owner volumes, and operational requirements for O1, each with a verification method: analysis with validated tools for most environments, tests for part radiation tolerance, outgassing, thermal cases, charging and magnetic cleanliness, and review for plans. In operations, three NOAA channels with lead times from minutes to days drive a response table that names the card for each action. An attribution needs location, time, rate and mechanism; the synthetic capture shows SAA and polar clustering at high significance with the Chapter 7 upset model and none with the simulator's uniform rate. Replaying the memory-error FDIR chain exposes a monitor that would keep the OBC scrubbing for half of each day in a severe solar-particle event.

---

## Problems

**16.1** Write the drag and atomic-oxygen clauses of the EOSAT-1 environment specification, with model, inputs, values and margins, using Chapters 10 and 14.

**16.2** Choose a verification method (analysis, test, inspection, review, demonstration) and a level for each of the following: (a) part TID tolerance; (b) residual dipole; (c) outgassing of an adhesive; (d) disposal lifetime; (e) external conductor bonding; (f) space-weather plan; (g) EDAC scrub; (h) thermal hot case; (i) SEL protection; (j) MMOD PNP of the battery enclosure.

**16.3** Map the NOAA S levels to EOSAT-1 actions. At the Chapter 7 worst-week rate, how many upsets per day does the 256 MB memory see, and by what factor does that exceed the quiet rate?

**16.4** In a week of telemetry, 5 of 12 OBC memory upsets occurred inside the SAA mask, which covers 2.29 % of the time. Under the hypothesis of a uniform rate, what is the probability of five or more upsets in the SAA? How many would the Chapter 7 model expect?

**16.5** Plan the radiation and outgassing test items for a CubeSat with a six-month integration schedule. Which items need long-lead facility bookings?

**16.6** List five questions a PDR panel should ask about the environment and the evidence that answers each.

**16.7** Using the FDIR replay, how many scrubs per day does the configured memory-error chain command at the worst-week rate, and what fraction of the day does the OBC spend scrubbing?

**16.8** On the Cycle 24 analogue of EOSAT-1's active phase, how many days reach G3 or above, and how often does a G1-or-stronger day occur on average?

**Answers.** 16.1 Atomic oxygen: NRLMSIS 2.x on the WGS-84 orbit, F10.7 = 70, 140, 200 and Ap = 15; two-year ram fluence 7.7 × 10²⁰ atoms/cm² design and 1.8 × 10²¹ upper; side faces 4.8 % of ram. Drag: NRLMSIS 2.1 global mean with the SWPC forecast and quartiles plus a weak Cycle 26; $B$ = 77.9 kg/m² pending S5; make-up ΔV 7.50 m/s (median) and 10.65 m/s (upper quartile) over two years; disposal residual lifetime below five years in the lower-quartile, weak-cycle case. 16.2 (a) A and T, part; (b) T, system; (c) T or I of database data, material; (d) A, system; (e) I and T, system; (f) R, operations; (g) A and D, unit and system; (h) A and T, system; (i) T and A, unit; (j) A, system. 16.3 S1 monitor; S2 hold uploads and flag data; S3+ extra scrubs and OBC watch; 248 upsets per day, 23 times quiet. 16.4 4.4 × 10⁻⁶; 4.1 upsets. 16.5 Part TID and SEE tests (heavy-ion and proton facilities book months ahead), outgassing screening or database evidence, payload bake-out with TQCM, thermal vacuum; facilities are the long-lead items. 16.6 For example: Is the specification baselined and traceable? Which parts drive the radiation margin, and what is their evidence? Is the SEE mitigation analysed with a rate? Does the disposal plan comply under the forecast spread? Are open findings owned and dated? 16.7 37.7 scrubs per day; 52 %. 16.8 3 days; about every 9.9 days.

*[Source: `analysis/ch16_problems.py`, `analysis/ch16_swx_attribution.py`, NUMBERS_ch16.]*

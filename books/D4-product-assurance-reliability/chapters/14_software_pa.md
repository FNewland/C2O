# Chapter 14 — Software Product Assurance

> **Recommended background.** Chapter 5 (FMECA and the hardware–software interaction analysis), Chapter 6 (fault trees), Chapter 15 (nonconformance control). ECSS-Q-ST-80C Rev.2 (software product assurance) and ECSS-E-ST-40C Rev.1 (software engineering), both reissued on 30 April 2025, are the standards this chapter teaches from. S7, *Flight Software*, covers the design and lifecycle of EOSAT-1's on-board software; this chapter covers the assurance around it.

Software on a small spacecraft does most of the protecting. EOSAT-1's battery is guarded by threshold rules, its safe mode is entered by software, its transponders are swapped by a software timer and its propulsion is disarmed by an event-action rule. When that software is wrong, it is wrong in every copy at once and it is wrong in exactly the situation it was written for. Software product assurance is the discipline that decides how much assurance each piece of software needs, plans the reviews, tests and analyses that provide it, measures the result and controls changes, including the changes that are only a new number in a table. This chapter teaches that discipline from ECSS-Q-ST-80C Rev.2, uses the Hitomi investigation to show why configuration data needs the same control as code, and applies both to EOSAT-1's FDIR rule table, event-action table and on-board control procedures.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain why software failures behave differently from hardware failures, and what that means for prediction, redundancy and test.
2. Assign software criticality categories A to D from the system FMECA and hazard analysis using ECSS-Q-ST-80C Rev.2 Annex D, including the effect of compensating provisions.
3. Plan the software PA activities each category requires: reviews, verification, code coverage (ECSS-E-ST-40C Rev.1), static analysis and independent validation.
4. Define software product metrics and run software problem reports through the nonconformance system.
5. Treat on-board parameter tables, FDIR thresholds and procedures as configurable software, and design an upload verification chain that would have stopped the Hitomi thruster parameters.
6. Write the software PA plan summary for EOSAT-1's on-board software, FDIR tables and on-board control procedures (OBCPs).

---

## 14.1 Software as a failure source

### 14.1.1 How software fails

A resistor fails because something physical happens to it: it overheats, cracks, corrodes or is struck by an ion. Two resistors from the same lot fail at different times, which is why redundancy works and why a failure rate means something. Software does not wear out and does not fail at random. A fault in software is a design fault, present in every copy from the moment it is loaded, and it produces a failure when the inputs and the state reach the combination that exercises it. Two OBCs running the same image fail together if that combination arises, so a cold-redundant OBC pair protects against a hardware fault in OBC-A and offers no protection against a fault in the image both OBCs run.

The consequences for product assurance follow directly.

- **Prediction.** A failure rate for software describes how often the triggering inputs occur in use; the code itself does not change. Reliability growth models exist, but for flight software of the size a CubeSat carries the evidence base is thin, and ECSS asks instead for a criticality-based assurance programme.
- **Redundancy.** Identical redundant software gives no protection against common design faults. The compensating provisions that count are of a different kind: a hardware monitor, an independent software implementation, or an operational procedure (§14.3).
- **Test.** Testing finds faults only on the paths and states it exercises. Coverage measures how much of the code a test campaign has executed, which is why the standards tie coverage targets to criticality.

### 14.1.2 Configuration data is software

Much of what a modern spacecraft does is set by data: thresholds, gains, mode tables, event-action rules, sequences of commands. ECSS-Q-ST-80C Rev.2 recognises this in its definition of **configurable code**, code that is only executed in certain configurations of the product, where the configuration can be set by parameters in a configuration file or database. Software containing configurable code must be verified and validated specifically to show that an unintended configuration cannot be activated at run time [ECSS-Q-ST-80C-R2].

*[Source: ECSS-Q-ST-80C Rev.2, clauses 3.2.6, 6.2.6.6 and 6.3.5.31.]*

For EOSAT-1 this is not a fine point. The behaviour of its fault protection is set almost entirely by three data products: the threshold rule table `subsystems/fdir.yaml`, the on-board monitoring definitions `monitoring/s12_definitions.yaml` (41 monitors) and the event-action table `monitoring/s19_rules.yaml` (30 rules). A wrong number in any of them changes what the spacecraft does on its own, with nobody in the loop.

### 14.1.3 Hitomi

The loss of the Japanese X-ray observatory Hitomi (ASTRO-H) in March 2016 is the standard case. JAXA's investigation describes three anomaly mechanisms that combined: the attitude estimate from the inertial reference unit kept a large bias because star-tracker data were not used after a manoeuvre; the attitude control system, believing the spacecraft was rotating, commanded the reaction wheels until they accumulated momentum and then the magnetic torquers could not unload them; and when the fault protection switched to thruster-based safe hold, the thrusters were driven by control parameters that had been uploaded a month earlier and were wrong. The thrusters accelerated the rotation instead of stopping it, and parts of the spacecraft separated [JAXA-HITOMI-2016].

The parameter story is the one for this chapter. After the extensible optical bench was deployed, the thruster control parameters had to be changed to match the new mass properties. That change was not described in the pre-launch operations plan, and its details were not shared between JAXA and the operations support company. An operator entered the output of one development tool into another without converting negative values to positive, a step the operator did not know about because the tools were development tools with no manual and no operational training. The generated parameters were not checked on the simulator: one operator asked another orally to run the simulation without saying it was needed to verify the change, and the check was not done. JAXA did not confirm the preparation before ordering the upload, and neither organisation had defined a step that required verification results before proceeding. The operator then uploaded the parameters as instructed [JAXA-HITOMI-2016].

*[Source: JAXA-HITOMI-2016, §5.1.4 (pp. 62–67) and the summary of anomaly mechanism 3.]*

Every element of that chain is a product assurance failure, and none of them is an error in the flight code. The parameters were configuration data for a function whose failure was catastrophic for the mission; they were produced by tools that had not been treated as products; the change had no change request; there was no independent review; the verification that existed (the simulator) was not run; and nothing in the process stopped an unverified load. Section 14.5 builds the chain that would have stopped it.

---

## 14.2 ECSS-Q-ST-80C Rev.2 and ECSS-E-ST-40C Rev.1

### 14.2.1 Two standards, one lifecycle

ECSS splits software into an engineering standard and a product assurance standard. ECSS-E-ST-40C Rev.1 defines the software lifecycle processes: requirements, architecture, design, code, verification, validation, delivery, operation and maintenance, with the reviews and documents of each [ECSS-E-ST-40C-R1]. ECSS-Q-ST-80C Rev.2 defines the assurance programme that runs alongside: the software PA plan, the software dependability and safety analysis, criticality classification, process and product metrics, the handling of nonconformances and problem reports, configuration management, and the requirements on tools, reuse and procured software [ECSS-Q-ST-80C-R2]. Both were reissued on 30 April 2025, so anything citing their 2009 or 2017 revisions should be checked.

NASA's equivalent is NASA-STD-8739.8B, *Software Assurance and Software Safety Standard* (8 September 2022), which defines a systematic approach to software assurance, software safety and independent verification and validation for software created, acquired or maintained by or for NASA [NASA-STD-8739.8B]. This chapter follows the ECSS scheme and uses the NASA standard only for that correspondence.

### 14.2.2 The software PA plan

The software product assurance plan (SPAP) is part of the product assurance file and is delivered for the system requirements review and updated at the preliminary and critical design reviews. It states who does software PA, how independent they are of the developers, which criticality category each software product has, which activities apply to each category (from the standard's applicability matrix in Annex D), the coverage goals agreed with the customer, the metrics to be collected, and the tools used and how they are qualified. For a student team the SPAP can be a few pages, provided every category-B item has a named verification method and coverage target (§14.7).

### 14.2.3 Software dependability and safety analysis

The software dependability and safety analysis is the software counterpart of the FMECA and hazard analysis of Chapters 5 and 8. ECSS-Q-ST-80C Rev.2 requires the supplier to update it at each development milestone to confirm the criticality of software components; to feed its results, including new failure modes found at software design level and recommendations such as hardware inhibits, into the system-level analyses; to contribute to the hardware–software interaction analysis (HSIA) by identifying, for each hardware failure in the HSIA, the software requirements that specify the behaviour after that failure; and to verify during validation that the software reacts correctly to those hardware failures [ECSS-Q-ST-80C-R2].

A further clause addresses failure propagation. If it cannot be prevented that a lower-criticality software component causes a higher-criticality one to fail, through propagation or shared resources, then all the components involved take the highest category among them. On a single-processor OBC where the FDIR task, the payload task and the OBCP interpreter share memory and processor time, the default is that everything is as critical as the most critical task unless partitioning prevents propagation.

*[Source: ECSS-Q-ST-80C Rev.2, clauses 6.2.2.5 to 6.2.2.10.]*

---

## 14.3 Criticality categories and the activities they require

### 14.3.1 From function to software category

Criticality is assigned in two steps. First the system dependability and safety analyses classify **functions** into categories I to IV according to the severity of the consequences of their failure, following ECSS-Q-ST-30C Rev.1 clause 5.4 and ECSS-Q-ST-40C Rev.1 [ECSS-Q-ST-30C-R1] [ECSS-Q-ST-40C-R1]. Category I corresponds to catastrophic consequences, II to critical, III to major and IV to minor or negligible; for an uncrewed spacecraft, loss of the mission falls under critical. Then ECSS-Q-ST-80C Rev.2 Annex D Table D-1 assigns each **software product** a category A to D from the highest category of function it is involved in and from the compensating provisions that exist [ECSS-Q-ST-80C-R2].

The rule has three cases, which Figure 14.1 lays out as a matrix:

- Software involved in a category I function with **no** compensating provision is category A; with at least one compensating provision (a hardware implementation, an operational procedure, or another software implementation that is itself classified A), it is category B. The same pattern runs down: category II functions give B without and C with a compensating provision; category III give C and D; category IV give D.
- Software that **is** the compensating provision for a category I function is category A; for a category II function, B; for a category III function, C.
- Compensating provisions count only if they meet the requirements of ECSS-Q-ST-30C Rev.1 clause 5.4 and ECSS-Q-ST-40C Rev.1 clause 6.5.6.3: they must be independent of the failure they compensate.

![Figure 14.1](figures/out/fig_d4_14_1_sw_category.png)

**Figure 14.1** — Software criticality category from the category of the function served and the compensating provisions, with EOSAT-1's software items placed by this chapter's assignment.

*[Source: logic of ECSS-Q-ST-80C Rev.2, Annex D, Table D-1, redrawn as a matrix; EOSAT-1 placements from §14.7.]*

The second case is the one teams miss. A safe-mode script exists to compensate for failures elsewhere. If it is the only thing between a fault and the loss of the battery, it inherits the criticality of the function it protects, even though in normal operation it never runs.

### 14.3.2 What each category requires

ECSS-Q-ST-80C Rev.2 Annex D tailors every clause of the standard by category, in an applicability matrix that marks each requirement as applicable, not applicable, or applicable under stated conditions [ECSS-Q-ST-80C-R2]. ECSS-E-ST-40C Rev.1 sets the code coverage that verification must achieve, measured by analysis of test execution and closed by additional requirement-based tests, inspection or analysis where tests leave gaps [ECSS-E-ST-40C-R1]. Table 14.1 summarises the coverage requirement.

**Table 14.1** — Code coverage required by ECSS-E-ST-40C Rev.1 for each software criticality category. "Agreed" means the value is agreed with the customer and measured under ECSS-Q-ST-80C Rev.2 clause 6.3.5.2.

| Coverage measure | A | B | C | D |
|---|---|---|---|---|
| Source code statement coverage | 100 % | 100 % | agreed | agreed |
| Source code decision coverage | 100 % | 100 % | agreed | agreed |
| Modified condition and decision coverage (MC/DC) | 100 % | agreed | agreed | agreed |

*[Source: ECSS-E-ST-40C Rev.1, clause on code coverage verification (requirement ECSS-E-ST-40_0860135).]*

Statement coverage asks whether every statement has been executed at least once. Decision coverage asks whether every decision has taken both outcomes, and by definition includes statement coverage. MC/DC asks, in addition, whether each condition inside a decision has been shown to change the decision's outcome on its own. For a decision such as `if soc < 15 or bus_v < 27.7`, decision coverage needs one test where the safe-mode action fires and one where it does not; MC/DC needs tests that show each of the two conditions alone can make it fire.

Beyond coverage, the standard lists measures a supplier can use to assure critical software, to be defined, justified and applied in the SPAP: use of designs that have worked in similar applications, failure isolation and handling features, defensive programming such as input verification and consistency checks, a safe subset of the programming language, formal methods, 100 % branch coverage at unit level, full inspection of source code, witnessed or independent testing, analysis of failure statistics, removal of deactivated code or proof that it cannot be executed, and dynamic code verification [ECSS-Q-ST-80C-R2]. Independent software verification and validation (ISVV), covered by the ESA ISVV handbook the standard references, is the strongest of these and is normally reserved for category A and B software on larger missions.

*[Source: ECSS-Q-ST-80C Rev.2, clause 6.2.3.2 and its note.]*

### 14.3.3 Why categories matter for cost

On a small team, the category decides where the effort goes. Taking every product to category B would oblige 100 % statement and decision coverage on the payload processing, the housekeeping formatters and the ground tools, which the team cannot afford and which would not reduce the risk that matters. Taking everything to category C would leave the safe-mode logic with a coverage target "agreed" at whatever the schedule allowed. The assignment is therefore an engineering decision with a review behind it, recorded in the SPAP and revisited at each milestone, as clause 6.2.2.6 requires.

---

## 14.4 Verification evidence

### 14.4.1 Reviews and inspection

Reviews come first because they are cheap and find faults that tests cannot reach: a requirement that is ambiguous, a threshold that disagrees with the manual, a design that lets a low-criticality task starve the FDIR task. ECSS-E-ST-40C Rev.1 places software reviews at the requirements, architecture, design and code stages, and ECSS-Q-ST-80C Rev.2 requires the supplier to check through internal review that test procedures and data are adequate, feasible, traceable and satisfy the requirements, and to hold test readiness reviews before testing starts [ECSS-Q-ST-80C-R2]. For configuration data the most effective review is a **diff review**: a second engineer reads exactly what changed in the table, against the change request that asked for it.

### 14.4.2 Tests and coverage

Unit, integration and validation tests each have coverage goals agreed by category and monitored by metrics (clause 6.3.5.2), coverage is checked against the goals and fed back to the developers (6.3.5.5), and the coverage of configurable code is checked in each tested configuration (6.3.5.7) [ECSS-Q-ST-80C-R2]. For data-driven fault protection, the "configuration" includes the rule table itself, so the decision coverage of the engine code and the coverage of the table's own logic are two separate questions. Section 14.7.3 counts the second for EOSAT-1.

### 14.4.3 Static analysis

Static analysis examines code without running it: compiler warnings at the strictest level, coding-standard checkers, data-flow and control-flow analysis, and tools that look for run-time errors such as division by zero, overflow or out-of-bounds access. It finds whole classes of fault cheaply and completely within its scope, and it is one of the "full inspection" measures for critical software. For configuration data the static analysis is a script: every rule has its required fields, every cross-reference resolves, every copy of a value equals its source. EOSAT-1's own test suite already does this for the bus-voltage protection levels (§14.7.3).

### 14.4.4 Validation on the simulator and the flatsat

Validation shows the software does what the mission needs in its real environment. For fault protection that means injecting the faults the FMECA lists and watching the response end to end: the monitor trips, the action fires, the spacecraft reaches the intended state, and nothing else happens. EOSAT-1's simulator can inject the failures in its failure catalogue and score the response (TOOLS.md), which makes it a validation facility for the FDIR tables, provided the simulator's own fidelity for that failure has been reviewed. ECSS-Q-ST-80C Rev.2 asks for exactly this HSIA-driven validation (clause 6.2.2.9).

---

## 14.5 Configuration data and parameter uploads

### 14.5.1 The single-source pattern

A value that exists in two places will eventually be different in the two places. EOSAT-1's configuration shows the problem and its fix. Its bus-voltage protection ladder used to be spread over six literals on an old battery curve, with the under-voltage flag and the warning event inside the nominal eclipse band. In the November 2026 consistency pass every bus-voltage decision was given one named value in `simulation.yaml: eps.bus_protection` (`uv_v` 28.4 V, `eps_safe_v` 27.7 V, `aocs_safe_v` 26.1 V, `cascade_v` 25.9 V, `ov_v` 34.0 V). The FDIR rules that act on bus voltage carry a `threshold_ref` naming the source and a readable copy in `threshold`, and the engine, the configuration editor and a content test check that the copy equals the source at start-up. A comment in the file forbids adding a bus-voltage threshold anywhere without naming it there.

This is the software PA control for configuration data in its simplest form: one source of truth, readable copies where a human needs them, and an automatic check that fails loudly when they diverge. Section 14.7.3 runs the check independently.

### 14.5.2 The upload chain

A change to on-board data has two failure points: the value can be wrong before it leaves the ground, and a right value can be corrupted or mis-loaded on the way. Hitomi failed at the first. Checksums only address the second. A CRC-16 detects all single-bit and burst errors up to 16 bits and lets a random corruption through with probability $2^{-16} = 1.53 \times 10^{-5}$ (1 in 65 536); it says nothing about whether a correctly transmitted value is the value the spacecraft needs.

The chain in Figure 14.2 therefore has two halves. Steps 1 to 5 catch a wrong value on the ground; steps 6 to 8 catch a corrupted or mis-loaded value between the ground and the spacecraft.

![Figure 14.2](figures/out/fig_d4_14_2_upload_chain.png)

**Figure 14.2** — Verification chain for an on-board parameter-table or OBCP upload. Steps 1–5 are on the ground and catch a wrong value; steps 6–8 span the space link and catch a corrupted or mis-loaded value.

*[Source: this book's design, from ECSS-Q-ST-80C Rev.2 (configuration management, verification of configurable code) and the Hitomi direct factors in JAXA-HITOMI-2016 §5.1.4.]*

1. **Change request.** Every change to on-board data starts with an engineering change request that states the reason, the owner and the criticality category of the affected product. The Hitomi parameter change had none; it was not in the operations plan.
2. **Single source.** The value is edited in one place, the named source, and the readable copies are regenerated or checked against it.
3. **Consistency check.** A script checks fields, cross-references, ranges and signs. The Hitomi error was a sign error that a range check (all coefficients positive) would have caught.
4. **Peer review.** A second engineer reviews the diff against the change request and signs it. The tools that produce the data are themselves products, with a manual and trained users.
5. **Rehearsal.** The new data are loaded and exercised on the simulator or flatsat in the scenario they are meant for, including the fault cases that use them. A gate in the procedure refuses step 6 until the rehearsal record is attached.
6. **Upload.** The data are loaded with an integrity check but not activated.
7. **Read-back.** The on-board memory is dumped and compared bit for bit with the ground image.
8. **Activation.** A separate command, sent under a two-person rule, activates the new data, and the team watches the first cycle in which they are used.

EOSAT-1's commanding already separates loading from starting an OBCP (`OBCP_LOAD`, S18.1, flagged caution; `OBCP_START`, S18.3), and its flight manual requires ground verification before a software patch is activated (`manual/04_obdh.md` §9). The parameter service `SET_PARAM` (S20.3) writes a value directly; for a category-B parameter, the procedure has to supply steps 1–5 and the read-back of step 7 on the ground side. Problem 14.3 asks for the procedure.

---

## 14.6 Software nonconformances and metrics

### 14.6.1 Software problem reports

A software fault found in test or review is a nonconformance and is handled by the system of Chapter 15. ECSS-Q-ST-80C Rev.2 requires nonconformances and software problem reports found in testing to be documented and reported, and the completion of the resulting actions to be verified and recorded, with the problem reports due at every review from SRR to ORR [ECSS-Q-ST-80C-R2]. The fields of a software problem report mirror those of a hardware NCR: what was observed, in which configuration (software version and table versions), how it was detected, the classification, the root cause, the correction, the regression tests run, and the closure evidence. The configuration fields matter more for software than for hardware, because the same symptom can come from the code or from any of the tables it reads.

### 14.6.2 Metrics

The standard requires basic process metrics (duration and effort against plan) and basic product metrics: code size, design and code complexity, fault density and failure intensity, test coverage, and number of failures, with results reported in the software PA reports [ECSS-Q-ST-80C-R2]. For a student team, five numbers tracked per release cover most of this: lines of code and table rows per product, open and closed problem reports by category, faults found per review hour, coverage achieved against the SPAP target, and failures found in validation. Metrics are only useful if someone looks at the trend and acts; a fault density that does not fall between releases is a signal that the review process is not catching what it should.

### 14.6.3 EOSAT-1's event-action table as a nonconformance record

EOSAT-1's event-action table is a rare open example of a configuration-data product whose fault history is written down. The header of `monitoring/s19_rules.yaml` and the content test that checks it record the following:

- The original table used a bare `event_type` field for the trigger, but event identifiers and parameter identifiers share the range 0x0000–0x0FFF, so the dispatcher matched both namespaces and 17 of the 26 rules then in the table fired on two unrelated conditions (defect 70). The fix made the trigger kind explicit (`event` or `param`).
- With the namespace explicit, rules whose action function contradicted their own description were found and corrected under the author's rulings: eight on 30 October 2026 (3001, 3002, 3003, 4002, 5003, 5004, 6001, 6002), one on 3 November (1001, which dispatched an attitude slew instead of switching the payload off), and five on 28 November (1002, 1003, 5001, 5002, 6003). Two solar-array rules (1004, 1005) were corrected and then deleted on 3 November.
- Two rules keep a trigger that does not match their description: 1001 fires on `BATTERY_SOC_CRITICAL` though named for bus under-voltage, and 2004 fires on a wheel-bearing event though described as attitude error; 2004 is disabled. Both are recorded in the test's `KNOWN_TRIGGER_DRIFT` list as a Flight Operations decision.

Figure 14.3 plots the record.

![Figure 14.3](figures/out/fig_d4_14_3_s19_history.png)

**Figure 14.3** — Correction history of EOSAT-1's S19 event-action table: rules whose action was corrected, by date, rules corrected and then deleted, and trigger drift still open when the baseline was frozen.

*[Source: `monitoring/s19_rules.yaml` header; `sim/tests/test_content/test_s19_rules_content.py`; `analysis/ch14_sw_audit.py`.]*

As a product metric, 14 of the 30 rules in today's table had their action corrected at least once (0.47), and counting the two corrected and deleted rules, 16 of the 32 rules the table has ever held (0.50). The namespace defect alone touched 0.65 of the rules that existed at the time. The record holds lessons for the database of Chapter 15. A table that the spacecraft executes autonomously deserves the review, test and coverage of the code that executes it, because every one of these errors would have made the spacecraft do the wrong thing on its own. And the faults were found by a combination of a schema change (making the trigger kind explicit), an automated intent check (the content test compares each rule's action with its description) and human rulings, which is what a software PA programme for configuration data looks like when it works.

---

## 14.7 EOSAT-1: software PA for the OBSW, FDIR tables and OBCPs

### 14.7.1 Inputs

Table 14.2 lists the inputs.

**Table 14.2** — Inputs to the EOSAT-1 software PA worked example.

| Input | Value | Source |
|---|---|---|
| FDIR threshold rules | 17 rules, levels 1 (8), 2 (7), 3 (2); 2 phase-gated; 1 with persistence; 1 with `on_clear` | `subsystems/fdir.yaml` |
| Named protection levels | `eps_safe_v` 27.7 V, `aocs_safe_v` 26.1 V | `simulation.yaml: eps.bus_protection` |
| On-board monitors | 41 | `monitoring/s12_definitions.yaml` |
| Event-action rules | 30 (29 enabled; 10 event-triggered, 20 parameter-triggered) | `monitoring/s19_rules.yaml` |
| OBCPs | 1 pass preparation (6 steps), 2 safe-mode entry (5), 3 payload checkout (5), 4 orbit manoeuvre (8) | `obcp/*.yaml` |
| Category proposal | FDIR tables and safe-mode logic B; OBCPs and payload processing C; ground tools D | EOSAT1_EXTENSIONS.md X6 |
| Category rules | Table D-1 | ECSS-Q-ST-80C Rev.2 Annex D |

### 14.7.2 Category assignment

The function categories come from the FMECA of Chapter 5. No EOSAT-1 function protects human life, so no category I function exists on board and no software is category A. Protecting the battery and the power bus, keeping a commandable link, and holding a safe attitude are category II functions: their failure loses the mission. Imaging and payload processing are category III. Ground analysis tools are category IV.

Applying Table D-1:

- **FDIR rule table, S12 and S19 tables, safe-mode logic.** Involved in category II functions with no independent compensating provision on board: **B**, as X6 proposes.
- **OBCP 2, safe-mode entry.** This script sets EPS to SAFE, switches the payload and cooler lines off and commands the sun-safe attitude. It exists to protect the battery and attitude when something else has gone wrong; it is itself the compensating provision for a category II function. Table D-1 gives **B**; X6 assigns C to all OBCPs.
- **S19 propulsion rules 8001–8006.** They abort an arc on attitude error, on the iodine reservoir leaving its temperature band or on critical state of charge, switch the reservoir heater off above 110 °C, set the propulsion inhibit on iodine loss outside firing, and disarm on safe-mode entry (`s19_rules.yaml`; rules 8002 to 8004 were re-targeted from tank pressure, catalyst bed and latch valves when the iodine thruster replaced the monopropellant module). They are the compensating provision for the manoeuvre function: **B**.
- **OBCP 4, orbit manoeuvre.** Involved in a category II function (a wrong burn can tumble the spacecraft or waste the disposal propellant), with compensating provisions in the S19 abort rules, which are themselves category B as Table D-1 requires: **C**.
- **OBCP 1, pass preparation, and OBCP 3, payload checkout; payload processing.** Category III functions without compensating provisions: **C**. OBCP 1 includes an antenna-deployment command, which is irreversible; the step is harmless once the antenna is deployed, but the OBCP must never be run before the deployment conditions of Chapter 8 are met, and its review checks that.
- **Ground tools.** **D**, with one exception: any tool that generates on-board data (a table generator, an OBCP compiler) takes the category of the data it generates, which is the Hitomi lesson.

The FMECA severity for each of these comes from Chapter 5; a change there changes the category here, which is why clause 6.2.2.6 asks for the analysis to be updated at each milestone.

### 14.7.3 Audit of the FDIR table

The script `analysis/ch14_sw_audit.py` runs the static checks of §14.4.3 on the configuration as it stands. All 17 rules carry parameter, condition, threshold, level and action; the number in each condition string equals its `threshold`; and both `threshold_ref` entries resolve in `simulation.yaml` to the value of their readable copy (27.7 V and 26.1 V). The check finds no discrepancy, which agrees with the engine's own start-up check: two independent implementations reaching the same answer.

The table's own decision logic needs a minimum number of test cases for decision coverage. Each rule must be shown both to fire and not to fire (2 cases); the persistence timer must be shown both to expire and to be cleared before expiry (2 more); each phase gate must be tested below and at its `min_phase` (2 more); and the `on_clear` path must be taken once. For EOSAT-1's table that is

$$n_{\min} = 2 \times 17 + 2 \times 1 + 2 \times 2 + 1 = 41$$

cases. This is a floor for the table, separate from the decision coverage of the engine code that evaluates it, and each case is a scenario that can be run on the simulator. If every level-2 rule had a persistence timer, as the attitude rule does, the floor would rise to 53 (Problem 14.2).

### 14.7.4 Verification plan for the category-B items

**Table 14.3** — Verification methods and coverage targets for EOSAT-1's category-B software and data products.

| Product | Verification | Coverage target | Evidence |
|---|---|---|---|
| FDIR engine code | Unit and integration tests; static analysis; code inspection | 100 % statement, 100 % decision (ECSS-E-ST-40C Rev.1) | Coverage report per release |
| FDIR rule table | Schema and cross-reference script; diff review; scenario test of each rule | 41 table-logic cases (§14.7.3) | Script log; scenario reports |
| S12 monitor and S19 event-action tables | Namespace and intent checks (content test); diff review; scenario test of each enabled rule | Each enabled rule fired and not fired | Test report; open-drift list reviewed at each milestone |
| Safe-mode logic | Requirement-based tests from the HSIA; fault injection on the simulator | 100 % statement and decision | Validation report |
| OBCP 2 safe-mode entry | Step-by-step test with each step's precondition failed in turn (including the unpowered-wheels case documented in the OBCP) | Every step executed and every failure branch exercised | Test report |
| S19 propulsion rules | Fault injection for each trigger with propulsion armed and not armed | Each rule fired and not fired in both states | Test report |

The OBCP 2 entry shows how an HSIA result becomes a test. The script commands the AOCS sun-safe mode last, deliberately, because that step is gated on the `aocs_wheels` power line: if the wheels are unpowered the step fails and raises `OBCP_STEP_FAILED` after all the EPS safing has completed. That ordering is a design decision that protects the power function from an AOCS failure, and it needs a test that proves it.

### 14.7.5 Check

Every category-B item in Table 14.3 has a verification method and a coverage target, which is the acceptance criterion the plan set for this example. The category assignment was checked against Table D-1 cell by cell (Figure 14.1). The audit script's result was cross-checked against the engine's start-up consistency check, which reports the same agreement.

### 14.7.6 Design-review findings

**D4-DR-14 — OBCP 2 and the S19 propulsion rules are compensating provisions and fall in category B.** X6 places all OBCPs in category C. OBCP 2 (safe-mode entry) and S19 rules 8001–8006 are the compensating provisions for category II functions, so ECSS-Q-ST-80C Rev.2 Table D-1 places them in category B, with 100 % statement and decision coverage under ECSS-E-ST-40C Rev.1.

*Options.* (a) Raise OBCP 2 and rules 8001–8006 to category B and add them to the verification plan of Table 14.3. (b) Show an independent hardware compensating provision for the same functions (for example the PDM's own bus-voltage load shed, if it is implemented in hardware independent of the OBC) and keep C; this argument works through the category of the function the OBCP compensates and leaves the rule itself unchanged. (c) Keep C and record a deviation from Table D-1.

*Recommendation in this book.* Option (a), which costs a handful of tests on short scripts. The proposed amendment to X6 is in `EOSAT1_EXTENSIONS.md`; the owner of the flight software is S7, *Flight Software*.

**D4-DR-15 — Two S19 rules keep triggers that contradict their descriptions.** Rule 1001 is named and described as a bus under-voltage response but fires on `BATTERY_SOC_CRITICAL` (0x0102); rule 2004 is described as an attitude-error response but its trigger is a wheel-bearing event (0x0202), and it is disabled. Both are recorded as known trigger drift in the content test.

*Options.* (a) Change the descriptions to match the triggers, so that the table says what the spacecraft does. (b) Re-point the triggers to match the descriptions, which changes autonomous behaviour and needs a new FDIR analysis and test. (c) Delete rule 2004, which is disabled and duplicates no other protection, and apply (a) to 1001.

*Recommendation in this book.* Option (c). The decision belongs to Flight Operations (O1, *Spacecraft Mission Operations*) and S7.

### 14.7.7 Software PA plan summary for EOSAT-1

1. **Organisation.** One software PA engineer, independent of the flight software developers, reporting to the PA manager of Chapter 1.
2. **Categories.** As §14.7.2: FDIR engine, rule tables, safe-mode logic, OBCP 2 and the S19 propulsion rules B; OBCP 1, 3, 4 and payload processing C; ground tools D, except data-generating tools, which take the category of their output.
3. **Activities by category.** B: requirement, design and code reviews; static analysis; 100 % statement and decision coverage; HSIA-driven validation on the simulator and flatsat; independent review of every change. C: reviews, requirement-based tests, coverage goal agreed in the SPAP. D: configuration control and a smoke test.
4. **Configuration data.** All on-board tables and OBCPs under configuration control as category-B or C products, with the single-source pattern and its automatic check, and the eight-step upload chain of Figure 14.2 for every change after launch.
5. **Metrics.** Size, open and closed problem reports by category, faults per review, coverage against target, validation failures, reported at each review.
6. **Nonconformances.** Software problem reports in the system of Chapter 15, with software and table versions recorded.
7. **Tools.** Table generators and the OBCP compiler treated as products with a manual, a test and a named owner.

---

## Summary

Software fails by design faults present in every copy, so identical redundancy does not protect against it, and assurance is planned by criticality rather than predicted from failure rates. ECSS-Q-ST-80C Rev.2 assigns software categories A to D from the category of the function served and the compensating provisions available, and software that is itself the compensating provision inherits the category of the function it protects. ECSS-E-ST-40C Rev.1 requires 100 % statement and decision coverage for categories A and B and MC/DC for A. The standard treats parameter-driven behaviour as configurable code, and the Hitomi loss shows why: an unreviewed, unrehearsed parameter upload produced by development tools turned a recoverable attitude anomaly into the loss of the spacecraft. On EOSAT-1 the bus-voltage single-source pattern passes an independent audit, the FDIR table needs at least 41 test cases for decision coverage of its own logic, and the event-action table's recorded history (14 of 30 rules with corrected actions) shows what configuration data does when it is not treated as software. The chapter records two findings: OBCP 2 and the propulsion abort rules belong in category B, and two event-action rules keep triggers that contradict their descriptions.

---

## Problems

**14.1** Assign a software criticality category to each of these EOSAT-1 items and justify it from Table D-1: (a) the housekeeping packet formatter; (b) the 24-hour command-loss transponder switch timer; (c) the image compression routine; (d) the ground planning tool that generates OBCP 4's burn parameters; (e) the battery heater thermostat logic.

**14.2** Using the counting rule of §14.7.3, how many test cases are needed for decision coverage of the FDIR table logic if every level-2 rule is given a persistence timer?

**14.3** Write the procedure for changing one FDIR threshold after launch with `SET_PARAM` (S20.3), so that each of the eight steps of Figure 14.2 is a step of the procedure with its own pass criterion. Mark the step that would have stopped the Hitomi parameters.

**14.4** A team uploads 100 corrupted table images over a mission (a pessimistic number). What is the probability that at least one corrupted image passes an ideal CRC-16 check? What does a CRC not protect against?

**14.5** For a decision `if (soc < 15) or (bus_v < 27.7)`, list the minimum test cases for (a) statement coverage, (b) decision coverage and (c) MC/DC.

**14.6** Write a software problem report for the following: during flatsat testing the battery over-temperature rule fires correctly but the heater stays off after the battery has cooled, because the `on_clear` action was missing from the rule.

**14.7** Propose five metrics for a six-person student flight software team and say what trend in each would trigger action.

**14.8** Using the S19 history of §14.6.3, compute the fraction of today's rules whose action was corrected and the fraction of all rules the table has ever held that were corrected, counting the two corrected-then-deleted rules.

### Answers

**14.1** (a) C or D: a category III function (telemetry) without compensating provision gives C; a team may argue IV if loss of formatting is recoverable by ground command, giving D. (b) B: it is the compensating provision for the command-link function (category II). (c) C: category III, no compensating provision. (d) Category of the data it generates: OBCP 4 is C, so the tool is C at least; if the tool also generates parameters used by the S19 aborts, B. (e) B: battery thermal protection is a category II function; the FDIR battery temperature rules are a software compensating provision and are themselves B.

**14.2** 53.

**14.3** Open answer following the eight steps; the step that would have stopped Hitomi is the rehearsal gate (step 5), with the range check of step 3 as the earlier catch of the sign error.

**14.4** 0.00152. A CRC detects corruption between ground and spacecraft; it cannot detect a value that was wrong before it was encoded.

**14.5** (a) One case in which the decision is true executes the action statement; with an explicit else branch, two. (b) Two: one true, one false. (c) Three: both false (false); `soc` true alone (true); `bus_v` true alone (true).

**14.6** Open answer with the fields of §14.6.1: observed behaviour, software and table versions, detection (flatsat test), classification (major: affects a category-B function), root cause (missing `on_clear` in the table), correction (add `on_clear: heater_auto_battery`), regression (re-run the hot and cold battery scenarios), closure evidence.

**14.7** Open answer, for example: open problem reports by category (rising count in category B before a review triggers a stop), faults per review hour (falling to zero suggests reviews too shallow), coverage against target (below target at CDR blocks the review), validation failures per release (not falling between releases), table rows changed without a change request (any non-zero value).

**14.8** 0.47 (14/30) and 0.50 (16/32).

---

## References

- [ECSS-E-ST-40C-R1] ECSS, *Space engineering — Software*, ECSS-E-ST-40C Rev.1, 30 April 2025.
- [ECSS-Q-ST-30C-R1] ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017.
- [ECSS-Q-ST-30-02C] ECSS, *Failure modes, effects (and criticality) analysis (FMEA/FMECA)*, ECSS-Q-ST-30-02C, 6 March 2009.
- [ECSS-Q-ST-40C-R1] ECSS, *Space product assurance — Safety*, ECSS-Q-ST-40C Rev.1, 15 February 2017.
- [ECSS-Q-ST-80C-R2] ECSS, *Space product assurance — Software product assurance*, ECSS-Q-ST-80C Rev.2, 30 April 2025.
- [JAXA-HITOMI-2016] JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, 24 May 2016.

- [NASA-STD-8739.8B] NASA, *Software Assurance and Software Safety Standard*, NASA-STD-8739.8 Revision B, 8 September 2022.

# Chapter 14 — Anomalies, Nonconformances, Documentation and Reviews

> **Recommended background.** Chapter 2 (verification planning and the VCD), Chapter 7 (the archive and the procedure runner as test records) and Chapter 10 (the thermal-vacuum campaign) of this book. ECSS-E-ST-10-03C Rev.1 clause 4.3.2 (test reviews), ECSS-E-ST-10-02C Rev.1 Annex C (test report) and ECSS-M-ST-10C Rev.1 clause 4.4.3.6 (Phase D reviews). On the operations side, O1, *Spacecraft Mission Operations*, Chapter 17, gives the method for handling anomalies in orbit; this chapter is its ground-test counterpart.

A test that finds nothing wrong is a test that has confirmed a prediction. A test that finds something wrong has done the job tests exist for, provided the team handles the finding in a way that leaves a record a stranger can follow and a spacecraft that is better for it. This chapter is about that handling: what a test conductor does in the minute after an unexpected reading, how an anomaly becomes a nonconformance report, who decides what happens to the hardware, how much retesting a repair costs, and how the paperwork of the campaign (specifications, procedures, as-run logs, reports, the as-built list) turns into the evidence that a qualification review and an acceptance review can sign. It works one anomaly on EOSAT-1 from the first alarm to the retest that closes it, and one test readiness review from the agenda to the decision.

## Learning objectives

By the end of this chapter, you will be able to:

1. Raise, investigate and disposition a test anomaly and a nonconformance under ECSS-Q-ST-10-09, including root cause, corrective action and verification of its effectiveness.
2. Apply the GEVS retest rules after rework, for thermal vacuum and for vibration, and compute the cycles and chamber time that each retest option costs.
3. Write test specifications, procedures and reports to the ECSS DRD content, keep as-run records and deviations, and assemble the acceptance data package.
4. Prepare and run a test readiness review, a post-test review, a qualification review and an acceptance review for a CubeSat, answering every item with a record.
5. Keep the as-built configuration and explain the configuration audits that compare it with the design.

---

## 14.1 Anomalies during test

### 14.1.1 Stop, safe, record

An anomaly is any test result that differs from what the procedure expected: a telemetry value outside its band, an event that should not have happened, a step whose verification never arrives, a noise, a smell. Most turn out to be harmless (a limit set too tight, a procedure step written against an older database), and a few are the first sign of a real fault. The test conductor cannot tell which in the first minute, so the first minute follows the same three rules every time.

- **Stop.** No further step is sent. The procedure runner of the MCS (Chapter 7) is paused at the current step, which keeps its state; an abort would discard it.
- **Safe.** The spacecraft and the facility are put in a state that cannot make things worse. What "safe" means is written in the procedure before the test: for a thermal-vacuum test it may be "hold the plateau, do not ramp"; for a vibration test, the shaker is already stopped by its abort limits; for an electrical test, the power supply is held at its present setting unless a current limit is being approached. Safing does not mean switching everything off. Power-cycling the item under test destroys the evidence held in its volatile memory and may hide an intermittent fault for good.
- **Record.** Before anyone touches anything, the conductor notes the time, the step, the configuration and what was seen, and the archive is marked. The MCS archive holds every telemetry packet and telecommand with its timestamp, so the record is complete if the time is right; the human note adds what the archive cannot hold, such as who was in the room and what had just been changed.

ECSS-E-ST-10-03 requires every failure or anomaly during testing to be recorded, every nonconformance to be managed under ECSS-Q-ST-10-09, and the nonconformance review board to decide whether and how much to retest [ECSS-E-ST-10-03 §4.3.4]; GEVS asks that every failure be recorded and reported under the project's failure-reporting provisions [GEVS §1.9.3]. In practice the item is identified, kept in its as-found state, and not reworked until a disposition has been agreed.

### 14.1.2 Investigation and root cause

The anomaly report captures the observation; the investigation explains it. The team assembles the data (archive extract, as-run procedure, facility log, photographs), lists every possible cause, and then eliminates causes with evidence until one remains that explains every observation. A fault tree is the usual tool for the listing: the anomaly at the top, the classes of cause beneath it joined by OR gates, and the specific mechanisms as leaves. Each leaf is then closed by a record: a test that reproduces or excludes it, an inspection, an analysis, a measurement.

Three questions decide whether a root cause has really been found.

1. **Does it explain every observation,** including the ones that seem incidental? A cause that explains the reset but not the temperature at which it happened is incomplete.
2. **Can the fault be reproduced,** or at least provoked, by recreating the cause? An intermittent fault that cannot be provoked can still be closed, but the closure is weaker and must say so.
3. **Does removing the cause remove the fault,** shown by a retest in the condition where the fault appeared?

A repeat of the test that passes does not answer any of the three. "It passed on retest" means only that the fault did not recur in that run. An intermittent workmanship fault, the kind thermal cycling exists to find, will pass many runs before it fails again, and if it fails again in orbit there is no second chance. An anomaly closed as "could not reproduce" stays on the open-item list with an owner, goes to the review that accepts the spacecraft, and is listed in the hand-over to operations (Chapter 15) so that the operations team knows what to watch for.

The software validation facility is a useful investigation tool. The simulator's failure manager can inject the failure that the investigation suspects, and its instructor recorder can replay the archived telemetry from the test, so that the team can compare what the spacecraft did with what the simulator does when the suspected failure is injected (TOOLS.md Part A). Agreement does not prove the cause, because the simulator models the failure that the team chose to inject, but disagreement rules a cause out cheaply.

## 14.2 Nonconformance control

### 14.2.1 Review boards and dispositions

When the investigation shows that the item under test does not meet its specification, or when the cause cannot be pinned on the test set-up, the anomaly becomes a nonconformance and a nonconformance report (NCR) is raised. ECSS-Q-ST-10-09 organises nonconformance control around review boards (NRBs) that classify each nonconformance and decide its disposition; ECSS-E-ST-10-02 requires an NCR, in the format of ECSS-Q-ST-10-09 Annex A, whenever the verification process detects a nonconformity, processed according to ECSS-Q-ST-20 [ECSS-Q-ST-10-09; ECSS-E-ST-10-02 §5.3.1c]. Figure 14.1 shows the flow.

![Figure 14.1](figures/out/fig_v1_14_1_ncr_flow.png)

**Figure 14.1** — Anomaly and nonconformance flow with its decision points. An anomaly caused by the test set-up or procedure is corrected and recorded without an NCR; anything else becomes an NCR, is investigated, classified and dispositioned by the internal or customer review board, and is closed only when the corrective action has been verified and the VCD and as-built list updated.

*[Source: ECSS-Q-ST-10-09C Rev.1; ECSS-E-ST-10-02 §5.3.1; ECSS-E-ST-10-03 §4.3.4; drawn afresh for this book]*

Nonconformances are classified as major or minor. A minor nonconformance has no effect on form, fit, function, reliability, safety or interfaces and is dispositioned by the supplier's own board. A major one affects any of these, or needs a waiver of a requirement, and goes to a board with the customer present. For a university CubeSat the "customer" may be the launch broker for anything touching the launch interface, the funding agency for anything touching the mission requirements, and the team's own principal investigator for the rest; the point is that the person who decides is not the person who caused the problem.

The dispositions are few. **Use as is**: the item is accepted unchanged, with a justification that it still meets its purpose; if a requirement is not met, a waiver is raised. **Repair**: the item is brought to an acceptable but not original condition, for example a reworked solder joint or a bonded insert; repairs need an approved repair procedure and a retest. **Rework**: the item is brought back to full conformance with its drawing. **Return to supplier**: the item goes back for the supplier to deal with under its own nonconformance process. **Scrap**: the item is rejected. Each disposition carries a retest decision, which §14.2.2 quantifies.

The NCR also carries corrective action: the change that stops the same nonconformance happening again on this or another item. A cracked solder joint is repaired by resoldering it, and corrected by changing the inspection criterion, the soldering process or the operator's training so that the next board does not crack. Repair without corrective action fixes one spacecraft; corrective action fixes the process.

### 14.2.2 Rework and retest

Retest after rework has two purposes: to show that the repair works and to show that the act of repairing (disassembly, heat, handling, reassembly) has not introduced a new fault. GEVS gives explicit rules for both of the environments most often affected.

**Vibration.** A component reworked after it has been through its mechanical test programme gets at least a single-axis workmanship random vibration test at the GEVS minimum workmanship level (6.8 grms, Table 2.4-4), in the axis that most excites the reworked area; more axes or acceptance levels are needed if the rework or disassembly was extensive [GEVS §2.4.2.8]. GEVS Table 2.2-2 sets the acceptance duration at 1 min per axis.

**Thermal vacuum.** GEVS sets a workmanship goal of at least 12 thermal cycles before flight (Table 2.6-1, note 1) and then gives rules for equipment that fails during the campaign [GEVS §2.6.2.2.2]. Hardware that fails during unit-level testing repeats the whole unit-level test. Hardware that fails during subsystem testing repeats at least 4 unit cycles before reinstallation and then completes at least 2 subsystem cycles, or 8 unit cycles if no further subsystem testing will be done. For hardware that fails during system-level testing, a unit is removed, repaired and retested for at least 6 cycles before it goes back, and the system then completes at least 2 further cycles; if no system testing is to be repeated, the unit does at least 10 cycles before reinstallation. Ideally, the successful cycles after the rework add up to the 12-cycle goal again.

These are minima for the reworked unit. The rest of the spacecraft has its own plan, and a retest option that satisfies GEVS for the unit can still leave the other units short of the cycles the plan promised them, as the worked example shows.

**Worked example 14.1: a watchdog reset in the EOSAT-1 system TVAC**

*The anomaly (teaching case).* EOSAT-1's system thermal-vacuum test is planned as four cycles in a two-zone chamber, with the OBC governing both plateaus at its Chapter 10 targets of −25.0 °C and +48.0 °C (the GEVS protoflight temperatures capped at the unit's allowable range), 1 °C/min transitions, a comprehensive performance test (CPT) on the first cycle and a reduced functional test, the limited performance test of Chapter 8, on the others; one cycle takes 22.0 h on the full thermal network (Chapter 10, Worked example 10.2). Cycle 1 passes. Forty minutes into the cold plateau of cycle 2, during the reduced functional test, the S-band downlink on the RF SCOE drops, returns 38 s later carrying the boot loader's beacon report, and the MCS raises the event for an on-board reboot. The housekeeping shows `obdh.reboot_count` (0x030A) incremented by one, and the on-demand `obdh.last_reboot_cause` (0x0316), read after the application is rebooted, gives 2, the watchdog.

*Stop, safe, record.* The test conductor pauses the procedure runner, holds the plateau, and marks the archive. Nothing is power-cycled. The OBC is rebooted into its application by the operations command sequence of the contingency card for a watchdog reset (CTG-010, OBDH watchdog recovery), which is itself a validation of that card on hardware. The reduced functional test is repeated at the same plateau and passes. The conductor raises an anomaly report and, because a reset at a plateau is not explained by the test set-up, an NCR.

*Investigation.* The fault tree of Figure 14.2 lists the candidate causes in four classes. The software class is examined first because it is cheapest: the archive shows the CPU load (`obdh.cpu_load`, 0x0302) below 40 % in the minute before the reset, and the same functional test ran without a reset at the cold plateau of cycle 1, so a task overrun is unlikely. The simulator replay with an injected CPU spike (the `obc_watchdog` scenario of the training set) produces a reset only above 95 % load, which the archive excludes. The power class is excluded by the bus voltage trace, which stays above 29 V, and by the battery, which sits on its heater thermostat near +5 °C with charging inhibited, as Chapter 10 plans for the cold operational plateau, without a dip. The test set-up class is excluded by the procedure runner's command log, which shows one telecommand in the 60 s before the reset, and by the chamber feedthrough isolation check. The hardware class remains. The OBC is removed after the chamber is returned to ambient, inspected under magnification and thermally cycled on the bench while its clock output is monitored; at −20 °C the oscillator output drops out intermittently, and the inspection finds a cracked solder fillet on the crystal oscillator. The configured watchdog period is 30 s (`obdh.yaml`; the manual's 10 s is a documented mismatch, series baseline), long enough for a clock dropout of a few seconds to pass without a reset and too short for a longer one.

![Figure 14.2](figures/out/fig_v1_14_2_fault_tree.png)

**Figure 14.2** — Fault tree for the EOSAT-1 TVAC watchdog-reset anomaly. Each leaf is closed by a record; the leaf in orange is the root cause confirmed by inspection and by provoking the fault on the bench.

*[Source: teaching case built on sim/configs/eosat1 telemetry/parameters.yaml (0x0302, 0x030A, 0x0316), subsystems/obdh.yaml watchdog_period_ticks, scenarios/obc_watchdog.yaml]*

*Disposition.* The NCR is classified major (it affects function) and goes to the customer board. Because the spacecraft has already been through protoflight vibration, the 6U CubeSat specification also requires the dispenser integrator to be told before the OBC is removed, since disassembly after protoflight testing obliges the developer to agree the path forward with the integrator [CDS-6U §4.5.2]. Disposition: repair (resolder the oscillator to the approved procedure and inspect), with corrective action on the supplier's inspection criterion for that package. Retest: vibration and thermal vacuum.

*Retest options (method).* The OBC failed during system-level testing, with system testing remaining, so the GEVS minimum is 6 unit cycles before reinstallation and at least 2 system cycles after it. The duration of one cycle is

$$t_{cycle} = \frac{2\,\Delta T}{\dot{T}} + 2\,(t_{dwell} + t_{test})$$

which, with $\Delta T$ = 73.0 K (the OBC's −25.0 to +48.0 °C) and $\dot{T}$ = 1 °C/min, gives 6.43 h for a unit cycle with 1 h of dwell and 1 h of functional test per plateau `[ASSUMPTION: a small unit settles quickly]`. The same linear formula would give 12.2 h for a system cycle (NUMBERS H4.7), but Chapter 10 showed that it ignores the lag of the spacecraft behind the chamber; the system cycle used here is the 22.0 h of the full-network transient. A return to the chamber costs 32 h of pump-down, bake and set-up (NUMBERS H4.8 assumptions); the unit chamber 8 h `[ASSUMPTION]`. Before the failure the OBC had 8 cycles in its supplier's acceptance record `[ASSUMPTION: the supplier-evidence option of V1-DR-14 in Chapter 10]` and 1 completed system cycle; the failed cycle does not count. Script: `analysis/ch14_retest_cycles.py`.

*Results.* Table 14.1 compares four options.

**Table 14.1** — Retest options after the EOSAT-1 OBC rework. "After rework" counts successful cycles following the repair; "rest of spacecraft" counts the system cycles the other units complete against the plan of four. Chamber time is the added time from the failure to the end of the campaign; "delta" is the schedule extension against the original plan.

| Option | Unit cycles | System cycles | After rework (goal 12) | OBC total | Rest of spacecraft (plan 4) | Unit chamber (h) | System chamber (h) | Delta vs plan (h, days) |
|---|---|---|---|---|---|---|---|---|
| A, GEVS minimum | 6 | 2 | 8 (short 4) | 17 | 3, short of plan | 46.6 | 76.1 | 56.6, 2.4 |
| B, finish the plan | 6 | 3 | 9 (short 3) | 18 | 4 | 46.6 | 98.1 | 78.6, 3.3 |
| C, finish the plan, more unit cycles | 9 | 3 | 12 | 21 | 4 | 65.9 | 98.1 | 97.9, 4.1 |
| D, more system cycles | 6 | 6 | 12 | 21 | 7 | 46.6 | 164.2 | 144.7, 6.0 |

*[Source: analysis/ch14_retest_cycles.py; GEVS §2.6.2.2.2 and Table 2.6-1 note 1]*

Option A satisfies GEVS for the OBC but leaves every other unit with three system cycles instead of the four the plan promised them, so it is not acceptable for the system. Option B completes the plan but leaves the reworked OBC three cycles short of the 12 GEVS would ideally see after a rework, which needs a recorded acceptance of the shortfall. Option C closes both, at 0.8 days more than B, by adding three cycles at unit level where they are cheap. Option D also closes both but puts three extra protoflight cycles on every unit of the spacecraft, using up fatigue life on hardware that has no reason to be retested. The recommended disposition is C. Before reinstallation the OBC also gets the single-axis workmanship random vibration test of GEVS §2.4.2.8 at 6.8 grms for 1 min, in the axis normal to the board, because the resoldered joint has not seen vibration since the repair; and after reinstallation the spacecraft repeats its comprehensive performance test (Chapter 8) before re-entering the chamber.

*Checks.* The rule function was also applied to the other branches of the GEVS rule and reproduces them: repeat all unit testing for a unit-level failure; 4 unit and 2 subsystem cycles for a subsystem-level failure with testing remaining, 8 if none remains; 10 unit cycles for a system-level failure with no system testing remaining. The linear cycle formula in the script reproduces NUMBERS H4.7 (12.19 h) when given the V1-X06 span, and the system cycle is read from the Chapter 10 output rather than retyped. The failed cycle is excluded from every count.

*Closing the NCR.* The NCR closes when four records exist: the inspection of the repaired joint, the vibration test report, the unit TVAC report with the oscillator monitored at the cold plateaus, and the system TVAC report showing cycles 2 to 4 without a reset. The corrective action on the supplier's inspection criterion is verified separately, by the supplier's next inspection report, and stays on the open-item list until that report arrives.

### 14.2.3 Waivers and deviations

A deviation is a planned departure from a requirement agreed before the product is built or tested; a waiver is an acceptance after the fact of a product that does not meet a requirement. Both are formal documents with the requirement, the departure, the justification and the signature of the authority that owns the requirement. ECSS-M-ST-10 makes the acceptability of all waivers and deviations an objective of both the qualification and the acceptance review [ECSS-M-ST-10 §4.4.3.6]. EOSAT-1 carries several that the reviews must see: the wet mass above the CDS typical 6U figure (V2 and Chapter 12), the transmitter inhibit shorter than the CDS 45 min rule (V1-DR-02 and Chapter 15), and any shortfall accepted in Option B above if the board chose it.

## 14.3 Test documentation

### 14.3.1 Specification, procedure, report

Three documents carry a test, and ECSS gives each a document requirements definition (DRD) that lists its content. The test specification says what is to be tested and why: the requirements it verifies, the test article and its configuration, the levels and durations, the pass/fail criteria, the instrumentation and the facility [ECSS-E-ST-10-03, Annex B]. The test procedure says how: step by step, with the set-up, each step's action and expected result, the hold points, the contingency and emergency actions, and the signature blocks [ECSS-E-ST-10-03, Annex C]. The test report says what happened: the test results with supporting data (execution dates, the as-run procedure, facility results), their analysis, the anomalies and deviations, and the conclusions in relation to the requirements, correlated with the VCD and ending in a verification close-out judgement [ECSS-E-ST-10-02, Annex C]. Appendix C gives templates for all three, adapted from the DRD content.

Figure 14.3 shows how these documents sit in the AIT document tree. The verification plan and VCD (Chapter 2) call up an AIT plan, a test specification per test and analysis reports for the requirements verified by analysis. Each specification calls up procedures; each run produces as-run records, anomaly reports and NCRs; each test produces a report that updates the VCD; and all of it ends in the acceptance data package (ADP; NASA calls it the end-item data package, EIDP).

![Figure 14.3](figures/out/fig_v1_14_3_documents.png)

**Figure 14.3** — The AIT document tree, from the verification plan and VCD to the acceptance data package.

*[Source: ECSS-E-ST-10-02C Rev.1 Annexes A–C; ECSS-E-ST-10-03 Annexes A–C]*

When the test software is also the operations software, much of the report writes itself. The procedure runner of the MCS records each step with its time, the telecommand sent, the telemetry verified and the pass or fail result, and the archive holds the full telemetry. Chapter 7 describes the report export TOOLS.md asks the simulator owner for; until it exists, the `tm_report.py` tool produces the packet counts, event log and trend data that the report's results section needs. The engineer's assessment (whether a value that passed was close to its limit, whether a trend over the test means anything) still has to be written by a person.

### 14.3.2 As-run records and deviations

The as-run procedure is the procedure as it was executed, with every step signed, every measured value written in, and every departure marked. Departures are of two kinds. A redline is a correction made during the test to a step that was wrong as written (a wrong parameter identifier, a wrong command argument) and that the test conductor and quality representative agree does not change the test's purpose; it is marked on the as-run copy, signed, and fed back into the master procedure afterwards. A procedure variation changes what the test does (a level, a duration, a step order) and needs the authority that approved the procedure. Any departure not recorded is a test that cannot be shown to have been done as specified, and its result cannot close a verification requirement.

For EOSAT-1 the procedures are data (Markdown or YAML files under configuration control, Chapter 7), so the master copy is the file, and a redline becomes a change to the file with a new version number. The as-run record must name the version that was run; a test that ran version 3.1 of a procedure cannot be closed against version 3.2.

## 14.4 Configuration and the as-built record

The as-built configuration is the list of what is actually in the spacecraft: every unit by part number and serial number, every software and firmware image by version and checksum, every configuration table, every non-standard item (shims, potting, staking, rework), and every open nonconformance and waiver against it. It is compared with the as-designed configuration, the product baseline that CDR released, and every difference is either authorised by a change, a deviation or a waiver, or is itself a nonconformance [ECSS-M-ST-40].

Two audits make the comparison formal. NASA and US practice call them the functional configuration audit (FCA), which checks that the product's tested performance meets its functional requirements, and the physical configuration audit (PCA), which checks the product as built against its design documentation. ECSS reaches the same checks through the reviews: the qualification review confirms that the verification record shows the design meets its requirements, and the acceptance review verifies the as-built product and its constituents against the as-designed product [ECSS-M-ST-10 §4.4.3.6.3, §4.4.3.6.4]. Chapter 12 §12.4 gives the EOSAT-1 physical configuration audit as a checklist of records.

On a small spacecraft the as-built record is easy to lose because changes are small and frequent: a firmware update to the radio, a heater set point changed in a configuration table, a replacement burn wire after a ground deployment. Each one changes what will fly. The rule that keeps the record honest is that no change is made to the flight spacecraft without a record that names it, and the record is filed before the next test is run. The procedure runner's configuration hash, which TOOLS.md asks to be part of the test-report export, ties every test to the configuration it was run on.

The as-built record is also what operations receives (Chapter 15). The flight database must match the as-built telemetry calibrations; the on-board configuration tables in the spacecraft must match the ones the operations team believes are there; and the list of what was changed after each test tells the operations team which tests no longer describe the spacecraft exactly.

## 14.5 Reviews

### 14.5.1 Test readiness review

ECSS-E-ST-10-03 makes each block of tests (mechanical, EMC, thermal, functional) subject to three reviews: a test readiness review (TRR) before it, a post-test review (PTR) after it, and a test review board (TRB) that reviews the results [ECSS-E-ST-10-03 §4.3.2.2]. The TRR is chaired by the product assurance manager of the authority responsible for the test; it checks that every condition allows the test to proceed and ends in a decision to proceed or not, with every open point identified and assigned before the test starts. Its fourteen topics are the checklist of Worked example 14.2.

**Worked example 14.2: TRR package for the EOSAT-1 system thermal-vacuum test**

*Inputs.* The fourteen TRR topics of ECSS-E-ST-10-03 §4.3.2.2b; the EOSAT-1 VCD status (Chapter 2 and Appendix B); the procedure audit of `procedure_audit.py` (Chapter 7); the TVAC test levels and timing of Chapter 10 (NUMBERS H3, H4); the facility certificates of Chapter 4.

*Method.* For each topic, name the record that answers it and its status. A topic answered by an opinion ("the team is ready") rather than a record fails.

*Result.* Table 14.2.

**Table 14.2** — TRR checklist for the EOSAT-1 system thermal-vacuum test: the ECSS-E-ST-10-03 topics and the record that answers each.

| # | TRR topic (ECSS-E-ST-10-03 §4.3.2.2b) | EOSAT-1 record | Status at TRR |
|---|---|---|---|
| 1a | Approved AIT plan | AIT plan with the TVAC block and its position after vibration (Chapter 4) | Approved |
| 1b | Approved test specification | TVAC test specification: unit test temperatures by the GEVS route capped at the allowable ranges (OBC −25.0 … +48.0 °C), two-zone chamber, cycle count per V1-DR-14, GEVS dwell criterion, thermal balance cases (Chapter 10, V1-X07) | Approved |
| 1c | Test predictions | Plateau timing from the full-network transient (22.0 h cycle) and the 2.15 h radiative time constant (NUMBERS H4.4); predicted unit temperatures per plateau (Chapter 10, Table 10.3) | Issued |
| 1d | Approved procedures, with contingency and emergency procedures | TVAC procedure; CPT and RFT procedures (Chapter 8); contingency cards to be used in the chamber (watchdog reset, load shed) | Approved; `procedure_audit.py` reports no unresolved TC or TM |
| 1e | Measurement point plan | Thermocouple map beside each flight thermistor (V1-X07) | Approved |
| 1f | Facility readiness report | Chamber pressure, shroud and baseplate capability, calibration (ECSS-Q-ST-20-07) | Received |
| 1g | Test schedule | Chamber time 144 h (6.0 days) for four cycles, including pump-down, bake-out and thermal balance (Chapter 10, Table 10.4) | Approved |
| 1h | Acceptance data packages of lower-level items | Supplier data packages of OBC, battery, radio, imager | Filed; imager package open (action) |
| 2 | Item under test configuration | As-built list at the end of vibration and the post-vibration CPT | Current |
| 3 | Test configuration and set-up | Set-up drawing, harness feedthrough list, RF SCOE coax path | Approved |
| 4 | Inspection status (KIP, MIP) | Pre-test inspection record, workmanship photographs | Done |
| 5 | Facility, environment, instrumentation, calibration | Calibration certificates of thermocouples and data logger | Current |
| 6 | Cleanliness, hazards and safety | Bake-out witness plate and TQCM plan (V1-X08); battery hazard analysis | Approved |
| 7 | GSE and infrastructure | EGSE, MCS with the AIT limit set loaded (V1-X15), solar-array simulator | Verified |
| 8 | Nonconformances affecting the item, GSE or facility | NCR list: none open against the OBC, battery or radio | Reviewed |
| 9 | Waivers and deviations | Mass waiver (V2, V1-DR-01), RF inhibit timing (V1-DR-02) | Listed; neither affects TVAC |
| 10 | Personnel qualification and availability | Shift rota, certified test conductors | Approved |
| 11 | Results of a test rehearsal | Dry run of the procedure on the FlatSat and simulator | Done |
| 12 | Pass/fail criteria completeness | Every step of the CPT and RFT has a numerical criterion in the AIT limit set | Checked |
| 13 | Assignment of responsibilities | Test conductor, quality, facility operator, spacecraft responsible per shift | Approved |
| 14 | Test schedule | As 1g, with shift boundaries | Approved |

*[Source: ECSS-E-ST-10-03C Rev.1 §4.3.2.2b; this book, Chapters 4, 7, 8 and 10; NUMBERS H3, H4; EOSAT1_EXTENSIONS V1-X06 to V1-X08, V1-X15, V1-X16]*

*Check.* Every topic has a record. One action is open (the imager supplier's data package) and is assigned with a closure date before the chamber closes, as the standard requires. The cold-plateau topics (12 and 7) depend on the AIT limit set: the OBC cold plateau, −25.0 °C, is 5.0 K below the flight red-low limit of −20 °C, so without the AIT set the MCS would raise red alarms at every cold plateau, and an operator who learns to ignore red alarms in the chamber will miss the real one. The TRR checks that the AIT set is the one loaded, by its configuration identifier. It also has to resolve a conflict between two chapters: the AIT red-low proposed in V1-X15 and derived in Chapter 7 is −25 °C, the OBC's rating, which gave 2.4 K of margin against the earlier −22.6 °C plateau and gives none against Chapter 10's −25.0 °C target. Either the plateau target is raised by at least the chamber's control tolerance, or the test runs to the rating with a stop rule at it; the TRR records which (V1-DR-17, Appendix F).

### 14.5.2 Post-test review and test review board

The PTR declares the test complete and releases the item and the facility. It checks that all data were acquired and archived as specified, that every anomaly raised has entered the NCR process with its data collected, that the test followed the plan, specification and procedures except where a recorded variation or NCR says otherwise, and the state of the item and the GSE after the test [ECSS-E-ST-10-03 §4.3.2.3]. It is held before the test configuration is broken, because some data can only be collected while the set-up is still in place.

The TRB comes later, when the test report exists. It reviews the report, the facility report, the inspection and cleanliness report, the NCRs with their board minutes and waivers, and the procedure deviations, and concludes on whether the test achieved its objectives. One of its tasks deserves emphasis for small teams: reviewing every NCR still open to confirm that none affects the achievement of the test objectives [ECSS-E-ST-10-03 §4.3.2.4]. An open NCR that does affect them means the test has not closed its verification requirements, whatever the report's conclusion says.

### 14.5.3 Qualification and acceptance reviews

ECSS-M-ST-10 places three project reviews in Phase D: the qualification review (QR) during the phase, the acceptance review (AR) at its end, and the operational readiness review (ORR), also at its end [ECSS-M-ST-10 §4.4.3.6]. The QR confirms that the verification process has shown the design, with its margins, meets the requirements, that the verification record is complete at every level, and that all waivers and deviations are acceptable. The AR confirms that the product is free of workmanship errors and ready for use, that the acceptance verification record is complete, that all deliverables exist, that the as-built product matches the as-designed product, that waivers and deviations are acceptable and the acceptance data package complete; it authorises delivery and releases the certificate of acceptance. The ORR, which O1 Chapter 12 describes from the operations side, checks the operational procedures against the flight system and the readiness of the team.

For a protoflight spacecraft the QR and AR examine the same tests from two directions. The protoflight levels are qualification levels applied for acceptance durations (Chapter 3), so the same vibration and TVAC records serve as qualification evidence for the design and as acceptance evidence for the flight unit. A small project can hold them as one meeting with two decisions, provided the two decisions are recorded separately: a design can be qualified while the flight unit is not yet accepted, for example while an NCR on a workmanship defect is open.

The VCD is the spine of both reviews. At the QR every requirement whose verification stage is qualification must show status "closed" with a reference to its close-out evidence; at the AR every requirement with an acceptance stage must do the same. Appendix B gives the EOSAT-1 VCD with its status at AR, and the items that remain open at AR are those verified in orbit, which Chapter 13 §13.6 lists with their first in-orbit check.

Which NCRs may remain open at acceptance? ECSS-M-ST-10's AR objectives leave no open item unaccounted for: every open item must be either closed, or accepted through a waiver signed by the requirement owner, or transferred to the next phase with an owner and a date. A minor NCR on a ground-support item can stay open; a major NCR on the flight unit stays open only with a waiver from the customer board, and it then appears in the hand-over package (Chapter 15) as something the operations team must know about.

## 14.6 Reviews for a small team

The reviews in this chapter are written for organisations with separate engineering, quality and customer staff. A CubeSat team of eight students and a supervisor has none of that separation, and the temptation is to drop the reviews as overhead. NASA's guidebook for small technology-development spacecraft keeps the reviews but tailors their size and formality [NASA-SST-GUIDE]. O1 Chapter 12 §12.3.5 gives the same advice for the operations reviews: combine reviews rather than omit them, answer with records, and bring in at least one outside reviewer. For AIT the tailoring looks like this.

- **Combine the TRR with the previous PTR,** as ECSS-E-ST-10-03 allows. A thirty-minute meeting at the end of vibration, with the vibration PTR checklist and the TVAC TRR checklist on the table, does both jobs.
- **Make the checklist the agenda.** Table 14.2 is fourteen lines. Each line gets a record or an action, and the meeting ends with a written decision.
- **Separate the roles even if the people overlap.** The person who chairs the TRR, acting as product assurance, should not be the test conductor for that test. On a team of eight that is possible for every test.
- **Bring one outsider to the QR/AR.** A faculty member from another project, an engineer from the launch broker or a member of another university team. The outsider's job is to ask for the record behind each claim.
- **Keep the NCR log from day one.** A shared spreadsheet with the NCR number, date, item, description, classification, disposition, retest, corrective action and closure date is enough, provided it is under configuration control and every NCR has a closure record.

The cost of not doing these things appears in orbit, where an anomaly whose ground history is undocumented has to be diagnosed from scratch by an operations team that never saw the spacecraft on the bench.

---

## Summary

| Topic | Key points |
|---|---|
| First minute | Stop (pause, do not abort), safe (as the procedure defines; do not power-cycle), record (time, step, configuration, archive mark) |
| Root cause | Explains every observation, can be provoked, and its removal removes the fault; "passed on retest" closes nothing |
| Nonconformance control | NCR, classification (major/minor), NRB, dispositions (use as is, repair, rework, return to supplier, scrap), corrective action verified separately |
| Retest rules | Vibration: single-axis workmanship random at 6.8 grms after rework; TVAC: 6 unit + 2 system cycles after a system-level failure with testing remaining, 10 unit cycles if none, 12 cycles after rework as the ideal |
| EOSAT-1 example | OBC watchdog reset at the cold plateau of cycle 2; cracked oscillator fillet; option C (9 unit + 3 system cycles) restores 12 cycles and the plan's 4 system cycles for 97.9 h (4.1 days) of added schedule |
| Documents | Test specification and procedure (ECSS-E-ST-10-03 Annexes B, C), test report (ECSS-E-ST-10-02 Annex C), as-run with redlines and variations, ADP/EIDP |
| Configuration | As-built against as-designed; FCA and PCA, or the QR and AR checks of ECSS-M-ST-10 |
| Reviews | TRR (14 topics, each answered by a record), PTR, TRB; QR and AR on the same protoflight evidence, with separate decisions |
| Small teams | Combine, do not omit; checklist as agenda; separate roles; one outsider; NCR log from day one |

---

## Problems

1. **Bent pin.** After the random vibration test, the inspection finds a bent pin in the S-band radio's data connector. Write the NCR (description, classification, disposition, retest, corrective action) and state who must sign it.

2. **Rework after the last cycle.** The OBC fails on the last planned system TVAC cycle and no system testing will be repeated. Using GEVS §2.6.2.2.2, give the unit cycles required before reinstallation, the chamber time with the unit cycle of Worked example 14.1, the number of cycles after rework, and the shortfall against the 12-cycle goal.

3. **Subsystem-level failure.** A unit fails during a subsystem-level test with two subsystem cycles still planned. State the GEVS minimum retest. How does it change if the subsystem goes straight to the system without further subsystem cycles?

4. **Missing DRD content.** A team's TVAC test report contains the plots of every thermistor, the pass/fail result of each CPT step and a one-paragraph conclusion. Using ECSS-E-ST-10-02 Annex C, list what is missing.

5. **TRR for random vibration.** Prepare the TRR agenda and pass criteria for the EOSAT-1 protoflight random vibration test (8.19 grms, 1 min per axis, V1-X03). Which TRR topics are specific to vibration, and which record answers each?

6. **Retest is not root cause.** Explain, with the EOSAT-1 watchdog case, why "the reduced functional test passed when repeated at the same plateau" does not close the anomaly. What would have happened to the spacecraft if it had?

7. **Option costs.** Recompute the schedule column of Table 14.1 if the functional test at each system plateau is cut from 3 h to 2 h (all other inputs unchanged). Which option is recommended now, and why?

8. **Open NCRs at AR.** EOSAT-1 reaches its acceptance review with three open NCRs: a minor one on the EGSE power supply calibration, a major one on a magnetometer offset that exceeds its specification by 20 % but is within what the attitude filter can calibrate in orbit, and a minor one on a missing torque record for two fasteners of the dispenser interface. Decide what must happen to each before the certificate of acceptance is released, and who signs.

### Answers to numerical problems

2. 10 unit cycles; 72.3 h of unit chamber time (8 h overhead + 10 × 6.43 h); 10 cycles after rework; short by 2.
3. At least 4 unit cycles before reinstallation, then at least 2 subsystem cycles; 8 unit cycles if no subsystem cycles follow.
7. With 2 h of testing per plateau the system cycle is 22.04 − 2 = 20.04 h. Against the shortened plan, options A to D add 58.6, 78.6, 97.9 and 138.7 h (B and C are unchanged because they run exactly the remaining planned cycles; only the cycles above or below the plan change). The recommendation (C) does not change.

**Answer outlines for the discussion problems.**

1. Description: bent pin n of the S-band data connector found at post-vibration inspection, with the connector and harness identification. Classification: major, because the pin carries a flight function; it would be minor only on an unused pin. Disposition: rework (replace the connector half or the pin, per the supplier's procedure) and retest. Retest: continuity and isolation of the connector, the S-band functional test and an LPT; whether a vibration retest is needed follows the GEVS rework rule (Chapter 14). Corrective action: mating procedure with pin inspection and a connector saver, mate/demate count recorded. Signatures: the NRB (project, product assurance, test conductor) and, for a major, the customer.
4. Missing against the test report DRD: the test objectives and the reference to the specification and procedure; the configuration of the article and of the facility; the as-run deviations; the instrumentation list and calibration; the test conditions achieved against those specified (plateau temperatures and durations, pressure); the anomalies and NCRs raised; the evaluation of results against the success criteria for each requirement; and the conclusions on verification status for the VCD lines the test closes.
5. Agenda: readiness of the article (CPT passed, configuration and open NCRs), of the facility (calibration, fixture survey, control strategy, notching and abort lines), of the procedure (approved version, levels 8.19 grms 1 min per axis, run-up, axis order), of the people (roles, witnesses), and of safety (inhibits, RBF pin, hazards). Vibration-specific topics: fixture survey and accelerometer locations, notching and response limits (Chapter 9), abort criteria, the low-level signature plan and acceptance criteria, inhibit monitoring. Records: fixture survey report, instrumentation and calibration list, test specification, signature procedure, inhibit-monitoring set-up.
6. Passing on repetition shows only that the fault is intermittent. In the watchdog case the cause (a software timing or a cold-sensitive component) remains, so the spacecraft would fly with a latent reset that appears at the cold end of the orbit, perhaps in LEOP, when the cause is hardest to investigate and a reset costs most. Closure needs a root cause that explains every observation and a corrective action proved by test.
8. EGSE power-supply calibration (minor, ground equipment): may remain open with an owner and date if it does not affect the validity of any flight test result; the PA manager signs. Magnetometer offset (major, out of specification): needs an NRB disposition of 'use as is' with a justification that the attitude filter calibrates it in orbit, accepted by the customer as a waiver, and a line in the hand-over list. Missing torque record (minor, flight interface): must be closed before acceptance by re-torquing or by inspection with witness and recording; the certificate of acceptance is signed by the customer once all NCRs are closed or dispositioned.


---

## References

1. ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018. [https://ecss.nl/standard/24183](https://ecss.nl/standard/24183)
2. ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018, §5.3 and Annexes A–C. [https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/](https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/)
3. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022, §4.3.2, §4.3.4 and Annexes A–C. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
4. ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009, §4.4.3.6. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
5. ECSS, *Space project management — Organization and conduct of reviews*, ECSS-M-ST-10-01C, 15 November 2008. [https://ecss.nl/standard/ecss-m-st-10-01c-organization-and-conduct-of-reviews/](https://ecss.nl/standard/ecss-m-st-10-01c-organization-and-conduct-of-reviews/)
6. ECSS, *Space project management — Configuration and information management*, ECSS-M-ST-40C Rev.1, 6 March 2009. [https://ecss.nl/standard/ecss-m-st-40c-rev-1-configuration-and-information-management/](https://ecss.nl/standard/ecss-m-st-40c-rev-1-configuration-and-information-management/)
7. ECSS, *Space product assurance — Quality assurance*, ECSS-Q-ST-20C Rev.2, 1 February 2018. [https://ecss.nl/standard/ecss-q-st-20c-rev-2-quality-assurance-1-february-2018/](https://ecss.nl/standard/ecss-q-st-20c-rev-2-quality-assurance-1-february-2018/)
8. ECSS, *Space product assurance — Quality and safety assurance for space test centres*, ECSS-Q-ST-20-07C, 1 October 2014. [https://ecss.nl/standard/ecss-q-st-20-07c-quality-and-safety-assurance-for-space-test-centres-1-october-2014/](https://ecss.nl/standard/ecss-q-st-20-07c-quality-and-safety-assurance-for-space-test-centres-1-october-2014/)
9. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021, §1.9.3, §2.4.2.8, §2.6.2.2.2, Tables 2.2-2, 2.4-4, 2.6-1. [https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf](https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf)
10. The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018, §4.5.2. [https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf](https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf)
11. NASA Small Spacecraft Technology Program, *Guidebook for Technology Development Projects*, 5 August 2021. [https://www.nasa.gov/wp-content/uploads/2021/08/smallsattechdevguidebook_rev-508d1.pdf](https://www.nasa.gov/wp-content/uploads/2021/08/smallsattechdevguidebook_rev-508d1.pdf)
12. Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), 2027, Chapters 12 and 17.

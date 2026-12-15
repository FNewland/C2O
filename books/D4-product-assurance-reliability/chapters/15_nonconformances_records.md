# Chapter 15 — Nonconformances, Alerts, Critical Items and Records

> **Recommended background.** Chapter 1 (the PA organisation and its independence), Chapter 5 (FMECA, critical items and single-point failures), Chapter 13 (workmanship) and Chapter 14 (software problem reports). The standards are ECSS-Q-ST-10-09C Rev.1 (nonconformance control), ECSS-Q-ST-10-04C (critical-item control), ECSS-Q-ST-10C Rev.1 (alerts), ECSS-Q-ST-20C Rev.2 (quality assurance and the end item data package) and ECSS-Q-ST-20-10C (off-the-shelf items). O1, *Spacecraft Mission Operations*, takes over where this chapter stops: the anomaly report and review board of a spacecraft in orbit.

Analyses predict, tests and inspections find, and records remember. This chapter is about the last of these and about the decisions the records carry. A product assurance system that finds a defect and does not record it has found nothing the next team can use; one that records it without deciding what to do with the item, why it happened and how to stop it happening again has filled a database and changed nothing. The chapter follows a nonconformance from detection to close-out under ECSS-Q-ST-10-09C Rev.1, then covers the critical-item list, alerts, lessons learned, off-the-shelf items and the end item data package that accompanies a flight unit to its acceptance review. It ends with two nonconformance reports written from EOSAT-1's own configuration history and with the burn-down of EOSAT-1's critical-item list to the acceptance review.

## Learning objectives

By the end of this chapter, you will be able to:

1. Run the nonconformance process of ECSS-Q-ST-10-09C Rev.1: detection and immediate actions, the nonconformance report (NCR), the internal and customer review boards, disposition, corrective and preventive action, and close-out.
2. Classify a nonconformance as major or minor and choose and justify a disposition: return to supplier, use as is, rework, repair or scrap.
3. Build and maintain a critical-item list under ECSS-Q-ST-10-04C and plan each item's close-out to the acceptance review.
4. Explain the alert system and the limits of lessons-learned databases, using the NASA Inspector General's review of NASA's system.
5. Specify the records for a CubeSat flight model, including the end item data package and the treatment of bought-in units under ECSS-Q-ST-20-10C.
6. Trace a nonconformance disposition to the operations constraint it creates, and write an NCR for a configuration defect found on the flatsat.

---

## 15.1 Nonconformance control

### 15.1.1 What a nonconformance is

A nonconformance is any departure of an item from its specified requirements: a dimension out of tolerance, a solder joint that fails the inspection criteria, a test result outside its limits, a wrong part fitted, a document that does not match the hardware, a software behaviour that departs from its specification. ECSS-Q-ST-10-09C Rev.1 sets the requirements for the system that records, reviews, disposes of and closes nonconformances on a space project [ECSS-Q-ST-10-09C-R1]. NASA uses the terms discrepancy report or problem report for the same record; the logic is the same.

A nonconformance is not the same as a failure. A unit can meet every functional requirement and still be nonconforming (a connector with the wrong plating), and a unit can fail in test while conforming to its drawing (a design that was wrong). Both go through the system. A test anomaly becomes an NCR when the investigation shows that an item, a test set-up or a document departed from its requirements; until then it is an anomaly under investigation, logged in the test record. Problem 15.5 asks where to draw that line.

### 15.1.2 Detection and immediate actions

When a nonconformance is detected, the supplier's project PA representative makes a preliminary assessment of its extent and cause and then acts at once: provides for the safety of people and equipment; marks the nonconforming item and, unless the PA representative decides otherwise, segregates it in a marked holding area with access limited to people the review board authorises; and prevents the same nonconformance recurring on similar items in work at the time, which can mean suspending manufacture or test. Where segregation is impracticable (a harness already installed in the spacecraft), the item is marked "not to be used" and protected from unauthorised use [ECSS-Q-ST-10-09C-R1].

The NCR is then written on the form of the standard's Annex A and submitted to the internal review board. The description must be clear and detailed enough to be understood by someone who was not there, and the NCR must be traceable to the quality and manufacturing records of the item.

*[Source: ECSS-Q-ST-10-09C Rev.1, clause 5.1.]*

The Annex A form has 39 fields. They fall into five groups:

- **identification**: company, project, NCR number and revision, whether the item is a critical item, attachments;
- **the item and where the nonconformance was found**: item, drawing or part number, procedure number, supplier and purchase order, the activity in progress;
- **the observation**: description, initiator;
- **the internal review board's work**: classification, customer notification, verification, cause, reference to any failure report, corrective or preventive actions, PA and engineering signatures;
- **the customer review board's work and close-out**: dispositions, finally determined cause, actions, request for waiver, chair and member signatures, close-out.

### 15.1.3 The nonconformance review board

The review board (NRB) is the sole technical authority for the treatment of nonconformances under a business agreement. Its members decide by consensus, and its chair takes conflicts to higher management. The **internal NRB** has core members nominated by the supplier, including PA and engineering. It investigates causes and consequences, classifies the nonconformance and, for a minor one, disposes of it. If human error or poor workmanship was a primary or secondary cause, the supplier reviews the related documents and the competence of the people involved. The investigation of consequences can draw on the FMECA, the critical-item list or the design justification file. The supplier carries out irreversible physical operations on the item only with the customer's prior approval [ECSS-Q-ST-10-09C-R1].

A nonconformance is **major** if it can affect the customer's requirements on safety of people or equipment; operational, functional or technical requirements of the business agreement; reliability, maintainability or availability; lifetime; functional or dimensional interchangeability; interfaces governed by other business agreements; approved qualification or acceptance test procedures; or if a project-specific item is proposed for scrap. Everything else is **minor**. Classification rests on the severity of consequences, and cost and schedule play no part in it; several minor nonconformances on one item are re-evaluated together and may become major; and in case of doubt the classification is major.

A major nonconformance is notified to the customer within five working days of its detection and passed to the **customer NRB**, chaired by the customer's PA representative with the customer's engineering representative. The customer NRB checks whether higher-level customers are affected, decides whether more investigation is needed, and disposes of the item. Before disposing it reviews records of similar nonconformances, assesses the applicability of the disposition to items already built or in work, checks whether the item is critical, and decides whether an alert is needed. A major nonconformance disposed of as "use as is" or "repair" needs a request for waiver approved by the customer [ECSS-Q-ST-10-09C-R1].

*[Source: ECSS-Q-ST-10-09C Rev.1, clauses 3.2, 4.3, 5.2.]*

### 15.1.4 Dispositions and corrective action

The standard allows five dispositions, the same for minor and major nonconformances.

- **Return to supplier.** Only for procured items. The supplier reworks, repairs or replaces under its own nonconformance system.
- **Use as is.** The item is usable without removing the nonconformance. The justification must show that every requirement the item serves is still met, or a waiver must accept the departure.
- **Rework.** Additional work restores the item to full conformance with its requirements, without affecting earlier processes or the preconditions for later ones.
- **Repair.** The item is made to fulfil its intended use although it no longer conforms to the original requirement, by a qualified standard repair procedure or by a specific procedure the NRB approves. Every repair procedure includes the verification of its result.
- **Scrap.** The item cannot be recovered by rework or repair, for technical or economic reasons.

Separately from the disposition of the item, the NRB defines **corrective actions** that remove the cause and **preventive actions** that stop the same nonconformance occurring on similar items. The supplier implements them, and when every action has been carried out and verified, the supplier's PA representative closes the NCR and informs the customer. Figure 15.1 shows the life of an NCR.

![Figure 15.1](figures/out/fig_d4_15_1_ncr_lifecycle.png)

**Figure 15.1** — Life of a nonconformance report under ECSS-Q-ST-10-09C Rev.1: detection and immediate actions, internal NRB and classification, customer notification and customer NRB for majors, disposition, actions and close-out.

*[Source: drawn for this book from ECSS-Q-ST-10-09C Rev.1, clauses 4 and 5.]*

The distinction between disposition and corrective action is where many small teams go wrong. Reworking a cracked joint disposes of the item. It does nothing about the cause, which may be an iron set too hot, a missing preheat step, or an operator whose certification lapsed. If the NCR is closed when the joint is reworked, the next board will have the same crack.

### 15.1.5 Tools and records

The supplier may keep a database of nonconformances to follow up NCRs, produce the nonconformance status list of the standard's Annex B, and process NCRs electronically, and it should hold enough information for statistical and trend analysis [ECSS-Q-ST-10-09C-R1]. ESA's Nonconformance Tracking System (NCTS) is one implementation: a web-based tool, first released in 2005, built to support the ECSS nonconformance process across ESA projects and their suppliers [ESA-NCTS]. A student team needs less: a version-controlled folder with one file per NCR in the Annex A fields, a status list generated from them by a script, and a rule that nothing is closed without a link to its verification evidence. The point of the tool is the trend analysis the standard asks for, which a spreadsheet of free text cannot support.

---

## 15.2 Critical items

### 15.2.1 What makes an item critical

ECSS-Q-ST-10-04C defines how a project identifies, controls and closes its critical items [ECSS-Q-ST-10-04C]. Its informative checklist (Annex C) gives three groups of candidates.

- **General.** An item that is not qualified or validated for the application or has caused problems that remain unresolved; an item whose design performance is difficult to demonstrate; an item highly sensitive to production or use conditions such as contamination or radiation; an item that could significantly degrade the product's ability to meet its mission; an item with major difficulties or uncertainties expected in procurement, manufacture, assembly, inspection, test, handling, storage or transport.
- **RAMS.** An item that does not meet the failure-tolerance requirement; a residual single-point failure; a fracture-critical item such as a pressure vessel; a limited-life or limited-cycle item that can wear out, drift or degrade below its required performance in less than the storage plus mission time; an item that does not meet its derating requirements; an item found critical by worst-case analysis.
- **Components, materials and processes.** Long-lead items; EEE parts under export licence constraints, containing dangerous elements, sensitive to radiation or to on/off switching; new or unqualified parts, materials and processes; items with a history of flight failures.

The FMECA of Chapter 5 supplies the RAMS candidates directly, through its critical-item criteria (catastrophic severity, or criticality number of 6 or more) and its single-point-failure list. Chapter 10's derating analysis, Chapter 11's radiation analysis, Chapter 12's materials list and Chapter 13's harness analysis supply the rest.

### 15.2.2 The critical-item list through the lifecycle

The critical-item list (CIL) starts as a preliminary list at the preliminary design review (PDR), covering every critical item already known from the RAMS, parts, materials and quality disciplines, with recommendations for removing design deficiencies in detailed design. At the critical design review (CDR) the CIL is evaluated: each item becomes a candidate either for programme acceptance or for redesign, and the integrated CIL is held as the interim programme CIL until each item is baselined by programme approval or removed by a design change. From CDR to the acceptance review (AR), the supplier reports the status of open CIL items in its PA progress reports. Before AR the supplier prepares close-out documentation for every critical item: where the customer has agreed not to change the design, the documentation contains the retention rationale; where the design was changed, the CIL is updated to the new configuration and the item is closed. At the end of AR the supplier verifies the closure of all actions and submits it for customer approval [ECSS-Q-ST-10-04C].

*[Source: ECSS-Q-ST-10-04C, clauses 5.3.2 to 5.3.4 and Annex C.]*

Each CIL entry carries the item, the nature of its criticality, the associated risks (with a reference to the risk register of ECSS-M-ST-80C), its criticality level, the control actions, and their status (open, or closed with a reference to the close-out documents). The CIL and the risk register are two views of the same concerns: the CIL is the PA discipline's list of items that need special control; the risk register is the project's list of things that might go wrong and what they would cost. Every critical item has an entry in the risk register, and the two are reviewed together.

### 15.2.3 Retention rationale

On a small spacecraft most critical items stay in the design. EOSAT-1 flies a single magnetometer, a single gyro unit and a single imager chain because a second unit costs mass, power, volume and money the mission does not have. Retaining such an item is a decision, and the retention rationale records it: why the item cannot reasonably be made redundant, what evidence supports its reliability (heritage, screening, test), what the operations team can do if it fails, and who accepted the residual risk. A CIL entry closed as "retained" without that rationale is an open item with a closed status.

---

## 15.3 Alerts

An alert is a notice, circulated beyond one project, that a part, material, process or item has a problem that can affect other users. ECSS-Q-ST-10C Rev.1 requires the supplier to notify its customer of preliminary information on failures or problems that can result in an alert, when all of these hold: the item has multiple applications with implications for more than one project; the failure occurred within the specified design and usage limits, or within reasonably expected limits that were not precisely specified; a preliminary investigation has evidence of the root cause; and the failure is confirmed not to be random. The PA manager makes sure such failures are assessed and investigated until the affected items are disposed of, and that incoming alerts are assessed and acted on. The supplier takes part in the customer's alert system by assessing the impact of incoming alerts on its work, acting on them at every contractual level, and passing them to affected users within the project [ECSS-Q-ST-10C-R1].

*[Source: ECSS-Q-ST-10C Rev.1, clause 5.2.9.]*

The NRB is where alerts start: one of the customer NRB's tasks is to decide whether an alert is needed for other users of similar items (§15.1.3). For a university team, the most useful part of the alert system is the incoming side. Before CDR and again before the flight build, the parts engineer checks every part on the declared components list (Chapter 9) against the alerts available to the team, and records the check.

---

## 15.4 Lessons learned

### 15.4.1 Why databases alone do not produce learning

A lessons-learned system records what a project learned so that later projects can use it. The idea is sound and the practice is difficult, as the NASA Office of Inspector General's 2012 review of NASA's Lessons Learned Information System (LLIS) shows [NASA-OIG-IG-12-012]. The Inspector General surveyed the project managers of 28 of NASA's 32 science and space flight projects launched between January 2005 and May 2011. Only 16 of the 28 said they had used LLIS during their project, and only 12 had contributed lessons from their projects. Apart from the Jet Propulsion Laboratory, which contributed nearly 12 lessons a year, no NASA centre contributed consistently between 2005 and 2010; two large centres averaged about one lesson a year. The managers who did not use the system said it was outdated, not user-friendly and did not contain information relevant to their projects, and they cited competing demands on their time. The review also found that the policy had weakened over time: earlier policies asked for lessons throughout the project lifecycle, for example at major milestones, while the policy in force from 2007 did not explicitly require use of LLIS and did not require lessons to be identified until project close-out.

*[Source: NASA-OIG-IG-12-012, Overview and Results.]*

The survey proportions deserve a statistical caution of the kind Chapter 4 applies to failure fractions. With 28 respondents, the Wilson 95 % interval on the share who used LLIS (16/28 = 0.57) runs from 0.39 to 0.73, and on the share who contributed (12/28 = 0.43) from 0.27 to 0.61. The conclusion that use and contribution were far from universal is secure; a statement such as "57 % of NASA project managers use LLIS" is more precise than the data.

### 15.4.2 A lessons practice that works on a small team

The Inspector General's findings point to three design rules for a lessons practice: capture lessons when they happen rather than at close-out; make them findable from the place where the next person will be working; and make reading them part of a process step rather than an act of goodwill. For a six-person team, that becomes:

- every closed NCR and every closed software problem report carries a "lesson" field, one or two sentences, written by the NRB at closure;
- the lessons are tagged by subsystem and process and stored in the same repository as the design files, so a search from the harness drawing finds the harness lessons;
- the entry criteria of each review include "lessons for this subsystem read and the applicable ones closed or dispositioned", checked by the PA engineer;
- at the end of each project phase, one meeting reviews the lessons of that phase and turns the repeated ones into changes to a procedure, a checklist or a template, which is the only form in which a lesson changes what the next team does.

---

## 15.5 Off-the-shelf items

A CubeSat is largely assembled from bought units: EOSAT-1's configuration names a GomSpace NanoPower BPX battery, EnduroSat S-band and UHF radios and EnduroSat deployable solar arrays as its reference parts (`eps.yaml`, `ttc.yaml`). Their internal part grades, processes and workmanship are outside the project's direct control. ECSS-Q-ST-20-10C sets out how off-the-shelf (OTS) items are selected, characterised, qualified and accepted [ECSS-Q-ST-20-10C].

The process has three stages. In the first, the supplier issues a preliminary equipment specification and an OTS plan, surveys the market, opens an evaluation dossier for each candidate, and makes a preliminary make-or-buy decision for the system requirements review that narrows the field to at most three candidates. In the second, each remaining candidate is characterised in depth: its performance and qualification status are assessed and any modification and delta qualification identified, so that the best candidate is selected and confirmed qualifiable for the final make-or-buy decision at PDR. In the third, the item is procured and the qualification and acceptance activities of the OTS plan are carried out, ending when the item reaches the qualification status the project requires. The liability for introducing an OTS item always stays with the design authority that made the make-or-buy decision.

*[Source: ECSS-Q-ST-20-10C, clauses 4.1 and 5.1.]*

For a CubeSat team buying a radio, this means writing down what the vendor's datasheet and heritage claims actually demonstrate for EOSAT-1's environment and life, identifying the gaps (radiation data, thermal range, vibration levels, workmanship standard, part grades), and closing each gap by delta test, analysis, or an accepted risk entered in the CIL. The vendor's data that the project needs on delivery (certificate of conformity, test reports, logbook, user manual, list of known nonconformances) are named in the purchase order, because they will not arrive otherwise. Problem 15.4 asks for the end item data package of a bought transceiver.

### 15.5.1 Incoming inspection and acceptance of a catalogue board

A bought board is accepted by the project in a fixed sequence, written as a procedure and signed step by step in the unit's logbook. The sequence is ordered so that every check that can be made without power is made first, because the faults it finds (a wrong option, an extra termination, a rail on the wrong pin) are the ones that damage other boards at first mating. The board stays in its ESD packaging until the bench is ready (§13.5).

**Before power.**

1. *Identity.* Part number, serial number and revision against the purchase order; certificate of conformity present and for this serial number.
2. *Option sheet.* The option sheet as delivered against the option sheet as ordered, line by line. A difference is a nonconformance, whichever way it goes.
3. *Mechanical.* Mass on a calibrated balance against the datasheet; connector types, their heights and keying; hole pattern and board outline against the drawing; component height against the stack pitch.
4. *Visual.* Workmanship under magnification to the criteria of Chapter 13: solder joints, coating coverage, staking, damage in transport.
5. *Unpowered electrical measurements,* each recorded as a value:
   - resistance and capacitance from each mounting hole to the board's 0 V, which shows whether the holes are tied directly, through a resistor and capacitor, or left open, and sets the board's grounding class (§13.8);
   - resistance between the two lines of each CAN bus, which shows a fitted termination (about 120 Ω for one; a stack with two reads about 60 Ω and with three about 40 Ω);
   - resistance from each I²C line to its supply rail, which shows fitted pull-ups;
   - resistance from each supply pin of the stack connector to 0 V, to catch a short before power is applied;
   - continuity of any inhibit or kill-switch path the option sheet declares, in both switch states (§8.3.3).

**First power.** The board is powered alone, from a bench supply with its current limit set just above the datasheet's quiescent current, through an adapter or a test motherboard that connects only the pins the board's documents declare. It is never powered for the first time in the stack. Supply current is recorded at switch-on and after it settles, and each output rail is measured against its tolerance before anything is connected to it.

**Function.** The vendor's acceptance test report is repeated as far as the project's equipment allows: communication on each bus at the declared address, each telemetry channel read back, each switchable output exercised. The firmware version is read back and recorded. Results are compared with the vendor's report for this serial number, and a difference outside the vendor's stated tolerance is a nonconformance.

**Record and decision.** The measurements go into the logbook and the dossier (Appendix D.5), and the board receives an acceptance tag only when every step is closed. A board fails acceptance if its identity or options differ from the order, if any unpowered measurement contradicts its documents, if its supply current or rails are out of tolerance, or if a function of the acceptance report cannot be repeated. A failed board is segregated and goes to the nonconformance review board (§15.1); returning it to the vendor is a disposition like any other and is recorded.

The whole sequence takes a few hours per board. It is the mandatory inspection point "at board delivery" of the PA plan (Chapter 1), and it is the only point at which several stack-level hazards can be found on one board at a time.

*[Source: sequence is this book's, built on ECSS-Q-ST-20-10C clause 5 (acceptance of OTS items) and the workmanship criteria of Chapter 13; the stack hazards it screens for (hole ties, multiple terminations, pull-ups, pin conflicts) are those reported in the GenCube survey of vendor option sheets, December 2026; termination arithmetic 120/2 = 60 Ω and 120/3 = 40 Ω]*

---

## 15.6 Quality records and the end item data package

### 15.6.1 The logbook

ECSS-Q-ST-20C Rev.2 requires a logbook for each equipment, started with the first test after assembly; subsystem and system logbooks continue from the equipment logbooks so that together they form a full record; the logbook travels with the hardware and the receiving organisation keeps it up to date. It records, in chronological order, the data of integration and test of the configuration item, so that events can be traced at any time [ECSS-Q-ST-20C-R2]. For EOSAT-1 the logbook also records every powered hour of the spacecraft and its units, which is the input to the functional-test-time argument of Chapter 7.

### 15.6.2 The end item data package

The end item data package (EIDP) collects the data on manufacture, assembly, integration and test of a deliverable item, providing traceability and the record of events; it is built from the start of the activity and is the basis for formal acceptance. ECSS-Q-ST-20C Rev.2 Annex B lists its contents [ECSS-Q-ST-20C-R2]:

1. the delivery review board minutes;
2. the customer acceptance certificate, if not in the minutes;
3. cover page;
4. table of contents;
5. change record;
6. the certificate of conformity;
7. the NCR list and copies of major NCRs;
8. the as-built configuration list;
9. the summary and status of requests for deviation and waiver;
10. the logbook;
11. product definition documents for higher-level integration, test and operation, including the software used to operate the item and its user or operating manuals;
12. procedures for packing, handling, storage, transport, safety and cleanliness after delivery;
13. test reports, or at least their list and location;
14. the list of delivered ground support equipment with references to its EIDPs;
15. the list of EIDPs or logbooks of units from lower-tier suppliers;
16. the list of loose and not-installed items;
17. any other useful data, such as cleanliness certification;
18. mandatory inspection point reports.

*[Source: ECSS-Q-ST-20C Rev.2, clause 5.7.2 and Annex B.]*

Item 11 links the EIDP to operations: the user manual and the software that operates the unit are part of the delivered product. Items 7 and 9 link it to this chapter: every major NCR and every waiver travels with the hardware.

---

## 15.7 From test anomaly to operations anomaly: the link to O1

A nonconformance closed on the ground can open a constraint in orbit. A unit accepted "use as is" with a slightly low output, a heater whose thermostat band was changed, a rule that was gated to a mission phase: each changes what the operations team may do or must watch. The NRB's disposition and the waiver behind it are written for engineers; the operations team reads flight rules, limits and procedures. The link is made by a field on the NCR, "operational impact", which the NRB fills at disposition and which generates an action on the operations team to update the affected limit, procedure or flight rule before the operations readiness review. O1, *Spacecraft Mission Operations*, describes the anomaly report and review board that handle the in-orbit side, with the same structure of observation, classification, cause, disposition and lessons. A team that uses the same identifiers and the same fields on both sides can follow a problem from the flatsat to the orbit and back.

---

## 15.8 EOSAT-1: two NCRs from the flatsat and the CIL

EOSAT-1's configuration files record their own defect history in comments, which makes them a source of realistic nonconformances. The two below are written as they would have been raised during flatsat testing of the engineering model, in the Annex A fields, and closed with evidence that exists in the configuration. They are presented as examples of the method; the dates and people are illustrative.

### 15.8.1 NCR-EM-031: battery heater thermostat cannot fire

**Inputs.** `subsystems/tcs.yaml: heaters[battery]` (8.0 W, ON +5 °C / OFF +10 °C, with the comment recording that the earlier setting of ON +1 °C sat 9 °C below the coldest temperature the battery node could reach, so the thermostat could never fire and the heater indicator never changed); `manual/03_tcs.md` (ON +5 / OFF +10 °C, 8 W); `subsystems/fdir.yaml` (battery-temperature rules at > 42 °C and < 1 °C).

Table 15.1 gives the main fields of the NCR as the PA engineer would raise it.

**Table 15.1** — NCR-EM-031, main fields.

| Field | Entry |
|---|---|
| NC item | Battery heater thermostat configuration (`tcs.yaml`, heater `battery`) |
| Activity | Flatsat cold-case test of the thermal control software |
| Observation | Over the cold case the battery heater state never changed. The configured ON point (+1 °C) was 9 °C below the coldest battery temperature the model reached (+10 °C), so the thermostat could never switch on. The flight manual specifies ON +5 °C / OFF +10 °C. |
| Classification | Major: affects a protective function of a critical item (battery) and departs from the flight manual |
| Cause | Configuration value not reconciled with the manual when the battery thermal model changed; no check comparing configuration setpoints with the manual |
| Disposition | Rework (of the configuration): setpoints changed to ON +5 °C / OFF +10 °C |
| Corrective action | Content test comparing every heater setpoint with the manual value; FDIR cold rule reviewed so that it acts below the ON point |
| Verification | Re-run of the cold case: heater cycles in the band. FDIR cold rule at < 1 °C now sits 4.0 K below the ON point and returns the heater to thermostat control (`heater_auto_battery`) instead of forcing it on |
| Operational impact | O1 battery-temperature limits and the CTG card for a cold battery checked against the new band |
| Lesson | A setpoint that can never be reached is a dead protection. Test each protective threshold by driving the system across it. |

*[Source: `tcs.yaml` heater comments; `fdir.yaml` battery-temperature rules and comments; `analysis/ch15_ncr_cil.py`.]*

The verification line rests on a second correction recorded in `fdir.yaml`. The cold rule used to switch the heater on manually and never hand it back, so after a cold excursion the battery ran at +15 to +18 °C for the rest of the run. The rule now returns the heater to thermostat control, and the hot rule forces the heater off above 42 °C and returns it to the thermostat when the battery cools. That history belongs on the same NCR as a related finding, which is how NRBs keep related defects together.

### 15.8.2 NCR-EM-044: FDIR rule latches safe mode on the first tick

**Inputs.** `subsystems/fdir.yaml` rule `aocs.wheels_enabled < 2` (level 2, action `safe_mode_aocs`) and its comment; `mission.yaml: start_in_bootloader: true`; the phase list in `fdir.yaml` (0 pre-separation to 6 nominal).

Table 15.2 gives the main fields.

**Table 15.2** — NCR-EM-044, main fields.

| Field | Entry |
|---|---|
| NC item | FDIR rule table (`fdir.yaml`), rule on `aocs.wheels_enabled` |
| Activity | Flatsat end-to-end run from bootloader start |
| Observation | On the first tick on which AOCS ran, the rule fired, set the spacecraft mode to SAFE and demoted the AOCS mode; it re-triggered as soon as it cleared, so no procedure could recover the spacecraft. The bootloader powers up with all four wheels disabled, so `wheels_enabled` is legitimately 0 until the wheels are enabled by command during commissioning. |
| Classification | Major: blocks commissioning; affects a category-B software product (Chapter 14) |
| Cause | Rule written for the commissioned spacecraft and armed in every phase; no test from a bootloader start |
| Disposition | Rework (of the configuration): rule gated with `min_phase: 6` (armed only once nominal operations are declared) |
| Corrective action | Every rule reviewed for whether its trigger is the expected state of an uncommissioned spacecraft; only rules for which it is (this one and the attitude-error rule) are gated; hardware-protection rules stay armed in all phases |
| Verification | End-to-end run from bootloader start reaches NOMINAL; the rule fires when two wheels are disabled in phase 6 |
| Operational impact | O1 commissioning cards: the multi-wheel safe-mode protection is absent before phase 6 and the commissioning procedure watches wheel status manually |
| Lesson | A protection that cannot tell "not yet started" from "failed" will block start-up; phase gating belongs in the design from the start. |

*[Source: `fdir.yaml` rule comments and phase list; `mission.yaml`.]*

The corrective action is the important line. The quick fix would have gated the whole table to phase 6, which would have switched off battery and temperature protection for the entire early mission, when a mishandled spacecraft is most likely to flatten its battery. The `fdir.yaml` header records exactly that reasoning: almost every rule is hardware protection and stays ungated on purpose, and a phase gate belongs only on a rule whose trigger condition is the expected state of an uncommissioned spacecraft. The operational-impact line is a use of §15.7: the disposition removes a protection for part of the mission, and the operations team has to know.

### 15.8.3 The critical-item list and its burn-down

**Inputs.** The Chapter 5 FMECA (`analysis/ch05_fmeca.py`), which flags 17 critical items, of which 6 are single-point failures and 3 have catastrophic severity; Chapter 13's harness finding; the design life (3.0 years, `eps.yaml`); O1's orbit and power numbers (15.24 orbits per day; minimum state of charge 85.3 % in the nominal profile at the longest eclipse, end of life).

**Method.** Each critical item is assigned a close-out route (design change, verification test, or retention rationale with analysis) and the review at which it is planned to close, following the lifecycle of ECSS-Q-ST-10-04C: nothing closes at PDR, design changes close at CDR, items closed by protoflight test close at the qualification review, and retained items close at AR with their retention rationale. Three candidates from outside the FMECA are added: the payload-line overcurrent trip that does not meet the harness derating rule (Chapter 13, an item not meeting derating requirements), and two limited-life items, the battery and the reaction wheels.

The battery's limited-life demand is a number the CIL entry needs. At 15.24 orbits a day, the battery sees one charge–discharge cycle per orbit, so over 3.0 years

$$N_{\mathrm{cycles}} = 15.24 \times 365.25 \times 3.0 = 16\,699$$

cycles, at a depth of discharge of about $100 - 85.3 = 14.7$ % in the nominal profile at end of life. The close-out evidence is the battery supplier's cycle-life data at that depth and temperature, or a cycle test; the CIL entry records which. The reaction wheels' demand is 26 298 operating hours. Both items are retained in the design and closed at AR by limited-life analysis.

**Result.** The CIL holds 20 items. Table 15.3 lists them and Figure 15.2 shows the planned burn-down: 20 open at PDR, 18 at CDR, 7 at QR and 0 at AR.

**Table 15.3** — EOSAT-1 critical-item list: identifier, item, reason for criticality, close-out route and the review at which the item is planned to close.

| ID | Item | Criticality basis | Close-out route | Closes |
|---|---|---|---|---|
| EPS-01 | Battery: one cell shorted | CN ≥ 6 | Cell screening and pack acceptance test | QR |
| EPS-02 | Battery: cell open circuit | SPF | Cell screening and pack acceptance test; retention rationale | QR |
| EPS-03 | Battery: capacity fade | CN ≥ 6 | Limited-life analysis with supplier data; operations margin | AR |
| EPS-04 | Battery: thermal runaway | Catastrophic | Safety verification (Chapter 8) | QR |
| TCS-01 | Battery heater stuck on | CN ≥ 6 | FDIR heater-off test, flatsat and TVAC | QR |
| TCS-02 | Battery heater open | CN ≥ 6 | Continuity and TVAC cold case | QR |
| EPS-05 | EPS control/MPPT: no output | SPF | Retention rationale (heritage) | AR |
| EPS-07 | Non-switchable lines: short | Catastrophic | Design change: fault protection | CDR |
| EPS-08 | Solar wing fails to deploy | CN ≥ 6 | Deployment tests on the PFM | QR |
| TTC-04 | S-band patch release fails | SPF | Deployment tests; retention rationale | QR |
| AOCS-01 | Magnetometer: no output | SPF | Retention rationale, or second unit (Chapter 16) | AR |
| AOCS-02 | Magnetometer boom fails to deploy | CN ≥ 6 | Deployment tests on the PFM | QR |
| AOCS-04 | Gyro unit: rate lost or biased | SPF | Retention rationale | AR |
| PLD-01 | Imager chain: no valid data | SPF | Retention rationale | AR |
| PLD-02 | FPA cooler fails on | CN ≥ 6 | FDIR payload-off test; TVAC | QR |
| PROP-01 | Latch valves: external leak | CN ≥ 6 | Leak test (with S5) | QR |
| PROP-02 | Propellant tank rupture | Catastrophic | Proof test; fracture control (with S1, S5) | QR |
| HAR-01 | PDM harness: payload trip above wire rating | Derating not met | Design change; verified on the EM | CDR |
| LL-01 | Battery: 16 699 cycles | Limited life | Limited-life analysis | AR |
| LL-02 | Reaction wheels: 26 298 h | Limited life | Limited-life analysis; 3-of-4 retention | AR |

*[Source: critical items and bases from `analysis/ch05_fmeca.py`; routes and reviews are this chapter's plan; `analysis/ch15_ncr_cil.py`.]*

![Figure 15.2](figures/out/fig_d4_15_2_cil_burndown.png)

**Figure 15.2** — Planned burn-down of EOSAT-1's critical-item list from PDR to AR, by close-out route.

*[Source: `analysis/ch15_ncr_cil.py`.]*

**Checks.** The CIL script imports the Chapter 5 worksheet, so the list cannot drift from the FMECA, and it fails if any FMECA critical item lacks a close-out route. The cycle count is checked by a second route: 3.0 years is 1 095.75 days, and at a period of 94.49 min (O1's number log) that is $1\,095.75 \times 1\,440 / 94.49 = 16\,699$ orbits. The burn-down counts sum correctly: 2 items close at CDR, 11 at QR and 7 at AR, which accounts for all 20. The shape of the curve matches what ECSS-Q-ST-10-04C expects for a protoflight programme on a small spacecraft: few design changes after PDR, most items closed by test evidence on the one flight model, and the single-string items closed by an accepted retention rationale at the end.

One choice changes the curve. If the project adopted a second magnetometer at CDR (Chapter 16 compares that option with more functional test hours), AOCS-01 would close by design change at CDR and the counts would become 20, 17, 6 and 0 (Problem 15.8).

---

## Summary

Nonconformance control turns found defects into decisions and records. Under ECSS-Q-ST-10-09C Rev.1 the item is marked, segregated and made safe, the NCR is written so that an outsider can understand it, the internal NRB investigates cause and consequence and classifies the nonconformance by the severity of its consequences (major when in doubt), and majors go to the customer within five working days. The five dispositions dispose of the item; corrective and preventive actions dispose of the cause, and an NCR closes only when both are done and verified. The critical-item list runs from a preliminary list at PDR to close-out at AR, with retained items closed by a documented rationale. Alerts carry non-random failures to other users. The NASA Inspector General found that only 16 of 28 surveyed project managers used NASA's lessons database, which argues for capturing lessons at NCR closure and reading them as a review entry criterion. Bought units are controlled through ECSS-Q-ST-20-10C, and every flight item travels with an end item data package. On EOSAT-1, two configuration defects recorded in its own files become worked NCRs, and the 20-item critical-item list (17 from the FMECA, plus a harness item and two limited-life items) is planned to burn down from 20 at PDR to 0 at AR. A catalogue board is accepted through a written incoming inspection: identity and options against the order, unpowered measurements of hole ties, terminations and pull-ups, first power alone on a current-limited supply, and the vendor's acceptance test repeated, with the results in the logbook and the dossier.

---

## Problems

**15.1** During protoflight random vibration, a post-test inspection finds a cracked solder joint on a connector of the EPS board. Write the NCR in the five groups of Annex A fields, including classification, a proposed disposition and corrective action.

**15.2** Choose and justify a disposition for each: (a) a bought S-band radio delivered with a certificate of conformity that lists the wrong firmware version; (b) a structure panel with one tapped hole 0.2 mm off position that still accepts its fastener and bracket; (c) a harness crimp found after insertion with strands outside the barrel.

**15.3** Design a lessons-learned practice for a six-person student team that avoids the problems the NASA Inspector General found. Then compute the Wilson 95 % interval for the 12 of 28 project managers who contributed lessons, and say what it means for how the finding should be reported.

**15.4** List the end item data package contents for a bought S-band transceiver delivered to EOSAT-1, marking which items you would name in the purchase order.

**15.5** A thermal-vacuum test shows the OBC temperature 3 °C above its prediction, within its limits. When does this become an NCR? Give two conditions under which it would and two under which it would not.

**15.6** NCR-EM-044 gated a protection to phase 6. Trace that disposition to the operations constraint it creates and write the line that belongs in the commissioning procedure.

**15.7** EOSAT-1's mission is extended to five years. How many battery cycles does the CIL entry LL-01 now demand, and what new close-out evidence would you ask for?

**15.8** If the project adopts a second magnetometer at CDR, how many critical items are open at PDR, CDR, QR and AR?

### Answers

**15.1** Open answer. Classification: major (affects a qualification or acceptance test and the reliability of a critical item's supply). Disposition: rework, with re-inspection and a repeat of the relevant vibration exposure agreed by the NRB. Corrective action: investigate cause (joint geometry, staking of the connector, process); if the connector was unstaked, change the drawing to stake it and inspect all similar connectors.

**15.2** (a) Return to supplier for a corrected certificate, or use as is after the firmware version is verified on the unit; the record must match the hardware. (b) Use as is, justified by fit and strength analysis; minor. (c) Rework (remove and re-crimp with a new contact); the corrective action addresses why the inspection point before insertion was missed.

**15.3** Open answer for the practice (see §15.4.2). Interval 0.27 to 0.61: the finding is that fewer than two-thirds contributed, and the point value 0.43 should be reported with its interval and sample size.

**15.4** The 18 items of §15.6.2 adapted to a bought unit; name in the purchase order at least the certificate of conformity, NCR list and major NCRs, waivers, as-built list, logbook, test reports, user manual and operating software, and handling procedures.

**15.5** Open answer. It becomes an NCR if the prediction is a requirement (a correlation criterion in the test specification), or if the cause is a departure from the design (a missing thermal filler). It does not if the test specification treats the prediction as a target and the result is within the correlation tolerance, or if the difference is explained by a documented test condition.

**15.6** The protection against multiple wheel failures is absent before phase 6. Line for the commissioning procedure: "Until NOMINAL is declared, monitor `aocs.wheels_enabled` each pass; if fewer than two wheels are enabled unexpectedly, command COARSE_SUN and stop commissioning."

**15.7** 27 832 cycles. Ask for supplier cycle-life data or a cycle test at the depth of discharge and temperature of the extended mission, and re-run the capacity-fade analysis of EPS-03.

**15.8** 20, 17, 6 and 0.

---

## References

- [ECSS-Q-ST-10-04C] ECSS, *Space product assurance — Critical-item control*, ECSS-Q-ST-10-04C, 31 July 2008.
- [ECSS-Q-ST-10-09C-R1] ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018.
- [ECSS-Q-ST-10C-R1] ECSS, *Space product assurance — Product assurance management*, ECSS-Q-ST-10C Rev.1, 15 March 2016.
- [ECSS-Q-ST-20C-R2] ECSS, *Space product assurance — Quality assurance*, ECSS-Q-ST-20C Rev.2, 1 February 2018.
- [ECSS-Q-ST-20-10C] ECSS, *Space product assurance — Off-the-shelf items utilization in space systems*, ECSS-Q-ST-20-10C, 8 October 2010.
- [ESA-NCTS] ESA, "About the Nonconformance Tracking System (NCTS)", ESA Space Engineering and Technology web page.
- [NASA-OIG-IG-12-012] NASA Office of Inspector General, *Review of NASA's Lessons Learned Information System*, IG-12-012, 6 March 2012.

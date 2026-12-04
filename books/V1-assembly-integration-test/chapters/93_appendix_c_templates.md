# Appendix C — Templates for Test Documents

This appendix gives working templates for the five documents an AIT team writes most often: the test specification, the test procedure (which becomes the as-run record), the test report, the nonconformance report and the test readiness review checklist. The headings follow the content that the ECSS document requirements definitions (DRDs) ask for: the test specification (TSPE) and test procedure (TPRO) DRDs of ECSS-E-ST-10-03C Rev.1, Annexes B and C, and the test report DRD of ECSS-E-ST-10-02C Rev.1, Annex C [ECSS-E-ST-10-03; ECSS-E-ST-10-02]. The wording is this book's, adapted for a small team, and each template carries an EOSAT-1 example line so that the expected level of detail is clear. For a simple test ECSS allows the specification and the procedure to be merged; on a CubeSat project that is often the right choice, provided every heading of both is still answered.

The procedures of EOSAT-1 are data files run by the procedure runner of the MCS (Chapter 7). The procedure template below is written for that case: each step is a row that the runner can execute or the operator can sign, and the as-run record is the runner's log plus the signed sheet.

## C.1 Test specification

*Purpose.* States what is to be tested and why, and is the document against which a facility is booked and a TRR is held. It emphasises requirements; the step-by-step instructions belong in the procedure.

| § | Heading | What to write | EOSAT-1 example (system TVAC) |
|---|---|---|---|
| 1 | Introduction | Purpose, objective, reason for the document; open issues, assumptions, constraints | Protoflight thermal-vacuum and thermal balance test of the EOSAT-1 PFM; predicted ranges from the simulator network pending S2 |
| 2 | Applicable and reference documents | Standards, plans, ICDs, drawings | GSFC-STD-7000B Table 2.6-1; ECSS-E-ST-10-03; AIT plan issue 2; V1-X06, V1-X07 |
| 3 | Definitions and abbreviations | Glossary used | Appendix E |
| 4 | Requirements to be verified | List extracted from the VCD, with where in the test each is covered | R11, R23, R25, R26, R31 (Appendix B) |
| 5 | Test approach and requirements | Approach, prerequisites to start | GEVS protoflight temperatures capped at the allowable ranges (OBC −25.0 … +48.0 °C), cycle count per V1-DR-14, ≤ 1 °C/min, dwell from the GEVS 2 °C criterion; post-vibration CPT passed |
| 6 | Test description | Item configuration, set-up, GSE, tools, conditions, constraints | PFM flight configuration, wings stowed, two-zone chamber, battery charging inhibited at the cold plateau; AIT limit set loaded |
| 7 | Test facility | Facility requirements, instrumentation and measurement uncertainties, data acquisition | Chamber ≤ 1 × 10⁻⁵ hPa, LN₂ shroud, controlled baseplate (V1-X14); thermocouple uncertainty from the measurement point plan |
| 8 | Test sequence | Activity flow and its constraints | Pump-down, thermal balance (cold then hot case), cycles with a CPT on the first cycle and reduced functional tests on the others, return to ambient (Chapter 10 §10.6) |
| 9 | Pass/fail criteria | Criteria in relation to inputs and outputs | Every CPT and RFT step within the AIT limit set; no unexplained reset; FPA held at its set point |
| 10 | Test documentation | Procedures, report, PA and QA records required | TVAC procedure, CPT/RFT procedures, test report, facility report, inspection report |
| 11 | Test organisation | Responsibilities, participants, schedule outline | Test conductor, quality, facility operator per shift; 144 h chamber time for four cycles |

## C.2 Test procedure and as-run record

*Purpose.* Gives the step-by-step instructions for one test with its facility and set-up, in agreement with the specification. Filled in during execution, it becomes the as-run procedure, which is part of the test report.

**Header block.** Procedure identifier and version; title; test specification it implements (with the mapping of each specification requirement to the steps that cover it); item under test with its configuration list, serial numbers and software versions; test set-up and facility configuration; GSE and tools with calibration due dates; participants and roles; safety and hazards; contingency and emergency actions; abort criteria.

**Step table.**

| Step | Action (TC, set-point or manual action) | Expected result and tolerance | Measured value | Pass / fail | Time (UTC) | Signature | Notes, redlines |
|---|---|---|---|---|---|---|---|
| 3.1 | HOLD: confirm cold plateau reached: OBC at −25.0 °C target, 98 % of sensors within 2 °C of their plateau values (GEVS system criterion) | Facility and spacecraft data within band | −24.6 °C; criterion met | P | 14:02 | TC / QA | – |
| 3.2 | TC[3,27] HK_REQUEST(sid=1) | `eps.bus_voltage` 0x0105 in [28.4, 34.6] V within 10 s | 30.1 V | P | 14:03 | runner | – |
| 3.3 | TC[17,1] connection test | TM[17,2] within 5 s | received 1.2 s | P | 14:03 | runner | – |

**Rules for completing it.** Every step has a recorded result and a signature or a runner log entry. Every hold point is signed by the person named for it before the next step. A redline (a correction that does not change the test's purpose) is marked on the sheet, signed by the test conductor and the quality representative, and fed back into the master file with a new version afterwards. A procedure variation (a change of level, duration or order) needs the approver of the procedure. Any anomaly stops the procedure at the step where it occurred (Chapter 14 §14.1.1), and the anomaly report number is written in the notes column. The as-run record names the procedure version that was run; a run cannot be closed against a later version.

**Closing block.** Configuration at the end of the test (what was changed, what is left connected); open anomalies and NCRs raised; signatures of the test conductor, quality representative and facility representative.

## C.3 Test report

*Purpose.* Describes the test execution, the assessment of the results and the conclusions against the test requirements, with emphasis on closing the verification requirements, including deviations.

| § | Heading | What to write |
|---|---|---|
| 1 | Introduction | Purpose, objective, reason; open issues, assumptions, constraints |
| 2 | Applicable and reference documents | Including the test specification and test procedure that were applied |
| 3 | Definitions and abbreviations | – |
| 4 | Test results | Results with supporting data: dates, as-run procedure, facility results; analysis of the data; a synthesis of the results |
| 5 | Anomalies | Deviations from the procedure; nonconformances, including failures; problems |
| 6 | Conclusions | Results against each requirement verified, correlated with the VCD; traceability to the documents used; conformance or deviation with references, signature and date; the verification close-out judgement; open issues; cross-references to separate test analyses |

**For a report generated from the MCS archive** (Chapter 7), the results section draws its packet counts, event log and trend plots from `tm_report.py` and the per-step results from the procedure runner's log. The engineering assessment in §4 and the close-out judgement in §6 are written by a person: for each parameter that passed within 10 % of a limit, the report says why the margin is acceptable; for each trend over the test, whether it means anything.

## C.4 Nonconformance report

*Purpose.* Records a nonconformance, its investigation, classification, disposition, retest, corrective action and closure, under ECSS-Q-ST-10-09 (the NCR format of its Annex A applies on ECSS projects) [ECSS-Q-ST-10-09].

| Field | Content | EOSAT-1 example (Chapter 14) |
|---|---|---|
| NCR number, date, originator | Unique number; who raised it | NCR-017, cycle 2 of system TVAC |
| Item | Part number, serial, configuration, location | OBC, s/n 002, installed |
| Test and step | Procedure, version, step; anomaly report reference | TVAC-01 v3.1, step 5.4; AR-031 |
| Description | What was required, what was found, conditions | Watchdog reset at cold plateau, OBC −25.0 °C, CPU load < 40 % |
| Immediate action | What was done to make safe and preserve evidence | Plateau held; OBC rebooted per CTG-010; no power cycle |
| Investigation | Fault tree, tests, inspections, root cause, evidence | Cracked solder fillet on crystal oscillator; dropout reproduced on bench at −20 °C |
| Classification | Major or minor, with reason | Major (function) |
| Board | Internal NRB or customer NRB; members | Customer NRB |
| Disposition | Use as is / repair / rework / return to supplier / scrap; with justification | Repair to approved procedure |
| Retest | Tests required to show the disposition works and the rework did no harm | 9 unit TVAC cycles, single-axis workmanship random 6.8 grms 1 min, CPT, 3 system TVAC cycles (option C) |
| Corrective action | Change that prevents recurrence; owner; date | Supplier inspection criterion for the oscillator package |
| Waiver | If a requirement is not met: requirement, departure, authority | None |
| Effect on VCD and as-built | Requirements whose status changes; configuration change | R23 reopened until retest; OBC rework recorded |
| Closure | Records that close it; signatures; date | Inspection, vibration, unit TVAC and system TVAC reports |

## C.5 Test readiness review checklist

*Purpose.* Decides whether a test may start. The topics are those of ECSS-E-ST-10-03 §4.3.2.2b; each line is answered with a record and a status, and every open point has an action with an owner and a closure date before the test starts. Chapter 14 Table 14.2 is the completed EOSAT-1 example.

| # | Topic | Record | Status | Action, owner, date |
|---|---|---|---|---|
| 1 | Documentation: AIT plan, test specification, predictions, procedures (with contingency and emergency), measurement point plan, facility readiness report, schedule, data packages of lower-level items | | | |
| 2 | Item under test configuration | | | |
| 3 | Test configuration and set-up | | | |
| 4 | Inspection status (key and mandatory inspection points) | | | |
| 5 | Facility, environment, instrumentation, calibration, maintenance | | | |
| 6 | Cleanliness, hazards and safety | | | |
| 7 | GSE and infrastructure | | | |
| 8 | Nonconformances affecting the item, its GSE or the facility | | | |
| 9 | Waivers and deviations | | | |
| 10 | Personnel qualification and availability | | | |
| 11 | Results of a test rehearsal, when relevant | | | |
| 12 | Completeness of pass/fail criteria | | | |
| 13 | Assignment of responsibilities | | | |
| 14 | Test schedule | | | |
| | **Decision:** proceed / do not proceed; chair (product assurance); date | | | |

The participants are the product assurance manager of the authority responsible for the test as chair, product assurance, project engineering and AIT from each party involved, specialists as needed, the facility representative and, for tests involving the launcher interface, the launch authority [ECSS-E-ST-10-03 §4.3.2.2c].

## C.6 As-run log for a campaign

A campaign log, kept by the test conductor on shift, ties the procedures, the archive and the people together. One line per event: date and time (UTC), shift, event (procedure started, step reached, hold released, anomaly, configuration change, handover), procedure and version, archive marker, person. At each shift handover the outgoing conductor writes the state of the spacecraft, the facility and any open anomaly, and the incoming conductor signs it. The log is archived with the test report.

---

## References

1. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022, §4.3.2 and Annexes B and C. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
2. ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018, Annex C. [https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/](https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/)
3. ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018. [https://ecss.nl/standard/24183](https://ecss.nl/standard/24183)

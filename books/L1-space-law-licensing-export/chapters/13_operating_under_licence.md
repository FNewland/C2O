# Chapter 13 — Operating Under Licence and Closing Out

> **Recommended background.** Chapter 5 (the ISED licence and its N2 conditions), Chapter 7 (the RSSSA licence), Chapter 12 (the debris conditions). From O1, *Spacecraft Mission Operations*: Chapter 12 (phases and reviews), Chapter 17 (anomaly handling) and Chapter 19 (end of life, Table 19.2 and cards EOL-001 to EOL-003).

A licence is granted on one day and its conditions apply on every day that follows. The application work of Chapters 5 to 12 ends with a document from ISED and another from Global Affairs Canada; the obligations in those documents then pass to the people who fly the spacecraft, most of whom did not write the application. If an obligation is not turned into something the operations team does as a matter of routine (a flight rule that constrains a command, a step on a card, a date on the calendar, a record in the archive), it is forgotten, and a forgotten licence condition is found by the regulator, usually after an incident. This chapter makes that conversion for EOSAT-1. It reads the conditions of the ISED space station licence (the N2 conditions) and of the Remote Sensing Space Systems Regulations as an operations team would, builds the licence-driven operations calendar from launch to re-entry, shows how changes and interference complaints are handled under licence, and extends O1's close-out checklist with the remote-sensing obligations that outlive the mission. All regulatory statements are as of 1 December 2026 and are an engineer's reading and do not amount to legal advice.

## Learning outcomes

By the end of this chapter you will be able to:

1. Turn licence conditions into operations procedures, flight rules and reporting tasks, each with an owner and a record.
2. Handle licence events in operations: anomalies that trigger reports, changes that need an amendment, and interference complaints.
3. Plan end-of-life notifications and the long tail after the last emission: final reports, the registry update, the removal notice and the retention of records and raw data.

---

## 13.1 From licence to flight rules

### 13.1.1 Four kinds of operations artefact

Every condition of licence an operator holds becomes one or more of four artefacts.

- **A flight rule** constrains what may be commanded and when. It is written in the flight rules document, checked by the command system where possible, and cited on the cards that could break it. Example: the minimum iodine residue, 19 g (`prop_min_g` in prop.yaml), below which the thruster may not be started.
- **A procedure step** makes the operations team do something at a defined point: a GO/NO-GO, a verification, a notice. Example: EOL-003 Step 4, the final debris-mitigation report.
- **A calendar task** is a dated obligation that does not depend on the spacecraft's state: an annual report, a fee, a review of the disposal plan.
- **A record** is what proves later that the condition was met: a log of transmissions, an archive of commands, the registration confirmation from an SSA service.

The conversion is a requirements exercise of the kind Chapter 1 §1.4 introduced, run at the operations level. Each condition gets a "shall" statement for the operator, a verification method (inspection of the record, or demonstration in a drill), an owner by position, and the artefact that carries it.

### 13.1.2 The conditions EOSAT-1 holds

Table 13.1 lists the conditions of EOSAT-1's two Canadian licences that act during operations, with the artefact each becomes. The ISED conditions are the N2 standard conditions as modified on 24 April 2026; the RSSSA conditions are those of the Regulations (SOR/2007-66), current to 12 November 2026. Conditions that act only before launch (milestones, the pre-operational switch) appear in Chapter 5.

**Table 13.1** — Licence conditions that act during EOSAT-1 operations, and the operations artefact that carries each.

| Condition | Source | What the operator must do (paraphrase) | Artefact | Owner |
|---|---|---|---|---|
| Comply with the RR and Canadian spectrum rules | N2 s. 3 | Transmit only within the licensed parameters | Flight rules FR-1, FR-2 | TT&C |
| Canadian direction and control | N2 s. 4 | Keep direction and control; NGSO primary control facility in Canada; TT&C originates there; staff in Canada can command | Flight rule FR-3; ground-segment configuration | Flight director |
| Technical changes | N2 s. 8 | ISED approval before changing technical parameters; new bands need a new licence | Change procedure (§13.3) | Compliance engineer |
| Coordination and ITU charges | N2 s. 10 | Pay ITU cost recovery; take part in coordination; follow mitigation ISED imposes | Calendar; interference procedure (§13.4) | Mission manager |
| Debris mitigation | N2 s. 15 | Follow the disposal plan; notify ISED of removal | Flight rule FR-5; NOM-014; EOL-003 Step 7 | Flight dynamics |
| SSA | N2 s. 16 | Register; keep ephemerides and contacts current; respond to alerts; 24/7 contact | SSA card (Chapter 12, Problem 3); roster | Flight dynamics |
| Earth stations | N2 s. 18 | Canadian earth stations licensed before operating | Station licences and site approvals under CPC-2-6-01 (Iqaluit, Inuvik; Chapter 5 §5.3.4) | Ground segment |
| Event reports | N2 s. 19, 19.1 | Report contact and control changes immediately; report service risks, loss of control, safety dangers or security breaches as soon as feasible, then in writing within 21 days | Anomaly procedure (§13.2.3) | Flight director |
| Annual report | N2 s. 19.2 | By 31 March: after launch, confirm compliance; NGSO list next year's replacement or de-orbit plans | Calendar | Mission manager |
| Decommissioning | N2 s. 19.3 | Six months' notice before decommissioning or de-orbit; final debris report within 60 days | Calendar; EOL-003 | Flight director |
| Fees | N2 s. 20 | Annual fee in advance by 31 March | Calendar | Mission manager |
| Contact person with clearance | RSSSR s. 12(a) | Keep a Government of Canada contact with the required security clearance | Roster | Mission manager |
| Changes of control, names, contacts | RSSSR s. 12(b), (c) | Report without delay | Calendar check; change procedure | Mission manager |
| Disposal plan review | RSSSR s. 12(d) | Review regularly; apply to amend if it must change | Annual review (calendar) | Flight dynamics |
| Command and data protection plans | RSSSR s. 12(e) | Review regularly; notify proposed changes | Annual review; change procedure | Ground segment |
| Discontinuation | RSSSR s. 12(f) | Notify without delay a decision to stop operating | EOL decision step | Mission manager |
| Notifications and reports | RSSSR s. 15 | Notify as soon as feasible: danger, loss or risk of loss of control, cryptography malfunction, unauthorised raw-data release, product condition breach, security breach; written report within 21 days | Anomaly procedure (§13.2.3) | Flight director |
| Records | RSSSR s. 16 | Keep commands, raw data received, archive and catalogue entries and product records for one year | Archive design; FR-6 | Ground segment |
| Raw data | RSSSR s. 17 | Keep raw data retrievable for at least 15 months; notify before disposal, not earlier than month 12; wait three months | Archive design; FR-6 | Ground segment |
| Status reports | RSSSR ss. 22, 23 | Launch report ≥ 45 days before launch; operational report within 21 days; inoperable report within 21 days | Calendar; anomaly procedure | Flight director |

*[Source: ISED-N2 (modified 24 April 2026), ss. 3, 4, 8, 10, 15, 16, 18, 19, 20; CA-RSSSR (current to 2026-11-12), ss. 12, 15, 16, 17, 22, 23]*

### 13.1.3 Flight rules for EOSAT-1

Six flight rules carry the conditions that constrain commanding. Each is written in "shall" form with its source and its check.

**FR-1 (Article 21 power cap).** *The S-band downlink shall not radiate more than 6.6 mW (SAFE rung), 60.4 mW (LOW) or 120.5 mW (HIGH) at the power-amplifier output into the 3 dBi antenna.* Source: RR No. 21.16 and Table 21-4, through N2 s. 3; values from EOSAT1_EXTENSIONS E-5 and NUMBERS.md H3. Check: command-system interlock on the PA-level command against the rung in use.

The rule cannot be obeyed with EOSAT-1's hardware as configured. The lowest PA level is 1 W, and at 1 W the downlink still exceeds Table 21-4 by 21.8 dB on the SAFE rung, 12.2 dB on LOW and 9.2 dB on HIGH (analysis/ch13_ops_calendar.py). No choice of PA level or rung is compliant, so the operations team cannot work around the problem Chapter 4 found; it needs the design change of E-5 (an attenuator step, a lower-power mode or a spread low-rate waveform). FR-1 is written now so that the command interlock and the card changes are ready when the design change is made, and the register carries the item as a finding (Appendix B, R05).

**FR-2 (transmitter control).** *No transmitter shall be enabled except by a positive ground command; a power reset or a mode change shall not enable a transmitter.* Source: IARU-CTRL; RR No. 22.1. Check: FlatSat test of every reset path; the beacon's automatic behaviour in bootloader mode is reviewed against this rule (Chapter 6).

**FR-3 (command origination).** *Telecommands shall originate only from the mission control centre in Ottawa; foreign stations shall relay them and shall hold no command authority of their own.* Source: N2 s. 4 for NGSO systems. Check: ground-segment configuration review; command logs show the originating console. The rule makes EOSAT-1's use of Svalbard, Troll and O'Higgins compatible with the condition, and it forbids a practice some university teams fall into, letting a partner station send "just a ping" when Ottawa is closed.

**FR-4 (raw-data release).** *Raw data shall be released only to the recipients listed in the data protection plan; any other release shall be reported under RSSSR s. 15(1)(d).* Source: RSSSA data protection plan (Chapter 7); RSSSR s. 15. Check: product-distribution log.

**FR-5 (disposal reserve).** *From mid-mission, the remaining velocity change `prop.dv_remaining` shall not fall below 38 m/s except during the disposal campaign.* Source: N2 s. 15 and SMSE-009-26 D10 through the disposal plan; prop.yaml reserve policy. Check: limit on the telemetry parameter; manoeuvre-planning card refuses a plan that breaks it.

**FR-6 (retention).** *Command logs, raw data received, archive entries and product records shall be retained for one year, and raw data for at least 15 months from catalogue entry or receipt; no raw data shall be deleted without the notice of RSSSR s. 17(2).* Source: RSSSR ss. 16, 17. Check: archive configuration audit.

*[Source: NUMBERS.md H3; EOSAT1_EXTENSIONS E-5; analysis/ch13_ops_calendar.py (PA LOW excesses); IARU-CTRL; ISED-N2 s. 4; CA-RSSSR ss. 15–17; prop.yaml]*

---

## 13.2 The reporting calendar

### 13.2.1 Scheduled obligations

Most licence obligations fall on dates that can be computed from three anchors: the launch, the end of operational life and the decommissioning. The ISED conditions add a fixed annual date, 31 March, for the annual report and the fee [ISED-N2 ss. 19.2, 20]. The remote-sensing regulations count from the launch and from the satellite becoming operational [CA-RSSSR ss. 22, 23]. Once the anchors are fixed, the calendar is arithmetic, and it belongs in a script so that a slip of the launch moves every date at once.

**Worked example 13.1 — The licence-driven operations calendar.**

*Inputs.* T-0 = 2026-08-20 (orbit.yaml). The rules of Table 13.1 with their day counts. O1's cards NOM-014 and EOL-001 to EOL-003 and its Table 19.2. Assumptions, each stated in the script header: (A1) commissioning ends and the system is "operational" for RSSSR s. 23(1) at T-0 + 28 days, the upper end of O1's two-to-four weeks, which also matches D2's commissioning results review on 2026-09-17; (A2) the end of operational life is planned at T-0 + 2 years, the active phase of prop.yaml's velocity-change budget and of D2's review schedule (D2 extension X-07); (A3) the end-of-life planning decision is taken six months before that, so the ISED notice and the RSSSA notice go on the same day; (A4) the disposal burns, passivation and the last emission take 14 days; (A5) the residual lifetimes of Chapter 12 count from decommissioning.

*Method.* Date arithmetic on the anchors in `analysis/ch13_ops_calendar.py`; months by calendar month, years by calendar year, residual lifetimes converted at 365.25 days per year.

*Result.* Table 13.2 and Figure 13.1. The events are numbered as in the figure.

**Table 13.2** — EOSAT-1's licence-driven operations calendar (numbers match Figure 13.1).

| No. | Date | Obligation or event | Rule |
|---|---|---|---|
| 1 | 2026-06-21 | ISED licence switched from pre-operational to operational | N2 s. 9: ≥ 60 days before launch |
| 2 | 2026-07-06 | RSSSA proposed-launch report (window, site, azimuth, vehicle, debris areas) | RSSSR s. 22: ≥ 45 days before launch |
| 3 | 2026-08-20 | Launch and bringing into use (T-0) | orbit.yaml |
| 4 | 2026-09-17 | Commissioning complete; system operational | Assumption A1 |
| 5 | 2026-10-08 | RSSSA operational report (launch date and site, nodal period, inclination, apogee, perigee, performance differences) | RSSSR s. 23(1): within 21 days |
| 6 | 2027-03-31 | ISED annual report and licence fee | N2 ss. 19.2, 20 |
| 7 | 2028-02-20 | End-of-life planning decision | Assumption A3 |
| 8 | 2028-02-20 | ISED notice of decommissioning or de-orbit | N2 s. 19.3: ≥ 6 months before |
| 9 | 2028-02-20 | RSSSA notice of the decision to discontinue | RSSSR s. 12(f): without delay |
| 10 | 2028-03-31 | ISED annual report (with next year's de-orbit plan) and fee | N2 ss. 19.2, 20 |
| 11 | 2028-08-20 | End of operational life; five-year clock starts | SMSE-009-26 D10; N2 s. 15 |
| 12 | 2028-08-21 | End-of-life review (D2 schedule) | D2 X-07 |
| 13 | 2028-09-03 | Decommissioning: last emission (EOL-002) | RR No. 22.1; assumption A4 |
| 14 | 2028-10-16 | Mission close-out review (D2 schedule) | D2 X-07 |
| 15 | 2028-11-02 | ISED final debris-mitigation report | N2 s. 19.3: within 60 days |
| 16 | 2029-03-31 | ISED annual report and fee, if the licence is still held | N2 ss. 19.2, 20 |
| 17 | 2029-08-20 | Earliest RSSSA notice of disposal of the last raw data | RSSSR s. 17(3): not before month 12 |
| 18 | 2029-09-03 | Command records of the last pass may be discarded | RSSSR s. 16(1): one year |
| 19 | 2029-11-20 | Earliest disposal of the last raw data | RSSSR s. 17(1), (4): 15 months |
| 20 | 2030-02-18 | Predicted re-entry, mean solar activity (1.46 yr) | Chapter 12 |
| 21 | 2032-11-04 | Predicted re-entry, solar minimum (4.17 yr) | Chapter 12 |
| 22 | 2032-11-04 | Removal notice to ISED; date to the registry for the UN register | N2 s. 15; Registration Convention Art. IV(3) |
| 23 | 2033-08-20 | Five-year limit: re-entry no later than | SMSE-009-26 D10 |

*[Source: analysis/ch13_ops_calendar.py; ISED-N2; CA-RSSSR; ISED-SMSE-009-26; UN-REG; D2 EOSAT1_EXTENSIONS X-07]*

![Figure 13.1](figures/out/fig_L1_13_1_ops_calendar.png)

**Figure 13.1** — Licence obligations over EOSAT-1's mission, by authority. Numbers refer to Table 13.2; the shaded band is the five-year disposal window of SMSE-009-26 D10, from the end of operational life.

*[Source: analysis/ch13_ops_calendar.json; figures/scripts/fig_L1_13_1_ops_calendar.py]*

*Checks.* The interval from the notice to the end of operational life is 182 days, at least the six months N2 s. 19.3 asks for (six calendar months from 20 February to 20 August). The final report falls 60 days after decommissioning. The solar-minimum re-entry precedes the five-year limit by 289 days, consistent with Chapter 12's margin of 0.83 years less the 14 days between the end of operational life and decommissioning. The calendar reproduces every date of the corresponding rows of O1 Table 19.2 that O1 states as intervals, and of Chapter 5's pre-launch calendar (events 1 and 2).

*Reading.* The busiest year is the last year of operations, when two notices, an annual report, the disposal campaign and the final report fall within nine months. The RSSSA obligations outlive the mission by more than a year (events 17 to 19), which O1's close-out card does not yet carry (§13.5). And the removal notice falls four years after the last emission at solar minimum, long after a student team has graduated.

### 13.2.2 The schedule meets the review plan

D2, *Space Systems Engineering*, back-plans EOSAT-1's reviews from T-0 and places the end-of-life review on 2028-08-21 and the mission close-out review on 2028-10-16 (D2 extension X-07). Set against the licence calendar, both dates are a problem. The ISED notice of decommissioning (event 8) must be sent by 2028-02-20, 183 days before D2's end-of-life review, so the decision to end the mission, or at least to give notice of the date, has to be taken by an earlier review. And the close-out review falls 17 days before the final debris-mitigation report is due (event 15) and four years before the removal notice (event 22), so it cannot close the licence file. Neither date is wrong as an engineering milestone; the review plan simply needs two licence gates added, an end-of-life planning point in February 2028 and a licence close-out item that stays open after the mission close-out review. §13.6 records this as finding L1-DR-19.

### 13.2.3 Event-driven reports

Two sets of conditions require reports when something goes wrong, and one anomaly can trigger both. Table 13.3 sets the triggers side by side.

**Table 13.3** — Event-driven reporting triggers under EOSAT-1's two Canadian licences.

| Event | ISED (N2 s. 19, 19.1) | RSSSA (RSSSR s. 15, 23(2)) |
|---|---|---|
| Loss of control, or danger of losing it | Notify as soon as feasible; written report within 21 days | Notify as soon as feasible (s. 15(1)(b)); written report within 21 days |
| Danger to the environment, public health or safety | As above | As above (s. 15(1)(a)) |
| Security breach | As above | As above (s. 15(1)(f)) |
| Cryptography or information-assurance malfunction | — (a security breach if exploited) | Notify (s. 15(1)(c)); written report |
| Raw data released without authorisation | — | Notify (s. 15(1)(d)); written report |
| Risk to the provision of service; service suspended | Notify; report suspension | — |
| Satellite becomes inoperable or fails to become operational | Notify (loss of control) | Report within 21 days of the determination (s. 23(2)) |
| Change of contact details, control facility or control information | Report immediately (s. 19) | Report without delay (s. 12(b), (c)) |

*[Source: ISED-N2 s. 19, 19.1; CA-RSSSR ss. 12, 15, 23]*

The operational consequence is that the anomaly procedure (O1 Chapter 17) needs a regulatory branch. When the anomaly lead classifies an event, the flight director checks it against Table 13.3; if any row matches, the mission manager sends the notices and starts a 21-day clock for each written report. The two reports can share most of their content (situation, probable cause, corrective measures, as RSSSR s. 15(2) asks), but they go to different addressees: ISED's Director of Satellite Services – Operations by email for the spectrum licence, the Minister through Global Affairs Canada for the remote-sensing licence.

The RSSSA regulations attach administrative monetary penalties to each reporting duty (Schedule 2). For a licensee that is not an individual, which a university is, the maximum for failing to give a s. 15(1)(b) notice of a loss of control is $25 000 and for a late s. 23(2) inoperable report $15 000 [CA-RSSSR Sch. 2]. The amounts are small next to a mission budget; they show that the regulator classes a missed report as a violation with a penalty attached.

---

## 13.3 Amendments

A licence describes a system at a moment. When the system changes, the licence may need to change first. Three conditions decide when.

- **ISED.** Technical changes require ISED's approval before they are made, and adding a frequency band requires a new licence application (N2 s. 8). A change of control facility requires prior approval (s. 4), and transfer of the licence requires the Minister's prior authorisation (s. 2). Changes to contact details or control information are reported immediately (s. 19).
- **RSSSA.** An amendment application is decided within 90 days of receipt of the required information (RSSSR s. 7). Changes to the disposal plan go through an amendment application (s. 12(d)); proposed changes to the command or data protection plans are notified (s. 12(e)).
- **ITU.** A change to the filed characteristics (a new frequency, a new orbit, a power increase beyond the filing) may need a modification of the ITU filing through ISED, with its own timing (Chapter 5).

A change of parameters can come from an unexpected direction. A flight-software upload that implements the PFD fix of FR-1 in orbit, for example by adding a spread low-rate waveform, changes the emission designator and the spectrum; under N2 s. 8 it needs ISED's approval before it is uploaded, and the ITU filing must cover the new emission. A disposal plan revised at the end-of-life review (Chapter 12, finding L1-DR-15) needs an RSSSA amendment under s. 12(d) before the burns.

**Example: a sixth ground station abroad.** Suppose EOSAT-1 adds a station operated by a commercial provider in Norway, to be used from 1 June 2027. The changes are: a new earth station in the ground segment (not licensed by ISED, because it is abroad; the provider holds the Norwegian authorisation and the operator keeps the provider's attestation, as for Svalbard and Troll); a new raw-data path and possibly a new system participant under the RSSSA, with changes to the data protection plan; and a change to the control information reported to ISED. Working backwards, the complete RSSSA amendment application is needed by 2027-03-03 for a decision by 1 June (90 days). ISED's 126-day service standard is written for new applications; if the team plans the ISED change with the same allowance, it files by 2027-01-26. FR-3 continues to hold: the new station relays and does not command.

*[Source: ISED-N2 ss. 2, 4, 8, 19; CA-RSSSR ss. 7, 12; ISED-CPC-2-6-02 (126-day standard); analysis/ch13_ops_calendar.py]*

---

## 13.4 Interference: receiving and answering a complaint

Harmful interference is handled between administrations. A foreign operator that believes EOSAT-1 is interfering with its system complains to its own administration, which raises the matter with ISED; ISED then asks the licensee for information and, under N2 s. 10, may impose mitigation measures that the licensee must follow [ISED-N2 s. 10; ITU-RR-24]. An amateur station that hears EOSAT-1's beacon interfering in 435–438 MHz is more likely to complain through the IARU, and the IARU's coordination of the beacon (Chapter 6) creates a channel for that.

What the operator controls is the quality of its evidence and the speed of its answer. Every EOSAT-1 transmission leaves records that can settle a complaint: the S-band carrier is on only during contacts with a station, at a rung and PA level the command log records; the beacon transmits on a known period; the orbit is known from GPS and published to the SSA service. A complaint gives a time, a place and a frequency. The answer is a reconstruction.

An interference card for EOSAT-1 has five steps.

1. **Log and acknowledge.** Record the complaint, its source, the time window, the location and the frequency; acknowledge to ISED within the time ISED sets (N2 s. 19 requires meeting ISED's information-request deadlines).
2. **Reconstruct.** From the archive, list every EOSAT-1 transmission in the window: which link, which rung and PA level, which station, and the spacecraft's position and elevation above the complainant. Compute the PFD at the complainant's location with the Chapter 4 method.
3. **Assess.** Decide whether EOSAT-1 could have caused the reported effect: right frequency, in view, transmitting. Record the reasoning.
4. **Mitigate if needed.** If EOSAT-1 may be the cause, apply an interim measure under the flight director's authority (stop transmitting over the area, change rung, switch off the beacon over the region) and propose a permanent one to ISED. Ceasing emissions by telecommand (RR No. 22.1) is the measure of last resort, and the reason the capability exists.
5. **Report and close.** Send ISED the reconstruction, the assessment and the measures; update the flight rules if a measure becomes permanent.

The step that most often fails is the second, because the archive does not hold what is needed. FR-6 exists for the remote-sensing licence, but its one-year retention of command logs also serves interference work, and the transmission log should record the PA level and rung as well as the time of each contact.

---

## 13.5 End of life and close-out

O1 Chapter 19 carries EOSAT-1 from the end-of-life decision to the removal notice, and its Table 19.2 maps the end-of-life obligations to the cards NOM-014 and EOL-001 to EOL-003. This section adds what an engineer responsible for the licences sees in that sequence, and what the close-out card does not yet carry.

**Notices first.** The ISED notice (six months before decommissioning) and the RSSSA notice of the decision to discontinue are sent on the same day in EOSAT-1's calendar (events 8 and 9). The ISED notice also carries a certification that no unplanned service disruption will result (N2 s. 19.3), which for an Earth-observation mission with no service customers is a short statement, but it must be made.

**The disposal campaign and the last emission.** NOM-014 flies about 460 thrust arcs over about 30 days; EOL-001 passivates; EOL-002 ends emissions, the last emission being the decommissioning that starts the 60-day clock for the final report (N2 s. 19.3).

**The final report.** EOL-003 Step 4 lists its content: disposal manoeuvres, iodine residue, passivation state of the battery, wheels and iodine reservoir (heater off, power unit off), the end of emissions, the predicted re-entry with both solar cases and the method, and any residual risk. Chapter 12 adds one item: if the campaign achieved less than the minimum velocity change for compliance (29.87 m/s under the compliance case), the report says so.

**What outlives the mission.** Two sets of obligations continue after the last emission, and O1's close-out card covers only one.

- *The long tail of the spectrum licence and the registry.* EOL-003 Step 7 names an owner who reviews the decay prediction at least yearly and, after re-entry, sends ISED the removal notice and gives the registry office the date. For EOSAT-1 that means four annual reviews (2029-09-03 to 2032-09-03) before the solar-minimum re-entry on 2032-11-04, or one before the mean-activity re-entry on 2030-02-18. The licence status in those years is a question for ISED: the removal notice is a licence condition (N2 s. 15) and the annual fee is due while the licence is held (s. 20), so the operator must ask whether the licence is kept, at a fee, until the removal, or surrendered with an agreed residual duty.
- *The remote-sensing records.* RSSSR s. 16 requires command logs, raw data received, archive entries and product records to be kept for one year; s. 17 requires raw data to be kept retrievable for at least 15 months from catalogue entry or receipt, with a notice to the Minister before disposal that may not be sent before month 12 and a three-month wait after it. For the last scenes, acquired up to the end of operational life on 2028-08-20, the earliest notice is 2029-08-20 and the earliest disposal 2029-11-20. EOL-003 Step 6, "close the archive", says nothing about these rules. A team that closes and deletes its working archive at the mission close-out review would break s. 17 for 13 months of data. §13.6 records the gap as finding L1-DR-20.

**Table 13.4** — Licence close-out checklist for EOSAT-1 (extends O1 Table 19.2 and EOL-003).

| Item | Source | Date (Table 13.2) | Card | Status in O1 |
|---|---|---|---|---|
| ISED notice of decommissioning, with no-disruption certification | N2 s. 19.3 | 2028-02-20 | EOL-001 precondition | Carried |
| RSSSA notice of decision to discontinue | RSSSR s. 12(f) | 2028-02-20 | EOL-003 Step 5 | Carried |
| ISED annual report listing the de-orbit plan | N2 s. 19.2 | 2028-03-31 | Calendar | Not carried |
| Disposal plan reviewed before the burns; RSSSA amendment if changed | RSSSR s. 12(d) | Before 2028-08-20 | End-of-life review | Not carried |
| Last emission verified | RR No. 22.1 | 2028-09-03 | EOL-002 | Carried |
| SSA service told operations have ended | N2 s. 16 | 2028-09-03 | EOL-003 Step 3 | Carried |
| ISED final debris-mitigation report | N2 s. 19.3 | 2028-11-02 | EOL-003 Step 4 | Carried |
| Licence status after decommissioning agreed with ISED | N2 ss. 15, 20 | Before 2029-03-31 | — | Not carried |
| Command and product records kept one year | RSSSR s. 16 | to 2029-09-03 | — | Not carried |
| Raw data kept 15 months; notice before disposal | RSSSR s. 17 | notice ≥ 2029-08-20; disposal ≥ 2029-11-20 | — | Not carried |
| Yearly decay reviews by a named owner | EOL-003 Step 7 | 2029-09-03 onwards | EOL-003 Step 7 | Carried |
| Removal notice to ISED; registry date for the UN register | N2 s. 15; Registration Convention Art. IV(3) | after re-entry (2030–2032) | EOL-003 Step 7 | Carried |

*[Source: O1 Chapter 19 Table 19.2 and cards EOL-001 to EOL-003; ISED-N2; CA-RSSSR; UN-REG Art. IV(3); analysis/ch13_ops_calendar.py]*

---

## 13.6 Design-review findings

**L1-DR-19 — Review plan misses two licence gates.** *Finding.* The ISED notice of decommissioning must be sent 183 days before D2's end-of-life review, and D2's mission close-out review precedes the final ISED report by 17 days and the removal notice by about four years. *Options.* (1) Add an end-of-life planning point at T-0 + 18 months (February 2028) that fixes the decommissioning date and sends both notices, and keep the end-of-life review in August 2028 as the GO for disposal; (2) move the end-of-life review to February 2028 and accept six months of operations after it; (3) keep D2's dates and send a provisional notice, which N2 s. 19.3 does not provide for. In every option the mission close-out review closes the mission but leaves a licence close-out item open to the removal notice. *Recommendation.* Option 1. Owner: D2 (review plan), with O1 (cards).

**L1-DR-20 — Close-out omits the RSSSA retention rules.** *Finding.* EOL-003 Step 6 closes the archive without the one-year record retention of RSSSR s. 16 or the 15-month raw-data retention and disposal notice of s. 17. *Options.* Add a step to EOL-003 (retention owner named; notice of disposal planned for 2029-08-20; deletion not before 2029-11-20), and add FR-6 to the flight rules. Owner: O1 (card), ground segment (archive).

**No compliant PA setting exists (added to L1-DR-03).** *Finding.* At the lowest PA level (1 W) the S-band downlink exceeds Table 21-4 by 9.2–21.8 dB depending on the rung, so FR-1 cannot be met by operations. *Options.* Those of E-5 and Chapter 4 (design change); no operational option exists. This confirms Chapter 4's PFD finding, L1-DR-03, from the operations side; Appendix F records it there. Owner: S8.

---

## 13.7 How you know you are compliant in operations

Compliance in operations is shown by records, so verification is mostly inspection of the archive and demonstration in drills. Before the operational readiness review, the team should be able to show: the flight rules document with FR-1 to FR-6 and the cards that cite them; the calendar of Table 13.2 in the mission planning tool with an owner for each entry; the anomaly procedure's regulatory branch, exercised in a simulation where a loss-of-control event triggers both notices; the archive configuration that implements FR-6; the SSA registration and a test call to the 24/7 contact; and the close-out checklist of Table 13.4 with every "not carried" item assigned. O1's simulator supports the drills: a loss-of-attitude emergency (EMG-005) flown with the regulatory branch active produces the two notices and the two 21-day clocks as training artefacts.

---

## Summary

| Topic | Key points |
|---|---|
| Conversion | Each condition becomes a flight rule, a procedure step, a calendar task or a record, with an owner |
| Flight rules | FR-1 PFD caps (not achievable with 1/2/5 W PA levels); FR-2 positive command to transmit; FR-3 commands originate in Ottawa; FR-4 raw-data release; FR-5 38 m/s disposal reserve; FR-6 retention |
| Calendar | Launch report T-45 d; operational report within 21 d of becoming operational; annual report and fee by 31 March; notices six months before decommissioning; final report within 60 d; removal notice after re-entry (2030–2032) |
| Event reports | One anomaly can trigger ISED (N2 s. 19.1) and RSSSA (s. 15, 23(2)) reports, each with a 21-day written report |
| Amendments | ISED approval before technical changes; RSSSA amendments decided in 90 days; an in-orbit software change to the waveform is a technical change |
| Interference | Handled between administrations; the operator's part is a fast reconstruction from logs that record rung and PA level |
| Close-out | O1's cards carry the ISED and registry obligations; the RSSSA record and raw-data retention rules outlive the mission by 15 months and are not yet carried |
| Findings | L1-DR-19 review plan vs licence gates; L1-DR-20 RSSSA retention at close-out; the missing compliant PA setting adds to L1-DR-03 |

---

## Problems

1. **Flight rule for the PFD cap.** Write FR-1 for a redesigned EOSAT-1 that has a 20 dB attenuator step switchable in front of the antenna, with the existing 1, 2 and 5 W PA levels. Which combinations of rung, PA level and attenuator meet Table 21-4, and what is the worst-case margin left on each compliant combination?

2. **Which events need a 21-day RSSSA report?** For each event, say whether RSSSR s. 15 or s. 23 applies, and whether N2 s. 19.1 applies: (a) the S-band transmitter fails but the beacon and commanding work; (b) a student emails raw images to a researcher not listed in the data protection plan; (c) the spacecraft tumbles for six hours and is recovered; (d) the encryption key for telecommands is found in a public code repository; (e) the propulsion system leaks and the disposal campaign becomes impossible.

3. **A sixth ground station.** Plan the amendment for adding a station in Norway to be used from 1 March 2028. Give the latest dates for the RSSSA amendment application and, using the 126-day planning allowance, for the ISED notification, and list the documents each needs.

4. **Answering a complaint.** A foreign administration reports interference at 2 210 MHz on 12 May 2027 between 10:15 and 10:25 UTC at a site 1 500 km from Svalbard. Draft the response outline: what the archive must provide, the calculation you would make, and the possible conclusions.

5. **Owners for the long tail.** EOSAT-1's team disbands at the mission close-out review on 2028-10-16. List every obligation that remains after that date, with its date, and assign an owner by position in the university (not a person). How many yearly decay reviews must the owner perform before the solar-minimum re-entry?

6. **Slip the end of life.** The end-of-life planning decision is delayed by three months, to 2028-05-20, but the disposal still starts on 2028-08-20. Which condition is broken, by how many days, and what are the two ways to restore compliance?

7. **Raw-data retention.** A scene is received at Inuvik on 2028-08-20 and entered in the public catalogue on 2028-08-22. Give the earliest date the disposal notice may be sent and the earliest date the data may be deleted.

## Answers

1. With the attenuator in, each PA level is 20 dB lower. The worst-case excess without it is 21.8, 24.8 and 28.8 dB on the SAFE rung (1, 2 and 5 W), 12.2, 15.2 and 19.2 dB on LOW, and 9.2, 12.2 and 16.1 dB on HIGH. With 20 dB of attenuation, SAFE is compliant at no level (1.8 dB over at 1 W); LOW is compliant at all three levels with margins of 7.8, 4.8 and 0.8 dB; HIGH at all three with 10.8, 7.8 and 3.9 dB. FR-1 therefore forbids the SAFE rung on S-band with this hardware unless a spread waveform is added, and the 0.8 dB margin of LOW at 5 W is too thin to rely on without a measured antenna pattern.
2. (a) Not s. 15 unless control is at risk; not s. 23(2) (the satellite is operable); ISED s. 19.1 if service is at risk: notify ISED, no RSSSA report. (b) RSSSR s. 15(1)(d): notify, written report within 21 days; not ISED. (c) RSSSR s. 15(1)(b) and N2 s. 19.1 (loss of control): both notices and both 21-day reports. (d) RSSSR s. 15(1)(c) and (f) and N2 s. 19.1 (security breach): both. (e) RSSSR s. 15(1)(b) is not triggered while control holds, but s. 12(d) (disposal plan must change: amendment) is, and ISED should be told under s. 19.1 because the debris condition can no longer be met; the end of operational life may also have arrived (SMSE-009-26 para. 99).
3. RSSSA amendment complete by 2027-12-02 (90 days before 2028-03-01); ISED notification by 2027-10-27 (126 days). Documents: revised ground-segment description and data protection plan, system participant agreement, provider's station authorisation; ISED change of control information and any technical change.
4. Archive: command log and transmission log for 10:15–10:25 UTC (link, rung, PA level, station), GPS orbit. Calculation: was EOSAT-1 above the complainant's horizon, transmitting on S-band, and what PFD did it produce there (Chapter 4 method)? Conclusions: not transmitting or not in view (not the source); transmitting and in view (possible source: mitigate and report); transmitting at a PFD above Table 21-4 (likely: the PFD finding is the cause).
5. Remaining after 2028-10-16: final ISED report (2028-11-02); annual report and fee (2029-03-31) and the licence-status agreement; records to 2029-09-03; raw-data notice (≥ 2029-08-20) and disposal (≥ 2029-11-20); yearly decay reviews; removal notice and registry date. Owners: department research office or mission manager's successor for licence items, the ground-segment custodian for records, a named flight-dynamics custodian for decay reviews. Four reviews (2029-09-03, 2030-09-03, 2031-09-03, 2032-09-03).
6. N2 s. 19.3 (six months' notice): the notice on 2028-05-20 gives 92 days instead of at least six months, about 90 days short. Either delay the disposal until 2028-11-20, or obtain ISED's agreement to a shorter notice.
7. The 15 months run from the catalogue entry, 2028-08-22: notice no earlier than 2029-08-22 (month 12); deletion no earlier than 2029-11-22 (15 months, and at least three months after the notice).

---

## References

Keys refer to SOURCES.md. Regulatory statements are as of 1 December 2026.

- [ISED-N2] ISED, *N2 – Space Station Licences*, conditions of licence, modified 24 April 2026, ss. 2, 3, 4, 8, 9, 10, 15, 16, 18, 19, 20. https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372
- [ISED-CPC-2-6-02] ISED, *CPC-2-6-02: Procedure for the Submission of Applications for Spectrum Licences for Space Stations*, Issue 7, April 2026.
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, April 2026, D10 and para. 99.
- [CA-RSSSR] *Remote Sensing Space Systems Regulations*, SOR/2007-66, ss. 7, 12, 15, 16, 17, 22, 23 and Schedule 2 (current to 2026-11-12). https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html
- [CA-RSSSA] *Remote Sensing Space Systems Act*, S.C. 2005, c. 45.
- [ITU-RR-24] ITU, *Radio Regulations*, Edition of 2024, No. 21.16 and Table 21-4, No. 22.1.
- [IARU-CTRL] IARU, *Controlling Space Station Transmitters*, Rev. 27, 2010.
- [UN-REG] *Convention on Registration of Objects Launched into Outer Space*, Art. IV(3).
- O1, *Spacecraft Mission Operations*, Chapter 19 (Table 19.2; cards NOM-014, EOL-001, EOL-002, EOL-003).
- D2, *Space Systems Engineering*, EOSAT-1 extension X-07 (review schedule).

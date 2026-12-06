# Chapter 11 — Archives, Trending, Reporting and Anomaly Tracking

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clauses 5.8.2.3 and 5.8.2.4 (anomaly review board, operations anomaly reports, periodic reports) and Annex H; ECSS-Q-ST-10-09C (Nonconformance control system); ECSS-E-ST-70-41C, service 15 (on-board storage and retrieval). This chapter builds on the anomaly response process and anomaly report fields of *Concurrent Spacecraft Design* Chapter 18 §18.5, on the telemetry processing chain of Chapter 6, on the procedure runner log of Chapter 7 and on the shift handover of Chapter 5. Chapter 17 uses the anomaly records described here.

Operations produce records continuously: every packet received, every command sent, every decision taken on the loop. Most of these records are never looked at again. Those that are consulted are usually consulted because something has gone wrong, and then they are the most valuable thing the team owns. This chapter covers the telemetry archive and how stored telemetry is retrieved from the spacecraft, the analysis of trends that shows slow degradation before it becomes an alarm, the reports that summarise a pass, a day or an anomaly, the operations log, the life of an anomaly report from detection to closure, and the step from a closed anomaly to a lesson that actually changes something.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the two paths by which telemetry reaches the archive (real-time and stored) and explain what is lost when a stored-data dump is badly timed
2. Calculate how much history an on-board packet store holds and decide how often it must be dumped
3. Design a trend analysis for a slowly degrading parameter, including the right time base, statistics and reference
4. Write a pass report and a daily operations report that lead with decisions rather than data
5. Keep an operations log to the standard needed for an investigation
6. Take an anomaly report through its lifecycle to closure, and turn its findings into a tracked lesson learned

Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

---

## 11.1 Why operations keep records

Records serve three purposes.

- **Evidence.** When an anomaly is investigated, the team needs to know exactly what the spacecraft reported, what the ground sent, and what the team decided, and in what order. Recollection cannot serve as evidence; a log entry written at the time, a command history and a telemetry archive can.
- **Trends.** Many failures announce themselves weeks in advance as a slow drift in a parameter that never crosses a limit. Only an archive kept for the life of the mission, and analysed, can show that drift.
- **Accountability and learning.** Reports tell the mission's customers and management what was achieved. Anomaly reports and lessons learned tell the next shift, the next mission and the next design team what went wrong and what was done about it.

ECSS-E-ST-70C lists, among the outputs of operations, the mission history archive, performance and trend analysis, routine operations reports, and periodic status reports at a frequency agreed with the customer. It requires space- and ground-segment anomalies to be recorded formally, maintained for the life of the mission and tracked to closure.

*[Source: ECSS-E-ST-70C, Table 5-14 (operations outputs) and §5.8.2.4 (reports; operations anomaly reports)]*
*[URL: https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/]*

---

## 11.2 The telemetry archive and retrieval

### 11.2.1 Two paths to the ground

Telemetry reaches the archive by two paths.

- **Real-time telemetry** is generated and transmitted while the spacecraft is in contact. It is what the console displays show, and it is lossy: any packet the spacecraft generates while no station is listening, or while the link is failing, never reaches the ground by this path.
- **Stored telemetry** (also called delayed or playback telemetry) is recorded on board in packet stores and played back during a later pass. It fills the gaps between passes, and it is how the team learns what the spacecraft did while nobody was watching.

The archive holds both, tagged so that each packet can be traced to how and when it arrived. A real-time packet and its stored copy are the same packet; the archive keeps one and records that it was seen twice.

### 11.2.2 EOSAT-1's packet stores

EOSAT-1 records telemetry in four packet stores, managed by PUS service 15 (Table 11.1). The on-board software routes each packet to a store by type: housekeeping to the housekeeping store, event reports to the event store and, for the more severe ones, to the alarm store as well, and everything else to the science store.

**Table 11.1** — EOSAT-1 on-board packet stores (simulator configuration at the baseline commit).

| Store | Capacity (packets) | Behaviour when full | Holds |
|---|---|---|---|
| Housekeeping | 18 000 | Circular: overwrites the oldest packets | Periodic housekeeping reports |
| Event | 2000 | Linear: stops recording and raises a flag | Event reports |
| Science | 10 000 | Linear | Image product records and other telemetry |
| Alarm | 500 | Linear | Event reports of higher severity |

The two behaviours have opposite failure modes. A circular store never blocks, but it forgets: housekeeping not dumped in time is overwritten. A linear store never forgets what it has, but it stops recording new packets when full, and the newest events, often the most interesting, are the ones lost.

The science store holds the record of each image product. The images themselves live in the payload's own mass memory and come down by the large-data transfer service, in blocks with a checksum that the ground verifies against the value the spacecraft computed at capture (Chapter 7 §7.7.5).

### 11.2.3 How much history does a store hold?

The housekeeping store's capacity is only meaningful as a time. EOSAT-1 defines eleven housekeeping reports, from the power report every second to the thermal report every minute. With all eleven enabled, the spacecraft generates about 2.3 housekeeping packets per second, so 18 000 packets hold about 2.2 hours, or about 1.4 orbits, of history. With only the two reports enabled at application start-up (power and beacon), the same store holds about 4.8 hours.

Operationally, **the housekeeping store must be dumped at least once per store-length of time**, or history is lost. With the full set enabled, a gap of more than about 2 hours between dumps loses data. EOSAT-1's longest gap between contacts is about 79 minutes, so the rule is easy to meet on a normal day, but a missed pass, a station outage or a safe-mode episode that suspends dumps can break it. The housekeeping configuration card (NOM-005) changes which reports are generated and how often, and so changes the store's length in time, and with it the dump plan.

### 11.2.4 Retrieval

On EOSAT-1, a dump request (TC[15,128], a mission-specific subtype) starts the playback of a whole store. The packets are released at the active rate of the downlink ladder (Chapter 10): slowly at the routine 16 kbit/s rung, quickly at the 128 kbit/s rung. The store is cleared as the playback completes, which gives the following rules.

- **Dump inside the pass.** If the playback runs while no station is receiving, the packets are transmitted into empty space and the store is still emptied. A dump that starts late, or a time-tagged dump that fires against a stale pass prediction (Chapter 8 §8.5.1), destroys the data it was meant to save.
- **Dump at the right rate.** A large store dumped at the routine rung may not finish inside the pass. Raise the rate first, as the downlink card does, and confirm it before starting.

The difference between what the spacecraft played back and what the ground received is a measured quantity, and EOSAT-1's report tool makes it a section of the pass report: "archive minus live" is what the link cost.

### 11.2.5 What the archive holds

A complete operations archive holds more than telemetry:

- raw frames as received at each station, with station identity and reception time;
- decoded packets, de-duplicated across stations and paths;
- decoded parameter values, with their on-board time stamps;
- the command history: every telecommand released, by whom, from which procedure, with its verification reports;
- event reports and alarm history, including acknowledgements;
- procedure runner logs (Chapter 7), the operations log (§11.5) and reports;
- the configuration in force: database version, limits, procedures and on-board software version.

The last item is often forgotten. A parameter value from last year means little if the team cannot say which calibration curve and which limits applied to it then.

### 11.2.6 Two clocks

Every packet carries the spacecraft's on-board time (Chapter 3); the ground adds the time it was received. Analysis is always done in on-board time, corrected to UTC by the time correlation in force, because reception time for stored telemetry can be hours after the event. EOSAT-1's tools select periods for reports and trends by on-board time, never by the time stamps of the files the data arrived in. The difference matters most in a simulator running faster than real time, but it is the same mistake in flight: a playback received at 14:00 may describe 11:30.

---

## 11.3 Trend analysis and long-term health

### 11.3.1 What trending is for

A live display answers "what is it doing now?". A trend answers "what has it been doing?", which is the question an anomaly actually raises, and "where is it going?", which is the question that prevents one.

Trending has two time scales. **Short-term trending**, over the last hour to the last day, puts a single alarming value in context. EOSAT-1's operations guide makes the point bluntly: before you command anything in response to a reading, put the parameter on a trend and look at the last hour, because roughly half the "anomalies" in its training scenarios turn out to be a normal orbital cycle seen one sample at a time. **Long-term trending**, over weeks to years, shows degradation.

<!-- FIG: Archive-to-trend pipeline. Left: two telemetry inputs — real-time TM via station(s) during passes; stored TM via S15 dump (HK, event, science, alarm stores) — plus command history and event logs. Middle: ingest (de-duplicate across stations/paths, time-correlate to UTC via on-board time), archive (packets, parameters, commands, events, configuration versions). Right: products — short-term trend plots with eclipse and contact overlays and limit bands; per-orbit statistics (min/mean/max, eclipse-phased) feeding long-term trends against a commissioning baseline; pass, daily and anomaly reports; "archive minus live" data-loss measure. Data source: generic; EOSAT-1 store names from mcs/pus_services.yaml; report types from configs/eosat1/reports. House style. -->

![Figure 11.1](figures/out/fig_b2_11_1_archive_to_trend.png)

**Figure 11.1** — From archive to trend. Real-time and stored telemetry, the command history and event logs are de-duplicated, put on a common on-board time base and archived together with the configuration in force. Short-term trends, per-orbit statistics, long-term trends against a commissioning baseline and the standard reports are all drawn from the same archive.

### 11.3.2 Reading a short-term trend

A useful trend plot carries three overlays.

- **Limit bands**, shaded, so that a drift towards a limit is visible before it becomes an alarm.
- **Eclipse arcs**, because most power and thermal behaviour is only interpretable against them. A battery voltage that falls for 34 minutes and recovers for 60 is following the orbit.
- **Contact arcs**, because a gap in the data outside a contact comes from the link rather than the spacecraft.

### 11.3.3 Long-term trending

Long-term trending reduces each orbit, or each day, to a few statistics and plots those over months. A year of raw samples is unreadable, whereas the minimum, mean and maximum of the battery voltage in each eclipse can be read at a glance.

**Table 11.2** — Candidate long-term trends for EOSAT-1 and what each reveals.

| Parameter | Statistic | Reveals |
|---|---|---|
| Battery voltage at end of eclipse; depth of discharge per orbit | Minimum per orbit | Capacity fade; growing loads |
| Solar array current at a fixed Sun angle | Mean in a defined attitude | Array degradation |
| Battery temperature; heater duty cycle | Mean and duty per orbit | Thermal ageing; seasonal (beta-angle) effects |
| Reaction wheel speeds, currents and temperatures | Mean and maximum per orbit; current at a fixed speed | Bearing friction rising |
| Momentum accumulated between desaturations | Rate per orbit | Changing disturbance torques; magnetorquer performance |
| Detector cooler: time to reach imaging temperature | Time per imaging activity | Cooler degradation |
| On-board clock drift against UTC | Offset per day | Oscillator ageing (EOSAT-1's nominal drift is about 12 parts per million, roughly 1 s per day) |
| Iodine estimate and reservoir temperature | After each arc | Iodine loss; thruster performance |
| Semi-major axis | Per day | Drag; solar activity; need for a maintenance burn |
| Single-event effects (EDAC corrections, resets) | Count per day and by location | Radiation environment; memory health |
| Telecommand rejections; data return per pass | Count and percentage per day | Ground or procedure problems |

Long-term trends are useful only if the team keeps to the following rules.

1. **Compare like with like.** Wheel current means nothing unless it is compared at the same speed and temperature; array current means nothing unless it is compared at the same Sun angle. Choose the conditions under which the statistic is computed, and keep them fixed.
2. **Keep a baseline.** The values measured during commissioning (Chapter 15) are the reference against which every later trend is read. A trend without a baseline shows change but not whether the change is new.
3. **Expect seasons.** EOSAT-1's beta angle moves between about 21° and 31° over a year, and its eclipse fraction between 0.351 and 0.372 (Chapter 9). A slow change in thermal and power parameters that follows the season is not degradation. Plot a full year before calling a trend.

### 11.3.4 From trend to action

A trend becomes action when it predicts a limit crossing inside a horizon that matters. The analysis states when the parameter is predicted to cross its yellow and red limits, with what confidence, and what the operational options are: change a procedure (desaturate more often), change a limit with engineering agreement, plan around it (avoid imaging when the cooler is slow), or prepare for a switch to redundancy. A trend that crosses no limit for years still earns its place in the weekly report if it is changing, because the people who read it can then plan.

The Kepler telescope's reaction-wheel history, described in *Concurrent Spacecraft Design* Chapter 18 §18.5.4, is the standard example: elevated friction in one wheel was recognised in housekeeping telemetry as a known degradation signature and monitored more closely before the wheel failed, and when a second wheel later failed the team was able to devise a new way of operating.

---

## 11.4 Reports

A report is written for a reader who was not there. Its first job is to tell that reader what they need to decide or know; its second is to give them the evidence.

### 11.4.1 The pass report

A pass report records one contact. EOSAT-1's template carries:

- station, AOS, LOS and duration;
- data return: the percentage of expected telemetry received, per report type, with the longest gap and a list of gaps;
- commands sent and rejected, and events of higher severity;
- the link over the pass: rate rung commanded and active, elevation, link status;
- what the stored-data dump returned, and what the link cost (archive minus live).

The template also asks the operator for three sentences that no tool can write: what the pass was trying to achieve, what it achieved, and what the next shift must pick up. The template states plainly that a pass report which only lists numbers is incomplete.

### 11.4.2 The daily operations report

The daily operations report (DOR) covers one day. Its most important part is the executive summary at the top, written for readers who will read nothing else: spacecraft mode at the start and end of the day, an overall health assessment in one paragraph, and then the exceptions and the decisions needed. EOSAT-1's template pulls in the day's minimum battery state of charge and when it occurred, the number of passes and the mean data return, the number of critical events and the number of command rejections. Below the summary come the data: telemetry completeness by report type, by pass and by orbit; power, thermal, attitude and payload summaries; commands and their verification; alarms and anomalies; and data volume produced and downlinked.

The completeness section uses a simple rule to decide what counts as a gap: a missing stretch longer than three times a report's expected interval. A one-second power report missing for 2 s is jitter; missing for a minute is a gap worth explaining.

### 11.4.3 Weekly, monthly and campaign reports

Longer reports summarise trends, achievements against the plan, open anomalies, and the state of consumable budgets (propellant, battery cycles, data volume). They are where the long-term trends of §11.3.3 appear, and where management and customers learn whether the mission is meeting its objectives. ECSS-E-ST-70C leaves their frequency to agreement with the customer; a small mission typically produces a weekly report during commissioning and a monthly one in routine operations.

### 11.4.4 The anomaly investigation report

An anomaly investigation report gathers everything around one event. EOSAT-1's template takes a time T0 and a list of suspect subsystems, and assembles the hour before and the hour after: the traces of the suspect parameters and of context parameters (operating modes, rate rung, attitude mode), the events and on-board monitoring actions that fired, the commands the operators sent, and the recovery procedure flown. It draws on the stored telemetry from all four stores and on the ground archive for commands, alarms and events. The narrative sections (identification, observation, diagnosis, action, result) follow the anomaly report fields of §11.6.

### 11.4.5 Report hygiene

- A report is a self-contained document that can be read without the ground system, years later.
- Every number in it says where it came from (which store, which period, which tool).
- It is versioned and archived with the data it describes.
- It is written to be read: decisions first, data after, nothing decorative.

---

## 11.5 The operations log and logbooks

### 11.5.1 The operations log

The operations log is the official, time-stamped record of what the operations team did and decided. It is kept by each position during a shift and by the Flight Director for the shift as a whole. Chapter 5 covers the discipline of keeping it on console; this section covers what it must contain and why.

An operations log entry records:

- the time, in UTC, and, where it refers to telemetry, the on-board time of the data;
- who made the entry and at which position;
- what happened: a command sent, a procedure started or completed, a GO/NO-GO decision, an alarm and its acknowledgement, a station report, an anomaly opened;
- for decisions: what was decided, by whom, and on what evidence;
- references: the procedure and revision, the anomaly number, the pass.

### 11.5.2 Rules for the log

- **Write it at the time.** An entry written an hour later is a recollection.
- **Facts and interpretations apart.** "Battery voltage 28.3 V at 04:18:22 on-board time" is a fact. "Probably the heater" is an interpretation, and is labelled as one.
- **Never erase.** Corrections are new entries that refer to the old one. EOSAT-1's ground tools store logs as append-only records in which an edit or a deletion is itself a new record; the original remains. An investigation needs to know what the team believed at the time, including what it believed wrongly.
- **One log, many views.** Position logs, the Flight Director's log, the procedure runner's log and the command history are aligned by time in the archive, so that an investigator can read them together.

### 11.5.3 Handover and the pass log

The log is how one shift tells the next what happened. EOSAT-1's shift handover card (NOM-012) requires the pass log to be up to date before handover, reviews subsystem states, pending alarms and anomalies, upcoming contacts and the stored on-board schedule, and ends with the pass log signed by both the outgoing and the incoming Flight Director. Chapter 5 describes the handover itself.

### 11.5.4 Personal logbooks

Many operators also keep personal notes: reasoning, questions, things to check. They are valuable for learning and for the operator's own memory, but anything that matters to the next shift or to an investigation goes into the operations log, which is the record. In training, a personal logbook in which each participant records decisions and reflections, and which only they can read, is a useful tool for debriefing; Chapter 13 discusses it.

---

## 11.6 Anomaly reports, tickets and review boards

### 11.6.1 What counts as an anomaly

An anomaly is any behaviour of the spacecraft or the ground segment that differs from what was expected: an alarm, an unexpected event report, a refused command, a trend outside its prediction, a station failure. Not every anomaly is a fault. A refused command may be a procedure error; an unexpected trend may be a season. But every anomaly is recorded, because the pattern across anomalies is often more informative than any one of them.

ECSS-E-ST-70C requires space- and ground-segment anomalies to be recorded formally in an operations anomaly report, maintained for the life of the mission and tracked until closure. Annex H of the standard defines the content. Chapter 17 covers the method of handling an anomaly in real time; this section covers the record.

### 11.6.2 The anomaly ticket

Most teams keep anomaly reports as tickets in a tracking system, so that each has a number, an owner, a status and a history. Table 11.3 extends the fields of *Concurrent Spacecraft Design* Chapter 18 §18.5.3 with the operational links that make a ticket useful in an investigation.

**Table 11.3** — Fields of an operations anomaly ticket (this book's recommended set).

| Field | Content |
|---|---|
| Identifier | Permanent, never reused (for example ANO-2027-031) |
| Title | One line, describing the symptom, not the presumed cause |
| Detected | UTC and on-board time; by whom or what (operator, on-board monitoring, post-pass review, trend analysis) |
| Severity | Green, yellow, orange or red (Chapter 17), and who assigned it |
| Affected items | Subsystems, units, ground elements |
| Observation | What was seen: values, events, plots (with archive references) |
| Immediate action | What was done to make safe, by which card, at which revision |
| Data window | The period and data sources that cover the event (for the investigation report) |
| Diagnosis | Hypotheses, tests, and the root cause when found |
| Corrective action | What will be changed: procedure, limit, on-board parameter, software, training, design; each with an owner and a due date |
| Verification | How the corrective action was shown to work |
| Links | Log entries, runner logs, change requests, related or recurring anomalies, lessons learned |
| Status and history | Each state change, with date and who made it |

### 11.6.3 The ticket lifecycle

<!-- FIG: Anomaly ticket lifecycle as a state diagram. States: DETECTED → OPEN (ticket raised, severity set) → SAFE (make-safe action confirmed) → INVESTIGATING → ROOT CAUSE IDENTIFIED (or ROOT CAUSE UNKNOWN, accepted by ARB) → CORRECTIVE ACTION (change requests to procedures/limits/software/training) → VERIFIED → CLOSED. Side paths: DUPLICATE/LINKED (merged into an existing ticket); RECURRED (reopened, linked to the earlier ticket); ARB REVIEW gate between INVESTIGATING and CLOSED for orange/red. Lessons-learned output from CLOSED. Data source: generic, consistent with ECSS-E-ST-70C §5.8.2.3–5.8.2.4 and Annex H; house style. -->

![Figure 11.2](figures/out/fig_b2_11_2_anomaly_ticket.png)

**Figure 11.2** — The lifecycle of an anomaly ticket. A ticket is opened at detection, moves through make-safe, investigation and root cause to corrective action and verification, and is closed only when the corrective action is shown to work. Serious anomalies pass an anomaly review board before closure; a recurrence reopens and links the earlier ticket; closure produces a lesson learned.

The last two states carry the most weight. A ticket stays open after the spacecraft is recovered, and is closed only when the corrective action has been implemented and verified, or when the anomaly review board has formally accepted that no action is needed. A mission that closes tickets at recovery will meet the same anomaly again.

### 11.6.4 Review boards

ECSS-E-ST-70C requires an anomaly review board (ARB) to review space-segment anomalies and agree corrective measures. It may include experts from the spacecraft supplier as well as the operations team, and it also takes on the duties of the nonconformance review board defined by ECSS-Q-ST-10-09. In a small mission the board may be three people meeting weekly, provided that it exists, sees every orange and red anomaly and a sample of the rest, and records its decisions on the ticket.

The board answers four questions for each anomaly brought to it: is the root cause known, or is "unknown" acceptable? Is the corrective action sufficient, and does it introduce a new risk? Does the anomaly affect other spacecraft or future missions? Can the ticket be closed?

*[Source: ECSS-E-ST-70C §5.8.2.3 (anomaly review board) and §5.8.2.4 (operations anomaly report, Annex H); ECSS-Q-ST-10-09C Rev.1 (nonconformance control system)]*

### 11.6.5 Recurring anomalies

Anomalies that recur are trends of their own. A weekly count of anomalies by subsystem and by cause category (spacecraft, ground, procedure, human) shows where the operation is weak. A rising count of procedure-caused anomalies after a software update, for example, says the procedure set was not fully re-validated (Chapter 7 §7.5.4). A ground-segment anomaly that appears at the same station every few weeks is more likely a booking problem than a series of coincidences.

---

## 11.7 Lessons learned

### 11.7.1 From anomaly to change

A lesson learned is only learned when something changes because of it. Each closed anomaly, rehearsal finding or near-miss is asked one question: what would stop this happening again? The answers are changes to procedures (Chapter 7), on-board monitoring limits or event-action rules (Chapter 17 and Appendix B), plans and planning rules (Chapter 8), training (Chapter 13), the ground segment, or, for the next mission, the design. Each change has an owner and a due date and is tracked to completion through the normal change process.

The SOHO and Mars Global Surveyor cases of Chapter 7 §7.6.5 show the cost of lessons not applied: both investigations found procedural weaknesses that earlier experience could have revealed, and both made recommendations about reviewing changes to command sequences and stored data before upload.

### 11.7.2 Lessons databases

Large organisations keep lessons in databases so that other projects can find them. NASA's Lessons Learned Information System (LLIS) is the best-known example and is publicly accessible; the public dataset of its reviewed lessons covers 1970 to 2013. Each lesson describes the event that prompted it and recommends changes to practice.

A database alone does not make an organisation learn. NASA's Office of Inspector General reviewed the LLIS in 2012 and found it underused: few project managers consulted it, most centres contributed few lessons, and the policy had weakened from requiring lessons throughout a project's life to requiring them at closeout. The report questioned whether the system, as structured, was an effective tool for sharing lessons. The finding is not peculiar to NASA. Lessons are most often learned when they are attached to something people already use: a procedure revision, a checklist item, a training scenario, a review question.

*[Source: NASA Office of Inspector General, Review of NASA's Lessons Learned Information System, IG-12-012, 6 March 2012]*
*[URL: https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf]*

### 11.7.3 Practice for a small team

A small mission can do without a database if it keeps the following habits:

1. Every closed anomaly ticket has a "lesson" field, even if the lesson is "none".
2. Every lesson becomes a change request or is explicitly rejected, with a reason.
3. Lessons are reviewed at each phase readiness review (Chapter 12) and before every rehearsal (Chapter 13).
4. At the end of the mission, the lessons are written up for the next team, and for the design team of the next spacecraft. *Concurrent Spacecraft Design* Chapter 18 closes the loop from operations back to design.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Why records | Evidence, trends, accountability; ECSS-E-ST-70C requires archives, trend analysis, periodic reports and anomaly reports tracked to closure |
| Two paths | Real-time telemetry is lossy; stored telemetry fills the gaps; the archive keeps both and de-duplicates |
| EOSAT-1 stores | Housekeeping 18 000 packets circular; event 2000, science 10 000, alarm 500 linear; images come down by large-data transfer with a checksum |
| Store length | With all eleven housekeeping reports on, the housekeeping store holds about 2.2 h (1.4 orbits); dump at least that often |
| Retrieval | A dump outside the pass empties the store and loses the data; raise the rate first; "archive minus live" measures what the link cost |
| Time | Analyse in on-board time corrected to UTC, never by reception or file time |
| Trending | Short-term with limit, eclipse and contact overlays; long-term as per-orbit statistics against a commissioning baseline; expect seasons |
| Reports | Pass report, DOR, periodic reports, anomaly investigation report; decisions first, data after; self-contained and sourced |
| Operations log | Written at the time; facts apart from interpretations; never erased; aligned with runner logs and command history |
| Anomaly tickets | Permanent ID; make safe, investigate, root cause, corrective action, verification, closure; ARB for serious anomalies; track recurrences |
| Lessons learned | Learned only when something changes; databases help less than attaching lessons to procedures, checklists, training and reviews |

---

## Problems

1. **Store length.** EOSAT-1 has its power report (every 1 s), attitude report (every 4 s) and platform report (every 8 s) enabled and nothing else. How long does its 18 000-packet housekeeping store hold? If a safe-mode episode prevents dumps for 6 hours, how much history is lost, and which part of it?

2. **Dump timing.** A time-tagged housekeeping dump is set for the predicted midpoint of a Troll pass. A manoeuvre the previous day has moved the pass 40 s later, and the store dump at the routine rate takes 4 minutes. Will data be lost? Describe two changes to the planning process that would prevent it.

3. **Linear store.** EOSAT-1's event store fills during a weekend in which an intermittent fault raises an event every 90 s. How long until the store is full, starting empty? Which events will the team see on Monday, and which will be lost? Propose a change to the on-board configuration or the operations plan.

4. **Trend design.** Design a long-term trend that would detect rising friction in one of EOSAT-1's reaction wheels. State the parameters, the statistic, the conditions under which it is computed, the baseline, and the threshold at which you would raise an anomaly ticket.

5. **Season or degradation?** Over three months, EOSAT-1's mean battery temperature per orbit has risen by 1.5 °C. Describe the analysis you would do to decide whether this is a seasonal effect or degradation, and the data you would need.

6. **Pass report.** Write the operator's narrative (three sentences) and the key numbers for a pass in which the start-up was nominal, the dump of one image stopped at 70 % when the link margin fell below 2 dB, and two commands were rejected because of a wrong argument.

7. **DOR summary.** Write the executive summary of a daily operations report for a day on which EOSAT-1 flew its standard plan, one imaging acquisition was refused because the detector did not reach its imaging temperature in time, and the minimum state of charge was 84 %.

8. **Log entries.** Rewrite the following log entries to the standard of §11.5: (a) "EPS weird, checked, OK now"; (b) "Sent the reset"; (c) "Battery voltage low in eclipse – probably heater stuck on – will look later".

9. **Ticket lifecycle.** An imaging acquisition fails three times in a week, each time with the capture refused because fine pointing was not reached. Take the anomaly through the lifecycle of Figure 11.2, proposing a plausible root cause, corrective action and verification, and state at which point the ticket may be closed.

10. **Lessons.** Read the 2012 NASA OIG report on the LLIS (reference 4). Propose three practices for a five-person CubeSat operations team that would avoid the problems the report found.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, Table 5-14, clauses 5.8.2.3 and 5.8.2.4, and Annex H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space product assurance — Nonconformance control system* (ECSS-Q-ST-10-09C Rev.1), ECSS Secretariat, ESA-ESTEC, 1 March 2018. [https://ecss.nl/standard/24183](https://ecss.nl/standard/24183)
3. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016, service 15. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
4. NASA Office of Inspector General, *Review of NASA's Lessons Learned Information System* (Report IG-12-012), NASA, 6 March 2012. [https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf](https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf)
5. NASA, *NASA Engineering Network Lessons Learned* (public dataset of the Lessons Learned Information System), data.gov catalogue entry; system at https://llis.nasa.gov/ (accessed November 2026). [https://catalog-beta.data.gov/dataset/nasa-engineering-network-lessons-learned](https://catalog-beta.data.gov/dataset/nasa-engineering-network-lessons-learned)
6. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapter 18.

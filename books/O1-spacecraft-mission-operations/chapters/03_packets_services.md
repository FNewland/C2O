# Chapter 3 — Packets, Services and the Life of a Telecommand

> **Recommended background.** ECSS-E-ST-70-41C (Telemetry and telecommand packet utilization), clauses 5 and 6; ECSS-E-ST-70-11C Rev.1 (Space segment operability), clauses 5.4, 5.5 and 5.7; CCSDS 133.0-B-2 (Space Packet Protocol); CCSDS 301.0-B-4 (Time Code Formats). This chapter builds on the space-link protocol stack introduced in the ground-segment chapter of *Concurrent Spacecraft Design* and on the EOSAT-1 subsystems and rate ladder of Chapter 2. The radio-frequency, modulation and channel-coding layers beneath the packets are the subject of *Signals from Orbit*; this chapter goes down only as far as the transfer frames an operator needs to recognise. The mission control system that builds, sends and verifies telecommands is described in Chapter 6.

Every exchange between the ground and EOSAT-1 is a packet. A telecommand is a packet the ground sends to ask the spacecraft to do something; a telemetry report is a packet the spacecraft sends to say what it did, what it saw or what state it is in. The Packet Utilisation Standard (PUS) of ECSS organises those packets into services, so that a request to switch a heater, a report of a battery voltage and a refusal to execute a command each have a defined form and a defined meaning. The mission control system writes the packets, and the operator reads their consequences on every pass: a verification report, an event, a failure code, a gap in a sequence count, a time stamp that looks wrong. This chapter gives the operator's view of that machinery. It explains space packets and, briefly, the frames that carry them; describes the PUS services EOSAT-1 implements and what an operator uses each for; follows one telecommand from the procedure step to the confirmation in telemetry; explains on-board time and how the ground correlates it with UTC; and compares the three ways EOSAT-1 can act without the ground.

## Learning objectives

By the end of this chapter, you will be able to:

1. Identify the fields of a space packet and of the PUS secondary headers that an operator uses, and interpret a gap in a packet sequence count
2. Select the PUS service and subtype for a given operational task on EOSAT-1, and recognise the mission-specific subtypes EOSAT-1 adds to ECSS-E-ST-70-41C
3. Trace a telecommand through its ground and on-board stages, and interpret each verification report and failure code it can produce
4. Calculate the offset between on-board and ground time from a time report, judge it against the expected drift, and decide whether to correct it
5. Compare ground procedures, time-tagged commands, on-board control procedures and event-action rules, and choose the right one for a task

---

## 3.1 Layers, and where the operator stands

Data between the ground and a spacecraft travel through a stack of layers, each doing one job. Figure 3.1 shows the stack for EOSAT-1.

<!-- FIG: Vertical protocol stack for EOSAT-1, top to bottom, with the operator's focus shaded: (1) Applications and PUS services (telecommands as requests, telemetry as reports: services 1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 15, 17, 18, 19, 20); (2) Space packets (CCSDS 133.0-B-2: primary header with APID and sequence count; PUS secondary header with service, subtype and on-board time); (3) Transfer frames (TM: CCSDS 132.0-B-3 frames of 1115 octets on virtual channels 0 real-time, 1 playback, 7 idle; TC: CCSDS 232.0-B-4 frames carried in CLTUs); (4) Synchronisation and channel coding (TM: attached sync marker, Reed-Solomon and convolutional coding, CCSDS 131.0-B-5; TC: BCH code blocks, CCSDS 231.0-B-4); (5) RF and modulation (S-band, BPSK/QPSK). A bracket on the right: layers 1-2 "this chapter", layer 3 "this chapter, briefly", layers 4-5 "Signals from Orbit". Data source: sim/configs/eosat1/manual/11_rf_simulation.md §4, subsystems/ttc.yaml, CCSDS documents named. House style. -->

![Figure 3.1](figures/out/fig_b2_03_1_link_layers.png)

**Figure 3.1** — The space-link layers for EOSAT-1. Operators work mostly at the top two layers, packets and services; they need to recognise the transfer frames and their virtual channels; the synchronisation, coding and radio layers below belong to *Signals from Orbit*.

Procedure steps are written in terms of services, and every check is made against the content of packets. The frame layer becomes visible mainly when something is wrong with it: frames failing their checks, a playback that looks real-time, a command radiated but never received. The layers below appear to the operator as a few numbers on the station display (lock, signal strength, bit-error rate).

*[Source: CCSDS 133.0-B-2 §2; CCSDS 132.0-B-3; CCSDS 232.0-B-4; *Concurrent Spacecraft Design*, Chapter 17 §17.3]*

---

## 3.2 Space packets

### 3.2.1 The primary header

Every telemetry report and every telecommand on EOSAT-1 is a CCSDS space packet. The Space Packet Protocol defines a six-octet primary header followed by a data field of 1 to 65 536 octets, so a packet is between 7 and 65 542 octets long. Four fields of the primary header matter to operators.

- **Packet type** says whether the packet is telemetry (from the spacecraft) or a telecommand (to the spacecraft).
- **Application process identifier (APID)**, 11 bits, names the on-board process that produced a report or must execute a command. EOSAT-1 uses one APID for its application software and a different one for its boot loader. The two are easy to tell apart on the ground, and an operator who sees beacon reports arriving from the boot-loader APID knows at once that the computer has rebooted.
- **Packet sequence count**, 14 bits, increases by one for each packet the source sends on that APID and wraps after 16 383. A jump in the count means packets were lost between the spacecraft and the ground, or were never generated. A reset to a low value means the source restarted.
- **Packet data length** gives the length of what follows.

*[Source: CCSDS 133.0-B-2, §4.1.2–§4.1.3 (packet structure, APID, packet sequence count)]*

The sequence count answers "did I miss anything?". A gap during a weak pass, with frames failing their checks, is a link problem; a gap with a clean link is a spacecraft problem, packets never generated or dropped on board. EOSAT-1 shows the second case if held at the 1 kbit/s rung with full housekeeping enabled: the backlog grows and the oldest packets are dropped (Chapter 2).

### 3.2.2 The PUS secondary header

After the primary header, a PUS packet carries a secondary header that says which service it belongs to and, for telemetry, when it was generated.

- In a **telemetry** packet the secondary header carries the PUS version, the **service type** and **message subtype**, and the **on-board time** at which the packet was generated. ECSS-E-ST-70-41C also provides a message type counter and a destination identifier.
- In a **telecommand** packet it carries the PUS version, the **acknowledgement flags**, the service type and subtype, and a source identifier. The four acknowledgement flags tell the spacecraft which verification reports the ground wants: successful acceptance, successful start, successful progress and successful completion. Failures are always reported.

EOSAT-1 uses a reduced form of both headers. Its telemetry header carries the PUS version, the service type, the subtype and a six-octet time stamp (four octets of whole seconds and two of fractions); its telecommand header carries the version, the service type and the subtype, and no time. EOSAT-1 returns acceptance, start and completion reports for every telecommand, and progress reports for commands that run in steps, whatever the ground requests. A mission is free to tailor the headers in this way, provided it declares what it does; an operator must know the tailoring, because it decides what the ground can and cannot see.

*[Source: ECSS-E-ST-70-41C, clauses 7.4.3 and 7.4.4 (telemetry and telecommand packet data fields, including the acknowledgement flags); sim/configs/eosat1/manual/12_time_and_clocks.md §3; sim/docs/PUS_SERVICE_REFERENCE.md (Service 1 lifecycle)]*

**Telecommands carry no time.** A telecommand executes when it is accepted. If the ground wants a command executed later, it wraps the command in a scheduling request of service 11 (§3.4.7), which carries the execution time.

**Every telemetry packet carries its generation time.** Stored telemetry depends on it. A housekeeping report played back three hours after it was generated carries the on-board time at which it was sampled, and the ground places it in the archive at that time, corrected to UTC (§3.6), not at the time it arrived.

---

## 3.3 Frames, at the level operators need

Packets do not travel alone. On the downlink they are packed into fixed-length **telemetry transfer frames**; on the uplink each telecommand is carried in a **telecommand transfer frame**, wrapped in a coded unit for transmission. Three features of the frame layer appear in operations.

**Virtual channels.** A downlink is divided into virtual channels, each with its own frame counter. EOSAT-1 uses virtual channel 0 for real-time telemetry, virtual channel 1 for the playback of stored telemetry, and virtual channel 7 for idle frames that fill the link when there is nothing to send. The virtual channel matters because a played-back packet is byte for byte the packet that was stored, so without it the ground could not tell a three-hour-old alarm from a new one. EOSAT-1's telemetry frames are 1115 octets long.

**Frame counters and checks.** Each frame carries a counter and an error-control field. Frames that fail their check, or a jump in the virtual-channel frame counter, tell the operator that data were lost on the link, not on board.

**Telecommand frame acceptance.** CCSDS defines a retransmission protocol for telecommand frames, the Communications Operation Procedure (COP-1). In its sequence-controlled service, the ground numbers each frame, the spacecraft reports which frame it expects next in a link control word carried in the downlink frames, and the ground resends anything not acknowledged; an expedited service sends frames once, without retransmission, for use when the normal service cannot work. COP-1 confirms that a frame reached the spacecraft's receiver; it does not say whether the command inside was accepted by the on-board software. That is the job of service 1 (§3.4.1). The EOSAT-1 simulator models the telecommand frame coding but not COP-1 retransmission, so in this book a telecommand that reaches the spacecraft is either accepted or refused at packet level.

*[Source: CCSDS 132.0-B-3 (virtual channels; operational control field); CCSDS 232.0-B-4 §2.2.2 (Type-A and Type-B services); CCSDS 232.1-B-2 §2.2 (sequence-controlled and expedited services; link control word); sim/configs/eosat1/manual/11_rf_simulation.md §4.1–§4.3]*

The coding beneath the frames, the attached synchronisation markers and Reed–Solomon, convolutional and BCH codes, determines how many bit errors the link can survive. The operator sees its effect as a bit-error rate and a frame-error count on the station display, and as the coding column of the rate ladder (Chapter 2). The rest is *Signals from Orbit*.

---

## 3.4 The Packet Utilisation Standard for operators

### 3.4.1 Services, requests and reports

ECSS-E-ST-70-41C organises everything a spacecraft does with the ground into **services**. Each service has a number and contains **message types**, identified by a subtype number. A message type sent by the ground is a **request** (a telecommand); a message type sent by the spacecraft is a **report** (telemetry). This book writes them as TC[s,st] and TM[s,st], where s is the service and st the subtype: TC[3,27] is the request for a one-shot housekeeping report, and TM[3,25] is the housekeeping report itself.

The standard defines more than twenty services and hundreds of message types, far more than any one spacecraft needs. A mission selects the services and the subtypes within them that it will implement, declares any extensions, and publishes the result. That selection is part of the operability definition of Chapter 1: ECSS-E-ST-70C asks the project to define the on-board services, with their requests and reports, as part of the operational interface between spacecraft and ground.

*[Source: ECSS-E-ST-70-41C, clauses 5 and 6; ECSS-E-ST-70C, clause 5.2.2.3 (definition of on-board mission operations services)]*

Table 3.1 lists the services EOSAT-1 implements and what an operator uses each for. EOSAT-1's telecommand database holds 220 telecommands across these services; 120 of them are functions of service 8.

**Table 3.1** — PUS services implemented by EOSAT-1, with the message types an operator meets.

| Service | ECSS name | What the operator uses it for | EOSAT-1 requests | EOSAT-1 reports |
|---|---|---|---|---|
| 1 | Request verification | Knowing whether each command was accepted, started, progressed and completed | — | TM[1,1]–TM[1,5], TM[1,7], TM[1,8] |
| 2 | Device access | Switching an individual device on or off below the subsystem functions (commissioning and contingency) | TC[2,1], TC[2,8] | TM[2,9] |
| 3 | Housekeeping | Periodic and on-demand subsystem status reports | TC[3,5], TC[3,6], TC[3,27], TC[3,31] | TM[3,25] |
| 5 | Event reporting | Autonomous reports of state changes and anomalies, by severity | TC[5,5], TC[5,6] | TM[5,1]–TM[5,4] |
| 6 | Memory management | Loading, dumping and checking on-board memory (software patches, tables) | TC[6,2], TC[6,5], TC[6,9] | TM[6,6], TM[6,10] |
| 8 | Function management | Executing a named on-board function: almost all subsystem commanding | TC[8,1] | — |
| 9 | Time management | Reading and setting the on-board clock | TC[9,128], TC[9,129] | TM[9,2] |
| 11 | Time-based scheduling | Loading commands for later execution at an on-board time | TC[11,1]–TC[11,5], TC[11,16] | TM[11,10], TM[11,128] |
| 12 | On-board monitoring | Limit checking on board, with reports when a limit is crossed | TC[12,1], TC[12,2], TC[12,5], TC[12,6], TC[12,8], TC[12,15], TC[12,16] | TM[12,9], TM[12,12] |
| 13 | Large packet transfer | Downloading image products in blocks (EOSAT-1's own scheme, Table 3.2) | TC[13,128], TC[13,130], TC[13,132], TC[13,133] | TM[13,129], TM[13,131], TM[13,134] |
| 15 | On-board storage and retrieval | Managing the packet stores and playing them back | TC[15,1], TC[15,2], TC[15,11], TC[15,12], TC[15,128] | TM[15,13] |
| 17 | Test | Checking the command path end to end | TC[17,1] | TM[17,2] |
| 18 | On-board control procedure | Starting, stopping and loading on-board procedures | TC[18,1]–TC[18,4], TC[18,8] | TM[18,9] |
| 19 | Event-action | Autonomous responses to events | TC[19,1], TC[19,2], TC[19,4], TC[19,5], TC[19,10] | TM[19,11] |
| 20 | Parameter management | Reading and setting individual parameters | TC[20,1], TC[20,3] | TM[20,2] |

*[Source: sim/docs/PUS_SERVICE_REFERENCE.md (service overview); sim/configs/eosat1/commands/tc_catalog.yaml (220 commands; 120 service 8 functions; numbering per ECSS-E-ST-70-41C); mcs/pus_services.yaml; ECSS-E-ST-70-41C, clause 6 (service names)]*

### 3.4.2 Mission-specific subtypes

EOSAT-1 uses the standard's numbers wherever the standard defines the request or report: TC[3,27] is the one-shot housekeeping request, TC[8,1] is "perform a function", TC[11,4] inserts an activity into the schedule and TC[20,1] reads a parameter, exactly as in ECSS-E-ST-70-41C. Where EOSAT-1 needs a capability the standard does not define, it uses a subtype of 128 or above, the range the standard leaves to missions. Table 3.2 lists them.

**Table 3.2** — EOSAT-1 mission-specific subtypes.

| Service | EOSAT-1 message types | Why the standard's types are not used |
|---|---|---|
| 9 | TC[9,128] sets the on-board clock; TC[9,129] requests one time report, answered by the standard TM[9,2] | The standard defines time reporting, including a request that sets the rate of time reports, but no request that sets the clock |
| 11 | TM[11,128] acknowledges an insert and returns the handle used to delete that one activity with TC[11,5] | The standard confirms an insert only through the verification reports of service 1 |
| 13 | TC[13,128] opens a ground-driven download session for a stored image; TC[13,130] requests one block, answered by TM[13,131]; TC[13,132] closes the session; TC[13,133] reports its progress; TM[13,129] and TM[13,134] answer the open and progress requests | The standard's service 13 splits one message too large for a packet into parts and sends them in sequence; it has no block request driven from the ground |
| 15 | TC[15,128] dumps a whole packet store and empties it | The standard's retrievals replay a store by time range or from a retrieval start point, and emptying a store is a separate request |

*[Source: commands/tc_catalog.yaml (header note on mission-specific subtypes); sim/docs/PUS_SERVICE_REFERENCE.md (service overview; services 9, 11, 13 and 15); ECSS-E-ST-70-41C, clauses 6 and 8 (message types of services 9, 11, 13 and 15)]*

Every mission tailors PUS. The standard is written as a menu: a mission picks the services and subtypes that its spacecraft needs, adds its own where the menu has nothing suitable, and simplifies the packet contents to what its computer and its link can afford. A small spacecraft leaves out most of the optional subtypes; a mission with an unusual payload adds services or subtypes of its own; and some missions keep the numbering of an older version of the standard or of a heritage platform, so that existing ground tools and procedures can be reused. The rule that makes tailoring safe is that it is declared: the mission's own service definition says which message types exist and what each one does, and the database, the displays and the cards are all built from it.

For the operator, this means learning each message type from the mission's own definition rather than from memory of the standard or of a previous mission. Numbers that look familiar may do something else, or nothing: on EOSAT-1, TC[11,3] resets the schedule, deleting every scheduled command and leaving the schedule disabled until TC[11,1] enables it again, and the database marks it as a caution command; a subtype the spacecraft does not implement, such as a number remembered from another mission, is refused at acceptance with TM[1,2] and does nothing at all. Cards, displays and databases must be built from the mission's own definition and checked against it.

### 3.4.3 Service 1: request verification

Service 1 is how the spacecraft tells the ground what happened to each telecommand. The standard defines four stages, each with a success and a failure report:

- **acceptance**: the command was received, checked and found valid (TM[1,1]), or rejected (TM[1,2]);
- **start of execution**: execution began (TM[1,3]) or could not begin (TM[1,4]);
- **progress**: a step of a multi-step execution completed (TM[1,5]) or failed (TM[1,6]);
- **completion**: execution finished (TM[1,7]) or failed (TM[1,8]).

Every report identifies the command it refers to by the command's APID and sequence count, so the ground can match each report to the command that caused it. Every failure report carries a failure code.

*[Source: ECSS-E-ST-70-41C, clause 6.1 (request verification) and clause 8.1 (message types TM[1,1]–TM[1,8])]*

EOSAT-1 uses a small, shared vocabulary of failure codes, the same on board and on the ground, so that the two cannot drift apart. Table 3.3 restates them.

**Table 3.3** — EOSAT-1 telecommand failure codes.

| Meaning | Typical cause |
|---|---|
| Generic failure or unknown service | A service the spacecraft does not implement |
| Unknown subtype | A subtype the service does not implement |
| Invalid parameter or data length | An argument out of range or a malformed command |
| Subsystem unpowered or unreachable | The target unit's power line is off, or its bus is down |
| Invalid in the current mode | A command not allowed in the present mode of the unit |
| Not permitted in the boot loader | Any command outside the boot-loader set while the computer is in the boot loader |
| Not permitted in the current state | A gate not met: an interlock, a rate-ladder gate, a phase gate |

*[Source: sim/docs/PUS_SERVICE_REFERENCE.md, Service 1 (failure codes and failure notice)]*

The last code covers many different gates, so the code alone does not tell the operator which one closed. EOSAT-1 therefore adds a short text reason to every failure report, in the optional failure-notice field the standard allows, and raises an event, COMMAND_REJECTED, carrying the command's identity, the code and the same reason. The rejection then appears in the event log and the alarm journal as well as against the command. The operator therefore reads the text reason, because the code alone is ambiguous. A design that reports only the code leaves the operator guessing; the design walk-through of *Concurrent Spacecraft Design* records exactly this gap as one of its findings for EOSat-3U.

The operability standard asks for more than reports: it requires that the execution of every telecommand can also be verified in housekeeping data that is generated whenever the command can be executed. A completion report says the software finished; housekeeping says the hardware did what was asked (§3.5).

*[Source: ECSS-E-ST-70-11C Rev.1, clause 5.5.4 (telecommand verification)]*

### 3.4.4 Service 3: housekeeping

Housekeeping reports are the spacecraft's routine statement of its own state. Each report has a structure, a fixed list of parameters, and is generated either periodically at a set collection interval or once on request.

EOSAT-1 defines eleven report structures: power every 1 s; attitude and attitude determination every 4 s; power management, platform, payload, radio, propulsion and GPS navigation every 8 s; thermal every 60 s; and the beacon every 30 s. Only the power report and the beacon are enabled when the application software boots; every other report is enabled by command during LEOP and commissioning. The default is deliberate: enabling a report is a commissioning step that proves the subsystem is alive and its telemetry is sane, and an operator who finds the attitude report missing after a reboot should first check whether it was re-enabled.

The operator enables and disables periodic reports, changes their interval and requests one-shot reports. The one-shot request, TC[3,27], is the most used command in the procedures: before a decision the card asks for a fresh report rather than trusting a value up to one interval old. Interval changes are made by NOM-005 and must be checked against every procedure that relies on the report, because a timeout written for an 8 s report fails if the report is slowed to 60 s.

*[Source: number log (Housekeeping); telemetry/hk_structures.yaml; simulation.yaml default_enabled_sids; ECSS-E-ST-70-41C, clause 6.3]*

### 3.4.5 Service 5: event reporting

Events are reports the spacecraft generates when something happens rather than on a schedule: a mode change, an eclipse entry, a limit crossed, a load shed, a command rejected, a reboot. The subtype of the event report is its severity: TM[5,1] informative, TM[5,2] low-severity anomaly, TM[5,3] medium and TM[5,4] high. The ground can disable and re-enable the generation of individual events with TC[5,6] and TC[5,5].

Events are the fastest way to learn what happened between passes, since high-severity events are also kept in an on-board alarm store, and they are what the spacecraft's own autonomy reacts to (§3.7.5). Disabling an event to suppress noise also disables every rule that would have reacted to it.

*[Source: ECSS-E-ST-70-41C, clause 6.5 and clause 8.5; sim/docs/PUS_SERVICE_REFERENCE.md, Services 5 and 15]*

### 3.4.6 Services 6, 8, 17 and 20: memory, functions, test and parameters

**Service 8, function management,** carries most commanding. A single request, TC[8,1], "perform a function", names an on-board function and its arguments. On EOSAT-1 there are 120 functions, from switching a power line to setting the attitude mode, deploying a wing, arming the propulsion or declaring the mission phase. Every subsystem command in Chapter 2 is a service 8 function. The database gives each a criticality (normal, caution or critical); Chapter 6 explains how the mission control system treats them.

**Service 6, memory management,** loads raw memory (TC[6,2]), dumps it (TC[6,5], answered by TM[6,6]) and checks it (TC[6,9], answered by TM[6,10]), for software patches and tables (NOM-006); EOSAT-1 refuses loads outside regions declared writable. A critical load is verified before it is activated: load, checksum, compare with the ground copy, then switch.

**Service 17, test,** has one request on EOSAT-1, the are-you-alive test TC[17,1], answered by TM[17,2], which carries only its time stamp. Its arrival proves the whole chain, ground to computer and back, without changing anything on board; it opens many passes and every link-recovery card.

**Service 20, parameter management,** reads (TC[20,1], answered by TM[20,2]) and sets (TC[20,3]) individual parameters: a read gives a value that is in no housekeeping report, or a fresh one; a set changes a gain, threshold or calibration directly and is always done from a card.

*[Source: commands/tc_catalog.yaml; sim/docs/PUS_SERVICE_REFERENCE.md, Services 6, 8, 17 and 20; ECSS-E-ST-70-11C Rev.1, clause 5.5.2 (separate execute command for critical loads); ECSS-E-ST-70-41C, clauses 6.6, 6.8, 6.17 and 6.20]*

### 3.4.7 Service 11: time-based scheduling

Service 11 lets the ground load telecommands into an on-board schedule for later execution. An insert request, TC[11,4], carries an execution time in on-board time and the complete telecommand to be released; EOSAT-1 acknowledges each insert with TM[11,128], which returns a handle the ground can use to delete that one command later (TC[11,5]). When the time arrives, the stored command is dispatched exactly as if it had just arrived from the ground, passes the same acceptance checks and produces its own verification reports. The ground can delete one command, disable and enable the schedule, reset it (TC[11,3], which deletes every command and leaves the schedule disabled) and request a report of its contents (TC[11,16], answered by TM[11,10]).

Three properties of the schedule shape its use.

- **It runs on the on-board clock.** A command tagged for 14:00:00 executes when the spacecraft believes it is 14:00:00. If the clock is 40 s fast, the command executes 40 s early (§3.6.5).
- **It cannot make decisions.** A time-tagged command cannot check telemetry or wait for a GO. When a ground procedure is converted to a schedule, its telemetry checks and hold points are dropped, and the EOSAT-1 tools warn when they do it.
- **It executes whether or not anyone is listening.** A dump of a packet store scheduled for a time outside a contact still empties the store; the packets are transmitted to nobody and lost.

Chapter 8 shows how the planner builds and uploads schedules.

*[Source: ECSS-E-ST-70-41C, clause 6.11; sim/docs/PUS_SERVICE_REFERENCE.md, Services 11 and 15; manual/12_time_and_clocks.md §10]*

### 3.4.8 Service 12: on-board monitoring

Service 12 checks parameters against limits on board, every processing cycle, whether or not the ground is in contact. When a monitored parameter crosses into violation the spacecraft emits a check-transition report (TM[12,12]) and an event; when it returns, another check-transition report, marked as a return to nominal, and another event. Reports are made only on the transition, so a parameter that stays out of limits for an hour produces one report.

EOSAT-1 carries 41 monitoring definitions, 30 at warning severity and 11 at alarm severity, covering battery state of charge, bus voltage, wheel speeds, momentum, pointing error, temperatures, link margin and more. A definition can check that a value stays inside a band (an absolute check) or that its change between samples stays inside a band (a delta check). A definition can also require several consecutive violations before reporting, to reject noise, and can carry a validity condition so that it is checked only when it makes sense: the focal-plane temperature limits, for example, are checked only while the payload is powered or the cooler is running. A monitor whose validity condition is false is skipped and reports no violation.

The ground can enable and disable monitoring as a whole or per definition, add and delete definitions and request a report. Disabling a monitor also silences every event-action rule that depends on it. Commissioning card COM-008 configures and verifies the fault protection; afterwards, a change to a monitor is controlled like a procedure change. On-board limits protect the spacecraft when the ground is absent; ground limits warn the operator when it is present (Chapter 6). On EOSAT-1 they are aligned where it matters: the bus-voltage warning on board and the yellow limit on the ground both sit at 28.4 V.

*[Source: monitoring/s12_definitions.yaml (41 definitions: 30 WARNING, 11 ALARM; repetition and validity options); sim/docs/PUS_SERVICE_REFERENCE.md, Service 12; number log (bus-voltage limits); ECSS-E-ST-70-41C, clause 6.12]*

### 3.4.9 Service 15: on-board storage and retrieval

Between passes the spacecraft records its telemetry so that the ground can retrieve it. EOSAT-1 has four packet stores: a circular housekeeping store, which overwrites its oldest packets when full; an event store; a science store for other telemetry; and an alarm store for high-severity events. The three linear stores stop recording when full and set an overflow flag.

The operator enables and disables recording in a store, dumps a store (TC[15,128]), empties it and requests the status of all stores (TC[15,12], answered by TM[15,13]). A dump is released at the active rung of the rate ladder: at 16 kbit/s on LOW, eight times faster on HIGH. EOSAT-1 empties the store automatically once the dump is complete. A dump started at LOW when HIGH was intended therefore takes eight times as long and may not finish before LOS, and a dump released when the downlink is not active, because the pass ended or because it was scheduled outside a contact, loses the packets, since the store is emptied regardless.

Image products are handled separately, in the 20 000 MB image store, and are downloaded block by block with service 13 (Chapter 8).

*[Source: mcs/pus_services.yaml s15 stores; sim/docs/PUS_SERVICE_REFERENCE.md, Service 15; ECSS-E-ST-70-41C, clause 6.15]*

### 3.4.10 Services 18 and 19: on-board procedures and event-action

These two services, together with service 11, give the spacecraft its ability to act without the ground. §3.7 compares them; this section describes each.

**Service 18, on-board control procedures (OBCPs),** stores short programs on board and runs them on command. On EOSAT-1 an OBCP is an ordered list of steps, each a complete telecommand with a delay relative to the previous step; up to 16 procedures of up to 32 steps can be held. Four are loaded at boot: pass preparation (transmitter line on, amplifier on, antenna deployment, beacon mode off, telemetry rate set, transmitter on), safe-mode entry (power-subsystem safe mode, payload off and unpowered, cooler off, attitude to COARSE_SUN), payload check-out and an orbit manoeuvre sequence. The ground starts (TC[18,3]) and stops (TC[18,4]) procedures, loads (TC[18,1]) and deletes (TC[18,2]) them, and requests their status.

**Service 19, event-action,** links an event to an action. Each EOSAT-1 rule names a trigger, either an event or a monitored parameter crossing its limit, and an action, which is exactly one on-board function with no arguments beyond those stored with the rule. EOSAT-1 carries 30 rules, 29 of them enabled. They include switching the payload off on a battery critical event, desaturating the wheels on momentum saturation, switching to the second star tracker when the first is blinded, disabling a wheel that overspeeds, switching transponders after 24 hours without a command, aborting a burn on a large attitude error, and disarming the propulsion on any safe-mode entry. The ground adds, deletes, enables and disables rules and requests a report of them. While the computer is in the boot loader, no rule may reboot the computer, switch computers or boot the application: the spacecraft cannot do those things behind the operator's back.

*[Source: obcp/01–04 (four boot procedures); mcs/pus_services.yaml s18 limits; monitoring/s19_rules.yaml (30 rules, 29 enabled); sim/docs/OBCP_GUIDE.md §1–§3; sim/docs/PUS_SERVICE_REFERENCE.md, Service 19; ECSS-E-ST-70-41C, clauses 6.18 and 6.19]*

---

## 3.5 The life of a telecommand

The services become concrete when a single command is followed from start to finish. The example is a step from the data downlink card, NOM-003: raise the telemetry rate to HIGH before dumping the stored data. On EOSAT-1 that is the function TTC_SET_DATA_RATE, sent as TC[8,1], with the argument for the high rate.

<!-- FIG: Sequence diagram with five lifelines: Card / operator; Mission control system; Ground station; Spacecraft receiver and computer; Spacecraft radio (TT&C). Messages in order: (1) card step read, GO requested and given on the voice loop; (2) MCS builds TC[8,1] TTC_SET_DATA_RATE(high) from the database: argument check, criticality, console authority; (3) released to station; (4) uplinked at 4 kbit/s (CLTU), light time a few ms; (5) on board: packet checks (length, CRC, service and subtype, boot-loader set, power gate) -> TM[1,1] accepted, or TM[1,2] with failure code and reason; (6) TM[1,3] execution started; (7) function executes: gate check antenna deployed? downlink mode on? -> TM[1,7] completed, or TM[1,8] failed "not permitted in current state" + notice naming the open gate, plus event COMMAND_REJECTED; (8) transmitter hold re-armed for 300 s; (9) next radio housekeeping report (8 s) shows active rung HIGH; operator verifies; (10) MCS logs each stage with ground and on-board time. Annotate the waits: verification timeout; housekeeping period. Data source: sim/docs/PUS_SERVICE_REFERENCE.md (Service 1; TTC_SET_DATA_RATE and its gates), simulation.yaml ttc.auto_tx_hold_s, number log (TC uplink rate; HK intervals). House style. -->

![Figure 3.2](figures/out/fig_b2_03_2_tc_life.png)

**Figure 3.2** — The life of a telecommand on EOSAT-1, from the card step to the confirmation in housekeeping. Every on-board stage produces a verification report; the effect is confirmed only when the next housekeeping report shows it.

### 3.5.1 On the ground: before it is sent

The step begins on the voice loop: the radio operator announces it and requests a GO, and the Flight Director gives it (Chapter 5). The mission control system builds the command from its database, checking the argument range, the console's authority over radio functions and the command's criticality, and for this command it warns if HIGH is commanded below 10° of station elevation. These checks catch errors earlier, and more clearly, than the spacecraft would.

### 3.5.2 Through the station

The command is released to the station, framed, coded and radiated at 4 kbit/s. At 513 km the one-way light time is a few milliseconds, between about 3 ms at the zenith and 22 ms at the mask, so the delay a controller notices comes from processing and telemetry cadence, and propagation adds almost nothing. If the station or the link has failed, nothing comes back, and the operator must decide whether the command reached the spacecraft. The telecommand counters in housekeeping, which count commands received, executed and rejected on board, answer that question on the next report.

*[Source: number log (TC uplink rate); procedures/nominal/clock_sync.md, Step 1 (one-way light time 3–22 ms)]*

### 3.5.3 On board: acceptance

The computer extracts the packet and checks it: length, checksum, a service and subtype it implements, a function that exists, arguments that decode. If the computer is in the boot loader it also checks the command against the boot-loader set, and for a subsystem function it checks that the subsystem is powered and reachable on the bus. A command that fails any check is rejected with TM[1,2], a failure code and a reason, and goes no further. A command that passes is accepted with TM[1,1].

The operability standard requires that an invalid command fail at acceptance and not be distributed further. A TM[1,1] therefore says that the command was well formed and permitted in the present state.

*[Source: ECSS-E-ST-70-11C Rev.1, clause 5.5.4; sim/docs/PUS_SERVICE_REFERENCE.md, Service 1]*

### 3.5.4 On board: execution

The function starts (TM[1,3]) and, for this function, checks its own gates. HIGH is refused unless the antenna is deployed and the spacecraft is in downlink mode. If a gate is closed the command fails with TM[1,8], the code "not permitted in the current state" and a reason that names the gate, and a COMMAND_REJECTED event is raised. If the gates are open, the rate changes and the command completes with TM[1,7].

A side effect follows every accepted command: the spacecraft re-arms its automatic transmitter hold for another 300 s, so the downlink stays up while commanding continues.

### 3.5.5 Back on the ground: verification

A completion report is not the end of the step. TM[1,7] says only that the software executed the function, which does not prove that the transmitter is radiating at 128 kbit/s. The card's verification for this step reads the active rung in the next radio housekeeping report, which arrives within 8 s, and checks that it reads HIGH. Only then does the operator call the step complete.

Chapter 2 explained why that check matters: the commanded rung and the active rung can differ, and a display that shows only the commanded rung reports success while the link runs at an eighth of the expected speed. The general rule, which Chapter 7 builds into every card, is that every step that sends a command names the telemetry that verifies it, a timeout and the response if the verification does not come.

### 3.5.6 Reading the failures

Each failure point tells the operator something different, and the response differs too.

- **No report at all** within the timeout: the command may not have reached the spacecraft. Check the station and the link first, and the on-board telecommand counters on the next report. Do not resend blindly: if the command did execute and only the report was lost, resending a non-idempotent command, a step in a counter or a relative slew, does it twice.
- **Rejected at acceptance (TM[1,2]):** the spacecraft refused the command as malformed or not permitted. Resending the same command will be rejected again. Read the reason and fix the cause: wrong mode, unpowered unit, boot loader.
- **Failed at execution (TM[1,4] or TM[1,8]):** the spacecraft tried and could not. If the reason names a gate, open the gate (for example, enable downlink mode) and resend as the card directs. If it does not, treat it as an anomaly: call it out and follow the card for telecommand rejection, CTG-030.
- **Completed (TM[1,7]) but no effect in housekeeping:** the software did its part and the hardware did not respond. This is the most serious case, because it points to a unit or a harness fault rather than a procedural error.

*[Source: procedures/procedure_index.yaml (CTG-030); sim/docs/PUS_SERVICE_REFERENCE.md (failure notice and COMMAND_REJECTED event)]*

---

## 3.6 On-board time

### 3.6.1 Two clocks

EOSAT-1 operations involve two clocks that can disagree. **Ground time** is UTC, held by the ground segment's time reference and disciplined to an external standard; every display, log, plan and archive entry on the ground uses it. **On-board time** is the computer's own clock; the spacecraft stamps every packet it generates with it, and the on-board schedule fires on it. A third quantity, **mission elapsed time**, is computed on the ground from ground time and the mission epoch.

Correlating the two clocks is an operations task, because nothing else does it. ECSS-E-ST-70-41C notes that the ground correlates the reported spacecraft time with UTC so that it can reconstitute the time of any on-board event; ECSS-E-ST-70-11C requires the spacecraft to provide timing information that keeps that correlation within a specified accuracy, and to allow the ground to set the on-board time by telecommand.

*[Source: manual/12_time_and_clocks.md §1–§2; ECSS-E-ST-70-41C, clause 6.9.1; ECSS-E-ST-70-11C Rev.1, clause 5.4]*

### 3.6.2 The time code

On-board time travels in a CCSDS Unsegmented Time Code (CUC): a binary count of seconds and fractions of a second since an epoch. The CCSDS time-code standard recommends an epoch of 1 January 1958 in International Atomic Time; a code using that epoch can be interpreted with no further information. A mission may instead define its own epoch, at the cost of the reader needing to know it.

EOSAT-1 uses its own epoch: J2000, 1 January 2000 at 12:00:00 UTC. Its code has four octets of whole seconds and two octets of fractions, giving a resolution of 1/65 536 s, about 15 µs. The epoch is declared once in the mission configuration and used by every ground tool.

*[Source: CCSDS 301.0-B-4, §3.2 (CUC, Level 1 and Level 2 epochs); mission.yaml time_epoch; manual/12_time_and_clocks.md §3]*

### 3.6.3 How the spacecraft knows the time

EOSAT-1 telemeters not only its clock but also how it believes it knows the time. The time-reference parameter (obdh.time_ref) takes one of four values, and the operator reads it before reading the clock.

**Table 3.4** — EOSAT-1 on-board time reference states.

| State | Meaning | Does the clock drift? |
|---|---|---|
| NONE | Never set since the last boot-loader reset; counting from the epoch, so it believes it is January 2000 | Yes |
| GROUND | Last set by a ground telecommand | Yes |
| GPS | Held to true time by the GPS receiver, with a good fix | No |
| HOLDOVER | Was GPS-disciplined; the fix has been lost | Yes, from where it was |

*[Source: manual/12_time_and_clocks.md §4]*

A companion parameter gives the time since the last successful synchronisation, with a ground limit of yellow at 12 hours and red at 24 hours.

The oscillator is a temperature-compensated crystal with a nominal drift of 12 parts per million, with a spread of about 4 ppm from unit to unit: the clock gains about one second a day. A degraded oscillator, of the order of 500 ppm, would gain about 43 s a day, visible within a shift. Because drift is a rate, an offset must always be judged against the time since synchronisation: 3 s three days after a sync is a healthy clock; 3 s ten minutes after a sync is not.

*[Source: subsystems/obdh.yaml (clock_drift_ppm_nominal 12.0, clock_drift_sigma_ppm 4.0, clock_drift_failure_ppm 500.0); manual/12_time_and_clocks.md §4–§5]*

### 3.6.4 Correlating and correcting

The clock synchronisation card, NOM-008, measures and corrects the offset. It requests a fresh platform report and an explicit time report (TM[9,2]), records the on-board time and the ground time at which the report was received, and computes

$$\Delta t = T_{\text{obc}} - \left(T_{\text{ground}} - \tau\right),$$

where $T_{\text{obc}}$ is the on-board time in the report, $T_{\text{ground}}$ the ground time at reception and $\tau$ the one-way light time. A positive $\Delta t$ means the on-board clock is fast, so time-tagged commands fire early. The implied drift rate is $\Delta t$ divided by the time since the last synchronisation.

On EOSAT-1, $\tau$ is at most about 22 ms, negligible against the card's tolerance: an offset below 1 s needs no correction; an offset between 1 and 10 s is corrected by setting the clock with TC[9,128]; an offset of 10 s or more is anomalous for a clock synchronised in the current shift, and the team stops to find out why. The two routes by which the clock reaches the ground, the time report and the clock parameter in the platform report, are compared: a disagreement larger than the platform report interval means the two are reporting different things, which is a different fault from the clock being wrong.

*[Source: procedures/nominal/clock_sync.md (NOM-008), Steps 1–2; manual/12_time_and_clocks.md §9]*

There are two ways to correct the clock, and they leave the spacecraft in different states.

**Table 3.5** — Setting the EOSAT-1 clock from the ground and from GPS.

| | Ground set (TC[9,128]) | GPS synchronisation (a service 8 function) |
|---|---|---|
| Source of truth | The ground clock, corrected by the operator for light time and processing delay | The spacecraft's own GPS receiver |
| Resulting time reference | GROUND | GPS, falling to HOLDOVER if the fix is lost |
| Drift afterwards | Continues at the oscillator's rate | None while the fix holds |
| Precondition | Application software running | Application software running and a three-dimensional GPS fix |
| Side effect | An event reporting the size of the jump | An event reporting the jump; a jump above 5 s drops the attitude subsystem to SAFE_BOOT |

*[Source: manual/12_time_and_clocks.md §6–§7]*

Every clock step of more than 1 s raises an event carrying the signed size of the jump, so the archive always records how far out the clock was.

### 3.6.5 Why time matters to operators

Time errors propagate in three ways.

**Time-tagged commands fire on the on-board clock.** The planner works in UTC; when a plan is uploaded, the mission control system converts each execution time to an on-board time tag using the current correlation. If the clock then drifts before the command fires, the command fires early by the amount the clock is fast, or late by the amount it is slow. The planner deliberately does not pre-compensate for a wrong clock, because bending the plan around the error would hide the reason to fix it. The remedy is to synchronise the clock before the plan matters.

**Reboots reset the clock.** After every boot-loader reset EOSAT-1's clock restarts at the epoch, the time reference returns to NONE, and the time since synchronisation reads "never". Booting the application does not restore the time. A clock reading a date in 2000 therefore means that the computer has rebooted and has not yet been synchronised; the time code itself is working. LEOP's time synchronisation card, LEOP-006, exists for exactly this reason, and every reboot recovery ends with a synchronisation. A time tag computed while the clock reads 2000 may lie decades in the spacecraft's future and never fire. The operability standard asks for on-board time that increases monotonically across all modes and never wraps; EOSAT-1's reset to the epoch is a simplification a flight design would avoid, and it makes the reboot case impossible to miss in training.

**Attitude depends on time.** A large clock step invalidates the attitude solution, which is computed against the clock. On EOSAT-1 a GPS synchronisation with a jump of more than 5 s forces the attitude subsystem to SAFE_BOOT; CTG-027 handles the recovery. A time correction is therefore planned outside imaging and outside any scheduled command, and NOM-008 lists both as preconditions.

*[Source: manual/12_time_and_clocks.md §7, §8, §10; procedures/nominal/clock_sync.md (prerequisites); ECSS-E-ST-70-11C Rev.1, clause 5.4 (monotonic, non-wrapping on-board time)]*

<!-- FIG: Time-correlation diagram. Horizontal axis: ground UTC over three days. Vertical axis: on-board time minus UTC (seconds). Plot (schematic): a sawtooth for a GROUND-referenced clock drifting at +12 ppm (about +1 s/day) and stepped back to zero by TC[9,128] at each NOM-008; a flat line at zero during a GPS-disciplined interval; a HOLDOVER segment where drift resumes after fix loss; a reboot event where the offset drops to minus about 26 years (drawn with an axis break) and time_ref returns to NONE, followed by a LEOP-006/NOM-008 resynchronisation. Mark the 1 s correction threshold and 10 s anomaly threshold of NOM-008 as horizontal bands. Data source: subsystems/obdh.yaml clock parameters; manual/12_time_and_clocks.md; procedures/nominal/clock_sync.md. House style. -->

![Figure 3.3](figures/out/fig_b2_03_3_clock_offset.png)

**Figure 3.3** — The EOSAT-1 clock offset over time (schematic). A ground-set clock drifts at about one second a day and is stepped back by each clock synchronisation; a GPS-disciplined clock holds zero until the fix is lost; a reboot resets the clock to its epoch until it is synchronised again.

---

## 3.7 On-board automation and ground automation

An operations team can make the spacecraft act in four ways: from the ground in real time, from the on-board schedule, through an on-board procedure, or through an event-action rule. ECSS-E-ST-70-11C's autonomy levels (Chapter 1) are built from these: real-time ground control is level E1, the on-board schedule level E2, and event-based actions with on-board procedures level E3. Choosing among them is one of the commonest design decisions in operations.

### 3.7.1 The four mechanisms compared

**Table 3.6** — Four ways to make EOSAT-1 act.

| | Ground procedure | Time-tagged command (service 11) | On-board control procedure (service 18) | Event-action rule (service 19) |
|---|---|---|---|---|
| Where it runs | Mission control system | On board | On board | On board |
| Needs contact while running | Yes, for every step | No | No | No |
| What starts it | An operator | An on-board time | A command (sent live or time-tagged) | An event or a monitor crossing |
| What it can do | Any sequence, with telemetry checks, holds and branches | One command at one time | A fixed sequence of commands with relative delays | One function with stored arguments |
| Can it check telemetry or branch | Yes | No | No | Only through its trigger |
| How fast | Minutes, and only during a pass | At the second | Seconds | Within a processing cycle |
| EOSAT-1 capacity | Unlimited | Configured on the ground | 16 procedures of 32 steps | 30 rules (29 enabled) |
| Typical EOSAT-1 use | LEOP, commissioning, contingencies, anything new | Imaging and dumps planned for the next orbits | Pass preparation; safe-mode entry; manoeuvre sequence | Protection: load shed, wheel overspeed, star-tracker swap, burn abort, transponder swap |

*[Source: sim/docs/OBCP_GUIDE.md (capability table and §6 limitations); sim/docs/PUS_SERVICE_REFERENCE.md, Services 11, 18 and 19; mcs/pus_services.yaml; monitoring/s19_rules.yaml]*

### 3.7.2 Ground procedures

A ground procedure can send, verify, wait, hold for a GO and branch on telemetry, but needs the link for every step. It is the right tool whenever the team must see each effect before the next step, which covers LEOP, most of commissioning, every contingency and anything not flown before (Chapter 7).

### 3.7.3 Time-tagged commands

The schedule is the workhorse of routine operations: imaging and downlink are planned on the ground, uploaded on one pass and executed over the following orbits (Chapter 8). Being simple, it cannot react to telemetry. "Set fine pointing; wait until the mode reads FINE_POINT; start imaging" becomes three commands at three times, and if fine pointing is late the imaging command executes anyway. It depends on the clock, and it does not care whether anyone is listening.

### 3.7.4 On-board control procedures

An OBCP runs a sequence on board, after loss of signal if need be. On EOSAT-1 each step is a complete telecommand with a delay, and every step passes the same acceptance checks as a command from the ground, with the same verification reports, so an OBCP can do nothing an operator could not. If a step is rejected, the procedure stops there and runs none of the later steps. Its event reports name the procedure, so a self-generated command is never mistaken for a ground command.

EOSAT-1's OBCPs are deliberately limited: a procedure is a linear, timed sequence with no conditions, no loops and no "wait until". The orbit-manoeuvre procedure shows what that means. It switches on the propulsion line and the iodine reservoir heater, waits a fixed 840 s, hands the heater to its thermostat, and 120 s later loads the arc, arms and fires. It does not check the reservoir temperature; if the reservoir is not warm enough at the end of the wait, the arming interlock refuses, the step fails and the procedure stops. The protection comes from the arming interlock. The ECSS standard for on-board control procedures allows far richer languages, with conditions and branching, and some missions use them; the price is that an on-board procedure with logic must be validated as carefully as flight software (Chapter 7).

*[Source: obcp/04_orbit_manoeuvre.yaml; sim/docs/OBCP_GUIDE.md §3 and §6; ECSS-E-ST-70-01C (scope); subsystems/prop.yaml interlocks]*

### 3.7.5 Event-action rules

An event-action rule is the fastest and simplest of the four: when the trigger occurs, the action is taken, within a processing cycle, with no one in the loop. It is the right tool for protection: things that must happen at once, whose correct response is known in advance, and which are safe to do even if the trigger was false. Switching the payload off on a battery-critical event is the model case: it is fast, it is always safe, and the cost of a false trigger is only a lost image.

Rules are also the easiest automation to get wrong, because their effect is invisible until the trigger fires. Each must be checked for what it does at the worst moment (during a burn, a dump or a test), and rules that would interfere with a planned activity are disabled for it and re-enabled after, by card. EOSAT-1's rule that disarms the propulsion on any safe-mode entry is designed with that in mind.

### 3.7.6 Choosing

Four questions decide where an activity belongs.

1. **Must it happen when no station is in view?** If yes, it must be on board: schedule, OBCP or rule.
2. **Does it need a decision based on telemetry?** If yes and the decision is complex or new, it belongs on the ground. If it is a simple protective reflex, it can be a rule.
3. **Is it a sequence or a single action?** A single action at a known time goes on the schedule; a fixed sequence that must run together goes in an OBCP; a single reflex goes in a rule.
4. **What happens if it runs at the wrong moment?** If the answer is "the mission is lost", it needs a person in the loop or an interlock on board, or both.

Most EOSAT-1 activities combine the mechanisms. A routine downlink is planned on the ground, uploaded as time-tagged commands that start the pass-preparation OBCP before acquisition, verified by the ground during the pass, and protected throughout by event-action rules that would drop the transmitter if the amplifier overheated.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Layers | Operators work at packets and services; they recognise frames and virtual channels; coding and radio belong to *Signals from Orbit* |
| Space packets | Six-octet primary header; the APID names the source (EOSAT-1's boot loader has its own); a gap in the 14-bit sequence count means lost or ungenerated packets |
| PUS headers | Telemetry carries service, subtype and generation time; telecommands carry service, subtype and acknowledgement flags but no time; EOSAT-1 tailors both |
| Services | EOSAT-1 implements 15 services and 220 telecommands; service 8 carries most commanding; numbering follows ECSS-E-ST-70-41C, with mission-specific subtypes (128 and above) where the standard has no equivalent; cards and displays follow the mission's own definition |
| Verification | Acceptance, start, progress, completion, each with a success or failure report; failure reports carry a code and a reason; completion is not success until housekeeping confirms the effect |
| Time | CUC seconds since J2000 with 1/65 536 s resolution; time reference NONE, GROUND, GPS or HOLDOVER; drift about 1 s per day; reboots reset the clock; time tags fire on the on-board clock; large GPS jumps drop the attitude subsystem to SAFE_BOOT |
| Automation | Ground procedures decide; the schedule executes at a time; OBCPs run fixed sequences; event-action rules react; interlocks, not sequences, protect the spacecraft |

---

## Problems

1. **Sequence counts.** During a pass the mission control system reports a gap of 37 packets in the application APID's sequence count, while every frame passed its check and the virtual-channel frame counter showed no gap. Where were the packets lost, and what on-board conditions could explain it? What telemetry would you request to decide?

2. **Choosing the message.** For each task, give the EOSAT-1 service and subtype and say whether it is a request or a report: (a) get a fresh power report before a GO/NO-GO; (b) read a parameter that is in no housekeeping report; (c) remove one command from the on-board schedule; (d) confirm that a monitoring definition was added; (e) check that the command path works without changing anything on board; (f) find out which on-board procedures are loaded.

3. **Standard versus mission.** A new controller, who learned PUS on a heritage mission with its own numbering, writes a card step "TC[11,11] — delete all scheduled commands" and another "TC[9,1] — set the on-board clock". Using Tables 3.1 and 3.2, give the EOSAT-1 message type for each intent, explain what the spacecraft would do with the controller's numbers and the consequence for the plan and the clock, and name the two checks in the procedure-validation process (Chapter 7) that should catch the errors.

4. **Failure reports.** For each sequence of reports, state what happened and what the operator should do: (a) TM[1,1], TM[1,3], TM[1,7], and the next housekeeping report shows no change; (b) TM[1,2] with "not permitted in the boot loader"; (c) TM[1,1], TM[1,3], TM[1,8] with "not permitted in the current state: downlink mode off"; (d) nothing, and the next platform report shows the received-command counter one higher than before and the executed counter unchanged.

5. **Housekeeping and timeouts.** A card verifies a heater state in the thermal report with a timeout of 30 s. The thermal report is generated every 60 s. What is wrong with the card, and how would you fix it without changing the report interval? What changes if NOM-005 later slows the platform report from 8 s to 32 s?

6. **Clock correction.** A time report gives an on-board time of 849 600 042.375 s since J2000; the ground time at reception, in the same scale, is 849 600 039.900 s; the one-way light time is 12 ms; the time since synchronisation is 2.5 days. Compute the offset and the implied drift rate. Is the clock healthy? What does NOM-008 direct you to do? If the next plan contains a dump tagged to start 30 s after AOS, when will it actually start if no correction is made?

7. **After a reboot.** EOSAT-1 rebooted between passes. List, in order, the telemetry you would read at AOS to establish what happened, and the sequence of actions needed before the next time-tagged imaging command can be trusted. Why must the attitude subsystem be considered when choosing between a ground set and a GPS synchronisation?

8. **Where does it belong?** For each activity, choose ground procedure, time-tagged command, OBCP or event-action rule, and justify your choice with the four questions of §3.7.6: (a) switch the payload off if the focal plane overheats; (b) a payload calibration sequence of six commands that must run over the Pacific, far from any station; (c) the first switch-on of the redundant transponder; (d) start an image capture at a target crossing time; (e) prepare the transmitter, antenna and rate two minutes before AOS.

9. **Back to EOSat-3U.** EOSat-3U's design in *Concurrent Spacecraft Design* uses time-tagged commands for its imaging card. List which of the EOSAT-1 services of Table 3.1 a minimal EOSat-3U would need, which it could omit, and what each omission costs the operator. Pay particular attention to services 1, 12, 15 and 19.

---

## References

1. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016, clauses 5–8. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 October 2025, clauses 5.4, 5.5 and 5.7. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.2.2.3. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
4. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
5. CCSDS, *Space Packet Protocol* (CCSDS 133.0-B-2), Blue Book, Issue 2, June 2020. [https://ccsds.org/Pubs/133x0b2e2.pdf](https://ccsds.org/Pubs/133x0b2e2.pdf)
6. CCSDS, *TM Space Data Link Protocol* (CCSDS 132.0-B-3), Blue Book, Issue 3, October 2021. [https://ccsds.org/Pubs/132x0b3.pdf](https://ccsds.org/Pubs/132x0b3.pdf)
7. CCSDS, *TC Space Data Link Protocol* (CCSDS 232.0-B-4), Blue Book, Issue 4, October 2021. [https://ccsds.org/Pubs/232x0b4e1c1.pdf](https://ccsds.org/Pubs/232x0b4e1c1.pdf)
8. CCSDS, *Communications Operation Procedure-1* (CCSDS 232.1-B-2), Blue Book, Issue 2, September 2010. [https://ccsds.org/Pubs/232x1b2e2c1.pdf](https://ccsds.org/Pubs/232x1b2e2c1.pdf)
9. CCSDS, *TM Synchronization and Channel Coding* (CCSDS 131.0-B-5), Blue Book, Issue 5, September 2023. [https://ccsds.org/Pubs/131x0b5.pdf](https://ccsds.org/Pubs/131x0b5.pdf)
10. CCSDS, *TC Synchronization and Channel Coding* (CCSDS 231.0-B-4), Blue Book, Issue 4, July 2021. [https://ccsds.org/Pubs/231x0b4e1.pdf](https://ccsds.org/Pubs/231x0b4e1.pdf)
11. CCSDS, *Time Code Formats* (CCSDS 301.0-B-4), Blue Book, Issue 4, November 2010. [https://ccsds.org/Pubs/301x0b4e1.pdf](https://ccsds.org/Pubs/301x0b4e1.pdf)
12. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 17 and 19.

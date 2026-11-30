# Chapter 6 — The Mission Control System: Telemetry, Limits, Alarms and Commanding

> **Recommended background.** ECSS-E-ST-70-41C (Telemetry and telecommand packet utilization); ECSS-E-ST-70-31C (Monitoring and control data definition); CCSDS 660.0-B-2 (XML Telemetric and Command Exchange, XTCE, Version 1.2); NUREG-0700 Revision 3 (Human-System Interface Design Review Guidelines), a United States government work whose alarm and display chapters transfer well to spacecraft operations. This chapter builds on the packets, services and telecommand life cycle of Chapter 3 and on the positions and authority of Chapter 4. Procedures and the tools that execute them follow in Chapter 7, the archive and trending in Chapter 11.

The mission control system (MCS) is the operator's only window on the spacecraft. Everything the room knows about the spacecraft arrives through it, and everything the room does to the spacecraft leaves through it. Beyond processing data, the MCS therefore has two duties. It must show what the ground knows, how old that knowledge is and how sure it is, and nothing else. It must also make the right command easy to send, the wrong command hard to send, and every command's fate visible. This chapter follows telemetry through the MCS from the station to the screen, describes the database that tells the MCS what every bit means, sets out the types of display and the principles that make them readable under pressure, explains limits, staleness and alarms, and then follows a telecommand from the command stack to its verification on board, including the two-step commands reserved for critical actions. It ends with a survey of the open MCS tools a small mission can use. The running example is the open EOSAT-1 MCS; Appendix C describes its user interface.

## Learning objectives

By the end of this chapter, you will be able to:

1. Trace a telemetry packet through the stages of an MCS processing chain, from frame to archive and display, and state what each stage checks and how its failure shows itself to an operator
2. Describe the content of a mission's parameter and command database, explain why it must be a single controlled source, and identify the documents of the Consultative Committee for Space Data Systems (CCSDS) and the Object Management Group (OMG) that define XTCE
3. Choose display types for an operational question and evaluate a display against the design principles of §6.5
4. Explain ground limits, on-board monitors, validity conditions and staleness, and calculate the freshness thresholds of a parameter from its housekeeping cadence
5. Describe the four states of the alarm life cycle and the rules of acknowledgement, and trace an alarm to the card that responds to it
6. Describe command stacks, the stages of telecommand verification and the two-step critical command, and compare the open MCS tools by class and licence

Software products are named in this chapter as examples; no endorsement is implied.

---

## 6.1 What a mission control system does

The ground-segment chapter of *Concurrent Spacecraft Design* (Chapter 17) lists the MCS among the elements a designer sizes and selects. From the operator's side, the MCS does nine things, summarised in Table 6.1.

**Table 6.1** — Functions of a mission control system, seen from the console.

| Function | What it does for the operator | Chapter |
|---|---|---|
| Telemetry acquisition and processing | Receives frames from the stations, extracts packets, decodes parameters, calibrates them and stamps them with time | §6.2 |
| Database | Holds the definition of every parameter, packet, command, event and limit | §6.3 |
| Display | Presents the parameters as tables, pictures, overviews and plots | §6.4, §6.5 |
| Monitoring | Checks parameters against limits, validity and freshness; raises alarms | §6.6, §6.7 |
| Commanding | Builds telecommands from the database, checks authority and arguments, stacks and releases them | §6.8 |
| Verification | Matches on-board verification reports to the commands sent and shows each command's progress | §6.8 |
| Procedure execution | Runs cards step by step, with telemetry checks and holds | Chapter 7 |
| Archive and retrieval | Stores every packet, parameter, event, alarm and command for later analysis | Chapter 11 |
| Logging and interfaces | Logs operator actions; exchanges data with planning, flight dynamics and the stations | Chapters 5, 8, 9, 10 |

For EOSAT-1, the scale of the job is set by its database: 458 telemetry parameters, carried in 11 housekeeping report structures; 220 telecommand definitions; 49 ground limit bands checked by the MCS; 41 on-board monitoring definitions and 30 event-action rules on the spacecraft; and the 73 cards of the procedure set. A larger mission has ten or a hundred times as many parameters, but the functions are the same.

### 6.1.1 The MCS shows only what the ground knows

Underlying everything that follows is the principle that the MCS can show only what the ground segment knows, and that it must label what kind of knowledge each value is.

Some values are **measured on board** and downlinked: the battery voltage, the attitude error. Some are **measured on the ground**: the received signal strength at the station, the bit error rate of the ground demodulator. Some are **computed on the ground** from orbit predictions: the time to the next acquisition of signal (AOS), whether the spacecraft is in eclipse. Some are **predictions**: the state of charge expected at eclipse exit. Each kind has its own failure modes, and an operator who mistakes a prediction for a measurement, or a stale measurement for a current one, will make the wrong decision.

A simulator makes this principle easy to break, because the simulator knows the truth: the actual attitude, the injected fault, whether the spacecraft's transmitter is really on. None of that may appear on an operator's console. The EOSAT-1 MCS was audited specifically for such leaks: values taken from the simulator's internal state rather than from telemetry were removed from operator displays, and a radio display that showed the spacecraft transmitter as "radiating" was replaced by an indication of whether a carrier is detected, which is the only thing a real station can know. In a real mission the rule applies in a subtler form: the operator display shows the downlinked value and its age, and what someone expects the value to be has no place on it.

---

## 6.2 The telemetry processing chain

Figure 6.1 shows the stages through which telemetry passes on its way from the station to the screen and the archive. Each stage checks something, and each can fail in a way that the operator sees as a symptom on a display. An operator who knows the chain can tell a ground fault from a spacecraft fault.

![Figure 6.1](figures/out/fig_b2_06_1_tm_chain.png)

**Figure 6.1** — The telemetry processing chain of a mission control system: from the station's frames through packet extraction, identification, decommutation, calibration, validity and derived parameters, limit checking and alarms, to the displays and the archive, with the separate path for played-back (stored) telemetry, which is archived and analysed but never raises or clears a live alarm.

<!-- FIG: Left-to-right pipeline with boxes: Station (frames, ground receive time) -> Frame processing (sync, decoding, virtual channel; real-time VC vs playback VC) -> Packet extraction -> Packet identification (APID, service/subtype, report structure) -> Decommutation (raw values) -> Calibration (engineering values, units, states) -> Validity & derived parameters (valid/invalid; ground-derived with reason) -> Monitoring (ground limits, staleness; on-board monitor reports and event reports become alarms) -> Displays. Branches: every stage feeds the Archive; playback VC branch bypasses the live alarm box (dashed, labelled "archived and analysed; never raises or clears a live alarm"). Under each box a one-line "symptom if this stage fails" label (e.g. "no frames: link or station"; "unknown packet: database mismatch"; "wrong value: calibration error"). Source: §6.2; sim smo-mcs alarm_state.py docstring; Chapter 3. -->

### 6.2.1 From station to packet

The ground station demodulates the signal, synchronises and decodes the transfer frames, and passes them to the MCS, usually over a network link. The frame layer belongs to the physical link and is treated in *Signals from Orbit*; for the operator it matters in three ways.

- **Lock state.** The station reports carrier lock, bit synchronisation and frame synchronisation in that order. A pass with carrier but no frames is a different problem from a pass with no carrier (Chapter 10).
- **Virtual channels.** Real-time telemetry and played-back stored telemetry usually travel on different virtual channels, so the MCS can tell "now" from "earlier". The distinction matters for alarms (§6.7.4).
- **Time stamps.** Each packet carries the on-board time at which it was generated; the station stamps each frame with its ground receive time. The MCS keeps both. Chapter 3 explains how on-board time is correlated with ground time; a display that shows only ground receive time will make played-back data look current.

### 6.2.2 Identification and decommutation

Each packet is identified by its application process identifier (APID), its Packet Utilisation Standard (PUS) service type and subtype and, for housekeeping, its report structure. The database says which parameters a structure carries, in which order and with which encoding. Decommutation unpacks the raw values. If the database and the flight software disagree about a structure (a parameter added on board but not on the ground, or the order changed), every parameter after the change is decoded wrongly, and the operator sees a whole report of implausible values at once. A packet the database does not know at all is counted and logged as unknown; a rising count of unknown packets after a flight software update is a database problem until proved otherwise.

### 6.2.3 Calibration

Raw values are converted to engineering values by calibration. The simplest calibration is a scale factor: in EOSAT-1's power housekeeping report the battery voltage is packed as an unsigned 16-bit integer scaled by 100, so a raw value of 2952 is 29.52 V and the resolution is 0.01 V. Other calibrations are polynomials, interpolation tables or enumerations, which turn a number into a state name: the mode of the attitude and orbit control system (AOCS) is downlinked as a code from 0 to 9, which the database turns into names from OFF through SAFE_BOOT, DETUMBLE, COARSE_SUN and NOMINAL to FINE_POINT, SLEW, DESAT, ECLIPSE and INERTIAL.

Calibration errors are dangerous because they produce plausible numbers. A temperature calibrated with the wrong table may read 22 °C when the unit is at 40 °C; nothing on the display looks wrong. The defence is to check calibrations against known states during integration and commissioning (Chapter 15) and to keep the raw value available on demand for any parameter.

### 6.2.4 Validity and derived parameters

Not every value is meaningful all the time. A focal-plane temperature limit means nothing while the payload is off and the cooler idle; an attitude error means something different in a coarse Sun-pointing mode than in a wheel-controlled fine hold. The database therefore attaches **validity conditions** to parameters or to their limits: the value, or its limit check, is valid only while another parameter has a given value (§6.6.4).

The MCS also computes **derived parameters** on the ground. EOSAT-1's ground computes the station currently in view, the time to the next AOS and whether the spacecraft is in contact from its own orbit propagation, and a second block of predictions from the archive and the orbit: the predicted state of charge at eclipse exit, the time until the state of charge reaches its yellow limit at the current slope, the time until the on-board stores are full, the data capacity of the current or next pass and whether the backlog will fit in it. Every derived value carries a validity flag and a reason. When the inputs are missing (no history yet, no telemetry, no trend towards the threshold), the value is marked invalid with the reason and is never filled with a fabricated number. A prediction that says "not available: battery not discharging" is useful; a prediction that shows a number computed from nothing, with no warning, is a hazard.

### 6.2.5 Monitoring, events and verification

Once calibrated, parameters are checked against the ground limits and the freshness rules (§6.6). In parallel, three kinds of on-board report enter the chain:

- **event reports** (PUS service 5), which announce something that happened on board: an eclipse entry, a load-shed stage, a mode change, a reboot;
- **on-board monitoring reports** (service 12), which say that an on-board monitor has seen a parameter cross a limit, or return within it; and
- **verification reports** (service 1), which say how far a telecommand has progressed (§6.8.3).

Events and monitoring reports can raise alarms (§6.7); verification reports are matched to the commands sent and update their status.

### 6.2.6 Archive and distribution

Every packet, decoded parameter, event, alarm and command goes into the archive with both its on-board and ground times. The archive is what makes trend analysis, anomaly investigation and reporting possible (Chapter 11). Live values are distributed to the consoles, each of which receives the parameters its displays need.

Table 6.2 summarises the chain stage by stage.

**Table 6.2** — Stages of the telemetry processing chain: what each checks and the symptom an operator sees when it fails.

| Stage | Checks | Symptom of failure |
|---|---|---|
| Station and frame processing | Carrier, bit and frame lock; decoding; virtual channel | No telemetry at all, or frame errors; the station reports lock problems |
| Packet extraction and identification | Packet structure, APID, service and subtype, report structure | Unknown-packet count rising; one report missing while others arrive |
| Decommutation | Structure layout against the database | A whole report of implausible values after a software or database change |
| Calibration | Conversion to engineering values and states | A plausible but wrong value; disagreement with a related parameter |
| Validity and derivation | Whether a value or limit applies; ground predictions | Limits "unchecked"; predictions marked invalid with a reason |
| Monitoring | Ground limits; freshness; on-board events and monitor reports | Alarms; stale or degraded indications |
| Verification | Matching service 1 reports to commands | Commands stuck at "sent" or "accepted"; failure codes |
| Archive | Storage with on-board and ground time | Gaps in trends; played-back data out of order |

---

## 6.3 The parameter and command database

The database is the MCS's dictionary. It says what every telemetry bit means and how every telecommand is built. It is also the most underestimated item in operations preparation: spacecraft operations teams employ people whose whole job is to maintain it. The European Space Agency (ESA), for example, lists spacecraft analysts who maintain the database describing all telemetry and telecommand data among the staff of its mission control (Chapter 4 §4.2.2).

### 6.3.1 What the database contains

A spacecraft database describes five kinds of object.

- **Parameters**: name, description, subsystem, data type and encoding, calibration, units, limits, validity condition, and the reports that carry it.
- **Packets and report structures**: which parameters each housekeeping structure carries, in what order, and how often it is generated.
- **Telecommands**: name, service and subtype, arguments with their types, units, ranges and defaults, criticality, and the telemetry that shows the command has taken effect.
- **Events**: identifier, name, severity and subsystem of each event report.
- **Monitoring and automation**: the on-board monitors and event-action rules the ground expects to be loaded.

Table 6.3 shows three entries from the EOSAT-1 database, written out in words.

**Table 6.3** — Three entries from the EOSAT-1 database, as an operator would read them.

| Object | Entry |
|---|---|
| Parameter `eps.bus_voltage` | Bus voltage, power subsystem, volts; carried in the power housekeeping report every 1 s; ground limits yellow below 28.4 V or above 34.0 V, red below 27.7 V or above 34.6 V; checked on every sample |
| Parameter `aocs.mode` | AOCS mode, attitude subsystem, enumerated state 0–9 (OFF, SAFE_BOOT, DETUMBLE, COARSE_SUN, NOMINAL, FINE_POINT, SLEW, DESAT, ECLIPSE, INERTIAL); carried in the attitude housekeeping report every 4 s |
| Telecommand `PROP_SET_BURN` | Function management (service 8, subtype 1), owned by the Propulsion console; arguments: velocity change 0.01 to 20 m/s, direction (prograde or retrograde), cut-off mode (timed or velocity cut-off), start time; criticality **critical**; must precede arming by no more than 300 s; the commanded velocity change is read back in telemetry for verification |

### 6.3.2 One source of truth

The same database must serve every tool that touches telemetry or telecommands: the test equipment used in integration, the operational simulator, the MCS, the planning system and the procedure tool. If each holds its own copy, the copies drift, and the drift is found in flight. ECSS-E-ST-70-31C exists for this reason: it defines the monitoring and control data that suppliers must deliver with their products so that the customer can integrate, test and operate the system [5].

The following practices keep a database consistent with the spacecraft.

1. **Configuration control.** Every change has an identifier, a reason and an approval, and every tool records which database version it is running. A change to the database is an operational change and is reviewed like a change to a procedure (Chapter 7).
2. **Validation.** Automatic checks run on every change: every parameter carried by some report, every command's arguments within their encodings, every limit consistent with the parameter's range, every alarm linked to a card that exists. The EOSAT-1 configuration is held in step by such contract tests, which fail the build when, for example, an alarm names a card that has been renamed.
3. **Exchange in a standard format.** When the database must move between organisations or tools, it travels in a format both sides can read and validate (§6.3.3).

### 6.3.3 XTCE

The XML Telemetric and Command Exchange (XTCE) is an information model for spacecraft telemetry and command data, written in XML. It was developed by the Object Management Group (OMG) and adopted by the Consultative Committee for Space Data Systems (CCSDS) [6]. Its purpose, in the words of the specification, is to let telemetry and command definitions be exchanged among the many organisations and systems that support a mission through its life [1].

The current documents are:

- CCSDS 660.0-B-2, *XML Telemetric and Command Exchange — Version 1.2*, Recommended Standard (Blue Book), February 2020 [1];
- CCSDS 660.1-G-2, *XML Telemetric and Command Exchange (XTCE) — Element Description*, Informational Report (Green Book), August 2021 [2];
- CCSDS 660.2-G-2, *XML Telemetric and Command Exchange (XTCE)*, Informational Report (Green Book), February 2021 [3]; and
- the OMG specification itself, whose latest formal version is XTCE 1.3, adopted in July 2025 [6].

XTCE describes parameter types and their encodings and calibrations, the containers (packets and their structures) that carry parameters, meta-commands with their arguments, and the verifiers and alarms attached to them. XTCE is an exchange format and does not prescribe how an MCS stores its database internally. Some MCS products use terminology very close to XTCE's for their own database [12].

The EOSAT-1 configuration can be exported as XTCE. Exporting it showed something that holds for any mission: an exported database is useful only if it loads and decodes correctly in the receiving tool, so the export should be validated against at least one independent XTCE consumer as part of the database's own checks.

### 6.3.4 Database errors are operational hazards

A database error usually leaves the MCS running normally and gives the operator wrong information. The following kinds of error are common enough to look for in every database review.

- **Wrong binding.** A row labelled "link margin" on an overview display is bound to the transponder's temperature parameter, and reads "29.4 dB" beside a correct link margin of about 50 dB on another display. Both look plausible on their own.
- **A limit on a commandable value.** A focal plane's yellow low limit set exactly at the coldest set-point the cooler may legally be commanded to makes a legal command produce a yellow alarm on about half the samples. The cure is to derive the limit from the set-point range, with a margin for noise (§6.6.3).
- **Two sources for one fact.** A temperature band defined in several places, by several people, will sooner or later disagree with itself. One definition, from which the others are derived, prevents it.

Errors like these are usually found by an operator noticing an inconsistency. A database review before launch, with operators reading the displays against the definitions, finds them earlier.

---

## 6.4 Displays

### 6.4.1 Types of display

Spacecraft MCSs use a small number of display types. Each answers a different question, and a good console combines them.

**Table 6.4** — Display types, the question each answers, and their strengths and weaknesses.

| Type | Answers | Strength | Weakness |
|---|---|---|---|
| Alphanumeric (parameter table) | "What exactly is the value, its unit, limit state and age?" | Precise; complete; easy to generate from the database | Slow to scan; says nothing about relationships |
| Pictorial or mimic (e.g. power flow, thermal zones, attitude) | "How are the parts related, and where is the problem?" | Shows structure and flow; a deviation is seen as a shape, not read as a number | Must be designed for each subsystem; hides precise values unless asked |
| Synoptic overview | "Is the whole spacecraft well, in one glance?" | Whole span of responsibility at once; drives attention to the right subsystem | Low detail by design |
| Plot (time series, x–y) | "How is it changing, and how fast?" | Trends, rates, periodicity (eclipse cycles, wheel speeds) | Needs history; scale choices can mislead |
| Event and alarm list | "What has happened, and what has nobody looked at?" | Chronology; acknowledgement state | Floods in an anomaly; needs filtering |
| Command and verification history | "What did we send, and did it work?" | Each command's stage and result | Shows detail; gives no overview |
| Specialised (ground track, pass sky plot, contact schedule) | "Where is it, and when can we talk to it?" | Geometry at a glance | Shows predictions, which must be labelled as such |

The EOSAT-1 MCS builds its configured displays from five widget types (gauges, status indicators, value tables, line charts and event logs) and adds pictorial views (a power-flow mimic, an attitude view, a spacecraft overview, a ground track and a pass sky plot) shared with the design tools of the same software suite, so that a picture looks and behaves the same in design and in operations.

![Figure 6.2](figures/out/fig_b2_06_2_mcs_displays.png)

**Figure 6.2** — Four display types from the open EOSAT-1 MCS: (a) the spacecraft overview, with subsystems drawn grey when nominal and coloured only where attention is needed; (b) the power-flow mimic, showing arrays, battery, bus and loads with energy flow; (c) a parameter table with value, unit, limit state and age; (d) a time-series plot of state of charge through two eclipse cycles.

<!-- FIG: Four-panel screenshot composite of the author's own SMO MCS (modern UI, EN): (a) overview synoptic, (b) EPS power-flow mimic, (c) a parameter table showing a stale value dimmed with its age and a "no data" cell, (d) TRENDS plot of eps.bat_soc over ~3 h showing the eclipse sawtooth. Capture at 1440x900 or larger; crop to content; no API paths, hex IDs or instructor elements visible. FR variant from the FR UI. Source: sim MCS (GPL, author's software). -->

### 6.4.2 The display hierarchy

Displays are organised in levels, from the whole to the detail. Process industries describe a four-level hierarchy for operator displays, and it fits spacecraft well.

- **Level 1, the overview**: the whole span of responsibility on one screen, built for recognising patterns rather than reading numbers. For the Flight Director (FD) and for the wall, this is the spacecraft overview plus the pass countdown and the alarm summary.
- **Level 2, the subsystem**: one picture per subsystem, showing its units and their relationships, such as the power-flow mimic, the attitude view and the thermal zones.
- **Level 3, the unit**: the detail of one unit or function, such as one reaction wheel, one heater circuit or the transponder.
- **Level 4, the detail**: parameter tables, raw values, diagnostic data, on-demand reads.

The operator moves down the hierarchy to diagnose and back up to keep the whole picture. A console that opens on a level-4 table forces the operator to build the overview in their head; a console that offers only level-1 pictures leaves the operator unable to read the value a card asks for.

![Figure 6.3](figures/out/fig_b2_06_3_display_hierarchy.png)

**Figure 6.3** — The four-level display hierarchy: overview, subsystem, unit and detail, with the questions each level answers and the navigation between them.

<!-- FIG: Pyramid or stacked tiers. L1 Overview (whole spacecraft; "is it well?"), L2 Subsystem (power flow, attitude, thermal; "where is the problem?"), L3 Unit (one wheel, one heater; "what is this unit doing?"), L4 Detail (parameter tables, raw values; "what exactly is the value?"). Arrows: "diagnose" downward, "keep the picture" upward. Small EOSAT-1 example labels on each tier. Source: §6.4.2. -->

### 6.4.3 The wall and the console

The wall display serves the whole room; the consoles serve their holders. To keep the two complementary, the wall carries only level-1 information that everybody needs (the overview, the ground track and pass countdown, the alarm summary and the plan for the pass) and nothing that only one position can interpret. Everything on the wall is also available at the consoles, so that an operator never has to turn round to read a value a card asks for. The EOSAT-1 MCS allows a screen to be set to a "wall" view of the whole spacecraft without the commanding pages, which is the right content for a shared display.

---

## 6.5 Display design principles

Display design is a discipline with a large literature. The principles below are those that matter most in spacecraft operations, drawn from human-factors guidance for control rooms and from operator studies. The United States Nuclear Regulatory Commission's human-system interface guidelines, NUREG-0700, cover information displays, alarm systems and group-view displays in detail and are freely available [7]. An interview study of operators at the Columbus Control Centre reported, among other findings, that operators wanted a clear indication of data freshness and clearer confirmation of command success [8].

**Table 6.5** — Display design principles for operations consoles, with EOSAT-1 examples.

| # | Principle | What it means | EOSAT-1 example |
|---|---|---|---|
| 1 | Picture first, number on demand | The subsystem picture shows state and flow; the precise value is one action away | The power-flow mimic shows the battery charging or discharging; the parameter table gives the value |
| 2 | Grey at rest, colour for status | Nominal elements are drawn in neutral tones; colour is reserved for limit states and selection, so that colour always means something | The overview draws a nominal subsystem grey and an alarmed one in the alarm colour |
| 3 | Colour is never the only cue | Every state also has a shape, a text label or a position, so that the display works in greyscale and for colour-blind operators | Alarm chips carry a text label as well as a colour; the console offers a greyscale check |
| 4 | One source per fact on a screen | Each fact appears once per screen; duplicates eventually disagree | A display review checks each page for a second readout of the same parameter, such as state of charge, and removes it |
| 5 | Show age and validity | A stale value is visibly stale, with its age; a value never received says "no data", never zero | Stale values are dimmed and italic with their age; parameters with no enabled source read "not enabled" (§6.6.5) |
| 6 | Commanded beside actual | Where a command sets a state, show the commanded and the actual state side by side | Commanded and active telemetry rate tier; commanded and actual AOCS mode |
| 7 | Ground knowledge only, labelled by kind | Show only what the ground can know; label predictions and ground measurements as such | Station-measured link quality is labelled "ground"; the spacecraft's transmitter state is not shown, only whether a carrier is detected |
| 8 | Operator words as labels | No file paths, software routes, hexadecimal identifiers or raw mnemonics as labels; identifiers available on request | Labels read "bus voltage", with the identifier in a tooltip |
| 9 | Each console sees what its role needs | Filter alarms and overviews by position, with read-only views of neighbouring subsystems | Alarm counts and "acknowledge all" act on the console's own subsystems; only the FD acknowledges all |
| 10 | Calm when nominal | When nothing needs attention, the console is quiet; attention is drawn only to what needs it | No animation or colour on nominal elements |

Grey at rest, one source per fact and ground knowledge only are the principles most often broken, so each needs a word of justification.

**Grey at rest.** It is tempting to colour every subsystem green when it is healthy. The result is a screen full of colour in which a single yellow element does not stand out, and in which green carries no information because it is always there. Drawing nominal elements in grey makes any colour on the screen an event.

**One source per fact.** When a value appears in several places on one screen (in a picture, a table, a summary card and a header), the copies are fed by different code paths and sooner or later show different values, or the same value with different ages. The operator then has to decide which to believe. Removing the duplicate is better than reconciling it.

**Ground knowledge only.** A display that shows a value the ground cannot know, such as a simulator's truth or a model's expectation presented as a measurement, teaches operators to trust something that will not exist in flight. For the same reason predictions are labelled, ground-derived values are marked as such, and station measurements are distinguished from spacecraft telemetry.

---

## 6.6 Limits, validity and staleness

### 6.6.1 Kinds of limit

A **limit** is a range outside which a parameter's value calls for attention. Most MCSs use two levels: a **soft** limit (yellow, warning, caution), which says "look at this", and a **hard** limit (red, alarm), which says "act on this". Each level may have a low and a high side. Other kinds of check are common:

- **delta checks**, on the change between successive samples (a sudden jump in a counter);
- **expected-state checks**, on enumerations and status words (a power line that should be on reads off);
- **mode-dependent limits**, which change with the spacecraft's mode or phase; and
- **repetition counts**, which require a condition to persist for several samples before it is reported, to suppress noise.

### 6.6.2 Ground limits and on-board monitors

A spacecraft is usually monitored twice: by the ground, on every sample it receives, and by the spacecraft itself, continuously, through its on-board monitoring service. The two sets of checks are deliberately different.

- **On-board monitors** run all the time, including between contacts, and can trigger on-board actions through event-action rules. EOSAT-1 carries 41 monitoring definitions, two of which require the out-of-limit condition to persist for 30 consecutive checks before reporting (the array-yield monitors), and 30 event-action rules.
- **Ground limits** run only while telemetry is received, cannot trigger anything on board, and can cover parameters the spacecraft does not monitor at all. EOSAT-1's MCS checks 49 ground limit bands.

The two sets overlap only partly. Of the parameters with ground limits on EOSAT-1, 30 have no on-board monitor (among them the per-line currents, the gyro temperature, the position dilution of precision of the Global Positioning System (GPS) receiver, the on-board buffer fills and the telemetry rate parameters), and 15 parameters monitored on board have no ground limit. Where both exist, their thresholds are chosen together. Table 6.6 shows two examples.

**Table 6.6** — Ground limits and on-board monitors for two EOSAT-1 parameters.

| Parameter | Ground limits (MCS) | On-board monitors | Reasoning |
|---|---|---|---|
| Bus voltage | Yellow below 28.4 V; red below 27.7 V | Warning below 28.4 V; alarm below 27.7 V | The thresholds are the named bus-protection levels: load shedding begins at 28.4 V and the electrical power subsystem (EPS) enters its safe mode at 27.7 V. Ground and spacecraft agree, so the yellow on the console appears at the moment the spacecraft starts to shed |
| Battery state of charge | Yellow below 25 %; red below 15 % | Warning below 20 %; alarm below 10 % | The ground limits sit above the on-board ones, so the operator sees the trend before the spacecraft acts on it |

The two patterns are both legitimate. Where the on-board threshold is a protection level whose crossing changes the spacecraft's state, the ground limit matches it, so the console shows what the spacecraft is doing. Where the parameter drifts slowly and the ground can act first, the ground limit sits ahead of the on-board one.

### 6.6.3 Setting limits

Limits come from the unit's qualification and acceptance ranges, the subsystem's operating envelope and the mission's operational margins. The following practical rules prevent most limit problems.

1. **A limit must not sit on a value the team will legitimately command.** The EOSAT-1 focal-plane limits are derived from the cooler's commandable set-point range, minus three standard deviations of control noise and a margin, so that a legal set-point never produces an alarm.
2. **A limit must have hysteresis or a repetition count.** A value that sits close to a limit and has measurement noise will cross it back and forth many times a minute, each crossing raising and clearing an alarm. Return to normal is declared only when the value has moved back by a margin, or on-board, only after the condition has held for a set number of checks.
3. **The check interval follows the dynamics.** EOSAT-1 checks bus voltage every second and the on-board clock's age every minute: the first can collapse in seconds, the second changes slowly.

The on-board clock's age shows how a limit can express an operations policy rather than a hardware range. EOSAT-1's clock drifts at about 12 parts per million, roughly one second a day. The ground limit on the time since the last synchronisation is yellow at 12 hours and red at 24 hours, and a clock that has never been synchronised (for example straight after a reboot) reads red on purpose, because the synchronisation cards (LEOP-006, NOM-008) exist to close that condition.

### 6.6.4 Validity conditions

A limit check should run only while it is meaningful. EOSAT-1's focal-plane temperature limits are checked only while the payload is powered or the cooler or decontamination heater is running; its attitude-error limit is checked only in a wheel-controlled hold, because in the coarse Sun-pointing mode on magnetic control the attitude error is legitimately degrees and drifts in eclipse. Outside its validity condition a parameter's limit state is **unchecked**: it has no colour and raises no alarm, and an active limit alarm on it returns to normal. A display should show "unchecked" distinctly from "within limits", because they mean different things.

### 6.6.5 Staleness

A value that has stopped updating may still be correct for the moment it was sampled, but an operator who reads an old value as current will decide on a spacecraft state that no longer exists. Every value on a console therefore carries its age, and the console classifies it.

A fixed age threshold does not work, because parameters arrive at very different rates. EOSAT-1's power report comes every second, its thermal report every minute and the beacon every 30 seconds. A console that applied a single eight-second threshold to every value would show the thermal displays as "stale" for most of every minute and the beacon for most of every thirty seconds, even in the one mission phase when the beacon is the only telemetry there is.

The rule now used derives the thresholds from the cadence of the report that carries each parameter:

$$t_\mathrm{fresh} = \max(10\ \mathrm{s},\ 0.9\,T), \qquad t_\mathrm{stale} = \max(20\ \mathrm{s},\ 1.5\,T)$$

where $T$ is the report interval. A value is **fresh** while its age is below $t_\mathrm{fresh}$, **degraded** up to $t_\mathrm{stale}$, and **stale** beyond. The factor 1.5 says that a value older than one and a half cycles has certainly missed a report; the factor 0.9 places the degraded band in the last tenth of the cycle and the first missed cycle, which is when an operator wants the warning. The floors of 10 s and 20 s stop the one-second displays from flickering with normal packet jitter. Parameters that belong to no periodic report (values fetched on demand) use fixed thresholds of 300 s and 900 s, because a diagnostic value read once stays useful for minutes.

A fourth state, **not enabled**, completes the set. If every report that carries a parameter is disabled, or has never been seen, nobody has yet asked for that telemetry, and the right response is to enable the report (TC[3,5]) rather than to investigate the link. On EOSAT-1 this is a real situation: when the application software boots, only the power report and the beacon are enabled, and every other report must be enabled by command.

**Table 6.7** — Freshness thresholds for EOSAT-1 parameters, by report cadence.

| Report | Interval $T$ | Fresh up to | Degraded up to | Stale beyond |
|---|---|---|---|---|
| Power (EPS) | 1 s | 10 s | 20 s | 20 s |
| Attitude (AOCS) | 4 s | 10 s | 20 s | 20 s |
| Platform, payload, telemetry, tracking and command (TT&C), propulsion | 8 s | 10 s | 20 s | 20 s |
| Beacon | 30 s | 27 s | 45 s | 45 s |
| Thermal control subsystem (TCS) | 60 s | 54 s | 90 s | 90 s |
| On-demand values | — | 300 s | 900 s | 900 s |

![Figure 6.4](figures/out/fig_b2_06_4_freshness.png)

**Figure 6.4** — Freshness bands for a parameter carried in a 60-second report: fresh until 54 s after the last sample, degraded until 90 s, stale beyond; with the display treatment of each band (normal, dimmed with age, dimmed italic with age and stale marker) and the separate "not enabled" state.

<!-- FIG: Horizontal age axis 0–120 s for T = 60 s. Bands: fresh 0–54 s, degraded 54–90 s, stale >90 s; tick at 60 s "next sample due". Below, three mock value cells showing the display treatment in each band. Separate box: "NOT ENABLED — no enabled report carries this parameter: enable the report (TC[3,5])". Values from mcs/staleness.yaml (fresh_factor 0.9, stale_factor 1.5, floors 10/20 s) and telemetry/hk_structures.yaml (TCS interval 60 s). -->

---

## 6.7 Alarms and acknowledgement

A limit violation is a fact about a parameter. An **alarm** is the MCS's record that a condition needs an operator's attention, together with what the operators have done about it. The design of the alarm system decides whether the room notices one significant condition among many insignificant ones.

### 6.7.1 Sources of alarms

On EOSAT-1, alarms come from three sources:

- **ground limits**, when a parameter crosses a yellow or red ground limit (§6.6.2);
- **on-board monitors**, when a monitoring report says an on-board check has been violated; and
- **on-board events**, when an event report of sufficient severity arrives.

The source matters for what follows. A limit alarm and a monitor alarm describe a *condition* that can persist and then go away. An event alarm describes a *moment*: something happened, and it cannot "un-happen".

### 6.7.2 The alarm life cycle

Each alarm has two independent facts: is the condition still present, or has it returned to normal (RTN)? And has an operator acknowledged it? The four combinations give the four states of Table 6.8, which follow the alarm-state model used in process-industry alarm management.

**Table 6.8** — The four states of an alarm.

| State | Condition | Acknowledged | On the live alarm list |
|---|---|---|---|
| Unacknowledged, active | Present | No | Shown and annunciated |
| Acknowledged, active | Present | Yes | Shown as a standing alarm |
| Unacknowledged, returned to normal | Gone | No | Shown, marked "returned to normal" |
| Acknowledged, returned to normal | Gone | Yes | Removed (kept in the journal and archive) |

The key rule is that an alarm leaves the live list only when the condition has gone **and** an operator has acknowledged it, in either order. A transient that nobody saw stays on the list, marked as returned to normal, until someone acknowledges it. And an acknowledged condition does not sit on the console after it has cleared. Event alarms, having no condition, are raised unacknowledged and close when acknowledged.

![Figure 6.5](figures/out/fig_b2_06_5_alarm_states.png)

**Figure 6.5** — The alarm life cycle as a state diagram: a condition raises an unacknowledged active alarm; acknowledgement and return to normal can happen in either order; the alarm leaves the live list only in the acknowledged, returned-to-normal state; event alarms go straight from unacknowledged to closed on acknowledgement.

<!-- FIG: State diagram with four states as rounded boxes arranged in a square: UNACK ACTIVE (top-left, annunciated), ACK ACTIVE (top-right), UNACK RTN (bottom-left), ACK RTN (bottom-right, "removed from live list; kept in journal"). Transitions: "condition raised" -> UNACK ACTIVE; "operator acknowledges" (left->right, both rows); "condition clears" (top->bottom, both columns); "re-raise" from RTN states back to ACTIVE. Separate small path for event alarms: UNACK -> (ack) -> closed. Note box: "played-back telemetry never raises or clears a live alarm". Source: sim smo-mcs alarm_state.py; §6.7.2. -->

### 6.7.3 Return to normal

What makes an alarm return to normal depends on its source. A ground limit alarm returns to normal when the parameter comes back inside its limit, with hysteresis, or when it is superseded by a transition on the same parameter: a yellow alarm that becomes red is replaced by a red one, because the old band is no longer the condition. An on-board monitor alarm returns to normal when the spacecraft reports that the parameter is back within limits, when the monitor is disabled, or when fresh real-time telemetry shows the value back inside the monitor's band after a gap.

### 6.7.4 Live and played-back telemetry

Telemetry played back from on-board storage describes the past. On EOSAT-1, played-back telemetry never raises, updates or clears a live alarm; it is archived and analysed off-line, because an over-temperature that happened an orbit ago and has since cleared should not appear as a new alarm in the middle of the current pass, and a back-to-limits report recorded during the gap in contact should not clear an alarm whose condition is visible now. The operator reviews played-back data for what it says about the period without contact (Chapter 11).

### 6.7.5 Acknowledgement

Acknowledging an alarm says "I have seen this"; it says nothing about whether the alarm is resolved or whether it matters. Acknowledgement carries information only if the team keeps the following rules.

1. **The owner acknowledges.** Each console acknowledges the alarms of its own subsystems. Only the FD may acknowledge everything; an operator who acknowledges another console's alarms removes them from the view of the person who should have seen them.
2. **Acknowledge, then call.** An alarm that changes what the room should do is called out on the loop as well as acknowledged (Chapter 5 §5.6). An acknowledgement made only on the console tells nobody else in the room.
3. **Acknowledgement is logged** with the time and the console.
4. **"Acknowledge all" is a hazard.** In an alarm flood it is tempting to acknowledge the whole list to make the noise stop. The alarm that mattered is then acknowledged with the others, unseen.

### 6.7.6 Priorities, floods and expected alarms

An alarm system that raises too many alarms is not used. Human-factors guidance for control rooms treats alarm prioritisation, the silence, acknowledge and reset functions, and alarm processing (filtering and suppressing alarms that carry no information in the current state) as core parts of alarm design [7]. The following techniques apply directly to spacecraft operations.

- **Prioritise.** Distinguish at least two priorities, and make the distinction perceptible without reading: different colours with different shapes, and different sounds. The operators in the Columbus study asked for audible alerts that distinguished soft from hard limits [8].
- **Use validity conditions.** A limit that is not meaningful in the current mode should not be checked (§6.6.4). This removes a whole class of false alarms at the source.
- **Mark expected out-of-limit conditions.** A planned activity can drive a parameter out of its normal range: a heater test, a slew that raises the attitude error, a payload switch-on that raises a current. Operators in the Columbus study reported that frequent false alerts diminished the value of the alerting [8]. An alarm raised by a condition that a card step has announced as expected can be marked as such, and still logged.
- **Shelve with a reason and an expiry.** An alarm known to be spurious, from a failed sensor for example, can be shelved: removed from the live list for a stated time, with a reason, logged, and returned automatically when the time expires. An alarm shelved without an expiry can hide a real fault months later.

### 6.7.7 From alarm to card

An alarm list tells the operator that something is wrong. An alarm *system* also says what to do next. Each EOSAT-1 alarm carries a link to the card most likely to apply, resolved from the most specific information available:

1. by **parameter**, for limit and monitor alarms: bus voltage, battery voltage or state of charge lead to CTG-001 (under-voltage load shed), a per-line current to CTG-012 (over-current response), wheel speed to CTG-007 (reaction wheel anomaly);
2. by **event**, for event alarms: an EPS safe-mode entry to CTG-005, a star tracker blinding to CTG-008, a loss of GPS lock to CTG-027; and
3. by **subsystem**, as a catch-all, so that every alarm carries some starting point.

Not every link leads to a contingency card. An alarm on the age of the on-board clock links to NOM-008, the nominal clock-synchronisation card, because the response to a stale clock is to set it. The link gives a starting point for diagnosis, and the operator still confirms that the card's trigger is met before using it (Chapter 17). The links are held in the database and checked automatically, so that renaming a card cannot unlink an alarm unnoticed.

---

## 6.8 Commanding

### 6.8.1 The command path

A telecommand passes through a series of checks between the operator's decision and its execution on board. Table 6.9 lists them in order for EOSAT-1. Each check exists because the error it catches has happened on some mission.

**Table 6.9** — Checks on the path of a telecommand, from the console to the spacecraft.

| Step | Check | Error it catches |
|---|---|---|
| Compose | Command and arguments taken from the database; argument types, ranges and enumerations checked | A value outside the command's range; a mistyped argument |
| Authority | The command belongs to the console sending it; the console's holder is identified | The wrong console, or an operator who does not hold the console |
| Criticality | Critical commands require two separate operator actions | A critical command sent with a single click |
| Stack and release | The command waits in a stack until released, one at a time | Sending ahead of the GO; sending several commands without verifying each |
| Encode | The packet is built with its sequence count and checksum | Corrupted or duplicated packets |
| Uplink | The station transmits; the frame layer confirms acceptance by the spacecraft's receiver | A command lost on the link (treated in *Signals from Orbit*) |
| On-board acceptance | The spacecraft checks the packet and the command's applicability | A command not valid in the current mode or state |
| Execution | The spacecraft executes and reports start, progress and completion | A command that starts but fails |
| Telemetry verification | The effect is seen in housekeeping | A command that completes but does not have the intended effect |

### 6.8.2 Command stacks

Commands reach the spacecraft in three ways, and the MCS supports each.

- **The manual stack.** The operator prepares one or more commands and releases them one at a time, each after the FD's GO and the previous command's verification. The stack lets commands be prepared and checked before the pass, so that the pass is spent sending and verifying rather than composing.
- **The procedure stack.** A procedure-execution tool sends each step's commands in order, waits for the verification the card specifies, and holds where the card has a hold point (Chapter 7). Each command it sends carries the authority of the console that loaded the procedure, and the log marks it as procedure-generated.
- **The on-board schedule.** Commands are uplinked with a release time and stored on board by the time-based scheduling service, to be executed later, often outside contact (Chapter 8). The ground verifies the upload when it is made and the execution when the reports are next downlinked.

### 6.8.3 Verification stages

A telecommand is not finished when it is sent. ECSS operability requirements call for complete and unambiguous verification of well-defined stages of execution: acceptance, start, progress and completion [9]. PUS service 1 provides the reports for each stage (Chapter 3) [4]. The MCS adds ground-side stages before them and a telemetry check after them. Figure 6.6 shows the full ladder.

![Figure 6.6](figures/out/fig_b2_06_6_tc_verification.png)

**Figure 6.6** — The stages of telecommand verification: ground-side (built, released, uplinked), on-board (acceptance TM[1,1] or failure TM[1,2]; start TM[1,3] or TM[1,4]; progress TM[1,5] or TM[1,6]; completion TM[1,7] or TM[1,8]) and the final telemetry verification of the command's effect, with the timeout and the response at each stage.

<!-- FIG: Vertical ladder or stepper. Ground: "Built" -> "Released to station" -> "Uplinked (frame accepted)". On board: "Accepted TM[1,1] / rejected TM[1,2] (+ failure code)" -> "Started TM[1,3] / start failed TM[1,4]" -> "Progress TM[1,5] (step n of m) / progress failed TM[1,6]" -> "Completed TM[1,7] / completion failed TM[1,8]". Final: "Effect verified in telemetry (e.g. readback parameter, mode, current)". Side annotations: timeout per stage; "completion is not success"; "rejection: do not resend blindly — read the failure code". Source: ECSS-E-ST-70-11C §5.5.4; ECSS-E-ST-70-41C service 1; sim docs/PUS_SERVICE_REFERENCE.md. -->

The operator reads the ladder as follows.

- **Rejected at acceptance** means the spacecraft refused the command before trying it: wrong mode, invalid argument, or a gate not met. The failure code says which. Re-sending the same command will be rejected again; the operator reads the code and fixes the cause.
- **Failed at start or during execution** means the spacecraft tried and could not complete. This is an anomaly, called out and handled as one.
- **Completed** means the on-board software finished executing the command. It does not mean the command had the intended effect. A heater switched on that draws no current has "completed".
- **Verified in telemetry** is the end of the ladder: the readback parameter shows the commanded value, the mode shows the commanded mode, the current shows the load. Every card step that sends a command names the telemetry that verifies it, with a timeout and the response if it is not seen (Chapter 7).

Not every command requests every report: the ground chooses which stages to have reported. A mission that requests only acceptance and completion sees less, and must rely more on telemetry verification.

### 6.8.4 Critical commands and two-step commanding

Some commands are dangerous if sent by mistake: they are irreversible, interrupt telemetry, or put the spacecraft in a state it cannot leave without help. ECSS requires at least two separate command actions for mission-critical and safety-critical functions (for example an arm or enable command followed by an execute command) and a separate execute command after a critical memory load, so that the loaded data can be verified first [9].

The EOSAT-1 database marks each command's criticality as normal, caution or critical. Five commands are critical:

- the on-board computer reboot (`OBC_REBOOT`) and the switchover to the other computer (`OBC_SWITCH_UNIT`);
- loading a burn (`PROP_SET_BURN`) and arming the propulsion system (`PROP_ARM`); and
- declaring the mission phase (`SYS_SET_MISSION_PHASE`).

Commands marked caution include deleting all scheduled commands, deleting an on-board store, switching off the ultra-high-frequency (UHF) beacon transmitter, switching to the other transponder and changing the transmitter power.

On EOSAT-1, two-step protection is applied at two separate levels.

**On board**, the propulsion system itself demands two steps. A burn must first be loaded with `PROP_SET_BURN`, which publishes the predicted burn duration so that flight dynamics can cross-check it. Arming with `PROP_ARM` must follow within 300 s and must carry a fixed arm code; any other code is rejected. Arming then runs every interlock: catalyst-bed temperature at least 180 °C, tank pressure within its band, enough propellant, the AOCS mode and attitude error, the state of charge, the mission phase, the eclipse state and the valve state. Each failed interlock is rejected with its own failure code and flagged in telemetry, so the operator knows exactly which one to fix. Only an armed system executes.

**On the ground**, every command marked critical needs two separate operator actions in the MCS (arm, then execute) rather than a single send. This prevents a single mis-click from sending a critical command.

Neither level provides the FD's authorisation between the two actions; the team provides it. Nothing marked caution or critical leaves a console without a spoken FD GO, read back by name (Chapter 4 §4.4.4 and Chapter 5 §5.3.4).

![Figure 6.7](figures/out/fig_b2_06_7_burn_two_step.png)

**Figure 6.7** — Two-step commanding of an EOSAT-1 burn: the ground arm-then-execute action at the console, the FD's GO on the loop, and the on-board load–arm–execute sequence with its 300-second window and interlock checks, each rejection returning its own failure code.

<!-- FIG: Sequence diagram, lanes: Propulsion console, Flight Director (voice), MCS, Spacecraft. 1) Prop requests GO; FD polls (Flight Dynamics (AOCS), Power & Thermal) and gives GO. 2) Console arm -> execute: PROP_SET_BURN sent; spacecraft accepts, publishes predicted burn duration; Flight Dynamics cross-checks. 3) FD GO for arm; console arm -> execute: PROP_ARM with arm code within 300 s; spacecraft runs interlocks (catbed >= 180 °C, tank pressure band, propellant, AOCS mode/att error, SoC, phase, eclipse, valves) -> accept or reject with distinct code. 4) FD GO for execute; PROP_EXECUTE (or time-tagged start) -> burn -> achieved delta-V verified. Do not print the arm code value. Source: commands/tc_catalog.yaml (PROP_SET_BURN, PROP_ARM criticality and descriptions). -->

### 6.8.5 Commanding without telemetry

Sometimes the team must command a spacecraft it cannot hear: telemetry is lost but the uplink may still work, and a command could restore the downlink. Such a command is sent **blind**: there is no acceptance report to confirm it arrived. On EOSAT-1 each blind command is a GO/NO-GO situation in its own right, called by TT&C and authorised individually by the FD (Chapter 4 Table 4.4). Blind commands are chosen to be safe if executed twice or not at all, and the team plans in advance how it will know, at the next contact, whether the command was executed. Chapters 17 and 18 describe the link-loss cards that use them.

### 6.8.6 Commanding errors and their defences

Most commanding errors fall into a few classes, and each has a defence that combines the tool and the team (Table 6.10).

**Table 6.10** — Classes of commanding error and their defences in the tool and in the team.

| Error | Example | Defence in the tool | Defence in the team |
|---|---|---|---|
| Wrong command | Payload power off instead of payload standby | Commands named in operator words; filtered by console | Read-back of the command name |
| Wrong argument | Cooler set-point −50 °C instead of −15 °C | Range checks from the database | Read-back of the value with its unit |
| Wrong console or person | An operator at someone else's console | Console scope and seat identity | Call signs; "I have the console" |
| Wrong time | A command sent during a slew or just before loss of signal (LOS) | Time to LOS shown on every console | Pass plan; FD tracks the time |
| Wrong state | A capture sent while the payload is in standby | On-board acceptance check rejects it | The card's preconditions and GO list |
| Repeated command | A switch command sent twice because the first seemed not to work | Verification status visible | Read the verification before re-sending |

---

## 6.9 Open mission control tools

A small mission does not have to write its own MCS. Several mature tools are available, with different licences and different assumptions about what a mission looks like. They fall into a few classes.

- **Complete TM/TC mission control systems**, which acquire and process telemetry, hold a database, display, alarm, command and archive.
- **Display frameworks**, which draw displays and plots from telemetry supplied by another system.
- **Supporting tools**, for procedures, planning, flight dynamics and voice, which are covered in the chapters on those subjects.

Table 6.11 summarises representative tools whose descriptions and licences could be confirmed from their developers' own sources at the time of writing. Licences and features change; check the current terms before choosing.

**Table 6.11** — Representative open mission control tools, by class, with licence and developer as stated in their official sources.

| Tool | Class | Developer | Licence | What it provides |
|---|---|---|---|---|
| SCOS-2000 (in ESA's MICONYS infrastructure) | Complete MCS | ESA (ESOC) | ESA Software Community Licence; ESA offers such software to academic and commercial entities of its Member States | ESA's mission control system infrastructure and its ancillary applications [10] |
| Yamcs | Complete MCS | Space Applications Services | Server under the GNU Affero GPL; API and clients under the GNU Lesser GPL | Described by its developer as a framework for mission control; a mission database describing the telemetry and commands to be processed, with terminology close to XTCE; command stacks, alarms, synoptic displays, events and timelines [11][12] |
| OpenC3 COSMOS | Complete command and control system | OpenC3, Inc. | OpenC3 Builder's License, based on the Elastic License 2.0 and modified by OpenC3; it does not permit providing the software or its functionality to third parties as a hosted or managed service | Command and telemetry server, limits monitor, command sender, script runner, packet and telemetry viewers, telemetry grapher, data extractor and related tools [13][14] |
| Open MCT | Display framework | NASA Ames Research Center, with the Jet Propulsion Laboratory (JPL) | Apache License 2.0 | A web-based framework for visualising mission operations data on desktop and mobile; telemetry is supplied by telemetry providers written for each mission [15][16] |
| EOSAT-1 MCS (the open simulator suite used in this book) | Complete MCS for training, with simulator | The author | GNU GPL version 3 | Seven configured consoles with commanding scopes, GO/NO-GO and handover support, procedure execution, alarms linked to cards, bilingual English and French interface |

### 6.9.1 Choosing a tool

A small mission choosing an MCS should ask six questions.

1. **What does the licence allow?** Can the tool be modified, redistributed, hosted as a service for partners or students? Copyleft licences such as the Affero GPL require modified source to be offered to users of a network service; the COSMOS Builder's License prohibits offering it as a hosted service; the ESA Community Licence restricts who may obtain the software.
2. **Does it speak the spacecraft's protocols?** Native support for CCSDS packets and frames and for the PUS services the spacecraft uses saves months; a tool built around a different packet model needs an adapter.
3. **What is its database format?** A tool that imports and exports XTCE can exchange the database with the spacecraft supplier and with other tools.
4. **Does it hold the operations organisation?** Positions with commanding scopes, GO/NO-GO, handover and procedure execution are rarely all present; a team that needs them must add them or enforce them by procedure.
5. **Who maintains it, and how active is the community?** A tool with one maintainer is a risk for a mission that lasts five years.
6. **What languages does it support?** A bilingual team needs translated interfaces and procedures; few tools document localisation.

No tool answers all six well. The usual outcome is a mature MCS for the core functions, with the mission's own procedures, rules and conventions (the subject of Chapters 4, 5 and 7) around it.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Purpose | The MCS is the operator's only window on the spacecraft: it must show what the ground knows, how old and how sure, and nothing else |
| Processing chain | Frames, packets, identification, decommutation, calibration, validity and derivation, monitoring, display and archive; each stage has a characteristic failure symptom (Table 6.2) |
| Database | Parameters, structures, commands, events, monitoring; one controlled source for every tool; exchanged as XTCE (CCSDS 660.0-B-2; OMG XTCE 1.3) |
| Displays | Alphanumeric, pictorial, synoptic, plots, lists; organised in four levels from overview to detail |
| Design principles | Picture first; grey at rest; colour never alone; one source per fact; age and validity shown; commanded beside actual; ground knowledge only; operator words |
| Limits | Soft and hard, low and high; ground limits and on-board monitors are different sets with thresholds chosen together; validity conditions; limits never on commandable values |
| Staleness | Thresholds from the report cadence: fresh to max(10 s, 0.9 T), degraded to max(20 s, 1.5 T); "not enabled" calls for enabling the report, not a link investigation |
| Alarms | Four states; an alarm leaves the live list only when cleared and acknowledged; played-back telemetry never raises or clears live alarms; each alarm links to a card |
| Commanding | Checks from composition to telemetry verification; stacks; verification stages TM[1,1]–TM[1,8]; a completed command still needs its effect checked |
| Critical commands | Two separate command actions (ECSS); EOSAT-1 applies two-step protection on board and in the MCS; the FD's GO between the steps is the team's job |
| Open tools | SCOS-2000, Yamcs, OpenC3 COSMOS, Open MCT and the EOSAT-1 MCS differ in class and licence; choose on licence, protocols, database, organisation support, community and language |

---

## Problems

1. **Chain diagnosis.** For each of the following symptoms at the start of an EOSAT-1 pass, identify the stage of the processing chain (Table 6.2) most likely at fault and the first check you would make: (a) carrier lock but no frames; (b) all power parameters arrive but every thermal parameter reads "not enabled"; (c) after a flight software patch, every parameter in the platform report after the fifth one is implausible; (d) a battery temperature of 22 °C while the battery heater current and the neighbouring panel temperatures suggest the battery is much warmer.

2. **Calibration.** The battery voltage is packed as an unsigned 16-bit integer scaled by 100. What is the largest voltage the field can represent, and what is its resolution? A raw value of 2840 arrives: what is the bus-protection state of the spacecraft if the bus voltage equals the battery voltage? Explain why keeping the raw value available on demand helps diagnose a suspected calibration error.

3. **Staleness thresholds.** Using the rule of §6.6.5, compute the fresh and stale thresholds for parameters carried in reports at intervals of 2 s, 16 s and 120 s. A pass lasts 7.5 minutes and begins with only the power report and the beacon enabled. Sketch, for the first two minutes of the pass, the freshness state of a thermal parameter if the thermal report is enabled 30 s after AOS.

4. **Limits design.** The cooler can be commanded to set-points between −20 °C and −5 °C, and the control loop holds the focal plane within ±0.8 °C (one standard deviation) of its set-point. Propose yellow and red low limits for the focal-plane temperature that will not alarm at any legal set-point, using a 3-sigma noise allowance and margins of your choice. State the validity condition under which the limits should be checked and why.

5. **Alarm states.** A bus-voltage yellow alarm is raised at 10:00:00, the voltage recovers at 10:00:40, the Power engineer acknowledges at 10:01:10, and the voltage dips below the yellow limit again at 10:03:00 and recovers at 10:03:20 without acknowledgement. List the state of the alarm (or alarms) at 10:00:20, 10:00:50, 10:01:30 and 10:04:00, and say what the live alarm list shows at each time.

6. **Ground and on-board limits.** Explain why EOSAT-1's ground limits on bus voltage equal the on-board thresholds, while its ground limits on state of charge sit above the on-board thresholds. Propose ground and on-board thresholds for the battery temperature, stating which pattern you have chosen and why.

7. **Verification ladder.** A `PAYLOAD_CAPTURE` command is acknowledged with TM[1,1] and TM[1,3], but no TM[1,7] arrives within the card's timeout, and the image count does not increase. What do you report on the loop, what do you check next, and why should the command not simply be re-sent? How would your answer change if the command had been rejected with TM[1,2]?

8. **Two-step commanding.** Write the sequence of voice calls and console actions for loading, arming and executing an EOSAT-1 burn of 0.85 m/s prograde, including the FD's GO points, the cross-check by flight dynamics and the telemetry verification at each step. Identify which protections are provided by the spacecraft, which by the MCS and which by the team.

9. **Choosing a tool.** A university team wants to run its CubeSat's operations from a hosted web service that partner universities can log into, with French and English interfaces. Using Table 6.11 and the six questions of §6.9.1, evaluate two of the listed tools for this purpose, using only the developers' published information, and state what the team would have to add itself.

---

## References

1. CCSDS, *XML Telemetric and Command Exchange — Version 1.2* (CCSDS 660.0-B-2), Recommended Standard (Blue Book), Issue 2, February 2020. [https://ccsds.org/Pubs/660x0b2.pdf](https://ccsds.org/Pubs/660x0b2.pdf)
2. CCSDS, *XML Telemetric and Command Exchange (XTCE) — Element Description* (CCSDS 660.1-G-2), Informational Report (Green Book), Issue 2, August 2021. [https://ccsds.org/Pubs/660x1g2.pdf](https://ccsds.org/Pubs/660x1g2.pdf)
3. CCSDS, *XML Telemetric and Command Exchange (XTCE)* (CCSDS 660.2-G-2), Informational Report (Green Book), Issue 2, February 2021. [https://ccsds.org/Pubs/660x2g2.pdf](https://ccsds.org/Pubs/660x2g2.pdf)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. ECSS, *Space engineering — Ground systems and operations — Monitoring and control data definition* (ECSS-E-ST-70-31C), ECSS Secretariat, ESA-ESTEC, 31 July 2008. [https://ecss.nl/standard/ecss-e-st-70-31c-ground-systems-and-operations-monitoring-and-control-data-definition/](https://ecss.nl/standard/ecss-e-st-70-31c-ground-systems-and-operations-monitoring-and-control-data-definition/)
6. Object Management Group, *XML Telemetric and Command Exchange (XTCE)*, specification page listing versions 1.0 (2005) to 1.3 (July 2025). [https://www.omg.org/spec/XTCE](https://www.omg.org/spec/XTCE)
7. O'Hara, J. M. and Fleger, S., *Human-System Interface Design Review Guidelines* (NUREG-0700, Revision 3), US Nuclear Regulatory Commission, July 2020. [https://www.nrc.gov/reading-rm/doc-collections/nuregs/staff/sr0700/r3/index.html](https://www.nrc.gov/reading-rm/doc-collections/nuregs/staff/sr0700/r3/index.html)
8. Hartmann, C., Patsch, E., Sabath, D., Bruder, C., Schulze-Kissing, D. and Verspohl, I.-W., "Columbus Ground Systems: What Current Operator Interfaces Can Teach Us About Efficiency, Effectivity and Worker Satisfaction for Future Astronautical Exploration Missions", *18th International Conference on Space Operations (SpaceOps 2025)*, Montreal, 2025. [https://elib.dlr.de/220842/1/SpaceOps2025-Paper-Investigating%20UX-UI%20design%20for%20Columbus%20Operations_FIN1.pdf](https://elib.dlr.de/220842/1/SpaceOps2025-Paper-Investigating%20UX-UI%20design%20for%20Columbus%20Operations_FIN1.pdf)
9. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 October 2025, clauses 5.5.2 (critical telecommands) and 5.5.4 (telecommand verification). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
10. ESA ESOC, "Services and software" (web page listing licensable ESOC software, including MICONYS/SCOS-2000, SIMULUS and GODOT), European Space Agency. [https://esoc.esa.int/services-software](https://esoc.esa.int/services-software)
11. Space Applications Services, Yamcs website: home page and "About" page. [https://yamcs.org/](https://yamcs.org/) and [https://yamcs.org/about](https://yamcs.org/about)
12. Yamcs, "Mission Database", *Yamcs Server Manual*. [https://docs.yamcs.org/yamcs-server-manual/mdb/](https://docs.yamcs.org/yamcs-server-manual/mdb/)
13. OpenC3, *OpenC3 COSMOS* (source repository and README). [https://github.com/OpenC3/cosmos](https://github.com/OpenC3/cosmos)
14. OpenC3, *OpenC3 Builder's License* (LICENSE.md). [https://github.com/OpenC3/cosmos/blob/main/LICENSE.md](https://github.com/OpenC3/cosmos/blob/main/LICENSE.md)
15. NASA Ames Research Center, *Open MCT* (project page). [https://nasa.github.io/openmct/](https://nasa.github.io/openmct/)
16. NASA, *Open MCT* (source repository, README and API documentation; Apache License 2.0). [https://github.com/nasa/openmct](https://github.com/nasa/openmct)
17. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapter 17.

**Further reading.** Two process-industry standards treat console displays and alarm management in depth. They are not freely available, and nothing in this chapter is drawn from them:

- International Society of Automation, *Human Machine Interfaces for Process Automation Systems* (ANSI/ISA-101.01-2015), 2015.
- International Society of Automation, *Management of Alarm Systems for the Process Industries* (ANSI/ISA-18.2-2016), 2016.

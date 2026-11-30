# Prose rewrite change log: ops_book/chapters/06_mission_control_system.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### Chapter 6 — The Mission Control System: Telemetry, Limits, Alarms and Commanding
- BEFORE: That gives the MCS two duties that go beyond processing data. It must show what the ground knows, how old that knowledge is and how sure it is — and nothing else. And it must make the right command easy to send, the wrong command hard to send, and every command's fate visible.
- AFTER: Beyond processing data, the MCS therefore has two duties. It must show what the ground knows, how old that knowledge is and how sure it is, and nothing else. It must also make the right command easy to send, the wrong command hard to send, and every command's fate visible.

### Chapter 6 — The Mission Control System: Telemetry, Limits, Alarms and Commanding
- BEFORE: The running example is the open EOSAT-1 MCS; its user interface is described in Appendix C, not here.
- AFTER: The running example is the open EOSAT-1 MCS; Appendix C describes its user interface.

### Learning objectives
- BEFORE: Software products named in this chapter are examples, not endorsements.
- AFTER: Software products are named in this chapter as examples; no endorsement is implied.

### 6.1.1 The MCS shows only what the ground knows
- BEFORE: One principle underlies everything that follows. The MCS can show only what the ground segment knows, and it must label what kind of knowledge each value is.
- AFTER: Underlying everything that follows is the principle that the MCS can show only what the ground segment knows, and that it must label what kind of knowledge each value is.

### 6.1.1 The MCS shows only what the ground knows
- BEFORE: The EOSAT-1 MCS was audited specifically for such leaks: values taken from the simulator's internal state rather than from telemetry were removed from operator displays, and a radio display that showed the spacecraft transmitter as "radiating" was replaced by the only thing a real station can know — whether a carrier is detected. The same rule applies to a real mission in a subtler form: the operator display shows the downlinked value and its age, not the value someone expects it to have.
- AFTER: The EOSAT-1 MCS was audited specifically for such leaks: values taken from the simulator's internal state rather than from telemetry were removed from operator displays, and a radio display that showed the spacecraft transmitter as "radiating" was replaced by an indication of whether a carrier is detected, which is the only thing a real station can know. In a real mission the rule applies in a subtler form: the operator display shows the downlinked value and its age, and what someone expects the value to be has no place on it.

### 6.2 The telemetry processing chain
- BEFORE: Knowing the chain is what lets an operator tell a ground fault from a spacecraft fault.
- AFTER: An operator who knows the chain can tell a ground fault from a spacecraft fault.

### 6.2.2 Identification and decommutation
- BEFORE: If the database and the flight software disagree about a structure — a parameter added on board but not on the ground, or the order changed — every parameter after the change is decoded wrongly, and the operator sees a whole report of implausible values at once.
- AFTER: If the database and the flight software disagree about a structure (a parameter added on board but not on the ground, or the order changed), every parameter after the change is decoded wrongly, and the operator sees a whole report of implausible values at once.

### 6.2.4 Validity and derived parameters
- BEFORE: When the inputs are missing — no history yet, no telemetry, no trend towards the threshold — the value is marked invalid with the reason, never filled with a fabricated number. A prediction that says "not available: battery not discharging" is useful; a prediction that silently shows a number computed from nothing is a hazard.
- AFTER: When the inputs are missing (no history yet, no telemetry, no trend towards the threshold), the value is marked invalid with the reason and is never filled with a fabricated number. A prediction that says "not available: battery not discharging" is useful; a prediction that shows a number computed from nothing, with no warning, is a hazard.

### 6.3.2 One source of truth
- BEFORE: Three practices keep a database honest.
- AFTER: The following practices keep a database consistent with the spacecraft.

### 6.3.3 XTCE
- BEFORE: It does not prescribe how an MCS stores its database internally; it is an exchange format.
- AFTER: XTCE is an exchange format and does not prescribe how an MCS stores its database internally.

### 6.3.3 XTCE
- BEFORE: The lesson from exporting it is a general one: an exported database is only useful if it loads and decodes correctly in the receiving tool, so the export should be validated against at least one independent XTCE consumer as part of the database's own checks.
- AFTER: Exporting it showed something that holds for any mission: an exported database is useful only if it loads and decodes correctly in the receiving tool, so the export should be validated against at least one independent XTCE consumer as part of the database's own checks.

### 6.3.4 Database errors are operational hazards
- BEFORE: Database errors do not crash the MCS; they mislead the operator. Three kinds of error are common enough to look for in every database review.
- AFTER: A database error usually leaves the MCS running normally and gives the operator wrong information. The following kinds of error are common enough to look for in every database review.

### 6.4.1 Types of display
- BEFORE: The EOSAT-1 MCS builds its configured displays from five widget types — gauges, status indicators, value tables, line charts and event logs — and adds pictorial views (a power-flow mimic, an attitude view, a spacecraft overview, a ground track and a pass sky plot) shared with the design tools of the same software suite, so that a picture looks and behaves the same in design and in operations.
- AFTER: The EOSAT-1 MCS builds its configured displays from five widget types (gauges, status indicators, value tables, line charts and event logs) and adds pictorial views (a power-flow mimic, an attitude view, a spacecraft overview, a ground track and a pass sky plot) shared with the design tools of the same software suite, so that a picture looks and behaves the same in design and in operations.

### 6.4.2 The display hierarchy
- BEFORE: - **Level 2, the subsystem**: one picture per subsystem, showing its units and their relationships — the power-flow mimic, the attitude view, the thermal zones.
- **Level 3, the unit**: the detail of one unit or function — one reaction wheel, one heater circuit, the transponder.
- AFTER: - **Level 2, the subsystem**: one picture per subsystem, showing its units and their relationships, such as the power-flow mimic, the attitude view and the thermal zones.
- **Level 3, the unit**: the detail of one unit or function, such as one reaction wheel, one heater circuit or the transponder.

### 6.4.3 The wall and the console
- BEFORE: Two rules keep them complementary. The wall carries only level-1 information that everybody needs — the overview, the ground track and pass countdown, the alarm summary and the plan for the pass — and nothing that only one position can interpret. And no information appears on the wall that is not also available at the consoles, so that an operator never has to turn round to read a value a card asks for.
- AFTER: To keep the two complementary, the wall carries only level-1 information that everybody needs (the overview, the ground track and pass countdown, the alarm summary and the plan for the pass) and nothing that only one position can interpret. Everything on the wall is also available at the consoles, so that an operator never has to turn round to read a value a card asks for.

### 6.5 Display design principles
- BEFORE: Three of these principles deserve a word of justification, because they are the ones most often broken.
- AFTER: Grey at rest, one source per fact and ground knowledge only are the principles most often broken, so each needs a word of justification.

### 6.5 Display design principles
- BEFORE: **One source per fact.** When a value appears in several places on one screen — in a picture, a table, a summary card and a header — the copies are fed by different code paths and sooner or later show different values, or the same value with different ages.
- AFTER: **One source per fact.** When a value appears in several places on one screen (in a picture, a table, a summary card and a header), the copies are fed by different code paths and sooner or later show different values, or the same value with different ages.

### 6.5 Display design principles
- BEFORE: **Ground knowledge only.** A display that shows a value the ground cannot know — a simulator's truth, or a model's expectation presented as a measurement — teaches operators to trust something that will not exist in flight. This principle is the reason predictions are labelled, ground-derived values are marked as such, and station measurements are distinguished from spacecraft telemetry.
- AFTER: **Ground knowledge only.** A display that shows a value the ground cannot know, such as a simulator's truth or a model's expectation presented as a measurement, teaches operators to trust something that will not exist in flight. For the same reason predictions are labelled, ground-derived values are marked as such, and station measurements are distinguished from spacecraft telemetry.

### 6.6.2 Ground limits and on-board monitors
- BEFORE: Of the parameters with ground limits on EOSAT-1, 30 have no on-board monitor — among them the per-line currents, the gyro temperature, the position dilution of precision of the Global Positioning System (GPS) receiver, the on-board buffer fills and the telemetry rate parameters; and 15 parameters monitored on board have no ground limit.
- AFTER: Of the parameters with ground limits on EOSAT-1, 30 have no on-board monitor (among them the per-line currents, the gyro temperature, the position dilution of precision of the Global Positioning System (GPS) receiver, the on-board buffer fills and the telemetry rate parameters), and 15 parameters monitored on board have no ground limit.

### 6.6.3 Setting limits
- BEFORE: Three practical rules prevent most limit problems.
- AFTER: The following practical rules prevent most limit problems.

### 6.6.3 Setting limits
- BEFORE: The ground limit on the time since the last synchronisation is yellow at 12 hours and red at 24 hours, and a clock that has never been synchronised — for example straight after a reboot — reads red on purpose, because that is exactly the condition the synchronisation cards (LEOP-006, NOM-008) exist to close.
- AFTER: The ground limit on the time since the last synchronisation is yellow at 12 hours and red at 24 hours, and a clock that has never been synchronised (for example straight after a reboot) reads red on purpose, because the synchronisation cards (LEOP-006, NOM-008) exist to close that condition.

### 6.6.5 Staleness
- BEFORE: A value that has stopped updating is not wrong; it is old. But an operator who reads an old value as current will decide on a spacecraft state that no longer exists.
- AFTER: A value that has stopped updating may still be correct for the moment it was sampled, but an operator who reads an old value as current will decide on a spacecraft state that no longer exists.

### 6.6.5 Staleness
- BEFORE: A console that applied a single eight-second threshold to every value would show the thermal displays as "stale" for most of every minute and the beacon for most of every thirty seconds — in the one mission phase when the beacon is the only telemetry there is.
- AFTER: A console that applied a single eight-second threshold to every value would show the thermal displays as "stale" for most of every minute and the beacon for most of every thirty seconds, even in the one mission phase when the beacon is the only telemetry there is.

### 6.6.5 Staleness
- BEFORE: Parameters that belong to no periodic report — values fetched on demand — use fixed thresholds of 300 s and 900 s, because a diagnostic value read once stays useful for minutes.
- AFTER: Parameters that belong to no periodic report (values fetched on demand) use fixed thresholds of 300 s and 900 s, because a diagnostic value read once stays useful for minutes.

### 6.6.5 Staleness
- BEFORE: A fourth state completes the set: **not enabled**. If every report that carries a parameter is disabled, or has never been seen, the value is not stale telemetry; it is telemetry nobody has asked for. The right response is to enable the report (TC[3,5]), not to investigate the link.
- AFTER: A fourth state, **not enabled**, completes the set. If every report that carries a parameter is disabled, or has never been seen, nobody has yet asked for that telemetry, and the right response is to enable the report (TC[3,5]) rather than to investigate the link.

### 6.7 Alarms and acknowledgement
- BEFORE: Getting the alarm system right decides whether the room notices the one thing that matters among the many that do not.
- AFTER: The design of the alarm system decides whether the room notices one significant condition among many insignificant ones.

### 6.7.2 The alarm life cycle
- BEFORE: A transient that nobody saw is never silently erased: it stays on the list, marked as returned to normal, until someone acknowledges it.
- AFTER: A transient that nobody saw stays on the list, marked as returned to normal, until someone acknowledges it.

### 6.7.3 Return to normal
- BEFORE: A ground limit alarm returns to normal when the parameter comes back inside its limit, with hysteresis, or when it is superseded by a transition on the same parameter — a yellow alarm that becomes red is replaced by a red one, because the old band is no longer the condition.
- AFTER: A ground limit alarm returns to normal when the parameter comes back inside its limit, with hysteresis, or when it is superseded by a transition on the same parameter: a yellow alarm that becomes red is replaced by a red one, because the old band is no longer the condition.

### 6.7.4 Live and played-back telemetry
- BEFORE: On EOSAT-1, played-back telemetry never raises, updates or clears a live alarm; it is archived and analysed off-line. The reason is simple: an over-temperature that happened an orbit ago and has since cleared should not appear as a new alarm in the middle of the current pass, and a back-to-limits report recorded during the gap in contact should not clear an alarm whose condition is visible now.
- AFTER: On EOSAT-1, played-back telemetry never raises, updates or clears a live alarm; it is archived and analysed off-line, because an over-temperature that happened an orbit ago and has since cleared should not appear as a new alarm in the middle of the current pass, and a back-to-limits report recorded during the gap in contact should not clear an alarm whose condition is visible now.

### 6.7.5 Acknowledgement
- BEFORE: Acknowledging an alarm says "I have seen this". It does not say "this is resolved", and it does not say "this does not matter". Four rules make acknowledgement meaningful.
- AFTER: Acknowledging an alarm says "I have seen this"; it says nothing about whether the alarm is resolved or whether it matters. Acknowledgement carries information only if the team keeps the following rules.

### 6.7.5 Acknowledgement
- BEFORE: An acknowledgement nobody hears is a private act.
- AFTER: An acknowledgement made only on the console tells nobody else in the room.

### 6.7.6 Priorities, floods and expected alarms
- BEFORE: Human-factors guidance for control rooms treats alarm prioritisation, the silence, acknowledge and reset functions, and alarm processing — filtering and suppressing alarms that carry no information in the current state — as core parts of alarm design [7]. Four techniques apply directly to spacecraft operations.
- AFTER: Human-factors guidance for control rooms treats alarm prioritisation, the silence, acknowledge and reset functions, and alarm processing (filtering and suppressing alarms that carry no information in the current state) as core parts of alarm design [7]. The following techniques apply directly to spacecraft operations.

### 6.7.6 Priorities, floods and expected alarms
- BEFORE: - **Shelve with a reason and an expiry.** An alarm known to be spurious — a failed sensor, for example — can be shelved: removed from the live list for a stated time, with a reason, logged, and returned automatically when the time expires.
- AFTER: - **Shelve with a reason and an expiry.** An alarm known to be spurious, from a failed sensor for example, can be shelved: removed from the live list for a stated time, with a reason, logged, and returned automatically when the time expires.

### 6.7.6 Priorities, floods and expected alarms
- BEFORE: Shelving without an expiry is how a real alarm is lost months later.
- AFTER: An alarm shelved without an expiry can hide a real fault months later.

### 6.7.7 From alarm to card
- BEFORE: 1. by **parameter**, for limit and monitor alarms — bus voltage, battery voltage or state of charge lead to CTG-001 (under-voltage load shed), a per-line current to CTG-012 (over-current response), wheel speed to CTG-007 (reaction wheel anomaly);
- AFTER: 1. by **parameter**, for limit and monitor alarms: bus voltage, battery voltage or state of charge lead to CTG-001 (under-voltage load shed), a per-line current to CTG-012 (over-current response), wheel speed to CTG-007 (reaction wheel anomaly);

### 6.7.7 From alarm to card
- BEFORE: 2. by **event**, for event alarms — an EPS safe-mode entry to CTG-005, a star tracker blinding to CTG-008, a loss of GPS lock to CTG-027; and
- AFTER: 2. by **event**, for event alarms: an EPS safe-mode entry to CTG-005, a star tracker blinding to CTG-008, a loss of GPS lock to CTG-027; and

### 6.7.7 From alarm to card
- BEFORE: 3. by **subsystem**, as a catch-all — so that every alarm carries some starting point.
- AFTER: 3. by **subsystem**, as a catch-all, so that every alarm carries some starting point.

### 6.7.7 From alarm to card
- BEFORE: An alarm on the age of the on-board clock links to NOM-008, the nominal clock-synchronisation card, because a stale clock is not a fault to be contained but a clock to be set. The link is a starting point, not a diagnosis: the operator still confirms that the card's trigger is met before using it (Chapter 17). The links are held in the database and checked automatically, so that a renamed card cannot silently unlink an alarm.
- AFTER: An alarm on the age of the on-board clock links to NOM-008, the nominal clock-synchronisation card, because the response to a stale clock is to set it. The link gives a starting point for diagnosis, and the operator still confirms that the card's trigger is met before using it (Chapter 17). The links are held in the database and checked automatically, so that renaming a card cannot unlink an alarm unnoticed.

### 6.8.2 Command stacks
- BEFORE: The stack lets commands be prepared and checked before the pass, so that the pass is spent sending and verifying, not composing.
- AFTER: The stack lets commands be prepared and checked before the pass, so that the pass is spent sending and verifying rather than composing.

### 6.8.4 Critical commands and two-step commanding
- BEFORE: ECSS requires at least two separate command actions for mission-critical and safety-critical functions — for example an arm or enable command followed by an execute command — and a separate execute command after a critical memory load, so that the loaded data can be verified first [9].
- AFTER: ECSS requires at least two separate command actions for mission-critical and safety-critical functions (for example an arm or enable command followed by an execute command) and a separate execute command after a critical memory load, so that the loaded data can be verified first [9].

### 6.8.4 Critical commands and two-step commanding
- BEFORE: Two-step protection is applied at two levels on EOSAT-1, and it is worth separating them.
- AFTER: On EOSAT-1, two-step protection is applied at two separate levels.

### 6.8.4 Critical commands and two-step commanding
- BEFORE: **On the ground**, every command marked critical needs two separate operator actions in the MCS — arm, then execute — rather than a single send.
- AFTER: **On the ground**, every command marked critical needs two separate operator actions in the MCS (arm, then execute) rather than a single send.

### 6.8.4 Critical commands and two-step commanding
- BEFORE: What neither level provides is the FD's authorisation between the two actions. That is the team's job: nothing marked caution or critical leaves a console without a spoken FD GO, read back by name (Chapter 4 §4.4.4 and Chapter 5 §5.3.4).
- AFTER: Neither level provides the FD's authorisation between the two actions; the team provides it. Nothing marked caution or critical leaves a console without a spoken FD GO, read back by name (Chapter 4 §4.4.4 and Chapter 5 §5.3.4).

### 6.9.1 Choosing a tool
- BEFORE: The usual outcome is a mature MCS for the core functions, with the mission's own procedures, rules and conventions — the subject of Chapters 4, 5 and 7 — around it.
- AFTER: The usual outcome is a mature MCS for the core functions, with the mission's own procedures, rules and conventions (the subject of Chapters 4, 5 and 7) around it.

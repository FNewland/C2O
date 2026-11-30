# Prose rewrite change log: ops_book/chapters/12_phases_readiness.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### Chapter 12 — Phases of Operations and Operational Readiness
- BEFORE: For EOSAT-1 a phase is not only a period on the calendar: it is a value held in the on-board computer that changes what the spacecraft protects and what it permits, and it is a state of the team that changes who is on console and which cards are open.
- AFTER: For EOSAT-1 a phase is a period on the calendar, a value held in the on-board computer that changes what the spacecraft protects and what it permits, and a state of the team that changes who is on console and which cards are open.

### 12.1.2 Why the spacecraft needs to know
- BEFORE: A counter that the ground sets by hand might look like bookkeeping. It is not, because on EOSAT-1 the phase changes what the spacecraft does.
- AFTER: A counter that the ground sets by hand might look like bookkeeping, but on EOSAT-1 the phase changes what the spacecraft does.

### 12.1.2 Why the spacecraft needs to know
- BEFORE: Fifteen are hardware protections — battery state of charge and bus voltage, battery, computer, wheel and amplifier temperatures, the reboot count, the internal bus — and are armed from separation, because LEOP is precisely when a mishandled spacecraft flattens its battery.
- AFTER: Fifteen are hardware protections (battery state of charge and bus voltage, battery, computer, wheel and amplifier temperatures, the reboot count, the internal bus) and are armed from separation, because LEOP is precisely when a mishandled spacecraft flattens its battery.

### 12.1.2 Why the spacecraft needs to know
- BEFORE: The design rule is that a phase gate belongs only on a rule whose trigger condition *is* the normal state of an uncommissioned spacecraft. Everything else protects from the first second.
- AFTER: As a design rule, a phase gate belongs only on a rule whose trigger condition *is* the normal state of an uncommissioned spacecraft; every other rule protects from the first second.

### 12.1.2 Why the spacecraft needs to know
- BEFORE: **A reboot takes the counter back.** If the on-board computer resets, it restarts in the boot loader and the counter returns to 3; when the application software boots again it reads 4, not 6.
- AFTER: **A reboot takes the counter back.** If the on-board computer resets, it restarts in the boot loader and the counter returns to 3; when the application software boots again it reads 4, even if it was 6 before the reset.

### 12.1.2 Why the spacecraft needs to know
- BEFORE: The recovery is not complete until the ground has re-enabled the housekeeping reports, re-set the clock and re-declared phase 6, which is why the software-upload card (NOM-006), whose last stage reboots the computer deliberately, ends with exactly those steps.
- AFTER: The recovery is not complete until the ground has re-enabled the housekeeping reports, re-set the clock and re-declared phase 6, so the software-upload card (NOM-006), whose last stage reboots the computer deliberately, ends with exactly those steps.

### 12.1.2 Why the spacecraft needs to know
- BEFORE: That is why the declaration is a card step behind a poll, and why the commissioning closure card reads back the whole spacecraft state before sending it (Chapter 15).
- AFTER: For both reasons the declaration is a card step behind a poll, and the commissioning closure card reads back the whole spacecraft state before sending it (Chapter 15).

### 12.1.3 The team's phase
- BEFORE: A team does not drift from LEOP staffing into commissioning staffing; it is told to change at a decision point.
- AFTER: A team moves from LEOP staffing to commissioning staffing on an instruction given at a decision point, instead of drifting from one to the other.

### 12.2.2 Reading the table
- BEFORE: Three properties of Table 12.2 are deliberate.
- AFTER: The following properties of Table 12.2 are deliberate.

### 12.2.2 Reading the table
- BEFORE: **Each exit criterion is observable.** "The attitude is stable" is not a criterion; "the attitude control has handed over automatically from detumbling to the Sun hold, body rates are below 0.5 °/s, and generation exceeds 40 W" is.
- AFTER: **Each exit criterion is observable.** "The attitude is stable" cannot be checked; "the attitude control has handed over automatically from detumbling to the Sun hold, body rates are below 0.5 °/s, and generation exceeds 40 W" can.

### 12.2.2 Reading the table
- BEFORE: **Each phase closes with a card, not a meeting.** The decision to leave LEOP is made at a poll on the loop, recorded in the log and executed by the step that sends the phase declaration.
- AFTER: **Each phase closes with a card step.** The decision to leave LEOP is made at a poll on the loop, recorded in the log and executed by the step that sends the phase declaration.

### 12.3.2 The operational readiness review
- BEFORE: Every line must be answered with a record, not an opinion.
- AFTER: Every line must be answered with a record rather than an opinion.

### 12.3.5 Reviews for a small team
- BEFORE: A university CubeSat team cannot assemble independent boards for ten reviews. It should not skip them either. Three adaptations keep the substance:
- AFTER: A university CubeSat team cannot assemble independent boards for ten reviews, but it should not skip them either. The following adaptations keep the substance:

### 12.3.5 Reviews for a small team
- BEFORE: What changes is the size of each record, not whether it exists.
- AFTER: Only the size of each record changes; every record must still exist.

### 12.4.1 Three sources
- BEFORE: A card set is not written by listing everything the spacecraft can do. It is derived from three sources, each of which yields a different family.
- AFTER: A card set is derived from three sources, each of which yields a different family, rather than written by listing everything the spacecraft can do.

### 12.4.2 From phases to cards
- BEFORE: The order is not the numerical order.
- AFTER: The flight order differs from the numerical order.

### 12.4.2 From phases to cards
- BEFORE: Only then are the loads that the rest of LEOP needs powered — heaters if their zones need heat, the attitude control electronics, the magnetometer, magnetorquers and GPS receiver — and detumbling commanded.
- AFTER: Only then are the loads that the rest of LEOP needs powered (heaters if their zones need heat, the attitude control electronics, the magnetometer, magnetorquers and GPS receiver) and detumbling commanded.

### 12.4.4 From the FMECA and the fault protection to contingency cards
- BEFORE: Some of the most common anomalies are on the ground — a station that did not track, a stale prediction — and the card set must cover the ground segment's failure modes as well as the spacecraft's.
- AFTER: Some of the most common anomalies are on the ground, such as a station that did not track or a stale prediction, and the card set must cover the ground segment's failure modes as well as the spacecraft's.

### 12.4.5 Checking the set
- BEFORE: A procedure written as a manual entry — how to do one thing — rarely says what comes next, and a set built from such entries has chains with gaps that only show when the phase is walked from end to end.
- AFTER: A procedure written as a manual entry, describing how to do one thing, rarely says what comes next, and a set built from such entries has chains with gaps that only show when the phase is walked from end to end.

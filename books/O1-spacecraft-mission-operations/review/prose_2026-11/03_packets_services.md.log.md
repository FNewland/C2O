# Prose rewrite log: 03_packets_services.md (agent P2a, 29 Nov 2026)

### Chapter 3 opening paragraph
- BEFORE: An operator does not write packets, but reads their consequences on every pass:
- AFTER: The mission control system writes the packets, and the operator reads their consequences on every pass:

### 3.2.2 The PUS secondary header
- BEFORE: If the ground wants a command executed later, it does not put a time in the command; it wraps the command in a scheduling request of service 11 (§3.4.7), which carries the execution time.
- AFTER: If the ground wants a command executed later, it wraps the command in a scheduling request of service 11 (§3.4.7), which carries the execution time.

### 3.2.2 The PUS secondary header
- BEFORE: This is what makes stored telemetry usable. A housekeeping report played back
- AFTER: Stored telemetry depends on it. A housekeeping report played back

### 3.3 Frames, at the level operators need
- BEFORE: The distinction is essential: a played-back packet is byte for byte the packet that was stored, so without the virtual channel the ground could not tell a three-hour-old alarm from a new one.
- AFTER: The virtual channel matters because a played-back packet is byte for byte the packet that was stored, so without it the ground could not tell a three-hour-old alarm from a new one.

### 3.4.2 Mission-specific subtypes
- BEFORE: The consequence for the operator is that a message type is learned from the mission's definition, not from memory of the standard or of a previous mission.
- AFTER: For the operator, this means learning each message type from the mission's own definition rather than from memory of the standard or of a previous mission.

### 3.4.3 Service 1: request verification
- BEFORE: "Read the notice, not the number" is the rule.
- AFTER: The operator therefore reads the text reason, because the code alone is ambiguous.

### 3.4.4 Service 3: housekeeping
- BEFORE: This is deliberate. Enabling a report is a commissioning step
- AFTER: The default is deliberate: enabling a report is a commissioning step

### 3.4.7 Service 11: time-based scheduling
- BEFORE: - **It executes commands, not decisions.** A time-tagged command cannot check telemetry or wait for a GO.
- AFTER: - **It cannot make decisions.** A time-tagged command cannot check telemetry or wait for a GO.

### 3.4.8 Service 12: on-board monitoring
- BEFORE: Reports are made on the transition, not continuously, so a parameter that stays out of limits for an hour produces one report, not thousands.
- AFTER: Reports are made only on the transition, so a parameter that stays out of limits for an hour produces one report.

### 3.4.8 Service 12: on-board monitoring
- BEFORE: A monitor whose validity condition is false is unchecked, not violated.
- AFTER: A monitor whose validity condition is false is skipped and reports no violation.

### 3.4.9 Service 15: on-board storage and retrieval
- BEFORE: EOSAT-1 empties the store automatically once the dump is complete. Two consequences follow. A dump started at LOW when HIGH was intended takes eight times as long and may not finish before LOS. And a dump released when the downlink is not active,
- AFTER: EOSAT-1 empties the store automatically once the dump is complete. A dump started at LOW when HIGH was intended therefore takes eight times as long and may not finish before LOS, and a dump released when the downlink is not active,

### 3.4.10 Services 18 and 19: on-board procedures and event-action
- BEFORE: §3.7 compares them; here is what each is.
- AFTER: §3.7 compares them; this section describes each.

### 3.5.2 Through the station
- BEFORE: so the delay a controller notices is not propagation but processing and telemetry cadence.
- AFTER: so the delay a controller notices comes from processing and telemetry cadence, and propagation adds almost nothing.

### 3.5.3 On board: acceptance
- BEFORE: That is what makes acceptance meaningful: a TM[1,1] says that the command was well formed and permitted in the present state.
- AFTER: A TM[1,1] therefore says that the command was well formed and permitted in the present state.

### 3.5.5 Back on the ground: verification
- BEFORE: TM[1,7] says that the software executed the function; it does not say that the transmitter is radiating at 128 kbit/s.
- AFTER: TM[1,7] says only that the software executed the function, which does not prove that the transmitter is radiating at 128 kbit/s.

### 3.6.4 Correlating and correcting
- BEFORE: There are two ways to correct the clock, and they are not the same operation.
- AFTER: There are two ways to correct the clock, and they leave the spacecraft in different states.

### 3.6.5 Why time matters to operators
- BEFORE: A clock reading a date in 2000 is therefore not a fault in the time code; it is a computer that has rebooted and not yet been synchronised.
- AFTER: A clock reading a date in 2000 therefore means that the computer has rebooted and has not yet been synchronised; the time code itself is working.

### 3.6.5 Why time matters to operators
- BEFORE: A time correction is therefore never a trivial command: it is planned outside imaging and outside any scheduled command, which is why NOM-008 lists both as preconditions.
- AFTER: A time correction is therefore planned outside imaging and outside any scheduled command, and NOM-008 lists both as preconditions.

### 3.7.3 Time-tagged commands
- BEFORE: Its simplicity is also its weakness. "Set fine pointing;
- AFTER: Being simple, it cannot react to telemetry. "Set fine pointing;

### 3.7.4 On-board control procedures
- BEFORE: If a step is rejected, the procedure stops: it does not skip ahead.
- AFTER: If a step is rejected, the procedure stops there and runs none of the later steps.

### 3.7.4 On-board control procedures
- BEFORE: The interlock, not the procedure, protects the spacecraft.
- AFTER: The protection comes from the arming interlock.


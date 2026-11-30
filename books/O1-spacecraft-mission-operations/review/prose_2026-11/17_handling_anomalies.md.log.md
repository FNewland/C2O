# Prose rewrite log: 17_handling_anomalies.md (EN, agent P2c, 29 Nov 2026)

Changes in file order. Each entry gives the full original and rewritten sentence(s) for the French pass.

### 17.1.1 Contingency and emergency
- BEFORE: Two words describe the response, not the event.
- AFTER: The two terms describe the response rather than the event.
### 17.1.3 Severity
- BEFORE: Severity is about consequences, not about the size of the telemetry excursion.
- AFTER: Severity measures consequences rather than the size of the telemetry excursion.
### 17.2.1 Detect
- BEFORE: The first job is not to react but to **confirm**.
- AFTER: The first job is to **confirm** the indication before reacting to it.
- BEFORE: The MCS offers the card most likely to apply (Chapter 6 §6.7.7), but the link is a starting point, not a diagnosis: the operator checks that the card's trigger box is met before naming it.
- AFTER: The MCS offers the card most likely to apply (Chapter 6 §6.7.7), but the link is only a starting point for the diagnosis, and the operator checks that the card's trigger box is met before naming it.
- BEFORE: The log entry is written now, not reconstructed after the pass.
- AFTER: The log entry is written at the time rather than reconstructed after the pass.
### 17.2.3 Diagnose
- BEFORE: An under-voltage that shed the transmitter line, which made the next pass silent, is one fault with three symptoms, not three faults.
- AFTER: An under-voltage that shed the transmitter line, which made the next pass silent, is one fault with three symptoms.
### 17.2.5 Close out
- BEFORE: The ticket, its life cycle and the review board are the subject of Chapter 11 §11.6; the point here is that close-out is part of the method, not paperwork after it.
- AFTER: The ticket, its life cycle and the review board are the subject of Chapter 11 §11.6; here close-out is treated as a step of the method in its own right rather than as paperwork after it.
### 17.2.6 Six principles
- BEFORE: Six principles go with the method. Each has been learnt by some mission the hard way.
- AFTER: The method comes with a set of principles, each learnt by some mission the hard way.
### 17.3 Fault management from the operator's view
- BEFORE: The question at the console is never "how is FDIR designed?" but "what has the spacecraft just done, why, and what does it expect me to do next?".
- AFTER: At the console the question is "what has the spacecraft just done, why, and what does it expect me to do next?".
### 17.3.2 On-board monitoring
- BEFORE: Disabling a monitor, for a test or because it is noisy, therefore silently disables any autonomy that hangs off it.
- AFTER: Disabling a monitor, for a test or because it is noisy, therefore disables without notice any autonomy that hangs off it.
### 17.3.3 Event-action rules
- BEFORE: the operator therefore confirms the effect in telemetry, not in the event log.
- AFTER: the operator therefore confirms the effect in telemetry rather than in the event log.
### 17.3.4 EOSAT-1's escalation ladder
- BEFORE: Fault management is not one threshold but a ladder: as a condition gets worse, the spacecraft's response gets broader.
- AFTER: Fault management works as a ladder of thresholds: as a condition gets worse, the spacecraft's response gets broader.
- BEFORE: - **Shedding slows the fall; it does not lift the bus.** The bus follows the battery.
- AFTER: - **Shedding only slows the fall.** The bus follows the battery.
- BEFORE: Loads switched off by a safe mode or by the power-subsystem mode are restored by the ground, not automatically.
- AFTER: Loads switched off by a safe mode or by the power-subsystem mode are restored only by the ground.
- BEFORE: From then on a pass can start silent, not because the radio has failed but because the spacecraft is protecting its battery.
- AFTER: From then on a pass can start silent with the radio healthy, because the spacecraft is protecting its battery.
### 17.6 Cascading failures
- BEFORE: 1. **Find the first event, not the first alarm.** Sort every event by its on-board time, not by its arrival on the ground;
- AFTER: 1. **Find the first event, which may not be the first alarm.** Sort every event by its on-board time rather than by its arrival on the ground;
### 17.8 Three illustrative cases on EOSAT-1
- BEFORE: The three cases below are illustrative: they are built from EOSAT-1's configuration and its cards, not from flight records.
- AFTER: The three cases below are illustrative: they are built from EOSAT-1's configuration and its cards rather than from flight records.
### 17.8.1 The silent pass that was a power problem
- BEFORE: The first event was a solar string, not the radio; the silent pass was the fourth consequence.
- AFTER: The first event was the loss of a solar string, and the silent pass was its fourth consequence.
### 17.8.2 A star tracker goes blind during imaging
- BEFORE: **Close out.** The lesson is a planning one: the planning tool's attitude check gains a Sun-exclusion constraint for each tracker. The card did not change.
- AFTER: **Close out.** The planning tool's attitude check gains a Sun-exclusion constraint for each tracker; the card did not change.
### 17.8.3 An unexpected reboot
- BEFORE: a team that waits for attitude or thermal housekeeping without re-enabling it has not found a new fault, only a forgotten step.
- AFTER: a team that waits for attitude or thermal housekeeping without re-enabling it is looking at a forgotten step rather than a new fault.
### 17.9.3 STEREO-B, 2014–2016: losing contact during a planned test
- BEFORE: a loss of contact is not the end of a mission, and a long, patient listening campaign
- AFTER: a loss of contact need not end a mission, and a long, patient listening campaign
### 17.9.4 Mars Climate Orbiter, 1999: a ground fault and a concern that was not escalated
- BEFORE: **For operations:** the ground segment, including its software, is the first suspect, not the last;
- AFTER: **For operations:** the ground segment, including its software, is the first suspect;

### Summary
- BEFORE: | Cascades | Find the first event, not the first alarm; the spacecraft's own responses are links of the chain; look for a second fault in the transition |
- AFTER: | Cascades | Find the first event, which may come before the first alarm; the spacecraft's own responses are links of the chain; look for a second fault in the transition |


# Prose rewrite log: 18_contingency_cards.md (EN, agent P2c, 29 Nov 2026)

Changes in file order. Each entry gives the full original and rewritten sentence(s) for the French pass.

### 18.1.1 Numbers and groups
- BEFORE: The card numbers follow the order in which the simulator procedures were written, not the subsystem they belong to:
- AFTER: The card numbers follow the order in which the simulator procedures were written rather than the subsystem they belong to:
### 18.1.2 Spreads and quick cards
- BEFORE: A quick card is an outline, not a cut-down procedure.
- AFTER: A quick card is an outline in its own right rather than a cut-down procedure.
### 18.1.3 Triggers and severities
- BEFORE: Good triggers are written as the operator first sees the problem, not as the designer describes the fault.
- AFTER: Good triggers describe the problem as the operator first sees it rather than the fault as the designer describes it.
### 18.2 Using a contingency card
- BEFORE: The ground then completes, confirms or undoes the on-board response; it does not repeat it.
- AFTER: The ground then completes, confirms or undoes the on-board response without repeating it.
### 18.3 Power and thermal
- BEFORE: The emergency boundary for the group: a battery that keeps falling in sunlight after everything has been shed, or a state of charge below 10 %, is EMG-002; a heater stuck on with a temperature rising out of control is EMG-006.
- AFTER: A battery that keeps falling in sunlight after everything has been shed, or a state of charge below 10 %, crosses the group's emergency boundary into EMG-002; a heater stuck on with a temperature rising out of control is EMG-006.
### 18.4 Attitude
- BEFORE: The emergency boundary for the group: body rates above 2°/s on any axis mean the spacecraft is tumbling, and that is EMG-005.
- AFTER: Body rates above 2°/s on any axis mean the spacecraft is tumbling, which is the group's emergency boundary and the trigger for EMG-005.
### 18.5 Communications
- BEFORE: The emergency boundary for the group: no telemetry for two or more consecutive pass windows is EMG-004.
- AFTER: No telemetry for two or more consecutive pass windows is the group's emergency boundary, EMG-004.
### 18.7 Payload and propulsion
- BEFORE: Its recovery objective is not to fix the thruster but to isolate the propellant and to know exactly how much velocity change remains.
- AFTER: Its recovery objective is to isolate the propellant and to know exactly how much velocity change remains, rather than to fix the thruster.

### Summary
- BEFORE: | Triggers | Written as the console first shows the problem, not as the designer names the fault |
- AFTER: | Triggers | Written as the console first shows the problem, in the operator's terms rather than the designer's name for the fault |


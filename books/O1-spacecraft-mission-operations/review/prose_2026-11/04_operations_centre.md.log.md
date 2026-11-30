# Prose rewrite log: 04_operations_centre.md (agent P2a, 29 Nov 2026)

### Recommended background
- BEFORE: The ground-segment architecture itself — stations, mission control system, flight dynamics system, sizing — is treated from the designer's side
- AFTER: The ground-segment architecture itself (stations, mission control system, flight dynamics system, sizing) is treated from the designer's side

### Chapter 4 opening paragraph
- BEFORE: An operations centre is not a room full of screens. It is an organisation that has been given a spacecraft, a set of rules for flying it, and a building to do it in.
- AFTER: An operations centre is an organisation that has been given a spacecraft, a set of rules for flying it, and a building to do it in.

### Learning objectives (objective 1)
- BEFORE: 1. Describe the rooms of a mission operations centre — main control room, support rooms, backroom, flight dynamics and network control, backup centre — and state the function each serves
- AFTER: 1. Describe the rooms of a mission operations centre (main control room, support rooms, backroom, flight dynamics and network control, backup centre) and state the function each serves

### Learning objectives (closing note)
- BEFORE: Software products are named as examples, not endorsements.
- AFTER: Software products are named only as examples, and naming one does not endorse it.

### 4.1.2 The operations centre as a system
- BEFORE: The operations centre is a system of four kinds of element: **people** and their roles, training and certification (Chapter 13); **rules** — procedures (Chapter 7), the authority structure (§4.4) and the voice-loop conventions (Chapter 5); **tools** — the MCS (Chapter 6), planning (Chapter 8), flight dynamics (Chapter 9), the station network (Chapter 10) and the archive (Chapter 11); and **facilities** — rooms, consoles, wall displays, voice system, network, power and a backup site.
- AFTER: The operations centre is a system of four kinds of element. **People** come with their roles, training and certification (Chapter 13). **Rules** are the procedures (Chapter 7), the authority structure (§4.4) and the voice-loop conventions (Chapter 5). **Tools** are the MCS (Chapter 6), planning (Chapter 8), flight dynamics (Chapter 9), the station network (Chapter 10) and the archive (Chapter 11). **Facilities** are the rooms, consoles, wall displays, voice system, network, power and a backup site.

### 4.2.1 The main control room
- BEFORE: People who are in the room but not on the loop — visitors, managers, students observing — sit behind a glass wall or at the back, and do not speak on the loop.
- AFTER: People who are in the room but not on the loop (visitors, managers, students observing) sit behind a glass wall or at the back, and do not speak on the loop.

### 4.2.2 Support rooms and the backroom
- BEFORE: The people in the main control room are not the only people working the pass. Behind them stands a larger group of specialists who do not command the spacecraft but who analyse, advise and prepare.
- AFTER: Behind the people in the main control room stands a larger group of specialists who also work the pass: they analyse, advise and prepare, without commanding the spacecraft.

### 4.2.2 Support rooms and the backroom
- BEFORE: Each front-room controller is supported by specialists in **back rooms** around the perimeter of the main control room — "dozens more experts" in the words of NASA's own fact sheet [5].
- AFTER: Each front-room controller is supported by specialists in **back rooms** around the perimeter of the main control room, "dozens more experts" in the words of NASA's own fact sheet [5].

### 4.2.2 Support rooms and the backroom
- BEFORE: For a small mission the backroom is often not a separate room but a set of people on call: the satellite manufacturer's engineers, the payload provider, the flight software team. What matters is not the wall between them and the control room but three conventions:
- AFTER: For a small mission the backroom is often a set of people on call rather than a separate room: the satellite manufacturer's engineers, the payload provider, the flight software team. With or without a wall between them and the control room, three conventions apply:

### 4.2.3 Flight dynamics, planning and network control
- BEFORE: Its products — the orbit solution, the pass and eclipse predictions, the manoeuvre plan — are delivered to the control room before they are needed.
- AFTER: Its products (the orbit solution, the pass and eclipse predictions, the manoeuvre plan) are delivered to the control room before they are needed.

### 4.2.6 The simulation room
- BEFORE: while the simulation officer — the person who runs the scenario and injects the failures — works from a separate room or a screened position.
- AFTER: while the simulation officer (the person who runs the scenario and injects the failures) works from a separate room or a screened position.

### 4.3.1 The seven consoles
- BEFORE: That separation is a rule of the room, not a feature of the tool, and it is the first thing a small team loses when one person holds several consoles (§4.6).
- AFTER: That separation is a rule of the room that the tool does not enforce, and it is the first thing a small team loses when one person holds several consoles (§4.6).

### 4.3.1 The seven consoles
- BEFORE: The reason is that the beacon is the spacecraft's last independent downlink — the path that tells the ground whether the on-board computer is alive — and switching it off is a platform-survival decision, not a link-configuration one.
- AFTER: The beacon is the spacecraft's last independent downlink, the path that tells the ground whether the on-board computer is alive, so switching it off is a decision about platform survival rather than link configuration.

### 4.3.1 The seven consoles
- BEFORE: The same pattern — visibility wider than authority — runs through the whole configuration (§4.3.4).
- AFTER: The same pattern, with visibility wider than authority, runs through the whole configuration (§4.3.4).

### 4.3.2 Eleven roles on seven consoles
- BEFORE: The products — the orbit solution and its age, the pass and eclipse predictions, the manoeuvre plan — are what every other position flies by.
- AFTER: The products (the orbit solution and its age, the pass and eclipse predictions, the manoeuvre plan) are what every other position flies by.

### 4.3.2 Eleven roles on seven consoles
- BEFORE: Note the name: the attitude console is called Flight Dynamics because
- AFTER: The attitude console is called Flight Dynamics because

### 4.3.3 Position by position
- BEFORE: Table 4.2 says what each console owns. What it cannot say is what each position *protects* — what goes wrong if the seat is empty — and how the position behaves on shift.
- AFTER: Table 4.2 says what each console owns. It cannot show what each position *protects*, meaning what goes wrong if the seat is empty, or how the position behaves on shift.

### 4.3.3 Position by position
- BEFORE: **Flight Director — protects the decision process.** The FD owns no subsystem,
- AFTER: **The Flight Director** protects the decision process. The FD owns no subsystem,

### 4.3.3 Position by position
- BEFORE: The FD watches *state* rather than parameters — mission phase, spacecraft and subsystem modes, the on-board FDIR alert level, unacknowledged alarms, pass time remaining against plan remaining — and asks the subsystem engineers for interpretation rather than interpreting telemetry.
- AFTER: The FD watches *state* rather than parameters (mission phase, spacecraft and subsystem modes, the on-board FDIR alert level, unacknowledged alarms, pass time remaining against plan remaining) and asks the subsystem engineers for interpretation rather than interpreting telemetry.

### 4.3.3 Position by position
- BEFORE: **FDIR / Systems — protects the integrity of execution.** At ESA
- AFTER: **FDIR / Systems** protects the integrity of execution. At ESA

### 4.3.3 Position by position
- BEFORE: **Power & Thermal — protects the energy balance and the temperature limits.** It calls the FD
- AFTER: **Power & Thermal** protects the energy balance and the temperature limits. It calls the FD

### 4.3.3 Position by position
- BEFORE: **Flight Dynamics (AOCS) — protects pointing and momentum.** It confirms
- AFTER: **Flight Dynamics (AOCS)** protects pointing and momentum. It confirms

### 4.3.3 Position by position
- BEFORE: **TT&C — protects the link.** Its polls
- AFTER: **TT&C** protects the link. Its polls

### 4.3.3 Position by position
- BEFORE: **Payload Operations — protects the payload and the mission return.** It never captures
- AFTER: **Payload Operations** protects the payload and the mission return. It never captures

### 4.3.3 Position by position
- BEFORE: **Propulsion — protects the propellant and the burn.** It arms
- AFTER: **Propulsion** protects the propellant and the burn. It arms

### 4.3.4 Seeing versus commanding
- BEFORE: the FD sees everything. This is deliberate. A study of voice loops
- AFTER: the FD sees everything. The overlap is deliberate. A study of voice loops

### 4.3.4 Seeing versus commanding
- BEFORE: The opposite mistake — giving every console authority over everything — is common in student operations and in early-stage tools. It feels efficient. It removes the protection that a commanding scope gives:
- AFTER: The opposite mistake, giving every console authority over everything, is common in student operations and in early-stage tools. It feels efficient, but it removes the protection that a commanding scope gives:

### 4.4.3 Reading the matrix
- BEFORE: The FD does not invent actions for others to execute; the FD answers requests. This keeps the person who knows the subsystem in charge of proposing what to do with it.
- AFTER: The FD answers requests and does not invent actions for others to execute, which keeps the person who knows the subsystem in charge of proposing what to do with it.

### 4.4.3 Reading the matrix
- BEFORE: Those actions require the whole room to be ready for them, not just the two people involved.
- AFTER: Those actions require the whole room to be ready for them, including the positions that are not directly involved.

### 4.4.4 What the tools enforce and what the team enforces
- BEFORE: Commands marked critical in the command database — on-board computer reboot and switchover, burn loading and arming, mission-phase declaration — need two separate operator actions, arm and then execute.
- AFTER: Commands marked critical in the command database (on-board computer reboot and switchover, burn loading and arming, mission-phase declaration) need two separate operator actions, arm and then execute.

### 4.4.5 When the ground is not in the loop
- BEFORE: The operations centre's authority over on-board autonomy is exercised in advance — by agreeing the rules, their thresholds and which are enabled — and afterwards, by reviewing what fired.
- AFTER: The operations centre exercises its authority over on-board autonomy at two times: in advance, by agreeing the rules, their thresholds and which are enabled, and afterwards, by reviewing what fired.

### 4.5.1 What drives staffing
- BEFORE: **Phase risk.** Irreversible first-time actions — separation, deployment, the first switch-on of each unit, the first manoeuvre — need the most people, because they are where the unknowns are.
- AFTER: **Phase risk.** Irreversible first-time actions (separation, deployment, the first switch-on of each unit, the first manoeuvre) need the most people, because they are where the unknowns are.

### 4.5.2 Staffing profile for EOSAT-1
- BEFORE: The counts are examples, not configuration values: each mission chooses its own,
- AFTER: The counts are illustrative and do not come from the configuration: each mission chooses its own,

### 4.5.3 Shifts and fatigue
- BEFORE: - **Between passes is work.** Debriefing the last pass, preparing the next, reading ahead in the next procedure — and resting, eating and drinking — are all part of the shift.
- AFTER: - **Between passes is work.** Debriefing the last pass, preparing the next and reading ahead in the next procedure are all part of the shift, and so are resting, eating and drinking.

### 4.5.4 Lights-out and on-call operations
- BEFORE: The commercial operator Planet describes its nominal operations as fully automated — pass commanding, contact scheduling, fleet reporting and delivery to the image pipeline — with weekly on-call rotations
- AFTER: The commercial operator Planet describes its nominal operations as fully automated (pass commanding, contact scheduling, fleet reporting and delivery to the image pipeline), with weekly on-call rotations

### 4.5.4 Lights-out and on-call operations
- BEFORE: Lights-out operation does not remove the positions of Table 4.2; it moves them.
- AFTER: In lights-out operation the positions of Table 4.2 still exist, but their duties are exercised at other times.

### 4.5.4 Lights-out and on-call operations
- BEFORE: The rules for what the automation may do on its own — which passes it may command, which alarms wake a person, which actions always wait for a human — are operations rules like any other,
- AFTER: The rules for what the automation may do on its own (which passes it may command, which alarms wake a person, which actions always wait for a human) are operations rules like any other,

### 4.6 Small teams
- BEFORE: The seven consoles of EOSAT-1 are positions, not people: a team of three can hold all seven, as long as it knows which combinations are safe.
- AFTER: The seven consoles of EOSAT-1 are positions, and one person can hold several: a team of three can hold all seven, as long as it knows which combinations are safe.

### 4.6.4 A three-person shift in practice
- BEFORE: and both operators answer for all the consoles they hold, console by console: "Power and thermal, go. TT&C, go. FDIR, go." — a habit that keeps every console's status explicit even when one person holds three.
- AFTER: and both operators answer for all the consoles they hold, console by console ("Power and thermal, go. TT&C, go. FDIR, go."), a habit that keeps every console's status explicit even when one person holds three.

### 4.7 Real operations centres from public sources
- BEFORE: Three lessons follow from the comparison.
- AFTER: The comparison brings out the following points.

### 4.7 Real operations centres from public sources
- BEFORE: Most of the operations centre's attention goes to deciding which of many alerts deserves action — the same problem the alarm design of Chapter 6 and the anomaly method of Chapter 17 address.
- AFTER: Most of the operations centre's attention goes to deciding which of many alerts deserves action, which is the problem the alarm design of Chapter 6 and the anomaly method of Chapter 17 address.

### 4.4.4 What the tools enforce and what the team enforces
- BEFORE: The tool records voice-loop access, not what was said.
- AFTER: The tool records who had access to each voice loop but nothing of what was said.


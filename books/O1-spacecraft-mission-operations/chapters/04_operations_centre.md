# Chapter 4 — The Operations Centre: Layout, Positions and Authority

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations); ECSS-E-ST-70-11C Rev.1 (Space segment operability), for the operability clauses on telecommand verification and critical commands. This chapter builds on the flight example of Chapter 2 (EOSAT-1, its five ground stations and its modes) and on the telecommand life cycle of Chapter 3. The ground-segment architecture itself (stations, mission control system, flight dynamics system, sizing) is treated from the designer's side in the ground-segment chapter of *Concurrent Spacecraft Design*; this chapter takes the same ground segment and asks who sits where, who decides, and who presses the button.

An operations centre is an organisation that has been given a spacecraft, a set of rules for flying it, and a building to do it in. The screens matter, but they come last: first come the people, the authority each person holds, and the conventions that stop two people commanding the same spacecraft at the same time. This chapter describes the rooms of a mission operations centre (MOC), the positions that staff them and the lines of authority between those positions. It uses one canonical position table for the whole book, built on the seven consoles of the open EOSAT-1 mission control system (MCS), and shows how the eleven operational roles found in agency practice map onto those seven consoles as combined or support duties. It then sets out the GO/NO-GO matrix that decides who may authorise what, how staffing changes from launch to routine operations, how the seven consoles collapse onto teams of three, five and seven people, and what four publicly documented operations centres look like.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the rooms of a mission operations centre (main control room, support rooms, backroom, flight dynamics and network control, backup centre) and state the function each serves
2. Assign the eleven operational roles to the seven EOSAT-1 consoles, and justify each combined or support duty in terms of what the role watches, commands and protects
3. Use the GO/NO-GO matrix to determine, for a given operational situation, which position calls the poll, which positions must respond and what the Flight Director authorises
4. Plan a staffing profile for each mission phase from the contact statistics of the ground-station network and the autonomy of the spacecraft
5. Map the seven consoles onto teams of three, five and seven people, and identify the combinations of duties that must not be held by one person
6. Compare publicly documented operations centres (the European Space Agency, ESA; the US National Aeronautics and Space Administration, NASA; the Canadian Space Agency; and a commercial small-satellite operator) and explain how their organisation follows from their missions

Real operations centres named in this chapter are described only from their operators' public sources. Software products are named only as examples, and naming one does not endorse it.

---

## 4.1 What an operations centre is for

The ground-segment chapter of *Concurrent Spacecraft Design* (Chapter 17) lists the functions of a ground segment: telemetry processing, telecommand generation, pass scheduling, monitoring and control, flight dynamics and anomaly management [14]. A designer sizes those functions. An operator has to *perform* them, many times a day, often under time pressure, and always with a record of who did what. The operations centre is the place where that performance happens.

### 4.1.1 Four things the centre must do every day

Every operations centre, from an agency's main control room to a university laboratory with three laptops, does four things.

1. **It keeps the spacecraft safe**: the team notices when something is wrong, can put the spacecraft in a state that survives until the next contact, and never sends a command it cannot verify (Chapters 6, 17 and 18).
2. **It makes the spacecraft useful**, planning and executing the activities that produce the mission's return within its power, thermal, data and propellant budgets (Chapter 8).
3. **It knows where the spacecraft is and will be**: orbit determination, pass prediction and manoeuvre planning (Chapter 9).
4. **It keeps a record** of every command, alarm, decision and anomaly, which lets a new shift take over, lets an anomaly review board reconstruct an event, and turns a lesson into a change to a procedure (Chapters 5 and 11).

### 4.1.2 The operations centre as a system

The operations centre is a system of four kinds of element. **People** come with their roles, training and certification (Chapter 13). **Rules** are the procedures (Chapter 7), the authority structure (§4.4) and the voice-loop conventions (Chapter 5). **Tools** are the MCS (Chapter 6), planning (Chapter 8), flight dynamics (Chapter 9), the station network (Chapter 10) and the archive (Chapter 11). **Facilities** are the rooms, consoles, wall displays, voice system, network, power and a backup site.

The four interact. A tool that lets anyone send any command shifts the burden of safety onto the rules and the people. A rule that says "the Flight Director authorises every mode change" is useful only if the Flight Director can hear and see the person asking; a room that puts the payload engineer behind a pillar defeats it. Good operations centres are designed as a whole. ECSS-E-ST-70C accordingly treats the engineering of the ground segment and of mission operations in one standard [1].

### 4.1.3 Terms used in this book

Three words are easily confused and the book uses them precisely.

- A **role** is a job: Flight Director, power engineer, ground segment engineer. It is defined by what the person protects, watches, commands and decides.
- A **console** (or **position**) is a configured workstation of the MCS: a set of displays the holder may see and a set of commands the holder may send. EOSAT-1's MCS has seven.
- A **seat** is a physical place in a room. One seat can host one console; one person can hold one or more consoles; one console can host more than one role.

When this chapter says "the Power & Thermal console", it means the configured workstation; when it says "the thermal engineer", it means the role, who may well be sitting at that console beside the power engineer.

---

## 4.2 Layout of an operations centre

An operations centre is usually a set of rooms rather than one. Figure 4.1 shows a generic arrangement, drawn for a small Earth-observation mission such as EOSAT-1 but recognisable in every agency centre described in §4.7.

![Figure 4.1](figures/out/fig_b2_04_1_moc_layout.png)

**Figure 4.1** — Generic floor plan of a mission operations centre: the main control room with consoles facing a shared wall display, the Flight Director's seat placed with a line of sight to every console, and the surrounding support rooms (flight dynamics, project and engineering support, ground-station network control), a simulation room that is physically separate from the control room, and a backup control centre at another site connected over the network.

<!-- FIG: Plan view, not to scale. Centre: Main Control Room with two curved rows of consoles facing a wall display (labels: ground track and pass countdown; spacecraft overview; alarm summary; plan timeline). FD seat at rear centre of front row arc with dashed sight lines to every console. Seven console boxes labelled with the EOSAT-1 console names (Flight Director; FDIR / Systems; Power & Thermal; Flight Dynamics (AOCS); TT&C; Payload Operations; Propulsion). Around the MCR: "Support room (backroom engineers)", "Flight dynamics room", "Project / customer room (glass wall)", "Network and station control", "Simulation room (separate, training only)". Off to one side with a network link: "Backup control centre (other site)". House style oer_style.py; label text >= 6.5 pt; greyscale-legible. Source: this chapter §4.2; ESA MCR/DCR [3]; NASA front room/back room [5]; CSA backup facility [7]. -->

<!-- PHOTO: cyber range — a wide view of the uOttawa-IBM Cyber Range room showing rows of consoles facing a shared wall display, ideally with the wall showing a ground track or overview picture; no identifiable faces needed. -->

### 4.2.1 The main control room

The main control room (MCR) is where the team that commands the spacecraft sits during a pass. Its design follows from three requirements.

**Every commanding position must be able to reach the decision-maker at once.** The Flight Director (FD) authorises every action that changes the spacecraft's state (§4.4). That authorisation is spoken on the voice loop, but in a co-located room it is also visual: an operator who is about to send a power-on command looks across at the FD and receives a nod as well as a "go". Rooms are therefore laid out so that the FD has a line of sight to every console: a horseshoe or two shallow arcs with the FD at the back of the front row or at the apex.

**Every position must see the shared picture without turning round.** A wall display at the front of the room carries what everyone needs: the ground track and the countdown to the next acquisition of signal (AOS) or loss of signal (LOS), a one-glance spacecraft overview, the summary of unacknowledged alarms, and the plan for the current pass. Chapter 6 §6.5 describes how such overview displays are designed: grey when nominal, colour only for what needs attention.

**Each console must give its holder the detail the wall cannot.** The individual console carries the subsystem displays, the command stack and the procedure in execution. A typical console has two or three screens: one for the subsystem picture and its parameter table, one for the procedure and command stack, and one for the alarm list, plots or the log.

The number of consoles in the room follows the number of positions that must be staffed during the most demanding phase, usually launch and early orbit (LEOP). NASA's Johnson Space Center lists fourteen console positions in the flight control room it used for the uncrewed Artemis I flight [6]; the space shuttle's flight control room was staffed by about twenty flight controllers when in use, and the International Space Station's by about a dozen [5]. A small-satellite control room needs fewer: EOSAT-1's has seven consoles (§4.3).

Two rules about the room itself apply everywhere.

- **The room is quiet.** Conversation that is not about the spacecraft takes place outside. People who are in the room but not on the loop (visitors, managers, students observing) sit behind a glass wall or at the back, and do not speak on the loop. Chapter 5 §5.4 covers the corresponding voice-loop discipline.
- **The room has one clock.** All displays, logs and voice call-outs use the same time reference, normally Coordinated Universal Time (UTC), alongside mission elapsed time for launch-relative events. Chapter 3 explains how on-board time is correlated with ground time; the room must never mix local time with UTC on the wall.

### 4.2.2 Support rooms and the backroom

Behind the people in the main control room stands a larger group of specialists who also work the pass: they analyse, advise and prepare, without commanding the spacecraft.

NASA's terminology is useful here. The controllers in the main control room are the **front room**. Each front-room controller is supported by specialists in **back rooms** around the perimeter of the main control room, "dozens more experts" in the words of NASA's own fact sheet [5]. The front-room controller talks to the FD on the FD's loop and to their own back room on a separate front-to-back loop [8] (Chapter 5 §5.2). During the Artemis I flight, engineering support teams in mission evaluation rooms were staffed around the clock [6]. A training overview published on NASA's technical reports server describes trainees certifying first at a back-room position before becoming front-room controllers, and gives about 18 months to the first certification in its example [9].

ESA's European Space Operations Centre (ESOC) in Darmstadt draws a different line. During LEOP a mission's team works in the large Main Control Room; for routine operations each mission is controlled from a smaller Dedicated Control Room [3][4]. Around the flight control team, ESA lists support functions that are not in the control room at all: flight dynamics specialists led by a Flight Dynamics Coordinator, on-board software engineers, spacecraft analysts who maintain the telemetry and telecommand database, and engineering support helpdesks for computers, control rooms, networks and ground stations [2].

For a small mission the backroom is often a set of people on call rather than a separate room: the satellite manufacturer's engineers, the payload provider, the flight software team. With or without a wall between them and the control room, three conventions apply:

1. **The backroom advises; the front room commands.** A backroom engineer who sees a problem tells the front-room controller of that subsystem, who decides whether to raise it on the FD's loop.
2. **The backroom listens.** Backroom engineers monitor the relevant loops so that they can follow the pass without being briefed; the key value of voice loops, according to the study of shuttle mission control cited above, is the ability to listen in [8].
3. **The backroom has the data.** Support engineers see the same telemetry and archive as the control room, with tools for analysis that would clutter a console (trend tools, simulators, design data).

### 4.2.3 Flight dynamics, planning and network control

Three functions are usually hosted outside the main control room, because their work runs on a different rhythm from the pass.

- **Flight dynamics** works on orbit determination, prediction and manoeuvre planning. Its products (the orbit solution, the pass and eclipse predictions, the manoeuvre plan) are delivered to the control room before they are needed. Flight dynamics joins the control room for manoeuvres and for LEOP, when the first orbit solution after separation is the most time-critical product of the mission (Chapter 9).
- **Mission planning** builds the plan for each pass and each day (Chapter 8). It needs the control room's feedback (what was done, what failed) and the users' requests, but it does not need to sit in front of the wall during a pass.
- **Network control** schedules the ground stations, configures them for each pass and monitors them during it (Chapter 10). At ESOC the ESTRACK Control Centre, which controls the agency's tracking stations worldwide, is a facility of its own [4]. A small mission that buys passes from a commercial network deals with a provider's operations desk rather than its own network controller.

### 4.2.4 The project room and the customer

Every mission has stakeholders who need to know what is happening but must not direct the team in the room: the project manager, the satellite manufacturer, the customer for the data, the press. Agencies give them a room with a view of the control room and a feed of the wall display and the FD's loop. ESA's flight control organisation includes a Project Representative, who works with the Flight Operations Director and represents the owner of the satellite [2].

In this book that function is held by the **Mission Manager** role (§4.3.2). The Mission Manager speaks for the mission to the outside world and for the outside world in the room, and owns mission-level decisions such as whether an activity is worth its risk. The Mission Manager is not on the operating loop and does not direct the shift.

### 4.2.5 The backup control centre

A single operations centre is a single point of failure. A fire alarm, a power cut or a network outage at the wrong moment would leave the spacecraft without a ground. Larger missions therefore have a backup control centre at another site, connected to the same ground stations and holding a synchronised copy of the mission database and archive. The Canadian Space Agency (CSA) operates the RADARSAT Constellation Mission from a primary control facility at its headquarters in Longueuil, Quebec, and has built a back-up control facility in Ottawa [7].

A small mission rarely builds a second room, but it can still plan for losing the first. The minimum is a documented way to fly the spacecraft from somewhere else: the MCS installable on a laptop, the ground-station provider's contact details, a copy of the procedures and the latest orbit solution held off site, and a procedure for declaring the main centre unavailable. A web-hosted MCS changes the problem rather than removing it: the room can be anywhere, but the server, the network and the identity system become the single points of failure.

### 4.2.6 The simulation room

Operations teams train on simulators that reproduce the spacecraft's telemetry and its response to commands (Chapter 13). During a simulation the trainees sit in the control room at their usual consoles, while the simulation officer (the person who runs the scenario and injects the failures) works from a separate room or a screened position. The separation matters because the simulation officer sees the truth (which fault has been injected, what the spacecraft is really doing) and the trainees must see only telemetry. For SMART-1, ESA described the simulation officer as usually selected from the team "for his malice and craftiness", a person whose job is to inject failures that test the flight operations team [10]. The equivalent rule in a classroom is that instructor displays and the instructor's voice loop never reach a trainee's console. Chapter 13 describes simulation campaigns; how to run one stays outside this book.

### 4.2.7 Ergonomics of the room

Most ergonomic rules for control rooms are common sense, and most are broken in rooms not designed for operations. The FD sees every commanding console and every console sees the wall; a pillar or projector between them is a design fault. Positions that coordinate sit together: power beside thermal (they share a console on EOSAT-1), attitude beside propulsion, payload beside attitude. Everyone wears a headset with push-to-talk, so that nobody speaks aloud except in an emergency. Lighting is low and even, without glare. And because a LEOP shift lasts eight hours or more of short, dense passes and long gaps, chairs, desk space for paper procedures, water and a break room within a minute's walk are part of the operations design.

Table 4.1 summarises the rooms of an operations centre and how each maps onto EOSAT-1.

**Table 4.1** — Rooms of a mission operations centre and what each one is for.

| Room | Who is there | What they do | Needed for EOSAT-1? |
|---|---|---|---|
| Main control room | The shift: the Flight Director and the console holders | Monitor and command the spacecraft during passes; run procedures; respond to alarms | Yes: seven consoles and a wall display |
| Support room (backroom) | Subsystem specialists, manufacturer and payload engineers | Analyse trends and anomalies; advise the front-room controller of their subsystem | As people on call, with the same data access |
| Flight dynamics room | Orbit analysts | Orbit determination, pass and eclipse prediction, manoeuvre plans, conjunction screening | Combined with the Flight Dynamics console of the attitude and orbit control system (AOCS) and a workstation |
| Mission planning | Planners | Build and validate pass and daily plans | Done between passes by the shift |
| Network control | Ground segment engineer or provider desk | Book, configure and monitor ground stations | A support duty (§4.3.4) |
| Project / customer room | Mission Manager, project, customer, visitors | Follow the mission; take mission-level decisions; report outside | The Mission Manager's duty; no separate room needed |
| Simulation room | Simulation officer | Run training scenarios and inject failures | During training only (Chapter 13) |
| Backup control centre | A standby team or the same team after relocation | Take over if the main centre is lost | A documented fallback, not a second room |

---

## 4.3 Positions: one canonical table

The ORBIT NORTH course materials, the simulator's documentation and the procedure cards describe the control-room positions in several overlapping ways: nine positions, ten roles, eleven roles, seven consoles. This book uses one reconciliation, set out in this section and used in every later chapter and on every card.

- **The seven consoles of the EOSAT-1 MCS are canonical.** They are the positions that hold commanding authority, and every card names its lead and support in terms of them.
- **The other roles are combined duties or support duties** mapped onto those seven consoles. A combined duty is held at a console by a second role that shares it (the thermal engineer at the Power & Thermal console). A support duty is held off-console, or from a console that gives visibility but no commanding authority for it (the ground segment engineer).

### 4.3.1 The seven consoles

Table 4.2 is the canonical position table. For each console it gives the console name used in the MCS, the roles seated there, what the console owns, what it commands, the GO/NO-GO calls it originates (§4.4) and the one thing it never does. The commanding scope is enforced by the MCS: each console has a list of the Packet Utilisation Standard (PUS) services and on-board functions its holder may send (Chapter 3 introduces the services). The "never does" column is enforced by the team.

**Table 4.2** — The canonical position table: the seven consoles of the EOSAT-1 operations centre. Owned subsystems and service scopes are those of the simulator configuration; so are the console names, except that the configuration labels the attitude console Flight Dynamics (FDYN).

| Console | Roles seated | Owns | Commands | Calls GO/NO-GO for | Never does |
|---|---|---|---|---|---|
| **Flight Director** | Flight Director | The decision process: GO/NO-GO, contingency declaration, phase gates, arbitration between positions | Any command is permitted by the tool; by discipline the FD sends only the mission-phase declaration and emergency safing | Pass startup; phase transitions; emergency response | Commands routine activities that a subsystem console owns |
| **FDIR / Systems** | Spacecraft Controller (SPACON), holding the on-board data handling (OBDH) and fault detection, isolation and recovery (FDIR) engineering duties | On-board computer (OBC), data handling, on-board monitoring and event-action (FDIR) configuration, on-board time, the ultra-high-frequency (UHF) beacon transmitter; procedure execution and the operations log | PUS services 1, 3, 5, 6, 8, 9, 12, 17, 19, 20: OBC functions, memory management, on-board monitoring and event-action rules, time synchronisation | OBC switchover; FDIR threshold change; recovery from safe mode | Changes an on-board monitoring threshold outside a test agreed by the FD |
| **Power & Thermal** | Power engineer; thermal engineer (combined duty) | Electrical power subsystem (EPS): battery, arrays, power lines, load-shed ladder, EPS mode. Thermal control subsystem (TCS): heaters, thermal zones, the payload cooler's thermal limits | PUS services 1, 3, 5, 8, 17, 20: EPS and TCS functions, including the EPS mode that sheds load | Load-shed level increase; payload suspend for power or thermal reasons | Sheds a load another position is using without that position on the loop |
| **Flight Dynamics (AOCS)** | AOCS engineer; flight dynamics specialist (support duty) | Attitude determination and control: modes, pointing, wheels and momentum, sensors including the Global Positioning System (GPS) receiver; the manoeuvre vector | PUS services 1, 2, 3, 5, 8, 11, 17, 20: AOCS functions, device access to AOCS units, time-tagged AOCS activities. Propulsion is a read-only view | AOCS fallback mode | Fires the thruster (propulsion executes the burn) |
| **TT&C** | Telemetry, tracking and command (TT&C) engineer | The radio link on the spacecraft side: transponders, power amplifier, telemetry (TM) rate ladder, downlink mode, antenna deployment; on-board storage dumps | PUS services 1, 3, 5, 8, 9, 11, 15, 17, 20: transponder and rate functions, storage and retrieval, time reports | Blind command send; transponder switch; antenna deployment | Changes the rate tier during another position's critical step without warning |
| **Payload Operations** | Payload engineer | The imager: power, modes, focal-plane array (FPA) and cooler set-point, image capture, image store, compression, calibration lamp, shutter | PUS services 1, 2, 3, 5, 8, 11, 13, 15, 17, 20: payload functions, device access to payload units, large-data transfer, storage | Payload suspend or resume for payload reasons | Captures without the attitude console's confirmation of fine pointing |
| **Propulsion** | Propulsion engineer | The propulsion module: tank pressure, propellant, valves, catalyst-bed heater, arming and burn execution; the delta-V budget and disposal reserve | PUS services 1, 3, 5, 8, 11, 17, 20: propulsion functions and the thruster heater | Its own burn sequence, through the FD | Executes a burn that flight dynamics has not computed and the FD has not authorised |

Each console has three names, used in three places, and the book keeps them apart. Prose uses the console name. Cards and tables use the short card call-sign, which fits a narrow column and is printed on every card. The voice loops use the spoken call sign of Chapter 5, chosen to be clear over a noisy loop. Table 4.2a is the one mapping between them.

**Table 4.2a** — The three names of each EOSAT-1 position: console name (prose), card call-sign (cards and tables, English and French editions) and voice call sign (loops, Chapter 5 Table 5.2).

| Console name (prose) | Card call-sign | Card call-sign (French) | Voice call sign |
|---|---|---|---|
| Flight Director | FD | DV | "Flight" |
| FDIR / Systems | SYS | SYS | "Systems" |
| Power & Thermal | EPS/TCS | EPS/TCS | "Power" or "Thermal" |
| Flight Dynamics (AOCS) | FDYN | DYN | "AOCS" |
| TT&C | TT&C | TT&C | "T-T-and-C" |
| Payload Operations | PAY | CU | "Payload" |
| Propulsion | PROP | PROP | "Prop" |

*[Source: mcs/positions.yaml (console keys); build_ops.py POSITIONS (card call-signs); Chapter 5 Table 5.2]*

FD on a card always means the Flight Director. The attitude console is never abbreviated FD: on cards it is FDYN, in prose the Flight Dynamics (AOCS) console, and on the loop "AOCS".

Three features of Table 4.2 deserve comment.

**The Flight Director's console can send anything, and normally sends nothing.** The MCS gives the Flight Director console the authority to send every command, because in an emergency the FD may be the only person able to act and the tool must not stand in the way. In routine operations the FD authorises and the console holders command. That separation is a rule of the room that the tool does not enforce, and it is the first thing a small team loses when one person holds several consoles (§4.6).

**Some authority is deliberately duplicated, and some deliberately not.** Both the TT&C and the FDIR / Systems consoles can send time-management commands: the FDIR / Systems console decides when to synchronise the on-board clock, and the TT&C console keeps the time reports it needs for passes and dumps. On the other hand, the command that switches off the UHF beacon transmitter belongs to FDIR / Systems and not to TT&C, although the beacon is a radio. The beacon is the spacecraft's last independent downlink, the path that tells the ground whether the on-board computer is alive, so switching it off is a decision about platform survival rather than link configuration. Every such allocation in the configuration answers the question "whose job is it to protect this?".

**The attitude console sees propulsion but cannot command it.** Flight dynamics computes the manoeuvre and the attitude needed for it, and must watch the burn to confirm the achieved velocity change; the propulsion engineer arms the system and executes it. Giving the attitude console a read-only view of propulsion is how the tool supports that split. The same pattern, with visibility wider than authority, runs through the whole configuration (§4.3.4).

![Figure 4.2](figures/out/fig_b2_04_2_consoles_roles.png)

**Figure 4.2** — The seven EOSAT-1 consoles and the eleven roles: each console drawn as a box with its commanding scope, the roles that sit at it (solid lines for primary roles, dashed for combined duties), and the support duties (flight dynamics specialist, ground segment engineer, Mission Manager) drawn outside the commanding boundary.

<!-- FIG: Block diagram. Inner boundary labelled "Commanding authority (MCS consoles)". Seven boxes inside: Flight Director (top centre), FDIR / Systems, Power & Thermal, Flight Dynamics (AOCS), TT&C, Payload Operations, Propulsion. Role labels: SPACON at FDIR / Systems; Power engineer + Thermal engineer (dashed) at Power & Thermal; AOCS engineer + Flight dynamics specialist (dashed) at Flight Dynamics (AOCS). Outside the boundary: "Flight dynamics workstation (orbit products)" linked to Flight Dynamics (AOCS); "Ground segment engineer (station side)" linked to TT&C and FD; "Mission Manager (project room, off loop)" linked to FD only. Read-only arrow from Flight Dynamics (AOCS) to Propulsion labelled "view only". Source: mcs/positions.yaml; Table 4.2 and 4.3. -->

### 4.3.2 Eleven roles on seven consoles

Agency practice and the course materials name more roles than there are consoles. Table 4.3 maps all eleven onto the seven consoles of Table 4.2.

**Table 4.3** — Mapping of the eleven operational roles onto the seven EOSAT-1 consoles.

| # | Role | Console | Kind of duty | Why it sits there |
|---|---|---|---|---|
| 1 | Flight Director (FD) | Flight Director | Primary | The single authority on the loop |
| 2 | Spacecraft Controller (SPACON) | FDIR / Systems | Primary | Executes procedures and keeps the log; in a small team this role also holds the OBDH and FDIR engineering, which is why the console owns those subsystems |
| 3 | AOCS engineer | Flight Dynamics (AOCS) | Primary | Owns attitude modes, pointing and momentum |
| 4 | Power engineer | Power & Thermal | Primary | Owns the energy balance and the load-shed ladder |
| 5 | Thermal engineer | Power & Thermal | Combined | Heater control and thermal limits are inseparable from the power budget on a small spacecraft; the two roles sit side by side and hand the console between them |
| 6 | TT&C engineer | TT&C | Primary | Owns the spacecraft side of the radio link |
| 7 | Payload engineer | Payload Operations | Primary | Owns the imager and its data |
| 8 | Flight dynamics specialist (orbit analyst) | Flight Dynamics (AOCS), plus an orbit-products workstation | Support | Produces orbit and manoeuvre products between passes; uses the attitude console's view during manoeuvres and LEOP; commands nothing directly |
| 9 | Propulsion engineer | Propulsion | Primary | Owns arming, burn execution and the propellant budget |
| 10 | Ground segment engineer (network controller) | None; works from the station side and has a view of the TT&C and FD displays | Support | Owns the ground half of the link: antenna, baseband, network; calls the station ready before AOS |
| 11 | Mission Manager | None; project room | Support | Owns mission-level decisions and external communication; not on the operating loop |

Two of the support duties need a word of explanation.

**The flight dynamics specialist** does most of the work before the pass. The products (the orbit solution and its age, the pass and eclipse predictions, the manoeuvre plan) are what every other position flies by. During a manoeuvre or the first passes after separation the specialist joins the attitude engineer at the Flight Dynamics (AOCS) console. The attitude console is called Flight Dynamics because attitude and orbit are handled from it, and its short form is FDYN, never FD, because "FD" always means Flight Director. In prose the book writes it in full as the Flight Dynamics (AOCS) console.

**The ground segment engineer** holds no spacecraft commanding authority at all. The station's antenna, baseband and network are commanded from the station's own control system, and the engineer's job is to tell the room whether the ground half of the link is ready and healthy. On the loop the ground segment engineer is the voice of the network: "station ready", "station not ready", "carrier lost on the ground side". When a pass starts silent, the first question is whether the fault is on the ground or on the spacecraft (Chapter 10 and Chapter 17), and it is this role that answers for the ground.

### 4.3.3 Position by position

Table 4.2 says what each console owns. It cannot show what each position *protects*, meaning what goes wrong if the seat is empty, or how the position behaves on shift. The boundaries below are those of EOSAT-1; on other missions they differ, but the discipline of one role, one mandate, one set of telemetry and one set of commands is universal.

**The Flight Director** protects the decision process. The FD owns no subsystem, but owns the polls, the declaration of a contingency, the phase gates and the arbitration between positions whose needs conflict: power against payload, momentum dumping against imaging, transmitter off against a data dump. The FD watches *state* rather than parameters (mission phase, spacecraft and subsystem modes, the on-board FDIR alert level, unacknowledged alarms, pass time remaining against plan remaining) and asks the subsystem engineers for interpretation rather than interpreting telemetry. The characteristic failures of the position are over-driving (telling operators what to command instead of asking for their assessment), silence at a tense moment, and granting a GO without polling. The FD conducts the shift handover (card NOM-012, Chapter 5 §5.8).

**FDIR / Systems** protects the integrity of execution. At ESA the spacecraft controllers are the "drivers" who control the spacecraft using procedures written by the engineers, and one is always on duty when the spacecraft is in use [2]. On EOSAT-1 the same seat also holds the on-board computer, data handling and FDIR configuration. It watches the procedure step in progress, the verification of each command, on-board monitoring reports and event-action triggers, the computer's mode, reboot counter and memory, and the age of the last time synchronisation. It announces "FDIR active" on the loop, identifies the card that applies, and keeps the operations log.

**Power & Thermal** protects the energy balance and the temperature limits. It calls the FD for each step up the load-shed ladder, because every shed step removes something another position may be using.

**Flight Dynamics (AOCS)** protects pointing and momentum. It confirms fine pointing to Payload Operations before any capture and provides the attitude and manoeuvre vector to Propulsion before any burn.

**TT&C** protects the link. Its polls are the ones that interrupt telemetry (a transponder switch) or act without it (a blind command).

**Payload Operations** protects the payload and the mission return. It never captures without fine pointing confirmed by the attitude console and power margin confirmed by Power & Thermal.

**Propulsion** protects the propellant and the burn. It arms through a two-step sequence with interlocks (Chapter 6 §6.8) and guards the reserve kept for the end-of-life disposal burn (Chapter 19).

### 4.3.4 Seeing versus commanding

Every console in the EOSAT-1 configuration sees more than it may command. The attitude console sees propulsion; the propulsion console sees thermal (the catalyst-bed heater is a thermal circuit); the FD sees everything. The overlap is deliberate. A study of voice loops in shuttle mission control found that controllers kept their picture of the mission largely by overhearing other positions' traffic, and that the most important function of the loops was the ability to listen in without interrupting [8]. Displays work the same way. The payload engineer who can see the attitude console's fine-pointing status does not need to ask for it; the propulsion engineer who can see the catalyst-bed temperature knows when arming will be possible.

The opposite mistake, giving every console authority over everything, is common in student operations and in early-stage tools. It feels efficient, but it removes the protection that a commanding scope gives: an operator at the wrong console, or with the wrong console selected, cannot send a command that does not belong to it. Chapter 6 §6.8 shows where in the command chain the MCS applies that check.

---
## 4.4 Authority

Authority in an operations centre answers one question: who may decide that the spacecraft's state will change? The answer has to be the same at three in the morning in the middle of an anomaly as it is in a calm routine pass, and it has to be known by everyone in the room before the pass begins.

### 4.4.1 Lines of authority

In the room, during the shift, the Flight Director holds the authority. Every action that changes the spacecraft's state is authorised by the FD, and every console holder acts on the FD's explicit GO. Outside the room, two other lines of authority exist, and the boundary between them must be clear.

- **Mission-level authority** rests with the Mission Manager (or, in an agency, with the mission director and the project). Mission-level decisions are those that trade mission return against risk: whether to attempt first light with a degraded star tracker, whether to accept a reduced imaging plan to protect the battery for a season, whether to spend propellant on a conjunction that might not need it. The FD recommends; the Mission Manager decides; the FD then executes the decision in the room.
- **Engineering authority** rests with the subsystem owners and the manufacturer. The FD does not overrule an engineer's assessment of what a subsystem can tolerate; the FD decides what to do given that assessment.

ESA's flight control organisation shows the same three lines. The Flight Operations Director directs and coordinates the mission-critical operations and manages the flight control team; the Spacecraft Operations Manager is responsible for the definition, implementation and execution of mission operations; the Project Representative represents the owner of the satellite [2]. For SMART-1, ESA describes hard simulated failures being resolved in a briefing meeting, with the decision approved jointly by the Flight Operations Director and the Mission Director [10]. NASA's Artemis I description gives the flight director the lead of the team of flight controllers, engineering experts and support personnel, and responsibility for real-time decisions [6].

Figure 4.3 summarises the structure for EOSAT-1.

![Figure 4.3](figures/out/fig_b2_04_3_authority.png)

**Figure 4.3** — Lines of authority in the EOSAT-1 operations centre. The Flight Director holds shift authority over the six commanding consoles; the Mission Manager holds mission-level authority and reaches the room only through the Flight Director; engineering support advises the console that owns each subsystem; on-board autonomy (FDIR) acts without the ground and is reported to the FDIR / Systems console.

<!-- FIG: Hierarchy diagram. Top-left box "Mission Manager (mission-level decisions)" with a single line to "Flight Director (shift authority, GO/NO-GO)". FD box connects downward to six boxes: FDIR / Systems; Power & Thermal; Flight Dynamics (AOCS); TT&C; Payload Operations; Propulsion. Dashed advisory lines from a side box "Engineering support / backroom" to each of the six. Separate box at right "On-board FDIR (S12 monitors, S19 event-actions)" with an arrow "acts autonomously" to the spacecraft and a reporting arrow to FDIR / Systems. Note text: "FD may command directly in an emergency (EMG cards)". Source: §4.4; mcs/gonogo_matrix.yaml. -->

### 4.4.2 The GO/NO-GO matrix

Saying that the FD authorises every state-changing action does not tell the room *how*. Who raises the request? Who else must be asked before the FD answers? Which actions are critical enough that every position must respond? The EOSAT-1 configuration answers these questions in a GO/NO-GO matrix, reproduced in Table 4.4. The same table is printed in the operations manual and served to the MCS, so that when a poll opens the consoles can show who must respond.

**Table 4.4** — The EOSAT-1 GO/NO-GO matrix: for each situation, the console that calls the poll, the consoles that must respond and the Flight Director's decision. Critical situations are those in which every position responds or the action interrupts telemetry or cannot be undone.

| Situation | Who calls | Who must respond | Flight Director's decision | Critical |
|---|---|---|---|---|
| Load-shed level increase | Power & Thermal | The consoles whose loads are affected | Authorises each level | No |
| Subsystem mode change | The console that owns the subsystem | Flight Director | Authorises | No |
| Blind command send | TT&C | Flight Director | Authorises each blind telecommand | No |
| OBC switchover | FDIR / Systems | All consoles | Authorises | **Yes** |
| AOCS fallback mode | Flight Dynamics (AOCS) | Payload Operations, Flight Director | Authorises the mode change | No |
| Payload suspend or resume | Payload Operations or Power & Thermal | Flight Director | Authorises | No |
| Transponder switch | TT&C | Flight Director | Authorises (telemetry will be interrupted) | **Yes** |
| FDIR threshold change | FDIR / Systems | All consoles | Authorises, for test only | No |
| Antenna deployment | TT&C | Flight Director | Authorises (irreversible) | **Yes** |
| Recovery from safe mode | FDIR / Systems | All consoles | Authorises each restore step | **Yes** |
| Commissioning phase gate | The console leading the phase | Flight Director | Declares GO for the next phase | No |

Every pass also begins with a poll that is not in the matrix because it is not a reaction to a situation: the pass readiness poll of card NOM-001, in which the FD asks every console for GO against a short list of criteria before any pass activity starts. Chapter 5 §5.5 gives the criteria and the form of the poll.

### 4.4.3 Reading the matrix

Four patterns in Table 4.4 recur on every mission, whatever its matrix looks like.

1. **The owner calls.** The poll is raised by the console that owns the subsystem and will send the command. The FD answers requests and does not invent actions for others to execute, which keeps the person who knows the subsystem in charge of proposing what to do with it.
2. **Those affected respond.** A load-shed step is a power decision, but its consequences fall on whoever owned the load. The payload engineer must hear that the payload line is about to be switched off, and has the right to say "hold, capture in progress, thirty seconds". An AOCS fallback degrades pointing, so Payload Operations must respond before the FD decides.
3. **Irreversible and telemetry-interrupting actions are critical.** Deploying an antenna cannot be undone. Switching transponders or the on-board computer interrupts telemetry, so for some seconds or minutes the room will not see the spacecraft at all. Those actions require the whole room to be ready for them, including the positions that are not directly involved.
4. **Recovery is step by step.** Recovery from safe mode is authorised one restore step at a time, because each step re-enables something that the spacecraft or the ground had a reason to switch off. A recovery authorised as a whole is the most common way to enter safe mode twice (Chapter 17).

### 4.4.4 What the tools enforce and what the team enforces

Authority is enforced in two places. The MCS enforces some of it; the team enforces the rest. Knowing which is which matters, because a team that believes the tool is protecting it will relax a rule the tool does not actually check.

**Enforced by the tool on EOSAT-1:**

- **Command scope.** Each console may send only its own services and on-board functions (Table 4.2). A request from the wrong console is refused before it is built.
- **Seat identity.** When seats are enabled, each console has one holder at a time, every command goes out as a console that person holds, and the log names the person, the console and the screen. A console cannot be taken from its holder without a request that the holder answers, or a timeout.
- **Two-step critical commands.** Commands marked critical in the command database (on-board computer reboot and switchover, burn loading and arming, mission-phase declaration) need two separate operator actions, arm and then execute. This follows the ECSS operability requirement that mission-critical and safety-critical functions need at least two separate command actions [11]. Chapter 6 §6.8 describes the mechanism.
- **Verification.** Every command's acceptance and execution reports are tracked and displayed (Chapter 6 §6.8).

**Enforced by the team:**

- **The FD's GO.** The arm-then-execute mechanism makes the operator act twice; it does not insert the FD between the two actions. The rule that nothing marked caution or critical leaves the console without a spoken FD GO, read back by name, is a room convention.
- **The FD does not command.** The tool permits the FD console to send anything.
- **Who must respond.** The matrix lists who must respond; it is the FD's job to make sure they have.
- **What is on the loop.** The tool records who had access to each voice loop but nothing of what was said. The discipline of Chapter 5 is the team's.

### 4.4.5 When the ground is not in the loop

Two kinds of action happen without a GO from the FD.

**On-board autonomy.** EOSAT-1 carries 41 on-board monitoring definitions and 30 event-action rules (29 enabled at the baseline), which watch parameters and events and dispatch on-board functions without any operator: payload off on a bus under-voltage, safe mode on an on-board computer over-temperature, and so on. The spacecraft acts first and reports afterwards. The operations centre exercises its authority over on-board autonomy at two times: in advance, by agreeing the rules, their thresholds and which are enabled, and afterwards, by reviewing what fired. ECSS requires that the ground segment be able to override any on-board autonomous function [11]; on EOSAT-1 that override belongs to the FDIR / Systems console, and changing a threshold is a matrix situation in its own right (Table 4.4).

**Emergencies.** An emergency card (EMG) is the response to a situation in which waiting for a poll would cost the spacecraft. On EOSAT-1 the FD is the only position authorised to command emergency safe mode directly (card EMG-001). Emergency cards still name who executes each step, but the poll is replaced by the FD's direct order, and the order is logged with its reason. Chapter 19 covers emergencies; Chapter 17 covers the escalation from a contingency to an emergency.

---

## 4.5 Staffing by phase

How many people are needed, and when, depends on four things: how often the spacecraft is in contact, how long it can look after itself, how risky the current phase is, and how long people can work well.

### 4.5.1 What drives staffing

**The contact pattern.** A team that commands the spacecraft has to be on console during contacts. EOSAT-1's five polar ground stations give 103 passes in 48 hours, about 51 a day, with a median gap of 33 minutes between contacts and a longest gap of 79 minutes. Passes last 7.5 minutes on average and up to 9.5 minutes. With only the two stations used during LEOP and commissioning, Iqaluit and Troll, the count falls to 40 passes in 48 hours, with a median gap of 84 minutes and a longest gap of 147 minutes. An eight-hour shift therefore sees about 17 contacts on the full network and about 7 on the two-station network: short, dense windows of activity separated by preparation and analysis.

**Autonomy.** A spacecraft that can hold a safe, power-positive, thermally stable state indefinitely needs the ground only at the next working day; one that cannot needs a rota that covers every contact. EOSAT-1's FDIR is designed to put the spacecraft in a survivable state on board, so routine operations can leave many contacts unstaffed. LEOP cannot: until the arrays are deployed, the attitude is stable and time is synchronised, there is no survivable state to fall back on.

**Phase risk.** Irreversible first-time actions (separation, deployment, the first switch-on of each unit, the first manoeuvre) need the most people, because they are where the unknowns are. Routine operations repeat known activities and need fewer.

**Human endurance.** Attention drops through a long shift and at night. A shift must be short enough for its last pass to be flown as carefully as its first, and the handover between shifts must be planned as an operation in its own right (Chapter 5 §5.8).

### 4.5.2 Staffing profile for EOSAT-1

Table 4.5 sets out an illustrative staffing profile. The counts are illustrative and do not come from the configuration: each mission chooses its own, and the choice is reviewed at the operational readiness review (Chapter 12).

**Table 4.5** — Illustrative staffing profile for EOSAT-1 by mission phase. Pass counts come from the simulator's orbit and station configuration; the coverage and console counts are examples.

| Phase | Coverage | Consoles staffed on shift | Support | Why |
|---|---|---|---|---|
| Preparation (validation, simulations) | Working hours, plus simulation days | All seven during simulations | Manufacturer, flight software team | Train and certify every position before launch (Chapter 13) |
| LEOP (separation to Sun-pointing, time and orbit) | Continuous, round the clock, in shifts | All seven; flight dynamics specialist in the room; ground segment engineer on the loop | Manufacturer engineers in the backroom | No survivable state until arrays, attitude and time are established; about 7 contacts per eight-hour shift on Iqaluit and Troll |
| Commissioning (unit by unit) | Extended days, two shifts | FD, FDIR / Systems, Power & Thermal, plus the console of the unit being commissioned | Unit experts for the day's activity | Each first switch-on is planned for a staffed pass; between activities the spacecraft holds a known state |
| Routine operations | Working hours for planned activities; other passes automated or unattended; on-call outside hours | FD and the consoles needed by the day's plan, often combined (§4.6) | On-call engineer | About 17 contacts per eight-hour period on the five-station network; most are housekeeping and dumps |
| Contingency | Call-in, then continuous until stable | FD plus the consoles of the affected subsystems | Backroom of the affected subsystem | Make safe, diagnose, recover (Chapter 17) |
| Manoeuvres and end of life | Planned campaign | FD, Flight Dynamics (AOCS), Propulsion, Power & Thermal, TT&C | Flight dynamics specialist | Irreversible actions with an agreed plan (Chapter 19) |

### 4.5.3 Shifts and fatigue

Continuous operations are commonly organised in three eight-hour shifts, or two twelve-hour shifts with an overlap. Whatever the pattern, four rules apply.

- **The shift boundary falls away from critical activities.** A handover in the middle of a deployment sequence is a hazard; the plan puts the critical activity in the middle of a shift, and the procedure for the handover says that the outgoing FD keeps authority until an active anomaly is stable (card NOM-012; Chapter 5 §5.8).
- **The same people should not work successive nights for long.** Night shifts degrade performance more than day shifts of the same length. Planet's operations team reports having replaced night shifts for its SkySat fleet with a regular working-day schedule [13].
- **Between passes is work.** Debriefing the last pass, preparing the next and reading ahead in the next procedure are all part of the shift, and so are resting, eating and drinking.
- **Somebody must be able to say "I am too tired".** Crew resource management (Chapter 5 §5.7) asks team members to speak up when they recognise overload in themselves or others.

### 4.5.4 Lights-out and on-call operations

Once a mission is routine, the cheapest operations centre is one that is usually empty. Passes are scheduled, commanded and archived automatically; software checks the downlinked telemetry against expected behaviour and calls a person only when something does not match. The commercial operator Planet describes its nominal operations as fully automated (pass commanding, contact scheduling, fleet reporting and delivery to the image pipeline), with weekly on-call rotations and a short daily check-in for its fleet of about 200 small imaging satellites [13].

In lights-out operation the positions of Table 4.2 still exist, but their duties are exercised at other times. The authority of the FD is exercised when the automated plan is approved; the console duties are exercised when the automation's rules and alerts are written and reviewed; the on-call engineer becomes the FD when called. The rules for what the automation may do on its own (which passes it may command, which alarms wake a person, which actions always wait for a human) are operations rules like any other, and must be validated as carefully as a procedure (Chapter 7).

---

## 4.6 Small teams

Most small-satellite missions, and every university mission, fly with fewer people than consoles. The seven consoles of EOSAT-1 are positions, and one person can hold several: a team of three can hold all seven, as long as it knows which combinations are safe.

### 4.6.1 Rules for combining positions

Five rules guide the combination of positions onto fewer people.

1. **Keep the FD separate from routine commanding for as long as possible.** The FD's value is as an independent check: the person who has not been heads-down in the subsystem and can ask "are we sure?". Once the FD holds a commanding console too, every command loses its second pair of eyes.
2. **Combine positions that work on the same resources.** Power and thermal share heaters and loads; TT&C and data handling share on-board storage and time; attitude and payload share pointing. Combining them puts the trade-off in one head instead of on the loop.
3. **Do not combine the person who proposes a critical action with the person who verifies it.** The person who computes a manoeuvre should not be the only person who checks it before execution; the person who sends a critical command should not be the person who authorises it.
4. **Combine positions whose busy periods do not overlap.** Propulsion is busy only during planned manoeuvres, when the payload is idle; combining the two leaves neither overloaded.
5. **Rotate.** In a team that wears several hats, everyone should learn every console. Rotation spreads the knowledge, and the handover between rotations is where procedures prove whether they transfer knowledge or only describe it.

### 4.6.2 Mappings for three, five and seven people

Table 4.6 gives one mapping for each team size. Other mappings are possible; each should be justified against the rules of §4.6.1.

**Table 4.6** — Mapping the seven EOSAT-1 consoles onto teams of three, five and seven people.

| Person | Seven people | Five people | Three people |
|---|---|---|---|
| 1 | Flight Director | Flight Director (also ground segment liaison) | Flight Director (also ground segment liaison and log reviewer); holds no commanding console |
| 2 | FDIR / Systems (SPACON) | FDIR / Systems and TT&C | Platform operator: FDIR / Systems, TT&C, Power & Thermal |
| 3 | Power & Thermal | Power & Thermal | Mission operator: Flight Dynamics (AOCS), Payload Operations, Propulsion |
| 4 | Flight Dynamics (AOCS) | Flight Dynamics (AOCS) | — |
| 5 | TT&C | Payload Operations and Propulsion | — |
| 6 | Payload Operations | — | — |
| 7 | Propulsion | — | — |
| Support | Flight dynamics specialist, ground segment engineer, Mission Manager as separate people | Flight dynamics products prepared by person 4 between passes | Flight dynamics products prepared by person 3 between passes; Mission Manager outside the team |

In the five-person team, TT&C joins FDIR / Systems because both manage on-board storage, dumps and time; Propulsion joins Payload Operations because the two are never busy at once, and because it keeps the person who executes a burn separate from the person at the attitude console who computes it. In the three-person team, the platform operator holds every bus subsystem and the mission operator holds everything that points the spacecraft or uses its pointing, while the FD stays free of commanding so that every critical command still passes two people.

### 4.6.3 Combinations to avoid

Some combinations are hazardous at any team size.

- **FD and the only operator.** If one person both decides and executes, there is no check. A one-person pass is sometimes unavoidable in routine operations; it should then be limited to cards that contain no critical commands, and the log should be reviewed by a second person after the pass.
- **FD and anomaly diagnosis.** During an anomaly the FD must keep the whole picture, track the time to LOS and decide; a FD who is heads-down diagnosing a fault has stopped being the FD. In a small team, the FD hands the diagnosis to an operator and stays on the loop.
- **Computing and executing a manoeuvre.** The manoeuvre vector should be checked by someone other than the person who arms and fires the thruster.
- **Simulation officer and trainee.** During training the person who knows the injected fault must not hold an operating console (§4.2.6).

### 4.6.4 A three-person shift in practice

Consider a three-person team flying an EOSAT-1 routine pass with an image dump. Before AOS the FD reviews the plan and the pass prediction; the platform operator reviews the power and thermal trends since the last pass and the on-board store fill; the mission operator checks that the attitude is nominal and the image to be dumped is in the store. At AOS the FD runs the readiness poll of NOM-001, and both operators answer for all the consoles they hold, console by console ("Power and thermal, go. TT&C, go. FDIR, go."), a habit that keeps every console's status explicit even when one person holds three. During the pass the platform operator commands the rate change for the dump and the mission operator watches the payload store empty. After LOS the FD writes the pass summary in the log and the team prepares the next pass. The procedure is the same as for seven people; what changes is that each person speaks for several consoles, and must say which one they are speaking for.

---

## 4.7 Real operations centres from public sources

The organisations above are not peculiar to EOSAT-1. Table 4.7 compares four operations centres described in their operators' public sources. Each shows a different balance between the forces of §4.5.

**Table 4.7** — Four operations centres described in public sources.

| Centre | Missions | Rooms and organisation | Staffing | Source |
|---|---|---|---|---|
| ESA, ESOC (Darmstadt) | ESA's robotic missions | A Main Control Room used during LEOP, and smaller Dedicated Control Rooms from which each mission is controlled in routine operations; the ESTRACK Control Centre for the ground stations. Flight Operations Director, Spacecraft Operations Manager, spacecraft operations engineers and spacecraft controllers, with flight dynamics, software and engineering support | The mission control team works round the clock during LEOP | [2][3][4] |
| NASA, Johnson Space Center (Houston) | Crewed flight; Artemis I | Flight control rooms (front room) supported by experts in back rooms around their perimeter; mission evaluation rooms for engineering support | The shuttle flight control room held about twenty controllers, the station's about a dozen; fourteen console positions for Artemis I; consoles staffed 24/7 during a mission | [5][6] |
| Canadian Space Agency (Longueuil) | RADARSAT Constellation Mission: three identical radar satellites | Primary control facility at CSA headquarters in Longueuil, back-up control facility in Ottawa; mission planning and operations conducted by the CSA with industrial partners | Operations conducted 24/7 from the CSA control centre | [7][12] |
| Planet (commercial) | About 200 small imaging satellites and 21 larger ones (2022) | Highly automated mission operations with fleet-level alerting | Nominal operations described as fully automated; weekly on-call rotations; night shifts eliminated for one fleet | [13] |

The comparison brings out the following points.

**The organisation follows the risk.** NASA staffs a large front room and larger back rooms because a crewed vehicle can be lost in seconds. ESA concentrates its people in one large room for LEOP and spreads its missions across smaller rooms afterwards. Planet, operating hundreds of similar satellites whose individual loss is a business risk rather than a mission loss, has automated nominal operations and staffs for exceptions.

**The functions are the same everywhere.** Every centre separates the authority to decide from the authority to command, keeps flight dynamics and ground-station control as distinct functions, and has engineers who support the control room without commanding from it.

**Even a radar constellation's routine is dominated by exceptions.** The CSA reports that over its mission RADARSAT Constellation received more than 30 000 conjunction data messages, which led to about 65 actionable events and fewer than ten avoidance manoeuvres [12]. Most of the operations centre's attention goes to deciding which of many alerts deserves action, which is the problem the alarm design of Chapter 6 and the anomaly method of Chapter 17 address.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Purpose | An operations centre keeps the spacecraft safe, makes it useful, knows where it is and keeps a record; rooms, positions and rules serve those four functions |
| Rooms | Main control room with a wall display and FD sight lines; support rooms and backroom; flight dynamics, planning and network control; project room; simulation room; backup centre |
| Positions | Seven EOSAT-1 consoles are canonical (Table 4.2); the eleven roles map onto them as primary, combined or support duties (Table 4.3) |
| Seeing and commanding | Every console sees more than it commands; commanding scopes are enforced by the MCS |
| Authority | The FD authorises every state change in the room; the Mission Manager holds mission-level decisions; the GO/NO-GO matrix (Table 4.4) says who calls, who responds and which situations are critical |
| Tools and team | The MCS enforces command scope, seat identity, two-step critical commands and verification; the FD's GO, the FD's restraint and the loop discipline are enforced by the team |
| Staffing | Driven by contacts (about 51 passes a day on five stations, 20 on two), autonomy, phase risk and endurance; LEOP is continuous, routine operations can be largely lights-out |
| Small teams | Keep the FD free of commanding; combine positions that share resources or whose busy periods do not overlap; never let one person both propose and verify a critical action |
| Real centres | ESA, NASA, CSA and Planet differ in size and automation but share the same separation of decision, command, flight dynamics and ground-station control |

---

## Problems

1. **Room plan.** Draw a floor plan for an EOSAT-1 control room in a teaching space measuring 8 m by 10 m with one door and one window wall. Place seven consoles, a wall display and a glass-walled observer area. Show the FD's lines of sight, justify the placement of each pair of coordinating positions (§4.2.7), and identify one compromise you had to make.

2. **Role mapping.** A partner mission adds a second payload, a radio-frequency spectrum monitor with its own operator, and removes propulsion. Revise Tables 4.2 and 4.3 for this mission: which console does the new payload belong to, what happens to the Propulsion console and its duties, and which GO/NO-GO situations in Table 4.4 change?

3. **Who calls?** For each of the following situations, use Table 4.4 to state who calls the poll, who must respond and whether the situation is critical: (a) the battery state of charge is falling and the power engineer wants to shed the payload cooler; (b) the star tracker is blinded and the AOCS engineer wants to drop to a Sun-pointing fallback mode during a planned capture; (c) no telemetry has been received for two minutes after AOS and the TT&C engineer proposes a blind command to switch transponders. Explain where (c) involves two rows of the matrix.

4. **Tool or team?** List three rules from this chapter that the EOSAT-1 MCS enforces and three that only the team enforces. For each team-enforced rule, describe the error that would occur if a team believed the tool enforced it, and propose either a tool change or a procedural safeguard.

5. **Staffing arithmetic.** Using the contact statistics of §4.5.1, estimate how many contacts a single eight-hour shift sees on the two-station LEOP network and on the five-station routine network. If a staffed pass needs ten minutes of preparation before AOS and five minutes of wrap-up after LOS, what fraction of an eight-hour shift is spent in pass-related activity in each case? What does that leave for analysis, planning and rest?

6. **Small-team hazards.** A four-person university team proposes this mapping: person 1 is FD and TT&C; person 2 holds FDIR / Systems and Power & Thermal; person 3 holds Flight Dynamics (AOCS) and Propulsion; person 4 holds Payload Operations. Evaluate the mapping against the rules of §4.6.1 and the combinations to avoid in §4.6.3, and propose an improved four-person mapping.

7. **Lights-out rules.** EOSAT-1 is to move to unattended operation for all passes outside working hours. Write five rules that define what the automation may do without a person (for example, which commands it may send, which alarms page the on-call engineer, which actions wait for a human), and for each rule state which console of Table 4.2 would normally have exercised that authority.

8. **Comparing centres.** Choose two of the operations centres in Table 4.7. Using only the cited public sources, describe how each centre's room organisation and staffing follow from its missions' risk and number of spacecraft. Which features would you adopt for a university CubeSat, and which would you reject?

9. **Backup centre.** Write a one-page plan for continuing EOSAT-1 operations if the main control room becomes unavailable for 48 hours during routine operations. List what must already exist off site, who decides to relocate, and which passes may be missed without risk to the spacecraft, using the autonomy argument of §4.5.1.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ESA, "Who does what at ESA Mission Control?" (web article), European Space Agency. [https://www.esa.int/Enabling_Support/Operations/Who_does_what_in_the_OCC](https://www.esa.int/Enabling_Support/Operations/Who_does_what_in_the_OCC)
3. ESA, "ESOC Main Control Room diagramme" (image and caption), European Space Agency, 2009. [https://www.esa.int/ESA_Multimedia/Images/2009/08/ESOC_Main_Control_Room_diagramme](https://www.esa.int/ESA_Multimedia/Images/2009/08/ESOC_Main_Control_Room_diagramme)
4. ESA, "ESA Mission Control FAQ" (web page), European Space Agency. [https://www.esa.int/Enabling_Support/Operations/ESA_Mission_Control_FAQ](https://www.esa.int/Enabling_Support/Operations/ESA_Mission_Control_FAQ)
5. NASA Johnson Space Center, *Mission Control, Houston* (fact sheet FS-2006-03-009-JSC), NASA. [https://www.nasa.gov/wp-content/uploads/2015/05/160406main_mission_control_fact_sheet.pdf](https://www.nasa.gov/wp-content/uploads/2015/05/160406main_mission_control_fact_sheet.pdf)
6. Kraft, R. H., "Artemis I Mission Control at a Glance" (web article), NASA, 4 August 2022, updated 29 September 2023. [https://www.nasa.gov/missions/artemis/orion/artemis-i-mission-control-at-a-glance](https://www.nasa.gov/missions/artemis/orion/artemis-i-mission-control-at-a-glance)
7. Canadian Space Agency, "RADARSAT Constellation Mission — Components and specifications" (web page), Government of Canada. [https://asc-csa.gc.ca/eng/satellites/radarsat/components.asp](https://asc-csa.gc.ca/eng/satellites/radarsat/components.asp)
8. Patterson, E. S., Watts-Perotti, J. and Woods, D. D., "Voice Loops as Coordination Aids in Space Shuttle Mission Control", *Computer Supported Cooperative Work*, 8(4), pp. 353–371, 1999. [https://doi.org/10.1023/A:1008722214282](https://doi.org/10.1023/A:1008722214282)
9. Forest, G., Apyan, A. and Hillin, A., "Flight Operations" (presentation), SGT Technology Day, Greenbelt, MD, 24 October 2016, NASA NTRS 20160012370. [https://ntrs.nasa.gov/citations/20160012370](https://ntrs.nasa.gov/citations/20160012370)
10. ESA, "SMART-1 simulation campaign" (web article), European Space Agency, 13 August 2003. [https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign](https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign)
11. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 October 2025, clauses 5.5.2 (critical telecommands) and 5.5.4 (telecommand verification), and clause 5.7 (on-board autonomy). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
12. Doyon, M., Abbasi, V., Saad, K. and Côté, S., "Operational Highlights from Canada's Flagship RADARSAT Constellation Mission (RCM)", *SpaceOps 2023*, Dubai, paper ID 420, 2023. [https://publications.spaceops.org/2023/download_by_id.php?id=0420](https://publications.spaceops.org/2023/download_by_id.php?id=0420)
13. McGill, L., "How to Effectively Operate 100's of Satellites: Lessons Learned from Planet Mission Operations" (presentation), Planet, June 2022, hosted by NASA. [https://www.nasa.gov/sites/default/files/atoms/files/how_to_effectively_operate_100s_of_satellites_-_lessons_learned_from_planet_mission_operations.pdf](https://www.nasa.gov/sites/default/files/atoms/files/how_to_effectively_operate_100s_of_satellites_-_lessons_learned_from_planet_mission_operations.pdf)
14. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapter 17.

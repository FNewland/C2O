# Chapter 5 — Voice Loops, Console Discipline and Shift Handover

> **Recommended background.** FAA Advisory Circular AC 120-51E (Crew Resource Management Training) and AC 120-71B (Standard Operating Procedures and Pilot Monitoring Duties), both United States government works; Patterson, Watts-Perotti and Woods (1999) on voice loops in shuttle mission control; Patterson and colleagues (2004) on shift handover. This chapter builds on the positions and the GO/NO-GO matrix of Chapter 4 and prepares for the procedures of Chapter 7 and the anomaly method of Chapter 17.

The voice loop is how an operations team thinks aloud. Telemetry shows what the spacecraft is doing; the loop carries what the team is going to do about it, who has decided, and who has heard. A team that reads telemetry well but talks badly will send the right command at the wrong moment, or two people will send it at once, or nobody will send it because each thought the other had. This chapter describes how voice loops are structured and named, how operators address each other and what kinds of call they make, how GO/NO-GO polls and holds are run, how an anomaly is called out, what aviation's crew resource management teaches a control room, how a shift is handed over and what goes into the operations log. The examples use the EOSAT-1 loops and cards; the practices are those of any operations centre.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain why voice loops are organised as broadcast channels, and describe the loop structure of an operations centre, including the EOSAT-1 loops and their talk and monitor rights
2. Compose voice calls in the addressee–sender–message pattern for reports, requests, directions, read-backs, polls and holds
3. Run a GO/NO-GO poll and a hold, and respond to one, using the pass readiness criteria of card NOM-001
4. Call out an anomaly with the parameter, value, limit and trend, and identify the on-board and ground responses that follow
5. Apply crew resource management behaviours (briefing, speaking up, workload distribution, distraction avoidance) to control-room situations
6. Conduct a shift handover to the structure of card NOM-012 and write operations-log entries that support it

---

## 5.1 Why voice loops matter

A telephone call connects two people. A voice loop connects everyone who has keyed into it: anyone may listen, and anyone with the right to talk may speak to all the others at once. That broadcast property is the reason mission control has used loops for sixty years rather than telephones.

A study of space shuttle mission control by Patterson, Watts-Perotti and Woods found that controllers used the loops for far more than direct messages [1]. Each controller typically talked on one primary loop while monitoring around four others; the STS-76 mission used 164 loops in all. The authors concluded that the most important function of the loops was to let people listen in on communications that concerned them without interrupting their own work. By listening, a controller could:

- **keep track of the mission without being briefed**, because decisions made on the Flight Director's loop were heard by everyone monitoring it;
- **anticipate requests**, because the conversation that would lead to a request for data was audible before the request came;
- **judge when to interrupt**, by hearing whether the person they needed was already busy on another loop; and
- **catch errors**, because a wrong value spoken on a loop could be heard and corrected by someone who knew better.

Broadcasting is also more dependable than point-to-point communication: nobody is accidentally left out of a conversation that matters to them [1]. The cost is discipline. A broadcast channel is shared, so a long, vague or unaddressed call wastes everyone's time and can hide an important one. The rest of this chapter is about that discipline.

Voice and data complement each other. Telemetry is precise and recorded but says nothing about intentions; voice carries intentions and decisions but is ephemeral unless logged. Modern control rooms add chat and shared logs to the loops, and these help with things voice handles badly, such as long numbers, file names and lists. They do not replace the loop for time-critical coordination, because a chat message is read when someone looks at it and a call on the loop is heard when it is made. In a 2025 interview study of operators at the Columbus Control Centre, operators also noted the limits of replaying missed loop conversations: the playback function was of limited use and they wanted to replay individual loops [5]. What was not heard live is effectively lost to the shift, so calls must be made clearly the first time and decisions written in the log.

---

## 5.2 Loop structure and naming

### 5.2.1 Kinds of loops

Most operations centres use the same few kinds of loop.

- **The director's loop.** The Flight Director's (FD's) loop is the primary loop of the room. In shuttle mission control only direct communications between the front-room controllers and the FD were allowed on it [1]. Decisions, GO/NO-GO polls, holds and anomaly call-outs happen here. Everyone in the room monitors it all the time.
- **Coordination loops.** A loop on which positions talk to each other without occupying the director's loop: the power engineer and the payload engineer agreeing the timing of a cooler switch-on, for example. The FD monitors it and hears whatever is agreed.
- **Discipline loops.** One loop per subsystem or discipline, on which the console holder talks to their own support: the backroom engineers, the manufacturer, the station. NASA's front-to-back loops connect each front-room controller to their back-room support staff [1].
- **External loops.** Loops to the ground stations, the launch provider, the manufacturer or partner agencies. During LEOP the launch provider's loop is the source of the separation call.
- **Training loops.** During simulations, a loop on which the simulation officer and role players (playing, say, the ground station or the customer) coordinate. It must never be audible to trainees, because it carries the truth about the injected fault (Chapter 4 §4.2.6).

### 5.2.2 Talk, monitor and off

Each person has, for each loop, one of three states.

- **Off**: not connected.
- **Monitor**: can hear the loop but cannot speak on it.
- **Talk**: can hear and, by pressing a push-to-talk key, speak.

The configuration of who may talk on which loop is part of the authority structure of the room, just as the commanding scope of each console is. Talking is normally push-to-talk: the microphone is live only while the key is pressed, so background noise, side conversations and breathing stay off the loop. An open microphone ("hot mic") is reserved for situations in which the speaker needs both hands, and is announced when switched on and off.

Voice systems for control rooms range from hardware keysets to browser-based clients. The German Aerospace Center (DLR) released its mission-control voice communication platform, openvocs, as open-source software in 2025; it is built on web technologies, chiefly WebRTC, with a browser client usable from almost any current device [6]. The EOSAT-1 simulator follows the same off, monitor and talk model in a browser.

### 5.2.3 The EOSAT-1 loops

Table 5.1 lists the EOSAT-1 loops with their talk and monitor rights. The configuration is data: a mission adds a loop by adding an entry, and nothing in the software names a loop.

**Table 5.1** — EOSAT-1 voice loops, with the positions that may talk and the default state of each loop when a console opens its voice panel. Positions not named may monitor.

| Loop | Purpose | May talk | State when the panel opens |
|---|---|---|---|
| FD loop | Decisions, polls, holds, anomaly call-outs | Every position | Talk for the Flight Director; monitor for everyone else |
| Ops coordination | Position-to-position coordination off the FD loop | Every position | Off; monitor for the Flight Director |
| EPS / TCS | Power (electrical power subsystem, EPS) and thermal (thermal control subsystem, TCS) discipline loop | Power & Thermal, Flight Director, Propulsion (the iodine reservoir heater is a thermal circuit) | Talk for Power & Thermal |
| AOCS / Flight Dynamics | Attitude and orbit control system (AOCS) and flight dynamics discipline loop | Flight Dynamics (AOCS), Flight Director, Propulsion (receives the manoeuvre vector) | Talk for Flight Dynamics (AOCS); monitor for Propulsion |
| TT&C | Telemetry, tracking and command (TT&C) discipline loop; the ground station | TT&C, Flight Director, the ground station | Talk for TT&C |
| Payload | Payload discipline loop | Payload Operations, Flight Director | Talk for Payload Operations |
| FDIR / Systems | On-board computer and fault detection, isolation and recovery (FDIR) discipline loop | FDIR / Systems, Flight Director | Talk for FDIR / Systems |
| Propulsion | Propulsion discipline loop | Propulsion, Flight Dynamics (AOCS), Flight Director | Talk for Propulsion |
| Instructor / SIM | Training only: simulation officer and role players | Simulation officer and role players only | Not available to operating positions |

In Table 5.1 the FD may talk on every loop, but opens the panel talking only on the FD loop, so that the FD's voice does not land on a discipline loop by accident. Propulsion may talk on the EPS / TCS and AOCS loops as well as its own, because its work depends on both: the iodine reservoir must be warmed before arming, and the burn needs the manoeuvre vector and the attitude. The ground station has a voice on the TT&C loop, because the station's "carrier acquired" or "antenna fault" is the first information the TT&C engineer needs at acquisition of signal (AOS).

![Figure 5.1](figures/out/fig_b2_05_1_voice_loops.png)

**Figure 5.1** — EOSAT-1 voice-loop map: the nine loops as horizontal bars, the seven consoles and the ground station as columns, with a filled marker where the position may talk, an open marker where it may only monitor, a square where the key is on when the panel opens (solid: talk; dashed: monitor), and a hatched bar for the training-only loop that operating positions never hear.

<!-- FIG: Matrix diagram (loops as rows, positions as columns: Flight Director, FDIR / Systems, Power & Thermal, Flight Dynamics (AOCS), TT&C, Payload Operations, Propulsion, Ground station (role)). Filled circle = may talk; open circle = monitors at panel start; blank = may monitor (not keyed). Instructor / SIM row hatched and labelled "training only — never routed to operating positions". Data source: sim/configs/eosat1/voice/voice_loops.yaml (access and start keys). House style; greyscale-legible; no colour-only coding. -->

### 5.2.4 Naming loops

A loop's name is spoken many times a day, in a hurry, sometimes over a poor line. The spoken name is the label on the key, never "comms" one day and "radio" the next. Names are short and acoustically distinct, and no abbreviation may mean two things: on EOSAT-1 "FD" means Flight Director, so the attitude console, Flight Dynamics, is FDYN in writing and "AOCS" on the loop, and its loop is the "AOCS loop". In a bilingual team the label on the key may be translated (the FD loop is the *boucle DV* in French), but the identifier used in logs and configuration stays the same, so that a log entry is unambiguous whoever reads it.

---

## 5.3 Addressing and call types

### 5.3.1 Call signs

Operators address each other by the call sign of their position. A call sign survives a shift change; a person's name does not, and using names on the loop makes the newcomer at a console invisible. Table 5.2 gives the call signs used for EOSAT-1 in this book.

**Table 5.2** — EOSAT-1 voice call signs.

| Position | Call sign | Notes |
|---|---|---|
| Flight Director | "Flight" | Never "FD" on the loop, to avoid confusion with flight dynamics |
| FDIR / Systems (Spacecraft Controller) | "Systems" | Announces FDIR events and the card in use |
| Power & Thermal | "Power" or "Thermal" | The person at the console uses the call sign of the duty they are speaking for |
| Flight Dynamics (AOCS) | "AOCS" | The flight dynamics specialist, when on the loop, is "Orbit" |
| TT&C | "T-T-and-C" | |
| Payload Operations | "Payload" | |
| Propulsion | "Prop" | |
| Ground segment engineer | "Ground" | Voice of the station network |
| Mission Manager | "Mission" | Rarely speaks on the FD loop |
| All positions | "All stations" or "All positions" | For announcements and polls |

### 5.3.2 The addressing pattern

Every call follows the same pattern: **addressee, sender, message.**

> "Flight, Power — eclipse entry in four minutes, state of charge 81 per cent, predicted 64 per cent at exit."

Putting the addressee first matters for a simple reason: a listener who hears their own call sign at the start of a transmission attends to what follows, while everyone else can let it pass. The sender comes second so that the addressee knows whom to answer. The message comes last and is as short as it can be while remaining complete.

The addressee answers with their own call sign and an acknowledgement, a response or a "standby":

> "Power, Flight — copy."

A call that omits the addressee ("Can someone check the battery?") is not answered, or is answered by two people at once. A call that omits the sender leaves the addressee to guess whom to reply to.

### 5.3.3 Call types

Calls fall into a small number of types, each with an expected response. Table 5.3 lists them. The vocabulary is kept small on purpose: every operator must know it without thinking.

**Table 5.3** — Voice call types and standard words used on the EOSAT-1 loops.

| Call type | Example | Expected response |
|---|---|---|
| Report | "Flight, AOCS — fine pointing achieved, attitude error zero point zero four degrees." | "Copy" |
| Request (for authority) | "Flight, Payload — request GO for payload power on." | A poll, or "Go", "No-go, [reason]" or "Hold, [reason]" |
| Direction | "Payload, Flight — go for payload power on." | Read-back, then execution |
| Read-back | "Flight, Payload — going for payload power on." | Silence (correct) or correction |
| Status check | "Systems, Flight — status?" | Status, or "Standby" |
| Standby | "Flight, Power — standby." | None; the speaker will come back |
| Standby with time | "Flight, Power — standby thirty." | None; the speaker will come back within thirty seconds |
| Poll | "All positions, Flight — GO/NO-GO for pass activities." | Each position in order: "Go", "No-go, [reason]" or "Hold, [reason]" |
| Hold | "Hold, hold, hold — Payload, cooler current high." | All commanding stops; the FD acknowledges |
| Resume | "All positions, Flight — resume, step four." | Action resumes |
| Mark | "Mark — antenna deployment confirmed." | The time is recorded in the log |
| Anomaly | "Flight, Power — anomaly, bus voltage twenty-eight point three, below yellow, falling." | The FD acknowledges and directs (§5.6) |
| Pass calls (AOS; loss of signal, LOS) | "AOS in two", "AOS, Troll", "LOS in one", "LOS" | None |
| Loop order | "Loop discipline." | Everyone stops; the FD names who speaks |

### 5.3.4 Read-back

A direction that changes the spacecraft's state is read back by the person who will execute it. The read-back repeats the essential content (the command, the target and the value) in the speaker's own words, prefixed by "going for", and the director stays silent if it is correct and corrects it if not.

> "Payload, Flight — go for cooler set-point minus fifteen."
>
> "Flight, Payload — going for cooler set-point minus fifteen."

Read-back costs a few seconds. It catches mishearings (fifteen for fifty), mis-rememberings (the wrong unit) and the wrong addressee executing an instruction meant for someone else. Aviation uses the same structure for checklists: the pilot leading the checklist challenges each item and the other pilot verifies and responds, and the response should state the actual status rather than a generic word such as "set" or "checked" [4]. The control-room equivalent is "going for cooler set-point minus fifteen"; "going for it" confirms nothing.

### 5.3.5 Numbers, units and names

Numbers on the loop are spoken digit by digit or in full words, with the unit, every time: "twenty-eight point three volts" rather than "twenty-eight three". A value is reported with the information the listener needs to judge it: the parameter, the value and unit, the limit it is near or past, and the trend.

Parameter names are spoken as their meaning ("bus voltage", "state of charge", "attitude error") and never as mnemonics or identifiers. A string of initials spoken at speed ("STR fault, gyros in DRA, resetting EST") can be understood only by someone who already knows what is being said. A team that needs shorthand agrees it in advance and briefs it to newcomers before they join the loop.

---

## 5.4 Console and loop discipline

Discipline on the loop and at the console are two halves of the same thing: making sure that the right person does the right thing at the right time, and that everyone else knows.

### 5.4.1 Rules of the loop

1. **Listen before you talk.** Before pressing the key, check that the loop is free. When two people talk at once, neither message gets through.
2. **The FD loop has priority.** If a call on the FD loop is addressed to you while you are talking on a discipline loop, break off and answer.
3. **Never go silent during an active action.** If you are working and cannot answer, say "standby" or "standby thirty". Silence on the loop can mean "I am working", "I did not hear you" or "I am confused", and the listener cannot tell which.
4. **The FD also must not go silent.** During an anomaly, a silent FD leaves the room unsure whether to act. If the FD is quiet for too long, Systems asks "Flight, status?" and the FD answers, if only with "standby".
5. **Cross-talk is stopped at once.** When two people talk over each other, the FD calls "loop discipline", everyone stops and the FD names who speaks first. Between the FD and an operator, the operator usually has the time-critical information and speaks first.
6. **Close the loop.** Every request receives an answer; every direction receives a read-back; every report receives "copy". Otherwise a task can stay unfinished without anyone knowing.

### 5.4.2 Quiet periods

Some periods require the loop to carry only what bears on the activity in hand: the final minutes before AOS on a first acquisition, a deployment sequence, a burn, a recovery from safe mode. Aviation calls the equivalent rule sterile cockpit discipline, and the Federal Aviation Administration's crew resource management guidance asks training to stress it [3]. In a control room the FD announces the start and end of a quiet period, and during it every call that is not about the activity waits.

### 5.4.3 Discipline at the console

The console has its own rules.

- **The procedure is in front of you.** Commands that change the spacecraft's state are sent from a card, step by step, rather than from memory (Chapter 7). When a situation is not covered by a card, the team says so on the loop and the FD decides how to proceed.
- **Announce, authorise, send, verify, report.** A state-changing command is announced or requested on the loop, authorised by the FD, read back, sent, verified in telemetry and reported. The cycle is the same whether the command is one of fifty in a commissioning card or a single switch.
- **One command at a time.** The next step waits for the verification of the last one (Chapter 6 §6.8). A command stack can be prepared ahead of time; it is released one step at a time.
- **Pre-staging is allowed.** Building a command in the stack before the GO arrives saves seconds; sending it before the GO is a violation, whatever the outcome.
- **Conditional steps are read aloud.** In the Columbus interview study, operators asked for better visual highlighting of conditional statements in procedures [5]. Reading the condition aloud ("if bus voltage below twenty-eight point four, go to step nine") makes the branch visible to the whole room.
- **Verification is reported on the loop.** The same study found that successful command execution was not always apparent to operators [5]. The operator who sent a command reports its verification: "Flight, Payload — payload power on, completion received, payload current zero point four amps."

---

## 5.5 GO/NO-GO polls and holds

### 5.5.1 Anatomy of a poll

A GO/NO-GO poll is the FD's tool for making a decision with the whole relevant team. It has six steps.

1. **The FD states the decision and the positions polled.** "All positions, Flight — GO/NO-GO for payload power on." The positions named are those the GO/NO-GO matrix requires (Chapter 4 Table 4.4) plus any the FD judges affected.
2. **Each position answers in a fixed order.** A fixed order (for EOSAT-1, the order of Table 4.2) means no position is forgotten and no two answer at once. The answers are "go", "no-go" with a reason, or "hold" with a reason.
3. **The FD declares the result.** "Go for payload power on." Or: "No-go for payload power on; Thermal reports focal plane above band; we will re-poll in two minutes."
4. **The owner reads back and executes.** "Flight, Payload — going for payload power on."
5. **The owner reports the result.** "Flight, Payload — payload power on, current nominal."
6. **The decision is logged**, with the time, the positions polled, the answers and the result. On EOSAT-1 the mission control system (MCS) records each console's answer to a poll.

A position answers for what it owns. Power answers about power margin and Payload about the payload's readiness; neither answers for the other's subsystem. A position that has no stake in the decision still answers ("go") so that the FD knows it has been heard.

A **no-go** must come with a reason, and the FD must investigate the reason before re-polling or proceeding. A no-go gives the FD information it did not have. It does not veto the mission, and nobody should apologise for calling one. A team in which people hesitate to call no-go has stopped using its poll (§5.7).

![Figure 5.2](figures/out/fig_b2_05_2_gonogo_poll.png)

**Figure 5.2** — Sequence of a GO/NO-GO poll: the owner's request, the FD's call to the polled positions, the responses in fixed order, the FD's declaration, the owner's read-back and execution, the verification report and the log entry, with the branch taken when any position answers no-go or hold.

<!-- FIG: Swimlane sequence diagram. Lanes: Owner console (e.g. Payload), Flight Director, Polled positions (Power & Thermal, Flight Dynamics (AOCS), FDIR / Systems), MCS / log. Steps numbered 1–6 matching §5.5.1. Decision diamond after responses: "all GO?" yes -> declare GO; no -> "investigate reason, re-poll or abandon". Log icon receiving: poll opened, each answer, result, command sent, verification. Source: §5.5.1; mcs/gonogo_matrix.yaml. -->

### 5.5.2 The pass readiness poll

The most frequent poll in routine operations opens every pass. Card NOM-001, Pass Startup, ends with a FD poll of every subsystem against the criteria of Table 5.4. Nothing else happens in the pass until it returns all GO, or until the FD has decided how to handle a no-go.

**Table 5.4** — Pass readiness criteria of card NOM-001: each position's GO condition at the start of a pass.

| Position answering | GO when |
|---|---|
| Power | State of charge above 50 % (bus voltage about 28.8 V or more as the cross-check), power margin positive |
| AOCS | AOCS mode nominal; attitude error below 1°; roll and yaw rates below 0.05 °/s; pitch rate at the orbit rate (0.043 to 0.083 °/s) |
| T-T-and-C | Link up (receiver locked); link margin above 3 dB |
| Thermal | All temperatures within their nominal limits |
| Systems | On-board computer in nominal mode; processor load below 80 % |
| Payload | In standby if required by the plan; image store below 90 % full |

A position that does not meet its criterion answers no-go with the reason, and the card names the response: a state of charge below 50 %, or the power subsystem in its safe mode, sends the team to the EPS safe-mode card (CTG-005); an AOCS in its safe mode sends it to the AOCS anomaly recovery card (CTG-002); and so on. Every no-go in the poll therefore leads to a named card.

### 5.5.3 Holds

Anyone in the room may call a hold. A hold means: stop commanding now, keep the spacecraft in its current state, and wait for the FD. It is called on the FD loop, repeated so that it cannot be missed, and followed at once by the reason.

> "Hold, hold, hold — Thermal, focal plane rising fast."

Every console stops at the current step. The FD acknowledges ("All positions, Flight — holding at step six; Thermal, go ahead"), hears the reason and decides. Only the FD resumes ("All positions, Flight — resume at step six") or redirects. A hold is not an abort: the procedure stays where it is, and the step that was about to be sent is sent only after the resume.

Holds are the cheapest safety device in a control room, and their value depends entirely on everyone feeling free to call one. A newcomer who calls a hold for a reason that turns out to be harmless has done the right thing, and the FD's response should make that clear.

### 5.5.4 Polls under time pressure

Passes are short. EOSAT-1's average 7.5-minute contact leaves no room for leisurely polls when something goes wrong ten minutes before LOS. Three practices keep polls useful under pressure.

- **Poll only the positions that matter.** The matrix names who must respond; under pressure the FD polls those and no others.
- **State the time.** "Flight, all positions — four minutes to LOS. GO/NO-GO for load shed stage one." Everyone answers knowing the time available.
- **Make the default safe.** If the poll cannot be completed before LOS, the team does not send the command; the spacecraft's on-board protection holds it until the next pass, and the team uses the gap to prepare. The exception is an emergency, in which the FD orders the action directly (Chapter 4 §4.4.5).

### 5.5.5 An example poll

Table 5.5 shows a payload power-on poll during commissioning as it would be heard on the FD loop. The times are seconds from the request.

**Table 5.5** — Example GO/NO-GO poll on the FD loop: payload power-on during commissioning.

| Time (s) | Speaker | Call |
|---|---|---|
| 0 | Payload | "Flight, Payload — request GO for payload power on, card COM-009 step three." |
| 4 | Flight | "All positions, Flight — GO/NO-GO for payload power on. Systems?" |
| 7 | Systems | "Flight, Systems — go." |
| 9 | Power | "Flight, Power — go. State of charge seventy-eight per cent, margin positive." |
| 13 | Thermal | "Flight, Thermal — hold. Focal plane still warming after the cooler test, minus eighteen and rising. Request two minutes." |
| 18 | Flight | "Copy, Thermal. All positions, Flight — holding payload power on. Thermal, call me when the focal plane is stable." |
| 136 | Thermal | "Flight, Thermal — focal plane stable at minus twelve, within band. Go." |
| 140 | Flight | "AOCS?" |
| 142 | AOCS | "Flight, AOCS — go." |
| 144 | Flight | "T-T-and-C?" |
| 145 | T-T-and-C | "Flight, T-T-and-C — go, eight minutes to LOS." |
| 148 | Flight | "Payload, Flight — go for payload power on." |
| 150 | Payload | "Flight, Payload — going for payload power on." |
| 161 | Payload | "Flight, Payload — payload power on, completion received, payload current nominal." |
| 163 | Flight | "Copy. Mark." |

The hold did not end the poll: the FD resumed it where it stopped, and the positions already polled did not need to answer again because nothing they owned had changed in two minutes. Had the hold lasted longer, or had something changed, the FD would have re-polled from the start.

---

## 5.6 Anomaly call-outs

### 5.6.1 The call-out

An anomaly call-out is the first step of the anomaly method of Chapter 17 (detect, make safe, diagnose, recover, close out). It has a fixed form so that the FD gets everything needed for a first decision in one transmission:

> "Flight, [position] — anomaly, [parameter], [value and unit], [limit], [trend]."

For example:

> "Flight, Power — anomaly, bus voltage twenty-eight point three volts, below yellow, falling."

The parameter and the value are both required: "power problem" tells the FD nothing it can act on. The limit says how serious it is; the trend says how urgent. If the operator knows the on-board response, or the card that applies, they add it; if they do not, they say so and the FD asks Systems.

### 5.6.2 What happens next

On EOSAT-1, as on most spacecraft, two responses run in parallel after an out-of-limit condition: the spacecraft's and the room's.

**On board**, the monitoring service may have detected the same condition and the event-action service may already have acted. The bus-voltage example has two on-board thresholds: a warning at 28.4 V, where load shedding begins, and an alarm at 27.7 V, the EPS safe-mode level. The ground's own limits on the same parameter are set at the same values (Chapter 6 §6.6), so the operator sees the yellow at the moment the spacecraft starts to shed. Systems reports what the spacecraft has done: "Flight, Systems — on-board monitor tripped, event-action rule switched off the payload line."

**In the room**, the FD acknowledges, decides who leads, and names the card. The MCS helps: each EOSAT-1 alarm carries a link to the contingency card most likely to apply, chosen first by the parameter, then by the on-board event and finally by the subsystem. For the bus voltage that card is CTG-001, Under-Voltage Load Shed.

The order of calls after a call-out is:

1. **The FD acknowledges** and, if needed, calls a hold on other activity.
2. **Systems reports the on-board state**: FDIR level, rules fired, mode changes.
3. **The owning position gives its assessment**: what it thinks is happening, how fast, and what it proposes.
4. **The FD decides**: which card, who leads, what the others do. Under time pressure the first decision is always to make the spacecraft safe for the next gap in contact (Chapter 17).

### 5.6.3 Example exchange

Table 5.6 shows a short exchange for an under-voltage during an eclipse pass. It is illustrative: the values come from the EOSAT-1 limits, the dialogue is invented.

**Table 5.6** — Illustrative anomaly exchange on the FD loop: bus under-voltage in eclipse.

| Time (s) | Speaker | Call |
|---|---|---|
| 0 | Power | "Flight, Power — anomaly, bus voltage twenty-eight point three volts, below yellow, falling slowly. State of charge forty-five per cent. In eclipse, eleven minutes to exit." |
| 3 | Flight | "Copy, Power. All positions, hold current activities. Systems, on-board state?" |
| 7 | Systems | "Flight, Systems — on-board warning on bus voltage. Event-action fired: payload line off. FDIR level warning. No mode change." |
| 12 | Payload | "Flight, Payload — confirm payload off, current zero. No capture was in progress." |
| 15 | Flight | "Power, assessment?" |
| 17 | Power | "Flight, Power — with the payload off, the battery carries the remaining load to eclipse exit. Predicted state of charge at exit forty-one per cent. Recommend CTG-001, stop at stage one, no further shed unless bus voltage reaches twenty-seven point seven." |
| 26 | Flight | "Copy. All positions, Flight — we are in CTG-001, Power leads. Power, go for CTG-001 step one. T-T-and-C, time to LOS?" |
| 30 | T-T-and-C | "Flight, T-T-and-C — five minutes to LOS, next AOS Svalbard in thirty-one minutes." |
| 33 | Power | "Flight, Power — going for CTG-001 step one." |
| 34 | Flight | "Mission, Flight — payload off for at least two passes; imaging plan affected. Details at LOS." |

The FD did not try to diagnose the battery. The FD kept the room's attention on the spacecraft's safety, gave the lead to the owner, checked the time available and informed the Mission Manager of the consequence. The diagnosis (why the state of charge was low at that point in the orbit) is work for the period after LOS (Chapter 17).

![Figure 5.3](figures/out/fig_b2_05_3_anomaly_callout.png)

**Figure 5.3** — Timeline of an anomaly call-out: telemetry crosses the yellow limit, the on-board monitor and event-action respond, the ground alarm is raised, the operator calls out, Systems reports the on-board state, the owner assesses, the FD names the card and the lead, and the first make-safe step is sent, with the time to LOS shown as a shrinking bar.

<!-- FIG: Horizontal timeline 0–40 s. Upper track: spacecraft (parameter trace crossing 28.4 V yellow line; marker "on-board warning; event-action: payload line off"). Middle track: MCS (alarm raised UNACK; acknowledged at ~3 s; card link CTG-001 shown). Lower track: voice (call-out, hold, Systems report, owner assessment, FD decision, read-back). Bottom bar: time to LOS decreasing. Values from mcs/limits.yaml (bus voltage yellow 28.4 V, red 27.7 V) and monitoring/s12_definitions.yaml; card link from mcs/alarm_procedures.yaml. -->

---

## 5.7 Crew resource management in the control room

Aviation learned in the 1970s that well-trained individual pilots could still crash a serviceable aircraft because they did not work together: a captain who was not challenged, a first officer who did not speak up, a crew that fixed on a minor fault and stopped flying the aircraft. The response was crew resource management (CRM). The FAA's advisory circular defines CRM as the effective use of all available resources (human resources, hardware and information) and groups its skills into three clusters: communications processes and decision behaviour; team building and maintenance; and workload management and situation awareness [3].

None of these is specific to aircraft. Table 5.7 maps the behaviours the advisory circular describes onto control-room practice.

**Table 5.7** — Crew resource management behaviours from FAA AC 120-51E and their control-room equivalents.

| CRM behaviour (AC 120-51E) | In the control room |
|---|---|
| Briefings that establish an environment for open, interactive communication and cover the most threatening situations | The pre-pass brief: plan, constraints, the riskiest step, what would make the FD call no-go, who leads if something goes wrong |
| Inquiry, advocacy and assertion: speak up and state information with appropriate persistence; questions answered openly | Call no-go or hold with a reason; repeat a concern if it was not acknowledged; the FD answers questions without defensiveness |
| Crew self-critique, accepted objectively and non-defensively | The post-pass debrief: what went as planned, what did not, what to change; no blame |
| Operational decisions clearly stated to other crew members; bottom lines for safety established | The FD declares every decision on the loop; the pre-pass brief states the limits beyond which the team will not go |
| Leadership and followership: decisive action when required; adherence to standard operating procedures | The FD decides and the team follows the card; deviations are stated and authorised, never improvised silently |
| Interpersonal relationships: remain calm under stress; recognise stress and fatigue in oneself and others | A calm voice on the loop; an operator who sees a tired colleague tells the FD |
| Workload distribution: speak up when work overloads are recognised | "Flight, Power — I am saturated, request Thermal take the heater steps." |
| Preparation, planning and vigilance: active monitoring; avoid tunnel vision under stress | Someone always flies the spacecraft: while two people diagnose, the FD and the others keep watching the rest of the telemetry and the time to LOS |
| Distraction avoidance: non-operational factors kept out; secondary tasks prioritised | Quiet periods (§5.4.2); visitors behind the glass; phones away from consoles |

Two of these behaviours deserve emphasis because they fail most often in student and small teams.

**Speaking up.** The advisory circular expects crew members to state their information with appropriate persistence, and treats appropriate questioning as a desirable behaviour that should have no negative repercussions [3]. In a control room the newest member of the team is often the one at the console showing the first symptom. If that person hesitates because the FD is senior, the team loses its earliest warning. The FD's response to the first no-go or hold of a newcomer sets the culture of the room for the rest of the mission.

**Somebody flies the spacecraft.** Under stress, attention narrows. The classic failure is a whole team gathered around one console diagnosing a fault while another parameter drifts out of limits unnoticed, or while LOS arrives before the make-safe step is sent. The FD's job during an anomaly is to keep the whole picture: who is diagnosing, who is watching everything else, and how long until LOS.

Aviation's standard operating procedures add one more practice that transfers directly: role changes are made "with verbal assignment and verbal acceptance", with a short brief of the aircraft's state [4]. In a control room, when the console changes hands for a break, the incoming operator says "I have the console" and the outgoing operator says "you have the console" after a short state brief. This is a handover in miniature, and §5.8 describes the full one.

---

## 5.8 Shift handover

A shift handover transfers responsibility for the spacecraft from one team to another. It is a moment of high risk: the outgoing team knows things it has not written down, the incoming team has not yet built its picture, and both are distracted. A study of handovers in four settings with high consequences for failure (NASA's space shuttle mission control, two Canadian nuclear power plants, a railroad dispatch centre and an ambulance dispatch centre) identified 21 handover strategies, 19 of which were used in at least one of the settings [2]. Several were found only in mission control:

- the outgoing controller writes a summary before the handover;
- the outgoing team shares its position on plan changes and contingencies;
- people on call receive intermittent status updates; and
- the outgoing controller oversees the incoming one's work after the update, through a one-hour overlap of shifts.

Other strategies were common to several settings: a face-to-face verbal update with interactive questioning, limiting interruptions during the update, the incoming person raising topics as well as the outgoing person, the incoming person scanning recent log entries, a clear transfer of responsibility shown by physical position and control of the tools, and delaying the transfer during critical activities [2]. Read-back, in which the incoming person repeats the update to confirm it, was in the list of strategies but was not observed in any of the four settings [2]. The EOSAT-1 practice described below adds it.

### 5.8.1 The NOM-012 handover

Card NOM-012, Shift Handover, structures the handover between the outgoing and incoming Flight Directors in five steps.

1. **Review all subsystem states.** A full housekeeping sweep of the six main subsystem reports, followed by a verbal status summary from each console to its relief: power budget, battery trend and heater activity from Power & Thermal; mode, pointing, wheel speeds and momentum from AOCS; link status, next contact and the state of the telemetry rate ladder from TT&C; imaging status, storage and pending downlinks from Payload; computer health, reboot count, memory and active FDIR rules from Systems.
2. **Check pending alarms and anomalies.** Every active limit violation, every alarm acknowledged but not resolved, every parameter being watched for a trend, every rejected telecommand and every FDIR action that fired during the shift, each with its disposition.
3. **Review the contacts for the next twelve hours.** Station, AOS and LOS times, maximum elevation, the activities planned for each contact and the link configuration each needs. A pass planned for a stored-data dump needs the HIGH rate tier, which needs downlink mode and a maximum elevation of at least 10°; the geometry is checked before the dump is promised.
4. **Verify the stored commands.** The on-board time-tagged schedule is listed and checked: every command still valid and intended, execution times consistent with the latest orbit prediction, and any command to delete or change identified.
5. **Declare the handover.** The outgoing FD summarises the shift: anomalies, cards executed, notable events, open actions with their owners, constraints and deferred activities. The incoming FD acknowledges the spacecraft state, accepts the open actions and confirms awareness of the plan. Both log the handover time and sign the pass log. The incoming FD now has the console.

Two rules of NOM-012 deserve special attention.

**The outgoing FD keeps authority during an anomaly.** If an anomaly is detected during the handover sweep, or a critical alarm triggers, the handover pauses and the outgoing FD leads the response until the situation is stable. This is the strategy of delaying the transfer during critical activities [2], written into the card.

**The handover checks that commanded state equals actual state.** NOM-012 asks TT&C to confirm that the commanded telemetry rate tier equals the active one and that downlink mode is off outside a dump: routine operations belong at the LOW tier (16 kbit/s). A handover that leaves the spacecraft commanded to the HIGH tier with downlink mode latched leaves a gate open for the next shift. The general rule is that every difference between what was commanded and what the spacecraft is doing is either explained in the handover or closed before it.

### 5.8.2 What the outgoing FD says

The content of the declaration in step 5 follows a fixed order, so that the incoming FD can tell when something is missing. Table 5.8 gives the order used in this book.

**Table 5.8** — Content of the Flight Director's handover brief, in order.

| # | Item | Example |
|---|---|---|
| 1 | Phase and time | "Phase nominal, mission elapsed time day 212. No phase boundary planned." |
| 2 | Last completed pass | "Last pass Iqaluit, nominal, image dump complete." |
| 3 | Open anomalies | Each with its status (active, acknowledged, cleared) and the card in progress: "Overcurrent on the payload line, acknowledged, CTG-012 step three of seven complete." |
| 4 | Open work | Cards begun and not finished: "Imaging session, two of three targets acquired, third deferred to next pass." |
| 5 | Next pass | Station, AOS, planned cards and who leads each |
| 6 | Commitments | What the Mission Manager has promised to users this shift |
| 7 | Authorisations outstanding | Any GO given but not yet executed: "I authorised a momentum dump; AOCS has not executed. Re-confirm before they do." |
| 8 | The team | Fatigue, absences, anything the incoming FD needs to know about the people |

Item 7 is the most dangerous. A GO given by one FD and executed during the next FD's shift is a decision taken on information that may no longer hold. The incoming FD re-confirms every outstanding authorisation before it is executed.

The incoming FD then reads back the two items most likely to matter (normally the open anomalies and the outstanding authorisations) and asks questions. The handover is complete only when the incoming FD says so.

### 5.8.3 Console handovers

Each console also hands over to its relief, in parallel with the FD handover and in the same structure: state, open items, next pass, outstanding authorisations. The incoming operator scans the console's recent log entries and plots before the verbal update, as the mission control controllers in the handover study did [2], and takes the console with a spoken "I have the console".

### 5.8.4 Overlap and timing

The handover takes time, and it must be planned. The plan puts the handover inside a gap between passes and away from any critical activity. Where staffing allows, the outgoing team stays for a period after the handover, available for questions and watching the first pass of the new shift; NASA mission control used a one-hour overlap [2]. A handover that runs long usually means that the outgoing team did not keep its log during the shift.

![Figure 5.4](figures/out/fig_b2_05_4_handover.png)

**Figure 5.4** — Shift handover on a pass timeline: the outgoing team's last pass, the handover in the gap that follows (subsystem sweep, alarms, next twelve hours of contacts, stored commands, declaration), the incoming team's first pass, and the overlap period during which the outgoing team remains available.

<!-- FIG: Timeline over ~3 hours with pass bars (from a five-station contact pattern: passes ~7.5 min, gaps ~33 min median). Mark "Outgoing shift", "Handover (NOM-012 steps 1–5)" in a gap, "Incoming shift", and a shaded "overlap (outgoing team available)" band. Pass statistics from number log (Contacts). -->

---

## 5.9 The operations log

The operations log is the written memory of the shift. It is what the incoming team reads before the handover, what the anomaly review board reads after an event, and what the archive of Chapter 11 preserves for the life of the mission.

### 5.9.1 What goes in

A log entry has a time (UTC), a position, a person and an event. The events that must be logged are:

- every telecommand sent, with its verification result;
- every alarm raised and every acknowledgement;
- every GO/NO-GO poll, with the answers and the result;
- every card started, held, resumed, completed or abandoned, with the step reached;
- every anomaly opened, with its first symptoms and the card used;
- every "mark" called on the loop;
- every deviation from a card or a plan, with its authorisation;
- the AOS and LOS of every pass, and whether telemetry was received; and
- the handover, with both signatures.

Much of this can be captured automatically. The EOSAT-1 MCS records every command with the position, the person and the screen from which it was sent; records each console's answer to a GO/NO-GO poll and each card step executed; and keeps a pass log built only from ground knowledge (AOS and LOS from its own orbit propagation, and the first and last telemetry frame received in each pass) so that "was the last pass worked?" has an answer that does not depend on anyone's memory.

What cannot be captured automatically is the reasoning: why the FD said no-go, what the team thought was happening, what it decided not to do. Those are the entries that make a log useful to the next shift and to an anomaly review board, and they are written by people.

### 5.9.2 How to write an entry

Log entries are factual, timed and short. They record what was observed and decided, and leave out opinions about people. Table 5.9 gives examples.

**Table 5.9** — Rewriting operations-log entries.

| Instead of | Write |
|---|---|
| "Battery weird again." | "14:32:10 Power: state of charge 24 % at eclipse mid-point, 6 points below the same point yesterday. Watching. No action." |
| "Payload messed up the capture." | "15:05:42 Payload: capture command rejected at acceptance (wrong mode). Payload was in standby, not imaging. Re-sent after mode change, completed 15:06:30." |
| "Did the handover." | "18:00 Handover FD A to FD B. Open: overcurrent on payload line (CTG-012 step 3/7). Outstanding GO: none. Signed A, B." |

### 5.9.3 Voice recordings

Operations centres commonly record their voice loops so that an event can be reconstructed afterwards. Recordings complement the log but do not replace it: finding a decision in hours of audio is slow, and the Columbus operators' experience with loop playback suggests that audio is a poor tool for catching up [5]. The EOSAT-1 voice configuration has recording off by default; a team that switches it on must also decide who may listen to the recordings and for how long they are kept.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Why loops | Loops are broadcast channels; their main value is that people can listen in without interrupting; broadcast costs discipline |
| Structure | Director's loop, coordination loop, discipline loops, external loops, training loops; each person is off, monitoring or talking on each loop |
| EOSAT-1 loops | Nine loops (Table 5.1); everyone may talk on the FD loop; subsystem loops belong to their owners; the training loop never reaches operating positions |
| Addressing | Addressee, sender, message; call signs by position; "Flight" for the Flight Director |
| Call types | Report, request, direction, read-back, status check, standby, poll, hold, resume, mark, anomaly, pass calls (Table 5.3) |
| Discipline | Listen before talking; never go silent; close every loop; quiet periods for critical activities; one command at a time from the card |
| Polls and holds | The FD states the decision, polls in fixed order, declares, the owner reads back and executes; anyone can call a hold; only the FD resumes; NOM-001 opens every pass (Table 5.4) |
| Anomaly call-outs | "Flight, [position] — anomaly, [parameter], [value], [limit], [trend]"; Systems reports the on-board response; the FD names the card and the lead |
| CRM | Briefing, speaking up, self-critique, clear decisions, workload distribution, vigilance, distraction avoidance; somebody always flies the spacecraft |
| Handover | Five steps of NOM-012; fixed brief order (Table 5.8); outgoing FD keeps authority during an anomaly; re-confirm outstanding authorisations |
| Log | Time, position, person, event; automatic capture of commands, alarms, polls and passes; people write the reasoning |

---

## Problems

1. **Rewrite the calls.** Rewrite each of the following calls in the addressee–sender–message pattern with the information an FD needs: (a) "Battery's looking low."; (b) "Can I turn the payload on?"; (c) "Done."; (d) "We've lost lock." State, for each, the call type of Table 5.3.

2. **Loop design.** A partner mission flies two identical spacecraft from the same room with one shared FD and separate subsystem teams. Design its loop structure in the format of Table 5.1. Which loops are shared and which duplicated? How do you name the loops and call signs so that a call can never reach the wrong spacecraft's team?

3. **Pass readiness poll.** At AOS over Troll, EOSAT-1 telemetry shows: state of charge 66 %, bus voltage 30.4 V, power margin positive; AOCS nominal, attitude error 0.3°, rates nominal; link up, margin 4.1 dB; temperatures nominal; on-board computer nominal, processor load 71 %; payload in standby, image store 93 % full. Write the poll as it would be heard on the FD loop using Table 5.4, identify every no-go and its reason, and state the FD's decision and the card or action that follows each no-go.

4. **Holds.** During a recovery from safe mode, the Thermal engineer sees the battery temperature at 3 °C and falling and is unsure whether it matters. Write the calls that should follow, and explain why a hold is appropriate even if the temperature turns out to be harmless. Which row of the GO/NO-GO matrix in Chapter 4 governs the recovery, and what does it require of the FD?

5. **Anomaly call-out.** The attitude error rises from 0.05° to 1.3° over 40 seconds during a capture. Using the EOSAT-1 ground limits (yellow at 1°, red at 2°), write the call-out, the expected response from Systems, the assessment you would expect from AOCS, and the FD's first decision. Which positions must the FD poll before authorising an AOCS fallback mode?

6. **CRM in a debrief.** A pass ended with a load-shed step sent four seconds after LOS, so its verification was not received. In the debrief it emerges that the Power engineer had seen the trend two minutes earlier but did not call it because the FD was busy with a payload question. Using Table 5.7, identify which CRM behaviours failed, and propose two changes, one to the room's practice and one to the tools, that would have made the call more likely.

7. **Handover brief.** Write the outgoing FD's handover brief (Table 5.8) for this situation: phase nominal; the last pass over Svalbard completed an image dump; an overcurrent trip on the payload line is acknowledged with CTG-012 at step three of seven; a momentum dump was authorised but not yet executed; the next pass is over Inuvik in 26 minutes with a planned capture; and the Mission Manager has promised the customer an image by the end of the day. Then write the incoming FD's read-back and two questions you would expect them to ask.

8. **Log entries.** Rewrite the following log entries in the style of §5.9.2: (a) "TT&C link problem, fixed itself"; (b) "Lots of alarms at AOS, acked them all"; (c) "FD said no to the burn." For each, list what information was missing and why it matters to the next shift or to an anomaly review board.

---

## References

1. Patterson, E. S., Watts-Perotti, J. and Woods, D. D., "Voice Loops as Coordination Aids in Space Shuttle Mission Control", *Computer Supported Cooperative Work*, 8(4), pp. 353–371, 1999. [https://doi.org/10.1023/A:1008722214282](https://doi.org/10.1023/A:1008722214282)
2. Patterson, E. S., Roth, E. M., Woods, D. D., Chow, R. and Gomes, J. O., "Handoff strategies in settings with high consequences for failure: lessons for health care operations", *International Journal for Quality in Health Care*, 16(2), pp. 125–132, 2004. [https://doi.org/10.1093/intqhc/mzh026](https://doi.org/10.1093/intqhc/mzh026)
3. Federal Aviation Administration, *Crew Resource Management Training* (Advisory Circular AC 120-51E), US Department of Transportation, 22 January 2004. [https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-51E.pdf](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-51E.pdf)
4. Federal Aviation Administration, *Standard Operating Procedures and Pilot Monitoring Duties for Flight Deck Crewmembers* (Advisory Circular AC 120-71B), US Department of Transportation, 10 January 2017. [https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-71B.pdf](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-71B.pdf)
5. Hartmann, C., Patsch, E., Sabath, D., Bruder, C., Schulze-Kissing, D. and Verspohl, I.-W., "Columbus Ground Systems: What Current Operator Interfaces Can Teach Us About Efficiency, Effectivity and Worker Satisfaction for Future Astronautical Exploration Missions", *18th International Conference on Space Operations (SpaceOps 2025)*, Montreal, 2025. [https://elib.dlr.de/220842/1/SpaceOps2025-Paper-Investigating%20UX-UI%20design%20for%20Columbus%20Operations_FIN1.pdf](https://elib.dlr.de/220842/1/SpaceOps2025-Paper-Investigating%20UX-UI%20design%20for%20Columbus%20Operations_FIN1.pdf)
6. DLR, "GSOC publishes open-source software platform openvocs for communication in mission control" (news release), German Aerospace Center, 3 July 2025. [https://www.dlr.de/en/rb/latest/news/2025/gsoc-publishes-open-source-software-platform-openvocs-for-communication-in-mission-control](https://www.dlr.de/en/rb/latest/news/2025/gsoc-publishes-open-source-software-platform-openvocs-for-communication-in-mission-control)

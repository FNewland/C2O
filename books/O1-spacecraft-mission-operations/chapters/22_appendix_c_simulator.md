# Appendix C — Flying the Cards on the Open Simulator and MCS

Every card in this book can be flown on the open EOSAT-1 simulator and its mission control system (MCS). This appendix is the only place in the book that describes their user interface: how to start them, take a position, find your way round the console, join the voice loops, and take a card from the first precondition to the sign-off. The chapters describe operations in general; here the names of pages, buttons and keys are those of the open software. The software changes faster than a printed book, so this appendix keeps to the things that are stable: the layout, the workflow and the meaning of each control. Where a label on your screen differs from the one printed here, the screen is right, and the help panel of the console (the **?** key) lists the shortcuts of the version you are running.

## C.1 What the software is

The suite has five parts that matter to an operator:

- the **spacecraft simulator**, which models EOSAT-1 (orbit, power, thermal, attitude, propulsion, payload, data handling, radio) and answers telecommands with telemetry in Packet Utilisation Standard (PUS) packets, exactly as the real spacecraft would;
- the **mission control system**, a web console with the seven positions of Chapter 4: telemetry displays, limit checking and alarms, commanding, the procedure runner, the FDIR page, trends and the console log;
- the **mission planner**, a separate web page for pass plans, imaging opportunities, budgets and conflict checks (Chapter 8);
- the **delayed-telemetry archive** and the **reports** pages, for stored telemetry downlinked after a pass and for shift and trend reports (Chapter 11);
- an **instructor console**, used by whoever runs the simulation to set the scenario and inject failures. Operators do not use it, and nothing in a card depends on it.

The simulator and the MCS talk to each other over a network socket in PUS packets, so the MCS has to decode real telemetry; nothing on the console is read directly from the simulator. The software is released under the GNU General Public License, version 3, in the `sim/` folder of the public C2O repository, <https://github.com/FNewland/C2O/tree/main/sim>. The spacecraft itself (its telemetry list, command catalogue, limits, monitoring and event-action rules, FDIR model and procedures) is a set of configuration files in `sim/configs/eosat1/`, which is also the source of every EOSAT-1 number in this book and of the online reference of Appendix B.

## C.2 Starting the suite

On a computer with Python 3.11 or later and the packages installed as the repository's README describes, one script starts everything:

- `./start.sh` starts the simulator, the MCS, the planner and the tool pages on the local machine;
- `./start.sh --public` makes them reachable from other machines on the network, so that a team can sit at separate computers;
- `./start.sh --rf` adds the radio-frequency chain (CCSDS framing, bit errors and modulation) between the simulator and the ground, for the link exercises of Chapter 10.

The script starts each service in order and stops with a named error if one fails, so a console that opens is a console that is connected. A hosted installation works the same way; its address replaces `localhost` below.

Open a web browser on the welcome page, which links to every tool. Table C.1 gives the default addresses.

**Table C.1** — The operator's tools and their default addresses on the local machine.

| Tool | Default address | Used for |
|---|---|---|
| Welcome page | `http://localhost:8090` | Links to all the tools |
| Mission control system | `http://localhost:9090` | Every console position |
| Delayed-telemetry archive | `http://localhost:9090/dumps` | Stored telemetry downlinked after the pass |
| Reports | `http://localhost:9090/reports` | Shift, pass and trend reports |
| Mission planner | `http://localhost:9091` | Pass and activity planning |
| Documentation viewer | `http://localhost:8095` | The simulator's manuals and procedures |

By default the simulator starts the spacecraft as it is just after separation, with the on-board computer in its bootloader and only the beacon telemetry on. A fresh session is therefore the start of the launch and early orbit phase (LEOP), and the first card is LEOP-001, first acquisition of signal and computer boot. Other starting points (a commissioned spacecraft in routine operations, or a spacecraft with a failure already present) are scenarios chosen on the instructor console.

## C.3 Taking a position

The **Position** selector at the top of the MCS sets the console you work from. It decides three things: which pages appear on the navigation rail, which commands you may send, and which subsystems' alarms you see by default. Table C.2 maps the seven positions to the card call-signs of Chapter 4 and to the pages each one sees.

**Table C.2** — The seven MCS positions, their card call-signs and the pages on their navigation rail.

| MCS position | Card call-sign | Pages on the rail |
|---|---|---|
| Flight Director | FD | All pages |
| Power & Thermal | EPS/TCS | OVR, EPS, TCS, CMD, PRC, TRD, MAN |
| Flight Dynamics (FDYN) | FDYN | OVR, AOC, PRP, CMD, PRC, TRD, MAN |
| TT&C | TT&C | OVR, TTC, CMD, PRC, TRD, MAN |
| Payload Operations | PAY | OVR, PLD, CMD, PRC, TRD, MAN |
| FDIR / Systems | SYS | OVR, OBD, CMD, FDR, PUS, PRC, TRD, MAN |
| Propulsion | PROP | OVR, PRP, TCS, CMD, PRC, TRD, MAN |

*[Source: sim/configs/eosat1/mcs/positions.yaml]*

Seeing a page is not the same as commanding from it. Each position may send only its own PUS services and on-board functions (Chapter 4, Table 4.2): Flight Dynamics sees the propulsion page, for example, but cannot command a burn. A command outside your scope is refused before it is built, with a message naming the position that owns it.

Where the installation assigns seats, the **Desk** control beside the selector shows who holds each console. You *claim* a vacant desk, *request* a held one (its holder has a minute to hand it over or keep it), and *release* it when you leave. One person may hold several desks, as in the small teams of Chapter 4; the selector then switches the active desk, and every command, procedure step and log entry is recorded against the desk it was sent from and the person who sent it. Where seats are not assigned, the selector simply switches position and the log marks each entry as unverified.

## C.4 The console at a glance

The MCS has the same layout at every position.

- **Top bar.** The clocks (UTC, mission elapsed time and spacecraft time; a TRAINING tag marks that the ground clock is simulator time), the position selector, the alarm button with the count of unacknowledged alarms, the links to delayed telemetry and to the logbook, the **Voice** button, the theme and language switches, the help button (**?**) and a link indicator.
- **Situation strip.** Under the top bar, four boxes answer the questions an operator asks first: *Can I see it?* (telemetry arriving and how fresh), *Can I talk?* (time to acquisition or loss of signal and the station; the active and commanded downlink rate), *Is it well?* (alarms) and *What's next?* (the next scheduled event). Read it before anything else.
- **Navigation rail.** On the left, one button per page (Table C.3). A small mark on a subsystem button shows a warning or alarm on that subsystem.
- **Work area.** The page chosen on the rail.
- **Right dock.** The alarm journal, the logbook and the voice loops open here, beside the work area, and stay open while you change page.
- **Bottom drawer.** Tabs for the event stream, the raw telemetry packets, the command history, the console log (with **Note** and **Mark**), the handover notes and the GO/NO-GO poll.

**Table C.3** — Pages on the navigation rail.

| Rail | Page | What it shows or does |
|---|---|---|
| OVR | Overview | The whole spacecraft on one page: mode, power, attitude, thermal, link and the subsystems your position follows |
| EPS, TCS, AOC, TTC, PLD, PRP, OBD | Subsystem pages | A schematic and telemetry mosaic for one subsystem, with limit colours and staleness, and quick commands for that subsystem |
| CMD | Commanding | The command builder, quick commands, the stored-telemetry dump and housekeeping control |
| FDR | FDIR | The on-board monitors and event-action rules as last reported by the spacecraft, the FDIR state, and the alarm and anomaly journal |
| PRC | Procedures | The procedure loader and runner, the procedure card, manual override and a procedure builder |
| TRD | Trends | Archived values of any parameter against time, and playback of a subsystem's stored telemetry |
| PUS | PUS services | Service-by-service controls (housekeeping, events, memory, time, schedule, monitoring and event-action) |
| MAN | Manual | The spacecraft user manual, filtered to your position's subsystems |

Colour on the displays follows Chapter 6. A value is green inside its limits, yellow in the warning band and red in the alarm band; staleness is a separate mark, because a stale value is one the ground no longer knows, which is different from a bad one. Limit colour comes from two independent sources, the ground limits and the on-board monitors, which are deliberately different sets (Appendix B lists both). Colour is never the only cue: every state also has a shape and a word, and the **Greyscale** button in the help panel shows the console without colour.

## C.5 Voice loops

The **Voice** button opens the voice-loop panel in the right dock. Each loop is a key with three states: *off*, *monitor* (you hear it) and *talk* (you hear it and can speak). Table C.4 lists the loops; the key states each position may use are set in the configuration, and the panel opens with your own loop on talk and the flight director's loop on monitor.

**Table C.4** — EOSAT-1 voice loops in the MCS.

| Loop | Who talks on it | Who monitors it |
|---|---|---|
| FD loop | Every position | Every position |
| Ops coordination | Every position (side conversations that must not block the FD loop) | Off by default |
| EPS / TCS | Power & Thermal, Propulsion, FD | Everyone else |
| AOCS / FDYN | Flight Dynamics (FDYN), Propulsion, FD | Everyone else |
| TT&C | TT&C, FD | Everyone else |
| Payload | Payload Operations, FD | Everyone else |
| FDIR / Systems | FDIR / Systems, FD | Everyone else |
| Propulsion | Propulsion, Flight Dynamics (FDYN), FD | Everyone else |

*[Source: sim/configs/eosat1/voice/voice_loops.yaml]*

Talk is push-to-talk: hold the **Space** bar (while the panel has focus and you are not typing) or hold the talk button, and release to stop. A latch keeps the microphone open, for the rare cases in Chapter 5 where the FD goes hot-mike, and is shown by an amber outline. Closing the dock keeps you connected; **Leave** in the panel disconnects. The loops need a voice server, which a hosted installation provides; on a laptop installation without one, any conference call or a shared room does the same job, and the discipline of Chapter 5 is unchanged.

Two rules carry over from Chapter 5: a GO is valid only when spoken on the loop, never when typed, and the console log and handover notes carry numbers, notes and items to pass on rather than commanding intentions.

## C.6 Where each card field lives on the console

The MCS carries its own copy of each procedure, under the same ID as the book's card. The simulator's copy is the full manual text from which the card was cut, so it is longer and explains more, but it sends the same commands and checks the same limits, because both come from the same configuration. Table C.5 shows where each field of a book card (the front-matter guide "How to Read an Operations Card") is found or done on the console.

**Table C.5** — Card fields and where they live in the MCS.

| Card field | On the console |
|---|---|
| ID, title, family, revision | The procedure list on the PRC page (choose *Ops procedure* as the source); the loaded card's heading |
| Phase, lead, support, GO authority | The card's heading; the lead is the position that loads and runs it, and only that position or the FD may start, pause, step or abort it |
| Objective, trigger, entry state | The opening sections of the card on the PRC page. For contingency cards, the trigger is also the alarm that offers the card (§C.8) |
| GO preconditions | The card's prerequisites, which become check boxes on the PRC page; the values are read on the subsystem pages, the overview and the situation strip |
| Required telemetry and red lines | The subsystem pages (limit colours come from the same limits); TRD for the recent history |
| ABORT and HOLD box | The runner's **Abort** (press, then confirm) and **Pause**; the decision is called on the FD loop |
| Step: Who | The position that sends the step's command. Change position (or desk) before sending if the step belongs to another console |
| Step: telecommand TC[s,st] and mnemonic | The runner sends it with **Step**; or select the same command in the CMD page's catalogue list, fill the fields and **Send** |
| Step: expected verification and time-out | The command's verification stepper (acceptance, start, completion) on the CMD page and in the command history; the telemetry value on the subsystem page; the step's **Capture values** on the procedure card |
| IF NOT | The step's **Failed** result and a note; branch as the card says, or pause and call the FD |
| End state | The overview and subsystem pages; capture the values on the last step |
| Next card | Load it on the PRC page; the runner does not chain cards on its own |
| Sign-off | The run record in the logbook (Workbook tab) and an entry in the console log; the handover tab for anything the next shift must know |

## C.7 Flying a card from start to finish

The sequence below is the same for every card. It assumes the lead position holds the card and the FD holds the GO; on a small team one person may do both.

1. **Brief.** Open the card on the PRC page: choose *Ops procedure* as the source, pick the card by ID, and **Load** it. The card appears in full under the runner. Read the objective, the abort criteria and the steps aloud on the loop if the team has not flown it before (Chapter 7).
2. **Check the preconditions.** Tick each prerequisite on the procedure card as you confirm it on the displays. Check the situation strip: a card that commands needs a contact (*Can I talk?*) and enough of it left for the steps. A box you cannot tick is a NO-GO.
3. **Ask for the GO.** Call the FD on the loop. For a card that needs every position's agreement, the FD starts a poll in the GO/NO-GO tab of the bottom drawer; each position answers GO, NO-GO or STANDBY there and on the loop, and the poll is logged.
4. **Run the steps one at a time.** Leave *step-by-step* ticked, press **Start**, then **Step** for each step after calling it on the loop. Each command step sends its telecommand; each verification step waits for the telemetry condition, with the step's time-out. You can equally send each command yourself from the CMD page: select it in the catalogue list (only your position's commands are offered), fill the typed fields (the raw bytes are built for you and shown underneath), and press **Send** or **Enter**.
5. **Critical commands.** A command marked critical in the catalogue has an amber-striped send button: the first press arms it, and a second press within a few seconds sends it. Arm it only after the FD's GO on the loop. The same two-press rule protects the runner's **Abort**.
6. **Verify.** After each command, watch its verification stepper: accepted, started, completed, or failed with a reason. A refusal is shown with its reason (wrong position, argument out of range, command not allowed in the current software image, no contact) and is never corrected automatically. Then read the expected value on the subsystem page, and mark the step **Done** or **Failed** on the procedure card. **Capture values** writes the live values beside the expected ones into the record.
7. **Off-nominal.** If a check fails, mark the step **Failed**, add a note, and follow the card's IF NOT line. If the card says hold, press **Pause** and say so on the loop; the FD authorises **Resume**. **Skip** is allowed only when telemetry already shows the step's end state, and the skip is logged. **Manual override**, on the PRC page, sends a command outside the card during a run; it is the flight director's decision and is logged as a deviation. **Abort** ends the run.
8. **Close.** Confirm the end state, capture the final values, and use **Record decision** on the last step for anything decided during the run. Load the next card named on the card, or hand over: the handover tab holds the items for the next shift, and the logbook's Workbook tab holds the filled-in card, which is the run record a debrief or anomaly report uses.

For a useful record, press **Mark** in the console log at each key moment (acquisition of signal, the GO, an anomaly, loss of signal), so that the timeline can be rebuilt later against the telemetry archive, and write notes as statements of fact with values rather than impressions.

## C.8 Alarms and contingency cards

An alarm appears in the alarm journal in the right dock (the alarm button or the **A** key opens it). Each row shows the time, a priority, the subsystem, the parameter or event and the value. Two buttons sit on the row:

- **ACK** acknowledges it: you have seen it. The alarm stops flashing, but the parameter is still out of limits until telemetry shows otherwise. **K** acknowledges the first unacknowledged alarm in the list.
- The **card button**, labelled with a card ID, opens the contingency card the MCS associates with that parameter or event (Appendix B, §B.9, lists the associations). It is a starting point for the anomaly method of Chapter 17 and does not replace the diagnosis.

The journal shows your position's subsystems by default; the filter widens it to all subsystems or narrows it by severity. The chain button on an alarm opens a causal-chain view that links the alarm to the on-board events and rule firings around it.

The FDR page shows what the spacecraft has reported about its own fault management: the FDIR state, each on-board monitor and event-action rule with its status as last reported, and a journal of events, monitor transitions, rule firings, command rejections and mode changes. Its buttons ask the spacecraft for a fresh report of its monitors and rules and enable or disable on-board monitoring as a whole. Changing a single monitor or rule is a configuration change, done only from a card with the FD's authority (Chapter 17).

## C.9 Practising

- **Fly the nominal cards first.** LEOP-001 to LEOP-007, then the commissioning cards in order, starting from a fresh session. The spacecraft's state at the end of each card is the precondition of the next, so the chain teaches the spacecraft as well as the procedures.
- **Fly alone, then as a team.** One person can hold all seven desks and fly any card, switching position as the Who column changes. This is the best way to learn a card; flying it with a team, on the loops, is how operations are learned.
- **Call every step on a loop even when alone.** Saying the step, the command and the expected value aloud, and reading the result back, is the habit that matters in a real room.
- **Use the trends page after every pass.** Plot the parameters the card watched over the pass and the orbit before it. Most of what Chapter 11 says about trending is learned by doing this.
- **Read the stored telemetry.** After loss of signal, the delayed-telemetry page shows what happened while the spacecraft was out of contact; compare it with what the cards predicted.
- **Keep the record honest.** A failed step marked Failed, with a note, teaches more in the debrief than a run that looks perfect.
- **Check the labels on screen.** Where a page, button or key differs from this appendix, follow the screen and the help panel.

## C.10 Keyboard shortcuts

**Table C.6** — Keyboard shortcuts of the MCS console and voice panel. Letter keys do nothing while the cursor is in a text field.

| Key | Action |
|---|---|
| **?** | Show or hide the help panel, which lists the shortcuts of the running version |
| **Esc** | Close the open dialog or drawer; otherwise return to the Overview page |
| **F6** | Move the focus to the next region: top bar, rail, work area, bottom drawer |
| **←** **→** on the rail | Previous or next page |
| **Enter** in a command field | Send the command (a critical command must be armed first) |
| **Enter** in the handover or console-log box | Add the note |
| **A** | Open the alarm journal |
| **K** | Acknowledge the first unacknowledged alarm |
| **Tab** in the alarm journal | Move through its controls |
| **Space** in the voice panel | Push to talk (hold) |

*[Source: the MCS help panel and voice panel of the open software at the book's configuration baseline]*

# Chapter 7 — Procedures and Procedure-Execution Tools

> **Recommended background.** ECSS-E-ST-70-32C (Test and operations procedure language); ECSS-E-ST-70C (Ground systems and operations), clauses 5.3, 5.4 and 5.8; ECSS-E-ST-70-01C (On-board control procedures). This chapter builds on the procedure types and the seven-part procedure structure of *Concurrent Spacecraft Design* Chapter 18 §18.4, on the life of a telecommand and its verification reports in Chapter 3, and on the mission control system and its command stack in Chapter 6. The card format introduced in §7.7 is the one used by every card in Parts III and IV; the card-reading key is in the front matter.

A spacecraft is flown from procedures. Every telecommand that leaves the ground during a pass was written down, checked and approved days or months earlier, and the controller's job at the console is to execute that written plan, verify each step against telemetry and stop the moment the spacecraft disagrees with it. This chapter explains what an operations procedure contains, how the ECSS procedure language structures it, how much of it a machine can execute, how a procedure runner behaves step by step, how a procedure is shown to be correct before it is ever flown, and how the procedure set is kept under configuration control for the life of the mission. It ends with the operations reference card, the format in which this book prints every EOSAT-1 procedure.

## Learning objectives

By the end of this chapter, you will be able to:

1. Identify the preconditions, main body, watchdog and confirmation parts of an operations procedure and explain what each contributes
2. Classify a procedure step by its level of automation and justify where a given procedure should sit on that scale
3. Trace the states of a procedure runner through a step, a verification, a branch and a hold, and state what the runner does on a timeout
4. Plan the validation of a new or modified procedure, choosing between desk check, simulator run, system validation test and rehearsal
5. Apply configuration control to a procedure change, including an urgent change made during a contingency
6. Read an EOSAT-1 operations reference card and map each of its blocks to the ECSS procedure structure

Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

---

## 7.1 What a procedure is for

An operations procedure is a written, approved sequence of actions that takes the spacecraft from one known state to another. It names the telecommands to send, the telemetry that proves each one worked, the decisions the team must make on the way, and what to do when the spacecraft does not respond as expected.

Procedures exist for three reasons. First, they move the thinking out of the pass. A LEO pass over a polar station lasts a few minutes, and every minute of it is needed for sending, verifying and deciding; there is no time to work out a command sequence from the user manual. Second, they let the thinking be checked. A sequence written on paper can be reviewed by the spacecraft engineers, run on a simulator and compared with the design before anyone trusts it with the real vehicle. Third, they make operations repeatable. A procedure flown by the morning shift today and the night shift next month gives the same result, and when it does not, the difference is a fact to investigate rather than a matter of style.

*[Source: ECSS-E-ST-70C §5.3.2 (operations procedures: authorisation, applicability, conditions before, during and after execution) and §5.4.2 (validation of mission operations data)]*
*[URL: https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/]*

### 7.1.1 Where procedures come from

The spacecraft manufacturer delivers a user manual with a set of procedures for operating each unit: power-on sequences, mode changes, calibrations, recovery from known faults. ECSS-E-ST-70C calls these the user-manual procedures and requires the operations team to expand them into flight operations procedures by adding the ground-segment side: which station, which console, which display, which verification, which authority. A procedure in the user manual says how to switch the payload on; the flight operations procedure says who switches it on, in which pass, after which GO, and what the payload operator must see on the display before saying "complete".

Two further sources feed the set. The mission's own concept of operations defines the routine activities (imaging, downlink, momentum management, clock synchronisation) and therefore the nominal procedures. The failure analysis of the design (the FMECA of *Concurrent Spacecraft Design* Chapter 15) lists the failures the team must be ready for, and each credible failure with a ground response becomes a contingency or emergency procedure.

### 7.1.2 Families and counts for EOSAT-1

EOSAT-1 has 73 operations procedures, in six families (Table 7.1). They are the same procedures the open simulator and mission control system run, and every card in Parts III and IV is one of them.

**Table 7.1** — The EOSAT-1 procedure set by family (simulator procedure index at the book's baseline commit).

| Family | ID range | Count | Used in | Book chapter |
|---|---|---|---|---|
| Launch and early orbit (LEOP) | LEOP-001 … LEOP-007 | 7 | First passes after separation | 14 |
| Commissioning (COM) | COM-001 … COM-013 | 13 | Unit-by-unit check-out to the declaration of nominal operations | 15 |
| Nominal (NOM) | NOM-001 … NOM-014 | 14 | Routine operations, including manoeuvres and disposal | 16 (NOM-014: 19) |
| Contingency (CTG) | CTG-001 … CTG-030 | 30 (27 active; CTG-018, CTG-022 and CTG-026 retired) | Known anomalies with a planned response | 18 |
| Emergency (EMG) | EMG-001 … EMG-006 | 6 | Threats to the spacecraft that need an immediate response | 19 |
| End of life (EOL) | EOL-001 … EOL-003 | 3 | Passivation, final transmitter shut-down and close-out after the disposal burns | 19 |

The split between contingency and emergency is one of time. A contingency procedure assumes the spacecraft is safe for now and the team can diagnose before it acts; an emergency procedure assumes that waiting is itself a risk, so the Flight Director may act directly, without the usual poll. Chapter 17 develops the distinction.

### 7.1.3 What a procedure is not

A procedure is not a troubleshooting guide. It covers the cases its authors foresaw and stops at the edge of them. When the spacecraft does something the procedure does not describe, the correct response is to hold, make safe and escalate rather than to improvise the next step. Chapter 17 calls this "make safe before you diagnose".

A procedure is not a substitute for knowing the spacecraft either. A controller who can execute every step of the data downlink card (NOM-003) but cannot say why the link must be at the high-rate tier before the transfer starts will not recognise the moment when the card no longer fits the situation.

---

## 7.2 The anatomy of a procedure

ECSS-E-ST-70-32C defines a language for test and operations procedures, called PLUTO, and with it a structure that every procedure, written in PLUTO or not, can be mapped to. The structure has four parts, of which only the main body is mandatory.

*[Source: ECSS-E-ST-70-32C, clause 5.1 and Annex A.1–A.2 (procedure structure, steps, execution logic)]*
*[URL: https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/]*

### 7.2.1 The four bodies

**Table 7.2** — The four parts of a procedure in ECSS-E-ST-70-32C, described in this book's words, with their equivalent on an EOSAT-1 card.

| Part | What it does | If it fails | On an EOSAT-1 card |
|---|---|---|---|
| **Preconditions** | States what must be true before the procedure may start: a time, a spacecraft state, a decision by a person | The procedure does not start | GO preconditions (check-box list) |
| **Main body** | Pursues the goal: a sequence of steps and activities, each with its own verification | Each step's outcome decides what happens next (§7.2.3) | Step table |
| **Watchdog** | Runs alongside the main body and watches for conditions that must interrupt it; it may suspend the main body while it acts, resume it, end it early or abort it | Hands control to a contingency response | ABORT / HOLD box ("applies at every step") |
| **Confirmation** | Decides whether the goal was reached once the main body has finished | The procedure ends "not confirmed" | End state and next card |

The watchdog part is the one most often missing from home-made procedures, and its absence does the most harm. A step-by-step list says what to do if each command works. The watchdog says what to stop for, whichever step you are on: the battery falling below its red line, a safe-mode entry, the end of the pass. On a printed card it becomes the ABORT box at the top of the brief side, so that the operator reads it before step 1 rather than after step 9.

The confirmation part is the second most often missing. "All steps executed" and "goal achieved" are different outcomes: a dump can complete every command and still leave the product on board because the link dropped half way. A confirmation test therefore reads the result of the procedure rather than the record of its steps.

### 7.2.2 Steps and activities

Inside the main body the standard distinguishes two kinds of element. An **activity** is something the system can do: send a telecommand, run another procedure, call a ground function. A **step** is a named group of statements with its own preconditions, main body, watchdog and confirmation, which lets the author build up a procedure from sub-goals: "configure the link", "open the transfer", "release the high-rate tier". Steps can contain steps, and a procedure can call another procedure.

The standard also distinguishes **initiate** from **initiate and confirm**. Initiating an activity starts it and moves on at once. Initiating and confirming starts it and waits until its confirmation is known before the procedure continues. Almost every step in an operations procedure is of the second kind: send, then wait for proof, then decide. Initiate-only is reserved for activities whose result will be checked later, such as a long calibration whose completion is confirmed several steps on.

### 7.2.3 What happens after a step

When a step ends, its confirmation status is one of three: confirmed, not confirmed, or aborted. The procedure then applies a continuation rule chosen by the author for each status. ECSS-E-ST-70-32C lists the possible actions; Table 7.3 gives them with the plain-language reading used on cards.

**Table 7.3** — Continuation actions after a step (ECSS-E-ST-70-32C Annex A.2.5), and how a card expresses them.

| Action | Meaning | Card wording |
|---|---|---|
| Continue | Go on to the next statement | (the next row) |
| Restart | Repeat the step from its preconditions, with a limit on retries or time | "IF NOT: repeat once" |
| Raise event | Signal a condition that a watchdog step handles | "IF NOT: go to the ABORT box" |
| Resume | (watchdog only) Return to the main body where it was suspended | "Resume at step n" |
| Terminate | (watchdog only) End the main body early and go to confirmation | "Go to the close" |
| Abort | End with status "aborted" | "ABORT: go to the named contingency card" |
| Ask user | Let a person choose, within limits | HOLD row: "FD poll: GO to continue" |

As a design rule, every restart needs a limit, or a procedure can loop for a whole pass on a command that will never succeed. The decision about what to do when a *called* procedure fails belongs to the caller, so EOSAT-1 contingency cards end with a "next card" box: the card that diagnosed the fault hands over to the recovery card through the Flight Director instead of deciding on recovery by itself.

### 7.2.4 One fault, one level

ECSS-E-ST-70-32C recommends that a contingency be handled at the level at which it occurs. A failed verification inside "open the transfer" should be dealt with inside that step if a local response exists (repeat the request; check the transfer table), and passed upward only if it does not. The same principle governs the on-board fault management of *Concurrent Spacecraft Design* Chapter 18 §18.3: each layer clears what it can and escalates the rest.

---

## 7.3 Procedure languages and levels of automation

A procedure can exist as text read by a person, as a script executed by a machine, or as something in between. Choosing where each procedure sits is a design decision with safety consequences.

### 7.3.1 The automation scale

Table 7.4 places procedure execution on a five-level scale. The levels are this book's own; real ground systems use different names, but every system the author knows can be mapped onto them.

**Table 7.4** — Levels of procedure automation.

| Level | Who decides | Who sends | Who verifies | Example |
|---|---|---|---|---|
| 0 Paper | Operator | Operator, from the command stack | Operator, from displays | A printed contingency card at the console |
| 1 Electronic procedure | Operator | Operator; the procedure pre-fills each command | Operator, with the expected values shown beside the live ones | The MCS shows the card and the live parameter side by side |
| 2 Supervised runner | Operator approves each step or each hold | Runner | Runner checks telemetry; operator confirms holds | A ground procedure runner pausing at each GO/NO-GO |
| 3 Automatic ground script | Script, within limits set by its author | Script | Script; operator monitors and can stop it | An unattended routine pass |
| 4 On-board | Flight software, within limits uplinked by the ground | Spacecraft | Spacecraft, or nobody until the next pass | Time-tagged commands (TC[11,4]); on-board control procedures (TC[18,3] start) |

Moving up the scale buys speed and consistency and costs judgement. A script never forgets a step and never mistypes an argument, but it also never notices that the battery temperature has been creeping upward for three orbits. Moving down the scale buys judgement and costs speed and, under fatigue, accuracy.

### 7.3.2 Choosing the level

Three questions decide where a procedure belongs.

1. **How often is it flown?** A procedure flown every pass, such as pass start-up or a routine housekeeping collection, repays automation quickly and is well characterised by the time it is automated.
2. **How many of its decisions depend on judgement?** If every branch can be written as a telemetry test, a runner can take it. If a branch reads "assess whether the trend is consistent with the eclipse season", it cannot.
3. **What does a wrong step cost?** A wrong step in a housekeeping request costs a few seconds of downlink. A wrong step in a propulsion sequence or a memory patch can cost the mission.

EOSAT-1 shows the result. Of its 73 procedures, four are linked to machine-executable definitions at the book's baseline: the imaging session (NOM-002), the data downlink (NOM-003), clock synchronisation (NOM-008) and the routine health check (NOM-009). The rest are flown as electronic procedures (level 1) or with the runner stopping at every decision (level 2). The simulator's own procedure schema documentation records the reason: most contingency procedures are deliberately not automated, because their commanding depends on judgements the text describes and a script cannot carry.

### 7.3.3 Languages and tools

Ground procedure languages fall into three groups.

- **Standardised languages.** PLUTO (ECSS-E-ST-70-32C) is the European standard. It is designed to be readable by engineers who are not programmers and to express the four-part structure of §7.2 directly. Agencies typically use it through a procedure preparation and execution tool rather than writing raw PLUTO text.
- **General-purpose scripting with a space library.** Several open and commercial ground systems run procedures as Python or Ruby scripts with library calls for "send this command" and "wait for this telemetry condition". OpenC3 COSMOS's script runner and SES's open-source SPELL environment are examples; Yamcs offers scripts, command stacks and planned activities in the same spirit.
- **Structured step lists.** Many small missions keep procedures as structured data (YAML, JSON, a database table) with a fixed vocabulary of step types. The EOSAT-1 ground segment uses this approach, with five step types: command, wait, telemetry check, GO/NO-GO, and note.

The choice of language matters less than the discipline around it. In any language, a procedure tool must provide the four-part structure, an explicit verification for every command, a refusal to run anything it cannot check, and a complete log.

*[Source: Yamcs Server Manual, "Activities" (command, stack and script activities; timeline scheduling); ECSS-E-ST-70-32C Annex A]*

### 7.3.4 On-board procedures and the limits of each form

Two on-board mechanisms extend procedures beyond the pass, and Chapter 8 uses both.

**Time-tagged commands** (PUS service 11) are single telecommands stored on board and released at an absolute on-board time. They cannot check telemetry. When a ground step list is converted into time-tagged commands, every telemetry check and every GO/NO-GO is dropped, and any settling time that was expressed as "wait until the parameter reads X" collapses to nothing unless the author also gave an explicit delay. The EOSAT-1 planner warns when it drops such a step. A procedure author writing a sequence for upload must therefore express its timing in explicit waits.

**On-board control procedures** (OBCPs, PUS service 18) are multi-step sequences stored on board and started by a telecommand. EOSAT-1's OBCPs are linear timed sequences: each step is a delay and a complete telecommand, executed through the same acceptance checks as a command from the ground, and the first step that is rejected stops the whole procedure (fail-stop). They have no branches and no telemetry tests. EOSAT-1 can hold 16 OBCPs of up to 32 steps each and boots with four loaded: pass preparation, safe-mode entry, payload check-out and orbit manoeuvre.

**Table 7.5** — Where each form of procedure runs and what it can do (EOSAT-1).

| Form | Runs on | Survives loss of signal | Checks telemetry | Branches |
|---|---|---|---|---|
| Ground procedure (runner or manual) | Ground | No | Yes | Yes |
| Time-tagged command (service 11) | Spacecraft | Yes | No | No |
| Event-action rule (service 19) | Spacecraft | Yes | Triggered by an on-board event | One action per rule |
| On-board control procedure (service 18) | Spacecraft | Yes | No (EOSAT-1 implementation) | No (EOSAT-1 implementation) |

ECSS-E-ST-70-01C allows richer OBCPs, with conditions and loops; EOSAT-1's simpler implementation is typical of a small spacecraft and is the safer one to start with, because every OBCP can be validated exhaustively on the ground.

*[Source: ECSS-E-ST-70-01C (Spacecraft on-board control procedures); ECSS-E-ST-70-41C, services 11, 18 and 19]*

---

## 7.4 The procedure runner: step, verify, branch, hold

A procedure runner is the ground software that executes a procedure step by step under the operator's supervision. It sits between the procedure text and the command stack of the mission control system (Chapter 6). This section describes how a runner behaves, using a generic state model that matches the EOSAT-1 runner and most others.

### 7.4.1 Runner states

<!-- FIG: State diagram of a procedure runner. States: LOADED, READY (preconditions met), EXECUTING STEP, AWAITING VERIFICATION, HOLD (operator decision), BRANCH, SUSPENDED (watchdog active), COMPLETED (confirmed / not confirmed), ABORTED. Transitions labelled: start, step sent, verification passed, verification timeout, IF NOT, GO, NO-GO, watchdog trigger, resume, abort. Data source: generic, consistent with sim/docs/PROCEDURE_SCHEMA.md step types and ECSS-E-ST-70-32C continuation actions. House figure style. -->

![Figure 7.1](figures/out/fig_b2_07_1_runner_states.png)

**Figure 7.1** — States of a procedure runner. A loaded procedure becomes ready when its preconditions hold; each step is sent and then awaits its verification; a passed verification continues, a failed one follows the step's IF NOT rule; a hold waits for a person; a watchdog trigger suspends the main body; the run ends confirmed, not confirmed or aborted.

The states are:

- **Loaded.** The procedure has been read and checked. A good runner refuses to load a procedure that refers to a telemetry parameter it does not know or to a telecommand that is not in the database. EOSAT-1's runner checks every telemetry name against the live parameter vocabulary at load time; an unknown name is rejected with a suggestion, rather than accepted and discovered as a 30-second timeout halfway through a pass.
- **Ready.** The preconditions have been evaluated and hold. Preconditions that need a person ("Flight Director on console") are confirmed by the operator.
- **Executing a step.** The runner releases the step's telecommand to the command stack, where it passes the same checks as a manually entered command (Chapter 6): authority of the position, arming of critical commands, and any interlocks.
- **Awaiting verification.** The runner watches for the expected result: the verification reports of service 1 (acceptance, start, completion) and the telemetry condition named in the step. Each wait has a timeout.
- **Hold.** The runner has reached a GO/NO-GO point or a failed verification whose rule is "ask". It waits for the operator, who in turn may need a poll by the Flight Director (Chapter 5).
- **Branch.** A telemetry test chooses between two paths. EOSAT-1's downlink card, for example, tests the link margin during the transfer and jumps to the termination step if it falls below its limit.
- **Suspended.** A watchdog condition has fired; the main body waits while the contingency response runs.
- **Completed or aborted.** The confirmation test has been evaluated, or an abort has ended the run.

### 7.4.2 Verification: what "complete" means

Chapter 3 described the verification reports a PUS-C spacecraft returns for each telecommand: successful acceptance, start of execution, progress, and completion, or the corresponding failure report with an error code. A runner must treat these as necessary but insufficient. A completion report says the on-board software executed the command and says nothing about whether the hardware did what the operator wanted. A power-on command can complete while the unit's current stays at zero.

Every step that sends a telecommand therefore carries a second verification in housekeeping telemetry, with a value, a tolerance and a timeout. After commanding the high-rate tier, the EOSAT-1 card for the data downlink asks for more proof than the completion report: the active TM rate must read 128 000 bit/s and the active and commanded tier indicators must agree, within 10 s. Only then is the step complete.

The timeout deserves thought. Too short, and the runner declares failure on a parameter that was about to arrive with the next housekeeping packet. Too long, and a failed step consumes the pass. A useful rule is "one housekeeping period plus the expected physical settling time plus a margin", and the period of the relevant housekeeping report is part of the procedure author's knowledge.

### 7.4.3 Holds and GO/NO-GO

Holds are where the procedure hands the decision back to people. They belong at three places: before any irreversible step (a deployment, a burn, a memory patch, a store deletion), at the boundary between configuring and acting (the downlink card holds after configuring the link and before opening the transfer), and wherever the next step depends on information the runner cannot read (a ground-station report, a judgement on a trend).

A hold names who decides and what the decision is for. "HOLD — FD polls TT&C and Payload: GO to open the transfer" is a hold; a bare "Pause" names neither and does not qualify.

### 7.4.4 The log

A runner writes every event it handles to a time-stamped log: procedure loaded, preconditions confirmed by whom, each command released and its verification outcome, each hold and the decision taken, each branch and the value that chose it, the end status. The time stamps carry both ground time and the spacecraft time of the telemetry that satisfied each check, so that the log can be aligned with the telemetry archive afterwards (Chapter 11).

The log is the evidence of what happened: when a procedure is later suspected of having caused an anomaly, it answers what was sent, when, and on whose decision.

### 7.4.5 The runner and the operator

The runner does not replace the operator's attention. Experience with automated procedure tools shows a consistent failure pattern: once a runner has executed a procedure correctly a dozen times, the operator stops reading the steps and starts watching the progress bar. A supervised runner should therefore make the operator do something at each hold that requires reading, such as stating the value that satisfied the check, rather than simply pressing "continue". The voice-loop call-outs of Chapter 5 serve the same purpose. Aviation reached the same conclusion long ago: the FAA's guidance on standard operating procedures treats the procedure and the monitoring duties of the pilot who is not flying as one subject, because a procedure that nobody is actively checking loses much of its protection.

---

## 7.5 Validating procedures

A procedure that has never been executed against a representative spacecraft is a hypothesis. Validation is the activity that turns it into something the team may fly.

*[Source: ECSS-E-ST-70C §5.3.2 (verification of the operations customer's inputs against representative space-segment models), §5.4.2 (validation of mission operations data, including procedures), §5.6.2 (operational validation)]*

### 7.5.1 What the standard asks for

ECSS-E-ST-70C requires the mission operations data, which includes the procedures and the monitoring and control database they use, to be validated as correct and compatible with the spacecraft. Three points in its requirements shape practice:

- Validation uses test tools representative of the spacecraft, chiefly the operational simulator.
- Validation also includes tests against a flight-representative spacecraft before launch. These exercise the operations procedures and telecommands in nominal and non-nominal modes and across redundancy. The standard notes that these tests are usually called system validation tests (SVTs).
- The results, and the validation status of each data item, are recorded.

A fourth requirement concerns contingencies: if a situation arises in flight that the existing procedures do not cover, the new procedure written for it is produced, validated and approved before it is executed. Urgency shortens that process but does not remove it (§7.6.4).

### 7.5.2 Levels of validation

Validation works as a ladder, in which each rung catches errors the one below cannot.

**Table 7.6** — Levels of procedure validation and what each one catches.

| Level | What is done | Catches | Misses |
|---|---|---|---|
| Desk check | An engineer who did not write it reads the procedure against the user manual and the database | Wrong command names or arguments, missing verifications, wrong limits, missing abort criteria | Timing; interactions between steps; anything the documents themselves get wrong |
| Database and syntax check | The procedure tool loads the procedure and checks every command, argument and parameter against the database | Typing errors, renamed parameters, commands removed from the database | Anything semantically wrong but syntactically valid |
| Simulator run | The procedure is executed against the operational simulator, nominally and with failures injected | Timing, settling times, sequencing errors, interlocks, branches that never trigger | Errors shared by the simulator and the procedure; hardware behaviour the simulator does not model |
| System validation test | The procedure is executed against the flight spacecraft (or its engineering model) on the ground, through the real ground segment | Hardware behaviour, real timing, real telemetry formats, end-to-end data flow | Conditions that cannot be produced on the ground (orbit, thermal, eclipse) |
| Rehearsal | The team flies the procedure in a realistic scenario, at real pace, with voice loops and holds | Human factors: unclear wording, overloaded positions, holds without a clear owner | Rare combinations not scripted into the rehearsal |

The simulator run deserves the most attention in a small mission, because it is the rung the team can repeat at will. Its weakness is the shared-error trap: if the simulator was built from the same misunderstanding as the procedure, both will agree and both will be wrong. A simulator that is out of date with the flight software is worse than none, because it validates procedures against a spacecraft that no longer exists. The SOHO case in §7.6.5 shows this failure.

### 7.5.3 What "validated" must mean for EOSAT-1

The EOSAT-1 procedure set is validated in two ways that a reader can reproduce. First, a set of automated checks runs against every procedure each time the simulator configuration changes: every telecommand a card names must exist and be routed by the flight software model; every parameter must exist in the telemetry database; the list of PUS services each card uses must equal the list the checker extracts from its steps; and a card that commands nothing must be declared advisory, with a reason. Second, the cards are flown on the simulator end to end, in flight order, and every finding from a run becomes a change to a card, to the configuration or to the training (Chapter 13 §13.4.5).

The first kind of check is cheap and catches drift. Two kinds of drift are common in any procedure set that has grown over years: an index entry that lists services its procedure no longer uses, and a procedure that describes its commanding only in prose, so that a runner can extract nothing from it. Neither is visible in a desk check, because both documents read well.

### 7.5.4 The validation record

Each procedure carries a validation status, and the status is part of its configuration (§7.6). A minimum record is:

- the revision validated;
- the method (desk, simulator, SVT, rehearsal) and the date;
- the simulator or spacecraft configuration it was validated against (software version, database version);
- the scenarios run, nominal and failed;
- open findings and their disposition;
- the name of the person who signed it off.

The validation is tied to the configuration it was run against. When the flight software or the database changes, every procedure that uses the changed item loses its validated status until it is re-run. A procedure database that can answer "which procedures touch this parameter?" makes that re-validation possible.

---

## 7.6 Configuration control and revision

The procedure set is a controlled configuration item, like flight software. Controlling it lets a controller trust that the card on the console is the card that was validated.

### 7.6.1 Identity and revision

Each procedure has a permanent identifier and a revision. The identifier never changes and is never reused: when EOSAT-1's boot-loader recovery procedure was replaced by a better one, the old identifier CTG-018 was kept, marked retired and reduced to a pointer to its successor, CTG-021. Every reference in other cards, the slides and the videos still resolves, and nobody can confuse the two.

The revision changes with every approved edit. EOSAT-1's cards show the revision number and date in the header band; the card for no telemetry at pass start (CTG-019), for example, is at revision 1.1, dated 7 November 2026, with a one-line note of what changed.

### 7.6.2 The change process

<!-- FIG: Procedure lifecycle as a loop: need identified (design, anomaly, lesson learned, software change) → draft → desk check → database check → simulator validation → approval board → release to the operational set (revision n+1) → flown → findings feed back to need. Side branch for an urgent in-flight change: draft → simulator check → Flight Director and spacecraft engineer approval → flown once → formal review afterwards. Data source: generic, from ECSS-E-ST-70C §5.4.2 and §5.8.2.3(j); house style. -->

![Figure 7.2](figures/out/fig_b2_07_2_procedure_lifecycle.png)

**Figure 7.2** — The procedure lifecycle. A need for a new or changed procedure passes through drafting, checking, validation and approval before release; flying the procedure produces findings that start the loop again. An urgent in-flight change takes a shortened path but is still validated and approved before execution and is formally reviewed afterwards.

A procedure change follows the loop of Figure 7.2. The steps that matter most are also the easiest to skip:

1. **A change request with a reason.** The reason is often an anomaly report or a lesson learned (Chapter 11), and the link between them is kept.
2. **Impact analysis.** Which other procedures call this one, use the same parameters or assume its end state? The end state of one card is the precondition of the next, so a change to an end state can invalidate a card that was not touched.
3. **Re-validation at the right level.** A changed limit may need only a desk check; a changed sequence needs a simulator run.
4. **Approval by the right authority.** The flight operations director or the procedure board for routine changes; the spacecraft engineer's agreement for anything that changes what the spacecraft is asked to do.
5. **Release and withdrawal.** The new revision goes into the operational set and the old one comes out of it, from every console, every printed binder and every training copy.

### 7.6.3 Redlines

A redline is a change made by hand to a procedure during execution: a crossed-out value, an added step, a skipped step. Every operations organisation has a rule for them, and the rule always has the same parts: a redline is approved, in real time, by the Flight Director and recorded on the card or in the runner log; it applies to that execution only; and it is fed back through the change process afterwards, either to become part of the next revision or to be rejected. A redline that is not fed back becomes folklore: the night shift "knows" that step 4 is wrong, and the day shift does not.

### 7.6.4 Urgent changes

During a contingency, the team may need a procedure that does not exist. ECSS-E-ST-70C still requires it to be produced, validated and approved before it is executed. In practice the path is short: written by the responsible engineer, run once on the simulator if time allows, reviewed by a second engineer, approved by the Flight Director, flown with the runner in its most supervised mode, and reviewed formally afterwards. The pressure to skip validation is highest exactly when validation matters most, because an untested procedure written under stress is the likeliest procedure of all to contain an error.

### 7.6.5 Two cases from public reports

**SOHO, 1998.** On 24–25 June 1998, ESA and NASA lost contact with the Solar and Heliospheric Observatory during routine gyroscope calibration and momentum management. The joint investigation board found no spacecraft fault: the loss was a direct result of operational errors. Among its findings were modifications to predefined command sequences that had been checked only on a simulator not up to date with the on-board software, with no independent review. The changes were not adequately controlled by the configuration board or approved by the agencies, and the reviewer checked procedure names rather than the commands they generated. One modified sequence omitted the command that re-enabled an automatic gyroscope function that safe mode relied on. The board also found a compressed and over-ambitious timeline, and a decision to switch off a gyroscope without corroborating telemetry. SOHO was recovered months later; the report is required reading for anyone who maintains a procedure set.

*[Source: SOHO Mission Interruption Joint NASA/ESA Investigation Board, Final Report, 31 August 1998]*
*[URL: https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html]*

**Mars Global Surveyor, 2006.** NASA's review of the loss of Mars Global Surveyor, whose last contact was on 2 November 2006, attributed it to an error in an update to on-board memory made about five months earlier. A routine solar-array command months later triggered a sequence in which a battery was exposed to the Sun, overheated, and both batteries were eventually depleted. The board found that the team had followed its procedures, but that those procedures were not sufficient to catch the error, and it recommended more thorough review of every non-routine change to stored data before upload.

*[Source: NASA, "Report Reveals Likely Causes of Mars Spacecraft Loss" (news release), 13 April 2007]*
*[URL: https://nssdc.gsfc.nasa.gov/planetary/text/mgs_pr_20070413.txt]*

Both cases show, from different directions, that configuration control applies to everything the ground sends, including command sequences and memory loads, and that a check which reads names instead of content misses the errors it exists to find.

### 7.6.6 Languages and versions

EOSAT-1's procedures exist in English and French. The two versions are one configuration item: a change to one is a change to both, made in the same revision. The project's tooling enforces one specific safety rule. French prose may not tell the operator to jump to another step unless the English card declares the same branch, so that the two versions cannot send operators down different paths. For a bilingual operations team, keeping the two languages in step is part of configuration control.

---

## 7.7 The operations reference card

This book prints every EOSAT-1 procedure as an operations reference card. The format follows the structure of §7.2 and the principles of §7.4, and it is designed to be read under pressure, at the end of a night shift, and in a black-and-white photocopy. The card-reading key in the front matter shows a complete card with every block labelled. This section explains why each block is where it is.

### 7.7.1 Three formats

**Table 7.7** — The three card formats.

| Format | Used for | Layout |
|---|---|---|
| Spread (default) | Any card with a full step table: most LEOP and commissioning cards and the main nominal, contingency and emergency cards | Two facing pages that open flat. Left page, the **brief**: header, objective, trigger, GO preconditions, required telemetry, background, ABORT/HOLD box, console notes. Right page, the **do** side: step table, end state and next card, sign-off |
| One page | Short cards (up to about five steps, few telemetry rows, no background) | Brief and do on one page |
| Quick card | Outline contingency and emergency responses, handover and simple checks | Half a page: trigger, make safe, diagnose (or hand over), recover, end state, sign-off |

A card never splits across pages, except as a spread. An operator who has to turn a page in the middle of a step table will lose their place at the worst moment.

### 7.7.2 Read order is use order

The card is laid out in the order the team uses it.

- **Brief first.** Before the pass, the lead reads what the card is for, when it applies, who is involved, what must be true, which values to watch, and when to stop. All of that is on the left page.
- **Do second.** During the pass, the right page carries the steps, one row per step: who acts, the action or telecommand, the expected verification with its IF NOT response, and a check box.
- **Close last.** The end state, the next card, and the sign-off. A contingency card that has put the spacecraft back in the state it was in before the problem names no fixed successor: its next card reads RETURN → interrupted card, and the team resumes the card it left, at the step it noted when it entered the contingency (the "resume" continuation of Table 7.3).

### 7.7.3 Blocks and their ECSS equivalents

**Table 7.8** — Card blocks mapped to the ECSS-E-ST-70-32C procedure structure and the source procedure file.

| Card block | ECSS-E-ST-70-32C part | Source in the EOSAT-1 procedure file |
|---|---|---|
| Header band (ID, family, revision, title, lead, support, GO authority, phase, duration) | Procedure identification (outside the four bodies) | Header fields and the procedure index |
| Objective | Statement of the goal tested by the confirmation | Objective or Purpose |
| Trigger (contingency and emergency only) | The event that calls the procedure | Trigger conditions in the objective |
| GO preconditions | Preconditions body | Prerequisites check list |
| Required telemetry (name, GO limit, red line) | Values read by the preconditions, steps and watchdog | Required telemetry table (names only) |
| ABORT / HOLD box | Watchdog body | Off-nominal handling and abort criteria |
| Step table | Main body: steps, each initiate-and-confirm | Procedure steps (telecommand, verify, GO/NO-GO) |
| IF NOT line | Continuation rule for "not confirmed" | Off-nominal text of the step |
| Hold row | Ask-user continuation; a GO/NO-GO poll | GO/NO-GO lines |
| Branch row | A step whose outcome selects the next step | Branch lines |
| End state and next card | Confirmation body; the caller's continuation | Post-conditions and the next procedure |
| Sign-off | Record for the log | (added on the card) |

### 7.7.4 Conventions on every card

- **One step, one verification.** Every row that sends a telecommand has a verification visible in telemetry, with a timeout, and an IF NOT response.
- **Names, never codes.** Telemetry is named by its EOSAT-1 parameter name and telecommands by their PUS service and subtype, TC[s,st], followed by the function in words; the EOSAT-1 command mnemonic may follow as an identifier. Hexadecimal parameter and function identifiers appear nowhere in the book.
- **The end state of one card is the precondition of the next.** The next-card box is mandatory. A contingency card names its recovery card.
- **Colour is never the only cue.** Each family has a text tag, a shape and a band style that survive greyscale printing. Contingency and emergency cards state their severity in words.
- **Abort applies at every step.** The ABORT box is read in the brief and is valid throughout the do side.

### 7.7.5 Two examples

The data downlink card, NOM-003, shows the nominal pattern: preconditions that include the result of the previous card (pass start-up complete with an all-GO declaration); a hold after the link has been raised to the high-rate tier and before the transfer opens; a branch on link margin during the transfer; a confirmation that compares the checksum of the received product with the value the spacecraft reported; and an end state with the link back at the routine tier, because routine operations belong there. Chapter 16 prints it in full.

The card for no telemetry at pass start, CTG-019, shows the contingency pattern: a trigger (no lock at the predicted acquisition time), a first step that confirms the ground station before anything is sent to the spacecraft, and a sequence that walks the radio chain from the ground towards the spacecraft. Chapter 10 discusses the reasoning and Chapter 18 prints the card.

Both cards also show the limits of the format. The reasoning behind each procedure is left to the chapters, and the card carries only what the console needs.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Purpose | Procedures move the thinking out of the pass, let it be checked, and make operations repeatable; they stop at the edge of what their authors foresaw |
| Structure | ECSS-E-ST-70-32C: preconditions, main body, watchdog, confirmation; steps are initiate-and-confirm, and each outcome has a continuation rule |
| Automation | Five levels from paper to on-board; automate what is frequent, decidable by telemetry and cheap to get wrong; four of EOSAT-1's 73 procedures are machine-linked |
| On-board forms | Time-tagged commands and EOSAT-1 OBCPs cannot check telemetry; timing must be explicit waits |
| Runner | Load-time checks, step, verify (verification reports *and* housekeeping), branch, hold, suspend, confirm; every wait has a timeout; every event is logged |
| Validation | ECSS-E-ST-70C requires validation against representative models and the flight spacecraft (SVTs); ladder from desk check to rehearsal; status tied to configuration |
| Configuration control | Permanent IDs, revisions, change requests with impact analysis, redlines fed back, urgent changes still validated; SOHO and MGS show the cost of weak control |
| Cards | Spread, one-page or quick card; brief before do before close; one step, one verification; parameter and command names rather than codes; next card mandatory |

---

## Problems

1. **Four bodies.** Take the EOSAT-1 momentum management card (NOM-007) as described in Chapter 16, or any procedure of your own. Write its preconditions, main body (as a list of step names), watchdog conditions and confirmation test as four separate lists. Identify one watchdog condition that is not attached to any single step and explain why it cannot be written as an IF NOT line.

2. **Continuation rules.** A step sends a payload power-on command. Write the continuation rule for each of the three outcomes (confirmed, not confirmed, aborted) using the actions of Table 7.3. State the retry limit you would set and justify it from the cost of a failed retry.

3. **Automation level.** Place each of the following on the scale of Table 7.4 and justify your choice using the three questions of §7.3.2: (a) routine housekeeping collection; (b) under-voltage load shed (CTG-001); (c) flight software patch upload (NOM-006); (d) end-of-life passivation (EOL-001); (e) clock synchronisation (NOM-008).

4. **Upload hazard.** A ground step list for an imaging session contains: set attitude mode; wait until the attitude mode reads fine pointing (timeout 180 s); set payload mode; capture. It is converted to time-tagged commands. Write out what the spacecraft actually executes and when, and rewrite the step list so that the uploaded version keeps its timing. What verification is now lost, and how will the team recover it at the next pass?

5. **Timeout sizing.** A verification checks a parameter carried in a housekeeping report generated every 30 s; the physical response takes up to 20 s. Propose a timeout and justify it. Then explain what goes wrong if the report period is later changed to 60 s by the housekeeping configuration card (NOM-005) and the procedure is not revised.

6. **Validation plan.** EOSAT-1's flight software is updated to change the units of one AOCS parameter from degrees to radians. Write the validation plan for the procedure set: how you find the affected procedures, which level of validation each needs (Table 7.6), and what the validation record must contain.

7. **Redline.** During a downlink pass the Payload operator discovers that a card's step 4 requests a status report whose reply now arrives on a different report. The Flight Director approves a redline. Write the redline as it should appear in the log, and list the three things that must happen after the pass.

8. **SOHO reading.** Read the SOHO investigation board's final report (reference 7). List three findings that concern procedures or their configuration control, and for each state which practice in §7.5 or §7.6 would have caught it.

9. **Card design.** Convert the following prose into the step rows of an operations reference card (who, action/telecommand, expected verification with IF NOT): "Switch on the redundant transponder, check that the carrier locks within 30 s, and if not, switch back to primary and call the Flight Director." Identify the hold point, if any.

---

## References

1. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 31 July 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.3.2, 5.4.2, 5.6.2 and 5.8.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. Yamcs, *Yamcs Server Manual*, "Activities", Space Applications Services (web documentation, accessed November 2026). [https://docs.yamcs.org/yamcs-server-manual/activities/](https://docs.yamcs.org/yamcs-server-manual/activities/)
6. Federal Aviation Administration, *Standard Operating Procedures and Pilot Monitoring Duties for Flight Deck Crewmembers* (Advisory Circular AC 120-71B), US Department of Transportation, 10 January 2017. Further reading on procedure design and monitoring duties. [https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-71B.pdf](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-71B.pdf)
7. SOHO Mission Interruption Joint NASA/ESA Investigation Board, *Final Report*, 31 August 1998. [https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html](https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html)
8. NASA, "Report Reveals Likely Causes of Mars Spacecraft Loss" (news release on the Mars Global Surveyor review), 13 April 2007, archived by the NASA Space Science Data Coordinated Archive. [https://nssdc.gsfc.nasa.gov/planetary/text/mgs_pr_20070413.txt](https://nssdc.gsfc.nasa.gov/planetary/text/mgs_pr_20070413.txt)
9. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 15 and 18.

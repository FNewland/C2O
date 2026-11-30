# Prose rewrite change log: ops_book/chapters/07_procedures.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### Learning objectives
- BEFORE: Vendor products and software named in this chapter are representative examples, not endorsements.
- AFTER: Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

### 7.1.3 What a procedure is not
- BEFORE: When the spacecraft does something the procedure does not describe, the correct response is to hold, make safe and escalate, not to improvise the next step.
- AFTER: When the spacecraft does something the procedure does not describe, the correct response is to hold, make safe and escalate rather than to improvise the next step.

### 7.2.1 The four bodies
- BEFORE: The watchdog part is the one most often missing from home-made procedures, and the one that matters most.
- AFTER: The watchdog part is the one most often missing from home-made procedures, and its absence does the most harm.

### 7.2.1 The four bodies
- BEFORE: On a printed card it becomes the ABORT box at the top of the brief side, so that the operator reads it before step 1, not after step 9.
- AFTER: On a printed card it becomes the ABORT box at the top of the brief side, so that the operator reads it before step 1 rather than after step 9.

### 7.2.1 The four bodies
- BEFORE: "All steps executed" is not the same as "goal achieved": a dump can complete every command and still leave the product on board because the link dropped half way. A confirmation test reads the result, not the history.
- AFTER: "All steps executed" and "goal achieved" are different outcomes: a dump can complete every command and still leave the product on board because the link dropped half way. A confirmation test therefore reads the result of the procedure rather than the record of its steps.

### 7.2.3 What happens after a step
- BEFORE: Two design rules follow. Every restart needs a limit, or a procedure can loop for a whole pass on a command that will never succeed. And the decision about what to do when a *called* procedure fails belongs to the caller, not to the procedure that failed. That is why EOSAT-1 contingency cards end with a "next card" box: the card that diagnosed the fault does not decide on recovery by itself; it hands over to the recovery card through the Flight Director.
- AFTER: As a design rule, every restart needs a limit, or a procedure can loop for a whole pass on a command that will never succeed. The decision about what to do when a *called* procedure fails belongs to the caller, so EOSAT-1 contingency cards end with a "next card" box: the card that diagnosed the fault hands over to the recovery card through the Flight Director instead of deciding on recovery by itself.

### 7.3.3 Languages and tools
- BEFORE: The choice matters less than the discipline around it. What a procedure tool must provide, in any language, is the four-part structure, an explicit verification for every command, a refusal to run anything it cannot check, and a complete log.
- AFTER: The choice of language matters less than the discipline around it. In any language, a procedure tool must provide the four-part structure, an explicit verification for every command, a refusal to run anything it cannot check, and a complete log.

### 7.3.4 On-board procedures and the limits of each form
- BEFORE: The lesson for the procedure author is that a sequence meant for upload must express its timing in explicit waits.
- AFTER: A procedure author writing a sequence for upload must therefore express its timing in explicit waits.

### 7.4.2 Verification: what "complete" means
- BEFORE: A runner must treat these as necessary but not sufficient. A completion report says the on-board software executed the command; it does not say the hardware did what the operator wanted.
- AFTER: A runner must treat these as necessary but insufficient. A completion report says the on-board software executed the command and says nothing about whether the hardware did what the operator wanted.

### 7.4.2 Verification: what "complete" means
- BEFORE: The EOSAT-1 card for the data downlink, after commanding the high-rate tier, does not accept the completion report as proof. It requires the active TM rate to read 128 000 bit/s and the active and commanded tier indicators to agree, within 10 s.
- AFTER: After commanding the high-rate tier, the EOSAT-1 card for the data downlink asks for more proof than the completion report: the active TM rate must read 128 000 bit/s and the active and commanded tier indicators must agree, within 10 s.

### 7.4.3 Holds and GO/NO-GO
- BEFORE: "HOLD — FD polls TT&C and Payload: GO to open the transfer" is a hold. "Pause" is not.
- AFTER: "HOLD — FD polls TT&C and Payload: GO to open the transfer" is a hold; a bare "Pause" names neither and does not qualify.

### 7.4.4 The log
- BEFORE: The log is the evidence. When a procedure is later suspected of having caused an anomaly, the log answers what was sent, when, and on whose decision.
- AFTER: The log is the evidence of what happened: when a procedure is later suspected of having caused an anomaly, it answers what was sent, when, and on whose decision.

### 7.4.5 The runner and the operator
- BEFORE: Aviation reached the same conclusion long ago: the FAA's guidance on standard operating procedures treats the procedure and the monitoring duties of the pilot who is not flying as one subject, because a procedure nobody is actively checking is only half a procedure.
- AFTER: Aviation reached the same conclusion long ago: the FAA's guidance on standard operating procedures treats the procedure and the monitoring duties of the pilot who is not flying as one subject, because a procedure that nobody is actively checking loses much of its protection.

### 7.5.1 What the standard asks for
- BEFORE: Urgency changes how fast that happens, not whether it happens (§7.6.4).
- AFTER: Urgency shortens that process but does not remove it (§7.6.4).

### 7.5.2 Levels of validation
- BEFORE: Validation is a ladder. Each rung catches errors the one below cannot.
- AFTER: Validation works as a ladder, in which each rung catches errors the one below cannot.

### 7.6 Configuration control and revision
- BEFORE: Its control is what lets a controller trust that the card on the console is the card that was validated.
- AFTER: Controlling it lets a controller trust that the card on the console is the card that was validated.

### 7.6.2 The change process
- BEFORE: The steps that are easy to skip are the ones that matter:
- AFTER: The steps that matter most are also the easiest to skip:

### 7.6.3 Redlines
- BEFORE: Every operations organisation has a rule for them, and the rule always has the same three parts. A redline is approved, in real time, by the Flight Director and recorded on the card or in the runner log. It applies to that execution only. And it is fed back through the change process afterwards, either to become part of the next revision or to be rejected.
- AFTER: Every operations organisation has a rule for them, and the rule always has the same parts: a redline is approved, in real time, by the Flight Director and recorded on the card or in the runner log; it applies to that execution only; and it is fed back through the change process afterwards, either to become part of the next revision or to be rejected.

### 7.6.5 Two cases from public reports
- BEFORE: Both cases make the same point from different directions: configuration control applies to everything the ground sends, including command sequences and memory loads, and a check that reads names instead of content is not a check.
- AFTER: Both cases show, from different directions, that configuration control applies to everything the ground sends, including command sequences and memory loads, and that a check which reads names instead of content misses the errors it exists to find.

### 7.6.6 Languages and versions
- BEFORE: For a bilingual operations team this is not a courtesy; it is configuration control.
- AFTER: For a bilingual operations team, keeping the two languages in step is part of configuration control.

### 7.7.5 Two examples
- BEFORE: Both cards also show what the format does not do. It does not carry the reasoning behind the procedure; that is the job of the chapters. A card is a tool for the console, not a textbook.
- AFTER: Both cards also show the limits of the format. The reasoning behind each procedure is left to the chapters, and the card carries only what the console needs.

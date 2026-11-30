# Prose rewrite change log: ops_book/chapters/13_preparing_the_team.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### 13.1 Three kinds of readiness
- BEFORE: In practice the three overlap — early simulations find procedure errors, and procedures are validated partly by flying them in simulations — but each needs its own record.
- AFTER: In practice the three overlap (early simulations find procedure errors, and procedures are validated partly by flying them in simulations), but each needs its own record.

### 13.2.3 Validation for EOSAT-1
- BEFORE: The answer is not to distrust the simulator but to record, for each card, what it was validated against, and to plan the first in-orbit execution of each card as the final step of its validation.
- AFTER: The simulator remains the right tool, provided that the team records, for each card, what it was validated against, and plans the first in-orbit execution of each card as the final step of its validation.

### 13.3.2 A position-based path
- BEFORE: Training is organised by position, because a controller is certified to sit at a console, not to "know the spacecraft".
- AFTER: Training is organised by position, because a controller is certified to sit at a particular console rather than to "know the spacecraft" in general.

### 13.3.3 What certification certifies
- BEFORE: | 1 | State the bus protection ladder in order — under-voltage flag and start of load shed at 28.4 V, EPS safe mode at 27.7 V, attitude control safe mode at 26.1 V — and what each step removes |
- AFTER: | 1 | State the bus protection ladder in order (under-voltage flag and start of load shed at 28.4 V, EPS safe mode at 27.7 V, attitude control safe mode at 26.1 V) and what each step removes |

### 13.3.3 What certification certifies
- BEFORE: It tests decisions as well as actions (lines 2 and 5), because most errors at a console are errors of judgement, not of keystrokes. And it includes the human interfaces — the loop call and the handover — because a controller who cannot pass information on is not ready, however much they know.
- AFTER: It tests decisions as well as actions (lines 2 and 5), because most errors at a console are errors of judgement rather than of keystrokes. It also includes the human interfaces (the loop call and the handover), because a controller who cannot pass information on is not ready, however much they know.

### 13.3.4 Currency and recertification
- BEFORE: Skills fade. A controller certified before LEOP who next sees the manoeuvre card eight months later, during a conjunction, is not current on it. Three rules keep a team current:
- AFTER: Skills fade: a controller certified before LEOP who next sees the manoeuvre card eight months later, during a conjunction, is no longer current on it. A team stays current by keeping to the following rules:

### 13.3.5 Small teams
- BEFORE: A university team of five cannot train two controllers per console for seven consoles. It can do three things instead.
- AFTER: A university team of five cannot train two controllers per console for seven consoles, but it can do the following instead.

### 13.3.5 Small teams
- BEFORE: - **Certify by duty, not by person.** Each person is certified for two or three positions, and the LEOP rota is built so that every console is covered by at least two certified people across the shifts (Chapter 12, Table 12.4, line 4).
- AFTER: - **Certify each person for several duties.** Each person is certified for two or three positions, and the LEOP rota is built so that every console is covered by at least two certified people across the shifts (Chapter 12, Table 12.4, line 4).

### 13.3.5 Small teams
- BEFORE: - **Make the Flight Director a trained role.** The Flight Director on a small team is often the most senior engineer, and the temptation is to treat the role as natural. It is not: polling, holding, listening without commanding, and keeping the clock in view are learned behaviours (Chapter 5 §5.7).
- AFTER: - **Make the Flight Director a trained role.** The Flight Director on a small team is often the most senior engineer, and the temptation is to assume the role comes naturally, but polling, holding, listening without commanding, and keeping the clock in view are learned behaviours (Chapter 5 §5.7).

### 13.3.5 Small teams
- BEFORE: It is not the operations log (Chapter 11 §11.5.4), and nobody else reads it; it is where a trainee notices what they do not yet understand.
- AFTER: The logbook is kept apart from the operations log (Chapter 11 §11.5.4) and nobody else reads it, so the trainee can use it to note what they do not yet understand.

### 13.4.1 Why agencies simulate
- BEFORE: A former NASA Flight Director, describing shuttle simulations, puts it that the question is not just failure response, but whether the plan is a good one.
- AFTER: A former NASA Flight Director, describing shuttle simulations, puts it that the question is whether the plan is a good one, as well as how the team responds to failure.

### 13.4.3 The simulation team
- BEFORE: The simulation team — at ESA, a small group of simulation officers; at NASA, a simulation supervisor and the simulation team — sits apart, sees the truth, and decides what goes wrong and when.
- AFTER: The simulation team (at ESA, a small group of simulation officers; at NASA, a simulation supervisor and the simulation team) sits apart, sees the truth, and decides what goes wrong and when.

### 13.4.3 The simulation team
- BEFORE: - **Failures are chosen to test the team, not to beat it.** For SMART-1, ESA described about ten simulations before launch, attended by the whole operations team, in which simple failures were handled with the contingency procedures and harder ones escalated to a joint decision of the Flight Operations Director and the Mission Director.
- AFTER: - **Failures test the team but leave it a way out.** For SMART-1, ESA described about ten simulations before launch, attended by the whole operations team, in which simple failures were handled with the contingency procedures and harder ones escalated to a joint decision of the Flight Operations Director and the Mission Director.

### 13.4.4 Designing a campaign
- BEFORE: Four principles shape it.
- AFTER: The campaign is shaped by the following principles.

### 13.4.5 From findings to changes
- BEFORE: The debrief reconstructs what happened from the record — the log, the command history, the alarm history, the loop recordings — before anyone discusses why.
- AFTER: The debrief reconstructs what happened from the record (the log, the command history, the alarm history, the loop recordings) before anyone discusses why.

### 13.4.6 The limits of simulation
- BEFORE: Three habits reduce the risk. The simulation team varies its injects and their timing, so that no scenario can be recognised from its first symptom. The simulator is checked against the spacecraft's integration test data wherever possible, and its known differences are written down and briefed. And the team is reminded, in the briefing before LEOP, that the real spacecraft will do at least one thing that no simulation did; the purpose of the campaign is not to have seen everything, but to be a team that can handle what it has not seen.
- AFTER: To reduce the risk, the simulation team varies its injects and their timing, so that no scenario can be recognised from its first symptom. The simulator is checked against the spacecraft's integration test data wherever possible, and its known differences are written down and briefed. The team is also reminded, in the briefing before LEOP, that the real spacecraft will do at least one thing that no simulation did. No campaign can show the team everything; its purpose is to make a team that can handle what it has not seen.

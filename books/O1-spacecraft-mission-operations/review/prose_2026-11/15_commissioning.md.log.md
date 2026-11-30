# Prose rewrite log: 15_commissioning.md (EN, agent P2c, 29 Nov 2026)

Changes in file order. Each entry gives the full original and rewritten sentence(s) for the French pass.

### Chapter 15 — Commissioning
- BEFORE: LEOP proves that the spacecraft survived. Commissioning proves that it works.
- AFTER: LEOP proves that the spacecraft survived, and commissioning proves that it works.
### Learning objectives
- BEFORE: 1. State the three outputs of commissioning — verified units, baselines and a flight configuration — and the evidence that closes the phase
- AFTER: 1. State the three outputs of commissioning (verified units, baselines and a flight configuration) and the evidence that closes the phase
### 15.2.2 The running order
- BEFORE: so that the whole imaging chain — capture, storage and downlink — is proven before effort is spent calibrating it.
- AFTER: so that the whole imaging chain (capture, storage and downlink) is proven before effort is spent calibrating it.
- BEFORE: A card that tests something disruptive — a load-shed latch, a safe-mode excursion — and restores the entry state before it ends leaves the next card a known starting point.
- AFTER: A card that tests something disruptive (a load-shed latch, a safe-mode excursion) and restores the entry state before it ends leaves the next card a known starting point.
### 15.3.2 Thermal control (COM-002)
- BEFORE: Each heater test begins by establishing the state of the heater line — on or off, and why — before anything is commanded.
- AFTER: Each heater test begins by establishing the state of the heater line (on or off, and why) before anything is commanded.
### 15.3.3 Reaction wheels (COM-004)
- BEFORE: The baselines it records — speed response, current at speed, temperature — are the values against which
- AFTER: The baselines it records (speed response, current at speed, temperature) are the values against which
### 15.3.4 Attitude sensor calibration (COM-003)
- BEFORE: Three features of the card are worth noting. The tracker is brought into the loop without a mode command:
- AFTER: The tracker is brought into the loop without a mode command:
- BEFORE: And the check after the calibration is not "the command completed" but "the corrected rates are now close to zero when the spacecraft is still", which is what the calibration was for.
- AFTER: The check after the calibration looks past "the command completed" to "the corrected rates are now close to zero when the spacecraft is still", which is what the calibration was for.
### 15.3.5 Mode transitions (COM-005)
- BEFORE: It commands each transition that the operations concept uses — nominal to fine pointing (through its readiness gate), fine pointing back to nominal, nominal to inertial and back, the commanded momentum dump with its automatic return — and observes each automatic one: the coarse Sun mode as a hold rather than a destination, and the eclipse handover.
- AFTER: It commands each transition that the operations concept uses: nominal to fine pointing (through its readiness gate), fine pointing back to nominal, nominal to inertial and back, and the commanded momentum dump with its automatic return. It observes each automatic one: the coarse Sun mode as a hold rather than a destination, and the eclipse handover.
- BEFORE: The card states the rule that governs all of EOSAT-1's attitude cards: command what is commanded, wait for and verify what is automatic, and never verify the mode you have just left.
- AFTER: The card states the rule that governs all of EOSAT-1's attitude cards: the ground commands the commanded transitions, waits for and verifies the automatic ones, and never verifies the mode it has just left.
### 15.3.6 Link verification (COM-006)
- BEFORE: The switch to the redundant transponder is deliberately disruptive — the link is briefly lost — and it is done now, in a calm pass,
- AFTER: The switch to the redundant transponder is deliberately disruptive, since the link is briefly lost, and it is done now, in a calm pass,
- BEFORE: is judged against what this card measured at the same station, rung and elevation, not against the prediction.
- AFTER: is judged against what this card measured at the same station, rung and elevation rather than against the prediction.
### 15.3.7 On-board computer (COM-007)
- BEFORE: The card ends with the nominal mode positively re-verified, not assumed.
- AFTER: The card ends by positively re-verifying the nominal mode.
### 15.3.8 Fault protection (COM-008)
- BEFORE: A commanded load-shed stage latches, removing loads in the fixed order — first the payload, then the cooler, then the S-band transmitter — and commanding stage zero clears the latch without re-powering anything.
- AFTER: A commanded load-shed stage latches, removing loads in the fixed order (first the payload, then the cooler, then the S-band transmitter), and commanding stage zero clears the latch without re-powering anything.
- BEFORE: The card notes them; they are armed by the declaration, not by this card.
- AFTER: The card notes them and leaves them disarmed; the declaration arms them.
### 15.4.1 Payload power-on (COM-009)
- BEFORE: The order — power and data first, cooling second — means that a payload fault found here is found with the minimum load on the bus.
- AFTER: Taking power and data first and cooling second means that a payload fault found here is found with the minimum load on the bus.
### 15.4.3 First light (COM-012)
- BEFORE: the payload in standby with the cooler off and the attitude control back in its nominal mode: first light does not leave a gate open.
- AFTER: the payload in standby with the cooler off and the attitude control back in its nominal mode, so first light leaves no gate open.
### 15.4.4 Payload calibration (COM-011)
- BEFORE: it changes several settings — shutter, lamp, integration time, mode — and its end state lists each one restored.
- AFTER: it changes several settings (shutter, lamp, integration time, mode), and its end state lists each one restored.
- BEFORE: and its results — the dark-signal map, the flat field, the radiometric coefficients — go into the ground processing chain
- AFTER: and its results (the dark-signal map, the flat field, the radiometric coefficients) go into the ground processing chain
### 15.5.1 The closure card (COM-013)
- BEFORE: It reads back the whole spacecraft — attitude, platform and payload — and compares each value
- AFTER: It reads back the whole spacecraft (attitude, platform and payload) and compares each value
### 15.5.2 The commissioning report
- BEFORE: and the review that closes the phase — the commissioning result review in ECSS-M-ST-10C, the flight qualification review in ECSS-E-ST-70C — is held on it.
- AFTER: and the review that closes the phase is held on it: the commissioning result review in ECSS-M-ST-10C, the flight qualification review in ECSS-E-ST-70C.
### 15.5.3 When commissioning finds a problem
- BEFORE: The attitude control flags the mode as degraded and still permits imaging in it. Three wheels is degraded, not broken.
- AFTER: The attitude control flags the mode as degraded and still permits imaging in it, so three wheels leave a working spacecraft.
- BEFORE: so that operations avoid the problem — for example, scheduling captures away from a tracker blinding window.
- AFTER: so that operations avoid the problem, for example by scheduling captures away from a tracker blinding window.
### 15.6 Contingencies during commissioning
- BEFORE: EOSAT-1 refuses a command with a failure report that names the reason — a gate not met, an interlock, a parameter out of range — and the telecommand-rejection card (CTG-030) starts by reading that reason.
- AFTER: EOSAT-1 refuses a command with a failure report that names the reason (a gate not met, an interlock, a parameter out of range), and the telecommand-rejection card (CTG-030) starts by reading that reason.
- BEFORE: and the right response is to find which precondition was missed, not to send the command again.
- AFTER: and the right response is to find which precondition was missed rather than to send the command again.


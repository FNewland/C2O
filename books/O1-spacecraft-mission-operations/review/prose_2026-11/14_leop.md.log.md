# Prose rewrite log: 14_leop.md (EN, agent P2c, 29 Nov 2026)

Changes in file order. Each entry gives the full original and rewritten sentence(s) for the French pass.

### 14.1.2 Why LEOP is the riskiest phase
- BEFORE: Three things make LEOP different from every later phase.
- AFTER: LEOP differs from every later phase in three respects.
- BEFORE: Until LEOP is complete, a problem cannot be parked; it must be solved. That is why LEOP is staffed round the clock with every console filled (Chapter 4 §4.5).
- AFTER: Until LEOP is complete, a problem cannot be parked and has to be solved as it arises, so LEOP is staffed round the clock with every console filled (Chapter 4 §4.5).
### 14.2.1 What the spacecraft does by itself
- BEFORE: requires that deployables — booms, antennas, solar panels — wait at least 30 minutes
- AFTER: requires that deployables (booms, antennas, solar panels) wait at least 30 minutes
- BEFORE: it accepts only a short list of commands — the connection test, the boot command and a few maintenance functions;
- AFTER: it accepts only a short list of commands: the connection test, the boot command and a few maintenance functions;
- BEFORE: But "a long time" is not "indefinitely" when the body-mounted cells of a tumbling spacecraft see the Sun only part of the time, and the LEOP plan treats the battery as the clock that runs from separation.
- AFTER: But the body-mounted cells of a tumbling spacecraft see the Sun only part of the time, so "a long time" still has an end, and the LEOP plan treats the battery as the clock that runs from separation.
### 14.2.2 Finding the spacecraft
- BEFORE: The prediction is good, but not perfect, and its error grows with time.
- AFTER: The prediction is good, but it has an error, and the error grows with time.
### 14.2.3 The silent pass
- BEFORE: It is switched on by an autonomous rule, not by a timer: whenever the spacecraft accepts a telecommand,
- AFTER: No timer switches it on. An autonomous rule does: whenever the spacecraft accepts a telecommand,
- BEFORE: The ground sends its first command — a connection test, which the boot loader accepts — blind, into the predicted window, and the downlink appears in reply.
- AFTER: The ground sends its first command, a connection test that the boot loader accepts, blind into the predicted window, and the downlink appears in reply.
- BEFORE: A pass that was *not* expected to be silent — the connection test is sent and nothing comes back — calls for the triage of Chapter 10: the ground first, then the spacecraft.
- AFTER: A pass that was *not* expected to be silent, where the connection test is sent and nothing comes back, calls for the triage of Chapter 10: the ground first, then the spacecraft.
### 14.3.1 Seven cards in dependency order
- BEFORE: The order follows from the dependencies of Chapter 12 §12.4.2, and it is not the numerical order.
- AFTER: The order follows from the dependencies of Chapter 12 §12.4.2 and differs from the numerical order.
### 14.3.2 First acquisition and boot (LEOP-001)
- BEFORE: At 1 kbit/s the link closes with a very large margin even at the edge of the poorest station's coverage, which is the point of the rung: first contact must not depend on a good pass.
- AFTER: At 1 kbit/s the link closes with a very large margin even at the edge of the poorest station's coverage, so first contact does not depend on a good pass.
- BEFORE: Two things the card deliberately does not do. It does not set the clock: the card notes that the clock reads the year 2000 and moves on, because setting it is LEOP-006's job and is written once. And it does not assume the downlink will stay up:
- AFTER: The card deliberately does not set the clock: it notes that the clock reads the year 2000 and moves on, because setting it is LEOP-006's job and is written once. Nor does it assume the downlink will stay up:
### 14.3.3 Initial health check (LEOP-002)
- BEFORE: Observing before acting is a rule, not a courtesy. The first housekeeping after separation is the only record of the spacecraft's state before the team changed anything.
- AFTER: The team observes before it acts because the first housekeeping after separation is the only record of the spacecraft's state before the team changed anything.
### 14.3.5 Sequential power-on (LEOP-007)
- BEFORE: Its objective names the rule: what LEOP needs, in dependency order, verifying each step before the next.
- AFTER: Its objective states the rule, which is to power what LEOP needs in dependency order and verify each step before the next.
- BEFORE: **The detumbling sensors and actuators** — magnetometer and magnetorquers — and the GPS receiver,
- AFTER: **The detumbling sensors and actuators** (magnetometer and magnetorquers) and the GPS receiver,
- BEFORE: verified on the magnetometer telemetry, not only on the reported mode.
- AFTER: verified on the magnetometer telemetry as well as on the reported mode.
### 14.3.6 Sun acquisition (LEOP-005)
- BEFORE: Third, the thing to verify is the transition, not the mode.
- AFTER: Third, the thing to verify is the transition rather than the mode.
- BEFORE: the first check is that the magnetometer and magnetorquers are actually enabled — the most likely cause is a step of the power-on card that did not take.
- AFTER: the first check is that the magnetometer and magnetorquers are actually enabled, since the most likely cause is a step of the power-on card that did not take.
### 14.3.7 Time synchronisation (LEOP-006)
- BEFORE: That is correct behaviour, not a fault, but it must end before anything depends on time:
- AFTER: The spacecraft is behaving correctly, but this must end before anything depends on time:
- BEFORE: Once the receiver has a three-dimensional fix — a cold start can take up to 15 minutes from power-on — the card enables
- AFTER: Once the receiver has a three-dimensional fix (a cold start can take up to 15 minutes from power-on), the card enables
- BEFORE: A card that encodes this order is worth more than an operator who remembers it.
- AFTER: Writing the order into the card is more reliable than counting on an operator to remember it.
### 14.3.8 Orbit determination and the end of LEOP (LEOP-003)
- BEFORE: GPS receiver on — exactly the entry state of the first commissioning card.
- AFTER: GPS receiver on, which is exactly the entry state of the first commissioning card.
### 14.6 The rhythm of a LEOP
- BEFORE: The handover (NOM-012) is placed between cards, not in the middle of the deployment or the boot,
- AFTER: The handover (NOM-012) is placed between cards, never in the middle of the deployment or the boot,

### Summary
- BEFORE: | Command or observe | LEOP-002 and LEOP-005 command nothing; automatic sequences are verified, not commanded |
- AFTER: | Command or observe | LEOP-002 and LEOP-005 command nothing; the ground waits for and verifies automatic sequences |


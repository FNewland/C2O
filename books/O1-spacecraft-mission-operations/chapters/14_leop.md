# Chapter 14 — Launch and Early Orbit Phase (LEOP)

> **Recommended background.** CubeSat Design Specification Rev. 14.1, requirements 2.4.4 and 2.4.5 (deployment and transmission timing); ECSS-E-ST-70C, clause 5.8.2 (critical operations and their reports). This chapter applies the phase table and the card chain of Chapter 12 to EOSAT-1's first days in orbit. It draws on orbit products and the initial orbit determination in Chapter 9, on station operations and the ground-versus-spacecraft triage in Chapter 10, on time and verification in Chapter 3, and on the voice-loop discipline of Chapter 5. *Concurrent Spacecraft Design* Chapter 17 §17.4 gives the design-side LEOP timeline of EOSat-3U; this chapter is the operator's version for EOSAT-1, and it prints the seven LEOP cards.

LEOP is flown once. It starts when the spacecraft leaves the launcher, tumbling, with its solar wings folded, its clock unset and its computer running only a boot loader, and it ends when the spacecraft holds the Sun, generates more power than it uses, keeps time, knows where it is, and talks to the ground at its routine rate. Between the two lies a sequence of first times: the first command, the first switch-on of each unit, the first irreversible deployment. Every step is planned, every step was rehearsed, and none has been done before with this spacecraft. This chapter explains why EOSAT-1's LEOP is flown in the order it is, what the team watches and when it stops, how it finds a spacecraft whose orbit is known only from the launcher's prediction, and why the first pass is expected to be silent. The seven cards carry the steps; the text explains the reasons.

## Learning objectives

By the end of this chapter, you will be able to:

1. State the objectives and exit state of EOSAT-1's LEOP and explain why the spacecraft has no survivable state until they are met
2. Explain why the first S-band pass is silent until the first telecommand is accepted, and plan the first contact accordingly
3. Justify the flight order of the seven LEOP cards from the dependencies between power, attitude, time and orbit
4. Distinguish the LEOP steps that the ground commands from those it only observes, and explain why an automatic sequence is verified rather than commanded
5. Apply the LEOP red lines and select the contingency card for the principal LEOP failures

---

## 14.1 What LEOP must achieve

### 14.1.1 The exit state

LEOP is over when five things are true and the team has polled them (Chapter 12, Table 12.2):

- **Contact.** A two-way S-band link on the routine rung of the rate ladder, with the application software running and the platform housekeeping reports enabled.
- **Power.** Both solar wings deployed and generating; the spacecraft power-positive in a Sun-pointing hold.
- **Attitude.** The separation tumble damped and the attitude control holding the Sun, automatically, on magnetorquers.
- **Time.** The on-board clock set from the ground and disciplined by the GPS receiver.
- **Orbit.** A GPS position and velocity consistent with the launcher's predicted orbit, distributed to flight dynamics and the stations.

The LEOP-003 card ends with a poll of these and, on an all-GO, declares mission phase 5, commissioning.

### 14.1.2 Why LEOP is the riskiest phase

LEOP differs from every later phase in three respects.

**There is no survivable state to fall back on.** In routine operations a fault sends the spacecraft to a safe mode in which it can wait, power-positive and Sun-pointing, for the ground to diagnose. At separation that state does not yet exist: the wings are stowed, the attitude is uncontrolled, the clock is unset. Until LEOP is complete, a problem cannot be parked and has to be solved as it arises, so LEOP is staffed round the clock with every console filled (Chapter 4 §4.5).

**Everything is a first.** Every unit switched on in LEOP is switched on in orbit for the first time. The team does not know what normal looks like for this spacecraft, so a value that differs from the prediction may be a fault or may simply be the truth. The initial health check exists to establish that baseline before anything is changed.

**The orbit is uncertain.** Until the spacecraft's own GPS receiver reports a position, the team knows its orbit only from the launcher's prediction, and the spacecraft may share that orbit with dozens of other objects released by the same launch.

---

## 14.2 From separation to first contact

### 14.2.1 What the spacecraft does by itself

Nothing is commanded from the ground until the first contact. The first part of LEOP is the spacecraft's own sequence, set by the launch provider's rules and the design.

The CubeSat Design Specification requires that deployables (booms, antennas, solar panels) wait at least 30 minutes after the deployment switches are activated, and that no signal be generated or transmitted earlier than 45 minutes after deployment from the dispenser; the spacecraft may be powered immediately. Launch providers impose their own versions of these rules, and the LEOP plan records which apply and checks the spacecraft's sequence against each. EOSAT-1's on-board sequence, as configured in the simulator, holds a 30-minute separation timer, during which everything stays off. When the timer expires, the unswitchable lines power the on-board computer and the S-band receiver, the computer starts its boot loader, and the mission-phase counter steps through initial power-on to boot-loader operations (Chapter 12, Table 12.1). The UHF beacon starts transmitting at that point, about 31 minutes after separation. This is a deviation from CubeSat Design Specification Rev. 14.1, which allows no RF transmission until 45 minutes after deployment: a real mission would have to meet the rule, with a longer transmitter inhibit, or obtain a waiver from its launch provider. The check is exactly the one the LEOP plan must make, and LEOP-001 states the deviation in its entry state.

*[Source: CubeSat Design Specification Rev. 14.1, req. 2.4.4 and 2.4.5; sim/configs/eosat1/simulation.yaml phases.separation_timer_s = 1800 s]*

At the end of the sequence the spacecraft is a one-way listener:

- the boot loader is running, and it accepts only a short list of commands: the connection test, the boot command and a few maintenance functions;
- the S-band receiver is on and the S-band transmitter is off;
- the separate UHF beacon radio, which shares none of the S-band chain, carries a small beacon housekeeping report at 1 kbit/s that a simple UHF station can hear;
- every switchable line is off: no heaters, no attitude control, no payload, no propulsion;
- the clock has never been set and counts from the mission epoch, so every timestamp reads the year 2000;
- the spacecraft is tumbling at the rates the separation gave it.

The battery is the only energy store until the wings are deployed. EOSAT-1's simulator starts LEOP with the battery at 90 % state of charge, a freshly charged pack, and the minimal configuration can be held for a long time on that charge. But the body-mounted cells of a tumbling spacecraft see the Sun only part of the time, so "a long time" still has an end, and the LEOP plan treats the battery as the clock that runs from separation.

*[Source: simulation.yaml eps.initial.soc_pct; procedure LEOP-001 entry state; subsystems/ttc.yaml beacon block]*

### 14.2.2 Finding the spacecraft

Before the first pass, flight dynamics turns the launch provider's predicted orbit into pass predictions for Iqaluit and Troll, the two stations used for LEOP. The prediction is good, but it has an error, and the error grows with time. The dominant error is along the track: a spacecraft released a little faster or slower than predicted has a slightly different period, and arrives at each station a little earlier or later on every orbit. The arithmetic of Chapter 16 §16.3.4 gives the size: an along-track velocity error of 1 m/s changes EOSAT-1's period by about 2.2 s, so after a day the spacecraft arrives about 34 s away from the prediction. For a high-gain station antenna following a programmed track, half a minute can be the difference between acquiring and missing the pass.

*[Source: scripts/D4_calc.py §D]*

Operators use four techniques to find a spacecraft with an uncertain orbit.

- **A wide acquisition window.** The station opens its receiver over a wide frequency range around the predicted Doppler shift, so that a timing error, which also shifts the Doppler curve, does not put the carrier outside the receiver's search range. LEOP-001 sets this up before the pass.
- **Wide-beam listening.** A UHF beacon can be heard by a small antenna with a wide beam that needs no precise pointing. When ESA's OPS-SAT CubeSat separated in December 2019, its first verified signal was received by a radio amateur in Finland about 24 minutes later, and amateurs around the world reported the beacon in the following hours.
- **Time offsets.** If a pass is missed, the station tries the next one with the programmed track shifted earlier and later, bracketing the likely error.
- **Doppler identification.** A rideshare launch releases many objects with similar orbits, and the first published element sets cannot say which is which. The Doppler curve recorded on a pass fixes the time of closest approach, and comparing it with the predictions for each candidate object identifies the right one.

*[Source: ESA, "OPS-SAT in orbit, a stepping stone to smarter space operations", 20 December 2019]*

For EOSAT-1 the uncertainty ends early, because the spacecraft carries a GPS receiver. Once LEOP-007 has powered it and LEOP-006 has enabled its navigation report, the spacecraft reports its own position and velocity, and LEOP-003 compares them with the prediction (§14.3.7). A spacecraft without GPS must rely on ground tracking or published element sets for days (Chapter 9 §9.2.3).

### 14.2.3 The silent pass

EOSAT-1's first scheduled S-band pass after separation is silent, and it is meant to be.

At the end of its on-board sequence the S-band transmitter is off. No timer switches it on. An autonomous rule does: whenever the spacecraft accepts a telecommand, the platform powers the transmitter for the next 300 seconds, and every further accepted command restarts the 300 seconds. The S-band downlink therefore exists only while the ground is commanding. At AOS on the first pass there is no carrier to acquire. The ground sends its first command, a connection test that the boot loader accepts, blind into the predicted window, and the downlink appears in reply.

*[Source: simulation.yaml ttc.auto_tx_hold_s = 300 s; procedure LEOP-001 steps 1–2]*

This design has a cost and a benefit. The cost is that the team cannot confirm the spacecraft is alive before it commands it, except by the UHF beacon. The benefit is that a spacecraft that cannot hear the ground does not waste power transmitting to nobody, and an S-band transmitter that the ground is not using switches itself off.

The operational consequence is a rule for the LEOP plan: **every pass that is expected to be silent is written down as silent, with the reason, before launch.** A pass before the separation timer expires is silent. An S-band pass before the first accepted command is silent until the command is sent. A team that has not written this down will spend its first pass diagnosing a fault that does not exist, and the mistake is easy to make at three in the morning with the project manager watching.

A pass that was *not* expected to be silent, where the connection test is sent and nothing comes back, calls for the triage of Chapter 10: the ground first, then the spacecraft. The LEOP-001 card retries the connection test once, then checks the pass geometry and the station's pointing, and if nothing is heard, the next attempt is on Troll's next scheduled pass. No card in the LEOP flow instructs the operator to force contact outside a predicted pass; contact is expected only where the prediction says the spacecraft is.

---

## 14.3 The running order

### 14.3.1 Seven cards in dependency order

Table 14.1 lists the LEOP cards in the order they are flown. The order follows from the dependencies of Chapter 12 §12.4.2 and differs from the numerical order.

**Table 14.1** — EOSAT-1 LEOP cards in flight order. Call-signs as printed on the cards: FD (Flight Director), SYS (FDIR / Systems), EPS/TCS (Power & Thermal), FDYN (Flight Dynamics, AOCS), TT&C.

| Order | Card | Objective | Lead (support) | Commands or observes | Leaves the spacecraft with |
|---|---|---|---|---|---|
| 1 | LEOP-001 | First acquisition and boot | TT&C (SYS) | Commands | Application running; routine rung; platform housekeeping on; clock unset |
| 2 | LEOP-002 | Initial health check | EPS/TCS (SYS) | Observes | No change; baseline recorded |
| 3 | LEOP-004 | Solar wing deployment and verification | EPS/TCS | Commands | Both wings deployed and generating |
| 4 | LEOP-007 | Sequential power-on of LEOP loads | EPS/TCS (FDYN, TT&C, SYS) | Commands | Attitude electronics on; sensors and actuators enabled; detumbling |
| 5 | LEOP-005 | Sun acquisition | FDYN | Observes | Automatic Sun hold; power-positive |
| 6 | LEOP-006 | Time synchronisation | FD | Commands | Clock set from the ground, then GPS-disciplined; navigation report on |
| 7 | LEOP-003 | Orbit determination and end of LEOP | FDYN (TT&C) | Commands the phase declaration | GPS orbit confirmed; phase 5 |

*[Source: procedures/procedure_index.yaml; card entry and exit states]*

Read down the last column and the logic of the order appears. The spacecraft is made to talk; its state is recorded before anything is touched; it is given power; it is given the means to control its attitude; it controls its attitude; it is given time; it is told where it is. Each card needs the one before it. The health check needs the application software, which the first card boots. Deployment comes before any load is switched on, so that every later load runs on array power rather than on the battery. The attitude control cannot detumble without its sensors and actuators powered. The ground clock set needs the application software, because the set-time command is not on the boot loader's list, and the GPS discipline needs the receiver that the power-on card switched on. The orbit card needs the GPS navigation report that the time card enabled.

The rest of this section takes the cards in order.

### 14.3.2 First acquisition and boot (LEOP-001)

The first card turns a one-way listener into a two-way spacecraft running its application software. It has three parts.

**Make contact.** The station is configured for the predicted pass, with its demodulator set to the safe rung of the S-band ladder, 1 kbit/s, the only rate the boot loader transmits. At 1 kbit/s the link closes with a very large margin even at the edge of the poorest station's coverage, so first contact does not depend on a good pass. The connection test is sent blind, the spacecraft's acceptance and the connection-test report come back, and the beacon report starts arriving on S-band.

**Boot the application.** The card confirms from the beacon report that the computer is in the boot loader and then sends the boot command. The boot loader checks the application image over a short window before handing over, and during that window it still refuses anything outside its own list. The card therefore waits for the completion report of the boot command, which arrives only when the check has passed, before it sends anything else. When the application runs, the mission phase advances to LEOP by itself.

**Bring up housekeeping and the routine rung.** The application starts with only two housekeeping reports enabled, power and beacon, so that the operator can judge whether the spacecraft is power-safe before anything else is switched on; the card enables the thermal, platform and radio reports. It then clears beacon mode, the latch that holds the S-band chain on the safe rung, and moves the downlink to the routine rung, 16 kbit/s. The reason is arithmetic: the full housekeeping stream needs about 1.6 kbit/s of channel, more than the safe rung carries, so housekeeping would fall further behind on every pass. At 16 kbit/s it uses under a tenth of the channel. The ground demodulator must be retuned at the same time, or it will not lock to the new rate.

*[Source: subsystems/ttc.yaml tm_rate_tiers and beacon_tier; simulation.yaml housekeeping.default_enabled_sids and the channel-occupancy comment (1588 bit/s); scripts/D4_calc.py §G]*

The card deliberately does not set the clock: it notes that the clock reads the year 2000 and moves on, because setting it is LEOP-006's job and is written once. Nor does it assume the downlink will stay up: the 300-second transmitter hold means that if the team stops commanding for five minutes, the downlink drops. Later LEOP cards re-establish it when they need it rather than assuming it.

{{card LEOP-001}}

### 14.3.3 Initial health check (LEOP-002)

The health check commands nothing. It requests the power, thermal, computer and radio housekeeping, compares every value with its prediction, and positively confirms that everything that should be dark is dark: attitude control, payload, cooler, propulsion.

The team observes before it acts because the first housekeeping after separation is the only record of the spacecraft's state before the team changed anything. If a value is wrong, the team needs to know whether it was wrong at separation or became wrong after a command, and only the baseline can say. The values are archived as the mission baseline, and the commissioning cards later replace them with better ones (Chapter 15).

The card's two abort rules show what LEOP worries about. If the state of charge is below 50 %, non-essential activity is deferred and the wing deployment and Sun acquisition are brought forward, because power is the first thing that runs out. If the battery is colder than 0 °C, the team goes straight to the heater step of the power-on card, because a cold battery must not be charged hard or discharged deep.

{{card LEOP-002}}

### 14.3.4 Solar wing deployment (LEOP-004)

The wings are deployed next, before anything else draws power. EOSAT-1 has body-mounted cells and two deployable wings on its ±Y faces; the wings carry most of the generating area once they are out.

Deployment is irreversible, and the card is built around confirming it from more than one piece of evidence: the deployment status for each wing, the current from each wing's strings, the total generation compared with the prediction for the current Sun angle, and the symmetry between the two wings. A wing that reports deployed but generates nothing, or generates far less than its twin, is investigated before anything else is switched on. The preferred time for the card is in sunlight, so that the generation check means something; the spacecraft is still tumbling, so the generation fluctuates with the tumble, and the card compares against the prediction rather than against a fixed number.

The card ends with an estimate of the power margin for the rest of LEOP. That estimate is the Flight Director's evidence that the power-on card may proceed.

{{card LEOP-004}}

### 14.3.5 Sequential power-on (LEOP-007)

This card powers the loads that the rest of LEOP needs, and no others. Its objective states the rule, which is to power what LEOP needs in dependency order and verify each step before the next.

- **Heaters, only if needed.** The battery and computer heater lines are energised only if their zones need heat, and the card records which were.
- **The attitude control electronics,** with its housekeeping report, so that the next steps can be verified.
- **The detumbling sensors and actuators** (magnetometer and magnetorquers) and the GPS receiver, enabled *before* the detumble mode is commanded. A mode commanded before its sensors are on is accepted and does nothing useful, which is worse than being refused because it looks like success.
- **The detumble mode,** verified on the magnetometer telemetry as well as on the reported mode.

Everything else stays dark and belongs to the commissioning card that uses it: the reaction wheels stay disabled until COM-004, the star trackers and gyros off until COM-003, the payload line until COM-009, the cooler until COM-010, the propulsion line until manoeuvre preparation. Switching loads on one at a time, each verified, means that a fault appearing at a step is attributable to that step. Switching on everything the spacecraft will ever need in one pass would make LEOP faster and every anomaly ambiguous.

The card's preconditions include a state of charge above 60 % and a bus voltage within its band; its abort is an immediate load shed if the bus voltage falls, switching off the most recently enabled line first. The six main steps fit a single eight-minute contact.

{{card LEOP-007}}

### 14.3.6 Sun acquisition (LEOP-005)

LEOP-005 is a card that commands nothing. It watches the attitude control do what it was designed to do: damp the tumble with a magnetic rate-damping law, hand over automatically to the coarse Sun-pointing mode when the body rate has stayed below 0.5 °/s for 30 seconds, and settle into a power-positive Sun hold.

The card is written as observation for three reasons. First, the sequence is automatic, and commanding into an automatic sequence fights it: a mode command sent during the handover may be accepted and leave the spacecraft in a state that neither the design nor the card expected. Second, it is slow: the design notes give about three-quarters of an orbit to damp a separation tumble of 14 °/s, and the card may span several passes, during which the spacecraft continues without the ground. Third, the thing to verify is the transition rather than the mode. The rule used throughout EOSAT-1's attitude cards is to command what is commanded, wait for and verify what is automatic, and never verify the mode you have just left.

*[Source: subsystems/aocs.yaml control.transitions (0.5 °/s held 30 s; Sun error 15° held 60 s) and magnetorquer design notes]*

With no star tracker powered, the attitude control cannot promote itself beyond the coarse Sun mode, because that promotion needs a valid tracker solution. The Sun hold is where LEOP legitimately parks, and it is the state commissioning starts from. The card's exit test is power: generation above 40 W, with the state of charge stable or rising. If the rates are not falling after 15 minutes, the first check is that the magnetometer and magnetorquers are actually enabled, since the most likely cause is a step of the power-on card that did not take.

{{card LEOP-005}}

### 14.3.7 Time synchronisation (LEOP-006)

Until this card runs, the on-board clock has not merely drifted: it has never been set. It counts from the mission epoch, 1 January 2000, and the time reference reads "none". Every housekeeping packet, event and stored record produced so far carries a timestamp in the year 2000. The spacecraft is behaving correctly, but this must end before anything depends on time: time-tagged commands, stored-telemetry retrieval by time, image geolocation, and the ordering of the archive.

The card sets the clock in two stages, and their order is its main point.

**Ground first.** The operator reads the on-board clock, computes the difference from ground UTC, and sends a set-time command. The one-way light time is included as a habit, although for EOSAT-1 it is small: a few milliseconds even at the edge of a pass, two orders of magnitude below the card's 1 s accuracy threshold. The set brings the clock within a second of UTC, and the time reference reads "ground".

**GPS second.** Once the receiver has a three-dimensional fix (a cold start can take up to 15 minutes from power-on), the card enables the GPS navigation report and sends the GPS time synchronisation, after which the reference reads "GPS" and the clock is disciplined continuously.

*[Source: procedure LEOP-006 steps 2–6a; scripts/D4_calc.py §C (slant range at the 5° mask 2111 km, light time 7 ms)]*

The order matters because of a protection in the attitude control: a time jump larger than 5 seconds through the GPS path forces the attitude control back to its safe boot mode. Run first on a never-set clock, the GPS synchronisation would jump the clock by more than twenty-six years and re-initialise the attitude control in the middle of LEOP, undoing LEOP-005. Run after the ground set, the GPS jump is milliseconds. Writing the order into the card is more reliable than counting on an operator to remember it.

One more precondition guards the clock: no time-tagged commands may be loaded before it is set. A command tagged for execution at a real date and uplinked while the clock reads the year 2000 will not execute when intended.

{{card LEOP-006}}

### 14.3.8 Orbit determination and the end of LEOP (LEOP-003)

The last LEOP card confirms where the spacecraft is and declares the end of LEOP.

It reads the GPS navigation report and checks it in increasing depth: a three-dimensional fix from at least four satellites; a position whose altitude falls inside the band expected from the predicted orbit; a state vector whose position and velocity magnitudes are consistent with a circular orbit at that altitude; and, from flight dynamics, an orbit fitted from the GPS data that agrees with the launcher's prediction in inclination, eccentricity and local time of the ascending node. A second fix, a few minutes later, must agree with the first. The refined orbit is distributed to flight dynamics and to the stations; nothing is uploaded to the spacecraft, whose receiver already knows where it is.

*[Source: procedure LEOP-003 steps 1–6 (altitude check band 495–540 km; inclination within 0.2° of 97.39°; LTAN within 15 min)]*

The card then polls every position. Each answers for its part of the exit state of §14.1.1. On an all-GO, the Flight Director authorises the declaration, and the card's last command sets the mission phase to commissioning. The spacecraft is left in the Sun hold, wheels disabled, payload dark, GPS receiver on, which is exactly the entry state of the first commissioning card. Chapter 9 §9.2.3 treats the flight dynamics side of the first orbit solution.

{{card LEOP-003}}

---

## 14.4 Red lines

Every LEOP card has its own abort and hold rules. A few rules apply across the whole phase, and the team reads them in the briefing before the first pass. Table 14.2 gives them with their reasons.

**Table 14.2** — LEOP red lines for EOSAT-1.

| Rule | Reason |
|---|---|
| No command without the Flight Director's GO | In LEOP every command is a first; the poll is how the team checks that everyone agrees on the state before it changes |
| Contact only inside predicted passes; never force contact | A command sent outside a pass reaches nobody, and a team that believes it has contact when it has not makes decisions on stale data |
| Keep commanding while you need the downlink | The transmitter drops 300 s after the last accepted command; a team that goes quiet loses its telemetry |
| One change at a time, verified before the next | A fault that appears after two simultaneous changes cannot be attributed to either |
| Deploy in sunlight where possible | The deployment is confirmed partly by generation, which needs the Sun |
| Ground time before GPS time | A GPS jump over 5 s sends the attitude control to its safe boot mode |
| No time-tagged commands before the clock is set | Their tags are interpreted against a clock reading the year 2000 |
| Respect the power thresholds | State of charge above 60 % to start the power-on; above 40 % to observe Sun acquisition; below 50 % in the health check brings power actions forward |
| The phase is declared only by LEOP-003, after the poll | The declaration changes on-board permissions (Chapter 12 §12.1.2) and must match the ground's decision |

*[Source: procedures LEOP-001 to LEOP-007 (preconditions and off-nominal handling); simulation.yaml ttc.auto_tx_hold_s]*

---

## 14.5 When LEOP goes wrong

LEOP failures are handled with the same contingency and emergency cards as later failures, printed in Chapters 18 and 19. What differs is the state they start from: with no Sun hold yet, the team has less time and fewer options. Table 14.3 lists the failures the EOSAT-1 LEOP plan prepares for.

**Table 14.3** — Principal LEOP failures and the card that responds.

| Failure | First indication | Card |
|---|---|---|
| No response to the connection test on a pass expected to answer | No acceptance report; no S-band carrier after the command | CTG-019, ground first; retry on the next station's pass |
| Application software fails its boot check | Boot command answered with a failure report; computer stays in the boot loader | CTG-021 |
| Computer resets later in LEOP | Only the beacon report on the downlink; phase back to boot-loader operations | CTG-021; EMG-003 if it repeats; then LEOP-001 again |
| Battery falling during detumble or power-on | State of charge and bus voltage trending down; load shed beginning | CTG-001; LEOP-007's abort sheds the latest load first |
| Rates not falling after the detumble command | Body rates flat or rising after 15 minutes | LEOP-005 abort: check sensors and actuators enabled; EMG-005 if attitude is lost |
| A wing does not deploy or does not generate | Deployment status, string currents or symmetry check fail | LEOP-004 off-nominal handling; CTG-024 |
| Link lost after it was established | Carrier lost mid-pass | CTG-003 |

*[Source: procedure_index.yaml; procedures LEOP-001 to LEOP-007 off-nominal handling]*

A reset during LEOP deserves a word. It takes the spacecraft back to the boot loader and the mission-phase counter back to boot-loader operations (Chapter 12 §12.1.2). Every LEOP card that was complete must be checked again: the application must be booted, the housekeeping re-enabled and the clock set again, because the reset also restarts the clock from its epoch. The loads that LEOP-007 powered may or may not have survived the reset, and the team must read their state rather than assume it.

---

## 14.6 The rhythm of a LEOP

On the two-station network EOSAT-1 has about 20 passes a day, a median gap of 84 minutes between contacts and a longest gap of 147 minutes. An eight-hour shift sees about seven contacts. The arithmetic shapes the work.

- **Each pass is planned.** Before each contact the Flight Director briefs which card, which steps, and what will be decided. A pass of seven or eight minutes does not leave time to decide what to do next once it has started.
- **Between passes is analysis.** The telemetry of the last pass is read in full, the baseline updated, the next card prepared. The manufacturer's engineers in the backroom answer questions about values that look odd.
- **Some cards span passes.** Sun acquisition may take most of an orbit; the GPS fix may not arrive before LOS. The cards are written so that the spacecraft continues safely between passes and the ground picks up where it left off.
- **Shift changes avoid critical steps.** The handover (NOM-012) is placed between cards, never in the middle of the deployment or the boot, and the outgoing Flight Director keeps authority while any anomaly is open (Chapter 5 §5.8).

At the end of LEOP the team writes the LEOP report: what was done, the times of the milestones, the baseline values, the anomalies and their status, and the configuration handed to commissioning. ECSS-E-ST-70C asks for an engineering assessment report after LEOP and other critical operations; for a small team it is a few pages, and it is the first document the commissioning team reads.

*[Source: scripts/D4_calc.py §B; ECSS-E-ST-70C clause 5.8.2.4 b]*

---

## Summary

| Topic | Key takeaway |
|---|---|
| Exit state | Two-way link on the routine rung, wings deployed and power-positive, automatic Sun hold, clock set and GPS-disciplined, orbit confirmed; LEOP-003 declares phase 5 after the poll |
| Risk | No survivable state until the exit state is reached; every step is a first; the orbit is uncertain |
| Separation to contact | 30-minute timer; computer in the boot loader; receiver on, S-band transmitter off; UHF beacon; clock unset; tumbling |
| Finding the spacecraft | Wide acquisition window, wide-beam listening, time offsets, Doppler identification; GPS ends the uncertainty |
| Silent pass | The S-band transmitter comes on only for 300 s after each accepted command; the first command is sent blind; expected silent passes are written in the plan |
| Running order | 001 → 002 → 004 → 007 → 005 → 006 → 003: talk, observe, power, enable attitude control, hold the Sun, set time, confirm orbit |
| Command or observe | LEOP-002 and LEOP-005 command nothing; the ground waits for and verifies automatic sequences |
| Time | Ground set first, GPS discipline second, because a GPS jump over 5 s resets the attitude control |
| Red lines | FD GO for every command; contact only in predicted passes; keep commanding; one change at a time; power thresholds |

---

## Problems

1. **Silent passes.** Separation occurs 20 minutes before the start of a predicted Iqaluit pass, and the next Troll pass starts 95 minutes after separation. For each pass, state whether it will be silent, why, and what the LEOP plan should instruct the team to do on it.

2. **Transmitter hold.** During LEOP-002 the team spends four minutes discussing a battery temperature without sending a command, then requests the thermal report. What happens to the downlink, and what does the operator see? Rewrite the relevant line of the LEOP briefing so that it does not happen.

3. **Prediction error.** The launch provider's elements imply an along-track velocity uncertainty of 0.5 m/s. Using the result of Chapter 16 §16.3.4, estimate the timing error of a pass prediction 12 hours and 36 hours after separation. At what age would you ask flight dynamics to re-predict from the first ranging or GPS data, and why?

4. **Order of the cards.** A team proposes to fly LEOP-007 before LEOP-004 "so that the attitude control can point the arrays at the Sun before the wings deploy". Give two arguments against the proposal, using the power state and the dependency rule of Chapter 12 §12.4.2.

5. **Observation cards.** Explain, with reference to the coarse Sun mode's handover condition, why commanding the attitude control's nominal mode during LEOP-005 would be a mistake. What would the spacecraft do, and what would the card's verification show?

6. **Time.** The GPS receiver obtains a fix two minutes into the first pass of LEOP-006, before the ground set has been sent. An operator suggests saving time by sending the GPS synchronisation first. Calculate the size of the time jump and state its consequence. What should the Flight Director say?

7. **A reset.** Twelve hours into LEOP, after LEOP-005 has completed, the downlink shows only the beacon report. List, in order, the cards and steps the team must repeat before it can resume at LEOP-006, and the state it must read rather than assume.

8. **Rhythm.** Using the two-station contact figures of §14.6, draw up a plan for the first 24 hours after separation that assigns each LEOP card to a pass. Assume LEOP-005 takes one orbit, the GPS fix arrives 15 minutes after LEOP-007, and each other card needs one pass. Mark the shift changes, and say where you would accept a longer gap and where you would not.

---

## References

1. The CubeSat Program, *CubeSat Design Specification (1U–12U)*, Rev. 14.1 (CP-CDS-R14.1), California Polytechnic State University, February 2022, requirements 2.4.4 and 2.4.5. [https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.8.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ESA, "OPS-SAT in orbit, a stepping stone to smarter space operations" (web article), European Space Agency, 20 December 2019. [https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations](https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations)
4. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapter 17 §17.4.

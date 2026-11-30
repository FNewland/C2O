# Prose rewrite log: 16_routine_operations.md (EN, agent P2c, 29 Nov 2026)

Changes in file order. Each entry gives the full original and rewritten sentence(s) for the French pass.

### Chapter 16 — Routine Operations
- BEFORE: and the fourteen nominal cards — from pass start-up to the end-of-life disposal — with the reasons behind each.
- AFTER: and the fourteen nominal cards (from pass start-up to the end-of-life disposal) with the reasons behind each.
### Learning objectives
- BEFORE: 3. Perform the six operator calculations — pass timing, eclipse-exit state of charge, pointing-error RSS, delayed-telemetry gap, link sanity check and desaturation scheduling — and recognise an answer that cannot be right
- AFTER: 3. Perform the six operator calculations (pass timing, eclipse-exit state of charge, pointing-error RSS, delayed-telemetry gap, link sanity check and desaturation scheduling) and recognise an answer that cannot be right
### 16.1.1 Objectives and measures
- BEFORE: - **Data return** — images requested, acquired and delivered; latency from acquisition to delivery.
- AFTER: - **Data return.** Images requested, acquired and delivered; latency from acquisition to delivery.
- BEFORE: - **Availability** — fraction of time in the nominal mode; time lost to safe modes and anomalies.
- AFTER: - **Availability.** Fraction of time in the nominal mode; time lost to safe modes and anomalies.
- BEFORE: - **Health and trends** — margins in power, thermal, momentum, propellant and storage; trends against the commissioning baselines.
- AFTER: - **Health and trends.** Margins in power, thermal, momentum, propellant and storage; trends against the commissioning baselines.
- BEFORE: - **Orbit** — altitude against the maintenance band; conjunctions screened and acted on; propellant remaining against the disposal reserve.
- AFTER: - **Orbit.** Altitude against the maintenance band; conjunctions screened and acted on; propellant remaining against the disposal reserve.
- BEFORE: - **Operations** — anomalies open and closed; procedure changes; refused commands; cost in staff hours per pass.
- AFTER: - **Operations.** Anomalies open and closed; procedure changes; refused commands; cost in staff hours per pass.
### 16.1.2 The routine state
- BEFORE: - the payload in standby with the cooler off — the cooler runs only to prepare for imaging and during it;
- AFTER: - the payload in standby with the cooler off (the cooler runs only to prepare for imaging and during it);
### 16.2.1 A day in numbers
- BEFORE: so the power and thermal checks of the eclipse transition are part of every day, not a seasonal campaign.
- AFTER: so the power and thermal checks of the eclipse transition are part of every day rather than a seasonal campaign.
### 16.3.2 Pass timing
- BEFORE: At the routine rate an image would need more than half an hour, longer than any pass: imagery is not slower at the routine rate, it is impossible.
- AFTER: At the routine rate an image would need more than half an hour, longer than any pass, so imagery cannot come down at the routine rate at all.
### 16.3.3 Light time and Doppler, in passing
- BEFORE: Two quantities the station handles but the operator should know the size of: the one-way light time is under 2 ms
- AFTER: The station handles light time and Doppler, but the operator should know their size. The one-way light time is under 2 ms
### 16.3.4 Manoeuvres and pass times
- BEFORE: so the spacecraft arrives *later*, not earlier; a retrograde burn makes it arrive earlier.
- AFTER: so the spacecraft arrives *later*; a retrograde burn makes it arrive earlier.
- BEFORE: That is why the manoeuvre execution card (NOM-013) ends with an orbit determination, and why planning re-times everything after a burn (Chapter 9 §9.5.2).
- AFTER: The manoeuvre execution card (NOM-013) therefore ends with an orbit determination, and planning re-times everything after a burn (Chapter 9 §9.5.2).
- BEFORE: The earlier the burn, the smaller it is: three orbits of lead time cost a third of the velocity of one. That is the arithmetic behind conjunction response (Chapter 9 §9.6).
- AFTER: The earlier the burn, the smaller it is: three orbits of lead time cost a third of the velocity of one, and conjunction response rests on this arithmetic (Chapter 9 §9.6).
### 16.3.5 Eclipse-exit state of charge
- BEFORE: A drop much larger than that means the load is larger than planned — a forgotten cooler, a heater stuck on, a parasitic load — and is worth a ticket even if nothing has alarmed.
- AFTER: A drop much larger than that means the load is larger than planned (a forgotten cooler, a heater stuck on, a parasitic load) and is worth a ticket even if nothing has alarmed.
- BEFORE: The worst profile is not only deeper: it generates less than it consumes over an orbit (45–47 W against 46–48 W), so each orbit starts lower than the last. That is the shape of a power budget that does not close, and it is why the plan limits continuous imaging (Chapter 8 §8.3.3).
- AFTER: Besides discharging deeper, the worst profile generates less than it consumes over an orbit (45–47 W against 46–48 W), so each orbit starts lower than the last. Its power budget does not close, and the plan limits continuous imaging for that reason (Chapter 8 §8.3.3).
### 16.3.6 Pointing-error RSS
- BEFORE: The lesson for the console is that when the published total is too large, the control loop is the first suspect — wheel speeds near a limit, a degraded wheel set, a disturbance — not the star tracker.
- AFTER: When the published total is too large, the console's first suspect is therefore the control loop (wheel speeds near a limit, a degraded wheel set, a disturbance) rather than the star tracker.
### 16.3.7 Delayed-telemetry gap
- BEFORE: first check whether the link is down or merely delayed — is the packet count still rising, is the frame lock still held?
- AFTER: first check whether the link is down or merely delayed: is the packet count still rising, and is the frame lock still held?
- BEFORE: Before calling a gap a link problem, check that the missing report was ever enabled: a report nobody switched on is not a gap.
- AFTER: Before calling a gap a link problem, check that the missing report was ever enabled, because a report nobody switched on leaves no gap.
### 16.3.8 Link sanity check
- BEFORE: With tens of decibels expected, a reading anywhere near those thresholds does not mean the geometry is marginal: it means something is broken — the spacecraft's transmitter power, its attitude, the station's antenna or receiver, or the model. Treat a single-digit margin as an equipment alarm, not a link report.
- AFTER: With tens of decibels expected, a reading anywhere near those thresholds means that something is broken (the spacecraft's transmitter power, its attitude, the station's antenna or receiver, or the model) rather than that the geometry is marginal. Treat a single-digit margin as an equipment alarm.
- BEFORE: A measured step that differs much from these is a sign of a configuration or modelling error, not of the link.
- AFTER: A measured step that differs much from these points to a configuration or modelling error rather than to the link itself.
### 16.3.9 Momentum and desaturation scheduling
- BEFORE: The honest statement is that momentum builds over a day, not over an orbit.
- AFTER: Momentum therefore builds over a day rather than over an orbit.
- BEFORE: and the on-board logic gives up after 3600 s — about two-thirds of an orbit — and reports the dump as ineffective
- AFTER: and the on-board logic gives up after 3600 s (about two-thirds of an orbit) and reports the dump as ineffective
- BEFORE: 1. **Schedule on time, not on a whim.** A dump needs about half an orbit clear of imaging.
- AFTER: 1. **Schedule dumps in the plan.** A dump needs about half an orbit clear of imaging.
### 16.3.10 The pre-pass briefing
- BEFORE: The values marked as examples are illustrative readings, not configuration values.
- AFTER: The values marked as examples are illustrative readings; the others come from the configuration.
### 16.4 The nominal cards
- BEFORE: The steps are on the cards; the reasons are here.
- AFTER: The accounts give the reasons for the steps, which are on the cards.
### 16.4.1 Pass start-up (NOM-001)
- BEFORE: The card's value is its exits.
- AFTER: The card's exits are what make it useful.
- BEFORE: The poll is not a ceremony; it is a checkpoint with defined exits, and it is the point at which the team agrees on the state before it changes it.
- AFTER: The poll has defined exits, and it is the point at which the team agrees on the state before it changes it.
### 16.4.2 Imaging session (NOM-002)
- BEFORE: The capture itself is refused by the payload unless fine pointing holds, which is a protection, not a fault.
- AFTER: The payload refuses the capture itself unless fine pointing holds; that refusal is a protection working as designed.
- BEFORE: While the payload is imaging, the attitude control inhibits automatic momentum dumps, so that a dump can never spoil an acquisition.
- AFTER: While the payload is imaging, the attitude control inhibits automatic momentum dumps.
### 16.4.4 Manoeuvre planning (NOM-004)
- BEFORE: flight dynamics designs the burn — velocity change, direction, epoch, predicted orbit and pass shifts (§16.3.4); the propulsion engineer
- AFTER: flight dynamics designs the burn (velocity change, direction, epoch, predicted orbit and pass shifts, §16.3.4); the propulsion engineer
### 16.4.7 Momentum management (NOM-007)
- BEFORE: The dump is commanded from the nominal mode, not fine pointing, because it is refused in fine pointing.
- AFTER: The dump is commanded from the nominal mode because it is refused in fine pointing.
### 16.4.8 Clock synchronisation (NOM-008)
- BEFORE: When GPS discipline is lost — the receiver off, the fix lost, the reference in holdover — the clock drifts,
- AFTER: When GPS discipline is lost (the receiver off, the fix lost, the reference in holdover), the clock drifts,
- BEFORE: The check after the correction is a residual of 1 s or less, not better: the time-set command carries whole seconds and takes effect at the next on-board second, so a ground set cannot do better than a second.
- AFTER: The check after the correction accepts a residual of up to 1 s, because the time-set command carries whole seconds and takes effect at the next on-board second, so a ground set cannot do better than a second.
### 16.4.10 Eclipse transition (NOM-010)
- BEFORE: when an eclipse coincides with something that makes it critical — a high load, a recent anomaly, a cold battery, a manoeuvre campaign — and as a periodic check
- AFTER: when an eclipse coincides with something that makes it critical (a high load, a recent anomaly, a cold battery, a manoeuvre campaign), and as a periodic check
### 16.4.11 Data rate change (NOM-011)
- BEFORE: The rule it encodes is that the high rung is earned for a purpose and released afterwards; it is not a better rate to be left on.
- AFTER: The rule it encodes is that the high rung is earned for a purpose and released afterwards rather than left on as a better rate.
### 16.4.12 Shift handover (NOM-012)
- BEFORE: The handover card is a quick card: five steps that transfer the state of the mission from one Flight Director to the next — subsystem states, alarms and anomalies, upcoming contacts, the on-board schedule, and the formal declaration logged by both.
- AFTER: The handover card is a quick card of five steps that transfer the state of the mission from one Flight Director to the next: subsystem states, alarms and anomalies, upcoming contacts, the on-board schedule, and the formal declaration logged by both.
- BEFORE: The rule that matters most is not on the card's steps but in its precondition:
- AFTER: The rule that matters most is in the card's precondition rather than its steps:
### 16.4.13 Manoeuvre execution (NOM-013)
- BEFORE: preheats the catalyst bed — about 20 minutes to the 180 °C arming temperature, which is why the activity starts some 25 minutes before the burn; places
- AFTER: preheats the catalyst bed (about 20 minutes to the 180 °C arming temperature, so the activity starts some 25 minutes before the burn); places
### 16.4.14 End-of-life disposal burns (NOM-014)
- BEFORE: Its precondition reserves at least 38 m/s of velocity change — the disposal burns plus a dispersion margin — which is more than half of EOSAT-1's capacity at the beginning of life. That reserve is why the manoeuvre planning card (NOM-004) protects a disposal floor on every routine burn.
- AFTER: Its precondition reserves at least 38 m/s of velocity change (the disposal burns plus a dispersion margin), which is more than half of EOSAT-1's capacity at the beginning of life. To keep that reserve, the manoeuvre planning card (NOM-004) protects a disposal floor on every routine burn.
### 16.5 Keeping routine operations cheap and attentive
- BEFORE: A mission that flies the same day for years must make that day cheap, or it will not be flown for years. It must also keep it attentive, or it will be lost on an ordinary Tuesday. Three practices do both.
- AFTER: A mission that flies the same day for years has to make that day cheap enough to sustain for years, and attentive enough that the spacecraft is not lost on an ordinary Tuesday. Three practices serve both aims.
- BEFORE: and the rare nominal cards — software upload, manoeuvre execution, disposal — are rehearsed before each use.
- AFTER: and the rare nominal cards (software upload, manoeuvre execution, disposal) are rehearsed before each use.


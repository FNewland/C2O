# Chapter 19 — Emergencies, End of Life and Disposal

> **Recommended background.** Chapter 17 (the anomaly method, the escalation ladder and the line between contingency and emergency) and Chapter 4 §4.4.5 (the Flight Director's direct authority). For end of life: *Concurrent Spacecraft Design* Chapter 3 §3.6 (space debris mitigation: the guidelines and the disposal options at design level); ISO 24113:2023 (*Space systems — Space debris mitigation requirements*); the IADC Space Debris Mitigation Guidelines (IADC-02-01 Rev. 4, 2025). The disposal card NOM-014 is printed with the routine cards in Chapter 16.

This chapter covers the two situations in which the operations team acts with the least room for error. An emergency is an anomaly in which waiting is itself a risk; the Flight Director takes direct control and the team works an emergency card in the current pass. End of life is the opposite in tempo, planned months ahead, but it has the same property: most of its actions cannot be undone, and the last one cannot even be verified. The chapter first describes how an emergency is worked and prints EOSAT-1's six emergency cards. It then turns to end of life: the decision, the rules a Canadian-licensed satellite in low Earth orbit (LEO) must meet, EOSAT-1's actual disposal capability, passivation, the end of emissions and the reports that close the mission. It ends with three new end-of-life cards and two public cases.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe how authority, staffing and pace change when the Flight Director takes direct control in an emergency, and how control is handed back
2. Select the EOSAT-1 emergency card for a set of indicators and state the condition that ends it
3. List the end-of-life obligations of a Canadian-licensed LEO satellite and translate each into an operations action and a card
4. Assess whether a LEO spacecraft meets a five-year disposal rule by natural decay, and explain why the answer depends on solar activity
5. Order the passivation and shut-down of a small spacecraft so that every step but the last can be verified
6. Prepare the disposal report and the close-out notifications, with their deadlines

---

## 19.1 Working an emergency

### 19.1.1 What changes

Chapter 17 §17.4 gives the test: if nothing more is done on this pass, will the spacecraft still be safe at the next? When the answer is no, four things change at once.

- **Authority.** The Flight Director (FD) takes direct control. Each step of the emergency card still names who executes it, but the GO/NO-GO poll is replaced by the FD's order, logged with its reason (Chapter 4 §4.4.5). On EOSAT-1 the FD is the only position authorised to command emergency safe mode directly.
- **Staffing.** The emergency team is called in: the consoles of the affected subsystems, their backroom engineers, the ground segment engineer. The FD may assign one person only to keep the log and the timeline, because nobody at a console will have time to.
- **Ground resources.** Every station that can see the spacecraft is requested, including partner and volunteer networks. Routine bookings by other users may have to be displaced; the agreements that allow this are made before launch rather than during an emergency (Chapter 10).
- **Communication.** The Mission Manager is informed at once and owns all communication outside the room. Nobody else talks to customers, partners or the press.

An emergency ends when the spacecraft is stable, power-positive and commandable. The FD hands control back to the console leads, says so on the loop, and the anomaly continues as a contingency at orange (Chapter 17 §17.4). The handback is planned with the same care as the takeover, and most of EOSAT-1's emergency cards end with a stabilisation period of several orbits before it, because the first eclipse after an emergency is still part of the emergency.

### 19.1.2 EOSAT-1's six emergency cards

Table 19.1 summarises the set. Every card is printed as a spread in §19.2. Leads are given by console call-sign: EPS/TCS (Power & Thermal), SYS (FDIR / Systems, the fault detection, isolation and recovery console), TT&C (telemetry, tracking and command), FDYN (the Flight Dynamics attitude console).

**Table 19.1** — EOSAT-1's emergency cards.

| Card | Title | Lead | Enter when | First action | Ends when |
|---|---|---|---|---|---|
| EMG-001 | Emergency Safe Mode | FD | Two or more of: state of charge below 15 %; attitude error above 30°; body rate above 2°/s; two or more reboots in an hour; battery temperature outside 0 to 45 °C; link not locked for more than one pass; or the computer already in its emergency mode | Confirm or command emergency mode; check what the spacecraft has already shed before shedding anything | A stabilisation hold of at least three orbits, then a planned return |
| EMG-002 | Total Power Failure | EPS/TCS | State of charge below 10 % | Shed to the survival configuration within 60 s; battery heater on its thermostat | No load restored until the state of charge exceeds 30 % |
| EMG-003 | OBC Reboot | SYS | Computer unresponsive or degraded, confirmed by two independent indicators | Capture the state; suspend the payload; send the commanded reboot | Application running; housekeeping re-enabled; subsystems talking |
| EMG-004 | Loss of Communication | TT&C | No telemetry for two or more consecutive pass windows | Verify the ground; try every station; blind commands on both transponders | Contact restored; or, after 48 h, an extended campaign including at least 30 days of passive listening |
| EMG-005 | Loss of Attitude | FDYN | Body rate above 2°/s on any axis | Shed loads; command rate damping on the magnetorquers | Rates damped, Sun pointing restored, power-positive |
| EMG-006 | Thermal Runaway | EPS/TCS | A heater stuck on and a zone temperature rising out of control | Heater off by command, then by set-point override, then by opening its power line | Temperature falling; cause assessed |

*[Source: procedures/emergency/emergency_safe_mode.md (trigger list; three-orbit hold), total_power_failure.md (SoC below 10 %; 60 s; 30 % gate), obc_reboot.md, loss_of_communication.md (two pass windows; 12, 24 and 48 h gates; 30-day listening), loss_of_attitude.md (2°/s), thermal_runaway.md; procedure_index.yaml]*

**EMG-001 is the master card.** It is entered on a combination of indicators because an emergency usually shows as several things going wrong at once. It sends the operator to the specialist cards for power, communication and attitude as each problem is isolated.

**EMG-004 runs for days.** Loss of communication is the one emergency the team cannot work in a single pass. The card has decision gates at 12, 24 and 48 hours after the last contact. The 24-hour gate is the spacecraft's own command-loss timer: after 24 hours without an accepted telecommand, EOSAT-1 switches to its other transponder, and again every 24 hours, so the ground concentrates its blind commanding and its listening on the passes that follow each switch. Beyond 48 hours the card becomes an extended campaign, with radar tracking where available and passive listening for at least 30 days. STEREO-B, recovered after almost two years of silence, shows why the campaign is worth running (Chapter 17 §17.9.3).

**EMG-006 works from the gentlest action to the bluntest.** A heater that will not switch off by command is first overridden by changing its set-point, and only then isolated by opening its power line. The order follows the principle of the reversible action (Chapter 17 §17.7.2).

*[Source: subsystems/ttc.yaml cmd_loss_switch_timeout_s (24 h); procedures/emergency/loss_of_communication.md]*

---

## 19.2 The emergency cards

The six cards follow in numerical order. Each is a spread: the brief on the left-hand page, the steps on the right.

{{card EMG-001}}

{{card EMG-002}}

{{card EMG-003}}

{{card EMG-004}}

{{card EMG-005}}

{{card EMG-006}}

---

## 19.3 End of life: the decision

A mission ends by decision. The decision may be planned, at the end of the design lifetime; forced, by a failure that makes the remaining mission not worth its cost; or prudent, when the propellant or the battery reaches the reserve needed to dispose of the spacecraft safely. The Canadian spectrum regulator, Innovation, Science and Economic Development Canada (ISED), defines the end of operational life as the point at which a satellite has completed its mission, depleted its fuel, or suffered an unrecoverable anomaly or catastrophic failure. Every one of those triggers starts the clock on disposal.

*[Source: ISED, SMSE-009-26, paragraph 99 (definition of end of operational life)]*

For EOSAT-1 the prudent trigger is explicit. The propulsion budget keeps at least 40 m/s of velocity change in reserve from mid-mission, enough for the 35.6 m/s of disposal arcs plus a 10 % dispersion margin, together with 170 h of firing life and 500 firings, and that reserve is not available for drag make-up. When the remaining velocity change, firing life or firings approach the reserve, the mission is at its end whatever the state of the payload.

*[Source: subsystems/prop.yaml (velocity-change budget notes; reserve policy); NOM-014 preconditions]*

The decision is taken at the end-of-life review (Chapter 12 §12.3), which asks two questions: is the useful mission over, and are the disposal procedures ready? The review looks at the remaining propellant and battery health, the disposal plan, the latest orbit and its predicted decay, and the state of every card in the end-of-life chain. ISO 24113 adds a third question for any proposal to extend the mission instead: the disposal capability has to be reassessed before the extension is approved. A spacecraft that keeps flying past its planned end eats into the propellant and the battery health that disposal needs, and a mission extension is the most common way for a compliant disposal plan to become a non-compliant one.

*[Source: ISO 24113:2023, Foreword (changes in the fourth edition: reassessment of disposal capability before mission extension)]*

---

## 19.4 What the rules ask, at operations level

This section summarises, for the operations team, what a satellite like EOSAT-1 would have to do at end of life if it were licensed in Canada. EOSAT-1 is a teaching spacecraft; the obligations are those of public Canadian and international instruments, checked in November 2026. A real operator works from the conditions of its own licences, which govern.

### 19.4.1 Two Canadian licences

A Canadian Earth-observation satellite holds at least two authorisations relevant to end of life.

**The spectrum licence (ISED).** ISED's decision SMSE-009-26 of April 2026 changed the space-debris conditions of space station licences. Its Decision D10 requires all non-geostationary licensees operating in LEO to "de-orbit their satellites as soon as practicable", and no later than five years after the end of the satellite's operational life. Decision D11 requires applicants to show at least a 90 % probability of successful disposal for each satellite. Decisions D4 and D5 require every licensee to register with a space situational awareness (SSA) service for the satellite's operational life and to keep its orbit data and contacts current. ISED applies the updated conditions to existing and new licences, but limits them to satellites launched two years after the decision's publication (Decision D19): that is, to satellites launched from about April 2028. The standard conditions of licence then add two reporting duties: notify ISED at least six months before a satellite is decommissioned or de-orbited, and submit a final report on the debris-mitigation measures taken no later than 60 calendar days after decommissioning; and notify ISED of the satellite's removal from orbit.

*[Source: ISED, SMSE-009-26, Decisions D4, D5, D10, D11, D19 and Annex; ISED, N2 – Space Station Licences (conditions of licence), sections 15 and 19.3]*

**The remote-sensing licence.** An Earth-observation satellite operated from Canada also needs a licence under the Remote Sensing Space Systems Act. Its regulations require the application to describe the method of disposal of each satellite and its reliability (Schedule 1, item 12); make it a condition of the licence that the operator evaluates the system disposal plan regularly and applies for an amendment when it needs to change; require the operator to notify the Minister in writing, without delay, of a decision to discontinue operation; and require a report within 21 days if a satellite becomes inoperable.

*[Source: Remote Sensing Space Systems Regulations (SOR/2007-66), sections 12(d), 12(f) and 23(2), and Schedule 1, item 12]*

Two points need care. The condition of licence (section 15) says that a LEO satellite "must undergo controlled re-entry as soon as practicable", within five years, while Decision D10 itself says "de-orbit"; a spacecraft like EOSAT-1, with a small thruster and no ability to target its re-entry, can lower its orbit but cannot control where it re-enters. A real operator would confirm with ISED which reading applies to its licence, and whether its satellite, by launch date, falls under the updated conditions at all. And the five-year limit is much shorter than the 25-year ceiling of the international guidelines below; it is the limit EOSAT-1 is planned against.

### 19.4.2 International guidelines and standards

**IADC guidelines.** The Inter-Agency Space Debris Coordination Committee's guidelines, in their 2025 revision, ask that objects passing through the LEO protected region be de-orbited, by direct re-entry where possible, or else left in an orbit whose residual lifetime is as short as practicable and no more than 25 years, with at least a 90 % probability of success and a 99 % goal. They describe passivation as the removal of stored energy to reduce the risk of break-up, and they list what it means for a spacecraft: deplete residual propellant and pressurant as thoroughly as possible, by burns or venting; vent high-pressure vessels; design batteries against break-up and deactivate their charging lines at the end of operations; and terminate power to momentum wheels during the disposal phase.

*[Source: IADC, IADC-02-01 Rev. 4 (16 January 2025), sections 3.4.1, 5.2.1 and 5.3.2]*

**ISO 24113.** The international standard sets the primary debris-mitigation requirements for uncrewed systems in near-Earth space. At operations level it asks for three things. Passivate: permanently deplete, deactivate or make safe every store of energy that could cause an accidental break-up, preferably as soon as it is no longer needed, until what remains could not be expected to cause one. Dispose: leave the protected regions, with a stated probability of success; the standard's notes point out the benefit of residual lifetimes well below 25 years in LEO. And plan: the debris-mitigation plan made at design time is the reference the operations team executes and reports against.

*[Source: ISO 24113:2023, definitions 3.19 (passivate) and 3.20 (probability of successful disposal), clauses 7.2.2, 7.3.3 and 8.2, Foreword]*

**Radio regulations.** The International Telecommunication Union's Radio Regulations require space stations to be fitted with devices that ensure the immediate cessation of their emissions by telecommand when required. The International Amateur Radio Union, which coordinates the amateur-satellite frequencies where EOSAT-1's ultra-high-frequency (UHF) beacon sits, adds that a transmitter should not be re-enabled by a power reset; turning it back on should need a positive ground command.

*[Source: IARU, *Controlling Space Station Transmitters*, Rev. 27 (27 August 2010), quoting Radio Regulations No. 22.1]*

**Registration.** The Registration Convention asks the State of registry to notify the United Nations Secretary-General, as fully and as promptly as possible, of objects it has registered that are no longer in Earth orbit. The operator's part is to give the national registry the date.

*[Source: Convention on Registration of Objects Launched into Outer Space, Article IV(3)]*

### 19.4.3 From obligation to card

Table 19.2 turns the obligations into operations actions.

**Table 19.2** — End-of-life obligations for a Canadian-licensed LEO Earth-observation satellite, and the EOSAT-1 card that carries each one.

| Obligation | Source | When | Operations action | Card |
|---|---|---|---|---|
| Notice of decommissioning or de-orbit | ISED conditions of licence §19.3 | At least 6 months before | Notice sent; disposal plan confirmed at the end-of-life review | EOL-001 precondition |
| Notice of decision to discontinue operation | Remote Sensing Space Systems Regulations s.12(f) | Without delay after the decision | Notice sent by the operator | EOL-001 precondition; EOL-003 Step 5 |
| De-orbit (D10) or controlled re-entry (licence §15) within five years of end of operational life; satellites launched from about April 2028 (D19) | ISED SMSE-009-26 D10, D19; conditions of licence §15 | Starting at end of operational life | Disposal burns; residual lifetime under five years at solar minimum | NOM-014 |
| Passivation of stored energy | IADC 5.2.1; ISO 24113 | During disposal, as soon as each store is no longer needed | Propulsion safed and inhibited (solid iodine left unheated), autonomy disabled, wheels stopped, battery charge path opened | NOM-014, EOL-001 |
| Cessation of emissions | Radio Regulations No. 22.1 | End of mission | Every transmitter off, verified as far as possible | EOL-002 |
| Final debris-mitigation report | ISED conditions of licence §19.3 | Within 60 days of decommissioning | Report filed | EOL-003 Step 4 |
| Space situational awareness provider kept informed | ISED SMSE-009-26 D4–D5 | Operational life; end of operations | Provider told that operations have ended | EOL-003 Step 3 |
| Report on an inoperable satellite | Remote Sensing Space Systems Regulations s.23(2) | Within 21 days, if the satellite fails instead | Anomaly report becomes a regulatory report | Chapter 17; EOL-003 adapted |
| Notice of removal from orbit | ISED conditions of licence §15; Registration Convention Art. IV(3) | After re-entry | ISED notified; registry given the date | EOL-003 Step 7 |

<!-- FIG: Horizontal timeline, not to scale. Markers: "End-of-life review" (T−6 months: notice to ISED; disposal plan confirmed); "Decision to discontinue" (notice to the remote-sensing authority without delay); "End of operational life" (start of the 5-year de-orbit window, drawn as a bracket extending right); "NOM-014 burns" (weeks); "EOL-001 passivation" and "EOL-002 last emission = decommissioning" (one or two passes); "Final report ≤ 60 days" bracket; "Re-entry" (years later; predicted 1.5 years at mean activity, 4.2 years at solar minimum, from §19.5) with "removal notice to ISED; registry date". A separate branch below the main line: "Satellite fails instead → report within 21 days". Sources: Table 19.2; §19.5. House style. -->

![Figure 19.1](figures/out/fig_b2_19_1_eol_timeline.png)

**Figure 19.1** — The end-of-life timeline for a Canadian-licensed LEO satellite, from the end-of-life review to the removal notice after re-entry.

---

## 19.5 EOSAT-1's disposal capability

### 19.5.1 Natural decay is not enough

Without propulsion, a spacecraft in LEO leaves orbit by atmospheric drag alone, and how fast depends on its altitude, its ballistic coefficient and, above all, the density of the upper atmosphere, which rises and falls with solar activity. EOSAT-1's configuration records the method used to estimate its decay: the circular-orbit decay equation integrated down to 120 km, with a ballistic coefficient of 77.9 kg/m², the CIRA-72 exponential atmosphere tabulated in Vallado's *Fundamentals of Astrodynamics and Applications* for mean solar activity, and 0.35 times that density for solar minimum. From the mean altitude of 513 km the method gives about 5.0 years at mean solar activity and about 14.2 years at solar minimum. Re-running the integration with the same inputs reproduces both values to within 0.1 year.

*[Source: subsystems/prop.yaml (decay method, ballistic coefficient, results); number log (Orbit: mean geodetic altitude 513 km). Reproduction by agent D5 with the same method and table: 4.95 and 14.15 years.]*

The configuration also records a cross-check with a modern atmosphere model, NRLMSIS 2.1, using a global-mean density: a sustained solar flux index F10.7 of 140 gives 4.7 years, close to the mean-activity figure, while a flux of 70 held constant for the whole decay gives 33 years. The last number is an upper bound, since no solar minimum lasts decades, but the spread shows that **a lifetime prediction is only as good as the solar-activity assumption behind it**. A disposal plan that meets a limit only at mean activity does not meet it.

At 14 years at solar minimum, natural decay from 513 km does not meet ISED's five-year limit, so EOSAT-1 must lower its orbit.

### 19.5.2 The disposal arcs

EOSAT-1's disposal design lowers the perigee from 513 km to 390 km with retrograde arcs of its iodine thruster, each centred on the apogee and moved with it as the Earth's oblateness turns the apsides (Table 19.3).

**Table 19.3** — EOSAT-1's disposal design.

| Quantity | Value | Source |
|---|---|---|
| Disposal orbit | Apogee about 513 km, perigee 390 km | subsystems/prop.yaml |
| Velocity change | 34.3 m/s impulsive, retrograde; 35.6 m/s as 20-minute arcs (arc efficiency 0.964) | Derived: circular speed at 513 km minus apogee speed of the 513 × 390 km orbit, reproduced by D5; arc loss from subsystems/prop.yaml |
| Arcs | About 460 of 0.078 m/s, one per orbit, over about 30 days; each about 20 min inside an 1800 s firing watchdog | NOM-014; subsystems/prop.yaml |
| Perigee during the campaign | 513 → about 470 after 10 days, 430 after 20 → 390 km | NOM-014 (arc plan, Step 1) |
| Residual lifetime | About 1.5 years at mean activity; about 4.2 years at solar minimum | subsystems/prop.yaml (same method as §19.5.1) |
| Sensitivity | About 3.6 km of perigee per m/s of retrograde velocity change | Derived: 123 km / 34.3 m/s |
| Reserve kept from mid-mission | At least 40 m/s (disposal plus 10 %), 170 h of firing life and 500 firings | subsystems/prop.yaml; NOM-014 |
| Total capability at beginning of life | About 354 m/s ideal on the full iodine load | number log (Mass and propulsion) |

Four operational consequences follow.

- **The margin is about 16 %, at solar minimum.** A residual lifetime of 4.2 years is 16 % below the five-year limit, which leaves little room. The configuration notes that 5.0 years at solar minimum would need a perigee of 405 km, or 30.1 m/s; the plan adds margin by going lower.
- **The model uncertainty is larger than the margin.** With the NRLMSIS flux held at 70, the residual lifetime from a 390 km perigee is 7.2 years. A 360 km perigee would meet five years even under that bound and fits the iodine budget (44.4 m/s as arcs, about 113 more arcs and 7.5 more days), but the configuration keeps 390 km. The disposal report must therefore state the method and the solar-activity assumption, and EOL-003 asks flight dynamics to give both the mean and the solar-minimum figure.
- **Every arc is a manoeuvre.** Each of the about 460 arcs is armed, executed and verified like any orbit manoeuvre, with the same interlocks, aborts and two-step commanding (Chapter 6 §6.8.4; Chapter 9); the ground loads each day's arcs as time-tagged sequences and checks them once a day. An arc that aborts leaves its partial velocity change in the orbit, and flight dynamics re-plans the rest from the new orbit.
- **If propulsion fails, the team still passivates.** A spacecraft that cannot lower its orbit decays naturally in about 5 years at mean activity and 14 at solar minimum. The team safes the propulsion (NOM-014 Step 7), passivates the spacecraft with the cards of §19.9 and reports the non-compliance; a propulsion anomaly late in the mission (CTG-028) is therefore also a disposal question.

*[Source: subsystems/prop.yaml; procedures/nominal/eol_disposal.md (NOM-014) deviations; card NOM-014]*

<!-- FIG: Two panels. Left: perigee altitude over the about 30-day arc campaign, 513 → about 470 → 430 → 390 km, with the apogee held at about 513 km as a horizontal dashed line. Right: residual lifetime (years, log scale) for three cases — natural decay from 513 km and the 513 × 390 km disposal orbit — each shown at mean solar activity and at solar minimum (5.0 and 14.2 years; 1.5 and 4.2 years), with the five-year ISED limit as a horizontal red line and the 25-year IADC ceiling as a grey line; an error whisker on the disposal-orbit bar reaching 7.2 years labelled "sustained F10.7 = 70 (upper bound)". Data: Table 19.3; subsystems/prop.yaml. House style. -->

![Figure 19.2](figures/out/fig_b2_19_2_disposal.png)

**Figure 19.2** — EOSAT-1's disposal: the perigee during the arc campaign, and the residual lifetime before and after disposal against the five-year and 25-year limits.

---

## 19.6 Passivation

Passivation removes every store of energy that could break the spacecraft apart after the team has stopped watching it. On a small spacecraft the list is short, but each item has its own action, its own verification and, often, a residue that cannot be removed. Table 19.4 is EOSAT-1's list.

**Table 19.4** — EOSAT-1's stores of energy at end of life, how each is made safe, and what is left.

| Store | Action | Card and step | Verified by | Residue |
|---|---|---|---|---|
| Propellant | Left on board as solid iodine in the unheated reservoir; expelling it would take more than 1000 h of firing | NOM-014 Step 6 | Iodine mass recorded | About 300 g of solid iodine, with no pressure and no stored energy |
| Propulsion arming | Disarmed; reservoir heater off; ground inhibit latched; propulsion line off, so the reservoir cannot be heated again | NOM-014 Step 7 | Propulsion state safe; inhibit flag set; line off | None |
| On-board automation | Schedule disabled and emptied; on-board procedures stopped | EOL-001 Step 1 | Schedule and procedure status reports | None |
| On-board autonomy | On-board monitoring disabled; the two event-actions that act on the radio disabled | EOL-001 Step 2 | Event-action definitions report | Event-triggered rules that only switch things off or disarm remain |
| Reaction wheels | Automatic momentum management off; all wheels spun down; attitude control and its power line off | EOL-001 Step 4 | Total momentum near zero; line off | None; the spacecraft is now uncontrolled |
| Battery | Charge regulator off, so the arrays can no longer charge it; it discharges through the loads that remain | EOL-001 Step 5 | Charge current zero in sunlight; state of charge falling | The battery cannot be disconnected; it ends discharged but still connected |
| Transmitters | S-band amplifier and transmitter off, then the UHF beacon | EOL-002 Steps 2–4 | Carrier loss; beacon report; then loss of the beacon | Receiver and computer remain powered until the battery is exhausted |

*[Source: cards NOM-014 Steps 6–7 (procedures/nominal/eol_disposal.md Steps 8–9, revision 2.0); commands/tc_catalog.yaml; subsystems/ttc.yaml (beacon on the non-switchable receiver line); cards EOL-001, EOL-002]*

Two items in the table deserve a closer look.

**Autonomy comes before loads.** A load switched off from the ground stays off only if nothing on board switches it on again. EOSAT-1 has three things that could: a time-tagged schedule, an on-board control procedure still running, and event-action rules. Two of the rules matter in particular: one raises the transmitter power when the uplink lock drops and returns; the other switches to the other transponder every 24 hours without an accepted telecommand, which after the last command of the mission is exactly the state the spacecraft will be in. EOL-001 therefore disables automation and those rules first, and switches off the whole on-board monitoring service, which also disarms every rule that a monitor triggers, before it touches any load. §19.9 shows how it follows the disposal burns.

**The battery is the residue that matters.** Neither the IADC guidelines nor ISO 24113 can make a battery that has no disconnect switch go away. What EOSAT-1 can do is what the IADC guidelines ask: deactivate the charging line, so that the battery discharges and stays discharged. With the arrays unable to recharge it, the remaining loads (the computer at 6 W, the receiver at 1.5 W, the transmitter while keyed, and the battery and computer heaters when their thermostats call) empty it within hours. Whether the battery should have had a disconnect switch is a design question for the next spacecraft rather than an operations one; *Concurrent Spacecraft Design* Chapter 3 §3.6 raises it at design time.

*[Source: monitoring/s19_rules.yaml (uplink-dropout and command-loss rules); number log (Unit powers: OBC 6 W, S-band receiver 1.5 W, S-band transmitter 5 W, battery heater 8 W, OBC heater 4 W); IADC-02-01 Rev. 4 §5.2.1(2)]*

---

## 19.7 Ending emissions

The last commands of a mission switch off its transmitters, and their order follows from what can still be verified and from what must not be sent afterwards.

**Verify every step you can.** EOSAT-1 has two independent downlinks: the S-band chain and the UHF beacon. The beacon's 30-second report carries the S-band power amplifier's state and the battery's charge. So EOL-002 switches the S-band off first: the power amplifier, then the transmitter itself as a second, independent inhibit. The station sees the S-band carrier disappear, and the next beacon report confirms that the amplifier is off. Only then is the beacon switched off, as the last command. Its verification is the absence of the next beacon packet, and after that nothing can be verified at all.

**Send nothing afterwards.** The receiver and the computer stay powered until the battery is exhausted, so a stray command could still be accepted. On EOSAT-1 any accepted telecommand energises the S-band transmitter line for 300 s; with the power amplifier off the downlink cannot radiate, but the rule that nothing is sent after the last command protects the silence the team has just verified. The FD and the Mission Manager agree the rule before the pass, and it is written into the card.

*[Source: simulation.yaml ttc.auto_tx_hold_s (300 s); telemetry/hk_structures.yaml (beacon report contents, 30 s); commands/tc_catalog.yaml (TTC_PA_OFF, EPS_TRANSPONDER_TX, TTC_BEACON_TX_OFF)]*

After the last command, the team listens on both bands at the next two scheduled passes and sends nothing. If a carrier is heard, the team still sends nothing: the FD and the Mission Manager decide what to do, and the reception goes into the disposal report. A spacecraft whose arrays can still power its bus may wake when the Sun returns; the IARU guidance that a transmitter must not be re-enabled by a power reset exists for exactly this case, and it is a requirement on the design, which the operations team can only check.

The beacon belongs to the FDIR / Systems console rather than to TT&C, because it is the spacecraft's last independent downlink and switching it off is a platform-survival decision (Chapter 4 §4.3.1). EOL-002 keeps that allocation: TT&C leads the card, and Systems sends the last command.

---

## 19.8 Reporting and close-out

When the spacecraft is silent the work is not finished. EOL-003, a ground-only card, carries the reporting and the close-out.

- **The record.** The FD logs the decommissioning date and the time of the last emission, which start the 60-day clock for ISED's final report.
- **The final orbit.** Flight dynamics fits the last orbit and predicts the residual lifetime at mean activity and at solar minimum, stating the method (§19.5).
- **The notifications.** The space situational awareness provider is told that operations have ended and the spacecraft can no longer manoeuvre. ISED receives the final debris-mitigation report within 60 calendar days: the disposal manoeuvres, the iodine left on board, the state of passivation of the battery, wheels and iodine reservoir, the end of emissions, the predicted re-entry and any residual risk. The remote-sensing authority already holds the notice of discontinued operation; the team confirms it.
- **The archive.** Telemetry, the operations log, the cards with their redlines, the anomaly records and the disposal report go to the mission archive, with a named owner. Chapter 11 §11.7 explains why the lessons in that archive are written for the next team.
- **The long tail.** Re-entry comes years later, after the team has moved on. The card names an owner who reviews the decay prediction at least once a year and, after re-entry, notifies ISED of the removal and gives the national registry the date for the United Nations register.

The long tail is the part most often forgotten. A mission close-out review (Chapter 12 §12.3) that closes the archive without naming who will send the removal notice in four years has not closed the mission.

---

## 19.9 The end-of-life cards

EOSAT-1's end of life is flown with four cards, printed below in flight order.

- **NOM-014, End-of-Life Disposal Burns**, is the simulator's disposal procedure. It is a nominal card, because it is planned from the first day of the mission, and it is printed here rather than with the routine cards of Chapter 16 because it begins the end-of-life chain. It checks the propulsion and confirms the 1800 s firing watchdog, warms the iodine reservoir before every arc, flies the about 460 retrograde arcs of Table 19.3 from an inertial hold over about 30 days, confirms the disposal orbit from one orbit of GPS data, records the iodine left on board, and ends by making the propulsion safe: disarmed, heater off, ground inhibit latched and line off. Its next card is EOL-001. Its precondition, at least 40 m/s of velocity change with 170 h of firing life, is the reserve the manoeuvre planning card protects throughout the mission (Chapter 16 §16.4.4).
- **EOL-001, Passivation of On-Board Autonomy and Stored Energy**, follows the propulsion safing. It disables on-board automation and the radio event-actions before any load is touched (§19.6), then switches off the payload and cooler lines, spins the wheels down, switches attitude control and its power line off, and opens the battery charge path. Its last step starts a clock: EOL-002 follows in the same pass or the next.
- **EOL-002, Final Transmitter Shut-Down**, ends the emissions in the verifiable order of §19.7 and closes with two listening passes.
- **EOL-003, Disposal Reporting and Close-Out**, is the ground-only card of §19.8.

The split between NOM-014 and the EOL cards follows the kind of work. The burns are flown by propulsion and flight dynamics over a day or more and need a working thruster; passivation and shut-down are platform work done in one or two passes, and they must happen even when no burn is possible. A spacecraft whose propulsion has failed therefore skips the burns, safes what it can of the propulsion and goes straight to EOL-001.

<!-- FIG: Card chain for end of life, left to right: NOM-014 (Steps 1–7: watchdog, warm-up, about 460 arcs, disposal orbit confirmed, iodine recorded, propulsion safed) → EOL-001 (autonomy off, loads off, wheels stopped, charge path open) → EOL-002 (S-band off, beacon off, two listening passes) → EOL-003 (reports, archive, tracking to re-entry). A dashed bypass arrow from "Propulsion unusable (CTG-028)" directly to EOL-001 labelled "natural decay; report non-compliance". Under each card: lead console and duration (NOM-014 PROP, about 30 days; EOL-001 SYS, 1–2 passes; EOL-002 TT&C, 1 pass + 2 listening; EOL-003 FD, 60 days + until re-entry). House style. -->

![Figure 19.3](figures/out/fig_b2_19_3_eol_chain.png)

**Figure 19.3** — The end-of-life card chain, with the bypass used when the spacecraft can no longer lower its orbit.

*[Source: cards NOM-014, EOL-001, EOL-002, EOL-003 (next-card fields)]*

{{card NOM-014}}

{{card EOL-001}}

{{card EOL-002}}

{{card EOL-003}}

---

## 19.10 Two cases from public reports

**ERS-2, 2011: a disposal done well.** ESA ended the operations of its ERS-2 Earth-observation satellite on 5 September 2011, with a final command at 13:16 GMT. In July and August controllers at ESA's operations centre had carried out 66 manoeuvres, lowering the satellite's average altitude from 785 km to about 573 km, where drag was expected to bring it down within about 15 years, inside the 25-year guideline of the time. From 26 August, thruster firings used up almost all the remaining fuel. The batteries were disconnected, the transmitters switched off, and the pressurised systems emptied or made safe.

**For operations:** the disposal was a campaign of many small, verified manoeuvres rather than one large burn; and passivation covered every store of energy, in an order that ended with the transmitters.

*[Source: ESA, "ERS satellite missions complete after 20 years", 12 September 2011]*

**Envisat, 2012: a spacecraft that died before its disposal.** ESA lost contact with its Earth-observation satellite Envisat on 8 April 2012, weeks after its tenth anniversary in orbit and at twice its planned lifetime. A month of attempts from a network of ground stations brought no response, and ESA declared the end of the mission on 9 May. Among the possible causes ESA named the loss of a power regulator, or a short circuit that triggered safe mode followed by a second anomaly during the transition. Envisat had been launched to about 780 km and lowered slightly in 2010 to keep a reserve for collision avoidance; ESA had explained that lowering it for re-entry within 25 years was never an option, because of its design and its limited fuel. It remains in orbit, out of contact.

**For operations:** an end-of-life campaign can only be flown by a spacecraft that is still alive. Every year of extended operations is a year in which an unexpected failure can take away the disposal. For that reason ISO 24113 now asks for the disposal capability to be reassessed before a mission is extended (§19.3), and EOSAT-1 reserves its disposal propellant from mid-mission.

*[Source: ESA, "ESA declares end of mission for Envisat", press release 15-2012, 9 May 2012; ESA, "Focus on space debris: Envisat", 11 October 2012]*

---

## Summary

| Topic | Key takeaway |
|---|---|
| Emergency | Waiting is a risk: FD direct control, emergency team called in, every station requested, Mission Manager informed; handed back deliberately once stable |
| EMG cards | EMG-001 master card on two or more indicators; EMG-002 power (SoC below 10 %); EMG-003 commanded reboot; EMG-004 loss of communication, gates at 12, 24 and 48 h, 30-day listening; EMG-005 tumbling above 2°/s; EMG-006 runaway heater |
| End-of-life decision | Mission complete, fuel depleted or unrecoverable anomaly (ISED's definition); for EOSAT-1, the 40 m/s, 170 h and 500-firing reserve; reassess disposal capability before any extension |
| Canadian rules | ISED: de-orbit within five years of end of operational life, 90 % probability, notice 6 months before, final report within 60 days, removal notice; remote-sensing licence: disposal plan, notice of discontinuation, 21-day failure report |
| International | IADC Rev. 4: 25-year ceiling, passivation list; ISO 24113: passivate, dispose, plan, reassess before extending; Radio Regulations 22.1: cessation by telecommand; Registration Convention Art. IV(3) |
| EOSAT-1 disposal | Natural decay 5.0 years (mean) and 14.2 years (solar minimum) from 513 km: not compliant. About 460 arcs over 30 days, 35.6 m/s (34.3 m/s impulsive), perigee 390 km: 1.5 and 4.2 years. Model spread up to 7.2 years: state the assumption |
| Passivation | Autonomy before loads; propulsion safed with the solid iodine left unheated, wheels stopped, battery charge path opened; residues reported |
| Emissions | S-band first, verified by the beacon; beacon last; nothing sent afterwards; two listening passes |
| Close-out | Final report in 60 days; SSA provider, licensing and registry authorities informed; archive closed; an owner tracks to re-entry |
| Cases | ERS-2: many verified manoeuvres, full passivation; Envisat: lost before disposal |

---

## Problems

1. **Emergency or not.** At acquisition, EOSAT-1's beacon shows a state of charge of 12 %, the computer in its application software, and no reboots; the S-band is silent. Is this an emergency? Which card do you enter, and which indicators of EMG-001's trigger list are met?

2. **Handback.** Write the FD's loop calls for handing control back to the console leads at the end of EMG-005, and the log entry that goes with them. What must be true before the handback, and what does the team do for the next three orbits?

3. **EMG-004 timeline.** Contact is lost at 10:00 UTC. Using the gates of EMG-004 and EOSAT-1's command-loss timer, draw the timeline for the next 72 hours: when the team blind-commands, when it concentrates its listening, and when the spacecraft switches transponder.

4. **Natural decay.** Using the circular-orbit decay equation $\mathrm{d}a/\mathrm{d}t = -\rho \sqrt{\mu a}/B$ with $B$ = 77.9 kg/m² and an exponential atmosphere, estimate EOSAT-1's lifetime from 513 km at mean solar activity. Compare your answer with the 5.0 years of §19.5.1, then repeat with the density multiplied by 0.35. Which assumptions dominate the result?

5. **Disposal margin.** Using the sensitivity of Table 19.3, how much perigee is lost if the disposal campaign ends with only 30 m/s achieved? Would the spacecraft still meet five years at solar minimum? What does the disposal report say?

6. **Passivation order.** A colleague proposes to open the battery charge path first in EOL-001, "because it takes longest". Explain what could go wrong, with reference to Table 17.6 of Chapter 17 and the remaining loads of §19.6.

7. **Verify the last steps.** Suppose EOSAT-1 had no UHF beacon. Rewrite the order of EOL-002 so that as many steps as possible are still verified, and state which step becomes the last verifiable one.

8. **Regulatory report.** Draft the outline of the final debris-mitigation report to ISED for EOSAT-1, with one line per heading, using the data that NOM-014, EOL-001 and EOL-002 record.

9. **Envisat.** Read ESA's "Focus on space debris: Envisat" (reference 12). Using the timeline of Figure 19.1, identify the latest point at which a disposal decision for a spacecraft like Envisat could still have reduced its orbital lifetime, and what it would have cost the mission.

---

## References

1. ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* (SMSE-009-26), Innovation, Science and Economic Development Canada, April 2026, Decisions D4, D5, D10, D11, D19, paragraph 99 and Annex. [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486)
2. ISED, *N2 – Space Station Licences* (conditions of licence), Innovation, Science and Economic Development Canada, modified 24 April 2026, sections 15 and 19.3. [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372)
3. Government of Canada, *Remote Sensing Space Systems Regulations* (SOR/2007-66), sections 12 and 23 and Schedule 1. [https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html](https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html)
4. ISO, *Space systems — Space debris mitigation requirements* (ISO 24113:2023), 4th edition, May 2023. [https://www.iso.org/standard/83494.html](https://www.iso.org/standard/83494.html)
5. IADC, *IADC Space Debris Mitigation Guidelines* (IADC-02-01 Rev. 4), Inter-Agency Space Debris Coordination Committee, 16 January 2025, reproduced as UN document A/AC.105/C.1/2025/CRP.9. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
6. IARU, *Controlling Space Station Transmitters*, Rev. 27, International Amateur Radio Union, 27 August 2010 (quotes ITU Radio Regulations No. 22.1). [https://www.iaru.org/wp-content/uploads/2019/12/controllingsatellites_v27.pdf](https://www.iaru.org/wp-content/uploads/2019/12/controllingsatellites_v27.pdf)
7. United Nations, *Convention on Registration of Objects Launched into Outer Space*, 1975, Article IV. [https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/registration-convention.html](https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/registration-convention.html)
8. Vallado, D. A., *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013, exponential atmosphere table (the density model of EOSAT-1's decay estimate, cited in subsystems/prop.yaml as Table 8-4). Further reading (not open access).
9. ESA, "ERS satellite missions complete after 20 years", European Space Agency, 12 September 2011. [https://www.esa.int/Enabling_Support/Operations/ERS_satellite_missions_complete_after_20_years](https://www.esa.int/Enabling_Support/Operations/ERS_satellite_missions_complete_after_20_years)
10. ESA, "ESA declares end of mission for Envisat", press release N° 15-2012, 9 May 2012. [https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat](https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat)
11. NASA, "NASA Establishes Contact With STEREO Mission", NASA Goddard Space Flight Center, 22 August 2016. [https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission](https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission)
12. ESA, "Focus on space debris: Envisat", European Space Agency, 11 October 2012. [https://esa.int/Applications/Observing_the_Earth/Envisat/Focus_on_space_debris_Envisat](https://esa.int/Applications/Observing_the_Earth/Envisat/Focus_on_space_debris_Envisat)
13. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapter 3.

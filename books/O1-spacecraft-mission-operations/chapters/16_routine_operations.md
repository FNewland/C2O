# Chapter 16 — Routine Operations

> **Recommended background.** This chapter assumes the planning cycle of Chapter 8, the orbit, pass and manoeuvre products of Chapter 9, the station and link operations of Chapter 10, the archive and trending of Chapter 11, and the voice loops and handover of Chapter 5. It starts from the state that the commissioning closure card leaves (Chapter 15). The operator calculations use the EOSAT-1 configuration values of the number log; the arithmetic is reproduced by the script published with the book's sources. The link sanity check stays at operations level; *Signals from Orbit* derives the link budget.

Routine operations are what the spacecraft was built for. After a few days of LEOP and a few weeks of commissioning, EOSAT-1 settles into years of the same day repeated: about fifty passes, fifteen eclipses, a few images, a few dumps, a momentum dump now and then, a clock check, a health review, a handover. The danger of routine is that it becomes inattentive, and the purpose of the cards and calculations in this chapter is to keep it attentive at low cost. The chapter describes what routine operations must deliver and how they are measured, the shape of the routine day and the routine pass, the six calculations an operator uses to check that what the plan and the displays say is believable, and the fourteen nominal cards (from pass start-up to the end-of-life disposal) with the reasons behind each.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the objectives and the routine state of EOSAT-1 in phase 6, and the measures by which routine operations are judged
2. Lay out a routine pass from briefing to debrief and assign each part to its card
3. Perform the six operator calculations (pass timing, eclipse-exit state of charge, pointing-error RSS, delayed-telemetry gap, link sanity check and desaturation scheduling) and recognise an answer that cannot be right
4. Compute the effect of a manoeuvre on pass times and the velocity change needed for a small along-track displacement
5. Explain the purpose and principal decision of each of the fourteen nominal cards
6. Decide which routine activities can be automated and which must keep a person in the loop

---

## 16.1 What routine operations are for

### 16.1.1 Objectives and measures

Routine operations have two objectives that pull against each other. The first is to deliver the mission: images acquired over the requested targets and brought down to the ground, at the planned rate. The second is to keep the spacecraft able to go on delivering it: healthy, in its orbit, with its consumables managed and its trends understood. A team that images at every opportunity and never desaturates the wheels will lose fine pointing; a team that protects every margin and images once a week has built an expensive way of watching housekeeping.

The phase is judged by measures reviewed at regular intervals against the plan (Chapter 11):

- **Data return.** Images requested, acquired and delivered; latency from acquisition to delivery.
- **Availability.** Fraction of time in the nominal mode; time lost to safe modes and anomalies.
- **Health and trends.** Margins in power, thermal, momentum, propellant and storage; trends against the commissioning baselines.
- **Orbit.** Altitude against the maintenance band; conjunctions screened and acted on; propellant remaining against the disposal reserve.
- **Operations.** Anomalies open and closed; procedure changes; refused commands; cost in staff hours per pass.

The last measure is the one that makes routine operations different from LEOP. Operators reduce staffing once a mission is routine, and the large commercial constellations run most passes with nobody watching (Chapter 4 §4.5.4). That is only safe if the routine activities are reliable enough to be executed by the plan and checked afterwards, which is what the nominal cards and the calculations of this chapter are for.

### 16.1.2 The routine state

The commissioning closure card (COM-013) leaves the spacecraft in the state from which every routine day starts:

- mission phase 6, with the phase-gated fault protection armed and the propulsion permitted to arm;
- the attitude control in its nominal mode, pointing the payload at nadir on four reaction wheels, with the star tracker in the loop and the gyros calibrated;
- the payload in standby with the cooler off (the cooler runs only to prepare for imaging and during it);
- the downlink on the routine rung, 16 kbit/s, with the high-rate downlink mode released;
- the on-board computer in its nominal mode, with no latches, sessions or gates left open.

Every nominal card starts from this state or from a named variation of it, and every nominal card returns to it. When a card ends, the high rate is released, the payload is back in standby, and the attitude control is back in its commanded mode. A card that leaves something open leaves a trap for the next card.

---

## 16.2 The routine day and the routine pass

### 16.2.1 A day in numbers

EOSAT-1's routine day is set by its orbit and its five stations.

**Table 16.1** — EOSAT-1's routine day in numbers.

| Quantity | Value | Source |
|---|---|---|
| Orbits per day; period | 15.24; 94.5 min | TLE mean motion |
| Passes per day, five stations | 51.5 (42.5 of them reaching 10° elevation) | Propagated, 48 h from the epoch |
| Pass duration | mean 7.5 min; longest 9.5 min; shortest 1.8 min | Propagated |
| Gap between contacts | median 33 min; longest 79 min | Propagated |
| Eclipses per day; length | 15; 33–35 min (every orbit, all year) | Chapter 9 §9.3.3; power analysis over a year |
| Housekeeping stream on the channel | about 1.6 kbit/s (under 10 % of the routine rung) | Simulator configuration |
| One image at the high rate | 262 s of channel time (328 s with the planner's protocol allowance) | Image size and high-rate rung |

*[Source: number log (Orbit, Contacts, TM rate ladder); scripts/D4_calc.py §B, §G; Chapter 8 §8.3.4]*

Two features of the table shape every routine day. First, contacts are frequent but short: the spacecraft is rarely more than an hour from a station, but no pass lasts ten minutes, and only passes that clear 10° may carry an image dump, because the high rate is used only above 10° by the ground's rule. Second, eclipses are on every orbit. There is no eclipse-free season for EOSAT-1's mid-morning orbit, so the power and thermal checks of the eclipse transition are part of every day rather than a seasonal campaign.

### 16.2.2 The daily cycle

The daily planning cycle is described in Chapter 8 §8.7: review the night's passes, receive new flight dynamics products, build and check the next day's plan, approve it, uplink and verify it on a worked pass, execute, report and hand over. This chapter is about what happens at the console inside that cycle.

### 16.2.3 The routine pass

A routine pass follows the same pattern whether it carries a dump, an upload or only a health check. Table 16.2 sets out the pattern with the card that carries each part.

**Table 16.2** — The routine pass, from briefing to debrief.

| Time | Activity | Card |
|---|---|---|
| AOS − 30 to −10 min | Pre-pass briefing: the six checks of §16.3.10; the pass plan; open anomalies | — |
| AOS − 10 min | Station ready; prediction age checked; antenna pre-positioned | NOM-001 preconditions |
| AOS | Lock; link and housekeeping checks; the readiness poll | NOM-001 |
| AOS + 1 to 2 min | Health review against limits and trends | NOM-009 |
| Main part of the pass | The planned activity: dump, upload, configuration change | NOM-003, NOM-011, NOM-005, NOM-006, NOM-008, and others |
| LOS − 1 min | High rate released; configuration back to routine; log entry | The activity card's end state |
| LOS to LOS + 15 min | Pass report; anomaly tickets; next-pass preparation | — |
| Shift boundary | Handover | NOM-012 |

Imaging, momentum dumps and eclipse transitions usually happen out of contact, from the time-tagged schedule. Their cards are flown when the activity is commanded live, and their checks are applied to the stored telemetry when it is not.

Many routine passes are not worked at all. A pass that carries only a scheduled dump and housekeeping can be run by the automation, with software comparing the telemetry with the expected values and calling a person only when they disagree (Chapter 8 §8.4.4). The cards still apply: they are what the automation was written from, and they are what the on-call engineer flies when the automation stops.

---

## 16.3 Operator calculations

### 16.3.1 Why operators calculate

The planning tools, the flight dynamics products and the mission control system compute everything in this section more precisely than a person with a pencil. Operators still need to be able to do the arithmetic, for three reasons.

- **To recognise an impossible number.** A pass predicted to last twelve minutes, a dump scheduled at the high rate on a pass that never reaches 10°, an eclipse-exit state of charge of 40 % on a nominal day: each is a sign that something upstream is wrong, and an operator who knows the expected range sees it at a glance.
- **To know which term to chase.** When a pointing error or a link margin is wrong, the arithmetic says which contribution could have caused it.
- **To decide without the tool.** In an anomaly the tool may be unavailable or its inputs wrong. The Flight Director who can estimate the state of charge at the next eclipse exit from three numbers can decide whether to shed load now or after the pass.

Each calculation below gives the formula, a worked example with EOSAT-1's values, the range in which a correct answer falls, and what goes wrong if it is not checked.

### 16.3.2 Pass timing

For a circular orbit of altitude $h$ and a station with elevation mask $\varepsilon$, the Earth central half-angle of the station's visibility circle is

$$\lambda = \arccos\!\left(\frac{R_E\cos\varepsilon}{R_E+h}\right) - \varepsilon$$

and the longest possible pass, directly overhead, lasts

$$t_{max} = \frac{2\lambda}{360^\circ}\,T$$

where $T$ is the orbital period.

**Worked example.** EOSAT-1's mean motion of 15.24 revolutions a day gives $T = 5669$ s (94.5 min). With $R_E = 6371$ km, $h = 513$ km and the stations' 5° mask, $\lambda = 22.79^\circ - 5^\circ = 17.79^\circ$, and

$$t_{max} = \frac{35.57}{360} \times 5669 = 560\ \text{s} = 9.3\ \text{min}$$

Without the mask, horizon to horizon, the same formula gives 11.7 minutes. The full propagation, which includes the variation of altitude between 503 and 530 km round the orbit and the Earth's oblateness, gives a longest pass of 9.5 minutes over 48 hours and a mean of 7.5 minutes, because most passes are not overhead.

*[Source: scripts/D4_calc.py §A, §C; number log (Contacts)]*

**A real pass.** The propagator gives an Iqaluit pass on the epoch day, 20 August 2026, with AOS at 13:46:50 and LOS at 13:56:10 UTC: 9.3 minutes, closest approach at 13:51:25 (AOS + 4.6 min) at a peak elevation of 71.4° and a slant range of 537 km. The spacecraft is above 10° from 13:47:45 to 13:55:05, an arc of 7.3 minutes (440 s). The pass is in sunlight: the spacecraft left eclipse 40 minutes before AOS.

**Typical ranges and checks.** Before every briefing, check the schedule entry against four rules.

1. **AOS is in the future.** A schedule can be stale by an orbit.
2. **The peak elevation exceeds 10° if a dump is planned.** The margin closes at 5° (§16.3.8); the 10° rule is a ground policy for the high rate, and a pass that never reaches it carries no image.
3. **The duration is in family.** Seven to nine and a half minutes for a good pass, a few minutes for a grazing one. A predicted duration above about 9.5 minutes is impossible at this altitude and mask, and means the prediction is wrong.
4. **The prediction is fresh.** The pass start-up card requires a trajectory prediction less than four hours old.

**What fits.** The arc above 10° is the budget for the high rate. One image needs 262 s of channel time, or 328 s with the planner's 20 % protocol allowance; it fits in the 440 s arc of the example pass with nearly two minutes to spare, after the start-up poll. Two images do not. At the routine rate an image would need more than half an hour, longer than any pass, so imagery cannot come down at the routine rate at all. Chapter 8 §8.4.3 works a dump through a pass plan.

### 16.3.3 Light time and Doppler, in passing

The station handles light time and Doppler, but the operator should know their size. The one-way light time is under 2 ms at closest approach on a high pass and about 7 ms at the 5° mask (2111 km), negligible for every operational purpose except the clock set, where the card includes it as a habit (Chapter 14 §14.3.7). The Doppler shift reaches about ±52 kHz on the 2200 MHz downlink on a high pass (Chapter 9 §9.3.1); a station that loses lock at closest approach on a high pass may simply be failing to follow the fastest Doppler change.

*[Source: scripts/D4_calc.py §C; Chapter 9 §9.3.1]*

### 16.3.4 Manoeuvres and pass times

A manoeuvre changes the orbit, and every prediction made before it is wrong afterwards. The size of the change is simple to estimate. For a small velocity change $\Delta v$ along the direction of flight on a near-circular orbit of semi-major axis $a$ and speed $v$,

$$\Delta a = \frac{2a\,\Delta v}{v}, \qquad \Delta T = \frac{3}{2}\,T\,\frac{\Delta a}{a}$$

**Worked example.** With $a = 6872$ km and $v = 7.616$ km/s, a prograde burn of 1 m/s raises the semi-major axis by 1.80 km and lengthens the period by 2.23 s. After 24 hours, 15.24 orbits, the spacecraft reaches a given point about **34 s later** than the old prediction said. A check with the simulator's own propagator, which applies the burn and refits the orbit, moves an Iqaluit AOS about a day later by 35 s.

*[Source: scripts/D4_calc.py §D]*

The direction matters, and it is easy to get wrong. A prograde burn raises the orbit and lengthens the period, so the spacecraft arrives *later*; a retrograde burn makes it arrive earlier. A pass prediction or a time-tagged dump that is not re-timed after a burn is late or early by tens of seconds after a day and by minutes after a week. The manoeuvre execution card (NOM-013) therefore ends with an orbit determination, and planning re-times everything after a burn (Chapter 9 §9.5.2).

The same relation sizes a small phasing burn. A tangential velocity change makes the spacecraft drift along its track, relative to where it would have been, by about $3\,\Delta v\,t$ after a time $t$. To be 500 m along the track from a predicted close approach, the required change is:

**Table 16.3** — Velocity change for a 500 m along-track displacement, by lead time.

| Lead time | $\Delta v$ | Firing time at 0.80 mN (12.378 kg) |
|---|---|---|
| 1 orbit (94.5 min) | 29.4 mm/s | 7.6 min |
| 2 orbits | 14.7 mm/s | 3.8 min |
| 3 orbits | 9.8 mm/s | 2.5 min |

*[Source: scripts/D4_calc.py §D; subsystems/prop.yaml thrust_n; number log wet mass]*

The earlier the burn, the smaller it is: three orbits of lead time cost a third of the velocity of one, and conjunction response rests on this arithmetic (Chapter 9 §9.6). For routine maintenance, each metre per second costs about 4.3 h of firing, flown as 20-minute arcs of 0.078 m/s, one per orbit.

### 16.3.5 Eclipse-exit state of charge

During eclipse the arrays generate nothing and the battery supplies the whole load. The state of charge at eclipse exit is

$$SoC_{exit} = SoC_{entry} - \frac{P\,t_{ecl}}{E_{bat}} \times 100\,\%$$

with $P$ the load in eclipse (W), $t_{ecl}$ the eclipse length (h) and $E_{bat}$ the battery energy (Wh). Using the orbit-average load for $P$ is a reasonable first estimate on a nominal day; a planned activity in eclipse adds its own power.

**Worked example.** EOSAT-1's battery stores 100 Wh. The nominal profile's orbit-average load is 22.9 W, and the longest eclipse of the year is 35.2 min (0.587 h). From an entry state of charge of 85 %:

$$SoC_{exit} = 85\,\% - \frac{22.9 \times 0.587}{100} \times 100\,\%
= 85\,\% - 13.4\,\% = 71.6\,\%$$

That is about 0.38 % per minute of eclipse. On the battery's open-circuit curve, which runs linearly from 24.0 V empty to 33.6 V full, 71.6 % corresponds to about 30.9 V.

*[Source: subsystems/eps.yaml battery; number log (Power profiles, eclipse duration); scripts/D4_calc.py §E]*

**Table 16.4** — Eclipse-exit state of charge from 85 % entry, for the longest eclipse (35.2 min), by load profile.

| Profile | Load | Energy in eclipse | Exit state of charge | Open-circuit voltage |
|---|---|---|---|---|
| Nominal | 22.9 W | 13.4 Wh | 71.6 % | 30.9 V |
| Nominal with imaging | 26.4 W | 15.5 Wh | 69.5 % | 30.7 V |
| Worst (fine pointing all orbit, cooler on, imaging in eclipse, high-rate dumps every pass) | 47.6 W | 27.9 Wh | 57.1 % | 29.5 V |

**Typical range.** On a nominal day, eclipse exit should fall in the high sixties to low seventies, a drop in the low teens. A drop much larger than that means the load is larger than planned (a forgotten cooler, a heater stuck on, a parasitic load) and is worth a ticket even if nothing has alarmed.

**What the number protects.** The bus protection ladder starts with the under-voltage flag and the first on-board load shed at 28.4 V, which on the linear curve is about 46 % state of charge, and EPS safe mode at 27.7 V, about 39 %. Working backwards, the lowest entry state of charge that still exits the longest eclipse above the under-voltage level on the nominal load is about 59 %. Besides discharging deeper, the worst profile generates less than it consumes over an orbit (45–47 W against 46–48 W), so each orbit starts lower than the last. Its power budget does not close, and the plan limits continuous imaging for that reason (Chapter 8 §8.3.3).

*[Source: simulation.yaml eps.bus_protection; scripts/D4_calc.py §E]*

### 16.3.6 Pointing-error RSS

Independent pointing errors combine as the root sum of squares:

$$\theta_{tot} = \sqrt{\theta_{noise}^2 + \theta_{bias}^2 + \theta_{align}^2 + \theta_{ctrl}^2}$$

EOSAT-1 computes its own total pointing error on board, from a knowledge term (how well it knows its attitude) and a control term (how well it holds it), and the imaging capture is refused unless the total is below 0.05°. The hand calculation is how the operator checks that the published number is believable, and which term to chase when it is not.

**Worked example (fine pointing, per axis, 3σ).**

**Table 16.5** — Pointing budget for EOSAT-1 in fine pointing.

| Term | Configuration value | 3σ, degrees | Share of the sum of squares |
|---|---|---|---|
| Star tracker noise, cross-boresight | 6″ (1σ) | 0.0050 | 5 % |
| Star tracker low-frequency bias | 3″ (1σ) | 0.0025 | 1 % |
| Tracker mounting misalignment | 15″ | 0.0042 | 4 % |
| Control error in fine pointing | 0.007° (1σ) | 0.0210 | 90 % |
| **Total (RSS)** | | **0.0221** | |

*[Source: subsystems/aocs.yaml star tracker block and control.modes.FINE_POINT.pointing_sigma_deg; scripts/D4_calc.py §F]*

The total, 0.022°, uses 44 % of the 0.05° capture gate. The knowledge terms together are 0.007°; the control term is 90 % of the sum. When the published total is too large, the console's first suspect is therefore the control loop (wheel speeds near a limit, a degraded wheel set, a disturbance) rather than the star tracker. If the knowledge term is the larger, something is wrong with the attitude estimate itself, and the estimator's health telemetry is the place to look.

**On the ground.** At 513 km, 0.022° is about 198 m, or six ground pixels at the imager's 33.4 m ground sample distance. At the 0.05° gate it would be 448 m, about thirteen pixels. The operator who knows this can answer the payload team's question "how far off can the image be?" without a tool.

### 16.3.7 Delayed-telemetry gap

Housekeeping that is not seen live is stored on board and retrieved later. Two calculations follow: how much is lost when the live stream has a gap, and how long the stored data takes to bring down.

**Packet arithmetic.** With all eleven housekeeping reports enabled at their configured periods (power every 1 s; attitude and attitude determination every 4 s; six reports every 8 s; beacon every 30 s; thermal every 60 s), the spacecraft generates 2.30 packets per second. A 90-second outage in the live stream therefore loses about 207 packets, of which 90 are power reports and one or two are thermal. The power report dominates the count, so a gap looks much wider in power data than in thermal data for the same outage.

**Sequence counts.** Each packet carries a 14-bit sequence count, kept per application process, that wraps at 16 384 (CCSDS 133.0-B-2 §4.1.3). A gap shows as a plateau in time followed by a jump in the count, and the jump is the number of packets lost. If all the housekeeping shares one packet stream, the count wraps after about two hours at 2.30 packets per second, so a count jump cannot by itself size a gap longer than that; the timestamps must be used.

**The store.** EOSAT-1's housekeeping store holds 18 000 packets, circular, which is 2.17 hours of the full stream. On the five-station network the longest gap between contacts, 79 minutes, produces about 10 900 packets, which fits. On the two-station network used for LEOP and commissioning, the longest gap, 147 minutes, would produce about 20 200 packets with every report enabled, more than the store holds; the oldest data would be overwritten before the next pass. In practice not every report is enabled during LEOP, but the arithmetic is worth doing for any network change, such as a station outage in routine operations.

**Playback.** One orbit of stored housekeeping is about 1.0 MB of packets, about 1.1 MB on the channel after coding and framing. At the high rate it comes down in 70 s; at the routine rate it needs 563 s, more than nine minutes, longer than an average pass. Stored housekeeping, like imagery, is therefore played back on passes that reach 10°.

*[Source: telemetry/hk_structures.yaml; mcs/pus_services.yaml s15 stores; simulation.yaml housekeeping and channel-occupancy comment; scripts/D4_calc.py §G]*

**Working rule.** When a gap appears: first check whether the link is down or merely delayed: is the packet count still rising, and is the frame lock still held? If the link is down, the link-loss card applies (CTG-003). If it is up, size the gap from the counts and timestamps; a few packets at the end of a pass are normal fade, tens in mid-pass mean the link degraded and the margin and error-rate trends should be read. Before calling a gap a link problem, check that the missing report was ever enabled, because a report nobody switched on leaves no gap. Finally, book the playback on a pass that clears 10°.

### 16.3.8 Link sanity check

The link margin is the difference between the energy per bit that reaches the station and the energy per bit the demodulator needs. In decibels:

$$M = EIRP + \frac{G}{T} + 228.6 - L_{fs} - L_{atm} - L_{pol} - L_{impl}
\qquad - 10\log_{10} R_b - \left[\left(\frac{E_b}{N_0}\right)_{req} - G_{code}\right]$$

where 228.6 dB is the negative of Boltzmann's constant in decibels, $L_{fs}$ is the free-space loss at the slant range, and $R_b$ the bit rate. The derivation belongs to *Signals from Orbit*; the operator needs the result, its size, and the few terms that move during operations.

**Worked example.** With the configured EOSAT-1 link budget (spacecraft EIRP 6.0 dBW: 3.0 dBW at the antenna port plus the 3 dBi patch; Iqaluit G/T 20.0 dB/K; losses 0.5, 0.3 and 2.0 dB; required $E_b/N_0$ 9.6 dB less 7.5 dB of coding gain at the routine rung and 6.0 dB at the high rung), at 30° elevation the slant range is 931 km, the free-space loss 158.7 dB, and the margin is about 49 dB at 16 kbit/s and about 38 dB at 128 kbit/s. At 5° elevation the range grows to 2111 km, adding 7.1 dB of path loss, and the low-elevation atmospheric loss and the station's G/T de-rating cost a little more; the worst case in the network, the high rung at Troll at 5°, still has about 26 dB.

*[Source: subsystems/ttc.yaml (eirp_dbw, sc_gain_dbi, losses, tm_rate_tiers, required_eb_n0_db, G/T de-rating); planning/ground_stations.yaml; scripts/D4_calc.py §H]*

**Table 16.6** — Configured downlink margin at Iqaluit by elevation and rung.

| Elevation | Slant range | Margin, routine rung (16 kbit/s) | Margin, high rung (128 kbit/s) |
|---|---|---|---|
| 30° | 931 km | 49.0 dB | 38.4 dB |
| 10° | 1726 km | 42.2 dB | 31.6 dB |
| 5° | 2111 km | 38.0 dB | 27.5 dB |

**What the numbers mean.** Two consequences matter at the console.

- **The thresholds on the cards are sanity thresholds.** The data downlink card holds if the margin is below 3 dB and stops the transfer below 2 dB. With tens of decibels expected, a reading anywhere near those thresholds means that something is broken (the spacecraft's transmitter power, its attitude, the station's antenna or receiver, or the model) rather than that the geometry is marginal. Treat a single-digit margin as an equipment alarm.
- **The steps between rungs are fixed.** Moving from the safe rung (1 kbit/s) to the routine rung (16 kbit/s) costs 12.0 dB, the rate ratio alone, because the coding is the same. Moving from the routine rung to the high rung costs 9.0 dB for the eight-fold rate plus 1.5 dB for the weaker coding, 10.5 dB in all. A measured step that differs much from these points to a configuration or modelling error rather than to the link itself.

**Working rule.** When TT&C reports a margin, compare it with the baseline measured in commissioning for the same station, rung and elevation (COM-006). A difference of one or two decibels is normal variation; more than about 3 dB deserves a diagnostic before LOS. Check the transmitter's commanded power and forward power first, then the attitude, then the station.

### 16.3.9 Momentum and desaturation scheduling

A reaction wheel stores angular momentum $H = I_w\,\omega$. Environmental torques add momentum continuously, the wheels absorb it by speeding up, and before a wheel reaches its speed limit the momentum must be dumped with the magnetorquers.

**Capacity.** Each EOSAT-1 wheel has a rotor inertia of $5.2 \times 10^{-5}$ kg·m² and a speed limit of 5500 rpm (576 rad/s), so it stores 0.030 N·m·s. In the four-wheel pyramid, the authority about the two transverse body axes is about 0.037 N·m·s and about the third axis 0.060 N·m·s.

**Accumulation.** The attitude configuration bounds the disturbance torques at about $4.5\times10^{-7}$ N·m for gravity gradient, $5\times10^{-7}$ N·m for the residual magnetic dipole, $2.3\times10^{-7}$ N·m for aerodynamic drag and $1.1\times10^{-7}$ N·m for solar pressure. Their root sum square, $7.2\times10^{-7}$ N·m, would fill one wheel from zero in

$$t_{sat} = \frac{H_{max}}{\tau} = \frac{0.030}{7.2\times10^{-7}} \approx 4.2\times10^{4}\ \text{s} = 11.6\ \text{h} \approx 7.3\ \text{orbits}$$

But most of the disturbance is cyclic and unwinds itself over an orbit; only the aerodynamic term is secular in the orbit frame, and on its own it would take about 36 hours, 23 orbits, to fill a wheel. Momentum therefore builds over a day rather than over an orbit. A wheel that climbs towards its threshold within one orbit is reporting a disturbance that has not been accounted for.

*[Source: subsystems/aocs.yaml reaction_wheels and disturbances; scripts/D4_calc.py §I]*

**Thresholds.** The momentum management card (NOM-007) calls a dump *required* when any wheel exceeds 4500 rpm (82 % of the limit) and *optional* when all are below 3000 rpm (55 %). The decision variable is the body momentum rather than any single wheel's speed, because a four-wheel pyramid can spin every wheel fast with no net momentum, and the card verifies the body momentum against the dump's deadband at the end.

**Duration.** A magnetic dump takes much longer than the instantaneous torque suggests. A magnetorquer can only produce torque perpendicular to the local magnetic field, so at any instant only the part of the stored momentum perpendicular to the field can be removed; the rest waits for the field direction to sweep through the spacecraft as it moves round the orbit. The attitude configuration records full dumps of 25 to 48 minutes on the model, and the on-board logic gives up after 3600 s (about two-thirds of an orbit) and reports the dump as ineffective rather than staying in the dump mode for ever. The planner books 30 minutes (between 20 and 60). Driving the magnetorquers harder does not help: it removes the perpendicular part faster and leaves the momentum locked along the field.

*[Source: subsystems/aocs.yaml magnetorquers.desaturation (timeout, deadband, measured durations); planning/activity_types.yaml momentum_desaturation]*

**Scheduling rules.**

1. **Schedule dumps in the plan.** A dump needs about half an orbit clear of imaging. The dump is refused in fine pointing and automatically inhibited while the payload is imaging, so that a dump can never pre-empt an acquisition; the plan must leave room for it.
2. **Prefer high latitudes.** Magnetic dumping depends on the strength and direction of the local field, which is stronger near the magnetic poles. Eclipse does not matter: solar pressure is the smallest disturbance.
3. **Do not command a mode afterwards.** The dump returns the attitude control to the mode it came from, and the spacecraft re-promotes itself to fine pointing if that was the commanded mode. Commanding the nominal mode at the end overwrites the ground's commanded mode and cancels the re-promotion.
4. **Do not abort a healthy dump early.** Wait for the on-board timeout unless a verification actually fails.

### 16.3.10 The pre-pass briefing

The six calculations come together in the briefing before a worked pass. The Flight Director wants six answers, each in a sentence, and the briefing should take two minutes when they are clean. Table 16.7 shows a briefing for the Iqaluit pass of §16.3.2. The values marked as examples are illustrative readings; the others come from the configuration.

**Table 16.7** — A pre-pass briefing for the Iqaluit pass of 20 August 2026, 13:46:50 UTC.

| Check | Call on the loop | Calculation |
|---|---|---|
| Pass | "Iqaluit AOS 13:46:50, TCA plus four-six, LOS 13:56:10, peak 71°, above ten degrees for seven-twenty. Prediction two hours old." | §16.3.2 |
| Power | "Out of eclipse at 13:06, forty minutes before AOS. State of charge at AOS 94 % (example); next eclipse after LOS; predicted exit above 80 %." | §16.3.5 |
| Pointing | "Total pointing 0.021° (example), inside the 0.05 gate; control term dominant, as expected." | §16.3.6 |
| Link | "Expect about 43 dB on the high rung at closest approach. Baseline from commissioning agrees within a dB." | §16.3.8 |
| Data | "One image queued: 328 s with allowance against 440 s above ten degrees. One dump only." | §16.3.2 |
| Momentum | "Highest wheel 3400 rpm (example), body momentum low; no dump needed this orbit; next dump booked on the polar arc two orbits out." | §16.3.9 |

If an answer is not clean, the briefing becomes a decision: defer the dump, shed load, re-time a schedule, call the anomaly. Either way, the decision is made before AOS.

---

## 16.4 The nominal cards

EOSAT-1 has fourteen nominal cards. Thirteen are printed below in their catalogue order, each after a short account of what it is for and the decision at its heart; the fourteenth, the disposal burns (NOM-014), is flown once at the end of the mission and is printed in Chapter 19 with the end-of-life cards that follow it. The accounts give the reasons for the steps, which are on the cards.

**Table 16.8** — The EOSAT-1 nominal cards. Call-signs as printed on the cards: FD, SYS (FDIR / Systems), EPS/TCS (Power & Thermal), FDYN (Flight Dynamics, AOCS), TT&C, PAY (Payload Operations), PROP (Propulsion).

| Card | Title | Lead | When |
|---|---|---|---|
| NOM-001 | Pass start-up | TT&C | Every worked pass |
| NOM-002 | Imaging session | PAY | Each planned acquisition |
| NOM-003 | Data downlink | TT&C | Passes above 10° with products on board |
| NOM-004 | Manoeuvre planning | FDYN | Drag make-up or collision avoidance |
| NOM-005 | Housekeeping configuration | SYS | Phase changes; special campaigns |
| NOM-006 | Software upload | SYS | As required, rarely |
| NOM-007 | Momentum management | FDYN | When wheel momentum requires |
| NOM-008 | Clock synchronisation | SYS | When the clock offset exceeds tolerance |
| NOM-009 | Routine health check | FD | Every contact |
| NOM-010 | Eclipse transition | EPS/TCS | Each eclipse during a critical activity, and as a check |
| NOM-011 | Data rate change | TT&C | Before and after each dump |
| NOM-012 | Shift handover | FD | Every shift change |
| NOM-013 | Manoeuvre execution | PROP | Each authorised burn |
| NOM-014 | End-of-life disposal burns (Chapter 19) | PROP | Once, at the end of the mission |

*[Source: procedures/procedure_index.yaml; card lead fields]*

### 16.4.1 Pass start-up (NOM-001)

Every worked pass begins with this card, and nothing else happens until it has ended with the Flight Director's readiness poll. The card confirms that the link is locked with margin, that each subsystem is in its expected state, that a full set of housekeeping has been collected and archived, and that the payload is in standby if the pass plan uses it. Chapter 5 §5.5.2 lists each position's GO condition.

The card's exits are what make it useful. A position that is not GO answers with the reason, and the card names where to go: an EPS in safe mode or a low state of charge to the EPS safe-mode card, an attitude control in its safe mode to the attitude anomaly card. The poll has defined exits, and it is the point at which the team agrees on the state before it changes it.

{{card NOM-001}}

### 16.4.2 Imaging session (NOM-002)

An acquisition needs four things at the same moment: the payload in imaging mode, the focal plane cooled and stable at its set-point, the attitude control in fine pointing with its total error inside the gate and its rates steady, and the target under the spacecraft. The card exists to assemble them in order and confirm each.

The cooler is the long-lead item. It is off in standby and needs about six and a half minutes to bring the focal plane to its set-point, so the card switches it on at least ten minutes before the window. Fine pointing has its own readiness check on board, which refuses entry until the tracker, the wheels, the estimator and the momentum are all within limits; the card asks for that check rather than commanding the mode blind. The payload refuses the capture itself unless fine pointing holds; that refusal is a protection working as designed.

While the payload is imaging, the attitude control inhibits automatic momentum dumps. The card's last step returns the payload to standby, which switches the cooler off, and the attitude control to its routine mode. Leaving fine pointing on would make the next momentum dump fail: the dump is refused in fine pointing.

{{card NOM-002}}

### 16.4.3 Data downlink (NOM-003)

The downlink card brings a catalogued image product to the ground and proves that it arrived intact. It raises the rate to the high rung, opens a large-data transfer of the product, walks its segments down, compares the checksum of the reassembled product with the one the spacecraft reported, and releases the high rate before LOS. Chapter 7 §7.7.5 uses it as the example of a nominal card.

The high rung has to be earned. On board it needs the antenna deployed (done once, in commissioning) and the downlink mode set; on the ground it is used only above 10°. The card's hold before the transfer is the point at which the team confirms all three and the margin. Its branch during the transfer is the margin falling below 2 dB, at which the transfer stops cleanly rather than corrupting the product. The product stays on board until the ground has confirmed it; the card that downlinks does not delete.

{{card NOM-003}}

### 16.4.4 Manoeuvre planning (NOM-004)

Manoeuvres are planned on one card and flown on another, because they have different authorities and different timescales. NOM-004 is the planning half: flight dynamics designs the burn (velocity change, direction, epoch, predicted orbit and pass shifts, §16.3.4); the propulsion engineer confirms the system's health; the Flight Director authorises; the burn is uploaded as time-tagged commands.

The card's main protection is a floor. The remaining velocity budget must exceed the planned burn plus a reserve kept for collision avoidance, and the disposal reserve is protected throughout the mission (Chapter 9 §9.5.1). A routine burn that would cut into either is refused. The state of charge must also allow the reservoir warm-up, which costs about 4 Wh, the battery's share of a 60 W arc in sunlight (about 6 Wh), and the arming interlock's own state-of-charge limit. Any propulsion health flag that is not nominal sends the team to the propulsion anomaly card first.

{{card NOM-004}}

### 16.4.5 Housekeeping configuration (NOM-005)

Housekeeping rates are a resource. Each report enabled costs downlink capacity and store space; each report disabled is a gap if something goes wrong. The configuration card changes which reports are enabled and at what rate, for a phase, a campaign or a contact pattern, and verifies that the new reports arrive at the expected rates.

The decisions it supports are those of §16.3.7: which reports must be on so that a gap can be reconstructed, how full the store may become between passes, and how long the playback will take. The card is also the reminder that the application software starts with only power and beacon housekeeping enabled; after any reboot, the reports must be enabled again.

{{card NOM-005}}

### 16.4.6 Software upload (NOM-006)

Uploading new flight software is the most consequential routine activity. A corrupted image or a failed boot could leave the on-board computer unable to run its application. The card is therefore built as a sequence of gates: a healthy spacecraft and a link margin above 6 dB before starting; non-critical activity stopped and the payload safe; the image loaded in segments; the checksum compared with the ground's before anything is activated; and, for a full image, a deliberate reboot into the new software.

The reboot has consequences that the card handles explicitly (Chapter 12 §12.1.2): the computer passes through the boot loader, the mission phase reads LEOP after the boot, the housekeeping reports revert to the boot set, and the clock restarts from its epoch. The card re-enables the reports, the clock is re-set with the clock card (NOM-008), and the Flight Director re-declares phase 6 before routine operations resume. The previous image is archived on the ground, because reverting means uploading it again.

{{card NOM-006}}

### 16.4.7 Momentum management (NOM-007)

The momentum card applies the rules of §16.3.9: assess the body momentum and the wheel speeds against the thresholds, record the attitude before the dump, command the dump, watch it work, and confirm that the attitude control has returned to its commanded mode by itself.

Two points in the card are counter-intuitive and are therefore stated as steps. The dump is commanded from the nominal mode because it is refused in fine pointing. And the operator does not command a mode at the end: the return is automatic, and a mode command would overwrite the ground's intent. The card's end state includes the attitude error and rates back within their routine limits and the wheel speeds below the optional threshold.

{{card NOM-007}}

### 16.4.8 Clock synchronisation (NOM-008)

EOSAT-1's on-board oscillator drifts by about 12 parts per million, about one second a day. When the clock is disciplined by GPS, it holds true and this card is a check. When GPS discipline is lost (the receiver off, the fix lost, the reference in holdover), the clock drifts, and the card measures the offset and corrects it by ground command when it exceeds 1 s. The check after the correction accepts a residual of up to 1 s, because the time-set command carries whole seconds and takes effect at the next on-board second, so a ground set cannot do better than a second. Sub-second accuracy comes only from GPS discipline (LEOP-006).

The card's precondition is the one that matters most: no time-tagged command may be due inside the update window, because a time step moves every stored tag relative to the clock. A command tagged for a second that the clock jumps over, or passes twice, will not execute as planned. The card's end state includes a re-check of the on-board schedule against the corrected clock.

{{card NOM-008}}

### 16.4.9 Routine health check (NOM-009)

The health check commands nothing. It collects every housekeeping report, checks each parameter against its limits, compares the values with the previous pass and the trends, logs anything unusual and briefs the Flight Director. It is flown at least once per contact.

Its purpose is early detection. Limits catch a parameter that has already gone wrong; trends catch one that is going wrong. A battery temperature a degree warmer than the same point in the orbit last week is within limits and worth a note. The check is where most anomalies in routine operations are first seen, long before an alarm sounds (Chapter 11 §11.3).

{{card NOM-009}}

### 16.4.10 Eclipse transition (NOM-010)

EOSAT-1 enters eclipse on every orbit, and most eclipses need nothing from the ground. The eclipse card is flown when an eclipse coincides with something that makes it critical (a high load, a recent anomaly, a cold battery, a manoeuvre campaign), and as a periodic check that the spacecraft handles eclipses as it did in commissioning.

It confirms the state of charge before entry against the calculation of §16.3.5; checks the heaters for the cold phase; switches the cooler off if it is not needed; verifies that the attitude control hands over to its eclipse mode, which propagates the attitude without the Sun sensors; watches the bus voltage through entry; and confirms that generation resumes promptly after exit. The card's aborts are the power aborts of the under-voltage ladder.

{{card NOM-010}}

### 16.4.11 Data rate change (NOM-011)

The rate ladder has three rungs, and the spacecraft sits on the routine rung. The rate-change card moves it up for a dump and back down afterwards. It checks the on-board gates for the target rung, sets the downlink mode for the high rung, commands the change, confirms the new rate and an acceptable error rate, and releases the high rung after the dump.

The rule it encodes is that the high rung is earned for a purpose and released afterwards rather than left on as a better rate. The card also reminds the station: the ground demodulator must be reconfigured for the new symbol rate and modulation before the change, or the link will drop at the moment the spacecraft obeys. If lock is lost and not regained within seconds, the card returns to the routine rung.

{{card NOM-011}}

### 16.4.12 Shift handover (NOM-012)

The handover card is a quick card of five steps that transfer the state of the mission from one Flight Director to the next: subsystem states, alarms and anomalies, upcoming contacts, the on-board schedule, and the formal declaration logged by both. Chapter 5 §5.8 describes the brief and its order. The rule that matters most is in the card's precondition rather than its steps: during an active emergency, the outgoing Flight Director keeps authority until the situation is stable.

{{card NOM-012}}

### 16.4.13 Manoeuvre execution (NOM-013)

The execution half of a manoeuvre turns the authorised plan into a burn. It powers the propulsion line and warms the iodine reservoir (about 12 minutes to the 80 °C arming temperature, then the thermostat holds 85–95 °C, so the activity starts some 15 minutes before the arc); places the attitude control in a burn-capable mode and attitude; loads, arms and executes, with a 60 s ignition before the beam; watches the burn against standing abort criteria that need no Flight Director call; determines the new orbit; and safes the system.

The arming interlocks of Chapter 9 §9.5.3 are the spacecraft's own checklist: reservoir temperature, iodine, neutraliser, attitude mode and error, state of charge, mission phase, and sunlight. The card's own rules add two of the team's. A burn that under-performs is followed by orbit determination and a re-planned trim burn, never by an ad hoc extension. And the post-burn orbit determination is mandatory even after an abort, because a partial burn has still changed the orbit, and every pass prediction made before it is now wrong by the amount §16.3.4 computes.

{{card NOM-013}}

### 16.4.14 End-of-life disposal burns (NOM-014)

The disposal card is a nominal card because it is planned from the first day, but it is flown once, and it matters to routine operations long before then. Its precondition reserves at least 40 m/s of velocity change (the 35.6 m/s of disposal arcs plus a dispersion margin), 170 h of firing life and 500 firings; the velocity change is about a ninth of EOSAT-1's 354 m/s capacity, and the firing life and firings are the reserves that bind. To keep that reserve, the manoeuvre planning card (NOM-004) protects a disposal floor on every routine burn. The card itself, the arcs it flies and the passivation cards that follow it are in Chapter 19 §19.9.

*[Source: procedure NOM-014 (disposal velocity change, reserve); subsystems/prop.yaml (reserve policy); number log (velocity capacity 354.3 m/s on the full load)]*

---

## 16.5 Keeping routine operations cheap and attentive

A mission that flies the same day for years has to make that day cheap enough to sustain for years, and attentive enough that the spacecraft is not lost on an ordinary Tuesday. Three practices serve both aims.

**Automate what is frequent, decidable from telemetry and cheap to get wrong.** Pass scheduling, housekeeping collection, the health check against limits, and dumps on clear passes meet all three conditions and are the first candidates (Chapter 7 §7.3.2). A software upload, a manoeuvre and the disposal meet none and stay with people. Between the two lie the momentum dump, the clock correction and the rate change: frequent and decidable, but each with a trap that a person was needed to see. Automating them is a design decision with its own validation.

**Let the trends do the watching.** The commissioning baselines, the health-check trends and the periodic reviews (Chapter 11) find slow changes that no limit catches. A team that reads its trends weekly will see a degrading cell, a warming wheel or a drifting clock before the spacecraft protects itself.

**Keep the team current.** Routine operations are when skills fade (Chapter 13 §13.3.4). A team that has not flown a contingency card for six months should fly one on the simulator before it has to fly one for real, and the rare nominal cards (software upload, manoeuvre execution, disposal) are rehearsed before each use.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Objectives | Deliver imagery at the planned rate while keeping the spacecraft healthy; judged by data return, availability, trends, orbit and cost |
| Routine state | Phase 6; nominal nadir pointing on four wheels; payload in standby with the cooler off; routine rung; nothing left open; every card returns to it |
| The day | 15.24 orbits, about 51 passes (42 above 10°), 15 eclipses of 33–35 min; passes 7.5 min on average, never more than about 9.5 |
| The pass | Briefing, NOM-001 with its poll, NOM-009, the planned activity, release and log, pass report; many passes unattended |
| Pass timing | Overhead pass 9.3 min at a 5° mask; a predicted pass over 9.5 min is wrong; one image fits the arc above 10°, two do not |
| Manoeuvres | +1 m/s prograde: +1.8 km, +2.2 s per orbit, arrives about 34 s later after a day; 500 m along track in 3 orbits needs about 10 mm/s |
| Eclipse SoC | About 13 points per eclipse on a nominal day (0.38 %/min); enter above about 59 % to exit above the first load-shed level |
| Pointing | 0.022° total against a 0.05° gate; the control term is 90 % of the budget; about 200 m on the ground |
| Delayed TM | 2.3 packets/s; the store holds 2.2 h; one orbit plays back in 70 s at the high rate and 9 min at the routine rate |
| Link | Tens of dB of margin everywhere; card thresholds are sanity checks; rung steps 12.0 and 10.5 dB |
| Momentum | 0.030 N·m·s per wheel; fills over a day; dumps take 25–48 min, refused in fine pointing, inhibited while imaging; never command a mode afterwards |
| Cards | Fourteen nominal cards (NOM-014 printed in Chapter 19); the high rate is earned and released; manoeuvres planned and flown on separate cards; reboot after upload means re-enable, re-set, re-declare |

---

## Problems

1. **Pass sanity.** A schedule lists a Svalbard pass of 10 min 40 s with a peak elevation of 8° and a dump planned. List every reason the entry cannot be right or cannot be flown as planned, and say what you would ask flight dynamics.

2. **Mask arithmetic.** Compute the longest possible pass for EOSAT-1 at elevation masks of 0°, 5°, 10° and 20°, and the time above 10° on an overhead pass. How much of the overhead pass is usable for a high-rate dump?

3. **Burn timing.** A drag make-up burn of 0.85 m/s prograde is executed at 10:00 UTC. A time-tagged dump was scheduled from the old prediction for a pass 30 hours later, starting 60 s after AOS. Will the dump start before or after the new AOS, and by how much? Should the dump be re-timed? Show your arithmetic and state the sign convention.

4. **Phasing.** A conjunction is predicted 2.5 orbits from now. Flight dynamics wants 400 m of along-track separation. Estimate the velocity change, the firing time and the iodine used (thrust 0.80 mN, Isp 1165 s, wet mass 12.378 kg). What would the same separation cost if the burn waited one more orbit?

5. **Eclipse.** The spacecraft enters a 35-minute eclipse at 68 % state of charge with the cooler running for an imaging session planned just after eclipse exit. Estimate the exit state of charge and the open-circuit voltage, and say whether any protection threshold is at risk. What would you advise the Flight Director?

6. **Pointing.** The published total pointing error is 0.045° and the knowledge term is 0.040°. Which term dominates, how does this differ from Table 16.5, and what would you check first? Would you let the capture proceed?

7. **Delayed telemetry.** A station outage removes Svalbard from the network for a day, and the longest gap between contacts grows to 110 minutes. With all housekeeping reports enabled, does the store still cover the gap? How long will the playback of that gap take at each rung, and which passes would you book it on?

8. **Link.** On a 35° pass over Inuvik (G/T 22.0 dB/K), TT&C reports a margin of 41 dB on the routine rung. Estimate the expected margin from Table 16.6 and the difference in G/T, decide whether the reading is normal, and list the first three things to check if it is not.

9. **Momentum.** Over three days the highest wheel speed at each morning's health check reads 2200, 3100 and 4300 rpm, with no dump in between. Estimate the accumulation rate, compare it with §16.3.9, and decide when the next dump must be scheduled and where in the orbit.

10. **Automation.** For each of NOM-003, NOM-007, NOM-008 and NOM-011, decide whether it should run unattended in routine operations, using the three conditions of §16.5. For each that you automate, name one condition under which the automation must stop and call a person.

---

## References

1. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 10, 11 and 18.
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.8.2.3 (routine mission operations). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
4. CCSDS, *Space Packet Protocol* (CCSDS 133.0-B-2, Blue Book), CCSDS, 2020, §4.1.3 (packet sequence count). [https://ccsds.org/Pubs/133x0b2e2.pdf](https://ccsds.org/Pubs/133x0b2e2.pdf)

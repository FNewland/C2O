# Chapter 13 — Separation, First Contact and Hand-over to Operations

The launch interface ends with a spring. When the dispenser door opens and the wagon pushes the spacecraft out, the launch provider's responsibility for EOSAT-1 ends and the operations team's begins, but the operations team does not yet know where the spacecraft is, which of several dozen new objects it is, or whether it is alive. Everything it has to go on was agreed at the interface months earlier: the ejection speed in the ICD, the timers and inhibits of Chapter 10, the format of the state vector the launcher will deliver, and the hand-over package the launch team assembled during the campaign of Chapter 12. This chapter follows EOSAT-1 from the moment of separation to the first two-way contact and the formal hand-over, and computes the quantities that decide whether that contact comes on the first pass or the fourth: the spacecraft's motion relative to the upper stage, the growth of the along-track error in the launcher's prediction, the station passes in the first hours under two timer designs, and the battery energy that pays for the wait. Operations from the first contact onwards belong to O1, *Spacecraft Mission Operations*, Chapter 14; this chapter stops where that one starts.

## Learning objectives

By the end of this chapter you will be able to:

1. Derive the Clohessy–Wiltshire solution for an impulsive separation, compute the range to the upper stage at the deployment and transmission timers, and identify separation directions that bring the spacecraft back to the stage.
2. Turn a launcher's separation state vector into pass predictions, state what the vector must contain (epoch, frame, time scale, covariance), and quantify the along-track timing and pointing error that grows from an unmodelled ejection velocity.
3. Plan the first contact for a spacecraft released among many objects, using wide-beam listening, Doppler identification and the separation-time statistics of a station network.
4. Compute the energy balance of a stowed, tumbling spacecraft in its first hours and judge whether the battery covers a missed first pass.
5. Specify the hand-over from the launch team to the operations team: what is handed over, by whom, and when responsibility transfers.

---

## 13.1 The separation event

### 13.1.1 What the dispenser does

EOSAT-1 rides in an EXOpod Nova 6UXL slot (`[EXTENSION X1]`). On the launcher's command the slot's magnetic locks release the door, the door swings open, and the springs push the wagon, and with it the spacecraft, along the rails and out of the slot. Two normally open reed switches per slot report to the launch vehicle: one closes when the door is fully open and the other when the wagon reaches the front of the slot. These two signals are the launch provider's evidence that the deployment happened, and they are the first item of the hand-over package [EXONOVA] 5.1.

The deployment velocity is set by the spring physics and the spacecraft's mass. The manual gives typical values only as a curve and refers to the mission ICD for the satellite-specific number [EXONOVA] 2.4; this volume uses 1.5 m/s, inside the band of about 1.2–2.4 m/s read from that curve [ASSUMPTION A5]. Tip-off rates are expected to stay below 10 °/s in every axis, depending on the mass properties, and the separation direction lies within a ±7.5° half-cone about the slot axis [EXONOVA] 2.5. The SpaceX rideshare guide states a separation-velocity range for spacecraft it separates itself and treats containerised dispensers as an exception governed by the dispenser's own data [SXRPUG].

*[Source: Exolaunch, EXOpod Nova User Manual Rev. 1.2, sections 2.4, 2.5 and 5.1]*

### 13.1.2 What EOSAT-1 does

The separation switches of `[EXTENSION X2]` open as the spacecraft leaves the rails. With the series switches closed the battery is connected to the power system for the first time since integration. In the sequence the simulator implements, which this volume takes as the reference (`[EXTENSION X9]`), every switchable line stays off while a 1 800 s separation timer runs; at expiry the on-board computer boots into its boot loader, the S-band receiver comes on, the antenna burn wire fires, and the first transmission follows. Table 13.1 gives the timeline. The operations manual describes a variant in which the computer and receiver power at separation; Chapter 10 records the disagreement and its consequences, and nothing in this chapter changes if the variant is adopted except that the receiver listens 30 minutes earlier.

**Table 13.1** — EOSAT-1 sequence from separation to the first transmission, configured design and the X8 proposal. Times after the separation switches open.

| Event | Configured (min) | With X8 (min) | Rule it meets or misses |
|---|---|---|---|
| Separation switches open; timer starts | 0.00 | 0.00 | CDS 2.3.2 (switches) |
| Timer expires; antenna burn wire | 30.00 | 30.00 | CDS 2.4.4 (≥ 30 min), zero margin |
| OBC in boot loader, receiver on | 30.50 | 30.50 | — |
| First RF emission | 31.67 | 45.00 | CDS 2.4.5 (≥ 45 min): misses by 13.33 min; X8 meets it |

*[Source: `simulation.yaml` phases.separation_timer_s = 1800 s; `manual/09_leop.md` §3.1 state durations; NUMBERS.md H4a–H4c; EOSAT1_EXTENSIONS.md X8, X9]*

The receiver-on time of 30.50 min is the timer plus the 30 s power-stabilisation state of the manual's state machine, and it is the moment from which the battery carries a load. The non-compliance in the last row is the subject of Chapter 10 and of finding V2-DR-16 (Appendix F). This chapter computes what the compliant design costs in contact opportunities (§13.5).

---

## 13.2 Relative motion: Clohessy–Wiltshire

### 13.2.1 Why the motion relative to the stage matters

The deployment and transmission rules of the launch interface are both about distance. The 30-minute rule for deployables keeps a spacecraft from unfolding its antennas and wings while it is still close to the upper stage and the other passengers, and the 45-minute rule for transmissions keeps its radios quiet while the stage is still deploying others and its own telemetry and range-safety links are active [CDS14] 2.4.4–2.4.5. A launch provider that relaxes or tightens these rules, as the SpaceX guide does with its own transmitter-delay table, is trading time for distance [SXRPUG]. Whether a spacecraft drifts away from the stage or comes back to it depends on the direction it was pushed, and the Clohessy–Wiltshire (CW) equations answer that in closed form.

### 13.2.2 The equations

Take the upper stage as the chief, on a circular orbit of radius $a$ and mean motion $n = \sqrt{\mu/a^3}$, and describe the spacecraft's position relative to it in the local-vertical, local-horizontal (LVLH) frame: $x$ radially outward, $y$ along the velocity, $z$ along the orbit normal. Linearising the two-body equations about the chief's orbit for separations small compared with $a$ gives, with no thrust,

$$\ddot{x} - 2n\dot{y} - 3n^2x = 0$$

$$\ddot{y} + 2n\dot{x} = 0$$

$$\ddot{z} + n^2z = 0$$

Appendix C derives them. The third equation is decoupled: cross-track motion is a simple harmonic oscillation at the orbital frequency. The first two couple radial and along-track motion through the Coriolis terms $2n\dot{y}$ and $2n\dot{x}$.

For a separation impulse $\Delta\mathbf{v} = (\Delta v_x, \Delta v_y, \Delta v_z)$ applied at $t = 0$ with the spacecraft at the stage, the solution is

$$x(t) = \frac{\Delta v_x}{n}\sin nt + \frac{2\Delta v_y}{n}(1 - \cos nt)$$

$$y(t) = \frac{2\Delta v_x}{n}(\cos nt - 1) + \frac{\Delta v_y}{n}(4\sin nt - 3nt)$$

$$z(t) = \frac{\Delta v_z}{n}\sin nt$$

Most of the operational meaning lies in the following features. The along-track solution has a secular term $-3\Delta v_y t$: a spacecraft pushed forward rises to a higher, slower orbit and falls behind, at an average rate three times its separation speed. A purely radial impulse has no secular term at all: $x$ and $y$ trace a closed ellipse, twice as long along-track as it is high, and return to zero after one period. And a cross-track impulse returns the spacecraft to the stage's orbital plane every half period.

### 13.2.3 EOSAT-1 at the timers

EOSAT-1's orbit has a semi-major axis of 6 871.9 km from the TLE mean motion of 15.24 rev/day, a circular speed of 7 616.0 m/s and a period of 94.49 min (`orbit.yaml`). Table 13.2 gives the range to the stage at 30 and 45 minutes for a 1.5 m/s separation along each axis, from the CW solution and from a numerical integration of the two-body equations for both objects, transformed into the stage's LVLH frame.

**Table 13.2** — Range from EOSAT-1 to its upper stage for a 1.5 m/s separation, CW closed form and two-body integration (scipy, relative tolerance 10⁻¹²).

| Separation direction | 30 min, CW (m) | 30 min, two-body (m) | 45 min, CW (m) | 45 min, two-body (m) |
|---|---|---|---|---|
| Along-track | 4 962 | 4 961 | 12 558 | 12 554 |
| Radial | 4 015 | 4 015 | 5 387 | 5 389 |
| Cross-track | 1 234 | 1 234 | 201 | 201 |

*[Source: `analysis/ch13_separation.py` §A; NUMBERS.md H5b, H5c]*

The two methods agree within 4 m at 45 minutes, about 0.03 % of the along-track range, which is the size of the second-order terms CW drops. At the antenna deployment, then, EOSAT-1 is 4–5 km from the stage if it was pushed along-track or radially, and about 1.2 km if it was pushed across the plane. By the 45-minute transmission rule the along-track case has opened to 12.6 km while the cross-track case has closed to 201 m, because the cross-track oscillation returns the spacecraft to the stage's plane at half a period, 47.2 minutes. A dispenser's actual push is along the slot axis, whose orientation in LVLH depends on the stage's attitude at deployment, so a real separation is a mix of the three and the range lies between these cases.

Figure 13.1 shows the three trajectories in the LVLH frame and the range against time.

![Figure 13.1](figures/out/fig_v2_13_1_relative_motion.png)

**Figure 13.1** — EOSAT-1 relative to its upper stage for 1.5 m/s separations along-track, radially and cross-track. Left: in-plane trajectories over one orbit in the LVLH frame (CW lines, two-body dots; squares at 30 min, triangles at 45 min). Right: range against time. Drawn by `figures/scripts/fig_v2_13_1_relative_motion.py` from `analysis/ch13_separation.py`.

### 13.2.4 Recontact

The closed radial ellipse is a recontact warning. In the CW model a spacecraft pushed straight up or down returns exactly to the stage after one period, having made a loop 1 353 m high and 5 414 m long ($|x|_{max} = \Delta v/n$, $|y|_{max} = 4\Delta v/n$). The two-body integration shows how close the return really is: the minimum range near one period is 2.5 m. The residual comes from a second-order effect CW neglects. A radial impulse adds $\Delta v^2/2$ to the specific energy, which raises the semi-major axis by $\Delta a = a(\Delta v/v)^2 = 0.27$ m, and the resulting along-track drift of $3\pi\Delta a$ per orbit is 2.5 m, the same number by a second route.

A spacecraft that separates radially therefore comes back to within metres of its stage after 94 minutes unless something else moves one of them. In practice several things do: the stage manoeuvres after the deployment sequence, the stage and the CubeSat have very different ballistic coefficients so drag separates them, and the dispenser's ±7.5° cone means no push is purely radial. None of these is under the CubeSat team's control, which is why separation geometry is analysed by the launch provider across all deployments of a mission and why the ICD fixes the dispenser's orientation and the ejection speed [SXRPUG]. The CubeSat team's part is to supply accurate mass properties (Chapter 11), because they set the ejection speed and the tip-off.

### 13.2.5 Drift per orbit and the period change

The along-track case sets the rate at which the spacecraft and stage separate. After one period the secular term has carried EOSAT-1 $6\pi\Delta v/n$ behind, 25.51 km for 1.5 m/s; the two-body integration gives 25.53 km after one CW period. The period itself changes by

$$\Delta T = \frac{3T\,\Delta v}{v}$$

which for EOSAT-1 is 2.23 s per m/s of along-track velocity. O1 quotes 2.2 s for the same quantity (O1, Chapter 14). These two numbers, 25.5 km per orbit and 2.2 s per orbit per m/s, are the ones flight dynamics carries into the first-pass planning.

*[Source: `analysis/ch13_separation.py` §A; NUMBERS.md H5d, H5e]*

---

## 13.3 State vectors from the launcher and their formats

### 13.3.1 What the launch provider delivers

Shortly after deployment the launch provider gives each customer a state of the stage, or of the customer's spacecraft as the provider estimates it, at the separation time. CubeSat 101 describes the American practice for NASA-sponsored CubeSats: identification after launch rests on state vectors from the launch provider and the element sets the catalogue later publishes [CS101]. What arrives and in what form is negotiated at the interface. The ICD of Chapter 5 should therefore state:

- **The object.** A state of the stage at deployment, or a state of the CubeSat that includes the ejection velocity. The difference is the subject of §13.3.2.
- **The format.** CCSDS defines four orbit data messages: the Orbit Parameter Message (OPM) carries one state vector, optionally with a covariance and planned manoeuvres; the Orbit Mean-Elements Message (OMM) carries mean elements such as a TLE in a self-describing form; the Orbit Ephemeris Message (OEM) carries a time-ordered ephemeris; and the Orbit Comprehensive Message (OCM) combines these with richer metadata [CCSDS502]. A separation state is naturally an OPM; a predicted trajectory for the first day is naturally an OEM.
- **The reference frame and time scale.** An OPM names its frame (for example EME2000) and time system (UTC, TAI, GPS). The Space Defense Squadrons accept operator ephemerides as OEMs in the mean-equator, mean-equinox J2000 frame [SDSHB]. A TLE, by contrast, is defined in the TEME frame and is meaningful only with the SGP4 propagator. Confusing these frames produces position errors of kilometres, larger than the separation geometry being studied.
- **The uncertainty.** A covariance, or at least a statement of the one-sigma position and velocity errors. Without it the station cannot size its search.

*[Source: CCSDS 502.0-B-3, Orbit Data Messages; Spaceflight Safety Handbook for Satellite Operators v1.7]*

### 13.3.2 The error that grows

Suppose the operations team receives an accurate state of the stage and uses it as EOSAT-1's. The unmodelled 1.5 m/s ejection then appears as an orbit error, and its along-track component grows by the secular term $3\Delta v\,t$. Table 13.3 gives the along-track position error and the time error it causes at acquisition of signal (AOS), the position error divided by the orbital speed, for the worst case of a purely along-track push. It also gives the angle the error subtends at a station 1 000 km and 2 000 km away, which is what an antenna driven on a program track sees.

**Table 13.3** — Error from using the stage's state vector for EOSAT-1 when the 1.5 m/s ejection is along-track.

| Time after separation | Along-track error (km) | AOS time error (s) | Pointing error at 1 000 km (°) | Pointing error at 2 000 km (°) |
|---|---|---|---|---|
| 2 h | 27.0 | 3.5 | 1.55 | 0.77 |
| 6 h | 102.2 | 13.4 | 5.84 | 2.93 |
| 12 h | 198.1 | 26.0 | — | — |
| 24 h | 383.4 | 50.3 | 20.98 | 10.85 |

*[Source: `analysis/ch13_separation.py` §B]*

The comparison that matters is with the beamwidth of the station antennas. EOSAT-1's LEOP stations are Iqaluit, with a 9.0 m dish, and Troll, with a 7.3 m dish (`planning/ground_stations.yaml`). At the 2 200 MHz downlink, a wavelength of 13.63 cm, the half-power beamwidth estimated by $70\lambda/D$ is 1.06° at Iqaluit and 1.31° at Troll. Two hours after separation the program-track error at 1 000 km range, 1.55°, already exceeds the Iqaluit beamwidth; after six hours it is five beamwidths, and a dish pointed at the stage's prediction would not see the spacecraft at all. The stage's vector is usable for the first pass or two and useless after a day.

A good LEOP plan combines the remedies. It asks in the ICD for a state of the CubeSat that includes the ejection, or at least for the slot's orientation and the expected ejection velocity so that flight dynamics can add it. It opens the station's search: scan the antenna along-track about the prediction, or open the receiver's frequency search window, which also absorbs the Doppler offset of a timing error. And it replaces the prediction with a measurement as early as possible: the spacecraft's own GPS once it is powered, or ground tracking. For EOSAT-1 the GPS is powered by LEOP-007 and its fix is verified by LEOP-003 (O1, Chapter 14).

### 13.3.3 The dispersion when the ejection is known

When the ejection velocity is modelled, what remains is its uncertainty. A dispersion of 0.2 m/s along-track grows to 51.1 km of along-track error after 24 hours by the CW solution, against 51.8 km from the secular term $3\Delta v\,t$ alone, a time error of 6.71 s. This is the order of the error the second day of LEOP starts with if neither GPS nor tracking has improved the orbit.

---

## 13.4 Who is who: identification among many objects

A Transporter-class rideshare releases tens of spacecraft into nearly the same orbit within an hour. The catalogue's first element sets arrive as a set of unlabelled objects, and the operator has to say which one is theirs. Spaceflight's SSO-A mission of December 2018 released 64 spacecraft; it took 11 days for all of them to be catalogued, and two S-band CubeSat teams prepared specifically to find their spacecraft within 24 hours of release [OMALIA19]. The Spaceflight Safety Handbook explains the catalogue side: an operator who registers the satellite before launch, with its expected separation time and orbit, makes it possible for the Space Defense Squadrons to screen it from the first day and to assign its catalogue number to the right object sooner [SDSHB]. The SpaceX rideshare guide requires that registration by two months before launch [SXRPUG], which is why it sits at L-60 days in the campaign timeline of Chapter 12.

### 13.4.1 Doppler identification

The Doppler curve recorded on a pass fixes the time of closest approach (TCA) to within a fraction of a second, and objects released a few metres per second apart arrive with TCAs that differ by seconds after a few hours. Two objects separated by 1.5 m/s along-track have TCAs 13.4 s apart after six hours (§13.3.2). Near TCA the received frequency changes at a rate

$$\dot{f} \approx \frac{f\,v^2}{c\,\rho_{min}}$$

where $\rho_{min}$ is the minimum slant range. At EOSAT-1's 2 200 MHz downlink that is 709 Hz/s for a high pass with a 600 km minimum range and 284 Hz/s for a low pass at 1 500 km. Over a 13.4 s TCA difference the two objects' carriers are therefore 9.5 kHz apart near TCA on the high pass and 3.8 kHz apart on the low pass, against a maximum Doppler shift of about ±55.9 kHz. A station that records the carrier frequency through the pass can fit a TCA and match it against the predicted passes of each candidate object; O2, *Signals from Orbit*, treats the measurement.

### 13.4.2 Listening before commanding

EOSAT-1 carries a UHF beacon at 437.5 MHz and 1.0 W, on a separate radio that shares nothing with the S-band chain (`ttc.yaml` beacon block). A UHF beacon can be heard by a small antenna with a beam tens of degrees wide, so the along-track errors of Table 13.3 do not prevent reception, and radio amateurs around the world will listen. ESA's OPS-SAT received its first signal about 24 minutes after separation, through a radio amateur [OPSSAT19]. For EOSAT-1 as designed, any such report would come from 31.67 minutes onwards, and under X8 from 45 minutes. The simulator differs here: it lets the UHF beacon radiate during the separation timer whenever a station is in view, which Chapter 10 records as finding V2-DR-17, so a student flying from phase 1 at the default epoch hears the beacon on the silent Iqaluit pass of Table 13.4. Publishing the beacon frequency, format and decoder before launch, and asking amateur networks to report, buys a global listening network for nothing.

---

## 13.5 First contact strategy

### 13.5.1 The passes after a separation at the simulator epoch

The simulator starts EOSAT-1 at the TLE epoch, 2026-08-20 12:00:00 UTC (`orbit.yaml t0_epoch`). Taking that as the separation time, an SGP4 propagation of the configured TLE gives the station passes of Table 13.4 for the first five hours. The LEOP plan uses Iqaluit and Troll, as O1 does; the other three stations of the network are listed for comparison.

**Table 13.4** — Passes above the 5° mask in the first five hours after a separation at 2026-08-20 12:00 UTC (SGP4, 10 s steps).

| Station | AOS (min) | LOS (min) | Duration (min) | Max elevation (°) | Usable for LEOP-001? |
|---|---|---|---|---|---|
| Iqaluit | 14.0 | 22.0 | 8.0 | 24.7 | No: timer running, spacecraft silent |
| Svalbard | 19.8 | 23.3 | 3.5 | 6.8 | No: timer running |
| Inuvik | 21.8 | 27.2 | 5.3 | 10.1 | No: timer running |
| Troll | 69.7 | 78.2 | 8.5 | 31.5 | Yes: first LEOP contact, both timer designs |
| O'Higgins | 74.3 | 81.7 | 7.3 | 16.9 | Yes (non-LEOP station) |
| Iqaluit | 107.0 | 116.0 | 9.0 | 70.7 | Yes |
| Inuvik | 114.0 | 119.5 | 5.5 | 10.8 | Yes |
| Troll | 163.0 | 170.7 | 7.7 | 19.5 | Yes |
| O'Higgins | 167.7 | 176.8 | 9.2 | 84.8 | Yes |
| Iqaluit | 202.3 | 209.2 | 6.8 | 14.3 | Yes |
| Inuvik | 205.7 | 213.0 | 7.3 | 18.8 | Yes |
| Troll | 255.8 | 263.2 | 7.3 | 17.8 | Yes |
| O'Higgins | 261.7 | 269.5 | 7.8 | 22.0 | Yes |

*[Source: `analysis/ch13_separation.py` §C; station list `orbit.yaml ground_stations`]*

The first Iqaluit pass, 14 minutes after separation, comes and goes while the timer is still running. It is a silent pass in the sense of O1, Chapter 14: nothing is wrong, nothing can be heard, and the LEOP plan must say so in advance. The first usable LEOP contact is Troll at 69.7 minutes, with 8.5 minutes above the mask. For this separation time the X8 timer costs nothing, because no pass falls between 31.67 and 45 minutes.

The pass list was checked by running the simulator's own propagator (`smo_common` `contact_windows`, as a separate process on the same configuration): both list 27 passes in the first 12 hours and the largest AOS difference is 12 s, which is the 10 s step of the two sweeps combined with the simulator's spherical-Earth station model. The configured station masks and the elevation computation are therefore the same in the book and in the simulator the reader can fly.

### 13.5.2 Over all separation times

A launch time is fixed late and the deployment time within the mission later still, so one separation time proves little. Repeating the calculation for 288 separation times spread every five minutes over a day gives the distributions of Table 13.5. A pass counts as usable when at least four minutes remain after the transmitter may first be used, enough for the first acquisition card [ASSUMPTION: 4 min minimum usable pass].

**Table 13.5** — Time from separation to the first usable contact over 288 separation times in one day, for the LEOP stations and for the full network, configured timer (first RF 31.67 min) and X8 (45.0 min).

| Statistic | Iqaluit + Troll, configured | Iqaluit + Troll, X8 | Five stations, configured | Five stations, X8 |
|---|---|---|---|---|
| Median (min) | 72.7 | 85.8 | 49.7 | 62.9 |
| 90th percentile (min) | 148.8 | 163.8 | 73.2 | 87.2 |
| Worst case (min) | 272.3 | 287.3 | 112.2 | 126.0 |
| Mean extra wait under X8 (min) | — | 13.4 | — | 13.3 |
| Separation times where X8 delays first contact (%) | — | 19.4 | — | 40.6 |
| Separation times where X8 moves first contact to a later pass (%) | — | 14.9 | — | 26.4 |

*[Source: `analysis/ch13_separation.py` §C sweep]*

![Figure 13.2](figures/out/fig_v2_13_2_pass_timeline.png)

**Figure 13.2** — (a) Station passes in the first 12 h after a separation at 2026-08-20 12:00 UTC, with the silent period to the first RF (configured, solid) and the X8 first RF (dashed). (b) Time to the first usable Iqaluit or Troll contact against separation time over one day, for both timer designs. Drawn by `figures/scripts/fig_v2_13_2_pass_timeline.py`.

The sawtooth of Figure 13.2(b) is the pass pattern of a high-latitude network: a separation just after a usable pass waits for the next, and the long tooth near 10 h is the part of the day when neither Iqaluit nor Troll sees EOSAT-1 for four and a half hours. The cost of X8 shows in the table. On average it adds 13.4 minutes to the wait, close to its 13.33 minutes of extra silence, and for about one separation time in seven it moves the first LEOP contact to a later pass. With all five stations the X8 delay touches more cases, because the network offers more passes in the 31.67–45 minute window that X8 closes, but the worst case remains near two hours.

This is the evidence Chapter 10 needs for the timer ruling on V2-DR-16. Bringing EOSAT-1 into line with CDS 2.4.5 costs a mean 13 minutes and an occasional lost pass; it costs nothing in safety and buys compliance without a waiver.

### 13.5.3 The first-contact plan

The first-contact plan written into the LEOP plan has five elements.

1. **Predictions from the best available state.** The stage's vector propagated with the ejection velocity added, regenerated as soon as the provider's own estimate or the first catalogue element sets arrive.
2. **A list of expected silent passes.** Every pass before the receiver-on time, and every S-band pass before the first command is accepted, recorded as silent with the reason (O1, Chapter 14).
3. **Acquisition aids.** A wide frequency search at the 1 kbit/s safe rung, an along-track scan for passes more than about two hours after separation (Table 13.3), and UHF listening at every station and amateur partner.
4. **A miss rule.** If the first usable pass yields nothing, the next pass is tried with the program track offset earlier and later by the error expected at that time; after two misses, the station network is widened (§13.6.3).
5. **An identification rule.** Doppler-derived TCA matched against candidate objects until GPS gives the answer.

---

## 13.6 Energy and attitude in the first hours

### 13.6.1 The stowed, tumbling spacecraft

Between the receiver-on time and the solar wing deployment of LEOP-004, EOSAT-1 lives on its body-mounted cells and its battery. The beacon-mode load is the boot-loader computer at 6.0 W, the S-band receiver at 1.5 W and the UHF beacon at 1.8 W, 9.3 W in all (`eps.yaml`, `ttc.yaml`). The body cells total 0.198 m² with the wings stowed, and the array constant at beginning of life is 291.2 W/m² (`eps.yaml` loss stack). For a uniform tumble the mean projected area of any convex body is a quarter of its surface area (Appendix C), and for flat single-sided panels the same quarter applies to the cell area, so the orbit-average generation over a worst-case eclipse fraction of 0.372 is

$$\bar{P} = K\,\frac{A_{cells}}{4}\,(1 - f_{ecl}) = 291.2 \times \frac{0.198}{4} \times 0.628 = 9.05\ \mathrm{W}$$

against the 9.3 W load, a balance of −0.25 W. Within the uncertainty of the array constant for a panel whose temperature is not the sunlit design value, EOSAT-1 is power-neutral while it tumbles in beacon mode, and the battery is the clock of the first hours (Chapter 8).

A uniform tumble is a model. Tip-off from a dispenser produces a spin about some axis that the magnetic and gravity-gradient torques then slowly redistribute, and while it lasts the generation depends on that axis. Table 13.6 gives the orbit-average generation for a flat spin whose axis points at the Sun, which is the extreme: only the face on the spin axis sees the Sun.

**Table 13.6** — Orbit-average generation and balance of stowed EOSAT-1 in beacon mode for a uniform tumble, three flat-spin cases and the wings deployed (eclipse fraction 0.372).

| Attitude | Generation (W) | Balance at 9.3 W (W) |
|---|---|---|
| Uniform tumble | 9.05 | −0.25 |
| Spin axis on the Sun, +X face (0.060 m²) sunward | 10.97 | +1.67 |
| Spin axis on the Sun, +Z face (0.018 m²) sunward | 3.29 | −6.01 |
| Spin axis on the Sun, −Z face (no cells) sunward | 0.00 | −9.30 |
| Uniform tumble, both wings deployed | 20.03 | +10.73 |

*[Source: `analysis/ch13_separation.py` §D; `eps.yaml` solar_panels]*

The −Z case is the battery-only bound used in Chapter 8: 4.75 hours from the 90 % separation state of charge to the under-voltage level at 45.8 %, with every hour of the timer free because nothing is powered.

### 13.6.2 Detumble and the wings

The dispenser's tip-off is specified below 10 °/s; the simulator separates EOSAT-1 at 0.8–2.0 °/s per axis, and the attitude design notes record a magnetic detumble from 14 °/s reaching the 0.5 °/s exit guard in 4 322 s, 0.76 of an orbit (`aocs.yaml`; `[EXTENSION X6]`). Detumbling needs the attitude electronics, the magnetometer and the magnetorquers powered, which in EOSAT-1's LEOP order happens after the wings are out (O1, Chapter 14).

Table 13.6 shows why the wings come first. Deployed, even on a spacecraft still tumbling, the two 0.120 m² wings take the orbit-average generation from 9.05 W to 20.03 W, and the balance from −0.25 W to +10.73 W. The deployment itself costs 0.96 Wh (two wings, 2 A for 30 s each at 28.8 V), which the improved balance repays in 5.4 minutes. Each S-band command costs 0.417 Wh through the 300 s transmitter hold at 5 W (`simulation.yaml ttc.auto_tx_hold_s`), so the first contact's commanding is cheap against the battery as long as it leads to the deployment within that contact or the next.

### 13.6.3 A missed first pass: answering finding V2-DR-10

The LEOP plan has to survive the realistic failure of the first contact: the pass is missed through a station fault, a pointing error or a late prediction. Chapter 8 found that the stowed spacecraft can be power-negative for hours in a flat spin about its major axis, and its finding V2-DR-10 asks this chapter whether the station passes leave at least two contacts inside the battery-only endurance. The energy question is whether the battery covers the time to the next usable pass if the spacecraft happens to be in the worst attitude of Table 13.6. The sweep of §13.5.2 gives the worst-case time from separation to the second usable pass: 6.12 h for Iqaluit and Troll and 2.87 h for the five-station network. Subtracting the 30.5 minutes with nothing powered and adding the 9.3 W load to the 45.8 % under-voltage level gives the separation state of charge each case needs, listed in Table 13.7.

**Table 13.7** — Separation state of charge needed to reach the under-voltage level no earlier than the worst-case first or second usable pass, with no Sun at all (battery-only bound).

| Stations | Worst first pass (h) | SoC needed (%) | Worst second pass (h) | SoC needed (%) |
|---|---|---|---|---|
| Iqaluit + Troll | 4.54 | 83.3 | 6.12 | 98.0 |
| All five | 1.87 | 58.5 | 2.87 | 67.8 |

*[Source: `analysis/ch13_separation.py` §F]*

With the configured 90 % separation state (`simulation.yaml`; `[EXTENSION X5]`) and the two-station LEOP network, EOSAT-1 covers a worst-case first pass with no Sun (83.3 % needed) but not a missed first pass followed by the worst-case wait (98.0 % needed). The answer to V2-DR-10 is therefore no for the two-station plan and yes for the five-station network. The options, which extend those of Chapter 8, are:

- **(a) Plan LEOP on all five stations.** The requirement falls to 67.8 %, leaving 22 percentage points of margin at 90 %. The cost is booking Svalbard, Inuvik and O'Higgins for the first day, which is a contract matter for the ground segment (O1, Chapter 10).
- **(b) Separate at a higher state of charge.** The engine's `configure_separation_state()` uses 95 % (`[EXTENSION X5]`; V2-DR-06); even that falls short of 98.0 %, and holding a pack near full charge for weeks costs calendar life.
- **(c) Reduce the beacon-mode load.** A UHF beacon duty cycle, or a boot loader that sleeps the receiver between listening windows, lowers the 9.3 W; each watt saved extends the battery-only endurance by about half an hour at this energy.
- **(d) Accept the bound as conservative.** The −Z-sunward spin is one attitude among many and the uniform tumble is power-neutral; the review may accept the residual risk if the LEOP plan contains option (a) as the response to a first missed pass.

The recommended disposition is (a) as the plan, with (d) as the argument for not changing the spacecraft. Chapter 12 takes the 83.3 % first-pass figure, rounded to 84 %, as the floor below which the separation state of charge must not fall during storage.

---

## 13.7 Hand-over to operations

### 13.7.1 Who holds the spacecraft when

Responsibility for EOSAT-1 passes through four hands between the close-out of Chapter 12 and the end of LEOP. Figure 13.3 shows the sequence.

![Figure 13.3](figures/out/fig_v2_13_3_handover.png)

**Figure 13.3** — Hand-over sequence from the EOSAT-1 launch team through the integrator and the launch provider to the operations team. Drawn by `figures/scripts/fig_v2_13_3_handover.py`.

The launch team hands the integrated dispenser to the integrator at close-out, about L-30 days, with a signed close-out record. The integrator hands the dispenser to the launch provider for mating and harness checkout. The launch provider commands the deployment and reports it through the deployer telemetry and a separation state. The operations team takes over from that report, but it cannot control the spacecraft until the first accepted command, and the time in between belongs to nobody in particular unless the plan assigns it. NASA's handbook treats this as a transition process in which the product, its documentation and the knowledge of the team that built it pass together to the team that will use it [NASASEH]. O1 Chapter 12 treats the matching readiness reviews from the operations side.

### 13.7.2 The hand-over package

The package is assembled during the campaign and frozen at close-out. Table 13.8 lists its contents for EOSAT-1.

**Table 13.8** — EOSAT-1 hand-over package from the launch team to the operations team.

| Item | Content | Source or owner | Needed by |
|---|---|---|---|
| As-flown configuration | Software image versions, parameter table, RBF and switch state at close-out, close-out photographs | Launch team (Ch 12) | LEOP-001 |
| Battery state | SoC at final charge, date, predicted SoC at separation | Launch team (Ch 12) | LEOP-002 |
| Mass properties | Measured mass, CG and inertia | Launch team (Ch 11) | Flight dynamics, AOCS |
| Separation data | Deployer door and wagon telemetry, separation time, slot orientation, OPM of stage or CubeSat | Launch provider via integrator | Flight dynamics, within an hour |
| Catalogue registration | 18 SDS registration record and contact details | Launch team (Ch 14) | Flight dynamics |
| Predictions | First-day OEM and pass list for all five stations, with search parameters | Flight dynamics | Stations, L-1 d and after separation |
| Silent-pass list | Passes expected silent, with reasons | Flight dynamics, flight director | Ground controllers |
| Beacon information | UHF frequency, format, decoder, amateur reporting address | Launch team | Amateur network, before launch |
| Open items | Waivers, deviations, open non-conformances (Ch 11) | Launch team | Flight director |

The package is the operations team's first input in the same way the ICD was the launch team's (Chapter 5). An item missing from it surfaces in LEOP as an anomaly that is not an anomaly: an unexpected beacon value that was the close-out state, a pass that was always going to be silent.

### 13.7.3 When the hand-over is complete

The hand-over ends at an event, which the LEOP plan should name. For EOSAT-1 the natural event is the first accepted telecommand and the application boot of LEOP-001, after which the spacecraft is a two-way system under the operations team's control. The launch team stays on console until then, because it is the team that knows how the spacecraft was closed out, and it is released by the flight director's poll at the end of LEOP-001. From there the spacecraft is O1's.

---

## 13.8 Worked example: EOSAT-1 from separation to first contact

**Inputs.**

- Orbit: TLE of `orbit.yaml`, mean motion 15.24 rev/day; separation at `t0_epoch` 2026-08-20 12:00:00 UTC.
- Separation: 1.5 m/s [ASSUMPTION A5], direction unknown (three axes computed).
- Timers: separation timer 1 800 s (`simulation.yaml`); first RF 31.67 min (H4b); X8 first RF 45.0 min.
- Stations: Iqaluit and Troll for LEOP, five-station network for comparison (`orbit.yaml`), 5° masks.
- Power: body cells 0.198 m², K = 291.2 W/m², beacon-mode load 9.3 W, battery 100 Wh at 90 % (`eps.yaml`, `simulation.yaml`), under-voltage level 45.8 %.

**Method.** CW closed form for the relative motion, checked by numerical two-body integration (§13.2); secular along-track error for the prediction (§13.3); SGP4 station passes, checked against the simulator's propagator (§13.5); orbit-average power for a uniform tumble with the A/4 rule, checked by Monte Carlo in the baseline script (§13.6). All in `analysis/ch13_separation.py`.

**Results.**

1. At the antenna deployment (30.0 min) EOSAT-1 is 4 962 m from the stage for an along-track push, 4 015 m for a radial push and 1 234 m for a cross-track push. At the first RF of the configured design (31.67 min) it is a little further; at 45 minutes the along-track case has reached 12 558 m.
2. A radial push returns EOSAT-1 to within 2.5 m of the stage after one orbit (two-body), so the separation geometry is the launch provider's to manage.
3. If the stage's vector is used without the ejection, the along-track error is 27.0 km after 2 h and 383.4 km after 24 h, which already exceeds the Iqaluit beamwidth at 1 000 km range after 2 h.
4. The first Iqaluit pass (AOS 14.0 min) is silent; the first usable LEOP contact is Troll at 69.7 min under both timer designs. Over all separation times the median wait is 72.7 min configured and 85.8 min with X8, and X8 moves the first contact to a later pass for 14.9 % of separation times.
5. The stowed spacecraft is power-neutral (−0.25 W) in a uniform tumble; the battery covers the worst-case first LEOP pass with no Sun (83.3 % needed of 90 %) but not a missed first pass with two stations (98.0 % needed), which answers finding V2-DR-10 in favour of a five-station LEOP network.

**Sanity checks.** The CW and two-body ranges agree within 4 m at 45 min. The period change of 2.23 s per m/s matches O1's 2.2 s. The along-track error after 24 h for 1.5 m/s, 383 km, is the secular estimate $3\times1.5\times86\,400 = 389$ km less the bounded periodic term. The pass list matches the simulator's within 12 s. The power-neutral balance repeats NUMBERS.md H3e.

---

## Summary

Separation hands EOSAT-1 from the launch provider to the operations team with nothing but the agreements of the interface to bridge the gap. The CW equations show that a 1.5 m/s push puts the spacecraft 1.2–5.0 km from its stage at the 30-minute deployment and up to 12.6 km at 45 minutes, and that a radial push brings it back after one orbit. The launcher's state vector is good for the first pass or two; its along-track error grows at three times the unmodelled ejection speed, passing an Iqaluit beamwidth within two hours, so the ICD should ask for a state that includes the ejection and the plan should replace prediction with GPS or tracking quickly. Among tens of co-passengers, prior registration, Doppler timing and UHF listening identify the spacecraft. For EOSAT-1 the first LEOP contact comes 70 minutes after a separation at the simulator epoch and 73 minutes at the median over a day; the compliant X8 timer adds about 13 minutes on average. The stowed spacecraft is power-neutral while tumbling, deploying the wings repays its energy in minutes, and a missed first pass on a two-station LEOP network exceeds the battery's worst-case endurance, which the five-station network resolves (finding V2-DR-10). The hand-over package and a named completion event close the launch interface.

---

## Problems

**13.1** **Recontact.** EOSAT-1 separates with 0.5 m/s purely radially. (a) Give the maximum along-track excursion from the stage in the CW model. (b) A two-body integration gives the minimum range near one period. Explain why it is not zero and what makes recontact unlikely in practice.

**13.2** **Dispersion.** The ejection velocity is modelled, with a residual along-track uncertainty of 0.2 m/s. Compute the along-track position error and the AOS time error after 24 h.

**13.3** **Doppler identification.** Two objects from the same dispenser differ by 1.5 m/s along-track. Six hours after separation, a station records a pass with a 600 km minimum range at 2 200 MHz. Estimate the TCA difference and the frequency difference near TCA; repeat for a 1 500 km minimum range.

**13.4** **Cross-track separation.** Explain why a 1.5 m/s cross-track push leaves EOSAT-1 only 201 m from the stage at 45 minutes, and at what time the range returns to zero.

**13.5** **Top of the band.** The EXOpod Nova ejection band extends to about 2.4 m/s. For a purely along-track 2.4 m/s push compute the drift per orbit, the period change and the range at 45 minutes; for 1.2 m/s, the range at 30 minutes.

**13.6** **Wings first.** Using Table 13.6, compute how long the orbit-average balance with the wings out takes to repay their deployment energy, and the battery energy saved over the 4 322 s detumble if the wings are deployed before detumbling rather than after.

**13.7** **Separation-state floor.** Show that a separation state of charge of 83.3 % lets EOSAT-1 reach the worst-case first Iqaluit or Troll pass with no Sun, given the receiver-on time of 30.5 min, the 9.3 W load and the 45.8 % under-voltage level.

**13.8** **Hand-over checklist.** Write the hand-over checklist for EOSAT-1 as a one-page form, with the signature that marks the transfer of responsibility.

**13.9** **Registration content.** List what EOSAT-1's team should send to the Space Defense Squadrons before launch, and explain how each item shortens identification after separation.

**13.10** **Fly it.** Start the open simulator in phase 1 (separation timer) at the configured epoch. Before running, predict the time of the first beacon frame and the station of first S-band contact; then run at ×10 and compare.

### Answers

13.1 (a) $4\Delta v/n$ = 1 805 m. (b) 0.28 m; the second-order energy change raises the orbit slightly so the return is not exact. Stage manoeuvres, differential drag and the ±7.5° cone make a pure radial push and an undisturbed return unlikely, but the analysis belongs to the launch provider.
13.2 51.1 km (CW; the secular term alone gives 51.8 km); 6.71 s.
13.3 13.4 s; 9.5 kHz at 600 km (slope 709 Hz/s), 3.8 kHz at 1 500 km (284 Hz/s).
13.4 $z = (\Delta v/n)\sin nt$ is 1 234 m at 30 min and returns to zero at half a period, 47.2 min; at 45 min $\sin nt$ is small.
13.5 40.82 km per orbit; 5.36 s; 20 092 m at 45 min; 3 970 m at 30 min for 1.2 m/s.
13.6 5.4 min. With the wings out first the balance is +10.73 W instead of −0.25 W over 4 322 s, so (10.73 + 0.25) × 4 322/3 600 = 13.2 Wh more in the battery at the end of detumble (orbit-average figures).
13.7 (83.3 − 45.8) % of 100 Wh = 37.5 Wh; 37.5/9.3 = 4.03 h; 4.03 + 0.51 = 4.54 h, the worst first pass.
13.8 Open answer; it should include every row of Table 13.8 and end with the flight director's signature at the first accepted telecommand.
13.9 Open answer: expected separation time and state, object description, transmitter frequencies, operator contact, and later the first ephemeris; see [SDSHB].
13.10 First UHF beacon frame at about 31.7 min; first S-band contact at Troll, AOS 69.7 min, after a silent Iqaluit pass.

---

## References

- [CCSDS502] CCSDS, *Orbit Data Messages*, CCSDS 502.0-B-3, April 2023.
- [CDS14] Cal Poly, *CubeSat Design Specification*, Rev. 14.1, 2022.
- [CS101] NASA CSLI, *CubeSat 101*, 2017.
- [EXONOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [NASASEH] NASA, *Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2017.
- [NEWMAN22] Newman, L., "Safe Space Conduct: NASA Best Practices for SmallSats", SmallSat 2022 (further reading on conjunction practice after separation).
- [OMALIA19] O'Malia, K. et al., "Needle in a Haystack", SmallSat 2019.
- [OPSSAT19] ESA, "OPS-SAT in orbit", 20 December 2019.
- [SDSHB] 18th and 19th SDS, *Spaceflight Safety Handbook for Satellite Operators*, v1.7, 2023.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, v11, 2026.
- O1, *Spacecraft Mission Operations*, Chapters 10, 12 and 14.

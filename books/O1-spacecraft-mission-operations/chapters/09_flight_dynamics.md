# Chapter 9 — Flight Dynamics Operations

> **Recommended background.** CCSDS 502.0-B-3 (Orbit Data Messages); CCSDS 504.0-B-2 (Attitude Data Messages); CCSDS 508.0-B-1 (Conjunction Data Message); NASA, *Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Rev. 2, Volume 1 (2026). This chapter builds on the orbit and environment analysis of *Concurrent Spacecraft Design* Chapter 7 and on the contact geometry of its Chapter 17 §17.2. It uses the planning cycle of Chapter 8, which consumes the products described here. The mathematics of orbit determination and conjunction assessment belongs to the companion volume *Space Situational Awareness Analysis*; this chapter covers what the operations team does with the results.

Flight dynamics is the part of operations that knows where the spacecraft is, where it will be, and where it is pointing. Every other position depends on it: TT&C needs pass times and Doppler predictions, Power and Thermal need eclipse times, Payload Operations needs imaging opportunities, planning needs all of them, and the Flight Director needs to know when the orbit itself has to be changed. This chapter describes the flight dynamics products an operations team uses, how pass and eclipse predictions are made and how quickly they go stale, the attitude products, how a manoeuvre is planned and flown at operations level, and how the team responds when a screening service warns that another object will pass close by.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain the difference between a two-line element set, an orbit mean-elements message and an ephemeris, and choose the right product for a given use
2. Produce and interpret a pass and eclipse prediction, and state how its accuracy depends on the age of the orbit solution
3. Describe the flight dynamics inputs to an attitude timeline and to momentum management
4. Plan an orbit manoeuvre at operations level: design, health check, authorisation, upload, execution and post-burn orbit determination
5. Respond to a conjunction data message by triaging, assessing against a decision threshold, and deciding whether to manoeuvre
6. Identify who holds each decision in the conjunction-response process

Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

---

## 9.1 The flight dynamics position and its products

On EOSAT-1 the flight dynamics duty sits at the Flight Dynamics console, which also carries attitude and orbit control (Chapter 4 gives the canonical position table). In larger organisations flight dynamics is a separate team, often in a separate room, delivering products to the control room on a schedule. Either way, the work is the same: maintain the best knowledge of the orbit and attitude, predict them forward, and design any change to them.

**Table 9.1** — Flight dynamics products and their users.

| Product | Content | Main users | Typical refresh |
|---|---|---|---|
| Orbit solution | Current state and its uncertainty, from tracking, on-board GPS or a public catalogue | Flight dynamics itself; screening services | Daily, and after any manoeuvre |
| Orbit prediction (ephemeris) | Predicted positions over the planning horizon | Planning; stations; screening services | Daily |
| Pass predictions | Per station: AOS, closest approach, LOS, peak elevation, azimuth profile, range and Doppler | TT&C; ground-station duty; planning | Daily; before each worked pass if the orbit has changed |
| Eclipse predictions | Umbra and penumbra entry and exit times | Power and Thermal; planning | Daily |
| Imaging opportunities | Times and geometry when targets are in view and sunlit | Payload Operations; planning | Daily |
| Attitude timeline | Planned attitude modes and pointing over the horizon; sensor-blinding windows | AOCS; planning | With each plan |
| Manoeuvre plan | Velocity change, direction, epoch, duration, predicted orbit after the burn | Propulsion; Flight Director; planning; screening services | When needed |
| Conjunction assessment | Close-approach events and their risk | Flight Director; mission manager | Continuous (several screenings a day) |

Each of these products is a prediction, made from a model, starting from a measured state with an uncertainty, so each must carry an epoch and an indication of its accuracy.

---

## 9.2 Orbit products

### 9.2.1 Element sets and the SGP4 family

Most small missions start from a two-line element set (TLE): the format in which the United States space surveillance network has long published the orbits of catalogued objects. A TLE carries **mean elements**: orbital elements averaged in a particular way, intended to be propagated with the SGP4/SDP4 family of models and with no other. Propagating a TLE with a different model, or treating its elements as the osculating elements of a numerical propagator, gives wrong answers. Vallado and colleagues' revision of the SGP4 reference code is the standard public description of the model.

The EOSAT-1 baseline TLE has a mean motion of 15.24 revolutions per day, which gives a period of 94.5 minutes, and an inclination of 97.39°, the sun-synchronous value for that mean motion. Its epoch is 20 August 2026, 12:00 UTC, and the right ascension of its ascending node puts the local time of the ascending node near 10:00. Propagated over an orbit, the geodetic altitude varies between 503 and 530 km, with a mean of 513 km. The simulator's mission start epoch is set equal to the TLE epoch on purpose, because SGP4 accuracy degrades as the prediction moves away from the epoch of the elements.

*[Source: Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753]*
*[URL: https://celestrak.org/publications/AIAA/2006-6753/]*

### 9.2.2 Beyond the two-line format

The two-line format is running out of room. Its catalogue-number field holds five digits, and its two-digit year has already caused problems. CelesTrak, a widely used public distributor of element sets, has offered the same general-perturbations data in the CCSDS Orbit Mean-Elements Message (OMM) format since 2020 and recommends that operators move to it. The OMM carries the same mean elements, with full dates and room for larger catalogue numbers, in XML or key-value text.

The OMM is one of four messages defined in CCSDS 502.0-B-3, *Orbit Data Messages* (Issue 3, April 2023). Table 9.2 summarises them in this book's words.

**Table 9.2** — The four CCSDS orbit data messages and their operational use.

| Message | Carries | Typical use in operations |
|---|---|---|
| Orbit Parameter Message (OPM) | A single state vector at an epoch, optionally with covariance and planned manoeuvres | Handing a state to another agency or a launch provider; describing a planned burn |
| Orbit Mean-Elements Message (OMM) | Mean elements for a named model (for example SGP4) | Distributing and receiving catalogue-style orbits; the modern replacement for TLEs |
| Orbit Ephemeris Message (OEM) | A time series of states, optionally with covariance | Sharing predicted ephemerides with screening services and stations |
| Orbit Comprehensive Message (OCM) | A flexible combination of states, covariance, manoeuvres and physical properties | Detailed exchange between operators and space-traffic services |

*[Source: CCSDS 502.0-B-3, Orbit Data Messages, Issue 3, April 2023; CelesTrak, "A New Way to Obtain GP Data (aka TLEs)", T. S. Kelso, 2020, updated 2025]*
*[URL: https://celestrak.org/NORAD/documentation/gp-data-formats.php]*

### 9.2.3 Where the orbit comes from

An operations team has three sources of orbit knowledge, and uses them together.

- **The public catalogue.** Shortly after launch the space surveillance network catalogues the spacecraft and publishes element sets. They are free and need no effort from the operator, but they arrive with a delay, can be confused with other objects from the same launch in the first days, and say nothing about manoeuvres until after the fact.
- **Ground tracking.** Ranging and Doppler measurements from the operator's own stations, fitted by an orbit determination process. Accurate and under the operator's control, but it needs tracking passes and an orbit determination capability.
- **On-board navigation.** A GPS receiver gives position and velocity directly. EOSAT-1 carries one, and its initial orbit determination card (LEOP-003) is the last card of LEOP: it checks that the GPS navigation solution is downlinking with a three-dimensional fix, compares the measured orbit with the launcher's prediction, distributes refined elements to flight dynamics and to the ground stations, and then declares the end of LEOP.

In the first passes after separation, the launcher's predicted elements are all the team has. Chapter 14 describes how a team acquires a spacecraft with an uncertain orbit; for flight dynamics, the first orbit solution from real measurements is a milestone, after which every prediction improves.

### 9.2.4 Orbit determination at operations level

Orbit determination fits a model orbit to measurements and reports both the best estimate and its uncertainty, usually as a covariance. The analysis behind it is the subject of *Space Situational Awareness Analysis*. At the console the team needs to check four things about any orbit solution it is given:

1. **Epoch and age.** When was the solution valid, and how far forward is it being used?
2. **Residuals.** Did the fit agree with the measurements, or did some measurements disagree by more than their noise?
3. **Covariance.** How uncertain is the position, especially along the track, where uncertainty grows fastest?
4. **Manoeuvres.** Does the solution include every burn performed since the last one, and does the prediction include every burn planned?

A solution that fails any of these checks should not be used to time a dump, a burn or a conjunction decision.

---

## 9.3 Pass and eclipse prediction

### 9.3.1 Passes

A pass prediction propagates the orbit forward, computes the elevation of the spacecraft above each station's horizon at small time steps, and reports when it crosses the station's elevation mask. For each pass the product gives AOS, time of closest approach, LOS, peak elevation, the azimuth track for antenna pointing, and the range and range rate, from which the station computes its Doppler correction.

EOSAT-1's five stations all use a 5° mask. Over 48 hours from the mission epoch the propagator gives 103 passes, 51.5 per day, with a mean duration of 7.5 minutes and a longest pass of 9.5 minutes (Chapter 8, Table 8.1). On the highest pass in that window, over Svalbard with a peak elevation of 85°, the slant range runs from 514 km overhead to about 2100 km at the mask, and the range rate peaks at about 7.1 km/s. At EOSAT-1's 2200 MHz downlink that is a Doppler shift of up to about ±52 kHz, and about ±48 kHz on the 2025 MHz uplink. The station must follow it; Chapter 10 treats this at operations level and *Signals from Orbit* explains the physics.

### 9.3.2 How predictions go stale

The error in a predicted pass time grows with the age of the orbit solution, mostly along the track, because a small error in the orbit's period accumulates every revolution. Atmospheric drag at 513 km, which varies with solar activity, is the largest unmodelled effect for EOSAT-1. A manoeuvre is a deliberate version of the same thing.

The operational rule is to set a maximum age for the prediction used for each purpose, and to write it into the procedures. EOSAT-1's cards do this: the pass start-up card (NOM-001) requires a trajectory prediction less than 4 hours old, and the card for no telemetry at pass start (CTG-019) requires the orbit prediction to have been propagated within the last 6 hours, because a stale prediction is one of the first ground-side causes of a silent pass.

A manoeuvre shows how quickly passes move. A prograde velocity change of 1 m/s raises EOSAT-1's semi-major axis by about 1.8 km. The longer period makes the spacecraft arrive about 2.2 s later at each revolution, so after 24 hours it reaches a given point about 34 s later than the old prediction said. For a 7-minute pass with a high-rate dump time-tagged against the old prediction, 34 s matters, and after several days it matters a great deal. After every burn, flight dynamics must deliver a new orbit, and planning must re-time everything that depends on it.

### 9.3.3 Eclipses

Eclipse predictions use the same orbit propagation and a model of the Earth's shadow. EOSAT-1's ground segment uses one shadow model everywhere, a conical umbra and penumbra with a spherical Earth and a finite solar disc, so that the simulator, the planner and the control system cannot disagree about when the spacecraft enters eclipse.

On the epoch day EOSAT-1 has 15 eclipses, each about 33.6 minutes long, an eclipse fraction of 0.355. Over a year the simulator's power analysis finds the beta angle (the angle between the orbit plane and the Sun direction) between 20.8° and 31.2° in magnitude and the eclipse fraction between 0.351 and 0.372. A dawn–dusk orbit would have long eclipse-free seasons, but EOSAT-1's mid-morning orbit has eclipses on every orbit, all year, so the eclipse-transition card (NOM-010) is a nominal card, flown routinely, and Power and Thermal want the eclipse times in every daily product.

<!-- FIG: Pass and eclipse geometry over one EOSAT-1 orbit. Polar ground-track map (north polar view) showing one revolution, the five stations with their 5° visibility circles, the sunlit and eclipse portions of the track (eclipse shaded), and annotations for AOS/LOS at Svalbard and Inuvik. Inset: elevation vs time for the Svalbard pass with the 5° mask and 10° high-rate gate. Data source: scripts/D3_calc.py propagation of orbit.yaml TLE at the t0 epoch; stations from orbit.yaml. House style. -->

![Figure 9.1](figures/out/fig_b2_09_1_pass_eclipse_polar.png)

**Figure 9.1** — Pass and eclipse geometry for one EOSAT-1 revolution, seen from above the North Pole (left) and the South Pole (right). The station visibility circles at a 5° mask overlap at high latitude, which is why the five-station network gives 51 passes a day. The eclipse arc crosses the southern hemisphere on the night side; the inset shows the elevation profile of one Svalbard pass with the 5° mask and the 10° high-rate gate.

---

## 9.4 Attitude products

Flight dynamics also predicts where the spacecraft will be pointing, and what it will see from there. On a small spacecraft much of this work is done on board by the attitude control software; the ground's job is to plan, predict and check.

The attitude products an operations team uses are:

- **The attitude timeline**: the sequence of attitude modes and pointing targets the plan requires (nominal Earth pointing, fine pointing for imaging, an inertial hold for a retrograde burn, sun pointing in safe mode), with the slews between them.
- **Sensor exclusion predictions**: times when the Sun, the Moon or the Earth's limb will enter a star tracker's field of view. A blinded star tracker degrades the attitude solution, and an imaging acquisition or a gyro calibration scheduled during a blinding window will be refused or degraded. EOSAT-1 carries two star trackers, both on the zenith face, with one canted 45° so that at least one is usually clear.
- **Momentum predictions**: how fast the reaction wheels accumulate momentum under the environmental torques of the planned attitude, and therefore when a desaturation is needed. EOSAT-1 desaturates with magnetorquers; the activity is booked at 30 minutes with a 60-minute on-board timeout, and it cannot run in fine pointing or during imaging (Chapter 8).
- **Attitude reconstruction**: after the event, the attitude history from telemetry, used to check pointing accuracy and to geolocate images.

CCSDS 504.0-B-2, *Attitude Data Messages* (Issue 2, January 2024), defines standard formats for exchanging attitude: a parameter message for a single attitude state, an ephemeris message for a time series, and a comprehensive message for richer exchanges. A small mission rarely exchanges attitude data outside its own team, but a mission that shares imagery for geolocation, or that coordinates with another spacecraft, will.

---

## 9.5 Manoeuvres at operations level

### 9.5.1 EOSAT-1's propulsion

EOSAT-1 carries an NPT30-I2-class iodine gridded-ion thruster: 0.378 kg of iodine stored as a solid, a thrust of 0.80 mN at 60 W, and a design specific impulse of 1165 s. On a 12.0 kg dry spacecraft, the rocket equation gives

$$\Delta v = I_{\text{sp}}\, g_0 \ln\frac{m_\text{dry} + m_\text{prop}}{m_\text{dry}}$$

which is about 354 m/s on the full load, against the 65.8 m/s the mission needs. The limits lie elsewhere: firing time (about 283 h of a 1500 h rating), the number of firings (about 848) and daylight power, since every arc draws 60 W. Chapter 2 describes the thruster from the operator's view.

Propellant is spent on three kinds of manoeuvre:

- **Orbit maintenance**: small prograde burns to make up altitude lost to drag;
- **Collision avoidance**: small burns to change the time of arrival at a predicted close approach (§9.6);
- **Disposal**: the end-of-life arcs that lower the orbit so that it decays in time (Chapter 19).

The disposal is mandatory, and its velocity change, firing hours and firings are reserved from the first day. EOSAT-1's manoeuvre-planning card (NOM-004) treats the remaining velocity change as a safety budget rather than a fuel gauge: every routine burn spends margin that collision avoidance and disposal may later need, and the card sets a floor below which routine burns are refused. Only a credible conjunction threat may be allowed to erode the reserve, and only on the Flight Director's decision.

### 9.5.2 From need to burn

A manoeuvre is a chain of cards with clear ownership at each link.

1. **Design (Flight Dynamics).** Compute the velocity change, direction and burn epoch, the predicted burn duration, and the predicted orbit and pass times after the burn. For drag make-up, the semi-major axis lost since the last burn is restored at about 1.8 km per m/s. At 0.80 mN, 1 m/s takes about 4.3 h of firing on EOSAT-1, so a manoeuvre is a train of 20-minute arcs of 0.078 m/s, one per orbit. A burn against the direction of flight requires a 180° yaw, because the thruster points along one body axis.
2. **Health check (Propulsion).** Reservoir temperature, iodine mass, neutraliser states, inhibit status and remaining velocity change. Any fault stops the chain and calls the propulsion anomaly card (CTG-028).
3. **Authorisation (Flight Director).** The manoeuvre vector and the execution pass are approved; conflicting activities are removed from the plan; power is checked.
4. **Upload.** The burn parameters and the arm and execute commands are loaded as time-tagged commands, or flown live during a pass. EOSAT-1's arming sequence has a 300 s window: the arm command must follow the burn set-up within that time.
5. **Execution (NOM-013).** The iodine reservoir is warmed for about 12 minutes to at least 80 °C and handed to its thermostat; the attitude control is placed in a burn-capable mode; the arc ignites (60 s) and fires; the spacecraft disarms and the reservoir heater is switched off, because a warm reservoir loses iodine vapour.
6. **Post-burn orbit determination.** New tracking or GPS data, a new orbit solution, new pass and eclipse predictions, and a check of the achieved velocity change against the plan. This step is mandatory even if the burn was aborted, because a partial burn has still changed the orbit.

### 9.5.3 Interlocks and aborts

A spacecraft that can change its own orbit protects itself against doing so wrongly. EOSAT-1's propulsion will not arm unless all of the following hold: iodine reservoir between 80 and 110 °C; at least 19 g of iodine; a healthy neutraliser selected; attitude control in nominal, fine-pointing or inertial mode with an attitude error of at most 2°; battery state of charge at least 45 %; mission phase nominal or later; and the spacecraft in sunlight. During the arc it aborts if the attitude error exceeds 2°, the reservoir falls below 75 °C or exceeds 110 °C, the spacecraft enters eclipse, the selected neutraliser fails, or the arc exceeds 1800 s.

For the planner these interlocks become constraints: the whole arc must be in daylight, as well as the activity start, because about 12 minutes of warm-up, a 1-minute ignition and a 20-minute arc take 33 minutes of a sunlit period of about 61 minutes. EOSAT-1's planning configuration records exactly this failure: a manoeuvre whose activity began in daylight but whose burn fell in eclipse was refused at arming.

---

## 9.6 Conjunction screening and response

A conjunction is a predicted close approach between the operator's spacecraft and another catalogued object. Low Earth orbit is crowded with active spacecraft, spent stages and debris, and an operator of a LEO spacecraft should expect to receive warnings regularly. This section covers the operator's response. How the risk is computed is the subject of *Space Situational Awareness Analysis*.

### 9.6.1 Who screens

Few operators screen their own spacecraft against the whole catalogue. The screening is done by a service that holds the catalogue, compares every object's predicted trajectory with the operator's, and issues a warning when two are predicted to pass within a screening volume.

For most operators that service has been the United States Space Force: the 18th Space Defense Squadron maintains the catalogue and the 19th Space Defense Squadron performs conjunction assessment, posting conjunction data messages to operators with an account on space-track.org. NASA's conjunction assessment handbook describes this arrangement and notes an important limit: the screening service issues notifications of predicted close approaches; the risk assessment and the decision to act remain with the owner or operator, or with someone the operator engages.

At the time of writing (late 2026) the United States Office of Space Commerce is introducing a civil service, the Traffic Coordination System for Space (TraCSS), intended to take over basic safety services for civil and commercial operators. Operator registration opened in May 2026, and the office states that space-track.org will not be switched off. Commercial screening services also exist. A new mission should check which service covers it, register early, and supply its ephemeris.

*[Source: NASA, Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook, NASA/SP-20205011318/REV2-VOL1, August 2026, §2–§4; Office of Space Commerce, "TraCSS Frequently Asked Questions"]*
*[URL: https://ntrs.nasa.gov/citations/20260000453]*

### 9.6.2 What a conjunction data message contains

The conjunction data message (CDM) is standardised in CCSDS 508.0-B-1 (June 2013, with technical corrigenda to October 2021). In this book's words, a CDM carries:

- the time of closest approach (TCA);
- the predicted miss distance, and the relative position and velocity of the two objects at TCA;
- for each object: its identity, how its orbit was determined, its state at TCA and the covariance of that state;
- optionally, a probability of collision and the method used to compute it.

A CDM is a prediction made from two orbit solutions, each with its own uncertainty, and it will be updated as new tracking arrives. A sequence of CDMs for the same event is more informative than any single one.

*[Source: CCSDS 508.0-B-1, Conjunction Data Message, June 2013, with Technical Corrigendum 2, October 2021]*
*[URL: https://ccsds.org/publications/bluebooks/entry/3064/]*

### 9.6.3 The response process

<!-- FIG: Conjunction response decision flow. Start: CDM received (screening service). Triage: is the event credible and inside the review horizon? (secondary object, TCA, miss distance, data quality). Track: subscribe to updates; Pc and miss distance trend across successive CDMs. Assess: Pc vs threshold (1E-4 shown as an example), covariance realism, own-orbit freshness, planned manoeuvres included? Decision box at the manoeuvre commitment point: below threshold → monitor to TCA; above threshold → design avoidance options → screen each option (no new conjunction) → Flight Director decision (with mission manager) → coordinate with the other operator if active → upload and execute (NOM-004/NOM-013) → post-burn OD → share new ephemeris → close the event. Side note "lead time < 1 orbit: a CAM is no longer effective for EOSAT-1". Data source: NASA CA Handbook Rev. 2 Vol. 1 §6.3–6.4; EOSAT-1 NOM-004 deviations. House style. -->

![Figure 9.2](figures/out/fig_b2_09_2_conjunction_flow.png)

**Figure 9.2** — Conjunction response flow. A conjunction data message is triaged, tracked through its updates and assessed against a decision threshold. At the manoeuvre commitment point the team either continues to monitor or designs avoidance options, screens them, decides, coordinates, executes and shares the new ephemeris.

Figure 9.2 shows the response as a flow. Its stages are:

1. **Triage.** Is the event credible, and how far away is TCA? An event a week ahead with a large miss distance is logged and watched; an event a day ahead with a small miss distance and a well-determined secondary object gets attention now.
2. **Track.** Follow the updates. Is the miss distance shrinking or growing? Is the probability of collision rising as the covariance shrinks with new tracking, or falling?
3. **Assess.** Compare the risk with the mission's threshold. Check the quality of the inputs: is the operator's own orbit current and does the screening provider's ephemeris for the spacecraft include planned manoeuvres? Is the secondary object's covariance realistic?
4. **Decide.** At the **manoeuvre commitment point**, the latest time at which a decision still leaves enough time to plan, screen, upload and execute an avoidance manoeuvre, the team either commits to a manoeuvre or commits to accepting the risk.
5. **Plan and screen.** Design one or more avoidance options and have each screened, because an avoidance manoeuvre must not create a new close approach with a third object.
6. **Coordinate.** If the other object is an active, manoeuvrable spacecraft, contact its operator, so that both do not manoeuvre, or both stand still, on the same assumption.
7. **Execute and verify.** Fly the manoeuvre, determine the new orbit, deliver it to the screening service, and close the event when the new screening confirms the risk has gone.

### 9.6.4 Decision thresholds in public practice

Operators set their own thresholds. Two public examples show the common reference point.

NASA's handbook recommends pursuing mitigation when the probability of collision exceeds 1 in 10 000 (1 × 10⁻⁴), notes that some operators choose a more conservative value such as 1 × 10⁻⁵, and recommends that a mitigation manoeuvre reduce the probability by at least 1.5 orders of magnitude, to about 3 × 10⁻⁶ or less for a 10⁻⁴ threshold. It also recommends that operators share predicted ephemerides, including planned manoeuvres, with the screening service, and that they screen a planned manoeuvre before executing it.

ESA described its practice publicly in 2019, when its Earth-observation satellite Aeolus made an avoidance manoeuvre for a predicted close approach with a newly launched Starlink satellite. ESA's threshold was a collision probability above 1 in 10 000. The probability crossed it several days before the event and later rose to about 1 in 1000. ESA decided about a day before the predicted approach and raised Aeolus's orbit by about 350 m with burns half an orbit before closest approach. ESA had contacted the other operator days earlier; its head of space safety described the email-based coordination as an archaic process and called for automated, coordinated decisions.

*[Source: NASA CA Handbook Rev. 2 Vol. 1 (2026) §6.3–§6.4; ESA, "ESA spacecraft dodges large constellation", 2019]*
*[URL: https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation]*

**Table 9.3** — Decisions and decision-holders in conjunction response for a small mission like EOSAT-1 (this book's recommended allocation; Chapter 4 gives the authority matrix).

| Decision | Holder | Advised by |
|---|---|---|
| Is this event credible and worth tracking? | Flight Dynamics | Screening service data |
| Is the risk above the mission threshold? | Flight Dynamics | SSA analyst or external service, if engaged |
| Commit to a manoeuvre, or accept the risk | Flight Director | Flight Dynamics, Propulsion; mission manager for mission impact |
| Which avoidance option | Flight Director | Flight Dynamics (geometry, screening result), Propulsion (health, reserve), Planning (impact) |
| Spend reserve propellant below the routine floor | Flight Director, with the mission manager informed | Propulsion |
| Contact the other operator | Mission manager or Flight Director | Flight Dynamics |

The threshold itself is a mission-level decision, set before launch and recorded in the operations plan so that nobody has to choose it during an event.

### 9.6.5 Sizing an avoidance manoeuvre for EOSAT-1

For a small spacecraft with a weak thruster, the most efficient avoidance is usually a small along-track change made several orbits ahead. A small prograde or retrograde velocity change alters the orbital period, and the along-track displacement it produces grows roughly linearly with time, at about three times the velocity change multiplied by the elapsed time. For EOSAT-1:

- an along-track separation of 500 m at TCA needs about 29 mm/s one orbit ahead, 15 mm/s two orbits ahead, and 10 mm/s three orbits ahead;
- an arc of 0.05 m/s, about 13 minutes of firing, gives about 0.85 km one orbit ahead and 2.5 km three orbits ahead.

The velocity changes are tiny compared with the iodine budget. The binding constraint is time. Before the arc EOSAT-1 needs about 12 minutes of reservoir warm-up, then about 26 minutes of firing for 0.1 m/s, all in sunlight, a burn-capable attitude, and, in practice, a pass to upload and verify, so the manoeuvre-planning card states that a lead time of less than one orbit makes an avoidance manoeuvre ineffective, and that the team should then work with the screening service for a better solution rather than attempt a late arc. The decision must be taken early enough to be useful, which means that conjunction warnings are read every day, including at weekends.

### 9.6.6 Non-manoeuvrable spacecraft

Many CubeSats cannot manoeuvre. Their operators still have duties: keep the orbit and contact information registered with the screening service, flag the spacecraft as non-manoeuvrable so that the other party knows who must act, and coordinate with the other operator when a warning arrives. NASA's handbook also notes that objects in low orbit should be large enough, or carry enough help, to be tracked reliably. Some missions adjust attitude to change drag over days, but that is a slow and uncertain tool and cannot replace propulsion.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Products | Orbit, ephemeris, passes, eclipses, imaging opportunities, attitude timeline, manoeuvre plans, conjunction assessments; every product has an epoch and an accuracy |
| Orbit formats | TLE mean elements belong to SGP4 only; the CCSDS ODM (502.0-B-3) defines OPM, OMM, OEM and OCM; OMM replaces TLEs |
| EOSAT-1 orbit | 15.24 rev/day, 94.5 min, 97.39°, LTAN about 10:00, 503–530 km (mean 513 km) |
| Staleness | Errors grow along-track; procedures set maximum prediction age (4 h for pass start-up, 6 h in CTG-019); +1 m/s moves passes 34 s after 24 h |
| Eclipses | One shadow model everywhere; 15 eclipses a day of about 34 min; fraction 0.351–0.372 over the year |
| Attitude | Timeline, sensor-blinding windows, momentum predictions, reconstruction; ADM 504.0-B-2 |
| Manoeuvres | About 354 m/s on the full iodine load against 65.8 m/s needed; firing hours, firings and daylight power bind; disposal reserve protected; design → health → authorise → upload → execute → post-burn OD; interlocks become planning constraints |
| Conjunctions | Screening service notifies; operator assesses and decides; NASA and ESA use 1 × 10⁻⁴ as a mitigation threshold; decide at the commitment point; screen the manoeuvre; coordinate |
| EOSAT-1 CAM | 10–30 mm/s suffices for 500 m one to three orbits ahead; lead time is the limit (iodine is ample, and 0.05 m/s is a 13-minute arc); under one orbit is too late |

---

## Problems

1. **Format choice.** For each of the following, choose TLE/OMM, OEM, OPM or OCM and justify: (a) the screening service needs EOSAT-1's predicted trajectory for the next seven days including a planned burn; (b) a ground station needs pointing data for tomorrow's passes; (c) the launch provider delivers the injection state; (d) a hobbyist wants to track EOSAT-1.

2. **Wrong propagator.** A student propagates EOSAT-1's TLE with a numerical propagator, treating its elements as osculating, and finds the predicted AOS at Svalbard 40 s away from the station's own prediction one day later. Explain the likely cause and how to show it.

3. **Pass shift.** Using the result of §9.3.2, estimate how far a planned dump time-tagged against the pre-burn prediction is displaced (a) 12 hours and (b) three days after a prograde burn of 0.3 m/s. At which point does it fall outside a 360 s dump activity centred in a 410 s high-elevation arc?

4. **Eclipse product.** The Power and Thermal console asks for "tomorrow's eclipses". List the fields you would deliver, state the shadow model and its assumptions, and explain why delivering umbra times only might mislead the battery heater planning.

5. **Velocity budget.** Using the rocket equation and the values of §9.5.1, compute EOSAT-1's velocity change for an iodine load of 0.30 kg instead of 0.378 kg. Does velocity change still constrain the mission? Which resources do, and how should the operations plan track them?

6. **Manoeuvre chain.** Write the sequence of cards, owners and hold points for a drag make-up burn of 0.5 m/s on EOSAT-1, starting from the flight dynamics trend that shows the semi-major axis has decayed by 0.9 km. Include the post-burn steps and the products that must be reissued.

7. **CDM triage.** You receive three CDMs for the same event over two days, with TCA on day 3 at 14:20 UTC: (1) miss distance 1.2 km, probability 2 × 10⁻⁶; (2) 0.6 km, 3 × 10⁻⁵; (3) 0.35 km, 1.5 × 10⁻⁴. Describe what you do after each message, identify your manoeuvre commitment point given EOSAT-1's constraints, and state the decision and who takes it.

8. **Avoidance options.** For CDM (3) of Problem 7, propose two avoidance options for EOSAT-1 (direction, size, epoch) using §9.6.5, and list the checks each must pass before execution. Which would you prefer if the second option's burn falls in eclipse?

9. **Non-manoeuvrable case.** A 3U CubeSat without propulsion receives a CDM with a probability of 5 × 10⁻⁴ against an active, manoeuvrable spacecraft. Describe the operator's duties and actions, and what information they must give the other operator.

10. **Threshold setting.** Argue for a mission collision-probability threshold for EOSAT-1, considering the 10⁻⁴ public reference, the propellant reserve, the time needed to act, and the cost of a false alarm. Record your decision as it would appear in the operations plan.

---

## References

1. CCSDS, *Orbit Data Messages* (CCSDS 502.0-B-3), Recommended Standard (Blue Book), Issue 3, April 2023. [https://ccsds.org/publications/bluebooks/](https://ccsds.org/publications/bluebooks/)
2. CCSDS, *Attitude Data Messages* (CCSDS 504.0-B-2), Recommended Standard (Blue Book), Issue 2, January 2024. [https://ccsds.org/publications/bluebooks/](https://ccsds.org/publications/bluebooks/)
3. CCSDS, *Conjunction Data Message* (CCSDS 508.0-B-1), Recommended Standard (Blue Book), Issue 1, June 2013, including Technical Corrigendum 2 (October 2021). [https://ccsds.org/publications/bluebooks/entry/3064/](https://ccsds.org/publications/bluebooks/entry/3064/)
4. Krage, F. J. (ed.), *NASA Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Volume 1 (NASA/SP-20205011318/REV2-VOL1), NASA, August 2026. [https://ntrs.nasa.gov/citations/20260000453](https://ntrs.nasa.gov/citations/20260000453)
5. ESA, "ESA spacecraft dodges large constellation" (web article), European Space Agency, September 2019. [https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation](https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation)
6. Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, AIAA/AAS Astrodynamics Specialist Conference, 2006. [https://celestrak.org/publications/AIAA/2006-6753/](https://celestrak.org/publications/AIAA/2006-6753/)
7. Kelso, T. S., "A New Way to Obtain GP Data (aka TLEs)", CelesTrak, 27 May 2020, updated 3 September 2025. [https://celestrak.org/NORAD/documentation/gp-data-formats.php](https://celestrak.org/NORAD/documentation/gp-data-formats.php)
8. Office of Space Commerce, "TraCSS Frequently Asked Questions", U.S. Department of Commerce (web page, accessed November 2026). [https://space.commerce.gov/traffic-coordination-system-for-space-tracss/tracss-frequently-asked-questions/](https://space.commerce.gov/traffic-coordination-system-for-space-tracss/tracss-frequently-asked-questions/)
9. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 7 and 17.

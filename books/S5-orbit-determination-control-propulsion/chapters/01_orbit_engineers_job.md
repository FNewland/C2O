# Chapter 1 — The orbit engineer's job and the EOSAT-1 baseline

A small Earth-observation satellite carries an imager, a radio, a battery and a computer, and most of the people who build it think about those. Someone also has to think about where the spacecraft is, where it will be next week, how it got there and how it will leave. That person chooses the orbit and defends the choice at the early reviews, specifies how accurately the orbit must be known and designs the tracking that delivers it, sizes every manoeuvre and the propellant that pays for it, selects and qualifies the propulsion module, and plans the disposal that a licence now demands. On a large mission these are three or four jobs held by different teams; on a 6U CubeSat they are usually one engineer with help. This book is written for that engineer.

The chapter sets out what the discipline delivers, when in the life of a project each product is needed and who consumes it, and then reads EOSAT-1's orbit and propulsion baseline from the configuration files line by line. It closes with the conventions the rest of the book uses for altitude, frames, time and units, and with a note on the tools. The reader is assumed to know the material of D1, *Concurrent Spacecraft Design*: Keplerian elements, the Hohmann transfer, the rocket equation and a first estimate of orbital lifetime.

## Learning outcomes

By the end of this chapter you will be able to:

1. List the products of orbit determination, orbit control and propulsion engineering through ECSS phases 0 to F and name the reviews that consume them.
2. Extract EOSAT-1's orbit and propulsion baseline from `orbit.yaml` and `prop.yaml` and explain where each value comes from.
3. State the altitude, frame and time conventions of this book and convert between a TLE mean motion, a semi-major axis and a mean altitude.
4. Explain how this volume divides the work with D1, O1 (*Spacecraft Mission Operations*) and O3 (*Space Situational Awareness Analysis*).

---

## 1.1 What the discipline delivers

### 1.1.1 From mission requirement to orbit requirement

No customer asks for an orbit. They ask for a measurement: ocean colour over the western boundary currents, imaged under similar lighting on every visit, at a ground resolution of some tens of metres, for three years. The orbit engineer turns that into numbers the rest of the design can use. Similar lighting means a Sun-synchronous orbit with a fixed local time of the ascending node (LTAN); the LTAN follows from the trade between Sun elevation over the targets and the cloud that builds through the morning. Ground resolution and swath, with a given telescope, fix a range of altitudes. The three years, the drag at that altitude and the disposal rule then set how much propellant the spacecraft must carry or whether it needs any at all.

Each of those steps produces a derived requirement that belongs to the orbit discipline and that someone else will verify against. A useful habit from the first week of a project is to write them down with their parents. For EOSAT-1 the chain runs from the mission statement in `mission.yaml` ("ocean current monitoring", a four-band ocean-colour imager) to an orbit of 97.39° inclination at a mean altitude quoted as 513 km with an LTAN near 10:00, to a 2-year active phase followed by disposal, and from there to a Δv requirement of 64.1 m/s against a capability of 66.9 m/s. Every one of those values is examined in this book, and several of them turn out to rest on assumptions that a design review should question.

Requirements that come back to the orbit engineer from other disciplines matter as much as those that go out. The power engineer needs the β-angle range and the longest eclipse; the thermal engineer needs the same plus the Earth-view geometry; the communications engineer needs pass durations and slant ranges; the payload engineer needs the altitude band and the ground-track spacing; the attitude engineer needs the burn attitudes and the disturbance environment. A good orbit engineer publishes these early, as numbers with a revision number, so that nobody designs against a value they remember from a meeting.

### 1.1.2 Flight dynamics products in operations

Once the spacecraft flies, the discipline becomes a service. The flight dynamics team, a position in the operations centre described in O1 Chapter 9, delivers a predicted orbit, pass predictions for the ground stations, eclipse predictions for the power engineer, attitude and pointing references for imaging, manoeuvre plans and post-manoeuvre calibrations, ephemerides for the conjunction screening service, and, at the end, the disposal plan. These products have customers who act on them every day. A pass prediction that is three minutes late means a missed contact; a stale ephemeris shared with a screening service means a conjunction that nobody saw.

O1 describes who does what with these products and in which order. This book is about how they are made and how good they are: the measurement models and estimators behind the orbit (Chapters 6 to 8), the dynamics they rest on (Chapters 2 to 5), the manoeuvre design and Δv accounting (Chapters 9 to 11), the propulsion system that executes the burns (Chapters 12 to 14) and the end of life (Chapter 15). The handover is concrete. EOSAT-1's operations cards NOM-004 (manoeuvre execution), NOM-013 and NOM-014 (disposal) assume a Δv, a burn time, an attitude and a set of interlocks; the derivation of each is here.

### 1.1.3 Propulsion as a subsystem and as a hazard

A propulsion module is a subsystem like any other, with a mass, a power profile, a thermal environment and interfaces to the computer and the attitude control. It is also a pressure vessel full of an energetic liquid, carried on a rideshare launch next to other people's satellites. That second identity brings its own requirements: pressure-vessel design and verification to ECSS-E-ST-32-02C [ECSS-E-32-02], general propulsion requirements to ECSS-E-ST-35C [ECSS-E-35], and, for a CubeSat, at least three inhibits against unintended activation and integration and test of the propulsion system to the range-safety rules that the CubeSat Design Specification invokes [CDS-14.1]. Chapter 16 covers those. At the end of the mission the same module must be emptied and its pressure vented so that it cannot explode in orbit, which is the passivation requirement of the debris-mitigation guidelines [IADC-2025].

The propulsion engineer therefore works with two sets of reviewers. One asks whether the module delivers the Δv the orbit needs; the other asks whether it can hurt anyone. A design that satisfies the first and ignores the second does not reach the launch site.

---

## 1.2 The work through the lifecycle

ECSS divides a space project into phases 0, A, B, C, D, E and F, separated by reviews [ECSS-M-10]. Phase 0 ends with the mission definition review (MDR) and phase A with the preliminary requirements review (PRR). Phase B holds the system requirements review (SRR) and ends with the preliminary design review (PDR); phase C ends with the critical design review (CDR). Phase D holds the qualification review (QR) and ends with the acceptance review (AR) and the operational readiness review (ORR). Phase E contains the flight readiness, launch readiness, in-orbit commissioning and end-of-life reviews (FRR, LRR, CRR, ELR), and phase F ends with the mission close-out review (MCR). NASA projects use similar gates with different names (mission concept review, system requirements review, PDR, CDR and so on); D2, *Space Systems Engineering*, gives the full correspondence. Figure 1.1 places the products of this discipline against the phases.

![Figure 1.1](figures/out/fig_s5_01_1_lifecycle.png)

**Figure 1.1** — Products of orbit design, orbit determination, manoeuvre planning and propulsion engineering against the ECSS project phases and the reviews that consume them. A product sits in the phase in which it must first exist at review maturity; most are updated in every later phase.

*[Source: phases and reviews from ECSS-M-ST-10C [ECSS-M-10]; products from this volume's plan.]*

### 1.2.1 Phases 0 to B: orbit selection, first Δv estimate, propulsion trade

In phase 0 and A the orbit engineer works with ranges. The altitude band comes from the payload and the lifetime, the inclination from the Sun-synchronous condition (Chapter 4), the LTAN from illumination and power, and the Δv from a short list: commissioning and orbit acquisition, drag make-up for the active life, collision avoidance, and disposal. The first propulsion trade asks whether the mission needs propulsion at all. Many CubeSats fly without it, rely on natural decay for disposal and accept that they cannot avoid a conjunction. EOSAT-1 began that way; its propulsion module was added when the orbit was moved to the altitude its TLE actually describes and natural decay at solar minimum no longer met the 5-year disposal rule (`prop.yaml` header and §1.3.2).

By the PRR the orbit requirements should be written with their verification method: for example, "the LTAN shall remain within ±15 min of 10:00 over the active phase; verification by analysis (orbit propagation with the force model of Chapter 3) and in flight by orbit determination". In phase B the Δv budget gains margins (Chapter 10), the propulsion technology is selected against the budget, the volume and the power available (Chapters 12 to 14), and the orbit determination concept is chosen: GNSS on board, ground radiometric tracking, catalogue elements, or a combination (Chapters 6 and 7). At PDR the reviewers expect a Δv budget that closes with margin, a propulsion module specification with a maximum expected operating pressure (MEOP), and an OD concept with a first covariance analysis showing it meets the accuracy requirement.

### 1.2.2 Phases C and D: detailed budgets, OD design, propulsion qualification

Phase C turns ranges into values. The orbit is specified to the precision the launch provider needs for the interface control document; the frozen-eccentricity target (Chapter 4) and the injection dispersions are agreed; the burn sequences are designed with their attitudes, interlocks and aborts (Chapter 9); the propellant budget is computed manoeuvre by manoeuvre, with the losses of the real thruster (Chapter 10); and the OD software is specified with its measurement models and force model. At CDR the Δv budget should be at its final structure, with every line traced to an analysis, and the propulsion qualification plan should be agreed.

In phase D the propulsion module is built and tested: for a chemical module proof pressure, leak, functional and, where the programme allows, hot firing; for EOSAT-1's electric thruster firing in vacuum, functional tests and a life test sized in on–off cycles (Chapter 16). The OD software is validated against simulated tracking and, on EOSAT-1, against the simulator's own GPS telemetry (Chapter 7). The operations cards for manoeuvres and disposal are written jointly with the operations team, and the flight dynamics products are exercised in simulations before launch.

### 1.2.3 Phases E and F: routine flight dynamics, conjunctions, disposal

In phase E the discipline settles into a rhythm. EOSAT-1 has no stated orbit-determination requirement, so this book proposes one [EXTENSION X3]: a definitive orbit to 20 m (1σ, 3D) and a 24 h prediction to 1 km along-track (1σ). Meeting it means an orbit determined at least daily from GPS telemetry, ephemerides shared with the screening service, conjunction data messages read and acted on, drag make-up and calibration burns planned and executed, and the remaining propellant tracked against the disposal reserve. The NASA conjunction assessment handbook describes the operator's side of collision avoidance in detail [NASA-CA-HB], and the 18th and 19th Space Defense Squadrons publish what they expect from operators who use their screening service [18SDS-SFS]. Chapter 11 applies both to EOSAT-1.

The environment has changed the weight of this work in a few years. ESA's 2025 report counts about 40 000 tracked objects and notes that, near 550 km, the number of debris objects able to threaten a satellite is now comparable to the number of active satellites [ESA-SER-2025]. EOSAT-1 flies just below that altitude.

At the end of the mission the spacecraft must leave low Earth orbit within the time its licence allows. Canada's 2026 decision sets five years after the end of operational life for LEO licensees [ISED-SMSE-009-26], matching the five-year rule the US Federal Communications Commission adopted in 2022 [FCC-22-74]; the IADC guidelines keep 25 years as the upper limit and ask for "as short as practicable" [IADC-2025]. EOSAT-1 meets the rule with a propulsive disposal burn followed by depletion and passivation (Chapter 15, card NOM-014 in O1).

---

## 1.3 EOSAT-1's orbit and propulsion baseline

EOSAT-1 is the series' flight example: a 6U Earth-observation CubeSat with a four-band ocean-colour imager, flown on the open simulator in `sim/`. Its authoritative values are the configuration files in `sim/configs/eosat1/`, and every worked example in this book reads them. Where the book needs a value the configuration does not define, it defines one in `EOSAT1_EXTENSIONS.md` and marks it [EXTENSION] at first use. Table 1.1 gathers the values this chapter uses.

**Table 1.1** — EOSAT-1 orbit and propulsion baseline as configured (frozen configuration of the series, 1 December 2026).

| Quantity | Value | Configuration source |
|---|---|---|
| TLE epoch, T-0 | 2026-08-20T12:00:00Z (day 26232.5) | `orbit.yaml` `tle_line1`, `t0_epoch` |
| Mean motion | 15.24 rev/day | `orbit.yaml` `tle_line2` |
| Inclination | 97.39° | `tle_line2`, `inclination_deg` |
| RAAN at epoch | 120.0° | `tle_line2` |
| Eccentricity, argument of perigee | 0.00012, 90.0° | `tle_line2` |
| Mean altitude (informational) | 513.0 km (503–530 km over an orbit) | `orbit.yaml` `altitude_km` and comment |
| Ground stations | Iqaluit, Troll, Svalbard, Inuvik, O'Higgins, 5° mask | `orbit.yaml` `ground_stations` |
| Dry mass (allocation), propellant, wet mass | 12.0 kg, 0.378 kg, 12.378 kg | `prop.yaml` |
| Propellant | iodine, stored solid (NPT30-I2-class gridded-ion thruster) | `prop.yaml` `propellant` |
| Storage | porous matrix, unpressurised; reservoir heated to 80–100 °C, 2–6 kPa of vapour | `prop.yaml` |
| Thrust, Isp, firing power | 0.80 mN, 1165 s, 60 W (N1 mode) | `prop.yaml` |
| Thrust axis | +X body (prograde in nominal attitude) | `prop.yaml` `thrust_axis` |
| Ballistic coefficient used for drag | 77.9 kg/m² | `prop.yaml` comment |
| Design life | 3 years (2-year active phase in the Δv budget) | `eps.yaml`, `prop.yaml` |

### 1.3.1 The TLE as truth and what it implies

EOSAT-1's orbit is defined by a two-line element set. The owner ruled in August 2026 that the TLE is the truth: an earlier "450 km" altitude that disagreed with the TLE was retired, and everything else in the configuration was re-derived from the elements (`orbit.yaml` header). In October 2026 a second ruling set the inclination to 97.39°, the exact Sun-synchronous value for the TLE's mean motion; Chapter 4 reproduces that derivation and examines what it leaves out.

A TLE is a set of mean elements for the SGP4 propagator. Its mean motion is defined within SGP4's theory and is not the osculating mean motion of the orbit at any instant; Chapters 2 and 8 develop the distinction. For the first numbers of a design, though, the Keplerian relations are what an engineer reaches for, and they give a semi-major axis and period close enough to start.

**Worked example 1.1 — The orbit from the TLE.**
*Inputs.* Mean motion $n$ = 15.24 rev/day from `orbit.yaml` `tle_line2` (columns 53–63); $\mu$ = 398 600.4418 km³/s² and $R_E$ = 6378.137 km (WGS-84, Appendix A).

*Method.* Convert the mean motion to rad/s and invert Kepler's third law:

$$n = 15.24 \times \frac{2\pi}{86\,400} = 1.1083 \times 10^{-3}\ \mathrm{rad/s}$$

$$a = \left(\frac{\mu}{n^2}\right)^{1/3}$$

$$T = \frac{1440}{15.24}\ \mathrm{min}$$

*Result.* $a$ = 6871.93 km, $T$ = 94.49 min, circular speed $\sqrt{\mu/a}$ = 7.616 km/s. The semi-major axis minus the equatorial radius is 493.79 km.

*Check.* The period from $2\pi\sqrt{a^3/\mu}$ with the computed $a$ is again 94.49 min (the two agree to 10⁻¹³ min, which only confirms the arithmetic). The independent check is SGP4 itself: it recovers a Brouwer mean semi-major axis of 6868.88 km from the same TLE, 3.04 km below the Keplerian value. That difference is the definition of the mean elements and is explained in Chapter 2; for a phase A estimate either value will do, and for anything finer neither is the radius of the orbit.

*[Source: analysis/ch01_baseline.py; NUMBERS H1a, H1b.]*

The configuration quotes a mean altitude of 513 km, which is 19.2 km more than $a - R_E$. Section 1.4.1 takes the difference apart. Figure 1.2 shows what the orbit looks like from the ground over the first day.

![Figure 1.2](figures/out/fig_s5_01_2_groundtrack.png)

**Figure 1.2** — EOSAT-1 ground track for 24 h from T-0, the five ground stations with the footprint inside which each sees the spacecraft above its 5° mask, and the seven ocean-current target regions of the planner. The track reaches 82.6° of latitude; successive ascending crossings are 2631 km apart at the equator.

*[Source: `orbit.yaml` TLE propagated with sgp4 [SGP4-PY]; stations from `orbit.yaml`; target boxes from `planning/imaging_targets.yaml`; figures/scripts/fig_s5_01_2_groundtrack.py.]*

The figure shows features that shape the rest of the book. The five stations are all at high latitude, so EOSAT-1 is tracked on most orbits but never near the equator, which matters for range-only orbit determination (Chapter 7). And the ocean targets lie between 20° and 60° of latitude, where adjacent daily tracks are far apart compared with the imager's swath, so revisit depends on the exact mean motion (Chapter 4).

### 1.3.2 The propulsion module and its budget

EOSAT-1 carries an iodine gridded-ion thruster of the ThrustMe NPT30-I2 class, a 1U unit with one thruster on the −X face, thrusting along +X [THRUSTME-NPT30; RAFALSKYI-2021]. In the nominal attitude +X points close to the velocity, so the thruster raises the orbit directly and lowers it only after a deliberate 180° yaw. The unit holds 0.378 kg of iodine as a solid in a porous matrix; a 20 W heater warms the reservoir to at least 80 °C, where the iodine's vapour pressure of about 2 kPa feeds a radio-frequency discharge, and grids at about a kilovolt accelerate the ions. In its thrust-locked mode the thruster gives 0.80 mN for 60 W at a design specific impulse of 1165 s (`prop.yaml`). The acceleration on 12.378 kg is $6.5 \times 10^{-5}$ m/s², so EOSAT-1 flies every manoeuvre as 20-minute arcs of 0.078 m/s, one per orbit, which the power budget allows (Chapter 14). Until December 2026 EOSAT-1 carried a 0.33 N LMP-103S monopropellant blowdown module instead; the change, made because that module would have been a controlled good in Canada, is explained in Chapter 13 (§13.7), and the former module is kept throughout Part IV as a worked example of chemical propulsion.

**Worked example 1.2 — Δv capability from the configuration.**
*Inputs.* Dry mass allocation $m_d$ = 12.0 kg (whole spacecraft, including the 0.82 kg dry thruster unit and 0.33 kg of unallocated margin), iodine $m_p$ = 0.378 kg, $I_{sp}$ = 1165 s, unusable residual 19 g (`prop.yaml`); $g_0$ = 9.80665 m/s².

*Method.* The rocket equation with the constant specific impulse of the thrust-locked mode,

$$\Delta v = I_{sp}\, g_0 \ln\frac{m_d + m_p}{m_d}$$

with the mass ratio 12.378/12.0 = 1.0315 and $\ln(1.0315)$ = 0.03101.

*Result.* 354.3 m/s for the full load; 336.3 m/s above the 19 g residual. The load carries $m_p I_{sp} g_0$ = 4319 N s, which at 0.80 mN takes 1499 hours to deliver.

*Check.* A midpoint quadrature of $F/m$ over the firing, in 600 s steps, gives 354.3 m/s, agreeing to $10^{-8}$; the linearised form $I_{sp} g_0 m_p / \bar m$ with the mean mass 12.189 kg gives 354.3 m/s, as it should for a mass ratio this close to one. For the former module the same method gave 63.0 to 70.7 m/s between its end-of-life and beginning-of-life specific impulses, 66.9 m/s at the 208 s mean and 65.8 m/s integrated through its blowdown. Chapter 10 books the iodine capability against the thruster's ratings, and Chapter 12 develops both models.

*[Source: analysis/ch01_baseline.py and analysis/00_baseline_check.py; NUMBERS H2a–H2c.]*

The configuration's Δv budget is reproduced here because almost every later chapter works on one of its lines (Table 1.2). Chapter 10 takes it apart and Chapter 15 sizes the disposal line.

**Table 1.2** — EOSAT-1 Δv budget as configured (`prop.yaml`), reproduced by analysis/00_baseline_check.py. The arc column applies the efficiencies of 20-minute arcs (Chapter 9).

| Line | Δv, impulsive (m/s) | Δv as 20-min arcs (m/s) | Chapter that derives it |
|---|---|---|---|
| Drag make-up, 2 years at 7.56 m/s per year (design density 6.45 × 10⁻¹³ kg/m³, B = 77.9 kg/m²) | 15.1 | 15.1 | 5, 10 |
| SMA/LTAN biasing | 3.0 | 3.0 | 4, 10 |
| Collision avoidance (6 events) | 0.6 | 0.6 | 11 |
| Commissioning and calibration | 1.0 | 1.0 | 9 |
| Eccentricity control | 1.5 | 1.6 | 4, 10 |
| Disposal, perigee 513 → 390 km | 34.3 | 35.6 | 15 |
| Deterministic subtotal | 55.5 | 56.9 | |
| ECSS phase C margin, 5 % | 2.8 | 2.8 | 10 |
| Operations and dispersion reserve, 10 % | 5.8 | 6.0 | 10 |
| **Total required** | **64.1** | **65.8** | |
| Capability, full load / above the residual after start-up losses | | 354 / 327 | 10, 12 |

The budget closes on propellant with a factor of five to spare; Chapter 10 shows that the scarce items of an electric thruster are its firing cycles, firing hours and power. Most of the orbit risk still sits in the drag and disposal lines. Drag make-up depends on the density and on the ballistic coefficient, and the configured $B$ = 77.9 kg/m² implies a drag area of 0.070 m², smaller than the bus's own ram face of 0.083 m²; with the Sun-tracking wings swept through the flow once per orbit, the orbit-mean area is closer to 0.27 m². The series baseline gives S5 ownership of the corrected value, which Chapters 5 and 10 derive; until then every example uses the configured 77.9 kg/m². The propulsion change kept the 12.0 kg dry allocation, so $B$ and every lifetime in the book are unchanged by it. The disposal line depends on the solar activity assumed for the residual lifetime. A further, smaller, effect comes from the altitude convention and is the first design-review finding of this book (§1.4.1).

### 1.3.3 What the simulator models and what it leaves out

The simulator propagates the orbit with SGP4 from the TLE, applies each firing arc as a sequence of impulses of at most 300 s along the local velocity, each followed by a re-fit of the TLE (a six-parameter differential correction, Chapter 8), models the GPS receiver with noise scaled by a dilution of precision (Chapter 6), models the thruster's reservoir, neutralisers, beam, interlocks and aborts, and predicts passes and eclipses. It is enough to fly every manoeuvre in O1 and to generate realistic telemetry for orbit determination.

It also leaves things out, and `prop.yaml` lists them: the plasma physics of the discharge, grid erosion as a function of time, thrust-vector steering, plume back-flow and iodine deposition, the EMC of the RF discharge, closed-loop orbit control and real conjunction screening. Two further limits come from SGP4 and matter for this book. SGP4 has no explicit force model that a user can change, so the effect of a different drag area or of solar activity on the orbit cannot be studied with it; and for orbits with periods below 225 minutes it omits the gravitational pull of the Sun and the Moon [VALLADO-2006], which Chapter 4 shows is the main cause of EOSAT-1's long-term LTAN drift. Where the book needs those effects it uses its own numerical propagator (§1.5).

---

## 1.4 Conventions

### 1.4.1 Altitude: geodetic, above the equatorial radius, and r = R_E + h

"Altitude" is used in at least four ways in EOSAT-1's documents, and they differ by up to 19 km. Mixing them is a common source of error in orbit and drag calculations.

The first is $a - R_E$, the semi-major axis minus the equatorial radius: 493.79 km from the Keplerian $a$. The second is the geodetic height above the WGS-84 ellipsoid, the altitude a GPS receiver reports and the one a density model such as NRLMSIS expects. The third is the height above a sphere of 6371 km, a common shortcut. The fourth is the simulator's own: its latitude-longitude-altitude conversion applies the WGS-84 flattening to an ellipsoid whose equatorial radius is the 6371 km of `orbit.yaml` (`earth_radius_km`), so its heights are about 7.1 km greater than WGS-84 heights everywhere along the track. The configured 513 km is the orbit mean of that fourth quantity. Table 1.3 compares them over one day of the TLE orbit.

**Table 1.3** — EOSAT-1 altitude over 24 h from T-0 in four conventions (SGP4 states at 10 s steps).

| Convention | Mean (km) | Minimum (km) | Maximum (km) |
|---|---|---|---|
| Simulator: WGS-84 flattening on a 6371 km equatorial radius | 512.9 | 503.0 | 530.1 |
| Geodetic height above WGS-84 | 505.8 | 495.9 | 523.0 |
| Height above a 6371 km sphere | 502.4 | 492.6 | 509.1 |
| $a - R_E$ (Keplerian $a$, constant) | 493.8 | | |

*[Source: analysis/ch01_baseline.py.]*

The 19.2 km between the configured 513 km and $a - R_E$ can be taken apart. The simulator's equatorial radius is 7.14 km smaller than WGS-84's, which adds 7.14 km. The Earth under a near-polar ground track is on average 10.5 km smaller in radius than at the equator (the mean WGS-84 radius under the track is 6367.6 km), which adds 10.5 km to any height measured from the local surface. And the mean distance of the spacecraft from the centre of the Earth, 6873.39 km, exceeds the Keplerian $a$ by 1.46 km (and SGP4's Brouwer mean $a$ by 4.50 km), a consequence of how mean elements are defined and of the $J_2$ terms in the radius (Chapter 2). The three contributions sum to 19.1 km; the last 0.1 km is the rounding of the simulator's 512.9 km mean to 513.0. The geodetic height also varies by 27.1 km over a day. The surface radius falls by 21.0 km between the equator and 82.6° of latitude, while the geocentric distance of the spacecraft itself ranges over 16.5 km, from the short-period oscillations and the near-frozen eccentricity discussed in Chapters 2 and 4. They partly cancel because the orbit's perigee lies over the northern high latitudes (§4.3).

The series baseline keeps 513 km as the stated altitude and asks volumes that use SGP4 to note once that the WGS-84 mean is 505.8 km, leaving the full treatment to D3, *Space Environment*. This book adopts three rules:

1. Orbit geometry (periods, speeds, Δv) uses the semi-major axis, from the TLE mean motion or from an orbit determination, never $R_E + h$.
2. Density is evaluated at geodetic height above WGS-84.
3. Where a configured value was computed with $r = R_E + 513$ km (6891.1 km), as `prop.yaml` does for drag and disposal, the book reproduces it that way and states the convention.

Rule 3 keeps the book consistent with the frozen configuration, and Chapter 10 quantifies what the convention costs. The orbital speed changes by only 0.14 % between $r$ = 6891.1 km and $a$ = 6871.9 km, and the disposal Δv by about 0.1 m/s. Density is a different matter.

**Design-review finding S5-DR-01. The design density is quoted at an altitude the spacecraft does not fly.**

*Observation.* The drag line of the Δv budget uses a density of 6.45 × 10⁻¹³ kg/m³ "at 513 km". In the convention a density model uses, geodetic height above WGS-84, EOSAT-1's mean altitude is 505.8 km.

*Analysis.* With the NRLMSIS 2.1 global-mean scale height at F10.7 = 140 between 480 and 540 km, 64.7 km, density at 505.8 km is 1.118 times the density at 513 km (an exponential scale factor $e^{7.2/64.7}$; the model evaluated directly at the two heights gives the same ratio). Drag make-up rises from 7.56 to 8.45 m/s per year. Over the 2-year active phase, with the 5 % margin and 10 % reserve applied as `prop.yaml` applies them, the requirement grows by 2.1 m/s.

*Consequence.* On the iodine baseline the extra 2.1 m/s is 27 more arcs of 20 minutes, inside a propellant margin of more than 250 m/s (Table 1.2); it adds to the cycle count that Chapter 16 asks a life test to cover. On the former monopropellant budget, whose margins were +1.6 m/s (blowdown) and +2.7 m/s (mean $I_{sp}$), the convention alone removed the first and most of the second, before any change to the ballistic coefficient.

*Options.* (a) Restate the design density at the WGS-84 mean altitude and accept the smaller margin, with the drag line re-derived in Chapter 10; (b) keep the configured value and record the convention as a known optimism in the budget; (c) recover margin elsewhere, for example by a policy of feathered wings during long non-imaging periods, which Chapter 5 evaluates. The finding is logged in this volume's change record for the editor; the configuration is not changed by this book.

*[Source: analysis/ch01_baseline.py (`dr01_*` values), analysis/ch03_density.py; NUMBERS H3a.]*

### 1.4.2 Frames and time systems used in the book

Positions and velocities in this book are given in one of four frames, each defined in Chapter 2. SGP4 works in the true-equator, mean-equinox frame (TEME), and every state the simulator produces is in TEME. The geocentric celestial reference frame (GCRF) is the inertial frame of precise orbit determination and of the CCSDS orbit data messages [CCSDS-ODM]. The international terrestrial reference frame (ITRF), realised for users by WGS-84, is the Earth-fixed frame of GPS positions, ground stations and geodetic coordinates. The local orbital frame RSW (radial, along-track, cross-track; also written RIC) is the frame of perturbation equations, manoeuvres and prediction errors. The EOSAT-1 body frame in its nominal attitude is aligned with RSW: +X close to the velocity, +Y along the orbit normal and +Z towards zenith, with the imager on −Z (`geometry.yaml`).

Time is UTC unless stated. GPS time runs 18 s ahead of UTC in 2026, TT 69.184 s ahead (Chapter 2). A one-second time error moves a LEO spacecraft 7.6 km along its track, so time tags matter as much as positions.

### 1.4.3 Units, constants and terms

SI units throughout, with kilometres and degrees where they make numbers readable and the conversion is unambiguous. Constants are the WGS-84 and EGM96 values carried by the C2O core library and listed in Appendix A: $\mu$ = 398 600.4418 km³/s², $R_E$ = 6378.137 km, $J_2$ = 1.08262668 × 10⁻³, $g_0$ = 9.80665 m/s². ECSS terms are used, with the NASA equivalent given once: "margin" for the ECSS margin on a budget (NASA "contingency" or "reserve" depending on the centre), "MEOP" for maximum expected operating pressure (NASA uses the same term), "verification by analysis, test, inspection, review of design" (NASA "analysis, test, inspection, demonstration").

---

## 1.5 How to use the book with the tools

Every number in this book that is computed comes from a script in the volume's `analysis/` folder, and every figure from a script in `figures/scripts/`. The scripts read the EOSAT-1 configuration directly, so if the configuration changes the numbers can be regenerated; each chapter's `analysis/NUMBERS_chNN.md` lists the values with their inputs and the independent check applied to each. They need Python with numpy, scipy, matplotlib, pyyaml and sgp4; a few use the optional pymsis (NRLMSIS 2.1) and astropy packages for cross-checks.

The C2O tools are at different stages. The shared core library `tools/c2o_core` exists and is used here for constants, the EOSAT-1 configuration reader, β-angle and eclipse geometry. The four tools this volume proposes, a numerical propagator (`orbitdyn`), an orbit-determination kit (`odkit`), a Δv budget tool (`deltav`) and a lifetime tool (`lifetime`, shared with D3 and L2), are planned and not yet built (`TOOLS.md`). Until they are, Chapters 2 to 4 use small library modules in `analysis/` that stand in for them: `ch02_astro.py` (elements, frames, time) and `ch03_forces.py` (a Cowell propagator with zonal harmonics, drag, solar radiation pressure, Sun and Moon). The tools will absorb these modules, and the validation cases in Appendix C will be run against both.

The simulator is the other tool. Running a manoeuvre on it and comparing the telemetry with the analysis of Chapter 9, or fitting an orbit to its GPS telemetry in Chapter 7, is the closest a student can get to flight experience without a spacecraft. The book points out where the simulator and the analysis differ; those differences are part of what the reader should learn.

---

## Verification note

The values in this chapter are verified by analysis: the scripts read the configuration and reproduce each configured value by an independent route (Keplerian against SGP4 mean elements, the rocket equation against a quadrature of thrust over mass, three altitude conventions against one another). At a real review the same table of baseline values would be checked by inspection against the configuration-controlled files, with the configuration item and revision recorded beside each value.

## Summary

The orbit engineer turns a measurement need into an orbit, an orbit-knowledge requirement, a Δv budget and a propulsion system, and then supports all four through operations and disposal. The products appear in a fixed order through the ECSS phases, from an orbit trade at the MDR to a passivated spacecraft at the MCR. EOSAT-1's TLE gives a Keplerian semi-major axis of 6871.93 km and a period of 94.49 min; its iodine thruster gives 354 m/s from 0.378 kg at 1165 s against a requirement of 65.8 m/s flown as 20-minute arcs, so propellant does not limit the mission. The quoted 513 km altitude is a simulator convention 7.1 km above the WGS-84 mean height, and evaluating the design density at the WGS-84 height adds 2.1 m/s and 27 arcs to the requirement (finding S5-DR-01); on the former monopropellant module it would have removed the margin. The book uses the semi-major axis for geometry, geodetic height for density, and the configuration's own conventions where it reproduces configured values.

## Problems

**1.1** A CubeSat's TLE gives a mean motion of 15.06 rev/day. Find the Keplerian semi-major axis, the period and $a - R_E$.

**1.2** Account for the 19.2 km difference between EOSAT-1's configured 513 km mean altitude and $a - R_E$ computed from the TLE. Give each contribution in kilometres and say which one a GPS receiver's altitude output would remove.

**1.3** List the configuration values that the Δv achieved by a single EOSAT-1 firing arc depends on, and the file each comes from.

**1.4** Classify each of the following as an orbit requirement, a propulsion requirement or neither, and name the review at which it should first be stated: (a) LTAN between 09:45 and 10:15 over the active phase; (b) MEOP no greater than 24 bar; (c) disposal within five years of the end of operations; (d) imager ground sampling distance below 40 m; (e) definitive orbit knowledge of 20 m (1σ).

**1.5** Draw the data flow from the GPS receiver on EOSAT-1 to the execution of a drag make-up burn, naming each product and the position (O1 Chapter 4) that produces it.

**1.6** For each question, name the volume of the series that answers it: (a) the probability that a given conjunction leads to a collision; (b) the ops card used to execute a burn; (c) the catalyst-bed heater duty cycle; (d) the residual lifetime after the disposal burn; (e) the global number of conjunctions per year at 513 km.

**1.7** If EOSAT-1's iodine load were raised to 0.500 kg with the same dry mass, what would the capability be at the design specific impulse of 1165 s and at the brochure's 2400 s? What would the same load have given the former monopropellant at 208 s?

**1.8** How long does a 1 m/s manoeuvre take with the iodine thruster (0.80 mN, 12.378 kg), and how many 20-minute arcs is that? How long did it take with the former module at the start of its blowdown (0.33 N, 12.40 kg) and at the end (0.140 N, 12.0 kg)?

## Answers

**1.1** $a$ = 6926.57 km, $T$ = 95.62 min, $a - R_E$ = 548.44 km.

**1.2** 19.21 km in total: 7.14 km because the simulator's ellipsoid has a 6371 km equatorial radius instead of 6378.137 km; 10.51 km because the WGS-84 surface under a near-polar track averages 6367.6 km in radius; 1.46 km because the mean geocentric distance exceeds the Keplerian $a$; 0.11 km of rounding. A GPS receiver reports WGS-84 geodetic height, which removes the first term (its orbit mean is 505.8 km).

**1.3** Commanded Δv and arc duration (telecommand); spacecraft dry mass and iodine remaining (`prop.yaml`, `prop.propellant_mass` telemetry); thrust and specific impulse in the selected mode (`thrust_n`, `isp_s`, `thrust_low_n`, `PROP_SET_THRUST_MODE`); reservoir temperature, which sets the iodine flow (`interlocks.reservoir_min_c`); thrust axis and thrust offset (`prop.yaml`); attitude during the arc (`aocs.yaml` modes, interlock `att_err_max_deg`), which with the arc length sets the arc efficiency; the abort limits and watchdog (`prop.yaml` `abort`).

**1.4** (a) orbit, PRR; (b) propulsion, PDR; (c) orbit (disposal) with a derived propulsion requirement, PRR; (d) neither (payload), driving the altitude band at MDR; (e) orbit determination, SRR.

**1.5** GPS PVT telemetry (receiver) → orbit determination (Flight Dynamics) → predicted orbit and decay trend (Flight Dynamics) → manoeuvre plan: Δv, time, attitude (Flight Dynamics) → burn command and arming sequence (Propulsion, with Power for state of charge and catalyst-bed heater) → GO from the Flight Director → execution and post-burn OD and calibration (Flight Dynamics).

**1.6** (a) S5 Chapter 11 for the operator's Pc, O3 for population analysis; (b) O1; (c) S2, with the 12 W, 20 min requirement from S5; (d) S5 Chapter 15; (e) O3.

**1.7** 466 m/s at 1165 s; 961 m/s at 2400 s. The former monopropellant at 208 s: 83.3 m/s.

**1.8** 15 473 s (4.3 h), 12.9 arcs. Former module: 37.6 s at the start of the blowdown, 85.7 s at the end.

*[Source for all answers: analysis/ch01_problems.py and ch01_baseline.py.]*

## References

- [RAFALSKYI-2021] Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access).
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021, read 2026-12-04.
[18SDS-SFS] 18th and 19th Space Defense Squadrons, *Spaceflight Safety Handbook for Satellite Operators*, Version 1.7, April 2023.
[CCSDS-ODM] CCSDS, *Orbit Data Messages*, CCSDS 502.0-B-3, April 2023.
[CDS-14.1] Cal Poly CubeSat Program, *CubeSat Design Specification*, Rev. 14.1, February 2022.
[ECSS-E-32-02] ECSS, *Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025.
[ECSS-E-35] ECSS, *Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009.
[ECSS-M-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009.
[ESA-SER-2025] ESA Space Debris Office, *ESA Space Environment Report 2025*, 1 April 2025.
[FCC-22-74] FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, Second Report and Order, FCC 22-74, 2022.
[IADC-2025] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025.
[ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
[NASA-CA-HB] Krage, F. J., *NASA Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, NASA/SP-20205011318/REV2-VOL1, August 2026.
[SGP4-PY] Rhodes, B., *sgp4* Python package, version 2.27, 2026.
[VALLADO-2006] Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, 2006.

Further reading (closed): Wertz et al., *Space Mission Engineering: The New SMAD*; Vallado, *Fundamentals of Astrodynamics and Applications*.

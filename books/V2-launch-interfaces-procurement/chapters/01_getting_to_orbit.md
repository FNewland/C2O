# Chapter 1 — Getting a Small Spacecraft to Orbit

> **Recommended background.** D1, *Concurrent Spacecraft Design*, chapters 12 (launch loads and the CubeSat Design Specification) and 16 (launch as a work-breakdown element). Orbital mechanics at the level of a circular orbit, the Hohmann transfer and the J2 node rate. The NASA *State-of-the-Art Small Spacecraft Technology* report, chapter 10 [SOA26], is the open survey this chapter leans on for the market; the SpaceX *Rideshare Payload User's Guide* [SXRPUG] is the reference launch interface for the whole volume.

A finished CubeSat on a bench in a clean room is worth nothing until something carries it to the right orbit, at the right time, without breaking it or anything else on board. For a spacecraft of a few kilograms the launch is usually the single largest bought item in the budget, the longest lead item in the schedule, and the external interface over which the project has least control. The launch provider writes the rules; the spacecraft team complies with them, negotiates the few that can be negotiated, and plans around the rest.

This chapter sets out the ways a small spacecraft reaches orbit, what each route asks of the spacecraft and what it gives in return, and how a team chooses between them. It ends with a launch-route trade for EOSAT-1, the 6U Earth-observation CubeSat that every volume of this series uses, and with a finding about injection accuracy that the rest of the volume carries forward.

## Learning objectives

By the end of this chapter you will be able to:

1. List the four routes to orbit for a CubeSat (rideshare on a large launcher, dedicated small launcher, deployment from the ISS, orbital transfer vehicle) and state at least two constraints each places on the spacecraft.
2. Compute the orbit a route delivers, the Δv needed to correct it, and the drift that remains if it is not corrected.
3. Build a weighted launch-route trade with must-meet gates, explicit criteria, recorded evidence and a weight-sensitivity test.
4. Explain the secondary-payload business model and estimate its schedule risk.

---

## 1.1 The launch problem for a small spacecraft

### 1.1.1 What the spacecraft needs from launch

A spacecraft team asks four things of a launch.

**An orbit.** The mission analysis (D1, chapter 5) fixes an altitude, an inclination and, for a Sun-synchronous orbit, a local time of the ascending node (LTAN). EOSAT-1's orbit is 513 km mean altitude at 97.39° inclination with LTAN near 10:00 (`orbit.yaml`). The ocean-colour imager wants a morning crossing with moderate Sun elevation and no glint; the power system was sized for the solar beta angles that this LTAN produces over a year, |β| = 20.8° to 31.2° (O1, `NUMBER_LOG.md`). An orbit that differs from this one is a different mission: other revisit times, other eclipse seasons, other contact statistics from the five polar ground stations, another lifetime against drag.

**A date.** A university mission has a funding window and a student cohort; a commercial one has a customer. A launch that slips by a year can outlast the people who built the spacecraft and the battery's calendar life.

**An environment the spacecraft can survive.** The launch subjects the spacecraft to quasi-static acceleration, vibration, acoustic noise, shock, depressurisation and heat. Chapter 3 treats these as an interface; for route selection, the point is that different vehicles impose different environments, and a spacecraft qualified for one is not automatically qualified for another.

**A price the project can pay.** Section 1.6 and Chapter 6 treat cost. At this stage the team needs only an order of magnitude and a sense of which route is cheapest for its mass.

### 1.1.2 What the launch needs from the spacecraft

The launch provider asks four things in return.

**Mass and envelope within the published limits.** For a CubeSat these are set by the dispenser that holds it: a mass per slot, a rail length, a cross-section, a centre-of-gravity (CG) box and limits on anything that protrudes (Chapter 4).

**Safety.** A spacecraft must not endanger the launch vehicle, the other passengers or the people who handle it. Stored energy in batteries, pressure vessels and propellants, radio-frequency emission and deployable mechanisms are all hazards that the provider controls through rules on inhibits, test evidence and documentation (Chapters 7 to 10).

**Conformance to a schedule.** The provider fixes when documents, test reports, the spacecraft itself and the registration of the spacecraft with the space surveillance network must arrive. The SpaceX rideshare guide, for example, requires every deployed object to be registered no later than two months before launch [SXRPUG 1.2].

**Behaviour after separation that does not harm others.** Rideshare providers restrict what a spacecraft may do in its first minutes and days: when it may deploy appendages, manoeuvre, transmit and fire thrusters [SXRPUG 3.3.4]. Chapter 2 turns those restrictions into requirements on EOSAT-1.

These eight items are the subject of the whole volume. The rest of this chapter looks at the routes that exist to satisfy them.

---

## 1.2 Rideshare on a large launcher

Most CubeSats reach orbit as one of many passengers on a launch vehicle whose capacity far exceeds any one of them. NASA's survey distinguishes the dedicated-launch paradigm, in which one customer buys a vehicle, from rideshare arrangements in which the capacity is shared [SOA26 10.3]. Within rideshare there are two quite different business models.

### 1.2.1 Dedicated rideshare flights and ports

A dedicated rideshare flight carries no single primary payload. The launch provider, or an integrator who has bought the whole vehicle, fills it with many small spacecraft and sells each a place: a port on a ring adapter for a microsatellite, or a slot in a CubeSat dispenser bolted to such a port. The SpaceX Transporter missions to Sun-synchronous orbit are the example used throughout this volume; NASA's survey gives the published price point for such a flight as starting at about US$350 000 for about 50 kg [SOA26 10.2], which is US$7 000 per kilogram.

The spacecraft rides inside a dispenser supplied by the provider or by a dispenser company, so the interface the CubeSat team sees is the dispenser's specification, and the launch vehicle's environment arrives filtered through it. The rideshare guide treats the integrated dispenser as the payload: its quasi-static load factors, for instance, are stated for dispenser assemblies with CubeSats, applicable when the combined CubeSat mass in the assembly is at least 20 kg [SXRPUG Table 4-1].

The orbit is chosen by the provider for the whole manifest. A Sun-synchronous rideshare goes to a Sun-synchronous orbit, but its altitude and LTAN are set by the provider's commercial choices for that flight, and a CubeSat team takes what is offered or waits for another flight. Hadaller and colleagues describe how a multi-payload rideshare is planned around many customers' constraints, including the sequencing of deployments so that released objects do not collide [HADALLER16]. Each customer's wishes are one input among dozens.

### 1.2.2 Secondary payload on another customer's flight

The older model, under which the CubeSat standard grew up, puts small spacecraft on a launch bought by someone else for a large primary payload. The CubeSat flies in whatever mass and volume margin the primary leaves, to whatever orbit the primary needs. Puig-Suari and colleagues, reviewing the first decade of CubeSat launches on US vehicles, stress that the secondary payload depends on the primary's schedule and constraints and has no say over either [PUIG11]. If the primary slips, the CubeSats slip with it; if the primary's mission changes, the CubeSats may lose their ride.

The schedule risk can be estimated in a simple way. Suppose the primary slips by one quarter with probability *p* at each quarterly review, independently. The probability that the launch happens on time is $1-p$; the probability of a slip of at least *k* quarters is $p^k$; the expected slip is

$$E[\Delta t]=\Delta T\sum_{k=1}^{\infty}p^{k}=\Delta T\frac{p}{1-p}$$

where $\Delta T$ is one quarter. With *p* = 0.3 the launch is on time with probability 0.70, slips by half a year or more with probability 0.09, and the expected slip, truncated at four quarters, is 1.28 months (`ch01_launch_trade.py`; the untruncated sum gives 1.29 months). The model is crude, since slips are correlated, but it shows the team what to ask: how often has this primary, or this class of primary, slipped?

### 1.2.3 What a rideshare asks of the spacecraft

Both rideshare models impose the same family of constraints, because the provider must protect many customers at once. The CubeSat must fit a standard dispenser (Chapter 4); it must be dormant during launch, with its power system disconnected by separation switches (Chapter 10); it must meet the vehicle's environments (Chapter 3); it must present no hazard that could harm a neighbour (Chapter 7); and after release it must wait before it deploys, manoeuvres or transmits [SXRPUG 3.3.4, Table 4-10]. A rideshare guide also asks for more documentation per kilogram than a dedicated flight, because the provider integrates dozens of payloads and must be able to show its range safety authority that each is safe.

---

## 1.3 Dedicated small launchers

A dedicated launch sells the whole vehicle to one customer, who chooses the orbit and, within the provider's schedule, the date. A family of small launchers now serves this market [SOA26 Table 10-1], with capacities of order a hundred kilograms to a few hundred kilograms to low Earth orbit.

For a CubeSat the attractions are control of the orbit, including LTAN for a Sun-synchronous mission, and a schedule that does not depend on anyone else's spacecraft. The drawback is price. A dedicated vehicle is sold as a unit, so a 12 kg spacecraft that flies alone pays for capacity it does not use, unless it finds co-passengers for the spare capacity, at which point the flight becomes a small rideshare with the CubeSat team as its organiser. The environments of small launchers also differ from those of large ones, with different random-vibration and shock spectra, and the user's guide of the chosen vehicle replaces the one the spacecraft was designed against (Chapter 2).

---

## 1.4 Deployment from the ISS and from visiting vehicles

A CubeSat can be carried to the International Space Station as cargo, inside a soft bag or a padded container on a resupply vehicle, and released from the station by a deployer operated through the Japanese Experiment Module's airlock. JAXA's J-SSOD deployer handles CubeSats from 1U to 6U, plus a wider 6U format (W6U). Its interface control document limits the mass to 1.33 kg per unit, and the W6U to 10.2 kg at a length of 340.5 mm and 10.8 kg at 366.0 mm [JSSOD-ICD 2.1.5]; the release orbit is 380–420 km at 51.6° [JSSOD]. NASA's survey describes ISS deployment at about 400–420 km [SOA26 10.6.1], and Hershey and colleagues describe the station's process for larger spacecraft of 10–100 kg [HERSHEY16].

The route offers soft-stowed launch, which spares the spacecraft much of the vibration environment, and frequent cargo flights. It imposes three constraints that rule it out for many missions.

**The orbit.** Every spacecraft leaves at the station's inclination of 51.6° and at the station's altitude, low enough that drag shortens the life to a year or two for a typical CubeSat.

**The mass.** The per-unit limits are well below what the CDS allows for a rideshare dispenser.

**Crewed-vehicle safety.** The spacecraft spends time inside a crewed vehicle and the station. The safety rules for batteries, pressure systems and propellants are those of human spaceflight, more demanding than those of an uncrewed rideshare (Chapter 7, Chapter 8).

The orbit constraint deserves a calculation, because students often assume a small propulsion system can fix it. Raising a circular orbit from radius $r_1$ to $r_2$ by a Hohmann transfer costs

$$\Delta v_H=\sqrt{\frac{\mu}{r_1}}\left(\sqrt{\frac{2r_2}{r_1+r_2}}-1\right)+\sqrt{\frac{\mu}{r_2}}\left(1-\sqrt{\frac{2r_1}{r_1+r_2}}\right)$$

and turning the orbit plane by $\Delta i$ at circular speed $v$ costs

$$\Delta v_i=2v\sin\frac{\Delta i}{2}$$

From a 400 km ISS release to EOSAT-1's 513 km, $\Delta v_H$ = 63.1 m/s (51.8 m/s from 420 km, 74.5 m/s from 380 km). The linear approximation $\Delta v \approx v\,\Delta r/(2r)$ at the mean radius gives the same 63.1 m/s, as it should for a change of 1.6 % in radius. The plane change from 51.6° to 97.39°, a $\Delta i$ of 45.79°, costs 5 918 m/s at 513 km, or 0.778 of the orbital speed. EOSAT-1's iodine thruster gives a usable capability of 326.9 m/s (`prop.yaml`), so the plane change alone is 18 times what the spacecraft carries. No CubeSat can change its inclination by tens of degrees; the launch fixes the plane for the life of the mission.

---

## 1.5 Orbital transfer vehicles and kick stages

Between the rideshare and the dedicated launch sits the orbital transfer vehicle (OTV): a propulsive carrier, released from a rideshare launcher, that holds several small spacecraft and moves them to orbits different from the launcher's before releasing them [SOA26 10.5]. A kick stage is the simplest version, a solid or liquid stage that raises or lowers the orbit after the main vehicle has done its work.

An OTV can change altitude, and with enough propellant can shift the node or the phase within a plane, giving rideshare customers some of the orbit choice of a dedicated launch at a fraction of the price. The costs are an extra interface (the spacecraft now has two integrators, each with requirements), a longer time between launch and release, during which the spacecraft is dormant and its battery discharges (Chapter 8), and the reliability of one more vehicle. For a spacecraft whose orbit is already served by a rideshare, an OTV adds risk and documents without adding value; for one whose orbit is not served, it may be the only affordable route.

---

## 1.6 Brokers and integrators: who you buy from

A CubeSat team rarely signs with the launch-vehicle company directly. Between them stand two kinds of intermediary [SOA26 10.2.1].

A **broker** buys capacity from launch providers and resells it in pieces, handling contracts, manifesting and, often, the exchange of documents. Andrews and Bonnema described the model for small satellites in 2011 and emphasised that the broker turns many small and uncertain demands into a few firm contracts the launcher will accept [ANDREWS11].

An **integrator** owns or operates the hardware that joins the spacecraft to the launcher, typically the dispensers and the adapter ring, and is responsible for the mechanical integration, the fit checks and the integrated environment. A dispenser company such as Exolaunch, whose EXOpod Nova dispenser holds EOSAT-1 in this volume's reference configuration [EXONOVA], often acts as both broker and integrator.

Government programmes are a third channel. NASA's CubeSat Launch Initiative selects university and non-profit CubeSats and manifests them, through the ELaNa missions, on launches NASA has bought [CSLI; CS101]. ESA's Fly Your Satellite! programme supports university teams through testing and launch [FYS26], and the Canadian Space Agency's Canadian CubeSat Project gave Canadian universities a route to orbit [CSACCP]. Chapter 6 covers these programmes and the contracts.

The choice of route and the choice of seller are linked. A team that wants a Sun-synchronous rideshare will usually talk to the integrators who have dispenser capacity on those flights, and the integrator's dispenser then fixes the mechanical interface. A team that has already built to one dispenser's specification has narrowed its routes, sometimes without noticing.

Table 1.1 sets the routes side by side with what each one asks of the spacecraft.

**Table 1.1** — Routes to orbit for a CubeSat and what each asks of the spacecraft.

| Route | Orbit control | Typical spacecraft constraints | Main risk to the spacecraft team | Sources |
|---|---|---|---|---|
| Dedicated rideshare flight (dispenser slot) | Provider chooses for the manifest; Sun-synchronous flights common | Dispenser envelope and mass, dormant launch, separation-switch inhibits, post-release waiting times, documentation per payload | Orbit or LTAN not exactly what the mission wanted; manifest changes | [SOA26 10.3], [SXRPUG], [HADALLER16] |
| Secondary on another customer's flight | None: the primary's orbit | As above, plus the primary's own constraints | Primary's schedule slips; loss of the ride | [PUIG11] |
| Dedicated small launcher | Customer chooses | Vehicle's environments and interfaces; whole-vehicle price | Price; maturity of the vehicle | [SOA26 Table 10-1] |
| ISS deployment | Station's orbit only (about 400 km, 51.6°) | Per-unit mass limits (J-SSOD 1.33 kg/U; W6U 10.2 or 10.8 kg by length), crewed-vehicle safety rules | Short orbital life; orbit fixed | [JSSOD], [SOA26 10.6.1], [HERSHEY16] |
| Rideshare plus orbital transfer vehicle | Altitude, some node or phase change | Two integrators' requirements; longer dormant period | Extra vehicle's reliability; battery drain before release | [SOA26 10.5] |

Figure 1.1 arranges the same routes as a decision tree that starts from the orbit the mission needs.

![Figure 1.1](figures/out/fig_v2_01_1_routes.png)

**Figure 1.1** — Routes to orbit as a decision tree. The first question, whether the ISS orbit serves the mission, removes the station route for any Sun-synchronous mission; the second asks whether a rideshare goes where and when the mission needs; the third whether a transfer vehicle can close the gap before a dedicated launch is considered.

---

## 1.7 The orbit a route delivers, and what it costs to correct

### 1.7.1 Injection accuracy

A launcher places its payloads close to the target orbit but not exactly on it. User's guides state the injection accuracy as dispersions in altitude (or semi-major axis), inclination and node; Chapter 2 shows where to find them. For a CubeSat in a dispenser, the separation adds a further velocity of order 1 m/s (Chapter 4), which changes the period by about 2.2 s per m/s of along-track velocity (Chapter 13).

For most orbits a small altitude error matters only for lifetime and contact geometry. For a Sun-synchronous orbit the inclination and altitude also set the rate at which the orbit plane turns, and therefore whether the LTAN stays where the mission needs it.

### 1.7.2 Sensitivity of a Sun-synchronous orbit

The secular rate of the right ascension of the ascending node under the J2 term, for a circular orbit of radius $a$ and inclination $i$, is

$$\dot\Omega=-\frac{3}{2}nJ_2\left(\frac{R_E}{a}\right)^2\cos i$$

with $n=\sqrt{\mu/a^3}$. The orbit is Sun-synchronous when $\dot\Omega$ equals the Sun's mean motion in right ascension, 360° per 365.2422 days, or 0.9856° per day. At 513 km and 97.39° the equation gives 0.9776° per day (`ch01_launch_trade.py`); the difference from 0.9856° per day is the difference between this circular-orbit formula with the altitude of `orbit.yaml` and the configured TLE's Brouwer mean elements, for which the owner's ruling recorded in `orbit.yaml` gives a residual of only −0.00013° per day. The formula is good enough for sensitivities, which is what the launch interface needs.

Differentiating with respect to inclination and to semi-major axis:

$$\frac{\partial\dot\Omega}{\partial i}=\frac{3}{2}nJ_2\left(\frac{R_E}{a}\right)^2\sin i$$

$$\frac{\partial\dot\Omega}{\partial a}=-\frac{7}{2}\frac{\dot\Omega}{a}$$

The second follows because $\dot\Omega\propto a^{-7/2}$ at fixed inclination. Converting a node drift to an LTAN drift uses 15° of node per hour of local time.

Table 1.2 gives the sensitivity of EOSAT-1's orbit to each injection error and the propellant each would cost to correct.

**Table 1.2** — Sensitivity of EOSAT-1's orbit to injection errors, and the Δv to remove each error. Calculated in `ch01_launch_trade.py`; finite-difference checks agree to the third significant figure.

| Injection error | Node drift | LTAN drift | Over the 3-year design life | Δv to remove the error |
|---|---|---|---|---|
| Inclination +0.1° | 4.805° per year (finite difference 4.804) | 19.2 min per year | 57.7 min | 13.3 m/s ($2v\sin 0.05°$) |
| Altitude +10 km | −1.814° per year (finite difference −1.808) | −7.3 min per year | −21.8 min | 5.52 m/s (Hohmann, 503 to 513 km) |

### 1.7.3 What EOSAT-1 can absorb

EOSAT-1 carries 0.378 kg of solid iodine for a gridded-ion thruster. At the design specific impulse of 1 165 s that is 354 m/s of ideal capability and 326.9 m/s after the unusable residual and the start-up losses; the Δv budget needs 65.76 m/s, of which 35.60 m/s is the end-of-life disposal, and allots 3.0 m/s to semi-major-axis and LTAN biasing (`prop.yaml`). Propellant is no longer what limits a correction. The thruster delivers 0.8 mN, so one 20-minute arc changes the velocity by 0.078 m/s, and the budget already counts 848 firing cycles against 109 in the unit's published ground qualification (`prop.yaml`). A 10 km altitude error costs 5.52 m/s to remove: more than the biasing line, 1.7 % of the usable capability, and 71 arcs, which at one arc per orbit is 4.7 days. A 0.1° inclination error costs 13.3 m/s: 4.1 % of the capability and at least 171 arcs, a fifth of the firing cycles the whole mission budgets. The thruster fires along the body +X axis, so those arcs would be flown cross-track around the nodes, in an attitude the configured operations do not plan and for which the budget has no line.

The consequence is that EOSAT-1 still depends on the launcher for its LTAN. An inclination error of 0.1° moves the crossing time by almost an hour over three years; an hour of LTAN moves the beta-angle range by several degrees (Table 1.3), which moves the eclipse fraction and the power margin and changes the illumination of the ocean scenes the imager is built for.

**Table 1.3** — Range of |β| over a year and the cylindrical-shadow eclipse fraction at 513 km, 97.39°, as a function of LTAN (low-precision solar ephemeris, `ch01_launch_trade.py`). The configured TLE has an LTAN of 10.078 h (10:05), for which the script gives 20.7–31.2°, against 20.8–31.2° from O1's SGP4 and conical-shadow analysis.

| LTAN | \|β\| range (deg) | Eclipse fraction |
|---|---|---|
| 09:00 | 34.8–46.5 | 0.314–0.347 |
| 09:30 | 28.4–39.4 | 0.337–0.358 |
| 10:00 | 21.8–32.3 | 0.352–0.366 |
| 10:05 (configured) | 20.7–31.2 | 0.354–0.367 |
| 10:30 | 15.0–25.2 | 0.363–0.372 |
| 11:00 | 8.1–18.1 | 0.370–0.375 |
| 12:00 | 0.0–6.0 | 0.376 |

**Design-review finding V2-DR-01: injection accuracy is a launch-contract requirement for EOSAT-1.** The biasing allocation (3.0 m/s) cannot absorb a typical injection dispersion. The iodine load could (326.9 m/s usable against a 65.76 m/s budget), but correcting 0.1° of inclination would take at least 171 firing cycles, a fifth of the 848 the mission budgets against 109 qualified, in an attitude the operations do not plan. Options: (a) write injection accuracy limits into the launch service agreement, for example inclination within ±0.03° and altitude within ±5 km, which keep LTAN drift under about 6 min per year and the altitude correction within the biasing line (the values are illustrative; the provider's stated dispersions decide what is achievable); (b) accept the LTAN drift and show in the power budget that EOSAT-1 closes over the drifted beta range (`sim/tools/power_budget.py` can be rerun at a shifted LTAN; Table 1.3 shows the eclipse fraction varies by only 0.02 between 09:30 and 10:30, so power is less sensitive than imaging geometry); (c) choose a route that controls the orbit, a dedicated launcher or an OTV, at the price shown in section 1.8. The analysis behind the finding is Table 1.2 and the `prop.yaml` budget. Chapter 6 places option (a) in the contract and Chapter 13 shows how the separation state vector reveals the delivered orbit within hours.

Figure 1.2 places the orbits each route delivers on an altitude–inclination map, with EOSAT-1's target marked.

![Figure 1.2](figures/out/fig_v2_01_2_orbits.png)

**Figure 1.2** — Orbits delivered by each route on an altitude–inclination map. The curve is the Sun-synchronous condition for circular orbits (J2 only); a Sun-synchronous rideshare delivers a point on it, chosen by the provider. The ISS band is the J-SSOD release orbit [JSSOD]. A dedicated launcher reaches any point within its capacity. EOSAT-1's target is the star; reaching it from the ISS band would need 63 m/s to raise the orbit and 5.9 km/s to turn the plane.

---

## 1.8 Choosing a route: the launch trade

### 1.8.1 The structure of a launch trade

A launch-route decision is a trade study in the systems-engineering sense: a structured comparison of candidates against criteria derived from requirements, with weights fixed before scoring and a test of whether the answer survives a change of weights (D2, *Space Systems Engineering*, covers the method). Launch trades fail in three recurring ways. Teams score only the route they have already chosen, which is no trade. They mix requirements that must be met with preferences that can be traded, so that a route that cannot carry the spacecraft wins on price. And they treat the price as a single number when the real comparison is between a price per kilogram for a shared ride and a price for a whole vehicle.

The remedy for the second failure is to separate **gates** from **criteria**. A gate is a must-meet condition: the route can deliver the spacecraft to an orbit from which its own propulsion can reach the mission orbit, and the spacecraft's mass and envelope are within a published limit for that route (with a waiver path, if one exists). A route that fails a gate is removed before scoring, and the reason is recorded. Criteria then rank the routes that pass.

### 1.8.2 Criteria and weights

For a small Earth-observation spacecraft six criteria cover what matters.

1. **Orbit and LTAN match**: how close the delivered orbit is to the mission orbit, and how much control the customer has over it.
2. **Mass and envelope compliance**: whether the spacecraft fits without waivers or modification.
3. **Schedule certainty**: how likely the launch is to happen within the mission's window, given the provider's record and the dependence on other customers.
4. **Price**: the cost of the launch to the project, at the published reference where one exists.
5. **Hazard acceptance**: whether the route accepts the spacecraft's batteries, pressure vessel and propellant under rules the team can meet.
6. **Integration maturity**: the number of times the route and its dispenser have flown spacecraft of this class, and the availability of documentation and fit-check hardware.

Weights express the programme's priorities and are agreed before anyone scores. For EOSAT-1 the weights are 0.25, 0.15, 0.20, 0.20, 0.10 and 0.10 in the order above: the orbit is the mission, schedule and price are the two programme constraints a university team feels most, mass compliance is partly a gate already, and the last two are real but secondary.

### 1.8.3 Scoring with evidence

Each score is a number from 1 to 5 with a rubric and a recorded reason. A score without a reason cannot be defended at a review, and it cannot be revisited when a fact changes. The scores in the worked example below are the author's judgement from the cited sources and are labelled as assumptions in `ch01_launch_trade.py`; a real project replaces them with quotes and data from the providers it has spoken to.

### 1.8.4 Sensitivity

Two tests show whether the winner depends on the weights. The one-at-a-time test raises and lowers each weight by 20 %, renormalises, and records any change of winner. The random-weights test draws thousands of weight vectors (uniform on the simplex, which represents complete indifference, and concentrated around the agreed weights, which represents mild disagreement) and records how often each route wins. A third, targeted test finds the weight on a single criterion at which the winner changes; if that weight is implausible, the decision is safe.

---

## 1.9 Worked example: launch-route trade for EOSAT-1

**Inputs.** Table 1.4 lists them with their sources.

**Table 1.4** — Inputs to the EOSAT-1 launch-route trade.

| Input | Value | Source |
|---|---|---|
| Mission orbit | 513 km, 97.39°, LTAN 10:05 (TLE) | `orbit.yaml`; LTAN computed in `ch01_launch_trade.py` |
| Wet mass | 12.378 kg (12.0 kg dry + 0.378 kg of iodine) | `prop.yaml` |
| Envelope | 100 × 226 × 366 mm | `geometry.yaml` |
| Propulsion capability and budget | 326.9 m/s usable (354 m/s ideal) against a 65.76 m/s budget including 35.60 m/s disposal; 0.078 m/s per 20-minute arc; 848 firing cycles budgeted | `prop.yaml` |
| Hazardous systems | 100 Wh 8S Li-ion battery; iodine thruster with 0.378 kg of solid iodine and no pressure vessel | `eps.yaml`, `prop.yaml` |
| Rideshare price reference | from about US$350 000 for about 50 kg | [SOA26 10.2] |
| ISS deployer limits and orbit | 1.33 kg/U; W6U 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm); 380–420 km, 51.6° | [JSSOD-ICD 2.1.5], [JSSOD] |
| Dispenser limits | EXOpod Nova 6U 14.0 kg, 6UXL 16.0 kg; CDS 6U 12.00 kg | [EXONOVA Table 1], [CDS14 Table 1] |

**Method.** Five candidate routes (Table 1.5), two gates, six weighted criteria, three sensitivity tests, all in `analysis/ch01_launch_trade.py`.

**Gates.** The ISS route fails both. Its orbit is 45.79° of inclination away from EOSAT-1's, a 5 918 m/s plane change against 326.9 m/s of usable capability; and EOSAT-1's 12.378 kg is 1.578 kg above the 10.8 kg limit for a W6U of its 366 mm length (Chapter 4). The other four routes pass: each can deliver a Sun-synchronous orbit near 513 km, and each can accept a 12.378 kg 6U, the rideshare routes through a dispenser with a published allowance above the CDS figure (EXOpod Nova 6UXL, 16.0 kg).

**Scores and evidence.**

**Table 1.5** — Scores (1 to 5) with the evidence for each. The ISS row is shown for completeness; it was removed at the gates.

| Route | Orbit and LTAN (0.25) | Mass and envelope (0.15) | Schedule certainty (0.20) | Price (0.20) | Hazard acceptance (0.10) | Integration maturity (0.10) |
|---|---|---|---|---|---|---|
| SSO rideshare, 6UXL dispenser | 4: SSO near 500–550 km; LTAN set by the provider for the manifest | 5: 16.0 kg allowance, 366 mm rail class [EXONOVA] | 3: rideshare manifests move with the slowest customer | 5: published reference rate [SOA26] | 4: rules for batteries and propulsion published [SXRPUG 5] | 5: catalogued flight dispenser on a frequently flown vehicle [SOA26 Table 10-2] |
| Dedicated small launcher | 5: customer chooses altitude and LTAN | 5: vehicle volume far exceeds a 6U | 3: new vehicles have short records | 1: whole-vehicle price for 12 kg | 4: same safety disciplines | 3: fewer flights, more bespoke integration |
| ISS deployment (J-SSOD) | 1: 51.6°, about 400 km | 1: 10.8 kg limit (W6U at 366.0 mm) | 3: frequent cargo flights | 3: no published price used here | 2: crewed-vehicle rules | 4: long-running service |
| Rideshare + OTV | 5: OTV can tune altitude and phase | 4: OTV slot limits to confirm | 2: two vehicles, two schedules | 3: rideshare plus transfer service | 3: two integrators' safety reviews | 3: fewer missions flown |
| Secondary on another customer's SSO flight | 3: the primary's orbit | 4: margin left by the primary | 1: hostage to the primary [PUIG11] | 4: often subsidised or programme-funded | 3: primary may restrict hazards | 3: varies by flight |

**Result.** The weighted totals (out of 5) are: SSO rideshare 4.25, dedicated small launcher 3.50, rideshare plus OTV 3.45, secondary payload 2.95 (ISS 2.20, gated out). The SSO rideshare in a 6UXL dispenser slot wins by 0.75 points over the dedicated launcher. This is the reference launch of the series baseline and of extension X1 [EXTENSION X1].

**Sensitivity.** None of the twelve one-at-a-time changes of ±20 % alters the winner. With 20 000 weight vectors drawn uniformly on the simplex, the rideshare wins in 93.4 % of draws, the dedicated launcher in 6.4 % and the rideshare plus OTV in 0.2 %; with weights concentrated around the agreed set (Dirichlet concentration 20), the rideshare wins in 98.4 % and the dedicated launcher in 1.6 %. The targeted tests are informative. The dedicated launcher outscores the rideshare only if the weight on price falls below 0.015, that is, if price is effectively ignored; and it wins if the weight on orbit and LTAN match rises to 0.572, with the other weights scaled down in proportion. A programme for which LTAN control is worth more than half of all other considerations together should buy a dedicated launch. EOSAT-1's is not such a programme, provided finding V2-DR-01 is closed in the contract.

Figure 1.3 shows the scores by criterion and the weighted totals with their spread under random weights.

![Figure 1.3](figures/out/fig_v2_01_3_trade.png)

**Figure 1.3** — Launch-route trade for EOSAT-1. Left: scores by criterion, with the agreed weights; the hatched ISS row failed the gates. Right: weighted totals with the 5–95 % range of the total over 2 000 random weight vectors.

**Sanity check.** Three independent observations agree with the result. The series baseline, built from the plans of S1, V1 and V2 separately, chose the same route. NASA's survey describes Sun-synchronous rideshare as the common route for CubeSats to such orbits [SOA26 10.3]. And at the reference rate EOSAT-1's launch costs about US$86 600 for its 12.378 kg, or US$112 000 if the provider prices the 16.0 kg slot allowance rather than the actual mass, against the price of a whole small launcher for the dedicated route; any plausible weighting that values money at all lands on the rideshare.

**What the trade leaves open.** The trade selects a route. The specific mission, its delivered LTAN and its date come from the integrator's manifest. The trade also takes as given the 6UXL dispenser allowance. If EOSAT-1 had to fit a dispenser limited to the CDS 6U figure of 12.00 kg, it would need to shed 0.378 kg, and a 340.5 mm rail, the length Exolaunch calls a standard 6U, would not take its 366 mm length at all (Chapter 4).

---

## 1.10 The launch questions for a first call

The first conversation with a broker or integrator decides much of what follows. A team arrives with its orbit, mass, envelope, hazardous systems and preferred date, and leaves with answers to a short list of questions: which flights in the next 18 months go to the right orbit class, and how firm is each; which dispenser, with which mass allowance and rail length; what the published injection accuracy is and whether tighter limits can be written into the contract; what the payment milestones are and what happens to the money if the flight slips or the spacecraft is late; which documents are required and when; whether the spacecraft's battery, pressure vessel and propellant are acceptable in principle; and what the provider requires of transmitters and deployments after release. Problem 1.6 asks you to write this list for EOSAT-1. Chapter 6 shows how the answers become a contract.

---

## Summary

A CubeSat reaches orbit by rideshare on a large launcher (on a dedicated rideshare flight or as a secondary payload), by dedicated small launcher, by deployment from the ISS, or by rideshare followed by an orbital transfer vehicle. Each route trades control of orbit and date against price and against the constraints it imposes on mass, envelope, safety and behaviour after release. The route also fixes the orbit plane: a plane change of tens of degrees is beyond any CubeSat's propulsion, as the 5.9 km/s needed to move EOSAT-1 from the ISS plane shows.

For a Sun-synchronous mission the launcher also controls the LTAN through its injection accuracy. EOSAT-1 drifts 19.2 minutes of LTAN per year for each 0.1° of inclination error, its biasing allocation cannot cover even a 10 km altitude error, and an inclination correction would spend a fifth of its budgeted firing cycles (finding V2-DR-01). A launch trade with gates, evidence-backed scores and a sensitivity test selects the Sun-synchronous rideshare in an EXOpod Nova 6UXL slot for EOSAT-1 with a weighted score of 4.25 against 3.50 for the next route, and the choice survives every reasonable change of weights.

---

## Problems

**1.1** A 6U CubeSat is released from the ISS at 400 km, 51.6°. (a) Compute the Hohmann Δv to raise it to a circular 513 km orbit. (b) Compute the Δv to change the inclination to 97.39° at 513 km. (c) Compare both with EOSAT-1's 326.9 m/s of usable capability and its 0.078 m/s per 20-minute arc.
*Answer: (a) 63.1 m/s; (b) 5 918 m/s; (c) the raise uses 19.3 % of the capability but needs about 814 arcs, 54 days at one arc per orbit and nearly as many firing cycles as the 848 the whole mission budgets; the plane change is 18 times the capability.*

**1.2** Re-run the EOSAT-1 trade for a 3U technology demonstrator without propulsion that would accept the ISS orbit. Remove the ISS gates, set the orbit score of the ISS route to 2 and the mass and hazard scores of every route to 5, and use weights 0.20, 0.10, 0.20, 0.35, 0.05, 0.10. Which route wins, and by how much?
*Answer: SSO rideshare 4.40, rideshare + OTV 3.50, secondary 3.25, ISS 3.20, dedicated 3.00. The rideshare still wins, by 0.90 points; the ISS route is now feasible and competitive on price but loses on orbit match.*

**1.3** A secondary payload's primary has slipped by one quarter at 30 % of its quarterly reviews. Treating each review as independent, find the probability of launching on time, the probability of a slip of six months or more, and the expected slip (truncate at one year).
*Answer: 0.70; 0.09; 1.28 months.*

**1.4** At the SOA26 reference rate (US$350 000 for 50 kg), estimate the launch price of a 12 kg 6U and of a 24 kg 12U. Explain why a provider that prices by slot allowance changes the comparison for EOSAT-1.
*Answer: US$84 000 and US$168 000. At the reference rate EOSAT-1 costs US$86 646 for its actual 12.378 kg; priced on the 16.0 kg 6UXL allowance it costs US$112 000, so the spacecraft pays for 3.622 kg it does not use.*

**1.5** Using Table 1.3, state the |β| range EOSAT-1 would see if delivered at LTAN 09:30 or 10:30, and the effect on the eclipse fraction. Which of the two would you rather accept for power, and which for an ocean-colour imager that wants a morning crossing?
*Answer: 09:30, 28.4–39.4° and eclipse fraction 0.337–0.358; 10:30, 15.0–25.2° and 0.363–0.372. Power favours 09:30 (shorter eclipses); imaging geometry favours staying near 10:00, and the power budget (O1) closes with margin across both.*

**1.6** Write the ten questions you would ask a launch broker on a first call for EOSAT-1, and say which chapter of this volume each answer feeds.
*Answer guide: flights and orbit class (Ch 1); dispenser type, allowance and rail length (Ch 4); injection accuracy and its contractual status (Ch 1, 6); environments and test levels accepted (Ch 3, 11); hazardous-system acceptance for the battery, pressure vessel and propellant (Ch 7–9); transmitter and deployment rules after release (Ch 2, 10); document list and deadlines (Ch 5); payment milestones, delay and re-flight terms (Ch 6); campaign location and dates (Ch 12); separation state-vector delivery (Ch 13).*

**1.7** EOSAT-1 is delivered with an inclination 0.1° above the target. (a) How far does the LTAN drift in one year and over the three-year design life? (b) What Δv would remove the error, and what would spending it cost EOSAT-1?
*Answer: (a) 19.2 min per year, 57.7 min over three years; (b) 13.3 m/s, 4.1 % of the usable capability and more than four times the 3.0 m/s biasing line, in at least 171 twenty-minute arcs, a fifth of the budgeted firing cycles; the single thruster also points along +X, so the arcs would need the spacecraft turned to fire cross-track, which the configured operations do not plan.*

**1.8** EOSAT-1 is delivered 10 km low (503 km). (a) Compute the LTAN drift per year at the target inclination. (b) Compute the Δv to raise the orbit to 513 km and compare it with the 3.0 m/s biasing allocation.
*Answer: (a) +7.3 min per year, the opposite sign to the +10 km row of Table 1.2, because the node rate rises as altitude falls; (b) 5.52 m/s, 2.52 m/s over the allocation; the iodine load covers it (1.7 % of the usable capability) at the cost of 71 arcs.*

---

## References

Keys refer to `SOURCES.md`.

- [ANDREWS11] Andrews, J. (Spaceflight Services) and Bonnema, A. (ISL), "Ticket To Space — How to Get your Small Satellite from the Cleanroom to Orbit", 25th AIAA/USU Conference on Small Satellites, 2011.
- [CDS14] Johnstone, A. (The CubeSat Program, Cal Poly SLO), *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, February 2022.
- [CS101] NASA CubeSat Launch Initiative (prepared by Cal Poly CubeSat Systems Engineer Lab), *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017.
- [CSACCP] Canadian Space Agency, "Canadian CubeSat Project" web page (published 2017-04-12, modified 2024-04-25).
- [CSLI] NASA Kennedy Space Center, "CubeSat Launch Initiative" web page.
- [EXONOVA] Exolaunch GmbH, *EXOpod Nova User Manual — Advanced Cubesat Deployment System*, Rev. 1.2, June 2024.
- [FYS26] ESA Education, "Fly Your Satellite! teams gather in Munich", 30 April 2026.
- [HADALLER16] Hadaller, A., Seah, C., Andrews, J., Blake, C., Wegner, P. (Spaceflight Industries), "Spaceflight's FORMOSAT-5/SHERPA Mission: How to Set a World Record for the Number of Satellites Deployed in a Single Launch", 30th AIAA/USU Conference on Small Satellites, 2016.
- [HERSHEY16] Hershey, M. P., Newswander, D. R., Evernden, B. A. (NASA JSC), "Solidifying Small Satellite Access to Orbit via the International Space Station (ISS): Cyclops' Deployment of the Lonestar SmallSat from the ISS", 30th AIAA/USU Conference on Small Satellites, 2016.
- [JSSOD] JAXA Human Spaceflight Technology Directorate, "JEM Small Satellite Orbital Deployer (J-SSOD)" web page.
- [JSSOD-ICD] JAXA, *JEM Payload Accommodation Handbook, Vol. 8, Small Satellite Deployment Interface Control Document*, JX-ESPC-101133-E, Revision E, April 2023, clause 2.1.5.
- [PUIG11] Puig-Suari, J., Coelho, R. (Cal Poly), Williams, S., Aguero, V., Leveque, K., Klofas, B. (SRI), "Recent CubeSat Launch Experiences on U.S. Launch Vehicles", 25th AIAA/USU Conference on Small Satellites, 2011 (SSC11-II-6).
- [SOA26] Weston, S. (ed.), *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, NASA Ames Research Center Small Spacecraft Systems Virtual Institute, May 2026. Chapter 10 "Integration, Launch, Deployment, and Orbital Transport".
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.

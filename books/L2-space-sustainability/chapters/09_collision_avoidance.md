# Chapter 9 — Collision Avoidance as a Shared Responsibility

> **Recommended background.** Chapter 2 (spatial density, flux and the Poisson collision count) and Chapter 3 (orbital decay). The mathematics of orbit determination and of collision probability is developed in O3, *Space Situational Awareness Analysis*, Chapters 4 to 7; the operator's response to a conjunction warning, card by card, is in O1, *Spacecraft Mission Operations*, Chapter 9 §9.6. This chapter takes from both only what a designer needs in order to write and verify the requirements.

A collision in orbit has two victims. The spacecraft that is hit is usually lost, and the fragments of both objects become a hazard to everyone who uses the same altitudes for years or decades afterwards. Avoiding a collision is therefore not only a matter of protecting one's own mission. It is an obligation to the other operators, and most of the requirements that bear on a designer are written from that point of view: they ask what the spacecraft must provide so that the system of operators, screening services and catalogues can keep the probability of a collision low. This chapter treats collision avoidance in that light. It separates the risk that can be avoided (from tracked objects) from the risk that cannot (from small debris), shows how a probability of collision is computed and what a threshold on it achieves, sizes EOSAT-1's manoeuvre capability against ESA's requirements, explains what an operator owes others in data and coordination, and ends with EOSAT-1's exposure over its whole life, including the burden its own descent places on the satellites below it.

## Learning outcomes

After working through this chapter you will be able to:

1. Explain conjunction screening, the collision probability and the action thresholds used by agencies and operators, and show what a threshold removes from the total risk.
2. Size the manoeuvre capability, response time and data a spacecraft needs to take part in collision avoidance, and verify them against ESSB-ST-U-007.
3. Explain trackability, identification and ephemeris sharing as obligations to other operators.
4. Describe the civil and military screening services and how an operator registers with them.
5. Estimate EOSAT-1's lifetime collision exposure to untracked debris and the collision-avoidance burden it creates for itself and for others.

---

## 9.1 Two kinds of collision risk

Every object in low Earth orbit faces two populations. The first is the catalogue: objects large enough to be tracked by radar and optical sensors, kept in a public or semi-public database with orbits refreshed every day or so. ESA's statistics give about 47 450 catalogued objects in November 2026, against a modelled population of 68 450 objects larger than 10 cm, 1.5 million between 1 and 10 cm and 230 million between 1 mm and 1 cm [DISCOS2026]. The second population is everything else: the objects the catalogue misses, mostly fragments from break-ups and particles from solid rocket motors, which are known only through statistical models such as ESA's MASTER and NASA's ORDEM.

The distinction matters because only the first population can be avoided. A close approach with a catalogued object can be predicted days ahead, assessed and, if necessary, avoided by a small manoeuvre. An impact by a 2 cm fragment arrives without warning. ESA's compliance verification guidelines put the consequence plainly: for a typical spacecraft in low Earth orbit, the probability of a mission-ending impact by an untrackable object is about an order of magnitude higher than by a tracked one [ESSBHBU002, Annex C.1]. The engineer has three tools against the two populations, and each works on only one of them:

- collision avoidance manoeuvres, which reduce the risk from tracked objects;
- choice of orbit and lifetime, which reduces exposure to both (Chapters 3 and 6);
- shielding and layout, which reduce the consequence of small impacts (D3, *Space Environment*, and S1, *Spacecraft Structures*).

ESA's catastrophic-collision threshold for a complete break-up is an impactor of 1 cm, and the guidelines note that energy-to-mass criteria also exist [ESSBHBU002, C.2.3.1]. The requirements of ESSB-ST-U-007 accordingly count cumulative collision probability against objects larger than 1 cm, the impact assumed to turn the spacecraft into a debris cloud [ESSBSTU007, 6.2 e].

*[Source: ESSB-HB-U-002 Issue 3, Annex C (vulnerability, catastrophic threshold); ESSB-ST-U-007 clause 6.2]*

The two populations also differ in who carries the burden. Small debris is a risk each operator carries alone. Tracked objects are a shared problem: when two catalogued objects approach, at most one of them needs to move, and someone must decide which. When one of the two cannot manoeuvre, the other carries the whole burden. A spacecraft that can manoeuvre but shares no information about its plans makes everyone else's screening less reliable. The rest of the chapter turns these observations into numbers and requirements.

## 9.2 Conjunction assessment in brief

### 9.2.1 Screening and the conjunction data message

A screening service propagates the orbit of a primary object (the operator's spacecraft) and of every catalogued object forward several days, finds the times of closest approach (TCA) at which the separation falls inside a screening volume, and issues a conjunction data message (CDM) for each event. The CDM, standardised by CCSDS, carries the TCA, the miss vector, the relative velocity, the state and covariance of both objects at TCA, and the collision probability where computed (O1 §9.6.2). In practice the screening volume is much larger than any physical hazard, so most CDMs describe events that need no action. NASA's best-practices handbook calls the next step conjunction risk assessment: deciding which events are actually dangerous and which can be ignored [NASACAHB2026, §6].

For most operators the screening has been done by the United States Space Force: the 18th Space Defense Squadron maintains the catalogue and the 19th performs conjunction assessment, distributing CDMs through space-track.org [NASACAHB2026, §3]. The US Department of Commerce is building a civil replacement, the Traffic Coordination System for Space (TraCSS). Since May 2026 TraCSS has accepted owner and operator registrations directly through its website, and it is planned to run in parallel with space-track.org until the military stops routinely providing these services [TraCSSFAQ]. ESA operates its own collision-avoidance service for its missions and supports others through the EU's space surveillance and tracking consortium [Braun2016, further reading].

*[Source: NASACAHB2026, §3 and §6; TraCSSFAQ]*

### 9.2.2 The collision probability

At TCA the relative motion of two objects in LEO is almost a straight line: the encounter lasts a fraction of a second at a relative speed of several kilometres per second. The problem therefore collapses onto the plane perpendicular to the relative velocity, the encounter plane. Each object is replaced by a sphere, and the two spheres are combined into one disc of radius $R$, the combined hard-body radius (HBR), centred on the secondary object. The relative position of the primary in the encounter plane is uncertain, with a two-dimensional Gaussian distribution whose mean is the predicted miss vector $(x_m, z_m)$ and whose covariance is the sum of the two objects' covariances projected onto the plane. With axes aligned to the principal directions of that covariance, standard deviations $\sigma_x$ and $\sigma_z$, the probability of collision is the probability mass inside the disc:

$$P_c = \frac{1}{2\pi\sigma_x\sigma_z}\iint_{x^2+z^2\le R^2}\exp\left[-\frac{1}{2}\left(\frac{(x-x_m)^2}{\sigma_x^2}+\frac{(z-z_m)^2}{\sigma_z^2}\right)\right]dx\,dz$$

This is the two-dimensional $P_c$ that NASA recommends as the foundation of risk assessment, with a three-dimensional method expected to replace it where the straight-line assumption fails [NASACAHB2026, §6.3]. When the disc is small against the covariance, which is almost always true for a CubeSat, the density is nearly constant over the disc and the integral reduces to the disc area times the density at its centre:

$$P_c \approx \frac{R^2}{2\sigma_x\sigma_z}\exp\left[-\frac{1}{2}\left(\frac{x_m^2}{\sigma_x^2}+\frac{z_m^2}{\sigma_z^2}\right)\right]$$

Two properties of this formula govern everything that follows.

The first is the scaling with the hard-body radius. $P_c$ is proportional to $R^2$: doubling the combined radius multiplies the probability by four. The HBR is not a measured quantity. For EOSAT-1 the volume uses 0.5 m against a small object and 1.0 m against an intact spacecraft [EXTENSION X-2], derived from the deployed span of 1.06 m. NASA's handbook discusses how to set it [NASACAHB2026, App. N]; the point for a designer is that the choice belongs in the operations plan and should not be revisited during an event.

The second is dilution. For a fixed miss vector, scale both standard deviations by a factor $k$. The probability is

$$P_c(k)=\frac{R^2}{2k^2\sigma_x\sigma_z}\exp\left(-\frac{q}{2k^2}\right),\qquad q=\frac{x_m^2}{\sigma_x^2}+\frac{z_m^2}{\sigma_z^2}$$

which rises from zero as $k$ grows from very small values, peaks at $k^2 = q/2$ and then falls as $1/k^2$. To the right of the peak a larger uncertainty gives a smaller $P_c$. A conjunction whose covariance is very poorly known therefore looks safe, and the low $P_c$ says more about the data than about the risk. NASA's handbook asks operators to check whether the input data are fit for a decision before trusting the number; an over-propagated orbit or a missing covariance makes the event non-actionable [NASACAHB2026, §6.3, App. P].

### 9.2.3 Worked Example 9.1: a sample conjunction for EOSAT-1

**Inputs.** A CDM reports a debris fragment approaching EOSAT-1 with a miss vector in the encounter plane of $x_m$ = 40 m and $z_m$ = 150 m (miss distance 155.2 m) and a combined covariance with $\sigma_x$ = 50 m and $\sigma_z$ = 300 m along the same axes. These values are assumed for the example and are typical in size of a CDM a day or two before TCA for a small object (O3 Chapter 6 develops real cases). The combined HBR is 0.5 m [EXTENSION X-2]; the sensitivity case uses 1.0 m.

**Method.** The script `analysis/ch09_collision.py` integrates the Gaussian over the disc numerically on a polar grid and evaluates the small-HBR formula; it then scans the covariance scale factor $k$.

**Result.** With $R$ = 0.5 m, $P_c$ = 5.34 × 10⁻⁶ by both routes; with $R$ = 1.0 m, $P_c$ = 2.14 × 10⁻⁵, exactly four times larger. Both values are below the 10⁻⁴ threshold of §9.2.4, so the event is monitored but not acted on. The dilution scan puts the maximum at $k$ = 0.667 (numerically 0.668), where $P_c$ = 6.89 × 10⁻⁶ for $R$ = 0.5 m. The reported covariance is therefore on the right-hand, "dilution" side of the curve, but only slightly: even a perfect knowledge of the covariance size could not raise this event above 10⁻⁵ (Figure 9.1b).

**Check.** For a head-on case with zero miss and an isotropic $\sigma$ = 100 m, the exact probability is $1-e^{-R^2/2\sigma^2}$ = 1.25 × 10⁻⁵, and the numerical integration returns the same value. The analytic position of the dilution peak, $k=\sqrt{q/2}$, agrees with the numerical scan to the third decimal.

*[Source: method after NASACAHB2026 §6.3 and App. N; numbers from analysis/ch09_collision.py, logged in analysis/NUMBERS_ch09.md (C1)]*

![Figure 9.1](figures/out/fig_l2_9_1_pc.png)

**Figure 9.1** — (a) Collision probability against miss distance for an isotropic covariance of 20, 50, 100 and 300 m and a combined hard-body radius of 0.5 m; only the 20 m and 50 m cases can exceed 10⁻⁴, and only at small misses. (b) Dilution for Worked Example 9.1: as the covariance is scaled by $k$, $P_c$ rises, peaks at $k$ = 0.667 and then falls as 1/$k^2$.

### 9.2.4 Thresholds and what they remove

There has been broad convergence on a per-event mitigation threshold of $P_c$ = 10⁻⁴: an operator acts when the likelihood of collision exceeds one in ten thousand, and more conservative missions use 10⁻⁵ [NASACAHB2026, §6.3]. ESA writes 10⁻⁴ into its requirements as an absolute upper bound for spacecraft with a recurrent manoeuvre capability [ESSBSTU007, 5.3.3.3 a]. When a manoeuvre is made, it must reduce the probability by at least two orders of magnitude below the threshold, a margin that covers the limits of orbit accuracy [ESSBSTU007, 5.3.3.3 i], and the new orbit must stay below 10⁻⁴ against all objects for four days after the burn [5.3.3.3 f].

A threshold on single events is a means to an end: lowering the accumulated risk over the mission. The connection between the two follows from the small-HBR formula. For simplicity take an isotropic covariance $\sigma$ (the anisotropic case gives the same results with $\sigma^2$ replaced by $\sigma_x\sigma_z$). Encounters with the catalogued population arrive at a rate $F$ per unit area of the encounter plane, uniformly in the miss vector: $F = S\,v_{rel}$, the spatial density times the relative speed (Chapter 2). The largest probability any event can have is the zero-miss value

$$P_{c,\max} = \frac{R^2}{2\sigma^2}$$

An event triggers action when $P_c > P_{th}$, that is, when its miss distance is smaller than

$$d^{*2} = 2\sigma^2\ln\frac{P_{c,\max}}{P_{th}}$$

Integrating over the encounter plane gives three results that every designer should know.

1. The expected number of collisions without avoidance is $\lambda = F\pi R^2$, whatever the covariance.
2. The rate of alerts above the threshold is the rate of encounters inside $d^*$: $N_{alert} = F\cdot 2\pi\sigma^2 \ln(P_{c,\max}/P_{th})$ when $P_{c,\max} > P_{th}$, and zero otherwise. As a function of $\sigma$ this has a maximum at $\sigma^2 = R^2/(2eP_{th})$, so that
$$N_{alert} \le \frac{\lambda}{e\,P_{th}}$$
3. The fraction of the collision risk that acting on every alert removes is the probability mass of the events inside $d^*$:
$$\eta = 1-\frac{P_{th}}{P_{c,\max}}$$

The third result explains ESA's second threshold rule. In an orbit where the density of debris larger than 1 cm exceeds 10⁻⁷ km⁻³, the operator must use the lower of 10⁻⁴ and the threshold that reduces the annual collision probability by at least 90 % compared with not manoeuvring [ESSBSTU007, 5.3.3.3 b]. By the formula above, a 90 % reduction needs $P_{th} = 0.1\,P_{c,\max}$, which is why ESA's own small-satellite example arrives at 5 × 10⁻⁵ for a satellite in a dense orbit [ESACubeSatSDM2025, slide 34]. The formula also shows the limit of the approach: if the covariance is so poor that $P_{c,\max}$ is already below the threshold, no event ever triggers and the threshold removes nothing at all. For $R$ = 0.5 m and $P_{th}$ = 10⁻⁴ this happens when $\sigma$ exceeds 35.4 m. A threshold is only as good as the orbit knowledge behind it.

*[Source: derivation in this chapter; thresholds from NASACAHB2026 §6.3, ESSBSTU007 5.3.3.3 a, b, f, i; ESACubeSatSDM2025 slides 33–34]*

**Table 9.1** — What a 10⁻⁴ threshold achieves for EOSAT-1 (HBR 0.5 m) at 513 km for an isotropic combined covariance of size σ, with the catalogued encounter flux of §9.6.1.

| σ (m) | $P_{c,\max}$ | Risk removed η | Alerts per year |
|---|---|---|---|
| 10 | 1.25 × 10⁻³ | 92 % | 0.019 |
| 20 | 3.13 × 10⁻⁴ | 68 % | 0.034 |
| 35 | 1.02 × 10⁻⁴ | 2 % | 0.0019 |
| 50 | 5.0 × 10⁻⁵ | 0 % | 0 |
| 100 | 1.25 × 10⁻⁵ | 0 % | 0 |

*[Source: analysis/ch09_collision.py (C2); the 92 % closed-form value at σ = 10 m is confirmed by a Monte Carlo over 2 million encounters, also 92 %]*

Table 9.1 is the quantitative version of a familiar complaint from small-satellite operators: they rarely receive actionable warnings, and when they do the covariance is often the reason. With covariances of a few hundred metres, typical of a small object a day or more before TCA, a CubeSat at 10⁻⁴ is essentially never alerted. The collision risk has not gone away; it has become invisible to the threshold.

## 9.3 What a spacecraft must provide

The requirements that follow are written in ESA's terms because ESSB-ST-U-007 is the most complete open set; Table 9.2 at the end of the section gives EOSAT-1's status against each of them, and §9.6.4 notes where the Canadian licence differs.

### 9.3.1 Manoeuvre capability and response time

ESA requires a recurrent manoeuvre capability of any spacecraft that meets at least one of five conditions, two of which concern a small LEO satellite: injection into an orbit crossing the LEO protected region with a natural decay longer than five years, or a cumulative collision probability with objects larger than 1 cm above 10⁻³ to the end of life [ESSBSTU007, 5.3.3.2 c]. A spacecraft with that capability must quantify the operational impact of conjunctions during design (resources for manoeuvres, planning and execution time, payload outages) [5.3.3.2 d], must be able to perform an avoidance manoeuvre within two days of injection when its natural decay exceeds five years [5.3.3.3 h], and, once warned of an event above the threshold, must assess it within four hours and manoeuvre if the warning arrives up to twelve hours before the conjunction [5.3.3.3 j]. If it cannot manoeuvre, it must actively communicate its status or ephemerides instead [5.3.3.3 j.3].

ESA's guidance to small-satellite teams settles two questions a designer would otherwise have to guess at [ESACubeSatSDM2025, slides 35–37]. The two-day clock is read as a contingency scenario after injection, and for a rideshare whose launcher imposes a period without manoeuvres the clock starts at the end of that period; the slides cite SpaceX's seven-day period as an example. And the twelve-hour rule does not require round-the-clock operations: ESA asks instead for an estimate of the number of avoidance manoeuvres that would be missed because a warning arrives in an uncovered period, $N_{missed} = N \cdot P(t_C)$, where $N$ is the expected number of high-risk events over the mission, $t_C$ the longest period during which a warning cannot be acted on, and $P(t_C)$ the fraction of events whose first warning falls within $t_C$ of the TCA. The approach is acceptable if $N_{missed}$ is below one.

How much displacement does a burn buy? For a small tangential velocity change $\Delta v$ on a near-circular orbit of mean motion $n$, the Clohessy–Wiltshire equations give the along-track displacement after a time $t$:

$$\Delta y(t)=\frac{\Delta v}{n}\left(4\sin nt-3nt\right)$$

and a radial oscillation of amplitude $2\Delta v/n$ about a mean offset of the same size. For lead times longer than about one orbit the secular term dominates and $|\Delta y| \approx 3\Delta v\,t$: the orbit's period changes, and the spacecraft arrives at the conjunction point early or late by an amount that grows linearly with the lead time. For lead times shorter than about a fifth of an orbit the two terms of the bracket cancel, and at 0.32 h after the burn the along-track displacement passes through zero. A burn made less than about half an hour before TCA buys almost no along-track separation, only a radial offset of a few metres per mm/s (Figure 9.2).

### 9.3.2 Worked Example 9.2: EOSAT-1's avoidance capability

**Inputs.** EOSAT-1 flies at 513 km [C, orbit.yaml], with a period of 5 693 s (94.9 min) and a mean motion of 1.1037 × 10⁻³ rad/s. Its propulsion budget carries 0.6 m/s for six avoidance events, 0.1 m/s each [C, prop.yaml Δv budget]. The iodine thruster gives 0.80 mN in its N1 mode [C, prop.yaml]. Before arming, the iodine reservoir is warmed for about 13 minutes, firing is permitted only in sunlight, and the arming interlocks require the spacecraft to be in a pointing mode with attitude error below 2° and state of charge above 45 % [C, prop.yaml interlocks]. The thruster pushes along +X, which is prograde in the nominal attitude, so a prograde avoidance burn needs no attitude change while a retrograde one needs a 180° yaw. The five-station network leaves a median gap of 33 min and a maximum gap of 79 min between contacts [C, orbit.yaml comment on `pass_gap_analysis.py`].

**Method.** Along-track displacement from the Clohessy–Wiltshire solution; burn time $t_b = m\Delta v/F$; a timeline for ESA's twelve-hour warning case (`analysis/ch09_collision.py`, C3).

**Results.**

- To create 500 m of along-track separation at TCA, EOSAT-1 needs 29.3 mm/s one orbit ahead, 14.6 mm/s two orbits ahead and 9.8 mm/s three orbits ahead. The linear rule $3\Delta v\,t$ gives the same values at whole orbits, where the sine term vanishes. These values agree with O1 §9.6.5.
- The 0.1 m/s allocated per event takes 12.378 × 0.1 / 0.0008 = 1547 s of thrust, 25.8 minutes, during which the spacecraft covers 97.8° of its orbit. With the thrust held along the velocity, as it is in the nominal attitude, the whole of it changes the semi-major axis. Applied a day before TCA it moves EOSAT-1 25.6 km along track; applied two days before, 51.6 km. (The former 0.33 N monopropellant thruster delivered the same 0.1 m/s in 3.76 s.)
- Twelve-hour case: the warning arrives 12 h before TCA. ESA allows 4 h for assessment; the team then waits at most 79 min for a contact to upload, warms the reservoir for 13 min, keeps 30 min [ASSUMPTION] for arming, attitude settling and a sunlit window, and counts half of the 25.8-minute arc, since the impulse acts on average at its middle. That leaves 5.75 h of lead, in which 0.1 m/s produces 6.49 km of along-track displacement and 1 km needs 15.4 mm/s. The former module, with a 20-minute preheat and a burn of a few seconds, left 5.85 h.

**Check.** At whole orbits the exact and linear displacements are identical, and the O1 values are reproduced. A dimensional check on the burn time: (12.378 kg × 0.1 m/s)/(0.0008 N) = 1547 s, since kg·m/s ÷ N = s.

**Verification against ESSB-ST-U-007.** Propellant is not the constraint: the whole avoidance allocation is 0.2 % of the 354.3 m/s capability (NUMBERS H4), and one allocated burn exceeds the displacement any covariance in Table 9.1 calls for. The binding constraints are the chain of time between a warning and a burn, which §9.6 examines, and the phase of the mission in which propulsion is allowed at all, which leads to finding L2-DR-09 in §9.6.4.

*[Source: prop.yaml (Δv budget, thrust, interlocks); design note EOSAT1_IODINE_BASELINE §11.7 (13-minute warm-up); orbit.yaml (gaps); ESSBSTU007 5.3.3.3 h, j; analysis/ch09_collision.py C3]*

![Figure 9.2](figures/out/fig_l2_9_2_cam.png)

**Figure 9.2** — Along-track displacement of EOSAT-1 at TCA after a tangential burn, against the lead time from burn to TCA, for velocity changes of 10, 30, 100 and 300 mm/s (Clohessy–Wiltshire, 513 km). The dip at 0.32 h is where the short-period and secular terms cancel. The dotted lines mark one orbit and the 5.85 h of lead left after a twelve-hour warning.

### 9.3.3 Orbit knowledge and ephemeris sharing

A spacecraft that manoeuvres makes every catalogue orbit of it wrong until the catalogue catches up. The remedy is to share the operator's own predicted ephemeris, including planned burns, with the screening service. ESA asks that the space and ground segments make ephemerides available for collision avoidance less than one day after injection [ESSBSTU007, 5.3.3.3 g], that the operator define and be ready to distribute a procedure covering planned manoeuvres, free drift, the screening service used and the avoidance strategy and timelines [5.3.3.3 k–m], and that the ground segment generate orbit data messages and process conjunction data messages in CCSDS formats [5.3.3.5 i]. NASA's handbook recommends sharing ephemerides at least daily with the screening service, screening each planned manoeuvre before execution, keeping the active and manoeuvrable flags on space-track.org current, and contacting the other operator directly when the secondary object is itself an active, manoeuvrable spacecraft [NASACAHB2026, §6].

Accuracy matters as much as availability. ESA requires that the combination of the operator's ground segment and its space surveillance segment achieve a position accuracy better than 100 m in the LEO protected region during operations and after end of life, over the orbit-determination interval and outside manoeuvres, and that the operator quantify the position and velocity accuracy at least once per revolution and for a seven-day forecast [ESSBSTU007, 5.3.3.5 c, d]. For an active spacecraft the simplest route is an on-board GNSS receiver: EOSAT-1 carries one, publishing an Earth-fixed position, velocity and time block [C, aocs.yaml parameters `gps_ecef_*`], and its clock is disciplined by it [C, obdh.yaml]. The configuration does not specify the receiver's accuracy, so the 100 m requirement cannot yet be verified by analysis; it becomes a datasheet item for S5, *Orbit Determination, Control and Propulsion*. After passivation the GNSS is off, and the 100 m must come from the space surveillance segment tracking a passive 6U.

### 9.3.4 Trackability and identification

Others can only avoid what they can see. ESA requires that a spacecraft be trackable by a space surveillance segment, which in the LEO protected region generally means at least one dimension larger than 10 cm [ESSBSTU007, 5.3.3.5 a and Note], and that it can be identified unambiguously within one day of injection [5.3.3.5 e]. EOSAT-1's largest body dimension is 0.366 m and its deployed span 1.06 m [C, geometry.yaml], comfortably above the guideline. It carries no laser retroreflector [EXTENSION X-7].

Identification is the harder part on a rideshare. Dozens of small spacecraft leave the dispenser stack within minutes of each other on nearly identical orbits, and for days the catalogue holds a cluster of objects that cannot be told apart. The first CDMs after deployment may therefore refer to an object whose identity is uncertain. The operator's own GNSS ephemerides, shared on the first day, are the most effective help a team can give the screening service; ESA notes that availability of ephemerides aids identification [5.3.3.3 g, Note 2]. On EOSAT-1 this means that the first contacts of LEOP should downlink and forward a GNSS position block, a task that belongs in the LEOP card set (O1 Chapter 14) rather than in commissioning.

**Table 9.2** — EOSAT-1 against ESA's collision-avoidance and trackability requirements (status at the end of this chapter's analysis).

| Requirement (ESSB-ST-U-007) | What it asks | EOSAT-1 provision | Status |
|---|---|---|---|
| 5.3.3.2 c | Recurrent manoeuvre capability if natural decay > 5 yr or cumulative Pc (> 1 cm) > 10⁻³ | Iodine ion thruster, 0.6 m/s allocated to avoidance | Provided |
| 5.3.3.2 d, e | Quantify operational impact; expected conjunctions at 10⁻⁴ and 10⁻⁶ and manoeuvres caused for others | §9.6 of this chapter | Analysed (screening level) |
| 5.3.3.3 a, b | Pc threshold ≤ 10⁻⁴; lower if > 1 cm density exceeds 10⁻⁷ km⁻³ | Threshold to be set in the operations plan | Open, see L2-DR-10 |
| 5.3.3.3 g | Ephemerides within 1 day of injection | GNSS on board; first-day ODM not yet in LEOP cards | Partly met |
| 5.3.3.3 h | Manoeuvre within 2 days of injection if natural decay > 5 yr | Propulsion permitted only after commissioning (2–4 weeks) | Not met, see L2-DR-09 |
| 5.3.3.3 j | Assess in 4 h; manoeuvre if warned ≥ 12 h ahead; else communicate status | Timeline in WE 9.2; missed-avoidance estimate in §9.6.3 | Met with daily reading of warnings |
| 5.3.3.5 a | Trackable (≥ 10 cm) | 0.366 m bus, 1.06 m span | Met |
| 5.3.3.5 d | Position accuracy better than 100 m during operations and after end of life | GNSS accuracy unspecified; passive tracking after EOL | Open (S5 datasheet) |
| 5.3.3.5 e | Identified within 1 day | Depends on first-day ephemeris sharing | Partly met |

*[Source: ESSBSTU007 clause 5.3.3; EOSAT-1 configuration as cited in the text]*

## 9.4 Coordination between operators

### 9.4.1 Who moves

There are no binding rules of the road in orbit. When two active spacecraft approach, nothing in international law decides which of them should manoeuvre, and a burn by each, uncoordinated, can cancel or worsen the separation. ESA's requirement sets an order of priority for its own missions: first establish a coordinated manoeuvre plan with the other party; when one of the two is transiting (raising its orbit after injection or lowering it for disposal), the transiting spacecraft gives way to the one holding a fixed altitude unless agreed otherwise; and only if no coordination can be established does the operator plan a manoeuvre alone [ESSBSTU007, 5.3.3.3 o]. NASA's handbook makes the same point from the other side, recommending direct contact with the other operator whenever the secondary object is active and manoeuvrable [NASACAHB2026, §6].

The transiting rule has a direct consequence for EOSAT-1. During its disposal, the spacecraft is the transiting party for the month of NOM-014 arcs that take its perigee from 513 km to 390 km (Chapter 6), and after passivation it cannot give way to anyone. Its descent then crosses the dense shells at 450 to 500 km, where the active satellites are almost all manoeuvrable constellation members. Those satellites will move for it. Section 9.6.2 estimates how often.

### 9.4.2 Screening services and registration

To take part in the system an operator needs an account with a screening service, a maintained record of the spacecraft (with its points of contact, active status and manoeuvrability flag) and a routine for sending ephemerides and receiving CDMs. For EOSAT-1 the minimum is a space-track.org account with the operator contact section filled in before launch, a TraCSS registration (available since May 2026), and the screening request in the launch documentation so that the object is catalogued and screened from the first day [NASACAHB2026, §3–§4; TraCSSFAQ]. The Canadian licence condition on space situational awareness registration, which O1 Chapter 19 discusses, points the same way [ISEDSMSE00926].

The obligation does not end when the mission ends. After the last command, the record must say that the object is inactive and non-manoeuvrable, so that other operators know that the burden of any later conjunction is theirs. ESA asks the operator to tell the surveillance segment of any anomaly that affects the ability to manoeuvre [ESSBSTU007, 5.3.3.5 g]; at end of life that anomaly is permanent.

Figure 9.3 gathers these obligations in one picture.

![Figure 9.3](figures/out/fig_l2_9_3_swimlane.png)

**Figure 9.3** — Who does what in a conjunction. The spacecraft operator shares ephemerides and planned manoeuvres; the screening service screens and issues CDMs; the operator assesses within four hours, designs and screens options, coordinates with the other operator when it is active, decides, executes and shares the new ephemeris for rescreening. A spacecraft that cannot manoeuvre must still communicate its status.

*[Source: ESSBSTU007 5.3.3.3 j, k–o; NASACAHB2026 §6; TraCSSFAQ]*

## 9.5 Small debris and shielding

### 9.5.1 Cumulative probability from end of life

ESA's clearance requirement adds a collision condition to the familiar lifetime condition: from end of life until re-entry, the cumulative collision probability with space objects larger than 1 cm must stay below 10⁻³ [ESSBSTU007, 5.4.2.3 a.2]. The probability is computed with the complete geometry, appendages included, in a random tumble or the long-term attitude of the abandoned spacecraft, using an environment model calibrated to the latest epoch [6.2 b, e]. ESA's method discretises the decay trajectory into slices, takes the annual collision probability of each slice from its ARES tool and the MASTER population, and sums them weighted by the time spent in each slice [ESACubeSatSDM2025, slides 17–18].

A useful result follows from the decay equation. For a circular orbit decaying by drag, $dt = -B\,da/(\rho\sqrt{\mu a})$ with $B = m/(C_D A_d)$. If $F(a)$ is the flux of objects larger than 1 cm and $A_c$ the collision cross-section, the cumulative expected number of impacts over the decay is

$$N = \int F A_c\,dt = \frac{m}{C_D}\,\frac{A_c}{A_d}\int_{a_{re}}^{a_0}\frac{F(a)}{\rho(a)\sqrt{\mu a}}\,da$$

When the collision area and the drag area are the same, as they are for a tumbling object, the area cancels: a spacecraft that is twice as large decays twice as fast and spends half as long being a target. For passive decay from a given altitude, the cumulative collision probability scales with mass and is independent of size. ESA's published curves for CubeSats and small satellites show the same ordering, the heavier classes sitting higher [ESACubeSatSDM2025, slide 16]. The result also shows what does change the number: the altitude at which decay starts, through the flux-to-density ratio in the integral.

### 9.5.2 Worked Example 9.3: EOSAT-1's exposure to untracked debris

**Inputs.**

- ESA's published cumulative-collision-probability curve for a 6U CubeSat of area-to-mass ratio 0.0112 m²/kg, computed with MASTER's 2024 population and the median decay over a solar cycle from a sun-synchronous orbit, read at 513 km: about 1.2 × 10⁻⁴ [ESACubeSatSDM2025, slide 16; read from the figure].
- A 6U mass of 10 kg for that curve [ASSUMPTION; sensitivity 8 and 12 kg].
- EOSAT-1: tumbling collision area 0.214 m² [EXTENSION X-1]; lifetimes after end of life 4.95 and 14.15 yr naturally, 1.46 and 4.17 yr after disposal (mean and solar minimum; NUMBERS H1, H3); active phase 2 yr.

**Method.** Invert ESA's curve for an effective flux. The reference 6U has $B = 1/(2.2 \times 0.0112)$ = 40.6 kg/m² and therefore decays from 513 km in 2.58 yr at mean activity with the volume's integrator. With 10 kg its area is 0.112 m², and $F_{eff} = P_c/(A\,T)$ = 4.15 × 10⁻⁴ impacts per m² per year. This is an effective flux averaged over the descent from 513 km, which differs from the local flux at 513 km. EOSAT-1's expected number of impacts is then $\lambda = F_{eff} A_c t$ and the probability of at least one is $1-e^{-\lambda}$.

**Results.** The impact rate on EOSAT-1's 0.214 m² is 8.89 × 10⁻⁵ per year.

**Table 9.3** — EOSAT-1's probability of an impact by an object larger than 1 cm.

| Phase | Duration (yr) | Probability | Against ESA limit (10⁻³ from end of life) |
|---|---|---|---|
| Active phase | 2.0 | 1.78 × 10⁻⁴ | (counts against disposal reliability) |
| After EOL, natural decay, mean activity | 4.95 | 4.40 × 10⁻⁴ | Meets |
| After EOL, natural decay, solar minimum | 14.15 | 1.26 × 10⁻³ | Exceeds |
| After EOL, disposal, mean activity | 1.46 | 1.30 × 10⁻⁴ | Meets |
| After EOL, disposal, solar minimum | 4.17 | 3.71 × 10⁻⁴ | Meets |

*[Source: analysis/ch09_collision.py (C4); ESACubeSatSDM2025 slide 16]*

**Checks.** (1) An independent route. DISCOS gives 1.57 million objects larger than 1 cm (68 450 above 10 cm plus 1.5 million between 1 and 10 cm) against 47 450 catalogued, a ratio of 33.1 [DISCOS2026]. Multiplying the catalogued density near 513 km, 5 × 10⁻⁸ km⁻³ (§9.6.1), by that ratio and by a relative speed of 7.6 km/s gives 3.96 × 10⁻⁴ m⁻² yr⁻¹, within 5 % of the effective flux. The agreement is partly luck, since the ratio is a global average and fragments are concentrated higher up, but it shows that the inverted flux is of the right size. (2) The mass sensitivity: with an 8 kg or 12 kg reference 6U the flux is 5.19 × 10⁻⁴ or 3.46 × 10⁻⁴ m⁻² yr⁻¹, a band of +25 % to −17 % that changes no verdict in Table 9.3: the solar-minimum natural case gives 1.57 × 10⁻³, 1.26 × 10⁻³ and 1.05 × 10⁻³ for the three masses and stays above 10⁻³ in all of them. (3) Dimensions: m⁻² yr⁻¹ × m² × yr is dimensionless.

**Reading the result.** On this route EOSAT-1 meets the 10⁻³ condition with disposal in every case and without disposal at mean activity. Chapter 2 estimated the same quantity by a second route (§2.5, Table 2.2) and found it about four times higher for the disposal orbit: 5.30 × 10⁻⁴ at mean activity and 1.51 × 10⁻³ at solar minimum, against 1.30 × 10⁻⁴ and 3.71 × 10⁻⁴ here. The two routes differ in what they can see. Chapter 2 follows the catalogue density shell by shell through the constellation shells below 513 km and adds the 10 m² assumed for an intact object to EOSAT-1's own cross-section; the effective flux used here is a single number inverted from ESA's curve for a reference 6U, which carries no altitude profile and no information on the size of the objects struck. Most of Chapter 2's excess comes from manoeuvrable constellation satellites, whose counting is one of the options of finding L2-DR-01. The verdict on the 10⁻³ condition therefore stays open until MASTER and DRAMA are run on EOSAT-1's own trajectory. ESA's verification uses the median lifetime over a solar cycle (§9.5.1 and Chapter 5), whose value for natural decay, 4.83 yr in Chapter 5, sits close to the mean-activity case; so the collision condition, like the lifetime condition, is met by natural decay only narrowly and is met comfortably after the disposal burn. The effective flux comes from a figure read by eye and a mass assumption, so the numbers carry perhaps a factor of two of uncertainty, and a compliance case needs MASTER and DRAMA run on EOSAT-1's own trajectory. And the probability during the active phase, 1.78 × 10⁻⁴, does not appear in the clearance requirement at all: it belongs in the probability of successful disposal, which ESA defines to include impacts that prevent disposal [ESSBHBU002, 4.4.1]. Against the 0.92 of extension X-6 it is negligible.

### 9.5.3 Shielding and layout

A 1 cm aluminium sphere has a mass of 1.41 g; at 10 km/s its kinetic energy is 70.7 kJ, which no CubeSat panel can stop. Shielding on a small spacecraft is therefore aimed at the sub-centimetre population, which can cause failures without break-up: a damaged thruster grid, a cut harness, a cracked cell string. ESA's guidelines treat this as a vulnerability analysis, done for two failure scenarios that matter to sustainability, loss of the ability to manoeuvre and loss of the ability to dispose [ESSBHBU002, Annex C]. The design response is mostly layout: put the tank, the thruster valves and the disposal-critical harness behind other equipment as seen from the ram direction, and avoid routing redundant harness branches side by side. The `debris_impact_hermes3` scenario in the simulator (on a sister spacecraft) shows the consequence of a small strike on a solar wing that cascades through power, attitude and thermal control [C, scenarios/debris_impact_hermes3.yaml]; Problem 7 asks what design choices would have contained it. The impact of a 1 cm-class particle on a Sentinel-1A solar array is the public case study [Krag2017, further reading].

## 9.6 EOSAT-1's collision-avoidance capability

### 9.6.1 Tracked-object exposure at 513 km

O3 measures the catalogued population from a snapshot of 13 November 2026. The densest band is 450–475 km, with 6 226 residence-weighted objects and a density of 4.2 × 10⁻⁷ km⁻³, almost all of them Starlink satellites; the next band up, 475–500 km, holds 2.7 × 10⁻⁷ km⁻³; and a typical 25 km band between 500 and 900 km has 3–5 × 10⁻⁸ km⁻³ [O3, Ch. 5]. EOSAT-1's 503–530 km altitude range lies just above the two dense bands. This chapter uses 5 × 10⁻⁸ km⁻³ at 513 km [E, upper end of O3's range], a relative speed of 7.6 km/s, which is the circular speed and O3's mean crossing speed for orbits whose planes cross [E, O3 Ch. 5], and, below 450 km where O3 gives no value, the same 5 × 10⁻⁸ km⁻³ [ASSUMPTION].

The encounter flux on EOSAT-1 is then $F = S\,v_{rel}$ = 11.99 encounters per km² of encounter plane per year. For a combined HBR of 0.5 m the expected number of collisions without avoidance is $\lambda = F\pi R^2$ = 9.42 × 10⁻⁶ per year (3.77 × 10⁻⁵ for 1.0 m). With O3's effective cross-section $(\sqrt{a}+\sqrt{A})^2$, taking EOSAT-1's 0.214 m² against a mean catalogued area of 1 m² [ASSUMPTION], the rate is 2.57 × 10⁻⁵ per year, or 5.13 × 10⁻⁵ over the two-year active phase. The rate of 1 cm impacts from WE 9.3 is 3.5 times higher, which is consistent with ESA's order-of-magnitude statement in §9.1 for a small spacecraft that presents little area to large objects.

### 9.6.2 The alert burden and the burden on others

**EOSAT-1's own alerts.** By result 2 of §9.2.4 the number of alerts above 10⁻⁴ cannot exceed $\lambda/(eP_{th})$. For an HBR of 0.5 m this bound is 0.0346 alerts per year, 0.0693 over two years; for 1.0 m it is 0.139 per year, 0.277 over two years. The bound is reached only when the covariance is close to $\sigma$ = 21.4 m (0.5 m HBR) or 42.9 m (1.0 m). EOSAT-1 should expect perhaps one actionable warning in its active life, quite possibly none. ESA's own small-satellite example assumes 0.2 events a year over three years [ESACubeSatSDM2025, slide 37], higher than these bounds, which is to be expected for a larger hard-body radius or a denser orbit. The six events in EOSAT-1's Δv budget are a generous allowance; their real role is to cover the propellant of a manoeuvre that has to be repeated or enlarged after an updated CDM.

**The burden EOSAT-1 places on others.** ESA asks for the expected number of conjunctions and of manoeuvres triggered on other spacecraft, during operations and until re-entry [ESSBSTU007, 5.3.3.2 e]. This is where EOSAT-1's descent matters. The script slices the orbit-averaged decay into 5 km altitude bins, accumulates the time spent in each, and weights it by the band density and by the effective cross-section, using O3's value of about 30 m² for the Starlink satellites that fill the 450–500 km bands [E, O3 Ch. 5] and 1 m² elsewhere [ASSUMPTION]. Figure 9.4 shows the time distributions.

![Figure 9.4](figures/out/fig_l2_9_4_shells.png)

**Figure 9.4** — Years spent by EOSAT-1 in each 5 km altitude bin while decaying naturally from 513 km (4.95 yr) and after the NOM-014 burn to 513 × 390 km (1.46 yr), mean solar activity, against the catalogued density (dashed; O3's bands from the 13 November 2026 snapshot above 450 km, assumed 5 × 10⁻⁸ km⁻³ below). Natural decay lingers in the dense shells; the eccentric disposal orbit only passes through them.

The difference between the two curves is the most striking result of the chapter. Decaying naturally at mean activity, EOSAT-1 spends 2.31 yr in the 450–500 km shells; at solar minimum, 6.6 yr. After the disposal burn the perigee is below the shells and the spacecraft crosses them twice per orbit, spending 0.25 yr (mean) or 0.73 yr (solar minimum) inside them in total. The expected number of collisions without avoidance during the descent is 6.52 × 10⁻³ for natural decay and 8.0 × 10⁻⁴ after disposal (mean activity), almost all of it in the dense shells. Every one of those collisions would be avoided by the other party, because EOSAT-1 is passive by then and the constellation satellites manoeuvre. Applying the bound $\lambda/(eP_{th})$ at 10⁻⁴, a passive EOSAT-1 could trigger up to 23.7 avoidance manoeuvres by other operators while decaying naturally at mean activity (67.8 at solar minimum), against 2.83 (8.08) after the disposal burn.

**Table 9.4** — EOSAT-1's descent through the 450–500 km shells and the avoidance burden it creates for others (upper bound at $P_{th}$ = 10⁻⁴).

| Case | Lifetime (yr) | Years in 450–500 km | Expected collisions, no avoidance | Manoeuvres by others, at most |
|---|---|---|---|---|
| Natural, mean activity | 4.95 | 2.31 | 6.52 × 10⁻³ | 23.7 |
| Natural, solar minimum | 14.15 | 6.6 | 1.86 × 10⁻² | 67.8 |
| Disposal, mean activity | 1.46 | 0.25 | 8.0 × 10⁻⁴ | 2.83 |
| Disposal, solar minimum | 4.17 | 0.73 | 2.29 × 10⁻³ | 8.08 |

*[Source: analysis/ch09_collision.py (C5); densities from O3 Ch. 5]*

The numbers are bounds built on assumed areas and a density profile that is itself a snapshot, and a compliance case would use ESA's or NASA's tools. The direction does not depend on those choices: the disposal burn reduces the burden EOSAT-1 places on the constellations below it by a factor of about eight, a sustainability benefit that the lifetime rule alone does not reveal.

### 9.6.3 Missed avoidance manoeuvres

ESA's method of §9.3.1 needs three inputs. The longest period in which a warning cannot be acted on, $t_C$, is set by staffing: if EOSAT-1's team reads warnings during a twelve-hour working day [ASSUMPTION], a warning that arrives just after the end of the day waits 12 h, then needs up to 4 h of assessment, up to 79 min for a contact, 13 min of reservoir warm-up and half of a 25.8-minute arc, so $t_C$ = 17.75 h. ESA's slide gives about 10 % of events first appearing in the last day before TCA, for a CubeSat example with a 20 h gap [ESACubeSatSDM2025, slide 37]; the same fraction is used here. With the upper bound of 0.277 actionable events over two years (1.0 m HBR), the expected number of missed manoeuvres is 0.0277, far below one. EOSAT-1 meets ESA's twelve-hour requirement without a night shift, provided that warnings are read every day including weekends, as O1 §9.6.5 asks.

### 9.6.4 Design-review findings

**Finding L2-DR-09 — no manoeuvre capability within two days of injection.** ESSB-ST-U-007 5.3.3.3 h asks for an avoidance manoeuvre within two days of injection when natural decay exceeds five years. EOSAT-1's natural decay is 4.95 yr at mean activity but 14.15 yr at solar minimum (NUMBERS H1), and Chapter 5's probabilistic median is 4.83 yr with 45 % of the ensemble above five years. EOSAT-1 sits on the boundary of the requirement. Its operations, however, permit propulsion only after the declaration of the nominal phase at the end of commissioning, which O1 plans as two to four weeks after launch (O1 Chapter 15; the declaration "permits the propulsion to arm"). The arming interlock `min_phase: 6` enforces the rule on board [C, prop.yaml]. Options:

1. Argue non-applicability from the median lifetime (4.83 yr below 5 yr), recorded in the SDMP with the Chapter 5 analysis. Cheapest, but it leans on a 3 % margin that a change of drag area (NUMBERS N-1) or a different solar-cycle phase at launch could erase.
2. Add an accelerated propulsion-commissioning contingency card: reservoir warm-up, arm and a 0.1 m/s test-grade arc available within 48 h after the end of the launcher's no-manoeuvre period, with the interlock relaxed by a phase-override command held by the Flight Director. This meets the requirement as ESA's guidance reads it, at the cost of a new card and an override that must itself be protected against misuse.
3. Request a waiver, using the low alert rate of §9.6.2 (at most 0.0346 alerts per year) as the risk argument.

The recommended course is option 2, with option 1 documented as the fallback argument. Owner: O1 (card) and S7, *Flight Software* (interlock override); EOSAT-1 is licensed by ISED, whose decision sets no two-day figure and no manoeuvre timing at all. ISED does ask for the capability and the procedure: a satellite above the altitudes of crewed missions shows that it can perform avoidance manoeuvres (D14), and every applicant describes its conjunction-assessment and avoidance procedures with thresholds for action (D8) [ISEDSMSE00926]. EOSAT-1 at 513 km flies above today's crewed stations, so both apply to it. The two-day timing therefore binds only if the mission adopts ESA's requirements, as this volume's compliance matrix does (Chapter 4), while the capability and the written procedure are owed to ISED either way.

**Finding L2-DR-10 — the collision-probability threshold is not set, and 10⁻⁴ may remove no risk.** EOSAT-1's operations plan states 10⁻⁴ only as an example (O1 §9.6). A bare 10⁻⁴ is insufficient for EOSAT-1. First, the effective density of objects larger than 1 cm derived in WE 9.3, 1.73 × 10⁻⁶ km⁻³, is above ESA's 10⁻⁷ km⁻³ trigger, so ESSB-ST-U-007 5.3.3.3 b requires the threshold that removes 90 % of the annual collision probability. Second, by §9.2.4 a threshold removes nothing when the covariance gives $P_{c,\max}$ below it, which for a 0.5 m HBR happens above $\sigma$ ≈ 35 m. Options: (a) adopt $P_{th}$ = 0.1 $P_{c,\max}$ evaluated per event, with a floor at 10⁻⁵; (b) adopt a fixed 10⁻⁵ as NASA allows for conservative missions [NASACAHB2026, §6.3], accepting more alerts; (c) improve the covariance by sharing GNSS ephemerides so that EOSAT-1's own contribution is small. The recommended course is (c) in all cases together with (a), with the threshold written into the operations plan before launch. Owner: L2 with O1.

## Summary

- Collision risk has a tracked part, which can be avoided by manoeuvres, and an untracked part, which can only be reduced by choosing orbit and lifetime and by layout. For a small spacecraft in LEO the untracked part is the larger.
- The two-dimensional collision probability scales with the square of the hard-body radius and shows dilution: a poor covariance makes an event look safer. For small hard-body radii a threshold $P_{th}$ removes a fraction $1-P_{th}/P_{c,\max}$ of the risk, and the number of alerts cannot exceed $\lambda/(eP_{th})$.
- EOSAT-1 needs 29.3, 14.6 and 9.8 mm/s for 500 m of separation one, two and three orbits ahead; its 0.1 m/s per event, a 25.8-minute arc at 0.80 mN, gives 6.49 km even after a twelve-hour warning. Time limits it; the propellant allocation is ample. At 29.3 mm/s the one-orbit case needs 455 s of thrust, so it still fits inside one orbit.
- Its expected actionable warnings are at most 0.0693 (0.5 m HBR) to 0.277 (1.0 m) over two years, and the expected number missed through unstaffed hours is 0.0277.
- The cumulative probability of an impact by an object larger than 1 cm after end of life is 1.30 × 10⁻⁴ to 3.71 × 10⁻⁴ with disposal on ESA's 6U curve, against the 10⁻³ limit, and 1.26 × 10⁻³ at solar minimum without it; Chapter 2's catalogue route gives about four times more, so finding L2-DR-01 stays open.
- The disposal campaign cuts the time EOSAT-1 spends in the dense 450–500 km shells from 2.31 to 0.25 yr (mean activity) and the avoidance burden it imposes on others by about a factor of eight.
- Findings L2-DR-09 (no manoeuvre within two days of injection) and L2-DR-10 (threshold not set; 10⁻⁴ may remove no risk) are open.

## Problems

1. **Along-track miss.** EOSAT-1 applies 0.1 m/s prograde one day before TCA. Compute the along-track displacement at TCA with the linear rule and with the Clohessy–Wiltshire expression, and explain the sign. *Answer: 25.92 km (linear, 3 × 0.1 × 86 400 m); 25.6 km (CW at 24 h); the spacecraft arrives late, because a prograde burn raises the orbit and lengthens the period.*

2. **Who carries the burden.** Two satellites approach with $P_c$ = 3 × 10⁻⁴. Satellite A can manoeuvre but shares no ephemeris; satellite B can manoeuvre and shares daily. Explain, with reference to the screening process, why A's silence shifts risk and work to B even if A manoeuvres correctly. *Answer: qualitative; B's screening uses a catalogue orbit of A that is wrong after A's burn, so B may manoeuvre needlessly or into a new conjunction; ESSB-ST-U-007 5.3.3.3 k–m and NASA's handbook require the plan to be shared.*

3. **Scenario.** Run the simulator scenario `prop_burn_eclipse_power` and record the avoidance decision: the earliest legal burn time after the arming interlocks, the Δv and the along-track displacement at TCA. *Answer: depends on the run; check the displacement against $3\Delta v\,t$.*

4. **Orbit accuracy.** ESA requires a position accuracy better than 100 m. Assume a GNSS solution with 10 m (1σ) position error and an along-track velocity error of 0.05 m/s, propagated for one day without drag error. Estimate the along-track position error after one day and say whether the 100 m is met over the orbit-determination interval but not over a one-day forecast. *Answer: a velocity error δv changes the period, giving about $3\,\delta v\,t$ = 3 × 0.05 × 86 400 ≈ 13 km after one day; the 100 m applies over the orbit-determination interval (at least one revolution: 3 × 0.05 × 5 693 ≈ 0.85 km), so velocity knowledge of order 5 mm/s or a fit over several revolutions is needed.*

5. **Dilution.** For the conjunction of WE 9.1 with HBR 0.5 m, find the covariance scale factor that maximises $P_c$ and the maximum value. Explain why a low $P_c$ at $k$ = 1 does not prove the event safe. *Answer: $k$ = 0.667, $P_{c,\max}$ = 6.89 × 10⁻⁶; to the right of the peak a larger uncertainty lowers $P_c$, so a low value can reflect poor data rather than a large miss.*

6. **Avoidance manoeuvres per year.** At 513 km the catalogued encounter flux is 12.0 km⁻² yr⁻¹. For a combined HBR of 1.0 m and an isotropic covariance of 30 m, compute $P_{c,\max}$, the alert rate at 10⁻⁴ and the fraction of risk removed. *Answer: $P_{c,\max}$ = 5.56 × 10⁻⁴; alerts = 12.0 × 2π × (0.030)² × ln 5.56 = 0.116 per year; η = 82 % (0.82).*

7. **Small-debris strike.** Read the scenario `debris_impact_hermes3`. List three design choices that would have reduced the cascade (power, attitude, thermal), and say which of ESA's vulnerability scenarios each protects. *Answer: qualitative; for example separate wing harness routes, a load-shed that protects heaters, wheel momentum management independent of the damaged array; each protects the manoeuvre or disposal capability.*

8. **Mass and area.** A 3U of 4 kg and a 12U of 20 kg, both tumbling with the same area-to-mass ratio, decay passively from 513 km. Using §9.5.1, compare their cumulative probabilities of a 1 cm impact. *Answer: same B and lifetime; probability proportional to area, hence to mass; the 12U's is 5 times the 3U's.*

9. **ESA's 90 % rule.** For EOSAT-1 with an isotropic covariance of 15 m and HBR 0.5 m, find the threshold that ESSB-ST-U-007 5.3.3.3 b requires, and the number of alerts per year at that threshold. *Answer: $P_{c,\max}$ = 5.56 × 10⁻⁴; $P_{th}$ = 5.56 × 10⁻⁵ (lower than 10⁻⁴, so it governs); alerts = 12.0 × 2π × (0.015)² × ln 10 = 0.039 per year.*

10. **Burden of a lower operating orbit.** Suppose EOSAT-1 had been inserted at 480 km, inside the dense band at 2.7 × 10⁻⁷ km⁻³. Without new integration, estimate by what factor its tracked encounter rate during operations would change, using a 30 m² effective area for the constellation satellites. *Answer: rate ∝ S × σ_eff: (2.7 × 10⁻⁷ × 35.28)/(5 × 10⁻⁸ × 2.14) = 89.1 times higher, with σ_eff = (√0.214 + √30)² = 35.28 m².*

## References

Keys as in SOURCES.md: DISCOS2026; ESSBHBU002; ESSBSTU007; ESACubeSatSDM2025; NASACAHB2026; TraCSSFAQ; ISEDSMSE00926; IADC2025; UNLTS2019; Braun2016 (further reading); Krag2017 (further reading); O1; O3.

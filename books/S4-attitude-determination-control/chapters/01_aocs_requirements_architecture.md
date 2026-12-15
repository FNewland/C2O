# Chapter 1 — The AOCS of a small spacecraft

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 10 (the concept-level AOCS) and Chapter 5 (requirements). ECSS-E-ST-60-30C, *Satellite attitude and orbit control system (AOCS) requirements* [ECSS-E-ST-60-30C], and ECSS-E-ST-60-10C, *Control performance* [ECSS-E-ST-60-10C], both free from ecss.nl after registration. The operations side of everything in this chapter is in O1, *Spacecraft Mission Operations*.

A spacecraft that carries an imager, an antenna or a solar array has to point it. The attitude and orbit control subsystem (AOCS) is the part of the spacecraft that knows which way the vehicle faces, decides which way it ought to face, and applies the torques that close the difference. On a 6U CubeSat it is a handful of units the size of a deck of cards, a few thousand lines of flight software and a set of modes, yet it touches every other subsystem: it sets the solar array's illumination, the imager's geolocation, the thermal attitude, the antenna geometry and the burn direction of the thruster.

This chapter sets out what an AOCS does, how its requirements are derived from the mission, which architectures a small spacecraft can choose from, and how EOSAT-1's AOCS is built. It closes with the life cycle of the subsystem and the route the rest of the book takes through it. The two worked examples derive EOSAT-1's pointing requirements from its imager and repeat the architecture trade that produced its hardware. The first of them exposes an inconsistency between the proposed stability requirement and the on-board capture gate, which is recorded as a design-review finding.

## Learning objectives

By the end of this chapter, you will be able to:

1. State the functions of an AOCS (determination, control, momentum management, safe-mode support, orbit-control support) and map each to EOSAT-1 hardware.
2. Derive AOCS-level requirements (pointing, knowledge, stability, slew, safe-mode power) from a payload and mission need, written in the error indices of ECSS-E-ST-60-10C.
3. Select an AOCS architecture for a stated pointing class and justify the choice with a weighted trade and a sensitivity check.
4. Give the NASA equivalents of the ECSS terms used for the subsystem and its performance.

---

## 1.1 What an AOCS does

### 1.1.1 Determination, control and the loop

Attitude is the orientation of a body frame fixed in the spacecraft relative to a reference frame: an inertial frame, an Earth-fixed frame, or a frame that follows the orbit. Chapter 2 defines these frames and the mathematics that relates them. The AOCS carries out two jobs on that quantity. **Attitude determination** estimates the present attitude and angular rate from sensor measurements. **Attitude control** compares the estimate with a reference attitude, computes a corrective torque, and commands actuators to produce it. The two jobs form a feedback loop closed through the dynamics of the spacecraft, and every performance question in this book is a question about some part of that loop.

Figure 1.1 shows the loop as EOSAT-1 implements it. Sensors measure directions (to the Sun, to stars, along the geomagnetic field) and rates. Determination algorithms turn the measurements into an attitude quaternion, a rate and an estimate of the gyro bias. A reference generator supplies the attitude the spacecraft should hold in the current mode. Control laws produce a torque or a magnetic dipole command. Actuators (reaction wheels and magnetorquer rods on EOSAT-1) apply torque to the body, and the rigid-body dynamics, driven also by the environmental disturbance torques of Chapter 4, move the spacecraft to a new attitude that the sensors then measure. A mode manager above the loop decides which sensors, laws and actuators are active, and the fault detection, isolation and recovery (FDIR) function watches the loop for failures.

![Figure 1.1](figures/out/fig_S4_01_1_aocs_blocks.png)

**Figure 1.1** — The AOCS loop of EOSAT-1. Sensors feed determination, determination feeds the control laws, the control laws command the actuators, and the spacecraft dynamics close the loop. The mode manager selects the reference and the active units; FDIR can force a transition to the safe attitude. Unit counts are those of `aocs.yaml` and `geometry.yaml`.

*[Source: EOSAT-1 configuration `subsystems/aocs.yaml`, `geometry.yaml`, `manual/02_aocs.md` [EOSAT1-CFG]; simulator model `aocs_basic.py` [EOSAT1-SIM]]*

Determination and control are distinct problems with distinct error budgets. The **knowledge error** is the difference between the true attitude and the on-board estimate; it is set by sensor noise, sensor alignment, the estimator and the reference models it uses. The **control error** is the difference between the estimate and the reference; it is set by actuator authority, disturbances, the control law and its bandwidth. The pointing error that the payload sees is the combination of the two. An AOCS engineer keeps the two apart because they are verified differently and fail differently: a magnetometer with a calibration error degrades knowledge but leaves the controller content, whereas a saturated wheel degrades control while the estimator still knows exactly where the spacecraft points.

### 1.1.2 Momentum management and the external torque budget

A reaction wheel can only exchange angular momentum with the spacecraft body. When an external torque acts on the spacecraft for a long time, and the control loop holds the attitude against it, the momentum that the torque delivers accumulates in the wheels until they reach their speed limit. **Momentum management** is the function that removes this momentum with an external torque, which on a small spacecraft in low Earth orbit is almost always magnetic: the magnetorquer rods create a dipole that reacts against the geomagnetic field. The sizing quantities are the momentum each orbit adds to the wheels (Chapter 4), the momentum envelope of the wheel cluster (Chapter 6) and the rate at which the rods can remove it (Chapter 9).

The external torques themselves form a budget. For EOSAT-1 at 513 km the worst-case magnitudes computed from the configuration are 0.22 µN m from the gravity gradient, 0.23 µN m from aerodynamic drag, 0.12 µN m from solar radiation pressure and 0.55 µN m from the spacecraft's residual magnetic dipole, with a sum of 1.12 µN m [EOSAT1-CFG]. Chapter 4 derives each term and shows which parts are secular and which cyclic. The rods can produce 40 to 79 µN m, between 35 and 71 times the disturbance sum, so the momentum budget closes by a wide margin on torque. It is the geometry of the magnetic torque, which can only act perpendicular to the field, that makes momentum dumping slow, and Chapter 9 treats that limit.

### 1.1.3 Safe mode and orbit-control support

The AOCS also supports **safe mode**: after separation, after a reset or after a serious fault it must bring the spacecraft from an unknown tumble to a power-positive, thermally benign attitude with the fewest possible units. On EOSAT-1 this is the chain DETUMBLE (magnetometer and rods only) followed by COARSE_SUN (sun sensors, magnetometer and rods, then wheels once commissioned). Finally, the AOCS supports **orbit control**: it holds the burn attitude while the propulsion module fires, and it absorbs the torque from any misalignment between the thrust line and the centre of mass. Chapter 4 shows that this second function is the hardest case of EOSAT-1's momentum budget.

### 1.1.4 AOCS, ADCS and GN&C: ECSS and NASA names

The European standards call the subsystem the attitude and orbit control system, AOCS, and treat its requirements in ECSS-E-ST-60-30C [ECSS-E-ST-60-30C]. The ECSS training material summarises how that standard is organised for practising engineers [ECSS-TRN-E60-AOCS]. NASA and most of the small-satellite community use attitude determination and control system, ADCS, for the attitude part alone, and guidance, navigation and control, GN&C, for the wider discipline that includes orbit determination and manoeuvre design; NASA's survey of small-spacecraft technology files the subsystem under the title "Guidance, Navigation, and Control" [NASA-SOA-2026]. This book uses AOCS throughout, as D1 and O1 do, and uses ADCS only when it quotes a source that does.

The performance vocabulary also differs between the two traditions. ECSS-E-ST-60-10C defines a set of error indices with precise meanings, which Table 1.1 lists with the informal terms a NASA document or a vendor datasheet is likely to use for the same idea [ECSS-E-ST-60-10C]. The ECSS training course on control performance gives a plain account of the indices and of the statistical interpretations that go with them [ECSS-TRN-E60-CP].

**Table 1.1** — ECSS-E-ST-60-10C error indices used in this book and the informal terms found in NASA documents and datasheets.

| ECSS index | Meaning | Informal equivalent |
|---|---|---|
| APE, absolute performance error | Instantaneous difference between the target and the actual pointing of the controlled axis | pointing accuracy |
| MPE, mean performance error | Mean of the performance error over a stated window | pointing bias, mean offset |
| RPE, relative performance error | Difference between the instantaneous error and its mean over a window | pointing stability, jitter (short windows) |
| PDE, performance drift error | Difference between the means of the error over two windows separated in time | drift |
| AKE, absolute knowledge error | Instantaneous difference between the actual attitude and the on-board estimate | attitude knowledge, determination accuracy |
| RKE, relative knowledge error | Knowledge error relative to its mean over a window | knowledge stability |

*[Source: ECSS-E-ST-60-10C, Control performance, 15 November 2008; ECSS-TRN-E60-CP]*

Each index is meaningful only with three further pieces of information: the time window (for MPE, RPE and PDE), the confidence level (for example 99.73 %, the "3σ" of a Gaussian) and the statistical interpretation (temporal, ensemble or mixed), which says over what population of times and of spacecraft the confidence level applies. A requirement such as "pointing accuracy 0.1°" is incomplete until all three are given, and Chapter 11 spends most of its length on the consequences.

---

## 1.2 From mission need to AOCS requirements

### 1.2.1 Payload-driven requirements: boresight, knowledge, stability

AOCS requirements start from what the payload must do on the ground. For a pushbroom imager the chain runs from the detector geometry to angular quantities. The instantaneous field of view of one pixel is

$$\mathrm{IFOV}=\frac{p}{f},$$

where $p$ is the pixel pitch and $f$ the effective focal length. At altitude $h$ the ground sample distance at nadir is $\mathrm{GSD}=h\,\mathrm{IFOV}$ and the swath is $S=2h\tan\alpha$, with $\alpha$ the half-angle of the cross-track field of view. Each pointing quantity then maps onto a ground quantity. An absolute pointing error $\delta$ displaces the swath; at the swath edge the displacement is

$$\Delta x_{edge}=h\left[\tan(\alpha+\delta)-\tan\alpha\right]\approx\frac{h\,\delta}{\cos^2\alpha},$$

which grows by $1/\cos^2\alpha$ over the nadir value. A knowledge error of the same size leaves the image where it is and misplaces it on the map, so the knowledge requirement comes from the geolocation need. A rate error smears each line during its integration time $t_{line}$ by $\dot\theta\,t_{line}$, and across the duration of a scene it distorts the image geometry and, if the spectral bands view the same ground point at different times, misregisters one band against another.

The three classes of requirement therefore have different drivers. Absolute pointing protects coverage, knowledge protects geolocation, and stability protects image quality and band-to-band registration. Treating them as one number ("pointing 0.1°") is the most common mistake in early AOCS specifications, because a stability requirement that is merely implied by an accuracy requirement can be met in an unhelpful way or missed without anyone noticing.

### 1.2.2 Platform-driven requirements: power, communications, thermal, propulsion

The platform adds requirements of its own. The electrical power subsystem needs the solar arrays pointed within some angle of the Sun in each mode and a power-positive safe attitude. The communications subsystem needs the antenna pattern to cover the ground station during passes, which on EOSAT-1 is undemanding because the S-band patches on +Z and −Z form a quasi-omnidirectional pair [EOSAT1-CFG]. The thermal design imposes forbidden attitudes, such as keeping the radiator on −Z away from the Sun. The propulsion module needs the AOCS to hold the burn attitude within the interlock threshold, which `prop.yaml` sets at 2° of attitude error, and to absorb the misalignment torque during the burn. Finally, the mission plan sets slew requirements (angle and time) for off-nadir targets and calibration attitudes. Each of these platform needs goes into the AOCS specification as a requirement owned by another subsystem, and the interface is recorded in both specifications.

### 1.2.3 Writing the requirements in ECSS-E-ST-60-10C form

A pointing requirement written in ECSS form states the index, the controlled axis, the value, the window if the index has one, the confidence level and the statistical interpretation. The pattern is:

> The AOCS shall maintain the APE of the imager boresight about the cross-track and along-track axes below 0.10° with 99.73 % probability, mixed statistical interpretation, in FINE_POINT over the imaging window.

Each part of that sentence can be verified. The axis is defined in the body frame, the mode and the window define when the requirement applies, and the confidence level and interpretation define how a population of simulation runs or flight data is reduced to a pass or a fail. Requirements in this form also allocate cleanly: the APE budget splits into knowledge, control and alignment contributions that Chapter 11 combines with the rules of the ESA pointing error engineering handbook [ESSB-HB-E-003].

---

### Worked example 1.1 — Requirement flow-down from the EOSAT-1 imager

**Inputs.** From `subsystems/payload.yaml`: pixel pitch 5.5 µm, effective focal length 84.5 mm, 8192 pixels across track, line rate 244 Hz, frame length 2048 lines. From `orbit.yaml`: mean altitude 513 km. From `planning/activity_types.yaml`: the capture gate refuses an image unless the total pointing error is below 0.05° and the rate stability below 0.005 ° s⁻¹. From `manual/02_aocs.md` §7: attitude knowledge budget 0.05° (3σ) in NOMINAL with the zenith star tracker [EOSAT1-CFG]. The proposed requirement set E2 of this volume's `EOSAT1_EXTENSIONS.md` `[EXTENSION]`: APE ≤ 0.10°, AKE ≤ 0.05°, RPE ≤ half an IFOV.

**Method.** Compute IFOV, GSD and swath from the detector geometry; map the APE, the knowledge budget and the gates to ground displacements at nadir and at the swath edge; compute the smear over one line and the drift over one scene at the rate gate; compare the drift with the proposed RPE. The script is `analysis/ch01_requirement_flowdown.py`.

**Result.** The IFOV is 65.09 µrad, or 13.43″. The GSD at 513 km is 33.4 m, the full cross-track field of view is 29.856°, and the swath is 273.5 km. Table 1.2 gives the ground consequences of the angular quantities.

**Table 1.2** — EOSAT-1 pointing quantities mapped to the ground at 513 km (`analysis/ch01_requirement_flowdown.py`).

| Quantity | Angular value | At nadir | At the swath edge |
|---|---|---|---|
| APE (E2, proposed) | 0.10° | 895 m shift | 959 m shift, 0.35 % of the swath |
| Capture gate, total error | 0.05° | 448 m | 480 m |
| Knowledge budget (3σ) | 0.05° | 448 m geolocation error (13.4 GSD) | 480 m |
| Smear in one line at the rate gate | 0.074″ | 0.0055 pixel | — |
| Drift over one 8.39 s scene at the rate gate | 151.1″ | 11.3 pixels | — |

The configured closed-loop pointing in FINE_POINT has a per-axis standard deviation of 0.007°, or 0.021° at 3σ, which is 21 % of the proposed APE; NOMINAL's 0.020° gives 0.060° at 3σ, 60 % of the APE [EOSAT1-CFG]. Both modes meet the proposed accuracy, and the knowledge budget, at 448 m on the ground, sets the geolocation quality of the product.

Stability is where the numbers disagree. The proposed RPE is half an IFOV, 6.71″. A spacecraft that drifts at the full rate allowed by the capture gate, 0.005 ° s⁻¹, moves 151.1″ across the 8.39 s that a 2048-line scene takes, 22 times the RPE. Holding the whole-scene drift inside 6.71″ needs a rate of 2.22 × 10⁻⁴ ° s⁻¹, 23 times tighter than the gate. The gate and the requirement therefore describe different things, and as written they cannot both be the design rule.

**Sanity check.** The GSD of 33.4 m equals the value quoted in `payload.yaml` for 513 km, and the swath of 273.5 km equals the value the payload configuration derives from the same geometry. The smear over one line (0.0055 pixel) is the product of 0.005 ° s⁻¹ and the 4.098 ms line time, and is dimensionless as it should be. The small-angle form of the edge displacement, $h\delta/\cos^2\alpha$, gives 959 m to the nearest metre, matching the exact form.

*[Source: EOSAT1-CFG `payload.yaml`, `orbit.yaml`, `planning/activity_types.yaml`, `manual/02_aocs.md`; computed in `analysis/ch01_requirement_flowdown.py`]*

---

### 1.2.4 Design-review finding S4-DR-01: the RPE window

The disagreement in Worked example 1.1 is the kind of problem a requirements review exists to catch. Band-to-band registration of a multispectral pushbroom imager does not depend on the drift across a whole scene. It depends on the attitude change during the interval between two bands imaging the same ground point, which is set by the separation of the band strips on the focal plane divided by the line rate. Scene-long drift distorts the image geometry, and ground processing corrects it from the attitude telemetry, but it does not misregister the bands.

The capture gate of 0.005 ° s⁻¹ holds the attitude change within the 6.71″ RPE only if the band-to-band interval is no longer than 0.373 s, which at 244 lines per second is 91 lines. The configuration does not give the band layout, which belongs to the payload volume (P1). Three options follow.

1. **Define the RPE window as the band-to-band interval** and require the payload design to keep the band separation at or below 91 lines, or tighten the gate in proportion if the separation is larger. This keeps the gate as the on-board admission test and makes the RPE consistent with it. It is the option recommended here.
2. **Keep an 8.4 s window** and tighten the rate gate by a factor of 23 to 2.22 × 10⁻⁴ ° s⁻¹. This requires FINE_POINT performance and a rate-knowledge capability that the configured gyro and controller have not been shown to provide, and Chapter 11 would have to demonstrate it.
3. **Drop the scene-level RPE** and rely on ground resampling with attitude telemetry for all registration, keeping only the line-smear requirement. This moves the burden to the ground segment and to the attitude knowledge, which then needs a relative-knowledge requirement (RKE) over the band interval.

The finding is recorded as S4-DR-01 in the register of Appendix F, with the proposal that E2's RPE window be redefined as in option 1 once P1 fixes the band layout. Chapter 11 builds the stability budget on that basis.

---

## 1.3 Architecture classes for small spacecraft

### 1.3.1 Passive and magnetic-only

The simplest attitude control uses no active control at all. Passive magnetic stabilisation aligns a permanent magnet with the geomagnetic field and damps the motion with hysteresis rods; gravity-gradient stabilisation uses a boom to make the spacecraft's inertia ratios favourable and lets the gravity-gradient torque hold the long axis vertical. D1's Chapter 10 works an example of passive magnetic stabilisation for a 3U CubeSat [D1]. Passive schemes align an axis with the field or the vertical only loosely, which suits an omnidirectional radio and falls far short of an imaging requirement.

Active magnetic control adds a magnetometer and magnetorquer rods driven by flight software. B-dot rate damping, which commands a dipole opposite to the rate of change of the measured field, removes a separation tumble with nothing more than a magnetometer. With coarse sun sensors added, the rods alone can point a spacecraft axis at the Sun, although the field geometry limits the torque available about the field direction at any instant. Debois and Viaud compare three magnetic-only strategies for nanosatellite sun acquisition [DEBOIS-2017]. EOSAT-1's own COARSE_SUN mode does this before its wheels are commissioned, and its configured closed-loop pointing on rods alone has a standard deviation of 1.5° per axis, with the sweep in `aocs.yaml` reporting 0 to 7° of sun error while sunlit [EOSAT1-CFG].

### 1.3.2 Wheels plus rods with coarse sensors

Adding reaction wheels gives continuous three-axis torque about every axis, so the control error can be made small. With only coarse sensors (sun sensors and a magnetometer), the knowledge error then dominates: a cosine sun sensor and a magnetometer compared against a field model give attitude to the order of a degree, as Chapters 5 and 7 show. This architecture suits missions that need three-axis control of a solar array or a medium-gain antenna but not arcminute knowledge.

### 1.3.3 Wheels plus star trackers

A star tracker measures the full attitude to arcseconds. The standard nano star tracker on which EOSAT-1's configuration is anchored is specified at 6″ (1σ) across the boresight and 40″ about it [MDA-NST]. With a tracker, a gyro to bridge gaps and a Kalman filter to fuse them, knowledge falls to hundredths of a degree and the wheels set the control error. This is the architecture of nearly every Earth-observation CubeSat with a pointing requirement of a tenth of a degree or better, and it is EOSAT-1's. Its costs are the tracker's mass and power, its exclusion angles (Chapter 5 shows that a 45° sun baffle would blind EOSAT-1's zenith tracker for about a fifth of each orbit), and the need for momentum management.

A tracker's accuracy also decides how it can be bought. Star trackers with a specified azimuth accuracy of 20″ or better are an entry in the dual-use control lists that Canada, the European Union and other states hold in common (7A004 in the shared list; item 1-7.A.4 of the Guide to Canada's Export Control List) [GAC-ECL-GUIDE; EU-2021-821]. The anchor unit's published 6″ across the boresight is inside that figure and its 40″ about the boresight is outside it. Chapter 6 §6.6.3 states what follows from that and what is not known, and L1, *Space Law, Licensing and Export Control*, Chapter 8, owns the subject. The notice in the front matter of this book applies to every such statement in it.

### 1.3.4 Two-stage pointing

Below a few arcseconds, the wheels' residual jitter and the structural response become the limit. Two-stage pointing adds a fine stage inside the payload, such as a piezoelectric stage under the focal plane or a fast steering mirror, driven from the payload's own image or a guide star, while the spacecraft AOCS does the coarse work. ASTERIA, a 6U CubeSat, demonstrated arcsecond-class pointing with reaction wheels and a focal-plane stage, and Pong reports its on-orbit performance and operation [PONG-2018]. The architecture costs a second control loop, a payload that participates in attitude control and a much harder verification campaign.

Figure 1.2 places the accuracy of EOSAT-1's modes, which represent the first and third classes, against the proposed requirement set, together with the star tracker's noise floor.

![Figure 1.2](figures/out/fig_S4_01_2_arch_map.png)

**Figure 1.2** — Accuracy levels of EOSAT-1 by architecture against the proposed requirement set E2. Pointing bars are three times the configured per-axis closed-loop standard deviation of each mode; knowledge bars are the budget and the typical achieved value of the manual; the tracker bar is three times its cross-boresight noise-equivalent angle. Logarithmic scale.

*[Source: EOSAT1-CFG `aocs.yaml` `control.modes`, `sensors.star_tracker`; `manual/02_aocs.md` §7; E2 in `EOSAT1_EXTENSIONS.md`]*

---

### Worked example 1.2 — Architecture trade for EOSAT-1

**Inputs.** The proposed requirement set E2 (APE 0.10°, AKE 0.05°) and the four candidate classes of Section 1.3: A, magnetic only; B, wheels and rods with coarse sensors; C, wheels and rods with star trackers (as configured); D, C plus a payload fine stage. Evidence for the scores: the configured mode accuracies of Figure 1.2, the tracker and wheel masses of the datasheets on which the configuration is anchored (two trackers at 0.35 kg each [MDA-NST]; four wheels at about 185 g each per the `aocs.yaml` anchor comment [EOSAT1-CFG]), the configured mode powers (COARSE_SUN 4 W, NOMINAL 9 W, FINE_POINT 15 W) and ASTERIA's demonstration of class D [PONG-2018].

**Method.** A weighted trade following the method of D2 and of the systems-engineering literature: criteria derived from the requirements, weights fixed and recorded before scoring, scores on a 1 to 5 scale with the evidence written down, a requirement gate applied separately from the score, and a sensitivity sweep over the weights. The weights are APE 25, AKE 20, mass 10, power 10, cost 15, maturity 10 and operability 10 (sum 100). The sweep varies every weight independently by −20 %, 0 and +20 % and renormalises, which gives 3⁷ = 2187 weight sets. The script is `analysis/ch01_requirement_flowdown.py`.

**Table 1.3** — Architecture trade for EOSAT-1 (scores 1 to 5, 5 best; weighted score out of 5).

| Criterion (weight) | A magnetic only | B wheels + coarse | C wheels + trackers | D C + fine stage |
|---|---|---|---|---|
| APE 0.10° (25) | 1 (4.5° at 3σ) | 2 (knowledge-limited, ~1°) | 5 (0.021–0.060°) | 5 |
| AKE 0.05° (20) | 1 | 1 | 5 (0.015° typical) | 5 |
| Mass (10) | 5 | 3 (+0.74 kg wheels) | 2 (+0.70 kg trackers) | 1 |
| Power (10) | 5 (4 W) | 3 | 2 (9–15 W) | 1 |
| Cost (15) | 5 | 4 | 3 | 1 |
| Maturity (10) | 4 | 4 | 4 | 2 |
| Operability (10) | 3 | 3 | 4 | 3 |
| **Weighted score** | **2.90** | **2.60** | **3.90** | **3.10** |
| Meets APE and AKE | no | no | yes | yes |

**Result.** Candidates A and B fail the requirement gate whatever their scores; A misses the APE by a factor of 45. Among the compliant candidates, C scores 3.90 against D's 3.10, a margin of 0.80. In all 2187 weight sets of the sensitivity sweep C remains the highest-scoring compliant option. Without the gate, C still has the highest score, and A would overtake it only if the weights on mass, power and cost were multiplied by 2.15, giving those three criteria 54 % of the total weight; a trade that weighted them so heavily would no longer describe an imaging mission.

**Sanity check.** The result reproduces the configured architecture, which is expected because the configuration was itself the product of such a trade; the value of repeating it is the record of why B and D were rejected. A trade whose winner changed within ±20 % of the weights would need the programme to settle its priorities before any recalculation; this one does not.

*[Source: computed in `analysis/ch01_requirement_flowdown.py`; scoring evidence from EOSAT1-CFG, MDA-NST, PONG-2018]*

**What the trade did not score.** The seven criteria say nothing about whether the units can be obtained. For candidates C and D that question is real: a tracker of the anchor's class sits inside an export-control entry (§1.3.3), and the answer for a given supplier, destination and end use can add months to a schedule or rule a unit out. A complete trade carries a procurement criterion (lead time, the permits a purchase needs, and whether the supplier publishes the interface) and scores it from the supplier's own statements. The requirement leaves room to choose. E2's AKE of 0.05° is 180″, and catalogue trackers exist that are specified more coarsely than 20″: one 42 g unit is published at 30″ across the boresight and 200″ about it, 3σ [AAC-ST200]. Problem 11.9 tests whether a tracker of that class would still meet the knowledge budget of Chapter 11. A second, buildable example built with GenCube is planned.

---

## 1.4 EOSAT-1's AOCS

### 1.4.1 Hardware and its placement

EOSAT-1 is a 6U CubeSat of 12.0 kg dry mass in a 100 × 226 × 366 mm envelope, flying at 513 km in a sun-synchronous orbit of 97.39° inclination with the ascending node near 10:00 local time [EOSAT1-CFG]. Its body frame, fixed by the configuration ruling known as Q4, has +X close to the velocity direction, +Y along the positive orbit normal and +Z towards the zenith, so that the imager on the −Z face looks at nadir in the nominal attitude. Table 1.4 lists the AOCS units and Figure 1.3 shows where the configuration places those that have a defined position.

**Table 1.4** — EOSAT-1 AOCS units as configured.

| Unit | Count | Key figures | Where defined |
|---|---|---|---|
| Star tracker (nano star tracker class) | 2 | NEA 6″ cross-boresight, 40″ about boresight (1σ); 4 Hz in FINE_POINT, 1 Hz otherwise; ST1 boresight +Z, ST2 canted 45° towards +Y | `aocs.yaml` `sensors.star_tracker`, `geometry.yaml` |
| Gyro (tactical MEMS IMU class) | 3 axes | ARW 0.001 ° s⁻¹ᐟ²; bias Gauss–Markov σ 2.8 × 10⁻⁵ ° s⁻¹, τ 1800 s; range 400 ° s⁻¹ | `aocs.yaml` `sensors.gyro` |
| Magnetometer (fluxgate, boom) | 1 | range ±60 µT, noise < 50 nT (1σ), single string | `manual/02_aocs.md` §2.1.1 |
| Coarse sun sensor heads | 6 | one per face, cosine response | `manual/02_aocs.md` §2.1.2 |
| GPS receiver | 1 | zenith antenna; position for field and nadir references | `manual/02_aocs.md` §2.1 |
| Reaction wheels | 4 | 30 mN m s, 2 mN m, 5500 rpm limit, 1200 rpm bias; pyramid, azimuths 45/135/225/315°, elevation 30° | `aocs.yaml` `reaction_wheels` |
| Magnetorquer rods | 3 | 1.6 A m² each | `aocs.yaml` `magnetorquers` |

*[Source: EOSAT1-CFG]*

![Figure 1.3](figures/out/fig_S4_01_3_unit_layout.png)

**Figure 1.3** — EOSAT-1 in its body frame with the wings deployed at drive angle 0°. The star-tracker boresights (ST1 on +Z, ST2 canted 45° towards +Y), the imager boresight on −Z and the thruster on −X are drawn from the positions and directions in `geometry.yaml`. The wheels, rods and magnetometer have no positions in the configuration and are not drawn.

*[Source: EOSAT1-CFG `geometry.yaml`]*

Several features of the layout matter later in the book. Both trackers sit on the zenith face so that neither sees the Earth in the nominal attitude; ST2 is canted towards +Y, which is the side away from the Sun in this orbit because the β angle stays between −20.8° and −31.2° through the year [O1]. The single magnetometer on a short boom has no redundant partner, so its failure removes B-dot detumble and magnetic desaturation; Chapter 12 uses the recovery of the Canadian microsatellite NEOSSat after the loss of its single magnetometer as the case study for that failure [EAGLESON-2018]. The thruster on −X fires along +X body, prograde in the nominal attitude, and its 5 mm configured offset from the centre of mass is the source of the largest torque the AOCS ever has to hold (Chapter 4).

The configuration also contains three inconsistencies that a reader will meet in Chapters 3 to 6 and that this volume records without overriding: the configured inertia tensor matches the stowed spacecraft and contains no wing contribution; the star trackers' sun exclusion is configured at 15° against the anchor datasheet's 45° for the standard baffle; and the manual calls the gyros fibre-optic while the configuration anchors them on a tactical MEMS unit. The volume's `EOSAT1_EXTENSIONS.md` lists them as B1 to B8 for the author's ruling.

Further points come from reading Table 1.4 against the published data of units of the anchored classes; Chapter 6 §6.6 treats them. The masses used in Worked example 1.2, two trackers at 0.35 kg and four wheels at about 185 g, add up to 1.44 kg before the rods, gyros, magnetometer, boom and receiver are counted, while the thermal configuration and S1's mass table carry the whole AOCS suite as a 0.90 kg node (finding S4-DR-30). And a wheel of the anchored class is supplied at 3.5 to 6.0 V [RL-RW-ICD], so the AOCS line of the 24.0–33.6 V bus needs a converter that no table of the configuration lists; S3, *Spacecraft Power Systems*, Chapter 8, runs that check for every unit on the bus.

### 1.4.2 Mode set at a glance

EOSAT-1 has ten AOCS modes, numbered in `aocs/aocs_mode_codes.yaml`, which is the single source of truth for the codes [EOSAT1-CFG]. Table 1.5 summarises them; Chapter 12 treats the guards, dwell times and FDIR transitions in full.

**Table 1.5** — EOSAT-1 AOCS modes (codes from `aocs_mode_codes.yaml`; laws and powers from `aocs.yaml` and `aocs_basic.py`).

| Code | Mode | Sensors | Actuators | Law | Power (W) |
|---|---|---|---|---|---|
| 0 | OFF | none | none | none | 1.0 |
| 1 | SAFE_BOOT | gyro propagation | none | none | 2.5 |
| 2 | DETUMBLE | magnetometer | rods | B-dot | 4.0 |
| 3 | COARSE_SUN | CSS, magnetometer, gyro | rods (wheels once enabled) | magnetic sun pointing | 4.0 |
| 4 | NOMINAL | star tracker, gyro, MEKF | wheels | quaternion PD, LVLH nadir | 9.0 |
| 5 | FINE_POINT | star tracker at 4 Hz, gyro, MEKF | wheels | PD with integral, gated | 15.0 |
| 6 | SLEW | as NOMINAL | wheels | rate-limited slew | 12.0 |
| 7 | DESAT | as NOMINAL plus magnetometer | wheels and rods | cross-product dump | 6.0 |
| 8 | ECLIPSE | gyro (no tracker updates) | wheels | PD, nadir | 7.0 |
| 9 | INERTIAL | as NOMINAL | wheels | PD, commanded quaternion | 9.0 |

*[Source: EOSAT1-CFG `aocs/aocs_mode_codes.yaml`, `subsystems/aocs.yaml` `control.modes`; EOSAT1-SIM `aocs_basic.py`]*

The mode code file describes DETUMBLE as gyro plus magnetorquer rate damping, but the simulator implements it with the magnetometer alone, as `aocs.yaml` explains: a tactical gyro clips at 400 ° s⁻¹ and a violent tumble would lose rate knowledge, so the detumble law must not depend on it. This book describes the code (finding B7 in `EOSAT1_EXTENSIONS.md`).

### 1.4.3 The simulator model and how this book uses it

The EOSAT-1 AOCS flies on the open simulator in `sim/`, and its model is the reference for every closed-loop example in this book [EOSAT1-SIM]. The core is `AOCSBasicModel` in `aocs_basic.py`. It integrates the rigid-body truth with a fourth-order Runge–Kutta step of 0.5 s that includes the gyroscopic coupling of the wheel momentum; it models the pyramid wheels with pseudo-inverse torque allocation, null-space bias control, a torque limit, motor lag and Coulomb and viscous friction; it models the rods as $\boldsymbol{\tau}=\mathbf{m}\times\mathbf{B}$ with a dipole limit; it computes four environmental disturbance torques and the thrust-misalignment torque published by the propulsion model; and it models each sensor with its noise, bias and failure modes. The estimator is a six-state multiplicative extended Kalman filter, `MEKF6` in `aocs_estimator.py`, and the attitude primitives are in `smo_common/attitude.py`.

This book documents the model from its source code and configuration and checks it with independent scripts in the volume's `analysis/` folder. Where the book cites the simulator it names the function and the configuration key, and it leaves the simulator's screens to O1's Appendix C. Where an independent check disagrees with the model, the book says so and records the disagreement as a finding, as Chapter 4 does for the geomagnetic field. The engineering tools planned for the series include an AOCS budget tool owned by this volume (`adcsbud` in the series tool map), which is not built yet, so the worked examples in Chapters 1 to 4 use the volume's own scripts [EOSAT1-CFG].

---

## 1.5 The AOCS life cycle and this book's route through it

The AOCS follows the project's life cycle, and in ECSS terms its work in each phase is recognisable. In Phase 0 and A the subsystem is a set of requirements and a concept architecture, sized with the methods of D1's Chapter 10. In Phase B the architecture is fixed by trade, the disturbance environment and the actuator sizing are computed, the pointing budget is built, and the units are selected; the preliminary design review closes the phase. In Phase C the control laws, the estimator and the mode logic are designed and verified in simulation, the flight software is written, and the critical design review closes the design. In Phase D the units are tested, the software is verified against the requirements, the spacecraft-level polarity and phasing tests prove that every sensor and actuator is wired with the right sign, and the AOCS is accepted. In Phase E the AOCS is commissioned in orbit, calibrated, trended and operated, with anomalies handled through the FDIR design and the operations procedures.

NASA's life cycle has the same shape with different names for the reviews and phases. The NASA Systems Engineering Handbook gives the NASA terms for verification and validation that this book cites alongside the ECSS ones from Chapter 13 [NASA-SEH-2016].

**Table 1.6** — The route through this book by life-cycle phase.

| Phase (ECSS) | AOCS work | Chapters |
|---|---|---|
| 0, A | Requirements, concept architecture | 1; D1 Chapter 10 |
| B | Frames and dynamics models, disturbance environment, sensor and actuator selection and sizing, pointing budget | 2–7, 11 |
| C | Estimator, control laws, mode logic and FDIR, software and simulation | 8–10, 12, 13 |
| D | Unit and spacecraft tests, polarity, acceptance | 14 |
| E | Commissioning, calibration, trending, anomalies | 15; O1 Chapters 14–17 |

The next three chapters build the models the rest depends on. Chapter 2 sets out the frames and attitude representations and fixes the EOSAT-1 quaternion convention once. Chapter 3 derives the kinematics and dynamics, including the mass properties and the gravity-gradient stability of the nominal attitude. Chapter 4 computes the environment and the disturbance torques that the AOCS must reject.

---

## Summary

An AOCS determines attitude from sensor measurements, controls it with actuators, manages the momentum that external torques deliver to the wheels, recovers the spacecraft to a safe attitude, and holds the attitude during orbit manoeuvres. Its performance requirements are best written in the indices of ECSS-E-ST-60-10C (APE, MPE, RPE, PDE, AKE, RKE), each with a window, a confidence level and a statistical interpretation, and they are derived from what the payload must do on the ground: absolute pointing for coverage, knowledge for geolocation, stability for image quality and band registration.

For EOSAT-1 the imager's 13.43″ IFOV and 33.4 m GSD give a geolocation error of 448 m from the 0.05° knowledge budget and a swath-edge shift of 0.35 % of the 273.5 km swath from the proposed 0.10° APE, both comfortably met by the configured NOMINAL and FINE_POINT modes. The proposed half-pixel RPE cannot be held over a whole 8.39 s scene at the configured capture gate of 0.005 ° s⁻¹; finding S4-DR-01 recommends defining its window as the band-to-band interval, which the gate covers up to 91 lines.

A weighted trade with fixed weights and a 2187-case sensitivity sweep selects wheels with star trackers, the configured architecture, over magnetic-only, coarse-sensor and two-stage options. EOSAT-1 carries two nano-class trackers, three gyro axes, one boom magnetometer, six sun-sensor heads, a GPS receiver, four pyramid wheels and three rods, operated in ten modes, and its model in the open simulator is the reference for every closed-loop example in the book.

---

## Problems

**1.1** A 3 m GSD imager flies at 500 km with a 10 km swath. Using the rules of Worked example 1.1 (APE such that the swath-edge shift is 0.35 % of the swath, geolocation 30 m at 3σ, RPE half an IFOV), derive the IFOV, APE, AKE and RPE.
*Answer:* IFOV 6.0 µrad (1.24″); APE 14.4″ (0.0040°); AKE 12.4″; RPE 0.62″.

**1.2** Repeat Worked example 1.1 for EOSAT-1 at 450 km, the altitude the configuration used before the 2026 ruling. Which quantities change, and what line rate gives square pixels?
*Answer:* GSD 29.3 m, swath 239.9 km, geolocation from 0.05° 393 m, APE edge shift 842 m (0.35 % of the swath, unchanged in proportion), square-pixel line rate 244 Hz, the configured value; the IFOV and all angular requirements are unchanged.

**1.3** An optical communication terminal has a Gaussian beam with a 1/e² half-angle divergence of 50 µrad. The link budget allows 1 dB of pointing loss. What pointing error is allowed, and which architecture class of Section 1.3 does it require?
*Answer:* 17.0 µrad (3.50″), which needs two-stage pointing (class D).

**1.4** EOSAT-1's NOMINAL and FINE_POINT modes have per-axis closed-loop standard deviations of 0.020° and 0.007°. Treating the two boresight axes as independent zero-mean Gaussians, find the radius that contains 99.73 % of the boresight errors and compare it with the proposed APE of 0.10°.
*Answer:* 3.439σ: 0.0688° in NOMINAL (69 % of the APE) and 0.0241° in FINE_POINT (24 %).

**1.5** Score a magnetic-only EOSAT-1 against the requirement set E2. Which requirement fails first, and by what factor?
*Answer:* The APE: 4.5° at 3σ against 0.10°, a factor of 45 (the AKE fails too).

**1.6** Estimate EOSAT-1's AOCS energy for one day with 0.352 of the time in eclipse (ECLIPSE mode), four 10 min FINE_POINT imaging windows, one 40 min DESAT and the rest in NOMINAL, using the configured mode powers. Give the orbit-average power and its share of the 28.8 W nominal spacecraft load.
*Answer:* 201.1 Wh per day, 8.38 W orbit average, 29 % of the nominal load.

**1.7** In Worked example 1.1, what is the longest band-to-band interval, in lines, for which the configured capture gate keeps the attitude change inside an RPE of half an IFOV? What would it be if the RPE were a full IFOV?
*Answer:* 91 lines (0.373 s); about 182 lines for a full IFOV, since the interval scales linearly with the RPE.

---

## References

Sources are listed in full in the volume's `SOURCES.md`; the keys used in this chapter are:

- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series volume D1, CC BY 4.0, Chapter 10.
- [DEBOIS-2017] Debois, S. and Viaud, F., "A Comparative Analysis of All-Magnetic Attitude Control Techniques for Nanosatellites Sun Acquisition", Small Satellite Conference, 2017.
- [EAGLESON-2018] Eagleson, S. et al., "Single GPS Antenna Attitude Vector Pair — NEOSSat Recovery", Small Satellite Conference, 2018.
- [ECSS-E-ST-60-10C] ECSS, *Control performance*, ECSS-E-ST-60-10C, 15 November 2008.
- [ECSS-E-ST-60-30C] ECSS, *Satellite attitude and orbit control system (AOCS) requirements*, ECSS-E-ST-60-30C, 30 August 2013.
- [ECSS-TRN-E60-AOCS] ECSS Standardization Training Programme, *E60 Control engineering: Satellite AOCS*, 2019.
- [ECSS-TRN-E60-CP] ECSS Standardization Training Programme, *E60 Control engineering: Control performance (with PEET)*, 2021.
- [EOSAT1-CFG] EOSAT-1 simulator configuration, `sim/configs/eosat1/`.
- [EOSAT1-SIM] EOSAT-1 simulator AOCS source, `aocs_basic.py`, `aocs_estimator.py`, `smo_common/attitude.py`.
- [ESSB-HB-E-003] ESA, *ESA Pointing Error Engineering Handbook*, ESSB-HB-E-003, Issue 1, 2011.
- [MDA-NST] MDA Space, *Nano Star Tracker (NST)* datasheet NST-2027.
- [NASA-SEH-2016] NASA, *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2017.
- [NASA-SOA-2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, 2026, Chapter 5.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series volume O1, CC BY 4.0, and its `NUMBER_LOG.md`.
- [PONG-2018] Pong, C., "On-Orbit Performance & Operation of the Attitude & Pointing Control Subsystems on ASTERIA", Small Satellite Conference, 2018.

# Chapter 14 — Testing AOCS hardware on the ground

An AOCS is the subsystem whose real performance can least be seen on the ground. Its sensors respond to stars, the Sun and the geomagnetic field, all of which a laboratory has to imitate; its actuators push a body that on Earth sits on a table; and the property it exists to deliver, three-axis pointing in free fall, cannot be reproduced at all under gravity. The ground test programme therefore aims at what can be proved and leaves the rest, explicitly, to analysis and to commissioning. This chapter plans that programme for EOSAT-1: unit tests of the wheels, rods, gyros, trackers and sun sensors; magnetic tests in a Helmholtz cage; air-bearing tests; the polarity and phasing chain that catches the commonest fatal AOCS error; and the system-level functional tests that close the verification matrix of Chapter 13 before the spacecraft is shipped.

## Learning objectives

By the end of this chapter you will be able to:

1. Plan unit tests for AOCS sensors and actuators (performance, polarity, calibration) and system-level AOCS tests, and state for each what it proves and what it leaves open.
2. Specify a Helmholtz cage for magnetometer and B-dot tests: size for a stated uniformity volume, field range, and field rate.
3. Specify an air-bearing test article and its balancing, and state from the gravity-torque budget what such a test can and cannot show.
4. Design polarity and phasing tests end to end, in the right order, with explicit pass criteria.
5. Plan the measurement of the spacecraft's residual magnetic dipole and relate the acceptance value to the disturbance budget.

---

## 14.1 What ground tests can prove

### 14.1.1 The verification problem of an AOCS

ECSS-E-ST-10-02C Rev.1 gives four verification methods (test, analysis, review of design, inspection) and requires each requirement to be closed by the method that gives adequate confidence at acceptable cost [ECSS-E-ST-10-02C-R1]. NASA uses the same four under the names test, analysis, demonstration and inspection [NASA-SEH-2016]. For most subsystems the hierarchy is clear: test where possible, analysis where not. For the AOCS the line between the two runs through the middle of almost every requirement. A wheel's torque constant can be measured on a bench to a fraction of a percent; the closed-loop pointing that depends on it cannot be measured on Earth at all, because the disturbance environment the loop must reject (Chapter 4: 0.65 µN m RSS at 513 km) is smaller than the gravity torque on any practical test article by four to six orders of magnitude (§14.4).

The useful question for each test is therefore narrower than "does the AOCS work?" It is: which parameter of the models used in Chapters 8 to 11 does this test measure, and to what accuracy? A test that measures a parameter feeds the analysis that closes the requirement. A test that only shows something moving in the right direction (a polarity test) closes a different and more basic risk: that the analysis was done on a spacecraft wired differently from the real one.

### 14.1.2 Three classes of ground test

The AOCS tests of this chapter fall into three classes, and each class closes a different kind of risk.

- **Parameter tests** measure the numbers the models use: wheel inertia, friction and torque limit; rod dipole per ampere and linearity; gyro noise terms; star tracker noise-equivalent angle against a stimulus; the spacecraft's residual dipole. Each result replaces a datasheet value in Appendix B.
- **Sign and connectivity tests** confirm that each sensor axis and each actuator is wired, mounted and configured as the software believes. They measure almost nothing to high accuracy and are the tests most often skipped, and their omission has ended missions.
- **Functional tests** run the flight software in closed loop with real units, in the cage or on an air bearing or with stimulated sensors, and show that modes, transitions and fault responses behave as designed. They demonstrate logic; they do not demonstrate pointing performance.

### 14.1.3 What only orbit can verify

Some EOSAT-1 requirements cannot be closed on the ground by any of these methods. The pointing requirements of Chapter 11 (APE 0.10°, AKE 0.05°, RPE 6.7″ over 8.4 s, all 3σ, EOSAT1_EXTENSIONS E2 `[EXTENSION]`) depend on the closed loop in the orbital disturbance environment and on in-orbit tracker alignment; the detumble time from separation (Chapter 9) depends on the real tip-off and the real field; the momentum accumulation per orbit (Chapter 4) depends on the real density and residual dipole. These are verified by analysis before launch, using models whose parameters the ground tests have measured, and confirmed in commissioning (Chapter 15). The verification matrix of Chapter 13 marks them "A (ground), T (in orbit)", and the ground test plan should say so rather than imply that an air-bearing run verifies pointing.

EOSAT-1 follows the series model philosophy: a protoflight model plus an engineering model for the avionics, with no separate qualification model [EOSAT1_SERIES_BASELINE]. For the AOCS this means the destructive or risky characterisation (long Allan-variance runs, wheel run-down to stop, rod saturation sweeps) is done on engineering-model or spare units where possible, and the protoflight spacecraft sees acceptance-style functional and polarity testing plus the magnetic dipole measurement, which only the integrated spacecraft can provide.

*[Source: ECSS-E-ST-10-02C-R1; ECSS-E-ST-10-03C-R1; NASA-SEH-2016; EOSAT1_SERIES_BASELINE.]*

---

## 14.2 Unit-level tests

### 14.2.1 Reaction wheels: speed, torque, friction and current

The wheel model of Chapter 6 has five parameters: rotor inertia $I_w$, torque limit $\tau_{max}$, motor time constant, coulomb friction $c_c$ and viscous friction $c_v$. EOSAT-1's configured values are $I_w = 5.2\times10^{-5}$ kg m², $\tau_{max} = 2$ mN m, 0.05 s, $c_c = 2.0\times10^{-6}$ N m and $c_v = 1.0\times10^{-8}$ N m s rad⁻¹ (`aocs.yaml reaction_wheels`). Every one of them can be measured on a bench with the wheel's own speed telemetry, a current probe and a stopwatch.

The **run-down test** measures friction. The wheel is spun to a known speed, the drive is switched off, and the speed is logged as the wheel coasts. With coulomb and viscous friction only, the wheel obeys

$$
I_w \frac{d\omega}{dt} = -\left(c_c + c_v\,\omega\right),
$$

which integrates in closed form. The time to stop from $\omega_0$ is

$$
t_{stop} = \frac{I_w}{c_v}\,\ln\!\left(1 + \frac{c_v\,\omega_0}{c_c}\right).
$$

The two friction terms leave distinct signatures: at high speed the viscous term dominates and the decay is exponential with time constant $I_w/c_v$ (5200 s for EOSAT-1's wheel); near zero speed the coulomb term dominates and the speed falls linearly. Fitting both parts of one run-down curve gives both coefficients.

For the EOSAT-1 wheel the closed form gives 7050 s from the 5500 rpm limit and 2535 s from the 1200 rpm bias speed; a numerical integration of the same equation gives the same values to the second (`analysis/ch14_unit_and_bench.py`). The test is also the most sensitive bench detector of bearing degradation. The simulator models a degraded bearing by multiplying the coulomb term by $1 + 10d$, where $d$ is the degradation fraction (`aocs_basic._apply_wheel_torque`); at $d = 0.1$ the coulomb friction doubles and the run-down from 1200 rpm shortens from 2535 s to 1421 s, a 44 % change that no speed or temperature limit would catch. Chapter 15 uses the same signature in orbit.

The **torque test** measures $\tau_{max}$ and the motor time constant. Commanding the maximum torque from rest and logging speed gives the slope $\tau_{max}/I_w$; at 2 mN m the wheel reaches 2000 rpm in 5.45 s. Commissioning card COM-004 later asks only that a +2000 rpm bias be reached within 60 s, which needs 0.182 mN m, under a tenth of the rating; the bench test is where the full torque is shown, and the in-orbit check is a functional confirmation with a wide margin.

The **current test** maps drive current against speed and torque at the operating temperatures. The simulator publishes wheel current from a linear law in speed, torque and degradation (`aocs_basic._tick_wheels`); a real unit's map is measured here and becomes the reference for the trending of Chapter 15. Friction loss at 4000 rpm is only 6.19 µN m, or 2.59 mW, so wheel power on EOSAT-1 is dominated by the drive electronics.

*[Source: FRESE-2019 for small-wheel friction behaviour in orbit; GURRISI-2010 for bearing lessons; values from `aocs.yaml`.]*

### 14.2.2 Magnetorquer rods: dipole and linearity

A rod is tested by driving known currents and measuring the field it produces with a calibrated magnetometer on its axis. At distance $r$ along the axis of a dipole $m$ the field is

$$
B_{axial} = \frac{\mu_0}{4\pi}\,\frac{2m}{r^3},
$$

so the 1.6 A m² rod produces 2.56 µT at 0.5 m and 0.320 µT at 1 m. Both are far above a fluxgate's noise, and the measurement is easy as long as the background field is stable; it is usually done inside the Helmholtz cage of §14.3 with the Earth's field nulled. The test sweeps the current through the operating range in both directions to measure the dipole per ampere, the linearity, the saturation knee of a ferromagnetic core, and the residual moment left when the current returns to zero. That residual adds to the spacecraft's dipole (§14.3.2), so it is recorded for each rod.

### 14.2.3 Gyros: Allan variance and temperature

Chapter 5 extracted angle random walk, bias instability and rate random walk from an Allan deviation plot. The ground test produces that plot from a static record, with the unit on a vibration-isolated, temperature-controlled base. The test length is set by the longest averaging time at which the deviation must be known. For a record of length $T$ and averaging time $\tau$ there are $K = T/\tau$ independent clusters, and the relative 1σ uncertainty of the Allan deviation is approximately

$$
\varepsilon \approx \frac{1}{\sqrt{2\,(K - 1)}}.
$$

EOSAT-1's configured bias is a first-order Gauss–Markov process with correlation time 1800 s (`aocs.yaml sensors.gyro`). The Allan deviation of such a process has its minimum near $1.89\,\tau_c$, here 3402 s. Resolving that minimum to ±25 % needs $K = 9$ clusters, a record of 8.5 h; to ±10 % it needs $K = 51$, a record of 48.2 h. A two-day static run on an engineering-model unit is therefore the realistic test, and its result replaces either the configured 0.1 ° h⁻¹ or the datasheet 0.8 ° h⁻¹ (EOSAT1_EXTENSIONS E5 `[EXTENSION]`) with a measured value.

Temperature is the second dependence. The configured coefficient is $2\times10^{-6}$ ° s⁻¹ K⁻¹, so a 30 K excursion shifts the bias by $6.0\times10^{-5}$ ° s⁻¹ (0.216 ° h⁻¹), twice the steady-state Gauss–Markov σ. Fowee et al. measured thermally induced gyro and magnetometer bias in a COTS IMU in high vacuum and found it large enough to matter [FOWEE-2018]; the lesson for EOSAT-1 is to run the bias test at three or more plate temperatures across the predicted range, in vacuum if the unit dissipates enough to self-heat, and to fit the coefficient that the in-orbit calibration of Chapter 15 then corrects.

*[Source: ECSS-E-ST-60-21C for the terms; FOWEE-2018; EPSON-G370.]*

### 14.2.4 Star trackers and sun sensors: stimulators

A star tracker is tested with an optical stimulator, a collimated display that presents a synthetic star field at the tracker's aperture, or by night-sky tests. The stimulator closes three items: the tracker identifies stars and outputs a quaternion (lost-in-space and tracking); the quaternion changes in the right direction when the simulated field rotates (polarity, §14.5); and, with a calibrated stimulator, the noise-equivalent angle and its split between cross-boresight and roll can be checked against the datasheet's 6″ and 40″ (1σ) [MDA-NST], the values `aocs.yaml` uses. The sun exclusion angle (45° with the standard baffle in the datasheet, 15° in the configuration; EOSAT1_EXTENSIONS E4) needs a bright-source test with a solar simulator or the real Sun, and the alignment of each tracker to the spacecraft's reference cube is measured optically during integration and enters the misalignment line (15″) of the Chapter 11 budget.

Sun sensors are tested with a collimated lamp: each head is illuminated along its normal and at known angles, and its current is recorded against the cosine law of Chapter 5. The test confirms that each of the six heads responds, that it responds on the face where the software expects it (CSS-1 on +X through CSS-6 on −Z, manual §2.1.2), and that the response follows the cosine closely enough for the sun-vector algorithm.

The GNSS receiver has one unit test that no outdoor test replaces. A receiver on the roof gives a fix whether or not its speed and altitude limits are still in place (Chapter 5 §5.6.3), so the flight unit is run on a GNSS signal simulator that plays a constellation as seen from the EOSAT-1 orbit, and the test passes when the receiver reports position and velocity at 7.6 km s⁻¹ and records its time to first fix there.

*[Source: ECSS-E-ST-60-20C-R2; ECSS-TRN-E60-ST; MDA-NST; NASA-SP-8047.]*

---

## 14.3 Magnetic tests

### 14.3.1 Helmholtz cage design

A Helmholtz cage is three orthogonal pairs of coils, each pair driven by a controlled current, that together null the local geomagnetic field and impose any field vector the test needs. It supports magnetometer calibration and polarity tests, rod tests, closed-loop B-dot tests on an air bearing, and the residual-dipole measurement. Open and low-cost designs for CubeSats have been published, among them an open-source cage with an integrated air-bearing table [VERBRYKE-2019] and an affordable magnetic simulator built at a university [BOSNAK-2017]. The design questions are the same for any of them: how large must the coils be for the field to be uniform over the test article, how much current do they need, and how fast must the field change.

For a single circular loop of radius $R$ and $N$ turns carrying current $I$, the field on the axis at distance $z$ from the plane of the loop is

$$
B(z) = \frac{\mu_0 N I R^2}{2\left(R^2 + z^2\right)^{3/2}}.
$$

Two coaxial loops a distance $d$ apart give a field whose second derivative at the midpoint vanishes when $d = R$; this is the Helmholtz condition, and the centre field is then

$$
B_0 = \left(\frac{4}{5}\right)^{3/2} \frac{\mu_0 N I}{R}.
$$

Appendix D derives both. Square coils are easier to build and mount on a frame. For a square loop of side $a$ the on-axis field is

$$
B(z) = \frac{\mu_0 N I\, a^2}{2\pi\left(z^2 + a^2/4\right)\sqrt{z^2 + a^2/2}},
$$

and the spacing that flattens the field at the centre is $d = 0.5445\,a$.

Off the axis there is no compact closed form, and the uniformity over a box-shaped test article has to be computed. The script `analysis/ch14_helmholtz.py` does it by the Biot–Savart law, summing the closed-form field of each straight filament segment. Its field routine reproduces the square-loop on-axis formula to seven significant figures, the circular-loop formula to five with 360 segments, and the circular Helmholtz centre field to five.

### Worked example 14.1 — Helmholtz cage for EOSAT-1

**Inputs.** EOSAT-1 bus envelope 0.100 × 0.226 × 0.366 m (`geometry.yaml bus.size_m`); uniformity requirement ±1 % of the centre field over the whole envelope, in whichever orientation the spacecraft is mounted (plan requirement); magnetometer range ±60 µT (manual §2.1.1); local geomagnetic field to be nulled, taken as up to 60 µT on any axis [ASSUMPTION: an upper bound for a mid-latitude laboratory; the measured local field replaces it]; 50 turns per coil [ASSUMPTION]; B-dot test rate 2 ° s⁻¹; representative field magnitude 50 µT [ASSUMPTION].

**Method.** For square pairs (side $a$, spacing $0.5445\,a$) and for circular pairs (radius $R$, spacing $R$), compute the maximum of $|\mathbf{B} - \mathbf{B}_0|/|\mathbf{B}_0|$ over a 7 × 7 × 7 grid filling the envelope, for each of the three orientations of the envelope relative to the coil axis, and solve for the coil size at which the worst orientation reaches 1 %.

**Result.** A square pair needs a side of 1.104 m; a circular pair needs a radius of 0.586 m (a diameter of 1.17 m). Rounding the square side up to 1.15 m for build tolerance gives a spacing of 0.626 m and a worst-case non-uniformity of 0.84 % (Figure 14.1). The centre field of that pair is 1.416 µT per ampere-turn. To null a 60 µT local field and still impose the full 60 µT range on the same axis the pair needs 120 µT, or 84.7 ampere-turns, which is 1.69 A with 50 turns. Emulating a 2 ° s⁻¹ tumble at 50 µT needs the field vector to rotate at 1.75 µT s⁻¹; emulating the orbital field-direction rate $2n|\mathbf{B}|$ needs only 0.110 µT s⁻¹, so the current drivers' slew rate is set by the tumble case.

**Check.** The field routine matches the three closed forms above. As a limiting case, the non-uniformity of a Helmholtz pair grows as the fourth power of distance from the centre, so a tenfold smaller deviation should lie at $10^{-1/4} = 0.56$ of the radius; on the coil axis the 0.1 % contour sits at 0.109 m and the 1 % contour at 0.197 m, a ratio of 0.55, consistent with that scaling. The three pairs of a real cage are nested and so cannot all be 1.15 m; the inner pair sets the minimum, and the outer pairs are made larger in proportion.

![Figure 14.1](figures/out/fig_S4_14_1_helmholtz.png)

**Figure 14.1** — Field non-uniformity of a 1.15 m square Helmholtz pair in the plane containing the coil axis, with the EOSAT-1 envelope in its two worst orientations. The shaded region is within 1 % of the centre field. Computed by Biot–Savart in `analysis/ch14_helmholtz.py`.

*[Source: geometry and range from EOSAT1-CFG; method derived in Appendix D; VERBRYKE-2019 and BOSNAK-2017 for the existence of open CubeSat cage designs.]*

### 14.3.2 Residual dipole measurement

The residual dipole is the largest disturbance on EOSAT-1. The configured value, $\mathbf{m} = (0.008, -0.005, 0.006)$ A m² with magnitude 0.0112 A m² (`aocs.yaml disturbances`), gives 0.55 µN m in the polar field, more than any other term in the Chapter 4 budget. It is also the only disturbance parameter that can be measured on the integrated spacecraft before launch, and NASA SP-8018 treats its control and measurement as a central part of magnetic design [NASA-SP-8018].

The field of a dipole at position $\mathbf{r}$ is

$$
\mathbf{B}(\mathbf{r}) = \frac{\mu_0}{4\pi r^3}\left[3\left(\mathbf{m}\cdot\hat{\mathbf{r}}\right)\hat{\mathbf{r}} - \mathbf{m}\right],
$$

so a dipole can be found by measuring the field at several points around the spacecraft and fitting the three components of $\mathbf{m}$ (plus, if the probes are close, higher multipoles). The difficulty is size: the fields are tiny.

The measurement has a step before it. A spacecraft arrives at the facility with whatever magnetisation its steel parts, connector shells and rod cores picked up from tools, fixtures and the vibration table, and that remanent part can be removed. Demagnetisation (deperm) exposes the spacecraft to a slowly alternating field whose amplitude is ramped down to zero. The draft of the ECSS EMC standard read for this edition gives 4000 to 5000 µT at 2.5 to 5 Hz for the deperm field and a six-position measurement at two distances [ECSS-E-ST-20-07C-DIR `to be confirmed against the issued Rev.2, clause 5.4.5`]. On two flown nanosatellites the step took the dipole from 142 and 80 mA m² to 4 and 17 mA m² [INTA-ANSER]. The sequence is therefore: measure as delivered, deperm, measure again, and record both, since the first number shows what handling does and the second is the one the budget may use. Any later exposure to a strong field, a magnetic tool or a rod test at full current, calls for the measurement to be repeated.

### Worked example 14.2 — Residual dipole acceptance

**Inputs.** Configured residual dipole 0.0112 A m² (`aocs.yaml`); magnetometer noise 50 nT 1σ (manual §2.1.1); polar field 49.5 µT at 513 km (NUMBERS H3).

**Method.** Evaluate the dipole field on and across the axis at 1 m and 2 m; find the distance at which the field equals the flight magnetometer's noise.

**Result.** At 1 m the field is 2.236 nT on the axis and 1.118 nT across it; at 2 m it is 0.280 nT and 0.140 nT. The on-axis field equals the flight magnetometer's 50 nT noise at 0.355 m from the dipole's centre.

**Check.** Dimensions: (T m A⁻¹)(A m²)(m⁻³) = T. The torque the same dipole produces in the polar field, $|\mathbf{m}|B = 5.53\times10^{-7}$ N m, reproduces NUMBERS H3.

The numbers set two test requirements. First, a dipole measurement at 1 to 2 m needs probes with sub-nanotesla resolution and a background stable to the same level for the duration of a rotation sequence; a Helmholtz cage nulling the Earth's field to the tens of nanotesla does not achieve this unaided, and the measurement is done in a magnetically quiet facility, or with the spacecraft rotated on a non-magnetic turntable so that the background can be subtracted. Second, the flight magnetometer sees the spacecraft's own dipole above its noise at distances under about 0.36 m from the dipole's centre. Because the dipole is the vector sum of many sources spread through the bus, that distance is indicative only; it shows why the magnetometer sits on a boom (manual §2.1.1), and the boom length should be checked against the measured dipole map.

The acceptance criterion follows from the disturbance budget. If the measured dipole exceeds the configured 0.0112 A m², the momentum accumulation of Chapter 4 and the desaturation interval of Chapter 9 must be recomputed before the value is accepted; Problem 4.3 of Chapter 4 shows how far the dipole must fall to meet a tighter torque allocation. The test report therefore states the measured vector, its uncertainty, and the recomputed worst-case torque, and the dipole line of Appendix B is updated.

The acceptance case needs further conditions. The configured 0.0112 A m² is of the order reached after demagnetisation (Chapter 4 §4.5), so the criterion applies to the measurement after deperm, and the as-delivered value is recorded beside it. And the measurement is repeated with each magnetorquer rod driven to full dipole and switched off again, because a ferromagnetic core keeps a residual moment that the simulator does not model (Chapter 6 §6.3.2); the difference between the dipole before and after a rod pulse is the rods' residual, and it belongs in the same budget line.

---

## 14.4 Air-bearing tests

### 14.4.1 Test articles and balancing

An air bearing floats a test article on a thin film of air over a hemispherical or spherical cup, giving low-friction rotation about three axes over a limited tilt range. The article on the bearing is one of three kinds: a flat-sat or dedicated platform that carries the AOCS units and an OBC; a mass-and-inertia simulator that matches the flight inertia tensor (one 3U design that matches its flight tensor is described by Ang et al. [ANG-2017]); and, rarely for a CubeSat, the flight spacecraft itself. The value of the test is that the flight software closes the loop through real sensors, real actuators and real dynamics, inside the Helmholtz cage if magnetic modes are being tested.

The limitation is gravity. If the article's centre of mass is offset from the bearing's centre of rotation by $d$, the gravity torque at tilt $\theta$ is

$$
\tau_g = m g\, d \sin\theta ,
$$

and for a horizontal offset the torque is $m g d$. The article is balanced by moving trim masses until the offset is as small as the balancing method can make it. A centre of mass below the centre of rotation turns the article into a pendulum with period

$$
T_p = 2\pi\sqrt{\frac{I}{m g d}} ,
$$

which gives a practical way to measure $d$: a long period means a small offset.

### 14.4.2 Gravity torque and its limits

### Worked example 14.3 — How well must an EOSAT-1 article be balanced?

**Inputs.** Test article of the flight mass, 12.0 kg; $g_0 = 9.80665$ m s⁻²; wheel torque limit 2 mN m and smallest pyramid envelope 59.9 mN m s (NUMBERS H4); orbital RSS disturbance 0.648 µN m (NUMBERS H3); inertia about Y 0.150 kg m² (`aocs.yaml`).

**Method.** Solve $m g d = \tau$ for $d$ at each torque level; for representative offsets compute the time for the gravity torque to fill the wheel envelope and the pendulum period.

**Result.** A centre-of-mass offset of 17 µm already produces a gravity torque equal to the wheel's full 2 mN m rating. Matching the orbital RSS disturbance needs an offset of 0.0055 µm, about 5.5 nm. At a 1 µm offset the gravity torque is 0.1177 mN m, which fills the 59.9 mN m s envelope in 509 s, and the pendulum period about Y is 224.3 s; at 10 µm the torque is 1.1768 mN m, the envelope fills in 51 s, and the period is 70.9 s; at 100 µm the envelope fills in 5 s (Figure 14.2).

**Check.** A numerical integration of the pendulum equation with the 10 µm offset gives a period of 70.9 s, equal to the small-angle formula. Dimensions: kg × m s⁻² × m = N m.

![Figure 14.2](figures/out/fig_S4_14_2_airbearing.png)

**Figure 14.2** — Gravity torque on a 12.0 kg air-bearing article against centre-of-mass offset, with the EOSAT-1 wheel torque limit and the orbital RSS disturbance. Computed in `analysis/ch14_unit_and_bench.py`.

*[Source: EOSAT1-CFG; NUMBERS H3, H4.]*

The result is the clearest statement of what an air bearing cannot do. Balancing a 12 kg article to nanometres is not possible, and even micrometre balance leaves a gravity torque two hundred times the orbital disturbance. An air-bearing run therefore cannot verify pointing accuracy, momentum accumulation or desaturation intervals in the orbital environment. What it can verify is everything that does not depend on the disturbance level: that the modes engage and hand over; that the sign of every loop is right (an offset that should shrink does shrink); that the control loop is stable with real sensor latency, quantisation and actuator lag; that a wheel failure is detected and the three-wheel reconfiguration of Chapter 12 works; and, in the cage, that B-dot damps a rotation with real rods and a real magnetometer. Each of these is a statement about logic and sign, and each is closed by demonstration.

The bearing limits what can be tested on EOSAT-1. First, the tilt range of a hemispherical bearing (typically a few tens of degrees) excludes large slews, so the 30° slew test of Chapter 10 is run about the vertical axis only. Second, a B-dot test from 14 ° s⁻¹ is impossible on a bearing; the cage test uses a 2 ° s⁻¹ rotation (or the field rotating at 1.75 µT s⁻¹ around a stationary article, §14.3.1), and the separation case stays an analysis closed by commissioning.

*[Source: ANG-2017 and VERBRYKE-2019 for air-bearing test articles; Schwartz, Peck and Hall's historical review of air-bearing simulators (J. Guidance, Control, and Dynamics 26(4), 2003, doi:10.2514/2.5085) is closed further reading.]*

---

## 14.5 Polarity and phasing, end to end

### 14.5.1 Why sign errors survive to orbit

A sign error in an AOCS is easy to make and hard to see. A magnetometer mounted with one axis reversed, a gyro whose output convention differs from the software's, a rod whose coil was wound the other way, a wheel whose speed telemetry sign disagrees with its torque command: each passes every unit test, because each unit does exactly what its own datasheet says. The error lives in the interface between the unit and the software's frame, and only a test that runs from the physical stimulus to the software's interpretation will find it. A sign error in a rate-damping loop turns damping into spin-up; in the simulator's B-dot law, $\mathbf{m} = -k\dot{\mathbf{B}}$, a reversed magnetometer axis makes the commanded torque increase the rate component it was meant to damp.

ECSS-E-ST-10-03C Rev.1 lists functional and polarity testing among system-level tests, and GSFC-STD-7000B treats polarity checks of attitude sensors and actuators as part of the functional test programme [ECSS-E-ST-10-03C-R1; GSFC-STD-7000B]. The method is the same everywhere: apply a known physical stimulus of known sign, and check the sign of the quantity the flight software computes from it. The stimulus must be physical: Chapter 4 found that the simulator's tilted-dipole field has the opposite sign to the Earth's (finding S4-DR-03), so a polarity procedure checked only against the simulator would pass with exactly the error this test exists to catch.

### 14.5.2 The EOSAT-1 polarity chain

The order of the chain matters. Sensors are verified first, because once their signs are known they become the instruments that judge the actuators. Actuators follow, then one closed-loop check. Figure 14.3 shows the sequence; Table 14.1 lists the expected signs.

![Figure 14.3](figures/out/fig_S4_14_3_polarity.png)

**Figure 14.3** — End-to-end polarity test flow for the EOSAT-1 AOCS: sensors first, then actuators, then the closed loop. Expected signs from `analysis/ch14_unit_and_bench.py`.

### Worked example 14.4 — Expected signs for the EOSAT-1 polarity test

**Inputs.** Body frame of ruling Q4 (+X near velocity, +Y orbit normal, +Z zenith, −Z the imager boresight; `aocs.yaml`); wheel axes from the simulator's distribution matrix (pyramid azimuths 45°, 135°, 225°, 315°, elevation 30°; `aocs_basic._pyramid_axes`); rod torque $\boldsymbol{\tau} = \mathbf{m}\times\mathbf{B}$; cage field 30 µT.

**Method.** For each stimulus, compute the sign the software must report.

**Result.** Table 14.1.

**Table 14.1** — Expected signs for the EOSAT-1 AOCS polarity test.

| Step | Stimulus | Quantity checked | Expected result |
|---|---|---|---|
| 1 | Cage field along +X, then +Y, then +Z | `aocs.mag_x/y/z` (0x020B–0x020D) | the matching component positive, others near zero |
| 2 | Rate table about +X, +Y, +Z | `aocs.rate_roll/pitch/yaw` (0x0204–0x0206) | the matching rate positive |
| 3 | Lamp along each face normal | CSS-1 (+X) … CSS-6 (−Z), 0x027A–0x027F | only the head on that face responds strongly |
| 4 | Stimulator field rotated positively about tracker boresight | ST quaternion | rotation about +Z of the tracker frame, mapped to the body by the alignment matrix |
| 5 | Cage field +Z, +X rod dipole commanded | torque, judged by the gyros on an air bearing | about −Y (4.8 × 10⁻⁵ N m at 1.6 A m²) |
| 5 | Cage field +Z, +Y rod | torque | about +X (4.8 × 10⁻⁵ N m) |
| 5 | Cage field +X, +Z rod | torque | about +Y (4.8 × 10⁻⁵ N m) |
| 6 | RW1 accelerated positively | body rate, judged by the gyros | reaction along (−0.6124, −0.6124, −0.5000) |
| 6 | RW2, RW3, RW4 in turn | body rate | reactions along −(−0.6124, 0.6124, 0.5), −(−0.6124, −0.6124, 0.5), −(0.6124, −0.6124, 0.5) |
| 7 | Small attitude offset in NOMINAL on the bearing | `aocs.att_error` (0x0217) | decreases monotonically |

*[Source: frame and units from EOSAT1-CFG; wheel axes from EOSAT1-SIM; cross products computed in `analysis/ch14_unit_and_bench.py`.]*

**Check.** The rod line reproduces the simulator's own unit test (`test_mtq_dipole_torque_magnitude`: 1.6 A m² perpendicular to 30 µT gives 4.8 × 10⁻⁵ N m), and the `analysis/ch13_model_verification.py` run returns the vector (0, −4.8 × 10⁻⁵, 0) N m for the step-5 case. The four wheel axes each have a Z component of sin 30° = 0.5 and an XY component of cos 30° = 0.866 split equally between X and Y, as the pyramid geometry requires.

Phasing extends polarity to the wheel set as a whole. After each wheel has been checked alone, a body torque about +X, +Y and +Z is commanded through the allocation law, and the gyros must show a body acceleration about the commanded axis with no large cross-axis component. This checks the distribution matrix and its pseudo-inverse in the software as well as the wiring, and it is the test that catches a wheel installed in the wrong position of the pyramid (which a single-wheel test would pass if the speed sign were right).

A polarity test is pass or fail, and the pass criterion is a sign and a dominant axis, stated before the test. Writing "rate increases about −Y" in the procedure turns an observation into a verification. The same chain is partly repeated in orbit: manual §8 step 8 calls for a magnetorquer sign check in a known field region, and Chapter 15 discusses how EOSAT-1's commissioning cards cover it.

---

## 14.6 System-level functional and performance tests

### 14.6.1 What the integrated spacecraft must demonstrate

Once the AOCS units are integrated in the spacecraft, the functional test runs the flight software with all units powered, using stimuli where the real environment is absent: the cage for the field, a lamp or solar simulator for the sun sensors, a stimulator for one tracker at a time, the gyros sensing the laboratory's own rotation. The test demonstrates, for each mode of Chapter 12, that the mode can be entered, that its sensors and actuators are the ones the design says, and that its exits occur on their guards. The EOSAT-1 mode set is small enough to do this exhaustively; the mode-transition truth table that commissioning card COM-005 later flies in orbit is the right template for the ground test, so that the same table is demonstrated twice.

The FDIR rules of Chapter 12 are tested by stimulation or injection: wheel overtemperature by heating or by software injection, loss of tracker by masking the stimulator, magnetometer loss by switching the unit off. Each rule must fire with the right persistence and the right response, and must not fire in the nominal sequence. The phase gating of the attitude-error rule (`fdir.yaml`: att_error > 5° for 420 s, armed only from mission phase 6) means the ground test must run once with the phase set as in commissioning and once as in routine operations.

### 14.6.2 Performance tests that are possible

Some performance parameters can be measured on the integrated spacecraft. Wheel-induced microvibration can be measured with accelerometers on the payload mount, which provides the jitter input that Chapter 11 needs and that the configuration does not supply (EOSAT1_EXTENSIONS E6). The time from a star-tracker fix to a wheel command, the latency of the whole chain, can be measured with a stimulator step and a wheel-speed log; it feeds the phase margin calculation of Chapter 10. The power drawn in each mode can be measured against the configured mode powers (4 W in DETUMBLE and COARSE_SUN, 9 W in NOMINAL, 15 W in FINE_POINT; `aocs.yaml control.modes`), which S3, *Spacecraft Power Systems*, uses in its budget.

### 14.6.3 Recording the evidence

Each test produces a report that names the configuration tested (software version, unit serial numbers, parameter tables), the procedure followed, the pass criteria, the measured values and the anomalies with their disposition. The values measured here replace configured or datasheet values in Appendix B, and each replacement is recorded so that the analyses of Chapters 4 to 11 can be rerun with the as-built numbers before the flight readiness review. The verification matrix of Chapter 13 then shows, requirement by requirement, which ground evidence closed it and which in-orbit evidence will confirm it.

*[Source: ECSS-E-ST-10-03C-R1; GSFC-STD-7000B; ECSS-E-ST-60-30C for AOCS verification requirements; EOSAT1-CFG.]*

---

## Summary

Ground tests of an AOCS measure model parameters, confirm signs and connectivity, and demonstrate logic; they cannot reproduce the orbital disturbance environment and so cannot verify closed-loop pointing. EOSAT-1's wheel run-down from 1200 rpm takes 2535 s when healthy and 1421 s with a bearing at the simulator's 0.1 degradation, which makes the run-down the most sensitive bench detector of bearing wear. A gyro Allan test needs about 8.5 h for ±25 % and 48 h for ±10 % at the 3402 s minimum of the configured Gauss–Markov bias. A 1.15 m square Helmholtz pair holds the field within 0.84 % over the 6U envelope and needs 84.7 ampere-turns for 120 µT. The configured residual dipole produces only 2.2 nT at 1 m, so its measurement needs a quiet facility. On an air bearing a 17 µm centre-of-mass offset already equals the full wheel torque, and matching the orbital disturbance would need 5.5 nm, which is why bearing tests are demonstrations of modes, signs and stability. The polarity chain runs sensors first and actuators second, with every expected sign written into the procedure before the test.

---

## Problems

**14.1 Square or circular coils.** Using the method of Worked example 14.1, find the circular-pair radius and the square-pair side that give ±1 % over the EOSAT-1 envelope. Which uses less wire for the same field per ampere-turn?

**14.2 Balancing tolerance.** What centre-of-mass offset gives a 1 µN m gravity torque on a 12.0 kg article? Express it in nanometres.

**14.3 Wheel phasing test.** Write the expected body-reaction direction for a positive acceleration of each of the four EOSAT-1 wheels, and state the pass criterion for the three-axis phasing test.

**14.4 Thermal bias test.** With the configured temperature coefficient, what bias shift does a 30 K excursion produce, in ° s⁻¹ and ° h⁻¹? How does it compare with the configured steady-state bias σ, and how many test temperatures would you use [FOWEE-2018]?

**14.5 What only orbit can verify.** List four EOSAT-1 AOCS requirements that cannot be closed by ground test, and for each name the ground analysis that supports it and the commissioning card or telemetry that confirms it.

**14.6 Bearing degradation on the bench.** A wheel at 1200 rpm is run down after a life test and stops in 1421 s. Using the simulator's friction law, what degradation fraction does this indicate?

**14.7 Allan test length.** How long must a static gyro record be to know the Allan deviation at 3402 s to ±10 % (1σ)?

**14.8 Cage drive current.** For the 1.15 m square pair, how many ampere-turns give 120 µT at the centre? What current is needed with 50 turns?

**14.9 Dipole measurement resolution.** The residual dipole is to be measured with probes at 2 m from the spacecraft centre. What on-axis field must the probes resolve, and what does that imply for the facility?

### Answers

**14.1** Circular radius 0.586 m (diameter 1.17 m); square side 1.104 m. For the same uniformity the circular pair's perimeter per coil (3.68 m) is less than the square's (4.41 m), but the square coil is simpler to build and mount.

**14.2** 8.50 nm (0.0085 µm).

**14.3** Reactions along −a₁ = (−0.6124, −0.6124, −0.5), −a₂ = (0.6124, −0.6124, −0.5), −a₃ = (0.6124, 0.6124, −0.5), −a₄ = (−0.6124, 0.6124, −0.5); for the phasing test, the body acceleration lies along the commanded axis with cross-axis components small against it (for example under 10 %).

**14.4** 6.0 × 10⁻⁵ ° s⁻¹ = 0.216 ° h⁻¹, 2.1 times the 2.8 × 10⁻⁵ ° s⁻¹ steady-state σ; at least three temperatures spanning the predicted range, in vacuum if the unit self-heats.

**14.5** For example: APE 0.10° (analysis with the Chapter 11 budget; confirmed by `aocs.att_error` and knowledge telemetry in FINE_POINT after COM-005); AKE 0.05° (MEKF analysis, Chapter 8; confirmed by 0x02A7 after COM-003); detumble time (analysis, Chapter 9; confirmed by LEOP-005); momentum accumulation per orbit (analysis, Chapter 4; confirmed by trending of wheel momentum and desaturation intervals in routine operations).

**14.6** $t = (I_w/c_v)\ln(1 + c_v\omega_0/c_c')$ with $t$ = 1421 s gives $c_c' = 4.0\times10^{-6}$ N m, twice nominal, so $1 + 10d = 2$ and $d = 0.1$.

**14.7** $K = 51$ clusters, 48.2 h.

**14.8** 84.7 ampere-turns; 1.69 A.

**14.9** 0.280 nT on the axis (0.140 nT across); sub-nanotesla resolution and background stability, which needs a magnetically quiet facility or a rotation sequence that subtracts the background.

---

## References

[ANG-2017] Ang, J. et al., Design and development of a 3U CubeSat ADCS testing assembly with matching inertia tensor, SmallSat 2017. · [BOSNAK-2017] Bosnak, M., Building an affordable Helmholtz magnetic simulator for CubeSat satellites, SmallSat 2017. · [ECSS-E-ST-10-02C-R1] ECSS, Verification. · [ECSS-E-ST-10-03C-R1] ECSS, Testing. · [ECSS-E-ST-60-20C-R2] ECSS, Star sensor terminology and performance specification, 2019. · [ECSS-E-ST-60-21C] ECSS, Gyro terminology and performance specification. · [ECSS-E-ST-60-30C] ECSS, Satellite AOCS requirements, 2013. · [ECSS-TRN-E60-ST] ECSS training, Star tracker, 2019. · [EPSON-G370] Seiko Epson, M-G370PDG0 brief sheet, 2022. · [FOWEE-2018] Fowee, K. et al., Characterizing COTS IMU performance in high vacuum, SmallSat 2018. · [FRESE-2019] Frese, W. et al., Design and on-orbit experience of reaction wheels for small satellites, SmallSat 2019. · [GSFC-STD-7000B] NASA GSFC, General Environmental Verification Standard, Rev. B, 2021. · [GURRISI-2010] Gurrisi, C. et al., Space Station control moment gyroscope lessons learned, 2010. · [MDA-NST] MDA Space, Nano Star Tracker datasheet. · [NASA-SEH-2016] NASA Systems Engineering Handbook, SP-2016-6105 Rev 2. · [NASA-SP-8018] NASA, Spacecraft magnetic torques, 1969. · [NASA-SP-8047] NASA, Spacecraft sun sensors, 1970. · [VERBRYKE-2019] Verbryke, M. et al., An open-source Helmholtz cage design with air-bearing table for 1U and 3U CubeSat testing, SmallSat 2019. · [EOSAT1-CFG], [EOSAT1-SIM], [EOSAT1_SERIES_BASELINE] as listed in SOURCES.md and `books/kit/`.

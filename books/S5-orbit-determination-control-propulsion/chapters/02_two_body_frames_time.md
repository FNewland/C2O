# Chapter 2 — Two-body motion, reference frames and time

Every orbit product rests on three choices that are easy to get wrong and hard to see once they are wrong: which set of numbers describes the orbit, in which frame those numbers are expressed, and against which clock they are tagged. A position that is correct in one frame and read in another can be wrong by hundreds of metres; an element set that is correct for one propagator can be wrong by kilometres in another; a time tag that is correct in GPS time and read as UTC puts the spacecraft 137 km from where it is. This chapter builds the vocabulary the rest of the book uses. It reviews the two-body problem only as far as the later chapters need, then defines the element sets, the reference frames and the time scales, and ends with numerical propagation of the two-body problem as the simplest test of a propagator.

D1 Chapter 7 and the open textbook by Weber [WEBER-OM] cover the two-body problem from first principles; the derivations here are short and point to them. The frame and time definitions follow the GMAT mathematical specification [GMAT-MATH] and, for SGP4's TEME frame, Vallado and co-authors [VALLADO-2006].

## Learning outcomes

By the end of this chapter you will be able to:

1. Convert between a Cartesian state and classical or equinoctial elements, and handle the near-circular and near-polar cases in which classical elements become ill-defined.
2. Define the TEME, GCRF and ITRF frames, transform a state from TEME to Earth-fixed and geodetic coordinates, and say what accuracy the transformation retains when polar motion and UT1−UTC are neglected.
3. Convert between UTC, TAI, GPS time, TT and UT1, and state which system each product and piece of equipment uses.
4. Distinguish osculating from mean elements and explain why a TLE cannot be compared directly with a GPS position.

---

## 2.1 The two-body problem revisited

### 2.1.1 Integrals of motion and the vis-viva equation

A spacecraft of negligible mass moving under the gravity of a spherical Earth obeys

$$\ddot{\mathbf r} = -\frac{\mu}{r^3}\mathbf r$$

with $\mu = GM_E$ = 398 600.4418 km³/s². Three quantities are conserved. The specific angular momentum $\mathbf h = \mathbf r \times \mathbf v$ is constant because the force is central, so the motion stays in the plane normal to $\mathbf h$. The specific mechanical energy

$$\varepsilon = \frac{v^2}{2} - \frac{\mu}{r} = -\frac{\mu}{2a}$$

is constant because the force is conservative; its relation to the semi-major axis $a$ is the vis-viva equation, usually written

$$v^2 = \mu\left(\frac{2}{r} - \frac{1}{a}\right)$$

The third integral is the eccentricity vector

$$\mathbf e = \frac{1}{\mu}\left[\left(v^2 - \frac{\mu}{r}\right)\mathbf r - (\mathbf r\cdot\mathbf v)\,\mathbf v\right]$$

which points to perigee and whose magnitude is the eccentricity. Together $\mathbf h$, $\varepsilon$ and $\mathbf e$ give five independent constants (the eccentricity vector lies in the orbit plane and its magnitude is tied to $h$ and $\varepsilon$); the sixth is a time, usually the time of perigee passage or the mean anomaly at an epoch. These integrals are the basis of the conversion from a state to elements in §2.2.1, and of the energy test of a propagator in §2.5.

### 2.1.2 Kepler's equation and its solution

Position along the orbit as a function of time comes from Kepler's equation,

$$M = E - e\sin E$$

where $M = n(t - t_p)$ is the mean anomaly, growing uniformly at the mean motion $n = \sqrt{\mu/a^3}$, and $E$ is the eccentric anomaly. Given $M$, $E$ is found by Newton iteration,

$$E_{k+1} = E_k - \frac{E_k - e\sin E_k - M}{1 - e\cos E_k}$$

starting from $E_0 = M$ for $e < 0.8$. For the near-circular orbits of this book the iteration converges to machine precision in two or three steps. The true anomaly then follows from

$$\tan\frac{\nu}{2} = \sqrt{\frac{1+e}{1-e}}\tan\frac{E}{2}$$

and the radius from $r = a(1 - e\cos E)$. The library `analysis/ch02_astro.py` implements these steps in `kepler_E` and `coe2rv`; it converts EOSAT-1's T-0 state to elements and back with a position error of 2 × 10⁻¹² km, which tests the code and nothing else.

### 2.1.3 From elements to a state

The inverse conversion, from elements to a state, is needed whenever elements are uplinked, read from a message or used to start a numerical propagation. In the perifocal frame, with $x$ towards perigee and $z$ along $\mathbf h$, the state is

$$\mathbf r_{PQW} = \frac{p}{1 + e\cos\nu}\,(\cos\nu,\ \sin\nu,\ 0)$$

$$\mathbf v_{PQW} = \sqrt{\frac{\mu}{p}}\,(-\sin\nu,\ e + \cos\nu,\ 0)$$

with the semi-latus rectum $p = a(1 - e^2)$. Three rotations carry it to the inertial frame, by $-\omega$ about $z$, $-i$ about $x$ and $-\Omega$ about $z$:

$$\mathbf r = \mathbf R_3(-\Omega)\,\mathbf R_1(-i)\,\mathbf R_3(-\omega)\,\mathbf r_{PQW}$$

The same rotation applies to the velocity. For a circular orbit the perifocal frame is undefined, and the conversion is done from $(a, i, \Omega, u)$ with $\omega = 0$ and $\nu = u$, which is what the equinoctial form does automatically. A practical rule follows from §2.2.3: elements that come from a mean-element theory must be converted with that theory before they are turned into a state. Using a TLE's elements in these formulas gives a state that is wrong by about 15 km for EOSAT-1 (Problem 2.7).

---

## 2.2 Element sets

### 2.2.1 Classical elements and their singularities

The six classical (Keplerian) elements are the semi-major axis $a$, the eccentricity $e$, the inclination $i$, the right ascension of the ascending node $\Omega$, the argument of perigee $\omega$ and an anomaly ($\nu$, $E$ or $M$). From a state $(\mathbf r, \mathbf v)$:

- $a$ from the energy, $e$ and the perigee direction from the eccentricity vector;
- $i = \arccos(h_z/h)$;
- the node vector $\mathbf N = \hat{\mathbf z}\times\mathbf h$, and $\Omega = \operatorname{atan2}(h_x, -h_y)$;
- $\omega$ as the angle from $\mathbf N$ to $\mathbf e$ measured in the direction of motion, and $\nu$ as the angle from $\mathbf e$ to $\mathbf r$.

Some of these definitions fail for orbits engineers fly every day. When $e \to 0$ the eccentricity vector has no reliable direction, so $\omega$ and $\nu$ are individually undefined although their sum, the argument of latitude $u = \omega + \nu$ measured from the node, remains well defined. When $i \to 0$ or 180° the node vector vanishes and $\Omega$ is undefined. Sun-synchronous orbits are nearly circular, and EOSAT-1 shows the first problem plainly: its TLE gives $\omega$ = 90.0° with $e$ = 0.00012, while the osculating state at T-0 has $\omega$ = 68.0° with $e$ = 0.00129 (the T-0 state of §2.3.2). Neither value is wrong; for an orbit this circular, $\omega$ carries almost no information, and any algorithm that differences or filters it will misbehave.

A near-polar orbit raises a different issue. For $i$ = 90° exactly, the classical elements are well defined (the node vector exists), but some element-rate equations divide by $\sin i$ or by $e$ and become stiff near the singular values. Problem 2.2 works the circular polar case.

### 2.2.2 Equinoctial and other non-singular sets

For near-circular orbits the remedy is to replace $(e, \omega)$ by the components of the eccentricity vector, and for near-equatorial orbits to replace $(i, \Omega)$ by the components of a vector along the line of nodes. The equinoctial elements do both [GMAT-MATH]:

$$h = e\sin(\omega + \Omega)$$

$$k = e\cos(\omega + \Omega)$$

$$p = \tan(i/2)\sin\Omega$$

$$q = \tan(i/2)\cos\Omega$$

$$\lambda = M + \omega + \Omega$$

together with $a$. They are singular only for $i$ = 180°, which no Earth-observation spacecraft uses. Orbit determination filters, mean-element theories and the CCSDS orbit messages that carry mean elements for near-circular orbits use this set or close relatives [CCSDS-ODM].

For Sun-synchronous work a second variant is often more readable: keep $a$, $i$ and $\Omega$, and replace $(e, \omega, M)$ by $(e_x, e_y, u)$ with $e_x = e\cos\omega$ and $e_y = e\sin\omega$ measured from the node. The eccentricity-vector plot of Chapter 4 (Figure 4.5) uses these components; a frozen orbit is a fixed point in the $(e_x, e_y)$ plane.

### 2.2.3 Mean and osculating elements

At any instant, a state $(\mathbf r, \mathbf v)$ defines a unique two-body orbit, the osculating orbit, whose elements change continuously when perturbations act. Under the Earth's oblateness ($J_2$, Chapter 3) the osculating elements of a LEO spacecraft oscillate twice per orbit with amplitudes of kilometres in $a$, and drift secularly in $\Omega$, $\omega$ and $M$. Mean elements are what remains after the periodic terms are removed by an analytical theory. They are not unique: each theory (Kozai, Brouwer, the SGP4 variant of Brouwer's, Eckstein–Ustinov and others) defines its own mean elements, and mean elements from one theory propagated with another are wrong.

A TLE contains SGP4 mean elements. The mean motion on line 2 is a Kozai mean motion; SGP4 converts it internally to a Brouwer mean motion and semi-major axis before propagating [VALLADO-2006]. Feeding the TLE's elements into Kepler's equation, or comparing them with an osculating state from a GPS fix, mixes two incompatible definitions. Worked example 2.1 measures the size of the mismatch for EOSAT-1, and Problem 2.7 shows the position error that results.

**Worked example 2.1 — Osculating against mean semi-major axis for EOSAT-1.**
*Inputs.* The EOSAT-1 TLE (`orbit.yaml`), propagated with SGP4 at 10 s steps over one orbit from T-0 [SGP4-PY]; $J_2$, $R_E$ and $\mu$ from Appendix A.

*Method.* Convert each SGP4 state to osculating elements (§2.2.1). Compare the osculating semi-major axis and its orbit mean with the Keplerian $a$ from the TLE mean motion (6871.93 km, Chapter 1) and with SGP4's Brouwer mean $a$. As an independent route to the oscillation, the leading short-period $J_2$ term in $a$ for a near-circular orbit is

$$\delta a = \frac{3}{2}\frac{J_2 R_E^2}{a}\sin^2 i\,\cos 2u$$

with half-amplitude $\tfrac32 J_2 R_E^2 \sin^2 i / a$.

*Result.* The osculating $a$ swings between 6859.44 km and 6878.35 km twice per orbit (Figure 2.1), a half-range of 9.458 km. Its orbit mean is 6868.890 km, 6 m from SGP4's Brouwer mean of 6868.885 km and 3.04 km below the Keplerian value. The osculating eccentricity ranges from 0.00061 to 0.00301 (mean 0.00148), against a TLE mean value of 0.00012.

*Check.* The closed-form half-amplitude is 9.459 km, against 9.458 km measured, and the peaks fall at $u$ = 0° and 180° (the equator crossings) as $\cos 2u$ predicts.

*Interpretation.* Three "semi-major axes" describe the same orbit to within 19 km of one another. The Keplerian value from the TLE mean motion is a useful number for a first period, but it is neither the mean radius (6873.39 km, Chapter 1) nor SGP4's mean $a$. The osculating value changes by 19 km within 24 minutes. A GPS-derived osculating $a$ compared naively with the TLE's mean $a$ will appear to show a manoeuvre that never happened.

*[Source: analysis/ch02_osculating_vs_mean.py.]*

![Figure 2.1](figures/out/fig_s5_02_1_osculating.png)

**Figure 2.1** — Osculating semi-major axis (top) and eccentricity (bottom) of EOSAT-1 over one orbit from T-0, from SGP4 states, with the Keplerian $a$ from the TLE mean motion, SGP4's Brouwer mean $a$ and the TLE mean eccentricity. The twice-per-orbit oscillation in $a$ is the short-period $J_2$ term.

*[Source: analysis/ch02_osculating_vs_mean.py; figures/scripts/fig_s5_02_1_osculating.py.]*

The eccentricity panel shows the same effect for $e$, with a second message. The osculating eccentricity never falls near the TLE's 0.00012; its orbit mean is about 0.0015 and the long-period behaviour (Chapter 4) circulates around 0.0011. A small TLE eccentricity with $\omega$ = 90° does not describe a circular orbit; it describes an orbit close to the frozen eccentricity, because SGP4 adds the long-period $J_3$ term to the mean eccentricity vector when it propagates. Chapter 4 returns to this.

---

## 2.3 Reference frames

A reference frame is a set of axes with an origin, realised by a catalogue of coordinates (of quasars, of ground stations, of satellites) and by the models that connect it to other frames. Figure 2.2 sketches the four frame families used in this book.

![Figure 2.2](figures/out/fig_s5_02_2_frames.png)

**Figure 2.2** — The frames of this book. Left: inertial axes (GCRF, and the TEME frame of SGP4) and Earth-fixed axes (ITRF), related by a rotation about the pole through the Earth rotation angle or the Greenwich sidereal time, plus precession, nutation and polar motion. Right: the local orbital frames RSW (radial, along-track, cross-track) and LVLH on a near-circular orbit, with EOSAT-1's nominal body axes.

*[Source: definitions in [GMAT-MATH] and [VALLADO-2006]; schematic, figures/scripts/fig_s5_02_2_frames.py.]*

### 2.3.1 Inertial: GCRF and the TEME frame of SGP4

The geocentric celestial reference frame (GCRF) has its origin at the Earth's centre of mass and axes aligned with the International Celestial Reference Frame, fixed relative to distant quasars. It is the frame of precise orbit determination, of planetary ephemerides and of the CCSDS orbit data messages unless another frame is named [CCSDS-ODM]. The older J2000 (EME2000) frame, defined by the mean equator and equinox of 1 January 2000, differs from the GCRF by a frame bias of a few tens of milliarcseconds, which at LEO radius is under a metre.

The Earth's rotation axis is not fixed in the GCRF. Precession moves it around the ecliptic pole with a period of about 26 000 years, and nutation adds oscillations of up to about 17 arcseconds with an 18.6-year leading term. A "frame of date" uses the equator of a given instant: the true-of-date frame uses the true (nutating) equator and the true equinox; the mean-of-date frame uses the mean equator and mean equinox.

SGP4 works in a frame between these, the true equator, mean equinox frame (TEME). Its $z$ axis is the true pole of date; its $x$ axis points to a "uniform equinox" such that the Earth-fixed frame is reached by a single rotation through the Greenwich mean sidereal time of the IAU-1982 model, GMST82 [VALLADO-2006]. Every state that the EOSAT-1 simulator produces, every TLE and every SGP4 output is in TEME. TEME is quasi-inertial: it rotates slowly with precession and nutation, and at EOSAT-1's T-0 its $x$ axis is 0.37° from the GCRF $x$ axis, mostly from precession since 2000 (measured with astropy in analysis/ch02_frames_time.py). Over the hours of a pass prediction that rotation does not matter; over a month of high-precision propagation it does, which is why GCRF is the frame of record for precise orbit work.

### 2.3.2 Earth-fixed: ITRF, WGS 84, geodetic coordinates

The international terrestrial reference frame (ITRF) rotates with the Earth. Its realisation is a catalogue of station positions and velocities maintained by the IERS; WGS 84, the frame of GPS, is kept aligned with the ITRF to within centimetres. Ground-station coordinates, GPS positions and geodetic latitudes and heights are all ITRF or WGS 84 quantities.

The full transformation from GCRF to ITRF is a product of rotations: frame bias, precession and nutation (to the celestial intermediate pole), Earth rotation (through the Earth rotation angle, a linear function of UT1), and polar motion (the wander of the rotation pole relative to the crust, up to about 0.5 arcsecond, or 15 m at the surface) [GMAT-MATH]. From TEME the path is shorter. Rotating by GMST82 about the $z$ axis gives a pseudo-Earth-fixed frame, and polar motion completes the transformation. For a velocity, the rotation of the Earth must be subtracted:

$$\mathbf r_{ECEF} = \mathbf R_3(\theta_{GMST})\,\mathbf r_{TEME}$$

$$\mathbf v_{ECEF} = \mathbf R_3(\theta_{GMST})\,\mathbf v_{TEME} - \boldsymbol\omega_E \times \mathbf r_{ECEF}$$

with $\omega_E$ = 7.292115 × 10⁻⁵ rad/s. GMST82 is a cubic polynomial in UT1 centuries from J2000 [VALLADO-2006]; using UTC in place of UT1 introduces at most 0.9 s of rotation, about 420 m at the equator, which is why UT1−UTC is applied wherever ground positions matter to better than a kilometre.

Geodetic coordinates refer to the WGS 84 ellipsoid, of equatorial radius $a$ = 6378.137 km and flattening $f$ = 1/298.257223563. The geodetic latitude $\phi$ is the angle between the equatorial plane and the normal to the ellipsoid through the point; the height $h$ is measured along that normal. Given $(x, y, z)$, longitude is $\operatorname{atan2}(y, x)$, and $\phi$ and $h$ come from a short iteration on

$$\tan\phi = \frac{z}{p\,[1 - e^2 N/(N + h)]}$$

with $p = \sqrt{x^2 + y^2}$, $e^2 = f(2-f)$ and $N = a/\sqrt{1 - e^2\sin^2\phi}$, which converges to 10⁻¹³ rad in four or five steps for orbital heights. The geodetic and geocentric latitudes differ by up to 0.19° at 45°; on the equator, where EOSAT-1 sits at T-0, they coincide to within a thousandth of a degree.

**Worked example 2.2 — EOSAT-1 at T-0 in TEME, ITRF and geodetic coordinates.**
*Inputs.* The EOSAT-1 TLE and $t_0$ = 2026-08-20T12:00:00Z from `orbit.yaml`; SGP4 with WGS-72 constants as the simulator uses [SGP4-PY]; WGS-84 ellipsoid; UT1 = UTC and polar motion neglected.

*Method.* (1) Propagate the TLE to $t_0$ (zero minutes from the element epoch, which is T-0 by design). (2) Compute the Julian date and GMST82. (3) Rotate position and velocity to Earth-fixed axes. (4) Convert to geodetic coordinates by the iteration above. (5) Repeat step 4 in the simulator's convention (WGS-84 flattening on a 6371 km equatorial radius, Chapter 1) and on a 6371 km sphere. (6) Convert the TEME state to classical and equinoctial elements.

*Result.*

- Julian date 2461273.0 (UTC), MJD 61272.5; GMST82 = 148.838°.
- TEME position (−3439.350, 5952.881, −16.363) km, $|\mathbf r|$ = 6875.041 km; velocity (0.84320, 0.49740, 7.55297) km/s, $|\mathbf v|$ = 7.61615 km/s.
- Earth-fixed position (6023.440, −3314.225, −16.363) km; Earth-relative speed 7.6967 km/s.
- Geodetic latitude −0.1372°, longitude −28.821°, WGS-84 height 496.904 km. In the simulator's convention the height is 504.041 km; above the 6371 km sphere it is also 504.041 km (on the equator the two coincide).
- Osculating elements: $a$ = 6878.351 km, $e$ = 0.0012908, $i$ = 97.3849°, $\Omega$ = 120.0000°, $\omega$ = 68.04°, $u$ = 359.862°. Equinoctial: $h$ = −0.000181, $k$ = −0.001278, $p$ = 0.98551, $q$ = −0.56899, $\lambda$ = 120.00°.

*Check.* The astropy package, which implements the TEME-to-ITRS transformation with its own IERS tables including predicted polar motion and UT1−UTC, places the spacecraft 12.5 m from our Earth-fixed position and gives the same WGS-84 height to the millimetre. The 12.5 m is the size of the neglected polar motion and UT1−UTC terms at this date, and confirms that the simple rotation is adequate for pass prediction, ground tracks and imaging geolocation at the tens-of-metres level but not for precise OD. The node, 120.000°, matches the TLE; the argument of latitude, −0.14°, shows the spacecraft just south of the ascending node, consistent with the TLE's $M$ = 270° and $\omega$ = 90°.

*[Source: analysis/ch02_frames_time.py.]*

The example also shows the altitude conventions of Chapter 1 at one point: 496.9 km above WGS-84, 504.0 km in the simulator's convention, 7.1 km apart, as everywhere along the track.

### 2.3.3 Local orbital frames: RSW and LVLH

The RSW frame is centred on the spacecraft. $\hat{\mathbf R}$ points radially outward along $\mathbf r$; $\hat{\mathbf W}$ points along the angular momentum $\mathbf h$, normal to the orbit plane; $\hat{\mathbf S} = \hat{\mathbf W}\times\hat{\mathbf R}$ completes the triad and lies along the velocity for a circular orbit. It is also called RIC (radial, in-track, cross-track) or RTN (radial, transverse, normal). Perturbation equations (Chapter 3), manoeuvre directions (Chapter 9), prediction errors (Chapter 8) and conjunction geometry (Chapter 11) are all naturally expressed in it, because the dynamics separate there: along-track errors grow, radial errors oscillate, cross-track errors stay bounded.

The local-vertical, local-horizontal frame (LVLH) used by attitude engineers has the same axes reordered for a nadir-pointing spacecraft: $z$ towards nadir ($-\hat{\mathbf R}$), $y$ towards the negative orbit normal, and $x$ completing the triad close to the velocity. Conventions vary between organisations, so S4, *Attitude Determination and Control*, and this book state the axes explicitly whenever they are used. EOSAT-1's body frame in NOMINAL mode is aligned with RSW rather than LVLH: +X close to $\hat{\mathbf S}$, +Y along $\hat{\mathbf W}$, +Z along $\hat{\mathbf R}$ (zenith), imager on −Z (`geometry.yaml`).

### 2.3.4 Which frame for which product

Most frame errors in practice are labelling errors: a correct vector passed to a program that assumes another frame. The defence is to name the frame of every quantity in every interface and to keep a short table of which product uses which frame. Table 2.1 is EOSAT-1's.

**Table 2.1** — Frames and time scales of EOSAT-1's orbit products and interfaces.

| Product or interface | Frame | Time scale | Where defined |
|---|---|---|---|
| TLE and SGP4 output (simulator orbit) | TEME | UTC | [VALLADO-2006], `orbit.yaml` |
| GPS PVT telemetry (HK SID GPS_NAV) | WGS 84 (ITRF), Earth-fixed | GPS time, converted on ground | receiver interface; Chapter 6 |
| Ground-station coordinates | WGS 84 geodetic | none | `orbit.yaml` `ground_stations` |
| Definitive orbit and OEM for screening | GCRF or EME2000, as the message states | UTC | [CCSDS-ODM], [18SDS-SFS]; Chapter 8 |
| Manoeuvre Δv vector | RSW (local orbital) at the burn time | UTC | Chapter 9 |
| Attitude quaternion | ECI to body (scalar last) | on-board time | `geometry.yaml` `quaternion` |
| Conjunction relative state and covariance | RTN of the primary object | UTC | [CCSDS-CDM]; Chapter 11 |

The attitude row hides a common trap: "ECI" in an attitude system may mean J2000, TEME or true-of-date depending on the reference star catalogue and the on-board ephemeris, and the 0.37° between TEME and GCRF in 2026 is larger than EOSAT-1's NOMINAL pointing error of 0.020° (1σ, `aocs.yaml`). S4 states which frame its quaternion uses.

---

## 2.4 Time

### 2.4.1 UTC, TAI, GPS time, TT, UT1 and leap seconds

International Atomic Time (TAI) is a continuous count of SI seconds kept by an ensemble of atomic clocks. Coordinated Universal Time (UTC) runs at the same rate but is stepped by leap seconds to stay within 0.9 s of UT1, the time defined by the Earth's actual rotation. Since 1 January 2017, TAI − UTC = 37 s; the IERS has announced no leap second up to the expiry date of its current table, 28 June 2027 [IERS-BULC]. GPS time is a continuous atomic scale set equal to UTC at 00:00 on 6 January 1980 and not stepped since, so GPS − UTC = 18 s in 2026 and GPS = TAI − 19 s at all times [GPS-SPS-PS]. Terrestrial Time (TT), the time argument of geocentric ephemerides, is TAI + 32.184 s. Figure 2.3 shows the offsets.

![Figure 2.3](figures/out/fig_s5_02_3_timescales.png)

**Figure 2.3** — Offsets of TAI, GPS time and TT from UTC since 1972. Each step of the TAI − UTC line is a leap second; GPS time and TT are fixed offsets from TAI.

*[Source: IERS Bulletin C leap-second table, updated through Bulletin C 72, July 2026 [IERS-BULC]; figures/scripts/fig_s5_02_3_timescales.py.]*

Each product uses a defined scale. SGP4 and TLE epochs are UTC. GPS receivers report GPS time, often as a week number and seconds of week, with the week counted modulo 1024 in the legacy navigation message; a receiver or software that confuses the rollover can be wrong by 19.6 years. Planetary and lunar ephemerides use TT or TDB (barycentric dynamical time, which differs from TT by less than 2 ms). Earth rotation uses UT1. CCSDS messages state their time system in a mandatory keyword [CCSDS-ODM].

At EOSAT-1's T-0 (2026-08-20T12:00:00 UTC) the scales read TAI 12:00:37, GPS time 12:00:18 and TT 12:01:09.184. In GPS terms T-0 is week 2432 (week 384 after the 1024-week rollover count), second 388 818 of the week. Reading a GPS time tag as UTC places the spacecraft 18 s × 7.616 km/s = 137 km along its track from where it was; a one-second error in UT1 rotates a ground point 465 m at the equator.

### 2.4.2 Time tags on board

EOSAT-1's on-board computer keeps its own clock and stamps telemetry in CCSDS unsegmented time code (CUC) counted from an epoch defined in `mission.yaml` (`time_epoch: "2000-01-01T12:00:00"`). The clock drifts at 12 ppm in the configuration, about 1.04 s per day (series baseline), and the GPS receiver disciplines it when a fix is available (`obdh.yaml` `clock_gps_discipline: true`). For the orbit engineer this has consequences. GPS telemetry time-tagged by an undisciplined clock carries the clock error into the measurement time, which an orbit-determination filter will see as an along-track bias of 7.6 km per second of error. And the conversion from on-board time to UTC needs the leap-second count at the time of the measurement, which must be held on the ground and, for an on-board orbit propagator, uploaded. S6, *On-board Computers*, and S7, *Flight Software*, cover the clock; this book uses ground-corrected UTC tags.

A detail worth checking on any mission: the configuration labels the CUC epoch "J2000.0 = 2000-01-01T12:00:00 UTC". The astronomical epoch J2000.0 is 2000-01-01T12:00:00 TT, which is 11:58:55.816 UTC; a CUC epoch at 12:00:00 UTC is a legitimate choice, but it is not J2000.0, and software that assumes one and receives the other is wrong by 64.184 s, or 489 km of along-track position. The mismatch is logged for S6 and S7.

### 2.4.3 How good must a time tag be?

A time-tag error $\delta t$ on a position measurement is indistinguishable from an along-track position error $v\,\delta t$. For EOSAT-1, with $v$ = 7.616 km/s, the definitive accuracy of 20 m proposed in Chapter 1 [EXTENSION X3] therefore needs time tags good to 2.6 ms or better, and in practice an order of magnitude better so that timing does not dominate the error budget. A free-running clock at the configured 12 ppm drifts 1.04 s in a day, the equivalent of 7.9 km along-track. Disciplining the clock to GPS, or time-tagging each GPS fix with the receiver's own GPS time rather than the computer's clock, removes the problem; ground ranging measurements are tagged by the station's clock, which is disciplined to GPS as a matter of course. Chapter 6 adds time-tag error to the measurement error budget.

---

## 2.5 Numerical propagation of the two-body problem as a test case

Every numerical propagator is tested first on the problem whose answer is known. Integrated over many orbits, the two-body problem must conserve energy, angular momentum and the eccentricity vector to the integrator's tolerance, and the state after a whole number of periods must return to the start. A propagator that fails these tests will also fail the harder ones, and nothing in its output will show it.

The classical fourth-order Runge–Kutta method with a fixed step $h$ advances $\mathbf y = (\mathbf r, \mathbf v)$ by four evaluations of the force per step. Its local truncation error is of order $h^5$, so halving the step should reduce the error after a fixed time by a factor between 16 and 32 depending on how the per-step errors accumulate. Table 2.2 shows the relative energy error after one day for EOSAT-1's T-0 state.

**Table 2.2** — Relative error in specific energy after 24 h of two-body propagation of EOSAT-1's T-0 state with fixed-step RK4.

| Step (s) | Steps per orbit | Relative energy error |
|---|---|---|
| 10 | 567 | 4.4 × 10⁻¹⁰ |
| 30 | 189 | 1.1 × 10⁻⁷ |
| 60 | 94 | 3.4 × 10⁻⁶ |
| 120 | 47 | 1.1 × 10⁻⁴ |

*[Source: analysis/ch02_osculating_vs_mean.py.]*

Doubling the step multiplies the error by 32.0 between 30 and 60 s and by 32.1 between 60 and 120 s. A relative energy error $\delta\varepsilon/\varepsilon$ corresponds to $\delta a/a$ of the same size, so the 60 s step leaves an error of 3.4 × 10⁻⁶ × 6878 km = 24 m in $a$ after a day, which then grows the along-track error by $3\pi\,\delta a$ per orbit, about 230 m per orbit. That is far too large for orbit determination, which is why the book's propagator (`analysis/ch03_forces.py`) uses an adaptive eighth-order method (Dormand–Prince DOP853) with a relative tolerance of 10⁻¹¹, for which the energy drift over ten orbits is 3 × 10⁻¹³.

The same tests, extended, are the validation cases of a production propagator. GMAT's specification lists energy and angular-momentum conservation among its checks [GMAT-MATH], and the planned `tools/orbitdyn` will carry two-body conservation to 10⁻¹⁰ over 100 orbits as its first benchmark (`TOOLS.md`, Appendix C).

---

## Verification note

Frame and time conversions are verified by analysis against an independent implementation (astropy for TEME to ITRS, 12.5 m agreement explained by the neglected terms), by round-trip tests (state to elements and back, 2 × 10⁻¹² km), and by closed-form checks (short-period amplitude of $a$). In a flight programme the same conversions in the ground segment would also be verified by test against a reference data set, such as the SGP4 verification cases of [VALLADO-2006] and a published TEME-to-ITRF example, and in flight by comparing GPS positions with the predicted orbit.

## Summary

The two-body integrals give the conversion between states and elements and the simplest test of a propagator. Classical elements fail for circular orbits, where $\omega$ is undefined; equinoctial elements or the components of the eccentricity vector avoid the problem. Mean elements belong to the theory that defines them: EOSAT-1's TLE gives a Keplerian $a$ of 6871.93 km, SGP4's Brouwer $a$ is 6868.88 km, and the osculating $a$ oscillates by ±9.46 km about the Brouwer value twice per orbit. SGP4 states are in TEME, which reaches the Earth-fixed frame by a single GMST82 rotation plus polar motion; neglecting polar motion and UT1−UTC costs 12.5 m at EOSAT-1's T-0. GPS time runs 18 s ahead of UTC and TT 69.184 s ahead; a time-scale mix-up of that size moves the spacecraft 137 km along its track. Fixed-step RK4 at a 60 s step loses 24 m of semi-major axis a day on EOSAT-1's orbit; the book's propagator uses an adaptive eighth-order method.

## Problems

**2.1** A spacecraft has $\mathbf r$ = (7000, 0, 0) km and $\mathbf v$ = (0, 1.0, 7.5) km/s in an inertial frame. Find $a$, $e$, $i$, $\Omega$, $\omega$ and $\nu$.

**2.2** A spacecraft is at $\mathbf r$ = (6878, 0, 0) km with $\mathbf v$ = (0, 0, $\sqrt{\mu/6878}$) km/s. Find the speed and the classical elements, say which are undefined, and give the equinoctial elements.

**2.3** At EOSAT-1's T-0, GMST82 = 148.838° and the TEME position is (−3439.350, 5952.881, −16.363) km. Find the Earth-fixed position, the longitude of the sub-satellite point and the right ascension of the spacecraft.

**2.4** A GPS receiver reports week 2432, second of week 388 818. What is the UTC date and time?

**2.5** The simulator's altitude uses the WGS-84 flattening on a 6371 km equatorial radius. (a) By how much does the height above a true 6371 km sphere differ from the WGS-84 geodetic height at the equator and at the pole? (b) By how much does the simulator's height differ from the WGS-84 height at the same two places?

**2.6** Using Table 2.2, estimate the RK4 step needed to keep the relative energy error below 10⁻⁹ after one day on EOSAT-1's orbit.

**2.7** Take EOSAT-1's TLE elements ($n$ = 15.24 rev/day, $e$ = 0.00012, $i$ = 97.39°, $\Omega$ = 120°, $\omega$ = 90°, $M$ = 270°), compute a two-body position at the epoch with the Keplerian $a$, and compare it with SGP4's position at the epoch. Give the difference in RSW components and explain it.

**2.8** Derive the vis-viva equation from the conservation of energy. Use it with EOSAT-1's T-0 osculating $a$ (6878.351 km) and radius (6875.041 km) to find the speed, and compare with SGP4's speed and with the circular speed at that radius.

## Answers

**2.1** $a$ = 7037.95 km, $e$ = 0.005393, $i$ = 82.405°, $\Omega$ = 0°, $\omega$ = 0°, $\nu$ = 0° (the spacecraft is at perigee on the ascending node).

**2.2** $v$ = 7.6127 km/s; $a$ = 6878.0 km, $e$ = 0, $i$ = 90°, $\Omega$ = 0°; $\omega$ and $\nu$ undefined, $u$ = 0°. Equinoctial: $h = k = 0$, $p = 0$, $q$ = 1.0, $\lambda$ = 0°.

**2.3** (6023.440, −3314.225, −16.363) km; longitude −28.821°; right ascension 120.018°.

**2.4** 2026-08-20 12:00:00 UTC (GPS 12:00:18 minus 18 s).

**2.5** (a) +7.14 km at the equator (the sphere's surface is below the ellipsoid's), −14.25 km at the pole. (b) +7.14 km at the equator and +7.11 km at the pole: the simulator's height is about 7.1 km above the WGS-84 height everywhere.

**2.6** Between 10 s (4.4 × 10⁻¹⁰) and 30 s (1.1 × 10⁻⁷); scaling from the 10 s value with the observed fifth power of the step, 11.8 s.

**2.7** The difference is 15.17 km: 3.13 km radial, −14.84 km along-track, 0.003 km cross-track. Using the Keplerian $a$ and the mean $e$, $\omega$, $M$ as if they were osculating ignores the short-period $J_2$ terms and SGP4's long-period terms; the largest part is the along-track difference between the mean and osculating argument of latitude.

**2.8** $v^2/2 - \mu/r = -\mu/(2a)$ gives $v^2 = \mu(2/r - 1/a)$. $v$ = 7.61615 km/s, identical to SGP4's speed (the osculating elements are defined from the state); circular speed at that radius 7.61432 km/s.

*[Source for all answers: analysis/ch02_problems.py, ch02_frames_time.py, ch02_osculating_vs_mean.py.]*

## References

[18SDS-SFS] 18th and 19th Space Defense Squadrons, *Spaceflight Safety Handbook for Satellite Operators*, Version 1.7, April 2023.
[CCSDS-CDM] CCSDS, *Conjunction Data Message*, CCSDS 508.0-B-1, June 2013, with Technical Corrigendum 2, October 2021.
[CCSDS-ODM] CCSDS, *Orbit Data Messages*, CCSDS 502.0-B-3, April 2023.
[GMAT-MATH] Hughes, S., *General Mission Analysis Tool (GMAT) Mathematical Specifications*, NASA GSFC, 2007.
[GPS-SPS-PS] US DoD CIO, *Global Positioning System Standard Positioning Service Performance Standard*, 5th edition, April 2020.
[IERS-BULC] IERS Earth Orientation Centre, leap-second table `Leap_Second.dat`, updated through IERS Bulletin C 72, July 2026.
[SGP4-PY] Rhodes, B., *sgp4* Python package, version 2.27, 2026.
[VALLADO-2006] Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, 2006.
[WEBER-OM] Weber, B., *Orbital Mechanics & Astrodynamics*, open textbook, CC BY 4.0.

Further reading (closed): Vallado, *Fundamentals of Astrodynamics and Applications*; Montenbruck and Gill, *Satellite Orbits*; Curtis, *Orbital Mechanics for Engineering Students*.

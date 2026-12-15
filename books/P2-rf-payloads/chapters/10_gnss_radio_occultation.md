# Chapter 10 — GNSS Radio Occultation

> **Recommended background.** Chapter 2 of this book (C/N₀, link budgets for a received signal) and Chapter 3 (patch arrays and gain versus area). The GPS interface specification IS-GPS-200 (free from gps.gov) for the signal. Orbit geometry at the level of D1, *Concurrent Spacecraft Design*, Chapter 7. D3, *Space Environment*, covers the ionosphere that this chapter must remove from the measurement.

A GPS signal passing through the Earth's limb on its way to a low-orbiting receiver is bent and delayed by the atmosphere. The bending is small, about a degree and a half at the surface and a third of a degree at 10 km, but it can be measured very precisely from the carrier phase, because the satellites' positions and velocities are known to centimetres and the phase to millimetres. From the bending as a function of height one can recover the refractive index of the atmosphere, and from that its density, pressure and temperature, or its humidity in the lower troposphere. The technique is called **radio occultation (RO)**, and it is one of the most valuable observations numerical weather prediction assimilates, because it needs no calibration against other instruments: its measurement is a time delay, traceable to atomic clocks.

For a payload engineer RO is attractive because the transmitters already exist. The payload is a receiver, an antenna looking at the limb, and a good clock or a way of removing clock errors. The engineering effort goes into the receiver's tracking of weak, rapidly changing signals deep in the troposphere, and into the geometry that decides how many occultations a satellite collects each day.

EOSAT-1 already carries a GPS receiver for orbit determination, with a zenith antenna on its +Z face (`manual/02_aocs.md`, Section 2.1). This chapter asks what it would take to turn that receiver into an RO instrument. The worked examples count EOSAT-1's daily occultations with its own TLE, build the link budget of a setting GPS signal, and show why the existing zenith antenna and clock fall short. The RO receiver is a what-if; the EOSAT-1 baseline is unchanged.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive the bending angle from the refractive-index profile in geometric optics, and recover refractivity from bending angle by Abel inversion.
2. Compute occultation geometry and the number of occultations per day for a receiver in a given orbit, by simulation and by an analytic estimate.
3. Specify an RO receiver and antenna: gain towards the limb, open-loop tracking, sampling rate and clock.
4. Describe the error sources (ionosphere, multipath, superrefraction, clock) and their mitigation.

---

## 10.1 The idea: refraction as a thermometer

The refractive index $n$ of the neutral atmosphere at GPS frequencies differs from one by a few parts in ten thousand. It is usually expressed as **refractivity**, $N = (n-1) \times 10^6$, which is about 300 at sea level and falls roughly exponentially with height. An empirical relation, the simplified form of Recommendation ITU-R P.453 [ITU-P453], connects refractivity to pressure $P$ (hPa), temperature $T$ (K) and water-vapour partial pressure $e$ (hPa):

$$N = 77.6\,\frac{P}{T} + 3.73 \times 10^5\,\frac{e}{T^2}$$

The first term, proportional to density, dominates above the lower troposphere, where the air is cold and dry. There, measuring $N(z)$ is equivalent to measuring density, and integrating the hydrostatic equation downward from a starting value gives pressure and then temperature. In the warm, moist lower troposphere the second term becomes important, and the retrieval must use outside information (a temperature first guess from a weather model) to separate the two terms. Weather centres avoid that ambiguity by assimilating the bending angle itself, letting the model decide how much of the refractivity belongs to temperature and how much to humidity.

*[Source: ITU-P453, equation (7), whose $77.6 \times 4810$ gives the second coefficient; KURSINSKI1997, Sections 2–3, for the retrieval chain (further reading)]*

RO is unusual among remote-sensing methods. Its measurement is of time (phase) and position, both traceable to clocks and orbit determination, so there is no radiometric calibration that drifts and no instrument-to-instrument bias of the kind that Chapter 9 spent a section on. And the vertical resolution is fine, of the order of a kilometre, because the limb geometry slices the atmosphere horizontally. The cost is horizontal resolution: each profile averages along a ray path a few hundred kilometres long.

---

## 10.2 Geometry and occultation counts

### 10.2.1 What an occultation looks like from orbit

An occultation happens when a GPS satellite rises or sets behind the Earth's limb as seen from the receiver. From EOSAT-1 at 513 km the Earth's disk subtends a half-angle

$$\rho = \arcsin\frac{R_E}{R_E + h} = 67.74°$$

about the nadir, so the limb lies 22.26° below the local horizontal. A GPS satellite whose direction is within $\rho$ of nadir is hidden; one outside it is visible. As the receiver moves around its orbit, the Earth's disk moves across its sky, and every GPS satellite close enough to the orbit plane is occulted twice per orbit: it sets behind the Earth roughly behind the receiver (in the anti-velocity direction) and rises roughly ahead of it.

Figure 10.1 shows the geometry of a setting occultation: the ray from the GPS satellite passes the tangent point at radius $r_t$, is bent through the angle $\alpha$ by the atmosphere, and reaches an antenna on EOSAT-1 that looks aft.

![Figure 10.1](figures/out/fig_P2_10_1_ro_geometry.png)

**Figure 10.1** — Radio-occultation geometry (not to scale; the atmosphere and the bending are exaggerated). The ray from a setting GPS satellite passes the tangent point at radius $r_t$ with impact parameter $a = n(r_t)\,r_t$ and is bent through $\alpha$ before it reaches EOSAT-1's aft-looking antenna.

A setting occultation sweeps from the top of the atmosphere to the surface in about a minute. The rate is set mostly by the receiver's own motion, since the GPS satellites move across the sky much more slowly than the Earth's limb does from low orbit.

### 10.2.2 An analytic count

The geometry gives a quick estimate of the occultation rate. Treat each GPS satellite as a fixed source at infinity, at angle $\beta$ from the receiver's orbit plane. The source is occulted, twice per orbit, if $|\beta| < \rho$. For sources scattered uniformly over the sky, the fraction with $|\beta| < \rho$ is $\sin\rho$ (the area of a spherical zone is proportional to the difference of the sines of its bounding latitudes). With $N_{GNSS}$ transmitters and $n$ orbits per day, the number of setting events per day is

$$N_{set} \approx N_{GNSS}\;n\;\sin\rho$$

and the same number of rising events. Where on the limb does a setting happen? Write the source direction in a frame with axes along the receiver's velocity, its orbit normal and nadir. At the moment of setting the source lies on the cone of half-angle $\rho$ about nadir, at azimuth $\psi$ measured from the anti-velocity direction. Its orbit-normal component is then $\sin\rho\,\sin\psi$, and it must equal $\sin\beta$:

$$\sin\psi = \frac{\sin\beta}{\sin\rho}$$

Sources close to the orbit plane set directly behind the receiver ($\psi$ = 0); sources near the edge of the occulted zone set off to the side. An aft-looking antenna that accepts azimuths within ±45° of anti-velocity therefore sees the fraction $\sin\rho\,\sin 45°$ of the sky:

$$N_{set,\pm45°} \approx N_{GNSS}\;n\;\sin\rho\,\sin 45°$$

For EOSAT-1 ($n$ = 15.24 rev/day from the TLE, $\sin\rho$ = 0.925) and a 31-satellite GPS constellation [ASSUMPTION: the nominal operational number], these give 437 settings per day in all directions and 309 within ±45° of the aft direction.

### 10.2.3 Counting by simulation

**Worked Example 10.1 — Occultations per day from EOSAT-1.**

*Inputs.* EOSAT-1 TLE and epoch 2026-08-20 12:00 UTC (`orbit.yaml`), propagated with SGP4, the model `smo_common.orbit.propagator` uses; spherical Earth of radius 6371.0 km (`orbit.yaml`). GPS constellation: 31 satellites in six circular orbits of semi-major axis 26 559.7 km at 55° inclination, with ascending nodes 60° apart and satellites evenly phased in each plane [ASSUMPTION: a nominal constellation; real slot positions differ]. Aft antenna accepts settings within ±45° of the anti-velocity azimuth; a fore antenna, if fitted, accepts risings within ±45° of the velocity azimuth.

*Method.* `analysis/ch10_occultation_count.py` steps through 24 hours at 5 s, computes for each GPS satellite the straight-line tangent height of the EOSAT-1-to-GPS line of sight, and records an event wherever that height crosses zero. For each event it records the azimuth of the line of sight in EOSAT-1's local horizontal plane and the latitude and longitude of the tangent point.

*Result.* In 24 hours EOSAT-1 sees 473 setting and 476 rising events in all directions. Of the settings, 336 fall within ±45° of the aft direction; a fore antenna would add 336 risings, for 672 a day with both. Figure 10.2 shows where the aft and fore tangent points fall: they cover all latitudes, with 20.5 % of the aft events poleward of 60° and 33.9 % within 30° of the equator.

*Checks.* The simulation was run three ways so that the difference from the analytic count can be explained term by term (Table 10.1).

**Table 10.1** — Occultation counts per day, EOSAT-1 with 31 GPS satellites: simulation against the analytic model.

| Case | All settings | Aft settings, ±45° |
|---|---|---|
| Analytic, uniform sky | 437 | 309 |
| Analytic, actual 31 directions at the epoch | 457 | 305 |
| Simulation, GPS frozen and moved to 100× distance | 457 | 306 |
| Simulation, GPS frozen at true distance | 471 | not computed |
| Simulation, full (GPS moving) | 473 | 336 |

*[Source: `analysis/ch10_occultation_count.py`]*

With the GPS satellites frozen and moved far away, the simulation reproduces the analytic count for the same 31 directions to within one event, which validates the code and the derivation. The remaining differences come from the finite distance of the GPS satellites (parallax as EOSAT-1 moves around the Earth, +14 settings) and their own motion, which redistributes events in azimuth and adds about 10 % to the aft count. The uniform-sky formula is within 8 % of the full simulation for all settings and within 9 % for the aft settings: good enough for a trade study, while a requirement should rest on the simulation with the real almanac.

![Figure 10.2](figures/out/fig_P2_10_2_occ_tracks.png)

**Figure 10.2** — Tangent-point locations of one day of EOSAT-1 occultations: 336 aft settings and 336 fore risings within ±45° of the anti-velocity and velocity directions. Equirectangular axes; coastlines are not drawn. Computed by `analysis/ch10_occultation_count.py`.

### 10.2.4 Altitude, inclination and constellation size

The analytic count shows how the rate scales. $\sin\rho$ falls slowly with altitude while the number of orbits per day falls faster, so the count drops with height: for an aft ±45° antenna, the formula gives 321 settings per day at 400 km and 278 at 800 km (Problem 10.2). Inclination matters little to the count but much to the distribution: a polar or sun-synchronous orbit, like EOSAT-1's, spreads tangent points over all latitudes, whereas a low-inclination constellation concentrates them in the tropics. Adding other navigation constellations (Galileo, GLONASS, BeiDou) multiplies the count roughly in proportion to the number of transmitters tracked. A constellation designer who wants 10 000 GPS profiles per day from EOSAT-1-class receivers with fore and aft antennas needs 15 of them (Problem 10.4).

---

## 10.3 From phase to bending angle to refractivity

### 10.3.1 What is measured

The receiver measures the carrier phase of the occulted signal, typically at 50 Hz or faster. After removing the geometric range (from precise orbits of both satellites), the clocks and the ionosphere, what remains is the **excess phase** added by the neutral atmosphere, rising from zero above about 60 km to more than a kilometre at the surface. Its time derivative, the excess Doppler, is the quantity that leads to the bending angle.

### 10.3.2 Bending angle in geometric optics

In a spherically symmetric atmosphere a ray obeys Bouguer's rule, the spherical form of Snell's law:

$$n(r)\,r\,\sin\phi = a = \mathrm{constant}$$

where $\phi$ is the angle between the ray and the local radius and $a$ is the **impact parameter**. At the ray's lowest point (the tangent point, radius $r_t$) $\phi$ = 90°, so $a = n(r_t)\,r_t$. Because $n > 1$, the impact parameter exceeds the tangent radius: at the surface, with $N$ = 315, it is larger by 2.0 km. Integrating the ray curvature along the path gives the total bending

$$\alpha(a) = -2a\int_a^\infty \frac{d\ln n}{dx}\,\frac{dx}{\sqrt{x^2 - a^2}}$$

with $x = n(r)\,r$. The integrand is weighted towards $x$ just above $a$, so the bending is dominated by the atmosphere near the tangent point.

On the measurement side, the excess Doppler, together with the known positions and velocities of both satellites, fixes the direction of the ray at each end. Two angles at the ends, plus the two satellite radii, give both $\alpha$ and $a$ for each sample. A one-minute occultation yields a profile $\alpha(a)$ from the top of the atmosphere to the surface.

For an exponential atmosphere, $N(z) = N_0\,e^{-z/H}$, the integral has a useful first-order closed form when $x$ is approximated by $r$:

$$\alpha \approx 10^{-6}\,N(z)\,\sqrt{\frac{2\pi r}{H}}$$

It shows that the bending is proportional to the refractivity at the tangent point and scales with the square root of the Earth's radius over the scale height, which is the length of the ray path through the densest layer.

### 10.3.3 Abel inversion

The bending integral is an Abel transform, and it can be inverted exactly:

$$\ln n(x) = \frac{1}{\pi}\int_x^\infty \frac{\alpha(a)}{\sqrt{a^2 - x^2}}\,da$$

Given the measured $\alpha(a)$, this gives $n$ as a function of $x$; then $r = x/n$ gives the height. In practice the upper limit is a problem, because the measured bending above 60 km is buried in noise and residual ionospheric error, so it is replaced or blended with a climatological model (statistical optimisation) before inversion.

The forward and inverse transforms were coded in `analysis/ch10_abel_limb.py` for an exponential reference atmosphere with $N_0$ = 315 and $H$ = 7 km [ASSUMPTION: a reference shape chosen for illustration]. Both integrals have a square-root singularity at their lower limit; the substitution $x = \sqrt{a^2 + s^2}$ removes it, which is the step that makes a simple quadrature accurate. Table 10.2 and Figure 10.3 give the results.

**Table 10.2** — Bending angle of the exponential reference atmosphere and the first-order closed form.

| Tangent height (km) | Bending, numerical (deg) | Closed form (deg) | Difference |
|---|---|---|---|
| 0 | 1.565 | 1.365 | −13 % |
| 10 | 0.337 | 0.327 | −3 % |
| 20 | 0.079 | 0.0785 | −0.7 % |

*[Source: `analysis/ch10_abel_limb.py`]*

*Checks.* Two independent checks were made. The closed form agrees with the numerical bending within 3 % at 10 km and 0.7 % at 20 km; it underestimates by 13 % at the surface because it ignores the difference between $x$ and $r$, which matters when the refractivity gradient (45 N-units per km at the surface of this model) is a sizeable fraction of the critical value of about 157 N-units per km at which a ray would follow the Earth's curvature. The round trip (forward transform, then Abel inversion) recovers the refractivity at 1, 5, 10, 20 and 30 km with a largest error of 0.013 %.

![Figure 10.3](figures/out/fig_P2_10_3_bending.png)

**Figure 10.3** — Left: bending angle versus tangent height for the exponential reference atmosphere ($N_0$ = 315, $H$ = 7 km). Right: refractivity recovered by Abel inversion of that bending profile (dots) against the true profile (line); the largest difference is 0.013 %. Computed by `analysis/ch10_abel_limb.py`.

### 10.3.4 Resolution

Vertical resolution in geometric optics is limited by diffraction: the ray samples a Fresnel zone of diameter

$$D_F \approx 2\sqrt{\lambda L}$$

where $\lambda$ = 0.190 m is the L1 wavelength and $L$ the effective distance $L_R L_T/(L_R + L_T)$ between the tangent point and the two satellites. For EOSAT-1, $L_R$ = 2608 km to the receiver and $L_T$ = 25 784 km to the GPS satellite, so $L$ = 2368 km and $D_F$ = 1.34 km. Wave-optics processing (back-propagation, canonical transform methods) improves this to a few hundred metres in the lower troposphere. Along the ray, the atmosphere at height $\Delta z$ above the tangent point is crossed over a horizontal length of about $2\sqrt{2 R_E \Delta z}$; with $\Delta z = D_F$, that is 262 km. An RO profile is therefore a vertical profile with kilometre resolution of a horizontal average about 260 km long, which complements radiometers (Chapter 9) whose footprints are tens of kilometres across but whose weighting functions are several kilometres deep.

---

## 10.4 The GNSS signal

RO uses the signals that navigation satellites already broadcast. For GPS the essential parameters come from IS-GPS-200 [ISGPS200]:

- carriers at L1 = 1575.42 MHz and L2 = 1227.60 MHz, both derived from the satellite's atomic frequency standard;
- the C/A code at 1.023 Mchip/s on L1, with a 1 ms code period, and the encrypted P(Y) code on both frequencies (newer satellites add the civil L2C signal);
- a minimum received L1 C/A power of −158.5 dBW for a user with a 3 dBi linearly polarised antenna at elevations above 5°.

*[Source: ISGPS200]*

Two frequencies are needed because the ionosphere also bends the signal, with a refractivity proportional to electron density and inversely proportional to frequency squared. Combining the bending angles at L1 and L2 at the same impact parameter as $\alpha = (f_1^2\alpha_1 - f_2^2\alpha_2)/(f_1^2 - f_2^2)$ removes the first-order ionospheric term. RO receivers therefore track L2 (semi-codelessly on P(Y), or directly on L2C), and the ionospheric residual sets the upper limit of useful RO data near 40–60 km. D3, *Space Environment*, describes the ionosphere that this correction removes.

### 10.4.1 Link budget of a setting GPS signal

**Worked Example 10.2 — C/N₀ of a setting GPS L1 C/A signal at the limb.**

*Inputs.* Minimum received power −158.5 dBW for a 3 dBi linear antenna at 5° elevation (ISGPS200), taken as equivalent to 0 dBic for a circularly polarised antenna, since a linear antenna loses 3 dB on a circular signal. GPS semi-major axis 26 559.7 km; EOSAT-1 altitude 513.0 km and Earth radius 6371.0 km (`orbit.yaml`). Receiver system temperature 344.7 K, the H1 value of Chapter 2 (290 K antenna plus a 0.75 dB-noise-figure LNA), conservative for an antenna that sees half Earth and half space. Antenna gain towards the limb: 10 dBic for a dedicated aft array [ASSUMPTION]; −10 dBic for the existing zenith patch, which must look 112° from its boresight to see the limb [ASSUMPTION].

*Method.* Scale the published minimum by the ratio of path lengths, ground user at 5° elevation (25 235 km) to the limb ray (2608 + 25 784 = 28 392 km), which costs 1.02 dB. Both rays leave the GPS antenna about 13.8° off its boresight (13.83° for the ground user, 13.88° for the limb ray), so the transmit gain is the same. Then $C/N_0 = P_r + G_r - 10\log_{10}(kT_{sys})$, with $10\log_{10}(kT_{sys})$ = −203.2 dBW/Hz. Finally apply the defocusing loss of the atmosphere (Section 10.6.2) at each tangent height.

*Result.* The isotropic received power at the limb is −159.5 dBW. With the 10 dBic aft array, $C/N_0$ = 53.7 dB-Hz above the atmosphere, 48.7 dB-Hz at a 10 km tangent height and 44.5 dB-Hz at the surface. With the zenith patch, the same signal arrives at 33.7 dB-Hz above the atmosphere and 28.7 dB-Hz at 10 km.

*Checks.* The dB chain was repeated in linear units (power ratio over $kT_{sys}$), giving the same 53.7 dB-Hz. The ground-user minimum of −158.5 dBW with a 0 dBic antenna and the system temperature used here would give 44.7 dB-Hz, within the 35–50 dB-Hz range in which ordinary GPS receivers track; the limb figure differs from it by the antenna gain (+10 dB) and the path (−1.0 dB), as it should.

*Interpretation.* A dedicated array with 10 dBic towards the limb keeps the signal well above the threshold of a phase-locked loop (roughly 30–35 dB-Hz for the high-dynamic tracking that RO needs) down to the surface. The existing zenith patch does not: at 28.7 dB-Hz at 10 km, before multipath or tracking losses, the lower troposphere is out of reach. A 10 dBic array at L1 with 60 % aperture efficiency [ASSUMPTION] needs about 0.048 m², a square 0.22 m on a side.

---

## 10.5 Receiver and antenna design

### 10.5.1 Antennas

An RO antenna looks at the limb: in the orbit plane, aft for settings and forward for risings, and 22° below the local horizontal, where the limb lies from 513 km. It needs gain in elevation more than azimuth, because the tangent point sweeps vertically, so arrays of patches stacked vertically, giving a fan beam broad in azimuth and narrow in elevation, are the usual choice. Fore and aft antennas double the count; a third, zenith-pointing antenna serves precise orbit determination and provides reference satellites for clock differencing.

On EOSAT-1 the aft face is −X (the velocity direction is +X; `geometry.yaml`). It measures 226 × 366 mm, 0.083 m², and already carries 0.060 m² of body-mounted solar cells and the root of the UHF beacon dipole, which deploys along −X (`geometry.yaml`). A 0.22 m square array would displace most of the cells and sit in the near field of the deployed dipole. Its beam would also need a downward tilt of about 22°, by mechanical tilt or by phasing the elements. These are the accommodation conflicts that Chapter 3 taught a payload engineer to look for, and they would have to be resolved before RO could be added to this bus.

### 10.5.2 Tracking in the troposphere

Above about 10 km a conventional phase-locked loop tracks the occulted signal well. Lower down, two effects defeat it: the signal fades by defocusing and multipath, and its Doppler changes quickly and unpredictably as rays at different heights interfere. A closed loop that loses lock creates gaps and biases. **Open-loop tracking** solves this. The receiver predicts the signal's Doppler from a model of the atmosphere and the satellites' orbits, mixes the signal down with that prediction, and records the raw complex samples without trying to lock. The phase and amplitude are reconstructed on the ground, where wave-optics processing can separate multipath rays. COSMIC used open-loop tracking to reach the lower troposphere routinely [ANTHES2008]. Open-loop operation needs a navigation message model (to strip the data bits) or a second signal without data, and it raises the data volume from a few samples per second to 50–100 complex samples per second per channel.

### 10.5.3 Clocks

The excess phase is a small residual of a large range, and any receiver clock error over the minute of an occultation appears in it directly. An excess-phase error of 1 mm over 60 s requires a fractional frequency stability of

$$\sigma_y = \frac{1\ \mathrm{mm}}{c \times 60\ \mathrm{s}} = 5.6 \times 10^{-14}$$

which only an atomic standard would achieve. EOSAT-1's onboard clock is a TCXO with a nominal offset of 12 ppm (`subsystems/obdh.yaml`); left uncorrected, an offset of that size accumulates the equivalent of 216 km of range in 60 s. RO receivers therefore do not rely on their clocks. They remove the receiver clock by **single differencing** against a non-occulted reference GPS satellite tracked at the same time on the zenith antenna, and the transmitter clock either by double differencing against a ground station or, now that GPS clocks are good enough, by estimating it in precise orbit-and-clock products. The EOSAT-1 receiver's GPS discipline (`clock_gps_discipline: true` in `obdh.yaml`) steers the clock for timekeeping; it does not provide the short-term stability RO needs, and it does not have to, once differencing is used.

Table 10.3 sets the requirements of an RO receiver against EOSAT-1's GPS receiver as configured.

**Table 10.3** — RO receiver requirements against the EOSAT-1 GPS receiver as configured.

| Item | RO requirement | EOSAT-1 as configured | Gap |
|---|---|---|---|
| Limb antenna | ≥ 10 dBic, aft (and fore), tilted 22° below horizontal | Zenith antenna on +Z only | New antenna on −X; accommodation conflict with cells and UHF dipole |
| Frequencies | L1 + L2 (L2C or semi-codeless) | Not stated in configs | Confirm or replace receiver |
| Tracking | Open loop below ~10 km | Navigation tracking | Firmware change |
| Phase output rate | 50 Hz or more during occultation | Navigation solution at HK rate | Firmware and data path |
| Clock | Removed by differencing | 12 ppm TCXO, GPS-disciplined | Acceptable with differencing |
| Orbit knowledge | Velocity to ~0.1 mm/s for bending | Navigation-grade | Precise orbit determination on ground |

*[Source: EOSAT-1 column from `manual/02_aocs.md` and `subsystems/obdh.yaml`; requirement column from Sections 10.3–10.5]*

### 10.5.4 Export status of the receiver

A GNSS receiver for occultation or reflectometry is bought and shipped under export control, and the entry that catches it depends on its features. On the multilateral dual-use list that Canada implements as Group 1 of its Export Control List, satellite navigation receivers are listed when they have government-service decryption or adaptive (null-steering) antennas (item 1-7.A.5); a receiver without either may still be controlled as a component specially designed for a spacecraft, and a US-origin receiver carries its US classification with it (L1 Chapter 8, where Problem 8.1 works the case). Many commercial receivers stop reporting above a set speed and altitude; whether the model bought has such limits, and how their removal for orbital use affects its classification, is to be confirmed with the vendor. The payload engineer's task is to obtain the vendor's written classification and origin for the exact model and firmware before the order, and to pass them to the compliance office; the determination is not the engineer's to make. The notice in the front matter applies. Chapter 11's reflectometry receiver raises the same questions.

---

## 10.6 Errors and quality control

### 10.6.1 Ionosphere

The first-order ionospheric term is removed by the dual-frequency combination of Section 10.4. Residual higher-order terms and the different paths of L1 and L2 rays leave errors that grow with height, which is why RO data above about 40 km depend on a climatological starting profile for the Abel integral.

### 10.6.2 Defocusing

A refracting atmosphere spreads a bundle of rays more than vacuum would, because rays with lower tangent points are bent more. The resulting power loss, in geometric optics, is

$$\mu = \frac{1}{1 - L\,d\alpha/da}$$

where $L$ is the effective distance of Section 10.3.4. Since $\alpha$ grows downward, $d\alpha/da$ is negative and $\mu < 1$. For the reference atmosphere and EOSAT-1's geometry, `analysis/ch10_abel_limb.py` gives −1.67 dB at 20 km, −5.03 dB at 10 km, −7.91 dB at 5 km and −9.19 dB at the surface. These losses were applied in Worked Example 10.2.

### 10.6.3 Multipath and superrefraction

In the moist lower troposphere, sharp vertical gradients of humidity produce several rays arriving at the receiver at once. Geometric optics cannot separate them; wave-optics methods, using the open-loop samples, can. Where the refractivity gradient exceeds the critical value (about 157 N-units per km), as in strong inversions at the top of the marine boundary layer, a ray can be trapped (**ducting** or superrefraction). The Abel inversion is then non-unique and retrieves a refractivity that is biased low below the duct. Quality control flags such profiles.

### 10.6.4 Horizontal gradients

The Abel inversion assumes spherical symmetry over the 260 km ray path. Weather fronts and the land–sea boundary violate it. Assimilating bending angle with a two-dimensional observation operator reduces the error, and this is one reason weather centres prefer bending angles to retrieved refractivity.

Table 10.4 collects the error sources of this section with their mitigations.

**Table 10.4** — RO error sources and mitigations.

| Error source | Where it dominates | Mitigation |
|---|---|---|
| Ionosphere (first order) | Above 30 km | L1/L2 bending-angle combination |
| Ionosphere residual, noise | Above 40–60 km | Statistical optimisation with climatology |
| Receiver clock | All heights | Single differencing with a reference satellite |
| Orbit velocity error | All heights | Precise orbit determination of both satellites |
| Defocusing, loss of lock | Below 10 km | High-gain limb antenna; open-loop tracking |
| Multipath | Below 5 km, moist air | Wave-optics processing of open-loop data |
| Superrefraction | Boundary-layer inversions | Quality flags; bending-angle assimilation |
| Horizontal gradients | Fronts, coasts | Two-dimensional observation operators |

---

## 10.7 Constellations: COSMIC and commercial CubeSats

The FORMOSAT-3/COSMIC mission, a Taiwan–United States collaboration, launched six microsatellites in April 2006 and dispersed them into final orbits near 800 km, each carrying a GPS RO receiver that used open-loop tracking to reach into the atmospheric boundary layer [ANTHES2008]. Its early results showed that a constellation could provide about 2000 profiles a day, distributed globally, with accuracy and vertical resolution that improved weather forecasts measurably. COSMIC established RO as an operational observation and set the template that later missions followed: small satellites, several of them, each with a receiver of a few watts and kilograms.

Commercial operators now fly RO receivers on CubeSats and sell the profiles to weather agencies. The physics and the geometry of this chapter apply to them unchanged; their advantage is the number of receivers. No open technical paper on a commercial CubeSat RO receiver was verified for this edition, so none is described in detail here.

*[Source: ANTHES2008 for COSMIC; NASA-SOA2026, Chapter 9, for the small-satellite radio context]*

---

## 10.8 What-if: RO from EOSAT-1's GPS receiver

Putting the chapter together for EOSAT-1:

- **Count.** With one aft antenna, EOSAT-1 would collect 336 setting occultations a day from GPS alone (Worked Example 10.1), spread over all latitudes; with a fore antenna, 672.
- **Signal.** A 10 dBic aft array keeps C/N₀ above 44 dB-Hz down to the surface (Worked Example 10.2). The existing zenith patch delivers 28.7 dB-Hz at a 10 km tangent height and cannot sound the lower troposphere.
- **Accommodation.** The array needs about 0.22 × 0.22 m on the −X face, which carries 0.060 m² of solar cells and the UHF dipole root. Either cells or the dipole must move, or the array must shrink and accept less gain and fewer low-altitude profiles.
- **Receiver.** Dual frequency, open-loop tracking and 50 Hz phase output are firmware and hardware features that a navigation receiver may lack (Table 10.3). The 12 ppm clock is acceptable once single differencing against a zenith reference is used.
- **Data.** At 50 complex samples per second per channel, with two frequencies, 16-bit I and Q and about 120 s per event, one occultation is 48 kB (50 × 2 × 4 bytes × 120 s), and 336 a day are 16.1 MB. That is 35 % of the EOSAT-1 LOW-rate daily downlink capacity of 46.4 MB (Chapter 5, H5), so RO data would need HIGH passes or onboard compression.

The verdict is that EOSAT-1 could host RO as a secondary payload if the −X face were redesigned and the receiver replaced or upgraded. It is a cheaper addition than the radiometer of Chapter 9 in mass and power, but a more intrusive one in face area.

### 10.8.1 Verification

Table 10.5 lists how each property of an RO payload on EOSAT-1 would be verified.

**Table 10.5** — Verification of an RO what-if payload.

| Requirement | Method | How |
|---|---|---|
| Limb antenna gain and pattern | Test | Antenna range measurement of the array on a −X face mock-up including the dipole |
| Open-loop tracking to 30 dB-Hz with RO dynamics | Test | GNSS signal simulator scripted with a forward-modelled occultation (bending, defocusing, excess Doppler) |
| Excess-phase noise | Test and analysis | Zero-baseline test with a reference receiver; Allan deviation of the clock after differencing |
| Occultation count | Analysis | Simulation as in Worked Example 10.1 with the real GNSS almanac |
| End-to-end retrieval | Analysis, then in-orbit validation | Collocation with radiosondes and weather-model fields during commissioning |

The signal-simulator test is the key one: it is the only ground test that exercises the receiver with a realistic occultation, and its script comes from the same forward model that `analysis/ch10_abel_limb.py` implements.

---

## Summary

Radio occultation recovers atmospheric refractivity from the bending of GNSS signals that graze the limb. The bending follows from Bouguer's rule as an Abel transform of the refractive-index gradient, and the Abel inversion recovers refractivity; a round trip on an exponential atmosphere reproduces it to 0.013 %. EOSAT-1 at 513 km sees the limb 22.26° below its horizon and, with 31 GPS satellites, collects 336 aft settings per day within ±45° of the anti-velocity direction; an analytic count from $N\,n\sin\rho\sin 45°$ gives 309, and the code reproduces the analytic result exactly when the GPS satellites are frozen at infinity. Vertical resolution is about 1.3 km (the Fresnel zone) and horizontal averaging about 260 km. A setting L1 C/A signal arrives at 53.7 dB-Hz above the atmosphere with a 10 dBic limb antenna, falling by 5 to 9 dB through defocusing in the troposphere; EOSAT-1's zenith patch would be 20 dB weaker. The receiver clock is removed by differencing, so a TCXO suffices, but a dedicated limb antenna, dual-frequency open-loop tracking and a face on which to mount them are the price of adding RO to the bus.

---

## Problems

**10.1** Using the exponential reference atmosphere ($N_0$ = 315, $H$ = 7 km) and the first-order closed form, estimate the bending angle at a 10 km tangent height. Compare with the numerical value of Table 10.2 and explain the sign of the difference.
*Answer:* 0.327° by the closed form, 0.337° numerically; the closed form ignores $x \ne r$ and slightly underestimates.

**10.2** Use the analytic formula to estimate aft (±45°) settings per day for a receiver at 400 km and at 800 km with 31 GPS satellites. Which altitude gives more occultations, and why?
*Answer:* 321 at 400 km, 278 at 800 km. The lower orbit makes more orbits per day; the slightly larger Earth disk at low altitude adds a little more.

**10.3** What fractional frequency stability is needed to keep the clock contribution to excess phase below 1 mm over a 60 s occultation? Why does a 12 ppm TCXO not make RO impossible?
*Answer:* $5.6 \times 10^{-14}$. The receiver clock is removed by single differencing with a reference satellite, so its stability does not enter the measurement directly.

**10.4** How many EOSAT-1-class receivers, each with fore and aft antennas collecting 672 GPS occultations per day, are needed for 10 000 profiles per day?
*Answer:* 15.

**10.5** Compute the Fresnel-zone diameter for an RO receiver at 800 km (tangent at the surface, $R_E$ = 6371 km, GPS at 26 559.7 km) at L1 and at L2 (λ = 0.244 m).
*Answer:* $L_R$ = 3291 km, $L_T$ = 25 784 km, $L$ = 2919 km; $D_F$ = 1.49 km at L1 and 1.69 km at L2.

**10.6** In Worked Example 10.2, how much limb gain would the receiver need to keep C/N₀ at 35 dB-Hz at the surface?
*Answer:* 44.5 dB-Hz with 10 dBic, so 0.5 dBic would suffice in clear geometric optics; in practice multipath and tracking margins of 5–10 dB push the requirement back towards 10 dBic.

**10.7** The aft face of EOSAT-1 is 0.226 × 0.366 m. What fraction of it would a 10 dBic L1 array (60 % efficiency) occupy, and what else is on that face?
*Answer:* 0.048 m² of 0.083 m², 58 %; 0.060 m² of body solar cells and the root of the UHF dipole.

**10.8** Explain, with the geometry of Section 10.2.2, why a setting occultation of a GPS satellite lying exactly in the receiver's orbit plane occurs directly behind the receiver, and why satellites near $|\beta| = \rho$ produce occultations at large azimuth with long, oblique tangent-point tracks.
*Answer:* $\sin\psi = \sin\beta/\sin\rho$ gives ψ = 0 for β = 0 and ψ → 90° as |β| → ρ; at large azimuth the limb moves almost parallel to the line of sight, so the tangent point drifts horizontally as it descends.

---

## Further reading

- E. R. Kursinski et al., "Observing Earth's atmosphere with radio occultation measurements using the Global Positioning System", *J. Geophys. Res.*, 1997 (open status to be confirmed).
- R. A. Anthes et al., "The COSMIC/FORMOSAT-3 Mission: Early Results", *Bull. Amer. Meteor. Soc.*, 2008.
- IS-GPS-200N (free): the GPS signal-in-space definition.

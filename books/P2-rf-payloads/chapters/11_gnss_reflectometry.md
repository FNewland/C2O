# Chapter 11 — GNSS Reflectometry

> **Recommended background.** Chapter 2 (noise, C/N, coherent and incoherent integration), Chapter 10 (GNSS signals and the constellation geometry used here). The CYGNSS overview by Ruf and colleagues in the *Bulletin of the American Meteorological Society* (open) is the mission case study. The radar equation is developed for monostatic SAR in Chapter 12; this chapter meets its bistatic form first.

Chapter 10 used GNSS signals that pass through the Earth's limb. This chapter uses the ones that bounce off its surface. A GPS satellite illuminates half the Earth continuously with a known, precisely timed signal. Some of that energy is reflected from the ocean, from wet soil and from sea ice towards space, and a receiver in low orbit with a downward-looking antenna can pick it up. The reflected signal is weak and spread out in delay and Doppler by the roughness of the surface, but the spreading itself is the measurement: a rough, wind-blown sea scatters the signal over a wide area, a calm sea or smooth ice reflects it almost like a mirror. **GNSS reflectometry (GNSS-R)** measures that spreading and turns it into wind speed, soil moisture or ice extent.

GNSS-R is a bistatic radar whose transmitter somebody else has paid for. The payload is a receiver, a nadir antenna and a zenith antenna for the direct signal, and it draws a few watts. It has therefore flown on small satellites from the beginning, and NASA's CYGNSS mission put eight wind-measuring observatories into a single orbital plane [RUF2016].

The EOSAT-1 worked examples compute the specular points under the satellite for one orbit and the signal-to-noise ratio of an ocean reflection with a nadir patch, using a delay-Doppler model coded from first principles. GNSS-R on EOSAT-1 is a what-if; the baseline is unchanged.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write the bistatic radar equation for a GNSS reflection and locate the specular point for a given transmitter and receiver.
2. Explain the delay-Doppler map (DDM), relate its shape to surface roughness and wind speed, and compute iso-delay and iso-Doppler contours.
3. Budget a GNSS-R receiver: nadir antenna gain, coherent and incoherent integration, and the resulting SNR.
4. Compare flown missions (TDS-1, CYGNSS) and assess a 6U implementation, including its antenna and data volume.

---

## 11.1 Signals of opportunity as a bistatic radar

A monostatic radar (Chapter 12) transmits and receives at the same place and measures backscatter. A bistatic radar separates the two. In GNSS-R the transmitter is a navigation satellite 20 200 km above the Earth, the receiver a satellite a few hundred kilometres up, and the scattering happens near the point on the surface where the angle of incidence equals the angle of reflection: the **specular point**. Over the ocean, scattering is concentrated near that point because the sea surface is made of facets tilted by waves, and only facets tilted to reflect the signal from transmitter to receiver contribute. The rougher the sea, the more tilted facets there are, and the larger the patch of surface that scatters towards the receiver.

Three properties of GNSS signals make this work.

1. The signal is a known pseudorandom code. Correlating the reflected signal with a local replica gives processing gain (a 1 ms C/A code period gives 30 dB of despreading over the 1.023 MHz chip rate) and resolves the reflection in delay with a resolution of one chip, 293 m of path.
2. The direct signal, received on a zenith antenna, provides the timing and Doppler references. The receiver predicts where the reflection will appear in delay and Doppler and searches only there.
3. The transmitters are many and global. With 31 GPS satellites, a receiver sees several specular points at once, and with Galileo and BeiDou added, more.

The signal is weak. IS-GPS-200 guarantees only −158.5 dBW at the Earth's surface for a 3 dBi linear antenna above 5° elevation [ISGPS200], about −158.5 dBW into a 0 dBic circular antenna. After scattering, the reflection arriving at the receiver is weaker still and spread over many delay and Doppler cells, so GNSS-R lives on integration: coherent over a millisecond or so, then incoherent averaging of many looks.

---

## 11.2 Specular geometry and the glistening zone

### 11.2.1 Finding the specular point

For a spherical Earth the specular point lies in the plane containing the transmitter, the receiver and the Earth's centre. By Fermat's principle it is the point on the surface that minimises the total path from transmitter to receiver. `analysis/ch11_gnssr.py` finds it by a one-dimensional bounded minimisation along the great circle in that plane, then checks that the incidence angles measured from the local normal towards transmitter and receiver are equal. Over one EOSAT-1 orbit the largest difference between the two angles was 0.0003°. A second check places a GPS satellite directly above EOSAT-1, where the specular point must be the sub-satellite point; the solver returns a point 0.02 m away.

For a transmitter far away compared with the receiver's altitude, the specular point at incidence angle $\theta_i$ lies at an off-nadir angle $\eta$ seen from the receiver and an Earth central angle $\gamma$ from the sub-satellite point, given by

$$\sin\eta = \frac{R_E}{R_E + h}\sin\theta_i, \qquad \gamma = \theta_i - \eta$$

At 513 km a specular point at 30° incidence lies 271 km from the sub-satellite point (27.6° off nadir), at 45° 459 km (40.9°), and at 60° 748 km (53.3°).

### 11.2.2 How many specular points?

**Worked Example 11.1 — Specular points under EOSAT-1 over one orbit.**

*Inputs.* EOSAT-1 TLE (`orbit.yaml`), propagated with SGP4 from the epoch for one orbital period (5669 s), step 10 s. The 31-satellite nominal GPS constellation of Chapter 10 [ASSUMPTION]. Spherical Earth, 6371.0 km.

*Method.* For every time step and every GPS satellite, find the specular point; keep it if the incidence angle is below 90° on both legs (the transmitter and the receiver are both above the local horizon at the specular point). Count those with incidence below 30°, 45° and 60°, which correspond to the half-power region of nadir antennas of increasing beamwidth.

*Result.* On average 1.51 specular points have incidence below 30°, 3.34 below 45° (never fewer than 2 or more than 5) and 6.39 below 60°. Figure 11.1 shows the tracks of the points below 45° for one orbit: two to five parallel tracks within about 460 km either side of the ground track.

*Check.* An analytic estimate follows from the geometry. A GPS satellite whose zenith angle at the specular point is $\theta$ lies at a geocentric angle $\psi = \theta - \arcsin(R_E\sin\theta/a_{GPS})$ from it, and the specular point lies at $\gamma(\theta)$ from the sub-satellite point. A specular point with incidence below $\theta$ therefore needs a GPS satellite within the geocentric cap of half-angle $\gamma + \psi$ about the receiver's zenith, which holds a fraction $(1-\cos(\gamma+\psi))/2$ of a uniformly spread constellation. The estimates are 1.52, 3.52 and 6.55 for 30°, 45° and 60°, within 5 % of the simulation.

![Figure 11.1](figures/out/fig_P2_11_1_specular_tracks.png)

**Figure 11.1** — Specular-point tracks with incidence below 45° (coloured by incidence) under EOSAT-1 for one orbit from the TLE epoch, with the sub-satellite track (grey). Equirectangular axes; coastlines are not drawn. Computed by `analysis/ch11_gnssr.py`.

### 11.2.3 Iso-delay and iso-Doppler contours

Points on the surface away from the specular point add path length. The locus of equal extra path is an **iso-delay** contour. For the simplest geometry, a transmitter at the zenith of the specular point (a plane wave arriving vertically) and a receiver at height $h$ above it, the extra path at horizontal distance $s$ is $\delta = \sqrt{s^2 + h^2} - h$, so the contour at delay $\delta$ is a circle of radius

$$s = \sqrt{2h\delta + \delta^2}$$

At one chip (293 m) and 513 km, $s$ = 17.34 km on a flat Earth. On a spherical Earth the surface curves away, adding path on both legs, and the one-chip contour shrinks to 16.09 km, enclosing 814 km². At oblique incidence the circles stretch into ellipses with semi-axes $s/\cos\theta_i$ along the scattering plane and $s$ across it: 20.0 × 17.3 km at 30° and 34.7 × 17.3 km at 60°.

The receiver's motion adds a Doppler shift that varies across the surface. For a receiver moving horizontally at speed $v$ along $x$ at height $h$, the Doppler of a point at $(x, y)$, relative to the specular point, is

$$f_D = \frac{v}{\lambda}\,\frac{x}{\sqrt{x^2 + y^2 + h^2}}$$

so **iso-Doppler** lines are nearly straight across track near the specular point. Each iso-delay circle crosses each iso-Doppler line twice, once on each side of the along-track axis. A delay-Doppler cell therefore corresponds to two patches of surface, the classic delay-Doppler ambiguity of GNSS-R. Figure 11.2 shows both families for EOSAT-1.

![Figure 11.2](figures/out/fig_P2_11_2_specular_geometry.png)

**Figure 11.2** — Left: bistatic geometry of a GNSS reflection (schematic). Right: iso-delay circles (solid, labelled in C/A chips) and iso-Doppler lines (dashed, Hz) around the specular point for EOSAT-1 at 513 km and 7.616 km/s, nadir geometry, L1. Computed from the expressions of Section 11.2.3.

### 11.2.4 The glistening zone

The **glistening zone** is the area from which significant power is scattered towards the receiver. For a sea surface with Gaussian-distributed slopes of mean square value $mss$, a facet at horizontal distance $s$ from the specular point must be tilted by about $s/2h$ to reflect towards the receiver (in the nadir geometry). The scattered power falls by $1/e$ when that tilt squared equals $mss$, which gives a glistening-zone radius of

$$s_{1/e} = 2h\sqrt{mss}$$

For $mss$ = 0.02 [ASSUMPTION, a moderate wind] and 513 km, $s_{1/e}$ = 145 km. The glistening zone is much larger than the first-chip iso-delay circle, so the delay and Doppler processing, more than the antenna beam, sets the spatial resolution of the measurement.

---

## 11.3 The bistatic radar equation and the delay-Doppler map

### 11.3.1 The bistatic radar equation

For a transmitter of EIRP $P_tG_t$, a surface element of area $dA$ with bistatic normalised radar cross-section $\sigma^0$, at distances $R_t$ from the transmitter and $R_r$ from the receiver, the power collected by a receiving antenna of gain $G_r$ is

$$dP_r = \frac{P_t G_t\,\lambda^2\,G_r\,\sigma^0\,dA}{(4\pi)^3 R_t^2 R_r^2}$$

This is the bistatic radar equation. Because the GPS signal specification gives the power arriving at the surface rather than the EIRP, it is convenient to substitute the power $P_{inc}$ that a 0 dBic antenna would receive at the scattering point, $P_{inc} = P_tG_t\lambda^2/((4\pi)^2R_t^2)$:

$$dP_r = P_{inc}\,G_r\,\frac{\sigma^0\,dA}{4\pi R_r^2}$$

With $P_{inc}$ = −158.5 dBW, the equivalent GPS EIRP towards a zenith specular point (range 20 189 km) is 24.0 dBW.

### 11.3.2 Scattering from the sea in geometric optics

In the geometric-optics limit, which holds for L-band scattering from a wind-roughened sea, $\sigma^0$ is set by the probability density of facets with the right slope. With $\mathbf{q}$ the scattering vector (the difference between the unit vectors of the scattered and incident directions) and an isotropic Gaussian slope distribution,

$$\sigma^0 = |\mathcal{R}|^2\,\frac{|\mathbf{q}|^4}{q_z^4}\,\frac{1}{mss}\,\exp\left(-\frac{q_x^2 + q_y^2}{q_z^2\,mss}\right)$$

where $|\mathcal{R}|^2$ is the Fresnel power reflectivity for the left-hand circular component (GPS transmits right-hand circular; reflection near normal incidence reverses it). At the specular point $q_x = q_y = 0$ and $\sigma^0 = |\mathcal{R}|^2/mss$: a calm sea (small $mss$) has a high, narrow peak; a rough sea a lower, broader one. Wind speed enters through $mss$, which grows with wind. Empirical relations between the two, and the more complete Zavorotny–Voronovich model on which GNSS-R processing is built, are given in the tutorial of Zavorotny and colleagues [ZAVOROTNY2014, further reading].

A useful limiting case checks the model. Integrated over the whole glistening zone, the scattered power from a rough sea should equal the power a flat mirror of the same reflectivity would return, $P_{inc}\,G_r\,|\mathcal{R}|^2$, because roughness redistributes the energy without absorbing it (for small slopes). With $|\mathcal{R}|^2$ = 0.65 [ASSUMPTION] and $G_r$ = 6 dBi the mirror value is −154.37 dBW; summing the model over a 1200 km square gives −154.19 dBW, within 0.18 dB (the difference is the $|\mathbf{q}|^4/q_z^4$ factor, slightly above one off-specular).

### 11.3.3 The delay-Doppler map

The receiver correlates the reflected signal with replicas shifted in delay $\tau$ and frequency $f$. The power in the correlator at $(\tau, f)$ is the surface integral of the bistatic equation weighted by the code's autocorrelation in delay and by the coherent-integration filter in Doppler:

$$P(\tau, f) = \int P_{inc}\,G_r\,\frac{\sigma^0}{4\pi R_r^2}\,\Lambda^2(\tau - \tau_{xy})\,\mathrm{sinc}^2\!\left((f - f_{xy})\,T_{coh}\right)dA$$

Here $\Lambda$ is the triangular autocorrelation function of the C/A code (one chip wide on each side), $T_{coh}$ the coherent integration time, and $\tau_{xy}$, $f_{xy}$ the delay and Doppler of the surface point. The result, computed over a grid of delays and Doppler shifts, is the **delay-Doppler map**. Its characteristic horseshoe shape comes from the geometry of Figure 11.2: as delay increases, the iso-delay circle widens and intersects a widening range of iso-Doppler lines.

---

## 11.4 Retrieval: wind speed, soil moisture and ice

Over the ocean, the DDM's peak and the slope of its leading edge both decrease as wind speed rises, because a rougher sea spreads the power over more delay-Doppler cells. Operational retrievals compute observables from a small region of the DDM around the specular point (the DDM average and the leading-edge slope), correct them for geometry, antenna gain and transmitter power, and map them to wind speed with a geophysical model function trained on matched reference winds. CYGNSS requires a wind-speed error of 2 m/s or 10 % of the wind speed, whichever is greater, over a 25 × 25 km region centred on the specular point [RUF2016].

The sensitivity is visible in the model of this chapter. Reducing $mss$ from 0.03 to 0.01, roughly from a strong to a light wind, raises the peak DDM power by 4.7 dB (Section 11.7). The response flattens at high winds, where $mss$ grows slowly; GPS retrievals have been shown to respond well up to about 40 m/s, and CYGNSS extended its algorithm to higher winds with simulations [RUF2016].

Over land, smooth wet soil reflects coherently, like a mirror, and the reflected power depends on the soil's dielectric constant and therefore on its moisture. The footprint of a coherent reflection is the first Fresnel zone, a few hundred metres across, far finer than the incoherent glistening zone. Sea ice is also smoother and more reflective than open water, so the transition from incoherent to coherent reflection marks the ice edge. TechDemoSat-1 recorded both kinds of land and ice reflection [UNWIN2016].

*[Source: RUF2016 for CYGNSS retrieval; UNWIN2016, Sections VII–VIII, for land and ice reflections; ZAVOROTNY2014 as further reading on applications]*

---

## 11.5 Receiver and antennas

A GNSS-R instrument, called a **delay-Doppler mapping instrument (DDMI)** on CYGNSS, has three parts.

- **A zenith antenna and navigation receiver** track the direct signals, solve for position, velocity and time, and predict where each reflection will appear. EOSAT-1 already has this function, with its GPS receiver and zenith antenna on +Z (`manual/02_aocs.md`).
- **One or more nadir antennas**, left-hand circularly polarised, collect the reflections. Gain is the main design lever, because the signal is weak and the instrument has no transmitter to turn up. CYGNSS carries two high-gain nadir antennas; its receiver antenna gain is quoted as 14 dBi, against 11.8 dBi for the earlier UK-DMC experiment [RUF2016].
- **A processor** that, for each tracked reflection, correlates the nadir-antenna samples with delayed and frequency-shifted code replicas, integrates coherently for about 1 ms, then sums the squared outputs incoherently over a longer period. CYGNSS's DDMI selects four specular points at a time in the highest-gain region of its nadir antennas and produces DDMs integrated for 1 s [RUF2016].

The coherent integration time is limited by the surface: the reflected signal decorrelates as the receiver moves and the sea surface changes, typically over a millisecond or so for ocean scattering at orbital speeds. Beyond that, incoherent averaging of $N$ looks improves the detectability of the signal by $\sqrt{N}$ in power terms, so 1000 looks of 1 ms each (1 s) gain 15 dB. Longer incoherent integration smears the measurement along track, because the specular point moves at about 6–7 km/s over the ground.

### 11.5.1 Calibrating the delay-Doppler map

A DDM leaves the instrument in counts. Turning it into the scattering cross-section that the retrieval needs takes two steps, and each brings its own errors.

The first step converts counts to watts. The bins at delays ahead of the specular point, where no reflected energy can arrive, contain only noise, so their average gives the noise power $kT_{sys}/T_{coh}$ in counts on every DDM. If the system temperature is known (from a ground calibration of the receiver against loads at known temperatures, repeated in orbit by switching the input to an internal load), the noise floor fixes the scale. The signal power in any bin is then the bin's counts minus the noise floor, multiplied by the scale. The same idea, using a known noise source as the power reference, is the two-point calibration of a radiometer in Chapter 9.

The second step inverts the bistatic radar equation. Every term in it except $\sigma^0$ must be known: the incident power at the surface (from the GPS satellite's transmitted power and antenna pattern, which differ between satellite blocks and are not given by the specification beyond its minimum), the receive antenna's gain in the direction of the specular point, both ranges, and the effective scattering area of each delay-Doppler bin. The ranges and areas come from orbit geometry and are known to fractions of a percent. The two antenna terms are the hard ones. An error of 1 dB in either goes straight into $\sigma^0$.

How much does that matter? In the model of Section 11.7 the DDM peak changes by 4.7 dB as $mss$ goes from 0.01 to 0.03, so a 1 dB calibration error corresponds to an $mss$ error of about 0.004, a fifth of the 0.02 being measured. Calibration of the transmit power and of the nadir antenna pattern therefore sets the floor of the wind-speed error, which is why GNSS-R teams measure the nadir antenna on a range with the spacecraft structure around it, monitor the direct signal of each GPS satellite on the zenith antenna to track its power, and validate the result against independent winds over the ocean.

Table 11.1 lists the main terms and how each is calibrated.

**Table 11.1** — Main terms in the calibration of a GNSS-R DDM.

| Term | How it is known | Effect of an error |
|---|---|---|
| Receiver system temperature | Ground calibration, in-orbit internal load | Scales every bin |
| GPS transmitted power and pattern | Direct-signal monitoring on the zenith antenna; published satellite data | Scales σ⁰ per transmitter |
| Nadir antenna gain towards the specular point | Antenna range measurement on a structural mock-up | Scales σ⁰, varies with incidence |
| Ranges and scattering areas | Orbit determination and geometry | Small |
| Geophysical model function | Matched reference winds | Biases the wind retrieval |

---

## 11.6 Missions: TDS-1 and CYGNSS

The UK's TechDemoSat-1, launched in July 2014, carried the SGR-ReSI GNSS-R receiver and returned ocean DDMs that demonstrated wind sensing from a small receiver and stimulated work on sea-ice and land applications. Its early operations, including wind retrievals validated against a scatterometer, are described by Unwin and colleagues [UNWIN2016].

CYGNSS (Cyclone Global Navigation Satellite System) is eight observatories evenly spaced in one orbital plane at 510 km and 35° inclination [RUF2016]. The low inclination concentrates coverage between about ±38° latitude, where tropical cyclones form and intensify, and the eight observatories give a median revisit time of 2.8 hours (mean 7.2 hours) over that zone. Each observatory carries a DDMI with a zenith antenna and two nadir antennas and tracks four specular points, so the constellation samples 32 points at a time. L-band penetrates heavy rain, which is why the mission can measure winds inside the inner core of a storm, where optical and higher-frequency instruments are blind.

*[Source: RUF2016]*

CYGNSS and TROPICS (Chapter 9) follow the same logic: many small, simple instruments in a low-inclination orbit to sample fast-changing tropical weather often, accepting lower per-instrument performance than a single large satellite. EOSAT-1's sun-synchronous orbit gives the opposite distribution: global coverage including the poles, once or twice a day at each place, useful for sea ice and high-latitude winds but not for following a tropical storm hour by hour.

---

## 11.7 What-if: GNSS-R on EOSAT-1

### 11.7.1 Signal-to-noise ratio

**Worked Example 11.2 — SNR of an ocean specular reflection seen by EOSAT-1.**

*Inputs.* Altitude 513.0 km (`orbit.yaml`); orbital speed 7.616 km/s from the TLE mean motion. Incident power at the surface −158.5 dBW into 0 dBic (ISGPS200 minimum, conservative). Nadir patch gain 6 dBi [ASSUMPTION]. LHCP sea-surface reflectivity $|\mathcal{R}|^2$ = 0.65 [ASSUMPTION]. Mean square slope 0.02 [ASSUMPTION; 0.01 and 0.03 as sensitivity cases]. System temperature 344.7 K (the H1 front end of Chapter 2). Coherent integration 1 ms; incoherent averaging of 1000 looks, the 1 s of CYGNSS [RUF2016]. Nadir geometry (specular point at the sub-satellite point).

*Method.* The DDM integral of Section 11.3.3 evaluated on a 0.5 km grid over ±90 km of surface, with delay bins of 0.25 chip from −1 to +6 chips and Doppler bins of 250 Hz over ±5 kHz, in `analysis/ch11_gnssr.py`. Noise per correlator output after 1 ms coherent integration is $kT_{sys}/T_{coh}$, −173.2 dBW. The incoherent gain is $\sqrt{1000}$, 15 dB.

*Result.* The DDM peaks at a delay of 0.25 chip and zero Doppler with −178.8 dBW, an SNR of −5.6 dB per 1 ms look and 9.4 dB after 1 s of incoherent averaging. Figure 11.3 shows the map. With $mss$ = 0.01 the 1 ms peak SNR rises to −2.6 dB; with 0.03 it falls to −7.3 dB.

*Checks.*
1. *Energy.* The total scattered power over a 1200 km square agrees with the flat-mirror limit within 0.18 dB (Section 11.3.2).
2. *Scaling to CYGNSS.* Rerunning the model with 14 dBi at 510 km raises the 1 ms peak SNR to +2.4 dB, 8.0 dB above EOSAT-1's: 8 dB from antenna gain and a few hundredths of a decibel from the 3 km lower orbit, as expected.
3. *Peak position.* The peak sits a quarter-chip after the specular delay because the surface contributes only at delays at or after the specular point; the triangular autocorrelation, convolved with that one-sided distribution, peaks slightly late. Operational processors use the same fact when they track the leading edge.

![Figure 11.3](figures/out/fig_P2_11_3_ddm.png)

**Figure 11.3** — Simulated delay-Doppler map of an ocean reflection seen by EOSAT-1 at 513 km (nadir geometry, $mss$ = 0.02, 6 dBi nadir patch, 1 ms coherent integration), as SNR per 1 ms look. The peak is −5.6 dB; 1000 incoherent looks raise it to 9.4 dB. Computed by `analysis/ch11_gnssr.py`.

### 11.7.2 Altitude

Does a higher orbit help or hurt? The area inside a fixed delay contour grows in proportion to $h$ (from $s^2 \approx 2h\delta$), while the bistatic equation divides by $R_r^2 \approx h^2$, so the power inside a delay cell falls as $1/h$. Moving from 513 to 800 km should therefore cost $10\log_{10}(513/800)$ = −1.93 dB, and the model's delay-waveform peak (all Doppler summed) falls by 1.91 dB. The DDM peak bin falls by only 1.10 dB, because at the higher altitude the Doppler gradient across the surface is gentler and more of the first-chip area fits inside the 1 kHz Doppler filter of 1 ms coherent integration. The difference between the two is a reminder that the processing, as well as the geometry, sets what the instrument sees.

### 11.7.3 Antenna accommodation

The 6 dBi assumption is where the what-if meets the bus. With 60 % aperture efficiency [ASSUMPTION], 6 dBi at L1 needs an effective area of 0.019 m², 85 % of EOSAT-1's 100 × 226 mm nadir face, which already carries the imager aperture, its radiator and the nadir S-band patch (`geometry.yaml`). A 6 dBi antenna therefore does not fit beside the imager. A smaller patch of about 3 dBic would fit and would cost 3 dB of SNR (6.4 dB after 1 s instead of 9.4 dB, scaling directly with gain), still detectable but noisier as a wind estimate. A dedicated GNSS-R mission would make the nadir face the antenna, as CYGNSS does.

### 11.7.4 Data volume

A DDM of 17 delay by 11 Doppler bins stored as 4-byte values, for four specular points every second [ASSUMPTION], is 2992 bytes per second, or 258.5 MB per day. That is 132 % of the 196.4 MB per day that EOSAT-1's HIGH passes can carry for a payload once framing, housekeeping and the 10° HIGH policy are counted (Chapter 5, Worked Example 5.1), and more than eight times the corresponding LOW-rate capacity of 30.9 MB; even against the 370.8 MB upper bound of NUMBERS H5 it would take 70 %. Sending only the retrieval observables (8 bytes per specular point per second) would reduce the volume to 2.8 MB per day, and a compromise (full DDMs over selected regions, observables elsewhere) would sit between. This is the same decision Chapter 5 posed for AIS: process on board and send the product, or send raw data and process on the ground.

### 11.7.5 Verdict

GNSS-R on EOSAT-1 is feasible as a secondary payload if the existing GPS receiver can be extended to a DDMI (or a second receiver added) and if the nadir face can spare room for a low-gain patch. The SNR with a 3 dBic patch, about 6 dB after 1 s, supports wind and sea-ice products at reduced quality. The sun-synchronous orbit makes it a polar and global sampler, suited to sea ice and high-latitude winds, and a poor choice for tropical cyclones. Data volume pushes the design towards onboard computation of observables.

Table 11.2 lists how the what-if payload would be verified.

**Table 11.2** — Verification of a GNSS-R what-if payload.

| Requirement | Method | How |
|---|---|---|
| Nadir antenna gain and LHCP purity | Test | Antenna range on a −Z face mock-up with the imager baffle |
| DDM generation | Test | GNSS signal simulator with a scripted reflected channel (delay-Doppler spread from the model of this chapter) |
| Noise floor and SNR | Test and analysis | Noise-only DDMs on a matched load; compare with $kT_{sys}/T_{coh}$ |
| Specular-point prediction | Analysis | Comparison of onboard predictions with the solver of `analysis/ch11_gnssr.py` |
| Wind retrieval | In-orbit validation | Collocation with buoy and model winds during commissioning |

---

## Summary

GNSS reflectometry treats the navigation satellites as the transmitters of a bistatic radar. The specular point follows from Fermat's principle and, for EOSAT-1 with 31 GPS satellites, between two and five specular points with incidence below 45° are in view at any moment (3.34 on average, against an analytic estimate of 3.52). The bistatic radar equation, written with the incident power at the surface, gives the scattered power; a geometric-optics sea model gives $\sigma^0 = |\mathcal{R}|^2/mss$ at the specular point and a glistening zone of radius $2h\sqrt{mss}$, 145 km at 513 km for $mss$ = 0.02. Correlation in delay and Doppler resolves the reflection into a delay-Doppler map whose iso-delay contours (16.1 km radius at one chip) and iso-Doppler lines set the resolution. With a 6 dBi nadir patch the EOSAT-1 what-if reaches −5.6 dB per 1 ms look and 9.4 dB after 1 s; the model reproduces the flat-mirror energy limit within 0.18 dB and scales to CYGNSS's 14 dBi antenna as expected. The antenna does not fit beside the imager on the nadir face and full DDMs would use 70 % of the HIGH-rate downlink, so a GNSS-R add-on to EOSAT-1 would use a smaller antenna and compute observables on board.

---

## Problems

**11.1** A specular point has an incidence angle of 60°. For EOSAT-1 at 513 km, find the receiver's off-nadir angle to the point and its ground distance from the sub-satellite point (spherical Earth, distant transmitter).
*Answer:* 53.3°; 748 km.

**11.2** Compute the radius of the one-chip iso-delay contour at 513 km in the nadir geometry on a flat Earth and on a spherical Earth, and the semi-axes of the flat-Earth contour at 60° incidence.
*Answer:* 17.3 km flat, 16.1 km spherical; 34.7 km × 17.3 km.

**11.3** A DDM peak has an SNR of −5.6 dB per 1 ms coherent look. What incoherent gain do 1000 looks provide, and what is the resulting SNR? How far does the specular point move over the ground during that 1 s?
*Answer:* 15 dB; 9.4 dB; about 7 km (the sub-satellite ground speed is 7.05 km/s, Chapter 9).

**11.4** Show that the power inside a fixed delay cell scales as $1/h$, and compute the change in decibels from 513 km to 800 km. Explain why the DDM peak bin of Section 11.7.2 changes by less.
*Answer:* −1.93 dB (model waveform −1.91 dB); the peak bin falls by 1.10 dB because the Doppler filter removes less of the first-chip area at the higher altitude.

**11.5** CYGNSS flies at 35° inclination. Using the coverage figures of Section 11.6, explain why, and state what EOSAT-1's sun-synchronous orbit offers instead for GNSS-R.
*Answer:* Coverage between about ±38° with a median revisit of 2.8 h tracks tropical cyclones; EOSAT-1 would give global coverage including polar sea ice, with revisit of order a day at a given place.

**11.6** In the model of Worked Example 11.2, by how many decibels does the 1 ms peak SNR change between $mss$ = 0.01 and $mss$ = 0.03? Why does the sensitivity decrease at high winds?
*Answer:* 4.7 dB; mean square slope grows more slowly with wind speed at high winds, so the DDM changes less.

**11.7** Compute the daily data volume of full DDMs (17 × 11 bins, 4 bytes, four specular points, 1 Hz) and its share of EOSAT-1's daily payload capacity at HIGH and LOW (196.4 MB and 30.9 MB, Chapter 5).
*Answer:* 258.5 MB/day; 132 % of HIGH, 836 % of LOW.

**11.8** What effective area does a 6 dBi L1 antenna need at 60 % aperture efficiency, and what fraction of EOSAT-1's nadir face is that?
*Answer:* 0.019 m²; 85 % of the 0.0226 m² face.

---

## Further reading

- C. S. Ruf et al., "New Ocean Winds Satellite Mission to Probe Hurricanes and Tropical Convection", *Bull. Amer. Meteor. Soc.*, 2016 (open).
- V. U. Zavorotny, S. Gleason, E. Cardellach, A. Camps, "Tutorial on Remote Sensing Using GNSS Bistatic Radar of Opportunity", *IEEE GRSM*, 2014 (closed; further reading only).
- M. Unwin et al., "Spaceborne GNSS-Reflectometry on TechDemoSat-1", *IEEE JSTARS*, 2016 (closed; further reading only).

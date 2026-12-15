# Chapter 6 — Measurements for orbit determination

An orbit is never observed directly. What the flight dynamics team receives is a stream of numbers that depend on the orbit: a position fix from a GNSS receiver, a round-trip delay measured by a ground station, a Doppler shift, a pair of angles, or a catalogue element set fitted by someone else. Orbit determination, the subject of Chapter 7, combines them into an estimate of the state and its uncertainty, and it can do no better than the measurements allow. This chapter is about those measurements. For each type it writes the measurement model that relates the observable to the spacecraft state, with the partial derivatives the estimator needs, and builds an error budget from open specifications. It then looks at how the geometry of the measurements decides what can be estimated at all, and closes with EOSAT-1's own measurement set: the zenith GPS receiver modelled in the simulator, and two-way range from the five high-latitude stations.

## Learning outcomes

After this chapter you should be able to:

1. Write measurement models for GNSS position and pseudorange, two-way range, range-rate and angles, with their partial derivatives with respect to the spacecraft state.
2. Build a 1σ error budget for each measurement type from published specifications and labelled assumptions.
3. Choose a GNSS receiver, antenna placement and tracking configuration for a small satellite and state their consequences for orbit determination.
4. Explain what a TLE is and is not as an input to orbit determination.

---

## 6.1 What orbit determination needs from measurements

Every measurement used in orbit determination has the same form,

$$z_k = h(\mathbf{x}(t_k), t_k, \mathbf{p}) + \varepsilon_k$$

where z_k is the measured value at time t_k, **x** is the spacecraft state (position and velocity, sometimes with parameters such as a drag scale factor), **p** collects parameters of the measurement system (station coordinates, clock offsets, biases), h is the model of the observable and ε_k the measurement error. The estimator of Chapter 7 linearises h about a reference trajectory, so for each measurement type it needs the row vector

$$\tilde{H}_k = \frac{\partial h}{\partial \mathbf{x}(t_k)}$$

and, through the state-transition matrix Φ(t_k, t₀), its mapping to the epoch state, H_k = H̃_k Φ(t_k, t₀).

Two properties decide whether a set of measurements is useful. The first is accuracy: the size and the statistical character of ε, which includes noise that averages down and biases that do not. The second is geometry: whether the measurements, taken together, constrain all six components of the state. A single range measurement constrains one direction, the line of sight, at one instant. A sequence of ranges from one station over a pass constrains more, because the line of sight sweeps across the sky and the dynamics tie the measurements together; ranges from several stations spread in longitude and hemisphere constrain more again. Formally, the state is observable from a set of measurements when the information matrix Σ H_kᵀ W_k H_k has full rank, and well observed when it is also well conditioned. Chapter 7 uses the information matrix to set tracking requirements. This chapter supplies the H rows and the W (inverse error variance) for each measurement type.

Measurement errors come in three kinds and the distinction matters throughout Part II. White noise is independent from sample to sample and averages down as 1/√N. Correlated errors, such as a GNSS satellite's ephemeris error or a multipath pattern that repeats with attitude, change slowly and average down far more slowly than 1/√N. Biases, such as an uncalibrated station delay, are constant over an arc and do not average down at all. An estimator that treats correlated errors or biases as white noise reports a covariance that is too small; Chapter 7 shows by how much for EOSAT-1.

## 6.2 GNSS on a small satellite

### 6.2.1 Pseudorange, carrier phase and the navigation solution

A GNSS receiver measures the time of arrival of a code modulated on each satellite's signal, against its own clock. Multiplying the apparent travel time by the speed of light c gives the pseudorange to satellite i,

$$\rho_i = \left|\mathbf{r}_i(t-\tau_i) - \mathbf{r}\right| + c\,\delta t_r - c\,\delta t_i + I_i + T_i + M_i + \varepsilon_i$$

where **r**_i is the GNSS satellite's position at transmission, **r** the receiver's position at reception, δt_r and δt_i the receiver and satellite clock offsets, I_i and T_i the ionospheric and tropospheric delays, M_i multipath and ε_i receiver noise. The satellite position and clock come from the broadcast navigation message; their errors are lumped together as the signal-in-space user range error (SIS URE). A receiver in low Earth orbit has no troposphere above it, so T_i = 0, and only part of the ionosphere above it.

The receiver has four unknowns at each epoch: three position components and its clock offset. Linearising about an approximate position **r**₀ and clock offset, the partial derivatives of ρ_i are

$$\frac{\partial\rho_i}{\partial\mathbf{r}} = -\hat{\mathbf{u}}_i^{T},\qquad \frac{\partial\rho_i}{\partial(c\,\delta t_r)} = 1$$

with **û**_i the unit vector from the receiver to satellite i. Stacking n ≥ 4 satellites gives the geometry matrix G with rows [−**û**_iᵀ, 1], and the least-squares navigation solution with covariance

$$\mathrm{cov}(\delta\mathbf{r}, c\,\delta t) = \sigma_{UERE}^2\,(G^TG)^{-1}$$

if every pseudorange has the same error variance σ²_UERE (the user-equivalent range error). The dilution-of-precision factors are the square roots of sums of the diagonal of Q = (GᵀG)⁻¹: PDOP from the three position terms, TDOP from the clock term, GDOP from all four. The 3D position error is approximately PDOP × σ_UERE, and the error per axis, if the geometry were isotropic, PDOP × σ_UERE/√3.

Most small-satellite receivers output the navigation solution (position, velocity and time, PVT) at 1 Hz, often smoothed by an internal filter. Orbit determination on the ground can use either the PVT solutions, as pseudo-measurements of position, or the raw pseudoranges if the receiver downlinks them. PVT is simpler and is what EOSAT-1 provides: its measurement model is simply h = **r**, with H̃ = [I₃ 0₃], or h = R(t) **r** in an Earth-fixed frame with R the rotation from inertial to Earth-fixed axes (Chapter 2). Raw pseudoranges let the estimator weight satellites individually, reject bad ones and model the receiver clock, which matters for precise orbit determination; carrier phase, the phase of the received carrier accumulated over time, is two orders of magnitude less noisy than the code but ambiguous by an integer number of wavelengths, and is used on board missions that need decimetre or centimetre orbits. EOSAT-1 does not need either.

### 6.2.2 Error sources and the UERE budget

The GPS Standard Positioning Service Performance Standard sets the signal-in-space accuracy that a single-frequency C/A-code user may assume [GPS-SPS-PS]. Its Table 3.4-1 gives a global-average SIS URE of 7.0 m (95 %) over all ages of data during normal operations, 3.8 m (95 %) at zero age of data, and 9.7 m (95 %) at any age of data for any single satellite; Table 3.4-2 gives a user range-rate error of 0.006 m/s (95 %) over any three-second interval. These are guaranteed limits, and the constellation usually does much better, but a design should use the guaranteed value. Converting a 95 % value to 1σ for a Gaussian error divides by 1.96: 3.57 m for the all-AOD global figure, 1.94 m at zero age of data.

The other error sources depend on the user.

- **Ionosphere.** A single-frequency receiver in orbit cannot use the broadcast ionosphere model, which describes the whole column above a ground user. At 500 km most of the ionosphere is below the spacecraft; the topside electron content above it is a few total electron content units (1 TECU = 10¹⁶ electrons/m²), larger at solar maximum and on the day side. The group delay is 40.3 TEC/f², which at the GPS L1 frequency of 1575.42 MHz is 0.162 m per TECU. This budget assumes 1.0 m (1σ) uncorrected.
- **Multipath.** On a small spacecraft with a zenith antenna the reflecting surfaces are few and close, and multipath is small but repeatable with attitude. This budget assumes 0.5 m.
- **Receiver noise.** Code tracking noise of a C/A-code receiver at typical signal strengths is below 1 m; this budget assumes 0.8 m.
- **Troposphere.** None above the receiver.

**Table 6.1** — 1σ user-equivalent range error budget for a single-frequency GPS receiver on EOSAT-1.

| Error source | 1σ (m) | Basis |
|---|---|---|
| Signal-in-space URE, all ages of data | 3.57 | [GPS-SPS-PS] Table 3.4-1, 7.0 m (95 %) / 1.96 |
| Ionosphere above 513 km, uncorrected | 1.00 | Assumption: a few TECU at 0.162 m/TECU, with slant |
| Multipath | 0.50 | Assumption |
| Receiver code noise | 0.80 | Assumption |
| Troposphere | 0 | Receiver above the troposphere |
| **UERE, root sum square** | **3.83** | |

*[Source: analysis/ch06_gps_error_budget.py G1, G2]*

The SIS term dominates, and it is a correlated error. The broadcast ephemeris and clock errors of each GPS satellite change over tens of minutes to hours, and the receiver sees a slowly changing selection of satellites. A sequence of navigation solutions is therefore not a sequence of independent samples, and the 1/√N averaging that an estimator applies to white noise overstates the accuracy of a fit. Section 7.2 returns to this with a numerical example.

### 6.2.3 Geometry from orbit

A receiver in orbit with a zenith-pointing antenna sees the GPS constellation from below its shell, and more of it than a ground user does, because there is no Earth blockage above the local horizontal and the antenna's hemisphere can include satellites slightly below it. To quantify the geometry for EOSAT-1, the analysis builds an idealised 24-satellite constellation in six planes at 55° inclination and 26 559.7 km semi-major axis, phased as a Walker 24/6/1 pattern. This is an assumption: the baseline constellation of the performance standard has 24 defined slots that are not uniformly phased, and more than 24 satellites are usually healthy, both of which improve the geometry. EOSAT-1's position comes from SGP4 propagation of its TLE (`orbit.yaml`) over one orbit from the epoch; every GPS satellite more than 0° above EOSAT-1's local horizontal is counted as in view.

With a 0° mask, EOSAT-1 sees between 7 and 11 satellites (median 9) and PDOP ranges from 1.12 to 2.41 with a median of 1.52 over the orbit. With a 10° mask, which a patch antenna with poor low-elevation gain may effectively impose, the median PDOP rises to 2.06 and briefly reaches 10.53 when only four satellites remain. Figure 6.1 plots both. The receiver antenna's pattern and the spacecraft's own blockage belong in the design from the start: a 10° effective mask changes the worst-case position error by a factor of four.

![Figure 6.1](figures/out/fig_s5_06_1_pdop.png)

**Figure 6.1** — PDOP and number of GPS satellites in view over one EOSAT-1 orbit from the epoch, for a zenith antenna with 0° and 10° masks about the local horizontal, with an idealised 24-satellite constellation. The dotted line is the simulator's initial PDOP of 1.8.

*[Source: analysis/ch06_gps_error_budget.py G3; figures/scripts/fig_s5_06_1_pdop.py]*

### 6.2.4 Receivers, antennas and operating constraints

NASA's small-spacecraft state-of-the-art survey lists GNSS receivers built for CubeSats in its guidance, navigation and control chapter [SST-SOA-5]. Three examples show the range: the SkyFox Labs piNAV-NG with a stated 10 m position accuracy at 24 g and 0.124 W; the Space Inventor GNSS-3 with 2 m (CEP); and the SSTL SGR-Ligo with 5 m. Accuracy figures on datasheets use different statistics (1σ, CEP, RMS, 95 %), so a comparison must convert them first. EOSAT-1's receiver is defined in this volume as a piNAV-NG-class unit with a zenith patch antenna, single-frequency L1 C/A, PVT at 1 Hz, time-tagged to GPS time and used to discipline the on-board clock `[EXTENSION]` (X1, EOSAT1_EXTENSIONS). No product is implied by the simulator.

Four operating constraints recur on small satellites and each has an orbit-determination consequence.

- **Antenna placement.** A zenith antenna on the +Z face sees the GPS shell in the nominal nadir-pointing attitude. In other attitudes, such as the 180° yaw before a retrograde burn (Chapter 9) or a safe mode that points the arrays at the Sun, the geometry degrades or the fix is lost, so the orbit for a burn must be determined before the attitude change and not after.
- **Time to first fix.** A receiver started cold searches all codes and Doppler bins and needs its almanac. The EOSAT-1 simulator models cold, warm and hot starts with time to first fix of 60, 30 and 5 s (`aocs_basic`), short for real hardware, whose cold starts in orbit can take considerably longer. During the outage the on-board clock is in holdover; at the 12 ppm drift of the series baseline it gains 0.72 ms in 60 s and 68 ms in one orbit, equivalent to 517 m of along-track motion if those time tags were used for position (Problem 6.7).
- **Dynamics settings.** Receivers designed for ground use limit the velocity and acceleration their loops track and may refuse to output solutions above set speeds and altitudes. Space use needs firmware without those limits, and the export rules that govern such receivers are part of the licensing work in volume L1, *Space Law, Licensing and Export Control*. A team checks two places and confirms both with its export control office (the notice at the front of the book applies): the GNSS entry of the dual-use list, which in Canada is entry 1-7.A.5 of the Guide to the Export Control List and is reached through item 5504 of Group 5, and which names receivers with a government decryption capability or adaptive antennas; and the missile-technology entries, where the speed and altitude limits sit, whose application to a receiver with its limits removed is not confirmed for this edition `[ASSUMPTION: to be confirmed against the Guide to Canada's Export Control List, current edition, entry 1-7.A.5 and Group 6]`. The receiver's origin adds the seller's side: a unit of the X1 class is made in the European Union and its public listing describes it as dual-use, so the seller's export authorisation and the buyer's end-use statement are part of the purchase.
- **Power and duty cycle.** A receiver that is switched off to save power must re-acquire. Orbit determination from a GPS that runs only during passes sees short arcs and loses the benefit of continuous tracking.

**Worked example 6.1 — EOSAT-1's GPS measurement error.**

**Inputs.** Simulator GPS model (`aocs_basic._publish_gps_pvt`): per-axis Gaussian position noise σ = 5 m × PDOP and velocity noise 0.05 m/s × PDOP, with PDOP initialised at 1.8 and, after the time to first fix, redrawn every update as 1.2 + N(0, 0.3), clipped to 0.8–6.0. UERE budget of Table 6.1. PDOP from Section 6.2.3.

**Method.** Predicted per-axis error = σ_UERE × PDOP/√3, compared with the simulator's per-axis σ at the same PDOP.

**Result.** At PDOP 1.8 the budget gives 3.98 m per axis (6.89 m 3D) where the simulator gives 9.0 m per axis (15.6 m 3D). At the simulator's post-fix mean PDOP of 1.2 the budget gives 2.65 m per axis and the simulator 6.0 m. At the median geometric PDOP of 1.52 the budget gives 3.37 m and the simulator 7.62 m per axis.

**Check.** The simulator's noise is 2.26 times the budget at the same PDOP: the model applies the 5 m figure per axis where the budget applies UERE to the 3D error. The simulator is therefore conservative for a 10 m-class receiver, and is consistent with a receiver whose stated 10 m accuracy is a 3D figure at about 2σ. The velocity noise of 0.05 m/s × PDOP is far above the 0.006 m/s SIS range-rate error of the standard and represents a receiver whose velocity comes from code-derived positions and smoothed Doppler.

*[Source: analysis/ch06_gps_error_budget.py G4; analysis/ch06_problems.py]*

**Finding S5-DR-05. The simulator's GPS errors are white and its PDOP is not tied to geometry.** Each GPS update draws independent noise and an independent PDOP, so successive fixes are uncorrelated and the geometry of Figure 6.1 plays no part. Real navigation errors are correlated over minutes to hours (Section 6.2.2), and PDOP follows the constellation. The consequence is that orbit determination run on simulator telemetry will find its formal covariance consistent with the data, where on a real receiver the same estimator would be over-optimistic. Chapter 7 demonstrates the difference with a Gauss–Markov error added to the simulator model. The options are (a) keep the model and teach the limitation, as this book does; (b) add a first-order Gauss–Markov SIS error per axis with a time constant of tens of minutes; (c) compute PDOP from an almanac and the attitude. The finding does not affect operations training, which uses the fix status and the position, and it does not change any configuration value. The editor and the S4 owner (*Attitude Determination and Control*, which shares the receiver) decide.

## 6.3 Radiometric tracking from the ground

### 6.3.1 Ranging

Two-way ranging measures the round-trip time of a signal sent from a ground station, turned around by the spacecraft transponder and received back at the station. Half the round-trip time multiplied by c is the range, after removing the delays in the station and transponder electronics. The measurement model is, to first order,

$$\rho = \left|\mathbf{r}(t) - \mathbf{R}_s(t)\right| + b_s + \varepsilon$$

with **R**_s the station position in the same frame as **r** (rotated from Earth-fixed coordinates with Earth rotation, Chapter 2), b_s the station's residual calibration bias and ε the noise. The partial derivative with respect to the spacecraft position is the unit line-of-sight vector,

$$\frac{\partial\rho}{\partial\mathbf{r}} = \frac{(\mathbf{r}-\mathbf{R}_s)^T}{\left|\mathbf{r}-\mathbf{R}_s\right|}$$

and zero with respect to velocity. A precise model accounts for the light time, evaluating the spacecraft at the turnaround time and the station at transmission and reception; at EOSAT-1's longest slant range of 2153 km the round trip takes 14 ms, during which the spacecraft moves about 100 m, so the correction matters at the metre level and is part of any operational range model.

The range is encoded by modulating the uplink with ranging signals. In tone ranging a set of sinusoidal tones is sent, the highest frequency giving the resolution and the lower ones resolving the ambiguity: a tone of frequency f repeats every c/(2f) of range, 1499 m for 100 kHz and 300 m for 500 kHz, so the range is known only modulo that length until lower tones or the predicted orbit resolve it. Pseudo-noise (PN) ranging modulates a long periodic code built from several component codes; the station correlates the returned code with a local replica, and the code period sets the ambiguity. The Deep Space Network's design handbook describes PN and regenerative ranging, in which the transponder reconstructs the code before turning it around and removes most of the uplink noise from the downlink [DSN-214]. The same module notes that, once enough signal is integrated, the dominant error is station calibration: knowledge of the delay through the ground equipment and antenna. A small-satellite transponder with transparent (non-regenerative) turnaround is noisier.

EOSAT-1's S-band link has a ranging status and a slant-range parameter in telemetry (`ttc.yaml` 0x0508 and 0x0509), and its operations manual names transponder ranging as an independent check on GPS (`manual/07_orbit_ops.md` §5). In the simulator the range parameter is a ground-derived geometric value without noise. This volume defines the ranging performance that the orbit-determination examples use: one range sample per 10 s per station in contact, white noise 10 m (1σ) and a constant station bias of 5 m (1σ) per pass campaign, range only `[EXTENSION]` (X2). The values are coarse on purpose, an assumption to be agreed with volumes S8 and O2.

### 6.3.2 Doppler and range-rate

A coherent transponder derives its downlink carrier from the received uplink carrier by a fixed ratio, so the Doppler shift measured at the station is a two-way shift that depends only on the station's frequency standard. For a range-rate ρ̇ the two-way Doppler at uplink frequency f_up is approximately −2 f_up ρ̇/c, and the one-way Doppler on a downlink at f_down is −f_down ρ̇/c. At EOSAT-1's maximum range-rate of 7.08 km/s, the one-way shift on the 2200 MHz downlink is 52.0 kHz and the two-way shift on a 2025 MHz uplink 95.6 kHz. The measurement model is

$$\dot{\rho} = \frac{(\mathbf{r}-\mathbf{R}_s)\cdot(\mathbf{v}-\mathbf{V}_s)}{\left|\mathbf{r}-\mathbf{R}_s\right|}$$

with partial derivatives that involve both position and velocity:

$$\frac{\partial\dot{\rho}}{\partial\mathbf{v}} = \hat{\boldsymbol{\rho}}^T,\qquad \frac{\partial\dot{\rho}}{\partial\mathbf{r}} = \frac{(\mathbf{v}-\mathbf{V}_s)^T - \dot{\rho}\,\hat{\boldsymbol{\rho}}^T}{\left|\mathbf{r}-\mathbf{R}_s\right|}$$

with **ρ̂** the unit line of sight. Doppler is valuable because its noise is small, millimetres per second when averaged over a few seconds, and because it constrains velocity directly. One-way Doppler is only as good as the spacecraft's oscillator: a frequency offset of 1 part per million on the 2200 MHz downlink is a 2.2 kHz bias, equivalent to a range-rate error of 300 m/s. A non-coherent transponder therefore gives useless range-rate unless its oscillator offset is estimated, and X2 treats EOSAT-1's radio as non-coherent with no range-rate channel. If volume S8 defines coherent turnaround, X2 gains a Doppler channel and the GPS-denied case of Chapter 7 improves.

### 6.3.3 Station calibration and media corrections

A station measures range through cables, amplifiers, filters and the antenna feed, all of which add delay that changes with temperature and configuration. Calibration measures that delay, for example against a zero-range test translator, before or after each pass. What calibration cannot remove remains as the bias b_s of the measurement model. At S-band the ionosphere adds a group delay proportional to 1/f² and the troposphere a nearly frequency-independent delay, typically a little over 2 m at the zenith, both larger at low elevation. For a vertical electron content of 20 TECU and a 10° elevation, a thin-shell ionosphere at 350 km gives a slant mapping factor of 2.79 and one-way delays of 5.48 m at 2025 MHz and 4.64 m at 2200 MHz; the two-way range error is half the sum, 5.06 m (Problem 6.5). That is half of X2's noise budget, from one effect, and is why operational range processing applies an ionosphere model or uses dual-frequency data and discards the lowest-elevation samples. Range and Doppler data are exchanged between stations and flight dynamics in the CCSDS Tracking Data Message, which carries the measurement, its time tag and the metadata (station, frequency band, turnaround ratio, corrections applied) that the estimator needs to model it [CCSDS-TDM].

## 6.4 Angles and optical tracking

Angle measurements, azimuth and elevation from a tracking antenna or right ascension and declination from an optical telescope, constrain the two directions perpendicular to the line of sight. An S-band tracking antenna's pointing angles are accurate to a fraction of its beamwidth, typically a few hundredths of a degree, which at 1000 km range is tens of metres across track, too coarse to compete with ranging or GPS for EOSAT-1. Optical angles from telescopes against the star background are accurate to arcseconds and are what the space surveillance community uses for objects that carry no transponder; their measurement models and the catalogue orbit determination they support are the subject of volume O3, *Space Situational Awareness Analysis*. For the operator of a cooperative spacecraft, angles mainly help during launch and early operations, when the antenna's autotrack angles give a first orbit before ranging or GPS are available.

## 6.5 TLEs and catalogue products as pseudo-measurements

The space surveillance network publishes general-perturbations element sets for catalogued objects, historically in the two-line element format and now also as CCSDS Orbit Mean-Elements Messages [KELSO-GP]. An element set is the output of someone else's orbit determination: mean elements fitted to radar and optical observations with the SGP4 theory, with no published covariance. It is tempting to treat a TLE as a measurement of the orbit. It is not one, for three reasons. Its error is unknown and is not white: element sets for the same object are fitted to overlapping data and their errors are correlated from one set to the next. It is defined only through SGP4 (Chapter 8), so its mean elements cannot be compared directly with an osculating state from a GPS fix. And its accuracy degrades with the age of the data behind it in ways the user cannot see. The US space-traffic specification for OMM distribution recommends against using the messages to assess physical or electromagnetic interference between spacecraft, and against using them to start a numerical integration [TraCSS-OMM].

A TLE is still useful in orbit determination as a priori information: a starting state to initialise a batch fit, a sanity check on a GPS solution in the first passes, and a backup when the spacecraft's own measurements fail. EOSAT-1's manual lists it in that role (`manual/07_orbit_ops.md` §5). Used as a priori, it enters the estimator through an a priori covariance chosen by the analyst, of order a kilometre in position for a fresh element set of a low Earth orbit object; Chapter 8 compares SGP4 predictions with a numerical orbit and puts numbers on that choice for EOSAT-1.

## 6.6 EOSAT-1's measurement set

### 6.6.1 The GPS receiver in the simulator

The simulator publishes the GPS navigation solution in housekeeping structure 12, GPS_NAV, every 8 s once it has been enabled during commissioning (`telemetry/hk_structures.yaml`): fix status, number of satellites, PDOP, latitude, longitude and altitude, Earth-fixed position (0x0231–0x0233) and velocity (0x0234–0x0236). Below a 3D fix the position fields are zero, and below fix status 3 the velocity fields are zero, so a ground processor must use the fix status as a validity flag and never process zeros. The Earth-fixed position is the propagator's inertial (TEME) state rotated by Greenwich mean sidereal time, with no polar motion and UT1 taken equal to UTC, plus the noise of Worked example 6.1. The housekeeping packing quantises latitude and longitude to 10⁻⁴ degree, about 11 m on the ground, and the Earth-fixed position to 1 m, so orbit determination should use the Earth-fixed components and leave the geodetic ones for display. The measurement model for a ground processor is

$$\mathbf{z}_k = R_3(\theta_G(t_k))\,\mathbf{r}(t_k) + \boldsymbol{\varepsilon}_k$$

with θ_G the Greenwich sidereal angle; since R₃ is orthogonal, isotropic noise is unchanged by rotating the fix back to the inertial frame, and the estimator in Chapter 7 does that. Each fix is weighted by its own telemetered PDOP, W_k = I/(5 m × PDOP_k)².

### 6.6.2 Range from the five stations

The five stations of `orbit.yaml`, Iqaluit, Troll, Svalbard, Inuvik and O'Higgins, all lie between 63° and 79° latitude in both hemispheres and use 5° masks.

**Worked example 6.2 — EOSAT-1's tracking geometry for ranging.**

**Inputs.** The `orbit.yaml` TLE and station list; the simulator's own propagator and contact model (`smo_common` `OrbitPropagator.contact_windows`, 10 s steps); 48 hours from the epoch, 2026-08-20 12:00 UTC; one range per 10 s per station in contact (X2).

**Method.** Contact windows from the simulator's function; for the statistics, a 10 s sweep of elevation, slant range and range-rate for each station, and the sub-satellite latitude.

**Result.** 103 passes in 48 hours (51.5 per day): 13.0 per day at Svalbard, 11.0 at Troll, 10.5 at Inuvik, 9.0 at Iqaluit and 8.0 at O'Higgins, with a mean duration of 7.49 min. Counting each station separately, there are 2313 range samples per day. At least one station is in contact 23.1 % of the time; the longest gap without contact is 78.5 min and the median gap 33.8 min. The slant range in contact runs from 514 km to 2153 km and the range-rate reaches 7.08 km/s. While in contact, the sub-satellite point is never closer to the equator than 45.3°, and it is above 50° latitude for 98.2 % of the samples.

**Check.** The pass count and the per-station rates reproduce O1's number log (103 passes, 51.5 per day, and 13.0, 11.0, 10.5, 9.0, 8.0 per station) and the `orbit.yaml` comment. O1 quotes a longest gap of 79 min from window edges at the same step; the sweep here gives 78.5 min, the difference being the 10 s sampling of the edges.

*[Source: analysis/ch06_tracking_geometry.py T1–T5; O1 NUMBER_LOG]*

Figure 6.2 shows the pattern. Ranging sees EOSAT-1 only over the polar caps, in short arcs spread around the orbit in longitude and alternating between hemispheres. Each pass gives a near-polar arc of the orbit observed from one side; the passes of a day, from five longitudes and two hemispheres, see the orbit from many directions. Whether that geometry determines the whole orbit, including the along-track position at low latitude where no station sees the spacecraft, is a covariance question, and Chapter 7 answers it: from one day of ranging the position at the arc end is known to a few metres, because the dynamics carry the information from the polar arcs round the rest of the orbit.

![Figure 6.2](figures/out/fig_s5_06_2_tracking.png)

**Figure 6.2** — EOSAT-1 contacts above the 5° mask at the five stations over 48 hours from the epoch (upper panel), and the sub-satellite latitude, dark where at least one station is in contact (lower panel).

*[Source: analysis/ch06_tracking_geometry.py; figures/scripts/fig_s5_06_2_tracking.py]*

**Table 6.2** — EOSAT-1's measurement set as used in this volume.

| Measurement | Rate | 1σ error | Character | Source |
|---|---|---|---|---|
| GPS position (Earth-fixed) | 1 per 8 s in HK SID 12 | 5 m × PDOP per axis (simulator) | White in the simulator; correlated on real hardware | `aocs_basic`; X1 |
| GPS velocity | 1 per 8 s | 0.05 m/s × PDOP per axis | White in the simulator | `aocs_basic` |
| Two-way range | 1 per 10 s per station in contact | 10 m noise + 5 m station bias | Bias constant per campaign | X2 |
| Range-rate | none | — | Radio treated as non-coherent | X2 |
| TLE / OMM | daily, external | unknown; order 1 km | Correlated; defined only through SGP4 | [KELSO-GP] |

## 6.7 Verifying a measurement model

Measurement models are verified at three levels. Before launch, by analysis and test: the GPS receiver against a GNSS signal simulator running a scripted orbit, which checks time to first fix, the solution accuracy and the behaviour at orbital speed; the ranging chain end to end through the transponder in the radio-frequency compatibility test with the ground station equipment. In the early orbit phase, by comparing measurement types with each other: GPS against ranging residuals, both against the public element sets, which is how a station bias or a receiver timing offset is found. In routine operations, through the residuals of every orbit determination: a measurement type whose residuals are larger than its stated noise, or show structure with elevation, temperature or attitude, has a model error. Chapter 7 makes the residual test quantitative.

## Summary

Each measurement enters orbit determination through a model h(**x**) and its partial derivatives: the identity for a GPS position fix, the unit line of sight for a range, a combination of line of sight and its rate for Doppler. GPS errors on a small satellite are dominated by the signal-in-space error of the broadcast navigation data, 3.57 m (1σ) from the performance standard's 7.0 m (95 %); with the ionosphere, multipath and receiver noise the UERE is 3.83 m, and a zenith antenna sees a median PDOP of 1.52 with an idealised constellation. The EOSAT-1 simulator's model, 5 m × PDOP per axis, is 2.26 times that budget and white; real errors are correlated, which finding S5-DR-05 records. Ground ranging is limited by station calibration and the ionosphere more than by noise. EOSAT-1's five polar stations give 51.5 passes and 2313 range samples per day, all above 45° latitude, a geometry that Chapter 7 shows still determines the whole orbit. A TLE is someone else's estimate, defined only through SGP4 and without a covariance, and belongs in orbit determination as a priori information and a check.

## Problems

**6.1** Write the pseudorange to a GPS satellite directly above a receiver at 513 km and derive its partial derivatives with respect to the receiver position and clock offset. Which component of the receiver position does this satellite leave undetermined?

**6.2** A receiver tracks four satellites: one at the zenith and three at equal elevation spaced 120° apart in azimuth. Compute PDOP, TDOP and GDOP for elevations of 30° and 0°. Explain why the lower satellites give the better PDOP.

**6.3** A tone-ranging system uses a 20 kHz tone as its lowest frequency. What is its range ambiguity, and how accurate must the predicted orbit be to resolve it?

**6.4** For EOSAT-1's maximum range-rate of 7.08 km/s, compute the one-way Doppler shift on the 2200 MHz downlink and the two-way shift on a 2025 MHz uplink. If the spacecraft oscillator is off by 1 ppm, what range-rate error does one-way Doppler carry?

**6.5** The vertical electron content is 20 TECU. Using a thin-shell ionosphere at 350 km, compute the slant mapping factor at 10° elevation and the one-way group delays at 2025 MHz and 2200 MHz. What is the resulting two-way range error, and how does it compare with X2's 10 m noise?

**6.6** Using the three receivers named in Section 6.2.4 and the X3 definitive-orbit requirement of 20 m (1σ, 3D), build a selection matrix with accuracy (converted to a common statistic, stating your assumptions), mass, power and orbit-determination consequences. Which would you choose for EOSAT-1, and what would make you change your mind?

**6.7** After an on-board computer reboot the GPS receiver takes a cold start and the clock runs free at the baseline drift of 12 ppm. Compute the clock error after 60 s, one orbit and one day, and the along-track position error each would cause if used as a time tag for a position at 7605 m/s.

**6.8** Explain, with reference to Section 6.5 and Chapter 8, why EOSAT-1's flight dynamics team should not include the public element sets as measurements in its orbit determination, and give two roles in which they are useful.

## Answers

**6.1** ρ = |**r**_s − **r**| + c δt_r + …; ∂ρ/∂**r** = −**û**ᵀ = [−1, 0, 0] in a local frame with x up, ∂ρ/∂(c δt) = 1. The satellite constrains only the radial component (combined with the clock); horizontal position is undetermined by it.

**6.2** At 30°: PDOP 2.67, TDOP 1.53, GDOP 3.07. At 0°: PDOP 1.63, TDOP 0.58, GDOP 1.73. Low satellites separate the vertical component from the clock and spread the lines of sight.

**6.3** c/(2f) = 7.49 km; the prediction must be good to well under half of that, a few kilometres, which a one-day-old orbit meets (Chapter 7).

**6.4** 52.0 kHz one-way; 95.6 kHz two-way; 1 ppm gives a 2.2 kHz bias, a 299.8 m/s range-rate error.

**6.5** Mapping factor 2.79; one-way delays 5.48 m (2025 MHz) and 4.64 m (2200 MHz); two-way range error 5.06 m, half of X2's noise.

**6.6** Open answer. All three meet 20 m with margin once their statistics are converted; the choice turns on power, heritage, raw-measurement output and the dynamics limits of the firmware.

**6.7** 0.72 ms (5 m); 68.03 ms (517 m); 1036.80 ms (7885 m).

**6.8** Open answer: unknown and correlated errors, no covariance, defined only through SGP4 (Chapter 8 measures a 4.4 km along-track divergence from a numerical orbit over 7 days). Useful as a priori state and as an independent check of the team's own solution.

*[Source: analysis/ch06_problems.py; analysis/ch06_gps_error_budget.py; analysis/ch08_sgp4_vs_numerical.py]*

## References

Open sources cited in this chapter (full entries in SOURCES.md):

- [GPS-SPS-PS] US DoD, *Global Positioning System Standard Positioning Service Performance Standard*, 5th edition, April 2020 (Tables 3.4-1 and 3.4-2 read for this chapter).
- [SST-SOA-5] NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 5, Guidance, Navigation and Control, §5.2.10 and Table 5-10, 2026.
- [DSN-214] JPL, *Pseudo-Noise and Regenerative Ranging*, DSN 810-005 Module 214, Rev. B, 2019.
- [CCSDS-TDM] CCSDS 503.0-B-2, *Tracking Data Message*, Blue Book, 2020.
- [KELSO-GP] Kelso, T. S., "A New Way to Obtain GP Data (aka TLEs)", CelesTrak, 2020, updated 2025.
- [TraCSS-OMM] NOAA Office of Space Commerce, TraCSS-Spec-004, Release 1.2, 2025.

Further reading (closed): Montenbruck and Gill, *Satellite Orbits*; Tapley, Schutz and Born, *Statistical Orbit Determination*.

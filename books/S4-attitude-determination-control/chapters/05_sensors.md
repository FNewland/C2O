# Chapter 5 — Attitude sensors

> **Recommended background.** Chapters 2 and 3 of this book (frames, quaternions, rigid-body kinematics) and Chapter 4 (the geomagnetic field and the Sun's position). ECSS-E-ST-60-20C Rev.2 (star sensor terminology and performance specification) and ECSS-E-ST-60-21C (gyro terminology and performance specification) are the two standards this chapter reads datasheets against.

An attitude determination system never measures attitude. It measures directions (to the Sun, along the local magnetic field, to a set of stars), angular rate, and position, and it infers attitude from them. Each measurement arrives with errors whose size, spectrum and time correlation decide what the estimator in Chapter 8 can do with it and what the pointing budget in Chapter 11 must carry. This chapter teaches the measurement principle and the error model of each sensor type an AOCS engineer meets on a small spacecraft, shows how to turn a datasheet figure into the 1σ, per-axis input a filter or a budget needs, and works four examples on EOSAT-1's sensor suite: star-tracker availability over the year, the Allan deviation of its gyros, the accuracy of its six-head coarse sun sensor, and in-flight calibration of its single magnetometer.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain the measurement principle and error model of magnetometers, sun sensors, star trackers, gyros and GNSS receivers.
2. Read a sensor datasheet in ECSS-E-ST-60-20C and -21C terms and convert its figures to the 1σ, per-axis inputs a filter or budget needs.
3. Compute and interpret an Allan deviation plot to extract angle random walk, bias instability and rate random walk.
4. Place sensors to meet field-of-view and exclusion constraints over the orbit.
5. Write a calibration model for a magnetometer and a gyro, and say which calibration parameters an orbit can observe.

Vendor products are named in this chapter as representative examples with public datasheets; no endorsement is implied.

---

## 5.1 Error models common to all sensors

### 5.1.1 Bias, scale factor, misalignment and noise

A three-axis sensor that measures a physical vector $\mathbf{x}$ (a rate, a field, a direction) in its own frame can be written, to first order, as

$$\tilde{\mathbf{x}} = (\mathbf{I} + \mathbf{S} + \mathbf{M})\,\mathbf{C}_{SB}\,\mathbf{x}_B + \mathbf{b} + \mathbf{n}$$

where $\mathbf{x}_B$ is the true vector in the body frame, $\mathbf{C}_{SB}$ the nominal rotation from body to sensor axes, $\mathbf{S}$ a diagonal matrix of scale-factor errors, $\mathbf{M}$ a small off-diagonal matrix of axis misalignments and non-orthogonality, $\mathbf{b}$ a bias and $\mathbf{n}$ the noise. Each term behaves differently over time, and the behaviour decides how it is treated:

- A **bias** is the output with zero input. It may be constant, may wander slowly, or may depend on temperature. A constant bias is calibrated once; a wandering bias is estimated continuously (the gyro bias states of Chapter 8 exist for this reason).
- A **scale-factor error** multiplies the input. It matters when the input is large: a 0.1 % gyro scale-factor error during a 30° slew leaves 0.03° of attitude error that no amount of averaging removes.
- A **misalignment** couples one axis into another. For a star tracker it is the angle between where the camera is assumed to point and where it does point, and it appears as a constant attitude error that only an external reference can reveal.
- **Noise** is the part with no memory from one sample to the next, plus any correlated part fast enough to treat as noise.

The same split appears in the ECSS performance standards, which separate errors by their temporal behaviour (bias, low-frequency, high-frequency) before they are combined, so that a budget can treat a constant term and a random term with the right statistics [ECSS-E-ST-60-10C]. The star-sensor standard names its error terms on that basis: a bias (including mounting and calibration residuals), a low-frequency error that varies over the orbit (thermo-elastic distortion, field-of-view-dependent errors), and the temporal noise, quoted as a noise-equivalent angle (NEA) [ECSS-E-ST-60-20C-R2]. The gyro standard names angle random walk, bias instability, rate random walk and scale-factor terms [ECSS-E-ST-60-21C].

### 5.1.2 Time correlation and the Allan variance

A datasheet number such as "bias stability 0.8 °/h" means nothing until one knows the averaging time it refers to. The tool that makes the time scale explicit is the Allan variance. Take a rate signal $\Omega(t)$ sampled at interval $\tau_0$, form the integrated angle $\theta_k = \tau_0 \sum_{j<k}\Omega_j$, and for each averaging time $T = m\tau_0$ compute

$$\sigma_A^2(T) = \frac{1}{2T^2}\left\langle\left(\theta_{k+2m} - 2\theta_{k+m} + \theta_k\right)^2\right\rangle$$

with the average taken over all $k$ (the overlapping estimator). The quantity in brackets is the difference between two successive averages of the rate over $T$, multiplied by $T$, so $\sigma_A(T)$ is the typical change of the averaged rate from one window to the next. Different noise processes give straight lines of different slope on a log–log plot of $\sigma_A$ against $T$:

- **White rate noise** (angle random walk, ARW) with density $N$ in rad s$^{-1/2}$ gives $\sigma_A^2 = N^2/T$, a slope of $-1/2$. The value of the line at $T = 1$ s is $N$. In degrees, a density in °/√s multiplied by 60 gives °/√h.
- **Flicker rate noise** (bias instability) gives a flat floor at $\sigma_A = \sqrt{2\ln 2/\pi}\,B = 0.664\,B$, where $B$ is the bias-instability coefficient a datasheet quotes.
- **Rate random walk** with density $K$ gives $\sigma_A^2 = K^2 T/3$, a slope of $+1/2$.
- A **first-order Gauss–Markov** bias with steady-state standard deviation $\sigma$ and correlation time $\tau$, the model most simulators and filters use because it has a finite state, gives

$$\sigma_A^2(T) = \frac{2\sigma^2\tau}{T}\left[1 - \frac{\tau}{2T}\left(3 - 4e^{-T/\tau} + e^{-2T/\tau}\right)\right]$$

which rises as $\sqrt{T}$ for $T \ll \tau$, peaks, and falls as $T^{-1/2}$ for $T \gg \tau$. Evaluating it numerically (script `analysis/ch05_sensors.py`), the peak is $0.617\,\sigma$ at $T = 1.91\,\tau$. A Gauss–Markov term therefore has no flat floor: it imitates bias instability over roughly a decade around $\tau$ and then averages down like white noise.

The last point matters on EOSAT-1 because its simulator, its filter and its datasheet each describe the gyro bias with a different one of these models. Worked example 5.2 makes the difference visible.

---

## 5.2 Magnetometers

### 5.2.1 Fluxgate and magnetoresistive principles

A **fluxgate** magnetometer drives a soft ferromagnetic core into saturation, first in one direction and then the other, with an alternating excitation current. With no external field the two half-cycles are symmetric and a pick-up coil sees only odd harmonics of the drive. An external field along the core biases the core so that it saturates earlier in one half-cycle, and a second-harmonic signal appears whose amplitude and phase give the field component along that axis. Three orthogonal cores, or a ring core with two pick-up windings plus a third axis, give the vector. Fluxgates reach noise levels well below a nanotesla and are the usual choice where the magnetometer is a science instrument or the only fine field reference.

An **anisotropic magnetoresistive** (AMR) sensor uses a thin permalloy film whose resistance depends on the angle between its magnetisation and the current through it. Four such films in a Wheatstone bridge give a voltage proportional to the field along the sensitive axis. AMR parts are small, low-power and cheap, and are common on CubeSats; their noise and offset drift are larger than a fluxgate's, and a strong field can flip the film's magnetisation, which is why AMR sensors carry set/reset straps that are pulsed periodically to restore it.

For attitude work the magnetometer serves three purposes on a small spacecraft: it is the sensor for B-dot rate damping (Chapter 9), one of the two vectors for coarse determination (Chapter 7), and the field measurement that magnetic momentum dumping needs (Chapter 9). The accuracy that matters for the first and third is modest, since the control laws need only the direction and rate of change of the field. For determination, the reference field model is usually the larger error. The International Geomagnetic Reference Field is a spherical-harmonic model of the main field, revised every five years [ALKEN-2021]; at 513 km its residual against the real field, from crustal and external sources, is of order a hundred nanotesla or more in disturbed conditions, so the attitude error from the field direction is set by the model, by the spacecraft's own field, and by calibration, well before the sensor noise.

### 5.2.2 Spacecraft field contamination and booms

Every current loop and every piece of magnetised material on the spacecraft adds a field at the magnetometer. Far from the source a contamination source looks like a dipole of moment $\mathbf{m}$, whose field at displacement $\mathbf{r}$ is

$$\mathbf{B}(\mathbf{r}) = \frac{\mu_0}{4\pi r^3}\left[3(\mathbf{m}\cdot\hat{\mathbf{r}})\hat{\mathbf{r}} - \mathbf{m}\right]$$

On the dipole axis the bracket has magnitude $2m$, in the equatorial plane $m$. The $r^{-3}$ law is the argument for a boom: doubling the distance cuts the contamination by a factor of eight. NASA's design criteria for magnetic torques treat the spacecraft residual dipole and its control in the same terms, because the same dipole that biases the magnetometer also produces a disturbance torque [NASA-SP-8018].

EOSAT-1's configuration gives a residual dipole of (0.008, −0.005, 0.006) A m², magnitude 0.0112 A m² (`aocs.yaml disturbances.residual_dipole_am2`), and puts its single fluxgate on the tip of a short boom (manual `02_aocs.md` §2.1.1). On the dipole axis at 0.3 m from the bus centre that residual gives 83 nT, about 1.7 times the magnetometer's 50 nT noise. The simulator does not model the spacecraft's own field at the magnetometer; it models a constant bias plus noise (`aocs_basic._tick_magnetometer`). A constant self-field is indistinguishable from a sensor bias, so the calibration in §5.2.3 estimates one combined bias. A self-field that changes with the operating state (a heater, a wheel, a magnetorquer) is not a bias and has to be removed by design or by switching: the magnetorquers are the worst case, since a 1.6 A m² rod at 0.3 m would put 11.9 µT on its axis into the measurement; B-dot implementations therefore sample the magnetometer with the rods off. Two vendor statements show how suppliers treat the same problem: one ADCS supplier recommends a deployable magnetometer that stands about 8 cm off the body [CUBESPACE-CFG], and one wheel supplier states that its ten-pole rotor produces no net dipole [RL-RW-ICD] `[both read by text extraction; to be confirmed against the current documents]`. Measured residual dipoles of whole nanosatellites are given in Chapter 4 §4.5.

### 5.2.3 Calibration on the ground and in flight

Ground calibration in a Helmholtz cage measures scale factors, misalignments and offsets against a known applied field; Chapter 14 describes the test. In flight the offsets change (launch shock, a new self-field once deployables are out, temperature), and they must be re-estimated with no attitude knowledge, because the attitude solution itself uses the magnetometer.

The method works because the field's **magnitude** does not depend on attitude. If the measurement is $\tilde{\mathbf{B}}_k = \mathbf{C}_k\mathbf{B}_{\mathrm{ref},k} + \mathbf{b} + \mathbf{n}_k$, then

$$|\tilde{\mathbf{B}}_k - \mathbf{b}|^2 = |\mathbf{B}_{\mathrm{ref},k}|^2 + \text{noise}$$

for every sample, whatever $\mathbf{C}_k$ is. Expanding the left side,

$$|\tilde{\mathbf{B}}_k|^2 - |\mathbf{B}_{\mathrm{ref},k}|^2 = 2\tilde{\mathbf{B}}_k\cdot\mathbf{b} - |\mathbf{b}|^2 + \nu_k$$

which is linear in the four unknowns $(\mathbf{b}, |\mathbf{b}|^2)$ if the second is treated as independent. A linear least-squares solve gives a first estimate; a few Gauss–Newton steps on the exact residual $r_k = |\tilde{\mathbf{B}}_k - \mathbf{b}|^2 - |\mathbf{B}_{\mathrm{ref},k}|^2$, with Jacobian $\partial r_k/\partial\mathbf{b} = -2(\tilde{\mathbf{B}}_k - \mathbf{b})^T$ and weights $1/(2|\mathbf{B}_{\mathrm{ref}}|\sigma_m)^2$, refine it and give its covariance. Extensions add scale-factor and non-orthogonality terms and temperature coefficients; the PHOENIX CubeSat team estimated such a set against IGRF with temperature compensation in flight [HONG-2018].

The method has an observability condition that is easy to miss. The bias component along an axis is observable only if the measured field direction varies along that axis during the data arc. A spacecraft that holds one attitude for an orbit sees the field sweep through a plane, and the bias perpendicular to that plane enters the residual only at second order.

### Worked example 5.1 — Calibrating EOSAT-1's magnetometer in nadir pointing

*Inputs.* Tilted-dipole field of the simulator (`smo_common.attitude.igrf_dipole_eci`) along EOSAT-1's orbit (circular, 513 km, 97.39°, epoch and node from `orbit.yaml`); nadir attitude (`aocs_basic.nominal_body_dcm`); noise 50 nT per axis (`AOCSState.mag_noise`); a bias of (300, −200, 150) nT injected for the example [an assumed value]; one sample every 10 s.

*Method.* The two-stage estimator above, run on three data arcs: one orbit in nadir pointing, one day in nadir pointing, and one orbit in a slow 1 ° s⁻¹ tumble about a fixed axis.

*Result* (`analysis/ch05_sensors.py`).

**Table 5.1** — Magnetometer bias recovered by the scalar method on three data arcs (injected bias 300, −200, 150 nT).

| Data arc | Estimated bias (nT) | 1σ (nT) | Largest error in σ |
|---|---|---|---|
| One orbit, nadir | 301, −236, 148 | 4, 65, 3 | 0.89 |
| One day, nadir | 300, −206, 151 | 1, 4, 1 | 1.59 |
| One orbit, 1 ° s⁻¹ tumble | 300, −200, 148 | 4, 4, 4 | 0.49 |

*Sanity check.* Every estimate lies within 3σ of the injected value, so the covariance is honest. The body-Y uncertainty after one nadir orbit is 65 nT, about 20 times the X and Z values, and the reason is geometric: in nadir pointing body Y is the orbit normal, and the dipole field of a near-polar orbit lies close to the orbit plane, so the measured Y component stays within about 1.1 µT RMS while X and Z swing through 17.5 and 34.9 µT RMS. Over a day the Earth turns the tilted dipole under the orbit and puts field into the orbit-normal direction; a tumble does the same at once.

The manual's commissioning order puts magnetometer calibration at step 2, with rates below 0.5 ° s⁻¹ (manual `02_aocs.md` §8). This example says the arc must be longer than one orbit, or must include attitude variety, if the cross-track bias is to be known to better than about 65 nT. The recommendation goes to the commissioning plan (Chapter 15 and O1) and is recorded as finding **S4-DR-06** in this chapter's log.

---

## 5.3 Sun sensors

### 5.3.1 Cosine heads and the six-head sun vector

The simplest sun sensor is a photodiode or a small solar cell behind a flat window. Its short-circuit current is proportional to the projected area facing the Sun, so its output is $I = I_0\cos\alpha$ for a Sun at angle $\alpha$ from the normal, falling to zero at 90°. One head gives one cosine and cannot separate the direction of the Sun around its normal; six heads on the faces of a cube give the whole vector. With normals $\pm\hat{\mathbf{x}}, \pm\hat{\mathbf{y}}, \pm\hat{\mathbf{z}}$ and an ideal cosine law, the head on the $+x$ face reads $\max(0, s_x)$ and the head on the $-x$ face $\max(0, -s_x)$, so their difference is $s_x$ exactly. EOSAT-1's simulator builds its composite sun vector this way: it differences each opposing pair, normalises the result, and declares the vector valid if the pre-normalisation magnitude exceeds 0.01 (`aocs_basic._tick_css`). Each head reading carries Gaussian noise of 0.02 of full scale and is clipped at zero.

The difference-and-normalise rule is the least-squares sun vector when all six heads are healthy and the cosine law holds, because the six normals form an orthogonal set. It stops being optimal in three situations: when a head fails (its pair then carries only the illuminated or the dark half), when the cosine law deviates near grazing incidence (window reflection and cell edge effects make real heads fall faster than the cosine), and when Earth albedo adds light to the heads that face the Earth. The NASA design criteria for sun sensors cover these error sources, together with the slit, reticle and digital types used where better accuracy is needed [NASA-SP-8047]. DiGregorio's model for low-cost sun sensors in a filter adds the deviation from a cosine and albedo terms to the measurement model [DIGREGORIO-2018].

### Worked example 5.2 — Accuracy of EOSAT-1's coarse sun vector

*Inputs.* Six heads on the body faces, normals as in manual `02_aocs.md` §2.1.2 and `aocs_basic.CSS_NORMALS`; head noise 0.02 of full scale, clipped at zero (`aocs_basic._tick_css`); no albedo (the simulator models none); 200 000 Sun directions drawn uniformly over the sphere.

*Method.* Monte Carlo of the simulator's own rule; for each draw, the angle between the normalised composite vector and the true direction.

*Result* (`analysis/ch05_sensors.py`, Figure 5.1). Median error 1.57°, RMS 1.93°, 95th percentile 3.38°, 99.73rd percentile 4.96°. The RMS per perpendicular axis is 1.36°. With the Sun on a face normal the RMS error is 1.35°; along a cube diagonal, where three heads are lit, it is 1.91°.

![Figure 5.1](figures/out/fig_S4_05_1_css.png)

**Figure 5.1** — Error of the six-head coarse sun vector against the Sun's direction in the body frame (left) and its distribution (right), from the simulator's difference-and-normalise rule with 0.02 head noise.

*Sanity check.* For a Sun direction with one dominant component, each perpendicular component is the difference of a lit-head reading and a dark-head reading, so its noise is $\sqrt{2}\times 0.02 = 0.028$ rad, or 1.62° per axis, if clipping is ignored. Clipping a dark head's noise at zero leaves a half-normal reading with mean $0.02/\sqrt{2\pi} = 0.0080$ and a smaller variance, which brings the per-axis figure down towards the 1.36° the Monte Carlo finds. The MEKF's vector update assumes 2° per axis for this sensor (`aocs_basic._tick_estimator`), so the filter is conservative by a factor of about 1.5 on this input, which is acceptable for a coarse path; Chapter 7 uses the same sensor model for TRIAD.

The manual states that at least two illuminated heads are needed for a valid sun vector. Counting a head as lit when its cosine exceeds three times its noise, the Sun lights fewer than two heads over 0.69 % of the sphere (directions within a few degrees of a face normal) and three heads over 82.7 %. With the difference rule, a single lit head still gives a usable vector, because the dark opposite heads then report the near-zero perpendicular components correctly.

### 5.3.2 Fine and digital sun sensors; albedo

Fine sun sensors put a slit, a pinhole or a coded mask above a position-sensitive detector or a small image sensor, and compute the Sun's angle from where the light falls. They reach accuracies from a few tenths of a degree down to arcminutes over fields of view of tens of degrees, and they are commonly used on small spacecraft as the fine Sun reference for power-optimal pointing and as a backup to the star tracker. CubeSat ADCS suppliers sell them alongside coarse heads [CUBESPACE].

Albedo is the error a coarse head cannot reject. A head facing the Earth sees sunlight reflected from the sunlit part of the disc beneath it. A flat plate facing nadir at 513 km has a view factor to the Earth of $(R_E/r)^2 = 0.857$; with an Earth albedo of 0.30 [assumed, a commonly used mean], the reflected irradiance under the subsolar point reaches 0.257 of the direct solar value. If the Sun is horizontal and the whole Earth view were lit, the composite vector would tilt 14.4° towards nadir; near the terminator, where only part of the view is lit, the error is smaller. Problem 5.5 works the gentler case near the terminator. The simulator models no albedo, so its coarse sun vector is better than a flight unit's would be by an amount that depends on the attitude; COARSE_SUN pointing (Chapter 9) is the mode most exposed, because it relies on the CSS.

---

## 5.4 Star trackers

### 5.4.1 Optics, centroiding and noise-equivalent angle

A star tracker is a small camera with a lens of a few centimetres aperture, a detector of order a megapixel, and a processor that turns an image of stars into an attitude quaternion. Each star image is defocused slightly over a few pixels so that its centre can be found to a fraction of a pixel by centroiding. The centroid error of one star falls as the star's signal-to-noise ratio rises, and the attitude error about the two axes perpendicular to the boresight averages down roughly as $1/\sqrt{N}$ over the $N$ stars in the field. Rotation about the boresight is measured from the star pattern's rotation in the image, whose lever arm is the angular radius of the field, so the roll error is larger by a factor of roughly the inverse of the field half-angle in radians. For a field of order 10°, that factor is about 6–8.

The NST class of tracker that EOSAT-1's configuration anchors on illustrates the numbers: the MDA Space datasheet gives 6″ cross-boresight and 40″ about the boresight (1σ), a 10° × 12° field of view, a 5 Hz update and 0.35 kg [MDA-NST]. EOSAT-1's `aocs.yaml` copies the two NEA values and adds a thermo-elastic low-frequency error of 3″ per axis (1σ, correlation time about one orbit) and a mounting misalignment of 15″.

### 5.4.2 Star identification and lost-in-space

A tracker that has no prior attitude must identify the stars it sees by comparing the angles between them with a catalogue, the lost-in-space problem. Algorithms index the catalogue by geometric invariants of small star groups (the angles of pairs, triangles or quadrilaterals) so that a match can be looked up instead of searched for. TETRA, an open approach from MIT, uses hash tables keyed on such patterns [BROWN-2017]. Once identified, the tracker switches to a tracking mode that predicts where each star will appear in the next frame, which is faster and more tolerant of noise. NASA's monograph on star trackers covers the earlier history of these sensors and their error sources [NASA-SP-8026].

### 5.4.3 Exclusion angles, rate limits and availability

A tracker cannot see stars when bright light scatters into its optics. The baffle in front of the lens sets an exclusion half-angle for the Sun, smaller ones for the sunlit Earth limb and the Moon, and the tracker reports no solution while any of them is inside its cone. The second limit is rate: a star smears across pixels while the shutter is open, its signal per pixel falls, and above a rate of order one to a few degrees per second the tracker loses track. The third is time to first fix after power-on or after a loss of track; EOSAT-1's simulator uses 60 s (`aocs_basic._ST_BOOT_TIME`).

Availability over the orbit follows from geometry. For a nadir-pointing spacecraft the zenith direction sweeps the orbit plane once per orbit. If the Sun makes angle $\beta$ with the orbit plane, and $u'$ is the angle along the orbit from orbit noon, the angle between the Sun and the zenith is given by

$$\cos\theta = \cos\beta\cos u'$$

The tracker is blinded while $\theta < \varepsilon$, which happens over the arc $|u'| < \arccos(\cos\varepsilon/\cos\beta)$, so the fraction of the orbit blinded is

$$f = \frac{1}{\pi}\arccos\left(\frac{\cos\varepsilon}{\cos\beta}\right)$$

for $|\beta| < \varepsilon$, and zero otherwise. The minimum Sun angle over the orbit is $|\beta|$.

### Worked example 5.3 — Star-tracker availability on EOSAT-1

*Inputs.* ST1 boresight +Z (zenith), ST2 boresight (0, 0.707, 0.707), both on the +Z face (`geometry.yaml star_trackers`); nadir attitude; Sun exclusion 15° as configured (`geometry.yaml star_tracker_sun_exclusion_deg`, `aocs_basic._ST_EXCLUSION_DEG`) and 45° from the anchor datasheet's standard baffle [MDA-NST], proposed as extension E4; β over the year from the orbit model of `analysis/ch05_env.py`.

*Method.* The year's β range first: the orbit model (circular orbit, the configured TLE node advanced at the Sun-synchronous rate, a low-precision solar ephemeris) gives β from −31.17° (day 344, 10 December) to −20.75° (day 94, 4 April), against the O1 number log's −31.2° to −20.8°. Then the blinded fraction, by the closed form above and by stepping the orbit model through one orbit at 1 s on each extreme day, counting sunlit seconds with the Sun inside each cone.

*Result* (`analysis/ch05_sensors.py`, Figure 5.2).

**Table 5.2** — Star-tracker sun blinding in nadir pointing at the two β extremes.

| Case | ST1 minimum Sun angle | ST1 blinded, 15° | ST1 blinded, 45° | ST1 blind arc, 45° | ST2 minimum Sun angle | ST2 blinded (either cone) |
|---|---|---|---|---|---|---|
| β = −20.8° | 20.8° | 0.0 % | 22.7 % | 21.5 min | 65.8° | 0.0 % |
| β = −31.2° | 31.2° | 0.0 % | 19.0 % | 18.0 min | 76.2° | 0.0 % |

![Figure 5.2](figures/out/fig_S4_05_2_st_sun_angle.png)

**Figure 5.2** — Sun angle from the ST1 and ST2 boresights over one orbit in nadir pointing at the two β extremes. The gaps are eclipse, when the simulator does not test blinding.

*Sanity check.* The closed form and the orbit model agree to the first decimal at both extremes. ST1's minimum Sun angle equals |β|, as the geometry requires; ST2's is 45° + |β| because it is canted towards +Y, which in nadir pointing is the orbit normal on the side away from the Sun for this negative-β orbit. ST2's boresight is 135° from nadir; the Earth's angular radius at 513 km is 67.8°, so the limb stays 67.2° from ST2's boresight, well outside the configured 25° Earth exclusion.

With the configured 15° neither tracker is ever blinded in nadir pointing, and the dual-head design never has to hand over. With the datasheet's 45°, ST1 loses the Sun-side fifth of every orbit around orbit noon while ST2 keeps tracking, which is the design intent stated in the configuration's own comments. The volume keeps the configured value wherever it reproduces simulator output and uses 45° as `[EXTENSION]` E4 where availability is the subject; the open question is the author's (finding **S4-DR-07**, options in §5.7).

### 5.4.4 ECSS error terms and the filter's inputs

ECSS-E-ST-60-20C defines how a tracker's performance is specified, including the reference frames, the measurement conditions and the split of the error into bias, low-frequency and temporal terms [ECSS-E-ST-60-20C-R2]; the ECSS training material on star trackers summarises the same structure [ECSS-TRN-E60-ST]. Anyone feeding a datasheet to a filter or a budget needs to apply it in two ways.

First, find out what the number is. "0.05° 3σ" may be a total over three axes, a cross-boresight figure, or a per-axis figure, and its 1σ per-axis equivalent varies accordingly. As a 3σ total, it is 60″ 1σ; spread equally over three axes, 34.6″ per axis; over two cross-boresight axes, 42.4″ per axis. EOSAT-1's manual quotes 0.05° 3σ per camera (§2.1.3), which against the configured 6″ and 40″ NEA can only be a conservative system-level figure (configuration finding B6 in `EOSAT1_EXTENSIONS.md`).

Second, keep the temporal noise and the slow errors apart. The NEA averages down when fixes are combined; the misalignment and the low-frequency error do not. Figure 5.3 draws the three terms of the simulator's tracker model (`aocs_basic._st_measurement`) on one time axis: the 15″ static misalignment along body X of ST1, the low-frequency term wandering with a correlation time of 5670 s, and the 6″ NEA on top. EOSAT-1's MEKF keeps the two parts in separate matrices for this reason (`_R_nea`, which it divides by the number of fixes averaged, and `_R_bias`, which it does not); Chapter 8 shows what that split achieves and what it does not.

![Figure 5.3](figures/out/fig_S4_05_3_st_errors.png)

**Figure 5.3** — The three error terms of the simulator's star-tracker model over two orbits, ST1 about body X: static misalignment, low-frequency thermo-elastic error (3″ 1σ, 1/e time 5670 s) and NEA (6″ 1σ per fix).

---

## 5.5 Gyroscopes

### 5.5.1 MEMS, fibre-optic gyros and their error terms

A **MEMS** gyro is a vibrating silicon structure. A proof mass is driven to oscillate along one axis; rotation about a perpendicular axis produces a Coriolis force along the third axis, and the resulting motion is sensed capacitively. MEMS gyros are small, light and cheap, and tactical-grade units now reach angle random walk below 0.1 °/√h and bias instability below 1 °/h. Their bias depends on temperature, so a datasheet quotes a temperature coefficient or a residual after compensation; Fowee and colleagues measured thermally induced bias drift of a commercial IMU in vacuum, the condition a ground test in air does not reproduce [FOWEE-2018].

A **fibre-optic gyro** (FOG) sends light both ways round a coil of fibre. Rotation lengthens one path and shortens the other (the Sagnac effect), and the phase difference between the two beams is proportional to the rate. FOGs have lower noise and much better bias stability than MEMS parts of similar size, at higher mass, power and cost.

The error terms of either type are those of §5.1: a bias with its stability and temperature dependence, angle random walk, rate random walk, scale-factor error and non-linearity, misalignment, and a measurement range beyond which the output clips. Datasheets quote them in the units of the Allan-variance slopes: ARW in °/√h, bias instability in °/h, rate random walk in °/h/√h.

### Worked example 5.4 — Allan deviation of EOSAT-1's gyros

*Inputs.* Three descriptions of the same unit:

- **Configured model** (`aocs.yaml sensors.gyro`): ARW 0.001 °/√s (0.060 °/√h); bias a first-order Gauss–Markov process with steady-state σ 2.8 × 10⁻⁵ ° s⁻¹ (0.101 °/h) and τ = 1800 s; the MEKF is tuned on these values.
- **Simulator as coded** (`aocs_basic._gyro_measurement`): the same bias, but the white noise per sample is $\sigma = \mathrm{ARW}/\sqrt{\Delta t} + 0.0005$ ° s⁻¹, using `noise_dps` as an additive floor. At the 1 s tick this is 0.0015 ° s⁻¹ per sample, equivalent to an ARW of 0.0015 °/√s, 1.50 times the configured value.
- **Datasheet** (Epson M-G370PDG0 brief sheet, the part `aocs.yaml` names): ARW 0.06 °/√h, bias instability 0.8 °/h, range ±450 ° s⁻¹ [EPSON-G370].

*Method.* Analytic Allan deviation for each model (white term plus the Gauss–Markov formula for the first two, white term plus a flicker floor $0.664B$ for the datasheet); then synthetic rate records of 400 000 s at 1 Hz from each model (the datasheet's flicker floor synthesised as a sum of five Gauss–Markov terms with correlation times from 3 s to 30 000 s), processed with the overlapping estimator, and the ARW read back from the slope −½ region between 1 s and 10 s.

*Result* (`analysis/ch05_sensors.py`, Figure 5.4).

![Figure 5.4](figures/out/fig_S4_05_4_allan.png)

**Figure 5.4** — Allan deviation of the configured gyro model, the simulator's model as coded and the datasheet model: analytic curves and estimates from 400 000 s of synthetic data.

- The ARW read from the synthetic configured record is 0.00100 °/√s, within 0.1 % of the input; from the simulator-as-coded record it is 0.00150 °/√s.
- The configured Gauss–Markov term peaks at 0.062 °/h at T = 3434 s, where the ARW contribution is 0.061 °/h. An analyst who read that shoulder as a bias-instability floor would report B = 0.094 °/h.
- The datasheet floor is 0.531 °/h ($0.664 \times 0.8$), reached by the ARW line at T = 46 s. The synthetic datasheet record shows a minimum of 0.548 °/h between 300 s and 30 000 s, 3.2 % above the analytic floor, which is the expected ripple of a five-term flicker approximation.
- At T = 1000 s the datasheet model's Allan deviation is 0.543 °/h and the configured model's is 0.124 °/h; at T = 10 000 s, 0.532 against 0.063 °/h.

*Sanity check.* The slope −½ region reproduces the input ARW, which checks the estimator. The analytic and synthetic curves of the configured model agree within the scatter expected from a record about a hundred correlation times long (0.086 against 0.089 °/h near the peak). The units check: 0.001 °/√s × 60 = 0.060 °/√h.

The comparison is carried forward in later chapters. The datasheet's bias instability is 8.5 times the configured model's equivalent, which is the inconsistency recorded as extension E5; the configuration's own comment names the unit as "Epson M-G370 / Sensonor STIM class", and the manual calls it fibre-optic, which matches neither (finding B5). Chapter 8 shows that the difference roughly quadruples the attitude error after a tracker outage. The simulator's truth gyro is also noisier than the model the filter is tuned on, by a factor of 1.5 in ARW at the 1 s tick and more at shorter ticks; this is finding **S4-DR-08**, and Chapter 8 measures its effect on filter consistency. Finally, the configured Gauss–Markov bias averages down for averaging times beyond a few hours, which a real MEMS bias does not, so for long eclipse coasts and for bias calibration arcs the simulator is kinder than hardware.

### 5.5.2 Allan deviation in practice

Real gyro data needs care before the slopes mean anything. The record must be long, at least ten times the longest averaging time read from it, which for bias instability means hours. The input rate must be constant, normally zero on a vibration-isolated table, with Earth rate removed or included in the model. Temperature must be held, or the record will show a thermal drift as a rate random walk. The quantisation of the output appears as a slope −1 at the shortest averaging times. Finally, the slopes are only an aid to building a noise model: the quantities a filter needs are the ARW (for process noise on attitude), the rate random walk or the Gauss–Markov parameters (for process noise on bias), and the turn-on bias and temperature coefficient (for initial covariance and calibration).

### 5.5.3 Temperature, saturation and dead axes

EOSAT-1's configured gyro has a bias temperature coefficient of 2 × 10⁻⁶ ° s⁻¹ per kelvin about a 22 °C calibration point (`tempco_dps_per_k`). A 30 K excursion shifts the bias by 0.216 °/h, 3.5 times the configured Gauss–Markov peak and 0.41 times the datasheet floor. A filter that estimates bias tracks this shift as it develops; a filter that has lost its star tracker does not, which is one reason the bias calibration of commissioning (O1 card COM-003; Chapter 15) is repeated across the thermal seasons.

The configured range is 400 ° s⁻¹ (the datasheet gives 450). The simulator clips the measured rate there and flags saturation; a separation tumble of 14 ° s⁻¹ is 3.5 % of range and does not saturate. The configuration's own rationale for running detumble on the magnetometer rests on the clipping of a violent tumble; for EOSAT-1's expected tumble the stronger reasons are power, simplicity, and the fact that B-dot needs no attitude or rate knowledge at all (Chapter 9).

A gyro channel can also be off. The simulator models each axis as a separately powered unit; with one off, it reports zero on that axis and tells the MEKF to grow that axis's attitude covariance at 0.1 °/√s (`dead_axis_arw_dps_rtsec`), a hundred times the healthy ARW, so the filter stops trusting a rate it does not have.

---

## 5.6 GNSS receivers for attitude work

### 5.6.1 Position for field and nadir references

A single-antenna GNSS receiver gives position, velocity and time, and most attitude work on a small spacecraft depends on all three. The nadir direction, the LVLH frame of the nominal attitude, the reference field vector for the magnetometer and the Sun's direction all need the spacecraft's position; the ECI-to-ECEF rotation needs time. The sensitivities are small. A 10 m position error rotates the nadir direction by 10 m / 6891 km = 0.30″, negligible against any other term. A 1 ms timing error moves the spacecraft 7.61 m along track. The field reference is more sensitive, because the dipole field's direction changes over a distance of order the orbit radius: bounding the gradient by $1.5\,\delta r/r$, a 10 km position error (typical of an old two-line element set; a GNSS fix is far better) turns the reference field by up to 0.125°, which is comparable to a coarse sensor's noise.

EOSAT-1 carries one GNSS receiver on a zenith antenna (manual §2.1). The simulator models its time to first fix (60 s cold, 30 s warm, 5 s hot) and publishes an ECEF position, velocity and time solution.

### 5.6.2 The antenna look direction as a reference vector

When a spacecraft loses a sensor it was designed to depend on, other measurements can stand in. NEOSSat, a Canadian microsatellite, lost its single-string magnetometer and was recovered by using its single GPS antenna as a direction sensor: which GPS satellites the antenna tracked, and with what signal strength, told the operators which way the antenna was pointing, giving a second vector to pair with the Sun [EAGLESON-2018]. EOSAT-1's magnetometer is single-string too, and its manual says plainly that a magnetometer failure leaves B-dot and magnetic desaturation blind with no operator recovery (§2.1.1). The GNSS antenna is the one remaining candidate for a second vector; Chapter 12 works the recovery case, and Problem 5.8 gives the geometry.

### 5.6.3 Receivers as bought: speed and altitude limits

A catalogue GNSS receiver is built for use on the ground or in aircraft, and its firmware normally stops giving a solution above set limits of speed and altitude. EOSAT-1 moves at 7.6 km s⁻¹ at 513 km, far beyond any such limit, so a receiver bought without the limits lifted will power up, track and report no fix. NASA's survey of small-spacecraft technology says that GPS units need an export licence for the limits to be removed [NASA-SOA-2026]. What vendors publish varies: one CubeSat receiver kit's datasheet lists the limit as removed, one receiver's datasheet states tracking at up to 10 km s⁻¹, and the manufacturer's pages for a widely used receiver board say nothing either way [GS-GPSKIT; SPACEMANIC-CEL; NOVATEL-OEM719] `[read by text extraction; to be confirmed against the current documents]`.

The control lists treat receivers in two places. The dual-use entry for GNSS receiving equipment (7A005 in the shared list; 1-7.A.5 in Canada's Guide, to which item 5504 of Canada's list also points) covers receivers that use a government-specific decryption algorithm or adaptive antenna systems, which a civil single-antenna receiver does not have [GAC-ECL-GUIDE; EU-2021-821]. Receivers for launch vehicles and for airborne use above 600 m s⁻¹ appear in a separate missile-technology entry. Whether a civil receiver with its limits removed for orbital use is caught by any Canadian entry was not established for this edition and is recorded as unconfirmed. The practical rule is independent of that answer: the unlimited firmware is something the supplier decides to provide, its supply may need a permit in the supplier's country, and the purchase order has to ask for it in writing with the orbit stated. L1, Chapter 8, treats the classification; the notice in the front matter applies.

The test consequence is in Chapter 14 §14.2.4: a receiver has to be shown to give a fix at orbital dynamics on a GNSS signal simulator before integration, because a live-sky test on the roof passes with the limits still in place.

---

## 5.7 EOSAT-1's sensor suite

Table 5.3 collects EOSAT-1's attitude sensors with the values this book uses, their sources, and the error inputs Chapters 7, 8 and 11 take from them.

**Table 5.3** — EOSAT-1 attitude sensors: configured values and the inputs derived from them.

| Sensor | Configured value | Source | Derived input |
|---|---|---|---|
| Star trackers (2, +Z face; accuracy inside the 20″ export-list figure across the boresight, §6.6.3) | NEA 6″ cross, 40″ roll (1σ); LF 3″ per axis (1σ, 1/e ≈ 1 orbit); misalignment 15″; 1 Hz, 4 fixes per tick in FINE_POINT; boot 60 s | `aocs.yaml sensors.star_tracker`; `aocs_basic` | Filter R: NEA/n plus 15.3″ per axis not averaged (Ch. 8) |
| Star-tracker Sun exclusion | 15° configured; 45° datasheet standard baffle (E4) | `geometry.yaml`; [MDA-NST] | ST1 blinded 0 % (15°) or 19.0–22.7 % of each orbit (45°) |
| Gyros (3 single-axis units) | ARW 0.001 °/√s; bias GM σ 0.101 °/h, τ 1800 s; tempco 2 × 10⁻⁶ ° s⁻¹ K⁻¹; range 400 ° s⁻¹ | `aocs.yaml sensors.gyro` | Filter Q; simulator truth ARW 1.5× at 1 Hz (S4-DR-08) |
| Magnetometer (1, boom tip) | ±60 µT range, 10 nT resolution, 50 nT noise (1σ) | manual §2.1.1; `AOCSState.mag_noise` | Bias calibration needs more than one nadir orbit (S4-DR-06) |
| Coarse Sun sensor (6 heads) | Cosine heads, 0.02 full-scale noise, difference-and-normalise | manual §2.1.2; `aocs_basic._tick_css` | 1.36° per axis RMS; filter assumes 2° |
| GNSS receiver (1, zenith antenna) | TTFF 60/30/5 s cold/warm/hot | `aocs_basic`; manual §2.1 | Position for nadir, field and Sun references; firmware without speed and altitude limits to be ordered (§5.6.3) |

The design-review findings of this chapter are written up below with the analysis behind it and the options, in the form the series uses for findings; none is resolved in the text, and the configuration is not overridden.

**S4-DR-07 — Star-tracker Sun exclusion.** *Finding.* The configured 15° exclusion is a third of the anchor tracker's 45° standard-baffle value. With 15°, neither tracker is ever blinded in nadir pointing (Table 5.2), so the dual-head arrangement is never exercised; with 45°, ST1 is blinded for 18.0–21.5 min of every orbit and ST2 covers. *Options.* (a) Adopt 45° in `geometry.yaml` and `aocs_basic._ST_EXCLUSION_DEG`, accept a daily handover from ST1 to ST2, and check that FINE_POINT admission and the imaging plan tolerate it; (b) keep 15° and record that the design assumes the extended baffle (the datasheet lists 22° and 17.5° options), with the mass and length that implies; (c) keep 15° as a training simplification and say so in the manual. *Analysis.* Worked example 5.3; Chapter 8 (knowledge during a single-tracker outage); Chapter 12 (handover logic).

**S4-DR-08 — Gyro truth noise above the filter's model.** *Finding.* The simulator adds `noise_dps` (0.0005 ° s⁻¹) linearly to the per-sample ARW noise, so at the 1 s tick its truth gyro has an effective ARW of 0.0015 °/√s against the 0.001 °/√s the MEKF is tuned on. *Options.* (a) Treat `noise_dps` as a separate white term and add it in quadrature, and give the filter the same total; (b) keep the truth model and raise the filter's ARW to 0.0015 °/√s; (c) keep both and document the mismatch as a deliberate robustness margin. *Analysis.* Worked example 5.4; Chapter 8 measures the NEES with and without the floor.

**S4-DR-06 — Magnetometer calibration arc.** *Finding.* A scalar bias calibration from one orbit in nadir pointing leaves the orbit-normal bias uncertain to 65 nT (1σ), against 3–4 nT on the other axes. *Options.* Calibrate over a full day, or over one orbit with an attitude change (a slew, or the tumble of early LEOP), or accept the cross-track uncertainty and state its effect on TRIAD (Chapter 7). *Analysis.* Worked example 5.1.

---

## Summary

Every attitude sensor measures a direction, a rate or a position, with a bias, a scale factor, a misalignment and noise whose time behaviour decides how each is handled. The Allan deviation separates the gyro's noise processes by their slopes; it showed that EOSAT-1's configured gyro, its simulator truth model and the datasheet of the named part are three different gyros, with an 8.5× gap in bias instability and a 1.5× gap in white noise between the filter and the truth. The six-head coarse sun sensor, modelled as the simulator models it, gives 1.93° RMS, and real heads will be worse once albedo is included. Star-tracker availability is a closed-form geometry problem; with the datasheet's 45° baffle ST1 is blinded for about a fifth of every orbit and ST2 covers it, while the configured 15° hides that behaviour. A magnetometer's bias can be estimated without any attitude knowledge from the field's magnitude, provided the data arc puts field along every axis, which one orbit in nadir pointing does not. These sensor models are the inputs to Chapter 7's deterministic solutions and Chapter 8's filter.

---

## Problems

**5.1 Datasheet conversion.** A tracker datasheet quotes "accuracy 0.05° (3σ)" and nothing more. Give the 1σ per-axis value you would put into a filter if the figure is (a) a total over three axes, (b) a total over the two cross-boresight axes. Compare both with the NST's 6″ cross-boresight NEA and say what else the datasheet must tell you.

**5.2 Boom length.** An internal source on a spacecraft has a dipole moment of 0.01 A m². Find the distance at which its field drops to 50 nT (a) on the dipole axis, (b) in the equatorial plane. Then find the field of EOSAT-1's configured residual dipole on its axis at 0.3 m.

**5.3 A 13:30 orbit.** Use the orbit model of `analysis/ch05_env.py` with the node shifted to a 13:30 local time of ascending node. Find the year's β range, ST1's blinded fraction with the 45° baffle at the smallest and largest |β|, and ST2's blinded fraction at the largest β. What would you change in EOSAT-1's tracker layout for this orbit?

**5.4 Thermal bias.** Using `tempco_dps_per_k`, find the gyro bias shift for a 30 K excursion from the calibration temperature, in °/h, and compare it with the configured Gauss–Markov peak of Worked example 5.4 and with the datasheet's bias-instability floor.

**5.5 Albedo.** A coarse sun-sensor head faces nadir at 513 km while the Sun is horizontal. Taking an Earth albedo of 0.30 and assuming that a quarter of the head's Earth view is sunlit near the terminator, find the ratio of albedo to direct irradiance on that head and the resulting error in the composite sun vector. Repeat for the subsolar case with the whole view sunlit.

**5.6 Detumble sensor.** A separation tumble of 14 ° s⁻¹ is expected. What fraction of the configured gyro range is it? Give two reasons, other than gyro saturation, for running EOSAT-1's detumble on the magnetometer.

**5.7 Coarse knowledge.** Using the per-axis CSS error of Worked example 5.2 and the magnetometer noise, estimate the coarse attitude knowledge available from the Sun and the field together when they are 90° apart, and compare it with the 1.5° pointing σ configured for COARSE_SUN. (Chapter 7 gives the TRIAD covariance; use its result for equal 2° errors as a check.)

**5.8 GNSS references.** Find the change in the nadir direction caused by a 10 m position error, the along-track position error caused by a 1 ms time error, and an upper bound on the reference-field direction error caused by a 10 km position error, using the dipole gradient bound of §5.6.1.

### Answers

5.1 (a) 34.6″; (b) 42.4″ (60″ total 1σ in both cases). Both are far above 6″, so the figure is a system or worst-case value; the datasheet must say which axes, which statistics and whether bias and low-frequency terms are included. 5.2 (a) 0.342 m; (b) 0.271 m; EOSAT-1 residual at 0.3 m on axis 83 nT. 5.3 β from +17.5° to +28.7°; ST1 blinded 23.4 % (|β| = 17.5°) and 20.2 % (|β| = 28.7°); ST2 blinded 29.8 % at β = +28.7°, minimum Sun angle 16.3°, because the Sun is now on the +Y side; cant ST2 towards −Y. 5.4 0.216 °/h; 3.5 times the configured peak; 0.41 times the datasheet floor. 5.5 Ratio 0.064, error 3.7°; subsolar ratio 0.257, error 14.4°. 5.6 3.5 %; B-dot needs no attitude or rate knowledge, and draws less power with fewer units on. 5.7 With the field as the primary vector, the field direction noise is 0.058–0.116° per axis (50 nT over 49.5–24.7 µT) and the error about the field direction is the CSS per-axis error, 1.36°; RSS 1.37° at the weakest field, comparable to the 1.5° configured for COARSE_SUN. Chapter 7's TRIAD formula gives 3.46° RSS for 2° on each vector at 90°, the pessimistic case. In flight the field-model error dominates the 50 nT noise in the field term. 5.8 0.30″; 7.61 m; 0.125°.

---

## References

Inline keys refer to the volume's `SOURCES.md`, where each entry carries its full citation, URL and date checked.

- [ALKEN-2021] Alken et al., IGRF-13, *Earth, Planets and Space* 73, 49 (2021).
- [BROWN-2017] Brown, Stubis and Cahoy, "TETRA: Star Identification with Hash Tables", SmallSat 2017.
- [CUBESPACE] CubeSpace Satellite Systems, product range.
- [DIGREGORIO-2018] DiGregorio, "Improved Model for Low Cost Sun Sensor Attitude Filtering", SmallSat 2018.
- [EAGLESON-2018] Eagleson et al., "Single GPS Antenna Attitude Vector Pair — NEOSSat Recovery", SmallSat 2018.
- [ECSS-E-ST-60-10C] ECSS, *Control performance* (2008).
- [ECSS-E-ST-60-20C-R2] ECSS, *Star sensor terminology and performance specification*, Rev.2 (2019).
- [ECSS-E-ST-60-21C] ECSS, *Gyro terminology and performance specification*.
- [ECSS-TRN-E60-ST] ECSS training, *E60 Control engineering: Star tracker* (2019).
- [EPSON-G370] Seiko Epson, M-G370PDG0 IMU brief sheet, Rev 1.1 (2022).
- [FOWEE-2018] Fowee et al., "Characterizing COTS IMU Performance in High Vacuum", SmallSat 2018.
- [HONG-2018] Hong, "In-Flight Magnetometer Calibration with Temperature Compensation for PHOENIX CubeSat", SmallSat 2018.
- [MDA-NST] MDA Space, Nano Star Tracker datasheet NST-2027.
- [NASA-SP-8018] NASA, *Spacecraft Magnetic Torques*, SP-8018 (1969).
- [NASA-SP-8026] NASA, *Spacecraft Star Trackers*, SP-8026 (1970).
- [NASA-SP-8047] NASA, *Spacecraft Sun Sensors*, SP-8047 (1970).
- EOSAT-1 configuration and simulator source [EOSAT1-CFG], [EOSAT1-SIM].

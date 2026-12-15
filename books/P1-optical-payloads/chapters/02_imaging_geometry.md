# Chapter 2 — Imaging Geometry, Coverage and Revisit

> **Recommended background.** Chapter 1 of this book; D1, *Concurrent Spacecraft Design*, orbit and coverage chapters; OpenStax *University Physics Volume 3* for the geometry of small angles. Numbers in this chapter come from `analysis/ch02_geometry.py`, `analysis/ch02_revisit.py` and `analysis/ch02_sun_glint.py`, and are listed with their checks in `analysis/NUMBERS_ch02.md`.

Before an instrument can be designed, the engineer has to know exactly how it will look at the Earth: how large each pixel is on the ground at nadir and at the edge of the swath, how fast the ground moves under the instrument, how often a given place comes into view, where the Sun is when it does, and how well the pixels can be placed on a map. These are questions of geometry, and they have exact answers for a given orbit and field of view. This chapter derives them, works them for EOSAT-1, and turns several of them into constraints that later chapters and other volumes must respect. Two of the answers expose problems in the baseline, the Sun-glint exposure of the eastern swath and the band-to-band offset caused by Earth rotation, and they are recorded as design-review findings.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Derive nadir and off-nadir GSD and swath on a spherical Earth and quantify the flat-Earth error.
2. Compute the velocity-matched line rate of a pushbroom, including Earth rotation, and the along-track sampling that follows from a fixed line rate.
3. Compute revisit and access for a swath from a Sun-synchronous orbit, analytically and by ground-track simulation, and explain repeat cycles.
4. Compute solar zenith and Sun-glint geometry along the track and turn them into imaging constraints.
5. Compare pushbroom, whiskbroom and framing (step-and-stare) acquisition.

---

## 2.1 Acquisition geometries

Framing, pushbroom and whiskbroom acquisition are the ways in common use of building a two-dimensional image from orbit (Figure 2.1).

![Figure 2.1](figures/out/fig_P1_02_1_acquisition_modes.png)

**Figure 2.1** — Framing, pushbroom and whiskbroom acquisition. The framing camera exposes a two-dimensional patch at once; the pushbroom images one line across track and lets the orbital motion build the second dimension; the whiskbroom sweeps a few detectors across track with a scan mirror.

### 2.1.1 Framing (step-and-stare)

A framing camera uses a two-dimensional detector and exposes a rectangular patch of ground at once, as a hand-held camera does. Successive frames are triggered so that their footprints overlap slightly along track. The exposure time is limited by image motion: the ground moves about 7 km/s under a low satellite, so at a 4 m GSD the image crosses one pixel in about 0.6 ms unless the spacecraft is slewed to hold the scene still (the "stare" of step-and-stare). Planet's Dove and SuperDove and the TriScape100 are framing cameras; SuperDove places stripes of different filters over parts of one sensor, so each band is captured in a different frame and the bands are registered on the ground [PLANET-SPECS], [SIMERA-TS100]. The advantages are a simple, rigid geometry inside each frame and the freedom to use commercial area sensors. The costs are a frame width set by the sensor's short dimension, and per-band timing offsets when the filters are striped.

*[Source: PLANET-SPECS Table 1-A (split-frame and butcher-block filters, frame sizes); SIMERA-TS100 (frame sensor)]*

### 2.1.2 Pushbroom

A pushbroom uses one long linear array per band, laid across the ground track. Each readout is one line of the image, and the orbital motion moves the footprint one line further along track by the next readout. The integration time can approach the whole line period, so a pushbroom collects light for milliseconds per pixel where a non-staring framing camera at the same GSD collects it for a fraction of that. Landsat 8 OLI is a pushbroom with a normal multispectral integration time of 3.6 ms [KNIGHT2014]; HawkEye's typical exposure is 4.1 ms [HAWKEYE]; EOSAT-1's configured line period is 4.098 ms. The costs are a geometry that depends on the spacecraft's motion during the whole acquisition (attitude errors appear as line-to-line distortion) and the need for very long detector lines or many butted modules for a wide swath.

### 2.1.3 Whiskbroom and scanners

A whiskbroom uses a few detectors per band and a rotating or oscillating mirror that sweeps their footprint across track. A scan covers the whole swath, and successive scans are stacked along track. Scanners give very wide fields from small detectors and were the standard design before long linear arrays existed. Their dwell time per pixel is short (the scan has to cross the whole swath in one along-track pixel time), and their footprint grows towards the edge of each scan, so consecutive scans overlap at the edges in a pattern known as the bow-tie (Section 2.2.3).

EOSAT-1 is a pushbroom (manual 06 §1): four lines of 8192 pixels, one per band, read out together at the configured line rate.

---

## 2.2 Ground sampling

### 2.2.1 IFOV, GSD and the flat-Earth approximation

A detector pixel of pitch $p$ behind a lens of focal length $f$ subtends the instantaneous field of view

$$\mathrm{IFOV} = \frac{p}{f}$$

which for EOSAT-1 is 5.5 µm / 84.5 mm = 65.09 µrad (0.00373°). At nadir, from altitude $h$, it covers $h\cdot\mathrm{IFOV}$ = 33.39 m at 513 km. On a flat Earth, a pixel seen at nadir angle $\eta$ lies at slant distance $h/\cos\eta$, and its footprint is stretched along the line of sight by a further $1/\cos\eta$ because the ground is tilted relative to the beam. The cross-track and along-track GSDs are

$$\mathrm{GSD}_{x} = \frac{h\,\mathrm{IFOV}}{\cos^{2}\eta}$$

$$\mathrm{GSD}_{y} = \frac{h\,\mathrm{IFOV}}{\cos\eta}$$

At EOSAT-1's half-field of 14.928° these give 35.8 m and 34.6 m at the swath edge.

### 2.2.2 Spherical Earth: swath, edge GSD and slant range

On a spherical Earth of radius $R_E$ the geometry is a triangle with corners at the Earth's centre, the satellite (at radius $r = R_E + h$) and the target (Figure 2.2). For a nadir angle $\eta$ the elevation $\varepsilon$ of the satellite seen from the target follows from the law of sines,

$$\cos\varepsilon = \frac{r}{R_E}\sin\eta$$

the Earth central angle between the sub-satellite point and the target is

$$\lambda = 90^{\circ} - \eta - \varepsilon$$

and the slant range is

$$D = R_E\,\frac{\sin\lambda}{\sin\eta}$$

The ground distance from nadir is $R_E\lambda$, and the swath is twice that at the half-field. The pixel footprint along the line of sight is $D\cdot\mathrm{IFOV}/\sin\varepsilon$, and perpendicular to it $D\cdot\mathrm{IFOV}$:

$$\mathrm{GSD}_{x} = \frac{D\,\mathrm{IFOV}}{\sin\varepsilon}$$

$$\mathrm{GSD}_{y} = D\,\mathrm{IFOV}$$

As $R_E \to \infty$ these reduce to the flat-Earth forms, since $\varepsilon \to 90^{\circ} - \eta$ and $D \to h/\cos\eta$.

![Figure 2.2](figures/out/fig_P1_02_2_swath_geometry.png)

**Figure 2.2** — Spherical-Earth swath geometry. The nadir angle η, the elevation ε at the target, the Earth central angle λ and the slant range D close the triangle. EOSAT-1's values at 513 km are in the box; angles in the drawing are exaggerated.

#### Worked Example 2.1 — EOSAT-1 GSD and swath at 503, 513 and 530 km

**Inputs.** $N$ = 8192, $p$ = 5.5 µm, $f$ = 84.5 mm (`payload.yaml`); altitudes 503, 513 and 530 km (the propagated range and mean in the `orbit.yaml` comment); $R_E$ = 6371.0 km (`orbit.yaml: earth_radius_km`).

**Method.** Half-field $\eta_{max} = \arctan(Np/2f)$ = 14.928°. Flat-Earth swath $2h\tan\eta_{max}$; spherical swath $2R_E\lambda(\eta_{max})$ with $\lambda$ from the triangle; edge GSDs from Section 2.2.2. The slant range is computed twice, by the law of sines and by the law of cosines $D^2 = r^2 + R_E^2 - 2rR_E\cos\lambda$.

**Result.** Table 2.1 gives the geometry at the three altitudes.

**Table 2.1** — EOSAT-1 imaging geometry over the altitude range (`analysis/ch02_geometry.py`).

| Altitude (km) | Nadir GSD (m) | Swath flat / spherical (km) | Edge GSD cross / along (m), spherical | Edge GSD cross / along (m), flat | Edge slant range (km) | View zenith at edge (°) |
|---|---|---|---|---|---|---|
| 503 | 32.74 | 268.2 / 269.0 | 35.4 / 34.0 | 35.1 / 33.9 | 522.0 | 16.14 |
| 513 | 33.39 | 273.5 / 274.3 | 36.1 / 34.7 | 35.8 / 34.6 | 532.4 | 16.16 |
| 530 | 34.50 | 282.6 / 283.5 | 37.3 / 35.8 | 36.9 / 35.7 | 550.1 | 16.20 |

**Sanity check.** The two slant-range routes agree to the printed digit at all three altitudes. The flat swaths reproduce the manual's 268, 273 and 283 km (06 §2.2). The spherical corrections are small and of the expected sign: the curved Earth falls away from the beam, so the edge footprint grows by 0.8 % across track and 0.3 % along track relative to the flat values, and the view zenith angle at the ground (16.16°) is 1.23° larger than the nadir angle at the satellite (14.928°), the 1.23° being the Earth central angle to the swath edge.

Figure 2.3 shows the GSD across the whole swath at 513 km. The cross-track GSD grows by 8 % from nadir to the edge, and the along-track GSD by 4 %. The pixels are therefore not square away from nadir even when the line rate makes them square at nadir; products resampled to a map grid inherit a resolution that varies across the swath.

![Figure 2.3](figures/out/fig_P1_02_3_gsd_across.png)

**Figure 2.3** — Cross-track and along-track GSD across EOSAT-1's swath at 513 km, spherical Earth, with the flat-Earth cross-track value for comparison.

### 2.2.3 Off-nadir viewing and the bow-tie

When an instrument looks off nadir, by rolling the spacecraft or by a scan mirror, the same equations apply with a larger $\eta$, and the growth accelerates: $1/\cos^2\eta$ is 1.07 at 15°, 1.33 at 30° and 2.0 at 45° on a flat Earth, and more on a sphere. For a whiskbroom this growth means each scan's footprint is wider at its ends than at its centre, so consecutive scans overlap at the swath edges and leave the familiar bow-tie pattern in the raw data, which ground processing must remove. For a rolled pushbroom it means the far edge of the rolled swath has much coarser pixels than the near edge (Problem 2.6 finds 44.3 m across track at the far edge of a swath rolled by 12.93°). EOSAT-1's planner limits the capture roll to half the FOV (`planner.yaml: max_off_nadir_deg = 14.928`), so in normal operations every image is taken with the target inside the nadir swath.

---

## 2.3 The pushbroom in motion

### 2.3.1 Ground speed and line rate

For a circular orbit of radius $r$ the orbital speed is $\sqrt{\mu/r}$, and the sub-satellite point on a non-rotating Earth moves at

$$v_g = \sqrt{\frac{\mu}{r}}\;\frac{R_E}{r}$$

A pushbroom produces square pixels at nadir when it reads one line in the time the ground moves one GSD:

$$f_{line} = \frac{v_g}{\mathrm{GSD}} = \frac{v_g\,f}{h\,p}$$

The line period $1/f_{line}$ is the longest integration time that does not blur the image by more than one pixel along track. Longer exposures need time-delay integration (Chapter 5) or a slew.

### 2.3.2 Earth rotation, yaw steering and band-to-band timing

The Earth turns under the orbit at $\omega_E$ = 7.292 × 10⁻⁵ rad/s, so its surface moves east at $\omega_E R_E\cos\phi$, 465 m/s at the equator. Relative to the ground, the instrument's footprint therefore moves with the vector difference between the orbital ground velocity and the surface velocity. The speed changes slightly, which changes the velocity-matched line rate, and the direction changes, so the ground drifts across the detector columns at a **crab angle** $\psi_c$ from the along-track axis of an instrument aligned with the orbit. At the equator on an ascending pass the crab angle has the closed form

$$\tan\psi_c = \frac{\omega_E R_E\sin i}{v_g - \omega_E R_E\cos i}$$

which for EOSAT-1 ($i$ = 97.39°, $v_g$ = 7.0423 km/s) is 3.71°.

A crab angle shears the image: each line is displaced slightly across track from the previous one. On its own, a known, smooth shear is removed in ground processing. Its effect on **band-to-band registration** is harder to ignore. In EOSAT-1's focal plane the four band lines lie side by side, a distance $d$ apart (Chapter 8 sets $d$) [EXTENSION X-03]. A ground point is seen by the second band a time $\Delta t$ after the first, the time the image takes to cross the gap:

$$\Delta t = \frac{d}{p}\,\frac{\mathrm{GSD}}{v_{rel}}$$

During that time the ground has also moved across track, by

$$\Delta x = \frac{d}{p}\,\tan\psi_c \quad \mathrm{(pixels)}$$

**Yaw steering** rotates the spacecraft about the nadir axis by the crab angle, so that the detector columns follow the ground's relative motion. It removes the shear and the band offset together, at the cost of a yaw profile that varies around the orbit (the crab angle falls from 3.71° at the equator to 0.84° at 75° latitude and to zero where the ground track turns) and an attitude-control mode that EOSAT-1 does not currently have. Without it, the offset is corrected on the ground from the known geometry, which is possible but makes registration depend on a correction model rather than on the focal-plane metrology alone.

### 2.3.3 Square pixels, oversampling and EOSAT-1's 244 Hz

#### Worked Example 2.2 — Line rate and along-track sampling

**Inputs.** $\mu$ = 398 600.4418 km³ s⁻²; $r$ = 6371.0 + 513 = 6884 km; GSD 33.39 m (WE 2.1); configured `line_rate_hz = 244`; $\omega_E = 2\pi/86\,164.0905$ s; $i$ = 97.39°.

**Method.** $v_g$ and $f_{line}$ from Section 2.3.1; oversampling ratio $244/f_{line}$; along-track sample spacing $v_g/244$; image motion during one line period $f_{line}/244$ pixels. Earth rotation by vector subtraction of the surface velocity along the ascending pass at six latitudes.

**Result.** The ground speed is 7.0423 km/s and the velocity-matched line rate 210.9 Hz (line period 4.741 ms). The configured 244 Hz, sized at the retired 450 km altitude, oversamples along track by 1.157: the instrument takes a line every 28.9 m of ground track while its pixels are 33.39 m across, and the image moves 0.864 pixel during each 4.098 ms line. Over the altitude range the matched rate runs from 215.6 Hz at 503 km to 203.4 Hz at 530 km. Table 2.2 adds the effect of Earth rotation along the ascending pass.

**Table 2.2** — Effect of Earth rotation on the ascending pass (`analysis/ch02_geometry.py`).

| Latitude (°) | Ground-relative speed (km/s) | Change from 7.0423 km/s | Crab angle (°) | Matched line rate (Hz) |
|---|---|---|---|---|
| 0 | 7.1170 | +1.06 % | 3.71 | 213.1 |
| 15 | 7.1160 | +1.05 % | 3.58 | 213.1 |
| 30 | 7.1132 | +1.01 % | 3.21 | 213.0 |
| 45 | 7.1094 | +0.95 % | 2.60 | 212.9 |
| 60 | 7.1056 | +0.90 % | 1.81 | 212.8 |
| 75 | 7.1028 | +0.86 % | 0.84 | 212.7 |

**Sanity check.** Solving $f_{line}(h) = 244$ Hz for altitude gives 449.6 km, which reproduces the 450 km at which `payload.yaml` sized the line rate. The closed-form equatorial crab angle equals the vector result. Earth rotation changes the matched line rate by about 1 %, much less than the 15.7 % oversampling, so for EOSAT-1 the altitude change sets the oversampling and rotation is a minor correction.

Oversampling has uses. It makes the along-track sampling finer than the pixel, reduces aliasing along track and shortens the integration time per line, which reduces along-track smear. It costs data rate (95.9 instead of 82.9 Mbit/s raw) and, for a fixed integration-time fraction, signal. The open owner decision recorded in `payload.yaml` is whether to re-derive the line rate for 513 km; this book keeps the configured 244 Hz and treats the full line period of 4.098 ms as the nominal integration time [X-07].

> **Design-review finding P1-DR-02 — band-to-band offset from Earth rotation.**
> *Observation.* For a line spacing of 100 µm (18.18 lines) the second band sees a ground point 85.3 ms after the first, by which time Earth rotation has moved the point 1.18 pixels (39.4 m) across track at the equator; at 500 µm the offset is 5.90 pixels. Requirement PLR-09 of Chapter 1 asks for registration within 0.2 pixel. The offset varies with latitude (it is proportional to $\tan\psi_c$, from 3.71° at the equator to 0.84° at 75°), so it cannot be removed by a fixed focal-plane alignment.
> *Options.* (a) Keep the band lines as close together as the filter technology allows and correct the residual on the ground with a geometric model driven by orbit and attitude telemetry; (b) add a yaw-steering mode to the AOCS (S4) so that the offset is removed on board; (c) relax PLR-09 to apply only after ground correction and verify the correction in flight.
> *Recommendation.* (a) with (c), because it needs no new attitude mode and the correction is deterministic; Chapter 8 sets the line spacing and the residual budget.

---

## 2.4 Coverage and revisit

### 2.4.1 Coverage fraction and mean revisit

A nadir-pointing pushbroom covers a strip one swath wide along its ground track. At the equator, each ascending pass crosses the equator at the ground-track angle $\psi$ (measured from the equator, in the Earth-fixed frame), so it covers a stretch of equator $w/|\sin\psi|$ long for a swath $w$. With $n$ passes a day spread around the equator, the fraction of the equator covered per day is

$$F = \frac{n\,w}{2\pi R_E\,|\sin\psi|}$$

If the passes fall at effectively random longitudes from day to day, the mean time between visits to a fixed point is $1/F$ days. At latitude $\phi$ the circumference shrinks by $\cos\phi$ and the ground-track angle changes, so $F$ grows until neighbouring swaths overlap.

For EOSAT-1, only ascending passes are in daylight (the local time of the ascending node is 10:01, O1 NUMBER_LOG), so $n$ is the 15.24 revolutions per day of the TLE mean motion. The ground-track angle at the ascending node, on the rotating Earth, is 101.09°, so each pass covers 279.6 km of equator with the 274.3 km spherical swath, and $F$ = 0.1064 per day: a mean revisit of 9.40 days at the equator (NUMBERS.md H5).

### 2.4.2 Repeat cycles and sub-cycles

The mean motion of 15.24 revolutions per day is 381 revolutions in 25 days, so the ground track repeats exactly every 25 days. Within the cycle the tracks do not fall at random: successive days' tracks shift by a fixed fraction of the spacing between neighbouring tracks, and after 4 days a track falls close to an earlier one. The equatorial gaps between visits are therefore not spread around 9.4 days; they are mostly 4 days, with a long gap that completes the 25-day cycle. HawkEye's orbit, by contrast, is described as a 9-day repeat [HAWKEYE]. The choice of repeat cycle is a mission-design decision that trades uniform revisit against the spacing of the tracks; S5, *Orbit Determination, Control and Propulsion*, owns it for EOSAT-1.

### 2.4.3 Ground-track simulation

The coverage-fraction formula gives only the mean. A simulation also gives the distribution of gaps. The script propagates a circular orbit at the TLE mean motion and inclination, with the node precessing at the Sun-synchronous rate of 0.98565° per day and the Earth turning at the sidereal rate, samples the ascending half of every orbit every 2 s for 50 days (two repeat cycles), and records a visit whenever a target lies within the half-swath Earth central angle of 1.2336° of the sub-satellite point. 720 targets are spread around each of six latitude circles.

#### Worked Example 2.3 — Revisit at the equator and with latitude

**Inputs.** Swath 274.3 km (WE 2.1); 15.24 rev/day and 97.39° (`orbit.yaml`); daylight on ascending passes only (LTAN 10:01).

**Method.** Coverage-fraction estimate (Section 2.4.1) and ground-track simulation (Section 2.4.3). Mean revisit from the simulation is the reciprocal of the visit rate, as in H5.

**Result.** Table 2.3 compares the two methods from the equator to 75°.

**Table 2.3** — Revisit of the EOSAT-1 nadir swath on daylight passes (`analysis/ch02_revisit.py`).

| Latitude (°) | Mean revisit, simulation (d) | Coverage estimate (d) | Median gap (d) | Longest gap (d) | Expected wait, 30 % clear (d) |
|---|---|---|---|---|---|
| 0 | 9.40 | 9.40 | 4.00 | 21.00 | 28.1 |
| 15 | 9.08 | 9.07 | 4.00 | 21.00 | 26.6 |
| 30 | 8.12 | 8.12 | 4.00 | 16.99 | 23.6 |
| 45 | 6.60 | 6.59 | 4.00 | 16.99 | 19.1 |
| 60 | 4.58 | 4.58 | 4.00 | 8.99 | 13.3 |
| 75 | 2.13 | 2.13 | 0.98 | 4.00 | 6.1 |

**Sanity check.** The two methods agree to 0.01 day at every latitude. At the equator the minimum and median gap are both 4 days, the sub-cycle, and the longest gap is 21 days, so that 4 + 21 = 25 days, the repeat cycle. The equator reproduces the baseline check's 9.39-day simulation (H5) to 0.1 %, the small difference coming from that script's coarser sampling around the node. At 75° neighbouring swaths begin to overlap and the median gap drops to 0.98 day, fifteen orbital periods, as passes on consecutive days cover the same point.

Figure 2.4 shows the distribution of gaps at the equator and the change of revisit with latitude.

![Figure 2.4](figures/out/fig_P1_02_4_revisit.png)

**Figure 2.4** — Left: distribution of gaps between visits at the equator; most gaps are 4 days, the rest 17 or 21 days. Right: mean revisit, longest gap and expected wait for a clear view (30 % clear-sky probability) against latitude, with the coverage-fraction estimate as open squares.

### 2.4.4 Cloud and the effective revisit

An ocean-colour image is useful only if the scene is cloud-free, and much of the ocean is cloudy much of the time. If each visit has an independent probability $p$ of a clear view, the number of visits until the first clear one is geometric with mean $1/p$, and a first estimate of the wait is the mean revisit divided by $p$: 31.3 days at the equator for $p$ = 0.3. The simulation's visit sequences give a better estimate, by drawing a random start time and random clear or cloudy outcomes for each later visit: 28.1 days at the equator and 19.1 days at 45°. The simple estimate is longer because it uses the pooled visit rate across all targets, while visits are unevenly shared among targets within the repeat cycle. Either way the conclusion is the same: a single EOSAT-1 sees a given low-latitude ocean point clearly about once a month. Mapping fronts that move over days therefore needs either a constellation, pointing agility (Problem 2.6), or a science objective framed around the clear views that do occur. This is a mission-level trade that the STM of Chapter 1 should carry, and it is the strongest argument for the wide swath that the 513 km altitude gives.

---

## 2.5 Illumination geometry

### 2.5.1 Solar zenith along a Sun-synchronous orbit

A Sun-synchronous orbit keeps its plane at a fixed angle to the Sun direction, so the local solar time at which it crosses a given latitude is the same every day. In a frame that rotates with the Sun (the $x$ axis towards the Sun's right ascension, $z$ along the Earth's spin axis) the orbit plane is fixed, and the local solar time of the sub-satellite point depends only on its right-ascension offset from the Sun; the Earth's rotation does not enter. For EOSAT-1, with the ascending node at 10:01 local time, the node lies 29.75° west of the Sun's meridian. The solar zenith angle at the sub-satellite point at latitude $\phi$ and hour angle $H$ is

$$\cos\theta_s = \sin\phi\,\sin\delta + \cos\phi\,\cos\delta\,\cos H$$

with $\delta$ the solar declination. At the equator at the equinoxes the solar zenith at 10:01 is 29.7°; at the solstices it is 37.2°. Moving north along the ascending pass, the local time changes slowly and the latitude changes quickly, so the solar zenith reaches its minimum near the subsolar latitude and grows towards the poles (Figure 2.5).

### 2.5.2 Sun glint

Over water the Sun's specular reflection, the glint, can be many times brighter than the water-leaving signal and saturates or contaminates the affected pixels [KAY2009]. For a flat sea the geometry is exact: the Sun direction $\hat{s}$ reflected about the local vertical $\hat{n}$ gives the specular direction

$$\hat{r} = 2(\hat{s}\cdot\hat{n})\,\hat{n} - \hat{s}$$

and the **glint angle** $\theta_g$ is the angle between $\hat{r}$ and the direction from the ground point to the satellite, $\hat{v}$:

$$\cos\theta_g = \hat{r}\cdot\hat{v}$$

At nadir $\hat{v} = \hat{n}$ and the glint angle equals the solar zenith angle. Across the swath it falls on the side towards the Sun, because the specular point lies between the sub-satellite point and the sub-solar point. Waves spread the glint over a range of angles that grows with wind speed, so a practical constraint is a minimum glint angle below which pixels are flagged; KAY2009 reviews how glint is corrected at tens-of-metres GSD and where correction fails. This chapter uses 20° as an illustrative limit to locate the problem; Chapter 9 sets the operational value.

*[Source: KAY2009 (glint geometry and correction for aquatic scenes at high and low spatial resolution)]*

### 2.5.3 Imaging windows and the planner's solar-elevation gate

#### Worked Example 2.4 — Solar zenith and glint along the day pass

**Inputs.** LTAN 10:01 (O1 NUMBER_LOG, derived from the RAAN in `orbit.yaml`); $i$ = 97.39°; 513 km; FOV 29.856°; planner gate `default_min_solar_elevation_deg = 10` (`planner.yaml`); declinations 0°, +23.44° and −23.44°.

**Method.** In the Sun-fixed frame, step the argument of latitude along the ascending half of the orbit; at each step compute the solar zenith at nadir, and the glint angle at 81 points across the swath from the vector formula, recording the minimum and the side of the track on which it occurs.

**Result.** Table 2.4 summarises the three seasons.

**Table 2.4** — Illumination and glint along the ascending pass (`analysis/ch02_sun_glint.py`).

| Season | Solar zenith at equator (°) | Planner gate met for latitudes | Minimum glint angle in swath (°), at latitude | Side | Glint angle < 20° for latitudes |
|---|---|---|---|---|---|
| Equinox | 29.7 | −79.5° to 72.4° | 12.1 at −4.0° | east | −21.3° to 12.9° |
| June solstice | 37.2 | −54.8° to 82.5° | 12.8 at 22.8° | east | 5.9° to 39.1° |
| December solstice | 37.2 | −82.5° to 48.5° | 6.2 at −29.2° | east | −48.9° to −9.4° |

**Sanity check.** The glint angle computed at nadir equals the solar zenith angle to 10⁻¹³, as specular geometry requires. The minimum always lies east of the track: at 10:00 local time the Sun is east of the local meridian, and the specular point lies towards it. (PLAN.md's sign check for this example said "west"; the computation corrects it.) The planner gate removes the high-latitude winter ends of the pass, as expected for a 10° solar-elevation limit.

![Figure 2.5](figures/out/fig_P1_02_5_sun_glint.png)

**Figure 2.5** — Solar zenith at nadir (solid) and minimum glint angle within the swath (dashed) along EOSAT-1's ascending pass, at the equinox and solstices. The shaded band marks glint angles below an illustrative 20° limit; the horizontal line marks the planner's 10° solar-elevation gate.

> **Design-review finding P1-DR-03 — Sun glint in the eastern swath.**
> *Observation.* In every season a band of latitudes about 35° wide sees glint angles below 20° in the eastern part of the swath, with minima of 6.2° to 12.8°. The planner enforces a solar-elevation gate but has no glint constraint (`planner.yaml: imaging`), so it will schedule ocean images whose eastern edge is glint-contaminated without flagging them.
> *Options.* (a) Accept the loss and mask glint-affected pixels in ground processing, giving up part of the swath in the affected latitude band; (b) add a glint-angle field to the planner's imaging opportunity so that the operator sees which part of an image will be affected and can prefer another pass; (c) roll the spacecraft away from the Sun for ocean targets in the affected band, which shifts the swath west and coarsens the far-edge pixels, and is limited by the planner's 14.928° roll limit; (d) tilt the instrument's line of sight along track, a design change to the instrument mount.
> *Recommendation.* (a) and (b) together: they cost nothing in hardware, and (b) is a planner change that O1's planning chapter can teach. Chapter 9 sets the glint limit from the radiometry.

---

## 2.6 Geolocation and pointing knowledge

A pixel's position on the ground is computed from the spacecraft's position, the instrument's line of sight in inertial space, and the time of the line. Errors in any of them move the pixel. It matters which attitude quantity enters. If the ground processor computes the line of sight from the commanded attitude, the attitude **control** error moves the pixels. If it uses the attitude the spacecraft **estimated** and telemetered, only the estimation (knowledge) error moves them, and the control error just shifts which ground was imaged. EOSAT-1's FINE_POINT mode holds pointing to 0.007° (1σ, `aocs.yaml`), which at 513 km is a ground displacement of 62.7 m, 1.88 GSD (NUMBERS.md H6). That is the right number for "will the target be in the swath", and the wrong number for geolocation if attitude telemetry is used.

#### Worked Example 2.5 — Geolocation from pointing control and from knowledge

**Inputs.** FINE_POINT pointing error 0.007° (1σ); star-tracker noise 6 arcsec across and 40 arcsec about the boresight, low-frequency bias 3 arcsec, mounting misalignment 15 arcsec (`aocs.yaml: star_tracker`); ST1 boresight along +Z, anti-parallel to the imager's −Z boresight (`geometry.yaml`); orbit position knowledge 10 m (assumed, GPS class; S5 to confirm); time-tag error 1 ms (assumed, GPS-disciplined clock); clock drift 12 ppm when free-running (`obdh.yaml`).

**Method.** Project each angular error to the ground: across-boresight terms at nadir ($h$ times the angle), the about-boresight term at the swath edge (half-swath times the angle, because a rotation about the imager's boresight swings the line about nadir). Add the orbit term directly and the timing term as ground speed times time error. Combine by root sum of squares, with and without the mounting misalignment, which in-flight calibration against landmarks removes.

**Result.** The control error gives 62.7 m (1.88 GSD). The knowledge budget is in Table 2.5.

**Table 2.5** — Geolocation knowledge budget at 513 km, 1σ (`analysis/ch02_geometry.py`).

| Term | Ground error (m) |
|---|---|
| Star-tracker noise across boresight (6 arcsec) | 14.9 |
| Star-tracker noise about boresight (40 arcsec), at swath edge | 26.6 |
| Star-tracker low-frequency bias (3 arcsec) | 7.5 |
| Imager-to-tracker alignment, before in-flight calibration (15 arcsec) | 37.3 |
| Orbit position knowledge (10 m, assumed) | 10.0 |
| Time tag (1 ms, assumed) | 7.0 |
| **RSS, before alignment calibration** | **50.3 (1.51 GSD)** |
| **RSS, after alignment calibration** | **33.7 (1.01 GSD)** |

**Sanity check.** The small-angle and exact-tangent projections of 0.007° agree to 0.1 m. The about-boresight star-tracker term is the largest after alignment, as expected for a tracker whose weak axis is the imager's yaw axis. Both totals meet PLR-10 (≤ 2 GSD) with knowledge, while the control error alone would leave little margin.

**What the budget assumes about the star tracker.** The whole budget rests on a tracker with 6 arcsec of noise across its boresight, which `aocs.yaml` takes from a named class of unit. That figure has two consequences outside optics. A star tracker with a specified accuracy of 20 arcsec or better is a listed item on Canada's Export Control List (item 1-7.A.4) and on the lists of the other Wassenaar states, so the tracker this budget needs is bought, shipped and documented under export control; L1 works the classification and records that the origin and datasheet values of EOSAT-1's tracker are unverified (finding L1-DR-11). A mission may prefer a coarser tracker that is not listed, or none. Table 2.6 repeats the budget for two alternatives, with every other term unchanged.

**Table 2.6** — Geolocation knowledge at 513 km with a coarser tracker and with none, 1σ (`analysis/ch02_geometry.py`; the attitude figures are assumptions taken from two public product documents and are not configuration values).

| Attitude knowledge | Across boresight (m) | About boresight, swath edge (m) | RSS after alignment calibration |
|---|---|---|---|
| EOSAT-1 as configured: 6 and 40 arcsec | 14.9 | 26.6 | 33.7 m (1.01 GSD) |
| Tracker of 30 and 200 arcsec [AAC-ST200, taken as 1σ] | 74.6 | 133.0 | 153.2 m (4.59 GSD) |
| No tracker: 0.3° per axis from sun sensors and a magnetometer [TENSOR-ADCS-MTQ] | 2686 | 718 | 2780 m (83 GSD) |

The 30 arcsec unit's datasheet labels its figures 3σ. Taken as 1σ, as in the table, they fail PLR-10 by a factor of 2.3; taken as 3σ they give about a third of 153 m, 51 m or 1.5 GSD, which passes with little margin. The reading of the datasheet decides the result, and the vendor is the one to ask. With no tracker the image is located to a few kilometres. An across-boresight error of 26.9 arcsec uses the whole 2 GSD by itself.

A mission that flies without a listed tracker therefore changes the method. It registers each strip to a coastline or to ground control points in processing, which is how many small imaging missions reach their stated accuracy, and it replaces PLR-10, which excludes ground control points, with a requirement on the registered product and a coarser one on the raw telemetry. Ocean colour makes that harder than land imaging, because open-ocean scenes have no landmarks; strips that begin or end over a coast can carry the correction along the pass. The choice is a mission-level trade between an export-listed unit and a ground-processing step, and it is made with S4 and with the compliance office before the tracker is ordered.

A bought, integrated attitude unit adds a caution. Its datasheet may state pointing "accuracy" without saying whether the number is control or knowledge, one sigma or three, per axis or total, or in which sensor configuration it holds; the two documents used for Table 2.6 differ on every one of those points. Before a geolocation budget uses a vendor's figure, the team asks for the knowledge error per axis at 1σ in the flight configuration, and for the attitude telemetry rate, and records the answers with their document and revision.

*[Source: `analysis/ch02_geometry.py` (variants); AAC-ST200; TENSOR-ADCS-MTQ; L1 Chapter 8 §8.7 for the export entry]*

The budget passes interface requirements to other volumes. S4 must telemeter the estimated attitude at the line rate, or at a rate that can be interpolated to it, and the imager-to-tracker alignment must be calibrated in flight (O1's commissioning cards are the natural place). S6 and S7 must time-tag each line from a GPS-disciplined clock. A free-running clock drifting at 12 ppm accumulates 1.04 s per day, which is 7.3 km of along-track error a day; without discipline, geolocation would fail within minutes of the last time correction.

Expressed the other way round, as Problem 2.7 asks, a 1 km geolocation requirement needs pointing knowledge of 0.112° at nadir, and 1 GSD needs 0.00373° (13.4 arcsec). The manual's 0.1° "full quality" threshold (06 §2.4) corresponds to 895 m on the ground, 26.8 GSD: acceptable for a 1 km product, far too coarse for a 33 m one. Chapter 7 separates the attitude-quality table into its pointing, stability and knowledge parts.

---

## Summary

EOSAT-1 is a pushbroom: four 8192-pixel lines read together, the orbital motion building the second dimension. At 513 km its nadir GSD is 33.39 m and its swath 273.5 km on a flat Earth or 274.3 km on a sphere; at the swath edge the pixels grow to 36.1 m across and 34.7 m along track, and over the 503–530 km altitude range the nadir GSD varies from 32.74 to 34.50 m. The velocity-matched line rate is 210.9 Hz at 513 km, so the configured 244 Hz oversamples along track by 1.157 and the image moves 0.864 pixel per line; Earth rotation changes the matched rate by about 1 % and introduces a crab angle of up to 3.71°, which offsets the band lines across track by 1.18 pixels per 100 µm of line spacing at the equator (P1-DR-02). Mean revisit of the nadir swath on daylight passes is 9.40 days at the equator and 2.13 days at 75°, with a 25-day repeat cycle and a 4-day sub-cycle; with 30 % clear skies the expected wait for a clear equatorial view is about 28 days. At the 10:01 crossing the solar zenith at the equator is 30 to 37°, and the eastern part of the swath sees glint angles below 20° over a 35°-wide latitude band in every season, which the planner does not yet flag (P1-DR-03). Geolocation depends on attitude knowledge: 50.3 m before and 33.7 m after in-flight alignment calibration, provided line times come from a GPS-disciplined clock.

---

## Problems

**2.1** Derive the spherical-Earth expressions for the cross-track and along-track GSD at nadir angle η, and show that they reduce to the flat-Earth forms as $R_E \to \infty$. Evaluate them for an instrument with EOSAT-1's IFOV but a 40° full field at 513 km.
*Answer:* edge GSD 38.4 m across and 35.7 m along track (flat-Earth cross-track 37.8 m); spherical swath 375.5 km.

**2.2** At what altitude would EOSAT-1's 244 Hz line rate give square pixels at nadir?
*Answer:* 449.6 km (by bisection on $v_g f/(hp) = 244$ Hz), the altitude at which the line rate was sized.

**2.3** Show that the band-to-band delay of a multi-line focal plane causes a cross-track offset through Earth rotation, and size it for 100 µm line spacing at the equator.
*Answer:* $\Delta x = (d/p)\tan\psi_c$ pixels; 18.18 lines, 85.3 ms delay, 1.18 px (39.4 m) at ψ_c = 3.71°.

**2.4** Use the revisit simulation (or Table 2.3) to give the mean revisit, median gap and longest gap at 45° N, and explain the change from the equator.
*Answer:* 6.60 d mean, 4.00 d median, 16.99 d longest. The latitude circle is shorter by cos 45° and the ground-track angle steeper, so the same swath covers a larger fraction per day; the 4-day sub-cycle persists while the longest gap shortens.

**2.5** With 70 % cloud cover, independent from visit to visit, estimate the expected wait for a clear view at the equator by the simple ratio and by simulation, and explain the difference.
*Answer:* 31.3 d by mean revisit / 0.3; 28.1 d from the simulated visit sequences. The pooled visit rate in the simple ratio averages over targets with different numbers of visits per cycle.

**2.6** Find the roll angle that would double the accessible width at the equator (halving mean revisit), and the GSD at the far edge of the rolled swath.
*Answer:* far-edge nadir angle 27.86°, roll 12.93°; far-edge GSD 44.3 m across and 38.2 m along track. The roll is within the planner's 14.928° limit only if the planner allows rolled captures to extend beyond the nadir swath, which it currently does not.

**2.7** Express a 1 km geolocation requirement, and a 1 GSD requirement, as pointing-knowledge requirements at nadir.
*Answer:* 0.112° (402 arcsec) and 0.00373° (13.4 arcsec).

**2.8** A free-running on-board clock drifts at 12 ppm. How long after a time correction does the time-tag error alone reach one GSD of along-track geolocation error?
*Answer:* 33.39 m / 7.0423 km/s = 4.74 ms of time error, reached after 4.74 ms / 12 × 10⁻⁶ = 395 s, about 6.6 minutes.

---

## Sources cited in this chapter

PLANET-SPECS, SIMERA-TS100, KNIGHT2014, HAWKEYE, KAY2009, AAC-ST200, TENSOR-ADCS-MTQ (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: D1, *Concurrent Spacecraft Design*; O1, *Spacecraft Mission Operations*; S4, *Attitude Determination and Control*; S5, *Orbit Determination, Control and Propulsion*; S6, *Onboard Computers and FPGAs*; S7, *Flight Software*; L1, *Space Law, Licensing and Export Control*. EOSAT-1 configuration files and simulator models are cited where used.

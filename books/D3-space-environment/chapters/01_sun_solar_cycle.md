# Chapter 1 — The Sun, the Solar Cycle and Space Weather

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 7 (orbit selection and the first-cut environment table). The governing standard for this and the next three chapters is ECSS-E-ST-10-04C Rev.1, *Space environment* [ECSS-E-ST-10-04], free from ecss.nl after registration. The data used here are open: the NOAA Space Weather Prediction Center solar-cycle files [SWPC-CYCLE], the GFZ Potsdam file of Kp, ap, Ap, sunspot number and F10.7 [GFZ-KP], and the Natural Resources Canada Penticton flux table [NRCAN-F107].

Almost every number in an environment specification can be traced back to the Sun. The density that sets EOSAT-1's orbital lifetime rises and falls with the Sun's extreme ultraviolet output. The atomic oxygen that erodes an exposed polymer is produced by that same ultraviolet. The trapped protons in the South Atlantic Anomaly are fewer at solar maximum, because the heated atmosphere scrubs them out. Solar energetic particle events, which upset memories and add dose, cluster in the active years of each cycle. Geomagnetic storms, which disturb the magnetometer, charge surfaces and multiply drag for a day or two, are driven by the solar wind and the coronal mass ejections that ride on it. An engineer who writes the environment specification therefore starts with the Sun: what it emits, how that output varies, which indices measure it, and which values of those indices the design must survive.

This chapter covers that starting point. It describes the solar output that drives the near-Earth environment, the eleven-year cycle and the indices that track it, how those indices are fed to the models used in later chapters, and how a project chooses the activity cases that every other analysis then uses. The worked example places EOSAT-1 on Cycle 25 using the current NOAA prediction and the observed record to the end of November 2026, checks the activity cases already used in the configuration and in this volume's extensions against both the forecast and ECSS-E-ST-10-04, and records a design-review finding where they differ.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the solar output that drives the near-Earth environment (photon spectrum, solar wind, flares, coronal mass ejections and energetic particles) and name the index that measures each.
2. Read the F10.7, sunspot number, Kp and Ap series and compute the 81-day centred means that atmosphere models need.
3. Place a mission on the solar cycle using the NOAA SWPC prediction and state the uncertainty band.
4. Select solar and geomagnetic activity cases for design according to ECSS-E-ST-10-04 and justify them for EOSAT-1.

---

## 1.1 Why the environment is a design input

### 1.1.1 Environment, effect, requirement: the chain this book follows

A spacecraft designer meets the natural environment in three forms. The first is a description of the environment itself: a particle spectrum, a density, a field, a flux of debris. The second is the effect of that environment on a part of the spacecraft: dose in a transistor, erosion of a coating, torque on the body, upset of a memory cell. The third is the requirement or design response that follows: a shielding thickness, a part rating, a materials list, a scrub period, a propellant reserve, an operations rule. ECSS-E-ST-10-04 deals with the first form and leaves effects to companion standards such as ECSS-E-ST-10-12 for radiation [ECSS-E-ST-10-12]. The standard's own introduction to the energetic-particle clause states the sequence plainly: a radiation environment specification is established for the mission and then used for component selection, material effects and shielding optimisation [ECSS-E-ST-10-04, cl. 9.1.1].

This book follows the same chain. Part I (Chapters 1 to 4) describes the environment. Parts II and III compute effects. Part V turns the results into requirements and verification. The chain is drawn for EOSAT-1 in Figure 1.1, which you can use as a map of the volume. Each row starts with a solar or geomagnetic source and the index that measures it, because the choice of index value at the left of the row decides the size of every number to its right.

![Figure 1.1](figures/out/fig_d3_01_1_chain.png)

**Figure 1.1** — Environment, effect and requirement chain for EOSAT-1, with the chapters of this volume that carry each row. The index in the first column is the input that the activity cases of Section 1.5 fix for the whole project.

*[Source: chain structure after ECSS-E-ST-10-04 cl. 9.1.1 and cl. 9.3; EOSAT-1 effects from this volume's plan.]*

The chain also explains why environment work starts early. At pre-Phase A the radiation environment is one of the trade criteria for choosing an orbit [ECSS-E-ST-10-04, cl. 9.1.1]; by the preliminary design review the environment specification must be fixed, because every subsystem analysis uses it. Changing an activity case after the power, thermal, propulsion and parts analyses have been run means rerunning them, so the cases are set once, documented with their reasoning, and changed only under configuration control.

### 1.1.2 EOSAT-1 and where it flies

EOSAT-1 is the 6U Earth-observation CubeSat used throughout this series. Its orbit is defined by the two-line element set in `sim/configs/eosat1/orbit.yaml`: mean motion 15.24 revolutions per day, inclination 97.39°, eccentricity 0.00012, right ascension of the ascending node 120° at the epoch 2026-08-20 12:00 UTC, which places the local time of the ascending node near 10:00. The inclination is the exact sun-synchronous value for that mean motion, so the orbit plane keeps its orientation to the Sun through the year. The active phase is two years, set by the ΔV budget in `subsystems/prop.yaml`, and the design life used for end-of-life sizing is three years (`subsystems/eps.yaml`, `design_life_years: 3.0`; series baseline).

The configuration and every volume of the series call this orbit "513 km". That figure is the mean geodetic altitude measured by the simulator's own propagator, which converts positions to latitude and altitude on an ellipsoid with a 6371 km equatorial radius and WGS-84 flattening. On the true WGS-84 ellipsoid (equatorial radius 6378.137 km) the same SGP4 track has a mean geodetic altitude of 505.8 km, varying between 495.9 and 523.0 km over a day (NUMBERS.md H1, and `analysis/ch02_igrf_track.py`). The 7 km difference is entirely in the reference surface; the orbit is the same. This volume keeps "513 km" as EOSAT-1's name, as the series baseline requires, and evaluates altitude-sensitive models (density, atomic oxygen, trapped flux) on the real SGP4 track with WGS-84 geodetic coordinates. Where a chapter uses an idealised circular orbit for a sweep, it says so. The semi-major axis from the mean motion is 6871.9 km and the period 94.49 min (NUMBERS.md H1).

The ground network is five high-latitude stations (Iqaluit, Inuvik, Svalbard, Troll and O'Higgins; `orbit.yaml`). That choice matters for this volume: the stations sit at magnetic latitudes where the auroral oval and the outer-belt horns are crossed on many passes (Chapters 2 and 3), so the spacecraft is often in contact exactly when the environment is most active.

---

## 1.2 The Sun as a source

### 1.2.1 Photon spectrum and total solar irradiance

The Sun radiates almost all its power from the photosphere, a layer a few hundred kilometres thick at a temperature between about 5000 and 6000 K; ECSS-E-ST-10-04 asks that the solar spectrum be approximated by a black body at 5778 K for engineering use [ECSS-E-ST-10-04, cl. 6.1.2.2.4 and 6.2.1b]. The total solar irradiance (TSI) at 1 astronomical unit is taken as 1361 W/m², with a one-sigma uncertainty of 0.5 W/m² [ECSS-E-ST-10-04, cl. 6.1.2.1]. This value comes from the SORCE Total Irradiance Monitor, which measured 1360.8 ± 0.5 W/m² at the 2008 solar minimum, lower than the value of about 1365 W/m² used in the 1990s; the difference was traced to scattered light inside the older radiometers [KOPP2011]. EOSAT-1's simulator uses the same 1361 W/m² (`sim/configs/eosat1/simulation.yaml`), so the thermal and power analyses of the series agree with the standard.

The irradiance varies in two ways that matter. The geometric variation is large and exactly predictable: the Earth's orbital eccentricity of 0.01671 makes the Sun–Earth distance change by about ±1.7 %, so the irradiance, which goes as the inverse square of distance, changes by about ±3.4 %. With 1361 W/m² at 1 AU the flux is 1407.7 W/m² at perihelion in early January and 1316.6 W/m² at aphelion in early July (`analysis/ch01_activity_cases.py`), which matches the 1407 and 1316 W/m² of the standard's Table 6-2 [ECSS-E-ST-10-04]. The physical variation over a solar cycle is small for the total: about 1.3 W/m² between yearly-smoothed minimum and maximum [ECSS-E-ST-10-04, cl. 6.1.2.1]. Thermal engineers can ignore the cycle; they cannot ignore the season (Chapter 12).

The short-wavelength end of the spectrum behaves differently. Soft X-rays (0.1 to 10 nm) come from the million-degree corona and increase by orders of magnitude in flares; they ionise the D and E regions of the ionosphere. Extreme ultraviolet (EUV, 10 to 121 nm) comes from the upper chromosphere, the transition region and the lower corona and is responsible for ionisation and heating of the thermosphere and the ionospheric E and F regions [ECSS-E-ST-10-04, cl. 6.1.2.2]. The EUV is a tiny fraction of the irradiance, yet it is the main heat source of the thermosphere, and it varies far more over a cycle than the total does. Through it a satellite at 513 km sees a thermospheric density more than ten times higher at solar maximum than at minimum (NUMBERS.md H3: the NRLMSIS 2.1 density at 513 km rises sixteen-fold between F10.7 = 70 and 200). EUV cannot be measured from the ground because the atmosphere absorbs it, so engineering models use proxies that can be: the sunspot number and the 10.7 cm radio flux (Section 1.4).

### 1.2.2 Solar wind and the interplanetary magnetic field

The corona is hot enough that it cannot be held by solar gravity, and it expands outward as the solar wind, a fully ionised plasma carrying the Sun's magnetic field into space as the interplanetary magnetic field (IMF). By number its ions are about 95 % protons, 4 % alpha particles and 1 % heavier ions [ECSS-E-ST-10-04, cl. 8.1.5]. ECSS-E-ST-10-04 gives a typical solar wind speed near 468 km/s, with frequent high-speed streams near 700 km/s and occasionally above 1000 km/s, and an IMF strength near the Earth between 1 and 37 nT with an average of about 6 nT [ECSS-E-ST-10-04, cl. 6.1.2.3.2 and 6.1.2.3.3]. The wind speed and the north–south (Bz) component of the IMF are the two quantities that most control how much energy enters the magnetosphere: when the IMF points southward it can reconnect with the Earth's field at the dayside magnetopause, and energy and plasma pour into the magnetosphere's tail and inner regions.

Most geomagnetic storms come from one of two kinds of solar-wind structure. High-speed streams from coronal holes produce recurrent, moderate storms that return every 27 days with the solar rotation and are most frequent in the declining phase of a cycle, which is where EOSAT-1 will fly. Coronal mass ejections produce the largest storms (Section 1.2.3). The solar wind itself does not reach a spacecraft in low Earth orbit; its effects arrive through the magnetosphere, as described in Chapter 2.

### 1.2.3 Flares, coronal mass ejections and energetic particles

A solar flare is a sudden release of magnetic energy in an active region, seen as a brightening across the spectrum and, most usefully for classification, in soft X-rays. Flares are classed by their peak 0.1–0.8 nm X-ray flux as C, M or X, each class ten times the one before. The NOAA radio blackout scale R1 to R5 runs from an M1 to an X20 flare [SWPC-SCALES]. The X-rays arrive at light speed and affect only the sunlit ionosphere (HF communication blackouts, GNSS errors); they are not a direct hazard to a spacecraft.

A coronal mass ejection (CME) is a cloud of coronal plasma and magnetic field ejected into the solar wind. A fast CME drives a shock ahead of it. When a CME with a strong southward magnetic field reaches the Earth, typically a few days after it leaves the Sun, it produces a geomagnetic storm, measured by the Kp index; the NOAA geomagnetic storm scale G1 to G5 corresponds to Kp 5 to 9 [SWPC-SCALES]. Section 1.4.2 shows how often each level has occurred since 1957.

Solar energetic particles (SEP) are protons, heavier ions and electrons accelerated to energies from tens of keV to GeV, either in the flare itself or, for the largest and longest events, by the CME-driven shock as it travels outward [ECSS-E-ST-10-04, cl. 9.1.2.2]. An event detected in Earth orbit lasts from hours to several days. Its intensity is measured by the integral flux of protons above 10 MeV at geostationary orbit, and the NOAA solar radiation storm scale S1 to S5 runs from 10 to 10⁵ particles cm⁻² s⁻¹ sr⁻¹ (pfu) [SWPC-SCALES]. SEPs reach EOSAT-1 only where the geomagnetic field lets them in; for 10 MeV protons that is about 16 % of the orbit, over the polar caps (Chapter 4). Chapter 4 treats their statistics; here it is enough to note that large SEP events are concentrated in the seven active years of each cycle (Section 1.3.3), which include all of EOSAT-1's mission.

Table 1.1 collects the sources, the indices that measure them and the chapters where each drives an effect.

**Table 1.1** — Solar and geomagnetic drivers of the near-Earth environment, the index or measurement used in engineering, and where each is treated in this volume.

| Driver | What reaches near-Earth space | Engineering index or measure | Chapters |
|---|---|---|---|
| EUV and soft X-ray output | Heating and ionisation of thermosphere and ionosphere | F10.7 (daily and 81-day mean); sunspot number | 1, 9, 10, 14 |
| Total irradiance | Direct heating, power | TSI 1361 W/m² at 1 AU, seasonal ±3.4 % | 1, 12 |
| Solar wind and IMF | Energy input to magnetosphere, storms | Kp, ap, Ap; Dst; solar wind speed, IMF Bz | 1, 2, 9, 13, 14 |
| Flares | X-ray and EUV bursts | X-ray class (R scale) | 1, 16 |
| CMEs | Severe storms, shock-accelerated SEPs | Kp (G scale); proton flux (S scale) | 1, 4, 16 |
| SEP events | Protons and ions, MeV to GeV | >10 MeV proton flux (pfu); ESP model fluence | 4, 6–8 |
| Galactic cosmic rays (modulated by the solar wind) | Ions up to GeV/nucleon and beyond | Modulation potential; ISO 15390 | 4, 7 |

*[Source: ECSS-E-ST-10-04 cl. 6 and 9; NOAA scales from SWPC-SCALES.]*

---

## 1.3 The solar cycle

### 1.3.1 Sunspot number, F10.7 and their relation

The number of sunspots on the visible disc rises and falls with a period of about eleven years, reflecting the cycle of the Sun's magnetic dynamo; the magnetic polarity of the leading spots reverses every cycle, so the full magnetic cycle is about 22 years [HATHAWAY2015]. The traditional measure is the relative sunspot number

$$R = k\,(10\,g + s)$$

where $g$ is the number of sunspot groups, $s$ the number of individual spots and $k$ an observatory factor [ECSS-E-ST-10-04, eq. 6-1]. The series was recalibrated in 2015 (version 2 of the international sunspot number); the GFZ file used in this chapter carries the version 2 daily values from WDC-SILSO [GFZ-KP]. Older documents, including some tables in ECSS-E-ST-10-04, still mix version 1 values, which are lower by a roughly constant factor, so check which version a quoted number uses before comparing it.

The 10.7 cm solar radio flux, F10.7, is the flux density of solar emission at 2800 MHz, measured in solar flux units, 1 sfu = 10⁻²² W m⁻² Hz⁻¹ [ECSS-E-ST-10-04, cl. 6.1.2.3.2; GFZ-KP]. It comes partly from the quiet Sun and partly from active regions, it correlates closely with EUV, and it can be measured through clouds every day. It is measured in Canada, now at the Dominion Radio Astrophysical Observatory near Penticton, British Columbia, several times a day around local noon [NRCAN-F107; GFZ-KP]. The value that reaches the models is the 20:00 UTC measurement, the one nearest local noon. For EOSAT-1's epoch, 2026-08-20, the observed noon value was 124.7 sfu in both the NRCan table and the GFZ file, an independent consistency check between the two archives.

Monthly F10.7 and sunspot number are tightly related. A linear least-squares fit to the 133 monthly means of Cycle 24 (December 2008 to December 2019), using the adjusted F10.7 and version 2 sunspot numbers, gives

$$F_{10.7} = 65.9 + 0.649\,S_N$$

with a correlation coefficient of 0.967 and a root-mean-square residual of 7.1 sfu (`analysis/ch01_activity_cases.py`). The intercept is the quiet-Sun flux that remains when no spots are visible. ECSS-E-ST-10-04 gives a quadratic for averages of one month or longer,

$$F_{10.7} = 63.7 + 0.728\,R + 8.9\times10^{-4}\,R^2$$

[ECSS-E-ST-10-04, eq. 6-2]. Applied to the Cycle 24 data with version 2 sunspot numbers, the ECSS relation overestimates F10.7 by 5.4 sfu on average (root-mean-square difference 11.7 sfu); at $S_N$ = 100 it gives 145.4 sfu against 130.8 sfu from the fit. The difference is consistent with the ECSS relation having been fitted to the older, lower sunspot series. For engineering work, convert between the two indices only when a model needs one and a forecast gives the other, and say which relation you used.

### 1.3.2 Cycle 25 and the prediction

Cycle 25 began at the sunspot minimum of December 2019, when the 13-month smoothed sunspot number fell to 1.8 (version 2 values; smoothed with the standard 13-month running mean that gives half weight to the end months). The smoothed number then rose for 4.8 years to a maximum of 160.9 in October 2024 (decimal year 2024.79). Both values are computed from the GFZ daily file in `analysis/ch01_activity_cases.py`. The maximum exceeded the 2019 NOAA/NASA/ISES panel prediction, which was 115 in July 2025 with a range of 105 to 125 [SWPC-CYCLE]. Since February 2025 SWPC publishes an updated prediction, a nonlinear curve fitted to the observed monthly values and refreshed every month; its uncertainty bands come from applying the same method to earlier cycles at the same stage, and the three shaded bands correspond to the 25, 50 and 75 % quartiles of the resulting deviations [SWPC-CYCLE]. Read the 75 % band as the range that would have contained the smoothed value three times in four for past cycles at this stage. This chapter uses the file downloaded on 1 December 2026, which runs from May 2026 to December 2030.

Figure 1.2 shows the monthly and smoothed sunspot number and F10.7 since 1957 with the SWPC prediction and its 75 % band. EOSAT-1's two-year active phase (August 2026 to August 2028) and the third year of its design life are shaded. The mission flies entirely on the declining side of Cycle 25, and the forecast monthly F10.7 falls from 124.9 sfu in August 2026 to 88.8 sfu in July 2028.

![Figure 1.2](figures/out/fig_d3_01_2_cycle.png)

**Figure 1.2** — Monthly mean and 13-month smoothed sunspot number (top) and observed F10.7 (bottom) since 1957, with the NOAA SWPC Cycle 25 prediction and its 75 % band, EOSAT-1's two-year active phase (orange shading) and the third year of the design life (blue shading). Horizontal lines mark the 70, 140 and 200 sfu activity cases of this volume.

*[Source: data GFZ-KP (sunspot number from WDC-SILSO; F10.7 from DRAO/NRCan) and SWPC-CYCLE, downloaded 2026-12-01; figure by the author, `figures/scripts/fig_d3_01_2_cycle.py`.]*

Three months of observations after the epoch are already available, and they are a useful check on the forecast. The observed monthly F10.7 was 116.4 sfu in August, 106.5 sfu in September, 109.0 sfu in October and 109.7 sfu in November 2026, against predicted values of 124.9, 123.8, 122.9 and 123.0 sfu. September fell below the 75 % band (110.1 to 134.7 sfu) and October and November lay near its lower edge. A monthly value is noisier than the smoothed quantity the bands describe, so three months are too few to judge the forecast; they do suggest that the declining phase may be running somewhat ahead of the curve, which matters for the low-activity case (Section 1.5).

### 1.3.3 Statistics of cycle amplitude and length

The cycle is regular in period and irregular in amplitude. ECSS-E-ST-10-04 tabulates the dates of minimum and maximum for cycles 1 to 24 (its Table B-2). Repeating the analysis on the GFZ file for cycles 17 to 24 (the cycles covered by the daily sunspot record that begins in 1932) reproduces the standard's dates of minimum within 0.29 years, its dates of maximum within 0.31 years (median difference 0.085 years) and its cycle lengths within 0.2 years, and gives exactly the 116.4 smoothed maximum it lists for Cycle 24. With version 2 sunspot numbers throughout, the mean amplitude of cycles 17 to 24 is 200 with a standard deviation of 51, and the mean length is 10.8 years with a standard deviation of 0.9 years and a range of 9.7 to 12.6 years (Table 1.2).

**Table 1.2** — Solar cycles 17 to 25 from the 13-month smoothed version 2 sunspot number: year and value of minimum and maximum, rise time and length. Computed from the GFZ daily file; Cycle 25 maximum from data to May 2026 (the last month the 13-month smoothing can be centred on).

| Cycle | Minimum (year) | Smoothed min | Maximum (year) | Smoothed max | Rise (yr) | Length (yr) |
|---|---|---|---|---|---|---|
| 17 | 1933.71 | 5.8 | 1937.29 | 198.6 | 3.58 | 10.42 |
| 18 | 1944.12 | 12.9 | 1947.38 | 218.7 | 3.25 | 10.17 |
| 19 | 1954.29 | 5.1 | 1958.21 | 285.0 | 3.92 | 10.50 |
| 20 | 1964.79 | 14.2 | 1968.88 | 156.6 | 4.08 | 11.42 |
| 21 | 1976.21 | 17.8 | 1979.96 | 232.9 | 3.75 | 10.50 |
| 22 | 1986.71 | 13.5 | 1989.88 | 212.5 | 3.17 | 9.67 |
| 23 | 1996.38 | 11.2 | 2001.88 | 180.3 | 5.50 | 12.58 |
| 24 | 2008.96 | 2.2 | 2014.29 | 116.4 | 5.33 | 11.00 |
| 25 | 2019.96 | 1.8 | 2024.79 | 160.9 | 4.83 | — |

*[Source: computed in `analysis/ch01_activity_cases.py` from GFZ-KP; check against ECSS-E-ST-10-04 Table B-2.]*

Some statistical regularities help in planning. Strong cycles tend to rise faster than weak ones, and SWPC's updated prediction uses different curve shapes for different amplitudes [SWPC-CYCLE; HATHAWAY2015]. And the declining phase lasts longer than the rise: the cycles in Table 1.2 took 3.2 to 5.5 years to rise and the remainder of their 9.7 to 12.6 years to decline. Cycle 26 is expected to begin between January 2029 and December 2032 [SWPC-CYCLE], so the minimum between cycles 25 and 26 may fall within EOSAT-1's design life.

For energetic particles the standard divides each cycle into active and quiet periods: a period of solar maximum activity starts 2.5 years before the year of maximum sunspot number and ends 4.5 years after it, and for cycles after 23 the year of maximum of cycle $i$ is estimated as $2013.5 + 11(i - 24)$ [ECSS-E-ST-10-04, Annex B.1, eq. B-1]. For Cycle 25 this gives a maximum at 2024.5 and an active period from 2022.0 to 2029.0. The observed smoothed maximum at 2024.79 would move the window by 0.29 years, to 2022.29–2029.29. Either way, EOSAT-1's two-year active phase (2026.64 to 2028.64) lies wholly within the active years, which is the input Chapter 4 needs for the solar-proton fluence model.

---

## 1.4 Activity indices used in engineering

### 1.4.1 F10.7 observed and adjusted; the Canadian Penticton series

The Penticton archive publishes two values for each measurement [NRCAN-F107; GFZ-KP]. The observed flux is what arrives at the Earth on that day. The adjusted flux is the observed value corrected to the mean Sun–Earth distance of 1 AU, so it reflects the Sun alone. Because the flux falls as the inverse square of distance, the ratio of observed to adjusted flux should run between $1/(1+e)^2$ = 0.967 in July and $1/(1-e)^2$ = 1.034 in January for $e$ = 0.0167. The 1st and 99th percentiles of the ratio over the whole GFZ record are 0.967 and 1.034 (`analysis/ch01_activity_cases.py`), so the archive behaves exactly as the geometry predicts.

Which one a model expects depends on what the model represents. Solar physics studies use the adjusted flux; ionospheric and thermospheric models, which respond to the energy actually arriving at the Earth, use the observed flux, and the GFZ file recommends the observed value for ionospheric and atmospheric studies [GFZ-KP]. NRLMSIS takes the observed daily F10.7 of the previous day and the 81-day centred mean of observed F10.7 [EMMERT2021; PYMSIS]. Mixing them introduces a seasonal error of up to 3.4 % in the index, which becomes a larger error in density because density at 513 km responds more than linearly to F10.7. The difference between observed and adjusted values is the subject of Problem 1.6.

### 1.4.2 Kp, ap and Ap

The planetary index Kp measures geomagnetic disturbance in each three-hour interval of the UT day. It is derived from the range of horizontal field variation at 13 ground observatories, expressed on a quasi-logarithmic scale from 0 to 9 in thirds of a unit; 5− is 4⅔, 5o is 5 and 5+ is 5⅓ [ECSS-E-ST-10-04, cl. 6.1.2.3.3]. The equivalent amplitude ap converts Kp to a linear scale through a fixed table (Kp 5o is ap 48, Kp 9o is ap 400); ap is unitless, and multiplying it by 2 nT gives the average disturbance at 50° geomagnetic latitude [GFZ-KP; ECSS-E-ST-10-04, Table 6-1]. The daily index Ap is the mean of the eight ap values of the day [GFZ-KP]. Atmosphere models take Ap, or for storm work the history of three-hourly ap; external magnetic-field models take Kp or the ring-current index Dst (Chapter 2).

Figure 1.3 shows how often each Kp level occurred in the 201 616 three-hour intervals from 1957 to 2025. The median is Kp 2. Intervals with Kp of 5− or above (G1 or worse on the NOAA scale) made up 6.46 % of the record, about 189 intervals per year; Kp of 7− or above (G3 or worse) 0.77 %, or 22.6 intervals per year; and Kp of 9− or above (G5) 0.049 %, or 1.4 intervals per year (`analysis/ch01_activity_cases.py`). Low and high Ap values can occur at any time in the cycle [ECSS-E-ST-10-04, Table 6-3 note 2], but severe storms are commoner near and after maximum: Cycle 25 had 37 days with Ap of 50 or more in its first 2557 days (December 2019 to November 2026), against 20 days in the 4017 days of the whole of Cycle 24.

![Figure 1.3](figures/out/fig_d3_01_3_kp_hist.png)

**Figure 1.3** — Share of three-hour intervals in each Kp class from 1957 to 2025 (log scale), with the NOAA G-scale levels G1 to G5 corresponding to Kp 5 to 9.

*[Source: data GFZ-KP; G-scale thresholds SWPC-SCALES; figure by the author, `figures/scripts/fig_d3_01_3_kp_hist.py`.]*

The largest storm of Cycle 25 so far reached Kp 9o, with a daily Ap of 271 on 11 May 2024. The next four in the record are 20 January 2026 (Ap 144), 12 November 2025 (Ap 137), 12 August 2024 (Ap 127) and 11 October 2024 (Ap 116). The highest daily Ap in the GFZ record since 1932 is 280, on 13 November 1960. These real events are the storm cases that this volume's extension X-5 calls for in drag and charging analyses (Chapters 9 and 14), because an observed sequence of three-hourly ap carries the timing that a fixed number does not.

### 1.4.3 Index inputs to models: daily, 81-day, three-hourly

Each model asks for activity in its own form, and getting the form wrong is a common source of error.

- **Thermosphere models** (NRLMSIS 2.x, JB2008) take a short-term flux (the previous day's F10.7, or the S10.7 and M10.7 proxies for JB2008) and a long-term flux (the 81-day centred mean), plus the daily Ap and, optionally, a history of three-hourly ap [EMMERT2021; ECSS-E-ST-10-04, cl. 6.1.2.3.2]. The 81 days are three solar rotations, which averages out the 27-day modulation by active regions rotating across the disc [ECSS-E-ST-10-04, cl. 6.2.2 note 2].
- **Ionosphere models** (IRI) take a 12-month smoothed sunspot number or ionospheric index (Chapter 9).
- **External magnetic-field models** take Kp, Dst, solar wind pressure and IMF components (Chapter 2).
- **Radiation-belt models** AE-8 and AP-8 take only a choice of solar-minimum or solar-maximum version (Chapter 3).
- **Solar-particle fluence models** take the number of active years in the mission (Chapter 4).
- **Cosmic-ray models** take the solar-cycle phase or a modulation parameter (Chapter 4).

The 81-day centred mean of the observed flux on day $d$ is

$$\bar F_{81}(d) = \frac{1}{81}\sum_{k=-40}^{40} F_{obs}(d+k)$$

with missing days excluded. For EOSAT-1's epoch the daily observed flux was 124.7 sfu while the 81-day centred mean was 116.4 sfu (adjusted: 127.7 and 119.0 sfu). The daily value was 7 % above the mean because an active region was on the disc that week; a density computed with the daily value as the long-term input would be too high. A forecast cannot supply a centred mean for future days, so design runs either set daily and 81-day values equal (as X-5 does) or use a smoothed forecast for the 81-day value and add a separately chosen short-term excursion.

---

## 1.5 Choosing activity cases for a mission

A mission needs a small set of activity cases that every analysis uses consistently. The cases are bounds, chosen so that each analysis is run at the end of the range that is worst for it. High solar activity is the worst case for drag make-up propellant, atomic-oxygen erosion and orbit-determination error; low activity is the worst case for orbital lifetime and the disposal requirement, and for galactic cosmic-ray flux and trapped-proton flux at low altitude (Chapters 3 and 4). A case that is "conservative" for one analysis is optimistic for another, so the cases come in sets, and ECSS-E-ST-10-04 notes that the worst-case values can be the high or the low ones depending on the effect studied [ECSS-E-ST-10-04, cl. 6.2.3a note].

ECSS-E-ST-10-04 gives three routes.

1. **Fixed values.** Where an analysis uses fixed index values, the standard requires the values of its Table 6-3 for low, moderate and high activity [ECSS-E-ST-10-04, cl. 6.2.2b]. The long-term values (averages over 27 days or more, and also applicable to periods of a week or longer) are F10.7 = 65, 140 and 250 sfu with Ap = 0, 15 and 45; the short-term (daily) values are F10.7 = 65, 140 and 300 sfu with Ap = 0, 15 and 240. The standard notes that the reference values are rounded numbers from Cycle 23, and that daily values above them have been measured (F10.7 of 380 for a day, ap of 400 for three hours) but lie outside the range for which atmosphere models were developed.
2. **A realistic sequence.** For predictions that need a realistic sequence of index values, such as lifetime runs with an index-driven atmosphere, or for analyses tied to a specific phase of the cycle, the standard requires the month-by-month Cycle 23 values of its Table A-1 [ECSS-E-ST-10-04, cl. 6.2.3c]; it also points to the alternative values and forecast methods of ISO 27852 (not open, and not used here).
3. **A storm profile.** For short-term worst cases it gives a 24-hour profile of three-hourly ap (its Table 6-4) that rises from 15 to 300 six hours into the day, falls to 130 and 50, and returns to 15, to be used with the long-term low, moderate or high flux [ECSS-E-ST-10-04, cl. 6.2.2c and d].

The standard also requires that worst-case values be used without additional margin [ECSS-E-ST-10-04, cl. 6.2.3b]. The margin policy is applied downstream, to the effect, for example through the radiation design margin of ECSS-E-ST-10-12 (Chapter 6).

A forecast such as SWPC's adds a fourth source of information that the standard's fixed tables cannot: where in the cycle the mission actually flies. The forecast is the right input for the expected case, for operations planning and for lifetime predictions presented to a licensing authority (Chapter 14 and L1, *Space Law, Licensing and Export*). It is the wrong input for a bound, because a monthly value has a large scatter around even a perfect smoothed forecast, and because the forecast itself can be wrong by more than its band, as the 2019 panel prediction was for the Cycle 25 maximum.

---

## 1.6 Worked example: EOSAT-1's solar-activity cases

**Task.** Check the solar and geomagnetic activity cases used by EOSAT-1's configuration and by this volume (extension X-5: F10.7 = 70, 140 and 200 sfu with Ap = 15, daily and 81-day values equal) against the Cycle 25 forecast for the mission's dates and against ECSS-E-ST-10-04, and state what the environment specification should carry.

**Inputs.**

- Mission start 2026-08-20 (`orbit.yaml t0_epoch`); active phase two years (`subsystems/prop.yaml`); design life three years (`subsystems/eps.yaml`; series baseline).
- `subsystems/prop.yaml` drag make-up design case: F10.7 ≈ 150, described there as 1.136 times the CIRA-72 mean density; lifetime cross-checks at sustained F10.7 = 140 and 70.
- SWPC updated Cycle 25 prediction, monthly predicted F10.7 and 75 % band, file of 2026-12-01 [SWPC-CYCLE].
- Observed daily F10.7 and Ap, 1957 to November 2026 [GFZ-KP; NRCAN-F107].
- ECSS-E-ST-10-04 Table 6-3 fixed values, Table 6-4 storm profile, cl. 6.2.2 and 6.2.3.

**Method.** Extract the predicted monthly F10.7 for August 2026 to July 2028 (active phase) and to July 2029 (design life); compute the mean, the extremes, the extremes of the 75 % band, and the three-month centred mean of the prediction as the forecast equivalent of an 81-day mean. Compare with the observed record of 81-day centred means since 1957 and in Cycle 25. Compare the cases with the ECSS fixed values. The script is `analysis/ch01_activity_cases.py`; Table 1.3 lists its results.

**Table 1.3** — Forecast and observed F10.7 relevant to EOSAT-1's activity cases (sfu).

| Quantity | Value |
|---|---|
| Predicted monthly F10.7, Aug 2026 → Jul 2028 (active phase) | 124.9 → 88.8, mean 109.0 |
| 75 % band over the active phase, lowest and highest month | 78.6 to 135.8 |
| Three-month centred mean of the prediction, active phase | 90.2 to 123.9 |
| Predicted monthly F10.7, Aug 2026 → Jul 2029 (design life) | 124.9 → 77.1, mean 99.9 |
| 75 % band over the design life, lowest month | 68.1 |
| Predicted mean if launch slips two years (Aug 2028 → Jul 2030) | 77.8 (band 67.8 to 103.0) |
| Observed 81-day means in Cycle 25 to date, range | 69.1 to 227.2 |
| Observed 81-day means 1957 to 2026, range | 65.8 to 278.4 |
| Share of 81-day means above 200 sfu since 1957 | 9.6 % |
| Share of 81-day means below 70 sfu since 1957 | 5.3 % |
| Daily F10.7 in Cycle 25 to date: maximum; days above 200 sfu | 400.7; 7.2 % |
| ECSS Table 6-3 long-term low / moderate / high | 65 / 140 / 250 |
| ECSS Table 6-3 short-term low / moderate / high | 65 / 140 / 300 |
| X-5 cases (series baseline) | 70 / 140 / 200 |

*[Source: computed in `analysis/ch01_activity_cases.py` from SWPC-CYCLE and GFZ-KP; ECSS values from ECSS-E-ST-10-04 Table 6-3.]*

**Results.** Against the forecast, the three X-5 cases bracket the mission comfortably. The forecast mean over the active phase, 109.0 sfu, lies between the low and mean cases, and the whole 75 % band (78.6 to 135.8 sfu) lies inside the 70–200 sfu range. The configuration's drag design case of F10.7 ≈ 150 lies between the mean and high cases, as X-5 states. The mean case of 140 sfu is above every month of the forecast; for drag and atomic oxygen it is therefore a conservative "expected" case, and Chapter 10's fluence over the forecast sequence will come out below the 140 sfu fluence of NUMBERS.md H4.

The low case needs more care. Over the active phase the 75 % band never falls below 78.6 sfu, so 70 sfu is a safe lower bound for the first two years. Over the three-year design life the band reaches 68.1 sfu in mid-2029, below the case, and the observations of September to November 2026 ran near or below the lower edge of the band. Lifetime is the analysis for which low activity is worst, and EOSAT-1's natural lifetime from 513 km and its disposal plan run well beyond 2029 (NUMBERS.md H3 and Chapter 14). For those runs a constant 70 sfu understates the hazard less than it appears to, because no solar minimum lasts the whole decay, but it is above both the ECSS long-term low value of 65 sfu and the lowest 81-day mean observed since 1957 (65.8 sfu).

The high case is the larger departure. The ECSS long-term high value is 250 sfu, and 9.6 % of all 81-day means since 1957 exceeded 200 sfu; the highest in Cycle 25 was 227.2 sfu, in 2024. For EOSAT-1's actual dates 200 sfu is generous. The forecast band never exceeds 135.8 sfu. In the six cycles since 1957 the highest 81-day mean at the same phase (1.85 to 3.85 years after the smoothed maximum) exceeded 200 sfu only in the strong cycles 21 and 22, at 222 and 227 sfu; in Cycle 20, whose smoothed maximum of 156.6 is the closest to Cycle 25's 160.9, it reached 159.9 sfu. The X-5 high case is therefore well supported by the forecast but does not meet ECSS-E-ST-10-04 cl. 6.2.2b, which requires the Table 6-3 numbers wherever fixed values are used.

**Sanity checks.**

- The epoch daily flux of 124.7 sfu agrees between the NRCan and GFZ archives.
- The predicted F10.7 for August 2026 (124.9 sfu) and the Cycle 24 regression applied to the predicted sunspot number for that month (82.4 → 119.4 sfu) differ by 5.5 sfu, inside the 7.1 sfu scatter of the regression. SWPC fits F10.7 with its own curve, so closer agreement is not expected.
- The observed-to-adjusted ratio reproduces the inverse-square geometry (Section 1.4.1), so the archive's adjustment is consistent.
- The cycle dates of Table 1.2 reproduce ECSS-E-ST-10-04 Table B-2 within 0.3 years.

**Design-review finding D3-DR-01: activity cases differ from the ECSS fixed values.** The EOSAT-1 activity cases (series baseline, X-5) are F10.7 = 70, 140 and 200 sfu with Ap = 15. ECSS-E-ST-10-04 cl. 6.2.2b requires 65, 140 and 250 sfu (long-term) with Ap = 0, 15 and 45 where fixed values are used, and cl. 6.2.3c requires a realistic sequence (its Table A-1, or a justified alternative) for index-driven predictions such as lifetime. The forecast analysis above supports the X-5 values for EOSAT-1's actual dates, but a reviewer checking compliance with the standard would raise a non-conformance.

The options are:

- (a) adopt the Table 6-3 values (65/140/250, Ap 0/15/45) for all fixed-value analyses and use a forecast-based sequence, with the SWPC 75 % band as its spread, for lifetime and propellant predictions under cl. 6.2.3c;
- (b) keep 70/140/200 and record a formal tailoring of cl. 6.2.2b in the environment specification, justified by the forecast and by the observed record at the same cycle phase as summarised in Table 1.3;
- (c) adopt the Table A-1 Cycle 23 sequence aligned on cycle phase, which is compliant but describes a cycle about 12 % stronger in smoothed sunspot maximum than Cycle 25 (180.3 against 160.9 in version 2 values, Table 1.2).

Option (a) raises the drag and atomic-oxygen bounds (Chapters 10 and 14 quantify by how much at 250 sfu) and lengthens the low-activity lifetime slightly; it costs a rerun of those analyses but nothing in hardware unless a margin closes. Option (b) keeps every existing number but puts a tailoring on the record that each later volume must carry. This volume keeps the baseline values, as the series register requires, reports results at 250 sfu as a sensitivity where an analysis is driven by high activity, and passes the finding to the editor for a ruling.

**What the environment specification carries.** The activity section of the EOSAT-1 environment specification (Appendix D) therefore states: the mission dates and their place on Cycle 25; the fixed cases 70/140/200 sfu with Ap = 15, with a reference to finding D3-DR-01 and the 250 sfu sensitivity; the SWPC forecast file and date for expected-case runs; the ECSS Table 6-4 three-hourly ap profile for short-term storm cases; and the observed storm of 10–11 May 2024 (daily Ap 271, Kp 9o) as the archived severe storm for drag and charging.

---

## Summary

The Sun drives the near-Earth environment through its EUV and X-ray output, which heats and ionises the thermosphere; through the solar wind and coronal mass ejections, which drive geomagnetic storms; and through solar energetic particles, which reach a polar orbit wherever the geomagnetic field lets them in. Total irradiance is 1361 W/m² at 1 AU, varying ±3.4 % with the season and only about 1.3 W/m² over a cycle. The proxies used by engineering models are F10.7 (observed or adjusted to 1 AU, daily and 81-day centred), the sunspot number, and the geomagnetic indices Kp, ap and Ap; each model takes its own combination, and atmosphere models take the observed flux.

Cycles average 10.8 years in length and vary widely in amplitude; Cycle 25 peaked at a smoothed sunspot number of 160.9 in October 2024. EOSAT-1 flies on the declining side, with a forecast monthly F10.7 falling from 124.9 to 88.8 sfu over its active phase, entirely within the active years that set its solar-proton exposure. The volume's activity cases, 70/140/200 sfu with Ap = 15, bracket the forecast but differ from the fixed values of ECSS-E-ST-10-04 (65/140/250 sfu with Ap = 0/15/45). Finding D3-DR-01 asks the editor to rule between adopting the standard's values and recording a tailoring; until then the volume uses the baseline and shows 250 sfu as a sensitivity.

---

## Problems

Answers are given in brackets; the scripts that compute them are in `analysis/ch01_activity_cases.py` (section `problems`).

**1.1** Using the GFZ daily file, compute the 81-day centred mean of the observed F10.7 centred on 11 May 2024, the day of the largest storm of Cycle 25, and compare it with that day's daily value. Which would you give to NRLMSIS as `f107a`, and which as `f107`? [81-day mean 177.1 sfu; daily value 213.7 sfu; `f107a` = 177.1 sfu, and `f107` takes the previous day's observed value, 223.4 sfu on 10 May 2024.]

**1.2** Fit a straight line to the monthly mean adjusted F10.7 against the version 2 sunspot number for Cycle 24 (December 2008 to December 2019). Use it to predict F10.7 for the SWPC predicted sunspot number of August 2026 (82.4) and compare with SWPC's own predicted F10.7 for that month. [F10.7 = 65.9 + 0.649 $S_N$, r = 0.967; 119.4 sfu against 124.9 sfu.]

**1.3** A three-year mission is launched at the Cycle 25 minimum (December 2019). Find the range and mean of the observed 81-day centred F10.7 over its life, and propose low, mean and high fixed cases. Defend your choice against ECSS-E-ST-10-04 Table 6-3. [Observed range 69.1 to 137.1 sfu, mean 91.5 sfu. The ECSS long-term values 65/140/250 remain the compliant choice; a tailored set would need a forecast made before launch, which in 2019 predicted a weaker cycle than occurred.]

**1.4** Count the days with Ap ≥ 50 in Cycle 24 (December 2008 to November 2019) and in Cycle 25 to the end of November 2026. Express each as days per year. [20 days in 4017 (1.8 per year); 37 days in 2557 (5.3 per year).]

**1.5** If EOSAT-1's launch slipped by two years, what would the mean predicted F10.7 over the active phase become, and which of the X-5 cases would no longer bound the forecast band? [77.8 sfu against 109.0 sfu; the 75 % band would reach 67.8 sfu, below the 70 sfu low case.]

**1.6** Explain why the observed and adjusted F10.7 differ, compute the range of their ratio expected from the Earth's orbital eccentricity, and say which one NRLMSIS expects. [Adjusted flux is scaled to 1 AU; ratio 0.967 to 1.034, matching the archive's 1st and 99th percentiles; NRLMSIS expects observed values.]

**1.7** From the 1957–2025 Kp climatology, how many three-hour intervals with Kp ≥ 7− (G3 or worse) should EOSAT-1 expect in its two-year active phase? Why is this an underestimate for a mission flying two to four years after a solar maximum? [45 intervals; severe storms cluster near and after maximum, as the Ap ≥ 50 counts of Problem 1.4 show.]

**1.8** Using a total solar irradiance of 1361 W/m² at 1 AU and an orbital eccentricity of 0.01671, compute the solar flux at perihelion and aphelion and the percentage change between them. Compare with ECSS-E-ST-10-04 Table 6-2. [1407.7 and 1316.6 W/m², a change of 6.9 %; the standard lists 1407 and 1316 W/m².]

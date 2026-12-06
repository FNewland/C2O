# Chapter 2 — The orbital thermal environment

> **Recommended background.** Chapter 1 (the energy balance of an orbiting body). D1, *Concurrent Spacecraft Design*, Chapter 7 (orbits, β angle and the cylindrical eclipse formula). The open sources used here are NASA/TM-2001-211221 (Anderson, Justus and Batts, the engineering albedo and outgoing-longwave statistics), the NESC Thermal and Fluids Analysis Workshop lectures on on-orbit environments (Rickman, TFAWS 2014 and 2023), ECSS-E-ST-10-04C (space environment) and the IAU 2015 nominal solar constants. D3, *Space Environment*, treats the same radiation fields from the environment specialist's side.

A spacecraft in low Earth orbit is heated by three sources: the Sun directly, sunlight reflected from the Earth (albedo), and the infrared the Earth emits (outgoing longwave radiation, OLR). Each varies: the Sun with the season and with whether the spacecraft is in the Earth's shadow, the albedo with cloud, surface and the angle of the Sun, the OLR with latitude, cloud and time of day. This chapter quantifies each, shows how the orbit's geometry (the β angle and the eclipse) decides which faces see which source and for how long, computes the heat absorbed by each face of EOSAT-1 around its orbit, and defines the hot and cold environments that the rest of the book designs against. The key idea that distinguishes a careful environment definition from a crude one is that the extreme values to use depend on how quickly the hardware responds, so the environment must be matched to the time constant of the node being designed.

## Learning outcomes

By the end of this chapter you will be able to:

1. Compute the solar flux over the year from the solar constant and the Earth's orbital eccentricity, and explain the role of the solar spectrum in defining solar absorptance.
2. Explain albedo and OLR, their variability with latitude, season and averaging time, and choose values matched to a node's thermal time constant.
3. Compute the β angle of a Sun-synchronous orbit over a year, and the eclipse fraction with cylindrical and conical shadow models.
4. Compute per-face orbit-average and instantaneous absorbed fluxes for a given attitude.
5. Define hot and cold environment cases for a LEO CubeSat with stated sources.

---

## 2.1 Direct sunlight

### 2.1.1 Solar constant, distance and the annual cycle

The total solar irradiance at the mean Sun-Earth distance of one astronomical unit is 1361 W/m², the nominal value adopted by the International Astronomical Union in 2015 [IAU-2015-B3]. It is the value EOSAT-1's simulator uses (`simulation.yaml` `tcs.environment`), and it replaced the older 1367 W/m² that many handbooks and design tools still carry. The Earth's orbit has an eccentricity $e$ = 0.0167 [TFAWS-2023], so the Sun-Earth distance $r$ varies between $a(1-e)$ at perihelion in early January and $a(1+e)$ at aphelion in early July. Power spreading over a sphere falls as the inverse square of distance, so

$$
S = S_0 \left(\frac{a}{r}\right)^2
$$

with perihelion and aphelion values

$$
S_{peri} = \frac{S_0}{(1-e)^2}, \qquad S_{aph} = \frac{S_0}{(1+e)^2}
$$

With $S_0$ = 1361 W/m² these give 1407.6 W/m² at perihelion and 1316.7 W/m² at aphelion, 3.43 % above and 3.26 % below the mean, a swing of 6.68 % of $S_0$ (`analysis/ch02_solar_spectrum.py`). As a second route the script takes the Sun's distance from the low-precision solar ephemeris in `tools/c2o_core` for every day of 2027: the maximum is 1407.7 W/m² on 4 January and the minimum 1316.6 W/m² on 6 July, matching the conic formula to 0.1 W/m². Figure 2.1 plots the year.

![Figure 2.1](figures/out/fig_S2_02_1_solar_year.png)

**Figure 2.1** — Solar flux at the Earth over 2027, from $S_0$ = 1361 W/m² and the Sun's distance. The dashed lines are the hot and cold solar fluxes in the simulator's design environment sets, 1414 and 1322 W/m², which correspond to a solar constant of 1367 W/m².
*[Source: IAU-2015-B3 for $S_0$; TFAWS-2023 for $e$; `analysis/ch02_solar_spectrum.py`.]*

The simulator's hot and cold environment sets use 1414 and 1322 W/m² (`docs/plan_2026-11/THERMAL_MODEL.md` §4, also quoted as the July and January values in the comment in `simulation.yaml`). These are the perihelion and aphelion fluxes for $S_0$ = 1367 W/m² (1413.8 and 1322.5 W/m²), the older solar constant; with 1361 W/m² they are 1407.6 and 1316.7 W/m². The difference is 6.2 W/m², 0.4 %, worth 0.4 K on a Sun-normal plate with the α/ε of EOSAT-1's ±X faces (`analysis/ch02_environment_cases.py`). It is small, but a design environment should be consistent with its own solar constant, and the book uses 1407.6 and 1316.7 W/m² in its own cases (§2.5). The TFAWS lecture notes that a hot-case solar flux of about 1423 W/m² is also common and depends on the mean solar constant assumed [TFAWS-2023]; whatever value a project adopts, it should be traceable to a stated $S_0$.

For a Sun-synchronous orbit the season is not independent of the orbit geometry. EOSAT-1's β angle reaches its extremes on particular dates (§2.3.3), and the solar flux on those dates is fixed by the calendar. Section 2.5.2 shows what that coupling does to the design cases.

### 2.1.2 The AM0 spectrum and solar absorptance

The Sun radiates approximately as a blackbody at its effective temperature of 5772 K [IAU-2015-B3]. Planck's law gives the spectral exitance of a blackbody at temperature $T$:

$$
M_\lambda(T) = \frac{2\pi h c^2}{\lambda^5}\,\frac{1}{e^{hc/(\lambda k_B T)} - 1}
$$

and Wien's displacement law puts its peak at $\lambda_{max}$ = 2897.77 µm K / $T$: 0.502 µm for the Sun and 9.99 µm for a 290 K Earth-like surface (`analysis/ch02_solar_spectrum.py`). Integrating Planck's law numerically, 3.17 % of the 5772 K blackbody's energy lies below 0.3 µm, 48.81 % below 0.7 µm, 96.56 % below 2.5 µm and 99.02 % below 4 µm. A 290 K body emits 99.85 % of its energy above 4 µm and only 3.4 × 10⁻⁶ of it below 2.5 µm. The two spectra barely overlap (Figure 2.2), which is what makes two separate surface properties meaningful: the solar absorptance $\alpha$, an average of the spectral absorptance weighted by the solar spectrum, and the infrared emittance $\varepsilon$, weighted by a blackbody spectrum at the surface's own temperature. Chapter 3 defines both and shows how a surface can absorb little sunlight while emitting well in the infrared.

As a check on the blackbody approximation, the flux of a 5772 K sphere of radius $R_\odot$ = 6.957 × 10⁸ m [IAU-2015-B3] at one astronomical unit is $\sigma T_\odot^4 (R_\odot/\mathrm{AU})^2$ = 1361.2 W/m², which reproduces the measured solar constant. The real extraterrestrial spectrum ("air mass zero", AM0) departs from the blackbody in detail, with absorption lines and less ultraviolet. Solar absorptance is properly computed with the measured spectrum: the ASTM E-490 reference spectrum is distributed free by the US National Renewable Energy Laboratory [NREL-E490], and Chapter 3 uses its band structure when computing α from spectral reflectance data. The blackbody is adequate for the band fractions quoted here.

![Figure 2.2](figures/out/fig_S2_02_2_spectra.png)

**Figure 2.2** — Solar irradiance at one astronomical unit (5772 K blackbody scaled to 1361 W/m²) and the spectral exitance of a 290 K blackbody. Solar absorptance is weighted over the left band and infrared emittance over the right. The NREL E-490 AM0 data could not be downloaded when this figure was built, so the solar curve is the blackbody approximation.
*[Source: Planck's law; IAU-2015-B3; `analysis/ch02_solar_spectrum.py`.]*

---

## 2.2 Earth's reflected and emitted radiation

### 2.2.1 Albedo: definition, cloud and surface, solar-zenith dependence

The **albedo** $a$ is the fraction of incident sunlight that the Earth and its atmosphere reflect back to space. Its global annual mean is close to 0.30, the value the simulator uses for its nominal environment (`simulation.yaml`). Locally it ranges from below 0.1 over open ocean to above 0.7 over fresh snow or thick cloud. For a spacecraft the albedo that matters is the one seen by a wide-field radiometer at orbital altitude, averaged over the patch of Earth the spacecraft can see and over the time it takes to pass.

An orbiting surface absorbs reflected sunlight at the rate

$$
Q_{alb} = \alpha\, S\, a\, F\, A \cos\zeta
$$

where $F$ is the surface's view factor to the Earth (§2.4.2), $A$ its area and $\zeta$ the solar zenith angle at the sub-satellite point. The cosine accounts for the reduced sunlight per unit area of Earth when the Sun is low. This is the "sub-satellite" model the simulator uses, with the cosine replaced by zero on the night side. It is an approximation: it lumps the illumination of the whole visible disc into the value at one point.

Real reflectance also depends on the solar zenith angle itself. The Earth reflects more at grazing Sun angles, through forward scattering from cloud tops and the bidirectional reflectance of ocean and ice. Anderson, Justus and Batts fitted the dependence from Earth Radiation Budget Experiment (ERBE) data as a correction added to the albedo at zero zenith angle [TM-2001-211221 §4.2.1]:

$$
a(\zeta) = a(0) + c_4 \zeta^4 + c_3 \zeta^3 + c_2 \zeta^2 + c_1 \zeta
$$

with ζ in degrees, $c_4$ = 4.9115 × 10⁻⁹, $c_3$ = 6.0372 × 10⁻⁸, $c_2$ = −2.1793 × 10⁻⁵ and $c_1$ = 1.3798 × 10⁻³. The correction is 0.081 at ζ = 60° and 0.314 at 90° (`analysis/ch02_environment_cases.py`). For an orbit-average analysis the report tabulates the average correction $\langle C \rangle$ against β angle: 0.04 at β = 0 to 10°, 0.05 at 20°, 0.06 at 30° and rising to 0.31 at 90° [TM-2001-211221 Table 4.2.1-1]. Interpolating linearly, EOSAT-1 needs 0.0508 at |β| = 20.8° and 0.0612 at |β| = 31.2°. The report's tables of engineering albedo are referenced to zero zenith angle and are meant to be used with this correction in tools that weight albedo by $\cos\zeta$, as the simulator and the scripts of this book do.

The TM's data are also referenced to the "top of the atmosphere", a source surface 30 km above the Earth's surface, because that is where the reflected and emitted radiation appears to originate. Placing the source at the Earth's surface instead slightly underestimates the flux, by a factor of $(R_E + h)^2/(R_E + 30\ \mathrm{km} + h)^2$ [TM-2001-211221 §3.4.1], which is 0.991 at 513 km. The book keeps the simulator's 6371 km sphere and notes the 0.9 % as one of the uncertainties of the environment.

### 2.2.2 Outgoing longwave radiation

The Earth-atmosphere system is close to radiative balance: the sunlight it absorbs, $(1-a) S/4$ averaged over the globe, it re-emits as thermal infrared. With $a$ = 0.30 and $S$ = 1361 W/m² that balance gives 238 W/m², close to the simulator's nominal OLR of 237 W/m² (`simulation.yaml`). OLR is emitted mostly from the upper troposphere and cloud tops, which are colder than the surface, so its spectrum lies wholly in the thermal infrared and is absorbed by a surface according to its infrared emittance:

$$
Q_{IR} = \varepsilon\, q_{IR}\, F\, A
$$

OLR is highest over warm, clear subtropical deserts and oceans and lowest over high, cold cloud tops in the tropics and over polar ice in winter. It anti-correlates with albedo in most scenes: thick cloud reflects a lot of sunlight and emits little infrared from its cold top, while clear desert does the opposite. That correlation is why the TM gives albedo and OLR in pairs.

### 2.2.3 Averaging time and node time constant

A spacecraft moving at 7.61 km/s (circular speed at 513 km, `analysis/ch02_environment_cases.py`) crosses a weather system in a minute or two. A thin panel with a time constant of two minutes follows the scene below it and sees the extremes of albedo and OLR of individual cloud fields. A massive structure with a time constant of two hours averages over many scenes and sees something close to the orbit average. A single "hot albedo" value cannot serve both.

Anderson, Justus and Batts built their tables by computing running means of 16-second ERBE measurements over averaging times from 16 seconds to 24 hours, and then cutting the tails of each distribution at the 0.04 and 99.96 percentiles, about ±3.3 standard deviations for a normal distribution [TM-2001-211221 §4.2.3]. For each averaging time they give three hot pairs (maximum albedo, maximum OLR, and a "combined" pair where both are high together) and three cold pairs, separately for low, medium and high inclination orbits. Figure 2.3 replots their high-inclination table (inclination above 60°), which covers EOSAT-1's 97.39°.

![Figure 2.3](figures/out/fig_S2_02_3_averaging.png)

**Figure 2.3** — Engineering extreme albedo (left, at zero solar zenith angle) and OLR (right) against averaging time for high-inclination orbits. The green lines mark the time constants of EOSAT-1's body panels (about 2 minutes), wings and units (about 12 minutes) and the body as a whole (about 2 hours).
*[Source: TM-2001-211221 Table 4.2.3-3, replotted from the transcription in `analysis/ch02_environment_cases.py`.]*

In Figure 2.3 the extremes collapse as averaging time grows: the maximum albedo falls from 0.50 at 16 s to 0.28 at 90 minutes and 0.24 at 24 hours, and the minimum OLR rises from 108 W/m² at 16 s to 193 W/m² at 90 minutes. The TFAWS 2023 lecture quotes the same collapse for albedo, 0.06 to 0.50 at 16 s against 0.18 to 0.24 at 24 h [TFAWS-2023]. And the combined pairs vary much less than the single-parameter extremes, because a scene that is extreme in one is ordinary in the other. The TM warns that its maximum-OLR values for 6 and 24 hours include night-side data and may underestimate the maximum for an always-daylight Sun-synchronous satellite by perhaps 15 W/m² [TM-2001-211221 Table 4.2.3-3]; EOSAT-1 has an eclipse every orbit, so the warning does not apply. The TFAWS 2023 slides reprint a version of this table whose minimum and maximum OLR columns differ from the TM's by up to 36 W/m²; the book uses the TM, the primary source, and notes the difference as a reason to read the original.

**The time constant of a node.** To match an averaging time to a node, the engineer needs the node's thermal time constant. For a node of capacity $C$ coupled by conductances $G_j$ to its neighbours and radiating with emittance $\varepsilon$ and area $A$ to space, linearising radiation about a temperature $T$:

$$
\tau = \frac{C}{\sum_j G_j + 4\sigma \varepsilon A T^3 + \sum_k 4 \sigma (\varepsilon A)_k T^3}
$$

where the last sum covers internal radiative couplings. Table 2.1 lists EOSAT-1's nodes at $T$ = 283 K, with the TM averaging time nearest to each in logarithmic distance (`analysis/ch02_environment_cases.py`).

**Table 2.1** — Local time constants of EOSAT-1 nodes at 283 K and the matching TM-2001-211221 averaging time.

| Node | C (J/K) | τ (s) | τ (min) | Averaging time |
|---|---|---|---|---|
| −Z panel (imager radiator) | 135 | 81 | 1.4 | 128 s |
| +Y panel | 171 | 111 | 1.9 | 128 s |
| −Y panel | 171 | 133 | 2.2 | 128 s |
| +Z panel | 108 | 144 | 2.4 | 128 s |
| −X panel | 378 | 163 | 2.7 | 128 s |
| +X panel | 378 | 187 | 3.1 | 128 s |
| Structure (local) | 2867 | 315 | 5.3 | 128 s |
| TT&C | 270 | 338 | 5.6 | 128 s |
| OBC | 315 | 484 | 8.1 | 896 s |
| Payload (imager) | 990 | 651 | 10.9 | 896 s |
| Wings | 963 | 740 | 12.3 | 896 s |
| AOCS | 810 | 810 | 13.5 | 896 s |
| Thruster (iodine reservoir) | 200 | 3509 | 58.5 | 896 s |
| Battery | 540 | 1800 | 30.0 | 30 min |
| Propulsion module | 1830 | 2467 | 41.1 | 30 min |
| Whole body, one node | 9013 | 7086 | 118.1 | 90 min |

*[Source: `subsystems/tcs.yaml` network; `analysis/ch02_environment_cases.py`.]*

The structure's local time constant of 5.3 minutes is misleading on its own. It is short because the structure is tightly coupled to the panels (6.6 W/K in total), but the panels are themselves tied to the structure, so the structure and panels move together with the time constant of the whole body, about two hours. A local time constant says how fast a node relaxes towards its neighbours; the time constant that matters for choosing an environment is the one with which the node follows a change in the external environment, and for a node buried in the network that is the body's. The engineer therefore uses the 128-second or 896-second values for panels, wings and other lightly coupled external surfaces, and the 90-minute values for the structure, the battery and the internal units whose temperatures follow the body. Chapter 6 computes the network's own modes, which make this distinction rigorous.

### 2.2.4 Open data: CERES fields

The ERBE data behind the TM date from 1984 to 1987. The Clouds and the Earth's Radiant Energy System (CERES) instruments have flown since 1997, and NASA Langley distributes their top-of-atmosphere fluxes free, including the Energy Balanced and Filled (EBAF) monthly maps of reflected shortwave and outgoing longwave flux on a 1° grid [CERES]. A student can download a month of EBAF data and sample it along a ground track to see the latitude structure the TM statistics summarise: bright, cold tropical convection; dark, warm subtropical oceans; bright polar ice. Monthly 1° means are long-time averages and cannot replace the TM's short-averaging extremes, but they show where a polar orbiter like EOSAT-1 meets its extremes (over the poles in local summer, over the tropical cloud belts and over the Sahara) and they allow a project to check whether its environment assumptions still describe the present climate.

---

## 2.3 Orbit geometry

### 2.3.1 The β angle and Sun-synchronous orbits

The **β angle** is the angle between the Sun direction and the orbit plane, positive when the Sun is on the side of the orbit normal $\hat{h}$:

$$
\sin\beta = \hat{s} \cdot \hat{h}
$$

For an orbit of inclination $i$ and right ascension of the ascending node Ω, the unit orbit normal in the equatorial inertial frame is $\hat{h}$ = (sin $i$ sin Ω, −sin $i$ cos Ω, cos $i$). With the Sun at right ascension $\alpha_\odot$ and declination $\delta_\odot$, $\hat{s}$ = (cos δ cos α, cos δ sin α, sin δ), and the dot product gives

$$
\sin\beta = \cos\delta_\odot \sin i \sin(\Omega - \alpha_\odot) + \sin\delta_\odot \cos i
$$

[TFAWS-2014]. The β angle changes for two reasons: the Sun moves along the ecliptic through the year (changing $\alpha_\odot$ and $\delta_\odot$), and the orbit plane precesses under the Earth's oblateness (changing Ω). In a **Sun-synchronous** orbit the inclination is chosen so that Ω advances at the Sun's mean rate, 0.9856° per day, which keeps $\Omega - \alpha_\odot$, and therefore the local time of the nodes, nearly constant. The β angle then varies only through the declination term and through the small difference between the Sun's true and mean motion (the equation of time). EOSAT-1's inclination of 97.39° is the exact Sun-synchronous value for its TLE mean motion (`orbit.yaml`); the SGP4 secular node rate of its TLE is 0.98552° per day (`analysis/ch02_eclipse_models.py`).

### 2.3.2 Eclipse: cylindrical shadow, conical umbra and penumbra

Model the Earth's shadow as a cylinder of radius $R$ extending away from the Sun, and consider a circular orbit of radius $r = R + h$. At orbit phase $u$ measured from the point nearest the Sun ("orbit noon"), the angle ψ between the satellite's position vector and the anti-Sun direction satisfies cos ψ = −cos β cos $u$, and the satellite is in shadow when it is behind the Earth and $r \sin\psi < R$. Writing $\rho = \arcsin(R/r)$ for the Earth's angular radius seen from the satellite, shadow requires ψ < ρ, and the shadowed arc is symmetric about orbit midnight. Its half-width $u_e$ (measured from midnight) satisfies $\cos u_e = \cos\rho / \cos\beta$, so the eclipse fraction is

$$
f = \frac{1}{\pi} \arccos\left( \frac{\sqrt{h^2 + 2Rh}}{(R+h)\cos\beta} \right)
$$

using $\cos\rho = \sqrt{h^2 + 2Rh}/(R + h)$. This is D1's equation and the hand-check form in `tools/c2o_core`. Eclipses vanish when cos β < cos ρ, that is above the critical angle

$$
\beta^* = \arcsin\left(\frac{R}{R+h}\right)
$$

and at β = 0 the fraction reduces to $f = \beta^*/\pi$ (Problem 2.3). With the simulator's Earth radius of 6371 km and $h$ = 513 km, β* = 67.74° and the β = 0 eclipse fraction is 0.3763.

The Sun is not a point. Seen from the satellite it is a disc of angular radius $\rho_\odot = \arcsin(R_\odot/r_\odot)$, about 0.27°. The **umbra**, where the whole disc is hidden, is bounded by ψ < ρ − ρ⊙; the **penumbra**, where part of it is hidden, lies between ρ − ρ⊙ and ρ + ρ⊙. Replacing ρ by these limits in the formula above gives conical-umbra and outer-penumbra fractions. The simulator's single eclipse authority (`smo_common/orbit/eclipse.py`) computes the visible fraction of the solar disc from the apparent discs of the Sun and the Earth at every step, which is the same geometry done instant by instant.

### 2.3.3 Worked example 2.1: EOSAT-1's year of β and eclipse

**Inputs.** The canonical TLE (`orbit.yaml`): inclination 97.39°, RAAN 120.0° at the epoch 2026-08-20T12:00Z, mean motion 15.24 rev/day (period 94.49 minutes); configured mean altitude 513 km; Earth radius 6371 km as in the simulator; solar radius from [IAU-2015-B3].

**Method.** Three independent routes, all in `analysis/ch02_eclipse_models.py`:

- *Analytic.* β from the low-precision Sun of `tools/c2o_core` with the node advancing at the SGP4 secular rate, daily for a year; eclipse fraction from the cylindrical, conical-umbra and outer-penumbra formulas at 513 km.
- *Propagated.* The TLE propagated with the open `sgp4` package (WGS-72) for one orbit on each day of the year at 2 s steps. At each step the script computes the fraction of the solar disc hidden by the Earth from the two apparent discs, and reports the umbra fraction, the fraction of the orbit with any part of the Sun hidden, and the light-weighted dark fraction (one minus the orbit mean of the visible solar fraction).
- *Brute force.* The cylinder condition tested on 200 000 points around a circular orbit at three β values, as a check on the closed form.

**Results.** The analytic β runs from −31.21° to −20.76° over the year; the propagated orbit's normal gives −31.20° to −20.79°, agreeing within 0.03°. The smallest |β| (longest eclipse) falls on 22 November 2026 and the largest |β| on 30 July 2027 (Figure 2.4). Table 2.2 gives the eclipse fractions.

**Table 2.2** — EOSAT-1 eclipse fraction and duration (period 94.49 min) by model.

| Model | β* (deg) | f at β = 0 | f at \|β\| = 20.8° | f at \|β\| = 31.2° |
|---|---|---|---|---|
| Cylindrical, 513 km | 67.74 | 0.3763 | 0.3672 (34.70 min) | 0.3540 (33.45 min) |
| Conical umbra, 513 km | 67.47 | 0.3749 | 0.3656 (34.54 min) | 0.3522 (33.28 min) |
| Umbra + penumbra, 513 km | 68.01 | 0.3778 | 0.3688 (34.85 min) | 0.3558 (33.61 min) |
| SGP4 orbit, light-weighted dark fraction | n/a | n/a | 0.3688 (34.85 min) | 0.3552 (33.56 min) |
| O1 NUMBER_LOG (simulator propagator, 30 s sampling) | n/a | n/a | 0.372 (35.2 min) | 0.351 (33.2 min) |

*[Source: `analysis/ch02_eclipse_models.py`; O1 `NUMBER_LOG.md`.]*

The penumbra crossing at each eclipse entry and exit lasts 9.1 s at |β| = 20.8° and 10.1 s at 31.2°, so the umbra and outer-penumbra fractions differ by about 20 s per orbit. The brute-force check reproduces the cylindrical fractions to four decimals (0.37634, 0.36720 and 0.35397 against 0.3763, 0.3672 and 0.3540).

**Reconciliation with the O1 number log.** O1's values come from `sim/tools/power_budget.py`, which counts eclipse samples at 30 s steps over one orbit per day. At 94.49 minutes that is 189 samples per orbit, so its eclipse fraction is quantised in steps of 0.0053, about 30 s. The residuals of Table 2.2 (−0.004 and +0.003 against the light-weighted SGP4 values) are inside that resolution. The propagated route also shows that the SGP4 orbit's geocentric radius corresponds to a mean height of 502.2 km above the 6371 km sphere (492.2 to 509.1 km over the year's orbits), lower than the configured 513 km, which is a geodetic altitude above the WGS-84 ellipsoid. The lower spherical height lengthens the eclipse slightly, which is why the propagated dark fraction at |β| = 31.2° exceeds the 513 km umbra value. D3, *Space Environment*, owns the explanation of altitude definitions for the series; for thermal design the difference of 0.003 in eclipse fraction is negligible.

**Sanity check.** At β = 0 the cylindrical fraction equals β*/π = 67.74°/180° = 0.3763 exactly. The eclipse fraction falls as |β| grows, as it must, and stays well away from zero because |β| never approaches β*. The book quotes EOSAT-1's eclipse as 33.6 to 34.9 minutes (light-weighted, propagated), with O1's 33.2 to 35.2 minutes as the same quantity at coarser sampling.

![Figure 2.4](figures/out/fig_S2_02_4_beta_year.png)

**Figure 2.4** — EOSAT-1's β angle over the year from the TLE epoch (top) and eclipse fraction (bottom): cylindrical shadow at 513 km, and the SGP4-propagated orbit with a finite solar disc. The grey band is the range in O1's number log.
*[Source: `analysis/ch02_eclipse_models.py`.]*

For the thermal designer the conclusion is that EOSAT-1's β is always negative and never small: the −Y face sees the Sun at an incidence of 20.8° to 31.2° from grazing in every sunlit arc, the +Y face never sees it, and the eclipse duration changes by only 1.3 minutes over the year. There is no hot season of continuous sunlight and no cold season of long eclipses. That would not be true of a dawn-dusk orbit (Problem 2.2), whose β lies near 60 to 90° and which passes through an eclipse season every year.

---

## 2.4 Fluxes on a spacecraft

### 2.4.1 Sun on a face of a body-pointed spacecraft

In EOSAT-1's nominal attitude the body frame is tied to the local orbital frame: +Z to zenith, +X along velocity, +Y along the orbit normal. In that frame the Sun direction at orbit phase $u$ (zero at orbit noon) is

$$
\hat{s} = (-\cos\beta \sin u,\ \sin\beta,\ \cos\beta \cos u)
$$

A flat face of area $A$, outward normal $\hat{n}$ and solar absorptance α absorbs

$$
Q_{sun} = \alpha S A \max(0, \hat{n}\cdot\hat{s})\, \nu
$$

where ν is 1 in sunlight and 0 in umbra (between 0 and 1 in the penumbra). Two faces have closed-form orbit averages that make good checks on any numerical integration. The zenith face sees $\hat{n}\cdot\hat{s}$ = cos β cos $u$, positive for |$u$| < 90°, an arc that is always sunlit because the eclipse lies on the night side; averaging over the orbit:

$$
\bar{Q}_{+Z} = \frac{\alpha S A \cos\beta}{\pi}
$$

The face along the orbit normal on the Sun side sees $\hat{n}\cdot\hat{s}$ = |sin β| at every sunlit phase, so

$$
\bar{Q}_{-Y} = \alpha S A |\sin\beta|\,(1 - f)
$$

### 2.4.2 Albedo and Earth IR through the flat-plate Earth view factor

The fraction of a flat plate's diffuse emission that reaches the Earth, and by reciprocity the factor that scales the Earth's diffuse emission arriving at the plate, is the plate's **view factor** to the Earth, $F$. For a plate whose normal makes an angle θ with nadir, at an altitude where the Earth subtends angular radius ρ, $F$ has three regimes [TFAWS-2014; HOWELL]. When the whole Earth disc lies in front of the plate (θ ≤ 90° − ρ),

$$
F = \cos\theta \left(\frac{R}{R+h}\right)^2
$$

When the plate faces away from the whole disc (θ ≥ 90° + ρ), $F$ = 0. In between, the plate sees part of the disc and a longer closed form applies; Chapter 4 derives all three and Appendix B gives the algebra. At 513 km the nadir value is 0.8565, a plate whose normal is perpendicular to nadir sees 0.2647, and the average over all orientations, which applies to a tumbling plate, is 0.3106 (NUMBERS H2). Figure 2.5 plots $F$ against θ.

![Figure 2.5](figures/out/fig_S2_02_5_viewfactor.png)

**Figure 2.5** — The flat-plate Earth view factor against the angle between the plate normal and nadir at 513 km, with the full-view (θ ≤ 22.26°), partial-view and no-view (θ ≥ 157.74°) regimes; points are numerical quadrature over the Earth's disc.
*[Source: closed form in `tools/c2o_core` (`albedo_view_factor_plate`); quadrature in `analysis/00_baseline_check.py` and `analysis/ch04_viewfactors.py`.]*

The absorbed albedo and Earth-infrared terms are then

$$
Q_{alb} = \alpha S a F A \max(0, \cos\beta\cos u), \qquad Q_{IR} = \varepsilon\, q_{IR} F A
$$

using cos ζ = cos β cos $u$ for the sub-satellite solar zenith angle. The albedo term goes to zero at the terminator and on the night side; the Earth-infrared term is constant around the orbit in this orbit-average model.

**Electricity leaves as power.** A face covered with solar cells absorbs sunlight at α ≈ 0.91, but while the array is delivering power part of the absorbed energy leaves the face as electricity and appears as heat wherever the load dissipates it. The simulator subtracts $K (S/1361) A_{cell} \max(0, \hat{n}\cdot\hat{s})$ from the face's absorbed sunlight, where $K$ is the array's delivered power per square metre of cell at normal incidence and 1361 W/m², 291.2 W/m² at beginning of life from the loss stack in `eps.yaml` (the comment there quotes 292 W/m²). Chapter 3 shows that this is equivalent to lowering the cells' effective absorptance by about 0.21.

### 2.4.3 Worked example 2.2: absorbed heat on each EOSAT-1 face

**Inputs.** Face areas, normals and coatings from `subsystems/tcs.yaml` `network.surfaces` (area-weighted α and ε, Chapter 3); cell areas and the loss stack from `eps.yaml`; nominal environment $S$ = 1361 W/m², $a$ = 0.30, $q_{IR}$ = 237 W/m² (`simulation.yaml`); 513 km on a 6371 km sphere; cylindrical shadow; nominal nadir attitude; β = −31.2° and −20.8°. Wings excluded: they are separate nodes coupled to the body by 0.05 W/K hinges, and Chapter 3 treats them.

**Method.** Evaluate $Q_{sun}$, $Q_{alb}$, $Q_{IR}$ and the electrical extraction for each face at 3600 points around the orbit and average (`analysis/ch02_orbit_flux.py`, which reproduces the pass-0 baseline of NUMBERS H3). Check the direct-sun averages of +Z and −Y against the closed forms of §2.4.1.

**Results.** Table 2.3.

**Table 2.3** — Orbit-average absorbed heat on EOSAT-1's body faces, nominal attitude and environment (W; net = sun + albedo + IR − electrical).

| Face (node) | F | Sun | Albedo | Earth IR | Electrical | Net, β −31.2° | Net, β −20.8° | Peak net, β −31.2° |
|---|---|---|---|---|---|---|---|---|
| +X, −X (each) | 0.2647 | 15.70 | 1.73 | 4.51 | 3.43 | 18.50 | 19.46 | 58.21 |
| +Y (never sunlit) | 0.2647 | 0.00 | 0.84 | 1.98 | 0.00 | 2.82 | 2.90 | 4.61 |
| −Y (Sun side) | 0.2647 | 12.95 | 0.84 | 1.98 | 2.92 | 12.84 | 9.63 | 20.13 |
| +Z zenith | 0 | 6.38 | 0.00 | 0.00 | 1.43 | 4.95 | 5.41 | 15.56 |
| −Z nadir radiator | 0.8565 | 0.24 | 0.60 | 4.19 | 0.00 | 5.04 | 5.07 | 7.44 |
| **Body total** | | | | | | **62.65** | **61.94** | 95.8 |

Component columns are for β = −31.2°. *[Source: `analysis/ch02_orbit_flux.py`.]*

The body absorbs 62.65 W on average at β = −31.2° and 61.94 W at −20.8°, varying around the orbit between 17.2 W in eclipse (Earth infrared alone) and 95.8 W in sunlight. The larger |β| gives the larger total: the −Y face gains more from the higher Sun than ±X and +Z lose, and the eclipse is shorter. For the body, β = −31.2° is therefore the hot-case β and −20.8° the cold-case β.

**Checks.** The closed form for the zenith face gives α S A cos β/π = 6.381 W at β = −31.2° and 6.974 W at −20.8°; the integration gives 6.381 and 6.974 W. For the −Y face, α S A |sin β| (1 − f) = 12.950 and 8.695 W against 12.946 and 8.699 W from the integration; the residual of 0.004 W comes from the 0.1° phase resolution at the eclipse edges. The −Z face receives 0.24 W of direct sunlight on average: near the terminator the Sun is below the local horizontal plane and shines on the nadir face for a few minutes before eclipse entry and after exit. That small term is real, and the radiator design of Chapter 8 must include it.

![Figure 2.6](figures/out/fig_S2_02_6_face_flux.png)

**Figure 2.6** — Net absorbed heat on each EOSAT-1 body face around one orbit at β = −31.2° in the nominal environment, and the body total (dashed, right axis). The ±X faces take the Sun in turn on the morning and evening halves of the sunlit arc; −Y receives the Sun at a constant angle all through it.
*[Source: `analysis/ch02_orbit_flux.py`.]*

Figure 2.6 shows how uneven the loading is. Each ±X face carries a peak of 58.2 W for a few minutes, while the never-sunlit +Y face never exceeds 4.6 W. The panels have time constants of two to three minutes (Table 2.1), so their temperatures follow these curves closely; the structure, with the time constant of the whole body, responds to the orbit average.

---

## 2.5 Design environments

### 2.5.1 Hot and cold case parameter sets

A design environment is a set of values ($S$, $a$, $q_{IR}$, β, attitude) chosen so that the predicted temperature of a node is at its extreme. The simulator runs a single orbit-average environment, with a hot set of 1414 W/m², 0.35 and 261 W/m² and a cold set of 1322 W/m², 0.25 and 218 W/m², taken in its design note from a handbook that is not openly available (`docs/plan_2026-11/THERMAL_MODEL.md` §4). For the book's own analyses, extension X4 re-sources the sets to NASA/TM-2001-211221 and matches them to the time constant of the node [EXTENSION X4].

### 2.5.2 Worked example 2.3: environment cases matched to time constant

**Inputs.** TM-2001-211221 Table 4.2.3-3 (high-inclination orbits) and Table 4.2.1-1 (albedo correction), transcribed in `analysis/ch02_environment_cases.py` and checked against the page image of the report; solar flux 1407.6 W/m² for hot cases and 1316.7 W/m² for cold cases (§2.1.1); β = −31.2° (hot) and −20.8° (cold) from Worked example 2.2; the node time constants of Table 2.1; internal dissipation for the single-node check from NUMBERS H4 (hot 41.6 W, cold-season load shed 7.7 W).

**Method.** For each averaging time, add $\langle C \rangle$(β) to each tabulated albedo, then evaluate every candidate pair (maximum albedo, combined and maximum OLR for hot; minimum albedo, combined and minimum OLR for cold) on the EOSAT-1 body with the orbit-flux routine of Worked example 2.2. The governing pair for the body is the one with the largest (hot) or smallest (cold) orbit-average absorbed heat. Repeat for the −Z radiator alone, whose low α and high ε weight Earth infrared more heavily. Finally, compute the single-node body temperature with the configured and proposed sets.

**Results.** Table 2.4 shows the candidates at the two averaging times that matter for EOSAT-1.

**Table 2.4** — TM-2001-211221 high-inclination pairs evaluated on EOSAT-1 (albedo after the ⟨C⟩ correction; Q = orbit-average absorbed heat, W).

| Case and averaging time | Pair | Albedo | OLR (W/m²) | Q body | Q −Z face |
|---|---|---|---|---|---|
| Hot, 896 s | maximum albedo | 0.411 | 202 | 63.87 | 4.68 |
| | combined | 0.341 | 259 | 66.62 | 5.54 |
| | **maximum OLR** | 0.261 | 294 | **67.57** | **5.99** |
| Hot, 90 min | maximum albedo | 0.341 | 214 | 63.36 | 4.74 |
| | **combined** | 0.321 | 244 | **65.14** | 5.23 |
| | maximum OLR | 0.281 | 250 | 64.78 | **5.26** |
| Cold, 896 s | minimum albedo | 0.141 | 264 | 59.22 | 5.18 |
| | combined | 0.221 | 218 | 57.50 | 4.54 |
| | **minimum OLR** | 0.381 | 148 | **55.66** | **3.64** |
| Cold, 90 min | minimum albedo | 0.211 | 231 | 58.24 | 4.75 |
| | combined | 0.241 | 218 | 57.91 | 4.58 |
| | **minimum OLR** | 0.311 | 193 | **57.51** | **4.29** |

*[Source: TM-2001-211221 Tables 4.2.1-1 and 4.2.3-3; `analysis/ch02_environment_cases.py`.]*

For the whole body (90-minute averaging) the hot case is governed by the combined pair, 0.321 and 244 W/m², and the cold case by the minimum-OLR pair, 0.311 and 193 W/m². The body's surfaces absorb sunlight and infrared in similar proportions, so in the hot case a scene where both are moderately high beats either single extreme; in the cold case low OLR wins because the Earth-infrared term is constant around the orbit while albedo acts only on the sunlit half. For the −Z radiator the maximum-OLR pair governs the hot case at both averaging times, by a small margin at 90 minutes (5.26 against 5.23 W), as expected for a surface with α/ε = 0.31.

The single-node body temperatures (Table 2.5) show what the re-sourcing changes.

**Table 2.5** — Single-node body temperature with the configured and the TM-based 90-minute environments.

| Set | S (W/m²) | Albedo | OLR (W/m²) | Q env (W) | P int (W) | T orbit-average (°C) | Orbit range (°C) |
|---|---|---|---|---|---|---|---|
| Configured hot | 1414.0 | 0.350 | 261 | 67.15 | 41.6 | +23.7 | +18.1 … +28.7 |
| TM hot, 90 min | 1407.6 | 0.321 | 244 | 65.14 | 41.6 | +22.3 | +16.8 … +27.2 |
| Configured cold | 1322.0 | 0.250 | 218 | 58.27 | 7.7 | −11.2 | −16.2 … −6.5 |
| TM cold, 90 min | 1316.7 | 0.311 | 193 | 57.51 | 7.7 | −11.9 | −17.1 … −7.1 |

*[Source: `analysis/ch02_environment_cases.py`; configured rows reproduce NUMBERS H4.]*

At body level the configured sets and the TM-based sets give temperatures within 1.4 K hot and 0.8 K cold of each other. The configured hot set is slightly more severe and the cold set slightly less severe than the TM's 90-minute extremes, so neither direction is unconservative by more than about 1 K for the body. For panels and wings, whose time constants call for the 128-second or 896-second values, the difference is much larger: the 896-second hot pair puts 294 W/m² of OLR on the radiator against the configured 261 W/m², and the 896-second cold pair 148 W/m² against 218 W/m². A radiator designed with the configured cold set would overestimate its minimum temperature. The book therefore uses:

- for body-level and internal nodes (structure, battery, OBC, propulsion): the TM 90-minute sets, hot 1407.6 W/m² / 0.321 / 244 W/m² and cold 1316.7 W/m² / 0.311 / 193 W/m²;
- for external panels, wings and radiators: the TM 896-second sets, hot 1407.6 W/m² / 0.261 / 294 W/m² and cold 1316.7 W/m² / 0.381 / 148 W/m², or the 128-second sets where a node's time constant is below about five minutes and its response to a single scene matters (Problem 2.7);
- the simulator's configured sets, unchanged, whenever the book compares its predictions with simulator runs.

This is design-review finding **S2-DR-03**: the simulator's hot and cold environment sets come from a closed source, use a solar constant of 1367 W/m² rather than the 1361 W/m² of the nominal environment, and are single orbit-average values applied to all nodes. Options: (a) keep them in the simulator and use the TM-based sets for design analysis (the book's choice; the simulator is a training tool whose environment need not be a design envelope); (b) replace them in the simulator with the TM 90-minute sets, which changes body temperatures by about 1 K; (c) add short-averaging environment pulses to the simulator so that panel and wing extremes become visible to operators. The author's ruling is open question 1 in PLAN.md.

**Sanity check.** The configured rows of Table 2.5 reproduce the pass-0 baseline (NUMBERS H4) to 0.1 K, so the routine is the same. The ⟨C⟩ interpolation returns the tabulated values at β = 20° and 30° exactly. The minimum-OLR pair governing the cold body case agrees with the TM's own observation that the extreme case depends on the ratio of absorptance to emittance [TM-2001-211221 §4.2.3].

### 2.5.3 Seasons, β extremes and attitude modes

Three more choices complete a design environment.

**Season and β together.** In a Sun-synchronous orbit the date fixes both the solar distance and the β angle. For EOSAT-1 the largest |β| (the body's hot β) falls on 30 July, a few weeks after aphelion, and the smallest |β| (the cold β) on 22 November, approaching perihelion. The two effects therefore oppose each other. Evaluating the body's absorbed heat in the nominal albedo and OLR with β and solar flux taken on the same date, every five days through the year, gives a maximum of 63.94 W on 17 January (β = −25.9°, S = 1406 W/m²) and a minimum of 61.15 W on 6 July (β = −30.5°, S = 1317 W/m²) (`analysis/ch02_environment_cases.py`). Stacking the worst β with the worst solar flux regardless of date gives 64.21 W and 60.48 W. The decoupled stack is more severe by 0.27 W hot and 0.67 W cold, about 0.2 K and 0.6 K on the body (single-node slopes of 0.70 and 0.95 K/W). The book uses the decoupled stack: the gain from coupling is small, and the decoupled case stays valid if the launch slips and the node drifts.

**Attitude.** The fluxes of Worked example 2.2 assume the nominal nadir attitude. In safe mode EOSAT-1 points +X at the Sun (COARSE_SUN, S4, *Attitude Determination and Control*), which puts the largest face normal to the Sun but removes the Sun from −Y and +Z; the author's OBC study found the safe-mode spacecraft about 22 K colder than nominal, partly because of the lower load and partly because of the attitude (`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1). A tumbling spacecraft after separation sees orientation averages: one quarter of its area in sunlight on average for a convex body, and the Earth through the sphere view factor 0.3106. Each attitude mode the spacecraft can enter for long enough to approach thermal equilibrium needs its own case.

**Beginning and end of life.** Surface properties degrade in orbit, chiefly the solar absorptance of white paints (Chapter 3). The hot case uses end-of-life properties and the cold case beginning-of-life properties. Chapter 11 assembles all of these choices into EOSAT-1's case matrix.

---

## Summary

The orbital thermal environment of a LEO spacecraft is direct sunlight, reflected sunlight and Earth infrared, each varying with season, geography and the spacecraft's position. The solar flux follows the inverse square of the Sun's distance between 1407.6 and 1316.7 W/m² for the nominal 1361 W/m², and the solar and terrestrial spectra are separated near 4 µm, which allows solar absorptance and infrared emittance to be treated as independent properties. Albedo and OLR extremes depend on averaging time; NASA/TM-2001-211221 tabulates engineering pairs from 16 seconds to 24 hours, and the right pair for a node is the one whose averaging time matches its time constant: about two minutes for EOSAT-1's panels, about two hours for its body. The β angle and the eclipse fraction follow from the orbit geometry; EOSAT-1's β stays between −31.2° and −20.8° and its eclipse between 33.6 and 34.9 minutes all year. Its body absorbs 62.65 W on average from the environment at β = −31.2°, with peaks of 58 W on a single ±X face. The TM-based design environments change the body temperature by about 1 K from the simulator's configured sets but change the extremes of panels and radiators by much more, which is why the book uses them for design (S2-DR-03).

---

## Problems

**2.1** Compute the solar flux at perihelion and aphelion for $S_0$ = 1361 W/m² and $e$ = 0.0167, and the swing as a percentage of $S_0$. Repeat for $S_0$ = 1367 W/m² and compare with the simulator's hot and cold values.

**2.2** A dawn-dusk Sun-synchronous orbit at 513 km and 97.39° has its ascending node at 18:00 local time, so that $\Omega - \alpha_\odot$ = 90°. Neglecting the equation of time, show that β = arcsin(sin($i$ + δ⊙)). Find the range of β over the year, the solar declination above which the orbit has eclipses, and the dates of the eclipse season.

**2.3** Show that the cylindrical eclipse fraction at β = 0 equals β*/π, and evaluate it at 513 km with $R$ = 6371 km.

**2.4** Compute the Earth view factor of a plate tilted 60° from nadir at 513 km from the partial-view closed form (using `tools/c2o_core` or Chapter 4), and check it by numerical quadrature over the Earth's disc.

**2.5** If EOSAT-1 flew the same orbit with the opposite sign of β, the +Y face would take the Sun instead of −Y. Compute the orbit-average direct-solar heat absorbed by the +Y face at |β| = 31.2° and 20.8°.

**2.6** Compute the duration of each penumbra crossing for EOSAT-1 at |β| = 20.8° and 31.2°.

**2.7** Choose hot and cold albedo-OLR pairs from TM-2001-211221 for a node with τ = 300 s and for a node with τ equal to one orbit, apply the albedo correction for β = −31.2° (hot) and −20.8° (cold), and justify each choice.

**2.8** Evaluate the TM solar-zenith-angle correction at ζ = 60° and explain why an analysis that uses the zero-zenith albedo with a cosine weighting would underestimate the albedo load near the terminator.

**2.9** What fraction of a 5772 K blackbody's energy lies below 4 µm, and what fraction of a 290 K blackbody's energy lies above it? What do the two numbers imply for measuring α and ε?

**2.10** EOSAT-1's body absorbs 63.94 W at its date-coupled annual maximum and 64.21 W with the worst β and worst solar flux stacked regardless of date. Using the single-node slope dT/dQ ≈ T/(4(Q + P)) with T = 296 K, Q = 64 W and P = 41.6 W, estimate the temperature difference between the two approaches.

### Answers

2.1 1407.6 and 1316.7 W/m², swing 6.68 %. With 1367 W/m²: 1413.8 and 1322.5 W/m², which round to the simulator's 1414 and 1322 W/m².
2.2 β from 59.2° to 90.0°; eclipses occur when β < β* = 67.74°, that is when δ⊙ > 14.87°; the eclipse season runs from about 1 May to 12 August (104 days in 2027), with a longest eclipse of 22.2 minutes at β = 59.2°.
2.3 cos ρ = √(h² + 2Rh)/(R + h) and at β = 0 the formula gives f = ρ/π with ρ = β*; f = 67.74/180 = 0.3763.
2.4 0.5086 (closed form), 0.5088 (quadrature).
2.5 12.95 W at |β| = 31.2° and 8.70 W at 20.8°, the same as the −Y face in Table 2.3.
2.6 9.1 s at 20.8° and 10.1 s at 31.2°.
2.7 τ = 300 s is closest to the 128-second averaging time (factor 2.3 against 3.0 for 896 s): hot maximum OLR 0.22 + 0.061 = 0.281 with 331 W/m² for an emitting surface, or maximum albedo 0.49 + 0.061 = 0.551 with 184 W/m² for a high-α surface; cold minimum OLR 0.38 + 0.051 = 0.431 with 111 W/m². τ of one orbit uses the 90-minute values: hot combined 0.321 with 244 W/m² for the body, cold minimum OLR 0.311 with 193 W/m² (Table 2.4).
2.8 0.081. The cosine weighting reduces the reflected flux towards zero at the terminator, but real scenes reflect more strongly at grazing Sun angles; the correction restores that increase, which matters most for nodes with short time constants that see the terminator scenes.
2.9 99.02 % and 99.85 %. Solar absorptance can be measured in a band below about 2.5 to 4 µm (the integrating-sphere range) and infrared emittance above it, each with negligible contamination from the other spectrum.
2.10 dT/dQ = 296/(4 × 105.6) = 0.70 K/W; 0.27 W × 0.70 K/W ≈ 0.19 K.

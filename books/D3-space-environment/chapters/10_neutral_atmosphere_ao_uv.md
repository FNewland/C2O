# Chapter 10 — Neutral Atmosphere, Atomic Oxygen and Ultraviolet

> **Recommended background.** Chapter 1 (solar activity indices and the EOSAT-1 activity cases). Open references used throughout: Emmert et al. (2021), the NRLMSIS 2.0 model paper, and the pymsis documentation; Banks, de Groh and Miller (2004), NASA/TM-2004-213400, on atomic-oxygen interactions with spacecraft materials; ECSS-E-ST-10-04 for the environment models; ECSS-Q-ST-70-06 and ECSS-Q-ST-70-71 for materials testing and selection. Chapter 14 uses the same atmosphere for drag and lifetime; this chapter uses it for what the gas does to surfaces.

At 500 km the atmosphere is a vacuum by any laboratory standard: at moderate solar activity its density is about 5 × 10⁻¹³ of the sea-level value. It still matters to a spacecraft in two ways. Its momentum, delivered at 7.7 km/s, slows the orbit, which is the subject of Chapter 14. Its chemistry attacks surfaces: most of the gas at this height is atomic oxygen, produced by solar ultraviolet splitting O₂ lower down, and each oxygen atom strikes a ram-facing surface with about 4.9 eV of kinetic energy and a strong appetite for carbon. Polymers that survive decades on the ground lose micrometres per month in orbit. The same solar ultraviolet that makes the atomic oxygen also darkens coatings and changes their thermal properties.

This chapter builds the neutral atmosphere along the EOSAT-1 orbit with NRLMSIS 2.1, derives the atomic-oxygen flux onto a surface at any orientation including the thermal spread of the gas, integrates it over the two-year active phase for constant activity and for the NOAA forecast of the declining Cycle 25, and converts fluence into erosion depth for the polymers a CubeSat might expose. It then computes the solar ultraviolet exposure of each face in equivalent sun hours and closes with an inventory of EOSAT-1's outer surfaces against both environments.

## Learning objectives

By the end of this chapter, you will be able to:

1. Use NRLMSIS 2.x to compute density and composition along an orbit for given F10.7 and Ap, and explain how composition changes with altitude and solar activity.
2. Compute atomic-oxygen flux and fluence on ram, wake and side surfaces, including the thermal velocity spread and the co-rotation of the atmosphere.
3. Predict erosion of polymers from published erosion yields and choose protected materials or coatings.
4. Compute the ultraviolet exposure of each face in equivalent sun hours and estimate the thermal consequence of a coating's absorptance change.

---

## 10.1 Structure of the thermosphere

### 10.1.1 Temperature and diffusive separation

Above about 90 km the atmosphere absorbs solar extreme-ultraviolet radiation directly, and its temperature climbs steeply with height before levelling off, by about 300–400 km, at the exospheric temperature. This upper region is the thermosphere. The exospheric temperature follows solar activity: in the NRLMSIS 2.1 global mean used here it is about 775 K at F10.7 = 70, 1 036 K at 140 and 1 202 K at 200, all with Ap = 15.

Above about 120 km collisions are too rare to keep the gas mixed, and each species settles into its own hydrostatic profile with a scale height $H_i = kT/(m_i g)$ inversely proportional to its molecular mass. Heavy molecules (N₂, O₂) fall off quickly with height, atomic oxygen (16 u) more slowly, helium (4 u) and hydrogen (1 u) very slowly. The composition therefore changes with altitude: N₂ dominates below about 200 km, atomic oxygen from there to somewhere between 500 and 800 km, then helium, then hydrogen. A hotter thermosphere has longer scale heights, so at higher solar activity every boundary moves up. Figure 10.1 shows the profiles and Table 10.1 the values at EOSAT-1's altitude.

![Figure 10.1](figures/out/fig_d3_10_1_msis_profiles.png)

**Figure 10.1** — NRLMSIS 2.1 global-mean mass density (left) and species number densities (right) from 200 to 800 km at F10.7 = 70, 140 and 200 sfu, Ap = 15. The shaded band is the WGS-84 altitude range of the EOSAT-1 track (495.9–523.0 km). The global mean is a cos-latitude-weighted average over a 5° × 15° grid at the two equinoxes and two solstices of 2026.

*[Source: computed, `figures/scripts/fig_d3_10_1_msis_profiles.py` from `analysis/ch10_ao_fluence.py`; model EMMERT2021 via PYMSIS.]*

**Table 10.1** — NRLMSIS 2.1 global-mean density and atomic-oxygen content at EOSAT-1's altitude, Ap = 15.

| F10.7 (sfu) | Altitude (km) | Mass density (kg/m³) | O number density (m⁻³) | O number fraction | O mass fraction | He number fraction |
|---|---|---|---|---|---|---|
| 70 | 505.8 | 9.9 × 10⁻¹⁴ | 3.1 × 10¹² | 0.60 | 0.84 | 0.33 |
| 140 | 505.8 | 6.2 × 10⁻¹³ | 2.1 × 10¹³ | 0.85 | 0.91 | 0.10 |
| 200 | 505.8 | 1.5 × 10⁻¹² | 5.2 × 10¹³ | 0.88 | 0.90 | 0.05 |
| 140 | 513.0 | 5.5 × 10⁻¹³ | 1.9 × 10¹³ | 0.84 | 0.91 | 0.11 |

*[Source: `analysis/ch10_ao_fluence.py`, NUMBERS_ch10 §10a.]*

Table 10.1 holds the numbers the rest of the chapter uses. Between the low and high activity cases the mass density at 505.8 km changes by a factor of 15.5 and the atomic-oxygen number density by 16.5. And at solar minimum helium is already a third of the atoms at EOSAT-1's height, although oxygen still carries 84 % of the mass because each oxygen atom weighs four times as much. Atomic oxygen erosion scales with the number of oxygen atoms; drag scales with mass density. The two follow activity together at this altitude, but not in strict proportion.

### 10.1.2 Altitude reference

The EOSAT-1 configuration labels the orbit 513 km, measured with an ellipsoid of 6 371 km equatorial radius; on the WGS-84 ellipsoid the same TLE gives a mean geodetic altitude of 505.8 km (Section 1.1.2 and NUMBERS.md H1). NRLMSIS takes geodetic altitude on WGS-84. At F10.7 = 140 the density at 505.8 km is 1.115 times that at 513.0 km, so evaluating the model at the configuration's label would understate atomic-oxygen flux and drag by about 11 %. This chapter evaluates every model on the real SGP4 track in WGS-84 coordinates, which handles the point automatically.

---

## 10.2 NRLMSIS and its inputs

### 10.2.1 The model

NRLMSIS 2.0 is the Naval Research Laboratory's empirical whole-atmosphere model of temperature and neutral species densities, refitted to a large modern data set and extending from the ground to the exobase [EMMERT2021]. Version 2.1 is the version distributed in the pymsis Python package used here [PYMSIS]. ECSS-E-ST-10-04 specifies which models to use for density and composition in engineering work [ECSS-E-ST-10-04]. Two other models are in common engineering use for drag, JB2008 and DTM; this volume does not use them and does not compare them numerically, because their reference papers are not among the sources verified for it.

NRLMSIS is empirical. It represents the climatology of the thermosphere as a function of position, local time, season and solar and geomagnetic activity, fitted to satellite drag, mass spectrometer, incoherent scatter and remote-sensing data. It does not forecast. This chapter treats the activity inputs, which change density by a factor of 15 at EOSAT-1's altitude, as the dominant uncertainty, ahead of the model's own fitting error.

### 10.2.2 Activity inputs

The model takes three activity inputs: the daily F10.7 of the previous day, the 81-day centred mean F10.7, and the geomagnetic Ap index (a daily value or a history of 3-hourly ap values). Chapter 1 shows how the indices are measured and averaged; the Canadian Penticton series is the source of F10.7. NRLMSIS takes the observed F10.7, the value measured at the actual Sun–Earth distance of the day.

This chapter sets the daily and 81-day values equal to the design case and holds Ap at 15 throughout, as the volume's activity cases specify `[EXTENSION X-5]`. A design calculation that wants the mission-integrated fluence instead of a bounding case uses a forecast. The NOAA Space Weather Prediction Center publishes the Cycle 25 prediction of monthly F10.7 with upper and lower bounds [SWPC-CYCLE]; for August 2026 to July 2028 its predicted value declines from about 125 to 89 sfu, a mean of 109 over the 24 months.

### 10.2.3 Evaluating along the track

The script `analysis/ch10_ao_fluence.py` propagates the EOSAT-1 TLE for 24 hours at 30 s with SGP4, converts each point to WGS-84 latitude, longitude and altitude, and calls NRLMSIS 2.1 at every point with the date and time of that point. A sun-synchronous orbit keeps its local solar time at each latitude, so one day of track samples the diurnal and latitude structure the spacecraft sees throughout its life, apart from seasonal change. For the forecast run the same positions are evaluated with the date advanced one month at a time, which captures the seasonal and solar-cycle changes while keeping the sun-synchronous geometry.

---

## 10.3 Atomic oxygen flux

### 10.3.1 The cold-beam estimate

A spacecraft moving at speed $V$ relative to the local gas sweeps up the atoms in front of it. If the gas were cold, a surface with outward normal $\hat{n}$ would receive a flux

$$\Gamma = n_O\,V\,\max(0, \cos\theta)$$

where $\theta$ is the angle between $\hat{n}$ and the spacecraft velocity relative to the atmosphere. The relevant velocity is relative to the co-rotating atmosphere, $\mathbf{v}_{rel} = \mathbf{v} - \boldsymbol{\omega}_E \times \mathbf{r}$. For EOSAT-1's retrograde 97.4° orbit the co-rotation adds to the speed: the track mean of $|\mathbf{v}_{rel}|$ is 7.685 km/s against an inertial 7.616 km/s (NUMBERS.md H1). At the equator the co-rotation velocity, 501 m/s, is almost perpendicular to the orbit plane, so it appears as a crosswind on the ±Y faces that changes sign between the ascending and descending halves of the orbit.

### 10.3.2 Thermal spread: the drifting Maxwellian

The gas is not cold. At 1 036 K an oxygen atom's most probable thermal speed is

$$c = \sqrt{\frac{2kT}{m_O}} = 1\,030\ \mathrm{m/s}$$

so the speed ratio $s = V/c$ is 7.46. Thermal motion spreads the arrival directions about the ram vector, which gives a small flux to side faces and a vanishing one to the wake. The flux onto one side of a plate from a gas with a Maxwellian distribution drifting at speed $V$ towards it, with the drift at angle $\theta$ to the plate's normal, follows from integrating the velocity component normal to the plate over the half of velocity space moving into it:

$$\Gamma(\theta) = \frac{n\,c}{2\sqrt{\pi}}\left[\exp\!\left(-s^2\cos^2\theta\right) + \sqrt{\pi}\,s\cos\theta\,\left(1 + \mathrm{erf}(s\cos\theta)\right)\right]$$

The formula can be checked at its limits. For $s\cos\theta \gg 1$ the bracket tends to $2\sqrt{\pi}\,s\cos\theta$ and $\Gamma \to nV\cos\theta$, the cold beam. For $\theta$ = 90°, a face parallel to the flow, $\Gamma = nc/(2\sqrt{\pi}) = n\bar{c}/4$, the random flux of a stationary gas, which is 3.78 % of the ram flux at $s$ = 7.46. For $s \to 0$ every orientation receives $n\bar{c}/4$, as in a stationary gas. The script also checks the formula by Monte Carlo, sampling two million thermal velocities and counting the flux onto the plate. At $\cos\theta$ = 1, 0.5 and 0 the Monte Carlo result agrees with the formula to better than 0.06 %; at $\cos\theta$ = −0.5 both give a flux below 10⁻⁷ of ram, which is zero for engineering purposes.

*[Source: derived; check values from `analysis/ch10_ao_fluence.py`, NUMBERS_ch10 §10b.]*

Banks, de Groh and Miller describe the same effect: the random thermal velocity of the hot gas, combined with the orbital and co-rotation velocities, spreads the arrival angles and impact energies of the oxygen atoms about the ram direction [BANKS2004]. The practical consequence is that a surface facing within a few tens of degrees of ram receives essentially the cold-beam flux, and side faces receive a few per cent of it.

### 10.3.3 EOSAT-1 face fluxes

In the nominal attitude (`geometry.yaml`: +X near the velocity, +Z zenith, +Y along the orbit normal), the +X face is the ram face and −X the wake. The deployed wings rotate about +Y to track the Sun; their cell side faces the Sun's projection in the body X–Z plane, and their back faces the opposite way, so each side of the wing turns into the ram for part of every orbit. Figure 10.2 shows the resulting flux on each surface over two orbits, and Table 10.2 gives the orbit averages.

![Figure 10.2](figures/out/fig_d3_10_2_ao_track.png)

**Figure 10.2** — Atomic-oxygen flux on the EOSAT-1 body faces and the Sun-tracking wings over two orbits from the TLE epoch, NRLMSIS 2.1 at F10.7 = 140, Ap = 15, with the drifting-Maxwellian flux and the co-rotating atmosphere.

*[Source: computed, `figures/scripts/fig_d3_10_2_ao_track.py`.]*

**Table 10.2** — Orbit-average atomic-oxygen flux on EOSAT-1 surfaces (atoms cm⁻² s⁻¹), one day of track, Ap = 15.

| Surface | F10.7 = 70 | F10.7 = 140 | F10.7 = 200 | Ratio to ram (F140) |
|---|---|---|---|---|
| +X (ram) | 1.85 × 10¹² | 1.23 × 10¹³ | 2.86 × 10¹³ | 1 |
| +Y | 8.2 × 10¹⁰ | 5.9 × 10¹¹ | 1.43 × 10¹² | 0.048 |
| −Y (Sun side) | 5.9 × 10¹⁰ | 4.6 × 10¹¹ | 1.16 × 10¹² | 0.037 |
| +Z (zenith) | 6.1 × 10¹⁰ | 4.7 × 10¹¹ | 1.17 × 10¹² | 0.038 |
| −Z (nadir) | 6.2 × 10¹⁰ | 4.7 × 10¹¹ | 1.17 × 10¹² | 0.038 |
| −X (wake) | ≈ 0 | ≈ 0 | ≈ 0 | < 10⁻¹⁰ |
| Wing front (cells) | 4.8 × 10¹¹ | 3.3 × 10¹² | 8.0 × 10¹² | 0.27 |
| Wing back | 7.1 × 10¹¹ | 4.1 × 10¹² | 9.1 × 10¹² | 0.34 |

*[Source: `analysis/ch10_ao_fluence.py`, NUMBERS_ch10 §10b.]*

The ±Z faces see only the thermal component, 3.8 % of ram. The ±Y faces see the thermal component plus the co-rotation crosswind, which happens to favour +Y on average for this orbit: 4.8 % against 3.7 %. The wing back receives a third of the ram flux because, at a local time of 10:00 and β around −20° to −31°, the Sun-tracking wing turns its back towards the velocity vector during the part of the orbit when the Sun is behind the spacecraft. Including the thermal spread lowers the ram flux by only 0.11 % below the cold-beam value, so the cold beam is an excellent approximation for the ram face; it gives a wrong answer of zero for the side faces.

---

## 10.4 Fluence over the mission

### 10.4.1 Constant-activity cases

The two-year fluence on each face is the orbit-average flux times the active phase (2 years from `subsystems/prop.yaml`, 6.31 × 10⁷ s). Table 10.3 lists the result for each surface. The constant-activity cases use the single August day of the TLE epoch, and that day sits low in the seasonal cycle: Chapter 14 (§14.3) finds the orbit-average density on the epoch day at 0.759 of the global mean, against 0.949 averaged over the two equinoxes and solstices. A year-round estimate of the constant-activity fluences in Table 10.3, and of the erosion depths derived from them in Section 10.5, is therefore about 1.25 times the tabulated values (0.949/0.759). The forecast run of Section 10.4.2 steps through the months and carries the seasonal change itself. The factor does not change any conclusion of this chapter: unprotected Kapton on the ram face is consumed at F10.7 = 140 either way, and the wing-back recession of finding D3-DR-08 rises from 7.8 to about 9.8 µm.

**Table 10.3** — Two-year atomic-oxygen fluence (atoms/cm²) on EOSAT-1 surfaces at constant activity, Ap = 15.

| Surface | F10.7 = 70 | F10.7 = 140 | F10.7 = 200 |
|---|---|---|---|
| +X (ram) | 1.2 × 10²⁰ | 7.7 × 10²⁰ | 1.8 × 10²¹ |
| +Y | 5.1 × 10¹⁸ | 3.7 × 10¹⁹ | 9.0 × 10¹⁹ |
| −Y (Sun side) | 3.7 × 10¹⁸ | 2.9 × 10¹⁹ | 7.3 × 10¹⁹ |
| ±Z | 3.9 × 10¹⁸ | 2.9 × 10¹⁹ | 7.4 × 10¹⁹ |
| Wing front | 3.0 × 10¹⁹ | 2.1 × 10²⁰ | 5.1 × 10²⁰ |
| Wing back | 4.5 × 10¹⁹ | 2.6 × 10²⁰ | 5.8 × 10²⁰ |

*[Source: `analysis/ch10_ao_fluence.py`, NUMBERS_ch10 §10c.]*

The ram values reproduce the baseline estimate of NUMBERS.md H4 (1.2 × 10²⁰, 7.8 × 10²⁰ and 1.8 × 10²¹ atoms/cm²), which used the cold beam on the same track; the face-resolved run gives 7.74 × 10²⁰ at F10.7 = 140 against the baseline 7.75 × 10²⁰.

### 10.4.2 Fluence along the solar-cycle forecast

EOSAT-1 flies from August 2026 to August 2028 on the declining side of Cycle 25. Running NRLMSIS month by month with the SWPC monthly F10.7 for that period gives the curves of Figure 10.3. Table 10.4 compares the forecast fluence with the fixed cases.

![Figure 10.3](figures/out/fig_d3_10_3_fluence.png)

**Figure 10.3** — Cumulative ram-face atomic-oxygen fluence over the active phase for constant F10.7 = 70, 140 and 200 sfu and along the SWPC Cycle 25 forecast (predicted value and the upper and lower bounds published with it), Ap = 15, against the fluence that erodes 25 µm of Kapton H.

*[Source: computed, `figures/scripts/fig_d3_10_3_fluence.py`; forecast data SWPC-CYCLE (file `analysis/data/swpc_predicted_solar_cycle.json`).]*

**Table 10.4** — Two-year ram-face fluence along the SWPC Cycle 25 forecast.

| Forecast series | Mean F10.7 over the 24 months (sfu) | Two-year ram fluence (atoms/cm²) | Kapton H erosion (µm) |
|---|---|---|---|
| Predicted | 109 | 5.4 × 10²⁰ | 16.3 |
| Upper bound | 124 | 7.6 × 10²⁰ | 22.9 |
| Lower bound | 93 | 3.6 × 10²⁰ | 10.8 |

*[Source: `analysis/ch10_ao_fluence.py` and `analysis/ch10_problems.py`, NUMBERS_ch10 §10c.]*

The forecast-based fluence is 70 % of the constant F10.7 = 140 case, and the upper bound comes close to that case. The constant F10.7 = 200 case is a bound the declining cycle will not approach on average; it matters for a launch slipped towards the maximum of Cycle 26, which SWPC expects to begin between 2029 and 2032 [SWPC-CYCLE], and for material choices that must survive a single active month. The volume keeps the three constant cases for design `[EXTENSION X-5]` and uses the forecast as the expected value.

A sense of scale comes from the Long Duration Exposure Facility (LDEF), whose ram fluence was 9.09 × 10²¹ atoms/cm² [BANKS2004]. EOSAT-1's two-year ram fluence at F10.7 = 140 is 8.5 % of that.

---

## 10.5 Erosion and protection

### 10.5.1 Erosion yield

Atomic oxygen oxidises hydrocarbon polymers to volatile products (CO, CO₂, H₂O) that leave the surface. The recession depth is proportional to the fluence,

$$\Delta x = E_y\,F$$

with the erosion yield $E_y$ in cm³ per incident atom. Banks, de Groh and Miller give measured LEO yields, in units of 10⁻²⁴ cm³/atom, of 3.0 for Kapton H polyimide (other measurements 2.89 ± 0.6 and a range of 1.5–3.1), 3.0 for Mylar D, 3.4–3.9 for other polyester measurements, 3.97 for polyethylene, and a few hundredths for FEP Teflon, with values of 0.03–0.05 and 0.037 in different sources [BANKS2004]. Kapton H is the reference material against which other yields are often expressed, and its initial reaction probability, about 14 % on first impact, is quoted in the same report. Metals and silicones have no meaningful erosion yield, because most of their oxidation products are non-volatile; they form an oxide layer instead of receding.

*[Source: BANKS2004 Table 1 and text.]*

### 10.5.2 Erosion of EOSAT-1 surfaces

Table 10.5 applies the erosion yields to the fluences of Table 10.3.

**Table 10.5** — Two-year erosion depth (µm) on the EOSAT-1 ram face and selected surfaces, by material, at constant activity.

| Material ($E_y$, 10⁻²⁴ cm³/atom) | Ram, F70 | Ram, F140 | Ram, F200 | ±Z, F140 | Wing back, F140 |
|---|---|---|---|---|---|
| Kapton H (3.0) | 3.5 | 23 | 54 | 0.89 | 7.8 |
| Polyethylene (3.97) | 4.6 | 31 | 72 | 1.2 | 10.3 |
| Mylar D (3.0) | 3.5 | 23 | 54 | 0.89 | 7.8 |
| FEP Teflon (0.037) | 0.04 | 0.29 | 0.67 | 0.011 | 0.096 |

*[Source: `analysis/ch10_ao_fluence.py`, NUMBERS_ch10 §10d.]*

A 25 µm (1 mil) Kapton H layer facing ram is consumed in 786 days at constant F10.7 = 140 and in 337 days at F10.7 = 200; at F10.7 = 70 it would last 5 200 days, about 14 years. Along the predicted forecast the two-year recession is 16.3 µm. On these numbers EOSAT-1's extension X-7 forbids unprotected Kapton or other atomic-oxygen-sensitive polymers on exposed surfaces `[EXTENSION X-7]`. Erosion also roughens the surface into a carpet-like texture, which raises solar absorptance and diffuse scattering before much thickness is lost; for an optical or thermal surface that change in properties arrives earlier than structural failure.

### 10.5.3 Protection

The protection strategies follow from the mechanism.

1. **Use materials that do not form volatile oxides.** Metals, glasses, ceramics, inorganic paints and silicones survive. Solar-cell cover glass is glass, and Z-93 is an inorganic silicate-bound zinc-oxide paint.
2. **Coat organic materials with a thin oxide.** The International Space Station's Kapton array blankets carry a sputter-deposited SiOₓ coating about 1 300 Å thick [BANKS2004]. Such coatings protect wherever they are intact; erosion proceeds through scratches, pinholes and defects, undercutting the coating into cavities. Banks and colleagues recommend coating only the exposed side of a hydrocarbon polymer so that oxygen entering through a defect is not trapped between two coatings.
3. **Choose low-yield polymers.** FEP Teflon erodes about a hundred times more slowly than Kapton under atomic oxygen alone, and silvered or aluminised FEP serves as a thermal-control outer layer partly on that account.
4. **Orient sensitive surfaces away from ram.** The wake receives essentially no flux, and side faces a few per cent of ram. On EOSAT-1 the −X face is a sheltered location for anything that must be organic.

Material selection and its evidence fall under ECSS-Q-ST-70-71, which governs materials data selection including atomic-oxygen and outgassing behaviour, and ECSS-Q-ST-70-06, which covers particle and ultraviolet radiation testing of materials [ECSS-Q-ST-70-71; ECSS-Q-ST-70-06].

---

## 10.6 Solar ultraviolet and coating degradation

### 10.6.1 The UV environment

A small fraction of the solar constant lies at wavelengths below 400 nm, and the far- and extreme-ultraviolet part below 200 nm, a smaller fraction still, carries enough photon energy to break the chemical bonds of polymers and binders and to create colour centres in pigments and glasses. The effects that matter for engineering are darkening of white paints and polymers (rising solar absorptance $\alpha_s$), embrittlement of films, and the photo-fixing of molecular contamination onto surfaces (Chapter 11). Ultraviolet exposure is expressed in equivalent sun hours (ESH): hours of normal-incidence illumination at one astronomical unit that deliver the same dose,

$$\mathrm{ESH} = \int \max(0,\hat{n}\cdot\hat{s})\,\left(1 - f_{sh}\right)\,\left(\frac{1\ \mathrm{AU}}{r_{\odot}}\right)^2\,dt$$

with $\hat{s}$ the Sun direction, $f_{sh}$ the fraction of the solar disc hidden by the Earth and $r_{\odot}$ the Sun distance. Earth-reflected ultraviolet is small in comparison and neglected here.

### 10.6.2 EOSAT-1 face exposures

The script `analysis/ch10_uv_esh.py` propagates one orbit every five days through a year from the TLE epoch at 30 s steps, computes the conical-shadow fraction and the Sun incidence on each face and on the Sun-tracking wings, and scales the result to a year. As a check on its geometry, the β angle it finds ranges from −31.2° to −20.8° over the year and the mean eclipse fraction is 0.362, inside the 0.351–0.372 range that `sim/tools/power_budget.py` reports (O1 NUMBER_LOG). Table 10.6 gives the exposure of each surface.

**Table 10.6** — Solar UV exposure of EOSAT-1 surfaces (equivalent sun hours), nominal nadir attitude, LTAN 10:00, compared with a dawn–dusk orbit (LTAN 06:00) of the same altitude and inclination.

| Surface | ESH per year, LTAN 10:00 | ESH over the 2-year phase | ESH per year, LTAN 06:00 |
|---|---|---|---|
| +X (ram) | 1 753 | 3 506 | 706 |
| −X (wake) | 1 742 | 3 485 | 706 |
| +Y | 0 | 0 | 0 |
| −Y (Sun side) | 2 554 | 5 108 | 7 852 |
| +Z (zenith) | 2 461 | 4 922 | 745 |
| −Z (nadir) | 228 | 456 | 525 |
| Wing front (cells) | 4 933 | 9 867 | 2 102 |
| Wing back | 0 | 0 | 0 |
| Reference: surface always normal to the Sun | 5 594 | 11 188 | — |

*[Source: `analysis/ch10_uv_esh.py`, NUMBERS_ch10 §10e.]*

The +Y face and the wing backs never see the Sun, because β stays negative all year; the battery is mounted on +Y for that reason (`subsystems/tcs.yaml`). The zenith face receives 2 461 ESH per year and the −Y face 2 554. The wing front receives 4 933 ESH per year, 88 % of the full-Sun value, because the single-axis drive cannot remove the β angle; the mean of cos β over the year's range is 0.895, consistent with that fraction. The nadir face receives a little ultraviolet near the terminator, when the Sun is below the local horizontal but not yet eclipsed.

A dawn–dusk orbit redistributes the exposure: its β lies between −59° and −89°, the Sun shines on the −Y side almost continuously (7 852 ESH per year) and the zenith and ram faces see much less. The same structure on the same altitude would need its white radiators and its sensitive surfaces on different faces.

### 10.6.3 What absorptance change does

A coating's change in solar absorptance under ultraviolet is a measured property of the specific material, obtained from flight data or from accelerated testing under ECSS-Q-ST-70-06 [ECSS-Q-ST-70-06], and S2, *Spacecraft Thermal Control*, carries beginning- and end-of-life values for EOSAT-1's coatings. Its thermal effect can be bounded here. Consider a Z-93 plate facing the Sun at normal incidence and radiating only from its front face, with $\varepsilon$ = 0.92 and $\alpha_s$ rising from 0.17 to an assumed 0.22 after exposure. Its equilibrium temperature $T = (\alpha_s S/\varepsilon\sigma)^{1/4}$ rises from −15.1 °C to +2.1 °C, a change of 17.2 K. A real radiator also sees Earth infrared and internal heat, which dilute the effect, but the sensitivity at low absorptance is steep because the absorbed solar power is proportional to $\alpha_s$ itself: a change of 0.05 is a 29 % increase in absorbed sunlight for a white surface and only 5 % for a black one ($\alpha_s$ = 0.97). Chapter 12 carries the thermal environment, and Problem 10.5 repeats this calculation.

---

## 10.7 Worked example: EOSAT-1 atomic-oxygen fluence and outer-surface materials

**Purpose.** Determine the atomic-oxygen fluence and ultraviolet exposure on every external surface of EOSAT-1 over the two-year active phase, assess each surface material against them, and write the environment and materials requirements.

**Inputs.** Table 10.7 lists them.

**Table 10.7** — Inputs to the EOSAT-1 atomic-oxygen and UV worked example.

| Input | Value | Source |
|---|---|---|
| Orbit | TLE, 24 h at 30 s, WGS-84 geodetic altitude 495.9–523.0 km | `orbit.yaml`; NUMBERS.md H1 |
| Ram speed relative to atmosphere | 7.685 km/s mean | NUMBERS.md H1 |
| Atmosphere | NRLMSIS 2.1 (pymsis), Ap = 15 | EMMERT2021, PYMSIS |
| Activity | F10.7 = 70/140/200 sfu; SWPC Cycle 25 monthly forecast | `[EXTENSION X-5]`; SWPC-CYCLE |
| Attitude | nominal nadir: +X near velocity, +Z zenith; wings track the Sun about +Y | `geometry.yaml`, `subsystems/eps.yaml` |
| Surface materials | TJ GaAs cells with ceria-doped cover glass; Z-93 white; black paint on the aperture baffle; wing back "bare PCB" | `subsystems/tcs.yaml` `network.surfaces` |
| Active phase | 2 years | `subsystems/prop.yaml` |
| Erosion yields | Kapton H 3.0, polyethylene 3.97, Mylar D 3.0, FEP 0.037 × 10⁻²⁴ cm³/atom | BANKS2004 |

**Method.** NRLMSIS on each track point; drifting-Maxwellian flux on each face (§10.3); fluence over two years at constant activity and along the forecast (§10.4); erosion by yield (§10.5); ultraviolet in ESH (§10.6).

**Result.** Table 10.8 sets out the external-surface inventory.

**Table 10.8** — EOSAT-1 external-surface inventory against atomic oxygen and ultraviolet (two-year phase; fluence at F10.7 = 140, upper case F10.7 = 200 in brackets).

| Surface and material | Faces | AO fluence (atoms/cm²) | ESH (h) | Assessment |
|---|---|---|---|---|
| Cell cover glass (ceria-doped) | ±X, ±Y, +Z, wing fronts | up to 7.7 × 10²⁰ on +X [1.8 × 10²¹] | up to 9 867 (wing) | Glass: no erosion. Ceria doping resists UV darkening. Accept. |
| Z-93 white paint | ±X, ±Y, +Z, −Z radiator | up to 7.7 × 10²⁰ on +X [1.8 × 10²¹] | up to 5 108 (−Y) | Inorganic: no erosion. UV absorptance change to be carried by S2. Accept for atomic oxygen; the outgassing record of the radiator white is failed in D4-DR-12. |
| Black paint, aperture baffle | −Z | 3.0 × 10¹⁹ [7.4 × 10¹⁹] | 456 | Organic binder (Chemglaze Z306 class per `tcs.yaml`). Kapton-yield proxy gives 0.89 µm [2.2 µm]. Accept for atomic oxygen with coupon data; the outgassing record of the baffle black is failed in D4-DR-12. |
| Wing back, "bare PCB" | wing backs | 2.6 × 10²⁰ [5.8 × 10²⁰] | 0 | Organic laminate and solder mask. Kapton-yield proxy gives 7.8 µm [17.3 µm]. Finding D3-DR-08. |
| Harness, tapes, MLI | none listed | — | — | X-7 forbids exposed sensitive polymers. Inspect at integration. |
| Metals (rails, fasteners, hinges) | all | up to 7.7 × 10²⁰ | — | Form oxide; silver would tarnish. Accept. |

*[Source: `analysis/ch10_ao_fluence.py`, `analysis/ch10_uv_esh.py`, `analysis/ch10_problems.py`; materials from `subsystems/tcs.yaml`.]*

**Sanity checks.**

1. Independent density route: the CIRA-72 mean density at 513 km (5.68 × 10⁻¹³ kg/m³, the table `subsystems/prop.yaml` uses) times an oxygen mass fraction of 0.9 gives a ram flux 1.21 times the NRLMSIS F10.7 = 140 value, agreement within 21 %. The CIRA table is a mean-activity climatology at a different altitude reference, so a gap of this size is expected.
2. Cold-beam limit: the ram flux with thermal spread is 0.11 % below the cold beam, as the formula predicts for $s$ = 7.46.
3. Baseline reproduction: the F10.7 = 140 ram fluence, 7.74 × 10²⁰, matches NUMBERS.md H4 (7.8 × 10²⁰).
4. Benchmark scale: 8.5 % of LDEF's ram fluence, the order expected for a two-year mission at a higher altitude than LDEF's.
5. Geometry: the ESH script's β range and eclipse fraction match the simulator's power-budget tool.

### 10.7.1 Design-review finding

**D3-DR-08: wing backs modelled as bare PCB, an exposed organic surface.** `subsystems/tcs.yaml` gives the back of each deployable wing $\alpha$ = 0.75, $\varepsilon$ = 0.85 and describes it as bare PCB. Printed-circuit laminates and solder masks are epoxy-based and erode under atomic oxygen. The Sun-tracking geometry turns each wing back into the ram for part of every orbit, giving it 34 % of the ram flux: 2.6 × 10²⁰ atoms/cm² over two years at F10.7 = 140 and 5.8 × 10²⁰ at F10.7 = 200. Using the Kapton H yield as a proxy for epoxy (an assumption pending coupon data), the recession is 7.8 µm at F10.7 = 140, 17.3 µm at 200 and 5.5 µm along the predicted forecast. Thin solder mask over copper traces could be removed in places over the mission, exposing copper to oxidation, changing the back-side emittance that S2 relies on, and releasing erosion products near the arrays. The configuration conflicts with `[EXTENSION X-7]`.

Options: (a) confirm from the array supplier's documentation what the back-side finish actually is (many commercial CubeSat arrays carry a coating or a metal back) and update `tcs.yaml`; (b) specify an atomic-oxygen-resistant back coating, such as an inorganic or silicone-based paint, and re-derive the back-side optical properties for S2; (c) accept the erosion on the evidence of a coupon exposure test of the actual laminate, with S2 confirming that the end-of-life emittance does not breach a thermal limit. Option (a) is the first step and costs nothing; the finding stays open until the back-side material is named.

### 10.7.2 Requirements written from the analysis

- ENV-AO-01: The atomic-oxygen environment shall be computed with NRLMSIS 2.x on the WGS-84 orbit for F10.7 = 70, 140 and 200 sfu and Ap = 15. The two-year ram-face fluence shall be taken as 7.7 × 10²⁰ atoms/cm² (design) and 1.8 × 10²¹ atoms/cm² (upper case); side faces as 4.8 % of ram, the wing back as 34 % of ram.
- ENV-UV-01: The ultraviolet exposure over the two-year phase shall be taken as 9 900 ESH for Sun-tracking surfaces, 5 200 ESH for the −Y face, 5 000 ESH for the zenith face and 3 600 ESH for ±X.
- MAT-AO-01: No external surface shall use a material with an atomic-oxygen erosion yield above 0.1 × 10⁻²⁴ cm³/atom unless it is protected by an inorganic coating or its two-year recession, computed from ENV-AO-01 at the upper case, is shown acceptable by analysis and coupon test.
- MAT-UV-01: Every external coating's end-of-life solar absorptance shall be established for the ESH of ENV-UV-01 from flight data or ECSS-Q-ST-70-06 testing and supplied to S2.

The rounded ESH values in ENV-UV-01 are the two-year values of Table 10.6 rounded up to the nearest 100 hours.

---

## 10.8 Summary

At EOSAT-1's altitude the thermosphere is mostly atomic oxygen by number at moderate and high activity, with helium a third of the atoms at solar minimum, and its density changes by a factor of 15 between F10.7 = 70 and 200. The atomic-oxygen flux onto a surface follows from a drifting Maxwellian: the ram face receives essentially the cold-beam flux $n_O V$, side faces 3.7–4.8 % of it from the thermal spread and the co-rotation crosswind, the wake almost nothing. Over two years the ram face collects 7.7 × 10²⁰ atoms/cm² at F10.7 = 140 and 5.4 × 10²⁰ along the declining Cycle 25 forecast, enough to erode 16–23 µm of Kapton. EOSAT-1's cover glass, Z-93 and metals are immune; the black baffle paint loses less than a micrometre; the wing backs, modelled as bare PCB and turned into the ram by the Sun-tracking drive, are the one exposed organic surface and are raised as a finding. Ultraviolet exposure ranges from zero on the anti-Sun +Y face to about 9 900 ESH over two years on the wings, and the coating absorptance changes it causes feed S2.

---

## Problems

**10.1** Using NRLMSIS 2.1 global means at F10.7 = 140 and Ap = 15 (Table 10.1 or `analysis/ch10_ao_fluence.py`), find the atomic-oxygen number fraction at 400, 513 and 700 km. Explain the trend.

**10.2** A flat plate on EOSAT-1 faces 60° from the ram direction. Using the cold-beam approximation and the F10.7 = 140 ram fluence of Table 10.3, compute its two-year fluence. Why is the thermal correction negligible here?

**10.3** A 25 µm Kapton H blanket is mounted on the EOSAT-1 ram face. Compute its two-year erosion at constant F10.7 = 200 and the number of days before it is consumed.

**10.4** From Table 10.6, how many equivalent sun hours does the zenith face receive per year? What fraction is that of a surface held normal to the Sun?

**10.5** A Z-93 plate ($\varepsilon$ = 0.92) faces the Sun at normal incidence (1 361 W/m²) and radiates only from its front face. Compute its equilibrium temperature for $\alpha_s$ = 0.17 and for $\alpha_s$ = 0.22, and the difference.

**10.6** Compare the −Y face ultraviolet exposure per year for EOSAT-1's LTAN 10:00 orbit and for a dawn–dusk orbit. Which face would you choose for a white radiator in each case?

**10.7** For the mean neutral temperature at F10.7 = 140 along the track (1 022 K) and $V$ = 7.685 km/s, compute the speed ratio $s$ and the ratio of the flux on a face parallel to the flow to the ram flux.

**10.8** Using the SWPC predicted forecast, what is the two-year ram fluence and the Kapton H erosion depth? How does it compare with the constant F10.7 = 140 case?

**Answers.** 10.1 0.882, 0.840, 0.484; helium's longer scale height takes over at higher altitude. 10.2 3.9 × 10²⁰ atoms/cm²; at $s\cos\theta$ = 3.7 the thermal term is below 10⁻⁵ of the beam term. 10.3 54 µm; 337 days. 10.4 2 461 ESH; 44 % of the 5 594 ESH of a Sun-normal surface. 10.5 −15.1 °C and +2.1 °C; 17.2 K. 10.6 2 554 and 7 852 ESH; the +Y face (no Sun) in both cases; the anti-Sun side suits radiators and batteries. 10.7 $s$ = 7.46; 0.0378. 10.8 5.4 × 10²⁰ atoms/cm², 16.3 µm; 70 % of the F10.7 = 140 case.

*[Source: `analysis/ch10_problems.py`, NUMBERS_ch10 rows P10.1–P10.8.]*

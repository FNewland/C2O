# Chapter 4 — Radiation and environmental degradation of solar arrays

> **Recommended background.** Chapter 3 of this book (cell physics and the single-diode model); D3, *Space Environment*, on the trapped radiation belts; the JPL *Solar Cell Radiation Handbook* [Tada1982] and *GaAs Solar Cell Radiation Handbook* [Anspaugh1996]; ECSS-E-ST-10-12C on radiation effects calculation [ECSS-E-ST-10-12]. Script: `analysis/ch04_array_fluence.py` produces every number in this chapter.

An array that delivers 49.8 W orbit average at launch is expected to deliver 45.7 W after three years. The 8 % between them is the age factor in EOSAT-1's configuration, 2.75 % per year applied linearly (`eps.yaml`, `array_losses.annual_degradation`). This chapter asks where such a number comes from and whether EOSAT-1's is right. It explains how energetic particles damage a cell, how the JPL equivalent-fluence method turns an orbit's radiation environment into a single damage-equivalent number, and how that number becomes a remaining factor on the cell's power, voltage and current. It then turns to the losses that are not radiation: ultraviolet darkening, contamination, thermal cycling and micrometeoroids, and finally to charging and arcing, the environmental hazard that can destroy an array outright. The worked examples compute EOSAT-1's three-year fluence from the open JPL tables and compare the result with the configuration's ageing law.

## Learning objectives

By the end of this chapter you will be able to:

1. Explain displacement damage in solar cells and why it lowers $I_{sc}$, $V_{oc}$ and $P_{mp}$ by different amounts.
2. Compute a 1 MeV electron-equivalent fluence behind a coverglass with the JPL method, and describe the NRL displacement-damage-dose method.
3. Combine radiation, ultraviolet darkening, contamination, thermal cycling and micrometeoroid losses into a BOL-to-EOL factor, and compare linear and compounded ageing laws.
4. Explain charging and secondary arcing on arrays and the design rules against them.

---

## 4.1 The radiation environment seen by an array

### 4.1.1 Trapped protons and electrons in LEO

The Earth's magnetic field traps charged particles in two belts. The inner belt holds energetic protons, from tens of keV to hundreds of MeV, with its densest region a few thousand kilometres above the equator. The outer belt holds mostly electrons, peaking around four to five Earth radii. Because the geomagnetic dipole is tilted and offset from the Earth's centre, the inner belt dips to low altitudes over the South Atlantic, where a LEO spacecraft passes through it on several orbits a day. A polar orbit also crosses the horns of the outer belt at high latitudes. D3, *Space Environment*, describes the belts; this chapter needs only their effect on a cell.

For an array at 500 km, what matters is that the proton and electron fluxes both rise steeply with altitude through low Earth orbit, and that the low-energy part of the proton spectrum is large. A proton of a few hundred keV stops within a few micrometres of the cell surface, exactly where the junctions of a GaAs cell lie, and does more damage there than a faster proton that passes through. The coverglass exists mainly to stop these protons.

### 4.1.2 Solar particle events

Coronal mass ejections and solar flares accelerate protons and heavier ions to energies of tens to hundreds of MeV. A large event can deliver, in a few days, a proton fluence comparable to years of trapped exposure in some orbits. The geomagnetic field shields low-inclination LEO orbits from most solar protons, but a polar orbit spends part of every revolution at high magnetic latitude, where the shielding is weak. EOSAT-1's 97.39° orbit is exposed. The JPL handbook tabulates the fluence-energy spectra of the major solar-proton events of cycle 22 in interplanetary space [Anspaugh1996]; converting them to a LEO orbit requires a geomagnetic cutoff model, which belongs to D3. This chapter computes the trapped contribution and treats the solar-proton contribution as an open input (§4.6).

### 4.1.3 Models

The JPL tables used in this chapter were computed with the NASA trapped-particle models AE8 (electrons, solar maximum and minimum versions) and AP8 (protons) [Anspaugh1996]. These models date from the 1970s and 1980s. Their successors, AE9/AP9/SPM, developed by the US Air Force Research Laboratory and freely downloadable, give mean and percentile environments with uncertainty estimates [AE9AP9]. ECSS-E-ST-10-04 specifies which models a European project must use [ECSS-E-ST-10-04]. ESA's SPENVIS system runs the trapped-particle models and the solar-cell degradation calculations (its EQFLUX and MC-SCREAM modules) through a web interface after free registration [SPENVIS].

For a design review, the environment should come from the current models run for the actual orbit. For teaching, the advantage of the 1996 JPL tables is that every step from environment to remaining factor is open and can be reproduced by hand. §4.3 uses them and states where a modern run would differ.

---

## 4.2 Damage mechanisms

### 4.2.1 Displacement damage and minority-carrier lifetime

An energetic proton or electron passing through a crystal loses most of its energy to ionisation, which in a solar cell does no lasting harm. A small fraction goes into elastic collisions with nuclei that knock atoms out of their lattice sites. The vacancies and interstitials left behind, and the complexes they form with impurities, introduce energy levels within the bandgap that act as recombination centres. Minority carriers recombine at them before reaching the junction, and the minority-carrier diffusion length falls.

For electrons in GaAs, Summers and co-workers write the change as

$$\frac{1}{L^2} - \frac{1}{L_0^2} = K(E)\,\Phi$$

where $L_0$ and $L$ are the diffusion lengths before and after a fluence Φ of particles of energy E, and $K(E)$ is the diffusion-length damage coefficient [Summers1994]. The non-ionising energy loss (NIEL) is the part of the stopping power that goes into displacements. It plays the role for displacement damage that linear energy transfer plays for ionisation.

*[Source: Summers et al. (1994), NASA conference paper, NTRS 19950014107.]*

### 4.2.2 Effect on each parameter and each junction

A shorter diffusion length means fewer photogenerated carriers are collected, so $I_{sc}$ falls. More recombination raises the saturation current $I_0$, so $V_{oc}$ falls too, logarithmically (Chapter 3, §3.1.2). The maximum power falls by roughly the product of the two plus a small fill-factor term. The three parameters degrade at different rates, and the order varies with cell type and fluence. Anspaugh's fits for GaAs/Ge cells irradiated with 1 MeV electrons show, at 10¹⁵ e/cm², remaining factors of 0.831 for $I_{sc}$, 0.916 for $V_{oc}$ and 0.783 for $P_{mp}$; the product of the $I_{mp}$ and $V_{mp}$ factors at the same fluence is 0.777, within 1 % of the direct $P_{mp}$ fit [Anspaugh1996].

*[Source: Anspaugh (1996), Table 6-1, evaluated in `analysis/ch04_array_fluence.py`.]*

In a triple-junction cell the junctions do not degrade equally. The GaAs middle cell, with its long diffusion length and thick base, is the most sensitive; the InGaP top cell is more tolerant. Because the stack follows its weakest junction (Chapter 3, §3.3.1), a cell current-matched at BOL can become middle-cell limited as it ages. A datasheet's remaining factors capture the net effect for the stated spectrum, and the manufacturer's sub-cell data show which junction limits at each fluence.

### 4.2.3 Annealing

Some radiation defects in GaAs are mobile at moderate temperatures and anneal: part of the damage recovers. The JPL handbook reports its measurements after a 20-hour anneal at 60 °C, because the cells changed during storage after irradiation [Anspaugh1996]. For a LEO array cycling between about −60 °C and +65 °C (Chapter 3), some annealing happens in orbit. Remaining-factor data should state the annealing protocol, and predictions should use data measured after an anneal representative of the mission, which ECSS-E-ST-20-08's irradiation tests address [ECSS-E-ST-20-08].

---

## 4.3 Predicting degradation

### 4.3.1 Equivalent 1 MeV fluence: the JPL method

The environment is a spectrum of protons and electrons over many energies and arrival directions, filtered by the coverglass in front and the substrate behind. The JPL method reduces it to a single number: the fluence of normally incident 1 MeV electrons that would cause the same degradation of a given cell parameter. The steps are [Tada1982, Anspaugh1996]:

1. Obtain the omnidirectional differential spectra of trapped electrons and protons for the orbit (and of solar protons, if needed).
2. Measure the cell's degradation under monoenergetic electrons and protons at several energies, and express it as relative damage coefficients: the fluence of 1 MeV electrons that equals one particle of energy E, for each parameter ($I_{sc}$, $V_{oc}$, $P_{mp}$).
3. Transport the spectra through the shield (coverglass in front, substrate behind), integrating over arrival angle; this gives the damage coefficient for each shield thickness as a function of the incident energy.
4. Integrate the shielded spectra against the damage coefficients to obtain the equivalent 1 MeV electron fluence per year, separately for electrons and protons, and separately for each parameter.
5. Add electrons and protons, front and back, multiply by mission duration, and read the remaining factor from the cell's 1 MeV electron degradation curve.

Proton damage is converted to electron-equivalent damage with a conversion factor; the JPL handbook tabulates it for GaAs as the ratio between 10 MeV proton and 1 MeV electron damage [Anspaugh1996]. The results of steps 1 to 4 for circular orbits are tabulated in the GaAs handbook as annual equivalent fluences by altitude, inclination and shield thickness, for infinite backshielding. Step 5 then needs only arithmetic.

Shield thickness in the tables is expressed as fused silica at 2.2 g/cm³. A coverglass of another material is converted to the equivalent fused-silica thickness by the ratio of densities. Ceria-doped microsheet, the usual space coverglass, has a density of 2.554 g/cm³, so a 100 µm cover is equivalent to 116.1 µm of fused silica [Anspaugh1996].

### 4.3.2 Displacement damage dose: the NRL method

The NRL method, developed by Summers, Messenger, Walters and co-workers at the US Naval Research Laboratory, replaces the many measured damage coefficients by a physical scaling [Summers1994]. The displacement damage dose of a particle fluence is

$$D_d = \Phi(E)\, S(E)$$

where $S(E)$ is the NIEL. For protons, degradation plotted against displacement damage dose falls on a single curve for all energies above threshold, so a single measured curve (for example at 10 MeV) predicts the response to any proton spectrum. Integrating the NIEL over the shielded spectrum gives the 10 MeV proton equivalent fluence:

$$\Phi_p(10) = \frac{1}{S_p(10)}\int S_p(E)\,\frac{d\Phi_p}{dE}\,dE$$

For electrons on p-type GaAs, Summers found that damage scales with the square of the NIEL rather than linearly, and defined an effective 1 MeV electron equivalent dose by weighting each energy's dose by $S(E)/S(1\ \mathrm{MeV})$ [Summers1994]. With the NIEL values Summers quotes for GaAs (26.5 eV cm²/g at 1 MeV and 44.2 eV cm²/g at 2 MeV), one 2 MeV electron is worth 2.78 electrons at 1 MeV under the quadratic law, against 1.67 under a linear law. ECSS-E-ST-10-12 describes the NIEL-based calculation for solar cells [ECSS-E-ST-10-12].

The two methods give comparable results when both are calibrated on the same cell. The NRL method needs fewer ground measurements, an advantage when a new cell technology must be characterised quickly; the JPL method's tables remain the most transparent route for a textbook calculation.

### 4.3.3 Worked example 4.1: EOSAT-1's three-year equivalent fluence

**Inputs.**

- Orbit: circular, 513 km mean geodetic altitude, 97.39° inclination (`orbit.yaml`). For the trapped belts a retrograde orbit of inclination i sees the same geometry as a prograde orbit of 180° − i, so the tables are entered at 82.61°.
- Duration: 3 years (`eps.yaml`, `array_losses.design_life_years`).
- Front shield: 100 µm ceria-doped coverglass [EXTENSION EXT-S3-06], equivalent to 116.1 µm of fused silica.
- Rear shield: body panels have the spacecraft behind them (infinite backshielding); the wing panels are assumed to be 1.6 mm FR-4 laminate of density 1.85 g/cm³, equivalent to 1.35 mm of fused silica [assumption, recorded in `analysis/EXTENSIONS_ch04.md`].
- Annual equivalent 1 MeV fluences for GaAs cells, circular orbits at 80° and 90° inclination, 463 and 555 km altitude, eight shield thicknesses: trapped electrons at solar maximum and minimum (AE8 MAX/MIN) and trapped protons for $I_{sc}$, $V_{oc}$ and $P_{mp}$ (AP8 MAX): Anspaugh (1996), Tables 9-44 to 9-53, transcribed from the NTRS scan [Anspaugh1996].
- Remaining-factor fits $Y = \sum a_i (\ln\Phi)^i$ for ASEC and Spectrolab GaAs/Ge cells: Anspaugh (1996), Tables 6-1 and 6-2 [Anspaugh1996].

**Method.** Interpolate each table in shield thickness (logarithm of fluence against logarithm of thickness), in altitude (logarithm of fluence, linear in altitude) and in inclination (linear between 80° and 90°). Add electrons and protons, front and rear, for each parameter. Multiply by three years. Evaluate the remaining factors.

**Benchmark of the interpolation.** The handbook works one example on page 9-8: a 12-mil coverglass gives 1.56 × 10¹⁶ e/cm² and a 20-mil coverglass 6.26 × 10¹⁵ e/cm², and linear interpolation to 13.9 mils gives 1.34 × 10¹⁶ e/cm² [Anspaugh1996]. The script's interpolation reproduces 1.338 × 10¹⁶ e/cm².

**Result.** Table 4.1 gives the annual components and Table 4.2 the three-year totals.

**Table 4.1** — Annual 1 MeV electron-equivalent fluence (e/cm² per year) for GaAs cells at 513 km, 82.6° equivalent inclination, from the Anspaugh (1996) tables.

| Component | Front, behind 100 µm CMG | Rear, behind 1.6 mm FR-4 (wings) | Bare cell, front |
|---|---|---|---|
| Trapped electrons, solar max | 1.13 × 10¹¹ | 2.36 × 10¹⁰ | 1.72 × 10¹¹ |
| Trapped electrons, solar min | 5.59 × 10¹⁰ | 1.21 × 10¹⁰ | — |
| Trapped protons, $P_{mp}$ | 2.88 × 10¹¹ | 1.13 × 10¹¹ | 4.61 × 10¹⁴ |
| Trapped protons, $V_{oc}$ | 4.02 × 10¹¹ | 1.58 × 10¹¹ | — |
| Trapped protons, $I_{sc}$ | 1.02 × 10¹¹ | 2.38 × 10¹⁰ | — |

**Table 4.2** — Three-year equivalent fluence (e/cm²) by parameter, solar-maximum electrons.

| Panel | $P_{mp}$ | $V_{oc}$ | $I_{sc}$ |
|---|---|---|---|
| Body panel (infinite backshielding) | 1.20 × 10¹² | 1.55 × 10¹² | 6.46 × 10¹¹ |
| Wing (front + rear) | 1.61 × 10¹² | 2.09 × 10¹² | 7.89 × 10¹¹ |

With solar-minimum electrons the wing's $P_{mp}$ fluence is 1.40 × 10¹² e/cm². Protons dominate the $P_{mp}$ and $V_{oc}$ fluence even behind the coverglass, by a factor of about 2.5. The coverglass is doing almost all the work: without it the proton $P_{mp}$ fluence would be 4.61 × 10¹⁴ per year, 1600 times the shielded value, because the low-energy protons that stop near the junctions are exactly those the glass removes. And the rear of a deployable wing adds about a third to the fluence of a body panel, because 1.6 mm of laminate shields less than a spacecraft does.

At 1.61 × 10¹² e/cm², the wing fluence is below the lowest fluence at which the handbook's fits are usable. The ASEC fit is non-monotonic below about 10¹³ e/cm², returning factors above 1, so the script floors the fluence at 10¹³ e/cm² and reports the factor there; this overstates the damage. Table 4.3 gives the results.

**Table 4.3** — Radiation-only remaining factors for the EOSAT-1 wing after three years of trapped radiation. "Floored" uses the fit at 10¹³ e/cm²; the Spectrolab $P_{mp}$ fit is monotonic and can be evaluated at the actual fluence.

| Fit | $P_{mp}$ | $V_{oc}$ | $I_{sc}$ |
|---|---|---|---|
| ASEC GaAs/Ge (Table 6-1), floored | 0.987 | 0.990 | 0.985 |
| Spectrolab GaAs/Ge (Table 6-2), floored | 0.983 | 0.988 | 0.994 |
| Spectrolab $P_{mp}$ at 1.61 × 10¹² e/cm² | 0.996 | — | — |

**Sanity checks.** The fluence rises with altitude and falls with shield thickness, as Figures 4.1 and 4.2 show. Using linear rather than logarithmic interpolation in thickness, as the handbook does, raises the wing fluence by 4 % to 1.68 × 10¹²; using the TLE-implied altitude of 494 km (NUMBERS note N1) lowers it to 1.37 × 10¹². Neither changes a remaining factor by more than 0.1 %. Dimensionally, each table entry is a fluence per year and the sum is multiplied by years. As a check on the remaining-factor fits, the product of the $I_{mp}$ and $V_{mp}$ factors agrees with the direct $P_{mp}$ fit to within 1 % at 10¹⁵ e/cm² (§4.2.2).

Trapped radiation alone, then, would cost EOSAT-1's wings between 0.4 % and 1.3 % of their power over three years.

![Figure 4.1](figures/out/fig_s3_04_1_altitude.png)

**Figure 4.1** — Three-year 1 MeV electron-equivalent fluence for $P_{mp}$ behind 100 µm of ceria-doped coverglass with infinite backshielding, at EOSAT-1's equivalent inclination, against circular-orbit altitude. Trapped electrons (solar maximum) and protons from Anspaugh (1996) Tables 9-44 to 9-52, interpolated by `analysis/ch04_array_fluence.py`. Points at 400 and 700–800 km are interpolated between the tabulated 277, 463, 555 and 833 km.

*[Source: Anspaugh (1996), JPL Publication 96-9, Tables 9-44 to 9-53.]*

Figure 4.1 shows how strongly this result depends on altitude. Between 400 and 800 km the three-year fluence rises from 4.0 × 10¹¹ to 9.1 × 10¹² e/cm², a factor of 23, almost all of it from protons as the orbit climbs towards the inner belt. EOSAT-1 at 513 km sits low enough that trapped radiation is a minor term; a spacecraft at 800 km would see a fluence approaching the range where the fits give measurable losses.

### 4.3.4 Coverglass shielding

Figure 4.2 shows the front-surface fluence as a function of coverglass thickness. Below about 50 µm the proton term rises steeply; above about 150 µm it flattens, because the remaining protons are energetic enough to pass through any practical glass. Coverglass mass rises linearly with thickness.

![Figure 4.2](figures/out/fig_s3_04_2_coverglass.png)

**Figure 4.2** — Three-year front-surface fluence ($P_{mp}$) for EOSAT-1 against ceria-doped coverglass thickness, with infinite backshielding, and the coverglass mass on the 0.438 m² of cells (upper axis). Data: `analysis/ch04_array_fluence.py`.

**Table 4.4** — Coverglass trade for EOSAT-1 (wing, front + rear, three years, solar-maximum electrons). Mass is for coverglass on all 0.438 m² of cells at 2.554 g/cm³.

| Coverglass | Fluence $P_{mp}$ (e/cm²) | $P_{mp}$ remaining factor (Spectrolab fit) | Coverglass mass (g) |
|---|---|---|---|
| 50 µm | 2.30 × 10¹² | 0.9942 | 55.9 |
| 75 µm | 1.80 × 10¹² | 0.9956 | 83.9 |
| 100 µm | 1.61 × 10¹² | 0.9961 | 111.9 |
| 150 µm | 1.40 × 10¹² | 0.9969 | 167.8 |
| 300 µm | 1.14 × 10¹² | 0.9979 | 335.6 |

For trapped radiation at 513 km, going from 100 to 50 µm saves 56 g and costs 0.2 % of EOL power. The coverglass has other jobs, however: it protects the cell from ultraviolet light, micrometeoroids and handling, controls the cell's thermal emissivity, and provides the shield against solar protons, which are not in this table. A design review would look at the solar-proton fluence before thinning the glass.

### 4.3.5 Remaining factors and the EOL I–V curve

A remaining factor for each of $I_{sc}$, $V_{oc}$, $I_{mp}$ and $V_{mp}$ translates the BOL I–V curve to EOL: scale the four datasheet points, refit the single-diode model of Chapter 3 to the translated points, and evaluate. Because the parameters degrade differently, the EOL curve is not the BOL curve scaled in power. At 10¹⁵ e/cm² the ASEC fits give $I_{mp}$ × 0.827 and $V_{mp}$ × 0.940: a string designed to deliver a given voltage at its MPP at BOL delivers 6 % less voltage at EOL, at the same temperature. That voltage loss matters for a series-regulated architecture that needs the string MPP voltage to stay above the battery voltage (Chapter 8). EOSAT-1's proposed string design allows a 5 % EOL voltage loss [EXTENSION EXT-S3-03]; the trapped-radiation result of this chapter suggests that is conservative for the orbit, while the solar-proton term (§4.6) remains open.

---

## 4.4 Other losses

The NASA SoA report lists the common causes of array degradation as radiation exposure, coverglass or adhesive darkening, surface contamination, and mechanical or electrical failures [SoA2026]. Radiation was treated above. The others are harder to compute from first principles and are usually carried as allowances from heritage and qualification data.

### 4.4.1 UV and coverglass and adhesive darkening

Ultraviolet light darkens some glasses and the silicone adhesive that bonds the coverglass to the cell, by creating colour centres that absorb in the blue. Ceria doping of the coverglass suppresses darkening in the glass and absorbs the UV before it reaches the adhesive. A small loss of blue transmission costs a current-matched triple-junction cell more than its effect on total transmitted power, because the top junction limits (Chapter 3, §3.3.2). The size of the effect depends on the specific glass and adhesive, and is established by test on that pair when the solar cell assembly is qualified [ECSS-E-ST-20-08].

### 4.4.2 Contamination and atomic oxygen

Outgassing products from the spacecraft (silicones, plasticisers, lubricants) can condense on the cold coverglass and then darken under UV, a combination more damaging than either alone. Contamination control in materials selection and in the location of vents relative to the array is the remedy. In LEO, atomic oxygen erodes organic materials and oxidises some metals exposed on the array surface; the flux depends strongly on altitude and solar activity (ECSS-E-ST-10-04 gives the models [ECSS-E-ST-10-04]). At 513 km EOSAT-1 sees a lower atomic oxygen flux than a station-altitude CubeSat. Interconnects and any exposed polymer on the array face are where atomic oxygen matters, and their materials are reviewed during qualification.

### 4.4.3 Thermal cycling and interconnect fatigue

Every orbit takes the array from its eclipse minimum to its sunlit maximum and back: for EOSAT-1 about 16 700 cycles over three years (Chapter 1), between roughly −60 °C and +65 °C (Chapter 3). The coefficients of thermal expansion of cells, interconnects, adhesives and substrate differ, and the cyclic strain fatigues the interconnect welds. An interconnect that opens takes out its cell's string unless a bypass path exists. The resulting loss is a step: a string lost on a wing removes 8.0 W at EOL on EOSAT-1 (Chapter 1, WE1.1). Thermal-cycling tests on representative coupons during qualification are the means of verification [ECSS-E-ST-20-08]. The ECSS one-string-failed budget rule (Chapter 1) covers the residual risk.

### 4.4.4 Micrometeoroids and debris

Small particles crater the coverglass and occasionally reach the cell, short a cell or cut an interconnect. The coverglass protects against the most numerous small particles. The power loss from cratering is usually small; the risk that matters is the rare impact that opens a string, which the one-string rule again covers.

### 4.4.5 Inherent losses at BOL

EOSAT-1's configuration groups the losses present at launch into a single inherent degradation factor of 0.85, described as cell mismatch, coverglass, packing and assembly (`eps.yaml`). This factor multiplies the bare-cell efficiency to give the array's BOL output before temperature, MPPT and harness losses. Cell area packing is accounted for separately in the configuration's cell areas (73–84 % packing on each face), so the 0.85 represents losses within the populated area: coverglass transmission and reflection, mismatch between cells in a string, interconnect and wiring resistance on the panel, and assembly losses. Chapter 5 checks this factor against the EnduroSat wing's published rating.

---

## 4.5 Charging and arcing

### 4.5.1 Surface charging in LEO and polar orbits

A spacecraft immersed in plasma charges until the currents of electrons and ions collected from the plasma, plus photoemission and secondary emission, balance. In the dense, cold plasma of low equatorial LEO the resulting potentials are small. Polar orbits and high-voltage arrays change this. In polar orbits, the spacecraft crosses the auroral zones, where precipitating electrons of keV energies can charge surfaces to large negative potentials, especially in eclipse when there is no photoemission. And any spacecraft with exposed conductors at high positive voltage relative to the structure, such as the positive end of a solar array string, collects electrons from the plasma, which drives the structure negative. Garrett and Whittlesey review the mechanisms and the engineering issues [Garrett2006]; NASA-HDBK-4002B gives the design guidelines [NASA-HDBK-4002B]; ECSS-E-ST-20-06 gives the European requirements [ECSS-E-ST-20-06].

### 4.5.2 Secondary arcs between strings

The arc that destroys arrays happens in two steps (Figure 4.3). First, a differential charge builds between the coverglass, which is an insulator and charges with the plasma, and the cell edge or interconnect beside it. Where the conductor, the insulator and the plasma meet (a "triple junction"), the field can trigger a small electrostatic discharge. This primary arc is brief and on its own does little damage. Second, if the discharge forms a conducting plasma bridge between two cells at different voltages, typically the end of one string and the start of the next, the array itself can drive current through the bridge. If the voltage difference and the available current are large enough, the arc sustains itself, carbonises the substrate beneath, and can create a permanent short between strings.

![Figure 4.3](figures/out/fig_s3_04_3_arc.png)

**Figure 4.3** — Geometry of a secondary arc between adjacent strings (schematic). The coverglass charges with the plasma; a primary discharge at the triple junction in the gap can bridge two cells at different potentials, and the array then drives a sustained arc if the voltage difference and current are large enough.

Spacecraft with high-voltage arrays have lost array capacity to sustained arcs, and the handbooks treat arcing as a driver of array layout [Garrett2006, NASA-HDBK-4002B]. The thresholds of voltage and current at which a sustained arc forms depend on the cell technology, gap geometry and environment, and are established by test; the handbooks give the guidance.

### 4.5.3 Design rules

The design rules follow from the mechanism.

- **Layout.** Arrange strings so that cells adjacent across a gap are at nearly the same potential. A string that snakes back on itself places its high and low ends next to each other; a layout that places the ends of adjacent strings at the same potential avoids the large voltage difference.
- **Gap treatment.** Grout or insulate the gaps between strings at high voltage difference, so that no plasma bridge can form.
- **Current limitation.** Blocking diodes at each string and current-limited string outputs reduce the current available to sustain an arc.
- **Charge control.** Conductive coatings on coverglass (for example indium tin oxide) and grounding reduce differential charging.
- **Test.** Arc tests on representative coupons in a plasma chamber are the means of verification.

For EOSAT-1, the relevant numbers are the voltages within a string. With 18 cells in series [EXTENSION EXT-S3-03], the string's open-circuit voltage at eclipse exit (−60 °C) is 18 × 3.228 V = 58.1 V, and its MPP voltage in the 65 °C steady state is 39.3 V (Chapter 3, WE3.2). The worst adjacent-cell voltage difference is set by the layout: up to the full string voltage if the end of one string lies beside the start of another, and one cell's voltage, about 3.2 V, if adjacent strings are laid out in the same direction. The cold eclipse exit is also when the array emerges from the shadow, where auroral charging in a polar orbit is likeliest. Chapter 5 lays the strings out with this in mind; ECSS-E-ST-20-06 and NASA-HDBK-4002B set the margin [ECSS-E-ST-20-06, NASA-HDBK-4002B].

---

## 4.6 The EOL factor for EOSAT-1

### 4.6.1 Worked example 4.2: linear and compounded ageing

**Inputs.** Annual degradation 2.75 %, design life 3 years (`eps.yaml`); $K_{BOL}$ = 291.2 W/m² and the worst-β geometry of Chapter 2.

**Method.** Two ageing laws: linear, $F = 1 - a\,t$, as the simulator implements it; and compounded, $F = (1 - a)^t$, which treats each year's loss as a fraction of the remaining output.

**Result.** At three years the linear law gives 0.9175 and the compounded law 0.9198, a difference of 0.22 percentage points. Applied to EOSAT-1's worst-β orbit-average generation, the linear law gives 45.67 W and the compounded law 45.78 W, a difference of 0.11 W. At five years the two laws give 0.8625 and 0.8699.

The simulator applies the linear law per sunlit hour: 0.0275 per year divided by 8760 hours times a sunlit fraction of 0.65 gives 4.83 × 10⁻⁶ per sunlit hour, as the configuration comment states (`eps.yaml`).

**Sanity check.** For small $a\,t$ the two laws agree to second order, $(1-a)^t \approx 1 - at + t(t-1)a^2/2$, and the second-order term at three years is 3 × 0.0275² = 0.0023, matching the computed difference. The choice of law is immaterial for EOSAT-1; the choice of the annual rate is not.

### 4.6.2 Where does 2.75 % per year come from?

The configuration describes the rate as typical of triple-junction GaAs in LEO and uses it for every cell. Worked example 4.1 lets us test it. To produce the configuration's three-year factor of 0.9175 by radiation alone, the ASEC $P_{mp}$ fit would need an equivalent fluence of 1.50 × 10¹⁴ e/cm² (Figure 4.4), 93 times the trapped fluence computed for EOSAT-1's wings. Read the other way, the trapped radiation leaves at least 0.987 of the power, so the configuration's factor contains a non-radiation allowance of 0.9175/0.987 = 0.929 over three years, about 2.4 % per year.

![Figure 4.4](figures/out/fig_s3_04_4_remaining.png)

**Figure 4.4** — Remaining factors of $P_{mp}$, $V_{oc}$ and $I_{sc}$ of GaAs/Ge cells against 1 MeV electron fluence, redrawn from the least-square fits of Anspaugh (1996) Tables 6-1 (ASEC, solid) and 6-2 (Spectrolab, dashed). EOSAT-1's three-year trapped fluence lies below the fits' range; the configuration's three-year factor, 0.9175, would correspond to 1.5 × 10¹⁴ e/cm² on the ASEC $P_{mp}$ curve.

*[Source: redrawn from the fits in Anspaugh (1996), JPL Publication 96-9, Tables 6-1 and 6-2.]*

Three things could account for the difference, and an engineer should keep them apart.

1. **Solar protons.** The trapped calculation omits them, and a polar orbit over a solar cycle receives some. To bring the $P_{mp}$ factor down to 0.95 by radiation would take an additional 5.9 × 10¹³ e/cm² equivalent; to reach 0.9175, about 1.5 × 10¹⁴. Whether EOSAT-1's solar-proton exposure is of that order depends on the solar cycle phase during the mission and on the geomagnetic cutoff along the orbit, which D3 owns.
2. **Non-radiation losses.** UV darkening, contamination, thermal-cycling damage and micrometeoroids (§4.4). These have no closed-form model in this chapter and are carried in practice as allowances from flight data of similar arrays.
3. **Cell difference.** The JPL fits are for single-junction GaAs/Ge cells of the early 1990s. Modern triple-junction cells have their own degradation curves, published by the manufacturer for its cell. The middle junction of a triple-junction cell is GaAs-based, and its sensitivity is of the same nature, but the numbers differ.

**Design-review finding S3-DR-10.** EOSAT-1's annual array degradation of 2.75 % per year is not supported by the trapped-radiation environment of its orbit, which accounts for at most 1.3 % over the whole mission. The rate is therefore either a conservative allowance dominated by non-radiation effects and solar protons, or an overestimate. The options are: (a) keep 2.75 % per year as a conservative allowance and document its basis as such, noting that the trapped-radiation part is small; (b) replace it with a built-up factor, radiation from a current AE9/AP9 and solar-proton run (D3) with the manufacturer's remaining-factor data, times explicit allowances for UV, contamination and cycling; or (c) adopt a lower rate for the generation budget while keeping the one-string-lost requirement as the hedge against step losses. This book recommends (a) for the present baseline, because the margins of Chapter 1 do not depend on it and the generation budget is already shown to close with large margin, and (b) for Phase C, when the cell datasheet and the D3 environment are available. The finding is logged in `analysis/CHANGES_ch04.md`. Until the author rules, the book uses the configuration's 2.75 % per year.

### 4.6.3 Building an EOL factor

For completeness, Table 4.5 sets out how an EOL factor should be built for a design review, with EOSAT-1's present values and their status.

**Table 4.5** — Building EOSAT-1's array EOL factor (power, 3 years).

| Contributor | Value | Basis | Status |
|---|---|---|---|
| Trapped radiation | 0.987 (floored ASEC fit) to 0.996 (Spectrolab, unfloored) | JPL tables, WE4.1 | Computed with 1990s GaAs data |
| Solar protons | to be computed | D3 environment, cutoff model | Open |
| UV, contamination | allowance | heritage data, ECSS-E-ST-20-08 qualification | Open |
| Thermal cycling, micrometeoroids | step losses | covered by one-string-lost rule (EPS-R1) | By requirement |
| Configuration factor | 0.9175 | 2.75 %/yr linear (`eps.yaml`) | In use |

Set side by side, the first and last rows show the state of EOSAT-1's ageing factor. The configuration carries a rate without a derivation; the part that open data allow us to compute is small; and the remainder rests on contributors for which a Phase C review should ask to see evidence.

---

## Summary

**Table 4.6** — Chapter 4 in brief.

| Topic | Key points |
|---|---|
| Environment | Trapped protons (inner belt, South Atlantic) and electrons; solar protons reach polar orbits; AE8/AP8 in the JPL tables, AE9/AP9 and SPENVIS for current work |
| Mechanism | Displacement damage shortens the diffusion length: $1/L^2 - 1/L_0^2 = K\Phi$; $I_{sc}$, $V_{oc}$, $P_{mp}$ fall at different rates (0.831, 0.916, 0.783 at 10¹⁵ e/cm², ASEC GaAs/Ge) |
| JPL method | Shielded spectra × relative damage coefficients → equivalent 1 MeV electron fluence per parameter; density-scaled coverglass (100 µm CMG = 116.1 µm fused silica) |
| NRL method | Displacement damage dose $D_d = \Phi S(E)$; proton damage linear in NIEL, electron damage on p-type GaAs quadratic (2 MeV = 2.78 × 1 MeV) |
| WE4.1 | EOSAT-1 wing, 3 years trapped: 1.61 × 10¹² e/cm² ($P_{mp}$); radiation-only remaining factor 0.987–0.996; protons dominate; coverglass reduces proton fluence 1600-fold |
| Coverglass | 50 → 100 µm costs 56 g and gains 0.2 % EOL power at 513 km (trapped only) |
| Other losses | UV/adhesive darkening, contamination, atomic oxygen, thermal-cycling fatigue, micrometeoroids; step losses covered by the one-string rule |
| Charging | Auroral charging in polar orbit; secondary arcs between strings at different voltages; layout, grouting, blocking diodes, coatings, plasma tests; EOSAT-1 string 58.1 V cold open-circuit |
| WE4.2 and finding | Linear 0.9175 vs compounded 0.9198 at 3 years (0.11 W); config's 2.75 %/yr implies 93 × the trapped fluence: keep as documented allowance now, build up from D3 and datasheet data at Phase C |

---

## Problems

1. **Altitude.** Using the tables of this chapter (via `analysis/ch04_array_fluence.py`), compute the three-year $P_{mp}$ fluence behind 100 µm of ceria-doped coverglass with infinite backshielding at 400, 513 and 800 km for EOSAT-1's inclination. By what factor does the fluence rise between 400 and 800 km, and which particle population dominates the rise?

2. **Coverglass trade.** For coverglasses of 50, 100 and 150 µm, give the wing's three-year $P_{mp}$ fluence, the remaining factor from the Spectrolab fit, and the coverglass mass on all 0.438 m² of cells. Which thickness would you choose, and what further information would you need before deciding?

3. **EOL I–V from remaining factors.** At a fluence of 10¹⁵ e/cm², the ASEC fits give remaining factors of 0.831 ($I_{sc}$), 0.916 ($V_{oc}$), 0.827 ($I_{mp}$) and 0.940 ($V_{mp}$). Compute the EOL datasheet point of the EOSAT-1 cell (Chapter 3), its EOL fill factor, and compare the product $I_{mp}V_{mp}$ with the direct $P_{mp}$ fit (0.783).

4. **Displacement damage dose.** Convert the EOSAT-1 wing's three-year $P_{mp}$ fluence to a displacement damage dose using the 1 MeV electron NIEL in GaAs of 26.5 eV cm²/g. Then compute how many 1 MeV electrons one 2 MeV electron is worth in p-type GaAs under the quadratic NIEL scaling, and under a linear scaling.

5. **String-to-string voltage.** An EOSAT-1 wing carries two strings of 18 cells. Give the largest voltage difference between adjacent cells for (a) a layout in which the strings run in opposite directions, so that the positive end of one is beside the negative end of the other, and (b) a layout in which they run in the same direction. Use the cold open-circuit condition. Which condition and which layout would you test in a plasma chamber?

6. **A solar-proton event.** What additional 1 MeV equivalent fluence would bring the ASEC $P_{mp}$ remaining factor of the EOSAT-1 wing to 0.95? Compare it with the three-year trapped fluence. What information would you need from D3 to say whether EOSAT-1's mission is likely to see it?

7. **Three or five years.** With the configuration's linear law, compare the EOL age factors for three and five years. By what factor would the array area have to grow to deliver the same EOL generation after five years as after three? Repeat with the compounded law.

### Answers

1. 4.0 × 10¹¹ (400 km), 1.20 × 10¹² (513 km), 9.1 × 10¹² e/cm² (800 km); a factor of 23, dominated by trapped protons (electrons rise by a factor of 3.4, protons by 49).
2. 2.30 × 10¹², 1.61 × 10¹², 1.40 × 10¹² e/cm²; 0.9942, 0.9961, 0.9969; 55.9, 111.9, 167.8 g. On trapped radiation alone 50 µm would do; the solar-proton fluence, UV and micrometeoroid protection, thermal emissivity and supplier heritage are needed before choosing.
3. $I_{sc}$ = 0.431 A, $V_{oc}$ = 2.473 V, $I_{mp}$ = 0.417 A, $V_{mp}$ = 2.265 V; FF = 0.868 × (0.827 × 0.940)/(0.831 × 0.916) = 0.886, higher than at BOL because current and voltage at the MPP degrade less than at the extremes in this fit; $I_{mp}V_{mp}$ factor 0.777 against 0.783 direct, within 1 %.
4. 1.61 × 10¹² × 26.5 eV cm²/g = 4.27 × 10¹³ eV/g = 4.27 × 10⁷ MeV/g. Quadratic: 2.78; linear: 1.67.
5. (a) Up to the full string voltage, 58.1 V; (b) about one cell's voltage, 3.2 V. Test (a) if the layout cannot avoid it, at the cold eclipse-exit voltage with the string current available, in the plasma conditions of a polar eclipse.
6. 5.86 × 10¹³ e/cm², 36 times the trapped three-year fluence. D3 must supply the solar-proton fluence spectrum for the mission dates (solar-cycle phase, confidence level) transported through the geomagnetic cutoff along a 97.4° orbit.
7. Linear: 0.9175 and 0.8625; area ratio 1.064. Compounded: 0.9198 and 0.8699; ratio 1.057.

---

## References

- [Tada1982] Tada, H. Y., Carter, J. R. Jr., Anspaugh, B. E. & Downing, R. G., *Solar Cell Radiation Handbook*, 3rd ed., JPL Publication 82-69, 1982.
- [Anspaugh1989] Anspaugh, B. E., *Solar Cell Radiation Handbook, Addendum 1: 1982–1988*, JPL Publication 82-69 Add. 1, 1989 (further reading).
- [Anspaugh1996] Anspaugh, B. E., *GaAs Solar Cell Radiation Handbook*, JPL Publication 96-9, 1996 (Tables 6-1, 6-2, 9-44 to 9-53; p. 9-7 to 9-8).
- [Summers1994] Summers, G. P. et al., *The use of displacement damage dose to correlate degradation in solar cells exposed to different radiations*, NASA conference paper, 1994.
- [ECSS-E-ST-10-12] ECSS, *Methods for the calculation of radiation received and its effects, and a policy for design margins*, ECSS-E-ST-10-12C, 2008.
- [ECSS-E-HB-10-12] ECSS, *Calculation of radiation and its effects and margin policy handbook*, ECSS-E-HB-10-12A, 2010 (further reading).
- [ECSS-E-ST-10-04] ECSS, *Space environment*, ECSS-E-ST-10-04C Rev.1, 2020.
- [ECSS-E-ST-20-06] ECSS, *Spacecraft charging*, ECSS-E-ST-20-06C Rev.1, 2019.
- [ECSS-E-ST-20-08] ECSS, *Photovoltaic assemblies and components*, ECSS-E-ST-20-08C Rev.2, 2023.
- [NASA-HDBK-4002B] NASA, *Mitigating In-Space Charging Effects — A Guideline*, NASA-HDBK-4002B, 2022.
- [Garrett2006] Garrett, H. B. & Whittlesey, A. C., *Spacecraft charging requirements and engineering issues*, JPL/NASA, 2006.
- [AE9AP9] US Air Force Research Laboratory, *IRENE AE9/AP9/SPM* radiation-belt model and software.
- [SPENVIS] BIRA-IASB for ESA, *SPENVIS — Space Environment, Effects, and Education System*.
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, §3.2.
- D3: *Space Environment*, open space book series (in preparation).

Full entries, URLs and verification dates are in the volume's SOURCES.md.

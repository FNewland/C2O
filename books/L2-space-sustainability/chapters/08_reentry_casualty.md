# Chapter 8 — Re-entry, Demise and Casualty Risk

Every object that leaves low Earth orbit by drag comes back through the atmosphere, and most of it does not reach the ground. The heating of entry melts and vaporises aluminium structure, electronics and solar cells; what survives is a small set of compact, dense, high-melting parts that fall to the surface at their terminal speed. A requirement written in 2017 and carried into ESA's 2023 debris requirements caps the risk those survivors pose: the expected number of human casualties from one uncontrolled re-entry must stay below 1 in 10 000 [ESSBSTU004; ESSBSTU007].

For a 12 kg CubeSat the answer is usually reassuring, and this chapter will show that EOSAT-1's screening finds no survivor that counts. That result is still worth deriving. The method is the same one that decides whether a 1 000 kg spacecraft needs a controlled re-entry; the margin can be lost by one design choice, and the chapter shows a titanium propellant tank, of the kind EOSAT-1's former monopropellant module carried, doing exactly that; and design for demise has an environmental cost in the upper atmosphere that the casualty requirement does not see.

The physics here is taught to the depth a design engineer needs to screen a design and to read the output of the tools a licence quotes, ESA's DRAMA/SARA and NASA's DAS [ESSBHBU002; NASASTD871914C]. O3, *Space Situational Awareness Analysis*, treats re-entry prediction; Chapter 12 of this volume returns to what re-entry puts into the atmosphere.

## Learning objectives

After this chapter you should be able to:

1. Explain uncontrolled and controlled re-entry, break-up altitude and the physics of demise.
2. Compute casualty area and casualty expectation for a list of surviving fragments and judge them against the 10⁻⁴ requirement.
3. Apply design-for-demise techniques and identify the components that drive risk.
4. Weigh design for demise against the atmospheric deposition of re-entry products.
5. Show EOSAT-1's demise screening and its residual risk.

---

## 8.1 Coming home

### 8.1.1 Entry, heating and break-up

The final weeks of an uncontrolled decay are fast. Chapter 3's decay equation, $\mathrm{d}h/\mathrm{d}t = -\rho\sqrt{\mu a}/B$ for a near-circular orbit, gives a sinking rate that grows as the density does, roughly by a factor of $e$ for every scale height of descent. At 120 km, where the conventional re-entry interface lies, the CIRA-72 density is 2.4 × 10⁻⁸ kg/m³, and a tumbling EOSAT-1 (B = 25.5 kg/m², NUMBERS.md S1b) sinks at about 49 m/s while moving at the local circular speed of 7 832 m/s. Its flight-path angle there is

$$\gamma_0 = \arcsin\left(\frac{\dot h}{v}\right) = -0.356^\circ$$

The entry is shallow. From there the spacecraft decelerates rapidly; by the time it reaches 78 km, about ten minutes later, it has slowed to 6 726 m/s and steepened to −1.68° (analysis/ch08_demise_screen.py, a planar point-mass integration over a spherical Earth).

Somewhere in this descent the spacecraft breaks apart. Aerodynamic and thermal loads tear off solar arrays and antennas first, then the primary structure fails and releases the internal units, which continue as separate objects with their own ballistic coefficients and heating. ESA's design-for-demise guidelines note that main fragmentation is generally observed at roughly 75–85 km depending on spacecraft size, and use 78 km as the Phase 0 assumption for an uncontrolled LEO re-entry [ESSBHBU003]. This chapter does the same.

The released parts heat because the air they push aside is compressed and heated to thousands of kelvin in the shock layer ahead of them. The convective heat flux at the stagnation point of a blunt body scales with the square root of the density over the nose radius and the cube of the speed:

$$q_s = k\,\sqrt{\frac{\rho}{R_n}}\; v^3$$

This is the form derived by Sutton and Graves for arbitrary gas mixtures [SuttonGraves1971]; for air, the constant $k$ is about 1.74 × 10⁻⁴ kg^0.5/m when $q_s$ is in W/m², $\rho$ in kg/m³, $R_n$ in m and $v$ in m/s. The report tabulates its coefficient for air as 0.1112 $\mathrm{kg\,s^{-1}\,m^{-3/2}\,atm^{-1/2}}$ in the form $q_s = K\sqrt{p_s/R_n}\,(h_s - h_w)$; with the stagnation pressure $p_s \approx \rho v^2$, the stagnation enthalpy $h_s \approx v^2/2$ and a cold wall, $k = K/(2\sqrt{101\,325\ \mathrm{Pa}})$ = 1.747 × 10⁻⁴, within 0.3 % of the value used. The $v^3$ term means nearly all the heating happens while the fragment is still fast, between break-up and about 60 km; once it has slowed to a few km/s, the heating effectively stops. The $1/\sqrt{R_n}$ term means small parts are heated more intensely per unit area than large ones.

### 8.1.2 Controlled and uncontrolled re-entry

In an uncontrolled re-entry the point of impact is set by the atmosphere and is uncertain by thousands of kilometres along the ground track until hours before the event. The casualty risk is therefore an expectation over every place the debris might fall, weighted by the population there.

A controlled re-entry removes that uncertainty. ESA defines it as one in which the impact of surviving debris is confined to a designated area no longer than one revolution's ground track [ESSBSTU007, 3.2.9], usually in the South Pacific. It needs a final burn large enough to put the perigee deep in the atmosphere, typically below about 50 km, delivered quickly at a planned point. Chapter 6 showed that for EOSAT-1 this would cost 133.4 m/s from 513 km, and that its 0.80 mN thruster would need about 1 800 arcs over four months to deliver it, which leaves no control over where it re-enters. EOSAT-1 re-enters uncontrolled, and its compliance rests on demise.

ESA's requirements state the preferences: design for demise first, controlled re-entry second, other practices approved by the agency third [ESSBSTU007, 5.5 b]. Large constellations face a stricter limit of 10⁻⁶ per re-entry or a controlled re-entry (5.5 d).

---

## 8.2 Will it survive?

### 8.2.1 Lumped-mass heating and ablation

A screening model treats each released part as a single lump at uniform temperature $T$. The heat it absorbs per second is the convective input over its wetted surface, less what it re-radiates:

$$m\,c_p\,\frac{\mathrm{d}T}{\mathrm{d}t} = \bar q\,S - \varepsilon\sigma\left(T^4 - T_\infty^4\right)S$$

where $S$ is the surface area, $\varepsilon$ the emissivity and $\bar q$ the heat flux averaged over the surface. A tumbling body is heated over its whole surface in turn, and the average over the surface is a fraction of the stagnation value. A simple and conservative screening choice, used here, is to take the total heat input as the stagnation flux over the body's mean projected area:

$$\bar q\,S \approx q_s \cdot \frac{S}{4}$$

using Cauchy's result that the mean projected area of a convex body is a quarter of its surface. [ASSUMPTION: this averaging; the chapter tests it by scaling the heat input by 0.6 and 1.4.] The stagnation flux is reduced slightly by a hot-wall factor $1 - c_{p,\mathrm{air}} T/h_0$, where $h_0 \approx v^2/2$ is the total enthalpy of the flow.

When the lump reaches its melting temperature $T_m$, further heat goes into fusion. The part is taken to have demised when it has absorbed

$$Q_\mathrm{demise} = m\left[c_p\,(T_m - T_0) + h_f\right]$$

where $h_f$ is the latent heat of fusion and $T_0$ = 300 K the temperature at release. The ratio of the heat actually absorbed to $Q_\mathrm{demise}$ is a convenient screening measure: 1 means the part demises, below 1 means it reaches the ground, possibly partly melted.

The fragment's trajectory comes from the same planar equations as the parent's, with its own ballistic coefficient $\beta = m/(C_D A)$, $C_D$ = 1.0 for a tumbling bluff body and $A = S/4$. A light, large-area part decelerates high in the atmosphere, where the heating is lower, and may survive for that reason even if its material melts easily. Hollow and thin-walled parts are therefore harder to judge than their material suggests.

The model leaves out a great deal that tools like SARA and DAS include: the shielding of a part by its parent until it is released, oxidation heating, partial ablation with mass loss along the way, shape-dependent heat-flux distributions and the spread of break-up altitudes. It is a screen, and its results are verdicts with margins rather than predictions of what lands.

### 8.2.2 Materials and shapes that survive

ESA's guidelines list the properties that make a material demisable: a melting temperature preferably below about 1 000 °C, low emissivity, and break-up into fragments whose impact energy falls below 15 J. Stainless steel and titanium alloys have high ablation limits; aluminium is generally demisable; beryllium, tungsten, super-Invar and silicon carbide are named as critical [ESSBHBU003]. The guidelines also list the components that typically survive: titanium and composite-overwrapped tanks, reaction-wheel flywheels above about 1 kg, magnetorquer cores above about 1.5 kg, mechanism gears, optical elements such as Zerodur mirrors and BK7 lenses, large star trackers, steel balance masses, and electronics boards in glass-fibre laminate. Small modern lithium-ion cells are expected to demise [ESSBHBU003].

These thresholds are a benchmark for any screening model. Figure 8.1 runs the model for solid spheres of three materials released at 78 km.

![Figure 8.1](figures/out/fig_l2_8_1_demise.png)

**Figure 8.1** — Screening demise altitude of solid spheres released at 78 km against diameter, for aluminium alloy, stainless steel and Ti-6Al-4V. Crosses mark spheres that reach the ground.

The model demises aluminium spheres up to 15 cm in diameter (4.8 kg), the largest at 34.3 km, and lets a 20 cm sphere (11.3 kg) survive. Steel and titanium spheres demise up to 6 cm (0.89 kg of steel, 0.50 kg of titanium) and survive from 8 cm (2.1 kg and 1.2 kg). Two checks against the guidelines:

- **Steel flywheels.** Running the model on geometrically similar steel discs with the proportions of EOSAT-1's flywheel, discs up to 0.5 kg demise and discs of 1.0 kg and above survive. The guidelines' threshold of about 1 kg is reproduced.
- **Aluminium.** The guidelines describe aluminium balance masses above 20 kg as prone to survive. The model lets a compact aluminium sphere survive at about 11 kg, which is more conservative, as a screen should be: a sphere has the least surface per unit mass of any shape.

*[Source: analysis/ch08_demise_screen.py (spheres, benchmark_steel_flywheel); ESSBHBU003 section 5.2.3]*

Material properties in the model are rounded handbook values (density, specific heat, melting point, latent heat, emissivity; listed in analysis/NUMBERS_ch08.md) and the stagnation-flux constant is an estimate. The agreement with the guidelines' flywheel threshold is the main evidence that the combination is calibrated well enough for screening.

---

## 8.3 Casualty risk

### 8.3.1 Casualty area and the 15 J criterion

A surviving fragment can hurt someone only if it hits them, and only if it hits hard enough. ESA's re-entry safety requirements define both conditions. A fragment counts if its kinetic energy at impact is at least 15 J. A fragment of cross-section $A_i$ endangers anyone standing within a region around it; with a human modelled as a cross-section of 0.36 m², the casualty area of the fragment is

$$A_{c,i} = \left(\sqrt{0.36} + \sqrt{A_i}\right)^2 = \left(0.6 + \sqrt{A_i}\right)^2\ \mathrm{m^2}$$

and the casualty area of the re-entry is the sum over counted fragments [ESSBSTU004]:

$$A_c = \sum_i \left(0.6 + \sqrt{A_i}\right)^2$$

The square of the sum of the square roots expresses that a person is hit if any part of them overlaps any part of the fragment: the two "radii" add. Two consequences follow directly. Even a vanishingly small fragment has a casualty area of 0.36 m², because it can still hit a person. And many small fragments are worse than one large one of the same total area, because each carries its own 0.36 m² halo.

**Worked Example 8.1 — casualty area of a fragment set.**

*Inputs.* Three surviving fragments of cross-section 0.010, 0.050 and 0.200 m² [illustrative].

*Method.* The sum above.

*Result.* $(0.6 + 0.1)^2 + (0.6 + 0.224)^2 + (0.6 + 0.447)^2$ = 0.490 + 0.678 + 1.097 = **2.265 m²**.

*Checks.* As $A_i \to 0$ each term tends to 0.36 m², the single-fragment limit. A naive estimate that adds the fragment areas to one human cross-section gives 0.62 m², less than a third of the correct value, which shows why the halo matters.

*[Source: analysis/ch08_demise_screen.py, WE8_1]*

Impact energy follows from the terminal speed at sea level, where drag balances weight:

$$v_t = \sqrt{\frac{2\,m\,g}{\rho_0\, C_D\, A}}, \qquad E = \tfrac{1}{2} m v_t^2 = \frac{m^2 g}{\rho_0 C_D A}$$

The energy grows with the square of the mass and falls with the area. A thin, light shell lands gently; a compact steel part lands hard.

### 8.3.2 Population exposure and latitude weighting

The casualty expectation is the casualty area multiplied by the population density where the fragments land, averaged over every place they could land:

$$E_c = A_c\, \bar\rho_\mathrm{pop}$$

For an uncontrolled re-entry the landing point can be anywhere under the ground track, so $\bar\rho_\mathrm{pop}$ is the population density averaged along the track, weighted by the time the spacecraft spends over each latitude. The tools that a licence quotes use gridded population projections for the re-entry year.

The latitude weighting differs from a simple area average. A spacecraft in a circular orbit of inclination $i$ spends a fraction of its time per unit latitude

$$p(\phi) = \frac{\cos\phi}{\pi\sqrt{\sin^2 i - \sin^2\phi}}$$

which piles up near the extreme latitudes $|\phi| = 180° - i$ for a retrograde orbit. Figure 8.2 compares it with the distribution of the Earth's surface area for EOSAT-1's 97.39°.

![Figure 8.2](figures/out/fig_l2_8_2_latitude.png)

**Figure 8.2** — Fraction of time per degree of latitude spent by the ground track of a 97.39° orbit, against the fraction of the Earth's surface area per degree.

EOSAT-1 spends 0.33 of its time poleward of 60°, where only 0.134 of the Earth's surface lies and few people live, and 0.333 within 30° of the equator, which holds half the surface. The two effects partly cancel in the band from 30° to 60°, where most of the world's population lives: the spacecraft spends 0.337 of its time there, close to the area fraction of 0.366. For a near-polar orbit the world-average population density is therefore a reasonable screening value, and the latitude weighting tends to reduce rather than raise the risk. For a 50° inclination orbit, which dwells over the populated mid-latitudes, it would raise it.

This volume does not hold a gridded population dataset, so the screening below uses the world-average density over the whole surface: [ASSUMPTION: 8.2 × 10⁹ people over 5.10 × 10⁸ km², 16.08 people/km²]. The final compliance analysis replaces it with the tool's population model for the re-entry epoch.

### 8.3.3 Requirements: 10⁻⁴ and stricter constellation limits

The requirement is $E_c < 10^{-4}$ per re-entry [ESSBSTU004; ESSBSTU007, 5.5 b; IADC2025]. With a population density of 16 people/km², that corresponds to a casualty area of 6.22 m². A single surviving fragment, however small, contributes at least 0.36 m²; so a spacecraft can tolerate about 17 small survivors (6.22/0.36 = 17.3) before it reaches the limit. Members of large constellations must meet 10⁻⁶ or re-enter in a controlled way (5.5 d), a casualty area of about 0.06 m², which is less than one surviving fragment: in practice, nothing may survive. ESA asks for the casualty risk to be assessed probabilistically, often at a 95 % confidence level for the demise demonstration (5.5 c).

### 8.3.4 From a point value to a probabilistic assessment

ESA asks for the casualty risk to be assessed probabilistically [ESSBSTU007, 5.5 c], and its verification guidelines list the uncertainties to carry [ESSBHBU002]. The screen above gives one verdict per part. A probabilistic assessment runs the same physics many times with the uncertain inputs drawn from distributions, and reports the casualty expectation as a distribution with a stated confidence level. The inputs that move the answer most are of four kinds.

- **Break-up altitude.** The 78 km assumption sits inside an observed range of about 75–85 km [ESSBHBU003]. A part released higher sees more of the heating pulse; one released lower, still inside a housing, sees less.
- **Heat transfer.** The averaging of the stagnation flux over a tumbling body, the hot-wall correction, oxidation heating and the catalytic behaviour of the surface are each uncertain by tens of per cent. The ±40 % scaling of Figure 8.3 is a crude stand-in for all of them together.
- **Material properties.** Alloy composition, oxide layers and emissivity at high temperature differ from handbook values; glass and composites do not melt cleanly and are poorly described by a single melting point.
- **Attitude and shape.** A part that stabilises with its smallest face forward heats differently from one that tumbles.

For EOSAT-1 the sensitivity run already shows the structure of the answer. The verdict for every part except the flywheels is unchanged across the range; the flywheels change from demising to surviving between 1.0 and 0.6 times the nominal heating. A probabilistic run would therefore report a casualty expectation that is zero in most samples and about 2.7 × 10⁻⁵ in the fraction of samples where the flywheels survive. Its 95th percentile would sit at or below that figure, inside the requirement. The probabilistic run confirms this with the full parts list and the tool's own models; a different answer would point to a part or a model missing from the screen.

### 8.3.5 Reading a re-entry tool's output

A design engineer who receives a DRAMA/SARA or DAS report should check the following before using its casualty number.

1. **The parts list.** Every unit above a few tens of grams of steel, titanium, glass or ceramic should appear, with its material. A tool cannot assess a part it was not given.
2. **The parent–child structure.** Parts inside a housing are released only when the housing fails. A flywheel inside a wheel unit inside the spacecraft sees much less heating than the same flywheel released at 78 km.
3. **The break-up assumption.** The altitude or the criterion that triggers break-up, and whether it is varied.
4. **The 15 J filter.** Whether survivors below 15 J were excluded and how many there were; a long list of low-energy survivors means the result is sensitive to the impact-energy model.
5. **The population model and epoch.** Which population projection, for which year, and how it is weighted by latitude.

The same checks apply to this chapter's screen, which is why its assumptions are listed with the worked example.

---

## 8.4 Design for demise

### 8.4.1 Material substitution, early break-up, containment

ESA's guidelines group the techniques by how they act [ESSBHBU003]:

- **Reduce the heat needed.** Use less mass and lower-melting materials. The most effective single change is substitution: aluminium for titanium tanks, aluminium for steel flywheels, both rated "high" effectiveness.
- **Increase the heat available.** Exothermic additions such as thermite on a reaction wheel have been studied but are at low maturity, with limited benefit shown in tests.
- **Improve heat transfer and release parts early.** Venting holes, break-out patches, frangible fasteners and easily removable panels expose internal parts to the flow sooner and at higher speed.
- **Minimise casualty area.** Contain parts that cannot demise so that they land together, one fragment instead of many. This is mature only for nuclear power sources.
- **Use shape and ballistic coefficient.** Compact, high-mass platforms and stable attitudes change where the heating happens.

### 8.4.2 The casualty-risk budget from Phase 0

Demise is decided by the parts list, and the parts list is decided early. ESA's guidelines therefore treat the casualty risk as a budget, like mass or power, established in Phase 0 from masses, areas and materials, used at SRR to decide between controlled and uncontrolled re-entry, matured at PDR and finalised at CDR [ESSBHBU003] (Chapter 5, Figure 5.1). The most effective time to design for demise is before SRR, when substituting a tank material costs a trade study rather than a requalification.

A budget makes the contributors visible. On a large spacecraft the list is usually short: the tanks, the wheels, the magnetorquer cores, the optics, a few mechanisms. Each is allocated a share of the casualty area, and a design change that adds a survivor must be paid for elsewhere.

---

## 8.5 What re-entry puts into the atmosphere

Design for demise succeeds by turning metal into vapour and oxide in the upper atmosphere. Aircraft sampling of stratospheric aerosol particles has found metals, aluminium among them, in proportions that point to spacecraft and rocket re-entry as their source [Murphy2023]. A modelling study of satellite demise in the era of large constellations estimates the aluminium oxide produced and its potential to deplete ozone [Ferreira2024]. The casualty requirement does not see any of this: a spacecraft that demises completely has a casualty risk of zero and has delivered its whole aluminium mass to the mesosphere and stratosphere.

For EOSAT-1 the quantity is small. If about 4 kg of the spacecraft is aluminium (structure, panels, housings) [ASSUMPTION], complete oxidation to Al₂O₃ would produce at most 7.56 kg of oxide, by the mass ratio of the oxide to the metal it contains. A single EOSAT-1 changes nothing measurable. Thousands of re-entering spacecraft per year are a different matter, and the tension between protecting people on the ground and protecting the atmosphere is unresolved. Chapter 12 takes it up with the life-cycle view.

*[Source: analysis/ch08_demise_screen.py (alumina upper bound)]*

---

## 8.6 EOSAT-1's re-entry

### 8.6.1 Worked Example 8.2: EOSAT-1 demise screen

**Inputs.**

- Break-up at 78 km [ESSBHBU003], state from the parent's decay with B = 25.5 kg/m²: 6 725.8 m/s, γ = −1.675°.
- Reaction-wheel flywheels: four steel discs of 0.10 kg (X-5); radius 32.2 mm from the configured rotor inertia $I_w = m r^2/2$ = 5.2 × 10⁻⁵ kg·m² (aocs.yaml), thickness 3.87 mm.
- Imager optics: 0.30 kg of glass (X-4), modelled as three elements of 0.10 kg, 50 mm diameter, 20.4 mm thick [ASSUMPTION: split into three elements].
- Magnetorquer cores: three soft-iron rods of 0.03 kg, 8 mm diameter, 75.8 mm long [EXTENSION X-11, an assumption: core mass not in the configuration].
- Battery cells: eight 18650 cells of 0.045 kg with steel cans [EXTENSION X-12, an assumption: cell mass; the 0.5 kg pack of eps.yaml includes the cells, board and housing].
- A 0.20 kg aluminium rail as a structural reference part.
- Materials: rounded handbook values (NUMBERS_ch08.md).

**Method.** The screening model of §8.2.1 for each part; for survivors, impact energy and casualty area; casualty expectation with 16.08 people/km². Heat input scaled by 0.6, 1.0 and 1.4 as a sensitivity.

**Result.** Table 8.1 and Figure 8.3.

**Table 8.1** — EOSAT-1 demise screen, nominal heating.

| Component | Number | Mass each (kg) | β (kg/m²) | Heat to demise (kJ) | Verdict | Demise altitude (km) |
|---|---|---|---|---|---|---|
| Reaction-wheel flywheel (steel, X-5) | 4 | 0.10 | 54.7 | 97.0 | demises | 68.7 |
| Optical element (glass, X-4) | 3 | 0.10 | 56.1 | 100.8 | demises | 70.0 |
| Magnetorquer core (iron) | 3 | 0.03 | 59.8 | 27.9 | demises | 75.0 |
| 18650 cell (steel can) | 8 | 0.045 | 42.0 | 65.2 | demises | 73.1 |
| Structure rail (Al) | 1 | 0.20 | 67.2 | 184.6 | demises | 75.0 |

*[Source: analysis/ch08_demise_screen.py, screen]*

At nominal heating, every listed part demises, and the casualty area and expectation are zero. With the heat input reduced to 0.6 times nominal, the four flywheels reach only 0.90 of the heat they need and survive; each lands with 43.7 J, above the 15 J threshold, giving a casualty area of 1.65 m² and a casualty expectation of **2.66 × 10⁻⁵**, a quarter of the limit. With the heat input increased by 40 %, everything demises.

![Figure 8.3](figures/out/fig_l2_8_3_budget.png)

**Figure 8.3** — EOSAT-1 demise screen: ratio of the heat absorbed to the heat needed for demise, by component, for heat input scaled by 0.6, 1.0 and 1.4, and for the titanium tank of Worked Example 8.3.

**Checks.**

- *Geometry.* The flywheel disc of 0.10 kg and radius 32.2 mm reproduces the configured rotor inertia, 5.2 × 10⁻⁵ kg·m².
- *Benchmark.* The same model reproduces ESA's threshold for steel flywheels of about 1 kg (§8.2.2); EOSAT-1's are an order of magnitude lighter, so their demise is expected, and the sensitivity case shows how much margin that leaves.
- *Order of magnitude.* A casualty expectation below 10⁻⁴ needs a casualty area below about 6 m² at the assumed population density; the worst case found, 1.65 m², is well inside.

**What the screen does not cover.** Parts not listed (the star tracker's optics, the S-band patch, fasteners, the iodine thruster (0.82 kg dry by estimate, materials not published), the GPS antenna), the shielding of internal parts until their housings fail, and the scatter of break-up altitude. A licence submission would rerun the screen in DRAMA/SARA or DAS with the full parts list and report the probabilistic result ESA asks for [ESSBSTU007, 5.5 c; ESSBHBU002]. The thruster deserves attention there: it is the densest unit on board after the battery, and its maker publishes neither its materials nor its dry mass, so its demise cannot be screened until the supplier provides them.

### 8.6.2 Worked Example 8.3: titanium or aluminium tank

EOSAT-1's iodine thruster has no propellant tank. Its former monopropellant module had a 560 cm³ spherical tank, assumed aluminium alloy of 0.18 kg (X-3), which demised in the screen at 74.2 km. The tank remains the classic design-for-demise choice, so this example keeps it.

*Inputs.* The same 560 cm³ spherical tank in Ti-6Al-4V. [ASSUMPTION: 1.0 mm wall, as a manufacturing minimum gauge, giving 0.146 kg; a 2.0 mm wall, 0.291 kg, as a heavier variant.]

*Method.* The screen of WE 8.2.

*Result.* The aluminium tank demises at 74.2 km. The 1.0 mm titanium tank absorbs only 0.72 of the heat it needs, lands at 16.8 m/s with 20.6 J, above the threshold, and has a casualty area of **0.477 m²**: casualty expectation **7.67 × 10⁻⁶**. The 2.0 mm tank absorbs 0.82 of its demise heat, lands with 82.6 J and has the same casualty area and expectation, because the casualty area depends only on the tank's size, which is unchanged.

*Check.* The tank's projected area is 0.00821 m², so its casualty area is $(0.6 + \sqrt{0.00821})^2$ = 0.477 m², barely above the 0.36 m² floor; almost all of it is the human halo.

*[Source: analysis/ch08_demise_screen.py, WE8_3]*

A titanium tank would not break the 10⁻⁴ requirement on its own: 7.67 × 10⁻⁶ is 7.7 % of the limit. It would change the verdict from "nothing survives" to "one known survivor". A known survivor enters every future casualty budget for a successor that adds parts. It cannot be designed away later without requalifying the propulsion module. And a spacecraft with no survivors meets the constellation limit of 10⁻⁶ that a fleet of EOSAT-1 successors would face, while one with a titanium tank exceeds it by a factor of 7.7.

The trade is the familiar one between pressure-vessel mass and demise. ESA's guidelines name aluminium tanks as a high-effectiveness design-for-demise measure [ESSBHBU003]. For EOSAT-1's former module the choice was made in the assumed configuration (X-3), and its value lay in keeping the casualty budget empty; the iodine baseline removed the tank altogether.

### 8.6.3 Re-entry in the operations plan

Annex B of ESA's requirements asks the debris mitigation report to include a notification plan for the re-entry [ESSBSTU007]. For a spacecraft that demises completely, the plan is short, but it still has an owner and a sequence. EOL-003 names a tracking owner who reviews the decay prediction at least once a year until re-entry (O1 §19.8). In the last months, the space surveillance providers publish re-entry predictions with windows that shrink from weeks to hours; the owner follows them, confirms the re-entry once it has happened, and sends the removal notice to ISED and the date to the national registry for the UN register (Chapter 13). The re-entry itself is uncontrolled and nobody needs to act on it, which is the outcome design for demise is meant to produce.

For a spacecraft with a non-zero casualty risk the plan grows: the operator informs the civil-protection authorities of the countries under the final ground tracks, publishes the prediction and the list of surviving parts, and keeps a point of contact available through the re-entry window. EOSAT-1 does not need that, and the SDMR says so with the screening result as its evidence.

### 8.6.4 Design-review finding

**L2-DR-12: EOSAT-1's demise case rests on assumed masses and materials, and its margin on the flywheels is small.**

*Finding.* At nominal heating the screen finds no survivor. With 40 % less heating the four steel flywheels survive with 43.7 J each (casualty expectation 2.66 × 10⁻⁵, below the limit). The iodine thruster is not in the screen, because its materials and dry mass are not published. The optics (X-4), the flywheel mass (X-5), the magnetorquer cores and the cell masses are assumptions.

*Options.* (1) Replace X-3 to X-5 with datasheet values for a named propulsion module, imager and wheel (S5, P1, S4) and rerun the screen. (2) Run DRAMA/SARA with the full parts list before CDR, as ESA's verification guidelines describe. (3) For the successor, specify aluminium flywheel rims, which ESA rates highly for demise.

*Analysis behind it.* analysis/ch08_demise_screen.py; Figure 8.3.

*Recommendation.* Options 1 and 2 before the casualty-risk budget is finalised at CDR; the screening result is adequate for SRR and PDR.

---

## Summary

| Topic | Key points |
|---|---|
| Entry | EOSAT-1 enters at about −0.36° from 120 km; break-up assumed at 78 km at 6.7 km/s; heating ∝ $\sqrt{\rho/R_n}\,v^3$ |
| Demise | Lumped heat balance; demise when absorbed heat exceeds $m[c_p(T_m - T_0) + h_f]$; light, high-area parts decelerate high and heat less |
| Survivors | Ti and steel above a few cm, steel flywheels above about 1 kg (reproduced by the screen), optics, magnetorquer cores above about 1.5 kg |
| Casualty area | $A_c = \sum(0.6 + \sqrt{A_i})^2$; fragments counted at ≥ 15 J; small fragments carry a 0.36 m² halo each |
| Requirement | $E_c < 10^{-4}$ per re-entry (about 6 m² of casualty area at world-mean density); 10⁻⁶ or controlled re-entry for constellations |
| Latitude | A 97.39° orbit spends a third of its time poleward of 60°; world-average density is a reasonable screen |
| EOSAT-1 | No survivor at nominal heating; flywheels survive at 0.6 × heating, $E_c$ = 2.66 × 10⁻⁵; a titanium tank of the former module's size would survive, $E_c$ = 7.67 × 10⁻⁶; iodine thruster not screened |
| Atmosphere | Demise delivers metal to the upper atmosphere; for EOSAT-1 at most about 7.6 kg of alumina |

---

## Problems

1. **A surviving flywheel.** A steel flywheel of 1.0 kg with the proportions of EOSAT-1's (disc radius 69.4 mm, thickness 8.4 mm) survives re-entry. Compute its mean projected area and casualty area.

2. **Inclination.** Explain why inclination changes the casualty expectation of a spacecraft with the same casualty area. For which inclinations would the world-average density underestimate the risk?

3. **The design-for-demise list.** List the EOSAT-1 parts that ESA's design-for-demise guidelines would flag for attention, and justify the verdict of the screen for each.

4. **Demise against deposition.** Explain the tension between design for demise and the atmospheric deposition of re-entry products, using Ferreira2024 and Murphy2023. What would a mission-level requirement on deposition have to measure?

5. **Controlled re-entry.** When would a controlled re-entry be required for a constellation spacecraft? What capabilities does it add to the design?

6. **A large spacecraft.** Estimate the casualty expectation of a 1 000 kg spacecraft of which 20 % of the mass survives, as 40 fragments of 5 kg each with a cross-section of 0.05 m², all above 15 J, at 16.08 people/km². Does it need a controlled re-entry?

7. **Impact energy.** Show that the impact energy of a fragment at sea-level terminal speed is $m^2 g/(\rho_0 C_D A)$. For a titanium shell of 0.146 kg and projected area 0.00821 m², compute the speed and energy with $C_D$ = 1.0.

8. **Halo arithmetic.** At 16.08 people/km², how many fragments of negligible size can survive before the casualty expectation reaches 10⁻⁴?

### Answers

1. Surface $2\pi r^2 + 2\pi r t$ = 0.0339 m²; mean projected area 0.0085 m²; casualty area $(0.6 + \sqrt{0.0085})^2$ = 0.479 m².
2. The casualty expectation weights the casualty area by the population under the ground track; the time spent over each latitude depends on the inclination. Orbits of about 40–55° dwell over the populated mid-latitudes and would be underestimated by a world average.
3. Iodine thruster (materials not published; not screened, flag for DRAMA/SARA), former propellant tank (aluminium, demised at 74.2 km; would survive if titanium), flywheels (steel, demise at 68.7 km nominally, survive at 0.6 × heating), optics (glass, demise at 70.0 km in the screen; glass is poorly modelled by a melt criterion), magnetorquer cores (0.03 kg, far below 1.5 kg), cells (small 18650 cells, expected to demise and screened as demising), star-tracker optics and GPS antenna (not screened).
4. Open answer.
5. When the casualty expectation of an uncontrolled re-entry exceeds 10⁻⁶ (ESA, large constellations). It adds a high-thrust final burn, propellant for it, attitude control and commanding at the end, and a re-entry notification plan.
6. $A_c$ = 40 × (0.6 + 0.224)² = 27.13 m²; $E_c$ = 4.36 × 10⁻⁴, above 10⁻⁴: a controlled re-entry or design for demise is needed.
7. $E = \tfrac{1}{2}m v_t^2$ with $v_t^2 = 2mg/(\rho_0 C_D A)$; $v_t$ = 16.8 m/s; $E$ = 20.6 J.
8. The casualty-area limit is 10⁻⁴/(16.08 × 10⁻⁶ m⁻²) = 6.22 m²; each negligible fragment contributes 0.36 m², so 6.22/0.36 = 17.3: 17 fragments.

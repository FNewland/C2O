# Chapter 15 — Micrometeoroids and Orbital Debris

> **Recommended background.** Chapter 14 (the orbit and its density, which also removes small debris) and Chapter 6 (sector geometry, used here for impact directions). Open references used throughout: ECSS-E-ST-10-04 for the meteoroid and debris environment [ECSS-E-ST-10-04] and its online text and model background on SPENVIS [SPENVIS-ECSS-MET, SPENVIS-METDEB]; NASA's *Handbook for Designing MMOD Protection* [NASA-MMOD-HB]; the NASA ORDEM and ESA MASTER distributions [ORDEM, ESA-SDUP]; ESA's Space Environment Report 2025 [ESA-SER2025]; the IADC guidelines [IADC-2025] and the ISED debris decision [ISED-SMSE-009-26]. Catalogued-object conjunctions belong to O3, *Space Situational Awareness Analysis*, and debris policy to L2, *Space Sustainability*.

Every spacecraft in low Earth orbit is struck by small particles. Most are natural, the dust of comets and asteroids that Earth sweeps up at tens of kilometres per second; the rest are artificial, fragments of exploded rocket stages, collision debris, paint flakes and solid-rocket slag, moving at about 10 km/s relative to the spacecraft. At these speeds a particle 0.4 mm across can perforate the wall of a CubeSat, and a one-centimetre particle carries the energy of a small explosive charge. The population of particles too small to be tracked is far larger than the catalogue, so they cannot be avoided by manoeuvre. A design has to survive them, and their risk is quantified with statistics.

This chapter describes the two populations and the models that represent them, derives the Poisson risk calculation, applies a single-wall ballistic limit equation, and works the EOSAT-1 case face by face. The flux models used here are the analytic models that ECSS and SPENVIS document: the Grün meteoroid model and the NASA-90 debris model. They are screening tools. A project uses ORDEM 3.x or MASTER-8, which a student can obtain under a free usage agreement or licence, and the chapter says at each step what those models change.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the meteoroid and debris populations and the models that represent them (ORDEM, MASTER, and the analytic models in ECSS-E-ST-10-04 and SPENVIS).
2. Compute impact flux, number of impacts and probability of no penetration for spacecraft surfaces.
3. Apply a single-wall ballistic limit equation and decide whether a unit needs protection.
4. Connect small-debris risk to the tracked-object conjunction process.

---

## 15.1 Meteoroids: sporadic and streams

### 15.1.1 Origin and properties

Meteoroids are natural particles in heliocentric orbits. Most of the mass that reaches Earth comes from comets, with a smaller asteroidal share. Relative to an Earth-orbiting spacecraft they arrive at between 11 and 72 km/s, with an average of about 19 to 20 km/s, and their densities are low: NASA's MMOD handbook gives about 2 g/cm³ for particles of a microgram and less, falling to 0.5 g/cm³ for 0.01 g and above [NASA-MMOD-HB]. The background **sporadic** flux is present all year and is close to isotropic in Earth's frame, apart from the directions blocked by Earth. **Streams**, associated with individual comets, add short-lived enhancements on predictable dates, such as the Perseids in August and the Leonids in November, and ECSS-E-ST-10-04 lists their parameters for analyses that need them [SPENVIS-ECSS-MET].

### 15.1.2 The Grün model

The interplanetary meteoroid flux used in ECSS-E-ST-10-04 is the model of Grün and co-workers, given as the cumulative number of particles of mass $m$ grams or more striking a single-sided, randomly oriented flat plate per square metre per year at 1 AU [SPENVIS-ECSS-MET]:

$$F_\mathrm{met}(m) = 3.15576\times10^{7}\left[F_1(m) + F_2(m) + F_3(m)\right]$$

$$F_1 = \left(2.2\times10^{3}m^{0.306} + 15\right)^{-4.38}$$

$$F_2 = 1.3\times10^{-9}\left(m + 10^{11}m^2 + 10^{27}m^4\right)^{-0.36}$$

$$F_3 = 1.3\times10^{-16}\left(m + 10^{6}m^2\right)^{-0.85}$$

The constant converts the original per-second flux to per year; $F_1$ dominates above about 10⁻⁹ g, the range that matters for penetration [SPENVIS-METDEB].

Near Earth the flux is increased by gravitational focusing and decreased by the solid angle Earth blocks. The SPENVIS model background gives the focusing factor as $G = 1 + (R_E + 100)/(R_E + h)$ and the mean shielding factor as $\xi = \tfrac12(1+\cos\eta)$ with $\sin\eta = (R_E + 100)/(R_E + h)$, the 100 km accounting for the atmosphere [SPENVIS-METDEB]. At EOSAT-1's 505.8 km mean altitude $G$ = 1.941, $\eta$ = 70.2° and $\xi$ = 0.669.

### 15.1.3 From mass to diameter

Penetration equations take diameter, so the mass flux must be converted with a density. The piecewise density in the SPENVIS background (2.0, 1.0 and 0.5 g/cm³ below 10⁻⁶ g, up to 10⁻² g and above) makes the cumulative curve in diameter jump where the density changes, because one mass corresponds to two diameters at the boundary [SPENVIS-METDEB]. The jumps in Figure 15.1 are that artefact of the density assumption and have no physical meaning. For the particles that perforate EOSAT-1's wall (§15.6), a diameter of about 0.4 mm and a mass of 3 × 10⁻⁵ g, the density is 1.0 g/cm³.

*[Source: computed, `analysis/ch15_mmod.py`.]*

---

## 15.2 Orbital debris populations

### 15.2.1 What is in orbit

ESA's Space Environment Report 2025 counts, with data to the end of 2024, about 40 000 objects tracked by surveillance networks, of which about 11 000 are active payloads, and estimates more than 1.2 million objects larger than 1 cm [ESA-SER2025]. The tracked population, larger than about 10 cm in low orbit, is catalogued and screened for conjunctions (O3). Below that size the population is known statistically, from ground radars that sample it without cataloguing, from returned surfaces such as Shuttle windows and Hubble arrays, and from fragmentation modelling.

The sources of the sub-centimetre population are breakups of rocket bodies and spacecraft, collisions, the slag and dust of solid rocket motors, paint and surface degradation products, and ejecta from earlier impacts. Debris shares the orbits of its parents, so its flux concentrates in the popular altitude bands and near-polar inclinations. The highest densities are found between about 700 and 1 000 km, above EOSAT-1, and the atmosphere cleans the lower shells: Chapter 14's density, which decays EOSAT-1 itself in a decade, removes small particles faster because they have low ballistic coefficients.

### 15.2.2 Relative velocity and direction

A debris particle in a circular orbit at the same altitude moves at the same speed as EOSAT-1, and the impact velocity is set by the angle between the two orbit planes at the crossing point. Particles from orbits with very different inclinations or nodes meet the spacecraft nearly head-on at up to twice orbital speed, about 15 km/s; particles from nearby planes approach slowly from the side. It follows that debris arrives almost entirely in the local horizontal plane, because both orbits are near-circular at the encounter, and it arrives from the forward hemisphere, spread in azimuth about the velocity direction. The wake face sees almost no debris, and the zenith and nadir faces very little.

SPENVIS describes the typical debris speed as about 10 km/s [SPENVIS-METDEB]. This chapter uses 10 km/s as the mean relative speed and a debris density of 2.8 g/cm³, the aluminium value NASA uses for risk assessment [NASA-MMOD-HB].

---

## 15.3 Flux models: ORDEM and MASTER

### 15.3.1 The engineering models

Two population-based engineering models are maintained:

- **ORDEM 3.x**, NASA's Orbital Debris Engineering Model, gives directional fluxes for particles from 10 µm to 1 m in low Earth orbit by material density class, from a population fitted to radar, optical and returned-surface data. It is distributed under a free software usage agreement [ORDEM].
- **MASTER-8**, ESA's Meteoroid and Space Debris Terrestrial Environment Reference, models the debris population from its sources (fragmentations, solid rocket motors, paint, ejecta and others) and propagates it, with meteoroid models included. It is distributed through ESA's Space Debris User Portal after registration and licence application [ESA-SDUP].

Both produce fluxes resolved by direction and speed for a given orbit and epoch, which a risk tool combines with the spacecraft's geometry. ISED accepts analyses from internationally recognised tools such as NASA's Debris Assessment Software and ESA's DRAMA and MASTER [ISED-SMSE-009-26].

### 15.3.2 The analytic screening models used here

Neither model can be redistributed with this book, so the worked example uses analytic models whose formulas are published openly. For debris this is the NASA-90 model of Kessler and Anderson as documented on SPENVIS [SPENVIS-METDEB]:

$$F(d,h,i,t,S) = H(d)\,\Phi(h,S)\,\Psi(i)\left[F_1(d)\,g_1(t) + F_2(d)\,g_2(t)\right]$$

where $d$ is the particle diameter in cm, $h$ the altitude in km, $i$ the inclination, $t$ the year and $S$ the 13-month mean F10.7 of the year before the evaluation, and

$$F_1 = 1.22\times10^{-5}d^{-2.5}, \qquad F_2 = 8.1\times10^{10}(d+700)^{-6}$$

$$H(d) = 10^{\,0.5\exp\left[-(\log_{10}d - 0.78)^2/0.406\right]}, \qquad \Phi = \frac{\Phi_1}{1+\Phi_1}, \quad \Phi_1 = 10^{\,h/200 - S/140 - 1.5}$$

$\Psi(i)$ is a tabulated inclination factor (1.37 at 90°, 1.78 at 100°, linearly interpolated), and $g_1 = (1+q)^{t-1988}$, $g_2 = 1 + p\,(t - 1988)$ describe population growth, with $p$ = 0.05 and $q$ = 0.02 before 2011 and 0.04 after [SPENVIS-METDEB]. The flux is the number of impacts per square metre per year on a randomly tumbling plate. The $\Phi$ term carries the solar-cycle cleaning: high $S$ means a denser atmosphere and fewer small particles.

NASA-90 predates the fragmentation events of the last two decades and extrapolates growth from 1988 with fixed rates, so it should be expected to underestimate today's population in some altitude bands, and it has no directional or density-class structure. It is used here for two reasons only: its formula is open and checkable, and it gives the order of magnitude a project must then refine. The cross-check in §15.6.4 compares it with the ESA population count.

*[Source: SPENVIS-METDEB for the formulas; growth-rate labelling as documented there, $q$ applied to $g_1$.]*

### 15.3.3 Running a population model for a project

For a project the screening models are replaced by an ORDEM 3.x or MASTER-8 run, and the run has to be specified as carefully as any other analysis input. The orbit is entered as mean elements at the analysis epoch, or as an orbit band if the altitude is not yet fixed; for EOSAT-1 that means semi-major axis 6871.9 km, eccentricity 0.00012 and inclination 97.39° from the TLE. The epoch is the middle of the exposure period, because both models evolve the population in time. The output needed is the flux per size bin resolved in direction (azimuth and elevation in the local horizontal frame) and in speed, separated by material density class where the model provides it (ORDEM distinguishes intermediate- and high-density debris, which penetrate differently). A risk tool then rotates the directional flux into the body frame for each attitude mode, multiplies by the projected area of each surface for each direction, applies the ballistic limit equation for each surface with the normal velocity component, and sums. The planned C2O tool `mmod` reads those exports and performs exactly the sum of §15.6.2 with the model's directions in place of this chapter's assumption (TOOLS.md §2.5).

Some choices in the run move the answer more than the model does. The size threshold should come from the ballistic limit of the actual wall, because the flux changes by a factor of about six for each doubling of diameter in this range. And the attitude history matters for the wings: a Sun-tracking array presents a different area to the forward hemisphere at every point in the orbit, which the face factor of §15.4.3 averages crudely. A project analysis samples the drive angle over the orbit, or at least brackets it with the wings face-on and edge-on to the flow.

---

## 15.4 Impact risk: Poisson statistics

### 15.4.1 Expected number of impacts

Impacts by particles larger than a threshold are rare and independent, so their number over an exposure time $T$ follows a Poisson distribution with mean

$$N = \sum_k F_k\,A_k\,T$$

where $F_k$ is the flux of particles above the threshold that can reach surface $k$ and $A_k$ is that surface's area, with the flux expressed per unit area of that surface. For a directional flux $F_\perp$ measured per unit area normal to the stream, a flat surface whose normal makes angle $\alpha$ with the arrival direction collects $F_\perp A\cos\alpha$ for $\cos\alpha$ > 0. For a flux defined on a randomly tumbling plate, as NASA-90 is, the stream-normal flux is four times larger, $F_\perp = 4F_\mathrm{tumbling}$, because the mean projected area of a randomly oriented one-sided plate is a quarter of its area.

### 15.4.2 Probability of no penetration

The probability of no event is the zeroth Poisson term:

$$P_\mathrm{NP} = e^{-N}$$

For small $N$, $1 - P_\mathrm{NP} \approx N$, which is why MMOD requirements are often written directly as an allowed expected number. NASA programmes have historically set PNP requirements for each critical element; the threshold for "penetration" is defined by the damage that matters for that element, so the same flux gives different PNPs for a pressure wall, a radiator and a solar array.

### 15.4.3 Directional model for EOSAT-1

The arrival directions of debris in this chapter follow a simple assumption consistent with §15.2.2: directions in the local horizontal plane, with azimuth uniform within ±90° of the velocity vector. The face factors (mean $\cos\alpha$ over the arriving flux, per unit stream-normal flux) are then 2/π = 0.636 for the ram face (+X), 1/π = 0.318 for each side face (±Y) and zero for wake, zenith and nadir. For the Sun-tracking wings, whose normal rotates once per orbit in the X–Z plane, the factor for both sides together is (2/π)² = 0.405. ORDEM and MASTER replace these factors with directional fluxes.

Meteoroids arrive isotropically, so each face sees the Grün flux, corrected for focusing and for the part of its view that Earth blocks. A numerical integration over the cosine-weighted hemisphere of each face gives the unblocked fraction: 1.000 for zenith, 0.711 for each horizontal face and 0.115 for nadir. As a check, the visible fraction of the sky averaged over all directions equals the closed form $\tfrac12(1+\cos\eta)$ = 0.669.

*[Source: computed, `analysis/ch15_mmod.py`; NUMBERS_ch15.]*

---

## 15.5 Damage: ballistic limits and shielding

### 15.5.1 Hypervelocity impact on a plate

Above about 3 km/s the impactor and the target behave as fluids for a few microseconds: shocks in both melt or vaporise the projectile and excavate a crater roughly hemispherical in aluminium. In a semi-infinite target the crater depth depends on projectile size, densities, the target's strength and the normal component of velocity. As the plate is made thinner the back surface begins to bulge and crack (incipient spall), then throws off fragments (detached spall), and finally the crater and the spall zone meet and the plate is perforated [NASA-MMOD-HB].

### 15.5.2 The Cour-Palais equation

NASA's handbook gives the Cour-Palais equation for the penetration depth into a semi-infinite aluminium plate [NASA-MMOD-HB, Eqs. 4-1 and 4-2]:

$$P_\infty = 5.24\,d^{19/18}\,\mathrm{BHN}^{-0.25}\left(\frac{\rho_p}{\rho_t}\right)^{\beta}\left(\frac{V\cos\theta}{C_t}\right)^{2/3}$$

with $P_\infty$ and $d$ in cm, BHN the target's Brinell hardness, $\rho_p$ and $\rho_t$ the projectile and target densities, $V$ in km/s, $\theta$ the impact angle from the normal, $C_t$ the target's speed of sound in km/s, and $\beta$ = 1/2 for $\rho_p/\rho_t$ < 1.5 and 2/3 otherwise. A plate of thickness $t$ resists perforation if $t \geq 1.8P_\infty$, detached spall if $t \geq 2.2P_\infty$ and incipient spall if $t \geq 3P_\infty$ [NASA-MMOD-HB, Eqs. 4-3 to 4-5]. The handbook validates the equation for aluminium up to 8 km/s and notes that it slightly over-predicts penetration above 45° incidence. Inverting it gives the critical diameter for a given thickness and damage level:

$$d_c = \left[\frac{t}{k\cdot 5.24\,\mathrm{BHN}^{-0.25}(\rho_p/\rho_t)^{\beta}(V\cos\theta/C_t)^{2/3}}\right]^{18/19}$$

with $k$ = 1.8 for perforation.

This chapter takes the wall as aluminium 6061-T6 with density 2.70 g/cm³, Brinell hardness 95 and sound speed 5.1 km/s, values from standard material handbooks used here as stated assumptions. As a check of the implementation, a glass sphere (2.5 g/cm³) at 5.9 km/s at normal incidence gives perforation at $t/d$ = 3.2, close to the $t/d$ = 3 at which the handbook's test photograph shows complete perforation of an aluminium target by such a projectile [NASA-MMOD-HB, Figure 4-2]. Table 15.1 lists the critical diameters for the wall thicknesses considered.

**Table 15.1** — Critical diameters for perforation of an aluminium 6061-T6 wall at normal incidence.

| Wall thickness (mm) | Debris, 2.8 g/cm³ at 10 km/s (mm) | Meteoroid, 1.0 g/cm³ at 20 km/s (mm) |
|---|---|---|
| 0.5 | 0.132 | 0.139 |
| 1.0 | 0.254 | 0.267 |
| 1.5 | 0.374 | 0.393 |
| 1.88 | 0.463 | 0.486 |
| 2.0 | 0.491 | 0.516 |
| 2.5 | 0.606 | 0.637 |
| 3.0 | 0.720 | 0.757 |
| 4.0 | 0.946 | 0.995 |

*[Source: computed, `analysis/ch15_mmod.py`; NUMBERS_ch15.]*

The two columns are close because the meteoroid's higher speed is offset by its lower density. Both say the same thing: a CubeSat wall is perforated by particles of a few tenths of a millimetre, a size far below anything that can be tracked or avoided.

### 15.5.3 Shielding options

A thicker wall raises $d_c$ roughly in proportion to thickness (exponent 18/19), and because the cumulative flux falls roughly as $d^{-2.5}$ in this size range, the number of perforations falls roughly as $t^{-2.4}$. Mass grows linearly. The Whipple shield, a thin bumper spaced in front of the wall, breaks up the projectile into a debris cloud that spreads over the wall and gives far better protection per unit mass [NASA-MMOD-HB]; it is standard on crewed spacecraft and large satellites and impractical inside a CubeSat envelope, although multi-layer insulation over a wall and the stand-off between a structure panel and an internal board give some of the same effect. For a CubeSat the practical options are local: put the vulnerable units behind other units, thicken the ram face, and accept that the external surfaces (arrays, apertures, antennas) will collect craters.

### 15.5.4 External units

Surfaces that cannot be put behind a wall need their own damage criteria. Solar-cell cover glass is cratered by particles of tens of micrometres; the craters scatter light and darken a small area, and the cumulative loss over a mission is a fraction of a percent of power, but a particle of a few tenths of a millimetre can crack a cell or sever an interconnect, which is a string loss. Optical apertures collect pits and a fine spray of ejecta that raise scattered light; on EOSAT-1 the imager looks at nadir, the face that sees no debris in the directional model and the smallest meteoroid flux, which is a favourable accident of the attitude. Patch antennas and their radomes tolerate craters well. Exposed harness and MLI are perforated routinely and are usually accepted with no consequence beyond a local degradation of insulation. Each of these needs a damage threshold, a flux above it and an expected number, and the decision is whether the expected number of disabling events is acceptable.

---

## 15.6 Worked example: EOSAT-1 MMOD risk

### 15.6.1 Inputs

- Geometry (`geometry.yaml`): body 0.100 × 0.226 × 0.366 m; face areas +X/−X 0.0827 m², ±Y 0.0366 m², ±Z 0.0226 m²; NOMINAL attitude with +X near the velocity and −Z at nadir; two wings of two panels each, 209 × 342 mm per panel, 0.143 m² per wing, Sun-tracking about Y.
- Orbit: 505.8 km mean geodetic altitude, 97.39° inclination; exposure two years (the active phase in `prop.yaml`), evaluated for 2027.
- Meteoroids: Grün flux with focusing and per-face Earth shielding (§15.1, §15.4.3); 20 km/s; 1.0 g/cm³ for the sizes that perforate.
- Debris: NASA-90 with $S$ = 139.3 sfu (13-month mean F10.7 observed from August 2025 to August 2026, GFZ file); 10 km/s; 2.8 g/cm³; horizontal arrival within ±90° of ram.
- Wall: aluminium 6061-T6, thicknesses 0.5 to 4 mm. EOSAT1_EXTENSIONS X-1 fixes 2.5 mm aluminium-equivalent shielding around the avionics for dose, made up of wall plus internal boards; Chapter 6 derives 1.88 mm aluminium-equivalent for the ±X panels from the configured node masses, below the X-1 value (finding D3-DR-02), and EOSAT1_EXTENSIONS describes 1 to 1.5 mm panels. The example therefore shows the result as a function of thickness and reads it at 1.5 mm, at Chapter 6's 1.88 mm and at 2.5 mm (X-1) `[EXTENSION X-1]`.

### 15.6.2 Method

For each face and each arrival direction, compute the critical diameter with the normal velocity component, look up the cumulative flux above it, multiply by the face factor, the area and the exposure, and sum over directions and faces. Sum debris and meteoroid contributions; take $P_\mathrm{NP} = e^{-N}$.

### 15.6.3 Results

Table 15.2 gives the expected perforations and the probability of no perforation for each wall thickness.

**Table 15.2** — Expected perforations of the EOSAT-1 body wall over two years and probability of no perforation.

| Wall (mm) | Expected perforations | $P_\mathrm{NP}$ |
|---|---|---|
| 0.5 | 1.103 | 0.332 |
| 1.0 | 0.185 | 0.831 |
| 1.5 | 0.0644 | 0.938 |
| 1.88 | 0.0360 | 0.965 |
| 2.0 | 0.0308 | 0.970 |
| 2.5 | 0.0174 | 0.983 |
| 3.0 | 0.0110 | 0.989 |
| 4.0 | 0.0054 | 0.995 |

*[Source: computed, `analysis/ch15_mmod.py`; NUMBERS_ch15.]*

At 1.5 mm, debris causes 78 % of the expected perforations and the ram face takes 61 % of the total (0.0347 debris and 0.0043 meteoroid perforations against 0.0043 meteoroid perforations on the wake face). At Chapter 6's 1.88 mm the expected number is 0.0360 and the PNP 0.965. The wall thickness that gives $P_\mathrm{NP}$ = 0.99 over two years is 3.11 mm. Thickening only the ram face from 1.5 to 2.5 mm raises the whole-body PNP from 0.938 to 0.964 for 0.22 kg of added aluminium; a full 2.5 mm skin over the whole envelope would weigh 1.92 kg. Figure 15.2 shows the expected perforations on each face and Figure 15.3 the probability of no perforation against wall thickness.

![Figure 15.1](figures/out/fig_d3_15_1_flux.png)

**Figure 15.1** — Cumulative flux against particle diameter at EOSAT-1's orbit in 2027: NASA-90 debris per square metre of stream-normal area and Grün meteoroids per square metre of plate with focusing and mean Earth shielding, with the normal-incidence perforation diameters of 1.5 mm and 2.5 mm aluminium walls. The steps in the meteoroid curve are where the assumed particle density changes.

*[Source: computed, `figures/scripts/fig_d3_15_1_flux.py` from `analysis/ch15_mmod.py`; models SPENVIS-METDEB.]*

![Figure 15.2](figures/out/fig_d3_15_2_faces.png)

**Figure 15.2** — Expected perforations of a 1.5 mm aluminium wall per face over two years, debris and meteoroids. The ram face dominates because debris arrives from the forward hemisphere; the nadir face is shielded by Earth from meteoroids and sees no debris.

*[Source: computed, `figures/scripts/fig_d3_15_2_faces.py`.]*

![Figure 15.3](figures/out/fig_d3_15_3_png.png)

**Figure 15.3** — Probability of no perforation of the EOSAT-1 body over two years against aluminium wall thickness, with the 0.99 line.

*[Source: computed, `figures/scripts/fig_d3_15_3_png.py`.]*

**Wings.** The two wings, counted on both sides, collect 9.84 impacts by particles larger than 0.1 mm in two years (2.90 debris, 6.93 meteoroids) and 0.011 impacts by particles larger than 1 mm. A 0.1 mm particle craters a cell or its cover glass and can sever a grid finger; a 1 mm particle can break a cell or an interconnect and lose a string. The expected loss of strings is small, and the array design (S3) should be checked for the loss of one string without loss of the mission.

**Whole-spacecraft impact probabilities.** The spacecraft's mean debris-collecting area (faces and wings, weighted by their factors) is 0.192 m². Over two years the probability of being struck by debris of at least 1 mm is 0.0151, of at least 1 cm 6.6 × 10⁻⁵ and of at least 10 cm 7.3 × 10⁻⁶.

### 15.6.4 Sanity checks

- **Population count.** If the 1.2 million objects larger than 1 cm [ESA-SER2025] were spread uniformly through the shell from 200 to 2 000 km and met the spacecraft at 10 km/s, the stream-normal flux would be 2.98 × 10⁻⁴ m⁻² yr⁻¹; NASA-90 gives 1.71 × 10⁻⁴ at 1 cm. The two agree within a factor of 1.74, with the uniform-shell estimate higher, consistent with NASA-90 underestimating today's population. An ORDEM 3.x run would be expected to raise the debris result by a factor of this order.
- **Limiting cases.** The wake face gets no debris and the nadir face 11.5 % of the zenith meteoroid flux, as the geometry requires; the sphere-average shielding factor reproduces the closed form to six digits.
- **Ballistic limit.** The implementation reproduces the handbook's $t/d$ ≈ 3 perforation threshold for glass at 5.9 km/s ($t/d$ = 3.2).
- **Scaling.** Perforations fall roughly as $t^{-2.4}$: from 1.5 to 3.0 mm the computed number falls by a factor of 5.9, against 2^2.4 = 5.3.
- **Velocity range.** The mean debris speed of 10 km/s lies above the handbook's 8 km/s validation limit for the Cour-Palais equation; the extrapolation is common practice for screening, and ORDEM's speed distribution would place part of the flux below 8 km/s.

### 15.6.5 Reading the result

A perforation of EOSAT-1's wall does not by itself end the mission. A 0.4 mm particle that passes through a 1.5 mm panel leaves a small debris spray that may hit a board, a harness or nothing. The PNP of 0.938 is therefore a conservative screening figure for mission loss, and a full assessment would go one step further: identify the critical units behind each face (the OBC stack, the battery, the propulsion tank and the imager), compute the perforation probability of their own enclosures, and combine it with the probability that a perforation disables them. That analysis needs ORDEM or MASTER directional fluxes and the internal layout (S1), and it belongs at CDR.

The propulsion module deserves particular attention. A perforated tank releases propellant and could fragment, creating debris; the IADC guidelines ask that the probability of accidental break-up be minimised [IADC-2025]. The tank sits inside the body, and its own wall adds to the panel's protection, so the risk is lower than the panel figure, but the analysis should show it.

### 15.6.6 Design-review finding

**D3-DR-14: the small-debris collision probability is above ISED's 0.01 limit if "small debris" is read down to 1 mm.** ISED D6 limits the probability of collision with debris smaller than 10 cm to 0.01 over the operational life [ISED-SMSE-009-26], without stating a lower size in the text read for this chapter. On the NASA-90 screening flux, EOSAT-1's probability of being struck by debris of 1 mm or larger in its two-year active phase is 0.0151, and NASA-90 likely underestimates the present population. Options: (a) obtain ISED's interpretation of the lower size bound and the accepted tool (DAS, DRAMA or MASTER, per D7), then run that tool for the EOSAT-1 orbit; (b) if the bound is 1 mm, reduce the debris-facing area (feather the wings edge-on to the flow when not generating power, which removes most of the wings' 0.116 m² share of the 0.192 m²) or argue that impacts below a damage threshold are not collisions in the decision's sense; (c) treat the result as information for L1 and L2 without design change. Recommendation: (a) before PDR. Owner: L1 for the licensing interpretation, L2 for the assessment, S5 for any attitude change.

### 15.6.7 Requirements written from the analysis

- The MMOD environment for design shall be ORDEM 3.x or MASTER-8 for the EOSAT-1 orbit and epoch, with the analytic models of this chapter permitted for screening only.
- The probability of no perforation of the enclosures of the OBC, battery and propellant tank over the active phase shall be at least 0.99, verified by analysis.
- The solar array shall tolerate the loss of one string by MMOD impact without loss of the mission.

---

## 15.7 Small debris and the conjunction process

The size spectrum splits the debris problem in three. Objects larger than about 10 cm are catalogued; their conjunctions with EOSAT-1 are screened by surveillance services and avoided by manoeuvre when the collision probability exceeds a threshold, which is the process O3 and O1 (Chapter 9, *Flight Dynamics Operations*) describe and for which `prop.yaml` reserves 0.6 m/s for six avoidance manoeuvres. Objects smaller than about 1 mm are survived by design and cost nothing but surface degradation. Between them lies the band from about 1 mm to 10 cm: too small to track, large enough to disable a spacecraft. Its risk can be reduced only by flying less area, flying lower or shielding.

EOSAT-1's numbers make the point. Its probability of a 10 cm or larger collision over two years is 7.3 × 10⁻⁶ before any avoidance, and avoidance can reduce that further. Its probability of being struck by something between 1 mm and 10 cm is about 0.015, two thousand times larger, and no manoeuvre can touch it. The orbit choice matters more than any manoeuvre: NASA-90 gives 1.87 times the debris flux at 800 km as at 506 km for the particles that perforate a 1.5 mm wall, and the newer population models show a larger difference because the 700–1 000 km band holds the densest debris.

---

## 15.8 Summary

Meteoroids arrive isotropically at about 20 km/s with low density; debris arrives in the horizontal plane from the forward hemisphere at about 10 km/s and dominates the risk to a spacecraft in EOSAT-1's orbit. A 1.5 mm aluminium panel is perforated by particles of about 0.37 mm, and over two years the EOSAT-1 body expects 0.064 such perforations, a probability of no perforation of 0.938, with 61 % of the risk on the ram face; 3.1 mm would be needed for 0.99. The wings collect about ten craters larger than 0.1 mm. The analytic models used are screening tools, and the cross-check against the ESA population count suggests the debris flux is underestimated by a factor of order two; ORDEM or MASTER must be run for the project. One finding goes to the design review: the probability of a small-debris collision exceeds ISED's 0.01 if small debris is read down to 1 mm.

---

## Problems

**15.1** Using the chapter's models, how many impacts by particles larger than 0.1 mm should the two EOSAT-1 wings expect over two years, and what fraction are meteoroids?

**15.2** What aluminium wall thickness gives a probability of no perforation of 0.99 for the EOSAT-1 body over two years?

**15.3** At 1.5 mm, compare the expected perforations of the ram and wake faces by debris and by meteoroids. Why does the ram face dominate for debris but not for meteoroids?

**15.4** Using NASA-90, by what factor does the debris flux above the 1.5 mm perforation size change between 506 km and 800 km (same inclination, $S$ and epoch)? By what factor does the meteoroid flux change? Why might the newer models give a larger debris ratio?

**15.5** What are EOSAT-1's probabilities over two years of being struck by debris of 1 cm or larger and of 10 cm or larger? Explain why the first cannot be reduced by collision-avoidance manoeuvres.

**15.6** Find the critical debris diameter for perforating a 1.0 mm aluminium 6061-T6 wall at normal incidence and 10 km/s.

**15.7** What is EOSAT-1's probability over two years of being struck by debris of 1 mm or larger, and how does it compare with ISED's 0.01 small-debris limit?

**Answers.** 15.1 9.84 impacts (2.90 debris, 6.93 meteoroids); 70 % meteoroids. 15.2 3.11 mm. 15.3 Ram: 0.0347 debris, 0.0043 meteoroids; wake: 0 debris, 0.0043 meteoroids; debris arrives from the forward hemisphere in the horizontal plane, meteoroids isotropically. 15.4 1.87 for debris; 1.05 for meteoroids; NASA-90 predates the fragmentations that raised the population in the 700–1 000 km band. 15.5 6.6 × 10⁻⁵ and 7.3 × 10⁻⁶; objects of 1–10 cm are not catalogued, so there is no conjunction warning to act on. 15.6 0.254 mm. 15.7 0.0151; 1.5 times the limit if the limit applies down to 1 mm.

*[Source: `analysis/ch15_problems.py`, NUMBERS_ch15 rows P15.1–P15.7.]*

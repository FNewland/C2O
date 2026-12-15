# Chapter 6 — Total Ionising Dose, Dose–Depth and Shielding

> **Recommended background.** ECSS-E-ST-10-12C clauses 5 (radiation design margin), 6 (radiation shielding) and 7 (total ionising dose); ECSS-E-ST-10-04C Rev.1 clause 9.2 (energetic particle models) and Annexes B.1 and B.6; ECSS-Q-ST-60-15C Rev.1 for the hardness-assurance process that consumes the result. This chapter uses the stopping powers and the range–energy method of Chapter 5 and the trapped and solar particle environments of Chapters 3 and 4. Its result feeds the radiation hardness assurance flow of Chapter 8, the parts programme of D4, *Product Assurance and Reliability*, and the onboard-computer design of S6, *Onboard Computers and FPGAs*.

Total ionising dose is the slowest of the radiation effects and the easiest to predict. Charge builds up in the oxides of every transistor on board, a little with each orbit, until thresholds have shifted, leakage currents have grown or gain has fallen far enough that a circuit stops meeting its specification. Because the damage is cumulative and the environment models are long-term averages, a TID analysis can be done early, refined as the design matures and closed with a margin that the project, the parts engineer and the customer all agree on. It is also the analysis most often done badly on small spacecraft: a single number from a generic table, quoted without its orbit, shielding geometry, model or confidence level, and compared with a part rating whose test conditions nobody checked.

This chapter builds the analysis properly for EOSAT-1. It begins with what ionising dose does inside a device and how parts are rated, then derives the dose–depth curve for the three geometries ECSS-E-ST-10-12 recognises, computes EOSAT-1's curve from AP-8, AE-8 and the ESP solar-proton model, and carries out a sector analysis of the spacecraft from the onboard computer's point of view. The result is compared with the radiation design margin policy of ECSS-E-ST-10-12 clause 5, the shielding options are costed, and the dose budget is turned into a parts requirement. The analysis exposes a finding: the configured spacecraft does not provide the 2.5 mm minimum shielding that EOSAT1_EXTENSIONS X-1 assumes, and the chapter presents it as a design-review item with its options.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain the TID mechanisms in MOS and bipolar devices (oxide-trapped charge, interface traps, enhanced low-dose-rate sensitivity) and how parts are rated and tested
2. Compute a dose–depth curve for a LEO mission from trapped and solar spectra in solid-sphere and slab geometries, and explain each component's shape
3. Perform a sector analysis on a simplified spacecraft geometry and find the dose at a named unit
4. Apply the ECSS radiation design margin policy and decide where wall thickening, unit enclosures or spot shielding pay
5. Report a TID result with its model, confidence level, mission duration and geometry assumptions, in a form that can enter the environment specification

---

## 6.1 TID effects in devices

### 6.1.1 Charge in oxides

When ionising radiation crosses the silicon dioxide of a MOS transistor's gate or of the field oxide that isolates neighbouring transistors, it creates electron–hole pairs. Some recombine at once. In the oxide's electric field, the electrons that escape recombination are swept out within picoseconds, because their mobility in SiO₂ is high. Holes move far more slowly, by hopping between localised states, and a fraction of them are captured at defect sites near the silicon–oxide interface, where they form a layer of fixed positive charge: **oxide-trapped charge**. At the same time, hydrogen released in the oxide drifts to the interface and creates electrically active states there: **interface traps**, whose charge depends on the surface potential.

The two contributions shift the threshold voltage of a transistor in different ways. Oxide-trapped charge is positive and shifts the threshold of n-channel devices negatively, towards turn-on, and of p-channel devices further negative, towards turn-off. Interface traps are negative in n-channel devices biased into inversion and add a positive shift. Oxide-trapped charge builds up quickly and anneals over time at room temperature; interface traps build more slowly and anneal little. The net behaviour of a part therefore depends on dose rate, bias and temperature, and ECSS-E-ST-10-12 clause 7.6 asks that component test data be taken under conditions equivalent to, or more severe than, the application.

The visible consequences are those of ECSS-E-ST-10-12 Table 7-1: threshold shifts, lower drive current and slower switching in CMOS logic; leakage currents through field oxides that raise supply current, sometimes by orders of magnitude, in commercial parts with thick isolation oxides; offset and bias-current changes in analogue circuits; and dark-current increase in imagers. Modern deep-submicron CMOS gates are so thin that charge trapped in them is small, and the dominant TID failure of a commercial digital part is usually leakage through its isolation oxide.

### 6.1.2 Bipolar devices and ELDRS

Bipolar transistors suffer TID through the oxides that passivate their surfaces. Trapped charge and interface traps over the base region increase surface recombination, which raises the base current and lowers the current gain $h_{FE}$, particularly at low collector currents. Linear bipolar circuits (voltage regulators, comparators, operational amplifiers, references) are the most sensitive class in a typical small-spacecraft power and interface design.

Many bipolar linear circuits degrade more per unit dose when the dose arrives slowly than when it arrives quickly. This **enhanced low-dose-rate sensitivity (ELDRS)** matters because ground tests are usually run at high dose rates to finish in hours, while the space environment delivers dose over years. ECSS-E-ST-10-12 clause 7.6 calls out the effect, noting that some bipolar devices show greater sensitivity at lower dose rates while MOS devices tend to show less damage when exposure is spread over longer times. A bipolar regulator qualified at a high dose rate may therefore fail in orbit below its rated dose, so parts engineers either test such devices at low dose rate or apply an additional margin.

### 6.1.3 How parts are rated

A part's TID rating is the dose at which it was shown to remain within a stated set of parameter limits in a specific test: a gamma source (usually ⁶⁰Co) at a stated dose rate, under bias, with measurements at stated intervals, often followed by an anneal. ECSS-E-ST-10-12 clause 5.5.1a lists the uncertainties such data carry: beam dosimetry, differences between test and application circuits, part-to-part and lot-to-lot variation, and (for low-energy protons below 30 MeV) the effect of packaging on the beam. It notes that ⁶⁰Co dosimetry is typically better than ±10 per cent, while accelerator beam intensities without contemporaneous characterisation should be assumed no better than ±30 per cent.

For the radiation analyst the consequence is that a rating belongs to a test and its conditions, and it transfers to a flight part only as far as those conditions match the application. Radiation-hardened parts, such as the Frontgrade Gaisler GR712RC processor named for EOSAT-1's onboard computer `[EXTENSION X-2]`, are rated by their manufacturer to a stated total dose (300 krad(Si) for the GR712RC [GR712RC]); commercial parts are usually unrated, and their tolerance comes from published test reports on the same part type, from heritage, or from the project's own lot tests. The NASA small-spacecraft state-of-the-art report notes that vendor-reported TID values for CubeSat avionics in its survey tables have not been independently verified [NASA-SOA-AV]. Chapter 8 places the TID requirement inside the full radiation hardness assurance flow of ECSS-Q-ST-60-15.

*[Source: ECSS-E-ST-10-12 cl. 5.5.1, 7.4, 7.6 and Table 7-1; GR712RC; NASA-SOA-AV §8.2.1]*

## 6.2 Dose–depth curves

### 6.2.1 Geometries

A **dose–depth curve** gives the dose in a small silicon sample as a function of the thickness of aluminium shielding around it, for a stated mission environment and duration. It is the main product of a TID environment analysis and the input to every shielding calculation that follows. ECSS-E-ST-10-12 Table 6-2 recognises four shielding geometries, each with an isotropic incident flux:

- **Finite slab**, irradiated from both sides over 2π each: used for spot shielding on a component and for components near two thin opposing walls.
- **Semi-infinite slab**, irradiated over 2π from one side, the other side fully shielded: a component near the surface of a large spacecraft.
- **Solid sphere**, a sample at the centre of a uniform sphere irradiated over 4π: the most common geometry, and the one used for the dose–depth curve of a sector analysis.
- **Spherical shell**, a sample inside a shell of given inner radius: components in a large cavity.

The solid sphere is the natural starting point because every direction sees the same thickness $x$. With the range–energy method of Chapter 5, the dose at the centre is

$$D_{sph}(x) = 1.602\times10^{-8}\int \frac{d\Phi}{dE}(E)\,S_{Si}\big(E'(E,x)\big)\,dE$$

where $d\Phi/dE$ is the omnidirectional differential fluence and $E'$ the residual energy. The other geometries follow by integration over directions. For an isotropic flux, the omnidirectional fluence is shared equally among equal solid angles, and a particle arriving at polar angle $\theta$ to the normal of a slab of thickness $x$ crosses $x/\cos\theta$. For a semi-infinite slab only the 2π hemisphere facing the open side contributes. The fraction of the omnidirectional fluence arriving between $\mu$ and $\mu + d\mu$ (with $\mu = \cos\theta$) from that hemisphere is $d\mu/2$, and each such particle crosses $x/\mu$, so

$$D_{slab}(x) = \frac{1}{2}\int_0^1 D_{sph}\!\left(\frac{x}{\mu}\right)d\mu$$

which is the solid-sphere dose for path $x/\mu$, averaged over $\mu$ and halved because half the sky is blocked. A finite slab with thin walls on both sides is twice the semi-infinite value. Limiting cases check the formula: at $x \to 0$ the slab dose is half the sphere dose, as it must be when half the sky is open and unshielded; and because $D_{sph}$ falls with depth and $x/\mu \ge x$, the slab dose at any $x > 0$ is less than half the sphere dose at the same $x$.

### 6.2.2 The SHIELDOSE approach and its open re-implementation

The standard engineering tool for dose–depth curves is SHIELDOSE-2, which ECSS-E-ST-10-12 clause 7.5.2b names as an example of the tabulation method. It stores, for each geometry, the dose behind aluminium per unit incident fluence as a function of energy, precomputed by Monte Carlo transport of electrons, bremsstrahlung and protons; the dose for a spectrum is a weighted sum. SPENVIS and OMERE both implement it [SPENVIS; OMERE], and Appendix C of this book uses runs of those tools as the validation benchmark for the C2O radiation tool.

This chapter uses an open re-implementation of the same idea with simpler physics, written so that a student can read every line (`analysis/ch06_dose_depth.py`). Its assumptions are stated once here and carried with every number:

- **Protons**: straight-ahead CSDA transport through aluminium with NIST PSTAR ranges, dose in silicon from the residual-energy stopping power, nuclear attenuation neglected (a few per cent conservative, Chapter 5 §5.3).
- **Electrons**: straight-ahead CSDA transport with NIST ESTAR ranges. This ignores multiple scattering and so overstates electron penetration (Chapter 5 §5.2.3). The primary-electron dose is therefore an upper bound, and at depths approaching the electron range it can be high by a large factor.
- **Bremsstrahlung**: the energy radiated in the shield by each electron, $E\,Y(E) - E'\,Y(E')$ from the ESTAR radiation yield $Y$, half directed inward, converted to dose with the NIST mass energy-absorption coefficient of silicon at 0.3 MeV (0.02932 cm²/g [NIST-XRAY]) and no photon attenuation, again an upper bound.

ECSS-E-ST-10-12 clause 5.4b, NOTE 2, records that simplified sector methods for electron dose are not always worst case, citing corrective factors of about 2 (slant/solid) and 3.4 (norm/shell) against full transport in one study. The straight-ahead CSDA treatment used here errs in the other direction, which for a LEO mission at 2.5 mm is the safe side; the comparison with SHIELDOSE-2 in Appendix C quantifies by how much.

*[Source: ECSS-E-ST-10-12 cl. 5.4b, 6.2.2.1, 7.5.2 and Table 6-2; SPENVIS; OMERE; NIST-STAR; NIST-XRAY]*

### 6.2.3 The environment behind the curve

EOSAT-1's dose–depth curve combines three sources, chosen as ECSS-E-ST-10-04 clause 9.2 specifies:

- **Trapped protons**: AP-8 MIN [SAWYER1976]. ECSS-E-ST-10-04 clause 9.2.1.1d notes that, when a mission does not sit cleanly in solar minimum or maximum, a conservative analysis for all periods uses AP-8 MIN for protons and AE-8 MAX for electrons.
- **Trapped electrons**: AE-8 MAX [VETTE1991].
- **Solar protons**: the ESP statistical model (ECSS-E-ST-10-04 clause 9.2.2.2a, Annex B.6), at 95 per cent confidence for the design case and 90 per cent as a sensitivity, scaled by the orbit-averaged geomagnetic transmission.

The trapped models were run with the IRBEM library [IRBEM] along the EOSAT-1 TLE (`orbit.yaml`) for seven days at 60 s steps, which samples every longitude many times for a Sun-synchronous orbit. IRBEM's `fly_in_nasa_aeap1` routine evaluates each model with the geomagnetic field ECSS-E-ST-10-04 Table 9-1 pairs it with (Jensen–Cain 1960 for AE-8 and AP-8 MIN). Because the South Atlantic Anomaly has drifted west since those field epochs, the track longitudes were shifted 0.3° per year east from 1960 before the model call, which ECSS-E-ST-10-04 clause 9.2.1.1e NOTE gives as a first approximation to the drift: 20.0° for 2026.6. For an orbit average over all longitudes the shift changes little; for the along-track rates of Chapter 7 it places the anomaly where it is today.

The ESP model gives the probability that the solar-proton fluence above energy $E$ exceeds a value $\phi$ in $T$ years of high solar activity as a lognormal distribution (ECSS-E-ST-10-04 eq. B-10 to B-12):

$$\sigma^2 = \ln\!\left(1 + \frac{\Phi_{RV}}{T}\right), \qquad \mu = \ln(T\,\Phi_{mean}) - \frac{\sigma^2}{2}$$

with $\Phi_{mean}$ and $\Phi_{RV}$ the mean and relative variance of the one-year fluence from Table B-8. The fluence at confidence level $c$ is $\exp(\mu + \sigma z_c)$, with $z_c$ the standard normal quantile. The years of high activity follow ECSS-E-ST-10-04 Annex B.1: solar maximum activity runs from 2.5 years before to 4.5 years after the year of maximum, and for cycles after 24 the year of maximum is $2013.5 + 11(i - 24)$, giving 2024.5 for Cycle 25 and an active period from 2022.0 to 2029.0. EOSAT-1's three-year design life from 2026.64 contains 2.36 active years; its two-year active phase lies entirely inside the active period.

The geomagnetic field shields a polar orbit from solar protons except near the poles. The vertical Størmer cutoff rigidity, in the form ECSS-E-ST-10-04 eq. B-14 gives it with the constant fitted to observed cutoffs,

$$P_c \approx \frac{16}{L^2}\ \mathrm{GV}$$

was evaluated along the track with IRBEM's McIlwain $L$ (IGRF; open field lines in the polar cap treated as zero cutoff), and the transmission at each energy is the fraction of time the local cutoff lies below the proton's rigidity. Chapter 4 derives the cutoff and discusses the constant; here it is used as ECSS gives it. EOSAT-1 spends 27.7 per cent of its time at $L > 5$, which sits between the two rules of thumb of ECSS-E-ST-10-04 Annex I.4 (no cutoff for orbits spending more than half their time above $L = 5$; cutoff applied for those spending more than three-quarters below it). This chapter applies the cutoff and reports the storm-time transmission (eq. B-15) as a sensitivity.

Table 6.1 summarises the environment.

**Table 6.1** — EOSAT-1 particle environment for TID: orbit-averaged trapped fluxes and three-year fluences (AP-8 MIN, AE-8 MAX), ESP solar-proton fluence for 2.36 active years at 95 per cent confidence, and geomagnetic transmission.

| Quantity | > 1 MeV | > 10 MeV | > 30 MeV | > 100 MeV |
|---|---|---|---|---|
| AP-8 MIN orbit-average flux (cm⁻² s⁻¹) | 106 | 25.1 | 18.4 | 8.69 |
| AP-8 MIN 3-year fluence (cm⁻²) | 1.01 × 10¹⁰ | 2.38 × 10⁹ | 1.74 × 10⁹ | 8.23 × 10⁸ |
| ESP 95 % fluence, 2.36 active years (cm⁻²) | 4.59 × 10¹¹ | 7.88 × 10¹⁰ | 1.86 × 10¹⁰ | 1.83 × 10⁹ |
| Geomagnetic transmission (quiet) | 0.072 | 0.141 | 0.181 | 0.240 |
| Transmitted solar fluence (cm⁻²) | 3.3 × 10¹⁰ | 1.11 × 10¹⁰ | 3.37 × 10⁹ | 4.39 × 10⁸ |
| AE-8 MAX orbit-average flux, electrons (cm⁻² s⁻¹) | 2.47 × 10³ (> 1 MeV) | 461 (> 2 MeV) | 0.87 (> 5 MeV) | — |

*[Source: IRBEM with AP-8/AE-8 (SAWYER1976, VETTE1991); ESP per ECSS-E-ST-10-04 Annex B.6; `analysis/ch06_orbit_spectra.py`, NUMBERS_ch06 6-1 to 6-13]*

Table 6.1 shapes everything that follows. The trapped protons are almost all in the South Atlantic Anomaly: 99.8 per cent of the > 10 MeV flux falls inside a box over the South Atlantic and South America, and the spacecraft spends only 6.8 per cent of its time where that flux exceeds 1 cm⁻² s⁻¹. The trapped electrons are mostly in the outer-belt horns at high latitude, where 74.7 per cent of the > 1 MeV flux is found. And the transmitted solar-proton fluence above 10 MeV, at 95 per cent confidence, is 4.7 times the trapped fluence over the same three years, because a polar orbit spends a quarter of its time where solar protons arrive almost unhindered.

The ESP implementation was checked against the model's own tabulation (ECSS-E-ST-10-04 Table I-4): eight entries, covering > 1, > 10, > 30 and > 100 MeV at 50 to 99 per cent confidence over one to three years, agree to three significant figures.

### 6.2.4 EOSAT-1's dose–depth curve

Figure 6.1 shows the resulting curve for the three-year design life, and Table 6.2 lists selected depths.

![Figure 6.1](figures/out/fig_d3_06_1_dose_depth.png)

**Figure 6.1** — EOSAT-1 dose–depth curve in silicon for the three-year design life: trapped protons (AP-8 MIN), trapped electrons (AE-8 MAX), solar protons (ESP 95 per cent, with geomagnetic transmission) and an upper-bound bremsstrahlung estimate, for a solid aluminium sphere; the dashed curve is the semi-infinite slab total.

*[Source: `analysis/ch06_dose_depth.py`; `figures/scripts/fig_d3_06_1_dose_depth.py`]*

**Table 6.2** — EOSAT-1 solid-sphere dose in rad(Si) over the three-year design life, by source, with the semi-infinite slab total.

| Al depth (mm) | Trapped p | Trapped e | Solar p (95 %) | Brems. | Total (sphere) | Total (semi-inf. slab) |
|---|---|---|---|---|---|---|
| 1.0 | 458 | 20 202 | 3 824 | 1.7 | 24 485 | 5 198 |
| 2.5 | 296 | 4 924 | 1 599 | 2.2 | 6 821 | 1 283 |
| 5.0 | 237 | 946 | 768 | 2.4 | 1 953 | 358 |
| 10.0 | 186 | 13.7 | 340 | 2.5 | 542 | 138 |

*[Source: `analysis/ch06_dose_depth.py`, NUMBERS_ch06 6-14 to 6-17]*

Each component has a shape that the physics of Chapter 5 explains.

- **Trapped electrons** fall steeply, by a factor of about 20 between 1 and 5 mm and to almost nothing by 10 mm, because the spectrum is soft and every millimetre removes a large part of it. AE-8 gives no flux above 6 MeV here, whose CSDA range in aluminium is about 13 mm, so the electron term vanishes beyond that depth. At 1 mm electrons give 82.5 per cent of the total dose; at 5 mm, 48.4 per cent.
- **Trapped protons** fall slowly, by a factor of 2.5 between 1 and 10 mm, because the spectrum is hard; many protons cross 10 mm, and those that do deposit more energy per gram than when they entered.
- **Solar protons** sit between the two. Their spectrum is softer than the trapped protons' (Table 6.1) but extends to hundreds of MeV, and the geomagnetic transmission favours the higher energies. At 5 mm they give 39.3 per cent of the dose.
- **Bremsstrahlung**, even as an upper bound, is two to three orders of magnitude below the other components at these depths. ECSS-E-ST-10-12 clause 7.5.1c allows the analyst to conclude that a secondary contribution is negligible; for EOSAT-1 it is.

The total at 2.5 mm in the solid-sphere geometry is 6.8 krad(Si), or 2.27 krad per year. Sensitivities bound it. Over the two-year active phase instead of the three-year design life the dose is 0.710 of the three-year value, less than 2/3 would suggest only because the active phase contains a larger share of high-activity years. At 90 per cent confidence for solar protons instead of 95 per cent, it is 0.903 of the 95 per cent value.

How does this compare with published estimates? *Concurrent Spacecraft Design* Chapter 7 quotes a published dose of about 0.33 krad(Si) per year behind 5 mm of aluminium at 500 km and 89°, but the open report it came from could not be retrieved to confirm the figure, so this volume does not rely on it. Table 6.2 gives 1953 rad over three years at 5 mm, 0.65 krad per year. At that depth electrons transported straight ahead to their CSDA range account for almost half the computed dose, so the conservative electron treatment is expected to put this curve above a SHIELDOSE-2 result; Appendix C will settle the comparison with a SHIELDOSE-2 run for the same orbit.

## 6.3 Sector analysis and ray tracing

### 6.3.1 Why a sector analysis

A spacecraft is not a uniform sphere. A unit near a thin side panel sees little shielding in that direction and a great deal through the rest of the spacecraft. Using the minimum wall thickness in the solid-sphere curve, the first-order estimate ECSS-E-ST-10-12 clause 6.2.1.1a asks for, is conservative by the ratio between the dose through the thinnest wall and the dose averaged over all directions. When that first-order result threatens a part's margin, clause 6.2.1.1c asks for a sector analysis or a full transport calculation, and clause 5.6.2c makes the same demand at PDR for parts that fail their margin on the worst-case shielding.

A **sector analysis** divides the sky seen from the dose point into many directions, finds the shielding along each, and combines the solid-sphere dose–depth curve over directions:

$$D = \sum_i \frac{\Delta\Omega_i}{4\pi}\, D_{sph}(x_i)$$

where $x_i$ is the areal density along ray $i$ and $\Delta\Omega_i$ its solid angle. ECSS-E-ST-10-12 clause 6.2.3a.5 permits two pairings: the SLANT method, which measures the path along each ray and uses the solid-sphere curve, and the NORM method, which uses the thickness normal to each surface crossed with the spherical-shell curve. It requires at least 1800 rays evenly distributed over 4π (clause 6.2.3a.8), materials converted to aluminium-equivalent areal density (6.2.3a.1), and a report of the method, ray count, geometry type and results (6.2.3a.6). If high-Z materials sit close to the sensitive die, the sector method does not capture the local dose enhancement or the bremsstrahlung behind tantalum and the analysis must either show conservatism or switch to transport (6.2.3a.3–4).

### 6.3.2 Building the geometry from the configuration

A sector model needs masses and positions. EOSAT-1's configuration gives masses but no layout, so the model is built from what the configs define and an explicit layout assumption:

- **Bus**: the 6U envelope of `geometry.yaml`, 0.100 × 0.226 × 0.366 m (X × Y × Z, with +X along velocity, +Z zenith and −Z the imager face).
- **Panels**: the thermal-model node masses of `subsystems/tcs.yaml` (±X 0.42 kg, ±Y 0.19 kg, +Z 0.12 kg, −Z 0.15 kg) divided by the face areas, treated as uniform aluminium-equivalent plates. This gives 0.508 g/cm² (1.88 mm Al-equivalent) on ±X, 0.519 on ±Y, 0.531 on +Z and 0.664 g/cm² (2.46 mm) on −Z, which carries the radiator. The panels include their body-mounted cells.
- **Internal units**: homogeneous boxes with the masses of `tcs.yaml` and `prop.yaml` at positions chosen to be consistent with `geometry.yaml` (imager at the −Z end, thruster on −X at mid-height), listed in Table 6.3 as an assumption.
- **Not modelled**: the 3.2 kg structure node, the harness, the onboard computer's own boards and housing, and the deployed wings (which lie edge-on to the dose point). The model holds 5.84 kg of the 12.0 kg dry mass, under the 70 per cent at which ECSS-E-ST-10-12 clause 5.4b regards a sector model as demonstrably conservative.
- **Dose point**: the onboard-computer centroid at the bus centre `[EXTENSION X-1]`.

**Table 6.3** — Internal units of the EOSAT-1 sector model. Masses from the configuration; positions are an assumed layout `[ASSUMPTION]`.

| Unit | Mass (kg) | X range (m) | Y range (m) | Z range (m) | Mean density (g/cm³) | Source of mass |
|---|---|---|---|---|---|---|
| Imager (payload) | 1.10 | ±0.045 | ±0.050 | −0.183 to −0.083 | 1.22 | tcs.yaml |
| AOCS (wheels, magnetorquers) | 0.90 | ±0.045 | ±0.050 | −0.083 to −0.043 | 2.50 | tcs.yaml |
| Propulsion module + propellant | 1.55 | −0.050 to −0.020 | ±0.100 | ±0.050 | 2.58 | tcs.yaml, prop.yaml |
| Battery (BPX) | 0.50 | ±0.0465 | ±0.043 | 0.040 to 0.081 | 1.52 | tcs.yaml, eps.yaml |
| TT&C | 0.30 | ±0.045 | ±0.045 | 0.120 to 0.150 | 1.23 | tcs.yaml |

*[Source: `subsystems/tcs.yaml`, `subsystems/prop.yaml`, `geometry.yaml`; layout assumed; `analysis/ch06_sector.py`]*

The ray trace (`analysis/ch06_sector.py`) casts 10 000 rays from the dose point on a Fibonacci lattice, which distributes directions evenly over the sphere, finds the exit face of the bus along each ray and adds the panel's areal density divided by the cosine of the incidence angle, then adds the chord through each internal box times its density. Figure 6.2 maps the result.

![Figure 6.2](figures/out/fig_d3_06_2_sectors.png)

**Figure 6.2** — Shielding seen from the EOSAT-1 onboard computer: aluminium-equivalent areal density along 10 000 rays, plotted by azimuth (from +X towards +Y) and elevation (towards +Z). The thin regions are the ±X panels near normal incidence and the ±Y panels; the −X direction is shielded by the propulsion module and the ±Z directions by the payload, AOCS, battery and TT&C units.

*[Source: `analysis/ch06_sector.py`; `figures/scripts/fig_d3_06_2_sectors.py`]*

### 6.3.3 Result

The sector dose at the onboard computer over the three-year design life, with solar protons at 95 per cent confidence, is **2.91 krad(Si)** (2907 rad). Over the two-year active phase it is 2.07 krad(Si), and at 90 per cent solar-proton confidence 2.61 krad(Si) over three years. Checks bound the result:

- **Upper bound.** The solid-sphere dose at the minimum areal density found along any ray (0.508 g/cm²) is 10.6 krad(Si), larger than the sector result, as ECSS-E-ST-10-12 requires of a first-order estimate.
- **Ray count.** Repeating with the 1800 rays that clause 6.2.3a.8 requires as a minimum gives 2.91 krad(Si) to within 0.2 per cent.
- **Walls only.** Removing the internal units raises the dose to 6.41 krad(Si). A hand calculation with six faces (Problem 6.4), using each face's solid angle from the dose point and its normal thickness, gives 10.3 krad(Si): higher than the ray trace, because the normal thickness is the shortest path through each panel.

The dose is far from uniform over the sky. Rays with less than 2.5 mm aluminium-equivalent cover 24.7 per cent of the sphere but deliver 75.6 per cent of the dose. By exit face, +X delivers 55.9 per cent, +Y and −Y 21.1 per cent each, and −X, behind the propulsion module, only 1.5 per cent. The onboard computer sits 50 mm from the ±X panels, so those panels subtend 34.4 per cent of the sky each from the bus centre, and on +X nothing internal lies in between.

## 6.4 Margins

### 6.4.1 The radiation design margin

ECSS-E-ST-10-12 clause 5 defines the **radiation design margin (RDM)** as the ratio of the radiation level a part can tolerate to the level it is predicted to receive, and requires the customer to specify a **minimum RDM (MRDM)** for each effect (clause 5.2a). The margin covers the uncertainties clause 5.1.2 lists: the environment models, stochastic enhancements over the average environment, the shielding calculation, the test data and their relation to the parts actually flown. The standard does not fix a number; it leaves the value to the customer, informed by the criticality of the function and the type of mission. EOSAT-1's extension X-4 proposes an MRDM of 2 for COTS parts, the value this chapter applies. The radiation hardness assurance standard, ECSS-Q-ST-60-15C Rev.1, sets the TID MRDM at 1.2 (requirement 5.1r), but on different terms: the part's tolerance is a statistical value (the dose at which the one-sided tolerance limit for 90 per cent survival at 90 per cent confidence exceeds the parameter limits, requirement 5.1m), and the environment uncertainties are carried by the environment specification. A CubeSat that relies on a single published test or on heritage cannot claim the statistical tolerance, and the larger margin of X-4 stands in for it. Chapter 8 returns to this choice.

Margins can be hidden as well as explicit. Clause 5.2d says that where an element of the analysis is already worst case (an environment specified as worst case in ECSS-E-ST-10-04, for instance), its contribution to the margin need not be added again, and clause 5.4b says the same of a sector model that represents less than 70 per cent of the equipment mass. EOSAT-1's analysis has three hidden margins: the conservative AE-8 MAX / AP-8 MIN pairing, the straight-ahead electron transport, and a sector model holding 5.84 kg of 12.0 kg.

### 6.4.2 Confidence levels and model uncertainty

The trapped-particle models are long-term averages. ECSS-E-ST-10-12 clause 5.3b requires that, when AE-8 is used outside long geostationary missions or other standard models are used, the achieved RDM be shown to include the model uncertainties, which ECSS-E-ST-10-04 asks the environment specification to report. For probabilistic models such as ESP, clause 5.3d asks that the level of risk be agreed between customer and supplier and reported with the achieved RDM. EOSAT-1's result is therefore stated as "2.91 krad(Si) at the OBC, three years, AP-8 MIN / AE-8 MAX, ESP 95 per cent, sector analysis (10 000 rays, slant/solid sphere)" and never as a bare number.

The newer IRENE AE9/AP9 models replace the single average of AE-8 and AP-8 with statistical distributions and percentiles [IRENE]. Chapter 3 compares them for EOSAT-1; for TID the practical effect is that a project can choose, say, the 95th-percentile trapped-electron environment explicitly, where AE-8 MAX carries its conservatism hidden. Problem 6.6 asks what that change would mean for the margin.

### 6.4.3 Margins through the project phases

ECSS-E-ST-10-12 clause 5.6 ties the analysis to the review cycle. Before PDR, a worst-case assessment on minimum shielding is made, with no margin other than the environmental one (5.6.2a–b); parts whose margin falls short are reassessed with sector analysis, iterating in fidelity (5.6.2c–d); any that still fall short are declared non-compliant, reported to the customer and either replaced or tested (5.6.2e). Between PDR and CDR the final radiation values, with their uncertainties and conservatism, are verified against the MRDM (5.6.3a), with detailed three-dimensional analysis or a request for waiver as the routes for non-compliant parts. After CDR, open margin issues are worked through potential solutions, worst-case circuit analysis and their system implications (5.6.4).

## 6.5 Shielding design: wall, box, spot

Shielding can be added at the scale of the spacecraft, the unit or the part, and the dose–depth curve says which pays.

**Wall shielding** thickens the spacecraft structure. It protects everything inside, costs mass in proportion to the surface area, and is the least efficient option per gram for a specific part, because most of the added mass shields directions and units that do not need it. For EOSAT-1, raising every face to 2.5 mm aluminium-equivalent (option A) adds 0.43 kg and lowers the onboard-computer dose from 2.91 to 1.92 krad(Si).

**Box shielding** thickens the housing of one unit. Its area is that of the unit, so the mass is an order of magnitude smaller. An aluminium enclosure around EOSAT-1's onboard-computer board stack (96 × 90 × 60 mm, 0.0396 m² of surface) that adds 0.62 mm of aluminium, enough to bring the minimum path to 2.5 mm, weighs 0.066 kg and lowers the dose to 2.03 krad(Si) (option B, computed with the extra thickness added at normal incidence, which understates its benefit at oblique incidence).

**Spot shielding** places a small plate or a shielded package directly over a sensitive part. A tungsten plate of 0.5 mm (0.965 g/cm²) over a 20 × 20 mm part weighs 3.86 g. For a part lying just under the +X panel, the semi-infinite slab curve gives a dose reduction from 2.05 krad(Si) to 0.31 krad(Si), a factor of 6.6, if the tungsten is counted by its areal density as aluminium. That counting is the sector-method assumption, and ECSS-E-ST-10-12 clause 6.2.3a.3 flags exactly this case: high-Z material close to a die changes the electron and bremsstrahlung physics in ways the aluminium-equivalent method does not see (Chapter 5 §5.2.3). Against EOSAT-1's electron-dominated thin-wall environment, tungsten is effective per gram, but the result must be confirmed by transport or test before it is relied on.

The asymmetry of Section 5.6 decides which option pays. Around 2.5 mm, electrons dominate and every added millimetre roughly halves the electron dose; beyond 10 mm, protons dominate and added aluminium hardly helps. The dose–depth curve flattens at large depth because the proton component does, and no practical shield on a CubeSat removes it. The efficient design therefore spends its shielding mass where the curve is steep: close to the sensitive parts, on the thinnest directions, up to a few millimetres.

## 6.6 From the dose budget to a parts requirement

The TID analysis ends in a requirement that the parts programme can apply: the dose each part must tolerate, including margin. With the sector result of 2.91 krad(Si) and an MRDM of 2, any part at the onboard-computer location must be shown to tolerate 5.8 krad(Si). The proposed EOSAT-1 COTS qualification level of 20 krad(Si) `[EXTENSION X-4]` gives an achieved RDM of 6.9 at that location; a 10 krad part would achieve 3.4, a 50 krad part 17, and the GR712RC at 300 krad 103 (Figure 6.3).

![Figure 6.3](figures/out/fig_d3_06_3_margin.png)

**Figure 6.3** — Dose at the EOSAT-1 onboard computer from the sector analysis and the same dose multiplied by an RDM of 2, against part ratings of 10, 20 and 50 krad(Si). The curve joins the two-year and three-year sector results and is extended linearly beyond three years for illustration only.

*[Source: `analysis/ch06_sector.py`; `figures/scripts/fig_d3_06_3_margin.py`]*

Cautions go with the requirement. First, it holds at the onboard-computer location; a part on a board next to a ±X panel sees more, and the parts list should carry a location-specific dose or the worst-case value. Second, the rating must come from a test whose conditions bound the application: bias, temperature, dose rate (for bipolar linear parts, low dose rate or an ELDRS margin), and the parameter limits that matter in the circuit, which a worst-case circuit analysis (ECSS-Q-ST-30, cited in ECSS-E-ST-10-12 clause 5.5.2a) establishes. Third, the requirement is a floor: it covers TID only, and the same parts need the single-event and displacement-damage assessments of Chapters 7 and 8.

## 6.7 Worked example: EOSAT-1 TID at the onboard computer

**Problem.** Determine the total ionising dose at EOSAT-1's onboard computer over the three-year design life, state the achieved RDM for a 20 krad(Si) COTS part and for the GR712RC processor, and check the result against the shielding assumption of EOSAT1_EXTENSIONS X-1.

**Inputs.** Table 6.4 lists them.

**Table 6.4** — Inputs to the EOSAT-1 TID worked example.

| Input | Value | Source |
|---|---|---|
| Orbit | TLE epoch 2026-08-20, 97.39°, 15.24 rev/day, nominal 513 km | `orbit.yaml` |
| Design life; active phase | 3 years; 2 years | `subsystems/eps.yaml`; `subsystems/prop.yaml`; series baseline |
| Trapped models | AP-8 MIN, AE-8 MAX via IRBEM, SAA drift correction 20.0° | ECSS-E-ST-10-04 9.2.1; IRBEM |
| Solar protons | ESP, 95 % confidence, 2.36 active years | ECSS-E-ST-10-04 Annex B.1, B.6 |
| Geomagnetic shielding | $P_c = 16/L^2$ GV | ECSS-E-ST-10-04 eq. B-14 |
| Geometry | Bus 0.100 × 0.226 × 0.366 m; panel and unit masses; layout of Table 6.3 | `geometry.yaml`, `tcs.yaml`, `prop.yaml`; assumption |
| Dose point | OBC centroid at the bus centre | X-1 |
| MRDM | 2 | X-4; ECSS-E-ST-10-12 cl. 5.2a |
| Part ratings | 20 krad(Si) COTS; 300 krad(Si) GR712RC | X-4; GR712RC |

**Method.** (1) Compute orbit-averaged spectra and mission fluences (Table 6.1). (2) Build the solid-sphere dose–depth curve by the range–energy method (Table 6.2). (3) Ray-trace 10 000 directions from the dose point through the sector model and sum $\Delta\Omega_i/4\pi \times D_{sph}(x_i)$. (4) Divide part ratings by the sector dose.

**Results.** Table 6.5 collects them.

**Table 6.5** — Results of the EOSAT-1 TID worked example.

| Quantity | Value |
|---|---|
| Solid-sphere dose at 2.5 mm (first-order estimate) | 6.82 krad(Si) |
| Minimum areal density along any ray | 0.508 g/cm² (1.88 mm Al-eq), through ±X |
| Solid-sphere dose at the minimum (worst-case bound) | 10.6 krad(Si) |
| **Sector dose at OBC, 3 years, ESP 95 %** | **2.91 krad(Si)** |
| Sector dose, 2-year active phase | 2.07 krad(Si) |
| Required part tolerance for RDM 2 | 5.8 krad(Si) |
| Achieved RDM, 20 krad(Si) COTS part | 6.9 |
| Achieved RDM, GR712RC (300 krad(Si)) | 103 |

**Sanity checks.** The sector dose (2.91 krad) is below the solid-sphere dose at 2.5 mm (6.82 krad) and well below the bound at the minimum thickness (10.6 krad), as it must be when most directions are better shielded than the thinnest. The trapped-proton contribution at 2.5 mm, 296 rad, is reproduced by a second route, the penetrating fluence of 1.80 × 10⁹ cm⁻² times the mean residual stopping power of 10.26 MeV cm²/g, and a crude version using the stopping power at 50 MeV gives 284 rad. The annual dose at 5 mm (0.65 krad) is twice the published value carried in D1, the difference expected from the conservative electron transport (§6.2.4).

**Reading the result.** The onboard computer's TID is not a threat to any part rated at 20 krad(Si) or more, and the GR712RC is not a TID driver at all, which confirms the expectation of NUMBERS.md H6. The proposed X-4 level of 20 krad(Si) is justified with a margin of 6.9 at this location; it could be relaxed to 10 krad(Si) (RDM 3.4) only with a location-specific analysis for every board. D4, *Product Assurance and Reliability*, held its finding D4-DR-09 open until this calculation existed, on the condition that the dose behind 2.5 mm be at most 10 krad(Si). The solid-sphere value of 6.82 krad(Si) meets that condition, and a 20 krad(Si) part has a margin of 20/6.82 = 2.93 on it; what remains open is the shielding itself (D3-DR-02 below), since at the 1.88 mm minimum the solid-sphere bound is 10.6 krad(Si).

### 6.7.1 Design-review finding D3-DR-02: minimum shielding to the onboard computer below X-1

**Finding.** EOSAT1_EXTENSIONS X-1 assumes at least 2.5 mm aluminium-equivalent line-of-sight shielding to the onboard computer from every direction. With the panel masses of `subsystems/tcs.yaml`, the minimum is 1.88 mm, through the ±X panels near normal incidence; 24.7 per cent of directions see less than 2.5 mm, and they carry 75.6 per cent of the dose. The X-1 value is not met by the configured spacecraft.

**Analysis.** Section 6.3, NUMBERS_ch06 6-23 to 6-34. The finding does not threaten the TID margin: the sector dose of 2.91 krad(Si) already includes the thin directions, and a 20 krad(Si) part keeps an RDM of 6.9. It matters because other analyses use X-1 as a wall thickness: internal charging (Chapter 9) and MMOD (Chapter 15) would be optimistic if they assumed 2.5 mm on the ±X faces.

**Options.** Table 6.6 compares them.

**Table 6.6** — Options for closing finding D3-DR-02.

| Option | Mass (kg) | OBC dose, 3 yr (krad(Si)) | Effect on other analyses | Comment |
|---|---|---|---|---|
| A. Raise every face to 2.5 mm Al-eq | 0.43 | 1.92 | X-1 true everywhere | Uses more than half the 0.77 kg of unallocated mass (series baseline) |
| B. Aluminium enclosure round the OBC stack, +0.62 mm | 0.066 | 2.03 | X-1 true for the OBC only | Small; standard practice for avionics boxes |
| C. Accept; restate X-1 as 1.9 mm Al-eq minimum, with the sector analysis as the TID basis | 0 | 2.91 | Chapters 9 and 15 use 1.9 mm for ±X | No hardware change; RDM 6.9 for 20 krad parts |

**Recommendation for the review.** Option C for the TID case, since the margin is ample, combined with option B if the internal-charging analysis of Chapter 9 shows that the extra 0.62 mm is needed for the onboard computer. Option A is not justified by TID. The decision belongs to the editor and the structures volume (S1), which owns panel thicknesses.

## 6.8 Verification

The TID result is verified by analysis, and the analysis is itself checked in four ways.

1. **Benchmark of the model implementation.** The ESP fluences reproduce ECSS-E-ST-10-04 Table I-4 to three significant figures (eight entries). The stopping-power layer reproduces the NIST tables (Chapter 5 §5.7).
2. **Second routes inside the calculation.** The proton dose at 2.5 mm by two routes (296 and 284 rad); the slab–sphere relation and its limiting cases; the sector dose against its upper bound (2.91 against 10.6 krad); the ray-count convergence (0.2 per cent); and the six-face hand estimate (10.3 krad, walls only, against 6.41 krad by ray trace).
3. **External benchmark (to complete).** A SPENVIS run for the same TLE with AP-8 MIN, AE-8 MAX and SHIELDOSE-2 solid-sphere dose at 1, 2.5, 5 and 10 mm, and an OMERE run as a second route, with the target agreement stated in TOOLS.md (integral fluxes within 10 per cent, dose within 25 per cent). The inputs and outputs will be committed as a test fixture and reported in Appendix C. Until then, the electron term is known to be conservative and the comparison with the published 500 km value (factor 2 at 5 mm) is consistent with that.
4. **Review.** The environment specification line (Problem 6.8) and the sector model's layout assumption go to the PDR radiation review, where the structures and avionics teams confirm or correct the unit positions.

Verification of the hardware against the requirement is by the part-level evidence of Chapter 8: test reports or heritage showing each part tolerates 5.8 krad(Si) at the onboard computer (or its location-specific value), with ELDRS covered for bipolar linear parts. No spacecraft-level radiation test is planned or needed.

## 6.9 Summary

Ionising dose traps positive charge in oxides and creates interface traps, shifting thresholds and raising leakage in MOS parts and lowering gain in bipolar parts, some of which degrade more at the low dose rates of space. A part's TID rating is a test result with conditions attached. The dose–depth curve, computed here by the range–energy method in solid-sphere and slab geometries, shows the steep fall of the soft trapped-electron component and the flat tail of the hard proton components; at 2.5 mm EOSAT-1's three-year solid-sphere dose is 6.82 krad(Si), electron-dominated and conservative by construction. A sector analysis of the configured spacecraft from the onboard computer gives 2.91 krad(Si), so a part needs 5.8 krad(Si) at an RDM of 2, and the proposed 20 krad(Si) COTS level achieves an RDM of 6.9.

The analysis also found that the configured panels give only 1.88 mm aluminium-equivalent on the ±X faces, below the 2.5 mm minimum assumed in X-1 (finding D3-DR-02). The TID margin is unaffected; the options for the review are a 0.066 kg enclosure, a 0.43 kg wall increase, or restating X-1, and the choice depends on the internal-charging result of Chapter 9. The SHIELDOSE-2 benchmark of Appendix C remains to be run.

## Problems

**6.1** From Table 6.2, compute the share of the solid-sphere dose due to trapped electrons, trapped protons and solar protons at 1 mm and at 5 mm of aluminium. Explain the change in terms of the spectra of Table 6.1.

**6.2** A COTS voltage regulator sits directly under the +X panel of EOSAT-1 (0.508 g/cm²), which may be treated as a semi-infinite slab. Using the slab column of the dose–depth calculation, estimate its three-year dose. A 0.5 mm tungsten plate (0.965 g/cm²) is added over its 20 × 20 mm footprint. Estimate the new dose by the aluminium-equivalent method, the dose-reduction factor and the plate's mass, and state what the estimate misses.

**6.3** By what factor does the onboard-computer sector dose change if (a) the mission is limited to the two-year active phase, (b) the solar-proton confidence level is lowered from 95 to 90 per cent? Explain why (a) is not 2/3.

**6.4** Carry out a six-face sector analysis by hand. Compute the solid angle each face of the 0.100 × 0.226 × 0.366 m bus subtends from its centre (use the formula for a rectangle seen on-axis, $\Omega = 4\arcsin\big(ab/\sqrt{(a^2+4d^2)(b^2+4d^2)}\big)$), assign each face its normal areal density from §6.3.2, and sum the solid-sphere doses. Compare with the walls-only ray trace (6.41 krad(Si)) and explain the difference.

**6.5** What RDM does a part rated at 20 krad(Si) achieve at the onboard computer over three years? Over two years? Which RDM should be reported, and why?

**6.6** Explain in words how replacing AP-8 MIN and AE-8 MAX by the AP9 and AE9 95th-percentile environments would change the analysis, which hidden margin it would remove, and what ECSS-E-ST-10-12 clause 5.3 would then ask the project to report.

**6.7** Explain ELDRS and why a bipolar linear regulator qualified at a high dose rate receives an extra margin or a low-dose-rate test. Which part types on EOSAT-1's power and interface boards would you check first?

**6.8** Write the TID line of the EOSAT-1 environment specification, giving the value at the onboard computer, the models, the confidence level, the mission duration, the geometry method and the required part tolerance.

## Answers

**6.1** At 1 mm: electrons 82.5 %, trapped protons 1.9 %, solar protons 15.6 %. At 5 mm: 48.4 %, 12.1 %, 39.3 %. The soft electron spectrum is removed quickly by added aluminium; the harder proton spectra are not.

**6.2** 2.05 krad(Si) without the plate; 0.31 krad(Si) with it; factor 6.6; 3.86 g. The aluminium-equivalent method ignores the different electron scattering and bremsstrahlung production in tungsten and dose enhancement near high-Z material (ECSS-E-ST-10-12 cl. 6.2.3a.3); confirm by transport or test.

**6.3** (a) 2.07/2.91 = 0.712; (b) 2.61/2.91 = 0.899. Trapped doses scale with time (2/3), but the ESP fluence scales with active years, of which the two-year phase has 2.00 and the three-year life only 2.36, and its lognormal spread narrows with duration.

**6.4** Solid-angle fractions 0.344 for each ±X face, 0.112 for each ±Y face, 0.044 for each ±Z face (sum 1.000). Sum of doses 10.3 krad(Si), against 6.41 krad(Si) by ray trace: the normal thickness is the shortest path through each panel, so the hand method underestimates the shielding and overestimates the dose.

**6.5** 6.9 over three years (20/2.91); 9.7 over two years (20/2.07). Report the three-year value: the series baseline sizes at end of the 3-year design life, and the design must survive an extended mission.

**6.6** AE9/AP9 give the trapped environment as a statistical distribution, so the project chooses a percentile explicitly; the hidden conservatism of the AE-8 MAX / AP-8 MIN pairing disappears and becomes a stated confidence level. Clause 5.3d then requires the agreed level of risk to be reported alongside the achieved RDM, and 5.3b requires the model uncertainties to be shown as included.

**6.7** Some bipolar linear circuits degrade more per unit dose at low dose rate, so a high-dose-rate test overstates their tolerance. Check linear regulators, voltage references, comparators and operational amplifiers on the EPS and interface boards first.

**6.8** Example: "TID at the OBC location: 2.91 krad(Si) over the 3-year design life from 2026-08-20, AP-8 MIN and AE-8 MAX (IRBEM, SAA drift 0.3°/yr), ESP solar protons at 95 % confidence (2.36 active years) with Størmer transmission; sector analysis, 10 000 rays, slant/solid-sphere, range–energy transport (electron term conservative). Parts at this location shall tolerate ≥ 5.8 krad(Si) (MRDM 2); COTS qualification level 20 krad(Si) (X-4)."

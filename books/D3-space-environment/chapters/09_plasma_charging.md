# Chapter 9 — Plasma and Spacecraft Charging

> **Recommended background.** Chapter 2 (the magnetosphere, McIlwain L and the auroral oval), Chapter 3 (the trapped electron belts and AE-8) and Chapter 5 (electron ranges in aluminium). Open references used throughout: NASA-HDBK-4006A, *Low Earth Orbit Spacecraft Charging Design Handbook*; NASA-STD-4005A, *Low Earth Orbit Spacecraft Charging Design Standard*; NASA-HDBK-4002B, *Mitigating In-Space Charging Effects*; ECSS-E-ST-20-06C Rev.1, *Spacecraft charging*, and its handbook ECSS-E-HB-20-06A.

A spacecraft in low Earth orbit flies through a thin, electrically neutral gas of ions and electrons. Every surface it presents to that gas collects charged particles, and the body settles at whatever electric potential makes the collected currents cancel. For most of an orbit that potential is a fraction of a volt and nobody notices. A solar array with exposed conductors at tens or hundreds of volts drags part of the spacecraft far negative of the plasma, which can start arcs on the array. A polar orbit crosses the auroral ovals, where kilo-electronvolt electrons rain down and can charge an unlit spacecraft to hundreds or thousands of volts. And energetic electrons from the radiation belts pass through the walls and lodge inside insulators, building fields that eventually break down inside the box.

This chapter treats all three for EOSAT-1. It begins with the plasma itself, using the International Reference Ionosphere along the real orbit, then derives the current balance that sets floating potential and applies it first to a bare conducting body and then to a body with a negatively grounded array. It turns next to the auroral environment and to internal charging, where the trapped electron fluxes of Chapter 3 meet the shielding of Chapter 6. It closes with the design rules and verification methods of the NASA and ECSS documents and works the EOSAT-1 case end to end.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the LEO ionospheric plasma along a polar orbit (density, temperature, Debye length) and the auroral electron environment at EOSAT-1's latitudes.
2. Compute the floating potential of a conducting body and of a structure with a negatively grounded solar array from current balance, and check the result against a limiting case.
3. Assess auroral surface charging exposure for a polar LEO mission and screen internal (deep dielectric) charging against the NASA-HDBK-4002B guideline.
4. Apply the grounding, conductivity and array-voltage rules of NASA-STD-4005A, NASA-HDBK-4002B and ECSS-E-ST-20-06 to a CubeSat and state how each is verified.

---

## 9.1 The LEO plasma

### 9.1.1 Where the plasma comes from

Solar extreme-ultraviolet radiation ionises the upper atmosphere on the dayside. Above about 150 km the recombination time is long enough that the ions survive into the night, and the result is the ionosphere: the E layer near 110 km, the F1 layer on the dayside near 200 km, and the F2 layer whose peak sits between about 250 and 400 km. EOSAT-1 flies above the F2 peak, on its topside, where the dominant ion is O⁺, the density falls off with height and the plasma is hotter than the neutral gas it is embedded in.

NASA-HDBK-4006A summarises the engineering values. The F2 peak density is about 10⁶ cm⁻³ at noon and about 10⁵ cm⁻³ at midnight, and the electron and ion thermal energies lie between 0.1 and 0.2 eV (1 200 to 2 400 K) up to the F2 peak [NASA-HDBK-4006]. Densities on the topside are lower and vary by more than two orders of magnitude around a polar orbit, because the orbit crosses the dayside equatorial anomaly, the night side and both high-latitude regions in each revolution.

*[Source: NASA-HDBK-4006A §4.1.2, Table 1.]*

### 9.1.2 IRI and its Python implementation

The International Reference Ionosphere (IRI) is the international empirical standard for electron density and temperature, maintained by a COSPAR and URSI working group and described in its 2022 review [BILITZA2022]. ECSS-E-ST-10-04 names IRI as the model for the ionospheric plasma [ECSS-E-ST-10-04]. This chapter uses PyIRI, a Python implementation of the IRI electron-density formalism by Forsythe, Bilitza and colleagues that evaluates the whole globe at once [FORSYTHE2024]. PyIRI gives electron density but not temperature, so the electron temperature enters here as a stated assumption: $T_e$ = 0.2 eV, the top of the handbook range, with 0.1 and 0.3 eV as sensitivity cases. Above the F2 peak the real daytime electron temperature is usually higher than at the peak, and 0.2 eV is taken here as a central value for the topside.

The script `analysis/ch09_charging.py` runs PyIRI on a 2.5° × 5° grid at five altitudes between 490 and 530 km and half-hour steps for 20 and 21 August 2026, then interpolates the logarithm of density to each point of a 24-hour SGP4 track of EOSAT-1 sampled every 30 s from the TLE epoch (2026-08-20 12:00 UTC). The track uses true WGS-84 geodetic altitude (mean 505.8 km; Section 1.1.2 explains the difference from the 513 km label). Three solar-activity cases follow the volume's design cases, F10.7 = 70, 140 and 200 sfu `[EXTENSION X-5]`. Figure 9.1 shows the density along the first orbits and Table 9.1 summarises a full day.

![Figure 9.1](figures/out/fig_d3_09_1_ne_track.png)

**Figure 9.1** — Electron density from PyIRI along the first three orbits of the EOSAT-1 track on 20 August 2026, for F10.7 = 70, 140 and 200 sfu. Grey bands mark umbra; light orange bands mark invariant latitude at or above 60°, the auroral and polar-cap regions of §9.4.

*[Source: computed, `figures/scripts/fig_d3_09_1_ne_track.py` from `analysis/ch09_charging.py`; model FORSYTHE2024 implementing BILITZA2022.]*

**Table 9.1** — Electron density along one day of the EOSAT-1 track (PyIRI, 2026-08-20, 2 880 points).

| F10.7 (sfu) | Minimum (cm⁻³) | Median (cm⁻³) | Mean (cm⁻³) | Maximum (cm⁻³) | Median sunlit (cm⁻³) | Median umbra (cm⁻³) |
|---|---|---|---|---|---|---|
| 70 | 1.2 × 10³ | 1.7 × 10⁴ | 2.6 × 10⁴ | 1.5 × 10⁵ | 1.7 × 10⁴ | 1.6 × 10⁴ |
| 140 | 8.7 × 10³ | 9.1 × 10⁴ | 1.4 × 10⁵ | 7.1 × 10⁵ | 8.6 × 10⁴ | 1.1 × 10⁵ |
| 200 | 1.4 × 10⁴ | 1.7 × 10⁵ | 2.7 × 10⁵ | 1.4 × 10⁶ | 1.6 × 10⁵ | 2.0 × 10⁵ |

*[Source: `analysis/ch09_charging.py`, NUMBERS_ch09 §9a.]*

Figure 9.1 shows what matters for charging. The density swings by a factor of about 80 around an orbit at F10.7 = 140, with peaks where the track crosses the low-latitude dayside and minima over the night-time high latitudes. The activity level moves the whole curve by roughly a factor of ten between 70 and 200 sfu. And the lowest densities, which give the weakest ion current and so the most negative potentials for a given electron input, coincide with the high-latitude passes where auroral electrons arrive. The umbra median in Table 9.1 is slightly higher than the sunlit median at the two higher activity levels because in August the umbra part of the orbit lies mostly over the southern winter hemisphere at moderate latitudes, where the model keeps a dense night-time F layer; the minima still fall in the dark polar segments.

### 9.1.3 Debye length and sheath

A charged object in a plasma is screened by a cloud of opposite charge whose scale is the Debye length,

$$\lambda_D = \sqrt{\frac{\varepsilon_0 k T_e}{n_e e^2}}$$

where $n_e$ is the electron density and $kT_e$ the electron thermal energy. NASA-HDBK-4006A writes the same expression in engineering units as $\lambda_D = 743\sqrt{T_e/n}$ cm with $T_e$ in eV and $n$ in cm⁻³, and notes that the sheath around a biased electrode extends a few Debye lengths, ten at most, from its surface [NASA-HDBK-4006].

For the median density at F10.7 = 140 and $T_e$ = 0.2 eV, both forms give $\lambda_D$ = 11.0 mm. At the track maximum the Debye length falls to 3.9 mm and at the minimum it rises to 35.6 mm. Varying $T_e$ from 0.1 to 0.3 eV at the median density moves it between 7.8 and 13.5 mm. Every one of these is small compared with the 100 mm short side of the EOSAT-1 bus. The sheath around the spacecraft is therefore thin, and each surface collects current roughly in proportion to its area and orientation, which is the thin-sheath, planar-probe approximation used in the rest of this chapter. NASA-STD-4005A uses the same quantity in a design rule: vent openings must be smaller than the minimum expected Debye length so that plasma does not enter enclosures where a high-voltage conductor could discharge into it [NASA-STD-4005].

*[Source: NASA-HDBK-4006A Eq. 3, §5.1.1; NASA-STD-4005A SCR 7; values from `analysis/ch09_charging.py`.]*

---

## 9.2 Current balance and floating potential

### 9.2.1 The currents

Take an isolated conducting body at potential $\phi$ relative to the undisturbed plasma. In steady state the net current to it is zero:

$$I_i(\phi) + I_{ph}(\phi) + I_{se}(\phi) - I_e(\phi) = 0$$

with ion current $I_i$, photoelectron current $I_{ph}$ leaving the sunlit surfaces, secondary-electron current $I_{se}$ and collected electron current $I_e$. Each term has a simple form in LEO.

**Ions.** The orbital speed, $v$ = 7.685 km/s relative to the corotating atmosphere (NUMBERS.md H1), is many times the O⁺ thermal speed (about 1 km/s at 0.1 eV), so ions arrive as a beam on the ram-facing surfaces. Their flux is the density times the speed, and the current to the ram projected area $A_{ram}$ is

$$I_i = e\,n\,v\,A_{ram}$$

independent of potential for the small negative potentials that matter here. Wake surfaces see almost no ions.

**Electrons.** Electrons are about 30 000 times lighter than O⁺ ions and move much faster than the spacecraft. They reach every surface from all directions. The one-sided random flux of a Maxwellian gas is $n\bar{c}/4$, with mean speed $\bar{c} = \sqrt{8kT_e/\pi m_e}$, so the flux speed is

$$v_e = \frac{\bar{c}}{4} = \sqrt{\frac{kT_e}{2\pi m_e}}$$

which is 74 800 m/s at 0.2 eV, about ten times the ram speed. A negative surface repels electrons, and only those with enough energy to climb the potential arrive (Boltzmann factor):

$$I_e = e\,n\,v_e\,A_{tot}\,\exp\!\left(\frac{e\phi}{kT_e}\right), \qquad \phi \le 0$$

where $A_{tot}$ is the whole conducting area exposed to the plasma. A positive surface in the thin-sheath limit collects the saturated thermal current $e\,n\,v_e\,A$.

**Photoelectrons.** Sunlight ejects electrons from surfaces at a rate set by the material and the solar UV. The emitted electrons have energies of a few electronvolts, so a body more than a few volts positive pulls them back. This chapter uses $j_{ph}$ = 2 × 10⁻⁵ A/m² on an assumed 0.10 m² of Sun-facing conductive area, an order-of-magnitude value stated as an assumption, because the photoemission term turns out to be small beside the ram ion current at EOSAT-1's densities.

**Secondary electrons.** Secondary emission becomes important when the incident electrons have energies of tens to thousands of electronvolts. Thermal ionospheric electrons at 0.2 eV produce almost none, so $I_{se}$ is neglected in §9.2 and returns in §9.4, where auroral electrons bring it back.

### 9.2.2 Closed-form floating potential

Setting $I_i = I_e$ with $\phi < 0$ and solving gives

$$\phi_f = \frac{kT_e}{e}\,\ln\!\left(\frac{v\,A_{ram}}{v_e\,A_{tot}}\right)$$

The density cancels. The floating potential depends only on the electron temperature, the ratio of ram speed to electron flux speed and the ratio of ram area to total area. For EOSAT-1 in its nominal attitude the +X face (0.0827 m²) is the ram face and the six body faces total 0.2838 m², so $A_{ram}/A_{tot}$ = 0.291. With $T_e$ = 0.2 eV:

$$\phi_f = 0.2\,\ln\!\left(\frac{7\,685 \times 0.291}{74\,800}\right) = -0.70\ \mathrm{V}$$

The numerical solution of the full balance in `analysis/ch09_charging.py` gives −0.70 V at all three densities in shadow. In sunlight, with the assumed photoemission added, it moves to −0.47 V at the track minimum density and to −0.66 V and −0.70 V at the median and maximum densities, because photoemission matters only where the plasma current is weak. Figure 9.2 shows the current balance in shadow at the median density.

![Figure 9.2](figures/out/fig_d3_09_2_iv.png)

**Figure 9.2** — Current balance for an all-conducting EOSAT-1 body at the median density of the F10.7 = 140 case, in shadow. The ram ion current is fixed; the collected electron current rises exponentially with potential until the body reaches the plasma potential. The body floats where the two cross.

*[Source: computed, `figures/scripts/fig_d3_09_2_iv.py`.]*

### 9.2.3 A limiting case

A stationary conducting sphere in a plasma with $T_e = T_i$ collects thermal ions at flux speed $v_i = \sqrt{kT_i/2\pi m_i}$ on its whole area. The balance $v_i = v_e\,\exp(e\phi/kT_e)$ gives the classical result

$$\phi_f = -\frac{kT_e}{2e}\ln\!\left(\frac{m_i}{m_e}\right)$$

which for O⁺ at 0.2 eV is −1.03 V. The script solves the same balance numerically and recovers −1.03 V. Moving the sphere at orbital speed multiplies its ion current by roughly $v/v_i$ over the ram-facing area and brings the potential closer to zero, which is the direction the −0.70 V EOSAT-1 result takes. Both numbers say the same thing about a CubeSat whose external surfaces all conduct and are tied together: it sits within a volt of the plasma, a potential with no engineering consequence.

### 9.2.4 What breaks the simple picture

Three situations take a LEO spacecraft away from a fraction of a volt:

1. An exposed conductor driven to a high potential by the spacecraft's own power system (§9.3).
2. A large flux of energetic electrons onto a body that has lost its ion and photoelectron currents, which happens in the auroral zones in darkness (§9.4).
3. Differential charging, in which insulating surfaces float independently of the structure underneath them; a coverglass or a painted panel that does not conduct collects its own current balance and can sit at a different potential from the frame. Surface discharges are driven by the differential potentials between neighbouring surfaces. NASA-HDBK-4002B states that worst-case surface differential potentials below 100 V should give no electrostatic discharge problem [NASA-HDBK-4002B].

*[Source: NASA-HDBK-4002B §4.2.2.]*

---

## 9.3 Solar-array arcing in LEO

### 9.3.1 Why a negatively grounded array floats negative

Most spacecraft ground the negative end of the solar array to structure. The cell interconnects along each string then range in potential from structure potential at the negative end to structure plus the string voltage $V$ at the positive end. Where interconnects or cell edges are exposed to the plasma, the positive ones collect electrons and the negative ones, together with the conductive structure, collect ions. The structure must go negative of the plasma until the ion collection balances the electron collection.

Take the limiting case in which all the conductive area exposed to the plasma is interconnect, spread uniformly in potential over $[\phi_s, \phi_s + V]$, all of it ram-facing, and neglect the exponential tails. A fraction $-\phi_s/V$ of that area is negative and collects ions at $e n v$ per unit area; the remaining fraction collects electrons at $e n v_e$ per unit area. Current balance gives

$$-\frac{\phi_s}{V} = \frac{v_e}{v + v_e}$$

so the structure floats at a fixed fraction of the string voltage below plasma potential. For $T_e$ = 0.2 eV that fraction is 0.907; for 0.1 and 0.3 eV it is 0.873 and 0.923. NASA-HDBK-4006A gives the same rule of thumb from its own derivation: a negatively grounded array floats at roughly 90 % of its voltage negative, because the slow, sparse ions need most of the collecting area to balance the electrons, and the handbook's equation returns 0.90 for both a 28 V array and the 160 V International Space Station array [NASA-HDBK-4006]. The ISS structure was predicted to float more than 140 V negative for that reason.

*[Source: NASA-HDBK-4006A §5.2.1.2, Eq. 17.]*

The rule depends on the assumption that the exposed interconnects are the only conductive area. A spacecraft whose conductive structure presents a large ram area collects ions there too, and the structure is pulled less far negative. The script solves the full balance, including the Boltzmann tails, for a range of ratios between the structure's ram-facing conductive area and the exposed interconnect area. Table 9.2 gives the result.

**Table 9.2** — Structure floating potential for a negatively grounded array at 33.6 V, median density, $T_e$ = 0.2 eV, against the ratio of exposed conductive structure (ram-facing) to exposed interconnect area.

| Structure : interconnect area | Structure potential (V) | Fraction of array voltage |
|---|---|---|
| 0 (interconnects only) | −30.6 | 0.912 |
| 0.3 | −29.7 | 0.884 |
| 1 | −27.5 | 0.819 |
| 3 | −21.3 | 0.633 |
| 10 | −1.26 | 0.038 |
| 100 | −0.72 | 0.021 |

*[Source: `analysis/ch09_charging.py`, NUMBERS_ch09 §9c; closed form −30.5 V.]*

The numerical result for the interconnect-only case, −30.6 V, agrees with the closed form, −30.5 V, to within 0.6 %, the difference being the Boltzmann tail that the closed form drops. The table also shows a threshold. Once the ram-facing conductive structure exceeds about ten times the exposed interconnect area, the ions it collects can supply the whole electron current of the positive interconnects with the structure only a volt or so negative. Exposed conductive frame area therefore protects the array, and a spacecraft with anodised (insulating) rails and conductive interconnects is the worst case. Because the EOSAT-1 configuration does not say which, the check below uses the worst case.

### 9.3.2 Arc thresholds

When a surface near a dielectric is driven sufficiently negative of the plasma, field emission and charge build-up at the junction of conductor, insulator and plasma (the "triple junction" at a cell edge) can trigger a discharge. NASA-HDBK-4006A states that surfaces more negative than about −100 V are subject to arcing, that arc inception on a well-designed array can begin as low as −75 V, and that thresholds below about −300 V usually trace to contamination [NASA-HDBK-4006]. It also records that plasma interactions at 28 V have not generally been a degradation factor and that 28 V systems on low-inclination orbits have not been observed to arc, with exceptions during geomagnetic substorms for spacecraft at high inclination. NASA-STD-4005A applies to power systems above 55 V operating in the LEO plasma at latitudes between −50° and +50°, and adds snapover, the sudden growth of electron collection on positive surfaces, which has been measured at potentials as low as 80 V [NASA-STD-4005].

*[Source: NASA-HDBK-4006A §5.1(a), §6.1.1; NASA-STD-4005A §1.1–1.2, SCR 3.]*

These numbers give a design check in one line. Requiring the structure to stay above −75 V with the 90 % rule sets the maximum string voltage at 75/0.907 = 82.7 V for $T_e$ = 0.2 eV.

### 9.3.3 The arc types and the standard's requirements

NASA-STD-4005A distinguishes four discharges and requires all four to be prevented [NASA-STD-4005]:

1. Trigger arcs, short discharges at triple junctions when the conductor is sufficiently negative.
2. Sustained arcs between adjacent cells or strings, where a trigger arc forms a plasma bridge that the array current then feeds; these are the most damaging, because the array itself powers them.
3. Dielectric breakdown of thin coatings over conductors at high potential.
4. Paschen discharges in enclosed gas, for example in a connector backshell that has not vented.

Its requirements tie each to a mitigation: limit the potential, field or existence of trigger sites (SCR 6), keep vent openings below the Debye length (SCR 7), prevent sustained arcs by one or more of the methods the standard lists (SCR 8), determine thresholds by test (SCR 9), and verify compliance by test and never by analysis alone (SCR 13, SCR 14). Its own scope stops at 55 V and at ±50° latitude, so a 28–34 V CubeSat on a polar orbit falls outside it twice. The standard's arc-prevention logic still applies to EOSAT-1 because the polar orbit is exactly where the handbook records the 28 V exceptions.

*[Source: NASA-STD-4005A SCR 1–14.]*

---

## 9.4 Auroral charging on polar orbits

### 9.4.1 The auroral environment

The auroral ovals are rings around each magnetic pole, roughly between 60° and 75° invariant latitude, where electrons accelerated in the magnetotail precipitate along field lines into the upper atmosphere (Chapter 2). The precipitating electrons have energies from about one to tens of kilo-electronvolts and fluxes far above the thermal ionospheric flux. At those energies secondary emission and backscatter become important, and a surface charges negative until the returning secondary current, the thermal ions and any photoemission balance the incoming beam.

In daylight, photoemission and the dense sunlit plasma hold potentials down. In darkness on the night-side oval, during a substorm, with a depleted ionosphere, the ion current available to balance the beam is small and the potential can run to hundreds of volts or more. NASA-HDBK-4002B records that LEO charging above 400 km can exceed 400–500 V, that DMSP, Freja and other spacecraft charged in the auroral zones many times, to as much as −3 000 V, and that ADEOS-II, at 800 km, failed completely as a result of spacecraft charging [NASA-HDBK-4002B]. ECSS-E-ST-20-06 sets the requirements for assessing and verifying spacecraft charging, and its handbook ECSS-E-HB-20-06 gives the worst-case environments to use in that assessment [ECSS-E-ST-20-06; ECSS-E-HB-20-06].

*[Source: NASA-HDBK-4002B §1 (Figure 1 discussion), §4.3.1.]*

The size of the potential depends on the body. A small spacecraft has little surface for ram ion collection and short dwell times in the oval; a large one with extensive dielectric surfaces holds charge longer. An auroral charging analysis therefore combines an environment specification (electron spectrum and flux in the oval), a model of the spacecraft surfaces and materials (secondary yields, conductivities), and a surface-charging code. That level of analysis needs material data and a charging code beyond this book; what can be computed here is how often and for how long EOSAT-1 is exposed.

### 9.4.2 EOSAT-1's auroral exposure

The script evaluates McIlwain L with the IRBEM library (IGRF internal field, no external field) at each point of the 24-hour track [IRBEM; SPACEPY], converts it to invariant latitude $\Lambda = \arccos(L^{-1/2})$, and classifies each point as auroral zone (60° ≤ Λ < 75°), polar cap (Λ ≥ 75°) or lower latitude. It combines this with the conical shadow model of the same script. Table 9.3 gives the exposure over one day.

**Table 9.3** — EOSAT-1 auroral-zone exposure over one day from the TLE epoch (2026-08-20 12:00 UTC).

| Quantity | Value |
|---|---|
| Auroral-zone crossings per day | 56 |
| Crossings mostly in umbra | 6 |
| Auroral-zone minutes in umbra per day | 47 |
| Fraction of time in the auroral zone | 20.9 % |
| Fraction of time in the polar cap | 12.3 % |
| Fraction of time at Λ ≥ 60° | 33.1 % |
| Mean / longest auroral crossing | 5.4 / 15.0 min |

*[Source: `analysis/ch09_charging.py`, NUMBERS_ch09 §9d.]*

A polar orbit enters and leaves each auroral oval once going in and once coming out, so the upper bound is four crossings per orbit, 61 per day at 15.24 revolutions per day. The 56 counted falls below that because some passes skim the oval edge or are counted as one long crossing where the track runs along the oval. The geometry of a sun-synchronous orbit with a 10:00 local time of the ascending node keeps much of each high-latitude pass on the dayside. In August most of the umbra lies over the southern hemisphere, in polar winter, and six of the 56 crossings are mostly dark. The count moves with season: in the northern winter the northern oval passes also fall in darkness. A full-year count is Problem 9.4's extension.

EOSAT-1 spends about 20 minutes of each 94.5-minute orbit in the auroral zones and roughly 47 minutes per day of it in darkness. Each of those dark minutes is an opportunity for a substorm to charge the spacecraft, and over a two-year mission the probability that some of them coincide with strong precipitation approaches certainty. The question for design is how large the differential potentials can get and whether the spacecraft tolerates them.

### 9.4.3 Design response

The NASA and ECSS guidance converge on a short list of practices, which this chapter turns into EOSAT-1 requirements in §9.7.

- Make external surfaces conductive or static-dissipative and tie them to structure. NASA-HDBK-4002B gives a grounding criterion for exposed conductive material, $R < 2 \times 10^9/A$ Ω with $A$ in cm², derived for a 10 V allowable differential under a 5 nA/cm² charging current, and calls for visible surface materials to have a dc impedance to structure below 10⁷ Ω over the bond's life [NASA-HDBK-4002B].
- Leave no floating metal. The handbook requires unused conductors larger than 3 cm² or longer than 25 cm to be ground-referenced and reports that ECSS-E-ST-20-06C recommends at most 1 cm² of ungrounded surface metal [NASA-HDBK-4002B].
- Treat cover glasses as dielectric surfaces. Uncoated cover glass is an insulator and floats on its own balance; a transparent conductive coating (indium tin oxide) tied to structure removes the differential, at a cost in transmission and price.
- Protect against the consequences, since an occasional discharge may still occur: filter interfaces, avoid triple junctions with high fields at cell edges, grout gaps between cells where sustained arcs could form.

These rules assume that "structure" is itself tied to the electronics' 0 V, and with bought boards that cannot be taken for granted. Each board's mounting holes connect to its 0 V in one of three ways, chosen by the vendor's default or on the option sheet: directly; through a capacitor in parallel with a high-value resistor (values of 510 kΩ and 1 MΩ appear in published option sheets); or not at all. A stack ordered with every hole left open has no defined path from 0 V to the structure unless the design adds one, and the structure then floats. In the auroral zone a floating structure charges as a whole relative to the electronics, and the surfaces bonded to it under DES-CHG-02 follow it, so the bond the rule asks for removes the differential between surface and structure and leaves the one between structure and circuits. The path from 0 V to structure must therefore be defined in the grounding scheme, which S3, *Spacecraft Power Systems*, owns, and measured on each board at delivery and on the stack at integration, which D4, *Product Assurance and Reliability*, records (its §13.8 and §15.5.1).

*[Source: NASA-HDBK-4002B §5.2.1.3.1, §5.2.2.2 Eq. 11, §5.2.3.2.1.]*

---

## 9.5 Internal (deep dielectric) charging

### 9.5.1 Mechanism

Electrons with energies above a few hundred kilo-electronvolts penetrate the spacecraft wall and stop inside whatever lies behind it. If they stop in a good insulator (a circuit-board laminate, cable insulation, a connector body, a Teflon standoff) or in an ungrounded metal part, the charge accumulates faster than it leaks away. The internal field grows until it exceeds the breakdown strength of the material, and the resulting discharge couples into nearby circuits. Internal charging is the dominant charging hazard in medium Earth orbit and geostationary orbit, where the outer-belt electrons are intense; NASA-HDBK-4006A notes that in LEO it happens mainly in the auroral zones, the radiation belts and over the South Atlantic Anomaly [NASA-HDBK-4006].

*[Source: NASA-HDBK-4006A §4.2.5.]*

### 9.5.2 The charging balance in a dielectric

A thin dielectric layer of resistivity $\rho$ and permittivity $\varepsilon_0\varepsilon_r$ receiving a current density $J$ behaves as a leaky capacitor. The field obeys

$$\varepsilon_0\varepsilon_r\frac{dE}{dt} = J - \frac{E}{\rho}$$

which rises to the equilibrium field $E_\infty = J\rho$ with time constant

$$\tau = \varepsilon_0\,\varepsilon_r\,\rho$$

For a polymer with $\varepsilon_r$ = 3 the time constant is 0.27 s at $\rho$ = 10¹² Ω cm, 27 s at 10¹⁴ Ω cm, 44 minutes at 10¹⁶ Ω cm and 74 hours at 10¹⁸ Ω cm. A leaky material (10¹² Ω cm or less) never builds a field, and NASA-HDBK-4002B accordingly recommends internal dielectrics of 10⁴ to 10¹¹ Ω cm and notes that resistivities around 10¹² Ω cm conduct charge away if grounded [NASA-HDBK-4002B]. A highly resistive material integrates the incoming current over hours to days, longer than an orbit, so the relevant input is a time-averaged current, and the brief peaks of a LEO horn crossing are smoothed out. Resistivity also rises steeply as materials get cold, which lengthens $\tau$.

*[Source: NASA-HDBK-4002B §3.2, §4.1.4, §5.2.1.5; values from `analysis/ch09_charging.py`.]*

### 9.5.3 The guideline

NASA-HDBK-4002B gives an experience-based screen: where the incident flux behind shielding is below 0.1 pA/cm², there have been few if any internal charging problems; an equivalent statement is a fluence below 2 × 10¹⁰ electrons/cm² in 10 hours. It flags the figure as empirical and notes that long accumulation in cold, highly resistive materials can lower the safe level, and it reports a more conservative recommendation of 0.01 pA/cm² [NASA-HDBK-4002B]. The handbook also states that about 110 mil (2.8 mm) of aluminium-equivalent shielding is adequate for geostationary orbit with current hardware and 130 mil (3.3 mm) is more conservative.

*[Source: NASA-HDBK-4002B §4.1.7, §5.2.1.2, §5.2.3.2.2.]*

A current density of 0.1 pA/cm² corresponds to 6.24 × 10⁵ electrons cm⁻² s⁻¹ through a surface.

### 9.5.4 Computing the current behind a shield

The screening method is the range–energy method of Chapter 5 applied to electrons. An electron must have at least the energy whose continuous-slowing-down (CSDA) range equals the shield's areal density to reach the dielectric. The script interpolates the NIST ESTAR CSDA range table for aluminium [NIST-STAR] (reproducing the table's 0.5546 g/cm² at 1 MeV exactly) to find the penetration energy $E_p(t)$ for shields of 0.5 to 5 mm at 2.70 g/cm³, then evaluates the AE-8 integral omnidirectional flux $\Phi(>E_p)$ along the track with IRBEM [VETTE1991; IRBEM]. For an isotropic flux, the number of electrons crossing a plane from one side per unit area is $\Phi/4$, so

$$J = \frac{e\,\Phi(>E_p)}{4}$$

The CSDA range at normal incidence is the shortest path; electrons arriving obliquely see more material, and range straggling and bremsstrahlung are neglected. Both simplifications make the screen conservative. AE-8 MAX gives the higher electron fluxes and is the screening case; AE-8 MIN is shown for comparison. As a cross-check on the flux evaluation, the orbit-average AE-8 MAX flux above 1.50 MeV from this script, 1 067 cm⁻² s⁻¹, agrees with the independent orbit-averaging of Chapter 3 (1 068 cm⁻² s⁻¹ above 1.5 MeV). Table 9.4 and Figure 9.3 give the current density behind each thickness.

**Table 9.4** — Internal-charging current density through one face behind aluminium, EOSAT-1 track, AE-8 MAX.

| Al thickness (mm) | Areal density (g/cm²) | Penetration energy (MeV) | Orbit average (pA/cm²) | Peak on track (pA/cm²) | Worst 10-h mean (pA/cm²) |
|---|---|---|---|---|---|
| 0.5 | 0.135 | 0.35 | 6.2 × 10⁻⁴ | 1.6 × 10⁻² | 7.8 × 10⁻⁴ |
| 1.0 | 0.270 | 0.57 | 2.6 × 10⁻⁴ | 7.7 × 10⁻³ | 3.3 × 10⁻⁴ |
| 2.0 | 0.540 | 0.98 | 1.0 × 10⁻⁴ | 3.4 × 10⁻³ | 1.3 × 10⁻⁴ |
| 2.5 | 0.675 | 1.18 | 7.3 × 10⁻⁵ | 2.5 × 10⁻³ | 9.1 × 10⁻⁵ |
| 3.3 | 0.891 | 1.50 | 4.3 × 10⁻⁵ | 1.6 × 10⁻³ | 5.3 × 10⁻⁵ |
| 5.0 | 1.350 | 2.19 | 1.4 × 10⁻⁵ | 5.5 × 10⁻⁴ | 1.7 × 10⁻⁵ |

*[Source: `analysis/ch09_charging.py` with AE-8 via IRBEM and NIST ESTAR; NUMBERS_ch09 §9f.]*

![Figure 9.3](figures/out/fig_d3_09_3_internal.png)

**Figure 9.3** — Internal-charging current density behind an aluminium shield along the EOSAT-1 track: AE-8 MAX orbit average, worst 10-hour mean and peak, and AE-8 MIN orbit average, against the 0.1 pA/cm² guideline and the more conservative 0.01 pA/cm².

*[Source: computed, `figures/scripts/fig_d3_09_3_internal.py`.]*

Behind the 2.5 mm minimum shielding of `[EXTENSION X-1]`, the orbit-average current is 1 373 times below the 0.1 pA/cm² guideline, the worst 10-hour mean is 1 096 times below it, and the 10-hour fluence is 976 times below 2 × 10¹⁰ cm⁻². Even the instantaneous peak, which lasts a minute or two in a horn crossing and which a resistive dielectric smooths out, is 40 times below the guideline. Electrons above the 2.5 mm penetration energy are present in AE-8 MAX for 25.9 % of the orbit, mostly in the horns and the South Atlantic Anomaly. Only behind 0.5 mm, roughly a bare PCB or a thin cover, does the peak exceed the 0.01 pA/cm² conservative value, and then only for minutes.

AE-8 is a static, long-term average model [VETTE1991]. It does not describe the days after a strong geomagnetic storm when outer-belt electrons are injected deeper and the horns intensify, and the margin above has to absorb that. A margin of about a thousand on the 10-hour average is large; confirming it with a statistical model at a high percentile (IRENE AE9, Chapter 3) is the step a project would take at preliminary design review.

---

## 9.6 Design rules and verification

### 9.6.1 What the standards ask for

The documents divide the problem in the same way, with different emphases.

- **ECSS-E-ST-20-06** sets the requirements: assess the charging environment for the orbit, analyse surface and internal charging, control materials and grounding, and verify [ECSS-E-ST-20-06]. ECSS-E-HB-20-06 supplies the worst-case environments [ECSS-E-HB-20-06].
- **NASA-STD-4005A** governs LEO plasma interactions of power systems above 55 V: prevent all four arc types, test in a simulated LEO plasma, never verify by analysis alone [NASA-STD-4005].
- **NASA-HDBK-4006A** gives the LEO physics and design practice behind that standard [NASA-HDBK-4006].
- **NASA-HDBK-4002B** covers surface and internal charging in all orbits, with quantitative grounding, resistivity and shielding guidelines [NASA-HDBK-4002B].

For a CubeSat at 24–34 V the array arcing question reduces to a demonstration that the array voltage is far below the arc threshold, while the auroral and internal charging questions reduce to materials, grounding and a screening calculation.

### 9.6.2 Verification methods

ECSS verification uses four methods: test, analysis, review of design and inspection (NASA: test, analysis, inspection, demonstration). Charging requirements map to them as follows. Table 9.5 gives the mapping.

**Table 9.5** — Charging requirements and their usual verification methods for a CubeSat.

| Requirement type | Typical requirement | Method | Evidence |
|---|---|---|---|
| Array voltage below arc threshold | Max string voltage below a stated limit | Review of design, analysis | Array electrical design, §9.3 calculation |
| Grounding of conductive surfaces | Each surface bonded to structure within $R_{max}$ | Inspection, test | Bond resistance measurement at integration |
| Surface material conductivity | Surface resistivity within limit | Review of design, test | Material data sheets, coupon measurement |
| No floating metal | No ungrounded conductor > 1 cm² (ECSS) or > 3 cm² (NASA) | Inspection, review of design | Harness and board design review, inspection record |
| Internal charging | Current density behind shielding below guideline | Analysis | §9.5 calculation with stated model and percentile |
| High-voltage arcing (> 55 V systems only) | No trigger or sustained arcs | Test | Plasma-chamber test per NASA-STD-4005A |

The bond resistance measurement in Table 9.5 is the one charging test a CubeSat team will certainly run. It is cheap, it uses a milliohm meter at integration, and it catches the most common failure, a painted or anodised part whose coating isolates it from the frame.

---

## 9.7 Worked example: EOSAT-1 floating potential, array arcing and internal charging

**Purpose.** Show that EOSAT-1 meets the LEO arcing threshold with margin, quantify its auroral exposure, screen it for internal charging behind the X-1 shielding, and write the resulting environment-specification and design lines.

**Inputs.** Table 9.6 lists them.

**Table 9.6** — Inputs to the EOSAT-1 charging worked example.

| Input | Value | Source |
|---|---|---|
| Orbit | TLE, 15.24 rev/day, 97.39°, epoch 2026-08-20 12:00 UTC | `orbit.yaml` |
| Ram speed relative to atmosphere | 7.685 km/s (track mean) | NUMBERS.md H1 |
| Bus voltage range | 24.0–33.6 V | `subsystems/eps.yaml` battery `soc_0_v`, `soc_100_v` |
| Cell area, body plus wings | 0.438 m² | `subsystems/eps.yaml` `solar_panels`; O1 NUMBER_LOG |
| Body faces | +X 0.0827, +Y 0.0366, +Z 0.0226 m² (each pair) | `geometry.yaml` |
| External coatings and areas | cells, Z-93, black baffle, wing backs | `subsystems/tcs.yaml` `network.surfaces` |
| Electron density | PyIRI, F10.7 = 70/140/200 | FORSYTHE2024 |
| Electron temperature | 0.2 eV (0.1–0.3 eV sensitivity) | Assumption; NASA-HDBK-4006A range |
| Exposed interconnect area | 0.5 % of cell area (0.0022 m²) | Assumption; worst case taken in the check |
| Shielding | 2.5 mm Al minimum | `[EXTENSION X-1]` |
| Electron environment | AE-8 MAX (AE-8 MIN comparison) via IRBEM | VETTE1991, IRBEM |

**Step 1: plasma.** Table 9.1 gives the density envelope. The Debye length is 3.9–35.6 mm at F10.7 = 140, so the thin-sheath model applies to every face.

**Step 2: body floating potential.** An all-conducting body floats at −0.70 V in shadow and between −0.47 and −0.70 V in sunlight (§9.2). As a check, the stationary-sphere limit gives −1.03 V, and the moving body must sit closer to zero than that, which it does.

**Step 3: array potential.** The array voltage is set by the power system. EOSAT-1's configuration gives the battery and bus range, 24.0 to 33.6 V, and S3, *Spacecraft Power Systems*, owns the open finding on how the array string voltage relates to it. The check uses the top of the bus range, 33.6 V, as the array voltage. In the worst case (interconnects the only exposed conductor) the structure floats at −30.6 V numerically and −30.5 V by the closed form. At the bottom of the bus range, 24.0 V, the closed form gives −21.8 V.

**Step 4: compare with thresholds.** The worst-case structure potential, −30.6 V, is above the −75 V arc inception level of NASA-HDBK-4006A by a factor of 2.46 in voltage. The array voltage is below the 55 V scope of NASA-STD-4005A and below the 80 V snapover level. The string voltage could rise to 82.7 V before the 90 % rule placed the structure at −75 V (81.3 V with $T_e$ = 0.3 eV). As a check on sensitivity, the result depends on $T_e$ only through the fraction $v_e/(v + v_e)$, which moves from 0.873 to 0.923 over the 0.1–0.3 eV range, so the conclusion holds for any plausible topside temperature.

**Step 5: auroral exposure.** Table 9.3 gives 56 crossings per day, 6 of them in darkness in August, 47 dark auroral minutes per day. The HDBK records for 28 V systems at high inclination and the DMSP and ADEOS-II history place EOSAT-1 in the population for which surface charging requirements matter.

**Step 6: grounding limits.** Applying $R < 2 \times 10^9/A$ to each exposed coating area from `tcs.yaml` gives the limits in Table 9.7. They are generous for metal bonds (a bolted joint measures milliohms) and become meaningful for coated or painted surfaces and for any conductive coating on a cover glass.

**Table 9.7** — Maximum resistance to structure for exposed conductive surfaces of EOSAT-1 (NASA-HDBK-4002B Eq. 11).

| Surface | Area (cm²) | $R_{max}$ (Ω) |
|---|---|---|
| ±X Z-93 white area, each | 223 | 9.0 × 10⁶ |
| ±Y Z-93 white area, each | 66 | 3.0 × 10⁷ |
| +Z Z-93 white area | 45 | 4.4 × 10⁷ |
| −Z Z-93 radiator | 192 | 1.0 × 10⁷ |
| −Z black baffle and aperture | 34 | 5.9 × 10⁷ |
| Wing front non-cell area, each | 229 | 8.7 × 10⁶ |
| Wing back (bare PCB side), each | 1 430 | 1.4 × 10⁶ |
| Wing cell cover glass, each (if a conductive coating is fitted) | 1 201 | 1.7 × 10⁶ |
| ±X body cell cover glass, each (if coated) | 604 | 3.3 × 10⁶ |

*[Source: `analysis/ch09_charging.py`, section 9e; areas from `subsystems/tcs.yaml`.]*

The NASA handbook's companion rule of 10⁷ Ω maximum dc impedance for visible surface materials is tighter than Eq. 11 for every surface smaller than 200 cm², so a single requirement of 10⁶ Ω for all external conductive surfaces satisfies both with margin and is easy to verify.

**Step 7: internal charging.** Behind 2.5 mm Al the AE-8 MAX current is 7.3 × 10⁻⁵ pA/cm² on orbit average, 9.1 × 10⁻⁵ pA/cm² over the worst 10 hours and 2.5 × 10⁻³ pA/cm² at the peak. All are below both guidelines. As a check, halving the thickness to 1.25 mm only raises the orbit average to between 1.5 and 2.6 × 10⁻⁴ pA/cm² (Table 9.4), so the result does not hinge on the exact wall thickness; and AE-8 MIN, the solar-minimum electron model, gives a lower value, 3.9 × 10⁻⁵ pA/cm², as it should.

**Result.** EOSAT-1 meets the LEO arc threshold with a voltage margin factor of 2.46 in the worst case, is screened clear of internal charging behind X-1 by a factor of about a thousand, and has a real auroral surface-charging exposure of about 47 dark minutes per day, which grounding and material choices manage.

### 9.7.1 Design-review findings

**D3-DR-06: no conductive cover glass and no auroral surface-charging analysis in the baseline.** The configuration names ceria-doped cover glass on the AZUR 3G30A cells (`subsystems/tcs.yaml`) with no transparent conductive coating, and no document in the configuration addresses auroral charging. EOSAT-1 spends 47 minutes per day in the dark auroral zone in August, more in the respective winters, and NASA-HDBK-4006A records 28 V arcing exceptions for exactly this population. Options: (a) keep uncoated cover glass and perform a surface-charging analysis with the ECSS-E-HB-20-06 worst-case auroral environment to show differential potentials below 100 V; (b) specify ITO-coated cover glass bonded to structure through the Table 9.7 limits, accepting the transmission and cost penalty; (c) keep uncoated glass but grout cell gaps and edges so that a discharge cannot become a sustained arc, and accept occasional trigger arcs. The recommended path is (a) with (c) as the fallback, because the array voltage is low enough that sustained arcs need a bridging plasma the 33.6 V string can barely feed, and (b) costs power on every orbit to remove a risk that analysis may show to be small.

**D3-DR-07: X-1 shielding against the GEO-derived internal-charging rule.** NASA-HDBK-4002B's 110–130 mil (2.8–3.3 mm) aluminium-equivalent rule was written for geostationary orbit. A reviewer applying it to EOSAT-1 would find X-1's 2.5 mm short. The AE-8 MAX analysis shows 2.5 mm leaves the internal-charging current a thousand times below the guideline in this orbit, so X-1 is adequate for charging; Chapter 6 sets it for total dose. The finding records the analysis so that the GEO rule is not imposed by default. No change to X-1.

The array string voltage itself is the S3 finding in the series register; this chapter gives S3 the limit it needs, 82.7 V string voltage for the worst-case geometry.

### 9.7.2 Requirements written from the analysis

The analysis supports these lines for the EOSAT-1 environment specification (Appendix D) and the design requirements of S1 and S3:

- ENV-PLA-01: The ionospheric plasma shall be taken from IRI for F10.7 = 70, 140 and 200 sfu, with electron density along the orbit between 1.2 × 10³ and 1.4 × 10⁶ cm⁻³ and electron temperature 0.1–0.3 eV.
- ENV-PLA-02: The spacecraft shall be assessed for auroral surface charging for 56 auroral-zone crossings per day, of which up to 47 minutes per day are in eclipse, using the ECSS-E-HB-20-06 worst-case auroral environment.
- DES-CHG-01: The solar array maximum string voltage shall not exceed 82 V; above 55 V the array shall be tested to NASA-STD-4005A.
- DES-CHG-02: Every external conductive surface and coating shall be bonded to structure with a dc resistance not exceeding 10⁶ Ω, verified by measurement at integration.
- DES-CHG-03: No ungrounded conductor larger than 1 cm² shall be exposed on the external surface.
- DES-CHG-04: Internal dielectrics shall have bulk resistivity not exceeding 10¹¹ Ω cm, or the internal-charging current density at their location shall be shown below 0.01 pA/cm² by analysis with a stated model and percentile.

---

## 9.8 Summary

The topside ionosphere along EOSAT-1's orbit has electron densities from about 10³ to 10⁶ cm⁻³ depending on position and solar activity, with a Debye length of millimetres to centimetres, much smaller than the spacecraft. Current balance between ram ions and thermal electrons holds an all-conducting body at about −0.7 V, independent of density. A negatively grounded array drags the structure towards 90 % of the array voltage below plasma potential in the worst case, −30.6 V for EOSAT-1 at 33.6 V, inside the −75 V arc threshold by a factor of 2.46; any exposed conductive structure brings it closer to zero. The polar orbit crosses the auroral zones 56 times a day, six times in darkness in August, and auroral surface charging is the charging risk that EOSAT-1 has to design for, through conductive, bonded surfaces and no floating metal. Internal charging behind the 2.5 mm X-1 shielding is about a thousand times below the NASA guideline on AE-8 MAX. The chapter's requirements go to Appendix D and to S1 and S3, and its two findings to the design review.

---

## Problems

**9.1** Compute the Debye length (a) at night with $n_e$ = 10⁴ cm⁻³ and $T_e$ = 0.1 eV and (b) by day with $n_e$ = 10⁶ cm⁻³ and $T_e$ = 0.2 eV. Which approximation (thin or thick sheath) applies to a 1U CubeSat in each case?

**9.2** A 28.8 V array is negatively grounded and the plasma has $T_e$ = 0.15 eV. The spacecraft moves at 7.6 km/s and all its exposed conductors are interconnects. Find the fraction of the array voltage at which the structure floats and the structure potential.

**9.3** A stationary conducting sphere sits in a hydrogen plasma (H⁺) with $T_e = T_i$ = 0.2 eV. Compute its floating potential and compare with the O⁺ result of §9.2.3. Why is it less negative?

**9.4** Using Table 9.3, how many minutes per orbit does EOSAT-1 spend in the auroral zone on average? Extend `analysis/ch09_charging.py` to run on 21 December 2026 and count the crossings in umbra; explain the change.

**9.5** Using the peak AE-8 MAX values in Table 9.4 and interpolating the logarithm of current density linearly in thickness between 0.5 and 1.0 mm, find the aluminium thickness at which the peak current density equals 0.01 pA/cm².

**9.6** A conductive patch of 10 cm × 10 cm is exposed on the outside of a spacecraft. What is the maximum resistance to structure allowed by NASA-HDBK-4002B Eq. 11? What would it be for a 1 cm² patch, and why does the allowed resistance grow as the area shrinks?

**9.7** A connector insert has resistivity 10¹⁵ Ω cm and relative permittivity 3.5. Compute its charging time constant and say whether the orbit-average or the peak electron current is the right input for an internal-charging screen.

**9.8** Repeat the string-voltage limit of §9.3.2 for $T_e$ = 0.3 eV. Is the limit sensitive to electron temperature?

**9.9** Find the minimum electron energy that penetrates 1.5 mm of aluminium (2.70 g/cm³) from the NIST ESTAR CSDA range table.

**Answers.** 9.1 (a) 23.5 mm, (b) 3.3 mm; thin sheath in both cases for a 100 mm body. 9.2 Fraction 0.895; structure at −25.8 V. 9.3 −0.75 V; the lighter ion has a higher thermal speed, so less electron retardation is needed. 9.4 19.7 min per orbit. 9.5 0.83 mm. 9.6 2 × 10⁷ Ω; 2 × 10⁹ Ω, because a smaller patch collects less current and reaches the 10 V differential through a larger resistance. 9.7 310 s; shorter than an orbit, so the peak current is the conservative input for this material. 9.8 81.3 V; weakly sensitive. 9.9 0.78 MeV.

*[Source: `analysis/ch09_problems.py`, NUMBERS_ch09 rows P9.1–P9.9.]*

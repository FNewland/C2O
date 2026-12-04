# Chapter 4 — Solar Particle Events and Galactic Cosmic Rays

> **Recommended background.** Chapter 1 (the solar cycle and its active years), Chapter 2 (McIlwain L) and Chapter 3 (trapped radiation). The models are those required by ECSS-E-ST-10-04C Rev.1 clause 9 and Annex B [ECSS-E-ST-10-04]: the ESP solar-proton fluence model, the CREME-96 solar-ion fluxes, Størmer geomagnetic shielding and, for cosmic rays, ISO 15390. Background on the statistical models is taken from the SPENVIS help pages [SPENVIS]; the open cosmic-ray spectrum used for teaching is the proton local interstellar spectrum of Corti and colleagues [CORTI2016]; stopping powers come from NIST PSTAR and ASTAR [NIST-STAR].

Particles also reach EOSAT-1 from outside the magnetosphere. Solar energetic particles arrive in events that last hours to days, about six times a year on average in the active part of the cycle, and a single large event can deliver more protons above 10 MeV to the spacecraft than the trapped belts deliver in a year. Galactic cosmic rays arrive all the time from every direction, at a rate of a few particles per square centimetre per second, and include heavy nuclei whose dense ionisation tracks cause single-event effects in electronics. Both are partly held off by the geomagnetic field, and both reach a polar orbit far more easily than a low-inclination one, because over the polar caps the field offers almost no protection.

This chapter describes the two populations, the statistical model ECSS-E-ST-10-04 uses to give a mission solar-proton fluence at a stated confidence, the cosmic-ray spectrum and its solar modulation, and the geomagnetic shielding that decides how much of each reaches the spacecraft. It ends by converting particle spectra into the LET spectra that single-event analysis needs. The worked example computes EOSAT-1's transmitted solar-proton fluence for the active phase and design life, its cosmic-ray proton flux, and its worst-day solar-ion LET spectrum behind the 1 g/cm² of aluminium the standard uses by default.

## Learning objectives

By the end of this chapter, you will be able to:

1. Distinguish gradual and impulsive solar particle events and describe their fluence statistics.
2. Compute a mission solar-proton fluence at a confidence level from a statistical model as ECSS-E-ST-10-04 specifies.
3. Describe the galactic cosmic-ray spectrum, its solar modulation and its heavy-ion LET content.
4. Compute the geomagnetic cutoff rigidity along an orbit and the transmitted fraction of cosmic-ray and solar-particle flux for EOSAT-1.

---

## 4.1 Solar energetic particles: sources and time profiles

Solar energetic particles (SEPs) are protons, electrons and heavier ions with energies from tens of keV to GeV, accelerated either in solar flares or by the shocks that fast coronal mass ejections drive through the solar wind [ECSS-E-ST-10-04, cl. 9.1.2.2]. The two acceleration sites give two kinds of event.

*Impulsive* events are associated with flares. They are short (hours), relatively small in proton fluence, rich in electrons, helium-3 and heavy ions, and seen only when the observer is magnetically connected to the flare site, which for the Earth usually means a flare on the western half of the solar disc, because the interplanetary field spirals outward from the Sun.

*Gradual* events are associated with CME-driven shocks. The shock accelerates particles continuously as it travels outward and spreads across a wide range of solar longitude, so gradual events are seen from far more of the Sun, last from a day to several days, and dominate the proton fluence at energies above about 10 MeV. All the very large events in the engineering record are gradual events, and the statistical fluence models are in effect models of gradual events.

The time profile of a gradual event seen at the Earth has a characteristic shape. The highest-energy protons arrive first, minutes to an hour after the eruption, and the intensity above 10 MeV rises over hours; if the CME and its shock pass the Earth a day or two later, the flux can rise again as the shock arrives, an "energetic storm particle" enhancement, often at the same time as a geomagnetic storm lowers the cutoff rigidities (Section 4.4). The coincidence matters for a polar orbit: the largest fluxes of the event can arrive while the magnetosphere is least able to keep them out.

ECSS-E-ST-10-04 requires SEP fluxes and fluences to be assumed isotropic, acknowledging that real distributions are anisotropic early in an event and near the Earth because of shielding [cl. 9.2.2.1]. It also notes that the standard solar-particle models do not include electrons, which can matter for internal charging [cl. 9.2.2]. The intensity of an event is measured operationally by the integral flux of protons above 10 MeV, in particles cm⁻² s⁻¹ sr⁻¹ (pfu), on which NOAA's solar radiation storm scale runs from S1 at 10 pfu to S5 at 10⁵ pfu [SWPC-SCALES].

---

## 4.2 Statistical fluence models and confidence levels

### 4.2.1 Why fluence is a statistical quantity

The number and size of SEP events in a given period are random. A two-year mission at solar maximum might see a dozen modest events and no large one, or a single event that delivers more fluence than all the others together; the fluence distribution of individual events is so broad that the largest event in a sample usually dominates the sum. A deterministic "expected" fluence is therefore not useful for design. What a designer needs is the fluence that will not be exceeded with a stated probability, the confidence level, and the statistical models are built to give exactly that.

All the models in current use share the same structure. During the active years of a cycle, from 2.5 years before the year of sunspot maximum to 4.5 years after it, events occur as a Poisson process at some mean rate, and the fluence of each event follows a broad distribution fitted to the measured events of past cycles; the quiet years are ignored [ECSS-E-ST-10-04, Annex B.1; SPENVIS]. The mission fluence is the sum of the event fluences in the mission's active years, and its distribution follows from those two ingredients.

### 4.2.2 The JPL approach

The JPL model fits the event fluences with a lognormal distribution and simulates missions by Monte Carlo [SPENVIS]. SPENVIS documents the updated parameters of Rosenqvist and colleagues for protons above 10 MeV (mean of log₁₀ fluence 8.07, standard deviation of log₁₀ fluence 1.10, mean rate 6.15 events per active year) and above 30 MeV (7.42, 1.2 and 5.40). The mission fluence $S$ over $T$ active years is

$$S = \sum_{i=1}^{N}\Phi_i,\qquad N \sim \mathrm{Poisson}(wT),\qquad \log_{10}\Phi_i \sim \mathcal{N}(\mu, \sigma^2)$$

and the fluence at confidence $p$ is the $p$-quantile of $S$. SPENVIS also lists the confidence levels recommended by Tranquille and Daly: 97 % for a one-year mission, 95 % for two and three years, and 90 % for four to seven years [SPENVIS].

A Monte Carlo of 200 000 two-year missions with these parameters (`analysis/ch04_cutoff_transmission.py`) gives a 95 % fluence of 1.15 × 10¹¹ cm⁻² above 10 MeV and 4.00 × 10¹⁰ cm⁻² above 30 MeV. Repeating it with 400 000 missions and a different random seed changes the 95 % values by less than 0.7 %. Because the event-size distribution is so broad, the sum at high confidence is set mainly by the largest event, and the probability that the largest of $N$ events stays below $x$ is $\exp[-wT\,Q(x)]$, where $Q$ is the exceedance probability of a single event. Solving for $x$ at 95 % gives 9.37 × 10¹⁰ cm⁻² above 10 MeV, 82 % of the Monte Carlo value, which shows how much of the mission fluence is one event: a lower bound from the largest event alone, close to the full sum.

### 4.2.3 The ESP model required by ECSS-E-ST-10-04

ECSS-E-ST-10-04 requires the ESP (Emission of Solar Protons) model for proton fluence spectra integrated over missions of one year or more, and the one-year fluence for shorter missions [cl. 9.2.2.2a and b]. ESP, developed by Xapsos and colleagues, gives the mission fluence distribution in closed form. The probability that the fluence of protons above $E$ over $T$ active years does not exceed $\phi$ is lognormal,

$$F(\phi, T) = \frac{1}{\sigma\sqrt{2\pi}}\int_0^{\phi}\frac{1}{x}\exp\left[-\frac{(\ln x - \mu)^2}{2\sigma^2}\right]dx$$

with

$$\sigma^2 = \ln\left(1 + \frac{\Phi_{RV}}{T}\right)$$

$$\mu = \ln(T\,\Phi_{mean}) - \frac{\sigma^2}{2}$$

where $\Phi_{mean}$ and $\Phi_{RV}$ are the mean and relative variance of the one-year fluence at 1 AU during active years, tabulated for 19 thresholds from 1 to 100 MeV in Table B-8 of the standard, with scale factors for 125 to 300 MeV in Table B-9 [ECSS-E-ST-10-04, Annex B.6, eq. B-10 to B-12]. The fluence at confidence $p$ is therefore

$$\phi_p = \exp\left(\mu + \sigma\,z_p\right)$$

where $z_p$ is the standard normal quantile ($z_{0.95}$ = 1.645). The formula shows how the confidence level works: the relative variance shrinks as $1/T$, so a longer mission converges toward $T$ times the mean, while a short mission at high confidence is dominated by the tail.

For use with the trapped models and the solar-particle models, the standard dates future solar maxima by $2013.5 + 11(i - 24)$ for cycle $i$ [Annex B.1, eq. B-1]: 2024.5 for Cycle 25, giving active years from 2022.0 to 2029.0. The observed smoothed maximum was at 2024.79 (Chapter 1), close to the formula.

The implementation in `analysis/ch04_cutoff_transmission.py` reproduces the eight entries of the standard's Table I-4 that were checked (thresholds 1, 10, 30 and 100 MeV; one to three years; 50 to 99 % confidence) to within 0.30 %, the rounding of the table. That benchmark is the validation case for the ESP function of the planned `tools/raddose` (Appendix C).

The JPL-type and ESP results differ. For a two-year mission at 95 % the JPL-type Monte Carlo gives 1.69 times the ESP fluence above 10 MeV and 2.55 times above 30 MeV. The two models were fitted to different event sets with different distributions, and the difference between them is a measure of the model uncertainty that clause 9.3c of the standard asks to be carried into the risk assessment. This volume uses ESP as the baseline because the standard requires it.

### 4.2.4 Single large events and worst-case fluxes

A fluence model answers the cumulative question (dose, displacement damage, total number of proton upsets). Single-event rates and sensor interference need the worst instantaneous flux, and for that ECSS-E-ST-10-04 requires either the CREME96 model, run online, or its Tables B-10 to B-12, which tabulate the CREME-96 solar-ion fluxes for the worst five minutes, the worst day and the worst week of an event, for hydrogen, helium, carbon, nitrogen, oxygen and iron, in interplanetary space [cl. 9.2.2.3; Annex B.7]. All ions in those tables are to be treated as fully ionised in geomagnetic shielding calculations [cl. 9.2.2.3b]. Integrating the worst-day proton spectrum of Table B-11 gives 13 617 pfu above 10 MeV, an event at the S4 level of the NOAA scale.

Historical single events give a sense of scale. SPENVIS lists King's spectrum for the August 1972 event, treated as anomalously large in the Cycle 20 data, $J(>E) = 7.9\times10^{9}\exp[(30-E)/26.5]$ cm⁻² with $E$ in MeV, which gives 1.68 × 10¹⁰ cm⁻² above 10 MeV and 7.9 × 10⁹ cm⁻² above 30 MeV in one event [SPENVIS]. The ESP authors' worst-case analysis puts a practical upper limit of 1.32 × 10¹⁰ cm⁻² on the fluence above 30 MeV in a single event [SPENVIS]. Both are comparable to EOSAT-1's whole-mission 95 % fluence above 30 MeV (1.57 × 10¹⁰ cm⁻², Section 4.6), which illustrates again that one event can make the mission.

---

## 4.3 Galactic cosmic rays: composition, spectra and modulation

Galactic cosmic rays (GCR) are charged particles from outside the solar system: protons, electrons and fully ionised nuclei, arriving continuously and isotropically. Their flux is low, a few particles cm⁻² s⁻¹, but it includes energetic heavy ions that can deposit enough charge in a sensitive volume to upset or damage electronics [ECSS-E-ST-10-04, cl. 9.1.2.3]. The energy spectrum extends far beyond anything shielding can stop; the flux per unit energy peaks at a few hundred MeV per nucleon and falls steeply, close to a power law, at higher energies.

The solar wind modulates the GCR flux in anticorrelation with solar activity [ECSS-E-ST-10-04, cl. 9.1.2.3]: the magnetic irregularities carried outward by the wind scatter incoming particles, and at solar maximum, when the heliospheric field is stronger and more disordered, fewer low-energy cosmic rays reach the inner solar system. The force-field approximation describes the effect with one parameter. A particle of charge $Ze$ loses an energy $\Phi = Ze\,\phi$ on its way in, where $\phi$ is the modulation potential, and Liouville's theorem relates the modulated flux at kinetic energy $T$ to the local interstellar spectrum (LIS) at $T + \Phi$:

$$\frac{dJ}{dT}(T) = \frac{T\,(T+2M)}{(T+\Phi)(T+\Phi+2M)}\,\frac{dJ_{LIS}}{dT}(T+\Phi)$$

with $M$ the particle's rest energy [CORTI2016; SPENVIS]. As $\phi \to 0$ the modulated spectrum tends to the LIS, which is the limiting case to check in any implementation.

ECSS-E-ST-10-04 requires the ISO 15390:2004 model for GCR flux calculations [cl. 9.2.3]. ISO 15390 is a semi-empirical model that drives modulation with the 12-month average sunspot number, with a lag depending on rigidity and cycle phase [SPENVIS]. Its text is a paid ISO standard, so this open textbook cannot reproduce it; ISO 15390 is available in SPENVIS [SPENVIS], and CREME96 offers its own GCR model [CREME]. For teaching, and for the order-of-magnitude numbers of this chapter, the force field is used here with the proton LIS that Corti and colleagues fitted to Voyager 1, PAMELA and AMS-02 data [CORTI2016]. Their LIS is a smooth function of rigidity $R$ (in GV),

$$\frac{dJ_{LIS}}{dR} = N\left[1+e^{-(\ln R-\mu)/\sigma}\right]^{-1/\nu}R^{\gamma_1}\left\{1+\left[\frac{R}{R_{b1}}\left(1+\left(\frac{R}{R_{b2}}\right)^{\Delta\gamma_2/s_2}\right)^{s_2}\right]^{\Delta\gamma_1/s_1}\right\}^{s_1}$$

with the force-field parameters of their Table 1 ($N$ = 11 740 m⁻² sr⁻¹ s⁻¹ GV⁻¹, $\mu$ = −0.559, $\sigma$ = 0.563, $\nu$ = 0.4315, $\gamma_1$ = −2.4482, $R_{b1}$ = 6.2 GV, $\Delta\gamma_1$ = −0.4227, $s_1$ = −0.108, $R_{b2}$ = 545 GV, $\Delta\gamma_2$ = −0.6, $s_2$ = −0.4). Their fits to PAMELA give $\phi$ = 282.7 MV for December 2009, at the end of the deep 2006–2009 solar minimum, and an average of 600 MV over the first years of AMS-02 in the rising phase of Cycle 24 [CORTI2016].

With these inputs (`analysis/ch04_cutoff_transmission.py`) the omnidirectional flux of GCR protons above 10 MeV outside the magnetosphere is 5.01 cm⁻² s⁻¹ at $\phi$ = 282.7 MV and 2.67 cm⁻² s⁻¹ at 600 MV, a ratio of 1.88; the unmodulated LIS gives 15.6 cm⁻² s⁻¹. The spectrum per unit energy peaks at 249 MeV for the lower potential and 434 MeV for the higher. These values agree with the "few particles per square centimetre per second" that ECSS-E-ST-10-04 quotes for the total GCR flux [cl. 9.1.2.3], which is the external check available here. Higher modulation potentials occur near solar maximum, so the 600 MV case represents moderate modulation; potentials at solar maximum are higher.

Heavier nuclei matter out of proportion to their number. The ionisation a particle produces scales as the square of its charge at a given speed (Section 4.5), so an iron nucleus deposits 676 times as much energy per unit length as a proton of the same speed, and the rare heavy ions of the GCR, iron above all, set the high-LET end of the spectrum that drives heavy-ion single-event rates. ECSS-E-ST-10-04 therefore asks for LET spectra that include all ions from Z = 1 to 92 [cl. 9.3b.4]; producing those needs the full ISO 15390 or CREME96 composition, which is outside what the open stand-in used here provides.

---

## 4.4 Geomagnetic shielding

### 4.4.1 Størmer cutoff and its limits

A charged particle's path in a magnetic field depends only on its rigidity, momentum per unit charge, $R = pc/(Ze)$, usually quoted in GV. For a proton of kinetic energy $E$ (MeV), $R = \sqrt{E^2 + 1862\,E}/1000$ GV [SPENVIS], so a 10 MeV proton has 0.137 GV and a 100 MeV proton 0.445 GV. For a fully ionised nucleus of mass number $A$ and charge $Z$ at kinetic energy $E_u$ per nucleon, $R = (A/Z)\sqrt{E_u^2 + 2m_uc^2E_u}/1000$ GV, so at a given energy per nucleon helium, carbon, oxygen and iron have about twice the rigidity of a proton and are shielded less.

Størmer's theory of charged-particle motion in a dipole field gives, for a point at radius $r$ and magnetic latitude $\lambda$, a cutoff rigidity below which particles from a given direction cannot arrive:

$$P_c = \frac{M\cos^4\lambda}{r^2\left[1 + \left(1 - \cos^3\lambda\cos\gamma\right)^{1/2}\right]^2}$$

with $M$ the normalised dipole moment and $\gamma$ the arrival angle measured from east [ECSS-E-ST-10-04, Annex B.8, eq. B-13]. Particles penetrate more easily from the west than from the east. For vertical arrival the bracket equals 2, and since a dipole field line satisfies $r = L\cos^2\lambda$ (with $r$ in Earth radii), the vertical cutoff reduces to a function of L alone:

$$P_c \approx \frac{M}{4}\,\frac{\cos^4\lambda}{r^2} = \frac{M/4}{L^2}$$

In SI units, the constant $M/4$ is $\mu_0 m c/(16\pi R_E^2) = B_0R_Ec/4$. With the 2026 IGRF-14 dipole ($B_0$ = 29.71 µT at 6371.2 km) it is 14.19 GV; with the 1955 dipole it is 14.86 GV, the value usually quoted in older literature. ECSS-E-ST-10-04 uses 16 GV, chosen to fit observed effective cutoffs [Annex B.8, eq. B-14], so

$$P_c \approx \frac{16}{L^2}\ \mathrm{GV}$$

is the standard's vertical cutoff and the baseline here. The standard also accepts MAGNETOCOSMICS, the Smart and Shea method, the Stassinopoulos and King rule of no shielding beyond L = 5, or no shielding at all as a conservative estimate [cl. 9.2.4]. Applying the cutoff with the McIlwain L of the real field, as done here, carries the field's non-dipole structure into the result: the cutoff is low over the South Atlantic and high over South-East Asia.

The simple method has limits. A vertical cutoff applied to all arrival directions ignores the east–west asymmetry; averaging over directions roughly cancels at moderate latitudes, and for a spacecraft whose shielding is the same in all directions the error is small compared with the fluence-model uncertainty. And the solid body of the Earth blocks part of the sky. For an isotropic flux at radius $r$, the fraction of directions not blocked by the Earth is

$$f_{sh} = \frac{1 + \cos\rho}{2},\qquad \sin\rho = \frac{R_E}{r}$$

which at EOSAT-1's mean radius ($\rho$ = 68.1°) is 0.686. SPENVIS includes Earth shadowing in its attenuation factor [SPENVIS], and so does this chapter.

### 4.4.2 Cutoff along a polar orbit; storm-time suppression

Figure 4.1 maps the vertical cutoff at 513 km. It reaches about 17 GV over South-East Asia and falls below 0.137 GV (the rigidity of a 10 MeV proton) poleward of roughly 70° to 85° latitude, depending on longitude. Along EOSAT-1's track the cutoff reaches 16.96 GV at its highest, has a median of 3.48 GV, and is below 1 GV for 33.2 % of the time (`analysis/ch04_cutoff_transmission.py`), which coincides with the time above invariant latitude 60° found in Chapter 2. At L = 4 the cutoff is 1.0 GV, a 433 MeV proton; at L = 5 it is 0.64 GV (197 MeV); at L = 10, 0.16 GV (13.5 MeV). Poleward of the auroral zone, almost every solar proton that can penetrate the spacecraft's structure (Chapter 5) also penetrates the magnetosphere.

![Figure 4.1](figures/out/fig_d3_04_1_cutoff.png)

**Figure 4.1** — Vertical cutoff rigidity at 513 km from $P_c = 16/L^2$ GV (ECSS-E-ST-10-04 eq. B-14) with McIlwain L from IRBEM for 2026-08-20; contours labelled with the rigidities of 10 and 100 MeV protons and 1, 5 and 10 GV. Coastlines from Natural Earth (public domain).

*[Source: computed by the author, `figures/scripts/fig_d3_04_1_cutoff.py`.]*

The orbit-averaged transmission function $T(R)$ is the fraction of orbit time during which the local cutoff is below rigidity $R$; multiplied by the Earth-shadow factor it is the fraction of an isotropic interplanetary flux at that rigidity that reaches the spacecraft. Figure 4.2 compares EOSAT-1 with a 51.6° orbit at the same altitude, the inclination of the International Space Station. For EOSAT-1 the transmission is 0.159 at 10 MeV, 0.198 at 30 MeV, 0.253 at 100 MeV and 0.393 at 1 GeV; it reaches 1 only above about 17 GV. For the 51.6° orbit the lowest cutoff on the track is 0.446 GV, so no proton below 100 MeV arrives at all, and the transmission is 0.00015 at 100 MeV and 0.093 at 1 GeV.

![Figure 4.2](figures/out/fig_d3_04_2_transmission.png)

**Figure 4.2** — Orbit-averaged geomagnetic transmission (fraction of time with vertical cutoff below the particle rigidity, $P_c = 16/L^2$) for EOSAT-1 in quiet and storm-time conditions and for a 51.6° orbit at the same altitude; the top axis gives the equivalent proton kinetic energy. Earth shadowing (factor 0.686 for EOSAT-1) is not included in the curves.

*[Source: computed by the author, `figures/scripts/fig_d3_04_2_transmission.py`.]*

During magnetic storms the ring current weakens the field inside its radius and the cutoffs fall. ECSS-E-ST-10-04 gives the reduction, after Adams and colleagues, as

$$\frac{\Delta P_c}{P_c} = 0.54\,\exp\left(-\frac{P_c}{2.9}\right)$$

with $P_c$ in GV [Annex B.8, eq. B-15], so a 1 GV cutoff falls by 38 % and a 10 GV cutoff by 2 %. Applied along EOSAT-1's track, the storm-time transmission at 10 MeV rises from 0.159 to 0.210, at 30 MeV from 0.198 to 0.254 and at 100 MeV from 0.253 to 0.303 (Figure 4.2). The effect is to widen the polar caps equatorward, letting solar protons reach latitudes they cannot reach in quiet times, and it tends to coincide with the arrival of the largest fluxes of an event (Section 4.1).

---

## 4.5 From particle spectra to LET spectra

Single-event effects (Chapter 7) depend on how much charge a particle deposits in a small sensitive volume, which is set by its linear energy transfer (LET), the energy lost to ionisation per unit path length divided by the density of the material, in MeV cm²/mg. For silicon, the energy needed to create one electron–hole pair is about 3.6 eV, so 1 pC of charge per micrometre of track corresponds to

$$\frac{(10^{-12}/1.602\times10^{-19})\times3.6\ \mathrm{eV}}{2.329\ \mathrm{g\,cm^{-3}}\times10^{-4}\ \mathrm{cm}} = 96.5\ \mathrm{MeV\,cm^2/mg}$$

(`analysis/ch04_let_spectra.py`; the pair-creation energy is a standard value, flagged as an assumption in NUMBERS_ch04.md).

The NIST PSTAR and ASTAR tables give the electronic stopping power of protons and alpha particles in silicon [NIST-STAR]. Dividing by 1000 converts MeV cm²/g to MeV cm²/mg. A proton's LET in silicon peaks at 0.549 MeV cm²/mg at 55 keV, is 0.0346 at 10 MeV and 0.00584 at 100 MeV, and has its minimum, 0.00166, at 2.5 GeV; an alpha particle peaks at 1.42 MeV cm²/mg at 0.5 MeV. Even the peak proton LET corresponds to only 5.7 fC per micrometre, so protons upset most devices only through nuclear reactions that produce heavier recoils (Chapter 7), while modern devices with very small critical charge can also be upset by direct proton ionisation near the end of range.

For a heavier ion at the same speed, the Bethe theory makes the stopping power proportional to the square of the ion's charge. For a fully stripped ion of atomic number $Z$ at energy $E_u$ per nucleon,

$$\mathrm{LET}_Z(E_u) \approx Z^2\,\mathrm{LET}_p(E_u)$$

The NIST tables check this directly: the ratio of the ASTAR to the PSTAR stopping power at the same speed is 3.999 at 10 MeV per nucleon and 3.997 at 100 MeV per nucleon, against $Z^2$ = 4. At low speed an ion picks up electrons and its effective charge falls below $Z$. The Barkas expression $Z_{eff} = Z[1 - \exp(-125\,\beta\,Z^{-2/3})]$ is the usual engineering approximation (flagged as an assumption here). For iron it gives an effective charge of 22.7 at 10 MeV per nucleon and 12.6 at 1 MeV per nucleon, and a peak LET in silicon of 28.1 MeV cm²/mg near 1.4 MeV per nucleon, against 23.3 MeV cm²/mg at 10 MeV per nucleon from the bare $Z^2$ scaling. Figure 4.3 plots the resulting LET curves.

![Figure 4.3](figures/out/fig_d3_04_3_let.png)

**Figure 4.3** — LET in silicon versus energy per nucleon for protons and alpha particles (NIST PSTAR and ASTAR electronic stopping) and for oxygen and iron by charge scaling of the proton curve at equal speed (dotted: bare $Z^2$; solid: Barkas effective charge). The dashed line marks the LET equivalent to 1 pC/µm in silicon.

*[Source: computed by the author from NIST-STAR data, `figures/scripts/fig_d3_04_3_let.py`.]*

To turn a particle spectrum outside the spacecraft into an LET spectrum at a device, three steps are needed for each ion species: apply the geomagnetic transmission at the ion's rigidity, transport the spectrum through the shielding, and convert the energy at the device to LET. For transport, the range of an ion at a given energy per nucleon scales from the proton range as $R_{ion} = (A/Z^2)\,R_p$ in the continuous-slowing-down approximation, so a proton range table such as PSTAR's for aluminium serves for every species. The result is summed over species and expressed as an integral LET flux, the flux of particles with LET above each value. ECSS-E-ST-10-04 asks for this spectrum for GCR at the appropriate cycle phase and for the worst five minutes of a solar event, behind 1 g/cm² of aluminium if no other value is justified, and for the corresponding fluence spectra [cl. 9.3b.4 and 9.3b.5].

---

## 4.6 Worked example: transmitted SEP and GCR spectra for EOSAT-1

**Task.** For EOSAT-1, compute (a) the solar-proton fluence outside the magnetosphere for the two-year active phase and the three-year design life at the confidence levels ECSS-E-ST-10-04 and SPENVIS recommend; (b) the fluence transmitted through the geomagnetic field and the Earth's shadow, in quiet and storm-time conditions; (c) the orbit-averaged GCR proton flux at two levels of modulation; and (d) the worst-day and worst-five-minute solar-ion LET flux behind 1 g/cm² of aluminium.

**Inputs.**

- TLE from `orbit.yaml`, SGP4 for 7 days at 60 s; McIlwain L from IRBEM (IGRF, no external field).
- Vertical cutoff $P_c = 16/L^2$ GV [ECSS-E-ST-10-04, eq. B-14]; storm-time reduction eq. B-15; Earth-shadow factor 0.686 at the mean radius.
- Mission start 2026.64; Cycle 25 active years 2022.0 to 2029.0 [Annex B.1, eq. B-1], so 2.0 active years in the active phase and 2.36 in the three-year design life.
- ESP parameters, Tables B-8 and B-9 [ECSS-E-ST-10-04]; confidence 95 % for two- and three-year missions [SPENVIS, after Tranquille and Daly].
- GCR protons: force field with the Corti et al. LIS, $\phi$ = 282.7 and 600 MV [CORTI2016].
- Worst-day and worst-five-minute solar-ion fluxes, ECSS-E-ST-10-04 Tables B-10 and B-11, extracted to `analysis/data/ch04_ecss_tables_B10_B12.json`.
- NIST PSTAR ranges in aluminium and stopping powers in silicon, ASTAR stopping powers in silicon [NIST-STAR].

**Method.** Compute the transmission function from the track; evaluate ESP at each threshold and interpolate the integral spectrum in log–log; integrate the differential spectrum against the transmission and multiply by the shadow factor; repeat for the storm-time cutoffs. For the GCR, integrate the force-field spectrum against the transmission. For the ion LET flux, transport each species through 1 g/cm² of aluminium by range scaling and convert to LET in silicon. Scripts: `analysis/ch04_cutoff_transmission.py` and `analysis/ch04_let_spectra.py`.

**Results: solar-proton fluence.** Table 4.1 gives the ESP fluences outside the magnetosphere and the transmitted fluences at EOSAT-1.

**Table 4.1** — EOSAT-1 solar-proton fluence (cm⁻²) from the ESP model: interplanetary (outside the magnetosphere) and orbit-averaged transmitted (geomagnetic shielding with $P_c = 16/L^2$ and Earth shadow).

| Case | > 10 MeV | > 30 MeV | > 50 MeV | > 100 MeV |
|---|---|---|---|---|
| 2 years (2.0 active), 50 %, interplanetary | 7.07 × 10⁹ | 9.11 × 10⁸ | 3.00 × 10⁸ | 5.58 × 10⁷ |
| 2 years, 90 %, interplanetary | 4.11 × 10¹⁰ | 8.36 × 10⁹ | 3.29 × 10⁹ | 7.34 × 10⁸ |
| 2 years, 95 %, interplanetary | 6.78 × 10¹⁰ | 1.57 × 10¹⁰ | 6.49 × 10⁹ | 1.53 × 10⁹ |
| 2 years, 95 %, transmitted to EOSAT-1 | 8.64 × 10⁹ | 2.40 × 10⁹ | 1.09 × 10⁹ | 2.87 × 10⁸ |
| 2 years, 95 %, transmitted, storm-time cutoffs | 1.11 × 10¹⁰ | — | — | — |
| 2 years, 95 %, transmitted to a 51.6° orbit at 513 km | 8.25 × 10⁶ | 8.25 × 10⁶ | 8.25 × 10⁶ | 8.25 × 10⁶ |
| 3 years (2.36 active), 95 %, interplanetary | 7.88 × 10¹⁰ | 1.86 × 10¹⁰ | 7.73 × 10⁹ | 1.83 × 10⁹ |
| 3 years, 95 %, transmitted to EOSAT-1 | 1.01 × 10¹⁰ | 2.85 × 10⁹ | 1.29 × 10⁹ | 3.43 × 10⁸ |

*[Source: computed in `analysis/ch04_cutoff_transmission.py` from ECSS-E-ST-10-04 Annex B.6 and Tables B-8, B-9.]*

The geomagnetic field and the Earth's shadow together pass 12.7 % of the interplanetary fluence above 10 MeV to EOSAT-1, a fraction that rises with energy because higher-energy protons are admitted over a larger part of the orbit (18.8 % above 100 MeV). Storm-time cutoffs, if they applied for the whole of every event, would raise the transmitted fluence above 10 MeV by 28.7 %. Using the pure-dipole Størmer constant of 14.19 GV instead of the standard's 16 GV would raise it by 4.9 %, because the lower constant enlarges the polar caps slightly. The 51.6° orbit receives a thousand times less: only protons above about 100 MeV reach it, so its transmitted fluence is the same at every threshold up to 100 MeV.

Figure 4.4 compares the two-year solar-proton spectrum with the GCR protons over the same two years. Below about 100 MeV the solar protons dominate by one to two orders of magnitude; above roughly 100 to 150 MeV (the crossing is lower for the transmitted spectra) the GCR protons take over, because the solar spectrum falls steeply while the GCR integral spectrum is nearly flat in this range.

![Figure 4.4](figures/out/fig_d3_04_4_spectra.png)

**Figure 4.4** — Two-year integral proton fluence outside the magnetosphere (solid) and orbit-averaged at EOSAT-1 (dashed, including Earth shadow): ESP solar protons at 95 % confidence and GCR protons from the force field with the Corti et al. LIS at $\phi$ = 283 and 600 MV.

*[Source: computed by the author, `figures/scripts/fig_d3_04_4_spectra.py`.]*

**Results: GCR protons.** The orbit-averaged transmitted flux of GCR protons above 10 MeV is 1.48 cm⁻² s⁻¹ at $\phi$ = 282.7 MV and 0.875 cm⁻² s⁻¹ at 600 MV, against 5.01 and 2.67 cm⁻² s⁻¹ outside; the effective transmission (shielding and shadow together) is 0.296 and 0.328, higher than for solar protons because the GCR spectrum is weighted toward high rigidity. Over two years at the lower potential, EOSAT-1 receives 9.36 × 10⁷ GCR protons cm⁻² above 10 MeV, about 1 % of the transmitted 95 % solar-proton fluence and 6 % of the trapped-proton fluence of Chapter 3; GCR protons are negligible for dose, and their importance lies entirely in the heavy ions that accompany them. The 51.6° orbit receives 0.615 cm⁻² s⁻¹ at 282.7 MV, 2.4 times less than EOSAT-1.

**Results: worst-case solar-ion LET flux.** Figure 4.5 shows the integral LET flux in silicon behind 1 g/cm² of aluminium for the CREME-96 worst-day and worst-five-minute solar-ion fluxes, orbit-averaged and over the polar caps, and Table 4.2 lists the values at three LET thresholds.

![Figure 4.5](figures/out/fig_d3_04_5_letflux.png)

**Figure 4.5** — Integral LET flux in silicon behind 1 g/cm² of aluminium from the CREME-96 worst-day and worst-five-minute solar-ion fluxes (ECSS-E-ST-10-04 Tables B-10 and B-11; H, He, C, N, O and Fe, fully ionised), orbit-averaged for EOSAT-1 and over the polar caps (no geomagnetic shielding), both with Earth shadow. The steps mark the highest LET each species reaches.

*[Source: computed by the author, `figures/scripts/fig_d3_04_5_letflux.py` and `analysis/ch04_let_spectra.py`.]*

**Table 4.2** — EOSAT-1 solar-ion integral LET flux (cm⁻² s⁻¹) behind 1 g/cm² Al during the CREME-96 worst day and worst five minutes, for the six tabulated species.

| Case | LET > 1 MeV cm²/mg | LET > 10 | LET > 20 |
|---|---|---|---|
| Worst day, orbit average | 6.60 × 10⁻² | 2.74 × 10⁻⁴ | 3.19 × 10⁻⁵ |
| Worst day, polar cap | 2.48 × 10⁻¹ | 8.22 × 10⁻⁴ | 9.58 × 10⁻⁵ |
| Worst 5 minutes, orbit average | 2.45 × 10⁻¹ | 9.89 × 10⁻⁴ | 1.15 × 10⁻⁴ |
| Worst 5 minutes, polar cap | 9.19 × 10⁻¹ | 2.96 × 10⁻³ | 3.45 × 10⁻⁴ |

*[Source: computed in `analysis/ch04_let_spectra.py`.]*

Over the worst day, a square centimetre of silicon on EOSAT-1 is crossed by about 24 ions with LET above 10 MeV cm²/mg on orbit average, and about 71 per day over the polar caps. The LET spectrum ends at 28.0 MeV cm²/mg, the iron peak: no ion in this set can deposit more than that. Chapter 7 combines these spectra with device cross-sections to compute worst-case upset and latch-up rates. Problem 4.6 does the same for the proton flux of an S3 event.

**Results: what shielding buys against solar protons.** A proton needs 21.9 MeV to cross 2.5 mm of aluminium (CSDA range, PSTAR), the minimum wall of extension X-1. Behind that wall the transmitted two-year fluence above the penetration energy is 2.00 × 10⁹ cm⁻² at 90 % confidence and 3.64 × 10⁹ cm⁻² at 95 %. To bring the 95 % fluence down to the 90 % value would need 1.48 g/cm², or 5.47 mm of aluminium. Over the 0.284 m² of the 6U envelope that is 2.28 kg of extra structure, 19 % of the 12.0 kg dry mass. The step from 90 to 95 % confidence is worth stating explicitly in the specification, because it is a mass decision.

**Sanity checks.**

- *Limiting case: no geomagnetic shielding.* With the transmission set to 1 and no shadow, the transmitted fluence equals the interplanetary fluence to 2 parts in 10⁶, so the integration is correct.
- *ESP benchmark.* Eight entries of ECSS-E-ST-10-04 Table I-4 are reproduced within 0.30 %.
- *Second statistical route.* The JPL-type Monte Carlo gives 1.69 times the ESP 95 % fluence above 10 MeV; the largest-event approximation gives 82 % of the Monte Carlo sum. The three agree within the factor of two that separates fluence models.
- *Geometry.* The time with $P_c$ below 1 GV equals the time with L above 4 (33.2 %), as it must for $P_c = 16/L^2$; the polar-cap limit of a vertical cutoff at L = 10 is 0.16 GV (13.5 MeV), so poleward of the auroral oval the transmission tends to 1 for protons that matter for dose.
- *Force field.* With $\phi$ = 0 the modulated spectrum equals the LIS to machine precision, and the total GCR proton flux is a few particles cm⁻² s⁻¹, as the standard states.
- *Cross-volume consistency.* The active years (2.0 and 2.36), the ESP fluences and the $16/L^2$ cutoff are the same as those used in `analysis/ch06_orbit_spectra.py` for the dose analysis of Chapter 6.

**Plan deviation.** The plan proposed CRÈME96 GCR and worst-week SEP spectra exported by the reader, and a comparison with CRÈME's own geomagnetic shielding output. CRÈME96 needs a personal account and was not run for this draft. The chapter instead uses the CREME-96 solar-ion tables published in ECSS-E-ST-10-04, the standard's ESP model and Størmer cutoff, and an open force-field model for GCR protons in place of ISO 15390. A full Z = 1 to 92 GCR LET spectrum and the CRÈME comparison remain open items for Chapter 7 and Appendix C.

---

## Summary

Solar energetic particle events come in two kinds: short, ion-rich impulsive events from flares and long, proton-rich gradual events from CME-driven shocks, which dominate the fluence above 10 MeV. Event sizes are so widely distributed that a mission fluence must be given at a confidence level, and ECSS-E-ST-10-04 requires the ESP model for it: a lognormal distribution of the fluence over the mission's active years, with parameters in its Tables B-8 and B-9. For EOSAT-1, which flies entirely in the active years of Cycle 25, the 95 % two-year fluence above 10 MeV is 6.78 × 10¹⁰ cm⁻² outside the magnetosphere, and 8.64 × 10⁹ cm⁻² reaches the spacecraft once geomagnetic shielding and the Earth's shadow are applied. A JPL-type model gives 1.7 times more, a measure of model uncertainty.

Galactic cosmic rays add a steady flux of a few particles cm⁻² s⁻¹ outside the magnetosphere, modulated by a factor of about two between conditions like December 2009 and the average early in Cycle 24; their importance is the heavy ions, whose LET scales as the square of their charge. The geomagnetic field admits particles where the local cutoff rigidity, $16/L^2$ GV in the standard's form, is below their rigidity. A polar orbit has cutoffs below 1 GV a third of the time, so EOSAT-1 receives about a thousand times more solar-proton fluence than a 51.6° orbit at the same altitude. Converting spectra to LET in silicon and transporting them through 1 g/cm² of aluminium gives the worst-case solar-ion LET flux that Chapter 7 needs.

---

## Problems

Answers are given in brackets; the scripts are `analysis/ch04_cutoff_transmission.py` and `analysis/ch04_let_spectra.py`.

**4.1** Starting from Størmer's expression (ECSS-E-ST-10-04 eq. B-13), derive the vertical cutoff $P_c = (M/4)/L^2$ for a dipole and evaluate $M/4 = B_0R_Ec/4$ with the IGRF-14 dipole for 2026. Why does the standard use 16 GV? [14.19 GV (14.86 GV for 1955); 16 GV fits observed effective cutoffs, which include non-dipole and external-field effects.]

**4.2** What fraction of EOSAT-1's orbit lies above invariant latitude 60°, and what fraction lies at L > 5, where the Stassinopoulos and King rule assumes no geomagnetic shielding? [33.2 % and 28.6 %.]

**4.3** A storm lowers all cutoffs along EOSAT-1's orbit by 1 GV (with a floor at zero). By how much does the transmitted two-year 95 % fluence of protons above 10 MeV increase? Compare with the ECSS-E-ST-10-04 eq. B-15 reduction. [From 8.64 × 10⁹ to 1.64 × 10¹⁰ cm⁻², +90 %; eq. B-15 gives +28.7 %.]

**4.4** Why does a polar LEO see solar protons that a 51.6° orbit at the same altitude mostly does not? Find the lowest cutoff on the 51.6° orbit and the proton energy it corresponds to, and the ratio of the two orbits' transmitted fluences above 10 MeV. [Lowest cutoff 0.446 GV, a 100 MeV proton; 8.64 × 10⁹ against 8.25 × 10⁶ cm⁻², a ratio of about 1050.]

**4.5** Using ESP and EOSAT-1's transmission, find the aluminium thickness that reduces the two-year 95 % solar-proton fluence above the penetration energy to the 90 % value behind 2.5 mm, and the added mass over a 0.284 m² envelope. [5.47 mm (1.48 g/cm²); 2.28 kg.]

**4.6** An S3 solar radiation storm has an integral flux of 10³ pfu above 10 MeV. Taking the spectral shape of the CREME-96 worst-day protons, compute the orbit-averaged flux of protons above 10 MeV reaching EOSAT-1 and the flux over the polar caps. Chapter 7 uses these values for an upset-rate estimate. [Orbit average 1562 cm⁻² s⁻¹; polar 8625 cm⁻² s⁻¹ (omnidirectional 12 566 cm⁻² s⁻¹ outside, times 0.686 for the shadow).]

**4.7** Reproduce the ESP fluence of protons above 10 MeV for a two-year mission at 95 % confidence from Table B-8 of ECSS-E-ST-10-04 and compare with Table I-4. How many active years would EOSAT-1 have if the observed Cycle 25 maximum (2024.79) were used instead of eq. B-1 for the three-year design life? [6.78 × 10¹⁰ cm⁻², equal to Table I-4 to three figures; 2.65 active years instead of 2.36.]

**4.8** Compute the LET in silicon of an iron nucleus at 10 MeV per nucleon by bare $Z^2$ scaling of the PSTAR proton stopping power and with the Barkas effective charge, and convert both to charge deposited per micrometre. [23.3 and 17.8 MeV cm²/mg; 241 and 184 fC/µm.]

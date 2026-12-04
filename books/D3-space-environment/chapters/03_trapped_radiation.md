# Chapter 3 — Trapped Radiation Belts and the South Atlantic Anomaly

> **Recommended background.** Chapter 2 (guiding-centre motion, McIlwain L, the South Atlantic Anomaly). The trapped-particle models used here are AE-8 for electrons [VETTE1991] and AP-8 for protons [SAWYER1976], run through the open IRBEM library [IRBEM]; the modern statistical models AE9, AP9 and SPM are distributed by the US Air Force Research Laboratory as IRENE [IRENE]. The requirements are those of ECSS-E-ST-10-04C Rev.1 clause 9 [ECSS-E-ST-10-04].

Trapped radiation is the part of the environment that EOSAT-1 meets every day. Solar particle events come and go, and cosmic rays are a steady drizzle, but each orbit the spacecraft dips into the bottom of the inner proton belt over the South Atlantic and skims the outer electron belt at high latitude. Over a mission those encounters add up to most of the total ionising dose behind thin shielding, a large share of the proton-induced single-event upsets and a steady load of displacement damage in the solar cells and the imager detector. The trapped spectra computed in this chapter are the input to Chapters 5 to 9.

This chapter describes how the belts form and what populates them, introduces the AP-8 and AE-8 models and the newer AE9/AP9 family, and shows how to compute orbit-averaged spectra and mission fluence as ECSS-E-ST-10-04 requires. The worked example produces EOSAT-1's trapped proton and electron spectra for the two-year active phase and the three-year design life, quantifies how much of the proton fluence is collected in the South Atlantic Anomaly and how much of the electron fluence at high latitude, and shows what happens when the models are run with the wrong magnetic field.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the inner proton and outer electron belts, their energy ranges and their variation with the solar cycle.
2. Run AP-8 and AE-8 (through IRBEM) along an orbit and produce orbit-averaged integral and differential spectra.
3. Explain the confidence levels of IRENE AE9/AP9 and choose the percentile a design uses.
4. Quantify the share of trapped-proton fluence EOSAT-1 receives inside the South Atlantic Anomaly and the share of electron fluence at high latitude.

---

## 3.1 How particles are trapped

Chapter 2 showed that a charged particle in the geomagnetic field gyrates around a field line, bounces between mirror points and drifts around the Earth, and that three adiabatic invariants are conserved while the field changes slowly compared with each motion. A particle whose mirror points lie above the dense atmosphere, and whose drift path stays inside the magnetosphere, is trapped: it can circle the Earth for days to years until something breaks one of the invariants. The radiation belts are the populations that build up on those closed drift shells. They extend from about 100 km to 65 000 km altitude and consist mainly of electrons up to a few MeV and protons up to several hundred MeV [ECSS-E-ST-10-04, cl. 9.1.2.1].

Particles enter the belts by several routes. The most energetic inner-belt protons come from cosmic-ray albedo neutron decay: cosmic rays striking the upper atmosphere produce neutrons, some escape upward, and a neutron that decays while crossing a closed field line leaves behind a proton (and an electron) already on a trapped orbit. Lower-energy particles are injected from the plasma sheet during storms and substorms and carried inward across field lines by radial diffusion, which breaks the third invariant while conserving the first two, so particles gain energy as they move into stronger field. Solar energetic particles can be trapped temporarily when a storm compresses the field during an event.

Particles leave the belts in several ways. At low altitude they collide with the neutral atmosphere and lose energy, which removes protons at the bottom of the inner belt and is the reason the inner belt's lower edge moves with the solar cycle (Section 3.2). Waves in the plasma scatter particles in pitch angle until they enter the loss cone and precipitate, the main loss for outer-belt electrons. And storms can push particles outward through the magnetopause. The balance between these sources and losses differs for protons and electrons and for each L shell, and the result is the two-zone structure described next.

---

## 3.2 The inner belt and its protons

The inner belt occupies L of about 1.1 to 2.5 and is dominated by protons with energies from about 0.1 MeV to several hundred MeV; it also holds electrons, mostly below a few MeV. Its population is stable over years, because the high-energy protons diffuse slowly at low L and are lost mainly by atmospheric collisions. At the low altitudes where LEO spacecraft meet it, the inner belt is reached only in the South Atlantic Anomaly, where the weak field brings the shells L = 1.2 to 2 down to a few hundred kilometres (Chapter 2).

The solar cycle affects the inner belt from below. At solar maximum the thermosphere is hotter and denser (Chapter 1), so protons mirroring at low altitude are removed faster and the flux at a few hundred kilometres falls. AP-8 represents this with two versions: AP-8 MAX for solar maximum and AP-8 MIN for solar minimum. ECSS-E-ST-10-04 notes that in the models the solar cycle affects protons only at low altitude, where higher density at solar maximum enhances the loss [ECSS-E-ST-10-04, Annex I.1.3.1]. For EOSAT-1 the ratio is large: AP-8 MAX gives an orbit-averaged flux of protons above 10 MeV that is 0.63 times the AP-8 MIN value (Section 3.6).

The high-energy end matters most. Protons above about 30 MeV penetrate a few millimetres of aluminium (Chapter 5) and deposit dose deep inside the spacecraft; they cause upsets by nuclear reactions in silicon (Chapter 7) and displacement damage in solar cells and detectors (Chapter 8). The spectrum in the SAA is hard: at EOSAT-1's altitude the AP-8 MIN orbit-averaged flux above 100 MeV is about a third of the flux above 10 MeV (Section 3.6), so shielding brings only modest relief.

---

## 3.3 The outer belt and its electrons; the slot region

The outer belt lies at L of about 3 to 7 and is dominated by electrons from tens of keV to several MeV. It is highly dynamic: storms can deplete it in hours and refill it with more energetic electrons within days, and the flux at a given point can change by orders of magnitude. ECSS-E-ST-10-04 warns that instantaneous electron fluxes at specific locations have been measured several orders of magnitude above the long-term model averages [Annex I.1.3.2]. Between the two belts, at L of about 2 to 3, lies the slot region, where wave–particle scattering keeps the electron population low except after large storms.

For a spacecraft in low Earth orbit the outer belt appears at high latitude, where its field lines come down to the atmosphere in two rings around each magnetic pole: the "horns" of the outer belt, near invariant latitudes of 55° to 65°. A polar orbit crosses each horn twice per orbit. The electrons there are the main source of internal charging (Chapter 9) and contribute significant dose behind thin shields (Chapter 6). They also produce noise in detectors and star trackers on every high-latitude pass, and four of EOSAT-1's five ground stations sit under or near these latitudes (Chapter 2), so the spacecraft is often in contact while it is in the horns.

---

## 3.4 Models

### 3.4.1 AP-8 and AE-8: construction and limits

AP-8 and AE-8 are static maps of omnidirectional flux as a function of energy, McIlwain L and $B/B_0$, compiled by NASA's National Space Science Data Center from satellite measurements of the 1960s and 1970s. AP-8 covers protons from 0.1 to 400 MeV for solar minimum and maximum [SAWYER1976]; AE-8 covers electrons from 0.04 to 7 MeV, also for both phases [VETTE1991]. They give long-term averages, appropriate for cumulative effects over missions longer than about six months, and their accuracy is within a factor of 2 for AP-8 and within a factor of 2 for AE-8 in most regions, rising to 4.5 near L = 3 and at higher energies [ECSS-E-ST-10-04, cl. 9.2.1.1 note 1 and Annex I.1.3.2].

The models were built with particular magnetic-field models, and ECSS-E-ST-10-04 requires them to be used with those: the Jensen–Cain 1960 field for AE-8 MIN, AE-8 MAX and AP-8 MIN, and the GSFC 12/66 field extrapolated to 1970 for AP-8 MAX [ECSS-E-ST-10-04, cl. 9.2.1.1b and Table 9-1]. The reason is that $B$ and $L$ are coordinates computed from a field model, and the flux tables are indexed in the coordinates of the field used to build them. Running the models with (B, L) from IGRF-2025 places a spacecraft on a different row of the table from the one its 1960s counterpart would have occupied. Because the field has weakened since then, a point at 513 km in the modern field has lower $B$ than it had in the old one, which reads as a position closer to the belt's equator and a higher flux. Section 3.6 shows the error is a factor of three for EOSAT-1.

Using the old field has a cost of its own: the old field puts the South Atlantic Anomaly where it was in the 1960s, tens of degrees east of where it is now (Chapter 2). ECSS-E-ST-10-04 therefore requires the drift of the SAA to be included in any analysis of it, and suggests as a first approximation translating orbit positions eastward by 0.3° of longitude per year since 1960 before accessing the models [cl. 9.2.1.1e]. For EOSAT-1's epoch (2026.64) the translation is 20.0°. The combination is the ECSS method: old field, old maps, and a longitude correction for the field's drift.

The standard also says which version to fly. The solar-minimum or solar-maximum version shall be chosen to match the activity of the mission phase, and where a mission is not clearly in either phase a conservative analysis can use AE-8 MAX for electrons and AP-8 MIN for protons in all periods [ECSS-E-ST-10-04, cl. 9.2.1.1c and note to 9.2.1.1d]. The pairing is conservative because electron fluxes in the outer belt are higher at solar maximum in the model, while proton fluxes at low altitude are higher at solar minimum. EOSAT-1 flies in the declining phase, which Chapter 1 showed lies inside the standard's seven active years; a strict reading would use the MAX versions, which give lower proton fluence. This volume follows the conservative note and uses AP-8 MIN with AE-8 MAX as the baseline, and shows the other versions as sensitivity.

IRBEM implements both models and the field models of Table 9-1. Its routine `fly_in_nasa_aeap1` takes a position and time, computes $B/B_0$ and L in the field model that belongs to the chosen map, and returns integral or differential flux at up to 25 energies per call. A check in `analysis/ch03_trapped_spectra.py` confirms that the result does not depend on the date supplied: the same positions evaluated for 1970 and for 2026 return identical fluxes, as they must if the field model is the fixed one of Table 9-1.

### 3.4.2 IRENE AE9/AP9/SPM: statistics, percentiles and Monte Carlo scenarios

The AE9, AP9 and SPM models, distributed by AFRL as IRENE (International Radiation Environment Near Earth), replace the single average maps of AE-8 and AP-8 with statistical descriptions built from a much larger set of measurements, including data from recent decades [IRENE]. They cover trapped protons, trapped electrons and the lower-energy space plasma, and they report flux as a statistical distribution: a mean, chosen percentiles (for example the 50th, 75th and 95th), and Monte Carlo scenarios that sample the variability in time and the uncertainty in the underlying data. The model paper by Ginet and colleagues describes the construction [GINET2013], but it is a closed publication and appears here as further reading only; the software and its documentation are free after registration on the AFRL Virtual Distributed Laboratory, approved for public release, though not redistributable.

A percentile from AE9 or AP9 needs care in interpretation. The 95th percentile flux at a point is the value exceeded 5 % of the time, or at the 5 % uncertainty level, depending on the mode; a mission fluence built from 95th percentile fluxes everywhere is more conservative than the 95th percentile of the mission fluence, because the two are not exceeded at the same time everywhere. The Monte Carlo mode addresses this by generating many realisations of the whole mission environment and taking the percentile of the resulting fluence, which is the quantity a design margin should rest on. For dose, a common choice is the 95th percentile of the Monte Carlo mission fluence; for single-event rates a mean environment with a separate worst-case analysis is more usual (Chapter 7).

ECSS-E-ST-10-04C Rev.1 names AE-8 and AP-8 as the standard models for Earth orbits other than geostationary and navigation orbits [cl. 9.2.1.1a], and mentions other models only for information [cl. 9.2.1.2.3]. This volume follows the standard and the decision recorded in the plan: AE-8 and AP-8 are the baseline because they are open, redistributable and run in IRBEM, and AE9/AP9 is described as the modern comparison that a reader with an AFRL account should run for the same orbit (Problem 3.5). The question of whether IRENE should become the baseline is open with the author.

### 3.4.3 What ECSS-E-ST-10-04 asks for

Clause 9.3 of the standard lists what a mission radiation environment specification contains. For trapped radiation it asks for:

1. mission-average proton and electron energy spectra from the chosen models, for the mission's orbit and time;
2. maximum instantaneous trapped electron and proton spectra, for internal charging and sensor interference;
3. the orbital time behaviour of the belt fluxes if a sensor is susceptible to background;
4. the uncertainties of the models as applied to the mission, which shall be included in the risk assessment;
5. the evolution of the orbit, natural or commanded, over the mission [ECSS-E-ST-10-04, cl. 9.3b and c to e].

For worst-case electron fluxes in internal-charging analysis in Earth orbits the standard requires the FLUMIC model [cl. 9.2.1.3], which Chapter 9 uses. Items 1 and 3 are computed in Section 3.6; item 2 is taken up in Chapters 7 and 9, item 4 in the uncertainty discussion of Section 3.6 and in Chapter 16, and item 5 matters for EOSAT-1 only at disposal, when the perigee is lowered to 390 km (O1, *Spacecraft Mission Operations*, Chapter 19), which reduces the trapped flux further.

---

## 3.5 Orbit-averaged spectra and fluence

The trapped flux at a spacecraft in LEO changes from zero to thousands of particles per square centimetre per second within minutes, but cumulative effects (dose, displacement damage, the number of proton upsets) depend only on the time integral. The orbit-averaged integral flux above energy $E$ is

$$\bar J(>E) = \frac{1}{N}\sum_{k=1}^{N} J(>E;\,\mathbf{r}_k, t_k)$$

for $N$ positions sampled uniformly in time, and the mission fluence over a duration $T$ is $\Phi(>E) = \bar J(>E)\,T$. The differential spectrum is $j(E) = -d\bar J/dE$, which the models can return directly or which can be obtained by differencing the integral spectrum.

The accuracy of the average depends on the sample, the time step and the altitude. The sample must cover all longitudes and latitudes the orbit visits in the right proportions. For a sun-synchronous orbit the ground track drifts in longitude each day, and seven days at 60 s give 10 080 points covering every SAA pass geometry many times; for a precessing orbit at another inclination the sample must also cover the full cycle of the node relative to the SAA. The time step must be short compared with an SAA pass (about 10 minutes), which 60 s satisfies. And the altitude used must be the real geodetic altitude above the model's reference surface, because the flux at the bottom of the inner belt changes by a factor of about three per 100 km (Section 3.6).

The averages computed this way are omnidirectional. Real fluxes at low altitude are strongly anisotropic: the particles seen at 513 km are all near their mirror points, so they arrive nearly perpendicular to the field, and in the SAA there is also an east–west asymmetry because protons arriving from the west have their guiding centres at higher altitude, where the density is lower and the flux is higher. A shielding analysis that treats the flux as isotropic (Chapter 6) is standard practice and usually adequate, but a detector with a narrow field of view can see much more or much less than the omnidirectional average suggests.

Finally, the fluence is a long-term average. AE-8 and AP-8 say nothing about the day-to-day variability, which for outer-belt electrons is orders of magnitude, so the mission fluence is a sound basis for dose and displacement damage but not for worst-case charging or instantaneous upset rate, which need the worst-case models named in Section 3.4.3.

---

## 3.6 Worked example: EOSAT-1 trapped spectra

**Task.** Compute the orbit-averaged trapped proton and electron spectra and the mission fluences for EOSAT-1 by the ECSS method; quantify the share of proton fluence received in the South Atlantic Anomaly and of electron fluence at high latitude; and show the sensitivity to the model version, to the field model and to altitude and inclination.

**Inputs.**

- TLE from `orbit.yaml`, epoch 2026-08-20 12:00 UTC; SGP4 for 7 days at 60 s (10 080 points); WGS-84 geodetic altitude (mean 505.8 km).
- AP-8 MIN and MAX at 18 proton energies from 0.1 to 400 MeV; AE-8 MAX and MIN at 14 electron energies from 0.04 to 7 MeV; integral flux [SAWYER1976; VETTE1991].
- IRBEM `fly_in_nasa_aeap1` with the Table 9-1 field models; orbit longitudes translated eastward by 0.3° per year × (2026.64 − 1960) = 20.0° [ECSS-E-ST-10-04, cl. 9.2.1.1b and e] (method A, baseline).
- For comparison: the same without the translation (method A0); and (B, L) from IRBEM's IGRF for 2025 fed to the AE-8/AP-8 tables (method B).
- Mission durations: two-year active phase (`prop.yaml`) and three-year design life (`eps.yaml`; series baseline).
- An SAA box of latitude 60° S to 10° N and longitude 110° W to 40° E, used only to attribute fluence to the anomaly.

**Method.** Evaluate the models at every point of the track, average, multiply by the mission duration, and attribute fluence to regions. Script: `analysis/ch03_trapped_spectra.py` (it uses the shared helper `analysis/ch01_04_common.py`). No C2O tool for trapped radiation exists yet; `tools/raddose`, proposed in this volume's TOOLS.md, will wrap the same steps.

**Results: spectra and fluence.** Table 3.1 gives the orbit-averaged integral fluxes and mission fluences at selected energies; Figure 3.1 plots the full spectra.

**Table 3.1** — EOSAT-1 orbit-averaged trapped integral flux and mission fluence, ECSS method (AP-8 MIN and AE-8 MAX, Table 9-1 fields, 0.3° per year SAA translation).

| Particle | Energy | Flux > E (cm⁻² s⁻¹) | Fluence > E, 2 years (cm⁻²) | Fluence > E, 3 years (cm⁻²) |
|---|---|---|---|---|
| Protons | > 1 MeV | 106.4 | 6.72 × 10⁹ | 1.01 × 10¹⁰ |
| | > 10 MeV | 25.09 | 1.58 × 10⁹ | 2.38 × 10⁹ |
| | > 30 MeV | 18.37 | 1.16 × 10⁹ | 1.74 × 10⁹ |
| | > 50 MeV | 15.02 | 9.48 × 10⁸ | 1.42 × 10⁹ |
| | > 100 MeV | 8.69 | 5.49 × 10⁸ | 8.23 × 10⁸ |
| | > 200 MeV | 2.80 | 1.76 × 10⁸ | 2.65 × 10⁸ |
| Electrons | > 0.1 MeV | 83 509 | 5.27 × 10¹² | 7.91 × 10¹² |
| | > 0.5 MeV | 7953 | 5.02 × 10¹¹ | 7.53 × 10¹¹ |
| | > 1 MeV | 2465 | 1.56 × 10¹¹ | 2.33 × 10¹¹ |
| | > 2 MeV | 461 | 2.91 × 10¹⁰ | 4.37 × 10¹⁰ |
| | > 3 MeV | 81.5 | 5.14 × 10⁹ | 7.72 × 10⁹ |
| | > 5 MeV | 0.87 | 5.47 × 10⁷ | 8.21 × 10⁷ |

*[Source: computed in `analysis/ch03_trapped_spectra.py` with AP-8 and AE-8 through IRBEM.]*

![Figure 3.1](figures/out/fig_d3_03_1_spectra.png)

**Figure 3.1** — Orbit-averaged integral trapped spectra for EOSAT-1: protons (left) from AP-8 MIN and MAX, electrons (right) from AE-8 MAX and MIN, all by the ECSS method; dashed lines show AP-8 MIN and AE-8 MAX evaluated with (B, L) from the 2025 IGRF instead of the Table 9-1 fields.

*[Source: computed by the author, `figures/scripts/fig_d3_03_1_spectra.py`.]*

The proton spectrum is hard: the flux above 100 MeV is 35 % of the flux above 10 MeV, and above 200 MeV it is still 11 %. The electron spectrum falls steeply above 2 MeV, and AE-8 MAX gives almost nothing above 5 MeV at this altitude. AP-8 extends to 400 MeV, so the integral flux above 400 MeV is zero by construction.

**Results: where the fluence is collected.** Figures 3.2 and 3.3 map the integral fluxes at 513 km and Figure 3.4 shows them along the first day of the track.

![Figure 3.2](figures/out/fig_d3_03_2_ap8_map.png)

**Figure 3.2** — AP-8 MIN integral proton flux above 10 MeV at 513 km, evaluated with the Jensen–Cain 1960 field and locations translated 20.0° eastward for 2026.64 (ECSS-E-ST-10-04 cl. 9.2.1.1e). White areas have a flux below 1 cm⁻² s⁻¹. Coastlines from Natural Earth (public domain).

*[Source: computed by the author, `figures/scripts/fig_d3_03_2_ap8_map.py`.]*

![Figure 3.3](figures/out/fig_d3_03_3_ae8_map.png)

**Figure 3.3** — AE-8 MAX integral electron flux above 1 MeV at 513 km, by the same method; white areas have a flux below 10 cm⁻² s⁻¹. The two high-latitude bands are the horns of the outer belt; the southern lobe over the South Atlantic is the inner-belt electron population in the SAA.

*[Source: computed by the author, `figures/scripts/fig_d3_03_3_ae8_map.py`.]*

![Figure 3.4](figures/out/fig_d3_03_4_timeline.png)

**Figure 3.4** — AP-8 MIN proton flux above 10 MeV (top) and AE-8 MAX electron flux above 1 MeV (bottom) along the first 24 hours of EOSAT-1's track from 2026-08-20 12:00 UTC; shading marks the SAA attribution box.

*[Source: computed by the author, `figures/scripts/fig_d3_03_4_timeline.py`.]*

Protons above 10 MeV are present for only 6.8 % of the orbit time, in about 10.3 passes per day with a flux above 1 cm⁻² s⁻¹, and the flux reaches 2442 cm⁻² s⁻¹ at the centre of the anomaly. The SAA box contains 99.998 % of the proton fluence above 10 MeV and 98.7 % above 1 MeV, while EOSAT-1 spends 16.3 % of its time inside the box. Electrons are different: the box holds only 21.5 % of the fluence above 1 MeV, and the remaining 78.5 % is collected in the horns. Electrons above 1 MeV exceed 10³ cm⁻² s⁻¹ for 16.0 % of the time (13.4 % of the time outside the SAA box), and the highest flux on the track is 81 864 cm⁻² s⁻¹.

The planning expectation stated in the volume's plan was that the SAA share of proton fluence would exceed 90 %. The calculation confirms it with a large margin: for EOSAT-1 the trapped-proton environment is entirely an SAA environment. For electrons the expectation is reversed, and anything that depends on electron fluence (surface dose behind thin shields, internal charging, detector noise) is driven by the high-latitude passes.

**Results: the ground stations and the horns.** Over seven days EOSAT-1 makes 77 passes over Troll, 70 of which include at least one minute with electrons above 1 MeV exceeding 10³ cm⁻² s⁻¹; during 49.7 % of the time Troll can see the spacecraft, the electron flux is above that level. At O'Higgins all 56 passes touch the horn and the fraction is 56.3 %. Svalbard, at 76° invariant latitude and poleward of the horn, shows 62 of 89 passes and 17.9 % of the time. An operations team watching a star tracker or detector during a southern-station pass will routinely see the electron background rise; Chapter 16 uses this to separate environmental noise from equipment faults.

**Results: sensitivity.** Table 3.2 collects the comparisons.

**Table 3.2** — Sensitivity of EOSAT-1's orbit-averaged trapped flux to model version, field model, altitude and inclination.

| Case | Protons > 10 MeV (cm⁻² s⁻¹) | Electrons > 1 MeV (cm⁻² s⁻¹) |
|---|---|---|
| Baseline: AP-8 MIN, AE-8 MAX, ECSS method | 25.09 | 2465 |
| AP-8 MAX / AE-8 MIN, ECSS method | 15.75 (0.63 ×) | 1340 (0.54 ×) |
| Without the 0.3° per year translation (A0) | 24.65 (0.98 ×) | 2463 (1.00 ×) |
| (B, L) from 2025 IGRF instead of Table 9-1 fields (B) | 79.03 (3.15 ×) | 3161 (1.28 ×) |
| Circular orbit, 97.39°, 400 km | 9.76 | 1790 |
| Circular orbit, 97.39°, 513 km | 27.83 | 2606 |
| Circular orbit, 97.39°, 600 km | 52.43 | 3366 |
| Circular orbit, 97.39°, 800 km | 160.6 | 5531 |
| Circular orbit, 513 km, 30° / 45° / 51.6° / 60° | 47.1 / 55.0 / 44.0 / 34.6 | 93 / 487 / 1514 / 2736 |

*[Source: computed in `analysis/ch03_trapped_spectra.py`.]*

The solar-cycle version changes the proton result by a factor of 1.6 and the electron result by 1.8, which is comparable to the factor-of-two model uncertainty, so the choice of version is a real engineering decision; the conservative pair costs a factor of about 1.6 in proton fluence relative to a strict "active years" reading. The SAA translation hardly changes the orbit average for a sun-synchronous orbit, because the orbit samples all longitudes equally; what it changes is where the flux is collected. The flux-weighted centroid of the >10 MeV proton flux inside the box moves from 32.9° S, 30.9° W without the translation to 33.0° S, 51.0° W with it, so the translation matters for any analysis tied to geography (instrument switching, upset maps, comparison with on-board counters), and not for total fluence.

Running the models with the modern field is the largest error. It raises the >10 MeV proton flux by a factor of 3.15, more than the stated model uncertainty, because the weakened modern field places EOSAT-1 on table entries closer to the belt's equator. It also puts the flux centroid at 31.9° S, 38.7° W. This is the error that the ECSS requirement to use the Table 9-1 fields is there to prevent, and it is easy to make: a script that computes (B, L) with IGRF for other purposes and passes them to the trapped-particle routine produces it.

The altitude sweep shows how steep the inner belt's lower edge is. The >10 MeV flux rises by a factor of 2.9 from 400 to 513 km, 1.9 from 513 to 600 km, and 3.1 from 600 to 800 km, so a few tens of kilometres of altitude error change the proton fluence by tens of per cent. The circular orbit at a nominal 513 km gives 1.11 times the flux of the real TLE track, because its geodetic altitude, measured from the WGS-84 ellipsoid, is higher on average than the TLE's 505.8 km. The inclination sweep shows the trapped-proton fluence peaking near 45°, where an orbit spends the largest share of its time over the SAA's latitudes, and falling for polar orbits, which cross the anomaly quickly; an equatorial orbit at 513 km misses it entirely. Electron flux rises steadily with inclination up to about 75° as more of the horns are crossed.

**Sanity checks.**

- *Implementation.* The batch IRBEM call used here reproduces SpacePy's single-point `get_AEP8` exactly at the point of maximum flux (3706.8 cm⁻² s⁻¹ for both, method B). The model-field result does not depend on the date supplied (difference 0.0 between 1970 and 2026 inputs).
- *Consistency of differential and integral output.* Integrating AP-8 MIN differential flux from 10 to 30 MeV on a 21-point grid gives 6.77 cm⁻² s⁻¹ against 6.74 cm⁻² s⁻¹ from the difference of the integral fluxes, a 0.4 % difference from the trapezoidal rule.
- *Monotonicity.* All integral spectra decrease with energy.
- *Physical expectation.* The SAA share of proton fluence exceeds 90 % (it is 99.998 % above 10 MeV); the electron share at high latitude dominates; AP-8 MAX gives less proton flux than AP-8 MIN at this altitude; and the fluxes fall to zero at the models' upper energy limits.
- *Cross-volume consistency.* The values in Table 3.1 agree with the trapped spectra computed independently for the effects chapters in `analysis/ch06_orbit_spectra.py`, which uses the same method.

**External benchmark (to be completed).** The plan calls for a comparison of the >10 MeV proton and >1 MeV electron fluxes with a SPENVIS run for the same TLE [SPENVIS], to within 10 %, as the validation case for `tools/raddose` (Appendix C). SPENVIS needs a personal account and the run has not yet been made for this draft; the comparison is listed as an open item in the chapter's change log.

**Uncertainty to carry into the specification.** The trapped-particle models are accurate to about a factor of 2 [ECSS-E-ST-10-04, Annex I.1.3.2]; the solar-cycle version adds a factor of 1.6 for protons; and the method error of using a modern field would add a factor of 3 if it were made. The environment specification (Appendix D) states the AP-8 MIN/AE-8 MAX fluence of Table 3.1 as the design value, names the factor-of-two model uncertainty, and leaves the margin to the radiation design margin of ECSS-E-ST-10-12 applied in Chapter 6, which is where the standards place it.

---

## Summary

The radiation belts are populations of particles trapped on closed drift shells: an inner belt at L of about 1.1 to 2.5 dominated by protons up to several hundred MeV, an outer belt at L of about 3 to 7 dominated by electrons up to a few MeV, and a slot between them. A spacecraft in low Earth orbit meets the inner belt only in the South Atlantic Anomaly and the outer belt only in its high-latitude horns. AP-8 and AE-8 are the standard models of ECSS-E-ST-10-04; they must be run with the 1960s field models they were built on, with orbit positions translated eastward 0.3° per year since 1960 to follow the anomaly's drift. AE-8 MAX with AP-8 MIN is the conservative pair. AE9 and AP9 give statistical distributions and Monte Carlo scenarios and are the modern comparison.

For EOSAT-1 the ECSS method gives an orbit-averaged flux of 25.1 protons cm⁻² s⁻¹ above 10 MeV and 2465 electrons cm⁻² s⁻¹ above 1 MeV, and two-year fluences of 1.58 × 10⁹ and 1.56 × 10¹¹ cm⁻². Essentially all the proton fluence (99.998 % above 10 MeV) is collected in the SAA, during 6.8 % of the time, while 78.5 % of the electron fluence above 1 MeV is collected in the horns. Using the modern field with the old maps would overstate the proton flux by a factor of 3.15, more than the models' factor-of-two uncertainty.

---

## Problems

Answers are given in brackets; the scripts are `analysis/ch03_trapped_spectra.py` and, for Problem 3.1, `analysis/ch02_igrf_track.py`.

**3.1** For a 10 MeV proton mirroring at the magnetic equator on the L = 1.2 shell, compute the gyroradius and the gradient-drift period in a centred dipole with the 2026 moment. How many times does it circle the Earth during one SAA pass of 11 minutes? [26.7 km; 211.6 s; about 3.1 drifts.]

**3.2** Compare EOSAT-1's orbit-averaged AP-8 MIN flux above 10 MeV for circular sun-synchronous orbits at 400, 513 and 800 km, and the two-year fluence at each. [9.76, 27.8 and 160.6 cm⁻² s⁻¹; 6.16 × 10⁸, 1.76 × 10⁹ and 1.01 × 10¹⁰ cm⁻².]

**3.3** Sweep the inclination of a 513 km circular orbit from 0° to 97.39°. At which inclination is the trapped-proton flux above 10 MeV largest, and why does a polar orbit receive less? [Maximum near 45°, 55.0 cm⁻² s⁻¹, against 27.8 at 97.39°; the polar orbit crosses the SAA's latitudes quickly and spends much of its time at high latitude where there are no trapped protons at this altitude.]

**3.4** Explain why AE-8 MAX and AP-8 MIN form the conservative pair, and compute by how much the pair raises EOSAT-1's flux of protons above 10 MeV and electrons above 1 MeV relative to AP-8 MAX and AE-8 MIN. [Electron fluxes in the model are higher at solar maximum, low-altitude proton fluxes at solar minimum; factors of 1/0.628 = 1.59 for protons and 1.84 for electrons.]

**3.5** An AP9 run gives the 95th percentile of the Monte Carlo two-year fluence of protons above 10 MeV. Explain what that number means and why it differs from a fluence built from 95th percentile fluxes at every point. If the 95th percentile turned out to be twice the AP-8 MIN value of Table 3.1, what fluence would the specification carry? [It is the fluence exceeded in 5 % of realisations of the whole mission; percentile fluxes at every point are not exceeded simultaneously, so their sum is more conservative. 3.17 × 10⁹ cm⁻².]

**3.6** What share of EOSAT-1's passes over Troll and over O'Higgins include outer-belt electron fluxes above 1 MeV exceeding 10³ cm⁻² s⁻¹? Why is Svalbard less affected? [Troll 70 of 77 passes (91 %), O'Higgins 56 of 56; Svalbard, at 76° invariant latitude, lies poleward of the horn, 62 of 89 passes.]

**3.7** A student computes EOSAT-1's trapped fluence by evaluating (B, L) with IGRF and passing them to AP-8 MIN. By what factor is the >10 MeV proton fluence wrong, and in which direction? Which ECSS clause prevents the error? [Too high by a factor of 3.15; ECSS-E-ST-10-04 cl. 9.2.1.1b and Table 9-1.]

**3.8** EOSAT-1's disposal lowers the perigee to 390 km while the apogee stays near 513 km. Using the altitude sweep of Table 3.2, estimate roughly how the orbit-averaged >10 MeV proton flux of the disposal orbit compares with the operational orbit, assuming the SAA passes are sampled uniformly around the elliptical orbit. [Between the 400 km and 513 km circular-orbit values, 9.8 and 27.8 cm⁻² s⁻¹; their mean, about 19 cm⁻² s⁻¹, is roughly 0.7 of the 513 km value. A full calculation needs the elliptical track.]

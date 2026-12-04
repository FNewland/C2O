# Chapter 11 — Dark and Quiet Skies

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 7 (orbit geometry, Sun angles and eclipses) and Chapter 13 (the link budget). The radio-frequency side of EOSAT-1 is designed in S8, *Spacecraft Communications*, and licensed under L1, *Space Law, Licensing and Export*; this chapter takes from them only what bears on the sky. Optical brightness modelling is introduced here from first principles.

The night sky is shared by more users than the orbit is. Astronomers need it dark and radio-quiet to observe the Universe; people everywhere look at it, and for many communities it carries knowledge and meaning that predate any space programme. A satellite affects both in two ways: it reflects sunlight, so that at twilight it appears as a moving point of light that streaks across astronomical images, and it transmits, so that its signals and their unwanted side-products reach radio telescopes built to detect emissions a billion times weaker. One small satellite is a minor addition to a sky crossed by thousands of others. The obligations in this chapter are written for the whole population of satellites, and a small mission meets them chiefly by knowing its own brightness and emissions and sharing that knowledge. The chapter develops the reflection models, computes EOSAT-1's apparent magnitude and compares it with the recommended limit, checks its two transmitters against the radio-astronomy protection criteria, and sets out what ESA's requirement asks a designer to verify and to publish.

## Learning outcomes

After working through this chapter you will be able to:

1. Explain how satellites affect optical and radio astronomy and the non-scientific night sky.
2. Compute a satellite's apparent magnitude from its geometry, reflectance and viewing geometry, and compare it with the recommended limit.
3. Identify the radio-astronomy protection measures and the ITU recommendations behind them, and estimate the attenuation of unwanted emissions a transmitter needs.
4. State the operator recommendations of the Dark and Quiet Skies process and ESA's verification approach.
5. Assess EOSAT-1's brightness and its S-band and UHF emissions, and write the data-sharing statement ESA asks for.

---

## 11.1 The sky as a shared resource

The United Nations Committee on the Peaceful Uses of Outer Space took up the question through a series of conferences organised by its Office for Outer Space Affairs, the International Astronomical Union and Spain. An online workshop from 5 to 9 October 2020 produced draft recommendations, which six sponsors (Chile, Ethiopia, Jordan, Slovakia, Spain and the IAU) submitted to the Committee's Scientific and Technical Subcommittee in April 2021 [DQSCRP17]. The full report of the first conference, *Dark and Quiet Skies for Science and Society*, covers optical astronomy, radio astronomy, dark-sky oases and the bioenvironment as well as satellite constellations, and is published under an open licence [DQS2022]. A second conference in October 2021 reviewed the feasibility of the recommendations with industry [DQS2-2022].

The recommendations to satellite operators are grouped as follows [DQSCRP17, Sat_Con-4 to Sat_Con-6]:

- **Orbit.** Minimise operating altitude first: satellites in higher shells are illuminated for longer during the night and appear more in focus to telescopes, and orbits of about 600 km or below are a compromise between brightness and the length of time satellites are lit. Then minimise the number of satellites, and the time spent in orbit when not in service.
- **Brightness.** Make every satellite appear fainter than 7.0 Vmag + 2.5 log₁₀(altitude/550 km), with a minimum value corresponding to a maximum brightness of Vmag 7, in all flight phases, which keeps it invisible to the unaided eye; minimise specular flares; be able to change attitude to reduce brightness towards an observatory for time-critical observations.
- **Radio.** Keep antenna sidelobe emissions low enough that indirect illumination of radio observatories and radio-quiet zones does not interfere, individually or in aggregate, and never illuminate them directly with a main beam.
- **Data.** Provide timely data to the astronomy community: spacecraft design, brightness, orbital profiles, attitude and predicted and real-time trajectories.

ESA turned these into requirements in 2023. A developer must quantify the visual brightness of the design; a constellation must also propose and implement mitigation; the Radio Astronomy Service must be protected in compliance with the ITU Radio Regulations and with ECSS-E-ST-50-05; and the developer and operator must make data available on demand, including brightness data, antenna diagrams, orbital profiles and orbital elements [ESSBSTU007, 5.6 a–d]. In November 2026 ESA published a clarification of how it expects these requirements to be verified [ESADQS2026], which §11.4 follows.

*[Source: DQSCRP17 paras 24–26; DQS2022; ESSBSTU007 clause 5.6; ESADQS2026]*

This chapter deals with the scientific sky. The cultural and Indigenous relationships with the night sky, which the Dark and Quiet Skies report treats under the bioenvironment and society, are real stakeholders of the same resource; doing them justice needs community-authored sources that this volume does not yet have (PLAN open question 6).

## 11.2 Brightness

### 11.2.1 Reflection models

A satellite is seen because it reflects sunlight. Let $E_\odot$ be the solar irradiance at the satellite, $\hat{l}$ the unit vector from the satellite towards the Sun and $\hat{v}$ the unit vector from the satellite towards the observer. The light reflected towards the observer per unit solid angle is the radiant intensity $I$, and the observer at distance $d$ receives an irradiance $E_{sat} = I/d^2$. It is convenient to write $I = E_\odot\,f_r(\hat{l},\hat{v})$, where $f_r$, with units of m²/sr, depends only on the satellite's geometry and surfaces. The apparent magnitude then follows from the definition of the magnitude scale, a factor of 100 in irradiance for 5 magnitudes, referenced to the Sun:

$$m_{sat} = m_\odot - 2.5\log_{10}\frac{E_{sat}}{E_\odot} = m_\odot - 2.5\log_{10}\frac{f_r(\hat{l},\hat{v})}{d^2}$$

with $m_\odot$ = −26.76, the Sun's apparent magnitude in the Johnson V band [Willmer2018]. ESA's compliance verification guidelines use exactly this structure [ESSBHBU002, §4.6].

For a flat facet of area $A$ and unit normal $\hat{n}$, two reflection terms are used [ESSBHBU002, §4.6]. A Lambertian (perfectly diffuse) surface of diffuse reflectance $\rho_d$ scatters

$$f_d = \frac{\rho_d}{\pi}A\,(\hat{n}\cdot\hat{l})(\hat{n}\cdot\hat{v})$$

written here with the Lambertian factor $1/\pi$ made explicit (ESA's handbook absorbs it into its coefficient). A shiny surface, such as the coverglass of a solar cell, adds a lobe around the mirror direction $\hat{r} = 2(\hat{n}\cdot\hat{l})\hat{n}-\hat{l}$. The Phong model represents it as

$$f_s = \rho_s\,\frac{N+2}{2\pi}\,A\,(\hat{n}\cdot\hat{l})\,(\hat{r}\cdot\hat{v})^N$$

with specular reflectance $\rho_s$ and shininess exponent $N$; the normalising factor $(N+2)/2\pi$ keeps the reflected energy equal to $\rho_s$ whatever the lobe width. Both terms apply only when the facet faces both the Sun and the observer ($\hat{n}\cdot\hat{l}>0$, $\hat{n}\cdot\hat{v}>0$), and $f_r$ for the satellite is the sum over its facets. Self-shadowing between facets is ignored at this level.

Two closed forms provide checks. A flat plate seen face-on and lit face-on gives $f_d = \rho_d A/\pi$. A Lambertian sphere of cross-section $A$ and reflectance $\rho$ seen at phase angle $\phi$ (the angle at the satellite between the Sun and the observer) gives

$$f_r(\phi) = \frac{2\rho A}{3\pi^2}\left[\sin\phi + (\pi-\phi)\cos\phi\right]$$

which is brightest at $\phi$ = 0 (full phase) and vanishes at $\phi$ = 180°. A tumbling object is often modelled as a sphere of its mean cross-section; ESA's early-phase screening does exactly that, maximising $f_r$ at $\phi$ = 0 and minimising the distance to the orbital altitude to obtain a brightest case [ESSBHBU002, §4.6.1 b(a)].

### 11.2.2 Apparent magnitude and the recommendation

The recommendation reads [DQSCRP17, Sat_Con-5]:

$$m_{sat} \ge \max\left[7.0,\; 7.0 + 2.5\log_{10}\frac{h}{550\ \mathrm{km}}\right]$$

The altitude term comes from the work behind the recommendation, which derived acceptable thresholds for the Vera C. Rubin Observatory at 550 km and rescaled them to other altitudes [ESSBHBU002, §4.6]. At 1 200 km it gives 7.85: a satellite higher up must be fainter, because it moves more slowly across the sky, leaves a brighter trail per pixel and is lit for more of the night. Below 550 km the formula alone would allow brighter satellites, 6.92 at EOSAT-1's 513 km and 6.63 at 390 km, but the floor caps the allowed brightness at magnitude 7, the limit of unaided-eye visibility in a dark sky. ESA's requirement quotes the floor in the same words [ESSBSTU007, 5.6 a, Note]. For EOSAT-1 the governing limit is therefore 7.0 Vmag, and the formula's 6.92 is overridden by the floor.

*[Source: DQSCRP17 Sat_Con-5; ESSBSTU007 5.6 a; analysis/ch11_brightness.py (B1)]*

Figure 11.1 shows why the recommendation weighs on large satellites and much less on small ones. At zenith, at the 75° phase angle that the Dark and Quiet Skies report uses to normalise observations (the Sun 15° below the horizon, half-way through astronomical twilight) [DQS2022, App. D.2.3.1], a diffuse sphere with EOSAT-1's tumbling area of 0.214 m² and its area-weighted reflectance of 0.223 has magnitude 7.62 at 513 km; a sphere of 6 m², the average cross-section of an active LEO payload used in ESA's conjunction statistics [ESASER2026, §3.5], has magnitude 4.0. The small spacecraft is fainter than the limit everywhere above 385 km; the average payload is far brighter at every altitude shown.

![Figure 11.1](figures/out/fig_l2_11_1_mag_alt.png)

**Figure 11.1** — Apparent magnitude at zenith (phase angle 75°) against altitude for diffuse spheres of 0.214 m² (EOSAT-1's tumbling area) and 6 m² (average active LEO payload, ESASER2026), reflectance 0.223, with the recommendation 7.0 + 2.5 log₁₀(h/550 km) (dashed) and its Vmag 7 floor (solid). Larger magnitudes are fainter; the shaded region is brighter than recommended.

*[Source: analysis/ch11_brightness.py (B5)]*

### 11.2.3 Worked Example 11.1: the limit at 513 km

**Inputs.** Altitude 513 km [C, orbit.yaml]; recommendation of DQSCRP17 and ESSB-ST-U-007 5.6 a.

**Method and result.** $7.0 + 2.5\log_{10}(513/550) = 7.0 - 0.0755 = 6.92$; with the floor, the limit is max(7.0, 6.92) = 7.0 Vmag.

**Check.** At $h$ = 550 km both expressions give 7.0, and the formula crosses the floor there, as Figure 11.1 shows.

### 11.2.4 Worked Example 11.2: EOSAT-1's magnitude

**Inputs.**

- Facets from geometry.yaml and tcs.yaml [C]: the six bus faces (±X 0.0827 m², ±Y 0.0366 m², ±Z 0.0226 m²) and the two deployed wings (0.143 m² each side), with each face's coating fractions and solar absorptivities (cells α = 0.91, white Z-93 paint α = 0.17, aperture baffle α = 0.90, bare circuit board on the wing backs α = 0.75).
- Reflectance of each coating $1-\alpha$, of which 20 % is specular on cell areas and the rest diffuse [EXTENSION X-8]; Phong exponent $N$ = 100 [ASSUMPTION].
- Attitude: NOMINAL, with +X along the velocity, +Z to the zenith (payload boresight −Z to nadir) and the wings rotated about +Y to track the Sun (normal +X at 0°, +Z at 90°) [C, geometry.yaml]; and, for the post-operational phase, random tumbling with the wings frozen at 0°.
- Orbit: the orbit.yaml TLE propagated with SGP4 for a full year from its epoch at 30 s steps; Sun position from the low-precision formula of the Astronomical Almanac; cylindrical Earth shadow.
- Observers: the six reference observatories that ESA's clarification recommends: the Very Large Telescope (Chile), Mauna Kea (Hawaii), Roque de los Muchachos (La Palma), Yunnan Observatory (China), Vainu Bappu Observatory (India) and the Southern African Large Telescope [ESADQS2026, slides 4–5].
- A sample counts when the satellite is sunlit and at least 10° above the observer's horizon and the Sun is at least 12° below it [ASSUMPTION].

**Method.** `analysis/ch11_brightness.py` sums the facet intensities for each sample and converts to magnitude (B2, B3). The checks reproduce the flat-plate value $\rho A/\pi$ = 0.07958 m²/sr for $\rho$ = 0.25 and $A$ = 1 m², and the Lambert-sphere phase function at 60° (0.03877 closed form, 0.0387 by Monte Carlo over 200 000 facet orientations).

**Results.**

*Screening bound.* EOSAT-1's area-weighted reflectance over its 0.8558 m² of external surface is 0.223. ESA's early-phase bound, a Lambert sphere of the tumbling area at $\phi$ = 0 and $d$ = 513 km, gives 6.78: brighter than the 7.0 limit. A screening at the brightest conceivable geometry does not clear EOSAT-1.

*Physical bound.* The screening geometry cannot occur at night. For the satellite to be overhead and sunlit while the observer is in darkness, the Sun must be less than about 22° below the observer's horizon at 513 km, which puts the phase angle at 67.8° or more. At zenith in the nominal attitude the facet model gives 7.44 at a phase angle of 67.5° and 7.87 at 75°; the equivalent sphere gives 7.46 at 67.5°. At the edge of the physically possible geometry EOSAT-1 is 0.44 magnitudes fainter than the limit.

*One year of passes.* EOSAT-1's orbit, with the ascending node at about 22:00 local time, crosses the night side of the Earth deep in the Earth's shadow. Over the whole year, the satellite is sunlit, at least 10° high and against a sky darker than nautical twilight for 9.5 min at the VLT, 2.0 min at La Palma, 181.5 min at SALT and never at Mauna Kea, Yunnan or Vainu Bappu (Table 11.1). Over those samples its magnitude in the nominal attitude has a median of 11.51 and a brightest value of 9.62; tumbling, a median of 11.74 and a brightest value of 7.67, the brightest samples coming from specular reflections off the cells. No sample in either attitude is brighter than 7.0.

**Table 11.1** — EOSAT-1 brightness statistics over one year from ESA's six reference observatories (sunlit, elevation ≥ 10°, Sun ≤ −12°).

| Observatory | Minutes per year (≥ 10°) | Minutes per year (≥ 20°) | Median, nominal | Brightest, nominal | Brightest, tumbling |
|---|---|---|---|---|---|
| VLT, Chile | 9.5 | 0 | 11.84 | 11.52 | 9.47 |
| Mauna Kea, Hawaii | 0 | 0 | — | — | — |
| Roque de los Muchachos, La Palma | 2.0 | 0 | 12.11 | 12.09 | 10.47 |
| Yunnan, China | 0 | 0 | — | — | — |
| Vainu Bappu, India | 0 | 0 | — | — | — |
| SALT, South Africa | 181.5 | 40.5 | 11.46 | 9.62 | 7.67 |
| All sites | 193.0 | 40.5 | 11.51 | 9.62 | 7.67 |

*[Source: analysis/ch11_brightness.py (B3); observatory coordinates from ESADQS2026]*

![Figure 11.2](figures/out/fig_l2_11_2_passes.png)

**Figure 11.2** — Distribution of EOSAT-1's apparent magnitude over one year of sunlit, dark-sky samples from the six reference observatories, nominal attitude and tumbling, with the 7.0 limit (solid) and the 6.92 formula value (dashed).

**Check.** The zenith equivalent-sphere value at 67.5° (7.46) and the facet model at the same phase (7.44) agree within 0.02 magnitudes, which is a cross-check between two independent geometries. Dimensions: $f_r/d^2$ in m²/sr over m² gives irradiance per unit solar irradiance per steradian, and the magnitude difference is dimensionless.

**Reading the result.** EOSAT-1 meets the brightness recommendation, and it does so mainly because of its orbit. With a 10:00 local time of descending node, the spacecraft is lit against a dark sky only at the southern site with the longest summer twilight geometry, for about three hours a year, and even then it is fainter than 9.6 in its nominal attitude. Two caveats belong in the space debris mitigation report. The tumbling case approaches the limit (7.67) through specular reflection from the cells, whose behaviour rests on the assumed specular fraction and Phong exponent; a measured reflectance distribution of the coverglass would replace both. And the facet model ignores self-shadowing and multiple reflection, which ESA expects to be modelled with three-dimensional geometry from Phase B [ESADQS2026, slide 11].

### 11.2.5 Mitigation: altitude, attitude, coatings, visors

For a satellite that fails the brightness test the levers are, in order of effect: altitude (magnitude grows by 5 log₁₀ of the range ratio, so a satellite at 1 100 km is 1.5 magnitudes fainter at zenith than the same object at 550 km, before the longer illumination is counted); the attitude in twilight, turning the solar arrays edge-on to the observers or raising them out of the Sun–observer plane; dark or diffusing coatings and sunshades (visors) on the Earth-facing surfaces, as the Dark and Quiet Skies report documents for the first generation of constellation mitigations [DQS2022, §6.2]; and avoiding flat, specular surfaces that produce flares, which are the hardest to predict and among the most damaging to imaging. Each lever has a cost: dark coatings absorb sunlight and heat the spacecraft (S2, *Spacecraft Thermal Control*), visors add mass and area (and therefore footprint, Chapter 10), and attitude changes cost power and pointing time. For EOSAT-1 none is needed.

## 11.3 Radio quiet

### 11.3.1 Sidelobes, main-beam illumination and radio-quiet zones

Radio telescopes are high-gain antennas pointed at the sky, and they receive most of their interference through their far sidelobes; main-beam interference matters mainly where it could damage a receiver [RA769, considering f, g]. A satellite transmitter affects them in three ways. Its wanted emission lies in a band allocated to a space service, usually far from the radio-astronomy bands, but if it falls into the main beam of a telescope it can damage the receiver, the risk for which the Dark and Quiet Skies recommendations single out radars and high-power transmitters [DQSCRP17, Rad_Ast-1]. Its unwanted emissions (spurious, out-of-band and intermodulation products) can fall into a radio-astronomy band and arrive through the telescope's sidelobes. And its antenna's own sidelobes spread both kinds of emission over a footprint thousands of kilometres across.

Some administrations protect their observatories with radio-quiet zones, in which emissions are controlled and coordination is required. The first, the United States National Radio Quiet Zone, was created in 1958 and covers 13 100 square miles; ITU-R Report RA.2259 lists such zones worldwide. Three types exist, from zones that prohibit transmission in some bands within a few tens of kilometres (the core of ALMA, 30 km, inside a 120 km coordination zone) to zones that require only coordination in time. Most regulate fixed terrestrial transmitters only and do not bind satellites; the zone around the Square Kilometre Array is an exception [DQS2022, §7.3.4–7.3.5].

### 11.3.2 Protection thresholds

ITU-R Recommendation RA.769-2 sets the levels of interference considered detrimental to radio astronomy. They are calculated for a 0 dBi sidelobe gain (the general representative value for the far sidelobes of a radio telescope) and an integration time of 2 000 s [RA769, §2 and Table 1 notes]. Table 11.2 lists the continuum thresholds for the two radio-astronomy bands nearest EOSAT-1's transmitters.

**Table 11.2** — Threshold levels of interference detrimental to radio-astronomy continuum observations (ITU-R RA.769-2, Table 1, extract).

| Centre frequency (MHz) | Assumed bandwidth (MHz) | pfd threshold $S_H\Delta f$ (dB(W/m²)) | Spectral pfd $S_H$ (dB(W/(m²·Hz))) |
|---|---|---|---|
| 408.05 | 3.9 | −189 | −255 |
| 2 695 | 10 | −177 | −247 |

*[Source: RA769 Table 1; values for 2 000 s integration, single-antenna total-power measurements]*

For a transmitter outside the radio-astronomy bands, the threshold applies to what it puts into those bands, whatever its wanted emission. The engineering quantity is therefore the attenuation of unwanted emissions relative to the carrier that brings the in-band power flux density below the threshold.

### 11.3.3 Worked Example 11.3: EOSAT-1's emissions

**Inputs.** S-band downlink at 2 200 MHz with EIRP 6 dBW (3 dBW reference at 2 W RF plus 3 dBi patch gain) [C, ttc.yaml `eirp_dbw`, `sc_gain_dbi`]; UHF beacon at 437.5 MHz with 1.0 W into a 0 dBi dipole, EIRP 0 dBW, keyed for 0.224 s every 30 s (a duty of 0.75 %) [C, ttc.yaml `beacon`]; altitude 513 km.

**Method.** The power flux density of the carrier at the ground is $\mathrm{pfd} = \mathrm{EIRP} - 10\log_{10}(4\pi\rho^2)$, with $\rho$ the slant range. The attenuation of unwanted emission needed in the nearest radio-astronomy band is the difference between the carrier pfd and the RA.769-2 threshold (`analysis/ch11_brightness.py`, B4).

**Results.**

**Table 11.3** — EOSAT-1 carrier power flux density at the ground and the attenuation of unwanted emission needed to meet RA.769-2.

| Quantity | S-band 2 200 MHz | UHF beacon 437.5 MHz |
|---|---|---|
| EIRP (dBW) | 6.0 | 0.0 |
| pfd at zenith, 513 km (dB(W/m²)) | −119.2 | −125.2 |
| pfd at 30° elevation, 931.3 km (dB(W/m²)) | −124.4 | −130.4 |
| pfd at 5° elevation, 2 111.7 km (dB(W/m²)) | −131.5 | −137.5 |
| Nearest radio-astronomy band | 2 690–2 700 MHz, 490 MHz above the carrier | 406.1–410 MHz, 27.5 MHz below the beacon band |
| RA.769-2 threshold in that band (dB(W/m²)) | −177 (10 MHz) | −189 (3.9 MHz) |
| Attenuation of unwanted emission needed at zenith (dB) | 57.8 | 63.8 |

*[Source: analysis/ch11_brightness.py (B4); RA769 Table 1; ttc.yaml]*

**Check.** At zenith the spreading loss is $10\log_{10}(4\pi \times 513\,000^2)$ = 125.2 dB, so the pfd equals EIRP − 125.2 dB in both rows; the beacon's duty of 0.75 % corresponds to −21.3 dB on a long average.

**Reading the result.** The S-band case is comfortable in principle: an unwanted-emission attenuation of 58 dB at 490 MHz from the carrier is within what transmitter filtering normally achieves, and EOSAT-1's S-band transmits only during contacts with its five stations at high latitude (Iqaluit, Inuvik, Svalbard, Troll and O'Higgins) [C, orbit.yaml]. The UHF beacon is the more interesting case. It transmits continuously around the orbit, by design, so that a tumbling or silent spacecraft can still be heard; it cannot be switched off by a power-line command, only by a dedicated telecommand [C, ttc.yaml `eps_line`, `TTC_BEACON_TX_OFF`]. Its band edge is only 25 MHz from the 406.1–410 MHz radio-astronomy band. Whether its spurious emissions are 64 dB below the carrier at 408 MHz is a property of the radio that the configuration does not record. The beacon's low duty helps against the 2 000 s integration of the threshold by 21.3 dB on average, but a single keying is a strong impulsive signal to a sensitive receiver, and the RA.1513 data-loss criterion that ESA's clarification cites [ESADQS2026, slide 13] counts time lost rather than average power. No violation is shown; the gaps lead to finding L2-DR-11 in §11.5.

Two findings already recorded for the series bear on the same transmitters and are owned elsewhere: the S-band power flux density against the limits of ITU Radio Regulations Article 21 at nominal power, and the UHF beacon's use of the 435–438 MHz amateur-satellite band (owned by L1 and S8; EOSAT1_SERIES_BASELINE). This chapter does not repeat them.

## 11.4 Recommendations and requirements

### 11.4.1 The Dark and Quiet Skies reports

The first conference's recommendations were addressed to several audiences at once: observatories, industry, regulators and the UN Committee. For satellite designers and operators the essential ones are those of §11.1. The second conference's working groups reviewed their feasibility with industry participants [DQS2-2022]. The radio-astronomy chapter of the first report concludes that static quiet zones cannot protect observatories from tens of thousands of satellites whose footprints are thousands of kilometres wide, and that coordination in time and steerable beams are the realistic tools [DQS2022, §7.3.5].

### 11.4.2 ESA's requirement and its verification

ESA's clarification of November 2026 sets out how each of the four sub-requirements of clause 5.6 is verified, by review of design and by analysis or test [ESADQS2026].

**Brightness (5.6 a).** In Phases 0 to B, assess brightness for primitive shapes with diffuse and specular reflection (sphere, cylinder, flat plate), as in WE 11.2; from Phase B, use three-dimensional models of the exposed sub-assemblies with their materials; from Phase D, update the estimate with measured reflectance distributions where available. ESA recommends running its DRAMA 4 tool with calibrated materials (aluminium alloy, MLI, a solar-panel material, copper; honeycomb panels treated as MLI) at the six reference observatories, covering the operational attitude and the post-operational tumbling case and any orbit phase lasting more than a year. The report should give, for each observatory, the median and the maximum brightness, the modelling assumptions, the conditions that can produce glints, and the approach to sharing brightness data.

**Mitigation for constellations (5.6 b).** Design and operational measures, required of constellations only.

**Radio astronomy (5.6 c).** Compliance with the ITU Radio Regulations and ECSS-E-ST-50-05; ESA points to ITU-R RA.769-2 and RA.1513-2 for thresholds and data-loss criteria.

**Information distribution (5.6 d).** By review of design: the ground segment can provide accurate orbital and attitude data in standard formats (CCSDS orbit and attitude data messages); the concept of operations includes the option to switch off high-power active RF instruments, or point them away, over recognised radio-quiet zones, counting transmission through sidelobes; the ground can identify and report passes over radio telescopes; the surface optical properties are collected; and a brightness map is available. By analysis or test: the attitude can be commanded over the whole mission, and the antenna pattern (or an alternative quantity predicting the signal strength on the ground, including sidelobes) is known. ESA's examples of high-power instruments include synthetic-aperture radars, direct-to-cell and broadband phased arrays, high-gain downlinks, inter-satellite links and high-power TT&C beacons [ESADQS2026, slides 12–14].

*[Source: ESADQS2026 slides 3–14; ESSBHBU002 §4.6.1; ESSBSTU007 5.6]*

## 11.5 EOSAT-1's sky footprint

**Table 11.4** — EOSAT-1 against ESA's dark-and-quiet-skies requirements.

| Requirement | EOSAT-1 evidence | Status |
|---|---|---|
| 5.6 a Brightness quantified | WE 11.2: screening bound 6.78 (fails); physical bound 7.44–7.46 at 67.5° phase; yearly median 11.51 (nominal), brightest 9.62 (nominal) and 7.67 (tumbling); no sample brighter than 7.0 | Met at Phase B level; needs measured coverglass reflectance |
| 5.6 b Mitigation (constellations) | Not a constellation | Not applicable |
| 5.6 c Radio astronomy protected | Carrier pfd and needed unwanted-emission attenuation in WE 11.3; transmitter spurious data not in the configuration | Open, see L2-DR-11 |
| 5.6 d Information on demand | Orbit data from GNSS (Chapter 9); attitude in TM; no procedure yet for distributing brightness model, antenna pattern or passes over telescopes | Open, see L2-DR-11 |

**Finding L2-DR-11 — radio-astronomy protection cannot be verified and the data-sharing provision is missing.** EOSAT-1's configuration gives the carrier powers and gains of its two transmitters but not their unwanted-emission levels, so the 57.8 dB (S-band, into 2 690–2 700 MHz) and 63.8 dB (UHF beacon, into 406.1–410 MHz) of attenuation needed to meet ITU-R RA.769-2 at zenith cannot be verified. The UHF beacon is a continuously keyed "TT&C high-power beacon" in ESA's terms, close in frequency to a radio-astronomy band, and the operations concept has no provision for silencing it over recognised radio-quiet zones or reporting passes over radio telescopes. Nor is there a procedure for supplying the brightness model and antenna pattern on demand. Options:

1. Obtain the transmitters' spurious-emission specifications from the datasheets (S8) and confirm them in the conducted-emission tests of the EMC campaign (V1, *Assembly, Integration and Test*); record the margins against Table 11.3.
2. Add a beacon-masking table to the on-board schedule that silences the UHF beacon over a short list of recognised radio-quiet zones, and a ground report of passes over radio telescopes; both are cheap, but the masking must not defeat the beacon's lifeline purpose in safe mode or after loss of attitude, so it should apply only in the nominal phase.
3. Add to the space debris mitigation plan a data-sharing statement (Problem 5) and publish the facet model of WE 11.2 with the mission's orbit data.

The recommended course is 1 and 3 before CDR, with 2 added as a low-cost operations measure for the nominal phase. Owner: S8 (emissions) with L2 (data-sharing statement) and O1 (masking card).

## Summary

- Satellites affect astronomy by reflecting sunlight and by transmitting. The Dark and Quiet Skies recommendations ask operators to keep satellites fainter than 7.0 + 2.5 log₁₀(h/550 km) with a Vmag 7 floor, to avoid main-beam and sidelobe interference with radio observatories, and to share data; ESA made these requirements in 2023 and clarified their verification in 2026.
- Apparent magnitude follows from $m = m_\odot - 2.5\log_{10}(f_r/d^2)$ with Lambertian and Phong facet terms. At 513 km the formula gives 6.92 Vmag but the floor makes the limit 7.0.
- EOSAT-1 fails ESA's brightest-case screening (6.78) but passes when the night-time geometry is respected (7.44 at the 67.5° minimum phase overhead) and over a year of passes from six observatories (median 11.51; brightest 9.62 nominal and 7.67 tumbling). Its 10:00 descending-node orbit keeps it in the Earth's shadow for almost all dark-sky passes.
- Small spacecraft pass the brightness test chiefly because they are small: a 6 m² payload at the same altitude is 3.6 magnitudes brighter.
- Meeting ITU-R RA.769-2 needs unwanted-emission attenuation of 57.8 dB (S-band, into the 2 690–2 700 MHz band) and 63.8 dB (UHF beacon, into 406.1–410 MHz) at zenith; the data to verify it are missing, which is finding L2-DR-11.

## Problems

1. **Diffuse sphere.** Derive the apparent magnitude of a Lambertian sphere of cross-section $A$ and reflectance $\rho$ at range $d$ and phase angle $\phi$, and evaluate it for EOSAT-1's 0.214 m² and 0.223 at 513 km and $\phi$ = 75°. *Answer: $m = m_\odot - 2.5\log_{10}\{2\rho A[\sin\phi + (\pi-\phi)\cos\phi]/(3\pi^2 d^2)\}$; 7.62.*

2. **The altitude term.** Explain why the recommendation relaxes the brightness limit with altitude in the formula, and why the impact on astronomy still grows with altitude. Evaluate the limit at 1 200 km. *Answer: higher satellites move more slowly across the field and are thus brighter per pixel, so the recommended magnitude grows (fainter); they are also lit for more of the night and are more numerous in images; 7.85 at 1 200 km.*

3. **The brightest face.** Using the facet data of WE 11.2, identify which EOSAT-1 surface an observer directly below sees face-on, and compute the change in zenith magnitude at a phase angle of 75° (nominal attitude) if the −Z face's coatings (85 % white paint, α = 0.17; 15 % baffle, α = 0.90) were replaced by a black finish of reflectance 0.10. *Answer: the −Z (nadir) face, diffuse reflectance 0.720 over 0.0226 m², is the only face seen face-on from below; blackening it moves the zenith magnitude from 7.87 to 8.27, 0.40 magnitudes fainter, at the cost of a hotter radiator face (S2).*

4. **Radio-quiet zones.** From Report ITU-R RA.2259 or the national registers, list the radio-quiet zones EOSAT-1 overflies when its S-band transmitter is on, given that it transmits only above its five stations. *Answer: S-band contacts occur above 63° N or 63° S at the stations listed in orbit.yaml; check each zone's latitude against the 5° visibility circle of each station (radius of about 2 100 km of slant range); most major observatories lie outside them, so the S-band case reduces to sidelobe and spurious emission during passes over high-latitude regions.*

5. **Information distribution.** Write the information-distribution statement that ESSB-ST-U-007 5.6 d asks for, for inclusion in EOSAT-1's space debris mitigation plan. *Answer: qualitative; it should name the data (orbit data messages from GNSS, attitude profile in a CCSDS attitude data message, facet model and reflectance assumptions of WE 11.2, antenna patterns or ground pfd), the channel (the mission web page and the screening service's operator record), the timeliness and a point of contact.*

6. **Twilight geometry.** Show that a satellite at altitude $h$ directly overhead an observer is sunlit only if the Sun's depression below the observer's horizon is less than $\arccos[R_E/(R_E+h)]$, and that the phase angle is then at least 90° minus that angle. Evaluate both for 513 km. *Answer: depression < 22.2°; phase ≥ 67.8°.*

7. **Specular flare.** A wing panel of 0.143 m² with specular reflectance 0.015 and Phong exponent 100 reflects the Sun exactly towards an observer 600 km away ($\hat{r}\cdot\hat{v}$ = 1) with $\hat{n}\cdot\hat{l}$ = 0.7. Compute the specular magnitude and comment. *Answer: $f_s$ = 0.015 × 102/(2π) × 0.143 × 0.7 = 0.0244 m²/sr; m = −26.76 − 2.5 log₁₀(0.0244/(6 × 10⁵)²) = 6.16; a single glint from one small panel is 0.84 magnitudes brighter than the limit, which is why ESA asks for glint conditions to be identified.*

8. **Beacon attenuation at low elevation.** Repeat the UHF row of Table 11.3 at 5° elevation and explain why the zenith case is the governing one for the threshold. *Answer: pfd −137.5 dB(W/m²), so 51.5 dB of attenuation is needed; the zenith case is closest and hence strongest, assuming the telescope's sidelobe gain of 0 dBi in all directions as RA.769-2 does.*

## References

Keys as in SOURCES.md: DQS2022; DQSCRP17; DQS2-2022; ESADQS2026; ESSBSTU007; ESSBHBU002; ESASER2026; RA769; Willmer2018.

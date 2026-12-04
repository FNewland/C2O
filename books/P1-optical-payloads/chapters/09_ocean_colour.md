# Chapter 9 — Ocean Colour from a Small Satellite

> **Recommended background.** Chapter 6 (radiometry and the signal chain, the H3 signal and SNR values), Chapter 7 (image quality), Chapter 8 (band selection) and Chapter 2 (illumination geometry). The ocean-optics vocabulary follows the *Ocean Optics Web Book* [OOWB]; requirement values follow IOCCG Report 13 [IOCCG-13]. This chapter does not teach ocean science. It teaches what an ocean-colour measurement asks of the instrument that makes it.

An ocean-colour instrument measures a signal it cannot see directly. Most of the light reaching EOSAT-1's aperture over the sea has never entered the water: it was scattered by air molecules and aerosols on its way down or back up, or reflected from the sea surface. The part that carries information about phytoplankton, sediment and dissolved matter, the water-leaving radiance, is a few per cent to about a tenth of the top-of-atmosphere (TOA) radiance in the blue and close to nothing in the near infrared. Everything in this chapter follows from that ratio. It sets the signal-to-noise ratio the instrument needs, it makes the near-infrared band as important as the blue one, and it makes glint, stray light and the treatment of clouds into first-order design questions.

The chapter works through these consequences for EOSAT-1's four-band imager (443, 560, 665 and 865 nm; 33.39 m GSD; full-resolution SNR of 103.8, 131.7, 88.0 and 39.5 at the IOCCG typical radiance, Chapter 6). It ends by stating what products a 33 m ocean imager can honestly deliver, and how the open processing chain used for NASA missions can be run on data of this kind.

## Learning outcomes

By the end of this chapter you will be able to:

1. Explain why water-leaving radiance is a small fraction of the TOA radiance and turn that fraction into SNR and calibration requirements.
2. Describe Rayleigh and NIR-based aerosol correction, and propagate noise in the NIR band into the corrected blue water-leaving radiance.
3. Quantify sun-glint, adjacency and stray-light effects near coasts and clouds, and state the design responses.
4. Choose an aggregation strategy that trades resolution for SNR for each product, and state what a 33 m imager can deliver.
5. Plan the processing of CubeSat ocean-colour data with SeaDAS.

---

## 9.1 The ocean-colour signal

### 9.1.1 Water-leaving fraction of TOA radiance

The radiance $L_t$ measured at the top of the atmosphere over the ocean is the sum of several contributions. In the form used by the operational algorithms [IOCCG-10],

$$L_t = L_r + L_a + L_{ra} + t\,L_{wc} + T\,L_g + t\,L_w$$

where $L_r$ is the radiance from Rayleigh (molecular) scattering, $L_a$ from aerosol scattering, $L_{ra}$ the coupling between the two, $L_{wc}$ the radiance from whitecaps, $L_g$ the direct sun glint, $L_w$ the water-leaving radiance, and $t$ and $T$ the diffuse and direct transmittances of the atmosphere along the viewing path. Only $L_w$ carries information about the water. The other terms are the atmosphere and the surface, and the processing must remove them.

*[Source: IOCCG-10, the TOA radiance decomposition and the role of each term in atmospheric correction]*

IOCCG Report 13 states the size of the useful term in several places: water-leaving radiance is "only a small part of the TOA signal (0-15%)" (§4.9), typically less than 10 % of the radiance the sensor measures (§4.10.1), and below 15 % at 443 nm in the discussion of the radiometric accuracy goal (§4.8.4) [IOCCG-13]. This chapter takes a water-leaving share $f_w = 0.10$ at 443 nm as the design case and shows the sensitivity to 0.05 and 0.15. At the IOCCG typical TOA radiance $L_{typ}(443) = 70.2$ W m⁻² µm⁻¹ sr⁻¹, the design case gives $L_w(443) = 7.02$ W m⁻² µm⁻¹ sr⁻¹ at the sensor.

*[Source: IOCCG-13 §4.8.4, §4.9, §4.10.1 (water-leaving share) and Table 4.1 (Ltyp)]*

The consequence for the instrument follows in one line. If the product must carry a relative noise $\sigma_{L_w}/L_w$, and all of the noise comes from the TOA measurement, the TOA measurement needs

$$\mathrm{SNR}_{TOA} \geq \frac{1}{f_w\,(\sigma_{L_w}/L_w)}$$

A 5 % (1σ) noise target on $L_w(443)$, a common level for a single product pixel, then demands a TOA SNR of 200 at $f_w = 0.10$, 400 at $f_w = 0.05$ and 133 at $f_w = 0.15$. The same arithmetic turns a 5 % accuracy goal on $L_w$ into a 0.50 % accuracy goal on $L_t$ at $f_w = 0.10$, which is the 0.5 % TOA uncertainty goal that IOCCG-13 recommends after vicarious calibration (§4.8.4). The SNR requirement of Chapter 6 and the calibration requirement of Chapter 10 come from the same ratio.

Figure 9.1 plots the relation for the three shares.

![Figure 9.1](figures/out/fig_P1_09_1_lw_noise_vs_snr.png)

**Figure 9.1** — Noise on the water-leaving radiance at 443 nm as a function of the TOA SNR, for water-leaving shares of 5, 10 and 15 %. The points mark EOSAT-1's 443 nm SNR at Ltyp at full resolution and aggregated to 100 m, 300 m and 1 km, at the design share of 10 %. Only the direct noise of the 443 nm band is included; Section 9.2 adds the noise that atmospheric correction carries over from 865 nm.

*[Source: analysis/ch09_ocean_colour.py, section A]*

At full resolution EOSAT-1's 443 nm SNR of 103.8 gives a direct noise on $L_w(443)$ of 9.6 %, about twice the 5 % target. The shortfall reflects pixel size. A 33 m pixel collects 1/897 of the light of a 1 km pixel, and the IOCCG SNR specification of 1000 at 443 nm applies to a 1 km product [IOCCG-13]. Section 9.4 returns to this.

### 9.1.2 Remote-sensing reflectance

The water-leaving radiance depends on the illumination as well as on the water, so ocean-colour products are expressed in quantities that remove the illumination. The remote-sensing reflectance is

$$R_{rs}(\lambda) = \frac{L_w(\lambda)}{E_d(0^+,\lambda)}$$

in sr⁻¹, where $E_d(0^+)$ is the downwelling plane irradiance just above the surface. The normalised water-leaving radiance $nL_w$ is the water-leaving radiance the same water would give with the Sun at the zenith, no atmosphere and the mean Earth–Sun distance [OOWB]. IOCCG-13 lists geophysical ranges of 0 to 0.08 sr⁻¹ for $R_{rs}$ and 0 to 10 mW cm⁻² µm⁻¹ sr⁻¹ (0 to 100 W m⁻² µm⁻¹ sr⁻¹) for $nL_w$, depending on wavelength (Table 3.4).

*[Source: OOWB (definitions of Rrs and nLw); IOCCG-13 Table 3.4 (ranges)]*

$R_{rs}$ is the quantity the bio-optical algorithms use. Chlorophyll algorithms work on band ratios of $R_{rs}$ between the blue and the green, because phytoplankton absorb strongly near 443 nm and weakly near 555 nm (Chapter 8). A band-ratio algorithm is attractive for a small instrument because a common multiplicative calibration error cancels in the ratio; an additive error, such as an atmospheric-correction residual, does not. Section 9.2.3 shows that the additive error is the one EOSAT-1 must worry about.

For the instrument engineer the useful working rule is that a relative change $\delta$ in $R_{rs}(443)$ appears at the sensor as a relative change $f_w\,\delta$ in $L_t(443)$. A 10 % change in the blue reflectance, which is the kind of contrast a chlorophyll front across a current boundary produces, moves the TOA radiance by 1 %, or 0.702 W m⁻² µm⁻¹ sr⁻¹ at Ltyp. The instrument must resolve that step against its noise, and the calibration must not create a step of the same size at the boundary between two detector segments or two images.

---

## 9.2 Atmospheric correction

Atmospheric correction estimates every term of the TOA decomposition except $t\,L_w$ and subtracts them. It is a model-based inversion, and its errors are the largest single contributor to the uncertainty of most ocean-colour products [IOCCG-10]. The instrument can degrade the inversion through noise and calibration errors in the bands the inversion uses. This section develops the inversion to the level needed to see those effects.

### 9.2.1 Rayleigh correction

Molecular scattering is the largest single term in the blue, and the processor computes it from physics: the molecular optical thickness depends on wavelength (approximately as $\lambda^{-4}$) and on surface pressure, and the radiance follows from a radiative-transfer calculation for the viewing and solar geometry, including polarisation and the reflection of the sky by the sea surface [IOCCG-10]. Operational processing uses look-up tables computed in advance for each band's spectral response.

*[Source: IOCCG-10, Rayleigh radiance computation from pressure and geometry]*

The spectral response function matters here because the Rayleigh radiance varies steeply with wavelength in the blue: the table must be computed for the band as built, and an error in the knowledge of the band centre becomes a radiance error (Chapter 8 and Chapter 10, §10.2.2). Polarisation matters too. Rayleigh-scattered light is strongly polarised, and an instrument whose response depends on the polarisation of the incoming light will misread it. IOCCG-13 notes that a polarisation sensitivity of 1 % may give an error of up to 1 % in the TOA reflectance (§4.7.8) and recommends a design sensitivity below 1.0 %, characterised to about 0.2 % (§4.8.4.2). At $f_w = 0.10$, the 1 % TOA error becomes a 10 % error in $L_w(443)$, which is why the polarisation requirement of Chapter 8 is as tight as it is.

*[Source: IOCCG-13 §4.7.8 and §4.8.4.2 (polarisation sensitivity)]*

### 9.2.2 Aerosol from the near infrared

Aerosols vary in amount, size and composition from day to day and place to place, so their radiance cannot be computed from climatology alone. The standard approach uses the near infrared, where pure water absorbs so strongly that the open ocean is effectively black: $L_w(865) \approx 0$ over clear, deep water. This black-pixel assumption means that, after the Rayleigh term is subtracted, the 865 nm radiance is aerosol (with its coupling term). The aerosol radiance in the visible bands is then extrapolated from the NIR using an aerosol model [IOCCG-10].

*[Source: IOCCG-10, NIR black-pixel assumption and extrapolation of aerosol radiance to the visible]*

The operational algorithms use two NIR bands. The ratio of the aerosol signal at the two NIR wavelengths selects an aerosol model from a family of candidates (a spectral slope), and that model carries the aerosol radiance to the visible. IOCCG-13 makes two NIR wavelengths a requirement for open-ocean atmospheric correction (§4.8.1) [IOCCG-13]. EOSAT-1 has one NIR band.

With one NIR band the extrapolation needs an assumed spectral slope. In the single-scattering approximation the aerosol reflectance $\rho_a = \pi L_a/(F_0 \mu_s)$ is proportional to the aerosol optical thickness, which varies as $\lambda^{-\alpha}$ with Ångström exponent $\alpha$. If the aerosol phase function and single-scattering albedo are taken as spectrally flat, the aerosol radiance at 443 nm follows from that at 865 nm as

$$L_a(443) = \kappa\,L_a(865)$$

with

$$\kappa = \left(\frac{443}{865}\right)^{-\alpha}\frac{F_0(443)}{F_0(865)}$$

where $F_0$ is the extraterrestrial solar irradiance in the band. This is a teaching model: operational codes use multiple-scattering tables for each aerosol model [IOCCG-10], but the structure (an NIR measurement multiplied by a model-dependent factor) is the same, and the factor has the same order of magnitude.

For the irradiance ratio this chapter uses a blackbody Sun at the IAU nominal effective temperature of 5772 K [IAU-B3], which reproduces the total solar irradiance to 1359 W m⁻² when integrated in the analysis script and gives $F_0(443)/F_0(865) = 1.727$. The blackbody misses the Fraunhofer structure of the real spectrum, so the band ratio may be in error by roughly 10 to 15 %; a measured solar reference spectrum would replace it in a flight processor (the TSIS-1 hybrid reference spectrum was sought for this volume but not verified in this pass). For the assumed Ångström exponents of 0, 0.5, 1.0 and 1.5, which span clean marine to mixed continental aerosol, $\kappa$ is 1.727, 2.414, 3.373 and 4.713. The aerosol radiance in the blue is two to five times the aerosol radiance measured in the NIR.

*[Source: analysis/ch09_instrument.py (blackbody Sun), analysis/ch09_ocean_colour.py section B]*

### 9.2.3 Error propagation from NIR noise

The corrected water-leaving radiance at 443 nm is

$$t\,L_w(443) = L_t(443) - L_r(443) - \kappa\left[L_t(865) - L_r(865)\right]$$

with the coupling and whitecap terms omitted. The Rayleigh terms are computed, so they contribute no instrument noise. The two measured radiances do, and their noises are independent, so

$$\sigma^2_{tL_w}(443) = \sigma^2_{L_t}(443) + \kappa^2\,\sigma^2_{L_t}(865)$$

Each $\sigma_{L_t}$ is the band's noise-equivalent radiance, $L_{typ}/\mathrm{SNR}$. The NIR term is weighted by $\kappa^2$, so a modest NIR noise grows on its way to the blue. EOSAT-1's 865 nm band is its weakest: the TOA radiance is 15.6 times lower than at 443 nm, the silicon quantum efficiency is lower (X-04), and the full-resolution SNR is 39.5 (Chapter 6). The ratio of the two terms is independent of aggregation, because both noises fall as $1/\sqrt{n}$ with the number of pixels averaged.

#### Worked Example 9.1 — NIR noise carried into the blue water-leaving radiance

**Inputs.** $L_{typ}$ = 70.2 and 4.5 W m⁻² µm⁻¹ sr⁻¹ at 443 and 865 nm [IOCCG-13 Table 4.1]; full-resolution SNR 103.8 and 39.5 at the nominal 4.098 ms dwell (`NUMBERS.md` H3, from X-02, X-04, X-05, X-07); $f_w(443) = 0.10$ [IOCCG-13 §4.10.1, design case]; $\kappa$ from §9.2.2; aggregation by $n = (s/\mathrm{GSD})^2$ pixels for an aggregate of side $s$; noise independent between pixels.

**Method.** Evaluate the two noise terms of the propagation equation for each aggregate, divide by $L_w(443) = 7.02$ W m⁻² µm⁻¹ sr⁻¹, and find the aggregate side at which the total reaches 5 %.

**Result.** Table 9.1 gives the case $\alpha = 1.0$. The correction adds a noise of 0.57 times the direct noise, so the total is 15 % above the direct noise alone. For $\alpha$ = 0, 0.5, 1.0 and 1.5 the ratio of correction noise to direct noise is 0.29, 0.41, 0.57 and 0.79, and the aggregate side needed for a 5 % total noise is 67, 69, 74 and 82 m.

**Table 9.1** — Noise on $L_w(443)$ for EOSAT-1 at Ltyp, single-NIR-band aerosol correction with $\alpha = 1.0$ ($\kappa = 3.373$), $f_w = 0.10$.

| Aggregate | Pixels averaged | SNR 443 | SNR 865 | Direct noise (%) | Correction noise (%) | Total (%) |
|---|---|---|---|---|---|---|
| 33 m (1 px) | 1 | 103.8 | 39.5 | 9.63 | 5.47 | 11.08 |
| 100 m | 9 | 311 | 119 | 3.22 | 1.83 | 3.70 |
| 300 m | 81 | 933 | 355 | 1.07 | 0.61 | 1.23 |
| 1 km | 897 | 3109 | 1183 | 0.32 | 0.18 | 0.37 |

*[Source: analysis/ch09_ocean_colour.py section B; SNR values from NUMBERS.md H3]*

**Sanity check.** In the limiting case $\alpha = 0$ with a unit irradiance ratio, the correction noise reduces to the 865 nm noise-equivalent radiance, $4.5/39.5 = 0.114$ W m⁻² µm⁻¹ sr⁻¹, which is the NEΔL of H3; the script reproduces it. The square-root scaling with aggregation can be checked down the table: from 1 to 9 pixels each noise falls by a factor of 3.

Figure 9.2 shows the same result as curves. At 100 m and beyond, EOSAT-1's NIR band is good enough that NIR noise never dominates. And the NIR band's SNR matters more than its low value suggests: the 865 nm SNR at which the correction noise would equal the direct noise at full resolution, for $\alpha = 1.0$, is 22.4, only 43 % below the band's actual value. A shorter dwell (the simulator's 2.0 ms default gives 24.7 at 865 nm, H3) brings EOSAT-1 close to that point.

![Figure 9.2](figures/out/fig_P1_09_2_ac_noise.png)

**Figure 9.2** — Noise on $L_w(443)$ against aggregate side: direct noise of the 443 nm band, noise carried from 865 nm through the single-band correction, and their root-sum-square, for Ångström exponents of 0.5 and 1.5. The dash-dot line is the 5 % target.

*[Source: analysis/ch09_ocean_colour.py section B]*

Noise is the smaller of the two problems that a single NIR band brings. The larger is the systematic error from the assumed aerosol model. Suppose aerosol makes up half of $L_{typ}(865)$, so $L_a(865) = 2.25$ W m⁻² µm⁻¹ sr⁻¹ (an assumption for a moderate marine case). If the processor assumes $\alpha = 0.5$ when the true value is 1.0, its aerosol estimate at 443 nm is too small by 2.16 W m⁻² µm⁻¹ sr⁻¹ and the retrieved $L_w(443)$ is too large by 30.7 %. An error in the assumed exponent of 0.2 (true 1.0, assumed 0.8) still gives 13.5 %. These errors do not average down with aggregation. They vary smoothly in space, on the scale over which the aerosol type changes.

*[Source: analysis/ch09_ocean_colour.py section C]*

> **Design-review finding P1-DR-08 — single NIR band for atmospheric correction.**
> *Observation.* EOSAT-1 carries one NIR band (865 nm). IOCCG-13 §4.8.1 requires at least two NIR wavelengths for open-ocean atmospheric correction. With one band the aerosol spectral slope must be assumed; an exponent error of 0.5 gives a 30.7 % error in $L_w(443)$ in the case analysed (0.2 gives 13.5 %).
> *Options.* (a) Add a fifth line to the die with a second NIR filter (for example near 750–765 nm, where IOCCG-13 Table 4.1 lists bands); this changes X-03, the data rate and the simulator's band mask. (b) Keep four bands and import the aerosol type from an external source (a climatology, or a same-day aerosol product from a larger mission), accepting the error of that source. (c) Restrict the mission's quantitative claims to products that tolerate a spatially smooth bias: front positions and gradients across current boundaries, which is EOSAT-1's stated objective, and band-ratio indices reported as relative values.
> *Recommendation.* (c) as the baseline product definition, with (b) for any absolute $R_{rs}$ product; record (a) as a change request for the owner. The finding is listed in Appendix F.

---

## 9.3 Glint, adjacency and stray light

### 9.3.1 Sun glint

Sun glint is the direct reflection of the Sun by the sea surface towards the sensor. On a flat sea it would appear only at the specular point, but the wind roughens the surface into a distribution of facet slopes, and each facet tilted to send sunlight towards the sensor contributes. The glint radiance at a point depends on the probability of the facet slope that would make the reflection specular. Cox and Munk modelled that probability as a Gaussian in the two slope components with a variance that grows with wind speed; the review by Kay, Hedley and Lavender sets out this model and the correction methods built on it, including those suited to images of tens of metres GSD [KAY2009]. In the isotropic form used here, the slope variance is $\sigma^2 = 0.003 + 0.00512\,W$ for wind speed $W$ in m s⁻¹, and the glint reflectance is

$$\rho_g = \frac{\pi\,r_F(\omega)\,p(\beta)}{4\,\mu_s\,\mu_v\,\cos^4\beta}$$

with

$$p(\beta) = \frac{1}{\pi\sigma^2}\exp\left(-\frac{\tan^2\beta}{\sigma^2}\right)$$

where $\beta$ is the tilt of the facet that reflects the Sun into the view, $\omega$ the angle of incidence on it, $r_F$ the Fresnel reflectance of water, and $\mu_s$, $\mu_v$ the cosines of the solar and view zenith angles. The glint angle, between the view direction and the direction of specular reflection from a flat sea, is twice the facet tilt for small angles; at nadir it equals the solar zenith angle.

*[Source: KAY2009 (Cox–Munk glint model and glint correction at high and low spatial resolution)]*

Chapter 2 located the specular point along EOSAT-1's day pass. The ascending node is at 10:01 local solar time (O1 NUMBER_LOG), so the Sun is in the eastern sky and the specular point lies on the east side of the ground track. Its closest approach to the swath is a glint angle of 12.1° near 4° S at the equinox, 12.8° near 23° N at the June solstice and 6.2° near 29° S at the December solstice, all at the eastern edge. This chapter's script reproduces those angles independently and turns them into radiance.

#### Worked Example 9.2 — How much of the swath glint takes

**Inputs.** Circular orbit at 513 km, 97.39° (`orbit.yaml`); ascending node at 10:01 local solar time (O1 NUMBER_LOG); 8192 pixels on 84.5 mm focal length, half-field 14.93° (`payload.yaml`); planner solar-elevation gate 10° (`planner.yaml: default_min_solar_elevation_deg`); wind speed 5 m s⁻¹ (assumption, with 10 m s⁻¹ as a second case); refractive index of sea water 1.34; flag threshold: glint radiance at 865 nm above 10 % of $L_{typ}(865)$, that is above 0.45 W m⁻² µm⁻¹ sr⁻¹ (assumption).

**Method.** For each latitude on the ascending pass, intersect each pixel's line of sight with a spherical Earth, compute the local solar and view geometry, the facet tilt, the Fresnel reflectance and the Cox–Munk glint reflectance, and convert to radiance at 865 nm with the blackbody solar irradiance. Count the pixels above the flag threshold. The Sun is fixed in inertial space over a pass, so the local solar time of each point depends only on its right ascension relative to the Sun; Earth rotation enters through the ground-relative velocity that sets the cross-track direction.

**Result.** Figure 9.3 maps the glint radiance. At 5 m s⁻¹, averaged over the latitude bands from 70° S to 70° N where the solar-elevation gate is met, the flagged fraction of the swath is 37.1 % at the equinox, 41.2 % at the June solstice and 54.1 % at the December solstice. At 10 m s⁻¹ the fractions rise to 62.5, 69.4 and 73.6 %, because the rougher sea spreads the glint over a wider range of angles. On the equator at the equinox the solar zenith angle at nadir is 29.7°, the minimum glint angle is 13.1° at the eastern edge, and 85 % of the swath is flagged at 5 m s⁻¹.

**Sanity check.** The script returns a glint angle at nadir equal to the solar zenith angle at every latitude (for example 29.8° and 29.7° on the equator at the equinox, differing by rounding at the grid point), and a solar zenith of 29.7° at the equator at the equinox, which matches an hour angle of 29.75° from noon. The minimum glint angles agree with Chapter 2's independent script (12.1°, 12.8°, 6.2°).

![Figure 9.3](figures/out/fig_P1_09_3_glint.png)

**Figure 9.3** — Sun-glint radiance at 865 nm across EOSAT-1's swath on the ascending day pass, relative to Ltyp(865), for the December solstice, the equinox and the June solstice, at a wind speed of 5 m s⁻¹. Negative nadir angles are on the east side of the track. The blue contour is the flag threshold of 0.1 Ltyp(865). Blank regions fail the 10° solar-elevation gate.

*[Source: analysis/ch09_glint.py; Cox–Munk model as reviewed in KAY2009; LTAN from O1 NUMBER_LOG]*

The result is uncomfortable for a nadir-pointing ocean imager with a 274 km swath and a mid-morning node. At 5 m s⁻¹ the glint radiance at 865 nm reaches 9.0 to 12.3 times $L_{typ}(865)$ at the core of the pattern, depending on the season, and NIR glint that is not removed is read by the single-band correction as aerosol and multiplied by $\kappa$ into the blue (§9.2.3). Glint correction methods exist, and the review lists those that use the NIR band of high-resolution images to estimate and subtract the glint pixel by pixel [KAY2009], but they assume the water-leaving NIR signal is zero and work best where glint is moderate.

> **Design-review finding P1-DR-03 (continued from Chapter 2) — glint occupies a large part of the swath.**
> *Observation.* Chapter 2 located the low glint angles; the radiance model adds their extent. With the planner's limit `max_off_nadir_deg = 14.928` (no roll for imaging) and the 10:01 node, 37–54 % of the daylit swath between 70° S and 70° N exceeds the glint flag at 5 m s⁻¹, all on the eastern side.
> *Options.* (a) Roll the spacecraft westward during ocean acquisitions so that the swath moves away from the specular point; this needs a planner change and costs off-nadir GSD (Chapter 2). (b) Accept and flag; apply a NIR-based glint correction where glint is moderate [KAY2009]. (c) Plan ocean targets by season and latitude so that acquisitions fall where Figure 9.3 is pale (high latitudes of the winter hemisphere, the western half of the swath).
> *Recommendation.* (b) and (c) for the baseline, which use only existing capabilities; (a) to be assessed with S4 (*Attitude Determination and Control*) and the planner owner.

### 9.3.2 Adjacency and stray light near clouds

A bright cloud next to dark water sends light into the pixels that view the water. Part of this is physical, light scattered by the atmosphere between the cloud and the water's line of sight, and part is instrumental: diffraction, scattering from optical surfaces, and ghost reflections spread the cloud's image beyond its edge. IOCCG-13 sets the requirement as an operational distance: the stray-light performance should allow ocean-colour processing about 3 to 4 km from a cloud (§4.8.4.3). It records that for MODIS-Aqua at 1 km, cloud-adjacency masking removed about half of the cloud-free ocean pixels on a typical day, which shows what the requirement is worth [IOCCG-13].

*[Source: IOCCG-13 §4.8.4.3 (3–4 km from a cloud; data loss for MODIS-Aqua)]*

For a 33 m instrument the requirement can be turned into an edge-response specification. Let a cloud fill a half-plane, let the water lie at distance $d$ from the edge, and require that the instrumental stray radiance at $d$ be no more than 1 % of $L_w(443)$ (an assumption that ties the stray light to the product noise budget). With the cloud radiance taken as $L_{max}(443) = 664$ W m⁻² µm⁻¹ sr⁻¹ [IOCCG-13 Table 4.1], the allowed stray radiance is 0.0702 W m⁻² µm⁻¹ sr⁻¹, and the fraction of an edge's radiance that may appear at distance $d$ (the tail of the edge-spread function) is $1.057 \times 10^{-4}$.

How close does a perfect lens come to that? The edge-spread function of a diffraction-limited circular pupil can be computed from the MTF of Chapter 4. Its tail beyond a distance $d$ in the focal plane, for $d$ much larger than $\lambda N$, approaches

$$E(d) \approx \frac{2\lambda N}{\pi^3 d}$$

which falls only as $1/d$, because the line-spread function of a circular pupil falls as $1/x^2$. At 443 nm and F/2.8, 3 km on the ground is 89.8 pixels or 494 µm in the focal plane, and the diffraction tail is $1.619 \times 10^{-4}$, half as large again as the requirement. A cloud at 3 km adds 1.53 % to $L_w(443)$ through diffraction alone; at 4 km the figure is 1.15 % and at 1 km 4.59 %. Diffraction alone meets the 1 % requirement at 138 pixels, 4.59 km from the edge.

*[Source: analysis/ch09_ocean_colour.py section E; numerical integration of the MTF checked against the asymptote to four significant figures]*

Scattering from surfaces and ghosts can only add to the diffraction tail, so EOSAT-1 cannot meet a 1 %-at-3-km adjacency target in the blue without correction. And correction is possible in principle, because diffraction is deterministic and the scatter can be measured on the ground (Chapter 13); IOCCG-13 asks that the residual after correction be less than about half the uncorrected amount (§4.9.7). A correction, however, needs the radiance of the cloud, and EOSAT-1's dwell policy (X-08) saturates the detector on bright clouds: the 443 nm band reaches full well at 3.52 times Ltyp, while Lmax is 9.5 times Ltyp. The correction would be working from a clipped estimate of its source.

> **Design-review finding P1-DR-09 — adjacency near clouds and the saturation policy.**
> *Observation.* The diffraction tail of the F/2.8 lens at 443 nm puts 1.53 % of $L_w(443)$ into water 3 km from a cloud at Lmax; 1 % is reached only at 4.59 km. A model-based correction cannot know the cloud radiance because clouds saturate (X-08, open question Q3).
> *Options.* (a) Accept a cloud buffer of about 5 km in the Level-2 mask. (b) Add a short-dwell or dual-gain capability so that clouds are measured (Q3). (c) Correct with a cloud radiance estimated from the unsaturated edge pixels and a cloud model, and carry the residual in the uncertainty.
> *Recommendation.* (a) for the baseline and for the planning of products; carry (b) into the Q3 decision as a second argument for it, alongside the calibration finding of Chapter 10 (P1-DR-12).

---

## 9.4 Resolution versus SNR: aggregation by product

### 9.4.1 Aggregation and its cost

Aggregation averages $n$ pixels into one product sample. For independent noise the SNR grows as $\sqrt{n}$, which for a square aggregate of side $s$ means linearly with $s$. The cost is resolution, and a second, less obvious cost: averaging is only noise reduction if the scene is uniform over the aggregate. Across a front the average blurs the step, and over a coast it mixes land and water. Aggregation should therefore be chosen per product, from the spatial scale the product needs.

The along-track sampling of EOSAT-1 complicates the arithmetic slightly. At the configured 244 Hz line rate the along-track sample spacing is 28.9 m against a 33.39 m cross-track GSD (H2), so nine lines cover 260 m along track while nine pixels cover 301 m across. The aggregates in this chapter follow H3 and use $n = (s/\mathrm{GSD})^2$; an implementation that bins whole lines and pixels will produce slightly rectangular samples, and Chapter 11 sizes its data products that way.

Figure 9.4 plots SNR against product resolution, and Table 9.2 gives the aggregate each band needs.

![Figure 9.4](figures/out/fig_P1_09_4_resolution_snr.png)

**Figure 9.4** — EOSAT-1's SNR at Ltyp against product resolution for each band, with the IOCCG-13 SNR specification at 1 km (open markers), the IOCCG coastal (about 300 m) and open-ocean (1 km) resolution targets, and HawkEye's GSD of about 120 m for comparison.

*[Source: analysis/ch09_ocean_colour.py section D; IOCCG-13 Table 4.1 and §4.8.2.2; HAWKEYE]*

**Table 9.2** — Aggregate needed for EOSAT-1 to reach the IOCCG-13 SNR specification at Ltyp in each band.

| Band (nm) | Full-resolution SNR | IOCCG SNR-spec | Pixels needed | Aggregate side (px) | Aggregate side (m) |
|---|---|---|---|---|---|
| 443 | 103.8 | 1000 | 93 | 9.6 | 322 |
| 560 | 131.7 | 1000 | 58 | 7.6 | 254 |
| 665 | 88.0 | 1000 | 129 | 11.4 | 379 |
| 865 | 39.5 | 600 | 231 | 15.2 | 507 |

*[Source: analysis/ch09_ocean_colour.py section D]*

Table 9.2 says that EOSAT-1 meets the full IOCCG specification at about 500 m, the size set by the NIR band. At the 300 m coastal target the 443 and 560 nm bands are within 7 % of the specification or above it, the 665 nm band reaches 79 % of it and the 865 nm band 59 %. The IOCCG-13 working group recommends a mean resolution of 1 km for the open ocean and about 300 m for coastal waters (§4.8.2.2) [IOCCG-13]. At its own coastal target EOSAT-1 delivers 933, 1183, 791 and 355 in the four bands (H3).

### 9.4.2 Aggregation for current-boundary mapping

EOSAT-1's objective is to map ocean current boundaries through the colour fronts that mark them. A front detector has to see a step in radiance, so its requirement is a detection threshold on that step.

#### Worked Example 9.3 — Aggregation for front detection at 443 nm

**Inputs.** A front that changes $R_{rs}(443)$ by 10 %, giving a 1 % step in $L_t(443)$ at $f_w = 0.10$ (§9.1.2; assumption on the front contrast); detection when the step exceeds three times the noise of the difference between two aggregates, one on each side; full-resolution SNR 103.8 at 443 nm (H3).

**Method.** The difference of two aggregates has noise $\sqrt{2}\,\sigma_{agg}$, so detection at $k = 3$ requires $\mathrm{SNR}_{agg} \geq k\sqrt{2}/0.01$. Solve for the number of pixels and the side.

**Result.** The required aggregate SNR is 424, reached with 16.7 pixels, a square of 4.09 pixels or 136 m. A 4 × 4 binning (134 m, SNR 415 at 443 nm) is the nearest integer choice and falls 2 % short; 5 × 5 binning (167 m, SNR 519) clears it.

**Sanity check.** The answer scales as the inverse of the step: halving the front contrast to a 0.5 % TOA step needs four times the pixels, 66.8, or a 273 m side, which brings the front product to the coastal resolution target.

The front product can therefore be made at about 140–170 m, six to seven times finer than the IOCCG open-ocean resolution and close to the resolution at which mesoscale eddy edges and filaments are drawn. The atmospheric-correction bias of §9.2.3 matters little for this product, because a smooth aerosol error moves both sides of a front together; noise from the NIR band does matter, because for $\alpha = 1.0$ the correction noise is 0.57 times the direct noise at every aggregation and raises the total by 15 %. A front detector that works on the TOA radiance at 443 nm, before correction, avoids that penalty altogether.

---

## 9.5 Products and their requirements

The products a 33 m ocean imager can support follow from the three preceding sections. Table 9.3 lists them with the resolution at which each meets its driving requirement and the error that limits it.

**Table 9.3** — EOSAT-1 ocean products, resolution and limiting factors (at Ltyp, nominal 4.098 ms dwell).

| Product | Bands | Resolution at which it is met | Driving requirement | Limiting factor |
|---|---|---|---|---|
| Colour-front position and gradient | 443 (with 560) | 136 m (4.1 px) | 1 % TOA step at 3σ | Noise; glint on the eastern swath |
| Land–sea and cloud mask | 865 | 33 m | Contrast (land and cloud are bright in the NIR) | Saturation of cloud and land (X-08) |
| Turbidity and sediment plume extent | 665, 865 | 100–300 m | Relative contrast; larger $L_w$ in turbid water | NIR black-pixel assumption fails in turbid water [IOCCG-10] |
| Chlorophyll band-ratio index, relative | 443, 560 | 300 m | 5 % noise on $L_w(443)$ (met at 67–82 m for noise alone) | Aerosol-model bias (P1-DR-08); calibration (Chapter 10) |
| Absolute $R_{rs}$ and chlorophyll to IOCCG accuracy | all | 500 m to 1 km | IOCCG-13 SNR-spec; 0.5 % TOA after vicarious calibration | Single NIR band; vicarious calibration statistics (Chapter 10) |

*[Source: analysis/ch09_ocean_colour.py; IOCCG-10; IOCCG-13]*

The turbid-water row records a limitation of the black-pixel assumption that this chapter has not quantified: in sediment-laden coastal water the 865 nm water-leaving radiance is not zero, and the correction then removes real water signal as if it were aerosol. Operational processors handle this with iterative or SWIR-based schemes [IOCCG-10]; EOSAT-1 has no SWIR band, so its turbidity products should be reported as relative.

The last row shows where the instrument stops and the mission begins. EOSAT-1's SNR supports an IOCCG-class product at 500 m to 1 km, but the single NIR band and the calibration achievable with a 6U platform (Chapter 10) limit its absolute accuracy. These limits belong in the mission's product specification, where users of the absolute products will find them before launch. The requirement set of Chapter 1 carries them as product-level requirements.

---

## 9.6 HawkEye as a precedent

HawkEye, on the 3U SeaHawk CubeSat launched on 3 December 2018, is the flown precedent for ocean colour from a CubeSat. It images in eight bands from 412 to 867 nm at about 120 m GSD, with a windowless CCD of 10 µm pixels and an exposure of about 4.1 ms [HAWKEYE]. NASA distributes its data through Earthdata alongside the agency's large ocean-colour missions, and SeaDAS can process it (§9.7).

*[Source: HAWKEYE (NASA Earthdata instrument and platform pages)]*

The comparison with EOSAT-1 is instructive. HawkEye chose a GSD about 3.6 times larger than EOSAT-1's and pixels 3.31 times larger in area. Both choices push signal per sample up at the expense of resolution, and a HawkEye pixel corresponds to an aggregate of 12.9 EOSAT-1 pixels. At that aggregate EOSAT-1 reaches SNR 373 at 443 nm and 142 at 865 nm at Ltyp. HawkEye's published pages do not give a band SNR at Ltyp, so this volume does not compare the two instruments' SNRs. The design difference is that EOSAT-1 keeps the fine sampling and aggregates on the ground or on board, which lets the same data serve a 33 m land–sea mask, a 140 m front product and a 500 m absolute product. The price is data volume. An EOSAT-1 frame carries 12.9 times as many samples per unit area as a HawkEye-like frame would, and Chapter 11 shows that the downlink then sets how much ocean the mission can return, whatever the detector can deliver.

HawkEye also carries twice as many bands, extending to 867 nm, so its designers faced the same question of NIR band count that P1-DR-08 raises for EOSAT-1. A student who processes HawkEye scenes with SeaDAS twice, once with the default aerosol selection and once with a fixed aerosol model forced in the processor, can measure the size of the effect that §9.2.3 estimated.

---

## 9.7 Processing EOSAT-1-like data with SeaDAS

SeaDAS is NASA's open software for ocean-colour processing; version 12.0.0 is current at the time of writing, with the science processors `l2gen`, `l2bin` and `l3bin` and the source code on GitHub (seadas/seadas-toolbox) [SEADAS]. It reads Level-1 data from NASA's missions, including HawkEye, and produces Level-2 geophysical products and Level-3 binned maps. A student exercise on EOSAT-1-like data follows the processing levels:

1. **Level 1A to 1B.** Apply the calibration equation of Chapter 10 (dark subtraction, flat field, gain) to produce TOA radiance with geolocation. For HawkEye data this step is done by the distributor; for EOSAT-1 it is the payload team's ground processor.
2. **Level 1B to 2 (`l2gen`).** Run the atmospheric correction and the bio-optical algorithms. The inputs are TOA radiance, geometry, the sensor's spectral response functions and calibration tables, and ancillary data (pressure, wind, ozone, water vapour). The outputs are $R_{rs}$ per band, chlorophyll and flags (cloud, glint, stray light, land).
3. **Level 2 to 3 (`l2bin`, `l3bin`).** Bin the valid pixels to a regular grid over time. Binning is a second aggregation that also averages over days, and the flags decide which pixels enter it.

For EOSAT-1 the processor would need a sensor definition: band centres and spectral responses (Chapter 8), Rayleigh and aerosol tables computed for those responses, and a decision on the aerosol model given one NIR band (P1-DR-08). Running HawkEye data through the same steps, with the glint and stray-light flags turned on and off, shows a student how much of a CubeSat scene survives the masks, which is the operational form of the glint and adjacency analysis in §9.3.

A suggested HawkEye exercise uses one scene over a coastal current: process it with the default settings, then with a fixed aerosol model, then with the cloud-adjacency mask widened, and compare the chlorophyll field and the number of valid pixels. The image itself is not reproduced in this book, because redistribution of the data in a figure has not been cleared; the exercise uses the data directly from NASA's archive.

---

## Summary

- Water-leaving radiance is less than about 10 % of the TOA radiance at 443 nm [IOCCG-13]. A 5 % noise target on $L_w(443)$ then needs a TOA SNR of 200, and a 5 % accuracy target needs 0.50 % TOA accuracy, which is IOCCG's goal after vicarious calibration.
- Atmospheric correction subtracts a computed Rayleigh term and an aerosol term extrapolated from the NIR. With one NIR band the extrapolation factor $\kappa$ (1.7 to 4.7 for Ångström exponents 0 to 1.5) multiplies the 865 nm noise; for EOSAT-1 the added noise is 0.29 to 0.79 times the direct 443 nm noise at every aggregation.
- The larger single-band problem is the assumed aerosol model: an exponent error of 0.5 gives a 30.7 % error in $L_w(443)$ (P1-DR-08).
- At a 10:01 node with a 274 km nadir swath, glint takes 37–54 % of the daylit swath at 5 m s⁻¹, on the eastern side (P1-DR-03).
- Diffraction alone puts 1.53 % of $L_w(443)$ into water 3 km from a bright cloud; correction is hampered by cloud saturation (P1-DR-09).
- EOSAT-1 meets the IOCCG SNR specification at about 500 m, set by the NIR band; it supports a colour-front product at about 140 m and relative chlorophyll indices at 300 m.
- HawkEye made the opposite choice of coarse pixels and more bands; SeaDAS processes its data and provides the open chain an EOSAT-1 processor would follow.

---

## Problems

**9.1** **Signal at the sensor.** A phytoplankton bloom raises $R_{rs}(443)$ by 10 %. With a water-leaving share of 10 % at Ltyp, by how much does $L_t(443)$ change, in W m⁻² µm⁻¹ sr⁻¹ and in per cent?

**9.2** **When does the NIR dominate?** For $\alpha = 1.0$, find the 865 nm full-resolution SNR at which the noise carried by atmospheric correction equals EOSAT-1's direct 443 nm noise. Compare it with the SNR at the simulator's 2.0 ms default dwell (H3) and comment.

**9.3** **Meeting SNR 600 at 865 nm.** Find the smallest square aggregate that reaches SNR 600 at 865 nm at Ltyp. Then choose an integer binning factor that meets it and give the resolution and SNR it delivers.

**9.4** **Stray light near a cloud.** Derive the edge-response requirement for a 1 % error in $L_w(443)$ at 3 km from a cloud at Lmax(443), and the distance at which a diffraction-limited F/2.8 lens meets it at 443 nm. What happens to the distance at 865 nm, where $L_w$ is near zero? Explain why the requirement there must be written differently.

**9.5** **Glint at nadir.** At the equinox, on the equator, what is the glint angle at EOSAT-1's nadir pixel? On which side of the track does the glint lie, and why?

**9.6** **HawkEye-equivalent samples.** How many EOSAT-1 pixels make one sample of HawkEye's GSD, and what SNR does EOSAT-1 reach at 443 nm at that aggregate?

**9.7** **A weaker front.** Repeat Worked Example 9.3 for a front that produces a 0.5 % TOA step at 443 nm. Give the aggregate side.

**9.8** **Clear water.** In very clear water the share $f_w(443)$ may be nearer 5 % than 10 % in some geometries. What TOA SNR does a 5 % $L_w$ noise target require, and at what aggregate side does EOSAT-1's 443 nm band reach it (direct noise only)?

**9.9** **Aerosol-model bias.** With $L_a(865) = 2.25$ W m⁻² µm⁻¹ sr⁻¹, the processor assumes $\alpha = 0.8$ and the true value is 1.0. Compute the error in $L_w(443)$ as a percentage of 7.02 W m⁻² µm⁻¹ sr⁻¹. Does it fall with aggregation?

### Answers

**9.1** 0.702 W m⁻² µm⁻¹ sr⁻¹, 1.0 % of Ltyp.

**9.2** 22.4; the 2.0 ms value of 24.7 is only 10 % above it, so at the default dwell the correction noise is nearly equal to the direct noise.

**9.3** 230.7 pixels, a 15.2-pixel (507 m) square; 16 × 16 binning gives 534 m and SNR 632.

**9.4** $1.057 \times 10^{-4}$; 138 px, 4.59 km. At 865 nm $L_w \approx 0$, so a relative-to-$L_w$ requirement is undefined; the NIR stray light must be limited relative to the aerosol radiance it would be mistaken for, since it is multiplied by $\kappa$ into the blue.

**9.5** 29.7°, equal to the solar zenith angle; east, because the Sun is in the eastern sky at 10:01 local time and the specular point lies towards the Sun.

**9.6** 12.9 pixels; SNR 373.

**9.7** 66.8 pixels, a 273 m side.

**9.8** SNR 400; 14.85 pixels, a 129 m side.

**9.9** −13.5 % (the retrieved $L_w$ is too high by 13.5 %); no, it is a bias that varies with the aerosol and does not average down.

*[Source: analysis/ch09_ocean_colour.py section P and sections A–F; analysis/ch09_glint.py]*

---

## Sources cited in this chapter

OOWB, IOCCG-13, IOCCG-10, IAU-B3, KAY2009, HAWKEYE, SEADAS (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S4, *Attitude Determination and Control*. EOSAT-1 configuration: `orbit.yaml`, `payload.yaml`, `planning/planner.yaml`; extensions X-02 to X-08 (`EOSAT1_EXTENSIONS.md`).

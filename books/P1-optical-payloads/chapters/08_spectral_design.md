# Chapter 8 — Spectral Design: Bands and Filters

> **Recommended background.** IOCCG Report 1, *Minimum Requirements for an Operational Ocean-Colour Sensor for the Open Ocean*, Section 4 [IOCCG-1], and IOCCG Report 13, Sections 4.7 to 4.9 [IOCCG-13], for band sets and spectral requirements; the *Ocean Optics Web Book* on absorption and scattering in sea water [OOWB]. The chapter uses the telecentric lens model of Chapter 3, the detector of Chapter 5 and the radiometry of Chapter 6, and feeds the ocean-colour algorithms of Chapter 9 and the spectral calibration of Chapter 10.

The bands of an imager decide what it can measure. Spatial resolution can be traded by aggregation and SNR by integration, but a band placed in the wrong part of the spectrum, or one that leaks light from outside its passband, gives a wrong answer however good the rest of the instrument is. This chapter explains why EOSAT-1's four bands sit where they do, compares the ways of putting several bands on one focal plane, works out what the angle of the light does to an interference filter, computes how much out-of-band leakage an ocean-colour band can tolerate, sets the line spacing of the four-line detector of extension X-03 and the band-to-band registration budget that follows, and reconciles two disagreeing statements of the band widths.

## Learning outcomes

By the end of this chapter you will be able to:

1. Select band centres and widths from the absorption and reflectance features of a target and from atmospheric windows.
2. Compare filter technologies (strip and butcher-block interference filters, filter wheels, dispersive and tunable options).
3. Compute the angle-of-incidence shift of an interference filter, out-of-band leakage and the radiometric error it causes.
4. Specify spectral response functions, band-to-band registration and polarisation sensitivity.

---

## 8.1 Why these four bands

EOSAT-1's mission configuration lists bands at 443, 560, 665 and 865 nm (`mission.yaml: payload.bands`), and the payload manual gives widths of 20, 35, 30 and 40 nm with their applications (manual 06 §2.1). Each band answers a physical question about the water or the atmosphere above it.

### 8.1.1 Chlorophyll absorption at 443 nm

Phytoplankton contain chlorophyll-a, whose absorption has a strong maximum in the blue near 440 nm and a weaker one in the red near 675 nm. As chlorophyll concentration rises, the water absorbs more blue light and its colour shifts from deep blue towards green. Ocean-colour algorithms exploit this through ratios of blue to green reflectance: the blue band falls as chlorophyll rises while the green band changes little [OOWB]. A band at 443 nm sits on the absorption maximum. Every ocean-colour sensor since the Coastal Zone Color Scanner has carried one, and IOCCG Report 1 includes the 438–448 nm channel in its recommended minimum set C2 [IOCCG-1 §4.2].

### 8.1.2 Water-leaving radiance at 555–560 nm

The green band is the reference against which the blue absorption is measured. Near 555 nm the absorption by phytoplankton is low and backscattering by particles controls the water-leaving radiance, so the band responds to turbidity and serves as the denominator of the blue/green ratio. IOCCG-1's channel 4 spans 550–565 nm and notes that its width is constrained by water-vapour absorption between 567 and 637 nm [IOCCG-1 §4.2].

### 8.1.3 665 nm: sediment and the fluorescence neighbour

In the red, pure water absorbs strongly, so over clear open ocean the water-leaving radiance is very small; where it is not small, the cause is usually suspended sediment, which makes the red band the coastal turbidity band. The red band also lies just short of the chlorophyll fluorescence emission near 683 nm, which IOCCG-13 serves with a separate 678 nm band of 10 nm width and an SNR specification of 1400 [IOCCG-13 Table 4.1]. EOSAT-1's 665 nm band, 650–680 nm, overlaps that 678 nm band, so in high-chlorophyll water some fluorescence enters it.

### 8.1.4 865 nm: atmospheric correction and land–sea

Over open ocean the water-leaving radiance in the near-infrared is close to zero, because water absorbs NIR light within centimetres. Whatever radiance the instrument sees at 865 nm is therefore atmosphere (Rayleigh and aerosol scattering) plus any glint or whitecaps. Atmospheric-correction algorithms measure the aerosol signal at two NIR bands, extrapolate it into the visible with an aerosol model, and subtract it [IOCCG-10]. With only one NIR band EOSAT-1 must assume the aerosol's spectral shape, which Chapter 9 discusses. The band also separates land, which is bright in the NIR, from water, which is dark: hence the manual's "land–sea mask". IOCCG-1's channel 1 spans 855–890 nm for this role, placed in a window of high atmospheric transmittance [IOCCG-1 §4.1].

#### Worked Example 8.1 — EOSAT-1's bands against the IOCCG band sets

**Inputs.** EOSAT-1 centres (`mission.yaml`) and widths (manual 06 §2.1); IOCCG-1 channels and combinations [IOCCG-1 §4.2]; IOCCG-13 Table 4.1 centres and widths [IOCCG-13].

**Method.** Compute each band's edges, find which IOCCG-1 channels it overlaps, compare its width with IOCCG-13's, and compute the SNR gain that the extra width buys (signal proportional to width; shot-limited SNR proportional to its square root).

**Result.** Table 8.1 and Figure 8.1.

**Table 8.1** — EOSAT-1 bands against IOCCG-1 and IOCCG-13.

| EOSAT-1 band | Edges (nm) | IOCCG-1 channel overlapped | IOCCG-13 width (nm) | Width ratio | Shot-limited SNR ratio | Note |
|---|---|---|---|---|---|---|
| 443 ± 10 | 433–453 | 6 (438–448) | 15 | 1.33 | 1.155 | in C1–C6 sets |
| 560 ± 17.5 | 542.5–577.5 | 4 (550–565) | 15 (at 555) | 2.33 | 1.528 | 10.5 nm into the 567–637 nm water-vapour band |
| 665 ± 15 | 650–680 | none | 10 | 3.00 | 1.732 | overlaps IOCCG-13's 678 nm fluorescence band |
| 865 ± 20 | 845–885 | 1 (855–890) | 40 | 1.00 | 1.000 | lower edge 10 nm below IOCCG-1's window |

*[Source: `analysis/ch08_spectral.py` block S1]*

**Sanity check.** The SNR ratios are the square roots of the width ratios. EOSAT-1's set (blue, green, NIR plus a red band) contains IOCCG-1's channels 6, 4 and 1 but not channel 5 (490 nm) or channel 2 (750 nm), so it is a subset of neither C1 (channels 1, 2, 4, 5) nor C2. It is a four-band compromise between ocean-colour and general multispectral imaging; Chapter 9 shows what that costs in chlorophyll retrieval and atmospheric correction.

![Figure 8.1](figures/out/fig_P1_08_1_bands.png)

**Figure 8.1** — EOSAT-1's four bands over the IOCCG-13 typical clear-ocean TOA radiance, with the IOCCG-1 minimum channels and the 567–637 nm water-vapour band.

*[Source: `figures/scripts/fig_P1_08_1_bands.py`; values [IOCCG-13] Table 4.1, [IOCCG-1] §4.2]*

The bands are two to three times wider than IOCCG-13's in the green and red. The width buys SNR: Chapter 6 showed the 1 km SNR exceeds specification by factors of 2.6 to 3.9 in the visible, and narrowing the green and red bands to IOCCG-13's widths would cut the shot-limited SNR by the factors in Table 8.1. The price is spectral purity: a wide band integrates over a sloping spectrum, so its effective centre depends on the scene, and it reaches into absorption features its neighbours avoid.

---

## 8.2 Filter technologies

### 8.2.1 Interference filters and their angular shift

Narrow-band filters for the VNIR are thin-film interference filters: stacks of alternating high- and low-index dielectric layers whose reflections interfere constructively in the passband and destructively outside it. Their passband depends on the optical path difference between reflections, which for a ray at angle $\theta$ to the normal is shorter than at normal incidence. The centre wavelength shifts towards the blue as

$$\lambda(\theta) = \lambda_0 \sqrt{1 - \left(\frac{\sin\theta}{n^*}\right)^2}$$

where $n^*$ is the effective index of the stack, typically between about 1.5 and 2.1 depending on the layer materials and the design. This book uses $n^*$ = 2.0 as an assumption, the value Chapter 3 also uses. For small angles the shift is $\lambda_0 \theta^2 / (2 n^{*2})$.

The angle of the light at a focal-plane filter has a chief-ray part and a cone part. The chief-ray angle (CRA) is the angle of the centre of the beam, which depends on where the exit pupil is: an image-space telecentric lens has its exit pupil at infinity and CRA zero across the field, while a simple lens with its stop at the lens has a CRA equal to the field angle. The cone part remains even with CRA zero: the beam converges at the f-number, with marginal rays at $\arctan(1/2N)$ = 10.12° for N = 2.8. A filter in a converging beam sees every angle in the cone, so its effective passband is the average of the shifted passbands, weighted by the pupil illumination: it shifts blue, broadens, and loses some peak transmittance.

#### Worked Example 8.2 — Filter shift across a near-telecentric field

**Inputs.** Band centres; $n^*$ = 2.0 (assumed); N = 2.8 [EXTENSION X-02], marginal angle 10.12°; field half-angle 14.928° (`payload.yaml` geometry). Chief-ray angle at the field edge: zero for the ideal telecentric model of Chapter 3, 5° as the design allowance for the real near-telecentric lens of X-01 (assumed), and 14.928° for a non-telecentric lens with its stop at the lens.

**Method.** For each band and CRA compute (a) the chief-ray shift and (b) the mean shift over a uniformly filled circular pupil, by averaging $\lambda(\theta)$ over the pupil numerically. The centre-to-edge change in the cone-mean shift is what varies across the swath. Multiply it by the logarithmic slope of the IOCCG-13 $L_\mathrm{typ}$ spectrum to estimate the radiance change that an uncorrected shift would cause.

**Result.** Table 8.2 and Figure 8.2.

**Table 8.2** — Interference-filter blue shift (nm) at the four bands, $n^*$ = 2.0, f/2.8 cone.

| Band (nm) | Cone mean, CRA 0° | Chief, CRA 5° | Cone mean, CRA 5° | Chief, CRA 14.93° | Cone mean, CRA 14.93° | Centre-to-edge change, CRA 5° | as % of width | Centre-to-edge change, non-telecentric | as % of width | Radiance change at edge, CRA 5° | non-telecentric |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 443 | 0.87 | 0.42 | 1.26 | 3.69 | 4.36 | 0.40 | 2.0 % | 3.49 | 17.5 % | +0.021 % | +0.181 % |
| 560 | 1.09 | 0.53 | 1.60 | 4.66 | 5.51 | 0.50 | 1.4 % | 4.42 | 12.6 % | +0.316 % | +2.784 % |
| 665 | 1.30 | 0.63 | 1.89 | 5.54 | 6.54 | 0.60 | 2.0 % | 5.25 | 17.5 % | +0.345 % | +3.039 % |
| 865 | 1.69 | 0.82 | 2.46 | 7.21 | 8.51 | 0.78 | 1.9 % | 6.82 | 17.1 % | +0.268 % | +2.359 % |

*[Source: `analysis/ch08_spectral.py` block S2]*

**Sanity check.** The small-angle formula gives the chief-ray shift at 14.93° for 665 nm as 5.64 nm against the exact 5.54 nm, and Chapter 3's script, which samples the cone differently, gives cone means within 0.2 nm of Table 8.2 (1.29 and 6.72 nm at 665 nm against 1.30 and 6.54 nm). The radiance changes are positive because the TOA ocean spectrum falls with wavelength (Figure 8.1), so a blue shift moves the band onto brighter light.

![Figure 8.2](figures/out/fig_P1_08_2_filter_shift.png)

**Figure 8.2** — (a) Chief-ray blue shift against incidence angle for the four bands ($n^*$ = 2.0), with the 5° design allowance and the 14.9° non-telecentric field edge. (b) The 665 nm passband (model shape) at the centre of the field and at the edge for CRA 5° and 14.9°, each shifted by its cone-mean value.

*[Source: `figures/scripts/fig_P1_08_2_filter_shift.py`]*

The cone shift at the centre of the field, about 2 % of the band width, is the same for every pixel and is absorbed into the measured spectral response. What matters is the variation across the swath, because it makes the spectral response pixel-dependent. With a near-telecentric lens (CRA 5°) the variation is 1.4–2.0 % of the width and changes the band radiance by at most 0.35 % for an ocean spectrum; with a non-telecentric lens it reaches 17.5 % of the width and 3 % in radiance. A relative flat field with EOSAT-1's lamp does not remove this error, because the lamp's spectrum differs from the ocean's, so a pixel-dependent shift produces a scene-dependent error. Extension X-01 asks for a near-telecentric lens to keep this error to a few tenths of a per cent, and Chapter 3's paraxial model is telecentric for the same purpose.

### 8.2.2 Strip and butcher-block filters on the die

When several bands share one focal plane, each band needs its own filter over its own pixels. A strip filter is a set of narrow filter stripes deposited side by side on one substrate, each over one detector line; a butcher-block filter is assembled from separately coated pieces cut and bonded together. Either is mounted a short distance above the die, and the gap between the filter and the silicon sets how cleanly the bands are separated.

The geometry is simple and decides the line spacing. A beam converging at f/N onto a pixel has, at a height $g$ above the focal plane, a footprint of width $g/N$. Every ray reaching a pixel must pass through that pixel's filter stripe, so the stripe must be at least $g/N$ wide at the filter plane, plus a dead zone where the stripes meet. That dead zone covers the bond line or the edge roll-off of the coating, and is usually blackened to stop stray light crossing between bands. The line spacing is therefore at least

$$s \geq \frac{g}{N} + w_\mathrm{dead}$$

For EOSAT-1, assuming a 0.30 mm air gap and a 50 µm masked dead zone, $s \geq$ 107.1 + 50 = 157.1 µm, which rounds up to 30 pixels, $s$ = 165.0 µm. This book adopts 165 µm as the line spacing of extension X-03 [EXTENSION X-03; value defined in this chapter]. The four lines then span 500.5 µm of the die. Figure 8.3 shows the layout.

![Figure 8.3](figures/out/fig_P1_08_3_fpa_layout.png)

**Figure 8.3** — EOSAT-1's four-line focal plane. (a) Plan: the band lines at 165 µm (30 pixel) spacing under their strip filters, with black masks over the dead zones (not to scale across track). (b) Section: the f/2.8 cone through the 0.30 mm gap sets a 107 µm footprint at the filter plane.

*[Source: `figures/scripts/fig_P1_08_3_fpa_layout.py`; `analysis/ch08_spectral.py` block S4]*

Planet's frame cameras illustrate the alternatives on area sensors. The PlanetScope Dove used a split-frame arrangement in which one part of the frame carries an RGB colour mosaic and another a NIR filter, and the SuperDove a butcher-block filter with eight bands across one area sensor [PLANET-SPECS]. Figure 8.4 compares the layouts schematically.

![Figure 8.4](figures/out/fig_P1_08_4_filter_layouts.png)

**Figure 8.4** — Ways of putting several bands on one focal plane: (a) strip filters over four linear arrays (EOSAT-1, X-03); (b) a split-frame area sensor (Dove class); (c) a butcher-block filter over an area sensor (SuperDove class, eight bands); (d) a filter wheel that takes the bands in sequence.

*[Source: `figures/scripts/fig_P1_08_4_filter_layouts.py`; arrangements described in [PLANET-SPECS]]*

### 8.2.3 Filter wheels and sequential bands

A filter wheel puts one filter at a time in the beam. It allows many bands and a single detector, and it is the standard design for laboratory multispectral cameras and some framing imagers on stabilised platforms. On a moving pushbroom it fails, because the bands would be taken at different times over different ground. EOSAT-1's configuration has a filter wheel (`PAYLOAD_SELECT_FILTER`, 2 s per 90° step), and the configuration's own description of the instrument as a four-band simultaneous pushbroom (`data_rate = 8192 × 4 × 12 × line_rate`) shows that it cannot be the band selector. In 2 s the ground track moves 14.08 km, 422 GSD, so three steps between four bands would separate their images by 42.25 km. Extension X-03 therefore reads the wheel as a calibration and neutral-density wheel ahead of the lens (open, closed, neutral density, calibration diffuser or lamp positions), consistent with its use in the calibration modes of Chapter 10.

### 8.2.4 Dispersive spectrometers

A hyperspectral instrument disperses the light of each ground element across a second detector dimension with a grating or prism, so that a pushbroom slit image records a full spectrum for each across-track pixel. PACE's Ocean Color Instrument covers about 340 to 895 nm hyperspectrally, with additional SWIR bands, at about 1 km resolution [OCI]; HawkEye, a 3U CubeSat imager, carries eight discrete bands from 412 to 867 nm at about 120 m [HAWKEYE]. A spectrometer avoids filters and their angular shift, places bands anywhere in post-processing and resolves narrow features (fluorescence, phytoplankton pigments), but spreads the light of each pixel over many detector rows, so the signal per band is lower for the same aperture and dwell, and the instrument is larger. For EOSAT-1's 6U envelope and its four-band requirement, filters are the right choice; for a future ocean-colour CubeSat that wants pigment discrimination, the spectrometer is the design to study.

---

## 8.3 The spectral response function

### 8.3.1 Centre, FWHM and out-of-band response

The relative spectral response (RSR) of a band is its normalised response against wavelength, the product of filter transmittance, optics transmittance and detector QE. It is characterised by its centre (often the response-weighted mean wavelength), its full width at half maximum (FWHM), and its out-of-band (OOB) response, the response outside the passband. IOCCG-13 defines band edges where the transmission falls to 0.01, asks that out-of-band response be less than 1 % of the total response, and asks that each centre be known to about 0.5 nm with element-to-element variation below 0.5 nm [IOCCG-13 §4.7.7, §4.9.4]. The relative-response metric is convenient, but it can mislead badly in the NIR, as the next worked example shows.

### 8.3.2 Out-of-band leakage error for an ocean spectrum

The signal of a band with transmittance $T(\lambda)$ is proportional to $\int L(\lambda) T(\lambda) \eta(\lambda) \lambda \, \mathrm{d}\lambda$ (photon-weighted). If the filter leaks a fraction $\epsilon$ of its peak transmittance over a range outside the band, the leaked signal adds to the in-band signal in the ratio of the integrals.

#### Worked Example 8.3 — Out-of-band leakage at 865 nm

**Inputs.** 865 nm band, 845–885 nm, peak filter transmittance 0.83 (Chapter 6 budget); leakage $\epsilon$ = 0.1 % of peak over 400–700 nm; TOA radiance from IOCCG-13 Table 4.1 $L_\mathrm{typ}$ (ocean) and $L_\mathrm{max}$ (cloud), interpolated linearly in wavelength; QE interpolated between the X-04 points, with 0.35 at 400 nm assumed.

**Method.** Integrate the photon-weighted response in band and out of band; the ratio is the radiometric error. Invert to find the leakage that gives a 1 % error. Compute IOCCG-13's metric, OOB response as a fraction of total response, for the same filter.

**Result.** For the ocean spectrum a leak of 0.1 % over 400–700 nm adds a signal equal to 6.43 % of the in-band signal. Keeping the error to 1 % needs $\epsilon \leq$ 1.55 × 10⁻⁴, and to 0.1 % needs 1.55 × 10⁻⁵. For the flatter cloud spectrum the same leak gives 1.54 % (1 % at $\epsilon$ = 6.49 × 10⁻⁴). By IOCCG-13's metric the 0.1 % leak is 0.74 % of the total response, inside the 1 % criterion.

**Sanity check.** The mean visible $L_\mathrm{typ}$ over 400–700 nm is 8.90 times $L_\mathrm{typ}$(865); a leak over 300 nm at 10⁻³ is equivalent to 0.3 nm of full transmission against 40 nm in band, and 8.9 × 0.3/40 = 6.7 %, close to the computed 6.43 % once the lower QE in the blue is weighted in.

The two metrics disagree by a factor of nine because the NIR band looks at the darkest part of the ocean spectrum while its leak looks at the brightest. A filter that meets a "1 % of total response" OOB specification can still bias the 865 nm radiance by several per cent over ocean, and since atmospheric correction extrapolates the 865 nm aerosol signal into the visible (Chapter 9), the error propagates to every band. EOSAT-1's 865 nm strip filter therefore needs a blocking specification written in radiometric terms: average transmittance over 400–700 nm below 1.3 × 10⁻⁴ (that is, 1.55 × 10⁻⁴ of the 0.83 peak), and the requirement is verified by measuring the filter's OOB transmittance with a spectrophotometer at optical density 4 or better and folding the measured curve through this calculation (Chapter 13). Leakage from the neighbouring strips on the die is part of the same budget, which is one reason the dead zones of Section 8.2.2 are masked black.

---

## 8.4 Band-to-band registration

### 8.4.1 Line spacing and timing

The four band lines of EOSAT-1's die see the same ground at different times. With line spacing $s$ = 30 pixels and the image moving at the velocity-matched 210.9 pixels/s (H2), adjacent bands see a ground element 142.2 ms apart, and the 443 and 865 nm lines 426.7 ms apart. At the configured 244 Hz line rate those delays are 34.71 and 104.12 line periods. They are not whole numbers, because the line rate does not match the ground speed (Chapter 7 §7.4.1), so ground processing cannot register the bands by shifting rows; it must resample.

Earth rotation and attitude motion also move the bands relative to one another. During the delay the Earth rotates under the track, and at the equator the component of the surface velocity across EOSAT-1's ground track is 455.9 m/s. In 142.2 ms that moves the ground 64.8 m, or 1.94 pixels, across track between adjacent bands, and 5.83 pixels between the first and last. The offset is deterministic: it depends on latitude and on the spacecraft's yaw, and ground processing removes it from the orbit and attitude data, or the spacecraft removes it by yaw steering, rotating about the nadir axis so that the detector lines stay perpendicular to the ground velocity relative to the rotating Earth. And any attitude motion between the times the bands look at the same ground displaces them by the angle moved, which is the relative performance error over the delay that Chapter 7 defined.

#### Worked Example 8.4 — Line spacing, band delay and the registration budget

**Inputs.** Line spacing 165 µm (30 px) from Section 8.2.2; image motion 210.9 px/s and GSD 33.39 m (H1, H2); configured line rate 244 Hz (`payload.yaml`); cross-track Earth-rotation velocity 455.9 m/s at the equator (from the track angle in H5). Registration goal 0.2 pixel, which corresponds to IOCCG-13's requirement that each pair of bands overlap by at least 80 % of a pixel [IOCCG-13 §4.9.10]. Altitude knowledge from EOSAT-1's on-board GPS receiver (`aocs.yaml` GPS telemetry): 50 m assumed; yaw knowledge 0.007° from the FINE_POINT figure (`aocs.yaml`).

**Method.** Compute the delays and the deterministic offsets; then build a 1σ budget of the residual misregistration after correction, root-sum-squared. The altitude term arises because the delay model converts the line spacing into a ground distance with the altitude: an altitude error $\delta h$ shifts the bands along track by $3 s \, \delta h / h$ pixels between the extreme bands. The yaw term is the extreme-band separation (90 px) times the yaw knowledge error in radians.

**Result.** Delays and offsets as above. The residual budget is Table 8.3.

**Table 8.3** — Band-to-band registration budget, 443 to 865 nm, after deterministic correction (1σ, pixels).

| Term | 1σ (px) | Basis |
|---|---|---|
| Attitude change between band lines (RPE over 427 ms) | 0.080 | Allocation to S4 |
| Resampling to a common grid | 0.050 | Assumed |
| Lateral colour residual of the lens | 0.050 | Allocation to the lens design (Chapter 4) |
| Altitude knowledge 50 m (on-board GPS) | 0.009 | 90 px × 0.05/513 |
| Yaw knowledge 0.007° | 0.011 | 90 px × 1.22 × 10⁻⁴ rad |
| Line-spacing knowledge 0.1 µm per spacing | 0.055 | Assumed lithographic tolerance, accumulated over three spacings |
| **Root sum square** | **0.121** | Goal 0.2 px; overlap 87.9 % |

*[Source: `analysis/ch08_spectral.py` block S4]*

**Sanity check.** With the altitude taken from a two-line element set instead of the GPS, an error of 1 km would contribute 0.175 pixel on its own and raise the total to 0.213 pixel, over the goal; the result's sensitivity to that one term shows that the GPS altitude must be used in Level-1 processing. Dimensionally, the altitude term is pixels × (km/km).

The worked example also answers a design question. Could the bands be placed so close that the delay is under one line period, avoiding resampling? At 244 Hz the image moves 0.864 pixel per line, so the spacing would have to be under 4.75 µm, less than one pixel, which is impossible with separate filter stripes. Multi-line sensors with strip filters always resample, and the registration budget is mostly a budget for the attitude stability over the delay and for the quality of the resampling.

### 8.4.2 The registration budget as an interface

The budget passes three requirements outward. To S4 it passes a relative pointing requirement over a 427 ms window: 0.08 pixel, 5.2 µrad, 1σ, which is the slow end of the jitter spectrum that Chapter 7's dwell-window allocation does not cover. To the ground segment it passes the use of GPS altitude and attitude telemetry in band registration, with the resampling kernel chosen to keep its own error below 0.05 pixel. To the detector supplier it passes the line-spacing tolerance and the request to measure the actual band offsets in test (Chapter 13), so that the delay model uses measured rather than nominal spacings.

---

## 8.5 Polarisation sensitivity

Light scattered by the atmosphere is partly polarised. Rayleigh scattering produces strong linear polarisation near 90° scattering angle, and reflection from the sea surface polarises light as well [OOWB]. If an instrument's response depends on the polarisation of the incoming light, a polarised scene gives a radiance error that varies with the viewing geometry. IOCCG-13 defines polarisation sensitivity as $(P_\mathrm{max} - P_\mathrm{min})/(P_\mathrm{max} + P_\mathrm{min})$, the variation of response as a linearly polarised source is rotated, and notes that an uncorrected sensitivity of 1 % can cause up to 1 % error in TOA reflectance. It recommends less than 1 % by design or with a scrambler, preferably well below 0.5 %, and characterisation to about 0.2 % [IOCCG-13 §4.7.8, §4.8.4.2, §4.9.8].

For a sensitivity $m$ and a scene of degree of linear polarisation (DoLP) $P$, the worst-case radiance error is $m P$. The DoLP of the TOA ocean scene depends on geometry; taking 0.3, 0.5 and 0.7 as a range of assumed values, a 0.5 % error budget allows sensitivities of 1.67 %, 1.0 % and 0.71 %, and a 1 % sensitivity gives errors of 0.3, 0.5 and 0.7 %. Chapter 6's uncertainty budget carries 0.5 % (1 % sensitivity at DoLP 0.5).

Polarisation sensitivity arises wherever light meets a surface at non-normal incidence with unequal reflectance or transmittance for the two polarisations. In a refractive, on-axis, near-telecentric lens the angles are small and symmetric, and the main sources are the interference filters, whose s- and p-polarised passbands separate as the angle grows, and any fold mirror. The near-telecentric design of X-01 therefore helps polarisation as well as filter shift. EOSAT-1 has no scrambler, so its sensitivity must be measured per band and across the field in the laboratory with a rotating polariser (Chapter 13) and kept below 1 %.

---

## 8.6 Reconciling EOSAT-1's band widths

The payload manual gives the band widths as 20, 35, 30 and 40 nm (manual 06 §2.1). The simulator's payload model carries 20, 20, 20 and 40 nm in its band table (`payload_basic.py`, `_BANDS`). This book uses the manual's values, which describe the instrument, and records the disagreement [EXTENSION X-06; `NUMBERS.md` discrepancy 3]. The choice is not cosmetic: it changes the signal in two bands and the spectral purity of one.

> **Design-review finding P1-DR-07 — two sets of band widths, and a green band in the water-vapour region.**
> *Observation.* The manual's widths (20/35/30/40 nm) and the model's (20/20/20/40 nm) differ for the 560 and 665 nm bands. With the manual's 35 nm, the green band (542.5–577.5 nm) extends 10.5 nm into the 567–637 nm water-vapour absorption band that IOCCG-1 identifies as a constraint on that channel [IOCCG-1 §4.2]; with 20 nm it extends 3.0 nm.
> *Consequences.* With the model's widths the pixel SNR at $L_\mathrm{typ}$ falls from 131.7 to 98.3 at 560 nm and from 88.0 to 70.6 at 665 nm, and the 1 km SNR from 3943 to 2943 and from 2636 to 2115, all still above the IOCCG-13 specification of 1000. With the manual's widths the green band's signal depends on atmospheric water vapour, a few-per-cent effect that atmospheric correction must model, and the red band overlaps the 678 nm fluorescence band.
> *Options.* (a) Adopt the manual's widths in the simulator, accepting the water-vapour sensitivity and documenting it for Chapter 9's correction. (b) Adopt 20 nm for the green and red bands (the model's widths) in the manual and in this book, accepting the SNR loss, which leaves margins of 2.9 and 2.1 at 1 km. (c) Adopt a 20 nm green band (550–570 nm) and keep 30 nm in the red.
> *Recommendation.* (c): it removes most of the water-vapour overlap at a cost of 25 % in green SNR and keeps the red band's extra SNR for coastal sediment work. The decision belongs to the author; nothing in `sim/` is changed, and this book continues to use the manual's widths until it is made.

*[Source: `analysis/ch08_spectral.py` block S1]*

A second small reconciliation concerns the green band's reference radiance. EOSAT-1's band is centred at 560 nm, but IOCCG-13 tabulates 555 nm; interpolating the table gives 32.86 W m⁻² µm⁻¹ sr⁻¹ at 560 nm, 3.1 % below the 33.9 used in Chapter 6. The difference is within the margin of every SNR result and is recorded so that a later revision can use the interpolated value.

---

## Summary

EOSAT-1's four bands each answer one question: chlorophyll absorption at 443 nm, a low-absorption green reference at 560 nm, red sediment at 665 nm and atmospheric correction with land masking at 865 nm. They contain three of IOCCG-1's minimum channels but match none of its recommended sets, and the green and red bands are two to three times wider than IOCCG-13's, which buys SNR at the cost of spectral purity. Interference filters shift blue with incidence angle; in an f/2.8 cone the shift is 0.9 to 1.7 nm at the centre of the field, and a near-telecentric lens with a 5° edge chief-ray angle keeps the variation across the swath to 2 % of the band width and 0.35 % in radiance, against 17.5 % and 3 % for a non-telecentric lens. A 0.1 % visible leak in the 865 nm filter biases the ocean signal by 6.4 % although it meets IOCCG-13's 1 %-of-response metric, so the NIR filter needs blocking below about 1.3 × 10⁻⁴. The filter gap and the f/2.8 cone set the line spacing at 30 pixels, 165 µm; the bands are 142 ms apart, Earth rotation offsets them by 1.94 pixels per spacing, and after correction with GPS altitude the registration residual is 0.12 pixel against a 0.2 pixel goal. Finding P1-DR-07 puts the disagreement between the manual's and the model's band widths to the author.

---

## Problems

**8.1** Explain why a 20 nm width at 443 nm is a compromise between SNR and spectral purity, and compute the shot-limited SNR gain over IOCCG-13's 15 nm.

**8.2** What out-of-band leakage, as a fraction of peak transmittance uniformly over 400–700 nm, produces a 1 % error at 865 nm for an ocean ($L_\mathrm{typ}$) spectrum, and for a cloud ($L_\mathrm{max}$) spectrum?

**8.3** Choose a line spacing that keeps the band delay below one line period at 244 Hz. Is it achievable with strip filters?

**8.4** Compare sequential (filter wheel) and simultaneous band capture for EOSAT-1: how far does the ground move during one 90° wheel step, and between the first and fourth band?

**8.5** Estimate the polarisation sensitivity that would produce a 0.5 % error over a scene with DoLP 0.5, and with DoLP 0.7.

**8.6** Compute the chief-ray blue shift of the 665 nm filter at a 10° incidence angle ($n^*$ = 2.0).

**8.7** Recompute the registration budget of Table 8.3 with the altitude taken from a two-line element set (1 km error). Does it meet 0.2 pixel?

**8.8** For a 100 µm line spacing, compute the band delay and the Earth-rotation cross-track offset at the equator.

### Answers

**8.1** √(20/15) = 1.155; the wider band integrates more of the sloping spectrum and reaches nearer neighbouring features.

**8.2** Ocean 1.55 × 10⁻⁴; cloud 6.49 × 10⁻⁴.

**8.3** Below 4.75 µm, less than one pixel: not achievable; EOSAT-1's 165 µm gives 34.71 line periods.

**8.4** 14.08 km (422 GSD) per step; 42.25 km over three steps.

**8.5** 1.0 %; 0.71 %.

**8.6** 2.51 nm.

**8.7** Altitude term 0.175 px; RSS 0.213 px, which exceeds 0.2.

**8.8** 18.18 px, 86.2 ms; 39.3 m (1.18 px). With the ground-relative speed of Table 2.2 in place of the non-rotating 210.9 px/s, as in Chapter 2's finding P1-DR-02, the delay is 85.3 ms and the offset 39.4 m; the 1 % difference is the Earth-rotation change in ground speed.

---

## Sources cited in this chapter

IOCCG-1, IOCCG-13, OOWB, IOCCG-10, PLANET-SPECS, OCI, HAWKEYE (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: S4, *Attitude Determination and Control*. EOSAT-1 configuration files and simulator models are cited where used.

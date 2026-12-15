# Chapter 1 — The Optical Payload in the Mission

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 4 (requirements and trade studies) and Chapter 8 (budgets and margins); ECSS-E-ST-10C Rev.1 (system engineering general requirements) and ECSS-E-ST-10-02C Rev.1 (verification); IOCCG Report 13, *Mission Requirements for Future Ocean-Colour Sensors*, Chapter 4. Numbers in this chapter come from `analysis/ch01_requirements.py` and the volume's baseline check, `analysis/00_baseline_check.py`; they are listed in `analysis/NUMBERS_ch01.md`.

An optical payload is the part of an Earth-observation satellite that the users of the mission care about. Everything else on the spacecraft, from the battery to the star tracker, exists to put the instrument in the right place, point it at the right ground, keep it at the right temperature and carry its data home. This chapter follows a user need for ocean-colour data down to the numbers an instrument engineer can design to: ground sample distance, swath, spectral bands, signal-to-noise ratio, image sharpness and radiometric accuracy. It then sets EOSAT-1's imager beside instruments that have flown, so that its numbers can be judged against real designs, and shows which of its requirements become requirements on the rest of the spacecraft. The chapter ends by separating what the EOSAT-1 configuration already fixes from what the rest of this book has to design.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Trace an Earth-observation need through a science traceability matrix to instrument requirements on GSD, swath, revisit, bands, SNR, MTF and radiometric accuracy.
2. Write verifiable instrument requirements and assign each a verification method (test, analysis, review of design, inspection) as ECSS-E-ST-10-02 defines them.
3. Place an instrument among flown imagers by GSD, swath, bands and SNR, and explain the trade each made.
4. Identify which payload numbers drive which platform budgets: pointing, power, thermal and data.

---

## 1.1 What an optical payload has to deliver

### 1.1.1 From user need to measurement

Users rarely ask for an instrument. An oceanographer asks where the boundary between two water masses lies this week, a fisheries agency asks where a bloom is spreading, a coastal manager asks how much sediment a river delivered after a storm. Each question names a geophysical quantity (a chlorophyll concentration, a front, a sediment load) and a place and time scale. The payload engineer's first job is to turn that question into something an instrument can measure.

For ocean colour the measured quantity is the spectral radiance leaving the top of the atmosphere in a few narrow wavelength bands. Most of that radiance is light scattered by the atmosphere; the useful part is the small fraction that entered the sea, was scattered back by water, phytoplankton and suspended particles, and left again. Chlorophyll absorbs strongly in the blue, so a bloom darkens the 443 nm band relative to the green; sediment brightens the red; the near-infrared is almost black over clear water, which lets the atmospheric contribution be estimated there and removed from the other bands. The chain from top-of-atmosphere radiance to chlorophyll runs through atmospheric correction and bio-optical algorithms, and Chapter 9 covers the parts the instrument must support. Here it is enough to see why the measurement is demanding: the instrument has to sense small differences in a signal that the atmosphere has already diluted, so its noise and calibration errors must be a small fraction of a small fraction [IOCCG-13], [OOWB].

*[Source: IOCCG-13 (mission requirements; why TOA ocean signals demand high SNR and accuracy); OOWB (radiometric quantities, water-leaving radiance)]*

### 1.1.2 Spatial, spectral, radiometric and temporal resolution

Four kinds of resolution describe what an imager can deliver, and each maps to instrument parameters.

- **Spatial resolution** is how finely the ground is sampled and how sharply it is imaged. Its two numbers are the ground sample distance (GSD), the spacing of pixel centres on the ground, and the modulation transfer function (MTF), which says how much contrast survives at each spatial frequency. A small GSD with a poor MTF produces many pixels of blur.
- **Spectral resolution** is the number, centres and widths of the bands, and how cleanly each band rejects light outside it.
- **Radiometric resolution** is the smallest change in radiance the instrument can detect, set by its noise. It is usually specified as a signal-to-noise ratio (SNR) at a reference radiance, or as a noise-equivalent radiance difference (NEΔL). Quantisation depth (12 bit on EOSAT-1, `payload.yaml: bits_per_pixel`) bounds it but rarely sets it.
- **Temporal resolution** is how often a given place can be imaged: the revisit, which depends on swath, orbit and pointing agility, and in practice on cloud.

These pull against each other inside a fixed volume, mass and power. Halving the GSD over the same swath doubles the pixel count across track, quadruples the data rate (twice the pixels per line and twice the lines per second) and, for the same optics speed, collects a quarter of the light per pixel. Narrowing a band improves spectral purity and costs signal. Widening the swath improves revisit and, for a fixed detector, coarsens the GSD. Chapter 3 and Chapter 6 put numbers on these couplings for EOSAT-1; this chapter uses them to read the requirements.

### 1.1.3 The instrument as a measuring device

An imager is a radiometer with a very large number of channels. Like any measuring instrument it has an **accuracy** (how close its calibrated output is to the true radiance), a **precision** (how much repeated measurements of the same radiance scatter, which is the noise) and a **stability** (how its response drifts over the mission). Ocean-colour science depends heavily on the third. A slow 1 % drift in the blue band's gain over a year shows up as a spurious trend in chlorophyll, and IOCCG-13 sets a goal of 0.5 % uncertainty in top-of-atmosphere radiance after vicarious calibration for exactly this reason [IOCCG-13 §4.8.4]. The instrument cannot reach that alone. MEISTER2011 splits the error budget so that a 0.5 % total needs components no larger than about 0.2 %, and notes that a pre-launch absolute calibration of about 2 % is then refined on orbit against ground and ocean references [MEISTER2011]. The requirement on a small satellite's instrument is therefore partly a requirement on its calibration system and its stability, which Chapter 10 treats.

*[Source: IOCCG-13 §4.8.4 (0.5 % TOA uncertainty goal); MEISTER2011 (error-budget split, 2 % pre-launch absolute calibration)]*

---

## 1.2 The science traceability matrix

### 1.2.1 Objectives, measurements, instrument requirements

A science traceability matrix (STM) is a table that links each science objective to the measurement that answers it, the instrument performance that makes the measurement possible, and the mission (orbit, pointing, operations) performance the instrument needs. NASA uses it as a standard product of mission formulation, and the same structure appears in ECSS as the flow from mission requirements to system and instrument requirements [ECSS-E-ST-10], [NASA-SEH]. Its value is traceability in both directions. Reading left to right, every requirement has a reason; reading right to left, every objective has a requirement that carries it. A requirement with no objective is a candidate for deletion, and an objective with no requirement is a gap that will surface at a review.

An STM row is written from the need. Suppose the objective is to map fronts between coastal and shelf waters. A front is a gradient in water properties over a few hundred metres to a few kilometres, so the measurement is the spatial pattern of water-leaving radiance at a scale finer than that. The instrument requirement follows: a GSD a few times smaller than the feature, an MTF high enough that the gradient is not smeared away, and an SNR high enough that the gradient stands above the noise after the pixels are averaged to the product scale. The mission requirement completes the row: a Sun-synchronous orbit with a fixed morning crossing time, so that illumination repeats from pass to pass, and nadir imaging in the fine-pointing mode.

*[Source: ECSS-E-ST-10 (requirement flow-down); NASA-SEH (traceability from objectives to requirements)]*

### 1.2.2 EOSAT-1's ocean-current objective as an STM

EOSAT-1's configuration names its target as `ocean_current_monitoring` and its four bands as 443, 560, 665 and 865 nm (`mission.yaml: payload`). The payload manual describes the bands' purposes: chlorophyll absorption at 443 nm, water-leaving radiance and turbidity at 560 nm, suspended sediment and coastal features at 665 nm, atmospheric correction and land–sea masking at 865 nm (manual 06 §2.1). Figure 1.1 turns these into an STM with four objectives.

![Figure 1.1](figures/out/fig_P1_01_1_stm.png)

**Figure 1.1** — Science traceability matrix for EOSAT-1. Each row links a science objective to its measurement, the instrument requirement that carries it and the mission requirement the instrument depends on. The GSD and revisit values are computed in `analysis/ch01_requirements.py` and `analysis/ch02_revisit.py`; the SNR targets are IOCCG-13 Table 4.1 values.

*[Source: `mission.yaml`, manual 06 §2.1 (bands and purposes); IOCCG-13 Table 4.1 (SNR-spec)]*

The SNR requirements in the matrix are stated at 1 km, the scale at which IOCCG-13 writes its specification for open-ocean products, while the GSD requirement is 35 m. An instrument designed for 33 m pixels does not need to reach an SNR of 1000 in a single pixel; it needs to reach it after averaging the 897 pixels that fall in a 1 km cell (WE 1.1). The matrix also contains a geolocation requirement, which no science objective states explicitly and every product needs, because a front mapped to the wrong place misleads the user who acts on it.

---

## 1.3 The requirements an imager carries

An imager specification groups its requirements by the property they control: geometry, spectrum, radiometry and image quality. This section names the parameters in each group and how a requirement on them is written so that it can be verified; Chapters 2 to 8 derive the numbers.

### 1.3.1 Geometric: GSD, swath, revisit, geolocation

The **GSD** at nadir is the altitude times the instantaneous field of view (IFOV) of one pixel, $p/f$ for a pixel pitch $p$ and focal length $f$:

$$\mathrm{GSD} = h\,\frac{p}{f}$$

At EOSAT-1's 513 km mean altitude, with $p$ = 5.5 µm and $f$ = 84.5 mm (`payload.yaml`), the IFOV is 65.09 µrad and the GSD 33.39 m. The **swath** follows from the number of pixels across track, $N$, and the full field of view $2\arctan(Np/2f)$ = 29.856°: on a flat Earth it is $2h\tan(\mathrm{FOV}/2)$ = 273.5 km, and on a spherical Earth 274.3 km (Chapter 2 derives both). Swath and revisit are linked through the orbit; a geolocation requirement is a requirement on attitude knowledge, orbit knowledge and timing, which Chapter 2 budgets.

A geometric requirement must say at what altitude and where in the field it applies. EOSAT-1's orbit varies between about 503 and 530 km (`orbit.yaml` comment), so its GSD varies between 32.74 and 34.50 m at nadir, and at the swath edge the cross-track GSD grows to 36.1 m at 513 km. "GSD ≤ 35 m" is therefore incomplete; "GSD ≤ 35 m at nadir over the operational altitude range" is verifiable.

### 1.3.2 Spectral: centres, widths, out-of-band response, registration

Each band needs a centre wavelength with a tolerance, a width (usually the full width at half maximum, FWHM), a limit on the response outside the band and, for a multi-band instrument, a band-to-band registration requirement: the pixels of different bands must look at the same ground to a fraction of a pixel. The out-of-band requirement matters most for the weakest band. EOSAT-1's 865 nm band sees a typical ocean radiance of 4.5 W m⁻² µm⁻¹ sr⁻¹ while the 443 nm band sees 70.2 [IOCCG-13 Table 4.1], so a small leak of blue light into the near-infrared filter is a large relative error there (Chapter 8, WE 8.3).

### 1.3.3 Radiometric: SNR, dynamic range, accuracy

The radiometric requirements say how faint a radiance difference the instrument can detect, how bright a scene it can measure without saturating, and how well its output is calibrated. IOCCG-13 gives a reference set for ocean colour (Table 1.1): a typical top-of-atmosphere radiance $L_{typ}$ for a clear ocean scene, a maximum radiance $L_{max}$ for bright clouds, and an SNR specification at $L_{typ}$ for each band [IOCCG-13 Table 4.1]. PACE-SDT gives a second, independent statement of the same quantities in different units, which this book uses as a check on transcription (Chapter 6, Worked Example 6.1) [PACE-SDT].

**Table 1.1** — Ocean-colour reference radiances and SNR specification used for EOSAT-1 (IOCCG-13 Table 4.1; EOSAT-1's 560 nm band uses the 555 nm entry).

| Band (nm) | $L_{typ}$ (W m⁻² µm⁻¹ sr⁻¹) | $L_{max}$ (W m⁻² µm⁻¹ sr⁻¹) | SNR-spec at $L_{typ}$ (1 km product) |
|---|---|---|---|
| 443 | 70.2 | 664 | 1000 |
| 560 | 33.9 | 643 | 1000 |
| 665 | 16.0 | 536 | 1000 |
| 865 | 4.5 | 333 | 600 |

*[Source: IOCCG-13 Table 4.1]*

### 1.3.4 Image quality: MTF and stray light

The MTF at the detector's Nyquist frequency, half the sampling frequency, is the standard single-number image-quality requirement for a sampled imager. It captures the combined effect of diffraction, aberrations, the pixel's own aperture, image motion during the exposure and line-of-sight jitter. Chapter 7 builds the budget; the baseline numbers (NUMBERS.md H4) are 0.389 to 0.328 across track and 0.280 to 0.236 along track, from 443 to 865 nm. Stray light, the light from outside a pixel's footprint that reaches it by scattering or reflection inside the instrument, is the second image-quality requirement for ocean colour, because a dark sea pixel next to a bright cloud is easily contaminated. Chapter 12 sets that value.

### 1.3.5 Writing requirements that can be verified

A requirement is only useful if someone can show that it has been met. ECSS-E-ST-10-02 recognises four verification methods: **test** (measuring the property on the hardware, under representative conditions), **analysis** (showing it by calculation or simulation, including similarity to a qualified item), **review of design** (checking that the design documentation meets it) and **inspection** (examining the hardware or its documentation for a physical feature) [ECSS-E-ST-10-02]. NASA uses the same four, with demonstration in place of review of design [NASA-SEH]. Each requirement is assigned one or more methods at the time it is written, so that the verification plan, the test facilities and the analysis tools exist when they are needed.

A verifiable requirement has a subject, a measurable quantity, a value with a tolerance and the conditions under which it holds. "The imager shall have a good SNR" fails on every count. "The imager shall provide an SNR of at least 600 in the 865 nm band at a top-of-atmosphere radiance of 4.5 W m⁻² µm⁻¹ sr⁻¹, after aggregation to a 1 km grid, at the nominal integration time" passes: it names the band, the radiance, the product scale and the operating condition, and it can be verified by a radiometric model (analysis) checked by an integrating-sphere measurement of signal and noise (test).

*[Source: ECSS-E-ST-10-02 (verification methods T, A, R, I); NASA-SEH (NASA equivalents)]*

#### Worked Example 1.1 — EOSAT-1 instrument requirement set

**Inputs.** Bands 443/560/665/865 nm (`mission.yaml`), widths 20/35/30/40 nm (manual 06 §2.1, reconciliation X-06); 8192 pixels of 5.5 µm on an 84.5 mm focal length and 12-bit digitisation (`payload.yaml`); 513 km mean altitude, 503–530 km range (`orbit.yaml`); IOCCG-13 Table 4.1 reference radiances and SNR specification; IOCCG-13 §4.8.2.2 product scales of 300 m (coastal) and 1 km (open ocean); the volume's extensions X-02 (F/2.8), X-04 (detector) and assumption A-02 (0.1 px jitter).

**Method.** Write one requirement per STM cell, state its conditions, and assign the verification method that would close it. Where the value comes from the configuration, the requirement records the configured design as the threshold with a margin; where it comes from IOCCG-13, the IOCCG value is the threshold.

**Result.** Table 1.2 lists the set. The aggregation numbers behind PLR-05 come from the script: a 300 m cell spans 8.98 pixels a side, 81 pixels in total, and a 1 km cell 29.95 pixels a side, 897 in total. If noise is uncorrelated between pixels, averaging $n$ pixels improves SNR by $\sqrt{n}$, a factor of 8.98 at 300 m and 29.95 at 1 km. With the baseline full-resolution SNRs of 103.8, 131.7, 88.0 and 39.5 (NUMBERS.md H3), the 1 km SNRs are 3109, 3943, 2636 and 1183, all above the IOCCG specification.

**Table 1.2** — EOSAT-1 imager requirements (P1 proposal). Verification: T test, A analysis, R review of design, I inspection.

| ID | Requirement | Basis | Verification |
|---|---|---|---|
| PLR-01 | Nadir GSD ≤ 35 m over 503–530 km | STM SO-1; configured 32.74–34.50 m | A (geometry); T (IFOV measured on a collimator) |
| PLR-02 | Swath ≥ 240 km at 513 km | 2026-08 swath ruling in `payload.yaml` | A; T (field of view on a collimator) |
| PLR-03 | Band centres 443, 560, 665, 865 nm ± 2 nm; FWHM 20, 35, 30, 40 nm ± 2 nm, over the full field | `mission.yaml`, manual 06 §2.1 | T (spectral response with a monochromator) |
| PLR-04 | Integrated out-of-band response ≤ 0.5 % of in-band response in each band | SO-3; set in Ch. 8 | T; A (ocean-spectrum leak error) |
| PLR-05 | SNR at IOCCG-13 $L_{typ}$ after 1 km aggregation ≥ 1000 (443, 560, 665 nm) and ≥ 600 (865 nm) at the nominal integration time | IOCCG-13 Table 4.1 | A (radiometric model); T (integrating sphere, photon transfer) |
| PLR-06 | No saturation below 2 × $L_{typ}$ in any band at the nominal integration time | X-08 dynamic-range policy | A; T |
| PLR-07 | Absolute radiometric uncertainty ≤ 5 % (1σ) after pre-flight calibration; band-to-band relative ≤ 2 % | Ch. 6, Ch. 10; reference imagers [S2-RAD] | A (uncertainty budget); T (calibration) |
| PLR-08 | MTF at Nyquist ≥ 0.2 across and along track, all bands, full field, including smear and jitter | SO-1; Ch. 7 budget | A; T (MTF bench, slanted edge) |
| PLR-09 | Band-to-band registration ≤ 0.2 pixel after ground processing | SO-3 | A; T (focal-plane metrology); in-flight demonstration |
| PLR-10 | Geolocation ≤ 2 GSD (1σ) without ground control points | SO-4; Ch. 2 budget | A (knowledge budget); in-flight verification against landmarks |
| PLR-11 | Polarisation sensitivity and stray-light limits | SO-2, SO-3 | values set in Ch. 8 and Ch. 12 |
| PLR-12 | Mass ≤ 1.1 kg; power ≤ 5.5 W imaging, ≤ 2.4 W standby (cooler separate, ≤ 15 W) | `tcs.yaml`, `eps.yaml` | I (weighing); T (power measurement) |

**Sanity check.** Every row has a method and a basis. The GSD threshold of 35 m holds at the top of the altitude range (34.50 m) with 1.4 % to spare, a thin margin that the requirement states openly; the 240 km swath is exceeded by 33.5 km at 513 km (Section 1.6). The SNR margins at 1 km are large (a factor of 1.97 at 865 nm), which says the 1 km SNR requirement does not drive the design. The full-resolution SNR does: at 865 nm it is 39.5, low enough that read noise matters (Chapter 5).

---

## 1.4 Flown instruments as reference points

A requirement set means little until it is compared with instruments that have been built and flown. This section places EOSAT-1 among the ocean-colour, land and CubeSat imagers of Table 1.3.

### 1.4.1 A large ocean-colour sensor: OCI on PACE

The Ocean Color Instrument on NASA's PACE mission, launched on 8 February 2024 into a 676 km orbit, measures continuously from about 340 to 895 nm plus a set of shortwave-infrared bands, at a resolution of 1050 m, and covers the globe every two days [OCI]. It represents the opposite design point to EOSAT-1: hyperspectral where EOSAT-1 has four bands, kilometre pixels where EOSAT-1 has 33 m ones, and an instrument on a large observatory rather than inside a 6U CubeSat. Its kilometre pixels let it collect far more light per sample, so the SNR specification that IOCCG-13 writes at 1 km is natural for an instrument of its class. EOSAT-1 reaches the same specification only by averaging hundreds of its own pixels.

*[Source: OCI (spectral range, 1050 m resolution, 676 km, launch date, 2-day coverage)]*

### 1.4.2 Land imagers: Landsat 8 OLI and Sentinel-2 MSI

Landsat 8's Operational Land Imager is a pushbroom with a four-mirror anastigmat telescope of 886 mm effective focal length, 30 m multispectral and 15 m panchromatic GSD, and a 185 km swath. Its focal plane is fourteen staggered modules, each with 494 detectors per multispectral band, overlapping to make a continuous line; the normal multispectral integration time is 3.6 ms, and the electronics digitise to 14 bits and send 12 to the ground [KNIGHT2014]. Sentinel-2A's MultiSpectral Instrument has 13 bands at 10, 20 and 60 m, a three-mirror anastigmat feeding visible and shortwave-infrared focal planes separated by a dichroic, a 20.6° field of view and a 295 km swath from 786 km [GASCON2017].

Both are land imagers, but their numbers bracket EOSAT-1's: OLI's GSD and integration time are close to EOSAT-1's 33 m and 4.1 ms, and MSI's swath and field angle are close to its 274 km and 29.9°. Both use reflective telescopes, at focal lengths about ten times EOSAT-1's. Chapter 3 shows why EOSAT-1, with its short focal length and wide field, makes the opposite choice.

*[Source: KNIGHT2014 (OLI design, focal length, FPMs, integration time, quantisation); GASCON2017 (MSI bands, swath, FOV, TMA)]*

### 1.4.3 CubeSat imagers: HawkEye, Dove, SuperDove and TriScape100

HawkEye, on the 3U SeaHawk CubeSat launched on 3 December 2018, is the flown CubeSat ocean-colour instrument closest to EOSAT-1 in purpose. It has eight bands from 412 to 867 nm, a GSD of about 120 m and a scene 200 km wide from a nominal 575 km Sun-synchronous orbit with a 10:30 crossing; its windowless CCD has 10 µm pixels and a typical exposure of 4.1 ms [HAWKEYE]. Planet's Dove and SuperDove are framing cameras on 3U satellites: the original Dove used a four-band split-frame filter and covered a frame about 24 km wide at 3.0 to 4.1 m GSD, and SuperDove uses an eight-band butcher-block filter (stripes of filter over different parts of one sensor) over a 32.5 km frame at 3.7 to 4.2 m [PLANET-SPECS]. The Simera Sense TriScape100, named in EOSAT-1's power and thermal configuration as the reference part for the imager's power, mass and envelope, is a 1.5U frame camera with a 580 mm focal length, 95 mm aperture and a 4096 × 3072 CMOS sensor of 5.5 µm pixels, giving 4.75 m GSD over 19.4 km from 500 km [SIMERA-TS100].

*[Source: HAWKEYE; PLANET-SPECS Table 1-A; SIMERA-TS100]*

Figure 1.2 puts the seven instruments on one chart of GSD against swath. The diagonal lines are lines of constant pixel count across track (swath divided by GSD), and they show the first constraint on any imager: for a given detector format, resolution and coverage trade one for the other. EOSAT-1 sits on the 8192-pixel line with SuperDove and the Dove, at a GSD ten times coarser and a swath ten times wider. HawkEye sits near the 2000-pixel line (1667 implied pixels), and Sentinel-2's 10 m bands need about 29 500 pixels across, which MSI achieves with a staggered array of detector modules.

![Figure 1.2](figures/out/fig_P1_01_2_gsd_swath.png)

**Figure 1.2** — Nadir GSD against swath or frame width for EOSAT-1 and six flown imagers. Horizontal bars show published GSD ranges (altitude-dependent). Diagonal lines are constant pixel counts across track. Values and source keys are in `analysis/NUMBERS_ch01.md`.

*[Source: HAWKEYE, KNIGHT2014, GASCON2017, SIMERA-TS100, PLANET-SPECS; EOSAT-1 from `payload.yaml` and `orbit.yaml`]*

**Table 1.3** — Comparator instruments: published GSD and swath, and the pixel count across track they imply.

| Instrument | GSD (m) | Swath or frame width (km) | Implied pixels across | Bands | Source |
|---|---|---|---|---|---|
| EOSAT-1 | 33.39 | 273.5 | 8192 | 4 | config |
| HawkEye (SeaHawk, 3U) | ~120 | 200 (scene) | 1667 | 8 | HAWKEYE |
| Landsat 8 OLI | 30 | 185 | 6167 | 9 | KNIGHT2014 |
| Sentinel-2A MSI (10 m bands) | 10 | 295 | 29 500 | 13 | GASCON2017 |
| TriScape100 | 4.75 | 19.4 | 4084 | 3 | SIMERA-TS100 |
| Dove Classic | 3.0–4.1 | 24 | 6761 | 4 | PLANET-SPECS |
| SuperDove | 3.7–4.2 | 32.5 | 8228 | 8 | PLANET-SPECS |

The table can be checked against hardware in two places. The TriScape100's implied 4084 pixels sit within 0.3 % of its actual 4096-pixel sensor width, and recomputing its GSD and field from its published optics gives 4.74 m and 2.23°, against the published 4.75 m and 2.22°. OLI's 14 modules of 494 detectors give 6916 detectors per band, more than the 6167 implied by its swath, as they must because the modules overlap.

What did each design trade? HawkEye accepted 120 m pixels to get eight bands and enough signal per pixel from a 3U volume. OLI and MSI bought fine GSD and high SNR with large reflective telescopes and many-module focal planes on spacecraft of hundreds of kilograms or more. The Planet cameras bought fine GSD with long-focal-length framing optics and accepted narrow frames, recovering coverage by flying many satellites. EOSAT-1 sits between HawkEye and the land imagers: about four times finer than HawkEye, with half as many bands, in a 6U volume, and it pays for its wide swath with a single long linear array per band.

---

## 1.5 What the payload asks of the platform

An instrument requirement rarely stays inside the instrument. Figure 1.3 shows where EOSAT-1's imager requirements land on the rest of the spacecraft; each arrow is an interface requirement that another volume of this series owns.

![Figure 1.3](figures/out/fig_P1_01_3_flowdown.png)

**Figure 1.3** — Flow of imager requirements to the platform. Values are computed in `analysis/ch01_requirements.py` from `payload.yaml`, `eps.yaml` and `aocs.yaml`; the thermal value is the Chapter 4 result.

### 1.5.1 Pointing and stability

A pushbroom builds its image line by line as the spacecraft moves, so anything that moves the line of sight during one exposure blurs the image, and anything that moves it between lines distorts it. The volume's jitter allocation is 0.1 pixel rms within one integration time [A-02], which at EOSAT-1's IFOV of 65.09 µrad is 6.51 µrad (1.34 arcsec). A steady body-rate error also smears the image: to keep the smear within 0.1 pixel during one 4.098 ms line, the rate error must stay below 1.59 mrad/s (0.0910 °/s). The geolocation requirement sets a separate requirement on attitude **knowledge**: one GSD at nadir is one IFOV, 0.00373° or 13.4 arcsec. These are three different quantities, high-frequency jitter, low-frequency rate and absolute knowledge, and they are allocated separately to S4, *Attitude Determination and Control*. Chapter 7 writes them in the error-index language of ECSS-E-ST-60-10.

The manual's attitude-quality table (06 §2.4) calls an attitude error below 0.1° "full quality". At 513 km, 0.1° moves the image by 895 m, about 27 GSD. The table mixes pointing error, which shifts the image on the ground, with pointing stability, which blurs it; Chapter 2 and Chapter 7 separate the two (NUMBERS.md H6).

### 1.5.2 Power, thermal and mass

The imager draws 5.5 W while imaging and 2.4 W in standby (`eps.yaml`, from the TriScape100 datasheet), and its focal-plane cooler draws 15.0 W, so imaging costs 20.5 W, of which the cooler is 73 %. That share explains several operational rules in O1: the cooler is switched on only before an imaging window, and the planner limits imaging to 77 % of an orbit at end of life in the worst season (manual 06 §3.2; O1 NUMBER_LOG). The thermal requirements are the focal-plane setpoint of −15 °C with its readiness band (`tcs.yaml fpa_envelope`) and, less visible, the stability of the lens barrel, which holds the focus (Chapter 4). The mass allocation is the 1.1 kg of the thermal model's payload node (`tcs.yaml`).

### 1.5.3 Data volume and downlink

At the configured 244 Hz line rate the focal plane produces 8192 pixels × 4 bands × 12 bit × 244 lines per second = 95.9 Mbit/s, 720 MB per minute of imaging. Ten minutes, the manual's maximum continuous imaging time, fill 7.20 GB of the 20 GB store. At the 128 kbit/s HIGH downlink rate with a 0.8 protocol allowance, returning that raw strip would take about 7 days of continuous contact. The gap between what the instrument can produce and what the link can return is the central fact of EOSAT-1's data budget; compression, region-of-interest products and aggregation close it, and Chapter 11 analyses them. The 4 MB image used by the operations courseware is an abstraction of that larger frame (`payload.yaml` comment, NUMBERS.md H2).

### 1.5.4 Licensing of an imaging system in Canada

A satellite imaging system operated from Canada falls under the *Remote Sensing Space Systems Act*, which requires a licence to operate a remote sensing space system and attaches conditions to how the system and its raw data are controlled [RSSSA]. A licence application describes the instrument's capability (GSD, swath, spectral bands), how commands are protected, and how data are received, stored and distributed. These are payload facts, which is why the payload engineer meets the licensing process early. L1, *Space Law, Licensing and Export*, covers the process; this volume supplies the instrument facts.

Four points from L1 shape the payload schedule and are repeated here under the notice in the front matter. The Act has no threshold of size or resolution: any satellite that can sense the Earth's surface by means of electromagnetic waves needs the licence, a 33 m ocean-colour imager as much as a sub-metre one (L1 §7.2.1). The Minister decides within 180 days of receiving the required information, so the application leaves well before the instrument is built (L1 §7.5 and §1.6). The application is expected with copies of the ITU registration and the radio licence and with design review reports for each sensor type, which ties its date to the spectrum filings and to the payload's own reviews (L1 §7.3). And the licence turns on what the sensor can do, whatever the mission intends: a camera fitted for star sensing, deployment inspection or outreach that can also image the surface raises the same question, which only Global Affairs Canada can answer. A team puts it to GAC before the payload is chosen.

The instrument is also an export-controlled item in its own right. Canada's Export Control List has an entry for payloads specially designed for spacecraft and their components, item 5504.2.d, beside the entries for the spacecraft that carries them, and a US-origin detector, cooler or optical assembly keeps its US classification inside a Canadian instrument (L1 §8.3.3, §8.4.3 and the worked classification of §8.7.1). For the payload engineer the consequences are practical: the datasheet and interface document of a bought camera may themselves be controlled technology, a foreign student or partner may need a release before seeing them, and shipping the instrument abroad for calibration or test is an export. L1 Chapter 8 gives the method; the determination belongs to the university's compliance office.

*[Source: RSSSA (licensing of remote sensing space systems in Canada); L1 Chapters 7 and 8 for the provisions summarised]*

### 1.5.5 The camera as a purchased unit

This book designs EOSAT-1's imager from its requirements, because that is how the physics is learned. Most CubeSat teams will buy a camera, and EOSAT-1's own power, mass and envelope are taken from one (§1.4.3). A bought camera meets the spacecraft at four interfaces, and each should be settled from the vendor's interface control document before the order, since the catalogue page seldom says enough.

**Supply.** A catalogue camera expects a regulated rail. The public datasheet of a sister product of the TriScape100, in its 2020 revision, asks for 5 V within ±250 mV at 1.5 A or more [SIMERA-MS100]. EOSAT-1's bus is unregulated, 24.0 to 33.6 V over the battery's range, and neither `eps.yaml` nor `payload.yaml` says what voltage the switched payload line delivers or which converter feeds it. Whether the TriScape100 itself takes 5 V is to be confirmed against its own datasheet. The gap in the configuration stands whatever the answer, and is recorded as finding P1-DR-18.

**Control.** The same datasheet lists I²C and SPI as the standard control interfaces, with CAN, RS-422 or RS-485 and SpaceWire as options. The option is chosen at the order and built into the unit, so the on-board computer's free ports decide it. The datasheet describes the packet format in outline and publishes no command list; the commands and telemetry come in documents supplied under agreement. The identifiers this book prints (`PAYLOAD_CAPTURE`, parameter 0x0601) are the simulator's own, and a team with a bought camera maps its operations onto the vendor's set.

**Data.** The standard data output is an LVDS link with the vendor's own streaming protocol, with SpaceWire as an option (Chapter 11 §11.1.2). Across the cameras, payload computers and high-rate transmitters on sale no single high-speed link is common to all, so the camera and whatever receives its data are chosen as a pair, with the link, its protocol and its connector named in one interface document.

**Mounting.** The control electronics of this family follow the PC/104 board outline with a CubeSat Kit bus connector, and the optical head bolts to the structure. A free slot in the stack and a matching connector do not show that the pins agree: the stack header carries different signals from one vendor to the next, and each pin is checked against the rest of the stack before first mating (S6, *Onboard Computers and FPGAs*, gives the method).

Two rules apply to the documents. A datasheet copy found on a catalogue site may be out of date, and this one carries a notice limiting its use, so the design rests on the document the vendor supplies with the quotation, at its stated revision. And each interface value in the payload ICD of Chapter 12 carries its status: read from the vendor's current document, read from a public sheet and still to be confirmed, or assumed. This book prints no vendor pin table.

> **Design-review finding P1-DR-18 — the imager's supply rail is not defined.** *Finding.* The configuration gives the imager's power (5.5 W imaging, 2.4 W standby, `eps.yaml`) and switches its line, and states no voltage for that line; the bus is unregulated at 24.0 to 33.6 V. A camera of the reference family is specified for a regulated 5 V supply in the public sheet read (to be confirmed for the TriScape100). *Consequence.* The converter that makes the payload rail, its efficiency and its current limit are missing from the power budget and from the ICD, and at 5 V the imaging load is 1.1 A before the converter's loss. *Options.* (a) Name a regulated payload rail and its converter in `eps.yaml` and carry the conversion loss in S3's budget; (b) specify a camera variant that accepts the bus voltage, if the vendor offers one; (c) leave the configuration as it is and treat the rail as an open item of the payload ICD. *Recommendation.* (a), owned by S3, *Spacecraft Power Systems*, with this volume's ICD (Chapter 12) stating the rail the camera needs. The configuration is unchanged.

*[Source: SIMERA-MS100 (supply, interfaces, form; a 2020 revision of a sister product); SIMERA-TS100; `eps.yaml` (payload power, switched line); 5.5 W / 5 V = 1.1 A]*

---

## 1.6 EOSAT-1's imager: what is fixed and what this book designs

### 1.6.1 Checking the first cut

#### Worked Example 1.2 — SpaceCDF's first cut against the configured instrument

Readers of D1 have sized a camera with SpaceCDF, whose payload module provides `native_gsd_m` and `camera_geometry`. It is worth checking that the first cut agrees with the instrument as configured before designing further.

**Inputs.** `native_gsd_m(513, 5.5, 84.5)` and `camera_geometry(altitude_km=513, pixel_pitch_um=5.5, resolution_px=(8192, 1), focal_length_mm=84.5)` from `spacecdf_common.physics.payload_sizing`.

**Method.** Call the functions and compare their GSD and swath with the flat- and spherical-Earth values of NUMBERS.md H1.

**Result.** SpaceCDF returns a GSD of 33.39 m and a swath of 273.5 km. The swath is computed as $N \times$ GSD = 273.535 km, which equals the flat-Earth formula $2h\tan(\mathrm{FOV}/2)$ = 273.535 km to every digit. The spherical-Earth swath is 0.81 km (0.30 %) wider.

**Sanity check.** The equality is exact: $2h\tan(\arctan(Np/2f)) = hNp/f = N\cdot\mathrm{GSD}$. The flat-Earth swath of a pushbroom with a distortion-free lens is always $N$ times the nadir GSD, even though the pixels at the edge are larger on the ground; the larger edge pixels and the flat projection cancel. The spherical correction is small at a 15° half-angle, as expected.

SpaceCDF's whole-instrument sizing function, `size_optical_imager`, does not agree as well. Called for the EOSAT-1 GSD and pixel count at its default F/8, it returns a swath of 280.2 km and a data rate of 1920 Mbit/s. The swath formula puts the full angle $Np/f$ inside a half-angle tangent, which overstates the swath by 2.4 % at this field, and the data rate assumes a detector read at a fixed 40 MHz rather than at the line rate that the ground speed demands, giving 20 times the 95.9 Mbit/s the focal plane actually produces. This is recorded as design-review finding **P1-DR-01** for the SpaceCDF owners: use `camera_geometry` for geometry and compute the data rate from the velocity-matched line rate (Chapter 2) until the function is corrected. Chapter 3 returns to the aperture and mass parts of the same function.

### 1.6.2 What is fixed, and what is designed here

The configuration fixes the instrument's **geometry** (8192 pixels of 5.5 µm on an 84.5 mm focal length, 12 bit, four simultaneous bands), its **thermal** design point (detector cooled to −15 °C by a 15 W cooler), its **power, mass and envelope** (by analogy with the TriScape100), its **modes and calibration hardware** (shutter, lamp, filter wheel) and its **data handling** (CCSDS-123 compression by default, a 20 GB store). It does not define an aperture, an optical form, the detector's noise, the optics' transmittance or an image-quality budget. A textbook on optical payloads has to add them, and this one does so as declared extensions, each defined once in `EOSAT1_EXTENSIONS.md`, marked where first used and kept consistent with the configuration:

- the optical form, a near-telecentric refractive lens [EXTENSION X-01], argued in Chapter 3;
- the working f-number N = 2.8 and 30.2 mm aperture [EXTENSION X-02], traded in Chapter 3;
- a four-line silicon detector with strip filters [EXTENSION X-03] and its noise parameters [EXTENSION X-04], Chapter 5;
- the optics' transmittance [EXTENSION X-05], Chapter 6;
- the reconciled band widths [X-06] and the nominal 4.098 ms integration time [X-07];
- the dynamic-range policy [EXTENSION X-08] and the on-board calibration set [EXTENSION X-09];
- two analysis allocations, an aberration MTF factor [ASSUMPTION A-01] and the jitter allocation [ASSUMPTION A-02], which Chapters 4 and 7 replace with budgets.

Some configuration facts shape the rest of the book and are stated here so they are not a surprise later. The field of view was sized for a 240 km swath at 450 km; at the 513 km altitude that the orbit configuration now declares, the same optics give 273.5 km (flat) and 274.3 km (spherical). This book uses the configuration as it stands; the wider swath improves revisit (Chapter 2) at the cost of a coarser GSD than a re-derived design would have. The line rate of 244 Hz was sized at 450 km too; at 513 km it samples the ground 1.157 times more finely along track than across (Chapter 2). And the reference part that sets the imager's power, mass and envelope is a narrow-field frame camera whose optics bear no resemblance to EOSAT-1's; Chapter 3 uses only its envelope.

---

## Summary

An Earth-observation need becomes an instrument requirement through a science traceability matrix that links each objective to a measurement, an instrument performance and a mission performance. For EOSAT-1's ocean-current objective, the matrix produces requirements on GSD (≤ 35 m; 33.39 m at 513 km), swath (≥ 240 km; 273.5 km flat-Earth), four bands at 443/560/665/865 nm, SNR at the IOCCG-13 typical radiance after aggregation to 1 km, MTF at Nyquist, registration and geolocation, each with a verification method. Flown instruments bracket the design: HawkEye at 120 m and eight bands, OLI and MSI with large reflective telescopes, Planet's frame cameras at a few metres over narrow frames. EOSAT-1 sits on the 8192-pixel line with a ten-times-wider swath than the Planet cameras. Its imager drives the platform through a jitter allocation of 6.51 µrad, a knowledge requirement of 13.4 arcsec per GSD of geolocation, 20.5 W while imaging, and a raw rate of 95.9 Mbit/s that the downlink cannot return without compression and product selection. SpaceCDF's geometry functions reproduce the configured instrument exactly; its whole-instrument sizing function overstates swath and data rate (P1-DR-01). The rest of the book designs what the configuration leaves open, starting with the imaging geometry in Chapter 2.

---

## Problems

**1.1** Write five verifiable requirements for EOSAT-1's 865 nm band (centre and width, out-of-band response, SNR, saturation, registration) and give each a verification method from ECSS-E-ST-10-02.
*Answer:* one acceptable set is PLR-03, -04, -05, -06 and -09 of Table 1.2 restricted to 865 nm: centre 865 ± 2 nm and FWHM 40 ± 2 nm (T); out-of-band ≤ 0.5 % (T, A); SNR ≥ 600 at 4.5 W m⁻² µm⁻¹ sr⁻¹ at 1 km (A, T); no saturation below 9.0 W m⁻² µm⁻¹ sr⁻¹ (A, T); registration to the 443 nm band ≤ 0.2 px (A, T).

**1.2** How many pixels does a 1 km product average for HawkEye (120 m GSD) and for EOSAT-1 (33.39 m)? If both had the same single-pixel SNR, what would be the ratio of their 1 km SNRs?
*Answer:* 69.4 and 897 pixels; EOSAT-1's 1 km SNR would be √(897/69.4) = 3.6 times higher. (In practice HawkEye's larger pixels collect more light each, which closes much of the gap.)

**1.3** Using Table 1.3, how many pixels does each comparator average into one 300 m coastal product cell? Which instrument reaches the 300 m scale with the fewest pixels per cell, and what does that imply for its single-pixel SNR requirement?
*Answer:* HawkEye 6.25, OLI 100, EOSAT-1 80.7, MSI (10 m) 900, TriScape100 3989, Dove 7141, SuperDove 5768. HawkEye averages the fewest, so its single-pixel SNR must be the highest to reach a given 300 m SNR (by a factor √(80.7/6.25) = 3.6 relative to EOSAT-1).

**1.4** A user asks for 10 m GSD over EOSAT-1's 273.5 km swath from 513 km with 5.5 µm pixels. Compute the pixel count across track, the focal-plane length, the focal length, the aperture at F/2.8 and the raw data rate (four bands, 12 bit, velocity-matched line rate), and comment on feasibility in 6U.
*Answer:* 27 354 pixels; 150.4 mm focal plane; 282.2 mm focal length; 100.8 mm aperture, wider than the 98.3 mm envelope of the TriScape100 class; 925 Mbit/s raw. Not feasible in 6U at this f-number and swath.

**1.5** Identify three platform requirements that follow from a 33.39 m GSD at 513 km and a jitter allocation of 0.1 pixel, and give their values.
*Answer:* high-frequency line-of-sight jitter ≤ 6.51 µrad rms within one 4.098 ms line; body-rate error ≤ 1.59 mrad/s (0.091 °/s) for ≤ 0.1 px smear per line; attitude knowledge ≤ 13.4 arcsec per GSD of geolocation at nadir.

**1.6** Read the table of contents of the *Remote Sensing Space Systems Act* [RSSSA] and list the instrument facts a licence application would need from the payload team.
*Answer (indicative):* spatial resolution (GSD) and swath; spectral bands; pointing capability; data rates, storage and encryption of raw data; ground receiving arrangements and distribution of raw data; tasking and command protection.

**1.7** Show that the flat-Earth swath of a pushbroom with a distortion-free lens equals $N \times \mathrm{GSD}_{nadir}$ exactly, and compute the spherical-Earth correction for EOSAT-1.
*Answer:* $2h\tan(\arctan(Np/2f)) = Nhp/f$; correction +0.81 km (+0.30 %), from 273.5 to 274.3 km.

**1.8** The imager's cooler draws 15 W and the imager 5.5 W. If the cooler were removed and the instrument imaged uncooled, by what fraction would imaging power fall? Name one requirement in Table 1.2 that you would have to check again.
*Answer:* by 73 %, from 20.5 to 5.5 W. PLR-05 (SNR, through dark current and its non-uniformity) and PLR-07 (calibration stability with detector temperature); Chapter 5 computes the effect.

---

## Sources cited in this chapter

IOCCG-13, OOWB, MEISTER2011, ECSS-E-ST-10, NASA-SEH, PACE-SDT, ECSS-E-ST-10-02, S2-RAD, OCI, KNIGHT2014, GASCON2017, HAWKEYE, PLANET-SPECS, SIMERA-TS100, SIMERA-MS100, RSSSA (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: D1, *Concurrent Spacecraft Design*; O1, *Spacecraft Mission Operations*; S4, *Attitude Determination and Control*; L1, *Space Law, Licensing and Export*. EOSAT-1 configuration files and simulator models are cited where used.

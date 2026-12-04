# Chapter 10 — Calibration: Pre-Flight, On-Board and Vicarious

> **Recommended background.** Chapter 5 (detector noise model and photon transfer), Chapter 6 (radiometry and the H3 signal levels), Chapter 8 (spectral response and band-to-band registration) and Chapter 9 (why ocean colour needs 0.5 % TOA accuracy). The calibration methods follow IOCCG Report 14 [IOCCG-14] and the published calibration programmes of Landsat 8 OLI [MARKHAM2014] and Sentinel-2 MSI [GASCON2017]. The operational side, the commissioning card COM-011, is O1 *Spacecraft Mission Operations*, Chapter 15.

An imager produces numbers. Calibration turns them into radiance, and gives each radiance an uncertainty that a user can rely on. For EOSAT-1 the stakes were set in Chapter 9: a 5 % accuracy on the blue water-leaving radiance needs about 0.5 % accuracy on the top-of-atmosphere (TOA) radiance, and no 6U instrument reaches that from pre-flight calibration alone. Large missions reach it with on-board diffusers, lamps, lunar views and decades of vicarious calibration. EOSAT-1 has a shutter, a lamp, a filter wheel, the Moon and a three-year life.

This chapter writes the calibration equation, plans how each of its terms is measured before launch, on board and from the ground, and closes an uncertainty budget. Along the way it checks the simulator's calibration sequence and the COM-011 commissioning card against the instrument model, and finds three places where they disagree.

## Learning outcomes

By the end of this chapter you will be able to:

1. Write the radiometric calibration equation of a pushbroom imager and name the measurement that provides each term.
2. Plan pre-flight radiometric, spectral and geometric calibration and estimate its uncertainty.
3. Design an on-board calibration scheme (dark, lamp, diffuser, lunar) for a given envelope and justify what is left out.
4. Use vicarious calibration (instrumented sites, pseudo-invariant sites, ocean sites) and estimate the accuracy it can reach in a given mission life.
5. Plan calibration operations and the trending that runs through the mission.

---

## 10.1 The calibration equation

A pushbroom detector converts the radiance $L$ arriving at pixel $i$ of band $b$ into a digital number. For a linear detector the forward model is

$$DN(b,i,l) = K(b)\,g(b,i)\,t\,L(b,i,l) + D(b,i,T,t) + n$$

where $l$ is the line, $t$ the integration time, $K(b)$ the band's absolute responsivity (DN per unit radiance per unit time, which contains the aperture, transmittance, quantum efficiency and electronic gain of Chapter 6), $g(b,i)$ the relative response of pixel $i$ (the flat field, with mean 1 across the band), $D$ the dark signal and offset, which depends on detector temperature $T$ and integration time, and $n$ the noise. Inverting it gives the calibration equation:

$$L(b,i,l) = \frac{f^{-1}\left[DN(b,i,l) - D(b,i,T,t)\right]}{K(b)\,g(b,i)\,t}$$

with $f^{-1}$ the correction for any residual non-linearity. Each term has its own measurement, its own temperature and time dependence and its own uncertainty, and Figure 10.1 shows where each one comes from. The rest of the chapter is organised around that figure.

![Figure 10.1](figures/out/fig_P1_10_1_cal_equation.png)

**Figure 10.1** — The calibration equation as a processing flow from raw DN to TOA radiance, with the measurement that supplies each coefficient.

The same equation describes the EOSAT-1 simulator's calibration state, in simplified form. `payload_basic.py` stores a bias coefficient and a gain coefficient per band, and declares a band calibrated (bit set in `cal_valid_mask`, parameter 0x0646) only when both exist. The flight processor needs more: a dark map per pixel, a flat field per pixel and an absolute gain per band, each with a date, a temperature and an uncertainty.

### 10.1.1 The coefficients at the nominal dwell

With the instrument model of Chapters 5 and 6 (extensions X-02 to X-07) the coefficients can be sized. At the nominal 4.098 ms dwell, a 12-bit converter spanning the 40 000 e⁻ full well (9.77 e⁻ per DN), and the IOCCG typical radiance, each band produces the signals of Table 10.1. The radiance per DN is the inverse of $K\,t$; the saturation radiance is the radiance that fills the well.

**Table 10.1** — EOSAT-1 calibration coefficients at the nominal 4.098 ms dwell (radiance in W m⁻² µm⁻¹ sr⁻¹).

| Band (nm) | Signal at Ltyp (e⁻) | Signal at Ltyp (DN) | Radiance per DN | Saturation radiance | Saturation / Ltyp | IOCCG Lhigh | Saturation / Lhigh |
|---|---|---|---|---|---|---|---|
| 443 | 11 374 | 1165 | 0.0603 | 246.9 | 3.52 | 101 | 2.44 |
| 560 | 17 946 | 1838 | 0.0184 | 75.6 | 2.23 | 52 | 1.45 |
| 665 | 8 334 | 853 | 0.0187 | 76.8 | 4.80 | 38 | 2.02 |
| 865 | 2 044 | 209 | 0.0215 | 88.1 | 19.57 | 16 | 5.50 |

*[Source: analysis/ch10_calibration.py section A; Ltyp and Lhigh from IOCCG-13 Table 4.1 (560 nm uses the 555 nm entry)]*

IOCCG-13 asks that no band saturate below Lhigh, the upper end of the radiance range in which ocean retrievals are valid (§4.8.1) [IOCCG-13]. EOSAT-1 meets that in every band, with the least margin (1.45) at 560 nm. Clouds and bright land saturate, as extension X-08 accepts. Table 10.1 also shows why the 865 nm band is hard to calibrate on ocean scenes: its typical signal is 209 DN, so a 1 % calibration error is 2 DN, comparable to the 2.56 DN read noise.

---

## 10.2 Pre-flight calibration

Pre-flight calibration establishes the coefficients under controlled conditions, traceable to a national metrology institute. For a small instrument it is also the only opportunity to measure the things that cannot be measured in orbit: the spectral response, the polarisation sensitivity, the stray-light response and the geometry of the focal plane.

### 10.2.1 Radiometric calibration

The source for radiometric calibration is an integrating sphere: a hollow sphere coated inside with a diffuse, high-reflectance material and lit by lamps, whose exit port gives a radiance that is uniform over the port and over angle. Placed in front of the instrument so that it fills both the field and the entrance pupil, it illuminates every pixel through the whole aperture, as the Earth does. The sphere's radiance is measured by a transfer radiometer calibrated against a national standard, which carries the traceability (Figure 10.2).

![Figure 10.2](figures/out/fig_P1_10_2_preflight_setup.png)

**Figure 10.2** — Pre-flight radiometric and spectral calibration set-up. The integrating sphere, monitored by a traceable transfer radiometer, fills the field and the pupil of the lens; a monochromator feeding the sphere (or a separate collimator) provides the spectral scans. The instrument sits in a thermal-vacuum chamber or a purged enclosure with the focal plane at its operating temperature.

The sphere supplies the absolute gain, the flat field and the linearity. The absolute gain $K(b)$ comes from the ratio of the dark-subtracted signal to the known radiance. The flat field $g(b,i)$ comes from the pixel-to-pixel variation of the same image, after the sphere's own non-uniformity across the port has been characterised. Linearity comes from stepping the signal over the dynamic range, either by changing the sphere radiance (switching lamps or using a variable aperture) or by changing the integration time. The photon-transfer method of the EMVA 1288 standard, which Chapter 5 applied to the detector, yields the conversion gain, read noise and linearity from the same series of sphere images [EMVA1288-L]; Chapter 13 plans that test.

*[Source: EMVA1288-L (photon-transfer method and linearity); MARKHAM2014 and GASCON2017 (pre-flight sphere calibration as the start of the radiometric chain)]*

### 10.2.2 Spectral calibration

The relative spectral response of each band is measured by scanning a narrow-band source through and beyond the band: a monochromator feeding the sphere or a collimator, stepped in wavelength, with the output monitored. The result gives the band centre, the width and the out-of-band response that Chapter 8 specified. For ocean colour the spectral response matters twice. The Rayleigh correction tables of Chapter 9 are computed for the measured response, so an error in the band centre becomes a radiance error in the steepest part of the Rayleigh spectrum. And the out-of-band response must be known to the level at which Chapter 8 showed that leakage from the visible into the 865 nm band can bias the aerosol correction.

The spectral response of an interference filter shifts with angle of incidence (Chapter 8), so the scan must be made with the real lens in front of the real filters, across the field, at the operating temperature. A response measured on the filter alone at normal incidence would miss the shift across the field.

### 10.2.3 Geometric calibration

Geometric calibration measures where each pixel looks. The quantities are the effective focal length, the distortion across the field (Chapter 4), the line-of-sight of each band's line relative to an alignment reference on the instrument, and the offsets between the four band lines. For EOSAT-1, Chapter 8 placed the band lines 30 pixels (165 µm) apart on the die, which gives a delay of 34.7 line periods between adjacent bands at 244 Hz and, through Earth rotation, a cross-track offset of 1.94 pixels between adjacent bands at the equator. These offsets are deterministic. Pre-flight calibration measures the static part with a collimator and a target on a rotary stage; the dynamic part, which depends on latitude and attitude, is computed in the ground processor; and in-flight checks against ground control points close the loop (Chapter 14).

### 10.2.4 Traceability and uncertainty

The pre-flight result is only as good as the chain that connects it to a standard. Each link adds uncertainty: the national standard, the transfer radiometer, the sphere's stability during the measurement, the sphere's spatial and angular uniformity, the instrument's linearity, temperature sensitivity, stray light in the set-up and polarisation. A Level-1 radiance from an instrument calibrated before launch carries all of them, plus whatever happens during launch and the first months in orbit. Section 10.6 adds them up.

---

## 10.3 On-board calibration

On-board calibration measures in orbit the terms of the equation that change: the dark signal (with temperature and radiation damage), the relative response of each pixel (with contamination and detector ageing) and the absolute response (with degradation of the optics). The methods differ in what reference they provide and in what they cost the platform [IOCCG-14].

### 10.3.1 Dark frames and shutters

A dark frame is an acquisition with no light on the detector. On EOSAT-1 the shutter closes the optical path; the simulator enforces this physically, refusing a dark calibration unless the shutter is closed and the lamp is off, and aborting it if either changes during the run (`payload_basic.py`, `_calibration_precondition_error`). It also refuses a calibration unless the focal plane is thermally ready, with the reason that dark current changes with temperature. Chapter 5 adopted a doubling temperature of 7 K for the dark signal (an assumption consistent with the 6–8 K stated in the simulator's code comment), which gives a change of 10.4 % per kelvin.

#### Worked Example 10.1 — Dark-frame statistics and the COM-011 acceptance limits

**Inputs.** Read noise 25 e⁻ rms, dark signal 200 e⁻ s⁻¹ at −15 °C (X-04); integration time 4.098 ms (X-07); 9.77 e⁻ per DN (12-bit converter over 40 000 e⁻); simulator calibration duration 30 s, split into 15 s per phase (`payload_basic.py: calibration_duration_s`); line rate 244 Hz (`payload.yaml`); COM-011 Step 4 limits: mean dark signal below 100 DN and standard deviation below 10 DN.

**Method.** The dark signal per line is the dark rate times the integration time. The noise of one dark sample is the root-sum-square of read noise, dark shot noise and quantisation noise. The uncertainty of a pixel's mean dark level after averaging $n$ lines is that noise divided by $\sqrt{n}$, so $n$ lines give a dark-signal non-uniformity (DSNU) map known to $\sigma/\sqrt{n}$.

**Result.** The dark signal is 0.82 e⁻ per line at the setpoint and 1.34 e⁻ at the warm edge (+5 K) of the readiness band, both far below the read noise. The noise of one sample is 25.17 e⁻, or 2.58 DN. A DSNU map known to 1 e⁻ per pixel needs 634 lines; one 15 s dark phase at 244 Hz provides 3660 lines and a knowledge of 0.416 e⁻ (0.043 DN) per pixel. The COM-011 limit on the standard deviation, 10 DN, equals 97.7 e⁻, or 3.88 times the expected value.

**Sanity check.** The read noise dominates, as Chapter 5 found (the dark shot noise of 0.9 e⁻ is 3.6 % of the read noise), so the dark-sample noise of 25.17 e⁻ is close to the read noise of 25 e⁻, as it should be. Even uncooled at +11.5 °C the dark signal would be 11.3 e⁻ per line with a shot noise of 3.36 e⁻, still well below the read noise; at EOSAT-1's millisecond dwells the cooler earns its 15 W through the stability of offset and gain and through margin against radiation-induced dark-current growth (Chapter 5), more than through the dark signal itself.

*[Source: analysis/ch10_calibration.py section B; procedure COM-011 Step 4]*

> **Design-review finding P1-DR-10 — the COM-011 dark acceptance limits do not test the detector.**
> *Observation.* A detector whose read noise had grown to 97 e⁻, 3.9 times the pre-flight value, would pass COM-011's "standard deviation below 10 DN". The "mean below 100 DN" limit tests the ADC offset (pedestal), whose value the configuration does not define, more than it tests dark current, which contributes 0.08 DN.
> *Options.* (a) Replace the fixed limits with limits relative to the pre-flight values: temporal standard deviation within 20 % of the photon-transfer read noise (the sampling uncertainty of a standard deviation from 2048 lines is 1.56 %, so 20 % is a clear signal), and mean within a stated number of DN of the pre-flight offset. (b) Keep the fixed limits as a gross-failure screen and add (a) as the acceptance criterion.
> *Recommendation.* (b). The card change belongs to O1; the payload team supplies the pre-flight values.

For a pushbroom, a dark frame is a set of lines. Fixed-pattern noise along the line (pixel to pixel) is what the DSNU map corrects. Variation down the line direction in a dark acquisition shows offset drift or interference from the electronics, which is a diagnostic worth keeping: a dark acquisition that is not flat in time tells the team something about the readout chain.

### 10.3.2 Lamps

A calibration lamp lights the detector through part or all of the optical path with a source whose output is stable over short periods. Lamps are good at relative measurements: the flat field and its changes, and short-term gain stability. They are poor absolute references, because their output drifts with age and with the number of cycles, and because the light usually takes a different path from the Earth's light (often bypassing the front optics). Landsat 8 OLI uses shutter-closed dark views and on-board lamps between its solar-diffuser and lunar calibrations, and treats them as stability monitors [MARKHAM2014].

*[Source: MARKHAM2014 (OLI shutter, lamps, working and pristine diffusers, lunar views); IOCCG-14 (lamp calibration and its limits)]*

EOSAT-1's lamp (`PAYLOAD_CAL_LAMP`, func 95) is commanded on for the flat-field phase with the shutter open. The noise requirement is easily met. At a lamp level of half full well (20 000 e⁻, an assumption) one line measures each pixel's relative response with a noise of 0.718 %; 52 lines bring it to 0.1 %; one 15 s phase (3660 lines) gives 0.0119 %. The limit is set by the lamp's own uniformity across the field, which is unknown until it is measured against the sphere before launch. In flight the lamp flat field is therefore used as a ratio: each in-flight lamp image is divided by the pre-flight lamp image, and the change is applied to the pre-flight sphere flat field. That keeps the sphere as the reference for the pattern and uses the lamp only to track changes.

*[Source: analysis/ch10_calibration.py section C]*

### 10.3.3 Solar diffusers

A solar diffuser is a plate of diffusing material that, when deployed or illuminated, reflects sunlight of known radiance into the full aperture. Because the solar irradiance is known and the diffuser's reflectance can be characterised before launch, it provides an absolute reference in orbit. Sentinel-2 MSI uses a full-field diffuser on the inside of its calibration and shutter mechanism and calibrates monthly [GASCON2017]. OLI carries two diffusers, a working one used often and a pristine one used rarely, so that the degradation of the working diffuser can itself be measured [MARKHAM2014].

*[Source: GASCON2017 (full-field diffuser, monthly calibration); MARKHAM2014 (working and pristine diffusers)]*

EOSAT-1 has no diffuser (X-09). A full-aperture diffuser for a 29.856° field must cover the 30.2 mm entrance pupil at every field angle; at the front of the lens that means a plate several times the aperture, a mechanism to place it and stow it, and a Sun-viewing geometry that the spacecraft must reach without looking at the Earth. In the 1.5U envelope of the TriScape100 analogue [SIMERA-TS100] there is no room for it. Diffusers also degrade under solar ultraviolet, which is why OLI carries two. The omission is a design decision with a cost: EOSAT-1's absolute calibration in orbit must come from the Moon and from vicarious sites.

### 10.3.4 The Moon

The Moon is the only extraterrestrial calibration target that is both stable and of Earth-like brightness. Its surface reflectance does not change on human time scales, so a model of lunar irradiance as a function of phase angle and libration provides a reference that is the same for every instrument that looks at it [IOCCG-14]. Lunar views serve mainly for trending (the change of an instrument's response over time), because the absolute accuracy of the lunar models is lower than their precision.

*[Source: IOCCG-14 (lunar calibration)]*

#### Worked Example 10.2 — Lunar calibration geometry

**Inputs.** Lunar mean radius 1737.4 km and mean Earth–Moon distance 384 400 km; IFOV 65.09 µrad (`payload.yaml`, H1); line rate 244 Hz; band-line spacing 30 pixels (Chapter 8).

**Method.** Compute the Moon's angular diameter and divide by the IFOV for its size in pixels. A pushbroom images the Moon by sweeping its band lines across it, which needs a constant-rate rotation of the spacecraft about the cross-track axis. For square sampling, the rotation rate equals the IFOV times the line rate.

**Result.** The Moon subtends 0.518° (9.04 mrad), 139 pixels across, and covers 15 149 pixels when full. The scan rate for square sampling is 0.910° s⁻¹ and the Moon is crossed in 0.57 s by each band line; adjacent band lines cross it 0.123 s apart. From EOSAT-1's orbit the angular diameter varies between 0.509° and 0.527° with the Moon's position relative to the spacecraft.

**Sanity check.** 139 pixels × 65.09 µrad = 9.05 mrad. The scan rate can be lower than 0.910° s⁻¹: a slower scan oversamples along the scan and lengthens the crossing in proportion, which is acceptable for a calibration target that is integrated over its whole disc.

*[Source: analysis/ch10_calibration.py section E]*

The Moon fills 139 pixels of an 8192-pixel line, 1.7 % of the detector, so lunar views trend the response of a small part of the array; the flat field from the lamp carries the trend to the rest. Different pixels can be used on different months by placing the Moon at different points along the line, which over a year samples the field.

> **Design-review finding P1-DR-11 — lunar scan needs a constant-rate manoeuvre the AOCS configuration does not list.**
> *Observation.* X-09 relies on lunar views by spacecraft manoeuvre. The AOCS modes in `aocs.yaml` include INERTIAL (attitude hold) and SLEW, but none that holds a commanded constant body rate of about 0.1–0.9° s⁻¹ across a target. INERTIAL can acquire the Moon but leaves it stationary in the field.
> *Options.* (a) Request from S4 a scan profile (a slew at a commanded rate with a pointing-rate stability requirement during the 1–6 s crossing). (b) Use a sequence of INERTIAL holds stepped across the Moon and reconstruct the disc from partial lines, at the cost of a longer manoeuvre and a reconstruction step.
> *Recommendation.* (a), as an interface requirement from P1 to S4.

### 10.3.5 EOSAT-1's on-board calibration set

Extension X-09 defines the set: dark frames with the shutter, relative flat fields with the lamp, the filter wheel as a neutral-density or closed position, no diffuser, and monthly lunar views as the long-term stability reference. The simulator implements the first two as a state machine (Figure 10.3), which the commissioning card COM-011 uses.

![Figure 10.3](figures/out/fig_P1_10_3_cal_state_machine.png)

**Figure 10.3** — EOSAT-1 calibration state machine as implemented in `payload_basic.py`: `PAYLOAD_START_CALIBRATION` with mode 0 (dark only), 1 (flat only) or 2 (both), 15 s per phase, preconditions checked at start and held throughout, and abort reasons reported in `cal_abort_reason` (0x0645).

*[Source: sim/packages/smo-simulator/.../payload_basic.py; procedure COM-011]*

#### Worked Example 10.3 — Walking through the simulator's calibration sequence

**Inputs.** `PAYLOAD_START_CALIBRATION(mode)` with mode 0, 1 or 2; the preconditions in `_calibration_precondition_error`; the 30 s duration; COM-011 Steps 1 to 5 (O1 Chapter 15).

**Method.** Trace the states and the conditions for each transition, and compare with what the calibration needs physically.

**Result.** The payload must be powered and out of IMAGING (a calibration frame must not see the scene), and `fpa_ready` must be 1. For a dark phase the shutter must be closed and the lamp off; for a flat-only run the shutter must be open and the lamp on. On acceptance the payload promotes itself from STANDBY to mode 3, CALIBRATION, so that mode 2 keeps meaning IMAGING for the attitude control's desaturation inhibit. A mode-2 run takes about 10 dark frames in 15 s, then the on-board sequencer opens the shutter and lights the lamp itself (no ground command could land in time), takes about 10 flat frames and switches the lamp off. Any change of shutter, lamp or thermal readiness during a phase aborts the run, discards its products and reports why (1 detector unpowered, 2 shutter moved, 3 lamp changed, 4 focal plane left its band, 5 operator). COM-011 runs dark (mode 0) and flat (mode 1) as separate commands and checks that `cal_valid_mask` reaches 0x0F.

**Sanity check.** The physics of Worked Example 10.1 agrees with the sequence: 15 s of dark at 244 Hz gives a DSNU knowledge of 0.4 e⁻, so the phase length is ample. The simulator counts about ten frames per phase as a bookkeeping abstraction; the physical instrument reads lines continuously at the line rate, and the statistics of Worked Example 10.1 assume that it does. The design choice to gate on thermal readiness is conservative for dark current (1.34 e⁻ at the warm edge of the band) and appropriate for offset and gain stability, which the simplified model does not represent.

The sequence is a good example of an operations constraint that comes from the payload's physics, and of a constraint that the flight software enforces so that no procedure has to remember it. COM-011 records that an earlier version of the card commanded IMAGING before a dark calibration, which opened the shutter onto the scene; the precondition now makes that impossible.

---

## 10.4 Vicarious calibration

Vicarious calibration compares the instrument's measurement of a natural target with an independent prediction of the TOA radiance from that target. It needs no on-board hardware and it calibrates the whole instrument through its real optical path, including whatever changed during launch.

### 10.4.1 Instrumented land sites (RadCalNet)

The Radiometric Calibration Network, RadCalNet, provides TOA reflectance over a set of instrumented land sites, computed from automated surface and atmospheric measurements made through the day, in a common format, for any sensor that overpasses [BOUVET2019]. A user matches an overpass to the site's data, applies the sensor's spectral response, and compares. The network's value for a small mission is that the instrumentation and the traceability are maintained by others.

*[Source: BOUVET2019 (RadCalNet: automated, traceable TOA reflectance at instrumented sites)]*

The sites are bright land, chosen for uniformity and dry climate. That is a mismatch for an ocean imager: the radiances are many times the ocean Ltyp, so the instrument is calibrated at the top of its range, and the transfer to ocean radiances relies on the linearity characterisation of §10.2.1. It is also where the next problem appears.

### 10.4.2 Pseudo-invariant sites and the COM-011 linearity set

Pseudo-invariant calibration sites (PICS) are desert sites whose reflectance is stable enough to be used without instrumentation, by comparing a sensor's measurements over time or against another sensor. O1 Chapter 15 cites the desert and dry-lake sites used internationally for calibration, such as Libya-4 and Railroad Valley Playa, as first-light and calibration targets for EOSAT-1. COM-011 Step 8 captures a calibration site at three integration times, 1.0, 2.0 and 4.0 ms (half, nominal and double the simulator's 2.0 ms default), and expects the signal to scale with integration time without clipping at 4095 DN.

#### Worked Example 10.4 — Well fill over a bright desert site

**Inputs.** TOA reflectance of the site 0.40 in all four bands (assumption for a bright desert; RadCalNet and PICS data would replace it); solar zenith angle 30° and 45° (assumption for a late-morning overpass at subtropical latitude); solar irradiance from a 5772 K blackbody (Chapter 9); the instrument model of Chapter 6 (X-02, X-04, X-05, X-06); full well 40 000 e⁻.

**Method.** TOA radiance $L = \rho\,F_0\,\cos\theta_s/\pi$; signal electrons from the etendue route of Chapter 6 at each integration time; well fill = signal / full well; longest integration time for 90 % fill.

**Result.** At 30° solar zenith the site radiance is 2.7 to 24 times Ltyp depending on band (189, 191, 166 and 109 W m⁻² µm⁻¹ sr⁻¹ at 443, 560, 665 and 865 nm). Figure 10.4 gives the well fill. At 1.0 ms all bands are unsaturated (largest fill 0.62 at 560 nm). At the 2.0 ms "nominal" the 560 and 665 nm bands saturate (1.23 and 1.05 of full well). At 4.0 ms three bands saturate (2.47, 2.10 and 1.21 at 560, 665 and 865 nm). The longest integration time for 90 % fill is 1.46 ms at 560 nm, 1.71 ms at 665 nm, 2.97 ms at 865 nm and 4.82 ms at 443 nm. At 45° solar zenith the 4.0 ms image still saturates at 560 and 665 nm.

**Sanity check.** The ratio of desert to ocean radiance at 443 nm, 2.7, is consistent with a desert reflectance of 0.4 against an ocean TOA reflectance near 0.15; at 865 nm, where the ocean is dark, the ratio rises to 24. The 443 nm saturation radiance from Table 10.1 (246.9) is above the desert's 189, so 443 nm does not saturate at the nominal dwell, as found.

![Figure 10.4](figures/out/fig_P1_10_4_desert_fill.png)

**Figure 10.4** — Signal as a fraction of full well over a bright desert site (reflectance 0.40, solar zenith 30°) at the three COM-011 integration times. Bars above 1.0 are saturated.

*[Source: analysis/ch10_calibration.py section D; procedure COM-011 Step 8]*

> **Design-review finding P1-DR-12 — the COM-011 linearity set saturates over a desert calibration site.**
> *Observation.* At 2.0 ms the 560 and 665 nm bands saturate over a 0.40-reflectance desert at 30° solar zenith, and at 4.0 ms three bands saturate. Step 8's check that the double-dwell image is "not clipped at 4095 DN" fails, and the linearity assessment it supports is lost for those bands.
> *Options.* (a) Shorten the set to 0.35, 0.7 and 1.4 ms, which keeps every band between 6.5 % and 86.4 % of full well at 30° solar zenith and spans the range that ocean radiances occupy at the nominal dwell. (b) Use the filter wheel's neutral-density position (X-09) with a transmittance of about 0.36 for the 4.0 ms image. (c) Measure linearity on board with lamp steps and keep the site images at one short dwell for absolute comparison. (d) Use a darker site for the linearity set and a bright site only at short dwell.
> *Recommendation.* (a) for COM-011, with (c) as the routine in-flight linearity check. The finding also strengthens the case for a commandable short-dwell mode (open question Q3, and P1-DR-09 in Chapter 9).

### 10.4.3 Ocean vicarious calibration

Ocean-colour missions reach their 0.5 % goal through ocean vicarious calibration [IOCCG-13], [IOCCG-14]. An in-water radiometer at a clear-water site measures the water-leaving radiance; the atmospheric correction is run in reverse with the mission's own aerosol model to predict the TOA radiance; and the ratio of predicted to measured TOA radiance gives a gain correction for each band. Because the correction is derived with the processing chain's own atmospheric model, it absorbs that model's biases as well as the instrument's: the result is a calibration of the instrument-plus-algorithm system, which is what the product needs. The 865 nm band is usually taken as the reference and calibrated by other means, because the method assumes the NIR is right.

*[Source: IOCCG-14 Ch. 4 (natural-target and ocean vicarious calibration); IOCCG-13 §4.8.4 (0.5 % after vicarious calibration)]*

The statistics decide how quickly a mission reaches its goal. Each match-up gives a gain estimate with an uncertainty that combines the in-water measurement, the atmospheric correction for that scene and the instrument noise. The mean of $N$ independent match-ups has uncertainty $\sigma_1/\sqrt{N}$.

#### Worked Example 10.5 — Match-ups needed to reach 0.5 %

**Inputs.** Per-match-up gain uncertainty 3 % or 5 % (assumptions spanning a good and a typical match-up); target 0.5 % [IOCCG-13]; mean revisit of a single site 9.39 days (H5, equator, the worst case); probability that a visit gives a valid match-up (clear sky, outside glint, within the processing masks) 0.30 (assumption, informed by Chapter 9's glint and adjacency results).

**Method.** $N = (\sigma_1/0.5\%)^2$; valid match-ups per year from one site = 365.25/9.39 × 0.30; years to reach $N$.

**Result.** At 3 % per match-up, 36 match-ups are needed; one site yields 11.7 per year, so 3.1 years, slightly more than the 3-year design life. At 5 % per match-up, 100 are needed: 8.6 years from one site, 2.1 years from four. After three years one site gives 0.51 % at 3 % per match-up and 0.85 % at 5 %.

**Sanity check.** The number of match-ups scales with the square of the per-match-up uncertainty, so going from 3 to 5 % multiplies it by 2.8; the script's 36 and 100 agree.

*[Source: analysis/ch10_calibration.py section G]*

> **Design-review finding P1-DR-13 — one ocean site cannot deliver 0.5 % within EOSAT-1's life.**
> *Observation.* With one ocean vicarious site and a typical 5 % per match-up, EOSAT-1 reaches 0.85 % after its 3-year life; 0.5 % needs 8.6 years.
> *Options.* (a) Use several sites, ocean and RadCalNet land sites, and accept the transfer error between them (four sites reach 0.5 % in 2.1 years at 5 %). (b) Cross-calibrate against a large ocean-colour mission over the same scenes on the same day, which multiplies the match-up count at the cost of the reference mission's uncertainty and of spectral-band adjustment. (c) Specify the absolute products at about 1 % and state that figure (Chapter 9, Table 9.3).
> *Recommendation.* (b) and (c) together, with (a) where sites can be reached.

---

## 10.5 Calibration in operations and trending

Calibration in orbit is a schedule of activities and a set of trends. IOCCG-13 calls gain trending mandatory and a high priority (§4.10.2) [IOCCG-13]. For EOSAT-1 the calibration calendar follows from the methods above:

- **Dark acquisitions**: at the start of every imaging session, or at least daily, using the 15 s dark phase. They are cheap (a few seconds of cooler time inside an existing imaging window) and they catch offset drift and growing hot pixels.
- **Lamp flat fields**: weekly, and after any thermal or power event that affected the payload.
- **Lunar scans**: monthly, at a fixed phase angle to reduce the dependence on the lunar model, in a planning slot that the manoeuvre and its power and momentum cost fit (P1-DR-11).
- **Vicarious match-ups**: every opportunity over the chosen sites, planned in the medium-term plan (O1 Chapter 8) and screened for clouds and glint after the fact.
- **Linearity checks**: lamp steps quarterly; the COM-011 site set once in commissioning.

### 10.5.1 How fast can a trend be seen?

A degradation that the instrument team must detect is a slope in a time series. If each lunar view gives the response with a repeatability $\sigma_1$ and views are taken monthly, the uncertainty of the fitted slope after $N$ views at times $t_i$ is

$$\sigma_b = \frac{\sigma_1}{\sqrt{\sum_i (t_i - \bar t)^2}}$$

For a degradation of 0.5 % per year, detected at twice $\sigma_b$, the script finds the months needed: 20 months for a per-view repeatability of 0.5 %, 31 months for 1 %, and 49 months for 2 %. After three years of monthly views the slope uncertainty is 0.096, 0.193 and 0.385 % per year for the three cases.

*[Source: analysis/ch10_calibration.py section F]*

The result sets a requirement on the lunar view itself. A 2 % repeatability does not detect a 0.5 % per year degradation within EOSAT-1's life; 1 % does so in the last third of it; 0.5 % gives a usable trend in the second year. The repeatability depends on the lunar model's handling of phase and libration and on the scan's rate stability (which spreads the disc unevenly if the rate varies), so the S4 interface requirement of P1-DR-11 should include a rate-stability figure derived from the 1 % repeatability goal.

### 10.5.2 Acting on a trend

A trend becomes a calibration update when it is significant and understood. The payload team updates the gain table of the ground processor with an effective date, reprocesses affected data if the change is large, and records the update in the calibration log that goes with every product. On board nothing changes: EOSAT-1 does not apply calibration on board, which keeps the raw data recoverable and the calibration reversible. The `cal_valid_mask` in telemetry says only that coefficients exist on board; whether they are current is recorded in the ground calibration log, which is the authority.

---

## 10.6 The calibration uncertainty budget

The pre-flight budget adds the contributions of §10.2.4. Meister's summary of the IOCCG requirements for future ocean-colour sensors set a pre-launch absolute calibration of 2 % before vicarious correction, and showed that a 0.5 % total requires individual components of about 0.2 % or better [MEISTER2011]. IOCCG-13 calls 2 % or better a realistic though challenging target (§4.10.1) and asks for relative gains between bands calibrated to about 0.2 % (§4.9.3) [IOCCG-13].

*[Source: MEISTER2011 (2 % pre-launch absolute; components ≤ 0.2 % for 0.5 % total); IOCCG-13 §4.9.3, §4.10.1]*

#### Worked Example 10.6 — Pre-flight absolute uncertainty budget

**Inputs.** Component uncertainties (1σ) assumed for a university-class calibration facility with a traceable transfer radiometer: sphere radiance 1.5 %, sphere non-uniformity 0.5 %, non-linearity residual 0.3 %, spectral response knowledge 0.5 %, temperature residual 0.3 %, set-up stray light 0.4 %, polarisation 0.3 %, repeatability 0.1 %. These are assumptions to be replaced by the facility's own figures.

**Method.** Root-sum-square, on the basis that the components are independent.

**Result.** The total is 1.79 %, inside the 2 % target. The sphere radiance dominates; without it the rest add to 0.97 %. Figure 10.5 shows the budget and the vicarious statistics of §10.4.3.

**Sanity check.** The total cannot be smaller than its largest component (1.5 %) or larger than the arithmetic sum (3.9 %); 1.79 % lies between, close to the largest, as expected when one term dominates.

![Figure 10.5](figures/out/fig_P1_10_5_uncertainty.png)

**Figure 10.5** — Left: pre-flight absolute calibration uncertainty budget for EOSAT-1 (assumed components, 1σ) and its root-sum-square against the 2 % target. Right: gain uncertainty from vicarious match-ups against the number of match-ups, for 3 % and 5 % per match-up, with the 0.5 % goal.

*[Source: analysis/ch10_calibration.py section G]*

**Table 10.2** — EOSAT-1 calibration uncertainty at each stage of the mission (1σ).

| Stage | Absolute uncertainty | Basis |
|---|---|---|
| After pre-flight calibration | 1.79 % | Worked Example 10.6 (assumed components) |
| After launch, before any in-flight check | unknown; pre-flight value plus launch shift | Launch and outgassing shifts can only be measured after the event |
| After commissioning (site images, first lunar views) | about the pre-flight value, now verified | COM-011, RadCalNet comparison |
| After 3 years, one ocean site, 5 % per match-up | 0.85 % | Worked Example 10.5 |
| After 3 years, one ocean site, 3 % per match-up | 0.51 % | Worked Example 10.5 |
| Relative stability (trend), monthly lunar, 1 % per view | 0.193 % per year slope uncertainty after 3 years | §10.5.1 |

Table 10.2 follows the absolute uncertainty through the stages of the mission, and shows the structure of a small mission's calibration. Pre-flight work sets the starting point at about 2 %. The Moon and the lamp keep track of change. Absolute accuracy at the ocean-colour level comes, if at all, from vicarious calibration, and its rate is set by match-up statistics and therefore by revisit, cloud, glint and the number of sites. For EOSAT-1 these lead back to Chapter 9's product table: absolute products at about 1 % unless several sites or a cross-calibration partner are used.

---

## Summary

- The calibration equation inverts DN = $K\,g\,t\,L + D$; each term has its own measurement. At the nominal dwell EOSAT-1 saturates above Lhigh in every band (least margin 1.45 at 560 nm), and its 865 nm signal at Ltyp is only 209 DN.
- Pre-flight calibration with a traceable sphere, a monochromator and a collimator sets the absolute gain, flat field, linearity, spectral response and geometry. An assumed university-class budget totals 1.79 %, dominated by the sphere radiance.
- On board, 15 s of dark lines (3660 lines) map the DSNU to 0.4 e⁻; the lamp tracks flat-field changes; the Moon (139 pixels across, a 0.910° s⁻¹ scan for square sampling) trends the response. EOSAT-1 has no diffuser.
- The simulator's state machine enforces the physical preconditions of each calibration phase.
- COM-011 needs three corrections: dark acceptance limits that test the detector (P1-DR-10), a linearity set that does not saturate over a desert (P1-DR-12), and a lunar scan that the AOCS can fly (P1-DR-11).
- One ocean vicarious site reaches 0.85 % in three years at 5 % per match-up; 0.5 % needs more sites or a cross-calibration partner (P1-DR-13).
- A monthly lunar trend with 1 % repeatability detects 0.5 % per year in 31 months.

---

## Problems

**10.1** **Lamp gain knowledge.** A lamp gives 20 000 e⁻ per pixel per line. Derive the relative uncertainty of a pixel's gain after averaging $n$ lines, including read and quantisation noise, and evaluate it for one 15 s phase at 244 Hz.

**10.2** **Lunar trend.** How many months of monthly lunar views are needed to detect a 0.5 % per year degradation at 2σ when each view repeats to 1 %? To 2 %? Is the second case useful for EOSAT-1?

**10.3** **Flat-field procedure.** Design a flat-field procedure using the lamp, giving the number of lines needed for 0.1 % per-pixel noise and explaining how the lamp's own non-uniformity is removed.

**10.4** **The missing diffuser.** Explain why a full-field diffuser is hard to fit to EOSAT-1, and list two things the lunar method cannot provide that a diffuser would.

**10.5** **Match-up planning.** With a 9.39-day revisit and a 0.30 probability of a valid match-up, how many match-ups per year does one site give? How long do four sites take to reach 0.5 % at 5 % per match-up?

**10.6** **End state.** Write the end-state list for a calibration card that uses the shutter, the lamp, a changed integration time and IMAGING mode (compare COM-011 Step 9).

**10.7** **Dark lines.** How many dark lines are needed to know each pixel's dark level to 1 e⁻? How many to 0.5 e⁻?

**10.8** **The Moon in pixels.** How many pixels across is the Moon for EOSAT-1, and how long does each band line take to cross it at the square-sampling scan rate?

**10.9** **Desert dwell.** Over a 0.40-reflectance desert at 30° solar zenith, what is the longest integration time that keeps the 560 nm band below 90 % of full well? Propose a three-point linearity set.

### Answers

**10.1** $\sigma_g/g = \sqrt{S + \sigma_r^2 + \sigma_q^2}\,/\,(S\sqrt{n})$; 0.718 % per line; 0.0119 % for 3660 lines.

**10.2** 31 months; 49 months, longer than the 3-year life, so no.

**10.3** 52 lines (51.6); divide each in-flight lamp image by the pre-flight lamp image and apply the ratio to the pre-flight sphere flat field.

**10.4** Size of a plate covering the pupil over the 29.856° field, a mechanism, and Sun-viewing geometry in a 1.5U envelope; the Moon gives no absolute reference to diffuser accuracy and illuminates 1.7 % of the line at a time (no full-field flat field).

**10.5** 11.7 per year; 2.1 years.

**10.6** Shutter OPEN, lamp OFF, integration time restored, payload STANDBY with the cooler off, AOCS NOMINAL, products stored and dump scheduled, `cal_abort_reason` = 0 recorded.

**10.7** 634 lines; four times as many, about 2540.

**10.8** 139 pixels; 0.57 s.

**10.9** 1.46 ms; 0.35, 0.7 and 1.4 ms (6.5 % to 86.4 % of full well across the bands).

*[Source: analysis/ch10_calibration.py sections A–G]*

---

## Sources cited in this chapter

IOCCG-14, MARKHAM2014, GASCON2017, IOCCG-13, EMVA1288-L, SIMERA-TS100, BOUVET2019, MEISTER2011 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S4, *Attitude Determination and Control*. EOSAT-1 configuration and simulator: `payload.yaml`, `aocs.yaml`, `payload_basic.py`, procedure COM-011; extensions X-02 to X-09 (`EOSAT1_EXTENSIONS.md`).

# Chapter 13 — Optical Assembly, Integration and Test

> **Recommended background.** Chapters 4, 7 and 12 (focus, MTF budget, interfaces), Chapter 5 (photon transfer) and Chapter 10 (calibration); ECSS-E-ST-10-02 and ECSS-E-ST-10-03 on verification and testing [ECSS-E-ST-10-02], [ECSS-E-ST-10-03], GEVS [GEVS] and EMVA 1288 [EMVA1288-L]. Spacecraft-level AIT is V1, *Assembly, Integration and Test*. Numbers in this chapter come from `analysis/ch13_*.py` and are listed in `analysis/NUMBERS_ch13.md`.

Every number in the preceding chapters is a prediction. The aperture, the transmittance, the quantum efficiency, the MTF budget and the focus allowance were computed from extensions and assumptions, and an instrument built to them will differ from them in ways that no analysis can foresee: a lens element decentred by 20 µm, a filter whose passband sits 2 nm red of its specification, a detector whose read noise is 30 e⁻ instead of 25 e⁻, a focus that moves after vibration. Assembly, integration and test (AIT) is where the predictions become measurements. For an optical instrument it also produces something the rest of the mission depends on: the calibration and characterisation data that turn its digital numbers into radiances and its pixel indices into ground positions.

This chapter plans the AIT of EOSAT-1's imager as a university or small-company team would carry it out. It covers assembly and focusing, the four families of optical performance test (MTF, radiometric, spectral, geometric), the environmental tests and the optical checks that bracket them, the verification matrix that ties every requirement to its evidence, and the facilities a small team can reach. Spacecraft-level AIT, the test flow around the instrument and the facilities for it are the subject of V1, *Assembly, Integration and Test*; this chapter supplies the instrument-level tests and the optical checks that V1's spacecraft campaign must include.

## Learning outcomes

By the end of this chapter you will be able to:

1. Plan the assembly, alignment and focus of a small refractive imager and set the accuracy each step needs.
2. Specify and run MTF, radiometric, spectral and geometric tests, compute their measurement uncertainty, and write pass/fail criteria that account for it.
3. Plan vibration and thermal-vacuum tests with optical performance checks before, during and after, using test levels derived from the launch environment and the thermal predictions.
4. Build a verification matrix that links each instrument requirement to a method, a level and an item of evidence.
5. Judge which tests a university team can perform in-house and which need an external facility.

---

## 13.1 Assembly and alignment

### 13.1.1 Lens assembly and centring

A refractive lens of about ten elements (extension X-01) is assembled into its barrel element by element. Each element is seated against a machined shoulder or a spacer and held by a retaining ring or an adhesive bond. The errors that matter are the element's decentre (lateral offset of its optical axis from the barrel axis), its tilt, and the axial spacing between elements. Their tolerances come from the optical designer's sensitivity analysis, the same analysis that produced the wavefront-error budget of Chapter 4 (§4.3.2), where the fabrication and alignment allocations were set so that the residual aberration MTF factor at Nyquist would meet 0.75 [ASSUMPTION A-01].

Two assembly methods are common. In drop-in assembly the barrel is machined to tight tolerances and the elements are placed without adjustment; centring then depends on the machining and on the edge-grinding of each lens. In active centring each element is rotated on an air-bearing spindle while its optical axis is observed with an autocollimator or a centring microscope, and it is pushed into alignment before the adhesive cures. Active centring reaches a few micrometres and is the usual method for wide-field lenses whose off-axis image quality is sensitive to decentre. A university team building its own lens rarely has a centring station; the practical route is to buy a lens from a supplier who centres it, and to verify it on receipt with the wavefront and MTF tests of §13.2.

Adhesives and retaining materials inside the lens are chosen for low outgassing, as Chapter 12 §12.3.2 requires: screened by the thermal-vacuum outgassing test of ECSS-Q-ST-70-02 [ECSS-Q-ST-70-02] and selected under ECSS-Q-ST-70-71 [ECSS-Q-ST-70-71]. Assembly takes place under the cleanliness controls of the instrument's contamination control plan [ECSS-Q-ST-70-01], with witness plates beside the optics so that the molecular and particulate deposit accumulated during AIT can be measured and charged against the end-of-life allocation of Chapter 12 (2 % at 443 nm over two sensitive surfaces).

### 13.1.2 Focusing the focal plane

The focal plane is positioned along the optical axis by shims between the detector mount and the barrel. Focusing is a measurement followed by a mechanical adjustment: measure where best focus lies relative to the detector, grind or select shims to move the detector there, re-measure. The quantity that sets the accuracy needed is the depth of focus.

At N = 2.8 [X-02] the quarter-wave depth of focus $\pm 2\lambda N^2$ is ±6.95 µm at 443 nm and ±13.56 µm at 865 nm (Chapter 4; NUMBERS.md H4). Chapter 12's focus budget allocated the focus-setting uncertainty as the depth of focus divided by a test-uncertainty ratio (TUR) of 4, that is 1.74 µm at 443 nm. A TUR of 4, meaning that the measurement uncertainty is a quarter of the tolerance it verifies, is a common choice in calibration practice; it keeps the probability of accepting an out-of-tolerance item low without demanding exotic equipment.

The measurement method is a through-focus scan: record the MTF at the detector's Nyquist frequency (or a related sharpness metric) at a series of detector positions, fit a curve, and take its peak. To know how well this works, the MTF's behaviour near focus must be known. The diffraction MTF of a circular pupil with a defocus aberration is computed from the overlap integral of two displaced pupils carrying a quadratic phase. A defocus $\Delta z$ at the image produces a peak wavefront error

$$W_{020} = \frac{\Delta z}{8 N^2}$$

which at the quarter-wave depth of focus equals λ/4 by construction; the script checks this (0.250 waves in both bands) and checks that the zero-defocus result reproduces the closed-form MTF of Chapter 4 to 10⁻⁴ (0.8568 against 0.8567 at 443 nm, 0.7220 against 0.7219 at 865 nm).

![Figure 13.1](figures/out/fig_P1_13_1_through_focus.png)

**Figure 13.1** — Diffraction MTF at the detector Nyquist frequency (90.91 cycles/mm) against defocus for EOSAT-1's lens at N = 2.8, at 443 and 865 nm, with the quarter-wave depths of focus marked.

*[Source: `ch13_test_uncertainty.py` U1; `fig_P1_13_1_through_focus.py`]*

Figure 13.1 shows why focus is hard to measure at Nyquist on a fast, detector-limited lens. At the edge of the depth of focus the diffraction MTF at Nyquist has fallen only to 0.952 of its in-focus value at 443 nm (0.8157 against 0.8567) and to 0.865 at 865 nm. The curve is flat near its peak, so the peak location must be found from small changes in a measured quantity. Worked Example 13.3 addresses that problem in the setting where it matters most: the thermal-vacuum chamber.

## 13.2 Optical performance tests

### 13.2.1 MTF: knife-edge, slanted-edge and bar targets

Three target types measure the MTF of an imaging instrument. A bar target (square-wave pattern) gives the contrast transfer function at discrete frequencies, from which the MTF follows by a series correction; it is intuitive but samples few frequencies. A knife edge or slit scanned in sub-pixel steps across a pixel gives the edge-spread or line-spread function directly at high resolution. A slanted edge, a straight edge tilted a few degrees to the pixel columns, exploits the tilt so that successive rows sample the edge at different sub-pixel phases; projecting all rows onto the edge normal builds a super-sampled edge-spread function (ESF) from a single image. Differentiating gives the line-spread function (LSF) and its Fourier transform the MTF. Kohm describes the method as used for OrbView-3's on-orbit MTF, including a synthetic-edge procedure to calibrate the method's own bias [KOHM2004]; Chapter 7 §7.6 derives it and applies it to a synthetic EOSAT-1 edge.

On the bench the target sits at the focus of a collimator, so that the instrument sees it at infinity, and the instrument is mounted on a rotation stage so that the target can be placed at field angles from the centre to the edge of the 29.856° field (Figure 13.2). The measured MTF is the product of the collimator's MTF, the instrument's MTF and any target or source effects; the instrument's MTF is recovered by division. A pushbroom has a second subtlety: the along-track MTF in flight includes smear from the motion during integration (Chapter 7 §7.2.3), which a static bench does not reproduce. The bench measures the static across- and along-track MTF; smear is added by analysis, or measured on a bench that moves the target or scans the instrument at the flight rate.

![Figure 13.2](figures/out/fig_P1_13_2_mtf_bench.png)

**Figure 13.2** — A collimator MTF and focus bench for the EOSAT-1 imager: a back-lit slanted-edge target at the focus of an off-axis parabolic collimator, the lens on a rotation stage, the focal plane on a focus stage.

*[Source: `fig_P1_13_2_mtf_bench.py`; values from `ch13_test_uncertainty.json` U3]*

#### Worked Example 13.1 — Bench MTF with a collimator, and removing the collimator

**Inputs.** Instrument focal length 84.5 mm and pixel pitch 5.5 µm [`payload.yaml`]; detector Nyquist 90.91 cycles/mm; target slit or edge feature 50 µm; collimator aperture 100 mm (assumed) with a residual wavefront error of λ/20 rms (assumed, modelled as defocus); a measured system MTF at 443 nm across track of 0.373 with a relative standard uncertainty of 2 % (an example), and a 1 % relative uncertainty on the collimator MTF (assumed).

**Method.** (1) The collimator focal length that images a target feature $w$ onto one pixel is $f_c = f\,w/p$. (2) The instrument's Nyquist frequency at its focal plane corresponds to an angular frequency $\nu_{ang} = \nu_{Nyq} f$ in cycles per radian; the collimator, viewed as an optic of aperture $D_c$, passes that angular frequency with the MTF of a circular pupil at normalised frequency $\nu_{ang}\lambda/D_c$, reduced by its wavefront error. (3) Divide the measured MTF by the collimator MTF and combine the relative uncertainties in quadrature.

**Result.** $f_c$ = 84.5 × 50/5.5 = 768.2 mm. The angular Nyquist frequency is 7681.8 cycles/rad. At 443 nm the collimator's normalised frequency is 0.0340 and its MTF 0.9567 from diffraction alone, 0.9543 with the λ/20 residual; at 865 nm the values are 0.0664, 0.9155 and 0.9073. The instrument MTF is 0.373/0.9543 = 0.3909 with a relative standard uncertainty of 2.24 %, an absolute 0.0087.

**Checks.** (1) The recovered 0.3909 lies within one standard uncertainty of the across-track prediction at 443 nm in Chapter 7, 0.389 (NUMBERS.md H4), as a well-built instrument's should. (2) Limiting case: an aberration-free collimator of infinite aperture has MTF 1 and the division leaves the measurement unchanged. (3) Dimensional: cycles/mm × mm = cycles per radian of field angle.

*[Source: `ch13_test_uncertainty.py` U3–U4]*

The example also gives the pass/fail logic. A requirement verified by test is passed only if the measured value clears it by more than the measurement uncertainty allows. With a guard band of $k$ = 2 standard uncertainties on a requirement $M_{req}$, the acceptance limit is

$$M_{acc} = M_{req}\,(1 + k\,u_{rel})$$

Chapter 1's requirement PLR-08 asks for an MTF at Nyquist of at least 0.2 including smear and jitter. A static bench sees neither, so the bench requirement is PLR-08 divided by Chapter 7's smear (0.7199) and jitter (0.9518) terms, 0.2919. With $u_{rel}$ = 2.24 % the acceptance limit is 0.3049. The measured 0.3909 passes. Problem 13.3 gives a case at 865 nm that passes without the guard band and fails with it, which is the case a test procedure must decide in advance: either the guard band is applied and the item is rejected or re-measured, or the project accepts a stated risk and records it.

### 13.2.2 Radiometric: sphere, linearity and photon transfer

Radiometric tests measure how many digital numbers the instrument produces per unit radiance, how that relation departs from a straight line, and what noise accompanies it. The sources are an integrating sphere, whose interior coating scatters lamp light into a uniform, Lambertian exit port, and a collimated or flat-field source for the detector alone. For a wide-field imager the sphere's exit port must fill the instrument's entrance pupil over its whole field, which for EOSAT-1's 29.856° field and a 56.3 mm front element (Chapter 12 §12.4) means a port of a few hundred millimetres placed close to the lens, or an instrument rotated across a smaller port.

The radiometric tests of the detector follow EMVA 1288, the open machine-vision standard that defines the linear camera model of Chapter 5 and its measurement [EMVA1288-L]. Its photon-transfer method is designed so that the measurement determines the system gain $K$ (DN per electron), the dark noise and, with a calibrated irradiance, the quantum efficiency, using nothing more than images at a series of exposures.

#### Worked Example 13.2 — A photon-transfer test plan that meets EMVA 1288

**Inputs.** EMVA 1288 Release 4.0 Linear: at least 50 about equally spaced radiant exposures between dark and saturation; two images at each exposure level and two dark images at each exposure time; temporal variance from the difference of the two images; gain regression over 0–70 % of saturation; linearity regression over 5–95 % [EMVA1288-L §2.5, §6.5–6.9]. EOSAT-1 detector model: full well 40 000 e⁻, read noise 25 e⁻ [X-04], 12-bit ADC [`payload.yaml`], so 9.766 e⁻/DN and $K$ = 0.1024 DN/e⁻. For a linear array an "image" is taken as a block of 64 lines of 8192 pixels per band (an assumption of this plan); dark offset 100 DN and 30 s to change and settle the sphere level per step (assumptions).

**Method.** Count images, data and time. The temporal variance of one exposure from the difference of two images of $M$ pixels has a relative standard deviation of $\sqrt{2/(M-1)}$. Estimate the precision of $K$ by Monte Carlo: simulate Poisson shot noise, Gaussian read noise and 12-bit quantisation for 8192 pixels per image, run the full 50-step plan 500 times, fit the variance against the mean over 0–70 % of saturation, and scale the scatter of $K$ to the full block by $\sqrt{8192/M}$.

**Result.** The plan takes 200 images (50 levels × (2 light + 2 dark)); each block is 524 288 pixels per band and 3.15 MB for the four bands, so the test produces 629.1 MB and takes about 25.0 minutes of sphere settling. The relative standard deviation of one variance estimate is 0.00195 for the full block. The Monte Carlo recovers $K$ = 0.10236 against the true 0.1024 (bias −0.039 %) with a relative scatter of 0.579 % per run on 8192 pixels, which scales to 0.0724 % on the full block.

**Checks.** (1) For 8192 pixels the analytic relative precision of one variance is 0.01563 and the Monte Carlo scatter of the simulated variances is 0.01592, agreeing within 2 %. (2) The recovered gain is unbiased to within its scatter. (3) Order of magnitude: a 0.07 % gain uncertainty is far below the 2 % pre-launch absolute-calibration component that Chapter 10 budgets [MEISTER2011], so the limiting term is the sphere's absolute radiance.

*[Source: `ch13_ptc_plan.py` P1–P2]*

The source must be stable and need not be calibrated, because $K$ comes from the relation between the mean and the variance, both measured in DN. Stability matters: a source that drifts between the two images of a pair adds a variance of its own. Problem 13.5 asks for the stability a sphere needs to verify linearity to 0.5 %; with a TUR of 4 it is 0.125 % over the measurement of one pair, which a stabilised quartz-tungsten-halogen source with a monitor photodiode achieves.

Linearity, the departure of the signal from proportionality with exposure, is measured from the same data set over 5–95 % of saturation. Absolute calibration (DN per unit radiance) needs a sphere whose radiance is traceable to a national standard; Chapter 10 §10.2.4 describes the traceability chain and its uncertainty. Commissioning card COM-011 repeats a version of the linearity test in orbit with images at half and double the commanded integration time (O1 Ch. 15), which is why the ground test must leave a characterised linearity curve to compare against.

### 13.2.3 Spectral response

Each band's spectral response function (SRF) is measured by illuminating the instrument with narrow-band light from a monochromator, stepped across and beyond the band, and recording the signal relative to a reference detector of known spectral responsivity. The outputs are the centre wavelength, the full width at half maximum, the out-of-band response and the dependence on field position. The last matters for a strip-filter focal plane (X-03): the chief-ray angle at the filter changes across the field, and an interference filter's passband shifts to shorter wavelengths with angle (Chapter 8 §8.2.1), so the SRF must be measured at several field angles. Two numbers set the monochromator: its bandwidth must be a small fraction of the narrowest band's FWHM (20 nm at 443 nm, X-06), and its stray-light rejection must be good enough to measure the out-of-band response at the level that Chapter 8's leakage analysis requires.

The SRF test is usually done at instrument level on the bench, with the monochromator output fed into a small sphere or a collimator. Out-of-band response is better measured with broadband sources and long-pass or short-pass filters, which deliver more power outside the band than a monochromator can.

### 13.2.4 Geometric calibration and line of sight

Geometric calibration measures the mapping from pixel index to direction: the effective focal length, the distortion across the field, the band-to-band offsets of the four arrays, and the direction of the line of sight relative to a reference cube or mirror on the instrument housing. The usual method places a collimated point or slit source on the bench and rotates the instrument on a precision stage, recording which pixel (to sub-pixel precision, by centroiding) sees the source at each angle. A fit of pixel position against angle gives the focal length and the distortion coefficients; the same scan in each band gives the band-to-band offsets.

The precision needed follows from the geolocation and registration budgets. A tenth of an IFOV is 6.51 µrad (1.34 arcsec) [`ch01_requirements.py`], so the rotation stage and its encoder must be calibrated to about that, and the reference cube must be measured with an autocollimator or theodolite to the same order. The cube carries the line-of-sight calibration into spacecraft integration, where the imager's cube is measured against the star-tracker cubes; the static misalignment that remains after launch is then estimated in flight from ground control points (Chapter 14 §14.2.4).

## 13.3 Environmental testing

### 13.3.1 Vibration and the post-vibration focus check

EOSAT-1 follows a protoflight philosophy: the flight unit is tested at qualification-like levels for a reduced duration, with an engineering model for the avionics and no separate qualification model [EOSAT1_SERIES_BASELINE; V1 extension]. At instrument level the random-vibration test level is built from the launch environment exactly as in Chapter 12: the SpaceX rideshare MPE of 5.57 grms plus 3 dB, enveloped with the GEVS workmanship spectrum, gives 8.19 grms for 60 s per axis [GEVS], computed with the C2O tool `testlevels` (Chapter 12 Worked Example 12.3).

An optical instrument is checked mechanically and optically around vibration. The mechanical check is a low-level sine sweep (resonance search) before and after each axis; a shift of the first resonance indicates that a joint has moved or a bond has failed. The optical check is a repeat of the focus and MTF measurement before and after the whole vibration sequence, ideally on the same bench without demounting the focal plane. The question it answers is whether launch will move focus by more than the 2.0 µm that Chapter 12 allocated to launch shift.

Whether the test can detect a 2 µm shift depends on the precision of the focus measurement. Worked Example 13.3 finds that a nine-position through-focus scan determines best focus to 0.301 µm (1σ). The difference of two independent determinations has $\sqrt{2}$ times that uncertainty, so a shift is detected at 2σ if it exceeds 2√2 × 0.301 = 0.85 µm. The allocation can therefore be verified with margin.

### 13.3.2 Thermal vacuum: focus through temperature

Thermal-vacuum (TVAC) testing of an optical instrument has three purposes: to show that it survives and works at the extremes of its temperature range in vacuum, to verify the focus behaviour that Chapter 12 predicted, and to measure the temperature dependence of dark signal, gain and offset that the calibration of Chapter 10 needs. The test temperatures come from the thermal predictions plus margins. ECSS-E-ST-31C builds the ladder from calculated to predicted, design, acceptance and qualification ranges [ECSS-E-ST-31]; GEVS builds protoflight levels from the allowable flight temperatures with ±10 °C [GEVS]. The C2O tool `testlevels` implements both.

Taking S2's predicted imager range of +10.9 to +37.9 °C (S2, *Spacecraft Thermal Control*, Ch. 8) as both the prediction and the allowable flight temperature range, Table 13.1 gives the levels.

**Table 13.1** — Thermal-vacuum temperature levels for the EOSAT-1 imager from the predicted range +10.9 to +37.9 °C, by the GEVS and ECSS routes, against the TriScape100-class operating rating of −10 to +50 °C (S2 extension X1).

| Level | GEVS route (°C) | ECSS route (°C) |
|---|---|---|
| Predicted / AFT or design | +10.9 … +37.9 | +10.9 … +37.9 |
| Acceptance | +5.9 … +42.9 | +5.9 … +42.9 |
| Protoflight | +0.9 … +47.9 | +0.9 … +47.9 |
| Qualification | −4.1 … +52.9 | +0.9 … +47.9 |

*[Source: `ch13_test_uncertainty.py` U6, using `tools/testlevels` (`gevs_ranges`, `ecss_ranges`)]*

The protoflight range lies inside the −10 to +50 °C rating, so the instrument can be tested at protoflight levels without exceeding its rating. The GEVS qualification range would exceed it at the hot end, one reason a protoflight programme suits this instrument. S2 shows that hot-season whole-orbit imaging would push the imager beyond this range (S2-DR-11); the test range above assumes that operating constraint is applied.

#### Worked Example 13.3 — Focus test through thermal vacuum

**Inputs.** Depth of focus ±6.95 µm at 443 nm and a required focus-measurement uncertainty of 1.74 µm (TUR 4, §13.1.2). Through-focus scan of nine positions spaced 3 µm over ±12 µm. System MTF at Nyquist modelled as diffraction with defocus (§13.1.2) × detector aperture 2/π × aberration factor 0.75 [A-01], peaking at 0.4091. Additive noise on each MTF measurement 0.005 (1σ, assumed: the repeatability of a slanted-edge measurement on a stable bench). Test plateaus from Table 13.1 plus the focus-set temperature +24.4 °C. Thermal focus behaviour from Chapter 12: −0.212 µm/K for an Invar-class barrel, +0.405 µm/K for titanium and +1.672 µm/K for aluminium, with the Chapter 4 singlet's κ = +3.81 ppm/K.

**Method.** Monte Carlo: add noise to the nine model MTF values, fit a quadratic, take the vertex as the best-focus estimate; repeat 4000 times; report the bias and standard deviation. Then predict the focus at each plateau for the two barrels and plot the synthetic result with ±2σ error bars.

**Result.** The fitted best focus has a standard deviation of 0.301 µm and a bias of −0.024 µm. The requirement of 1.74 µm is met with a factor of 5.8 to spare. At the protoflight extremes (+0.9 and +47.9 °C) the Invar-class design moves focus by +4.98 and −4.98 µm, inside the 5.31 µm thermal allocation; a titanium design moves it by −9.52 and +9.52 µm, outside the allocation at the protoflight extremes and, narrowly, at the ends of the operating range (Chapter 12, P1-DR-16); the aluminium design moves it by −39.29 and +39.29 µm, which the test would detect at the first cold plateau (Figure 13.3).

**Checks.** (1) Doubling the MTF noise doubles the focus uncertainty (0.626 µm, a ratio of 2.08, problem 13.7), as a linear estimator should. (2) The bias is a twelfth of the scatter, so the quadratic model is adequate over ±12 µm even though the true curve is not exactly quadratic. (3) Physical sense: across the depth of focus the system MTF changes by 0.0196, about four times the per-point noise, and nine points average that noise down, so locating the peak to a few tenths of a micrometre is plausible.

*[Source: `ch13_test_uncertainty.py` U2, U6; `ch12_defocus.json`]*

![Figure 13.3](figures/out/fig_P1_13_3_tvac_focus.png)

**Figure 13.3** — Synthetic focus-through-temperature result at the TVAC plateaus of Table 13.1 for an athermalised (Invar-class) and an aluminium barrel, with ±2σ error bars from the through-focus Monte Carlo. The inner band is the thermal allocation of Chapter 12; the outer band the depth of focus at 443 nm. The data are simulated from the Chapter 12 model.

*[Source: `fig_P1_13_3_tvac_focus.py`]*

The focus measurement needs an optical path into the chamber. The usual arrangement is a collimator outside the chamber looking through an optical-quality window, with a slanted-edge target, so that the bench of Figure 13.2 is split by the chamber wall. The window adds its own wavefront error and focus shift, which are characterised at ambient before pump-down. A cheaper arrangement places a small target projector inside the chamber on the instrument's own baseplate; it measures relative focus change with temperature, which is the quantity the test needs, without an absolute reference.

During the cold and hot plateaus the same test session measures dark frames at several FPA setpoints across the commandable −20 to 0 °C range. Those frames give the dark-signal temperature dependence (and so the doubling temperature that Chapter 5 assumed at 7 K) and the dark offset's dependence on the imager temperature, which the ground processing needs.

### 13.3.3 Contamination control during test

A TVAC test is also an outgassing event. The instrument's cold focal plane is the coldest surface in the chamber unless the chamber has a colder one, so the test procedure keeps the cooler off until the chamber's cold shroud or a cold plate is colder than the focal plane, monitors the deposit with a quartz-crystal microbalance near the aperture, and ends with a hot bake-out plateau during which the focal plane is held warm. The decontamination function that EOSAT-1 has in flight (Chapter 12 §12.3.2) is exercised in the same plateau, which verifies it by test. Witness plates exposed during the whole campaign are analysed afterwards, and the measured deposit is booked against the allocation.

## 13.4 The verification matrix and test reports

ECSS-E-ST-10-02 assigns every requirement one or more verification methods (test, analysis, review of design, inspection) and a level at which it is verified, and it asks for a verification control document that tracks the evidence through to close-out [ECSS-E-ST-10-02]. ECSS-E-ST-10-03 sets the test requirements themselves: test conditions, tolerances, the test sequence and the documentation [ECSS-E-ST-10-03]; its handbook, ECSS-E-HB-10-03, explains how to tailor them [ECSS-E-HB-10-03]. NASA's equivalent is the verification and validation process of the NASA Systems Engineering Handbook, with GEVS for the environmental test levels [NASA-SEH; GEVS].

#### Worked Example 13.4 — A verification matrix for the EOSAT-1 instrument

**Inputs.** The instrument requirements PLR-01 to PLR-12 of Chapter 1 (Worked Example 1.1, Table 1.2) and the interface requirements of Chapter 12 (Table 12.5); the tests of §13.2–13.3; the analyses of Chapters 2–12.

**Method.** For each requirement choose the method that produces the strongest evidence affordable at the lowest level where the requirement can be judged, add a second method where a single one leaves a gap (for example a property measured statically on the ground but needing analysis for the flight condition), and name the evidence.

**Result.** Table 13.2.

**Table 13.2** — Verification matrix for the EOSAT-1 imager (excerpt). Methods per ECSS-E-ST-10-02: T test, A analysis, R review of design, I inspection. Level: U unit, I instrument, S spacecraft, F in flight (commissioning).

| Requirement (Chapter 1) | Value | Method | Level | Evidence |
|---|---|---|---|---|
| PLR-01 Nadir GSD | ≤ 35 m over 503–530 km | A, T | I, F | focal length from geometric calibration (§13.2.4); GCP-based check in commissioning |
| PLR-02 Swath | ≥ 240 km at 513 km | A, T | I | focal length and distortion fit; pixel count by inspection |
| PLR-03 Band centres and widths | 443/560/665/865 nm, 20/35/30/40 nm, ± 2 nm, full field | T | U, I | monochromator SRF scans at several field angles |
| PLR-04 Out-of-band response | ≤ 0.5 % integrated | T, A | I | broadband filter tests; leakage analysis (Ch. 8) |
| PLR-05 SNR at Ltyp, 1 km aggregate | ≥ 1000 / 600 | A, T | I, F | photon-transfer parameters (WE 13.2) + sphere radiance → SNR model; dark and lamp frames in flight (Ch. 14) |
| PLR-06 No saturation below 2 × Ltyp | nominal integration time | T | I | sphere radiance series to saturation |
| PLR-07 Radiometric uncertainty | ≤ 5 % absolute, ≤ 2 % band-to-band (1σ) | T, A | I | traceable sphere calibration and uncertainty budget (Ch. 10) |
| PLR-08 MTF at Nyquist | ≥ 0.2 incl. smear and jitter | T, A | I, F | static bench MTF against 0.2919, collimator removed, guard-banded (WE 13.1); smear and jitter by analysis (Ch. 7); on-orbit edge MTF (Ch. 14) |
| PLR-09 Band-to-band registration | ≤ 0.2 px after processing | T, A | I, F | geometric calibration per band; on-orbit cross-correlation |
| PLR-10 Geolocation | ≤ 2 GSD (1σ) without GCPs | A, T | I, S, F | line of sight to the reference cube (§13.2.4); cube-to-star-tracker survey; GCP check in commissioning |
| PLR-11 Polarisation and stray light | values from Ch. 8 and 12 | T, A | I | polarised-source test; out-of-field bright-source test |
| PLR-12 Mass and power | ≤ 1.1 kg; 5.5 / 2.4 W, cooler ≤ 15 W | I, T | I, S | weighing; power in each mode |
| Focus over the operating range (Ch. 12 ICD-TH-08) | within ±6.95 µm at 443 nm | T, A | I | TVAC focus through temperature (WE 13.3); thermal model (S2) |
| FPA setpoint, stability, readiness (ICD-TH-01…03) | −15 °C; ±0.5 K; −1/+5 K, ≤ −3 °C | T, I | I, S | TVAC with flight software; COM-010 in flight |
| First natural frequency (ICD-ST-01) | ≥ 300 Hz | T, A | I | resonance search before and after vibration |
| Protoflight random vibration | 8.19 grms, 60 s/axis | T | I | vibration test with pre/post MTF and focus |
| Contamination at end of life (ICD-CC-01) | ≤ 2 % at 443 nm | A, I | I, S | witness plates; contamination budget analysis |
| Data interface and formats | Chapter 11 | T | I, S | end-to-end test through the mission control system |

*[Source: requirements from Chapter 1 and the configuration; methods per ECSS-E-ST-10-02; values from NUMBERS.md and Chapters 7–12]*

**Checks.** (1) Every row has at least one method and a named item of evidence. (2) No performance requirement relies on analysis alone, and none relies on a single ground test where the flight condition differs from the test (along-track MTF, SNR and GSD are each paired with a flight check). (3) Every environmental test row has an optical check before and after.

The project's verification control document also carries a status column, which the table omits. A requirement is closed when its evidence exists, has been reviewed and is filed. The test report is that evidence for a test. ECSS-E-ST-10-03 asks a test report to record the item tested and its configuration, the test set-up and equipment with calibration status, the procedure as run with deviations, the measured results with uncertainties, the pass/fail judgement against the criteria written before the test, and any non-conformances raised [ECSS-E-ST-10-03]. For the MTF test that means the collimator's characterisation, the field positions, the guard band and the computation from raw images to MTF, kept with the data so that a reviewer can recompute it.

## 13.5 Test facilities for a university team

A university team can perform most of the instrument-level optical tests in a teaching or research optics laboratory, and needs external facilities mainly for the environmental tests and for absolute radiometric calibration.

- **In-house.** Bench MTF with a commercial collimator (off-axis parabolic collimators of a few hundred millimetres focal length and 50–100 mm aperture are standard laboratory items) and slanted-edge targets; through-focus scans with a micrometre focus stage; photon-transfer tests with a stabilised but uncalibrated source; spectral scans with a teaching-grade monochromator for centres and widths; geometric calibration on a precision rotation stage with a calibrated encoder.
- **Shared or borrowed.** A thermal-vacuum chamber with an optical window, often available at a national laboratory or another university's space centre; a vibration table, usually at a commercial test house; a cleanroom of ISO class 8 or better for integration, as V1 proposes.
- **External calibration.** An integrating sphere with radiance traceable to a national metrology institute, or a transfer radiometer calibrated by one, for the absolute radiometric calibration of Chapter 10.

The order of the tests follows Figure 13.4. Unit tests come first so that a defective component is found before it is built in; the instrument baseline precedes the environmental tests so that every change can be measured against it; the final performance test repeats the baseline; spacecraft-level testing repeats only the checks that integration could have disturbed (alignment, aliveness, dark signal, cooler function and a pre-ship focus check).

![Figure 13.4](figures/out/fig_P1_13_4_test_flow.png)

**Figure 13.4** — Optical test flow for the EOSAT-1 imager from units through the instrument campaign to spacecraft integration. Environmental tests are shaded; each is bracketed by optical checks.

*[Source: `fig_P1_13_4_test_flow.py`]*

The simulator gives a team a way to rehearse the instrument-level functional tests before hardware exists. Its payload model enforces the calibration preconditions of a real instrument (shutter closed for a dark frame, lamp on for a flat field, focal plane ready, payload outside IMAGING), aborts a calibration that loses its conditions and reports why (`cal_abort_reason`, 0x0645), and exposes the cooler margin (0x064A, 0x064B). A functional test procedure written against it with the C2O tool `ait_kit` planned for V1 (`tools/TOOL_MAP.md`, T16) carries over to the flight-model test with the mission control system as the electrical ground support equipment.

## Summary

Assembly and focus need accuracies set by the depth of focus: at N = 2.8 the 443 nm band allows ±6.95 µm, so focus must be set and measured to 1.74 µm (TUR 4). Near focus the Nyquist MTF of this detector-limited lens falls only 5 % across the depth of focus at 443 nm, so focus is found by fitting a through-focus scan; with nine positions and 0.005 MTF noise the best focus is located to 0.301 µm, which verifies the thermal allocation in TVAC and detects a 0.85 µm launch shift at 2σ. Bench MTF needs a collimator of about 770 mm focal length for a 50 µm target, whose own MTF (0.954 at 443 nm with λ/20 rms) is divided out, and a pass/fail limit guard-banded by the measurement uncertainty. EMVA 1288 photon transfer (50 levels, image pairs) gives the gain to better than 0.1 % with no calibrated source. Spectral tests must sample several field angles because the strip filters see a varying chief-ray angle. Protoflight random vibration at 8.19 grms and TVAC at +0.9 to +47.9 °C, both from the C2O tool `testlevels`, are each bracketed by optical checks. The verification matrix pairs every ground test whose condition differs from flight with a commissioning check, which is where Chapter 14 begins.

## Problems

**13.1** **Collimator.** What collimator focal length images a 50 µm target feature onto one EOSAT-1 pixel? What if the target feature is 100 µm?

**13.2** **TVAC checkpoints.** Using Table 13.1, list the plateau temperatures at which you would measure focus and dark signal in a protoflight TVAC campaign, and justify each.

**13.3** **Pass/fail with uncertainty.** At 865 nm the bench measures a system MTF of 0.275 across track. The collimator MTF is 0.9073, the measurement has a 2 % and the collimator a 1 % relative standard uncertainty, and the bench requirement is the 0.2919 derived from PLR-08 in §13.2.1. Does the instrument pass with a k = 2 guard band? Without one?

**13.4** **Verification methods.** Choose a verification method, a level and an item of evidence for ten EOSAT-1 instrument requirements not in Table 13.2 (for example polarisation sensitivity, stray light, dead-pixel count, cooler cool-down time, image-catalogue integrity).

**13.5** **Sphere stability.** What stability must an integrating sphere hold over one image pair to verify linearity to 0.5 % with a TUR of 4?

**13.6** **Variance precision.** How many pixels must one photon-transfer image contain for a single temporal-variance estimate to have a relative precision of 0.5 %? How many lines of 8192 pixels is that?

**13.7** **Noisier bench.** Repeat Worked Example 13.3 with an MTF noise of 0.010. What focus uncertainty results, and does it still meet the TUR-4 requirement?

**13.8** **Post-vibration shift.** With the focus precision of Worked Example 13.3, what is the smallest focus shift that a before-and-after comparison detects at 2σ? Compare it with the 2.0 µm launch allocation.

### Answers

**13.1** 768.2 mm; 1536.4 mm.

**13.2** Protoflight cold +0.9 °C and hot +47.9 °C, acceptance +5.9 and +42.9 °C, predicted extremes +10.9 and +37.9 °C, and the focus-set temperature +24.4 °C; dark frames at several FPA setpoints at each plateau (open answer for the justification).

**13.3** Instrument MTF 0.3031; relative uncertainty 2.24 %; acceptance limit 0.3049. It fails with the guard band and passes without it.

**13.4** Open answer; a model set: polarisation sensitivity, T at I level, rotating-polariser test report per band and field angle; stray light, T at I level, out-of-field bright-source test report; dead and hot pixels, T at U and I levels, dark and flat frames with a pixel map; cooler cool-down time, T at I and S levels, TVAC log against the 377 s readiness time; image-catalogue integrity, T at S level, end-to-end test log with CRC-32 checks; shutter and lamp function, T at I level, functional test report; filter-wheel positions, T and I at I level; mass, I at U level, weighing record; power per mode, T at I level, power-measurement log; FPA thermistor accuracy, T at U level, calibration certificate.

**13.5** 0.125 %.

**13.6** 80 001 pixels; 10 lines.

**13.7** 0.626 µm (2.08 times the 0.005 case); it meets 1.74 µm.

**13.8** 0.85 µm, well below 2.0 µm.

*[Source: `ch13_problems.py`]*

---

## Sources cited in this chapter

ECSS-E-ST-10-02, ECSS-E-ST-10-03, GEVS, EMVA1288-L, ECSS-Q-ST-70-02, ECSS-Q-ST-70-71, ECSS-Q-ST-70-01, KOHM2004, MEISTER2011, ECSS-E-ST-31, ECSS-E-HB-10-03, NASA-SEH, ECSS-E-ST-10 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). The editor's series baseline of shared EOSAT-1 values [EOSAT1_SERIES_BASELINE]. Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S2, *Spacecraft Thermal Control*; V1, *Assembly, Integration and Test*. EOSAT-1 configuration files and simulator models are cited where used.

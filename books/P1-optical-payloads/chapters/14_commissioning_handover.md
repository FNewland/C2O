# Chapter 14 — Commissioning, In-Flight Performance and Hand-Over to Operations

> **Recommended background.** Chapters 7, 10, 12 and 13 of this book; O1, *Spacecraft Mission Operations*, Chapter 15 (the commissioning cards) and Chapter 8 (planning); Kohm on the slanted-edge method [KOHM2004] and RadCalNet [BOUVET2019]. Numbers in this chapter come from `analysis/ch14_*.py` and are listed in `analysis/NUMBERS_ch14.md`.

The instrument that leaves the integration hall has been measured; the instrument in orbit has to be measured again. Launch may have moved its focus or its alignment, the vacuum may have changed the outgassing state of its cold surfaces, the radiation environment begins to change its detector from the first day, and the attitude control system, the downlink and the ground processing see the instrument working with them for the first time. Payload commissioning establishes, with flight data, that the instrument meets its requirements, and it produces the baselines against which every later trend will be read. At its end the payload team hands the instrument to operations with a set of constraints, limits, readiness gates and fault-protection rules that let a console operator use it safely without a payload specialist in the room.

This chapter follows EOSAT-1's imager through the four payload cards of commissioning that O1, *Spacecraft Mission Operations*, prints and explains from the operator's side (O1 Ch. 15 §15.4): COM-009 power-on, COM-010 cooler activation, COM-012 first light and COM-011 calibration. It adds what the payload engineer judges at each step, then the in-flight characterisation of noise, MTF, geolocation, registration and radiometry, the trending that follows, and the operations products that close the phase.

## Learning outcomes

By the end of this chapter you will be able to:

1. Plan payload commissioning (power-on, outgassing, cooler start, first light, calibration, image-quality assessment) and write acceptance criteria that a console operator can check.
2. Measure on-orbit SNR, MTF, geolocation and band-to-band registration from flight data and state the bias and uncertainty of each method.
3. Set up trending of radiometric stability and detector health and say how long a trend takes to reveal a given degradation.
4. Write the constraints, limits, readiness gates and FDIR inputs that operations needs from the payload team.

---

## 14.1 From launch to first light

### 14.1.1 Power-on and the outgassing period

EOSAT-1's payload stays dark through LEOP. Its EPS line is untouched from separation until COM-009, which energises it, commands STANDBY, checks the power increase of 2–3 W against the 2.4 W standby budget (`eps.yaml payload_standby_power_w`), reads the imager status word and temperature, records the uncooled focal-plane temperature and confirms the data interface; it then holds the payload in STANDBY for 10 minutes and watches the platform temperatures (procedure COM-009). The order of commissioning puts this card ninth, after the power system, attitude control, link, computer and fault protection have been commissioned, so that a payload fault meets a bus whose behaviour is already known (O1 Ch. 15).

The same order serves contamination control. Chapter 12 §12.3.2 showed that the focal plane, at −15 °C, is the coldest surface inside the instrument and collects any condensable species outgassing from the lens cell, adhesives and harness. Outgassing rates fall with time in vacuum, roughly exponentially for each species once its reservoir begins to deplete, so the safest time to cool a detector is as late as possible. EOSAT-1's commissioning plan spans two to four weeks (O1 Ch. 12 §12.2.3), and the cooler is first switched on by COM-010, so the platform checkout doubles as the outgassing period. A payload engineer who wants more can delay COM-010 or, if a deposit is suspected later, run the decontamination function (`TCS_DECONTAMINATION_START`, typically +50 °C at the FPA node) before cooling.

The payload engineer's additions to COM-009 are records rather than checks: the imager and FPA temperatures in the uncooled state, against which a later uncooled reading can be compared; the store baseline; and the imager status word, which becomes the reference for a later "unexpected bit" anomaly.

### 14.1.2 Cooler start and thermal stabilisation

COM-010 switches the cooler on, confirms that both the cooler flag and its EPS line read 1, checks a power increase of 14–16 W, follows the cool-down at T+2, T+5, T+10 and T+15 minutes, and confirms that the readiness flag `fpa_ready` (0x0610) sets, that the setpoint reads back −15 °C and that the cooler margin (0x064B) is positive. It ends with a 10-minute stability check, peak-to-peak below 1 K (procedure COM-010). The configuration measures 377 s from the uncooled equilibrium to readiness, including 60 s of hysteresis, and about 10 minutes to settle (manual 06 §3.1).

The cooler margin check is the payload engineer's most informative number in this card. Chapter 12 (Worked Example 12.1) computed it from the simulator's cooler law: +5.35 K idle and +4.24 K imaging at a +12 °C sink, falling to zero while imaging at a sink of +16.51 °C. The commissioning reading tells the team where on that curve the real instrument sits. A margin below the prediction means either a warmer imager than the thermal model predicts (S2's problem) or a cooler that performs below its specification (the payload's); the two are separated by reading the imager temperature (0x0603) at the same time. The reading also feeds the constraint handed to planning in §14.4: if the margin at the commissioning season and attitude is small, imaging in a warmer season will need a warmer setpoint.

The payload engineer records the cool-down curve (temperature against time) as a baseline. A later cool-down that takes longer from the same starting temperature is the first sign of a cooler losing efficiency or of a rising parasitic load, the two things a cooler trend is meant to catch.

### 14.1.3 First light as an end-to-end test

First light is the first image, and COM-012 treats it as a test of every link of the imaging chain that routine operations will depend on: fine pointing, thermal readiness, capture, storage, catalogue, the high-rate downlink and the checksum on the ground (O1 Ch. 15 §15.4.3). The card takes the attitude control to FINE_POINT and waits for the total pointing error (0x02AA) to fall below the 0.05° capture gate, confirms the FPA band, commands IMAGING, captures 2048 lines over a known site, checks that the stored volume increased by 1.0–4.0 MB, returns to STANDBY (which switches the cooler off), dumps the product over Service 13 at 128 kbit/s and checks its CRC-32 on the ground (procedure COM-012).

The 0.05° gate is 3σ of the total pointing error, and it places the image on the ground to within 447.7 m (13.41 GSD) of where the commanded attitude says it should be, before any misalignment between instrument and star tracker is accounted for. A misalignment of 0.10° left by launch (an assumption for illustration; the true value is what first light measures) would add 895.4 m, 26.81 GSD. The first-light acceptance test must therefore look for its target within about 1.3 km of the predicted position, 40 pixels, which is a generous search window on a 273 km swath and makes it unlikely that a misalignment of this order is mistaken for a failure.

*[Source: `ch14_geolocation.py` G1; COM-012; `aocs.yaml`]*

#### Worked Example 14.1 — Acceptance criteria for the payload commissioning sequence

**Inputs.** Cards COM-009, COM-010, COM-012 and COM-011 as printed in O1 Ch. 15; `tcs.yaml fpa_envelope`; the chain and margin of Chapter 12; the dark-frame statistics of Chapter 10 (§10.3.1); the saturation analysis over a desert site in Chapter 10 (Worked Example 10.4); the geolocation result above.

**Method.** For each card state, in terms an operator can check on the console or on a quick-look image, the condition that lets the next card start, and the payload engineer's quantitative criterion behind it.

**Result.** Table 14.1 and Figure 14.1.

**Table 14.1** — Payload commissioning acceptance criteria. "Operator check" is what the console shows; "Engineering criterion" is the payload team's quantitative test, with its source.

| Card | Operator check | Engineering criterion | Source |
|---|---|---|---|
| COM-009 | Payload line 1; mode 1 held after a second read; power +2–3 W; status word clear; FPA temperature −5 to +7 °C | Uncooled baseline recorded; standby power within 0.6 W of 2.4 W | COM-009; `eps.yaml` |
| COM-010 | Cooler flag and EPS line agree; power +14–16 W; `fpa_ready` = 1; setpoint −15.0 °C; margin > 0; p-p < 1 K over 10 min | Margin within 1 K of the Worked Example 12.1 prediction at the measured imager temperature; cool-down curve recorded | COM-010; WE 12.1 |
| COM-012 | FINE_POINT, total error < 0.05°; store +1.0–4.0 MB; CRC-32 match; all four bands present; not blank | Target found within 1.3 km (40 px) of prediction; no band saturated over the scene's dark areas; striping below the dark-frame noise | COM-012; §14.1.3 |
| COM-011 | `cal_abort_reason` 0; `cal_valid_mask` 0x0F; three linearity images captured | Dark temporal noise within 20 % of 2.6 DN (25 e⁻ ÷ 9.77 e⁻/DN); linearity images below 90 % of full well in every band | COM-011; Ch. 10 §10.3.1, WE 10.4 |

*[Source: procedures COM-009–012; `ch10_calibration.json` B, D; `ch12_thermal_interface.json`; `ch14_geolocation.json`]*

**Checks.** (1) Every operator check is a telemetry value or a property of a quick-look image; none requires processing beyond what the ground segment does automatically. (2) Every engineering criterion has a number and a source. (3) The two COM-011 criteria tighten the card's own limits, for reasons Chapter 10 gives as findings: the card's 10 DN limit on the dark standard deviation is 3.88 times the expected 2.58 DN and so does not test the detector (P1-DR-10), and over a 0.40-reflectance desert at 30° solar zenith the 560 and 665 nm bands fill 1.23 and 1.05 times the full well at the default 2.0 ms, so the card's linearity set saturates (P1-DR-12).

![Figure 14.1](figures/out/fig_P1_14_1_commissioning.png)

**Figure 14.1** — The payload commissioning sequence with the active time of each card (planning estimates from the cards' timed steps) and its acceptance gate. Passes and site overpasses separate the cards; the gaps are not to scale.

*[Source: `fig_P1_14_1_commissioning.py` from `ch14_constraints.json` C2]*

The four cards together need about 3.17 hours of active console time, spread over several days by the passes and the calibration-site overpasses each needs. First light comes before calibration, so that the calibration runs on a chain already proven end to end (O1 Ch. 15 discusses the argument both ways). And the cooler is switched off at the end of each card, because STANDBY releases it, so COM-011 cools the detector again in its first step: each cool-down costs about 10 minutes and, at 15 W, about 2.75 Wh per activity of the planner's length (§14.4.2).

## 14.2 In-flight characterisation

### 14.2.1 Dark and noise on orbit

The dark frames of COM-011 (shutter closed, lamp off, in the CALIBRATION mode the payload enters by itself) measure the dark offset and its non-uniformity at the operating temperature, and the temporal noise. Chapter 10 (§10.3.1) worked the statistics: to know each pixel's dark level to 1 e⁻ against 25 e⁻ of read noise needs about 634 lines, and the 30 s calibration run collects 3660 lines in each of its two phases, giving a knowledge of 0.42 e⁻. The payload engineer compares three things with the ground baseline: the dark offset per pixel (a change indicates electronic drift), the temporal noise (a change indicates the readout chain or the detector), and the count of hot pixels above a threshold (which grows with displacement damage, Chapter 5 §5.5). The comparison is made at the same setpoint as the ground measurement, or corrected with the temperature coefficient measured in thermal vacuum (Chapter 13 §13.3.2).

The simulator offers a useful second source of dark data: imaging during eclipse produces dark frames through the full optical path, with the shutter open (manual 06 §8 note 2). They include any light leak or electronic crosstalk that a shutter-closed frame hides, so a difference between eclipse and shutter frames is itself a test.

### 14.2.2 SNR from uniform scenes

The SNR that matters to users is measured on scenes, and on orbit the only uniform, well-understood scenes are dark ocean, deserts, ice sheets and deep convective clouds. Ocean is the natural choice for an ocean-colour instrument and the least uniform of these at a 33 m pixel, because sea-surface texture, whitecaps and sub-mesoscale structure vary on scales of a few pixels. The method must separate instrument noise from scene variance.

#### Worked Example 14.2 — On-orbit SNR from uniform ocean patches

**Inputs.** A synthetic EOSAT-1 scene of 256 × 256 pixels at the IOCCG typical radiance, with the signal of NUMBERS.md H3 scaled to the commanded default integration time of 2.0 ms (5550.5 e⁻ at 443 nm, 997.5 e⁻ at 865 nm); a linear gradient of 2 % across the patch and a spatially correlated texture of 0.5 % rms with a 6-pixel correlation length (assumptions representing open ocean); shot noise, 25 e⁻ read noise and 200 e⁻/s dark signal [X-04]; 12-bit quantisation at 9.77 e⁻/DN with a 100 DN offset (assumed).

**Method.** Three estimators, each applied in 16 × 16 windows and reported as the median over 256 windows: E1, the window's mean divided by its standard deviation; E2, the mean divided by the standard deviation of adjacent-pixel differences across track, divided by √2; E3, the mean divided by the residual after subtracting a 3 × 3 local mean. The true noise-only SNR comes from the linear camera model of Chapter 5 (second route). Finally, the SNR of 9 × 9 block means (the 300 m aggregate) is estimated by E2 on the aggregated image and compared with $\sqrt{81}$ times the single-pixel value.

**Result.** Table 14.2.

**Table 14.2** — On-orbit SNR estimators on a synthetic ocean scene at Ltyp, 2.0 ms integration.

| Band | Model SNR | E1 window std | E2 adjacent difference | E3 local-mean residual | E1 bias | E2 bias | 9 × 9 aggregate measured / √81 law |
|---|---|---|---|---|---|---|---|
| 443 | 70.6 | 68.9 | 70.5 | 70.2 | −2.4 % | −0.2 % | 302.7 / 635.3 |
| 560 | 90.4 | 87.6 | 90.7 | 90.9 | −3.0 % | +0.3 % | 326.0 / 813.3 |
| 665 | 59.3 | 58.4 | 59.3 | 59.5 | −1.5 % | 0.0 % | 294.8 / 533.9 |
| 865 | 24.7 | 24.6 | 24.7 | 24.7 | −0.2 % | 0.0 % | 190.3 / 222.3 |

*[Source: `ch14_onorbit_snr.py`]*

**Checks.** (1) The model SNRs equal the H3 values at 2.0 ms (70.6, 90.4, 59.3, 24.7), so the synthetic scene and the radiometric model agree. (2) Limiting case: with no texture and no gradient at 443 nm, E1 gives 70.9 and E2 70.6, both on the model value within their scatter. (3) The relative uncertainty of a single 16 × 16 window's estimate is 4.57 %, and the median over 256 windows reduces it to a fraction of a per cent, consistent with the scatter of the estimates around the model.

The window standard deviation (E1) is biased low by the scene's own variance, by up to 3.0 % at 560 nm, where the instrument noise is smallest relative to the 0.5 % texture; at 865 nm the noise is so much larger than the texture that the bias disappears. The difference estimator removes the gradient and most of a texture that is smooth over one pixel. The aggregate result is the important one: at the 300 m scale the measured SNR is 0.40–0.86 of the √n law, because the ocean's own texture, uncorrelated with the instrument noise but correlated over 6 pixels, dominates the variance of 9 × 9 means. The aggregated SNR that Chapters 6 and 9 compared with the IOCCG specification cannot be verified on ocean scenes. It is verified on dark frames and lamp flat fields, where the noise is purely instrumental and the √n law (or its failure, if the noise is correlated by the electronics) can be tested directly, and on deserts or deep convective clouds at the cost of saturating at the default dwell (Chapter 10, P1-DR-12).

### 14.2.3 MTF from edges

The bench MTF of Chapter 13 is static. In orbit the along-track MTF includes smear from the 0.86-pixel motion during the 4.098 ms integration (Chapter 7; NUMBERS.md H4), the jitter of the attitude control system and any focus change since launch. The slanted-edge method of Chapters 7 and 13 measures it from flight images. At 33 m the candidate edges are coastlines with a sharp land–water transition in the near-infrared, the edges of ice shelves and sea ice against open water, and large man-made structures such as runways and reservoirs with straight banks. Kohm's OrbView-3 work used purpose-built ground targets and calibrated the method's own bias with synthetic edges of known MTF [KOHM2004]; for EOSAT-1 the same bias calibration is done with synthetic edges generated from the H4 model, which Chapter 7 provides.

The comparison is with the predicted MTF at Nyquist: across track 0.389 to 0.328 and along track 0.280 to 0.236 from 443 to 865 nm (NUMBERS.md H4). A measured along-track value markedly below prediction with an across-track value close to it points to jitter or smear; both below prediction point to focus. The near-infrared band gives the sharpest coastal edges and the highest SNR on land, so it is the band in which focus is first assessed.

### 14.2.4 Geolocation with ground control points

The pixel-to-ground mapping combines the attitude from the star trackers, the orbit from GPS, the time tags, the instrument's line of sight measured on the ground (Chapter 13 §13.2.4) and the misalignment between the instrument and the star trackers that launch leaves. The last is the one quantity commissioning must estimate. Ground control points (GCPs), small image chips of well-located features such as coastline corners and reservoir dams, are matched in each image; the offset between where each chip appears and where the geometric model predicts it gives the error for that image.

#### Worked Example 14.3 — Geolocation residual budget after commissioning

**Inputs.** FINE_POINT pointing error 0.007° (1σ) [`aocs.yaml`], 62.7 m at 513 km (NUMBERS.md H6); GCP chip matching to 0.3 pixel, 10.0 m (assumed); orbit knowledge 10 m per axis (assumed for GPS-based orbit determination); time-tag residual 1 ms (assumed for GPS-disciplined time), at the sub-satellite speed of 7042.3 m/s (H2); thermo-elastic line-of-sight stability of a quarter IFOV, 16.27 µrad (Chapter 12 ICD-ST-04); N = 20 commissioning images with GCPs.

**Method.** The budget takes the conservative case in which the ground processor projects each line with the commanded attitude, so the FINE_POINT control error enters in full. The per-image error is the root-sum-square of the pointing, GCP-matching and orbit terms, 64.3 m. A static misalignment is the mean over N images, so its residual after estimation is 64.3/√N m; a Monte Carlo of 5000 trials checks the $1/\sqrt{N}$ law. The geolocation residual of any later image is the root-sum-square of pointing, orbit, timing, thermo-elastic and residual-bias terms.

**Result.** The residual bias is 28.7 m with 5 images, 20.3 m with 10, 14.4 m with 20 and 10.2 m with 40 (Monte Carlo: 28.5, 19.9, 14.3, 10.2 m). With 20 images the budget is: pointing 62.7 m, orbit 10.0 m, time tagging 7.0 m, thermo-elastic 8.3 m, residual bias 14.4 m; RSS 66.0 m, 1.98 GSD (1σ per axis). Pointing carries 90.2 % of the variance.

**Checks.** (1) The Monte Carlo reproduces the $1/\sqrt{N}$ law to within 2 %. (2) Small-angle and exact-tangent displacements agree to 0.1 m at these angles. (3) The total is close to the 62.7 m of H6, as it must be when one term dominates.

*[Source: `ch14_geolocation.py` G2–G3]*

The result says that, when lines are projected with the commanded attitude, EOSAT-1's geolocation is set by its pointing control and no amount of further calibration will improve it below about 2 GSD per image. Projecting with the telemetered attitude estimate removes the control error and leaves the knowledge terms: Chapter 2 (Worked Example 2.5, Table 2.5) gives 33.7 m (1.01 GSD) after alignment calibration on that basis, so the ground processor should use the estimate, and the 66.0 m here is the fallback when attitude telemetry is missing. Chapter 1's requirement PLR-10 asks for 2 GSD (1σ) without ground control points in routine products; the 1.98 GSD residual of the fallback case meets it by 1 %, and only because the static bias has been calibrated in commissioning, so the GCP campaign is a condition of meeting PLR-10 in either case. For the 300 m product, half a cell (150 m) is met at 2σ. For full-resolution change detection, images are co-registered to each other with image matching, which reaches a fraction of a pixel regardless of absolute geolocation.

### 14.2.5 Band-to-band registration

EOSAT-1's four bands are four parallel arrays on one die (extension X-03), so each ground point is seen by the four bands at slightly different times as the spacecraft moves, and their images are offset along track by the line spacing divided by the along-track sample spacing. Chapter 8 (§8.4) designed the spacing and computed the offset, including the small cross-track shift that Earth rotation adds during the band-to-band delay. On orbit the residual registration error is measured by cross-correlating the bands over scenes with strong structure common to all four (coastlines, cloud edges), after the predicted offsets have been applied. The measured residual is checked against the registration budget of Chapter 8, and a systematic residual becomes a correction in the ground processing; a residual that varies with latitude or season points to an error in the Earth-rotation correction or in the time tagging.

### 14.2.6 Radiometric checks over calibration sites

Pre-flight calibration gives the absolute response; commissioning checks it over calibration sites. Instrumented land sites of RadCalNet publish top-of-atmosphere reflectance at the time of an overpass with stated uncertainties [BOUVET2019]; a match-up with an EOSAT-1 image gives a direct comparison. Pseudo-invariant desert sites give relative comparisons over time and against other sensors. Ocean sites with in-situ radiometry support the vicarious calibration that ocean-colour missions use to reach their accuracy goals (Chapter 10 §10.4.3).

EOSAT-1 meets a practical obstacle here that Chapter 10 identified: at the default 2.0 ms integration time a bright desert saturates the 560 and 665 nm bands at 30° solar zenith, and RadCalNet's sites are bright deserts and playas. The commissioning plan therefore commands a shorter integration time for site overpasses (COM-012's off-nominal handling already offers 1.0 ms or a gain of 0.5 for a saturated product), and the radiometric comparison uses the calibration measured at that dwell. Each site comparison checks the calibration at radiances far above Ltyp; the ocean scenes check it near Ltyp. The commissioning report states both and the uncertainty of each.

## 14.3 Trending and degradation

Commissioning produces baselines; routine operations watch them change. The payload engineer chooses what to trend, how often to measure it and what change triggers an action. For EOSAT-1 the list follows from the degradation mechanisms of Chapters 5, 10 and 12:

- **Radiometric response per band,** from monthly lunar views (Chapter 10 §10.3.4; extension X-09) and RadCalNet match-ups. Contamination darkens the blue more than the red (a film that costs 1 % at 443 nm costs 0.51 % at 865 nm, Chapter 12 Worked Example 12.4); radiation browning of glass also acts mostly in the blue; detector degradation is broadband. The spectral shape of a trend is therefore diagnostic.
- **Dark offset, dark noise and hot-pixel count,** from every COM-011-type calibration and from eclipse frames. Hot pixels grow with displacement damage.
- **Flat field,** from the lamp, monthly. A change in the lamp's flat field that the lunar data do not show points to the lamp or the path it shares only partly with the scene.
- **Cooler margin and cool-down time,** from every imaging activity (0x064A, 0x064B, and the time from cooler-on to `fpa_ready`). A falling margin at a constant imager temperature means the cooler is losing efficiency; the simulator's `fpa_cooler_carnot_fraction` is the parameter an instructor varies to train for it.
- **MTF and registration,** from opportunistic edges and correlations, quarterly. A slow MTF change with temperature or season points to focus.

How fast a trend reveals a degradation follows from the statistics of a straight-line fit. Chapter 10 (§10.5.1) derived the slope uncertainty $\sigma_1/\sqrt{\sum (t_i - \bar t)^2}$ for $N$ views of repeatability $\sigma_1$.

*[Source: Chapter 10 §10.5.1]*

With 1 % per lunar view, one year of monthly views gives a slope uncertainty of 1.003 % per year, two years 0.354 % per year and three years 0.193 % per year (Monte Carlo 0.993, 0.354 and 0.193). A degradation of 0.5 % per year is detected at 2σ after 31 months of monthly views; detecting it within the first year would need 193 views, roughly one every two days, which no lunar programme provides. Figure 14.2 shows one simulated realisation over three years, with a true degradation of 1 % per year.

*[Source: `ch14_constraints.py` C3]*

![Figure 14.2](figures/out/fig_P1_14_2_trend.png)

**Figure 14.2** — A simulated three-year trend of the 443 nm response: monthly lunar views with 1 % repeatability, RadCalNet match-ups with 3 % uncertainty (assumed), a least-squares fit to the lunar data with its 2σ slope uncertainty, and the simulated true degradation of 1 % per year.

*[Source: `fig_P1_14_2_trend.py`; synthetic data]*

The RadCalNet points in the figure scatter more than the lunar points and are fewer, so they contribute little to the slope; their value is absolute, tying the relative lunar trend to an SI-traceable scale. The action on a confirmed trend is a calibration update in the ground processing, with the version recorded in the product metadata; a blue-heavy loss that accelerates is also a reason to consider a decontamination bake-out, after which the trend should show a partial recovery.

## 14.4 What operations needs from the payload team

At the end of commissioning the payload team hands over products that let the operations team use the instrument without them. O1 describes how operations receives and uses such products (O1 Ch. 11, 16); this section lists what the payload team must supply. ECSS-E-ST-70 treats commissioning results and the hand-over to routine operations as part of the ground-systems and operations process [ECSS-E-ST-70].

### 14.4.1 Constraints, limits and readiness gates

The operations team needs to know, for every payload parameter it monitors, which values mean the hardware is healthy (limits) and which mean the instrument can image (readiness). EOSAT-1's configuration already separates the two for the focal plane, which is good practice to copy for every other parameter. Table 14.3 lists the gates and limits handed over.

**Table 14.3** — Payload readiness gates and limits handed to operations (default −15 °C setpoint).

| Item | Gate or limit | Meaning | Source |
|---|---|---|---|
| FPA readiness | `fpa_ready` (0x0610) = 1: within −1/+5 K of the active setpoint and ≤ −3 °C, 60 s | can image | `tcs.yaml fpa_envelope` |
| FPA health, cold finger 0x0601 | yellow −22.5/+13.5 °C; red −26.0/+17.0 °C | hardware healthy; colder than −22.5 °C is a loss of control | manual 06 §6 |
| FPA health, die 0x0617 | yellow −22.0/+14.0 °C; red −25.5/+17.5 °C | hardware healthy | manual 06 §6 |
| Limit validity | 0x0426 `tcs.fpa_limits_valid` = 1 | limits apply only when the payload is powered or the cooler or decontamination heater runs | manual 06 §6.1 |
| Cooler margin | 0x064B > 0 | the commanded setpoint is reachable at the present sink and load | COM-010 |
| Capture gate | AOCS FINE_POINT, total error 0x02AA < 0.05° | capture permitted | COM-012; `payload_basic.py` |
| Battery for imaging | SoC ≥ 40 % | imaging activation permitted | manual 06 §3.2 |
| Calibration validity | `cal_valid_mask` (0x0646) = 0x0F | all bands have bias and gain | COM-011 |

*[Source: configuration files and cards as listed]*

One inconsistency in the configuration must be resolved before hand-over, because it would mislead an operator. The payload manual's imaging-constraint table allows imaging in AOCS NOMINAL or FINE_POINT with an attitude error below 0.5° (manual 06 §3.2, §7.1), while the payload model refuses a capture unless the spacecraft is in FINE_POINT with a total pointing error below 0.05°, and COM-012 says so. An operator who follows the manual's table will have captures refused. Chapter 7 shows that the manual's attitude-quality table (06 §2.4) mixes pointing with stability; this is the operational face of the same problem.

> **Design-review finding P1-DR-17 — the payload manual's imaging attitude constraint contradicts the capture gate.**
> *Observation.* Manual 06 §3.2 and §7.1 require AOCS NOMINAL (4) or FINE_POINT (5) and an attitude error below 0.5° for imaging; the payload model refuses `PAYLOAD_CAPTURE` unless the AOCS is in FINE_POINT with the total pointing error 0x02AA below 0.05° (`payload_basic.py`; COM-012 off-nominal handling). The manual's 0.5° corresponds to 4476.9 m on the ground, 134.08 GSD; the gate's 0.05° to 447.7 m.
> *Options.* (a) Change the manual's constraint table and imaging sequence to the capture gate, keeping the 0.5° as the threshold below which IMAGING mode may be entered while the attitude settles. (b) Relax the model's gate to match the manual (not recommended: Chapter 7 shows that 0.5° is far outside any image-quality allocation).
> *Recommendation.* (a). Nothing in `sim/` is changed by this book.

*[Source: manual 06 §2.4, §3.2, §7.1; `payload_basic.py`; COM-012; `ch14_geolocation.py` G1 for the 447.7 m]*

### 14.4.2 Imaging planning rules

The planner books every imaging activity with the constraints the instrument imposes. Some are already in the configuration; the payload team's job is to state the reason for each, so that a planner can judge an exception.

#### Worked Example 14.4 — Imaging constraints handed to planning

**Inputs.** Orbit: 15.24 revolutions per day [`orbit.yaml`]. Payload limits: 30 minutes of imaging per orbit (thermal) and 77 % sustainable duty (power, worst β, end of life, 10 % margin), 10 minutes continuous (manual 06 §3.2, §8 note 9). Planner: `imaging_pass` booked at 660 s including a 480 s cooler lead [`activity_types.yaml`]; minimum solar elevation 10°, maximum off-nadir 14.928° [`planner.yaml`]. Capture of 2048 lines at 244 Hz [`payload.yaml`]. Cooler input 15 W; the physical option of Chapter 12 at 4.81 W. HIGH downlink rung 128 kbit/s with a 0.8 allowance; mean pass 445 s (manual 06 §8 note 4).

**Method.** Express each limit as minutes per orbit; compute the strip length, the cooler energy per activity and the downlink time per image.

**Result.** The orbit period is 94.49 min. The thermal limit allows 30 minutes, 31.8 % of an orbit, and binds well before the power limit (72.8 minutes). A default capture lasts 8.39 s and covers a 59.1 km strip. Each 660 s activity costs 2.75 Wh of cooler energy at 15 W (2.75 % of the 100 Wh battery), or 0.88 Wh with a 4.81 W cooler. One 4 MiB courseware image takes 327.7 s of HIGH-rate contact, 0.74 of a mean pass. Two activities fit the 30-minute thermal limit in one orbit (22.0 minutes), and the downlink allows roughly one image per good pass. Figure 14.3 places these numbers against one orbit.

**Checks.** (1) 1440/15.24 = 94.49 min. (2) 2048 lines at 28.86 m per line gives 59.1 km, the H2 strip length. (3) 4 × 2²⁰ × 8 bit ÷ 128 000 bit/s ÷ 0.8 = 327.7 s, O1's printed value.

*[Source: `ch14_constraints.py` C1; `ch14_problems.py` P14.7]*

![Figure 14.3](figures/out/fig_P1_14_3_constraints.png)

**Figure 14.3** — EOSAT-1 imaging constraints against one orbit: power and thermal limits per orbit, the continuous-imaging limit, the booked activity and its cooler lead, and one capture; the attitude, solar-elevation, battery and readiness gates listed beside them.

*[Source: `fig_P1_14_3_constraints.py` from `ch14_constraints.json` C1]*

The numbers in Figure 14.3 are configured limits. S2 shows that the thermal limit varies with the season: in the hot season the −15 °C setpoint holds for only a few minutes of imaging per orbit, and the readiness band for longer, depending on the hot environment assumed (S2, *Spacecraft Thermal Control*, finding S2-DR-17). The rule handed to planning should therefore be seasonal: an orbit-integrated imaging budget that depends on β angle, with a warmer setpoint permitted in the hot season if the cooler margin at the start of an activity is below a threshold. Chapter 12's cooler law gives the margin as a function of the imager temperature, so the planner can check it before booking.

Each rule has a reason the planner can be given. The 10° solar elevation keeps the scene radiance high enough for a useful SNR (Chapter 6 §6.5) and away from the long atmospheric paths that degrade atmospheric correction (Chapter 9). The off-nadir limit of half the field keeps the target in the swath without a roll; a roll would also move the Sun closer to the boresight (Chapter 12 §12.4). The cooler lead covers the measured 377 s to readiness with margin. The capture gate protects geolocation and image quality. The battery threshold protects the bus.

### 14.4.3 FDIR

EOSAT-1's payload has two fault-management rules in the FDIR manual: PLD-01 alerts and inhibits imaging when the checksum-error count exceeds its threshold, and PLD-02 aborts imaging and commands STANDBY if the attitude error exceeds 1° during imaging (manual 08). The platform's rules also act on the payload: a battery state of charge below 20 % powers it off, a battery over-temperature powers it off, and the on-board load shed removes the payload first and the cooler second (`fdir.yaml`; `simulation.yaml eps.load_shed`). The payload model raises an FPA_OVERTEMP event when the focal plane is warmer than −3 °C while cooled operation is expected, and an FPA_UNDERTEMP event for the opposite case (`payload_basic.py`).

The gap the payload engineer should close is loss of focal-plane regulation during an image. If the cooler cannot hold the setpoint (a hot imager, a degrading cooler, a sensor fault), the images taken while the detector drifts out of its band have dark offsets that the ground calibration does not match. A rule that a console operator can understand and the on-board software can evaluate is:

- **Trigger.** While the payload is in IMAGING: `fpa_ready` falls to 0, or the cold-finger temperature 0x0601 rises above the top of the readiness band (setpoint + 5 K, −10 °C at the default) for more than 60 s, matching the readiness hysteresis.
- **Response.** Mark the current product as acquired out of band (a flag in its catalogue entry) and complete it; inhibit further captures until `fpa_ready` returns to 1; raise an event to the ground.
- **Escalation.** If the cold finger passes −3 °C, the imaging limit, command STANDBY. If it falls below −22.5 °C, the yellow-low limit, the loop has lost control on the cold side: command the cooler off and raise an alarm.

The rule acts on the product before it acts on the hardware, because nothing in a slow loss of regulation threatens the instrument; it threatens the calibration of the data. That ordering is the payload team's judgement to make and to explain to the operations team.

## 14.5 Lessons from flown small imagers

The flown instruments that this book has used as reference points carry lessons for commissioning and operations, within what their open documentation supports.

HawkEye, the eight-band ocean-colour imager on the 3U SeaHawk CubeSat launched in December 2018, uses a windowless CCD with 10 µm pixels and an exposure near 4.1 ms, and NASA distributes its data with the same processing system (SeaDAS) used for the large ocean-colour missions [HAWKEYE; SEADAS]. A CubeSat ocean-colour instrument can therefore be brought into an established calibration and processing chain, and EOSAT-1's commissioning should aim from the start to produce products in a format that chain reads, with its geometric and radiometric calibration documented in the same terms.

Landsat 8 OLI combines shutter darks, lamps, solar diffusers and lunar views, and its calibration team uses them as cross-checks on each other, treating the lamps as stability monitors between diffuser and lunar calibrations [MARKHAM2014]. EOSAT-1 has fewer sources, so each must be used for what it does well: the shutter for dark, the lamp for relative flat field and short-term stability, the Moon for long-term trend, the vicarious sites for absolute scale.

Sentinel-2's MSI carries a full-field diffuser used monthly, and its calibration and validation status shows how a mission tracks absolute calibration stability over time [GASCON2017]. The scale difference from a 6U payload is large, but the structure of the activity is the same: a regular calibration cadence in the operations plan, a documented trend, and a calibration update process with versioning.

A lesson common to all three, and to O1's account of commissioning, is that a payload's first months in orbit are as much about the ground segment as about the instrument. The processing chain, the calibration files, the geolocation model and the product formats are verified against flight data in the same period, and the payload team that has prepared them in advance, with simulated data of the kind this book's scripts generate, commissions faster.

## Summary

EOSAT-1's payload commissioning runs four cards in about 3.17 hours of active console time over several days: COM-009 powers the payload with the platform already proven, COM-010 cools the focal plane after an outgassing period of two to four weeks and records the cooler margin and cool-down curve as baselines, COM-012 tests the whole chain with a first light whose 0.05° capture gate places the image within 447.7 m of prediction, and COM-011 calibrates dark, flat field and linearity. Two of COM-011's acceptance limits need tightening (Chapter 10's findings on the dark limit and desert saturation). On-orbit SNR is measured best with an adjacent-difference estimator, unbiased to within 0.3 % on a synthetic ocean scene, while the 300 m aggregate SNR cannot be verified on ocean at all, because the ocean's own texture dominates, and must be checked on dark and lamp frames. After calibrating the static misalignment with 20 GCP images the geolocation residual is 66.0 m (1.98 GSD), 90 % of it pointing control, when lines are projected with the commanded attitude; projected with the telemetered attitude estimate it falls to the 33.7 m (1.01 GSD) of Chapter 2. A monthly lunar trend with 1 % repeatability reveals 0.5 % per year after 31 months. The hand-over gives operations a readiness-and-limits table, imaging rules with their reasons (thermal limit binding at 30 minutes per orbit, two activities per orbit, one image per good pass), a correction to the manual's attitude constraint (P1-DR-17) and a new FDIR rule for loss of focal-plane regulation that protects the data before the hardware.

## Problems

**14.1** **First-light criteria.** Write five acceptance criteria for first light that a console operator without payload training can check, and state the search window for the target on the quick-look image if the capture gate is 0.05° (3σ) and launch may have left a 0.10° misalignment.

**14.2** **SNR estimator bias.** Explain why the window standard deviation underestimates SNR on ocean scenes, and give its bias at 560 nm and that of the adjacent-difference estimator in Worked Example 14.2. What fraction of the √81 law does the 300 m aggregate reach at 560 nm, and why?

**14.3** **Outgassing period.** Argue how long EOSAT-1 should outgas before COM-010, using the commissioning order of O1 Ch. 15 and the contamination arguments of Chapter 12. What would you do if the first lunar views showed a blue-heavy throughput loss?

**14.4** **FDIR thresholds.** Give the numerical thresholds of the loss-of-regulation rule of §14.4.3 at the default setpoint, including the readiness band, the hysteresis and the cold-side loss-of-control limit.

**14.5** **Lunar trend.** With monthly lunar views of 1 % repeatability, what is the slope uncertainty after one year, and after how many months is a 0.5 % per year degradation detected at 2σ?

**14.6** **Fewer GCP images.** Repeat Worked Example 14.3 with only five commissioning images. What is the residual bias and the total geolocation residual in metres and GSD?

**14.7** **Activities per orbit.** How many 660 s imaging activities fit within the 30-minute-per-orbit thermal limit, and how many minutes do they use?

**14.8** **Cooler energy.** What daily cooler energy do ten imaging activities cost at the configured 15 W, and with the 4.81 W physical cooler of Chapter 12?

### Answers

**14.1** Criteria (model answer): FINE_POINT reached and total pointing error below 0.05° before the capture; store increase of 1.0–4.0 MB; CRC-32 match on the ground; all four bands present and not blank; the target visible on the quick-look within the search window. Search window 447.7 + 895.4 = 1343.1 m, about 40 pixels from the predicted position.

**14.2** E1 bias −3.0 %, E2 bias +0.3 %; the aggregate reaches 0.401 of the √81 law because the ocean texture, correlated over several pixels, dominates the variance of 9 × 9 means.

**14.3** Open answer; the platform commissioning before COM-010 gives two to four weeks, and a blue-heavy loss in the first lunar views calls for a decontamination bake-out (`TCS_DECONTAMINATION_START`, +50 °C at the FPA node) followed by a repeat view to confirm a partial recovery.

**14.4** Readiness band −16 to −10 °C; imaging limit −3 °C; 60 s hysteresis; loss of control below −22.5 °C.

**14.5** 1.003 % per year after one year; 31 months.

**14.6** Residual bias 28.7 m; RSS 70.5 m, 2.11 GSD.

**14.7** Two activities, 22.0 minutes.

**14.8** 27.5 Wh at 15 W; 8.8 Wh at 4.81 W.

*[Source: `ch14_problems.py`]*

---

## Sources cited in this chapter

KOHM2004, BOUVET2019, ECSS-E-ST-70, HAWKEYE, SEADAS, MARKHAM2014, GASCON2017 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S2, *Spacecraft Thermal Control*. EOSAT-1 configuration files and simulator models are cited where used.

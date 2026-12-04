# Chapter 9 — Microwave Radiometry

> **Recommended background.** Chapter 2 of this book (noise temperature, the Friis cascade and kTB) and Chapter 3 (antenna gain, beamwidth and effective area). ITU-R Recommendation RS.515 (bands for passive remote sensing) and RS.2017 (performance and interference criteria), both free from the ITU. The TROPICS overview paper by Blackwell and colleagues on the NASA Technical Reports Server is the small-satellite case study used throughout.

A microwave radiometer is a receiver with nothing to receive except noise. Every object above absolute zero emits thermal radiation, and at microwave frequencies the power it emits in a bandwidth is proportional to its temperature. The ocean surface, a layer of oxygen at 10 km altitude and the water vapour in a tropical storm each radiate in this way, and a radiometer pointed at them measures that power and turns it into a temperature. The engineering problem is that the signal is noise, it is usually a small fraction of the receiver's own noise, and the receiver's gain drifts by more than the signal changes. Everything in this chapter follows from those three facts.

Chapters 6 to 8 dealt with signals somebody else transmits on purpose. This chapter opens Part III of the book, in which the spacecraft senses the Earth with radio waves the Earth itself provides (radiometry, this chapter), that a navigation system provides (Chapters 10 and 11), or that the spacecraft transmits (Chapters 12 and 13). Radiometry comes first because it is the simplest of these physically and the most demanding in calibration. Chapter 14 returns to radiometer calibration as part of the verification campaign.

EOSAT-1 carries no radiometer. The worked examples size a what-if 183 GHz humidity channel on the EOSAT-1 bus and orbit, using the same 513 km sun-synchronous orbit, the same attitude and the same reaction wheels. Nothing in the what-if changes the EOSAT-1 baseline or the EOSAT-1/AIS variant; its inputs are labelled as assumptions in `analysis/NUMBERS_ch09.md`.

## Learning objectives

By the end of this chapter, you will be able to:

1. Relate brightness temperature to received power through the Rayleigh–Jeans approximation, and state where that approximation fails.
2. Derive the radiometer equation for total-power and Dicke radiometers and compute NEΔT, including the effect of gain fluctuations.
3. Design a two-point calibration using cold space and a warm target or noise diode, and build its error budget.
4. Choose frequency bands from ITU-R RS.515 for a geophysical variable and apply the RS.2017 interference criteria.
5. Size a cross-track scanning radiometer on a small satellite for footprint, swath, scan rate and integration time.

---

## 9.1 Thermal emission and brightness temperature

### 9.1.1 Planck's law and its microwave limit

A blackbody at physical temperature $T$ emits a spectral radiance given by Planck's law. Expressed per unit frequency,

$$B_f(T) = \frac{2hf^3}{c^2}\,\frac{1}{e^{hf/kT}-1}$$

where $h$ is Planck's constant, $k$ Boltzmann's constant and $c$ the speed of light. When $hf \ll kT$ the exponential can be expanded to first order, $e^{hf/kT}-1 \approx hf/kT$, and the radiance becomes

$$B_f(T) \approx \frac{2kTf^2}{c^2} = \frac{2kT}{\lambda^2}$$

This is the Rayleigh–Jeans law. It is linear in temperature, which is what makes microwave radiometry convenient: radiance and temperature are interchangeable, and engineers describe both the scene and the receiver in kelvin.

The quantity $hf/k$ sets how good the approximation is. At 183.31 GHz, the centre of the water-vapour line used for humidity sounding, $hf/k$ = 8.80 K. For a 290 K scene the ratio $hf/kT$ is 0.03, so the approximation is close; the exact Planck radiance of a 290 K blackbody, converted back to a temperature with the Rayleigh–Jeans formula, is 285.62 K. The 4.38 K difference agrees with the first-order correction $hf/2k$ = 4.40 K. A radiometer calibrated with Rayleigh–Jeans brightness throughout is internally consistent, because the offset is almost the same at every scene temperature; the error appears when a physical temperature (a warm load measured with a thermistor, the cosmic background) is used as if it were a Rayleigh–Jeans brightness. Section 9.3 shows the size of that error for the cold-space view.

### 9.1.2 Brightness temperature of real surfaces

Real surfaces are not blackbodies. The **brightness temperature** $T_B$ of a surface is defined as the temperature of a blackbody that would produce the same radiance in the Rayleigh–Jeans sense. For a surface of emissivity $e$ at physical temperature $T$,

$$T_B = e\,T$$

with $0 \le e \le 1$. Emissivity depends on frequency, polarisation, viewing angle and the dielectric properties of the surface. Calm sea water at L-band and microwave frequencies has an emissivity near 0.4–0.5 at nadir, so a 290 K ocean looks like a scene of about 130 K, while dry land has emissivities above 0.9 and looks almost as warm as it is. This contrast is what allows a radiometer to see soil moisture (wet soil is less emissive than dry soil) and ocean salinity (dissolved salt changes the dielectric constant at 1.4 GHz). It also makes coastlines difficult: a footprint that is half land and half sea has a brightness temperature that belongs to neither.

The atmosphere both absorbs and emits. A layer with absorption coefficient $\kappa(z)$ and temperature $T(z)$ contributes $\kappa T\,e^{-\tau}$ per unit height to the brightness seen from above, where $\tau$ is the optical depth between the layer and the satellite. The upwelling brightness at the top of the atmosphere is therefore

$$T_B = e\,T_s\,e^{-\tau_0} + \int_0^\infty \kappa(z)\,T(z)\,e^{-\tau(z,\infty)}\,dz + (\mathrm{reflected\ downwelling\ term})$$

where $T_s$ is the surface temperature and $\tau_0$ the total optical depth. The integrand $\kappa(z)\,e^{-\tau(z,\infty)}$ is the **weighting function**: it says from which heights a channel's brightness comes. Near the centre of a strong absorption line the atmosphere is opaque and the weighting function peaks high up; moving away from the line centre, the atmosphere becomes more transparent and the peak moves down. Sounding works by placing several channels at different distances from a line and reading the temperature or humidity at different heights from them.

*[Source: STAELIN2003, lecture notes on radiative transfer (further reading; CC BY-NC-SA, paraphrased only)]*

### 9.1.3 How much power is a kelvin?

The noise power a matched receiver collects from a scene of brightness $T_A$ in a bandwidth $B$ is $P = kT_AB$, the same kTB as in Chapter 2. One kelvin in a 2 GHz channel is

$$P = kB \times 1\ \mathrm{K} = 2.76 \times 10^{-14}\ \mathrm{W} = -105.6\ \mathrm{dBm}$$

For comparison, the AIS horizon signal of Chapter 2 arrived at −110.0 dBm. A radiometer measuring a 0.2 K change is therefore detecting a power change about 7 dB below 1 K, superimposed on a receiver noise of a few thousand kelvin. No carrier, preamble or code helps; the only processing gain available is averaging.

---

## 9.2 The radiometer equation

### 9.2.1 Total-power radiometer

The simplest radiometer is a total-power receiver: antenna, low-noise amplifier or mixer, band-pass filter of bandwidth $B$, square-law detector and integrator of time constant $\tau$. The detector output is proportional to the total noise power at its input, which corresponds to the system temperature

$$T_{sys} = T_A + T_{rec}$$

where $T_{rec}$ is the receiver noise temperature referred to the antenna terminals by the cascade formula of Chapter 2.

The output fluctuates because the input is random. A band-limited noise signal of bandwidth $B$ observed for a time $\tau$ contains about $B\tau$ independent samples of its complex envelope (or $2B\tau$ real samples at the Nyquist rate). Each squared sample has a standard deviation equal to its mean (for a Gaussian process, the square of a sample follows a chi-squared distribution with relative standard deviation one per complex sample). Averaging $B\tau$ independent samples reduces the relative fluctuation to $1/\sqrt{B\tau}$. The smallest change in $T_{sys}$ that can be detected, the **noise-equivalent differential temperature**, is therefore

$$\Delta T_{min} = \mathrm{NE}\Delta T = \frac{T_{sys}}{\sqrt{B\tau}}$$

This is the radiometer equation for an ideal total-power receiver with a rectangular bandpass and an ideal integrator. Non-rectangular filters and real integrators change the constant by factors close to one; the published figure for an instrument includes them.

The equation was checked numerically in `analysis/ch09_radiometer.py`. The script generated 4000 trials of 4000 real Gaussian samples each ($B\tau$ = 2000), squared and averaged them, and measured the relative standard deviation of the result: 0.022351 against the theoretical $1/\sqrt{2000}$ = 0.022361. The radiometer equation is a statement about counting independent samples, and the simulation confirms the count.

Three consequences shape every radiometer design.

1. Sensitivity improves only as the square root of bandwidth and integration time. Doubling either reduces NEΔT by a factor of 0.707.
2. The receiver noise appears in the numerator. A radiometer with $T_{rec}$ = 1500 K looking at a 250 K scene has $T_{sys}$ = 1750 K; halving $T_{rec}$ is worth as much as quadrupling the integration time.
3. The scene temperature also appears in the numerator. A warm scene is measured with slightly worse absolute precision than a cold one.

### 9.2.2 Gain fluctuations

The radiometer equation assumes the receiver gain $G$ is constant. It is not. Amplifier gain varies with temperature, supply voltage and age, typically with a spectrum that rises at low frequency (1/f behaviour). A fractional gain change $\Delta G/G$ produces an output change indistinguishable from a change of $T_{sys}\,\Delta G/G$ in the scene. Because the gain fluctuation and the noise fluctuation are independent, they add in quadrature:

$$\mathrm{NE}\Delta T = T_{sys}\sqrt{\frac{1}{B\tau} + \left(\frac{\Delta G}{G}\right)^2}$$

The second term does not average down with $\tau$. For the 183 GHz what-if of Section 9.8, with $T_{sys}$ = 1500 K, $B$ = 2 GHz and $\tau$ = 28.9 ms, the noise term alone gives 0.197 K. A gain stability of $10^{-3}$ over the measurement interval would add $1500 \times 10^{-3}$ = 1.5 K and make the total 1.51 K, seven times worse. The two terms are equal when

$$\frac{\Delta G}{G} = \frac{1}{\sqrt{B\tau}} = 1.3 \times 10^{-4}$$

At $\Delta G/G = 10^{-4}$ the total is 0.248 K. The floor this sets appears as the dashed curve of the NEΔT plot in Section 9.8.4: below about 50 ms of integration the noise term dominates; beyond it the radiometer stops improving no matter how long it integrates.

No uncooled amplifier holds its gain to $10^{-4}$ for minutes. The practical answer is to calibrate often enough that the gain cannot drift appreciably between calibrations, which is why every spaceborne radiometer views a cold reference and a warm reference at least once per scan.

### 9.2.3 The Dicke radiometer

R. H. Dicke's 1946 solution was to switch the receiver input rapidly between the antenna and a reference load of known temperature $T_{ref}$ and to synchronously detect the difference. If the switching period is short compared with the gain-fluctuation timescale, gain changes multiply both halves almost equally and cancel in the difference. The price is that the antenna is observed only half the time, and the difference of two noisy measurements has twice the variance. For a balanced Dicke radiometer ($T_A \approx T_{ref}$),

$$\mathrm{NE}\Delta T_{Dicke} = \frac{2\,T_{sys}}{\sqrt{B\tau}}$$

twice the ideal total-power figure. For the what-if channel this is 0.395 K against 0.197 K. The Dicke design wins when the gain term of the total-power receiver would exceed the factor-of-two penalty. Problem 9.2 asks for the crossover for one set of numbers.

When the scene and the reference differ, the residual gain sensitivity is proportional to $T_A - T_{ref}$. Noise-injection radiometers add a variable amount of calibrated noise to the antenna arm to keep the two arms balanced, and read the scene from the injected noise. Aperture-synthesis radiometers at L-band use the same principle across many antenna pairs.

### 9.2.4 Noise diodes and frequent calibration

Modern small-satellite radiometers mostly use total-power receivers calibrated very frequently. The TROPICS radiometers, for example, are total-power instruments: a rotating reflector sweeps across the Earth, views cold space once per revolution, about every two seconds, and a noise diode is switched on and off against the cold-sky view to give a second calibration point [BLACKWELL2018]. The noise diode is a solid-state source of excess noise coupled into the receiver ahead of the first amplifier through a directional coupler. Its output is stable over the seconds between calibrations but drifts over weeks, so its effective brightness is tracked against a scene of known brightness or against another calibrated instrument. The TEMPEST-D team used intercalibration with the GMI and MHS radiometers for this purpose on its 6U millimetre-wave sounder [REISING2019].

*[Source: BLACKWELL2018, Sections 2–3; REISING2019]*

---

## 9.3 Calibration: cold space, warm targets and noise diodes

### 9.3.1 The two-point calibration

A square-law radiometer has an output $V$ (voltage or counts) linear in input temperature:

$$V = G\,(T_A + T_{rec}) + V_0$$

Two unknowns ($G$ and the combined offset $G\,T_{rec} + V_0$) need two references. If the radiometer views a cold target of brightness $T_c$ and gives $V_c$, then a hot target of brightness $T_h$ and gives $V_h$, the scene brightness for an output $V_s$ is

$$T_s = T_c + (T_h - T_c)\,\frac{V_s - V_c}{V_h - V_c}$$

Written as a weighted combination of the two references,

$$T_s = w_c\,T_c + w_h\,T_h + (\mathrm{measured\ ratio\ term}), \qquad w_c = \frac{T_h - T_s}{T_h - T_c}, \quad w_h = \frac{T_s - T_c}{T_h - T_c}$$

an error $\delta T_c$ in the assumed cold brightness propagates to the scene multiplied by $w_c$, and an error $\delta T_h$ in the hot brightness multiplied by $w_h$. At the cold point only the cold error matters; at the hot point only the hot error; between them both contribute in proportion to proximity. A scene warmer than the hot reference has a negative cold weight (extrapolation), and errors grow.

### 9.3.2 Cold space

The cosmic microwave background has a physical temperature of 2.725 K, and cold space is the natural cold reference for an Earth-orbiting radiometer. The Planck correction of Section 9.1 matters here. Converted to a Rayleigh–Jeans brightness, the background is 2.69 K at 1.4 GHz and 2.19 K at 23.8 GHz, but only 0.36 K at 183.31 GHz. Using 2.725 K as the cold brightness at 183 GHz would bias a 250 K scene by 0.40 K, more than twice the what-if channel's NEΔT.

The cold view must also be clean. The reflector or feed must see only sky during the cold measurement; any spillover onto the spacecraft body, solar arrays or the Earth limb adds warm brightness. A 0.1 % spillover onto a 250 K Earth limb adds 0.25 K. Designers model the cold-view pattern, correct for the predicted contamination and carry the residual in the budget.

### 9.3.3 Warm targets and noise diodes

Large radiometers carry an internal blackbody target, a block of absorbing material whose physical temperature is measured with several thermistors, as the hot reference. Its accuracy depends on the temperature gradients across it and the reflectivity of its surface; a few tenths of a kelvin is typical. A CubeSat rarely has room for a blackbody target that fills a reflector's beam, so the noise diode replaces it. The hot reference then becomes "cold sky plus diode", $T_h = T_c + T_{ND}$, where $T_{ND}$ is the diode's excess brightness referred to the antenna reference plane. If the diode is coupled through a 20 dB directional coupler and must add 300 K at the reference plane, the diode itself must have an excess noise ratio of 20.15 dB (Problem 9.5).

### 9.3.4 Nonlinearity and antenna-pattern correction

Two further error sources sit outside the two-point calibration. A real detector is slightly nonlinear; a quadratic term in the transfer function produces errors that vanish at both calibration points and peak between them. It is characterised on the ground in thermal vacuum by viewing a variable-temperature target and fitting a correction, and Chapter 14 describes the test. The antenna also collects some of its power from outside the main beam. The **main-beam efficiency** $\eta_{MB}$ is the fraction of the antenna's power pattern inside the main lobe; the measured antenna temperature is

$$T_A = \eta_{MB}\,T_{MB} + (1-\eta_{MB})\,T_{SL}$$

where $T_{MB}$ is the average brightness in the main beam and $T_{SL}$ the average in the sidelobes. Inverting it to recover $T_{MB}$ needs a model of $T_{SL}$, and the uncertainty in that model enters the budget. Near coastlines the sidelobes see land when the main beam sees sea: with a land–ocean contrast of 130 K, keeping the contamination below 1 K requires that less than 0.77 % of the power pattern fall on land (Problem 9.3).

**Worked Example 9.3 — Calibration error budget for the 183 GHz what-if channel.**

*Inputs.* Cold reference: cold sky, Rayleigh–Jeans brightness 0.36 K at 183.31 GHz (computed). Hot reference: cold sky plus a noise diode of 300 K excess at the reference plane, so $T_h$ = 300.36 K [ASSUMPTION]. Error terms, each one standard deviation and each an assumption chosen as typical of a CubeSat sounder and stated in `analysis/NUMBERS_ch09.md`: cold-view residual after spillover correction 0.25 K; diode drift between intercalibrations 0.2 % of 300 K = 0.60 K; residual quadratic nonlinearity peaking at 0.30 K mid-scale; antenna-pattern correction residual 0.30 K; calibration-count noise 0.197/$\sqrt{32}$ K from averaging 32 calibration samples. Scene: 250 K, typical of an upper-tropospheric humidity channel over the tropics.

*Method.* Propagate each error to the scene with the weights of Section 9.3.1 and combine by root-sum-square, in `analysis/ch09_calibration_rfi.py`.

*Result.* At $T_s$ = 250 K the cold weight is 0.168 and the hot weight 0.832. The contributions are listed in Table 9.1.

**Table 9.1** — Calibration error budget at a 250 K scene, 183 GHz what-if channel (one standard deviation).

| Term | Error at the reference (K) | Weight at 250 K | Contribution (K) |
|---|---|---|---|
| Cold-view residual | 0.25 | 0.168 | 0.042 |
| Noise-diode drift | 0.60 | 0.832 | 0.499 |
| Nonlinearity (residual) | 0.30 peak | 4x(1−x) = 0.559 | 0.168 |
| Antenna-pattern correction | 0.30 | 1 | 0.300 |
| Calibration-count noise | 0.035 | combined | 0.030 |
| **Root-sum-square** | | | **0.61** |

*[Source: inputs are assumptions; method after BLACKWELL2018 Section 3]*

*Sanity check.* Two limiting cases follow from the weights: at $T_s = T_c$ the diode term vanishes and the cold term equals its full 0.25 K; at $T_s = T_h$ the cold term vanishes and the diode term is its full 0.60 K. The script confirms both. The total of 0.61 K sits below the 1.0 K calibration accuracy that TROPICS specifies for its G-band channels [BLACKWELL2018, Table 2], which is the order expected. The what-if figure is an allocation built from assumed terms, while the TROPICS value is a specification that carries margin. Figure 9.1 shows the error growing towards warm scenes, where the diode term dominates. The budget says where the effort should go: diode stability and its in-orbit tracking, then the antenna pattern. Improving the cold view would gain almost nothing at 250 K.

![Figure 9.1](figures/out/fig_P2_9_1_calibration.png)

**Figure 9.1** — Two-point calibration of the 183 GHz what-if channel. Left: the linear transfer function through the cold-sky point (0.36 K) and the cold-sky-plus-diode point (300.36 K); counts are illustrative. Right: root-sum-square calibration error versus scene brightness from the budget of Table 9.1; the dashed line marks the 250 K design scene. Computed by `analysis/ch09_calibration_rfi.py`.

---

## 9.4 Antennas, beam efficiency and footprints

A radiometer's spatial resolution is set by its antenna beam. For a reflector of diameter $D$ with the usual tapered illumination, the half-power beamwidth is approximately

$$\theta_{3\,dB} \approx 70\,\frac{\lambda}{D}\ \mathrm{degrees}$$

(between the uniform-aperture value of about 58 λ/D and heavily tapered values above 70 λ/D). Taper is chosen deliberately: lower edge illumination reduces sidelobes and spillover, raising main-beam efficiency at the cost of a slightly wider beam. Radiometers favour high beam efficiency, typically above 90 %, over the last few tenths of a degree of resolution, because a sidelobe that sees land or cold space biases every measurement.

The footprint at nadir from altitude $h$ is

$$d_{nadir} = 2h\tan\frac{\theta_{3\,dB}}{2}$$

and off nadir it grows along the line of sight with slant range and, across the scan, with the secant of the incidence angle.

Frequency and aperture trade against each other directly. A 4 cm reflector, about the largest that sits comfortably beside other payloads on a 6U face, gives a 2.86° beam at 183.31 GHz (λ = 1.635 mm) and a 25.6 km nadir footprint from 513 km. The same reflector at 23.8 GHz would give a 22° beam and a footprint near 200 km, useless for weather. Sounding at 183 GHz suits small satellites because the wavelength is short enough that a few centimetres of aperture give tens of kilometres of resolution. Imaging soil moisture at 1.4 GHz to tens of kilometres needs an aperture of several metres, which is why that application uses large deployable antennas or aperture synthesis.

As a check on the beamwidth rule, the TROPICS G-band beam is 1.5° down-track [BLACKWELL2018, Table 2]. With the same 70 λ/D rule this corresponds to an aperture of 76 mm. The paper does not give the reflector diameter, so the comparison only shows that a 1.5° beam at 183 GHz needs a reflector of the order of a few centimetres, consistent with a 3U spacecraft.

---

## 9.5 Bands and what they sense

The choice of frequency is a choice of what the radiometer sees. Figure 9.2 sets the passive bands for which ITU-R RS.2017 gives protection criteria against the absorption features that make them useful. ITU-R RS.515 is the companion recommendation that lists the bands and bandwidths in use by passive sensors and the variables measured in each [ITU-RS515].

![Figure 9.2](figures/out/fig_P2_9_2_passive_bands.png)

**Figure 9.2** — Passive-sensing bands of ITU-R RS.2017 Table 2 (bars) and the absorption lines that determine their use (dashed). Narrow bands are drawn widened so that they are visible. The figure is schematic: it shows where the bands sit and does not draw an opacity spectrum. Drawn by `figures/scripts/fig_P2_9_2_passive_bands.py`.

*[Source: ITU-RS2017, Table 2; line frequencies are standard spectroscopic values]*

The bands fall into three groups.

- **Window channels** (1.4, 10.6, 18.7, 31.5, 89 and 166 GHz and others) sit where the clear atmosphere is fairly transparent. They see the surface and whatever lies between: soil moisture and ocean salinity at 1.4 GHz, sea-surface temperature and wind near 6–10 GHz, cloud liquid water and precipitation at 31.5 and 89 GHz, ice scattering at 89 and 166 GHz.
- **Water-vapour channels** around the weak line at 22.235 GHz measure the total column of water vapour over the ocean. Channels around the strong line at 183.31 GHz sound humidity at different heights: TROPICS places three channels at 184.41, 186.51 and 190.31 GHz, about 1.1, 3.2 and 7.0 GHz from the line centre, so that their weighting functions peak at progressively lower altitudes [BLACKWELL2018, Table 2].
- **Oxygen channels** in the 50–60 GHz complex and at the 118.75 GHz line sound temperature, because oxygen is well mixed and its emission depends almost only on temperature and pressure. TROPICS uses seven channels between 114.50 and 118.58 GHz for its temperature profiles.

Several of these bands are allocated to the Earth exploration-satellite service (passive) on a primary basis, and in some of them footnote 5.340 of the Radio Regulations prohibits all emissions, including the 1400–1427 MHz, 23.6–24 GHz and 86–92 GHz bands [ITU-RR2024]. The protection exists because the absorption lines sit at fixed frequencies and a sensor has nowhere else to measure. L2, *Space Sustainability*, discusses passive bands as a shared resource; this chapter treats them as a design constraint.

---

## 9.6 Radio-frequency interference and its protection criteria

A radiometer cannot tell man-made emission from natural emission. A transmitter inside or near a passive band adds power the radiometer interprets as a warmer scene, and because the signal is integrated with everything else it often goes unrecognised. RFI is the main threat to L-band and C-band radiometry and an increasing one at higher frequencies.

ITU-R RS.2017 sets the criteria for protecting passive sensors. Its logic is simple. The smallest discernible power change of a radiometer is

$$\Delta P = k\,\Delta T_e\,B$$

where $\Delta T_e$ is the required radiometric resolution and $B$ the reference bandwidth. The permissible interference level is set at 20 % of $\Delta P$, and it may be exceeded only in a small percentage of the sensor's viewing area or measurement time: 0.01 % for most nadir and conical-scanning sensors (measured over a 2 000 000 km² area), 0.1 % for some bands (over 10 000 000 km²), and 1 % of 24 hours for limb sounders [ITU-RS2017].

*[Source: ITU-RS2017, recommends and Tables 1–2]*

Table 9.2 reproduces the logic for the bands of Figure 9.2. The script `analysis/ch09_calibration_rfi.py` computes $10\log_{10}(0.2\,k\,\Delta T_e\,B)$ from the published resolution and reference bandwidth and compares it with the published threshold; the largest difference is 0.42 dB, which is the rounding of the published values to whole decibels.

**Table 9.2** — RS.2017 interference thresholds recomputed from $0.2\,k\,\Delta T_e\,B$.

| Band | Reference bandwidth (MHz) | $\Delta T_e$ (K) | Computed threshold (dBW) | Published (dBW) | Exceedance (%) |
|---|---|---|---|---|---|
| 1.370–1.427 GHz | 27 | 0.05 | −174.3 | −174 | 0.1 |
| 23.6–24 GHz | 200 | 0.05 | −165.6 | −166 | 0.01 |
| 31.3–31.8 GHz | 200 | 0.05 | −165.6 | −166 | 0.01 |
| 50.2–50.4 GHz | 200 | 0.05 | −165.6 | −166 | 0.01 |
| 52.6–59.3 GHz | 100 | 0.05 | −168.6 | −169 | 0.01 |
| 86–92 GHz | 100 | 0.05 | −168.6 | −169 | 0.01 |
| 164–167 GHz, nadir | 200 | 0.1 | −162.6 | −163 | 0.01 |
| 174.8–191.8 GHz, nadir | 200 | 0.1 | −162.6 | −163 | 0.01 |
| 174.8–191.8 GHz, limb | 10 | 0.005 | −188.6 | −189 | 1 |

*[Source: ITU-RS2017, Table 2 (published values); computed column by `analysis/ch09_calibration_rfi.py`]*

At 183 GHz the −163 dBW threshold in 200 MHz corresponds to a brightness change of 0.018 K, a fifth of the 0.1 K resolution, as intended. RS.2017 sets a regulatory protection level for sharing studies and says nothing about how good an instrument must be; the what-if channel's own NEΔT of 0.2 K is coarser than the 0.1 K resolution assumed in RS.2017 for this band.

The engineering defences against RFI are spectral and temporal. A radiometer that splits its band into sub-bands, samples fast enough to see pulsed interference, and records higher statistical moments of the signal (kurtosis departs from the Gaussian value of 3 when a coherent signal is present) can flag and excise contaminated samples. These techniques are now standard at L-band and are migrating upward. A small satellite that also transmits must check its own emissions too: harmonics and spurious products of the TT&C transmitters must stay out of the radiometer's bands, using the spur search of Chapter 4. The EOSAT-1 transmitters at 437.5 MHz and 2200 MHz (`subsystems/ttc.yaml`) have no low-order harmonic in the 183 GHz band, but a spacecraft with an X-band downlink near a passive band would need that check at design time.

---

## 9.7 Small-satellite radiometers: TROPICS and TEMPEST-D

Two NASA missions showed that a CubeSat can carry a science-quality microwave sounder.

**TROPICS** (Time-Resolved Observations of Precipitation structure and storm Intensity with a Constellation of Smallsats) uses 3U CubeSats, six in the baseline constellation, two in each of three orbital planes inclined at about 30°, to revisit tropical storms with a median interval of about an hour [BLACKWELL2018]. Each spacecraft carries a radiometer with twelve channels: one window channel at 91.655 GHz, seven oxygen channels near 118.75 GHz and four channels in the G band at 183–205 GHz. The receivers are total-power radiometers, a W-band unit for the lower eight channels and a G-band unit for the upper four. A rotating offset parabolic reflector with two feed horns spins about the velocity vector and scans the Earth cross-track while integrating, collecting 81 footprints per scan. The published sensitivities are 0.6–1.0 K and the calibration accuracies 1.0–2.0 K, with nadir footprints from 27.7 km at 90 GHz to 15.6 km at 205 GHz.

*[Source: BLACKWELL2018, Tables 2–3 and Section 2]*

**TEMPEST-D** (Temporal Experiment for Storms and Tropical Systems Demonstration) flew a five-channel millimetre-wave radiometer from 87 to 181 GHz on a 6U CubeSat. Its team reported science-quality observations, verified by intercalibration with the GMI radiometer on the Global Precipitation Measurement core satellite and with the MHS sounders on operational weather satellites [REISING2019].

*[Source: REISING2019]*

These missions move radiometry from single large satellites towards constellations. A single large sounder on a sun-synchronous satellite sees a given tropical storm twice a day; six CubeSats in low-inclination planes see it every hour. Each CubeSat instrument is less sensitive and less accurate than its large counterpart, and intercalibration against the large instruments is what turns the constellation into a coherent climate and weather record. The systems-engineering choice is between revisit and per-instrument quality, and the answer depends on the phenomenon: storm intensification happens over hours, which favours revisit.

---

## 9.8 What-if: a 183 GHz humidity sounder on the EOSAT-1 bus

Could the EOSAT-1 bus carry a one-channel humidity sounder in addition to its imager? The question exercises every section of this chapter. The inputs below are assumptions for the what-if; EOSAT-1 itself is unchanged.

### 9.8.1 Accommodation

A cross-track scanner spins its reflector about the velocity vector. On EOSAT-1 the velocity direction is body +X (the thruster on the −X face fires along +X, prograde, in the nominal nadir attitude; `geometry.yaml`), and nadir is −Z. The −Z face measures 100 × 226 mm and already carries the imager aperture and radiator. A 4 cm reflector with its motor fits beside the imager, but the scan sector must avoid the imager baffle and the wings on ±Y, and the cold-sky view (once per revolution, looking away from Earth) must not see the solar arrays. These are geometry checks of the kind Chapter 3 performed for the AIS monopoles.

The rotating reflector carries angular momentum that the attitude control system must absorb. With an assumed rotor inertia of $5 \times 10^{-5}$ kg m² spinning at 16.5 rpm (the scan rate found below), the stored momentum is $8.6 \times 10^{-5}$ N m s. The EOSAT-1 reaction wheels each store 0.030 N m s at their 5500 rpm limit (`subsystems/aocs.yaml`: rotor inertia $5.2 \times 10^{-5}$ kg m²), so the scanner uses 0.29 % of one wheel's capacity. The scanner would still be spun up slowly and balanced dynamically, because an imbalance torque at the scan frequency disturbs the imager's pointing; S4, *Attitude Determination and Control*, treats this jitter budget.

### 9.8.2 Footprint and swath

**Worked Example 9.2 — Footprint and swath of a 4 cm, 183 GHz scanner at 513 km.**

*Inputs.* Altitude 513.0 km and Earth radius 6371.0 km (`orbit.yaml`); reflector diameter 4 cm [ASSUMPTION]; centre frequency 183.31 GHz; beamwidth rule 70 λ/D degrees; scan half-angle ±45° from nadir [ASSUMPTION].

*Method.* Beamwidth from the aperture rule; nadir footprint from $2h\tan(\theta/2)$; swath edge from spherical geometry, with incidence angle $\theta_i$ at the edge given by $\sin\theta_i = \frac{R_E + h}{R_E}\sin\theta_s$ for scan angle $\theta_s$, and ground half-swath $R_E(\theta_i - \theta_s)$ in radians.

*Result.* Beamwidth 2.86°; nadir footprint 25.6 km. At the ±45° edge the incidence angle is 49.8°, the slant range 757 km and the ground swath 1072 km. The edge footprint grows to 37.8 km along track (slant range × beamwidth) and 58.6 km across track (divided further by the cosine of the incidence angle).

*Sanity check.* The 25.6 km nadir footprint lies between the TROPICS G-band nadir footprints (16.1 km at 183 GHz with a 1.5° beam) and its W-band footprint (27.7 km at 90 GHz with a 2.8° beam) [BLACKWELL2018, Table 3], as expected for a beam of 2.86°. The flat-Earth swath $2h\tan 45°$ = 1026 km is 4 % smaller than the spherical result, the right sign because Earth curvature lengthens the ground distance at a given scan angle.

### 9.8.3 Scan rate and integration time

For contiguous coverage along track, the sub-satellite point must advance by no more than one footprint per scan. The ground speed of the sub-satellite point for a circular orbit over a non-rotating Earth is

$$v_g = v\,\frac{R_E}{R_E + h}$$

With the orbital speed of 7.616 km/s from the EOSAT-1 mean motion (15.24 rev/day; semi-major axis 6871.9 km), $v_g$ = 7.048 km/s. The scan period is then

$$T_{scan} = \frac{d_{nadir}}{v_g} = \frac{25.6\ \mathrm{km}}{7.048\ \mathrm{km/s}} = 3.64\ \mathrm{s}$$

or 16.5 rpm. If the samples across the scan are spaced one beamwidth apart, each sample integrates for the time the beam takes to sweep its own width:

$$\tau = T_{scan}\,\frac{\theta_{3\,dB}}{360°} = 28.9\ \mathrm{ms}$$

About 31 such samples fill the ±45° sector. Most instruments oversample, spacing samples at a fraction of the beamwidth and integrating for correspondingly less time; the radiometric information is the same once the samples are combined, but the per-sample NEΔT reported by the instrument is worse.

### 9.8.4 Sensitivity

**Worked Example 9.1 — NEΔT of the 183 GHz what-if channel.**

*Inputs.* System temperature 1500 K and bandwidth 2 GHz [ASSUMPTION, plan WE9.1; the bandwidth matches the TROPICS G-band channels]; integration time 28.9 ms from Section 9.8.3.

*Method.* Radiometer equation for a total-power receiver, with and without the gain term; Dicke equation for comparison.

*Result.*

$$\mathrm{NE}\Delta T = \frac{1500\ \mathrm{K}}{\sqrt{(2 \times 10^{9}\ \mathrm{Hz})(0.0289\ \mathrm{s})}} = 0.197\ \mathrm{K}$$

Figure 9.3 plots NEΔT against integration time for this channel and for other bandwidths. A Dicke receiver would give 0.395 K. A total-power receiver with $\Delta G/G = 10^{-4}$ between calibrations gives 0.248 K, and with $10^{-3}$ it gives 1.51 K. Calibration once per revolution (every 3.64 s) is therefore required, and the gain must be stable to about $10^{-4}$ over that interval.

*Sanity check against TROPICS.* TROPICS reports 0.9 K for its G-band channels with 2000 MHz bandwidth [BLACKWELL2018, Table 2]. The paper gives the revolution period (about 2 s, from the once-per-revolution calibration) and 81 footprints per scan, but not the integration time or the Earth-viewing sector. Assuming an Earth sector of 120° [ASSUMPTION], the samples are 1.48° apart, close to the 1.5° beamwidth, and each integrates for 8.2 ms. The published 0.9 K then implies $T_{sys} = 0.9\sqrt{(2 \times 10^9)(0.0082)}$ = 3650 K. The comparison says, first, that the what-if's 1500 K is optimistic for an uncooled receiver at 183 GHz unless it has a low-noise amplifier ahead of the mixer; with the TROPICS-implied 3650 K, the what-if channel's NEΔT would be 0.48 K. It also shows that the EOSAT-1 what-if integrates 3.5 times longer per sample than TROPICS because its beam is wider (2.86° against 1.5°) and it scans more slowly: coarser resolution buys sensitivity, at a rate set by the radiometer equation.

![Figure 9.3](figures/out/fig_P2_9_3_nedt.png)

**Figure 9.3** — NEΔT versus integration time for bandwidths of 0.5 to 4 GHz at $T_{sys}$ = 1500 K (solid), and for 2 GHz with a gain stability of $10^{-4}$ (dashed), which flattens beyond about 50 ms. The dot marks the EOSAT-1 what-if channel. Computed by `analysis/ch09_radiometer.py`.

### 9.8.5 Verdict

On the numbers, a single 183 GHz channel fits the EOSAT-1 bus: the aperture fits a face, the scanner's momentum is negligible against the wheels, and sensitivity of 0.2–0.5 K with 25.6 km nadir resolution and a 1072 km swath is useful for humidity. The difficulties are elsewhere. The −Z face is already occupied, the imager's pointing must tolerate the scanner's imbalance, and a single channel cannot sound a profile. A three-channel sounder near the 183 GHz line would need a wider intermediate-frequency chain but the same aperture. The power and data loads are small compared with the imager's (a radiometer sample is a few bytes; 31 samples per 3.64 s scan at 2 bytes each is 17 bytes per second per channel), so the bus resources that limit it are face area and pointing stability. That conclusion is the payload–bus contract of Chapter 1 applied to a different payload class.

---

## 9.9 Verification of a radiometer, in outline

Chapter 14 develops the verification campaign; the radiometer-specific items are listed in Table 9.3 so that the design choices above can be traced to tests.

**Table 9.3** — Radiometer verification items and methods (ECSS terms; NASA equivalents are the same four methods).

| Requirement | Method | How |
|---|---|---|
| NEΔT ≤ allocation per channel | Test | Thermal vacuum, viewing two blackbody targets; standard deviation of repeated samples at each target |
| Calibration accuracy ≤ allocation | Test and analysis | Thermal vacuum with a variable-temperature target swept over the scene range; residuals after two-point calibration give the nonlinearity |
| Gain stability over the calibration interval | Test | Allan-variance measurement of the receiver output on a stable load |
| Main-beam efficiency and pointing | Test | Antenna range measurement of the reflector and feed; analysis for the in-orbit thermal distortion |
| Cold-view contamination | Analysis | Pattern model of the cold-view geometry including spacecraft structure |
| Spectral response | Test | Swept-source measurement of each channel's passband |
| In-orbit calibration | Analysis and demonstration | Intercalibration with a reference radiometer, as TEMPEST-D did with GMI and MHS [REISING2019] |

The thermal-vacuum calibration is the one that matters most. It is performed with blackbody targets whose temperatures are traceable to standards, over the full range of instrument temperatures expected in orbit, so that the dependence of gain, noise-diode output and nonlinearity on instrument temperature can be characterised and corrected.

---

## Summary

A microwave radiometer measures thermal emission, which at these frequencies is proportional to temperature through the Rayleigh–Jeans law; the Planck correction matters for the cold-space reference at millimetre wavelengths (0.36 K brightness at 183 GHz against a 2.725 K physical temperature). Sensitivity follows the radiometer equation, NEΔT = $T_{sys}/\sqrt{B\tau}$, and is limited in practice by gain fluctuations unless the receiver is calibrated faster than its gain drifts; total-power receivers calibrated against cold sky and a noise diode once per scan are now the small-satellite norm. A two-point calibration propagates the errors of its references with weights set by the scene's position between them, so the budget identifies which reference to improve. Frequency selects the geophysical variable and, with aperture, the resolution; the passive bands are fixed by absorption physics and protected by ITU-R RS.2017 at 20 % of the radiometer's discernible power change. The EOSAT-1 what-if shows that a 4 cm, 183 GHz channel fits the bus with 25.6 km resolution, a 1072 km swath and NEΔT of 0.2–0.5 K, limited by face area and pointing stability; its power and data loads are small.

---

## Problems

**9.1** A total-power radiometer has NEΔT = 0.6 K. By what factor does NEΔT change if (a) the bandwidth is doubled, (b) the integration time is doubled, (c) both are doubled? Which is easier to achieve on a cross-track scanner, and why?
*Answer:* (a) 0.707, to 0.42 K; (b) 0.707, to 0.42 K; (c) 0.5, to 0.30 K. Bandwidth is usually limited by the allocated passive band and the weighting function; integration time is limited by the scan geometry, so neither is free.

**9.2** A radiometer has $T_{sys}$ = 800 K, $B$ = 1 GHz and $\tau$ = 10 ms. Its gain stability over the measurement interval is $\Delta G/G = 10^{-3}$. Compare NEΔT for a total-power receiver (with the gain term) and a Dicke receiver.
*Answer:* Total power 0.84 K; Dicke 0.51 K. The Dicke design wins here because the gain term (0.80 K) exceeds the noise term (0.25 K).

**9.3** A coastal footprint sees ocean at 150 K in the main beam while 130 K warmer land lies in the sidelobes. What fraction of the antenna power pattern may fall on land if the contamination is to stay below 1 K? What main-beam efficiency does that imply if all sidelobes see land?
*Answer:* 0.77 %; a main-beam efficiency of at least 99.2 %.

**9.4** Using RS.2017's rule, compute the interference threshold for a nadir sounder at 183 GHz with $\Delta T_e$ = 0.1 K in a 200 MHz reference bandwidth, and the brightness change it corresponds to.
*Answer:* −162.6 dBW (published −163 dBW); 0.018 K.

**9.5** A noise diode is coupled into the receiver through a 20 dB directional coupler and must add 300 K at the antenna reference plane. What excess noise ratio must the diode itself provide? (ENR is defined as $10\log_{10}(T_{ex}/290\ \mathrm{K})$.)
*Answer:* 0.15 dB at the reference plane, so 20.15 dB at the diode.

**9.6** The 183 GHz what-if channel must reach 0.3 K with $T_{sys}$ = 1500 K and $B$ = 2 GHz. What integration time is needed, and what does that imply for oversampling compared with the 28.9 ms of Section 9.8.3?
*Answer:* 12.5 ms; the channel could oversample by a factor of about 2.3 and still meet 0.3 K per sample.

**9.7** Compute the Rayleigh–Jeans brightness of the cosmic background (2.725 K) at 1.4 GHz, 23.8 GHz and 183.31 GHz. What scene error results at 250 K if 2.725 K is used as the cold reference at 183.31 GHz, with a hot reference of 300.36 K?
*Answer:* 2.69 K, 2.19 K, 0.36 K; 0.40 K.

**9.8** For the what-if scanner, find the scan rate (rpm) and integration time per beam-spaced sample if the reflector diameter is increased to 7.6 cm at 183.31 GHz, keeping the ±45° sector.
*Answer:* Beamwidth 1.51°, nadir footprint 13.5 km, scan period 1.91 s (31.4 rpm), integration time 8.0 ms; NEΔT 0.37 K at 1500 K. (Same equations as Section 9.8; τ scales as $D^{-2}$ and NEΔT as $D$.)

---

## Further reading

- D. Staelin, *6.661 Receivers, Antennas, and Signals*, MIT OpenCourseWare, 2003 (CC BY-NC-SA): radiometer and radiative-transfer lectures.
- ITU-R RS.515 and RS.2017 (free): the bands and their protection criteria.
- W. J. Blackwell et al., "Overview of the NASA TROPICS CubeSat constellation mission", 2018 (NTRS 20190001684).

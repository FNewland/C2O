# Chapter 5 — Detectors

> **Recommended background.** EMVA Standard 1288 Release 4.0, *General* and *Linear* modules [EMVA1288-G], [EMVA1288-L], which define the linear camera model and the photon-transfer method used throughout this chapter; ECSS-E-ST-10-12C on radiation effects [ECSS-E-ST-10-12]; volume D3, *Space Environment*, Chapter 8, for displacement damage. The chapter takes the optical design of Chapters 3 and 4 as given and supplies the detector model that Chapter 6 uses for radiometry, Chapter 7 for the image-quality budget and Chapter 13 for test.

The detector is where an optical instrument stops being optics. Everything upstream of it is about putting the right photons on the right pixel; everything downstream is about numbers. In between, a slab of silicon converts photons into electrons, stores them for a few milliseconds, moves them to an amplifier and hands a voltage to an analogue-to-digital converter. Each of those steps has a physical limit and a noise term, and the payload engineer has to know which of them sets the instrument's performance in each band.

EOSAT-1's configuration says the detector is a "CCD linear array" of 8192 pixels at 5.5 µm pitch with a 12-bit converter, cooled to −15 °C (`subsystems/payload.yaml`; manual 06 §2). It says nothing about quantum efficiency, read noise, full well or dark current, so this book adds them as extension X-04, and adds the arrangement of four band lines on one die as X-03 [EXTENSION X-03, X-04]. This chapter explains where those numbers come from, works out what they mean for the signal-to-noise ratio, asks whether the cooler is needed, sizes a time-delay-integration option, and estimates what three years of radiation do to the dark current.

## Learning outcomes

By the end of this chapter you will be able to:

1. Explain photodetection in silicon and compute the quantum-efficiency limit set by absorption depth and collection depth.
2. Compare CCD and CMOS architectures and linear, multi-line, area and TDI formats, and choose one for a requirement.
3. Build a detector noise model (shot, dark, read, quantisation, fixed-pattern) and compute the SNR and its noise shares.
4. Predict the change of dark signal with temperature and radiation and decide what cooling is for.
5. Write detector requirements and the photon-transfer tests that verify them.

---

## 5.1 Silicon photodetection

### 5.1.1 Absorption depth and quantum efficiency

A photon whose energy exceeds the band gap of silicon (1.12 eV at room temperature, which corresponds to about 1.1 µm) can lift an electron from the valence band to the conduction band, leaving a hole behind. If the pair is created inside, or within a diffusion length of, a depleted region with an electric field, the electron is collected in a potential well and counted. If it is created too deep, or in a region with no field, it recombines and is lost.

The probability that a photon is absorbed within a depth $z$ follows Beer–Lambert:

$$P(z) = 1 - e^{-\alpha z}$$

where $\alpha$ is the absorption coefficient. Its reciprocal, the absorption depth $1/\alpha$, varies by more than two orders of magnitude across the visible and near-infrared. Green and Keevers tabulated $\alpha$ for intrinsic silicon at 300 K, and PVEducation reproduces their values [PVEDU-SI]. Interpolating that table logarithmically gives the absorption depths of Table 5.1 at the four EOSAT-1 band centres.

**Table 5.1** — Absorption depth of silicon at 300 K at the EOSAT-1 band centres, and the fraction of photons absorbed within a collection depth $d$.

| Band (nm) | α (cm⁻¹) | 1/α (µm) | Absorbed in 5 µm | 10 µm | 15 µm | 40 µm |
|---|---|---|---|---|---|---|
| 443 | 2.93 × 10⁴ | 0.34 | 1.000 | 1.000 | 1.000 | 1.000 |
| 560 | 5.78 × 10³ | 1.73 | 0.944 | 0.997 | 1.000 | 1.000 |
| 665 | 2.48 × 10³ | 4.04 | 0.710 | 0.916 | 0.976 | 1.000 |
| 865 | 455 | 21.96 | 0.204 | 0.366 | 0.495 | 0.838 |

*[Source: [PVEDU-SI] data (Green and Keevers 1995), interpolated in `analysis/ch05_detector.py` block D1]*

The table separates the spectrum into regimes. In the blue, every photon is absorbed in the top third of a micrometre, so the quantum efficiency is set by what happens at the surface: reflection, absorption in overlying layers, and recombination at the silicon–oxide interface. In the near-infrared, photons pass straight through a thin collection layer, so the quantum efficiency is set by how deep the device collects charge. The 865 nm band, which carries EOSAT-1's atmospheric correction (Chapter 9), sits in the second regime.

The quantum efficiency (QE) $\eta$ of a real sensor combines these effects:

$$\eta(\lambda) = \left[1 - R(\lambda)\right] \, T_\mathrm{ov}(\lambda) \, F \left[1 - e^{-\alpha(\lambda) d}\right]$$

with $R$ the surface reflectance, $T_\mathrm{ov}$ the transmittance of any layers above the silicon (gates, metal, passivation), $F$ the optical fill factor and $d$ the effective collection depth. Extension X-04 gives EOSAT-1's detector QE of 0.45, 0.60, 0.58 and 0.30 at 443, 560, 665 and 865 nm. Taking $(1-R)\,F = 0.9$ as a round figure for an anti-reflection-coated device, the 865 nm value implies a collection depth of 8.9 µm, which is typical of a standard epitaxial layer with its depletion and diffusion zones. The 443 nm value cannot be explained by depth at all (the same calculation gives 0.2 µm): blue QE of 0.45 means that roughly half the blue photons are lost in the layers above the silicon, which is the signature of a front-illuminated sensor. Figure 5.1 shows both curves.

![Figure 5.1](figures/out/fig_P1_05_1_si_qe.png)

**Figure 5.1** — (a) Absorption depth of silicon at 300 K, with the EOSAT-1 band centres. (b) Fraction of photons absorbed within collection depths of 5, 10 and 15 µm, compared with the X-04 quantum efficiency. The red and NIR points lie on or below the depth limits; the blue point lies far below its limit because of front-surface losses.

*[Source: `figures/scripts/fig_P1_05_1_si_qe.py`; data [PVEDU-SI]]*

### 5.1.2 Front- and back-illuminated sensors

In a front-illuminated (FI) sensor, light enters through the side carrying the electrodes and wiring. Polysilicon gates absorb strongly below about 500 nm and the metal lines shade part of each pixel, so FI sensors have poor blue response. A back-illuminated (BI) sensor is thinned and illuminated from the rear, so photons meet bare silicon (with an anti-reflection coating) first. BI devices reach QE above 0.8 across much of the visible range. Their weakness is the NIR: thinning to 10–15 µm for good charge collection makes the device more transparent at 865 nm, and multiple reflections inside the thin layer produce fringing, a wavelength-dependent interference pattern that a narrow-band filter makes visible. Thick, fully depleted BI devices of 40 µm or more fix the NIR response (Table 5.1 shows 0.84 absorbed at 865 nm in 40 µm) at the cost of higher dark current and a larger volume for radiation damage.

For EOSAT-1 the choice has a clear radiometric consequence. The weakest band at the typical ocean radiance is 865 nm (Section 5.3), and its QE of 0.30 is what makes it read-noise affected. A BI thick-epitaxy device with QE 0.6 at 865 nm would double the NIR signal; the price is cost, availability of an 8192-pixel multi-line format, and fringing that Chapter 10 would have to calibrate. X-04 deliberately keeps the cheaper FI values, so that the trade remains visible in the numbers.

---

## 5.2 Architectures

### 5.2.1 CCD: charge transfer, CTE and readout

A charge-coupled device (CCD) stores each pixel's charge in a potential well under a set of electrodes and moves it by clocking the electrode voltages in sequence, so that the packet slides from one well to the next. In a linear CCD the photosites along the line dump their charge through a transfer gate into a parallel serial register, which then shifts the packets one by one to a single output amplifier. The amplifier converts charge to voltage at a few microvolts per electron; a correlated double sampler (CDS) removes the reset noise of the output node by sampling the node before and after the charge arrives; an ADC digitises the difference.

A CCD has one excellent amplifier per output, which gives it low read noise and very uniform response, because every pixel passes through the same chain. Its weakness is the transfer itself. Each shift leaves behind a small fraction of the charge, the charge-transfer inefficiency (CTI), and the efficiency $\mathrm{CTE} = 1 - \mathrm{CTI}$ compounds over the number of transfers $n$:

$$\frac{Q_\mathrm{out}}{Q_\mathrm{in}} = \mathrm{CTE}^{\,n}$$

For EOSAT-1's 8192-pixel line read through one port, the last pixel makes 8192 transfers. Keeping its charge loss below 1 % requires $\mathrm{CTE}^{8192} \geq 0.99$, so CTE ≥ 0.99999877, or CTI ≤ 1.23 × 10⁻⁶. Splitting the register into two halves read from both ends halves the worst-case transfer count and doubles the allowed CTI to 2.45 × 10⁻⁶. Table 5.2 shows what happens when CTI rises, as it does under displacement damage (Section 5.5).

**Table 5.2** — Worst-case charge loss along an EOSAT-1 serial register.

| CTI per transfer | Loss, 8192 transfers (one port) | Loss, 4096 transfers (two ports) |
|---|---|---|
| 1 × 10⁻⁶ | 0.82 % | 0.41 % |
| 1 × 10⁻⁵ | 7.87 % | 4.01 % |
| 1 × 10⁻⁴ | 55.9 % | 33.6 % |

*[Source: `analysis/ch05_detector.py` block D6]*

The loss is signal-dependent and trails into the following pixels, so it is not a simple gain change that a flat field removes: a bright coastline smears into the dark sea next to it along the readout direction, and the effect varies across the swath because pixels at the far end make more transfers. A loss of a few per cent is unacceptable for an ocean-colour instrument whose absolute accuracy target is a few per cent (Chapter 6).

### 5.2.2 CMOS: pixel amplifiers, rolling and global shutter

A CMOS image sensor puts an amplifier in every pixel (three or four transistors in the common 3T and 4T designs) and reads the pixels through column lines into column-parallel CDS and ADC circuits. Charge never travels further than the pixel's own sense node, so there is no CTE to lose. The parallel, slow column converters run at low power and the output is digital, which removes the analogue chain between the focal plane and the electronics that a CCD needs. The cost is non-uniformity: every pixel and column has its own amplifier offset and gain, so CMOS sensors carry fixed-pattern noise that must be measured and corrected pixel by pixel. Area CMOS sensors expose rows at slightly different times (rolling shutter) unless the pixel holds its charge in a storage node (global shutter); for a linear pushbroom array the distinction does not arise, because each line is exposed as a unit.

Figure 5.2 compares the two readout chains.

![Figure 5.2](figures/out/fig_P1_05_2_ccd_cmos.png)

**Figure 5.2** — CCD and CMOS readout chains for a linear array. The CCD moves charge to one output amplifier and digitises off-chip; the CMOS sensor amplifies in the pixel and digitises in parallel columns on the chip.

*[Source: `figures/scripts/fig_P1_05_2_ccd_cmos.py`]*

The manual calls EOSAT-1's detector a CCD; current multi-line sensors for small satellites are mostly CMOS. Open question Q4 of this volume's plan asks the author to decide. This chapter carries the CCD as the configured technology and shows in Section 5.5 and in finding P1-DR-05 what the choice costs.

### 5.2.3 Linear, multi-line and area arrays

Earth-observation imagers use linear, multi-line and area formats.

- **Linear arrays** expose one line of pixels across track and build the image by the spacecraft's motion (Chapter 2). Their advantage is the long line: 8192 pixels is a standard linear format, while area sensors of comparable width are rare and expensive.
- **Multi-line arrays** put several linear arrays on one die, each behind its own filter. EOSAT-1's X-03 detector is of this kind, with four lines for the four bands. The bands see the same ground at slightly different times, which Chapter 8 turns into a band-to-band registration budget.
- **Area arrays** expose a two-dimensional frame. Planet's Dove and SuperDove frame cameras use area sensors with split-frame and butcher-block filters [PLANET-SPECS], and the Simera Sense TriScape100 named in EOSAT-1's power and mass configuration is a 4096 × 3072 global-shutter CMOS frame camera [SIMERA-TS100]. Area arrays need a frame rate matched to the ground speed and give up the wide swath.

### 5.2.4 Time-delay integration

A time-delay-integration (TDI) sensor has $M$ lines per band and moves the accumulating charge (or adds the digital samples) from line to line in step with the image motion, so that each ground element is exposed $M$ times. Signal grows as $M$. In a charge-domain CCD TDI, the charge is summed before readout and read noise enters once:

$$\mathrm{SNR}_M = \frac{M S}{\sqrt{M S + M D + \sigma_r^2 + \sigma_q^2}}$$

where $S$ is the signal per stage, $D$ the dark signal per stage, $\sigma_r$ the read noise and $\sigma_q$ the quantisation noise. In a digital TDI, where each line is read and the samples are added afterwards, read noise enters $M$ times and the SNR grows only as $\sqrt{M}$. Landsat 8's Operational Land Imager, a pushbroom with long dwell times, illustrates the other route: it uses staggered focal-plane modules with long detector lines but no TDI in the VNIR [KNIGHT2014]. Worked Example 5.4 sizes a TDI option for EOSAT-1.

---

## 5.3 Noise and the linear camera model

### 5.3.1 Shot, dark, read and quantisation noise

The EMVA 1288 linear model describes a camera by a few parameters: QE $\eta$, system gain $K$ (digital numbers per electron), dark noise $\sigma_d$ (electrons) and the saturation capacity [EMVA1288-L]. A pixel receiving $\mu_p$ photons collects on average $\mu_e = \eta \mu_p$ electrons. The noise sources, all independent, add in variance:

- **Photon shot noise.** Photon arrival is Poisson, so the collected charge has variance equal to its mean, $\sigma_\mathrm{shot}^2 = \mu_e$.
- **Dark signal and its shot noise.** Thermally generated electrons accumulate at a rate $\dot{D}$; over an integration time $t$ they add $D = \dot{D} t$ electrons with variance $D$.
- **Read noise.** The output amplifier and its electronics add a temporal noise $\sigma_r$, independent of signal.
- **Quantisation noise.** An ADC with step $q$ electrons adds a uniform rounding error of variance $q^2/12$.

The temporal SNR of one pixel is then

$$\mathrm{SNR} = \frac{\mu_e}{\sqrt{\mu_e + D + \sigma_r^2 + q^2/12}}$$

which is EMVA 1288's linear SNR model written in electrons [EMVA1288-L]. Its two limits frame every detector discussion: at high signal $\mathrm{SNR} \to \sqrt{\mu_e}$ (shot-limited), and at low signal $\mathrm{SNR} \to \mu_e/\sigma_r$ (read-limited). The crossover is at $\mu_e = \sigma_r^2$, which for EOSAT-1's 25 e⁻ read noise is 625 e⁻.

### 5.3.2 Photo-response and dark-signal non-uniformity

Pixels differ. The photo-response non-uniformity (PRNU) is the pixel-to-pixel spread of gain, and the dark-signal non-uniformity (DSNU) the spread of dark signal; together they make fixed-pattern noise, which is the same in every image and therefore removable by calibration. Without correction a PRNU of 1 % caps the SNR at 100 whatever the signal. With correction, what remains is the uncertainty of the correction itself, set by the number of flat-field and dark frames averaged (Chapter 10). EOSAT-1's calibration hardware is built for this: the shutter provides dark frames and the lamp a relative flat field (`PAYLOAD_START_CALIBRATION` modes 0–2) [EXTENSION X-09]. In the rest of this chapter, PRNU and DSNU are taken as corrected, and the SNR is the temporal SNR.

### 5.3.3 The EMVA 1288 photon-transfer method

The photon-transfer curve (PTC) measures the camera parameters without knowing the photon flux exactly. Record pairs of frames at increasing illumination. Subtracting the two frames of a pair removes fixed-pattern noise and leaves twice the temporal variance. In digital numbers the mean $\mu_y$ (above the dark level) and the temporal variance $\sigma_y^2$ obey

$$\sigma_y^2 = K \mu_y + K^2 \sigma_d^2 + \sigma_{q,\mathrm{DN}}^2$$

because the shot-noise variance in electrons equals the mean in electrons, and multiplying both by the gain gives a variance $K^2 \mu_e = K \mu_y$. The slope of the variance against the mean is the system gain $K$; the intercept gives the dark noise; and once $K$ is known, the mean in electrons divided by the photon count from a calibrated radiometer gives the QE [EMVA1288-L]. Saturation appears as the point where the variance stops rising and collapses, because every pixel sits at the same clipped value.

Figure 5.3 shows a synthetic PTC generated from the X-04 model: 60 illumination levels, 20 000 pixels per frame, two frames per level, Poisson photon arrivals, Gaussian read noise, 12-bit quantisation with an offset of 100 DN and a full well of 40 000 e⁻. Fitting the linear part between zero and 70 % of the saturation point recovers $K$ = 0.1023 DN/e⁻ against the true 0.1024 (−0.14 %), a dark noise of 24.95 e⁻ against the true 25.02 e⁻ (the read noise combined with the 0.82 e⁻ dark shot noise), and a QE of 0.601 against the 0.600 used at 560 nm. Problem 5.2 repeats the analysis.

![Figure 5.3](figures/out/fig_P1_05_3_ptc.png)

**Figure 5.3** — Photon-transfer curve of the EOSAT-1 model detector. At low signal the variance is flat at the read-noise floor; above about 60 DN it rises with slope $K$ (shot noise); it collapses at saturation.

*[Source: `figures/scripts/fig_P1_05_3_ptc.py`; data from `analysis/ch05_detector.py` block D3; method [EMVA1288-L]]*

The PTC is the core detector test of Chapter 13. It verifies three of the X-04 parameters at once, and it does so with equipment a university laboratory has: an integrating sphere or a diffuse LED source, a calibrated photodiode, and a thermal enclosure.

#### Worked Example 5.1 — Noise budget of EOSAT-1's detector at the typical radiance

**Inputs.** Signal electrons at the IOCCG typical top-of-atmosphere radiance $L_\mathrm{typ}$ from Chapter 6 (11 374, 17 946, 8 334 and 2 044 e⁻ at 443, 560, 665 and 865 nm), which rest on the N = 2.8 aperture [EXTENSION X-02], the transmittance [EXTENSION X-05], the QE and the 4.098 ms nominal dwell [EXTENSION X-04, X-07]. Read noise 25 e⁻ rms, full well 40 000 e⁻, dark signal 200 e⁻/s at −15 °C [EXTENSION X-04]. ADC 12 bit (`payload.yaml: bits_per_pixel`).

**Method.** Quantisation step $q$ = 40 000/4096 = 9.77 e⁻/DN, so $\sigma_q = q/\sqrt{12}$ = 2.82 e⁻. Dark signal in one dwell $D$ = 200 × 0.004098 = 0.820 e⁻. Apply the SNR equation band by band and express each term as a share of the total variance.

**Result.** Table 5.3.

**Table 5.3** — Noise budget per pixel at $L_\mathrm{typ}$ and 4.098 ms.

| Band (nm) | Signal (e⁻) | Well fill | Noise (e⁻) | SNR | Shot limit √S | Shot share | Read share | Quantisation share | Dark share |
|---|---|---|---|---|---|---|---|---|---|
| 443 | 11 374 | 28.4 % | 109.6 | 103.8 | 106.7 | 94.7 % | 5.2 % | 0.07 % | 0.007 % |
| 560 | 17 946 | 44.9 % | 136.3 | 131.7 | 134.0 | 96.6 % | 3.4 % | 0.04 % | 0.004 % |
| 665 | 8 334 | 20.8 % | 94.7 | 88.0 | 91.3 | 92.9 % | 7.0 % | 0.09 % | 0.009 % |
| 865 | 2 044 | 5.1 % | 51.7 | 39.5 | 45.2 | 76.3 % | 23.3 % | 0.30 % | 0.031 % |

*[Source: `analysis/ch05_detector.py` block D2; reproduces `NUMBERS.md` H3 to machine precision]*

**Sanity check.** Each SNR lies below its shot limit √S, as it must; the three visible bands are within 3 % of the limit, and only the 865 nm band falls clearly short (39.5 against 45.2), because its 2 044 e⁻ signal is only 3.3 times the 625 e⁻ crossover. Dark current contributes less than a thirtieth of a per cent of the variance in every band. Quantisation contributes under a third of a per cent: the 12-bit converter is adequate because the read noise spans 2.56 DN, comfortably more than the one step that EMVA 1288 practice treats as the minimum for unbiased noise measurement.

Figure 5.4 places the four bands on the SNR curve. The visible bands sit in the shot-limited regime, where only more photons help (larger aperture, longer dwell, higher QE or transmittance); the 865 nm band sits near the knee, where lower read noise would also help.

![Figure 5.4](figures/out/fig_P1_05_4_snr_regimes.png)

**Figure 5.4** — SNR against signal for the X-04 detector, with its shot and read limits, the crossover at 625 e⁻ and the full well. The EOSAT-1 bands at $L_\mathrm{typ}$ and 4.098 ms are marked.

*[Source: `figures/scripts/fig_P1_05_4_snr_regimes.py`]*

---

## 5.4 Temperature and dark current

### 5.4.1 Dark-current doubling and the EOSAT-1 FPA setpoint

Dark current in silicon comes from thermal generation of electron–hole pairs at defect levels near mid-gap, in the depletion region and at the surface, and from diffusion of minority carriers from the undepleted bulk. Generation current scales with the intrinsic carrier density $n_i \propto T^{3/2} e^{-E_g/2kT}$, while diffusion current scales with $n_i^2$. Radiation-test papers scale measured dark currents between temperatures with a law of the same family, $T^2 e^{-E_g/2kT}$ with $E_g$ = 1.12 eV [EMBERGER2024]. Both rise steeply with temperature, and engineers summarise the rise with a doubling temperature $T_d$, the temperature increase that doubles the dark current:

$$\dot{D}(T) = \dot{D}(T_0) \, 2^{(T - T_0)/T_d}$$

The doubling temperature follows from the logarithmic derivative of the governing law. For generation current,

$$T_d = \frac{\ln 2}{\dfrac{3}{2T} + \dfrac{E_g}{2kT^2}}$$

which with $E_g$ = 1.12 eV gives $T_d$ = 6.71 K at 258 K (−15 °C) and 8.11 K at 285 K (+11.5 °C). Diffusion current, with twice the exponent, would give 3.35 K at 258 K. This book adopts $T_d$ = 7 K for EOSAT-1 as a stated assumption, between the generation-law values at the two operating temperatures and appropriate to a sensor whose dark current near room temperature is dominated by depletion-region generation. The assumption should be replaced by the measured slope from the thermal-vacuum PTC campaign of Chapter 13.

The configuration defines the FPA's thermal envelope in detail (`tcs.yaml: fpa_envelope`). The setpoint is −15 °C by default and commandable between −20 and 0 °C; the imaging-readiness flag requires the detector to sit within −1 K/+5 K of the active setpoint and at or below −3 °C, which at the default setpoint is −16 to −10 °C; with the cooler off the detector rests near +11.5 °C (manual 06 §6.1; measured +11.43 °C in `tcs.yaml`). Chapter 12 describes the thermal chain behind these numbers.

#### Worked Example 5.2 — Why cool to −15 °C?

**Inputs.** Dark signal 200 e⁻/s at −15 °C [EXTENSION X-04]; $T_d$ = 7 K (assumed, checked above); 4.098 ms dwell [EXTENSION X-07]; read noise 25 e⁻; the 865 nm signal of 2 044 e⁻ from Worked Example 5.1; FPA temperatures from `tcs.yaml: fpa_envelope` and manual 06 §6.1.

**Method.** Compute the dark rate, the dark electrons per dwell, the dark shot noise and the 865 nm SNR at each operating temperature. Then compute the slope of the dark signal with temperature, which sets how far the dark offset drifts between a dark calibration and a scene.

**Result.** Table 5.4 and Figure 5.5.

**Table 5.4** — Dark signal of the X-04 detector at EOSAT-1's operating temperatures, 4.098 ms dwell.

| Condition | FPA (°C) | Dark rate (e⁻/s) | Dark per dwell (e⁻) | Dark shot noise / read noise | SNR at 865 nm | Offset slope (e⁻/K) |
|---|---|---|---|---|---|---|
| Lowest setpoint | −20.0 | 121.9 | 0.50 | 0.028 | 39.51 | 0.049 |
| Ready band, low edge | −16.0 | 181.1 | 0.74 | 0.034 | 39.50 | 0.074 |
| Default setpoint | −15.0 | 200.0 | 0.82 | 0.036 | 39.50 | 0.081 |
| Ready band, high edge | −10.0 | 328.1 | 1.34 | 0.046 | 39.50 | 0.133 |
| Imaging limit | −3.0 | 656.3 | 2.69 | 0.066 | 39.49 | 0.266 |
| Highest setpoint | 0.0 | 883.3 | 3.62 | 0.076 | 39.48 | 0.358 |
| Uncooled rest | +11.5 | 2 758 | 11.30 | 0.134 | 39.43 | 1.119 |

*[Source: `analysis/ch05_detector.py` block D4]*

At the nominal dwell the uncooled detector gathers 11.3 dark electrons per line, whose shot noise of 3.36 e⁻ is about a seventh of the read noise. The 865 nm SNR changes from 39.50 to 39.43, a loss of 0.2 %. Solving the dark-rate law for the temperature at which dark shot noise would equal read noise at 4.1 ms gives +52.0 °C. Equivalently, at −15 °C the integration would have to last 3.12 s, and at +11.5 °C 0.227 s, before dark noise matched read noise.

**Sanity check.** The 13.8-fold rise from −15 °C to +11.5 °C equals $2^{26.5/7}$, as the doubling law requires, and the offset slope at −15 °C, 0.081 e⁻/K per dwell, is the dark rate's slope $200 \ln 2/7$ = 19.8 e⁻ s⁻¹ K⁻¹ times the dwell. Chapter 12 uses the same slope (Section 12.1.1).

![Figure 5.5](figures/out/fig_P1_05_5_dark_vs_T.png)

**Figure 5.5** — Dark electrons per 4.098 ms dwell against FPA temperature for the X-04 detector, with the imaging-ready band at the default setpoint and the −3 °C imaging limit. Right axis: cooler input power the simulator's own cooler law needs to hold each setpoint against a +12 °C sink while imaging, against the configured 15 W.

*[Source: `figures/scripts/fig_P1_05_5_dark_vs_T.py`; `analysis/ch05_detector.py` block D4]*

At the beginning of life and at a dwell of a few milliseconds, dark noise does not justify the cooler. Offset stability, responsivity stability and end-of-life margin do, and each leads to a different requirement.

**Offset stability** comes first. Dark frames are taken with the shutter closed and subtracted from scenes taken minutes or orbits later. If the FPA temperature moves by $\Delta T$ in between, the subtracted offset is wrong by the slope times $\Delta T$. Uncooled and unregulated, the detector follows the imager node, which changes by several kelvin around an orbit; regulated, it holds within 0.138 K (1σ, measured in `tcs.yaml`). At +11.5 °C a 5 K drift moves the offset by 7.24 e⁻ per line, 0.35 % of the 865 nm signal; at −15 °C the same drift would move it by 0.53 e⁻, and regulation keeps the real drift far smaller.

**Responsivity stability** is the second reason. Silicon's absorption in the NIR depends on temperature, because the band gap shrinks as the lattice warms, and Green's 2008 data set gives temperature coefficients for exactly this reason [PVEDU-SI]. At 865 nm, where Table 5.1 shows the collection depth controls the QE, a change in absorption coefficient changes the signal directly. Regulation turns this from an uncalibrated drift into a constant.

**End-of-life margin** completes the case. Displacement damage raises the dark current and creates hot pixels, and cooling suppresses both with the same doubling law (Section 5.5).

### 5.4.2 Coolers and their power

Near-ambient focal planes use thermoelectric or mechanical coolers. A thermoelectric (Peltier) module pumps heat with the Peltier effect in doped bismuth telluride; it has no moving parts and exports no vibration, but its coefficient of performance (COP, heat lifted per watt of input) falls quickly with temperature difference. A miniature Stirling or pulse-tube cooler runs a gas cycle and reaches 10–25 % of the Carnot COP at near-ambient lifts, at the price of a compressor that vibrates [ECSS-E-HB-31-01-14].

EOSAT-1's configuration settles the class by arithmetic (`tcs.yaml`, comments to `fpa_cooler_max_lift_k`, and `tcs_basic._fpa_achievable_lift_k`). The FPA zone has a conductance to its sink $UA$ = $C/\tau$ = 100 J/K ÷ 120 s = 0.833 W/K, so holding −15 °C against a +12 °C sink means pumping 0.833 × 27 = 22.5 W, plus 2.0 W of detector dissipation while imaging (`fpa_imaging_load_w`). The Carnot COP at that lift is 258.15/27 = 9.56. The model is a heat engine at 23 % of Carnot (`fpa_cooler_carnot_fraction`), whose steady state solves

$$UA\,\Delta T + Q_L = \eta_c P \frac{T_h - \Delta T}{\Delta T}$$

for the lift $\Delta T$ at input power $P$. With $P$ = 15 W this gives a lift of 31.24 K, a floor of −19.24 °C, and so 4.24 K of margin at the default setpoint, which matches the value the configuration measured on its own model. Inverting the equation gives the input power each setpoint needs (Figure 5.5, right axis): 15.76 W at −20 °C, 11.14 W at −15 °C, 7.39 W at −10 °C, 4.46 W at −5 °C and 2.29 W at 0 °C.

A single-stage bismuth-telluride module cannot reach the COP of 1.5 that 22.5 W of lift from 15 W of input requires; on that ground the configuration reclassified the cooler as Stirling-class. Volume D3 still describes it as thermoelectric (D3 §8.3.1). On 4 December 2026 the configuration settled the hardware question the other way: `payload.yaml` now specifies a thermoelectric cooler (`fpa_cooler_type`), following the physical cold stage of Chapter 12 (finding P1-DR-15), on which a thermoelectric module needs 4.81 W. The 15 W, 23 %-of-Carnot law stays in `tcs.yaml` as the simulator's model of the cooler's authority, and this chapter's arithmetic describes that model. The choice also keeps the instrument clear of the US Munitions List entry for space-qualified mechanical cryocoolers, XV(e)(4), which L1, *Space Law, Licensing and Export Control*, raised as finding L1-DR-10. Whether the 0.833 W/K conductance, and hence the 15 W allocation, describes a physically isolated cold stage is a separate question that Chapter 12 examines and records as finding P1-DR-15. For this chapter, the result that matters is that the detector would meet its noise requirements at any setpoint in the commandable range, so the choice of setpoint is a trade between offset stability, end-of-life dark current and cooler power, and a warmer setpoint than −15 °C is available if the power budget needs it.

---

## 5.5 Radiation effects

### 5.5.1 Ionising dose and displacement damage

Radiation damage accumulates in a detector by ionisation and by displacement. Total ionising dose (TID) traps charge in oxides; in a CCD it shifts the flat-band voltage of the gates, which changes the clock voltages needed, and raises surface dark current at the silicon–oxide interface. Displacement damage, measured by the displacement damage dose (DDD) or by an equivalent particle fluence through the non-ionising energy loss (NIEL), knocks silicon atoms out of the lattice and leaves defects in the bulk. ECSS-E-ST-10-12 lists the effects on image sensors: raised dark current, hot pixels, random telegraph signals and, in CCDs, lost charge-transfer efficiency [ECSS-E-ST-10-12]; D3 Chapter 8 develops the physics and the NIEL tables from ECSS-E-HB-10-12 [ECSS-E-HB-10-12].

D3 computes the environment for EOSAT-1's imager. Behind a 2.5 mm aluminium-equivalent sphere, the series baseline's minimum shielding for avionics (EOSAT1_SERIES_BASELINE.md), the three-year 10 MeV-equivalent proton fluence in silicon is 4.63 × 10⁹ cm⁻², and with the silicon NIEL for 10 MeV protons of 0.00962 MeV cm² g⁻¹ the displacement damage dose is 4.45 × 10⁷ MeV/g (D3 NUMBERS 8-17 and 8-19).

### 5.5.2 Hot pixels, CTE loss and random telegraph signals

The mean dark current rises in proportion to the damage. A convenient open route uses the current-related damage rate $\alpha_I$ measured on silicon detectors irradiated with protons and normalised to the 1 MeV neutron-equivalent fluence $\Phi_\mathrm{eq}$:

$$\Delta I = \alpha_I \, \Phi_\mathrm{eq} \, V$$

with $V$ the depleted volume of a pixel. Emberger and colleagues measured $\alpha_I$ = 8.2 × 10⁻¹⁷ A/cm at 20 °C on DEPFET sensors irradiated and kept cold, and quote a comparison value of 1.11 × 10⁻¹⁶ A/cm from 10 MeV proton irradiation of diodes at 223 K [EMBERGER2024]. The neutron-equivalent fluence follows from the DDD divided by the 1 MeV neutron NIEL in silicon.

#### Worked Example 5.3 — End-of-life dark current

**Inputs.** DDD = 4.45 × 10⁷ MeV/g (D3, three years, 2.5 mm Al). 1 MeV neutron NIEL in silicon 2.04 × 10⁻³ MeV cm² g⁻¹, which is the ASTM normalisation of the 1 MeV neutron displacement damage cross-section, 95 MeV mb, divided by the mass of a silicon atom [RD50-NIEL]. $\alpha_I$ = 8.2 × 10⁻¹⁷ A/cm at 20 °C [EMBERGER2024]. Pixel depleted depth 3 µm (assumed), giving $V$ = 5.5 µm × 5.5 µm × 3 µm = 9.08 × 10⁻¹¹ cm³. Temperature scaling with $T_d$ = 7 K.

**Method.** $\Phi_\mathrm{eq}$ = 4.454 × 10⁷ / 2.04 × 10⁻³ = 2.18 × 10¹⁰ cm⁻². $\Delta I$ = 8.2 × 10⁻¹⁷ × 2.18 × 10¹⁰ × 9.08 × 10⁻¹¹ A = 1.62 × 10⁻¹⁶ A, or 1 014 e⁻/s at 20 °C. Scale to the operating temperatures by $2^{(T-20)/7}$.

**Result.** At −15 °C the mean dark current grows by 31.7 e⁻/s (42.9 e⁻/s with the higher damage rate), from 200 to 232 e⁻/s, a factor of 1.16; per dwell it rises from 0.82 to 0.95 e⁻. Uncooled at +11.5 °C the growth is 437 e⁻/s (592 e⁻/s), from 2 758 to 3 195 e⁻/s, also a factor of 1.16 because both the beginning-of-life rate and the damage current follow the same doubling law.

**Sanity check.** The two published damage rates bracket the result within a factor of 1.35. Dimensionally, A cm⁻¹ × cm⁻² × cm³ = A. The relative growth is independent of temperature, as it must be when both terms scale with the same law; the absolute growth is 13.8 times larger uncooled, the same ratio as Table 5.4.

The mean is the smaller part of the story. A proton that displaces atoms produces a cluster of defects in one pixel, and pixels hit by a large cluster, or by defects in a high-field region, show dark currents tens to hundreds of times the mean. These hot pixels are randomly distributed, grow in number with fluence, partly anneal, and some switch between discrete levels (random telegraph signals) over minutes to hours at low temperature (D3 §8.3.1). For a pushbroom imager each hot pixel is a whole hot column in the image, because the same pixel images every line. Cooling divides every hot pixel's rate by the same factor of 13.8 between +11.5 °C and −15 °C, which is the strongest radiation argument for the cooler. The calibration answer is frequent dark frames, so that the dark map follows the hot-pixel population and its telegraph switching; Chapter 10 sets the cadence.

CTE loss is the other radiation effect, and only a CCD suffers it. Displaced atoms form traps in the buried channel that capture electrons from a passing charge packet and release them later. The resulting CTI depends on trap species, temperature, clock timing and signal level, and must be measured by proton testing of the actual device. D3 requires such a test to a 10 MeV-equivalent fluence of a few times 10⁹ cm⁻² with margin (D3 §8.3.1). Table 5.2 shows why: a CTI that rises to 10⁻⁵ over the mission would cost 7.9 % of the charge at the far end of a single-port 8192-pixel register.

> **Design-review finding P1-DR-05 — detector technology and the long serial register.**
> *Observation.* The configuration describes a CCD linear array (manual 06 §2); X-03 places four 8192-pixel lines on one die. A single-port register needs CTI ≤ 1.23 × 10⁻⁶ for less than 1 % worst-case charge loss, and displacement damage raises CTI over the three-year design life (D3: 4.45 × 10⁷ MeV/g behind 2.5 mm Al). The value of CTI at end of life is not known without a proton test of a candidate device.
> *Consequences.* A CTI of 10⁻⁵ would produce a 7.9 % loss and a signal-dependent trail across the swath, against an absolute accuracy target of a few per cent (Chapter 6).
> *Options.* (a) Keep the CCD, read each line from four ports (2048 transfers, CTI ≤ 4.91 × 10⁻⁶ for 1 %), add charge injection or a fat-zero to fill traps, and prove end-of-life CTI by proton test. (b) Change to a CMOS multi-line sensor, which has no CTE, and accept pixel-level fixed-pattern noise and its calibration. (c) Keep the CCD and add shielding to lower the fluence (D3 gives 2.43 × 10⁹ cm⁻² behind 5 mm), at a mass cost.
> *Recommendation.* (b) unless a flight-qualified CCD with published end-of-life CTI is found. The decision belongs to the author (open question Q4); nothing in `sim/` is changed.

---

## 5.6 Readout electronics and the ADC

The readout chain sets the read noise, the pixel rate and the data format. EOSAT-1's numbers follow from its geometry. At the configured 244 Hz line rate each band line delivers 8192 × 244 = 2.00 million pixels per second, and the four bands 8.00 million pixels per second, which at 12 bits is 95.9 Mbit/s, the configuration's `data_rate_mbps: 96` (`payload.yaml`).

For a CCD, read noise depends on the pixel rate: the output amplifier's 1/f and white noise are band-limited by the CDS, and faster readout widens the bandwidth. Splitting each line into four ports gives 2.0 µs per pixel per port, which is in the range where CCD output amplifiers reach read noise of a few tens of electrons, consistent with the 25 e⁻ of X-04. A CMOS sensor reaches similar or lower noise with its slow column converters.

The ADC maps the full well onto its range. With 4096 steps over 40 000 e⁻ the step is 9.77 e⁻/DN, the read noise spans 2.56 DN and the quantisation noise is 2.82 e⁻ rms. The detector's dynamic range, full well over read noise, is 1 600, or 64.1 dB, which a 12-bit converter (4096 levels) covers. The ratio matters in Chapter 6, where the IOCCG recommendation of a 14-bit converter [IOCCG-13 §4.8.4.1] is weighed against this detector's own dynamic range, and where the gain setting is traded against the saturation radiance. The configuration exposes a commandable detector gain (`PAYLOAD_SET_GAIN`, 0.1–10.0) and per-band integration times (`PAYLOAD_SET_INTEGRATION_TIME`, 0.1–655.35 ms); the physics of the pushbroom limits the useful integration to at most one line period, 4.098 ms at 244 Hz, because a longer exposure would smear more than one line.

#### Worked Example 5.4 — TDI or not?

**Inputs.** Signal per stage at 865 nm, 2 044 e⁻; read noise 25 e⁻; quantisation 2.82 e⁻; dark 0.82 e⁻ per stage (Worked Example 5.1). Configured line rate 244 Hz; velocity-matched line rate at 513 km, 210.9 Hz (`NUMBERS.md` H2). Cross-track component of the Earth's surface velocity relative to the ground track at the equator, 455.9 m/s, from the track angle of H5.

**Method.** Find the smallest $M$ for SNR ≥ 100 at full resolution with charge-domain (CCD) and digital TDI. Then compute what goes wrong when the TDI clock does not match the image motion. At 244 Hz the image advances 210.9/244 = 0.864 pixel per line period, so each transfer slips 0.136 pixel relative to the image; over $M$ stages the slip adds a linear smear of $0.136 M$ pixels, whose MTF at Nyquist is $\mathrm{sinc}(0.136 M/2)$. Earth rotation adds a cross-track drift of $455.9 \, M \, t_\mathrm{line} / \mathrm{GSD}$ pixels.

**Result.** With $M$ = 1 the formula returns SNR 39.50, the Worked Example 5.1 value. Charge-domain TDI reaches SNR 100 at $M$ = 6 (SNR 108.0; $M$ = 5 gives 98.1); digital TDI needs $M$ = 7 (SNR 104.5). At the configured 244 Hz, six stages slip 0.814 pixel, which multiplies the along-track MTF at Nyquist by 0.749, and Earth rotation drifts the image 0.336 pixel across track during the integration.

**Sanity check.** $M$ = 1 reproduces H3, and for large $M$ the charge-domain SNR tends to $\sqrt{M S}$, the shot limit of the summed signal ($M$ = 32 gives 254.5 against $\sqrt{32 \times 2044}$ = 255.8).

TDI could lift the 865 nm band to SNR 100 at full resolution with six stages. It only works with a line rate matched to the ground speed, which EOSAT-1's 244 Hz, sized for the retired 450 km altitude, is not; at the matched 210.9 Hz the slip vanishes and the dwell per stage lengthens to 4.741 ms, raising every signal by 1.157. And it needs yaw steering or a cross-track correction for Earth rotation. EOSAT-1 does not need TDI to meet its ocean-colour requirement, because Chapter 6 shows the 1 km aggregates already exceed the IOCCG specification by a factor of 2 to 4; TDI belongs to instruments that need full-resolution SNR, as high-resolution imagers do.

---

## 5.7 EOSAT-1's focal plane

Pulling the chapter together, EOSAT-1's focal plane is specified as follows. Table 5.5 is the detector requirement set that this book carries into Chapter 13's verification matrix; each line names its source and the test that verifies it.

**Table 5.5** — EOSAT-1 detector requirements and their verification.

| ID | Requirement | Value | Basis | Verification |
|---|---|---|---|---|
| DET-01 | Format | 4 lines × 8192 px, 5.5 µm pitch, one die | `payload.yaml`; X-03 | Inspection of the device data and layout |
| DET-02 | Line spacing | 165 µm (30 px) between band lines | Chapter 8 (filter gap) | Inspection; measured band delay in test |
| DET-03 | QE at band centres | ≥ 0.45 / 0.60 / 0.58 / 0.30 | X-04 | PTC with calibrated radiometer, EMVA 1288 [EMVA1288-L] |
| DET-04 | Read noise | ≤ 25 e⁻ rms at the flight pixel rate | X-04 | PTC intercept |
| DET-05 | Full well (linear range) | ≥ 40 000 e⁻ | X-04 | PTC saturation; linearity test |
| DET-06 | Dark signal at −15 °C | ≤ 200 e⁻/s (BOL) | X-04 | Dark frames in thermal vacuum at three temperatures |
| DET-07 | Dark-current doubling temperature | report; 7 K assumed | Section 5.4 | Dark frames at −20, −15, −10, 0 °C |
| DET-08 | ADC | 12 bit, read noise ≥ 2 DN | `payload.yaml`; Section 5.6 | PTC |
| DET-09 | CTE (if CCD) | ≥ 0.99999877 per transfer at EOL, single port | Section 5.2.1; P1-DR-05 | Proton test to D3 fluence with margin; X-ray or EPER test |
| DET-10 | Radiation tolerance | TNID test to 4.63 × 10⁹ p/cm² (10 MeV eq.) × margin | D3 | Proton test |

*[Source: this chapter; the verification methods follow ECSS-E-ST-10-02 [ECSS-E-ST-10-02]]*

The requirements are stated so that each can be measured: a PTC in a thermal-vacuum chamber verifies DET-03 to DET-08 in one campaign, which is how Chapter 13 plans the detector test.

---

## Summary

Silicon absorbs blue light in a fraction of a micrometre and NIR light over tens of micrometres, so EOSAT-1's blue QE is set by front-surface losses and its 865 nm QE of 0.30 by a collection depth of about 9 µm. The linear camera model of EMVA 1288 gives the SNR from four parameters, all of which a photon-transfer measurement recovers: a synthetic PTC from the X-04 model returned the gain within 0.14 % and the QE within 0.2 %. At the typical ocean radiance and the 4.098 ms dwell the three visible bands are shot-limited (SNR 88–132) and the 865 nm band is partly read-limited (SNR 39.5, read noise 23 % of the variance). Dark current is negligible at the setpoint and still only a seventh of the read noise uncooled, so the cooler serves offset and responsivity stability and end-of-life margin; hot pixels and their columns are the radiation effect that cooling most reduces. Three years of displacement damage behind 2.5 mm of aluminium raise the mean dark current by 16 %, but a CCD's long serial register could lose several per cent of its charge if CTI rises to 10⁻⁵, which finding P1-DR-05 puts to the author. TDI could lift the 865 nm band to SNR 100 with six stages, but only at a line rate matched to the ground speed.

---

## Problems

**5.1** Compute the fraction of 865 nm photons absorbed in a 5 µm collection depth of silicon at 300 K, and the QE this implies for a sensor with $(1-R)F$ = 0.9.

**5.2** Generate a synthetic photon-transfer data set from the X-04 model at 560 nm (offset 100 DN, 12 bit, full well 40 000 e⁻, 20 000 pixels per frame, two frames per level) and recover $K$, $\sigma_d$ and $\eta$ with the EMVA 1288 method, fitting between zero and 70 % of saturation.

**5.3** How many TDI stages does EOSAT-1 need to reach SNR 100 at 865 nm at full resolution with charge-domain summation, and with digital summation?

**5.4** Show how much of EOSAT-1's 15 W cooler is justified by dark current alone at the 4.098 ms dwell: compare the 865 nm SNR uncooled (+11.5 °C) and at −15 °C, and state the input power the simulator's cooler law needs at −15 °C.

**5.5** Compute the CTE needed for less than 1 % charge loss across 8192 transfers, and across 4096.

**5.6** Using the displacement damage dose from D3 and the damage rate of [EMBERGER2024], estimate the increase in mean dark current at −15 °C after three years, and the resulting end-of-life dark rate.

**5.7** HawkEye uses a CCD with 10 µm pixels [HAWKEYE]. At the same f-number and radiance, how much more signal per pixel does it collect than EOSAT-1's 5.5 µm pixel?

**5.8** Compute the dark-current doubling temperature at −15 °C from the generation-current law with $E_g$ = 1.12 eV, and compare it with the diffusion-current law.

### Answers

**5.1** 0.204 absorbed; QE 0.183.

**5.2** $K$ = 0.1023 DN/e⁻ (true 0.1024), $\sigma_d$ = 24.95 e⁻ (true 25.02 e⁻), $\eta$ = 0.601 (true 0.600), with the script's seed; other seeds scatter by a few tenths of a per cent.

**5.3** $M$ = 6 (SNR 108.0) for charge-domain; $M$ = 7 (SNR 104.5) for digital.

**5.4** SNR 39.43 uncooled against 39.50 at −15 °C (0.2 % change); dark noise justifies almost none of it. The cooler law needs 11.14 W at −15 °C.

**5.5** CTE ≥ 0.99999877 (8192); ≥ 0.99999755 (4096).

**5.6** +31.7 e⁻/s; end-of-life rate 232 e⁻/s (factor 1.16).

**5.7** (10/5.5)² = 3.31 times.

**5.8** 6.71 K (generation); 3.35 K (diffusion).

---

## Sources cited in this chapter

EMVA1288-G, EMVA1288-L, ECSS-E-ST-10-12, PVEDU-SI, PLANET-SPECS, SIMERA-TS100, KNIGHT2014, EMBERGER2024, ECSS-E-HB-31-01-14, ECSS-E-HB-10-12, RD50-NIEL, IOCCG-13, ECSS-E-ST-10-02, HAWKEYE, ECSS-E-ST-10 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). The editor's series baseline of shared EOSAT-1 values [EOSAT1_SERIES_BASELINE]. Volumes of this series cited by number: D3, *Space Environment*. EOSAT-1 configuration files and simulator models are cited where used.

# Chapter 7 — The MTF and the Image-Quality Budget

> **Recommended background.** ECSS-E-ST-60-10C, *Control performance* [ECSS-E-ST-60-10], and its handbook ECSS-E-HB-60-10A [ECSS-E-HB-60-10], for the pointing error indices; Kohm's description of the slanted-edge MTF method used for OrbView-3 [KOHM2004]; the diffraction MTF of Chapter 4 and the detector of Chapter 5. This chapter turns those into one image-quality budget, passes its allocations to volumes S4, *Attitude Determination and Control*, S1, *Spacecraft Structures*, and S2, *Spacecraft Thermal Control*, and prepares the image-quality tests of Chapters 13 and 14.

Chapter 4 asked how sharp an image the lens forms. This chapter asks how sharp an image the instrument delivers, once the detector has sampled it, the spacecraft has moved during the exposure, the platform has vibrated and the focus has drifted. The tool that makes the question tractable is the modulation transfer function (MTF): if each blurring process acts as a linear filter, the system MTF is the product of the component MTFs, and an image-quality budget can be written, allocated and verified like a mass budget. The chapter builds EOSAT-1's budget across and along track, re-expresses the spacecraft's pointing performance in image terms, separates three quantities the payload manual merges (pointing error, pointing stability and pointing knowledge), and shows how the MTF is measured on orbit from an edge.

## Learning outcomes

By the end of this chapter you will be able to:

1. Build a system MTF from optics, detector, smear, jitter, defocus and electronics terms.
2. Convert ECSS-E-ST-60-10 pointing-performance indices into jitter and smear MTF and into geolocation error.
3. Allocate an image-quality budget and pass requirements to AOCS, structures and thermal.
4. Relate MTF and SNR to the usefulness of an image and to ocean-colour product quality.
5. Estimate the MTF on orbit from edges and state the uncertainty of the estimate.

---

## 7.1 Linear systems view of an imager

An imager maps the radiance field of the scene $o(x, y)$ into an image $i(x, y)$. If the mapping is linear and shift-invariant, the image is the convolution of the scene with the point-spread function (PSF) $h$ of the whole system:

$$i(x, y) = (o * h)(x, y)$$

and in the frequency domain the convolution becomes a product, $I(\xi, \eta) = O(\xi, \eta) \, H(\xi, \eta)$. The optical transfer function $H$ is complex; its modulus normalised to one at zero frequency is the MTF, the factor by which the contrast of a sinusoidal pattern of spatial frequency $\xi$ is reduced [MIT-2.71]. Each blurring process in the chain (diffraction, aberrations, the finite pixel, motion during the exposure, vibration) has its own PSF, so the system PSF is their convolution and the system MTF their product:

$$\mathrm{MTF_{sys}}(\xi) = \prod_k \mathrm{MTF}_k(\xi)$$

Two conditions make this exact: each process must be linear (the detector must be operated below saturation, and the processes must not interact), and the system must be shift-invariant over the region of interest (true within an isoplanatic patch of the field). Sampling breaks shift-invariance: a pixelated detector responds differently to an edge depending on where the edge falls relative to the pixel grid. The MTF budget therefore describes the system before sampling, and aliasing is treated separately.

The frequency of interest is the detector Nyquist frequency $\xi_N = 1/(2p)$, the highest frequency a pixel grid of pitch $p$ can represent without aliasing. For EOSAT-1's 5.5 µm pitch it is 90.91 cycles/mm at the focal plane, or 0.5 cycles per pixel. Image-quality requirements are commonly stated as MTF at Nyquist, and this chapter follows that practice, working in cycles per pixel throughout.

---

## 7.2 Component MTFs

Figure 7.1 shows where this section ends up: each component MTF of EOSAT-1's imager from zero to Nyquist, and their product, at 443 and 865 nm. The subsections derive the components one at a time, and Section 7.4 turns them into the budget.

![Figure 7.1](figures/out/fig_P1_07_1_mtf_budget.png)

**Figure 7.1** — Component and system MTF from zero to the detector Nyquist frequency at 443 and 865 nm, (a) across track and (b) along track. Dotted lines are the diffraction MTFs; the along-track system curve includes the 0.864 pixel smear.

*[Source: `figures/scripts/fig_P1_07_1_mtf_budget.py`]*

### 7.2.1 Optics: diffraction and aberrations

A circular aperture without obscuration has the diffraction MTF

$$\mathrm{MTF_{diff}}(\xi) = \frac{2}{\pi} \left[\arccos x - x \sqrt{1 - x^2}\right], \qquad x = \frac{\xi}{\xi_c}, \quad \xi_c = \frac{1}{\lambda N}$$

Chapter 4 derives it as the normalised autocorrelation of the pupil and checks it numerically. At EOSAT-1's Nyquist frequency, with N = 2.8 [EXTENSION X-02], it is 0.857, 0.819, 0.786 and 0.722 at 443, 560, 665 and 865 nm (`NUMBERS.md` H4). Aberrations and fabrication errors reduce it further. Before a design exists, the payload engineer carries an allocation: extension A-01 assigns a factor of 0.75 at Nyquist [ASSUMPTION A-01]. Chapter 4's wavefront-error budget (60 nm rms total from design, fabrication, alignment and environment) gives a mean ratio to diffraction of 0.82 at 443 nm rising to 0.88 at 865 nm, with a worst case of 0.725 at 443 nm among random mixes of the terms, so 0.75 is a fair planning value. Between zero and Nyquist this chapter shapes the aberration term as a Gaussian passing through 0.75 at 0.5 cycles/pixel, a common model for many small random errors.

### 7.2.2 Detector aperture and diffusion

A square pixel of width $a$ with uniform response integrates the image over its area, so its MTF is

$$\mathrm{MTF_{det}}(\xi) = \left|\frac{\sin(\pi a \xi)}{\pi a \xi}\right| = |\mathrm{sinc}(a\xi)|$$

For 100 % fill ($a = p$) this is $2/\pi$ = 0.637 at Nyquist. A smaller active area (a front-illuminated pixel with metal shading, Chapter 5) raises the aperture MTF but loses signal; charge diffusion, the lateral spread of carriers generated deep in the silicon before they are collected, lowers it, and most at long wavelengths, where photons are absorbed deep (Table 5.1). Diffusion at 865 nm in a front-illuminated device can cost several per cent of MTF at Nyquist; it is folded here into the A-01 allocation and measured in Chapter 13.

### 7.2.3 Linear motion smear

During the integration time $t$ the image moves across the detector. In a pushbroom, the along-track motion is the wanted scan, and the image moves $s = v_\mathrm{img} t$ pixels during each exposure. A uniform motion of $s$ pixels convolves the image with a rectangle of width $s$, so

$$\mathrm{MTF_{smear}}(\xi) = |\mathrm{sinc}(s \xi)|$$

EOSAT-1's image moves at the velocity-matched rate of 210.9 pixels per second at 513 km (H2). With the nominal 4.098 ms dwell [EXTENSION X-07], $s$ = 0.864 pixel and the smear MTF at Nyquist is 0.720. The limit $t \to 0$ gives an MTF of one, and $s$ = 1, 2 pixels give 0.637 and 0 (Problem 7.1). Smear acts only along track; across track the image does not move, apart from the small Earth-rotation drift of Chapter 5.

### 7.2.4 Jitter: Gaussian and sinusoidal

Line-of-sight motion that is fast compared with the dwell, from reaction wheels, cryocooler compressors or structural modes, blurs the image in both directions. If the motion within one dwell is random with a Gaussian distribution of standard deviation $\sigma$ pixels, the PSF is a Gaussian and

$$\mathrm{MTF_{jit}}(\xi) = \exp(-2\pi^2 \sigma^2 \xi^2)$$

At Nyquist, $\sigma$ = 0.10 pixel gives 0.952, the value of extension A-02 [ASSUMPTION A-02]. Inverting the formula, an MTF of 0.95 needs $\sigma \le$ 0.102 pixel and 0.90 needs $\sigma \le$ 0.146 pixel.

A single sinusoidal vibration of amplitude $a$ pixels behaves differently. If many periods fit in the dwell, the position is distributed as an arcsine and the MTF is the Bessel function $J_0(2\pi a \xi)$. If the period is long compared with the dwell, the image moves only part of a cycle during one exposure and the blur depends on the phase at which the exposure starts. The general case is computed by averaging the complex exponential of the position over the dwell and then over a uniform starting phase:

$$\mathrm{MTF}(\xi, \phi) = \left|\frac{1}{t} \int_0^t \exp\left[i 2\pi \xi \, a \sin(2\pi f \tau + \phi)\right] \mathrm{d}\tau\right|$$

Figure 7.2 shows three cases for a 0.2 pixel amplitude, whose rms is 0.141 pixel. At 50 Hz only a fifth of a period fits in the 4.098 ms dwell, so the image is little blurred (mean MTF 0.987, ranging from 0.975 to 0.999 with phase), but successive lines are displaced relative to each other, which appears as a wavy geometric distortion; at 500 Hz and 5 000 Hz the MTF converges to the $J_0$ limit of 0.904. The distinction between blur within a line and displacement between lines is exactly the distinction ECSS-E-ST-60-10 draws between error indices over different time windows (Section 7.3).

![Figure 7.2](figures/out/fig_P1_07_2_jitter.png)

**Figure 7.2** — Jitter MTF at Nyquist against rms jitter within one dwell for random (Gaussian) motion, with the A-02 allocation of 0.10 pixel, and three sinusoidal cases of 0.2 pixel amplitude at 50, 500 and 5 000 Hz (bars show the range over starting phase).

*[Source: `figures/scripts/fig_P1_07_2_jitter.py`; `analysis/ch07_mtf_budget.py` block M4]*

### 7.2.5 Defocus and electronics

Defocus by $\delta z$ at the focal plane adds a wavefront error whose effect on the MTF Chapter 4 computes. The depth of focus for a quarter-wave criterion is $\pm 2\lambda N^2$, which for EOSAT-1 is ±6.9 µm at 443 nm and ±13.6 µm at 865 nm (H4). Inside that range the MTF loss at Nyquist is a few per cent, and the budget carries it within A-01; Chapter 12 turns the focus range into a temperature range for the lens barrel and the structure.

Electronic terms are small for a modern detector chain. A CCD's analogue chain has a finite bandwidth that slightly blurs adjacent pixels along the readout direction, and crosstalk between neighbouring pixels in CMOS acts similarly. Ground processing adds its own MTF when it resamples the image to a map grid: bilinear interpolation, for example, multiplies the MTF by a further sinc² term. These are carried in the Level-1 product specification and left out of the instrument budget.

---

## 7.3 Pointing performance as image quality

### 7.3.1 ECSS error indices

ECSS-E-ST-60-10 defines pointing performance through error indices that differ in what is averaged and over what time [ECSS-E-ST-60-10]. For an error signal $e(t)$ (the angle between the actual and the desired direction):

- the **absolute performance error (APE)** is the instantaneous error itself;
- the **mean performance error (MPE)** is the mean of the error over a time window $\Delta t$;
- the **relative performance error (RPE)** is the instantaneous error relative to its mean over the window, $e(t) - \overline{e}_{\Delta t}$;
- the **performance drift error (PDE)** and **performance reproducibility error (PRE)** compare window means separated in time, within one observation and between observations.

Each index is stated with a probability level (for example 99.73 %, the 3σ level for a Gaussian) and an interpretation: temporal (over time for one system), ensemble (over many systems) or mixed [ECSS-E-HB-60-10]. Knowledge errors (the difference between the actual and the estimated attitude) have a parallel set: absolute knowledge error (AKE) and its relatives.

For a payload engineer each index maps to one image-quality effect:

- **RPE over one dwell** blurs the pixel. It is the jitter term of Section 7.2.4.
- **PDE over a scene** (a few seconds, the length of a strip) distorts the image geometrically: lines are displaced relative to each other.
- **APE, or MPE over the scene,** shifts the whole image on the ground: pointing error becomes geolocation error if it is not known.
- **AKE** is what remains after ground processing uses the attitude estimate, and it sets the geolocation accuracy of the product.

Figure 7.3 shows the indices on a synthetic attitude history built from a constant bias, a slow drift, a control-loop wander, a 47 Hz wheel-induced vibration and white noise; the amplitudes are illustrative, chosen so that the APE is comparable with EOSAT-1's FINE_POINT figure. Over 20 s sampled at 10 kHz, the APE at 99.73 % is 0.0079°, the MPE over one 4.1 ms window 0.0077° (nearly all of the error is slow), and the RPE within one dwell only 6.32 µrad (2.10 µrad rms). The APE of 137 µrad is 22 times the RPE. Ratios of this order are typical of stabilised spacecraft, whose slow errors are far larger than their fast ones.

![Figure 7.3](figures/out/fig_P1_07_3_error_indices.png)

**Figure 7.3** — ECSS-E-ST-60-10 error indices on a synthetic attitude-error history. (a) 20 s of error with its APE at 99.73 %. (b) 50 ms of the same history about the mean of each 4.1 ms window; the RPE within one dwell is about a twentieth of the APE.

*[Source: `figures/scripts/fig_P1_07_3_error_indices.py`; `analysis/ch07_mtf_budget.py` block M7 (synthetic, illustrative)]*

### 7.3.2 Pointing error, stability and knowledge

Blur, geometry and geolocation lead to requirements of very different difficulty. For EOSAT-1, with an IFOV of 65.09 µrad and a 4.098 ms dwell:

- **Blur.** For 0.1 pixel of motion within one dwell, the attitude rate must stay below 0.1 × 65.09 µrad / 4.098 ms = 1.588 mrad/s, or 0.0910 °/s. Uniform rate within a dwell is benign; what blurs is the random part, which is the A-02 jitter allocation of 6.51 µrad rms (1.34 arcsec), 3.34 m on the ground.
- **Geometry.** For less than one pixel of shear across the default 2 048-line strip (8.39 s at 244 Hz), the drift of the line of sight must stay below 65.09 µrad / 8.39 s = 7.75 µrad/s, or 4.44 × 10⁻⁴ °/s. This is the hardest of the three in rate terms, and it is a requirement on the slow part of the attitude error, which ground processing can correct if the attitude is known well enough.
- **Geolocation.** EOSAT-1's FINE_POINT mode has a pointing error of 0.007° (1σ) (`aocs.yaml`), which at 513 km is 62.7 m, or 1.88 GSD (H6). If the attitude is known to the same level, geolocation is about two pixels; if only the control error is known, the image lands where it lands.

### 7.3.3 EOSAT-1's attitude-quality table re-expressed

The payload manual couples image quality to attitude error in a table (manual 06 §2.4): below 0.1° is "full quality, nominal GSD and MTF", 0.1–0.5° "acceptable, minor smearing", 0.5–1.0° "degraded, significant smearing", and above 1.0° "unusable". The FDIR rule PLD-02 aborts imaging above 1°. The telemetry parameter behind the table is `att_error` (0x0217), an absolute pointing error.

#### Worked Example 7.1 — The attitude-quality table in pixels

**Inputs.** Altitude 513 km (`orbit.yaml`); IFOV 65.09 µrad and GSD 33.39 m (H1); attitude errors of the table and of the AOCS modes (`aocs.yaml`: NOMINAL 0.020°, FINE_POINT 0.007°).

**Method.** Ground displacement $h \tan\theta$, expressed in GSD.

**Result.** Table 7.1 converts each attitude error into image displacement.

**Table 7.1** — Attitude error expressed as image displacement at 513 km.

| Attitude error | Ground displacement | In GSD | Manual 06 §2.4 description |
|---|---|---|---|
| 0.007° (FINE_POINT, 1σ) | 62.7 m | 1.88 | — |
| 0.020° (NOMINAL, 1σ) | 179.1 m | 5.36 | — |
| 0.1° | 895.4 m | 26.81 | boundary of "full quality" |
| 0.5° | 4 477 m | 134.08 | boundary of "acceptable" |
| 1.0° | 8 954 m | 268.17 | "unusable"; PLD-02 abort |

*[Source: `analysis/ch07_mtf_budget.py` block M3]*

**Sanity check.** The FINE_POINT row reproduces H6 (62.7 m, 1.88 GSD), and the 0.1° row H6's 895 m. Small-angle and tangent results agree to a fraction of a metre at these angles.

A constant attitude error of 0.1° does not smear the image at all: it moves it by 27 pixels. Smear comes from attitude *rate* during the dwell, and the 0.1 pixel blur limit corresponds to 0.091 °/s, a rate no stabilised spacecraft approaches. So the table's first column measures pointing error, while its descriptions speak of smearing, which is stability. The descriptions are also optimistic about geolocation, because an image displaced by 27 GSD with the displacement unknown cannot be overlaid on a map or a previous image to the accuracy the current-mapping objective needs.

> **Design-review finding P1-DR-06 — the attitude-quality table mixes pointing error and stability.**
> *Observation.* Manual 06 §2.4 grades image quality by absolute attitude error (`att_error`), but describes the grades as smearing. At 513 km, 0.1° is a displacement of 895 m (26.8 GSD) and produces no blur; blur needs a rate of order 0.09 °/s within one dwell.
> *Consequences.* An operator following the table would accept images displaced by tens of pixels as "full quality", and would believe that a 0.3° error blurs the image when it does not. The PLD-02 abort at 1° protects nothing that the image-quality budget depends on.
> *Options.* (a) Replace the table with two criteria: a stability criterion (body rate below 0.01 °/s during the acquisition, a factor of 9.1 inside the blur limit and achievable in NOMINAL and FINE_POINT) and a geolocation criterion (attitude knowledge error below 0.01°, which is 89.5 m or 2.68 GSD, for map-registered products). (b) Keep the table as a training simplification but relabel the grades as geolocation quality, with the pixel equivalents of Table 7.1. (c) Leave the table and add a note in O1's payload cards.
> *Recommendation.* (a), passing the stability criterion to S4 and the knowledge criterion to the ground processing; this book uses those criteria from here on. The decision belongs to the author; nothing in `sim/` is changed.

---

## 7.4 The EOSAT-1 image-quality budget

### 7.4.1 Across- and along-track MTF at Nyquist

#### Worked Example 7.2 — System MTF at Nyquist

**Inputs.** Diffraction at N = 2.8 [EXTENSION X-02]; aberration and fabrication factor 0.75 [ASSUMPTION A-01]; square pixel with 100 % fill, 5.5 µm (`payload.yaml`); smear 0.864 pixel from the 4.098 ms dwell and the 210.9 Hz image rate [EXTENSION X-07; H2]; jitter 0.10 pixel rms [ASSUMPTION A-02].

**Method.** Multiply the component MTFs at 0.5 cycles/pixel; across track without smear, along track with it. Compute the curves from zero to Nyquist (Figure 7.1).

**Result.** Table 7.2; Figure 7.1 shows the curves.

**Table 7.2** — EOSAT-1 MTF budget at Nyquist (0.5 cycles/pixel, 90.91 cycles/mm).

| Term | 443 nm | 560 nm | 665 nm | 865 nm | Basis |
|---|---|---|---|---|---|
| Diffraction, N = 2.8 | 0.857 | 0.819 | 0.786 | 0.722 | X-02; Chapter 4 |
| Aberration and fabrication | 0.75 | 0.75 | 0.75 | 0.75 | A-01; Chapter 4 WFE budget |
| Detector aperture | 0.637 | 0.637 | 0.637 | 0.637 | `payload.yaml` pitch |
| Jitter 0.10 px rms | 0.952 | 0.952 | 0.952 | 0.952 | A-02, allocated to S4 |
| **System, across track** | **0.389** | **0.372** | **0.357** | **0.328** | product |
| Smear 0.864 px | 0.720 | 0.720 | 0.720 | 0.720 | X-07; H2 |
| **System, along track** | **0.280** | **0.268** | **0.257** | **0.236** | product |

*[Source: `analysis/ch07_mtf_budget.py` block M1; equal to `NUMBERS.md` H4]*

**Sanity check.** The detector term equals $2/\pi$; the smear term tends to one as the dwell tends to zero; the system values reproduce H4. Across track the instrument is detector-limited: the detector term is the smallest, and diffraction, with Q = λN/p between 0.23 and 0.44, removes only 14–28 %.

Along track the budget needs one more idea. At the configured 244 Hz the along-track sample spacing is 28.86 m, smaller than the 33.39 m cross-track GSD, because the line rate was sized for the retired 450 km altitude (H2; open question Q5). The along-track Nyquist frequency on the ground is therefore 17.32 cycles/km against 14.97 across track. Measured in along-track samples rather than in pixel widths, the smear is exactly one sample, because the integration lasts exactly one line period, and the smear MTF at the along-track sampling Nyquist frequency is 0.637. The oversampling therefore raises the frequency the samples can represent but also blurs it by a full sample. Quoting MTF at the across-track Nyquist frequency in both directions, as Table 7.2 does, is the convention that lets the two directions be compared on the ground; Problem 7.4 works the other convention.

A useful number to carry is the ratio of along- to across-track MTF, 0.720. Users of the images see it as a slight softness in the flight direction, and ground processing that resamples to square pixels inherits it.

### 7.4.2 Aliasing and the sampling parameter

The MTF budget describes the image before sampling, and Table 7.2 stops at Nyquist. The optics and the detector aperture pass frequencies above Nyquist as well, and the pixel grid folds them back to lower frequencies, where they appear as false detail: a ground pattern at 0.75 cycles/pixel is recorded as a pattern at 0.25 cycles/pixel. How much of this happens depends on the sampling parameter $Q = \lambda N / p$ that Chapter 4 introduced. At $Q$ = 2 the optical cutoff falls exactly at Nyquist and nothing aliases; EOSAT-1's $Q$ of 0.23 at 443 nm to 0.44 at 865 nm means the optical cutoff lies four to nine times beyond Nyquist, and the detector aperture, rather than diffraction, is what suppresses the high frequencies.

The across-track system MTF of Table 7.2, evaluated at 0.75 cycles/pixel, is 0.111 at 443 nm and 0.083 at 865 nm. Those are the contrasts with which scene detail at 0.75 cycles/pixel is folded onto 0.25 cycles/pixel, where the true system MTF is 0.768 and 0.712. The aliased component is therefore 14.4 % of the true component at 443 nm and 11.6 % at 865 nm. For ocean scenes, which contain little energy at the pixel scale apart from waves, glint and ship wakes, this is acceptable; for land scenes with regular field patterns it produces visible moiré, which is the price of a detector-limited design. A system designed for $Q$ near 1, as many high-resolution imagers are, trades some MTF at Nyquist for less aliasing. Along track the 1.157 oversampling and the one-sample smear together suppress aliasing further.

*[Source: `analysis/ch07_mtf_budget.py` block M10]*

### 7.4.3 Allocations to S4, S1 and S2

An image-quality budget is useful only if its terms become requirements on the people who control them. Table 7.3 lists what P1 passes on.

**Table 7.3** — Image-quality allocations passed from P1 to the platform volumes.

| To | Requirement | Value | Derivation |
|---|---|---|---|
| S4 *Attitude Determination and Control* | Line-of-sight jitter within one dwell (RPE, 4.1 ms window) | ≤ 6.5 µrad rms (0.10 px), all sources | A-02; MTF 0.952 at Nyquist |
| S4 | Body rate during acquisition | ≤ 0.01 °/s | P1-DR-06; 1/9.1 of the 0.1 px blur limit |
| S4 | Line-of-sight drift over a 2 048-line strip (PDE) | ≤ 7.75 µrad/s, or correctable with knowledge | Section 7.3.2 |
| S4 | Attitude knowledge for geolocation (AKE) | ≤ 0.01° (1σ) | P1-DR-06; 2.68 GSD |
| S1 *Spacecraft Structures* | Lens-to-detector despace stability under launch and thermal loads | within the depth of focus, ±6.9 µm at 443 nm | H4; Chapter 12 |
| S1 | No structural mode of the instrument mount inside the reaction-wheel speed range without isolation | first mode above wheel and cooler excitation | Section 7.2.4 |
| S2 *Spacecraft Thermal Control* | Lens-barrel temperature range for focus | per Chapter 12 focus budget | depth of focus |
| S2 | FPA regulation | as `tcs.yaml` (0.5 K 3σ) | Chapter 5 |

*[Source: this chapter, with values from `analysis/ch07_mtf_budget.py` blocks M2 and M3]*

#### Worked Example 7.3 — Is a 6.5 µrad jitter allocation plausible?

**Inputs.** Jitter allocation 6.51 µrad rms within 4.098 ms [ASSUMPTION A-02]. Star-tracker noise-equivalent angle 6 arcsec cross-boresight and gyro angle random walk 0.001 °/√s (`aocs.yaml: sensors`).

**Method.** A scale check only. Convert the sensor noise figures to angles over the dwell and compare.

**Result.** The star tracker's 6 arcsec is 29.1 µrad per measurement, 4.5 times the jitter allocation. The gyro's random walk accumulates 0.001° × √0.004098 s = 1.12 µrad over one dwell, 0.17 times the allocation.

**Sanity check.** The comparison says only that the gyro could sense motion at the allocation level and the star tracker could not; neither sensor causes jitter. Jitter comes from actuators and mechanisms (reaction-wheel imbalance, the cryocooler's compressor, any moving part), and the attitude controller cannot remove it above its bandwidth. The configuration does not define a jitter prediction, so A-02 remains an allocation that S4 must meet with a disturbance analysis; a Stirling-class cooler (Chapter 5 §5.4.2; Chapter 12 finding P1-DR-15) is a candidate disturbance that a thermoelectric cooler would not be.

---

## 7.5 MTF, SNR and image usefulness

MTF and SNR trade against each other at almost every design choice. A longer dwell raises SNR and lowers the along-track MTF; a larger aperture raises both until aberrations take over; aggregation raises SNR by $\sqrt{n}$ and lowers the effective resolution by $\sqrt{n}$; and ground sharpening restores MTF at the expense of amplified noise. Whether a feature can be seen depends on the product of its contrast, the MTF at its spatial frequency and the SNR. A weak front between two water masses can vanish into the noise of single pixels and emerge clearly once the image is aggregated, because aggregation gains more in SNR than it loses in MTF at the front's scale; a sharp, bright plume edge behaves the other way.

For ocean colour the two quantities matter at different scales. Chlorophyll retrieval at 1 km needs SNR well above 600–1000 at $L_\mathrm{typ}$ (Chapter 6) and is insensitive to MTF at the pixel scale, because the product averages hundreds of pixels; what matters there is stray light and adjacency, which are low-frequency failures of the MTF (Chapter 12). Mapping current boundaries and coastal plumes at full resolution needs MTF near Nyquist and accepts lower SNR, because the features have high contrast. EOSAT-1's mission statement, ocean colour for current monitoring, asks for both, and the budget keeps both its 0.33–0.39 across-track MTF and its aggregated SNR margins.

The commanded integration time is the operator's lever on this trade.

#### Worked Example 7.4 — Reallocating for along-track MTF 0.3 at 865 nm

**Inputs.** Table 7.2; the SNR model of Chapter 6.

**Method.** Find which single term could raise the 865 nm along-track MTF from 0.236 to 0.30.

**Result.** Removing the jitter term entirely gives only 0.248, so jitter cannot do it. Raising the aberration factor from 0.75 to 0.953 would do it, but that is close to a perfect lens. Shortening the dwell to 2.19 ms (smear 0.462 pixel) does it, at a cost in pixel SNR at 865 nm from 39.50 to 26.32. The simulator's 2.0 ms default gives 0.305 along track and SNR 24.70.

**Sanity check.** At 2.19 ms the smear MTF is 0.30/0.328 = 0.915, and $\mathrm{sinc}(0.462/2)$ = 0.915.

---

## 7.6 Measuring MTF from edges

On orbit there is no test target, but there are edges: coastlines, bridges, agricultural field boundaries, dedicated tarps on calibration sites, and the edge of the Moon. The slanted-edge method recovers the MTF from an image of a straight edge tilted by a few degrees to the pixel grid [KOHM2004]. Because the edge crosses each row at a slightly different sub-pixel position, projecting all pixels onto the normal to the edge gives an edge-spread function (ESF) sampled much more finely than the pixel pitch. Differentiating the ESF gives the line-spread function (LSF), and the modulus of its Fourier transform, normalised at zero frequency, is the MTF in the direction normal to the edge.

The steps are:

1. Locate the edge in each row (here, the half-level crossing of a three-row average) and fit a straight line to the positions; the fitted slope gives the edge angle.
2. Compute each pixel's signed distance from the fitted edge and bin the pixel values in bins a quarter of a pixel wide.
3. Differentiate the binned ESF to obtain the LSF, apply a window to suppress noise in the tails, and take the Fourier transform.
4. Correct for the finite-difference derivative (a sinc of the bin width) and read the MTF at Nyquist.
5. Calibrate the estimator's bias with synthetic edges of known MTF, as Kohm did for OrbView-3 [KOHM2004].

#### Worked Example 7.5 — Slanted-edge MTF on a synthetic EOSAT-1 image

**Inputs.** The across-track system MTF of Table 7.2 at 865 nm (truth 0.328 at Nyquist). A synthetic image 100 rows × 40 columns of a 5° edge between 600 and 2 044 e⁻ (the 865 nm $L_\mathrm{typ}$ signal), with Poisson shot noise and 25 e⁻ read noise.

**Method.** Generate the ESF from the model MTF, sample it at each pixel's distance from the edge, add noise, and apply steps 1–4. Repeat for 40 noise realisations.

**Result.** The fitted edge angle is 4.99°. The recovered MTF at Nyquist is 0.308 ± 0.021 (mean ± standard deviation over 40 trials) against the true 0.328, a bias of −0.020. Figure 7.4 shows one realisation.

**Sanity check.** At low frequency the estimate follows the model closely (Figure 7.4d); the bias at Nyquist is negative, as expected from the smoothing of the binned ESF and the window, and is of the same order as the scatter. A bias measured this way is subtracted from flight estimates, which is the point of step 5.

![Figure 7.4](figures/out/fig_P1_07_4_slanted_edge.png)

**Figure 7.4** — Slanted-edge MTF estimation on a synthetic 865 nm EOSAT-1 image: (a) the image, (b) the edge-spread function in quarter-pixel bins, (c) the line-spread function, (d) the recovered MTF against the model.

*[Source: `figures/scripts/fig_P1_07_4_slanted_edge.py`; `analysis/ch07_mtf_budget.py` block M8; method [KOHM2004]]*

The worked example also sizes the measurement. A standard deviation of 0.021 from one 100 × 40 pixel edge is 6 % of the value, so verifying an MTF requirement to a few hundredths needs several edges or a larger target. On orbit, EOSAT-1's 33 m pixels need edges hundreds of metres long and straight; coastlines rarely qualify, but large agricultural fields and dedicated targets do. Chapter 13 applies the same method in the laboratory with a knife-edge target in a collimator, where the SNR can be made high, and Chapter 14 repeats it on orbit during commissioning to confirm that launch did not move the focus.

---

### 7.6.1 Verifying the budget through the life cycle

The budget of Table 7.2 is verified in stages that follow the ECSS verification methods of analysis, test and review [ECSS-E-ST-10-02]. At the preliminary design review it is verified by analysis: the diffraction and detector terms are exact, and the aberration and jitter terms are allocations. At the critical design review the ray-traced lens design replaces A-01 with computed MTF across the field and band (Chapter 4), and S4's disturbance analysis replaces A-02 with a predicted jitter spectrum, which this chapter's sinusoidal-jitter calculation turns into MTF. At instrument level the MTF is measured with a knife edge or slanted edge in a collimator, across the field and in each band, at the operating temperature in thermal vacuum, because focus depends on temperature (Chapter 13). After launch, the slanted-edge method on natural or deployed targets confirms that launch loads did not shift the focus (Chapter 14). The smear term is verified by commanding: it follows directly from the integration time and the line rate that the operator sets, so the commanded dwell belongs in the imaging procedure that O1's payload cards describe.

## Summary

The system MTF is the product of component MTFs as long as each process is linear and shift-invariant. EOSAT-1's budget at the detector Nyquist frequency gives 0.389 to 0.328 across track and 0.280 to 0.236 along track (443 to 865 nm), detector-limited across track and smear-limited along track; the along-track samples are 28.86 m apart at the configured 244 Hz and the smear equals one of them. The ECSS-E-ST-60-10 error indices separate three requirements that the payload manual merges: blur depends on the random error within one dwell (a 6.5 µrad allocation to S4), geometric distortion on the drift over a strip (7.75 µrad/s), and geolocation on the absolute error and its knowledge (0.007° is 1.88 GSD). Re-expressed in pixels, the manual's 0.1° "full quality" threshold is a 27-pixel displacement with no blur, which finding P1-DR-06 proposes to replace with separate stability and knowledge criteria. The slanted-edge method recovers the MTF at Nyquist from a synthetic EOSAT-1 edge to 0.308 ± 0.021 against a true 0.328, which sets how many edges the verification of Chapters 13 and 14 needs.

---

## Problems

**7.1** Derive the MTF of uniform linear smear and evaluate it at Nyquist for smears of 0.5, 1 and 2 pixels.

**7.2** A reaction wheel causes a 50 Hz sinusoidal line-of-sight vibration of 0.2 pixel amplitude. Compute its MTF at Nyquist for EOSAT-1's 4.098 ms dwell, averaged over starting phase, and compare it with the high-frequency limit.

**7.3** Re-allocate the budget so that the along-track MTF at 865 nm reaches 0.30. Which term moves, by how much, and what does it cost?

**7.4** Show why oversampling along track by 1.157 changes the along-track Nyquist frequency on the ground, and compute the smear MTF at the along-track sampling Nyquist frequency.

**7.5** Write the jitter requirement P1 passes to S4 in ECSS-E-ST-60-10 terms, with its window and value in µrad and arcsec.

**7.6** Recover the MTF at Nyquist from noisy synthetic 865 nm edges (5°, 100 × 40 pixels) and estimate the bias and the uncertainty of the estimate.

**7.7** What rms jitter keeps the jitter MTF at Nyquist above 0.90?

**7.8** Express EOSAT-1's NOMINAL-mode pointing error of 0.020° as a ground displacement and in GSD.

### Answers

**7.1** $\mathrm{MTF} = |\mathrm{sinc}(s\xi)|$; at Nyquist 0.900, 0.637 and 0.000.

**7.2** Mean 0.987 (0.975 to 0.999 with phase); high-frequency limit $J_0(0.2\pi)$ = 0.904.

**7.3** The dwell: 2.19 ms (smear 0.462 px) gives 0.30, with SNR at 865 nm falling from 39.50 to 26.32. Jitter cannot (0.248 at zero jitter); the aberration factor would have to reach 0.953.

**7.4** Along-track spacing 28.86 m, Nyquist 17.32 cycles/km against 14.97 across; smear equals 1.0 sample, MTF 0.637 at the along-track sampling Nyquist.

**7.5** RPE within a 4.1 ms window ≤ 6.51 µrad rms (1.34 arcsec), all sources, at the stated probability; equivalent to 0.10 px and MTF 0.952 at Nyquist.

**7.6** 0.308 ± 0.021 against 0.328; bias −0.020.

**7.7** σ ≤ 0.146 pixel (9.5 µrad).

**7.8** 179.1 m, 5.36 GSD.

---

## Sources cited in this chapter

ECSS-E-ST-60-10, ECSS-E-HB-60-10, KOHM2004, MIT-2.71, ECSS-E-ST-10-02, ECSS-E-ST-10 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S1, *Spacecraft Structures*; S2, *Spacecraft Thermal Control*; S4, *Attitude Determination and Control*. EOSAT-1 configuration files and simulator models are cited where used.

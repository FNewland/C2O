# Chapter 4 — Image Quality: Aberrations and Diffraction

> **Recommended background.** Chapter 3 of this book; OpenStax *University Physics Volume 3* §4.5 (circular apertures and resolution); MIT OpenCourseWare 2.71 *Optics* (aberrations, Fraunhofer diffraction). Numbers in this chapter come from `analysis/ch04_diffraction.py`, `analysis/ch04_wfe_budget.py` and `analysis/ch04_focus.py`, listed in `analysis/NUMBERS_ch04.md`.

A paraxial layout says where the image forms and how large it is. It does not say how sharp it is. Sharpness is decided by the lens's aberrations, which bend real rays away from the paraxial ideal, and by diffraction, which spreads even a perfect lens's image of a point into a pattern whose size depends on wavelength and f-number. This chapter describes both, sets them against EOSAT-1's 5.5 µm pixels, and turns them into requirements a lens supplier can design to: a wavefront-error budget, a focus tolerance and a thermal-stability requirement on the lens barrel. Along the way it replaces the volume's provisional aberration allowance [ASSUMPTION A-01] with a budget, and finds that the lens's colour correction over 443 to 865 nm needs more than an ordinary achromat (finding P1-DR-04).

## Learning outcomes

By the end of this chapter, you will be able to:

1. Describe the five Seidel aberrations and chromatic aberration, and estimate their size to first order.
2. Relate wavefront error to Strehl ratio and MTF loss, and set a wavefront-error budget.
3. Compute the diffraction PSF and MTF of a circular and an obscured pupil, and the sampling parameter Q.
4. Model defocus and its tolerance (depth of focus) and relate it to thermal and launch stability.
5. Evaluate a lens design's MTF across field and wavelength with open tools.

---

## 4.1 Rays and wavefronts

A perfect lens converts the plane wavefront from a distant point into a spherical wavefront converging on the image point. A real lens produces a wavefront that departs from that reference sphere by a small optical path difference, the **wave aberration** $W$, a function of position in the exit pupil and of the field position of the image point. It is measured in units of length or in waves of the operating wavelength. Rays are normals to the wavefront, so a wavefront that is tilted locally sends rays to the wrong place. If the pupil coordinate $\rho$ is normalised to 1 at the pupil edge, the transverse ray error in the image plane is

$$\epsilon = -\frac{R}{a}\,\frac{\partial W}{\partial \rho}$$

where $R$ is the distance from the exit pupil to the image and $a$ the pupil radius. For an object at infinity $R/a \approx 2N$, so with $W$ in waves

$$\epsilon \approx -2N\lambda\,\frac{\partial W}{\partial \rho}$$

At F/2.8 and 665 nm, $2N\lambda$ = 3.72 µm: a wavefront whose slope reaches one wave per pupil radius moves rays by 3.72 µm, two-thirds of a pixel. That number sets the scale for the rest of the chapter. Geometrical ray tracing and wavefront analysis are two views of the same quantity [MIT-2.71]; the ray view is natural for large aberrations and the wave view for small ones, which is the regime a well-corrected instrument lens is in.

*[Source: MIT-2.71 (wave aberration, transverse ray aberration)]*

---

## 4.2 Third-order aberrations

### 4.2.1 Spherical aberration, coma, astigmatism, field curvature and distortion

Expanding $W$ in powers of the normalised field height $h$ and pupil coordinates $(\rho, \theta)$, and keeping the lowest-order terms that a rotationally symmetric lens can have, gives the five Seidel (third-order) aberrations:

$$W = W_{040}\rho^{4} + W_{131}h\rho^{3}\cos\theta + W_{222}h^{2}\rho^{2}\cos^{2}\theta + W_{220}h^{2}\rho^{2} + W_{311}h^{3}\rho\cos\theta$$

- **Spherical aberration** ($W_{040}$): rays through the edge of the pupil focus at a different distance from those near the axis. It is independent of field and, at a given focal length, grows as the fourth power of the aperture.
- **Coma** ($W_{131}$): off-axis images flare into a comet shape pointing towards or away from the axis; it grows linearly with field.
- **Astigmatism** ($W_{222}$): off-axis, the tangential and sagittal fans focus at different distances, so the best image is a short line or an ellipse.
- **Field curvature** ($W_{220}$): the best focus lies on a curved surface; on a flat detector the edge of the field is defocused.
- **Distortion** ($W_{311}$): image points are displaced radially, without blur, by an amount growing as the cube of the field; straight lines curve.

Figure 4.1 shows the spot pattern each term produces with one wave of coefficient at 665 nm and F/2.8. The maximum transverse errors are $2N\lambda$ times the maximum pupil slope of each term: 14.90 µm for spherical aberration (slope 4), 11.17 µm for coma (3), 7.45 µm for astigmatism and for field curvature (2), and a 3.72 µm shift for distortion. One wave of any of the blurring terms spreads the image over several 5.5 µm pixels. A lens for EOSAT-1 must therefore hold its residual aberrations to a fraction of a wave, which is the territory of wavefront analysis (Section 4.3).

![Figure 4.1](figures/out/fig_P1_04_1_seidel_spots.png)

**Figure 4.1** — Spot patterns for one wave of each Seidel aberration and of defocus (half a wave, for reference), at 665 nm and F/2.8, field direction vertical. The square is one 5.5 µm pixel. Distortion moves the image without blurring it.

### 4.2.2 Longitudinal and lateral colour across 443–865 nm

Glass refractive index falls with wavelength, so a single lens has a shorter focal length in the blue than in the red: **longitudinal colour**. Off axis the magnification also varies with wavelength: **lateral colour**, which displaces the images of different bands relative to each other. For EOSAT-1, whose four bands share one focal plane, both matter. Longitudinal colour defocuses some bands when others are in focus; lateral colour misregisters the bands at the edge of the field.

The scale of the problem is shown by two simple cases computed from Sellmeier dispersion formulae for a borosilicate crown and a dense flint of common catalogue types (the coefficients are assumptions for this estimate, flagged in NUMBERS_ch04.md for verification against a catalogue). A crown singlet with $f$ = 84.5 mm at 665 nm has a focal length of 82.585 mm at 443 nm and 85.242 mm at 865 nm, a spread of 2658 µm, nearly 400 times the ±6.9 µm depth of focus at 443 nm (Section 4.5). A thin achromatic doublet of the two glasses, with the powers chosen so that 443 and 865 nm come to the same focus, leaves a residual, the **secondary spectrum**: the 560 and 665 nm bands focus 235 µm and 208 µm short of the other two. The secondary spectrum is 33.8 times the 443 nm depth of focus.

> **Design-review finding P1-DR-04 — colour correction over 443–865 nm.**
> *Observation.* An achromat built from ordinary crown and flint glasses cannot hold all four bands within the depth of focus on one flat focal plane (secondary spectrum 235 µm against a ±6.9 µm depth of focus at 443 nm).
> *Options.* (a) An apochromatic design, using glasses with anomalous partial dispersion (fluorophosphate-class crowns, special flints) so that three or four wavelengths share a focus, which the ten-element form of X-01 has room for; (b) per-band focus compensation by giving each strip filter a different substrate thickness, since a plane plate of index $n$ and thickness $t$ moves the focus back by $t(1 - 1/n)$ (with an assumed fused-silica-class substrate of index 1.46, cancelling the 235 µm secondary spectrum needs a thickness difference of 745 µm between strips); (c) a slightly tilted or stepped focal plane, which is incompatible with the single-die detector of X-03.
> *Recommendation.* (a) as the baseline requirement on the lens supplier, with (b) kept as a fallback that the filter vendor can implement if the delivered lens's residual colour exceeds its budget; both are captured in the colour allocation of the wavefront budget (Section 4.3.2) and verified by through-focus measurements per band (Chapter 13). The decision belongs to the author (open question Q2); nothing in `sim/` is changed.

Lateral colour is specified separately. Registration within 0.2 pixel (PLR-09) at the edge of the line, 22.528 mm from the axis, allows a difference in image height between 443 and 865 nm of 1.10 µm, 49 parts per million of the image height. That is a tight requirement for a refractive lens and argues for a near-symmetric design about the central stop, which cancels lateral colour to first order (Chapter 3).

### 4.2.3 Distortion and its effect on geolocation

Distortion does not blur the image; it moves pixels. A distortion of 0.0244 % at the edge of the line moves the edge pixel by one pixel, 33 m on the ground, which would consume most of the 2 GSD geolocation requirement (PLR-10) if it were not known. Distortion is stable, however, and can be measured before launch on a collimator and refined in flight against landmarks, after which ground processing removes it. The requirement on the lens is therefore a requirement on the **stability and knowledge** of distortion (for example, known to 0.1 pixel across the field and stable to 0.1 pixel through launch and over temperature), and only loosely on its magnitude. A pushbroom has an additional reason to care: distortion along the line changes the effective GSD across track, which ground resampling must follow.

---

## 4.3 Wavefront error and its budget

### 4.3.1 RMS wavefront error, Strehl ratio and the Maréchal approximation

A single number summarises a small aberration: the root-mean-square wavefront error $\sigma$ over the pupil, with piston (and usually tilt) removed. It is convenient to expand $W$ in Zernike polynomials normalised so that each has unit RMS over the unit circle; then $\sigma$ is the root sum of squares of the coefficients. The **Strehl ratio** $S$ is the peak intensity of the aberrated point-spread function divided by that of a perfect lens, and for small aberrations the Maréchal approximation gives

$$S \approx \exp\left[-(2\pi\sigma)^{2}\right]$$

with $\sigma$ in waves. A lens is conventionally called diffraction-limited when $S \ge 0.8$, which is $\sigma \le 0.075$ wave ($\lambda/14$). The script checks the approximation against a direct calculation for 0.05 wave of defocus: 0.9052 computed, 0.9060 by Maréchal.

The Strehl ratio is the right measure for an instrument whose pixels sample the core of the point-spread function finely, such as an astronomical camera at $Q \ge 2$. EOSAT-1 is the opposite case: its detector Nyquist frequency lies at 11 to 22 % of the optical cut-off (Section 4.4), and what matters is the MTF there. Low-frequency MTF is much less sensitive to wavefront error than peak intensity, so the budget is set on the MTF at Nyquist directly.

### 4.3.2 Design, fabrication, alignment and environment allocations

#### Worked Example 4.1 — The wavefront-error budget behind A-01

**Inputs.** F/2.8; pixel 5.5 µm (Nyquist 90.91 cycles/mm); bands 443/560/665/865 nm; assumption A-01, an aberration MTF factor of 0.75 at Nyquist (the aberrated MTF divided by the diffraction MTF).

**Method.** The optical transfer function (OTF) at normalised frequency $x = \nu\lambda N$ is the overlap integral of the complex pupil function $P = \exp(i2\pi W)$ with a copy of itself shifted by $2x$ pupil radii, divided by the pupil area. The script represents an unknown lens by random mixtures of Zernike defocus, astigmatism, coma, trefoil and spherical aberration (Noll terms 4 to 11), scaled to a given RMS. For each RMS it averages the aberration factor at Nyquist over 120 mixtures and both image directions, and finds by bisection the RMS that gives factors of 0.75 and 0.5. It then tests an allocation of design residual, fabrication, alignment and environment terms combined by root sum of squares.

**Result.** Table 4.1 gives the wavefront error that reaches each factor, and Table 4.2 a proposed allocation.

**Table 4.1** — Wavefront error and the aberration factor at Nyquist (`analysis/ch04_wfe_budget.py`).

| Band (nm) | Nyquist as fraction of cut-off, $x$ | σ for factor 0.75 (waves / nm) | σ for factor 0.5 (waves / nm) | Strehl at σ for 0.75 (Maréchal) |
|---|---|---|---|---|
| 443 | 0.1128 | 0.1671 / 74.0 | 0.2806 / 124.3 | 0.33 |
| 560 | 0.1425 | 0.1395 / 78.1 | 0.2313 / 129.6 | 0.46 |
| 665 | 0.1693 | 0.1231 / 81.9 | 0.2024 / 134.6 | 0.55 |
| 865 | 0.2202 | 0.1035 / 89.6 | 0.1681 / 145.4 | 0.65 |

**Table 4.2** — Proposed wavefront-error allocation for the EOSAT-1 lens, nm RMS (P1 proposal).

| Term | nm RMS |
|---|---|
| Design residual, averaged over the field | 30 |
| Fabrication: surface figure, glass index homogeneity, element centring | 35 |
| Assembly and alignment | 30 |
| Environment: launch shift, thermal gradients, gravity release | 25 |
| **Root sum of squares** | **60.4** |

With 60.4 nm RMS the mean aberration factor at Nyquist is 0.821, 0.838, 0.852 and 0.875 from 443 to 865 nm, and the worst of the 120 random mixtures is 0.725, 0.763, 0.793 and 0.829. The corresponding Strehl ratios are 0.48, 0.63, 0.72 and 0.83.

**Sanity check.** At zero wavefront error the script's grid reproduces the closed-form diffraction MTF to 4 × 10⁻⁴. The binding band in nanometres is 443 nm, where 74.0 nm gives a factor of 0.75, against 89.6 nm at 865 nm: a fixed path error is a larger fraction of a shorter wave, which outweighs the lower normalised frequency in the blue. The table shows the point of Section 4.3.1 numerically: at 443 nm a lens with a Strehl ratio of only 0.33 still keeps three-quarters of the diffraction-limited contrast at Nyquist.

The allocation meets A-01 on average with margin in every band, and only the worst few random aberration mixes at 443 nm fall slightly below it. A-01 = 0.75 is therefore kept as a conservative system-level allowance, now backed by a budget a supplier can design to: **total wavefront error ≤ 60 nm RMS over the field, all bands**, with the allocation of Table 4.2. The colour allocation of P1-DR-04 sits inside the design-residual term and must be shown, band by band, by the supplier's analysis.

---

## 4.4 Diffraction

### 4.4.1 Airy pattern and the Rayleigh criterion

Even an aberration-free lens images a point as a pattern, because the pupil truncates the wavefront. For a circular pupil the far-field intensity is the Airy pattern

$$I(r) = I_0\left[\frac{2J_1(v)}{v}\right]^{2}, \qquad v = \frac{\pi r}{\lambda N}$$

with a first dark ring at $r = 1.22\lambda N$. Two points separated by that distance are just resolved by the Rayleigh criterion [OPENSTAX-UP3]. At F/2.8 the first dark ring lies at 1.51 µm (443 nm) to 2.95 µm (865 nm), against a pixel half-width of 2.75 µm. Projected to the ground through the 30.2 mm aperture, the Rayleigh angle $1.22\lambda/D$ corresponds to 9.2 m at 443 nm and 17.9 m at 865 nm, both smaller than the 33.39 m GSD, so EOSAT-1's resolution is set by its pixels. The fraction of the Airy pattern's energy inside a circle of the same area as a pixel, from the closed form $1 - J_0^2 - J_1^2$, is 0.914 at 443 nm and 0.838 at 865 nm.

*[Source: OPENSTAX-UP3 §4.5 (circular apertures, Airy pattern, Rayleigh criterion)]*

### 4.4.2 The optical transfer function of a circular pupil

The MTF is the magnitude of the OTF, the normalised Fourier transform of the PSF, and equivalently the normalised autocorrelation of the pupil. For an aberration-free circular pupil it has the closed form

$$\mathrm{MTF}(\nu) = \frac{2}{\pi}\left[\arccos x - x\sqrt{1 - x^{2}}\right], \qquad x = \nu\lambda N \le 1$$

which falls to zero at the cut-off frequency $1/(\lambda N)$.

#### Worked Example 4.2 — Diffraction MTF and sampling per band

**Inputs.** N = 2.8 [X-02]; $p$ = 5.5 µm; bands 443, 560, 665, 865 nm.

**Method.** Closed-form MTF at the Nyquist frequency $1/(2p)$ = 90.91 cycles/mm; numerical autocorrelation of a 1024 × 1024 circular pupil from the baseline check as the independent route; $Q = \lambda N/p$; MTF at the sampling frequency $1/p$ as a measure of the content that can alias.

**Result.** Table 4.3.

**Table 4.3** — Diffraction and sampling for EOSAT-1 at F/2.8 (`analysis/ch04_diffraction.py`).

| Band (nm) | Cut-off (cycles/mm) | Cut-off / Nyquist | MTF at Nyquist, closed / numerical | Q | Optics MTF at 1/p | First dark ring radius (µm) |
|---|---|---|---|---|---|---|
| 443 | 806 | 8.87 | 0.8567 / 0.8568 | 0.23 | 0.715 | 1.51 |
| 560 | 638 | 7.02 | 0.8191 / 0.8192 | 0.29 | 0.642 | 1.91 |
| 665 | 537 | 5.91 | 0.7855 / 0.7855 | 0.34 | 0.577 | 2.27 |
| 865 | 413 | 4.54 | 0.7219 / 0.7220 | 0.44 | 0.458 | 2.95 |

**Sanity check.** The closed form and the numerical autocorrelation agree to 5 × 10⁻⁵ in every band. The ratio of cut-off to Nyquist equals $2/Q$, as it must.

Figure 4.2 shows the PSF and MTF behind the table.

![Figure 4.2](figures/out/fig_P1_04_2_psf_mtf.png)

**Figure 4.2** — Left: diffraction PSF at 443 and 865 nm, F/2.8, with one 5.5 µm pixel shaded. Right: diffraction MTF in each band and the MTF of the square pixel aperture, with the Nyquist frequency marked.

### 4.4.3 Central obscuration

An obscured pupil (an annulus of outer radius 1 and inner radius ε) has an MTF that can be written exactly from the areas of overlap of shifted circles: the autocorrelation of the annulus is the overlap of the two outer discs, less twice the overlap of an outer and an inner disc, plus the overlap of the two inner discs, divided by the annulus area. The script implements this and checks it two ways: at ε = 0 it reproduces the clear-pupil formula, and at ε = 0.3 and $x$ = 0.5 it agrees with a 1500 × 1500 numerical autocorrelation to 10⁻⁴ (0.3371 for both, against 0.3910 for a clear pupil, a ratio of 0.862). Obscuration takes contrast from low and middle frequencies and returns a little at high frequencies (at $x$ = 0.75, ε = 0.3 gives 0.159 against 0.144 clear). For EOSAT-1, whose Nyquist frequency lies at low $x$, the loss is what counts: a hypothetical obscured design with ε = 0.4 would have a diffraction MTF at Nyquist of 0.762 at 443 nm and 0.543 at 865 nm, against 0.857 and 0.722 unobscured. That is a further reason, beyond the field arguments of Chapter 3, to avoid an on-axis reflective form.

### 4.4.4 Sampling: Q and aliasing

A sampled imager cannot represent spatial frequencies above its Nyquist frequency; any contrast the optics pass above it folds back (aliases) into lower frequencies and appears as false patterns. The sampling parameter $Q = \lambda N/p$ measures how the optical blur compares with the pixel. At $Q$ = 2 the optical cut-off $1/(\lambda N)$ equals the sampling frequency's half, $1/(2p)$: the detector samples the diffraction-limited image at the Nyquist rate and nothing can alias (Problem 4.4). EOSAT-1 has $Q$ = 0.23 to 0.44, far below 2, and its optics still pass 0.458 to 0.715 of the contrast at the sampling frequency $1/p$. Aliasing is reduced in practice by the pixel's own aperture (whose MTF is zero at $1/p$), by motion smear along track (Chapter 7) and by the oversampling of 1.157 along track (Chapter 2), but it is not eliminated. Nearly all wide-field Earth-observation imagers accept this, because $Q$ = 2 at EOSAT-1's pixel pitch would need N ≈ 25 and a 3.4 mm aperture, collecting about 1 % of the light of the F/2.8 design.

---

## 4.5 Focus

### 4.5.1 Depth of focus

Moving the detector a distance $\delta z$ from best focus adds a defocus wave aberration $W_{020}\rho^2$ with

$$W_{020} = \frac{\delta z}{8N^{2}}$$

The quarter-wave criterion ($W_{020} \le \lambda/4$, equivalent to a Strehl ratio of about 0.81) gives the classical depth of focus

$$\delta z = \pm 2\lambda N^{2}$$

which at F/2.8 is ±6.9 µm at 443 nm and ±13.6 µm at 865 nm (NUMBERS.md H4). Because EOSAT-1 is judged by MTF at Nyquist, the script also computes the defocus that reduces the diffraction MTF at Nyquist by 10 %, from the exact defocused OTF of a circular pupil.

#### Worked Example 4.3 — Depth of focus per band

**Inputs.** N = 2.8, Nyquist 90.91 cycles/mm, the four bands.

**Method.** The defocused OTF reduces to a one-dimensional integral over the overlap of the two shifted pupils, $|\mathrm{OTF}| = \frac{1}{\pi}\left|\int \cos[4\pi W_{020}s(x' - s/2)]\,h(x')\,\mathrm{d}x'\right|$, with $s = 2x$ the shift and $h(x')$ the chord of the overlap region. Evaluate the MTF ratio at the quarter-wave defocus, and find by bisection the defocus for a 10 % loss.

**Result.** Table 4.4.

**Table 4.4** — Focus tolerance by two criteria (`analysis/ch04_focus.py`).

| Band (nm) | Quarter-wave DOF ±2λN² (µm) | MTF(Nyquist) ratio at the quarter-wave DOF | Defocus for 10 % MTF loss (µm) | Ratio to quarter-wave DOF |
|---|---|---|---|---|
| 443 | ±6.9 | 0.952 | ±10.1 | 1.46 |
| 560 | ±8.8 | 0.929 | ±10.5 | 1.20 |
| 665 | ±10.4 | 0.907 | ±10.8 | 1.04 |
| 865 | ±13.6 | 0.865 | ±11.6 | 0.85 |

**Sanity check.** At zero defocus the routine returns the closed-form 0.8567 at 443 nm. The quarter-wave criterion grows with wavelength, while the MTF criterion is nearly constant at about ±10–12 µm, because at fixed frequency in the focal plane a longer wavelength places Nyquist at a larger fraction of cut-off, where defocus bites harder. The two criteria cross near 665 nm.

Figure 4.3 plots both criteria against defocus.

![Figure 4.3](figures/out/fig_P1_04_3_defocus.png)

**Figure 4.3** — Diffraction MTF at Nyquist relative to best focus against defocus, for each band. Dots mark the quarter-wave depth of focus ±2λN².

For a four-band instrument with one focal plane the MTF criterion is more useful: a single focus tolerance of ±10.1 µm keeps the loss at Nyquist within 10 % in every band. The thermal and launch allocations below use half of the stricter quarter-wave value at 443 nm, ±3.45 µm, so that thermal defocus, launch shift and the residual focus error after alignment can share the total.

### 4.5.2 Thermal defocus and athermalisation

When the lens warms, the glass expands, its refractive index changes, and the barrel that holds the lens and the detector expands. For a thin lens the focal length changes as

$$\frac{1}{f}\frac{\mathrm{d}f}{\mathrm{d}T} = -\gamma, \qquad \gamma = \frac{\mathrm{d}n/\mathrm{d}T}{n - 1} - \alpha_g$$

where $\gamma$ is the thermo-optic (thermal glass) constant and $\alpha_g$ the glass's expansion coefficient. The barrel moves the detector by $\alpha_b L$ per kelvin for a lens-to-detector length $L \approx f$. The net defocus rate is the difference, and the lens is passively athermal when $\alpha_b = -\gamma$.

#### Worked Example 4.4 — Thermal defocus in an aluminium or titanium barrel

**Inputs.** $f$ = 84.5 mm; crown glass with $n$ = 1.517, $\alpha_g$ = 7.1 × 10⁻⁶ /K and $\mathrm{d}n/\mathrm{d}T$ = 1.7 × 10⁻⁶ /K (representative catalogue-class values, assumed for this example and to be replaced by the selected glasses' data); barrel expansion coefficients 23.6 × 10⁻⁶ /K (aluminium 6061) and 8.6 × 10⁻⁶ /K (Ti-6Al-4V), handbook-class values, assumed; allowable thermal defocus half the 443 nm quarter-wave depth of focus, ±3.45 µm.

**Method.** Compute $\gamma$, the lens's focal shift per kelvin, the barrel's image-plane motion per kelvin and their difference; divide the allowance by the net rate.

**Result.** $\gamma$ = −3.81 × 10⁻⁶ /K, so the lens's focal length grows by 0.32 µm/K. An aluminium barrel moves the detector by 1.99 µm/K, a net defocus of 1.67 µm/K, allowing a bulk temperature change of only ±2.1 K. A titanium barrel moves it by 0.73 µm/K, a net 0.40 µm/K, allowing ±8.6 K. A passively athermal singlet would need a barrel expansion coefficient of 3.81 × 10⁻⁶ /K, below titanium's.

**Sanity check.** The signs are consistent: with a negative $\gamma$ the lens's focus moves away from it as it warms, in the same direction as the barrel moves the detector away, so the barrel's expansion partly follows the focus and partly overshoots it; the overshoot is smaller for the lower-expansion metal. The rates are of the order expected from the inputs, $f$ times a few parts per million per kelvin. A real multi-element lens has its own net $\gamma$, set by the supplier's glass choice, and can be designed to be athermal in a titanium barrel; the singlet estimate shows why the barrel material is a first-order decision.

The requirement passed to S2, *Spacecraft Thermal Control*, is a lens bulk temperature stable within ±8.6 K of the focus-setting temperature (titanium barrel, allocation of ±3.45 µm), with axial and radial gradients limited separately once the lens design is known. The imager's thermal node is on low-conductance mounts that isolate it from the bus (`tcs.yaml`), which helps; the cooler's cold finger and the detector's own dissipation of 2 W while imaging (`tcs.yaml: fpa_imaging_load_w`) are local sources that the focal-plane mount must keep away from the lens. Chapter 12 verifies the requirement with the thermal model.

---

## 4.6 Evaluating a design: MTF versus field and band

A real lens is evaluated by tracing rays through its prescription and computing the polychromatic MTF at several field positions and in each band. Open tools exist for this: RayOptics for geometrical ray tracing and wavefront analysis [RAYOPTICS], and prysm and POPPY for physical-optics PSF and MTF calculations [DUBE2019], [POPPY]. EOSAT-1 has no lens prescription yet, since X-01 fixes only its form, so this section evaluates the **allocation** instead: a model lens whose wavefront error follows the budget of Table 4.2, with the design residual rising from 20 nm RMS on axis to 50 nm at the edge of the field (field mean 30 nm), combined with the fabrication, alignment and environment terms. The MTF at Nyquist is averaged over three wavelengths across each band and multiplied by the pixel-aperture MTF of $2/\pi$. The scripts of this chapter implement the pupil-function calculations directly with NumPy; when a prescription arrives, RayOptics, prysm or POPPY provide the independent cross-check.

Figure 4.4 and Table 4.5 show the result.

![Figure 4.4](figures/out/fig_P1_04_4_mtf_field.png)

**Figure 4.4** — Polychromatic optics × detector MTF at Nyquist across the field for the wavefront-error allocation (solid), with the diffraction limit (dotted) and 0.75 of it (dashed, A-01), per band (`analysis/ch04_focus.py`).

**Table 4.5** — Optics × detector MTF at Nyquist for the allocation model (`analysis/ch04_focus.py`).

| Band (nm) | Axis | Field edge (14.928°) | Diffraction × detector | Aberration factor, axis / edge |
|---|---|---|---|---|
| 443 | 0.459 | 0.413 | 0.545 | 0.841 / 0.757 |
| 560 | 0.447 | 0.405 | 0.521 | 0.857 / 0.777 |
| 665 | 0.435 | 0.398 | 0.500 | 0.869 / 0.795 |
| 865 | 0.409 | 0.379 | 0.460 | 0.890 / 0.825 |

The aberration factor stays at or above A-01's 0.75 across the whole field in every band, reaching its lowest value, 0.757, at the edge in the blue. Chapter 7 multiplies these optics-and-detector values by the smear and jitter terms to give the system MTF that requirement PLR-08 constrains, and Chapter 13 measures them on the assembled instrument.

---

## Summary

A lens's image quality is set by its aberrations and by diffraction. One wave of any Seidel aberration at F/2.8 spreads the image over several 5.5 µm pixels (14.90 µm for spherical aberration, 7.45 µm for astigmatism at 665 nm), so EOSAT-1's lens must be corrected to a fraction of a wave. Because the detector's Nyquist frequency lies at only 11 to 22 % of the optical cut-off ($Q$ = 0.23 to 0.44), the MTF at Nyquist is the right quality measure: a 60.4 nm RMS wavefront-error budget (design 30, fabrication 35, alignment 30, environment 25 nm) keeps the mean aberration factor at 0.82 to 0.88, so the provisional allowance A-01 = 0.75 is kept as a conservative value with a budget behind it, even though the Strehl ratio at 443 nm is only 0.48. The diffraction MTF at Nyquist is 0.857 to 0.722 (closed form and numerical autocorrelation agree to 5 × 10⁻⁵); an obscured pupil would lower it, a further reason to avoid on-axis reflective designs. The focus tolerance is ±6.9 µm at 443 nm by the quarter-wave criterion and about ±10 µm in every band by a 10 % MTF criterion; a titanium barrel holds thermal defocus within half the blue quarter-wave tolerance over ±8.6 K, an aluminium barrel over only ±2.1 K. An ordinary achromat leaves a 235 µm secondary spectrum across 443–865 nm, 34 times the blue depth of focus, so the lens must be apochromatic or the strip filters must compensate per band (P1-DR-04). The distortion requirement is one of knowledge and stability: 0.0244 % at the field edge moves a pixel by one GSD.

---

## Problems

**4.1** Find the RMS wavefront error that halves the MTF at Nyquist relative to diffraction, at 443 nm and at 865 nm, for the random aberration mixes of Worked Example 4.1.
*Answer:* 0.2806 wave (124.3 nm) at 443 nm; 0.1681 wave (145.4 nm) at 865 nm.

**4.2** Compute the MTF of a pupil with 30 % linear central obscuration at half the cut-off frequency and compare it with an unobscured pupil.
*Answer:* 0.3371 against 0.3910, a ratio of 0.862.

**4.3** What difference in image height between the 443 and 865 nm images at the edge of EOSAT-1's line would exceed 0.2 pixel of band-to-band registration? Express it as a fraction of the image height.
*Answer:* 1.10 µm at 22.528 mm, 49 ppm.

**4.4** Show that $Q$ = 2 corresponds to Nyquist sampling of the diffraction cut-off, and find the f-number that would give $Q$ = 2 at 665 nm with 5.5 µm pixels and the light it would collect relative to F/2.8.
*Answer:* $1/(\lambda N) = 1/(2p)$ gives $\lambda N/p = 2$. N = 16.5 at 665 nm; signal $(2.8/16.5)^2 \approx$ 0.029 of F/2.8. (At 443 nm N ≈ 25, 1.3 %.)

**4.5** A 5 K bulk temperature change shifts the focus by 8 µm. Is that tolerable at 443 nm by the quarter-wave criterion, and by the 10 % MTF criterion?
*Answer:* it exceeds the ±6.9 µm quarter-wave tolerance, but the MTF ratio at Nyquist is 0.937, a 6.3 % loss, inside the 10 % MTF criterion (±10.1 µm). The shift alone would consume most of the focus budget.

**4.6** Estimate the distortion at the edge of the field that would cause a 1 GSD geolocation error, and explain why the requirement on the lens is better written as a knowledge requirement.
*Answer:* 0.0244 % (one 5.5 µm pixel at 22.528 mm). Distortion is stable and calibratable; its knowledge and stability set the residual geolocation error.

**4.7** Using the thermal-glass data of WE 4.4, find the barrel expansion coefficient that makes the singlet athermal, and the allowable bulk temperature change for an aluminium barrel if the whole ±6.9 µm quarter-wave tolerance at 443 nm were given to thermal defocus.
*Answer:* 3.81 × 10⁻⁶ /K; ±4.2 K (6.94 µm / 1.67 µm/K), twice the ±2.1 K of the half allocation.

**4.8** For the thin achromat of Section 4.2.2, what substrate-thickness difference between strip filters would bring the 560 nm band to the 443/865 nm focus, for a substrate index of 1.46?
*Answer:* the 560 nm focus differs by 235 µm, so about 745 µm, from $t = \delta z/(1 - 1/n)$.

---

## Sources cited in this chapter

MIT-2.71, OPENSTAX-UP3, RAYOPTICS, DUBE2019, POPPY (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: S2, *Spacecraft Thermal Control*. EOSAT-1 configuration files and simulator models are cited where used.

# Chapter 3 — First-Order Optical Design

> **Recommended background.** Chapters 1 and 2 of this book; D1, *Concurrent Spacecraft Design*, Chapter 4 (trade-study method); MIT OpenCourseWare 2.71 *Optics*, lectures on geometrical optics, stops and pupils. Numbers in this chapter come from `analysis/ch03_first_order.py`, `analysis/ch03_fnumber_trade.py` and `analysis/ch03_trade.py`, listed in `analysis/NUMBERS_ch03.md`.

First-order optical design fixes the numbers that every later design step inherits: focal length, field of view, aperture, f-number, the positions of the stop and pupils, the angle at which light arrives at the focal plane, and the general form of the telescope. It uses paraxial optics, the small-angle approximation in which lenses and mirrors act as ideal elements and ray heights add linearly. A paraxial layout says nothing about how sharp the image will be; Chapter 4 adds aberrations and diffraction. It does say whether a design can exist at all: whether the light fits through the apertures, whether the field can be covered, whether the instrument fits in its box. This chapter derives the first-order parameters of EOSAT-1's imager from the requirements of Chapter 1, lays out a paraxial model, compares the telescope forms that could deliver it, and records two decisions as extensions: the refractive form [EXTENSION X-01] and the working f-number of 2.8 [EXTENSION X-02].

## Learning outcomes

By the end of this chapter, you will be able to:

1. Size a telescope from GSD, swath and SNR: focal length, f-number, aperture, field and image size.
2. Use paraxial optics (thin lenses, ray-transfer matrices, stops and pupils, telecentricity) to lay out an imager.
3. Compare refractive, catadioptric and reflective (Cassegrain, three-mirror anastigmat) forms for a given field and focal length.
4. Run a weighted trade with sensitivity analysis and record the decision.

---

## 3.1 From requirements to first-order parameters

### 3.1.1 Focal length from GSD and pixel pitch

The nadir GSD equation of Chapter 2, $\mathrm{GSD} = hp/f$, inverts to give the focal length once the pixel pitch is chosen:

$$f = \frac{h\,p}{\mathrm{GSD}}$$

The pitch is usually chosen first, because detectors come in a few pitches and a custom pitch is expensive. For EOSAT-1 the configuration fixes $p$ = 5.5 µm and $f$ = 84.5 mm (`payload.yaml`), giving 33.39 m at 513 km. Problem 3.1 runs the same equation for a 10 m imager and finds a focal length of 282.2 mm, which shows how quickly a finer GSD lengthens the optics.

### 3.1.2 Field of view from swath

The swath fixes the number of pixels across track for a given GSD, and hence the length of the detector line:

$$L = N\,p$$

which for EOSAT-1 is 8192 × 5.5 µm = 45.056 mm. The full field of view follows from the focal length:

$$\mathrm{FOV} = 2\arctan\frac{L}{2f}$$

29.856° for EOSAT-1, equal to the value in `geometry.yaml` and `planner.yaml`. A 45 mm image line on an 84.5 mm focal length is a demanding combination: it is the field of a short telephoto lens covering a full-frame (36 × 24 mm, 43 mm diagonal) camera sensor, but used along a single line rather than over a rectangle. That observation already points towards the refractive designs that photographic lenses use for such fields (Section 3.3).

### 3.1.3 f-number from SNR, diffraction and depth of focus

The working f-number $N = f/D$, with $D$ the entrance-pupil diameter, sets three quantities that pull in different directions.

**Signal.** The power collected by one pixel from a uniform scene of radiance $L$ is proportional to the pupil area times the pixel's solid angle, $(\pi D^2/4)(p/f)^2$, so for a fixed focal length the signal per pixel scales as $1/N^2$. Chapter 6 derives the camera equation exactly; the exact image-space cone factor is $1/(1+4N^2)$ rather than the paraxial $1/(4N^2)$, which at N = 2.8 is a factor of 0.9691 (NUMBERS.md H3).

**Diffraction.** A circular pupil cuts off spatial frequencies above $1/(\lambda N)$ in the focal plane, and the diffraction MTF at the detector's Nyquist frequency $1/(2p)$ falls as $N$ grows. The sampling parameter

$$Q = \frac{\lambda N}{p}$$

compares the optical blur with the pixel: below about 0.5 the system is limited by the detector, above about 2 it is limited by the optics (Chapter 4).

**Depth of focus.** The tolerance on focus position, by the quarter-wave criterion, is $\pm 2\lambda N^2$; a slow beam is easier to keep in focus through launch and temperature changes.

A larger aperture (smaller $N$) therefore gives more signal and sharper diffraction, and costs size, mass, a tighter focus tolerance and, if the signal is already large, saturation. Section 3.5 trades these on EOSAT-1's numbers.

#### Worked Example 3.1 — First-order EOSAT-1 lens

**Inputs.** $f$ = 84.5 mm, $N$ = 8192 pixels of 5.5 µm (`payload.yaml`); working f-number 2.8 [EXTENSION X-02, justified in Section 3.5]; bands 443–865 nm.

**Method.** Apply the equations of this section, and compute the Airy diameter $2.44\lambda N$ in each band for comparison with the pixel.

**Result.** Table 3.1 lists the first-order parameters.

**Table 3.1** — First-order parameters of the EOSAT-1 imager (`analysis/ch03_first_order.py`).

| Quantity | Value |
|---|---|
| Image line length $Np$ | 45.056 mm |
| Full field of view | 29.856° (half-field 14.928°) |
| Entrance-pupil diameter $f/N$ | 30.2 mm |
| Image-space marginal half-angle $\arctan(1/2N)$ | 10.12° |
| Exact cone factor $1/(1+4N^2)$ | 0.03090 (paraxial 0.03189; ratio 0.9691) |
| Airy diameter at 443 / 560 / 665 / 865 nm | 3.03 / 3.83 / 4.54 / 5.91 µm |

**Sanity check.** The computed field equals `geometry.yaml fov_deg` (29.856°). The Airy disc is smaller than the 5.5 µm pixel in the three visible bands and about equal to it at 865 nm, consistent with $Q$ = 0.23 to 0.44: the instrument is detector-limited, the normal regime for a wide-field ocean imager.

SpaceCDF's `size_optical_imager` (Chapter 1, WE 1.2) chooses the aperture as the larger of $f/N$ at a default N = 8 (10.56 mm here) and a diffraction aperture $1.22\lambda h/\mathrm{GSD}$ at 550 nm (10.31 mm). Neither criterion asks whether the pixel collects enough light, and for an ocean-colour instrument that is the criterion that sets the aperture: Section 3.5 finds that SNR and saturation together put N near 2.8 and D near 30 mm, three times the SpaceCDF value. The same function estimates mass from aperture with a parametric relation whose source is not given in the code, so this book does not use its mass or power output. Both points belong to finding P1-DR-01.

---

## 3.2 Paraxial optics for instrument engineers

### 3.2.1 Thin lenses and ray-transfer matrices

In the paraxial approximation a ray at axial position $z$ is described by its height $y$ and angle $u$ to the axis. Propagation through a distance $d$ in air and refraction by a thin lens of focal length $f$ are linear maps, written as $2 \times 2$ matrices acting on the column vector $(y, u)$:

$$\mathbf{T}(d) = \begin{pmatrix} 1 & d \\ 0 & 1 \end{pmatrix}$$

$$\mathbf{L}(f) = \begin{pmatrix} 1 & 0 \\ -1/f & 1 \end{pmatrix}$$

A system is the product of its matrices in the order the light meets them, written right to left. For a system matrix $\mathbf{M} = \begin{pmatrix} A & B \\ C & D \end{pmatrix}$ from the first lens to the last, the effective focal length is $-1/C$ and the back focal distance (from the last lens to the focus of a collimated beam) is $-A/C$. For two thin lenses $f_1$ and $f_2$ separated by $d$,

$$f_{eff} = \frac{f_1 f_2}{f_1 + f_2 - d}$$

$$\mathrm{BFD} = \frac{f_2\,(f_1 - d)}{f_1 + f_2 - d}$$

These results let an engineer place groups of lenses and check lengths before any lens is designed. Problem 3.5 applies them to a simple case [MIT-2.71].

*[Source: MIT-2.71 (paraxial ray-transfer matrices, thin-lens systems)]*

### 3.2.2 Aperture stop, entrance and exit pupils

Every optical system has one surface that limits the cone of light from an on-axis object point: the **aperture stop**. Its image in the optics in front of it, seen from object space, is the **entrance pupil**, whose diameter is the $D$ in $N = f/D$. Its image in the optics behind it is the **exit pupil**. The ray from the edge of the field through the centre of the stop is the **chief ray**; the ray from the on-axis point through the edge of the stop is the **marginal ray**. The two together determine the size of every element: an element's clear aperture must pass the marginal-ray bundle at the full-field chief-ray height, so its diameter is about $2(|y_{chief}| + |y_{marginal}|)$.

### 3.2.3 Chief rays, telecentricity and filter incidence

The angle at which the chief ray reaches the focal plane, the chief-ray angle (CRA), matters for a multispectral pushbroom because EOSAT-1's band filters are thin interference filters bonded close to the detector [EXTENSION X-03]. An interference filter's pass band shifts to shorter wavelengths when light arrives off normal. For a filter with effective index $n^*$,

$$\lambda(\theta) = \lambda_0\sqrt{1 - \left(\frac{\sin\theta}{n^*}\right)^2}$$

which for small angles is a shift of $\lambda_0\theta^2/(2n^{*2})$. At the edge of a lens with its stop at the lens, the CRA equals the half-field, 14.928°, and the filter at the edge of the line would transmit a different band from the filter at the centre. If the exit pupil is placed at infinity, every chief ray arrives parallel to the axis and the CRA is zero everywhere: the lens is **image-space telecentric**. The marginal cone around the chief ray still produces a small shift, because the rays at the edge of the F/2.8 cone arrive at up to 10.12°. Table 3.2 puts numbers on both effects for the 665 nm band.

**Table 3.2** — Mean centre shift of a 665 nm interference filter over the F/2.8 cone, and last-element diameter, against chief-ray angle (effective index 2.0 assumed; last element 20 mm from the image, assumed; `analysis/ch03_first_order.py`).

| Chief-ray angle (°) | Shift for the chief ray alone (nm) | Mean shift over the F/2.8 cone (nm) | Last-element diameter (mm) |
|---|---|---|---|
| 0 (telecentric) | 0.00 | 1.29 | 52.2 |
| 5 | 0.63 | 1.91 | 48.7 |
| 10 | 2.51 | 3.75 | 45.1 |
| 14.93 (stop at lens) | 5.54 | 6.72 | 41.5 |

At the edge of a non-telecentric lens the 665 nm band would move by 6.72 nm, 22 % of its 30 nm width, and the shift would vary continuously along the line. A telecentric design reduces the variation to the uniform cone term, which the filter design can pre-compensate. The price is diameter: because the chief ray must leave the last element parallel to the axis, that element must be at least as wide as the image plus the cone, 52.2 mm against 41.5 mm for a lens whose chief rays converge. Near-telecentric designs with CRAs of a few degrees split the difference, and X-01 asks for one.

*[Source: interference-filter angle shift, standard thin-film relation; effective index assumed, to be replaced by the filter vendor's value in Chapter 8]*

### 3.2.4 Vignetting and relative illumination

The image is darker at the edge of the field than at its centre. For a distortion-free lens whose entrance pupil keeps its size and shape across the field, the irradiance at field angle $\theta$ falls as

$$E(\theta) = E(0)\cos^4\theta$$

One factor of $\cos\theta$ comes from the pupil being seen obliquely from the scene, and three from the solid angle of a pixel's footprint on a flat-mapped image ($\mathrm{d}\Omega = p^2\cos^3\theta/f^2$ for a lens that maps angle $\theta$ to image height $f\tan\theta$). The derivation does not mention where the exit pupil is, so a telecentric lens obeys the same law: telecentricity changes the angle of arrival at the detector, and leaves the flux per pixel set by the entrance pupil and the mapping. Real wide-angle lenses beat $\cos^4$ by letting the entrance pupil grow and tilt off axis (pupil aberration) or by accepting barrel distortion, and lose to it when elements clip the off-axis beam (vignetting).

#### Worked Example 3.2 — Relative illumination at the swath edge

**Inputs.** Half-field 14.928° at the edge of the line (image height 22.528 mm); F/2.8; $f$ = 84.5 mm.

**Method.** First by the $\cos^4$ law. Second by direct integration: for a thin lens with its stop at the lens, the irradiance at an image point is proportional to the projected solid angle of the exit pupil (a disc of radius $D/2$ at distance $f$) seen from that point, $\int z^2/d^4\,\mathrm{d}A$ over the disc, where $d$ is the distance from the image point to each pupil element and $z = f$. The on-axis value must equal $\pi\sin^2 U = \pi/(1+4N^2)$.

**Result.** The $\cos^4$ law gives 0.8717 at the edge. The integration gives 0.8784, 0.77 % higher, and its on-axis value, 0.097083 sr, equals the closed form to six digits. The edge of the line receives 12.8 % less light than the centre, so its shot-noise-limited SNR is lower by $\sqrt{0.8717}$ = 0.934.

**Sanity check.** The two methods differ by less than 1 %, the size expected from the finite pupil (the $\cos^4$ law is the small-pupil limit). The 12.8 % loss must be carried in the SNR budget as a field-dependent term; Chapter 6 evaluates SNR at the edge as well as at the centre, and the flat-field calibration of Chapter 10 removes the pattern from the data but not its noise penalty.

### 3.2.5 A paraxial layout for EOSAT-1

Figure 3.1 shows a two-group paraxial model that meets the first-order requirements. A positive front group ($f_1$ = 120 mm) is followed, after a separation chosen to give the 84.5 mm system focal length, by a positive rear group ($f_2$ = 60 mm); the aperture stop sits at the front focal plane of the rear group, which makes the image space telecentric. The ray-transfer matrices give a separation of 94.79 mm, a stop 34.79 mm behind the front group, a back focal distance of 17.75 mm and a total track of 112.5 mm. The front group images the stop to a virtual entrance pupil 49.0 mm behind itself with a magnification of 1.408, so a 21.4 mm stop gives the required 30.2 mm entrance pupil. The traced chief ray crosses the axis exactly at the stop and leaves the rear group parallel to the axis, and the full-field image height is 22.528 mm, as required. The clear apertures are 56.3 mm for the front group and 51.4 mm for the rear.

![Figure 3.1](figures/out/fig_P1_03_1_paraxial_layout.png)

**Figure 3.1** — Two-group paraxial model of an image-space telecentric lens for EOSAT-1 (thin lenses). Blue: marginal rays from the on-axis point; orange: chief ray (solid) and rim rays (dashed) at the full 14.928° field. Values from the ray-transfer matrices in `analysis/ch03_first_order.py`.

The model is paraxial and stops short of a lens design. Each thin "group" stands for several real elements whose shapes and glasses correct the aberrations of Chapter 4 and the colour of Section 4.2.2, and a real lens will be longer than its paraxial track. The model's job is to show that the stop, pupils, telecentricity and element sizes are mutually consistent and fit the envelope (Section 3.6).

---

## 3.3 Telescope forms

### 3.3.1 Refractive lenses and their field

Multi-element refractive lenses cover wide fields well because each surface can be shaped and each glass chosen to cancel the aberrations of the others, and because the stop can sit in the middle of the lens where the system is nearly symmetric, which suppresses coma, distortion and lateral colour. Photographic lenses covering 30° to 60° at f-numbers of 2 to 4 are a mature product class. Their limitations for space are colour correction over a wide band (443 to 865 nm is nearly an octave, Section 4.2.2), the sensitivity of glass to radiation (darkening of ordinary glasses, which radiation-resistant cerium-doped glasses avoid), the temperature dependence of refractive index (Section 4.5) and mass, which grows quickly with aperture. At EOSAT-1's 30 mm aperture and 85 mm focal length these limitations are manageable; at a 300 mm aperture they would not be.

### 3.3.2 Two-mirror telescopes and their field limit

A Cassegrain telescope folds a long focal length into a short tube with a concave primary and a convex secondary. Mirrors have no colour, and a two-mirror system of the Ritchey–Chrétien type corrects spherical aberration and coma over a field of a degree or so at the focal lengths of large telescopes. Obscuration and the position of the focal plane rule it out for EOSAT-1.

Obscuration comes first. The secondary sits in front of the primary and shadows its centre, and it must grow with the field to catch the off-axis beams. For a Cassegrain with EOSAT-1's focal length and aperture, a fast F/1 primary and the image 15 mm behind the primary, the secondary must be 0.394 of the aperture diameter on axis; at EOSAT-1's 29.856° field it must be 0.717 of the aperture (Figure 3.2), shading about half of the collecting area.

The focal plane is the other obstacle. In an on-axis Cassegrain the image forms behind a hole in the primary. EOSAT-1's detector line is 45.056 mm long, 1.49 times the 30.2 mm aperture, so the hole would have to be wider than the mirror. On-axis reflective telescopes work when the field is small compared with the aperture, which is the case for long-focal-length instruments such as the TriScape100 (2.22° field, 95 mm aperture) and the reverse of EOSAT-1's.

![Figure 3.2](figures/out/fig_P1_03_2_telescope_forms.png)

**Figure 3.2** — Top: schematic refractive, on-axis two-mirror and off-axis three-mirror telescopes. Bottom: linear obscuration ratio of an on-axis Cassegrain with EOSAT-1's f and D against full field, from the paraxial chief- and marginal-ray heights at the secondary (`analysis/ch03_first_order.py`); the dotted line marks the ratio of the detector line to the aperture.

### 3.3.3 Three-mirror anastigmats

A three-mirror anastigmat (TMA) adds a third powered mirror, which gives enough freedom to correct spherical aberration, coma and astigmatism together over a wider field. Used off axis, with the mirrors tilted or decentred so that none shadows another, it has no obscuration, no colour and, if all mirrors and the structure are made of one material, a focus that does not change with uniform temperature. Sentinel-2's MSI uses a TMA to cover its 20.6° field [GASCON2017], and Landsat 8's OLI a four-mirror anastigmat at 886 mm focal length [KNIGHT2014]. Off-axis reflective designs are large compared with their aperture, because the beams have to clear each mirror, and they are aligned with several degrees of freedom per mirror. At EOSAT-1's focal length the mirrors would be small but the off-axis geometry would still have to fit a 30° line field into a 98 mm square cross-section.

*[Source: GASCON2017 (MSI TMA, 20.6° field); KNIGHT2014 (OLI four-mirror anastigmat, 886 mm EFL)]*

### 3.3.4 Catadioptric options

Catadioptric telescopes combine mirrors with refractive correctors (a Schmidt plate, a Maksutov meniscus, or a field-corrector group near the focus). The corrector extends the field of a two-mirror system, but an on-axis catadioptric design keeps the central obscuration and the problem of a focal plane wider than the beam. Off-axis catadioptric designs avoid both and inherit the alignment complexity of the TMA plus the colour of the refractive parts.

---

## 3.4 The EOSAT-1 lens trade

### 3.4.1 Candidates and criteria

The trade follows the method of D1 Chapter 4: candidates are listed before criteria are written, criteria come from requirements, weights are fixed before scoring, each score has written evidence, and the result is tested for sensitivity to the weights. Three candidates survive the arguments of Section 3.3: **R**, a refractive near-telecentric lens of the photographic class; **C**, an on-axis catadioptric design with a refractive field corrector; and **T**, an off-axis three-mirror anastigmat with a linear field. An on-axis two-mirror telescope without corrector is excluded because it cannot cover the field (Section 3.3.2).

The criteria and weights, fixed before scoring, are: field coverage and image quality over 29.9° (0.25, from PLR-08 and the swath requirement); fit in the 1.5U envelope of the reference part (0.15, `eps.yaml`, `tcs.yaml`, [SIMERA-TS100]); mass within the 1.1 kg allocation (0.10, `tcs.yaml`); filter incidence and telecentricity (0.10, PLR-03); stray light and obscuration (0.10, PLR-11 and the SNR budget); focus stability with temperature (0.10, Chapter 4); maturity, procurement and cost (0.15, [ECSS-E-HB-11] readiness levels for a small mission); and chromatic correction over 443–865 nm (0.05, a smaller weight because for R and C it adds design effort without deciding feasibility).

### 3.4.2 Scoring and sensitivity

#### Worked Example 3.3 — Weighted trade of the telescope form

**Inputs.** The criteria and weights above; envelope 98.3 × 98.3 × 176.5 mm [SIMERA-TS100]; mass 1.1 kg (`tcs.yaml` payload node); field 29.856°; the paraxial results of Sections 3.2 and 3.3.

**Method.** Score each candidate from 1 (poor) to 5 (excellent) on each criterion, with the evidence in Table 3.3; weighted total $\sum w_i s_i$. Sensitivity: change each weight by ±20 % in turn and renormalise; then draw 20 000 random weight sets with every weight within ±20 % of its nominal value.

**Table 3.3** — Scores and evidence for the telescope-form trade.

| Criterion (weight) | R refractive | C catadioptric | T off-axis TMA |
|---|---|---|---|
| Field and image quality over 29.9° (0.25) | 5: photographic-class lenses cover this field at F/2–4; paraxial model telecentric with full field | 2: obscuration 0.72 at full field; detector line wider than the beam | 3: TMAs cover wide fields in one direction; 30° is at the edge of flown designs |
| Envelope fit (0.15) | 4: 112.5 mm paraxial track, 56 mm apertures in a 98 mm section | 4: folded, short | 1: off-axis beams must clear three mirrors across a 30° field in a 98 mm section |
| Mass (0.10) | 3: ten glass elements of 40–60 mm in a titanium barrel | 4: two mirrors and a small corrector | 3: three mirrors and a stiff, aligned bench |
| Filter incidence (0.10) | 5: telecentric by stop placement (Fig. 3.1) | 3: corrector can reduce CRA, obscuration remains | 3: telecentricity adds a mirror or a large last mirror |
| Stray light and obscuration (0.10) | 4: no obscuration; ghost reflections from about 20 surfaces need good coatings | 2: central obscuration, spider and baffle scatter | 4: no obscuration; field stop at an intermediate image is possible |
| Focus stability (0.10) | 3: glass index changes with temperature; athermal barrel needed (Ch. 4) | 3: mixed mirror and glass | 5: single-material design is athermal to uniform temperature |
| Maturity, procurement, cost (0.15) | 4: commercial and space-qualified lens suppliers; standard alignment | 3: custom corrector | 2: custom off-axis aspheres; multi-axis alignment |
| Chromatic correction 443–865 nm (0.05) | 3: needs apochromatic glasses (Sec. 4.2.2) | 4: colour only in the corrector | 5: none |

**Result.** The weighted totals are R 4.10, C 2.95 and T 2.95 (Figure 3.3). R wins under every one-at-a-time ±20 % change of a weight, with a smallest margin of 1.053 points, and in all 20 000 random weight sets, with a smallest margin of 0.913. Doubling the weight on mass (Problem 3.4) gives R 4.00, C 3.05 and T 2.96: the decision does not change.

**Sanity check.** The scores agree with practice: the long-focal-length instruments of Chapter 1 (OLI, MSI, TriScape100) use reflective or catadioptric telescopes, and EOSAT-1's short focal length and wide field are the conditions under which refractive designs win. A margin of almost a full point means that no plausible re-weighting changes the outcome; the trade is decided by the field and envelope criteria, where the candidates differ most.

![Figure 3.3](figures/out/fig_P1_03_3_trade_matrix.png)

**Figure 3.3** — Telescope-form trade: scores and weights (left) and weighted totals with the range under one-at-a-time ±20 % weight changes (right) (`analysis/ch03_trade.py`).

### 3.4.3 The selected form

EOSAT-1's imager is therefore a refractive, near-telecentric lens of about ten elements in two groups, with a central stop, radiation-resistant glasses for the elements exposed to the space environment, and a titanium barrel for athermal focus [EXTENSION X-01]. The trade record keeps the rejected candidates and the reasons, so that if the requirements change (a finer GSD, a longer focal length, a narrower field) the decision can be revisited without repeating the analysis.

---

## 3.5 The f-number trade

#### Worked Example 3.4 — f-number sweep from 2.0 to 5.6

**Inputs.** $f$ = 84.5 mm; IOCCG-13 $L_{typ}$ and $L_{max}$ (Table 1.1); band widths 20/35/30/40 nm [X-06]; transmittance [EXTENSION X-05]; detector QE, read noise 25 e⁻, full well 40 000 e⁻, dark signal 200 e⁻/s [EXTENSION X-04]; integration time 4.098 ms [X-07]; aberration factor 0.75 [A-01] and jitter 0.1 px [A-02] for the system MTF; requirement PLR-06 (no saturation below 2 × $L_{typ}$).

**Method.** For each $N$ compute the aperture, the signal electrons and SNR at $L_{typ}$ (full resolution and 1 km) with the radiometric model of the baseline check, the well fill at $L_{typ}$, the diffraction and system MTF at Nyquist, $Q$ and the quarter-wave depth of focus. The script checks that N = 2.8 reproduces the baseline SNR and MTF exactly.

**Result.**

**Table 3.4** — f-number trade for EOSAT-1 (`analysis/ch03_fnumber_trade.py`).

| N | D (mm) | SNR 443 | SNR 865 | SNR 865 at 1 km | $L_{typ}$(560) well fill | Diffraction MTF 443 | Diffraction MTF 865 | System MTF 865 (across) | Q 865 | DOF 443 (± µm) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2.0 | 42.2 | 147.2 | 58.8 | 1762 | 0.879 | 0.898 | 0.801 | 0.364 | 0.31 | 3.5 |
| 2.4 | 35.2 | 122.0 | 47.6 | 1426 | 0.611 | 0.877 | 0.761 | 0.346 | 0.38 | 5.1 |
| 2.8 | 30.2 | 103.8 | 39.5 | 1183 | 0.449 | 0.857 | 0.722 | 0.328 | 0.44 | 6.9 |
| 3.2 | 26.4 | 90.1 | 33.4 | 1000 | 0.344 | 0.836 | 0.683 | 0.310 | 0.50 | 9.1 |
| 4.0 | 21.1 | 70.7 | 24.8 | 742 | 0.220 | 0.796 | 0.606 | 0.276 | 0.63 | 14.2 |
| 4.8 | 17.6 | 57.7 | 19.1 | 571 | 0.153 | 0.755 | 0.531 | 0.241 | 0.75 | 20.4 |
| 5.6 | 15.1 | 48.2 | 15.1 | 452 | 0.112 | 0.715 | 0.458 | 0.208 | 0.88 | 27.8 |

The table shows where the useful range of $N$ lies. The 1 km SNR at 865 nm meets the IOCCG specification of 600 for any $N$ below 4.64, so the 1 km requirement alone would allow a much slower lens. The saturation requirement PLR-06 sets a lower limit: the 560 nm band, the most strongly illuminated relative to its well, reaches half of full well at $L_{typ}$ at N = 2.65, so a faster lens would saturate below 2 × $L_{typ}$ at the nominal integration time. Between those limits, signal falls as $1/N^2$: from N = 2.8 to N = 4.0 the full-resolution SNR at 865 nm falls from 39.5 to 24.8, and the diffraction MTF at 865 nm from 0.722 to 0.606, while the depth of focus doubles from ±6.9 to ±14.2 µm at 443 nm.

**Decision.** N = 2.8, D = 30.2 mm [EXTENSION X-02]. It is the fastest standard f-number that respects PLR-06, so it maximises the full-resolution SNR, which matters for 33 m products and for the weak 865 nm band where read noise is already significant (Chapter 5). The cost is a depth of focus of ±6.9 µm in the blue, which Chapter 4 turns into a thermal-stability requirement.

**Sanity check.** Signal scales as $1/N^2$: from N = 2.8 to 5.6 the 560 nm well fill falls by a factor 4.0 (0.449 to 0.112). The diffraction MTF falls almost linearly with $N$ because the normalised Nyquist frequency is small; $Q$ at 865 nm stays at or below 0.5 up to N = 3.2, so the detector remains the limiting element over the useful range. The system MTF across track stays above the 0.2 requirement of PLR-08 at every $N$ in the table.

Figure 3.4 plots the sweep.

![Figure 3.4](figures/out/fig_P1_03_4_fnumber_trade.png)

**Figure 3.4** — f-number trade: SNR at $L_{typ}$ (left; dashed, 865 nm at 1 km with the IOCCG specification of 600), MTF at Nyquist (centre) and aperture and depth of focus (right) against N. The vertical line marks the selected N = 2.8.

---

## 3.6 Packaging in the 6U envelope

The configuration names the Simera Sense TriScape100 as the reference part for the imager's power, mass and envelope: 176.5 × 98.3 × 98.3 mm [SIMERA-TS100]. EOSAT-1's lens must fit that envelope together with its baffle, focal-plane assembly, cooler and electronics. The paraxial model's 112.5 mm track leaves 64.0 mm of the envelope's length for those items, and its largest clear aperture, 56.3 mm, leaves 42.0 mm of the width for barrel walls, mounts and the flexures that isolate the lens from the bus. A real ten-element lens will be longer than its paraxial track, typically because the groups have thickness and the stop needs space around it, so this margin is the first number to watch when a lens supplier returns a prescription. If the lens and focal plane do not fit, the options are a slightly longer envelope (the 6U bus has room along its long axis), a folded design with a flat mirror (which adds alignment and a reflection loss), or a lower-power front group with a longer track.

The mass allocation is 1.1 kg (`tcs.yaml` payload node), taken from a TriScape100 datasheet; the manufacturer's page now lists 1.26 kg for that camera [SIMERA-TS100], a discrepancy recorded in NUMBERS.md. A refractive lens of this aperture has a modest glass mass, and the titanium barrel, focal-plane assembly and cooler are the larger items; Chapter 12 builds the mass budget with the structural mount.

The first-order design also fixes where the envelope is crowded. The entrance aperture faces nadir through the −Z panel, which also carries the imager's radiator (`geometry.yaml`, `tcs.yaml`), so the baffle must keep direct sunlight and Earth-limb light off the front element without blocking the 29.9° field; and the near-telecentric rear group puts its largest element close to the focal plane, where it shares space with the cooler's cold finger. Both are interfaces with S2, *Spacecraft Thermal Control*, and S1, *Spacecraft Structures*.

---

## Summary

First-order design fixes EOSAT-1's imager as an 84.5 mm focal length covering a 45.056 mm detector line, a 29.856° field, at F/2.8 with a 30.2 mm entrance pupil. Paraxial optics, written as ray-transfer matrices, lays out a two-group telecentric model with a 112.5 mm track and clear apertures of 56.3 and 51.4 mm, consistent with the 98.3 × 98.3 × 176.5 mm reference envelope. Telecentricity keeps the band filters at near-normal incidence: at the edge of a non-telecentric lens the 665 nm filter would shift by 6.72 nm, against 1.29 nm from the F/2.8 cone alone in a telecentric one. Telecentricity does not remove the $\cos^4$ fall-off, which costs 12.8 % of the signal at the edge of the line (two methods agree within 0.8 %). An on-axis Cassegrain cannot serve, because its obscuration reaches 0.717 at this field and the detector line is 1.49 times wider than the aperture. A weighted trade with ±20 % weight sensitivity selects a refractive near-telecentric lens (4.10 against 2.95 for the catadioptric and off-axis TMA options) [X-01]. An f-number sweep places N = 2.8 just above the saturation limit of N = 2.65 set by PLR-06, giving the most full-resolution SNR (39.5 at 865 nm) at the cost of a ±6.9 µm depth of focus in the blue [X-02]. Chapter 4 turns that depth of focus, and the lens's aberrations, into an image-quality budget.

---

## Problems

**3.1** Design the first-order parameters of a 10 m GSD imager at 513 km with 5.5 µm pixels and EOSAT-1's 273.5 km swath, and find the f-number and aperture for Q = 1 at 665 nm.
*Answer:* $f$ = 282.2 mm; image line 150.4 mm; Q = 1 needs N = 8.27, D = 34.1 mm.

**3.2** Explain, with numbers, why an on-axis Cassegrain cannot cover EOSAT-1's field.
*Answer:* with an F/1 primary the secondary must be 0.717 of the aperture at the 29.856° field (0.394 on axis), shading about half the collecting area; and the 45.056 mm detector line is 1.49 times the 30.2 mm aperture, so the hole in the primary that passes the image would be wider than the primary.

**3.3** Compute the centre-wavelength shift of a 665 nm interference filter at a 10° chief-ray angle for effective indices of 2.0 and 1.8.
*Answer:* 2.51 nm and 3.10 nm (chief ray only).

**3.4** Redo the EOSAT-1 telescope trade with mass weighted twice as heavily (renormalising the other weights) and report whether the decision changes.
*Answer:* totals R 4.00, C 3.05, T 2.96; R still wins.

**3.5** Use ray-transfer matrices to find the effective focal length and back focal distance of two thin lenses of 100 mm and 50 mm focal length, 30 mm apart.
*Answer:* EFL 41.67 mm, BFD 29.17 mm (equal to the closed forms).

**3.6** Show that the image-plane irradiance of a distortion-free lens with a fixed entrance pupil falls as $\cos^4\theta$, whether or not the lens is telecentric, and evaluate the loss at EOSAT-1's swath edge.
*Answer:* flux into a pixel is $L\,A_{EP}\cos\theta\,\mathrm{d}\Omega$ with $\mathrm{d}\Omega = p^2\cos^3\theta/f^2$; the exit-pupil position does not appear. Loss 12.8 % at 14.928° (cos⁴ = 0.8717).

**3.7** Compare the TriScape100's published optics with EOSAT-1's: GSD and swath at 513 km, f-number, and the signal per pixel relative to EOSAT-1 for the same pixel pitch, scene and integration time.
*Answer:* 4.86 m and 19.9 km at 513 km; N = 6.11; signal per pixel (2.8/6.11)² = 0.210 of EOSAT-1's.

**3.8** Using Table 3.4, find the f-number at which the 865 nm 1 km SNR equals the IOCCG specification, and explain why EOSAT-1 does not choose it.
*Answer:* N = 4.64. The 1 km requirement is not the binding one; at N = 4.64 the full-resolution SNR at 865 nm would be 20.0, 0.51 of its value at N = 2.8, degrading the 33 m products that justify the instrument's GSD.

---

## Sources cited in this chapter

MIT-2.71, GASCON2017, KNIGHT2014, SIMERA-TS100, ECSS-E-HB-11 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: D1, *Concurrent Spacecraft Design*; S1, *Spacecraft Structures*; S2, *Spacecraft Thermal Control*. EOSAT-1 configuration files and simulator models are cited where used.

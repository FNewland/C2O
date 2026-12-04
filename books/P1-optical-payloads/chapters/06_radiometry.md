# Chapter 6 — Radiometry and the Signal Chain

> **Recommended background.** IOCCG Report 13, *Mission Requirements for Future Ocean-Colour Sensors*, Chapter 4 [IOCCG-13], for the reference radiances and SNR specifications; the radiometry pages of the *Ocean Optics Web Book* [OOWB]; EMVA 1288 *Linear* [EMVA1288-L] for the detector model of Chapter 5. The chapter uses the aperture of Chapter 3 [EXTENSION X-02] and the detector of Chapter 5 [EXTENSION X-04], and prepares the ocean-colour analysis of Chapter 9 and the calibration of Chapter 10.

An imager is a radiometer that happens to make pictures. Its job is to turn the radiance arriving at the aperture into a number that a scientist can turn back into radiance, with a known uncertainty, in every pixel and every band. This chapter follows that conversion step by step, along the chain of Figure 6.1. It starts with the radiometric quantities and their units, which cause more errors in payload work than any equation; describes the scene an ocean-colour instrument looks at; derives the camera equation that turns radiance into electrons by two routes; and then builds the instrument's signal-to-noise ratio, noise-equivalent radiance, dynamic range and radiometric uncertainty. Every step is worked on EOSAT-1 against the IOCCG reference radiances.

![Figure 6.1](figures/out/fig_P1_06_1_signal_chain.png)

**Figure 6.1** — The radiometric chain from Sun and scene to digital number, with the quantity at each stage for EOSAT-1's 443 nm band at $L_\mathrm{typ}$ and the 4.098 ms dwell.

*[Source: `figures/scripts/fig_P1_06_1_signal_chain.py`; values from `analysis/ch06_radiometry.py` block R2]*

## Learning outcomes

By the end of this chapter you will be able to:

1. Use radiance, irradiance, intensity and etendue correctly and convert between the unit systems used in ocean colour.
2. Compute top-of-atmosphere radiance for a scene from reflectance and solar geometry, and use the reference radiances $L_\mathrm{typ}$, $L_\mathrm{high}$ and $L_\mathrm{max}$.
3. Derive the signal electrons per pixel by two routes and compute the SNR, NEΔL and dynamic range of an instrument.
4. Set integration time, gain and quantisation for a mission's radiance range.
5. Budget transmittance and identify the signal-chain terms that dominate radiometric uncertainty.

---

## 6.1 Radiometric quantities

### 6.1.1 Radiance, irradiance, intensity and spectral quantities

Radiant flux, irradiance, intensity and radiance describe how optical power travels.

- **Radiant flux** $\Phi$ (W) is power.
- **Irradiance** $E$ (W m⁻²) is flux per unit area arriving at a surface.
- **Intensity** $I$ (W sr⁻¹) is flux per unit solid angle leaving a point source.
- **Radiance** $L$ (W m⁻² sr⁻¹) is flux per unit projected area per unit solid angle, $L = \mathrm{d}^2\Phi / (\mathrm{d}A \cos\theta \, \mathrm{d}\Omega)$.

Each has a spectral form, per unit wavelength: spectral radiance $L_\lambda$ in W m⁻² µm⁻¹ sr⁻¹ is the quantity ocean-colour requirements are written in. The band radiance an instrument sees is the integral of $L_\lambda$ over its spectral response; for a band of width $\Delta\lambda$ with flat response, $L_\mathrm{band} \approx L_\lambda \Delta\lambda$ [OOWB].

Radiance is the quantity an imager measures, for a reason the next section makes precise: in a lossless optical system it is conserved along a ray, so the radiance of the scene is the radiance at the focal plane, multiplied only by the transmittance of the optics. An imager's pixel therefore responds to scene radiance independently of the distance to the scene: GSD changes with altitude while the signal per pixel stays the same.

### 6.1.2 Etendue and conservation of radiance

The etendue $G$ of a beam is the product of an area and the projected solid angle it accepts. For an imager pixel at small field angles the etendue is the aperture area times the solid angle of the pixel seen from the aperture,

$$G = A_\mathrm{ap} \, \Omega_\mathrm{px} = \frac{\pi D^2}{4} \left(\frac{p}{f}\right)^2$$

and the flux reaching the pixel from a scene of radiance $L$ through optics of transmittance $\tau$ is

$$\Phi_\mathrm{px} = \tau \, L \, G$$

Etendue is conserved through a lossless system: on the image side the same beam has area $p^2$ and a cone of half-angle $U$, with projected solid angle $\pi \sin^2 U$, and in the paraxial limit $\sin U \approx 1/(2N)$ gives $G = p^2 \pi /(4N^2)$, identical to the object-side expression because $D = f/N$ [MIT-2.71].

For EOSAT-1, with $f$ = 84.5 mm (`payload.yaml`), N = 2.8 and $D$ = 30.18 mm [EXTENSION X-02], and $p$ = 5.5 µm, the aperture area is 7.153 × 10⁻⁴ m², the pixel solid angle 4.237 × 10⁻⁹ sr and the etendue 3.030 × 10⁻¹² m² sr. The image-side expression gives the same value to the last digit, which is the first check of the camera equation.

### 6.1.3 Units

Ocean-colour literature uses two unit systems for spectral radiance. IOCCG Report 13 writes W m⁻² µm⁻¹ sr⁻¹ [IOCCG-13]; the PACE Science Definition Team and much of NASA's ocean-colour heritage write mW cm⁻² µm⁻¹ sr⁻¹ [PACE-SDT]. The conversion is

$$1 \;\mathrm{mW\,cm^{-2}\,\mu m^{-1}\,sr^{-1}} = 10^{-3} \,\mathrm{W} \times 10^{4} \,\mathrm{m^{-2}} \,\mathrm{\mu m^{-1}\,sr^{-1}} = 10 \;\mathrm{W\,m^{-2}\,\mu m^{-1}\,sr^{-1}}$$

so a value in the PACE units is one tenth of the same radiance in IOCCG units. The typical radiance at 443 nm, 70.2 W m⁻² µm⁻¹ sr⁻¹ in IOCCG-13 Table 4.1, is 7.02 mW cm⁻² µm⁻¹ sr⁻¹, and at 865 nm 4.5 becomes 0.45.

#### Worked Example 6.1 — Two reports, one radiance

**Inputs.** IOCCG-13 Table 4.1 $L_\mathrm{typ}$(443) = 70.2 and $L_\mathrm{typ}$(865) = 4.5 W m⁻² µm⁻¹ sr⁻¹ [IOCCG-13]; the same quantities in the PACE report's Appendix II units [PACE-SDT].

**Method.** Multiply by 0.1 to pass from W m⁻² µm⁻¹ sr⁻¹ to mW cm⁻² µm⁻¹ sr⁻¹.

**Result.** 7.02 and 0.45 mW cm⁻² µm⁻¹ sr⁻¹.

**Sanity check.** The factor follows from 1 mW = 10⁻³ W and 1 cm⁻² = 10⁴ m⁻². A factor-of-ten unit error is the commonest radiometric mistake in a payload proposal, and it is invisible in an SNR table until someone checks the signal electrons by hand, as Worked Example 6.2 does.

A third unit appears in calibration work: the photon radiance in photons s⁻¹ m⁻² sr⁻¹, obtained by dividing the energy radiance by $hc/\lambda$. Detectors count photons, so the signal chain is easiest to follow in photons and electrons (Section 6.3).

---

## 6.2 The scene

### 6.2.1 Solar irradiance and reflectance

The Sun delivers a spectral irradiance $E_0(\lambda)$ at the top of the atmosphere that peaks in the blue-green and falls into the NIR; IOCCG-13 built its reference radiances from the Thuillier solar spectrum [IOCCG-13 §4.8.1]. A surface of reflectance $\rho$ illuminated at solar zenith angle $\theta_s$, if it reflects equally in all directions (a Lambertian surface), has radiance

$$L = \frac{\rho \, E_0 \cos\theta_s}{\pi}$$

The factor π is the projected solid angle of a hemisphere. Ocean colour uses the remote-sensing reflectance $R_{rs} = L_w / E_d$, the ratio of water-leaving radiance to downwelling irradiance just above the surface, which is of order 10⁻³ to 10⁻² sr⁻¹ for open ocean in the blue and almost zero in the NIR [OOWB].

### 6.2.2 Top-of-atmosphere radiance over the ocean

Over the ocean, most of what the instrument sees is atmosphere. The top-of-atmosphere radiance decomposes as

$$L_\mathrm{TOA} = L_r + L_a + t \, L_{wc} + T \, L_g + t \, L_w$$

with $L_r$ Rayleigh scattering by air molecules, $L_a$ aerosol scattering (including its coupling with Rayleigh), $L_{wc}$ whitecaps, $L_g$ sun glint and $L_w$ the water-leaving radiance carrying the ocean-colour signal; $t$ and $T$ are diffuse and direct transmittances of the atmosphere [IOCCG-10], [OOWB]. Rayleigh scattering grows as $\lambda^{-4}$, so in the blue it makes up most of $L_\mathrm{TOA}$, and the water-leaving radiance is typically of the order of a tenth of the total [IOCCG-10]. Ocean colour therefore demands high SNR and tight calibration: an error of 1 % in $L_\mathrm{TOA}$ at 443 nm is an error of about 10 % in $L_w$. Chapter 9 develops atmospheric correction, which uses the 865 nm band, where $L_w$ is near zero over open ocean, to estimate the aerosol term.

### 6.2.3 Reference radiances

Requirements are written against reference radiances. IOCCG-13 Table 4.1 gives, per band, a typical clear-sky ocean radiance $L_\mathrm{typ}$ at which the SNR is specified; a maximum $L_\mathrm{max}$ computed for an albedo of 1.1 at normal incidence, a bright cloud; and, for the SeaWiFS bands, a range $L_\mathrm{min}$ to $L_\mathrm{high}$ that contains the TOA radiances of valid ocean retrievals in a global day of SeaWiFS data, with the highest and lowest 0.5 % removed [IOCCG-13 §4.8.1]. The report adds that no band should saturate below $L_\mathrm{high}$ and that at least some bands should not saturate at $L_\mathrm{max}$. The report states the $L_\mathrm{typ}$ values were built from SeaWiFS and MODIS experience and a solar irradiance spectrum, and that sensors with different solar and viewing geometries may need adjustments; it does not state a single solar zenith for them. Figure 6.2 plots the table.

![Figure 6.2](figures/out/fig_P1_06_2_ltyp.png)

**Figure 6.2** — Typical ($L_\mathrm{typ}$), high ($L_\mathrm{high}$) and maximum ($L_\mathrm{max}$) TOA radiances of IOCCG-13 Table 4.1, redrawn from the tabulated values, with EOSAT-1's four bands shaded and each band's saturation radiance at the nominal 4.098 ms dwell marked.

*[Source: `figures/scripts/fig_P1_06_2_ltyp.py`; values [IOCCG-13] Table 4.1]*

EOSAT-1 uses the IOCCG-13 rows at 443, 555, 665 and 865 nm for its four bands; the 560 nm band takes the 555 nm row [EXTENSION X-06]. Interpolating the table to 560 nm gives 32.86 W m⁻² µm⁻¹ sr⁻¹, 3.1 % below the 555 nm value, so the 560 nm signal in this chapter is optimistic by that amount; Chapter 8 returns to the point.

---

## 6.3 From radiance to electrons

This section follows the middle of the chain of Figure 6.1, from the radiance at the aperture to the electrons in a pixel.

### 6.3.1 The camera equation: etendue route

Combining $\Phi_\mathrm{px} = \tau L G$ with the photon energy $hc/\lambda$, the integration time $t$ and the QE $\eta$ gives the signal in electrons per pixel:

$$S = \frac{\pi}{4} \left(\frac{D}{f}\right)^2 p^2 \; \tau \, \eta \; L_\lambda \Delta\lambda \; \frac{\lambda \, t}{h c} = \frac{\pi \, p^2}{4 N^2} \, \tau \, \eta \, L_\lambda \Delta\lambda \, \frac{\lambda \, t}{h c}$$

This is the camera equation. It contains every design variable an engineer controls: the f-number (aperture for a given focal length), the pixel pitch, the transmittance, the QE, the band width and the integration time. Two omissions are worth noticing. The focal length appears only through N, so a camera with a longer focal length and the same f-number collects the same electrons per pixel from the same radiance; and the altitude does not appear at all, for the reason given in Section 6.1.1.

### 6.3.2 The irradiance route and the exact cone factor

The second route works on the image side. A lens of f-number N produces, on axis, an image-plane irradiance from a Lambertian scene of radiance $L$

$$E = \pi \tau L \sin^2 U = \frac{\pi \tau L}{1 + 4N^2}$$

where $U$ is the marginal-ray half-angle in image space and the second form uses $\tan U = 1/(2N)$, exact for an aplanatic lens focused at infinity. The paraxial form used in the etendue route is $\pi\tau L/(4N^2)$. The two differ by the factor $4N^2/(1+4N^2)$, which at N = 2.8 is 0.9691. The exact route therefore gives 3.1 % fewer electrons than the etendue route, a difference that is negligible at f/8 and grows quickly for faster lenses. This book quotes the etendue-route values, as `NUMBERS.md` H3 does, and records the exact-cone values beside them. Away from the axis the irradiance falls further, as $\cos^4$ of the field angle for a distortion-free lens with a fixed pupil; at EOSAT-1's 14.93° field edge the factor is 0.872 (Chapter 3 §3.2.4).

#### Worked Example 6.2 — Signal electrons at $L_\mathrm{typ}$, two routes

**Inputs.** $L_\mathrm{typ}$ = 70.2, 33.9, 16.0, 4.5 W m⁻² µm⁻¹ sr⁻¹ at 443/555/665/865 nm [IOCCG-13]; band widths 20/35/30/40 nm [EXTENSION X-06]; N = 2.8 [EXTENSION X-02]; τ = 0.65/0.72/0.72/0.70 [EXTENSION X-05]; QE = 0.45/0.60/0.58/0.30 [EXTENSION X-04]; $p$ = 5.5 µm (`payload.yaml`); $t$ = 4.098 ms [EXTENSION X-07].

**Method.** Evaluate the camera equation (etendue route) and the exact-cone irradiance route. Then check the 443 nm value by hand, one factor at a time.

**Result.** Table 6.1.

**Table 6.1** — Signal electrons per pixel at $L_\mathrm{typ}$, 4.098 ms.

| Band (nm) | Image irradiance (W m⁻²) | Etendue route (e⁻) | Exact cone (e⁻) | Ratio | Responsivity (e⁻ per W m⁻² µm⁻¹ sr⁻¹) |
|---|---|---|---|---|---|
| 443 | 0.0914 | 11 374 | 11 023 | 0.9691 | 162.0 |
| 560 | 0.0856 | 17 946 | 17 392 | 0.9691 | 529.4 |
| 665 | 0.0346 | 8 334 | 8 077 | 0.9691 | 520.9 |
| 865 | 0.0126 | 2 044 | 1 981 | 0.9691 | 454.3 |

*[Source: `analysis/ch06_radiometry.py` block R2]*

The hand check at 443 nm: the band radiance is $L_\lambda\Delta\lambda$ = 70.2 × 0.020 = 1.404 W m⁻² sr⁻¹. The paraxial cone factor $\pi/(4N^2)$ = 0.10018, so with τ = 0.65 the image irradiance is 0.09142 W m⁻². On a 30.25 µm² pixel that is 2.766 pW. In 4.098 ms at 443 nm, where one photon carries 4.48 × 10⁻¹⁹ J, the pixel receives 25 276 photons, and with QE 0.45 it collects 11 374 electrons.

**Sanity check.** The hand calculation reproduces the script, and the exact-cone ratio equals $4N^2/(1+4N^2)$ in every band, as it must, since the two routes differ only in that factor. The responsivity column shows why the 443 nm band, despite the highest radiance, does not give the largest signal: its narrow width (20 nm), lower QE and lower transmittance cost a factor of 3.27 in responsivity against the 560 nm band.

### 6.3.3 Transmittance budget

The transmittance of extension X-05 (0.65/0.72/0.72/0.70) is the product of the losses between the aperture and the detector. Table 6.2 builds it from four terms, each an assumption of a representative design: about twenty air–glass surfaces for the ten-element refractive lens of X-01, each with a broadband VNIR anti-reflection coating; internal absorption in roughly 60 mm of glass, higher in the blue; the peak transmittance of the strip interference filters; and the detector cover window.

**Table 6.2** — Transmittance budget behind X-05 (all terms assumed for a representative design).

| Band (nm) | 20 AR surfaces | Glass internal | Strip filter | Window | Product | X-05 | Difference |
|---|---|---|---|---|---|---|---|
| 443 | 0.887 (0.6 %/surface) | 0.90 | 0.82 | 0.99 | 0.648 | 0.65 | −0.3 % |
| 560 | 0.923 (0.4 %/surface) | 0.97 | 0.85 | 0.99 | 0.753 | 0.72 | +4.6 % |
| 665 | 0.923 (0.4 %/surface) | 0.98 | 0.85 | 0.99 | 0.761 | 0.72 | +5.7 % |
| 865 | 0.887 (0.6 %/surface) | 0.98 | 0.83 | 0.99 | 0.714 | 0.70 | +2.0 % |

*[Source: `analysis/ch06_radiometry.py` block R5]*

The budget reproduces X-05 within 6 %, and X-05 is the lower in three bands, so this book keeps it as a conservative value. The budget shows where transmittance is lost: the filter costs 15–18 %, the surfaces 8–11 %, and the glass 10 % in the blue. Blue internal absorption is the term that radiation darkening of non-cerium-doped glasses would grow over life; X-01 specifies radiation-tolerant glasses for the front elements to limit it.

---

## 6.4 SNR, NEΔL and dynamic range

### 6.4.1 SNR at $L_\mathrm{typ}$ and its specification

The SNR of one pixel follows from the signal of Table 6.1 and the noise model of Chapter 5. IOCCG-13 specifies SNR at $L_\mathrm{typ}$ of 1000 in the visible bands and 600 at 865 nm, for products at the 1 km resolution of the heritage open-ocean sensors, with 300 m recommended for coastal waters [IOCCG-13 §4.8.2.2]. A 33.4 m instrument meets such a specification by aggregation.

### 6.4.2 Aggregation and binning

Averaging $n$ pixels with uncorrelated noise multiplies the SNR by $\sqrt{n}$. A 300 m square holds $(300/33.39)^2$ = 80.7 EOSAT-1 pixels and a 1 km square 896.9, so the SNR grows by factors of 8.98 and 29.95. The assumption of uncorrelated noise holds for shot and read noise; it fails for residual fixed-pattern noise and for stray light, which aggregation does not reduce, and Chapter 10 has to keep those below the aggregated temporal noise.

The noise-equivalent spectral radiance (NEΔL) is the radiance change that equals the noise, $\mathrm{NE\Delta L} = L / \mathrm{SNR}$ at the reference radiance. IOCCG Report 1 set NEΔL targets for an operational ocean-colour sensor: below 0.035 W m⁻² µm⁻¹ sr⁻¹ in the visible and below 0.025 in the NIR, with 0.05 as a minimum for simple sensors [IOCCG-1 §5.1.3].

#### Worked Example 6.3 — SNR at full resolution, 300 m and 1 km

**Inputs.** Signals of Table 6.1; detector noise of Chapter 5 (read noise 25 e⁻, dark 0.82 e⁻, quantisation 2.82 e⁻); aggregation counts 80.7 and 896.9; IOCCG-13 specifications; IOCCG-1 NEΔL targets.

**Method.** SNR per pixel from the linear model, multiplied by $\sqrt{n}$; NEΔL as $L_\mathrm{typ}$/SNR; the aggregate side at which each band meets its specification, $\mathrm{GSD} \times \mathrm{SNR_{spec}}/\mathrm{SNR_{px}}$.

**Result.** Table 6.3.

**Table 6.3** — EOSAT-1 SNR and NEΔL at $L_\mathrm{typ}$, 4.098 ms.

| Band (nm) | SNR pixel | SNR 300 m | SNR 1 km | IOCCG-13 spec (1 km) | Margin at 1 km | Side meeting spec | NEΔL pixel | NEΔL 2 × 2 | NEΔL 300 m | NEΔL 1 km |
|---|---|---|---|---|---|---|---|---|---|---|
| 443 | 103.8 | 933 | 3109 | 1000 | 3.11 | 322 m | 0.676 | 0.338 | 0.0753 | 0.0226 |
| 560 | 131.7 | 1183 | 3943 | 1000 | 3.94 | 254 m | 0.257 | 0.129 | 0.0287 | 0.0086 |
| 665 | 88.0 | 791 | 2636 | 1000 | 2.64 | 379 m | 0.182 | 0.091 | 0.0202 | 0.0061 |
| 865 | 39.5 | 355 | 1183 | 600 | 1.97 | 507 m | 0.114 | 0.057 | 0.0127 | 0.0038 |

NEΔL in W m⁻² µm⁻¹ sr⁻¹.

*[Source: `analysis/ch06_radiometry.py` block R3; equal to `NUMBERS.md` H3]*

**Sanity check.** The 1 km SNR divided by the pixel SNR is 29.95 in every band, and the side meeting the specification, squared and divided by the GSD squared, gives the pixel count $(\mathrm{SNR_{spec}}/\mathrm{SNR_{px}})^2$ (93 pixels at 443 nm, for example). At 1 km every band exceeds its specification by a factor of 2 to 4 and meets the IOCCG-1 NEΔL targets; at 300 m none meets the 1000-class SNR specification, and the 443 nm band misses even the 0.05 NEΔL minimum. Figure 6.3 shows the same result as curves.

![Figure 6.3](figures/out/fig_P1_06_3_snr_aggregation.png)

**Figure 6.3** — SNR at $L_\mathrm{typ}$ against aggregate side for EOSAT-1's four bands at the nominal 4.098 ms dwell (solid) and the 2.0 ms commanded default (dotted), with the IOCCG-13 specification at 1 km.

*[Source: `figures/scripts/fig_P1_06_3_snr_aggregation.py`]*

So the instrument is a 33 m imager whose ocean-colour products are 250–510 m products, set by the band and the specification. A CubeSat ocean-colour sensor of this aperture should be described in those terms, and the description frames Chapter 9's discussion of which science EOSAT-1 can do at full resolution (fronts, plumes, current boundaries) and which it does at aggregate scale (chlorophyll retrievals to the IOCCG standard).

#### Worked Example 6.4 — The 2.0 ms default and the full dwell

**Inputs.** The simulator's commanded default integration time of 2.0 ms per band (`PAYLOAD_SET_INTEGRATION_TIME`, manual 06 commandable settings) against the 4.098 ms line period [EXTENSION X-07].

**Method.** Recompute the signal with $t$ = 2.0 ms and apply the noise model.

**Result.** Pixel SNR 70.6, 90.4, 59.3 and 24.7; 1 km SNR 2114, 2707, 1777 and 740. Commanding the full dwell raises the SNR by factors of 1.471, 1.457, 1.484 and 1.599.

**Sanity check.** In a shot-limited band the gain would be $\sqrt{4.098/2.0}$ = 1.431; the computed gains exceed it, most at 865 nm, because a shorter dwell also pushes the signal towards the read-noise floor, where SNR falls in proportion to the signal. Even at 2.0 ms the 1 km products meet the IOCCG specification in all four bands, but the 865 nm margin shrinks from 1.97 to 1.23. An operator who leaves the default in place gives away a third of the SNR and gains a sharper along-track image (Chapter 7 shows the smear MTF at Nyquist rises from 0.720 to 0.929); the choice should be written into the imaging procedure.

### 6.4.3 Saturation and $L_\mathrm{max}$

The saturation radiance of a band is the radiance that fills the well in one dwell, $L_\mathrm{sat} = S_\mathrm{FW} / \mathcal{R}$, with $\mathcal{R}$ the responsivity of Table 6.1.

#### Worked Example 6.5 — Saturation at $L_\mathrm{max}$

**Inputs.** Full well 40 000 e⁻ [EXTENSION X-04]; responsivities of Table 6.1; $L_\mathrm{min}$, $L_\mathrm{high}$ and $L_\mathrm{max}$ from IOCCG-13 Table 4.1 (for 560 nm the 555 nm row).

**Method.** $L_\mathrm{sat}$ per band; well fill at the three reference radiances; the dwell that would put $L_\mathrm{max}$ at 90 % of full well, and the SNR that dwell gives at $L_\mathrm{typ}$.

**Result.** Table 6.4.

**Table 6.4** — Saturation and dynamic range at 4.098 ms, and the short-dwell alternative.

| Band (nm) | $L_\mathrm{sat}$ | $L_\mathrm{sat}/L_\mathrm{typ}$ | $L_\mathrm{sat}/L_\mathrm{high}$ | Fill at $L_\mathrm{min}$ | Fill at $L_\mathrm{high}$ | Fill at $L_\mathrm{max}$ | Dwell for $L_\mathrm{max}$ at 90 % | SNR pixel at that dwell | SNR 1 km |
|---|---|---|---|---|---|---|---|---|---|
| 443 | 246.9 | 3.52 | 2.44 | 0.170 | 0.409 | 2.69 | 1.371 ms | 57.1 | 1711 |
| 560 | 75.6 | 2.23 | 1.45 | 0.251 | 0.688 | 8.51 | 0.433 ms | 37.7 | 1130 |
| 665 | 76.8 | 4.80 | 2.02 | 0.130 | 0.495 | 6.98 | 0.528 ms | 26.0 | 779 |
| 865 | 88.1 | 19.57 | 5.50 | 0.025 | 0.182 | 3.78 | 0.975 ms | 14.5 | 435 |

Radiances in W m⁻² µm⁻¹ sr⁻¹.

*[Source: `analysis/ch06_radiometry.py` block R4]*

**Sanity check.** The fill at $L_\mathrm{max}$ equals `NUMBERS.md` H3's "Lmax / full well" column, and $L_\mathrm{sat} = L_\mathrm{max}$ / fill in every band.

Every band saturates at $L_\mathrm{max}$, so EOSAT-1 does not meet IOCCG-13's wish that some bands stay linear on clouds; and every band stays linear to at least 1.45 times $L_\mathrm{high}$, so it does meet the firmer requirement that no band saturate on valid ocean. This is the dynamic-range policy of extension X-08, which accepts saturation on clouds and bright land. The text of X-08 states the saturation threshold as "about 2.7 × $L_\mathrm{typ}$(443)"; that figure is the $L_\mathrm{max}$ fill expressed in full wells, and Table 6.4 replaces it with the computed 3.52, 2.23, 4.80 and 19.57 × $L_\mathrm{typ}$ (correction logged in `analysis/EXTENSIONS_ch06.md`).

The short-dwell column shows what a no-saturation design would cost. Because the integration time is commandable per band, an operator could set each band to keep $L_\mathrm{max}$ inside the well. The 560 nm band would still meet its 1 km specification at 0.433 ms (SNR 1130), but the 665 nm and 865 nm bands would fall below it. A dual-gain readout, or two exposures per line, would avoid the loss; both add complexity the configuration does not have, which is why the question stays open for the author (open question Q3).

The well-fill column also shows a waste. At $L_\mathrm{typ}$ the 865 nm band uses 5.1 % of the well and at $L_\mathrm{high}$ only 18.2 %, so most of its dynamic range serves clouds. A higher gain in the NIR, or a wider NIR band, would trade unneeded headroom for SNR; Chapter 8 discusses the band-width side of that trade. Figure 6.4 plots the well fill of every band against radiance.

![Figure 6.4](figures/out/fig_P1_06_4_well_fill.png)

**Figure 6.4** — Well fill against band radiance at 4.098 ms for the four bands, with $L_\mathrm{typ}$, $L_\mathrm{high}$ and the clipped $L_\mathrm{max}$ marked. The 560 nm band reaches full well first; the 865 nm band uses a twentieth of its well at $L_\mathrm{typ}$.

*[Source: `figures/scripts/fig_P1_06_4_well_fill.py`]*

### 6.4.4 Quantisation and gain setting

The analogue gain sets how many electrons one DN represents. Table 6.5 compares the baseline mapping with two coarser settings.

**Table 6.5** — ADC gain options for a 12-bit converter and a 40 000 e⁻ well.

| Setting | e⁻/DN | Electrons at code 4095 | Quantisation noise (e⁻) | Read noise (DN) | SNR at 865 nm, $L_\mathrm{typ}$ |
|---|---|---|---|---|---|
| Full well mapped to the range (baseline) | 9.77 | 39 990 | 2.82 | 2.56 | 39.50 |
| Read noise sampled at 2 DN | 12.50 | 51 188 | 3.61 | 2.00 | 39.47 |
| Read noise sampled at 1 DN | 25.00 | 102 375 | 7.22 | 1.00 | 39.18 |

*[Source: `analysis/ch06_radiometry.py` block R6]*

Mapping the full well to the converter's range uses all 4096 codes for the linear range and leaves the read noise at 2.56 DN, enough for the noise statistics to be measured without bias. A coarser gain wastes codes above the full well and adds quantisation noise; at 25 e⁻/DN the 865 nm SNR loses 0.8 %. IOCCG-13 recommends a 14-bit converter for a sensor that keeps clouds in range and advises against bilinear gains [IOCCG-13 §4.8.4.1]. EOSAT-1's detector has a dynamic range of 1 600 (Chapter 5), which a 12-bit converter already covers; more bits would only help if the full well were larger. The Sentinel-2 MSI, by comparison, records 12-bit data and states a radiometric accuracy below 5 % with a 3 % goal [S2-RAD].

---

## 6.5 SNR versus solar zenith and season

The reference radiances describe one geometry. As the solar zenith angle grows, the irradiance on a horizontal surface falls as $\cos\theta_s$ and the scene darkens. A first-order model scales $L_\mathrm{TOA}$ by $\cos\theta_s / \cos\theta_\mathrm{ref}$, which ignores the growth of the Rayleigh path radiance at large zenith angles (longer slant paths add scattered light) and so underestimates the radiance near the terminator; it is conservative for SNR.

EOSAT-1's orbit fixes the geometry. Its local time of ascending node is 10:01 (Chapter 2, from O1's NUMBER_LOG), and Chapter 2 computes a solar zenith of 29.7° at the equator at equinox and 37.2° at the solstices. This chapter takes $\theta_\mathrm{ref}$ = 30° as the geometry of $L_\mathrm{typ}$ for EOSAT-1, an assumption close to the equinox equator crossing.

The 1 km SNR at 865 nm, the band with least margin, falls to its specification of 600 at a solar zenith of 71.6°. At 665 nm the limit is 80.6° and at 443 nm 83.2°. Holding the local solar time constant at the 10:01 crossing, which is a fair approximation for a near-polar orbit, the 71.6° limit holds between 68.7° S and 68.7° N at equinox, and from 42.7° S to the North Pole at the June solstice (mirrored in December). Between those latitudes and the planner's 10° solar-elevation gate (`planner.yaml: default_min_solar_elevation_deg`), which corresponds to an 80° zenith, EOSAT-1 images with less than specified NIR SNR, so atmospheric correction at high winter latitudes will be noisier. Problem 6.5 asks for the limit.

---

## 6.6 Radiometric accuracy: the uncertainty budget

SNR describes precision. Accuracy, the closeness of the calibrated radiance to the true radiance, is set by the calibration chain. IOCCG-13 sets a goal of 0.5 % TOA uncertainty after vicarious calibration [IOCCG-13 §4.8.4], and Meister's summary of the working group notes that such a total needs individual terms of 0.2 % or less, and that pre-launch absolute calibration before vicarious correction is about 2 % [MEISTER2011]. A land imager such as Sentinel-2 MSI states below 5 % with a 3 % goal [S2-RAD]. EOSAT-1, with no solar diffuser [EXTENSION X-09], sets itself the 5 % class of requirement for its Level-1 radiance, and relies on vicarious calibration (Chapter 10) for the much tighter accuracy that ocean-colour products need.

Table 6.6 builds a 1σ budget. Each term is listed with its basis; terms without a published basis are assumptions that Chapter 10 and Chapter 13 must turn into measured values.

**Table 6.6** — EOSAT-1 Level-1 radiometric uncertainty budget (1σ, at $L_\mathrm{typ}$).

| Term | 1σ (%) | Basis |
|---|---|---|
| Pre-flight absolute calibration (sphere and radiometer transfer) | 2.0 | Pre-launch value quoted by [MEISTER2011] |
| Transfer from calibration source to flight (vacuum, temperature) | 1.0 | Assumed |
| On-orbit degradation tracking residual (lunar and lamp, X-09) | 1.5 | Assumed |
| Detector non-linearity residual | 0.5 | Assumed; verified by PTC linearity (Chapter 13) |
| Stray-light residual | 1.0 | Assumed; IOCCG-13 §4.9.7 asks for half the accuracy goal after correction |
| Polarisation sensitivity (1 % × DoLP 0.5, uncorrected) | 0.5 | Chapter 8 §8.5 |
| Spectral response knowledge (centre ±0.5 nm) | 0.5 | Assumed; IOCCG-13 §4.9.4 asks for 0.5 nm |
| Dark and offset residual | 0.2 | Chapter 5 §5.4 |
| Temporal noise, 1 km aggregate, 865 nm | 0.08 | Table 6.3 (1/1183) |
| **Root sum square** | **3.01** | Target 5 %; margin 1.99 percentage points |

*[Source: `analysis/ch06_radiometry.py` block R8]*

The budget meets 5 % with a margin of two percentage points. Its dominant term, the pre-flight absolute calibration, carries 44 % of the variance on its own, and the degradation-tracking residual is second. Temporal noise, the subject of most of this chapter, contributes 0.08 % once aggregated to 1 km, so the accuracy of EOSAT-1's radiances will be decided by its calibration chain.

---

## Summary

Radiance is conserved through optics, so a pixel's signal depends on the scene radiance, the f-number, the pixel area, the transmittance, the QE, the band width and the dwell, and not on the altitude. The camera equation and the exact-cone irradiance route give EOSAT-1 11 374, 17 946, 8 334 and 2 044 electrons per pixel at the IOCCG typical radiance, the second route 3.1 % lower at f/2.8, and a hand calculation at 443 nm confirms the first. At full resolution the instrument reaches SNR 40–132; aggregated to 1 km it exceeds the IOCCG specification by factors of 2.0 to 3.9 and meets the IOCCG-1 NEΔL targets, and it meets the specification at squares of 254–507 m. Commanding the full 4.098 ms dwell instead of the 2.0 ms default buys 46–60 % in SNR. All bands saturate on clouds and none on valid ocean, which satisfies IOCCG-13's no-saturation-below-$L_\mathrm{high}$ rule and corrects the saturation multiple stated in X-08. The NIR band's 1 km SNR falls to specification at a 71.6° solar zenith. A 1σ Level-1 uncertainty budget totals 3.0 %, dominated by pre-flight calibration, which is where Chapter 10 picks up.

---

## Problems

**6.1** Derive the camera equation from etendue conservation and evaluate the etendue of one EOSAT-1 pixel.

**6.2** Convert the PACE-SDT typical radiance at 865 nm (0.45 mW cm⁻² µm⁻¹ sr⁻¹) into photons per second reaching one EOSAT-1 pixel, at the aperture and after the optics.

**6.3** Choose the integration time that puts $L_\mathrm{max}$(443) at 90 % of full well, and compute the pixel and 1 km SNR at $L_\mathrm{typ}$ with that dwell.

**6.4** Compute NEΔL for a 2 × 2 binned product in each band and compare it with the IOCCG-1 targets. At what aggregation does every band meet them?

**6.5** With radiance scaling as $\cos\theta_s$ from a 30° reference, at what solar zenith does the 1 km SNR at 865 nm fall below 600?

**6.6** Set the ADC gain so that the read noise is sampled at 1 DN. What happens to the quantisation noise, the usable range and the 865 nm SNR?

**6.7** Build a 1σ radiometric uncertainty budget whose total meets 5 %, starting from a 2 % pre-flight calibration, and identify its dominant term.

### Answers

**6.1** $G$ = 3.030 × 10⁻¹² m² sr.

**6.2** 2.375 × 10⁶ photons/s at the aperture; 1.663 × 10⁶ photons/s at the pixel (τ = 0.70); 2 044 e⁻ per 4.098 ms dwell.

**6.3** 1.371 ms; SNR 57.1 per pixel, 1711 at 1 km (from 103.8 and 3109).

**6.4** 0.338 / 0.129 / 0.091 / 0.057 W m⁻² µm⁻¹ sr⁻¹; none meets 0.035 (0.025 in the NIR). At 300 m only 443 nm fails (0.075); at 1 km all meet (0.0226 / 0.0086 / 0.0061 / 0.0038).

**6.5** 71.6°.

**6.6** 25 e⁻/DN; quantisation noise rises from 2.82 to 7.22 e⁻, codes above 40 000 e⁻ are unused (range to 102 375 e⁻), SNR at 865 nm falls from 39.50 to 39.18.

**6.7** Table 6.6: RSS 3.01 %, dominated by pre-flight absolute calibration (44 % of the variance).

---

## Sources cited in this chapter

IOCCG-13, OOWB, EMVA1288-L, MIT-2.71, PACE-SDT, IOCCG-10, IOCCG-1, S2-RAD, MEISTER2011 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: O1, *Spacecraft Mission Operations*. EOSAT-1 configuration files and simulator models are cited where used.

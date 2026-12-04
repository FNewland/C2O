# Chapter 2 — Earth's Magnetic Field and the Magnetosphere

> **Recommended background.** Chapter 1 (solar wind, Kp and Ap). The field model used throughout is the International Geomagnetic Reference Field, 14th generation (IGRF-14), with coefficients from NOAA NCEI [NOAA-IGRF] and the spherical-harmonic formulation described for the previous generation by Alken and colleagues [ALKEN2021]. Magnetic coordinates are computed with the open IRBEM library [IRBEM] as distributed in SpacePy [SPACEPY]. The requirements quoted are from ECSS-E-ST-10-04C Rev.1, clauses 5 and 8 [ECSS-E-ST-10-04].

The geomagnetic field does three jobs in this book. It is an environment in its own right: the magnetorquers and magnetometer of EOSAT-1 depend on knowing it, and Chapter 13 treats it as an attitude-control input. It is a shield: charged particles from the Sun and from outside the solar system can only reach a point in orbit if they have enough rigidity to cross the field lines above it, which is the subject of Chapter 4. And it is a trap: particles that do get in, or are created inside, can be held for years on closed field lines, forming the radiation belts of Chapter 3. Every radiation model is therefore organised in magnetic coordinates, and an engineer who wants to understand where EOSAT-1 receives its dose has to understand the field first.

This chapter describes the field and the magnetosphere it creates, derives the dipole field and the guiding-centre motion of trapped particles, defines the magnetic coordinates (B, L) that index the trapped-particle models, and locates the South Atlantic Anomaly at EOSAT-1's altitude. The worked example propagates one day of the EOSAT-1 orbit, evaluates IGRF-14 and McIlwain L along it, counts the passes through the anomaly and the auroral zone, and compares the simulator's tilted dipole with IGRF-14.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute the dipole field at any point and evaluate the IGRF-14 spherical-harmonic field at a satellite position.
2. Compute McIlwain L and the (B, L) coordinates that index trapped-particle models.
3. Explain the regions of the magnetosphere (plasmasphere, radiation belts, plasma sheet, polar cap) and say where EOSAT-1 crosses them.
4. Locate and map the South Atlantic Anomaly at 513 km and describe its secular drift.

---

## 2.1 The geomagnetic field

### 2.1.1 Sources of the field and the dipole approximation

Under quiet conditions more than 90 % of the field measured at the Earth's surface comes from a magnetohydrodynamic dynamo in the liquid outer core [ECSS-E-ST-10-04, cl. 5.1.2]. Magnetised rocks in the crust add a static field that decays quickly with altitude; in low Earth orbit the crustal signature is no more than about 20 nT. Currents in the ionosphere add a daily variation and, at auroral latitudes of roughly 55 to 65 magnetic degrees, an auroral electrojet whose field can reach several hundred nanotesla at ground level or in low orbit during disturbed periods [ECSS-E-ST-10-04, cl. 5.1.3]. Currents in the magnetosphere (at the magnetopause, across the tail and in the ring current) add a field that grows with geomagnetic activity [ECSS-E-ST-10-04, cl. 5.1.4]. For a spacecraft at 513 km the core field is tens of thousands of nanotesla, so the internal model carries almost everything, and the external terms matter mainly for storm-time magnetometer residuals (Chapter 13) and for particle shielding (Chapter 4).

Far from the Earth the core field is close to that of a magnetic dipole. A dipole of moment $\mathbf{m}$ at the Earth's centre produces, at position $\mathbf{r}$,

$$\mathbf{B} = \frac{\mu_0}{4\pi r^3}\left[3(\mathbf{m}\cdot\hat{\mathbf{r}})\,\hat{\mathbf{r}} - \mathbf{m}\right]$$

In spherical coordinates aligned with the dipole axis, with $\theta_m$ the magnetic colatitude and $\lambda = 90° - \theta_m$ the magnetic latitude, the components are

$$B_r = -2B_0\left(\frac{R_E}{r}\right)^3\cos\theta_m$$

$$B_\theta = -B_0\left(\frac{R_E}{r}\right)^3\sin\theta_m$$

and the magnitude is

$$|\mathbf{B}| = B_0\left(\frac{R_E}{r}\right)^3\sqrt{1+3\sin^2\lambda}$$

where $B_0 = \mu_0 m/(4\pi R_E^3)$ is the equatorial field at the reference radius $R_E$. The field is radial and twice as strong at the magnetic poles as at the magnetic equator at the same radius, which is the first limiting case to check in any field code. The sign convention reflects the Earth's present polarity: the dipole points south, so field lines leave the southern hemisphere and enter the northern one.

The dipole parameters follow from the first three coefficients of the spherical-harmonic model (Section 2.1.2):

$$B_0 = \sqrt{(g_1^0)^2 + (g_1^1)^2 + (h_1^1)^2}$$

and the north geomagnetic pole, where the dipole axis pierces the northern hemisphere, lies at colatitude $\arccos(-g_1^0/B_0)$ and east longitude $\arctan2(-h_1^1, -g_1^1)$. Evaluating the IGRF-14 coefficients at EOSAT-1's epoch (2026-08-20) gives $g_1^0$ = −29 329 nT, $g_1^1$ = −1394 nT and $h_1^1$ = 4510 nT, so $B_0$ = 29.71 µT at the IGRF reference radius of 6371.2 km, a dipole moment of 7.68 × 10²² A m², and a north geomagnetic pole at 80.86° N, 72.83° W (`analysis/ch02_igrf_track.py`). The dipole axis is therefore tilted 9.14° from the rotation axis; ECSS-E-ST-10-04 quotes "around 11 degrees" [cl. 5.1.2], a value the tilt had decades ago and has been reducing since. The moment is shrinking: the same calculation for 2000 gives 7.79 × 10²² A m², a decline of 0.52 % per decade.

At EOSAT-1's mean orbital radius of 6871.9 km the centred dipole gives 23.66 µT at the magnetic equator and 47.32 µT at the magnetic poles. Those two numbers bound the field a pure dipole would produce along the orbit; Section 2.4 shows how far the real field departs from them.

### 2.1.2 Spherical-harmonic models: IGRF-14 and WMM2025

Outside the sources, the field is the negative gradient of a scalar potential, $\mathbf{B} = -\nabla V$, and the potential is expanded in spherical harmonics:

$$V(r,\theta,\phi,t) = a\sum_{n=1}^{N}\sum_{m=0}^{n}\left(\frac{a}{r}\right)^{n+1}\left[g_n^m(t)\cos m\phi + h_n^m(t)\sin m\phi\right]P_n^m(\cos\theta)$$

where $a$ = 6371.2 km is the reference radius, $\theta$ and $\phi$ are geocentric colatitude and east longitude, $P_n^m$ are the Schmidt semi-normalised associated Legendre functions, and $g_n^m$, $h_n^m$ are the Gauss coefficients [ALKEN2021]. The $n = 1$ terms are the dipole, $n = 2$ the quadrupole, and so on. Because each term falls as $(a/r)^{n+2}$ in the field, high-degree structure fades with altitude: at 513 km the degree-13 terms are reduced by $(6371.2/6884)^{15} \approx 0.31$ relative to the surface, compared with $(6371.2/6884)^{3} \approx 0.79$ for the dipole. ECSS-E-ST-10-04 notes that the core field dominates below degree about 14 at the surface and that scientific models now reach degree 100, but that above a few hundred kilometres a low-degree model is enough for spacecraft operations [cl. 5.1.5.1].

The IGRF is produced by an international task force of the International Association of Geomagnetism and Aeronomy and revised every five years. Each generation gives definitive coefficients for past epochs, a model for the current epoch to degree 13, and a predicted linear secular variation for the next five years [ALKEN2021; NOAA-IGRF]. The 14th generation was finalised in November 2024 and covers 1900 to 2030 [NOAA-IGRF]. ECSS-E-ST-10-04 requires IGRF-12 as the internal field model, with its secular variation for past and future times, and its notes anticipate later generations replacing it [cl. 5.2.1a and 5.2.1.1]; for a 2026–2029 mission IGRF-14 is the generation that satisfies the intent of the requirement, and this volume uses it throughout. The calculations here use the coefficient file distributed with the open `ppigrf` package, which carries IGRF-14. Where a later script uses IRBEM's internal IGRF (for McIlwain L), the library version used carries coefficients only to 2025, and the field at EOSAT-1's positions differs from the IGRF-14 value by 54 nT root-mean-square, about 0.15 % of the mean field, which is negligible for L.

The standard adds one exception that matters for Chapter 3: where a specific environment model has its own field model built in, that field model shall be used with it, and AE-8 and AP-8 are the example given [ECSS-E-ST-10-04, cl. 5.2.1b]. The trapped-particle models are indexed by (B, L) computed with the field of the 1960s, and feeding them coordinates from a modern field gives wrong fluxes; Chapter 3 quantifies the error for EOSAT-1.

The World Magnetic Model is a degree-12 model produced by the US and UK national agencies for navigation; WMM2025 was released in December 2024 and is valid to the end of 2029 [WMM2025]. It agrees with IGRF to well within the accuracy needed for attitude work and is the field built into many commercial magnetometer and GNSS products. A project should state which model its flight software and its analysis use, and Chapter 13 shows the size of the differences that follow when they are not the same.

### 2.1.3 Secular variation and model validity

The core field changes over months to centuries, with a rate that depends on position and ranges from near zero to a few hundred nanotesla per year [ECSS-E-ST-10-04, cl. 5.1.2]. The IGRF represents the change by linear interpolation between five-year epochs and by a predicted linear rate beyond the last definitive one. ECSS-E-ST-10-04 warns that more than five years from a model's epoch its precision is considerably reduced [cl. 5.2.1.1, note 2]. For EOSAT-1 the IGRF-14 prediction runs from 2025.0, so the whole three-year design life lies within the five-year window.

For engineering, a model used in flight software must be updatable, or must be chosen so that its predicted secular variation covers the mission; a mission lasting beyond 2030 will need IGRF-15 coefficients uploaded. And the trapped-particle models, frozen in the 1960s, need a correction for the field's change since then; the South Atlantic Anomaly has moved by tens of degrees of longitude since AP-8 was built (Section 2.4.2).

---

## 2.2 The magnetosphere

### 2.2.1 Solar wind interaction, magnetopause and tail

The solar wind cannot easily cross magnetic field lines, so it flows around the geomagnetic field, confining it in a cavity called the magnetosphere. The boundary, the magnetopause, sits where the ram pressure of the solar wind balances the magnetic pressure of the compressed field; it lies typically about 10 Earth radii ($R_E$) upstream on the Sun–Earth line, while the magnetotail extends at least 500 $R_E$ downstream [ECSS-E-ST-10-04, cl. 8.1.4 and 8.1.7]. A bow shock stands about 3 $R_E$ ahead of the magnetopause, and the shocked, slowed solar wind between them forms the magnetosheath [ECSS-E-ST-10-04, cl. 8.1.6]. Currents flowing on the magnetopause shield the interior from the interplanetary field and connect to a cross-tail current sheet that separates two lobes of opposite magnetic polarity [ECSS-E-ST-10-04, cl. 5.1.4].

Figure 2.1 is a schematic noon–midnight cross-section drawn from centred-dipole field lines, with the main regions labelled. Inside about 6 $R_E$ the field lines are close to dipolar; beyond that the real field is compressed on the dayside and stretched on the nightside, which the figure only suggests.

![Figure 2.1](figures/out/fig_d3_02_1_magnetosphere.png)

**Figure 2.1** — Schematic noon–midnight cross-section of the magnetosphere: centred-dipole field lines $r = L\cos^2\lambda$ for L = 1.2 to 10, the inner (proton) and outer (electron) belts, the plasmasphere, the polar cap, the auroral field lines, the plasma sheet and a schematic magnetopause. EOSAT-1's orbit is drawn to scale. The geometry beyond about 6 $R_E$ is indicative only.

*[Source: drawn by the author from the dipole field-line equation, `figures/scripts/fig_d3_02_1_magnetosphere.py`; region locations from ECSS-E-ST-10-04 cl. 8.1.]*

### 2.2.2 Plasmasphere, ring current and auroral oval

Close to the Earth, cold dense plasma from the ionosphere is trapped on field lines that corotate with the planet, forming the plasmasphere. Its outer edge, the plasmapause, lies typically at L = 3 to 6, with a bulge on the dusk side, and its outer layers are stripped and refilled over days [ECSS-E-ST-10-04, cl. 8.1.3]. Beyond the plasmapause the plasma is hot and tenuous. Ions drifting westward and electrons drifting eastward around the Earth form the ring current, whose field opposes the Earth's at low latitudes and is measured by the Dst index; a partial ring current on the dusk side closes through the ionosphere [ECSS-E-ST-10-04, cl. 5.1.4].

Field lines that reach the magnetotail and the plasma sheet map down to the ionosphere in two rings around the magnetic poles, the auroral ovals. Electrons accelerated along these field lines produce the aurora and, for spacecraft, an intense charging environment: discrete aurorae are generally found between 60° and 77° magnetic latitude, with electron energies of tens of keV, and in disturbed periods the zone moves equatorward and the ionospheric density in it can jump a hundredfold [ECSS-E-ST-10-04, cl. 8.1.2]. Poleward of the ovals lies the polar cap, typically above 70°, whose field lines are connected to the solar wind and along which solar energetic particles arrive with almost no hindrance (Chapter 4).

EOSAT-1, at 97.39° inclination, crosses every region in this list that touches the ionosphere: the low-latitude plasma under the plasmasphere, the inner-belt edge in the South Atlantic, the outer-belt "horns" where the outer belt reaches low altitude near 60° latitude, the auroral ovals and the polar caps, twice per orbit.

### 2.2.3 Storms and substorms

During active periods large amounts of energy from the solar wind are injected into the magnetosphere's plasma; these events are called magnetic storms and substorms, and they link hot plasma in the outer magnetosphere with high values of Kp [ECSS-E-ST-10-04, cl. 8.1.4]. A storm, typically driven by a coronal mass ejection, lasts one to several days: the ring current builds up (Dst falls), the auroral ovals expand equatorward, the outer radiation belt can be depleted and then refilled with more energetic electrons, and the thermosphere is heated (Chapter 14). A substorm is a shorter release, lasting an hour or two, of energy stored in the magnetotail, seen as a sudden brightening and expansion of the aurora on the night side.

For EOSAT-1, storms bring higher drag (Chapter 14), surface charging during auroral passes (Chapter 9), field errors of hundreds of nanotesla in the magnetometer at high latitude (Chapter 13), and lower geomagnetic cutoff rigidities that let solar particles reach lower latitudes (Chapter 4).

---

## 2.3 Magnetic coordinates for particle models

### 2.3.1 Guiding-centre motion: gyration, bounce and drift

A charged particle in a magnetic field moves on a helix around a field line. The radius of the circle, the gyroradius, is

$$r_g = \frac{p_\perp}{|q|B}$$

where $p_\perp$ is the momentum component perpendicular to the field and $q$ the charge, and the gyroperiod is $T_g = 2\pi\gamma m/(|q|B)$, with $\gamma$ the Lorentz factor. When the field changes slowly over one gyration, as it does in the inner magnetosphere for the particles of interest here, the motion splits into the fast gyration and a slow motion of its centre, the guiding centre.

The guiding centre moves along the field line with the parallel momentum $p_\parallel = p\cos\alpha$, where $\alpha$ is the pitch angle between the velocity and the field. In a static field the magnetic moment

$$\mu = \frac{p_\perp^2}{2mB}$$

is conserved (the first adiabatic invariant), and so is the total momentum. As the particle moves toward stronger field near the Earth, $p_\perp$ must grow and $p_\parallel$ shrink until the particle reflects at a mirror point where $B = B_m$, with

$$\sin^2\alpha = \frac{B}{B_m}$$

relating the pitch angle at any point on the path to the field there. A particle with equatorial pitch angle $\alpha_{eq}$ mirrors where $B_m = B_{eq}/\sin^2\alpha_{eq}$. If that point lies in the dense atmosphere (below about 100 km) the particle is lost; the range of equatorial pitch angles that mirror below that height is the loss cone. The particle therefore bounces between the hemispheres, with a period

$$T_b = 4\int_0^{\lambda_m}\frac{ds}{v\cos\alpha(s)}$$

where $ds$ is the element of field-line length and $\lambda_m$ the magnetic latitude of the mirror point. The second adiabatic invariant, the integral of $p_\parallel$ along the bounce path, is conserved too.

Finally the gradient and curvature of the field make the guiding centre drift around the Earth, protons westward and electrons eastward, which is the current carried by the ring current. For a particle mirroring at the equator ($\alpha_{eq} = 90°$) in a dipole only the gradient drift acts. With $\nabla B/B = 3/r$ at the equator, the drift speed is $v_d = 3pv/(2|q|Br)$, and with $B = B_0/L^3$ and $r = LR_E$ the drift period is

$$T_d = \frac{4\pi|q|B_0R_E^2}{3\,L\,p\,v}$$

The three motions have very different time scales, which is what makes the invariants useful. Table 2.1 gives them for three particles typical of the belts, computed in a centred dipole with the 2026 moment. The bounce periods are found by integrating the expression above numerically along the dipole field line; as a check, for small pitch angles the integral tends to $4LR_E\times1.30/v$, the time to travel the field line between low-altitude mirror points, and the computed 5° value lies within 2.5 % of that limit.

**Table 2.1** — Guiding-centre time scales for trapped particles in a centred dipole (2026 moment, $B_0$ = 29.71 µT), equatorial values.

| Particle and shell | $B_{eq}$ (nT) | Gyroradius (km) | Gyroperiod | Bounce period, $\alpha_{eq}$ = 45° | Drift period, $\alpha_{eq}$ = 90° |
|---|---|---|---|---|---|
| 30 MeV proton, L = 1.3 | 13 522 | 59.0 | 5.0 ms | 0.40 s | 65.8 s |
| 10 MeV proton, L = 1.2 | 17 192 | 26.7 | 3.9 ms | 0.62 s | 211.6 s |
| 1 MeV electron, L = 4.5 | 326 | 14.5 | 0.32 ms | 0.36 s | 839 s (14.0 min) |

*[Source: computed in `analysis/ch02_igrf_track.py`, function `guiding_centre`.]*

The gyroradius of an inner-belt proton is tens of kilometres, much larger than any spacecraft, so the flux at a spacecraft is close to isotropic in azimuth around the field line but strongly ordered in pitch angle. And because the drift period is a minute or so, a proton injected anywhere in the inner belt spreads around the whole Earth almost at once; the belt is a shell, and the flux at a point depends only on where the point sits on the shell.

The loss cone is wide at low L. On the L = 1.3 shell the field line meets the 100 km atmosphere where the field is strong enough that every particle with an equatorial pitch angle below 37.5° is lost; at L = 1.2 the loss cone reaches 45.1°. A proton with $\alpha_{eq}$ = 45° on the L = 1.3 shell mirrors at 23.1° magnetic latitude, 633 km above the surface in the dipole. For a particle on that shell to reach EOSAT-1's mean radius its equatorial pitch angle must be below 43.0°, so the satellite sees only the narrow band of pitch angles between the loss cone and that value, at the very bottom of the belt. Small changes in the field or in the atmosphere move that band, and the trapped flux at 513 km responds strongly to them (Chapter 3).

### 2.3.2 Invariants, mirror points and McIlwain L

The trapped-particle models need a way to label the shell on which a particle drifts. In a dipole the natural label is the radius at which the field line crosses the magnetic equator, in Earth radii. A dipole field line satisfies

$$r = L\,R_E\cos^2\lambda$$

so a line crossing the equator at 2 $R_E$ has L = 2 and reaches the surface at magnetic latitude $\arccos\sqrt{1/2}$ = 45°. The invariant latitude $\Lambda$ of a shell is defined by $\cos^2\Lambda = 1/L$; it is the latitude at which the dipole field line would meet the surface, and it is the coordinate in which auroral and polar-cap boundaries are usually given.

The real field is not a dipole, and field lines through two points at the same altitude and magnetic latitude may belong to quite different drift shells. McIlwain defined a shell parameter that works in the real field. For a particle mirroring at $B_m$ he used the integral invariant

$$I = \int_{s_m}^{s_m'}\sqrt{1 - \frac{B(s)}{B_m}}\,ds$$

taken along the field line between the conjugate mirror points, which is conserved along with $\mu$ and the second invariant. In a dipole there is a unique relation between $I$, $B_m$ and L, which McIlwain inverted; applying the same function to $I$ and $B_m$ computed in the real field defines $L_m$, the McIlwain L. Particles with the same $(B_m, L_m)$ drift on nearly the same shell, and that is how AE-8 and AP-8 tabulate flux: as a function of energy, $L$ and $B/B_0$, where $B_0 = 0.311/L^3$ gauss is the dipole equatorial field on that shell (Chapter 3).

In practice nobody evaluates the integral by hand. IRBEM traces the field line through the point, computes $I$ and $B_m$ (taking the local field as the mirror field, which is appropriate for particles locally mirroring at the satellite), and returns $L_m$, the local field $B$ and the minimum field $B_{min}$ along the line. At some points IRBEM returns a negative $L_m$ as a flag on the drift shell (see the library documentation [IRBEM]); this volume keeps $|L_m|$ for the field-line label and records how often the flag appears. $L_m$ has some quirks. Where the real field is stronger than the dipole at the same radius, $L_m$ at low altitude can be slightly below 1 (the minimum on EOSAT-1's track is 0.97); and in the South Atlantic, where the field is weak, a point at 500 km sits on a higher shell than its geographic position suggests.

### 2.3.3 (B, L) maps at LEO

Figure 2.2 maps McIlwain L at 513 km. The contours are not parallel to lines of latitude: L = 1.2 dips to the equator over South America and rises to about 20° north over Asia, and L = 4, which corresponds to invariant latitude 60°, swings between about 50° N over Canada and about 70° S south of Africa. The map is the key to Chapter 3: the inner belt's protons live on shells from about L = 1.2 to 2, and the place where those shells come down to EOSAT-1's altitude is where the field is weakest.

![Figure 2.2](figures/out/fig_d3_02_2_lmap.png)

**Figure 2.2** — McIlwain L at 513 km on 2026-08-20 (IRBEM, IGRF internal field, no external field), with the L = 1.2, 2 and 4 contours; L = 4 corresponds to invariant latitude 60°. Coastlines from Natural Earth (public domain).

*[Source: computed by the author, `figures/scripts/fig_d3_02_2_lmap.py`, with IRBEM and SpacePy.]*

ECSS-E-ST-10-04 asks for an external field model (Alexeev et al. 2001 or Tsyganenko 1996) when the mean and range of the field and the B and L coordinates are wanted under different activity levels, and for geomagnetic shielding calculations, but excludes them as inputs to radiation-belt models built with other fields [cl. 5.2.2a, note 1]. For quiet-time L at 513 km an internal-field-only calculation is adequate below L of about 6, because the external field there is a small fraction of the internal one. At high L the external field matters and storm-time L can differ greatly from the quiet value; the high-latitude statistics in Section 2.5 should be read as quiet-time values.

---

## 2.4 The South Atlantic Anomaly

### 2.4.1 Why the field is weak there

The dipole that best fits the field is offset from the Earth's centre as well as tilted, and the higher-degree terms add a broad weakness over the South Atlantic. On the side of the Earth farthest from the effective dipole centre the field at a given altitude is weaker, and the inner radiation belt, which follows surfaces of constant field strength, comes down to low altitude; the offset, tilted field brings the inner belt to its lowest altitudes over the South Atlantic [ECSS-E-ST-10-04, cl. 9.1.2.1]. The region where low-orbiting spacecraft meet the inner belt is the South Atlantic Anomaly (SAA). NASA's account of the anomaly describes its effects on spacecraft electronics and data and its slow change in shape and position [EVANS2020].

Figure 2.3 maps |B| at 513 km from IGRF-14 for EOSAT-1's epoch with one day of ground track. The field ranges from 18.18 µT to 51.88 µT over the sphere at that altitude. The minimum, 18.18 µT, lies at 22.2° S, 59.7° W, over Paraguay and northern Argentina. Everywhere a centred dipole would give at least 23.66 µT at EOSAT-1's mean radius (Section 2.1.1), so a field below 23 µT can only come from the anomaly. This chapter uses the 23 µT contour, drawn in white in the figure, as the working boundary of the SAA core; it encloses 13.2 % of the sphere's area at 513 km.

![Figure 2.3](figures/out/fig_d3_02_3_bmap.png)

**Figure 2.3** — IGRF-14 field magnitude at 513 km on 2026-08-20, with one day of EOSAT-1 ground track (orange) and the 23 µT contour (white) used as the working boundary of the SAA core. Coastlines from Natural Earth (public domain).

*[Source: computed by the author with IGRF-14 (`ppigrf`) and SGP4, `figures/scripts/fig_d3_02_3_bmap.py`.]*

The field boundary and the particle boundary are related but not the same. Trapped protons above 10 MeV reach 513 km over a region centred near 33° S, 51° W (Chapter 3), south-east of the field minimum, because the flux depends on L and on B/B₀ together. Use the field map to understand why the anomaly is there and the particle map to decide what to do about it.

### 2.4.2 Drift and splitting over decades

The secular variation moves the anomaly. Figure 2.4 tracks the position and depth of the field minimum at 513 km in IGRF-14 from 1900 to 2030 (`analysis/ch02_igrf_track.py`). The minimum moved from 19.6° S, 34.9° W in 1900 to 22.3° S, 59.3° W in 2025, a westward drift averaging 0.195° of longitude per year over the century and 0.244° per year from 2000 to 2025, with almost no change in latitude (+0.008° per year). The minimum field fell from 20.85 µT to 18.22 µT over the same 125 years, by 23.8 nT per year since 2000, so the anomaly is deepening as well as moving. NASA reports that the anomaly is also slowly splitting into two lobes, with a second minimum developing south-west of Africa [EVANS2020]; the 23 µT contour in Figure 2.3 already shows an eastward extension toward southern Africa.

![Figure 2.4](figures/out/fig_d3_02_4_saa_drift.png)

**Figure 2.4** — Position (left) and depth (right) of the minimum of |B| at 513 km from IGRF-14, 1900 to 2030 (2025–2030 from the predicted secular variation). Coastlines from Natural Earth (public domain).

*[Source: computed by the author, `figures/scripts/fig_d3_02_4_saa_drift.py`.]*

The drift has engineering consequences. The trapped-particle models built in the 1960s place the anomaly where it was then, and ECSS-E-ST-10-04 requires the drift to be included in SAA analysis, suggesting as a first approximation that orbit positions be translated eastward by 0.3° of longitude per year since 1960 before the models are accessed [cl. 9.2.1.1e]. For 2026.64 that is a translation of 20.0°. The IGRF minimum moved 0.24° per year in the last 25 years and 0.21° per year between 1950 and 2025 (from 43.6° W to 59.3° W), so the standard's figure is on the generous side for the field minimum; Chapter 3 shows what the translation does to the AP-8 flux map. Over a five-year mission the IGRF minimum moves about 136 km, and the standard's 0.3° per year about 167 km; an operations plan that switches instruments off over a fixed geographic box (Chapter 16) needs to be revised every few years.

---

## 2.5 Worked example: EOSAT-1 in magnetic coordinates

**Task.** Characterise one day of EOSAT-1's orbit in magnetic terms: field magnitude, McIlwain L and invariant latitude; time spent and number of passes in the SAA core and above invariant latitude 60°; the invariant latitudes of the five ground stations; and the error of the simulator's tilted dipole against IGRF-14.

**Inputs.**

- TLE from `orbit.yaml` (`tle_line1`, `tle_line2`), epoch 2026-08-20 12:00 UTC; SGP4 propagation for 24 h at 30 s steps (2880 points); WGS-84 geodetic conversion (mean altitude 505.8 km, range 495.9 to 523.0 km).
- IGRF-14 coefficients [NOAA-IGRF] through `ppigrf`; McIlwain L from IRBEM with the IGRF internal field and no external field.
- Simulator field model `smo_common.attitude.igrf_dipole_eci`: a centred tilted dipole with $B_0$ = 31.2 µT at 6378.137 km, pole at colatitude 9.41° and east longitude −72.7° (NUMBERS.md H2).
- SAA core boundary: |B| < 23 µT (Section 2.4.1). High-latitude boundary: L > 4, invariant latitude above 60°, the equatorward edge of the discrete-aurora band of ECSS-E-ST-10-04 cl. 8.1.2.
- Ground stations from `orbit.yaml`; invariant latitude evaluated at 110 km, the height of the auroral emission and electrojet.

**Method.** Propagate, evaluate IGRF-14 |B| and IRBEM $L_m$ at every point, mark contiguous runs inside each boundary as passes, and compare the simulator dipole field magnitude with IGRF-14 at every point. Script: `analysis/ch02_igrf_track.py`.

**Results.** Table 2.2 lists the results.

**Table 2.2** — EOSAT-1 magnetic environment over 24 hours from the epoch.

| Quantity | Value |
|---|---|
| IGRF-14 |B| along the track, minimum / mean / maximum | 18.33 / 36.19 / 51.76 µT |
| Simulator dipole |B| along the track, minimum / maximum | 24.90 / 50.06 µT |
| Simulator dipole minus IGRF-14, root-mean-square | 6.34 µT |
| Largest difference (dipole minus IGRF) and where | +18.19 µT at 54.7° S, 7.0° E (81 % of the local IGRF field) |
| Time in SAA core (|B| < 23 µT) | 9.3 % (134 min per day) |
| SAA core passes per day; mean and longest duration | 12; 11.2 min and 16.0 min |
| Time with L > 4 (invariant latitude > 60°) | 33.1 % |
| High-latitude passes per day (L > 4); mean duration | 31; 15.4 min |
| Time with L < 2 / 2 ≤ L ≤ 4 / L > 10 | 47.7 % / 19.2 % / 16.8 % |
| Time at points where IRBEM returns a negative $L_m$ flag | 27.8 % |

*[Source: computed in `analysis/ch02_igrf_track.py`.]*

The station invariant latitudes at 110 km are 70.6° for Iqaluit, 70.9° for Inuvik, 76.1° for Svalbard, 63.6° for Troll and 51.4° for O'Higgins. Four of the five stations therefore sit under the band where discrete aurorae are generally found (60° to 77° magnetic latitude, [ECSS-E-ST-10-04, cl. 8.1.2]); O'Higgins lies equatorward of it except in strong storms, when the oval expands. As a second route, tracing each station's field line to the magnetic equator with IRBEM gives apex distances of 9.0, 9.4, 17.4, 5.0 and 2.5 $R_E$, which agree with the $L_m$ values to within 0.1 $R_E$ for all five stations.

**Sanity checks.**

- The simulator dipole spans 24.90 to 50.06 µT, a ratio of 2.01, as a dipole must (pole to equator ratio 2, with a small spread from the altitude variation along the orbit).
- The time above invariant latitude 60° is 33.1 %. If magnetic latitude advanced uniformly around a polar orbit, the fraction of time with |λ| > 60° would be 2 × 30°/180° = 33.3 %; the agreement shows that the L calculation and the propagation are consistent.
- There are 31 high-latitude passes in a day, against two per orbit × 15.24 orbits = 30.5 expected.
- The IGRF minimum on the track (18.33 µT) is just above the global minimum at 513 km (18.18 µT) because the track does not pass exactly over the minimum and its altitude there is not exactly 513 km.

**Reading the results.** EOSAT-1 spends about two and a quarter hours a day in the SAA core, in twelve passes, and about eight hours a day above invariant latitude 60°, in 31 passes. These two populations of passes are where the radiation and charging effects of later chapters concentrate: trapped protons in the first (Chapter 3), outer-belt electrons, auroral electrons and solar particles in the second (Chapters 3, 4 and 9). The five-station network was chosen for contact time, and it puts the spacecraft in view of a station during many of the high-latitude passes, which helps operations attribute anomalies to the environment (Chapter 16).

The simulator's tilted dipole is 5.4 % stronger than the IGRF-14 dipole term at the same reference radius (31.30 µT against 29.71 µT once its 6378.137 km reference is scaled to 6371.2 km), and as a centred dipole it cannot produce the anomaly: where IGRF-14 gives its weakest field the dipole gives its equatorial value, and the largest error, 18.2 µT, appears south-west of Africa where the anomaly's eastern lobe extends. This is acceptable for the simulator's purpose, which is to exercise magnetorquer and magnetometer logic, but it means the simulator cannot be used to study anything that depends on the anomaly, including the position-dependent upset rate proposed in extension X-6. Chapter 13 quantifies the attitude consequences, records the simulator field as finding D3-DR-10 (which also covers its reversed sign), and returns to the question, raised for the author in the plan, of whether a later simulator release should adopt IGRF-14.

---

## Summary

The geomagnetic field at EOSAT-1's altitude is more than 90 % core field and is close to a dipole of moment 7.68 × 10²² A m², tilted 9.14° and offset from the Earth's centre, weakening by about 0.5 % per decade. IGRF-14 represents it to degree 13 with a linear secular variation valid to 2030 and is the model this volume uses in place of the IGRF-12 named by ECSS-E-ST-10-04; AE-8 and AP-8 must still be run with the field models they were built on. The field confines the solar wind to a magnetosphere about 10 $R_E$ in radius on the dayside and hundreds of $R_E$ long on the nightside, containing the plasmasphere, the ring current, the radiation belts and, at its high-latitude roots, the auroral ovals and polar caps.

Trapped particles gyrate, bounce and drift on time scales of milliseconds, a fraction of a second and minutes to hours, and the invariants of those motions let the belts be mapped in the coordinates (B, L). At 513 km EOSAT-1 sees only particles whose mirror points lie below it, a narrow band of pitch angles at the bottom of the belts, and it meets enough of them only in the South Atlantic Anomaly. The anomaly's core (|B| < 23 µT) is centred at 22.2° S, 59.7° W, drifts westward by about 0.24° per year and deepens by about 24 nT per year. EOSAT-1 crosses it twelve times a day for a total of 134 minutes and spends a third of its time above invariant latitude 60°, where four of its five ground stations lie under the auroral zone.

---

## Problems

Answers are given in brackets; the scripts that compute them are in `analysis/ch02_igrf_track.py`.

**2.1** Starting from the dipole potential $V = \mu_0\,\mathbf{m}\cdot\mathbf{r}/(4\pi r^3)$, derive the components $B_r$ and $B_\theta$ and show that the field at a magnetic pole is twice that at the magnetic equator at the same radius. [$B_r = -2B_0(R_E/r)^3\cos\theta_m$, $B_\theta = -B_0(R_E/r)^3\sin\theta_m$; ratio exactly 2.]

**2.2** A dipole field line crosses the magnetic equator at 2 $R_E$. What is its L value, and at what magnetic latitude does it meet the Earth's surface? [L = 2; 45.0°.]

**2.3** Using IGRF-14, find the minimum field magnitude at 513 km on 2026-08-20 and its location. [18.18 µT at 22.2° S, 59.7° W.]

**2.4** Compare the simulator's tilted dipole with IGRF-14 along one day of EOSAT-1's track. Where is the error largest, and why can a centred dipole not remove it? [Largest difference +18.2 µT at 54.7° S, 7.0° E, root-mean-square 6.34 µT; a centred dipole cannot represent the weak-field region caused by the offset and higher-degree terms.]

**2.5** Estimate how far the SAA field minimum at 513 km moves during a five-year mission, using the IGRF-14 drift rate of 2000–2025, and compare with the ECSS-E-ST-10-04 approximation of 0.3° per year. [About 136 km with 0.244° per year; 167 km with 0.3° per year.]

**2.6** Which of EOSAT-1's five ground stations lie under the auroral zone? Use invariant latitude at 110 km and the 60° to 77° band of ECSS-E-ST-10-04 cl. 8.1.2. [Iqaluit 70.6°, Inuvik 70.9°, Svalbard 76.1° and Troll 63.6° lie in the band; O'Higgins, at 51.4°, lies equatorward of it.]

**2.7** For a 30 MeV proton mirroring at the magnetic equator on the L = 1.3 shell, compute the gyroradius, gyroperiod and drift period. Compare the gyroradius with the size of EOSAT-1 and comment. [59.0 km, 5.0 ms, 65.8 s; the gyroradius is about 10⁵ times the spacecraft dimension, so the flux at the spacecraft is gyrotropic.]

**2.8** Compute the loss-cone half-angle at the magnetic equator for the L = 1.3 shell, taking the atmosphere's absorbing boundary at 100 km, and the largest equatorial pitch angle that still lets a particle on that shell reach EOSAT-1's mean radius. What fraction of pitch-angle space is visible to EOSAT-1? [37.5° and 43.0°; only equatorial pitch angles between 37.5° and 43.0°.]

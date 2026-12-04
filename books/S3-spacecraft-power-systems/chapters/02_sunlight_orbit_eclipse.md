# Chapter 2 — Sunlight, orbit and eclipse

> **Recommended background.** D1, *Concurrent Spacecraft Design*, chapter 7 (orbit and environment) and chapter 9 (power sizing chain); Kopp and Lean (2011) on total solar irradiance [KoppLean2011]. Scripts: `analysis/ch02_geometry.py` produces every number in this chapter; `analysis/00_baseline_check.py` holds the baseline values logged in NUMBERS.md.

A solar array's output is the product of three things: how much sunlight arrives, how much of the array faces it, and how much of the orbit is spent in the Earth's shadow. This chapter computes each for EOSAT-1. It starts with the Sun as a source, moves to the geometry of a Sun-synchronous orbit and its β angle, works out eclipse duration with a cylindrical and a conical shadow, and then projects the Sun onto each face of the spacecraft in each attitude it will fly. The chapter ends with a closed-form expression for orbit-average generation, checked against numerical integration and against the simulator's year-long sweep. The cell and its losses are taken as a single plane-of-array constant here; Chapters 3 and 4 open that constant up.

## Learning objectives

By the end of this chapter you will be able to:

1. Compute solar irradiance at any Sun distance and explain the AM0 spectrum and why its reference value matters.
2. Derive the β angle of a Sun-synchronous orbit and follow it over a year, and compute the eclipse fraction with cylindrical and conical shadow models.
3. Compute the projected area of each spacecraft face for nadir pointing, Sun pointing and tumbling, including a single-axis tracked wing.
4. Derive the closed-form orbit-average generation of a body-panel and tracked-wing spacecraft and check it against numerical integration.
5. Estimate albedo and penumbra contributions and say when they matter to power.

---

## 2.1 The Sun as a power source

### 2.1.1 Total solar irradiance and its variation

The total solar irradiance (TSI) is the power per unit area carried by sunlight at the mean Sun–Earth distance of 1 astronomical unit, outside the atmosphere. Kopp and Lean's analysis of the SORCE/TIM radiometer record established the value now in general use, 1360.8 ± 0.5 W/m² at solar minimum, which this book rounds to $S_0$ = 1361 W/m² [KoppLean2011]. The solar cycle changes TSI by about 0.1 %, which is negligible for power design. The Sun–Earth distance changes it far more.

Irradiance falls with the square of distance:

$$S(r) = S_0 \left(\frac{1\ \mathrm{AU}}{r}\right)^2$$

With an orbital eccentricity of Earth of 0.0167 the distance ranges from 0.9833 AU at perihelion in early January to 1.0167 AU at aphelion in early July, so irradiance ranges from 1407.6 W/m² to 1316.7 W/m². The low-precision solar ephemeris used in this chapter gives the same range over the year from EOSAT-1's TLE epoch, 1316.6–1407.6 W/m². The spread is ±3.4 % about the mean.

This book follows the EOSAT-1 configuration and uses $S_0$ = 1361 W/m² for every season, without the distance correction. The choice is conservative in the northern winter and optimistic in the northern summer. For EOSAT-1 the optimistic side happens to coincide with the worst case: the year's largest |β|, which sets the worst-generation case (§2.3.3), falls on 29 July 2027 in the sweep, three weeks after aphelion. Corrected for distance, the EOL worst-β generation of 45.7 W becomes 44.2 W. The margins of Chapter 1 absorb the 3.3 %, but a budget that claims to be worst-case should either include the correction or say why it leaves it out. Problem 1 asks you to quantify it.

### 2.1.2 The AM0 spectrum

Sunlight above the atmosphere is called air mass zero (AM0). Its spectrum peaks in the blue-green near 450–500 nm and has a long tail into the infrared. The figure that matters for a solar cell is how much of the spectrum lies above each junction's bandgap, because photons with less energy than the bandgap pass through without generating current, and photons with more lose the excess as heat (Chapter 3).

Figure 2.1 shows the AM0 spectrum from the composite tabulated in the JPL *GaAs Solar Cell Radiation Handbook*, which is open and is the spectrum the handbook's cell data were analysed against [Anspaugh1996]. The table runs from 0.205 to 2.95 µm and integrates to 1342.9 W/m² over that range; in the figure it is scaled to 1361 W/m². The absorption edges of the three junctions of a triple-junction InGaP/GaAs/Ge cell are marked.

![Figure 2.1](figures/out/fig_s3_02_1_am0.png)

**Figure 2.1** — AM0 solar spectrum, scaled to 1361 W/m², with the absorption edges of InGaP (667 nm), GaAs (873 nm) and Ge (1851 nm) junctions. Data: Willson's 1985 composite as tabulated in Anspaugh (1996), Table 3-1, transcribed in `analysis/data/`.

*[Source: Anspaugh (1996), JPL Publication 96-9, Table 3-1.]*

The ASTM E-490 standard extraterrestrial spectrum, published as open data by NREL, is the reference to which modern space cells are calibrated [ASTM-E490-NREL]. Its total is not the Kopp and Lean value, and the difference shows up when a datasheet efficiency is converted to power: the AZUR 3G30-Advanced cell is listed at 29.5 % efficiency and 403 W/m² of maximum power [SoA2026], and 403/0.295 = 1366.1 W/m², the reference irradiance behind the datasheet. EOSAT-1's configuration multiplies 1361 W/m² by the same 29.5 %, and so books 401.5 W/m², 0.37 % less than the datasheet. The small difference is on the safe side. The broader lesson is that an efficiency means nothing without its reference spectrum and irradiance, and Chapter 3 returns to this.

### 2.1.3 Sun–Earth distance through the year

The solar ephemeris used in this chapter is the low-precision formula of the astronomical almanac, which is ample for power work: with it, β agrees with the simulator's SGP4 sweep to within 0.6°. It gives the Sun's unit vector in the Earth-centred inertial frame and its distance in astronomical units as functions of the date. The script `analysis/ch02_geometry.py` implements it in a dozen lines, and `analysis/00_baseline_check.py` uses the same formula.

---

## 2.2 Orbit geometry for power

### 2.2.1 Sun-synchronous orbits and LTAN

EOSAT-1 flies the orbit defined by the two-line element set in `orbit.yaml`: inclination 97.39°, eccentricity 0.00012, mean motion 15.24 revolutions per day, right ascension of the ascending node (RAAN) 120.0° at the epoch 2026-08-20 12:00 UTC. The mean motion gives the period:

$$T = \frac{86\,400\ \mathrm{s}}{15.24} = 94.49\ \mathrm{min}$$

and Kepler's third law gives the semi-major axis, $a = (\mu T^2/4\pi^2)^{1/3}$ = 6871.9 km, 493.8 km above the equatorial radius. The configuration quotes a mean geodetic altitude of 513 km, measured by propagating the TLE above the WGS-84 ellipsoid; the 19 km difference is a convention, explained in NUMBERS.md note N1, and changes the eclipse fraction by about 0.002.

The Earth's oblateness makes the orbit plane precess. For a near-circular orbit the secular rate of the node due to $J_2$ is

$$\dot{\Omega} = -\frac{3}{2}\, n\, J_2 \left(\frac{R_E}{a}\right)^2 \cos i$$

With $n = 2\pi/T$, $J_2$ = 1.08263 × 10⁻³ and $R_E$ = 6378.137 km, EOSAT-1's node precesses at +0.9872° per day. The mean Sun moves along the equator at 360°/365.2422 days = 0.9856° per day. The orbit is Sun-synchronous: the angle between the orbit plane and the Sun direction stays almost fixed through the year. The 0.16 % difference between the two rates comes from using the Keplerian semi-major axis; the configuration's own derivation with the Brouwer mean elements gives a residual of −0.00013° per day.

The orientation of the plane relative to the Sun is usually stated as the local time of the ascending node (LTAN): the mean solar time at the point where the spacecraft crosses the equator northbound. From the RAAN and the Sun's right ascension at the epoch,

$$\mathrm{LTAN} = 12\ \mathrm{h} + \frac{\Omega - \alpha_\odot}{15^\circ/\mathrm{h}}$$

which gives 10.02 h, the 10:00 LTAN the mission specifies.

### 2.2.2 The β angle

The β angle is the angle between the Sun vector and the orbit plane. With $\hat{n}$ the orbit normal and $\hat{s}$ the Sun unit vector, both in the inertial frame,

$$\beta = \arcsin(\hat{n} \cdot \hat{s})$$

with

$$\hat{n} = (\sin i \sin\Omega,\ -\sin i \cos\Omega,\ \cos i)$$

β = 0 means the Sun lies in the orbit plane, which gives the longest eclipse; |β| = 90° means the Sun is along the orbit normal and the spacecraft never enters the shadow. The sign follows the orbit normal: positive β puts the Sun on the side of the orbit normal.

For a Sun-synchronous orbit, β depends mainly on the LTAN. A noon or midnight LTAN puts the Sun close to the orbit plane at the equinoxes; a 06:00 or 18:00 (dawn–dusk) LTAN puts it near the normal. At the March 2027 equinox, with EOSAT-1's inclination, a noon LTAN gives β = 0.02°, a 06:00 LTAN gives −82.5° and EOSAT-1's 10:00 LTAN gives −29.7°. Through the year the Sun's declination swings ±23.4° and its right ascension advances slightly unevenly (the equation of time), so β of a Sun-synchronous orbit oscillates about its equinox value.

### 2.2.3 β over a year for EOSAT-1

Propagating the node at the $J_2$ rate and the Sun with the low-precision ephemeris, day by day for 366 days from the TLE epoch, gives Figure 2.2. EOSAT-1's β stays negative all year, between −20.6° and −30.7°. The simulator's own sweep (SGP4 propagation with the full TLE, `sim/tools/power_budget.py`) gives |β| between 20.8° and 31.2° [NUMBERS H1.4]; the two agree to within 0.5°.

![Figure 2.2](figures/out/fig_s3_02_2_beta_year.png)

**Figure 2.2** — EOSAT-1 β angle (top) and eclipse fraction (bottom) over a year from the TLE epoch, computed analytically in `analysis/ch02_geometry.py`. The bands show the range from the simulator's SGP4 sweep with a conical shadow.

Negative β has a direct consequence for the array: the Sun always lies on the −Y side of the orbit plane, so the −Y body panel is lit throughout the sunlit part of every orbit and the +Y body panel never is. The user manual records this as an operational fact (`01_eps.md` §2.1), and it follows from nothing more than the sign of $\hat{n} \cdot \hat{s}$.

Moving the LTAN changes the whole curve. At 10:30 LTAN (RAAN 7.5° larger) the range becomes 13.8–23.6°: the Sun moves closer to the orbit plane, eclipses lengthen, and, with tracking wings, generation rises (§2.5.1). Problem 8 works this out.

---

## 2.3 Eclipses

### 2.3.1 Cylindrical shadow

The simplest shadow model treats the Earth's shadow as a cylinder of radius $R_E$ extending away from the Sun. A spacecraft in a circular orbit of radius $a$ is in shadow when it is on the night side and its distance from the Sun–Earth line is less than $R_E$. Let φ be the orbit angle measured from the point nearest the Sun (orbit noon). The spacecraft position projected perpendicular to the Sun line has length $a\sqrt{1 - \cos^2\beta \cos^2\phi}$, and the shadow condition becomes, on the night side,

$$a^2 (1 - \cos^2\beta \cos^2\phi) < R_E^2$$

Solving for the half-angle of the shadow arc about orbit midnight and dividing by π gives the eclipse fraction:

$$f = \frac{1}{\pi} \arccos\left(\frac{\sqrt{h^2 + 2 R_E h}}{a \cos\beta}\right)$$

where $h = a - R_E$. When the argument of the arccosine reaches 1 there is no eclipse; that happens at

$$|\beta^*| = \arccos\left(\frac{\sqrt{h^2 + 2R_E h}}{a}\right) = 68.1^\circ$$

for EOSAT-1's orbit, which is also the angular radius of the Earth seen from the spacecraft. Above 68.1° the spacecraft is in continuous sunlight.

Over EOSAT-1's year the cylindrical model gives an eclipse fraction between 0.358 (at |β| = 30.7°) and 0.370 (at |β| = 20.6°), or 33.8 to 34.9 minutes per orbit. The simulator's conical shadow with SGP4 gives 0.351 to 0.372 and 33.2 to 35.2 minutes [NUMBERS H1.6, H1.7]. The cylindrical range is narrower, as expected, because it has no penumbra and uses the mean orbit radius rather than the slightly varying propagated altitude.

### 2.3.2 Conical shadow and penumbra

The Sun is a disc of angular radius 0.266°, so the shadow has a fully dark umbra and a partially lit penumbra. Seen from the spacecraft, the Earth's disc has angular radius $\rho = \arcsin(R_E/a)$ = 68.15° and the Sun's disc $\alpha = \arcsin(R_\odot/r)$ = 0.266°. Let ψ be the angle between the direction to the Sun and the direction to the Earth's centre. The spacecraft is in umbra when the Earth's disc covers the Sun's completely, ψ < ρ − α, and in penumbra when it covers part of it, ρ − α < ψ < ρ + α. With the orbit angle φ from noon,

$$\cos\psi = -\cos\beta \cos\phi$$

Integrating these conditions numerically over an orbit gives, at the worst-generation β of −30.7°, an umbra fraction of 0.3558 and a total shadow fraction (umbra plus penumbra) of 0.3593, either side of the cylindrical 0.3576. Each penumbra crossing lasts 10.0 s; at the longest-eclipse β it lasts 9.1 s. The cylindrical boundary sits almost exactly in the middle of the penumbra.

For energy budgets the penumbra is negligible: the two transitions together last 20 s of a 94.5-minute orbit, and half the sunlight is present on average through them. For operations it is not. The array current falls from full to zero in those 10 s, the MPPT has to follow a rapidly moving operating point, and the battery current reverses. The simulator models the penumbra as a partial sun fraction from the propagator for this reason (`smo_common/orbit/eclipse.py`), and Chapter 9 uses the transition to test the MPPT algorithm.

### 2.3.3 Eclipse seasons and their absence on EOSAT-1

Orbits whose |β| crosses β* have eclipse seasons: periods of weeks or months in continuous sunlight, separated by periods with eclipses. Dawn–dusk Sun-synchronous orbits behave like this, with short eclipse seasons around the solstice. EOSAT-1's |β| never exceeds 30.7°, far below 68.1°, so it is eclipsed on every orbit of the year: 15.24 eclipses per day, 5566 per year [NUMBERS H5.4]. This fixes the battery's cycling regime (Chapter 6), and also means there is no eclipse-free season in which to do maintenance such as battery reconditioning.

The longest eclipses occur at the smallest |β|, the shortest at the largest. Because the wings track the Sun, generation falls with |β| as cos β. EOSAT-1's two worst cases for power therefore occur at different times of the year: the worst-generation case at |β| = 30.7°, eclipse fraction 0.358, on 29 July 2027 in the sweep, and the longest-eclipse case at |β| = 20.6°, eclipse fraction 0.370, on 23 November 2026. Both are carried through the rest of the book.

---

## 2.4 Attitude and projected area

### 2.4.1 Body faces in nadir pointing

In the nominal attitude, EOSAT-1 points its −Z face (imager and radiator) at nadir, its +Z face at zenith, +X roughly along the velocity, and ±Y along the orbit normal (configuration ruling Q4, `eps.yaml` comments). Expressed in this body frame, the Sun unit vector at orbit angle φ from noon is

$$\hat{s}_b = (\cos\beta \sin\phi,\ \sin\beta,\ \cos\beta \cos\phi)$$

The projected area of a face with outward normal $\hat{n}_k$ and cell area $A_k$ is $A_k \max(0, \hat{n}_k \cdot \hat{s}_b)$. For EOSAT-1:

- +Z (zenith, 0.018 m²): $A_{+Z} \cos\beta \cos\phi$ when positive, around orbit noon;
- +X (ram) and −X (wake), 0.060 m² each: $A_X \cos\beta |\sin\phi|$, each lit on its own half of the sunlit arc;
- −Y (0.030 m²): $A_{-Y} |\sin\beta|$, constant through the sunlit arc at negative β;
- +Y: dark all year;
- −Z: no cells.

### 2.4.2 Single-axis tracked wings

The wings rotate about body Y. A drive about an axis $\hat{u}$ can align the wing normal with the component of the Sun vector perpendicular to $\hat{u}$, but never with the component along it. The best illumination a single-axis drive can achieve is therefore

$$\cos\theta_{wing} = \sqrt{1 - (\hat{u}\cdot\hat{s}_b)^2}$$

With $\hat{u}$ along body Y, $\hat{u}\cdot\hat{s}_b = \sin\beta$, and the tracked wing sees $\cos\beta$ at every orbit angle. The orbit phase drops out. The drive must turn once per orbit, 360°/94.49 min = 0.064° per second, against a maximum rate of 1.0° per second in the configuration, so tracking keeps up with a factor of about 16 to spare.

A single-axis drive about the orbit normal suffers a cos β loss that a two-axis drive would not; for EOSAT-1 that is 14 % at |β| = 30.7°. Each wing also needs cells on only one face, since the drive keeps that face towards the Sun.

Figure 2.3 shows the projected area of each cell group over one orbit at the worst-generation β. The wings dominate: 0.206 m² of projected area all through the sunlit arc, against at most 0.06 m² from any body face.

![Figure 2.3](figures/out/fig_s3_02_3_faces.png)

**Figure 2.3** — Projected cell area per face over one orbit at β = −30.7°, nadir pointing with tracking wings, from orbit noon (0°). Shaded: eclipse. The ram and wake faces take turns, the zenith face peaks at noon, the −Y face is constant, and the wings hold cos β. Data: `analysis/ch02_geometry.py`.

### 2.4.3 Sun-pointing and safe attitudes

In a Sun-pointing attitude one axis is held towards the Sun. If the array normal is that axis, generation is the full plane-of-array value for that array throughout the sunlit arc, independent of β. EOSAT-1's AOCS has a COARSE_SUN mode (4 W, 1.5° pointing) used in safe mode (`aocs.yaml`). Which face it points at the Sun, and whether the wings keep tracking about Y in that attitude, determine safe-mode generation; Chapter 12 works the safe-mode budget with the AOCS definition. What this chapter establishes is the method: write $\hat{s}_b$ for the attitude, project it on each face, and integrate over the sunlit arc.

A useful bound is the case where the drive stops. With the wings parked so that their normal points to zenith (+Z), their illumination becomes $\cos\beta \cos\phi$ near noon and zero for |φ| > 90°. Averaged over an orbit this is $\cos\beta/\pi$, against $\cos\beta(1-f)$ when tracking; the ratio is 0.495 for EOSAT-1's worst β. EOL orbit-average generation falls from 45.7 W to 27.8 W, still above the 22.9 W nominal load. Chapter 5 analyses the stuck-drive cases the simulator injects, including the frozen-angle |sin φ| law.

### 2.4.4 Tumbling: Cauchy's mean projected area

Before attitude control is established, the spacecraft tumbles. Its orientation relative to the Sun is then effectively random, and the right quantity is the mean of $\max(0, \hat{n}\cdot\hat{s})$ over all directions of $\hat{s}$. For a single flat face this mean is

$$\langle \max(0, \cos\theta) \rangle = \frac{1}{4\pi}\int_0^{2\pi}\!\!\int_0^{\pi/2} \cos\theta \sin\theta\, d\theta\, d\phi = \frac{1}{4}$$

so each face contributes a quarter of its area on average, whatever its orientation. For a convex body this gives Cauchy's result: the mean projected area is one quarter of the total surface area. For the cell-covered faces of EOSAT-1 before wing deployment, the mean illuminated cell area is 0.198/4 = 0.0495 m².

The tumbling average already includes every orientation of the body relative to the Sun, so the orbit-average generation is simply

$$\bar{P}_{tumble} = K \frac{A_{cells}}{4} (1 - f)$$

There is no further dependence on β. The simulator's fallback for a spacecraft without a valid Sun vector multiplies this by |cos β| (`eps_basic.py`, `TUMBLING_PROJECTION_FACTOR` branch), as if the tumble were confined to a plane containing the orbit normal. At EOSAT-1's worst β that understates tumbling generation by 14 %. It is conservative for LEOP planning; it also departs from the Cauchy result the code comment cites, and it is recorded as finding S3-DR-09 (Appendix E).

---

## 2.5 Orbit-average generation

### 2.5.1 Closed form

The plane-of-array constant $K$ converts projected cell area into delivered electrical power. EOSAT-1's configuration builds it from the solar constant, the cell efficiency and the loss stack (`eps.yaml`, `array_losses`; MPPT efficiency from `eps_basic.py`):

$$K = S_0\, \eta_{cell}\, F_{inh}\, [1 + \gamma (T_{arr} - T_{ref})]\, \eta_{MPPT}\, \eta_{harn}\, F_{age}$$

With $S_0$ = 1361 W/m², $\eta_{cell}$ = 0.295, $F_{inh}$ = 0.85, γ = −0.0020 /K, $T_{arr}$ = 65 °C, $T_{ref}$ = 28 °C, $\eta_{MPPT}$ = 0.97, $\eta_{harn}$ = 0.95, the temperature factor is 0.926 and

$$K_{BOL} = 291.2\ \mathrm{W/m^2}$$

The age factor at three years is $1 - 0.0275 \times 3$ = 0.9175 with the linear law the simulator uses, so $K_{EOL}$ = 267.2 W/m² [NUMBERS H2.1–H2.3]. Chapter 3 derives the temperature factor and Chapter 4 the ageing.

The orbit-average power of each cell group is $K$ times the orbit average of its projected area, with the sunlit arc $|\phi| < \phi_s$ where $\phi_s = \pi(1 - f)$. Integrating the expressions of §2.4:

- Tracked wings: $\bar{A}_{w} = A_w \cos\beta\, (1 - f)$.
- −Y face (negative β): $\bar{A}_{-Y} = A_{-Y} |\sin\beta|\, (1 - f)$.
- Zenith face, lit for |φ| < 90° (always inside the sunlit arc, since $\phi_s > 90°$): $\bar{A}_{+Z} = A_{+Z} \cos\beta \cdot \frac{2\sin(90°)}{2\pi} = A_{+Z}\frac{\cos\beta}{\pi}$.
- Ram and wake faces, each lit over $0 < |\phi| < \phi_s$ on its own side: $\bar{A}_{X} = (A_{+X} + A_{-X}) \cos\beta \frac{1 - \cos\phi_s}{2\pi}$.

The orbit-average generation is

$$\bar{P} = K\left[A_w \cos\beta (1-f) + A_{-Y}|\sin\beta|(1-f) + A_{+Z}\frac{\cos\beta}{\pi} + (A_{+X}+A_{-X})\cos\beta\frac{1-\cos\phi_s}{2\pi}\right]$$

Before using this expression, check it. Dimensionally, each term is an area times a dimensionless factor, times W/m², giving watts. In the limit f → 0 and β → 0 the wings give $K A_w$, their full rating, as they should. In the limit β → 90° the cos β terms vanish and only the side face, now pointed straight at the Sun, contributes its full area.

### 2.5.2 Worked example 2.1: EOSAT-1 orbit-average generation in NOMINAL

**Inputs.** Cell areas from `eps.yaml` `solar_panels` (wings 0.240 m², ±X 0.060 m² each, −Y 0.030 m², +Z 0.018 m²); $K_{BOL}$ = 291.2 W/m² and $K_{EOL}$ = 267.2 W/m² (§2.5.1); worst-generation case β = −30.7°, f = 0.358; longest-eclipse case β = −20.6°, f = 0.370 (§2.2.3, §2.3.1).

**Method.** Closed form of §2.5.1, term by term; numerical quadrature of the projected area over 20 000 points of the orbit as an independent check (`analysis/ch02_geometry.py`).

**Result.** Table 2.1.

**Table 2.1** — EOSAT-1 orbit-average generation in NOMINAL nadir pointing with tracking wings, by cell group, at the two worst cases of the year. Closed form; the last two columns give the numerical quadrature and the simulator's year-sweep value (`power_budget.py`, NUMBERS H3).

| Case | Wings (W) | −Y (W) | +Z (W) | ±X (W) | **Total (W)** | Quadrature (W) | Simulator (W) |
|---|---|---|---|---|---|---|---|
| BOL, worst β (−30.7°) | 38.6 | 2.86 | 1.44 | 6.85 | **49.8** | 49.77 | 49.1 |
| EOL, worst β (−30.7°) | 35.4 | 2.63 | 1.32 | 6.29 | **45.7** | 45.67 | 45.1 |
| BOL, longest eclipse (−20.6°) | 41.2 | 1.94 | 1.56 | 7.28 | **52.0** | 52.00 | 51.2 |
| EOL, longest eclipse (−20.6°) | 37.8 | 1.78 | 1.43 | 6.68 | **47.7** | 47.71 | 47.0 |

The worst case for generation is the largest |β|, despite its shorter eclipse: with tracking wings, the cos β loss on 78 % of the generation outweighs the extra 1.2 % of the orbit spent in sunlight.

**Sanity checks.** The closed form and the quadrature agree to 0.01 %, which confirms the integration. The simulator's values are 1.3 % to 1.6 % lower. Three differences explain the gap: the simulator uses a conical shadow with a penumbra and the SGP4 altitude, which give eclipse fractions 0.007 to 0.002 different at the extremes; its worst β is −31.2° against −30.7° here; and it adds a 0.5 % Gaussian noise term per face and a rate limit on the drive. A closed-form check that agrees with a time-stepped simulator to better than 2 % is about as good as one should expect, and much better than the 10 % uncertainty in an EOL loss stack.

As an order-of-magnitude check on the wing rating: the two wings at normal incidence deliver $K_{BOL} \times 0.240$ = 69.9 W at BOL. The NASA SoA report lists the MMA eHaWK 6U-class array as starting at 72 W, and EnduroSat quotes 19.2 W in LEO from one 0.0715 m² panel, or 268.5 W/m² delivered, close to EOSAT-1's $K_{EOL}$ [NUMBERS H2.3, H3.5]. The peak instantaneous generation at β = 0 is 88.1 W, reached 73° from orbit noon where the ram face and zenith face together project their largest area; the user manual's figure of about 89 W was computed with the rounded constant of 292 W/m².

Figure 2.4 shows the instantaneous generation over one orbit at the worst β. The double hump comes from the ram and wake faces, and the dip at noon from their passing edge-on to the Sun while only the zenith face is added.

![Figure 2.4](figures/out/fig_s3_02_4_gen_orbit.png)

**Figure 2.4** — Instantaneous generation after all losses over one orbit at β = −30.7°, BOL and 3-year EOL, with orbit averages from the closed form and the simulator. Data: `analysis/ch02_geometry.py`.

### 2.5.3 Worked example 2.2: LEOP before wing deployment

**Inputs.** Body cell area 0.198 m² (`eps.yaml`); $K_{BOL}$ = 291.2 W/m²; eclipse fraction 0.358 (worst β) and 0.370 (longest eclipse); unswitched loads, on-board computer 6.0 W and receiver 1.5 W (`eps.yaml`). After separation the spacecraft tumbles until the AOCS detumbles it, and every switched line is held off for 30 minutes by the separation timer (manual `01_eps.md` §2.5).

**Method.** Cauchy's mean projected area (§2.4.4), with the array's BOL constant.

**Result.** The mean illuminated cell area is 0.198/4 = 0.0495 m², worth 14.4 W in sunlight. Orbit-average generation is 14.4 × (1 − 0.358) = 9.26 W at the worst β and 9.08 W at the longest eclipse. Against the 7.5 W of unswitched load, the margin is 1.76 W at worst. With the wings deployed and the spacecraft still tumbling, the mean illuminated area becomes 0.438/4 = 0.110 m², and generation rises to 20.5 W.

**Sanity check.** The simulator's tumbling branch, with its extra |cos β| factor, gives 7.97 W at the worst β, still positive by 0.47 W. Both models agree that EOSAT-1 can hold its unswitched loads indefinitely while tumbling with stowed wings, provided nothing else is switched on. The margin is thin, though: switching on the transmitter for the bootloader beacon, or a battery heater on a cold pack, makes the energy balance negative. That ordering constraint is why LEOP-007 deploys the wings before it powers the switched lines, and why the battery leaves the launcher charged. EPS-R8 in Chapter 1 records it as a requirement.

### 2.5.4 Albedo contribution

Sunlight reflected by the Earth (albedo) reaches any cell face that can see the sunlit Earth. For a nadir-facing plate directly above the sub-solar point, the albedo irradiance is at most the Earth's Bond albedo times $S_0$ times the view factor of the Earth's disc, $(R_E/a)^2$; with an albedo of 0.30 that is 351.7 W/m². EOSAT-1 has no cells on its nadir face, however, and its wings track the Sun, so they face upward around noon, when the sunlit Earth is directly below.

The script integrates the albedo irradiance on each cell group over the Earth's visible, sunlit surface, treating the Earth as a Lambertian reflector with albedo 0.30 (an assumption; the true value varies with cloud cover and surface), for each point of the sunlit orbit. As a check, the integrator returns 349.8 W/m² for the nadir plate over the sub-solar point, 0.6 % below the analytic upper bound, as it should since points away from the sub-solar point are lit obliquely. For EOSAT-1 at BOL and the worst β, albedo adds an orbit average of 0.24 W to the wings, 0.21 W to the −Y face and 0.77 W to the ram and wake faces, and nothing to the zenith face: 1.22 W in total, 2.5 % of the direct generation.

Albedo is small and variable, and cell response to the reflected spectrum differs from AM0. EOSAT-1's budgets, like most CubeSat budgets, leave it out, which adds a few per cent of unclaimed margin. It matters more for spacecraft with body-mounted cells on faces that see the Earth, and in Sun-pointing safe modes where some faces look at the Earth for half the orbit.

---

## Summary

**Table 2.2** — Chapter 2 in brief.

| Topic | Key points |
|---|---|
| Irradiance | $S_0$ = 1361 W/m² (Kopp and Lean); 1316.7–1407.6 W/m² over the year; datasheet efficiencies are referenced to about 1366 W/m² (3G30-Adv: 403 W/m² at 29.5 %) |
| Orbit | T = 94.49 min; $J_2$ node rate 0.9872°/day vs Sun 0.9856°/day; LTAN 10.02 h |
| β | β = arcsin($\hat n\cdot\hat s$); EOSAT-1 −20.6° to −30.7°, negative all year (−Y body face always lit, +Y always dark) |
| Eclipse | Cylindrical f = (1/π) arccos(√(h²+2R_E h)/(a cos β)); 0.358–0.370 (33.8–34.9 min); no eclipse above |β| = 68.1°; penumbra 9–10 s per crossing |
| Attitude | Single-axis wing tracking gives cos β, phase-independent; parked wings at zenith give cos β/π; tumbling gives one quarter of the cell area |
| Generation | Closed form per face group; EOSAT-1 49.8 W BOL / 45.7 W EOL at worst β, 52.0 / 47.7 W at longest eclipse; quadrature agrees to 0.01 %, simulator to 1.3–1.6 % |
| LEOP | Tumbling, wings stowed: 9.26 W vs 7.5 W unswitched load; simulator's |cos β| factor understates it by 14 % (finding S3-DR-09) |
| Albedo | 1.22 W orbit average at BOL, worst β (2.5 % of direct); left out of the budget as unclaimed margin |

---

## Problems

1. **Distance correction.** Compute the solar irradiance at perihelion and aphelion. By how much would EOSAT-1's EOL orbit-average generation at the worst β (45.7 W) change at each if the budget used the true distance instead of 1 AU? Which season does the configuration's choice favour?

2. **β of other Sun-synchronous orbits.** At an equinox, with EOSAT-1's inclination, compute β for LTANs of 12:00, 10:00 and 06:00. Explain the sign of each from the geometry of the orbit normal.

3. **The eclipse-free threshold.** Derive the expression for β* in §2.3.1 and evaluate it for EOSAT-1. At what altitude would a 97.4° orbit with a dawn–dusk LTAN start to have an eclipse-free season around the June solstice? Describe how you would answer, and which quantities you need.

4. **The zenith-face average.** Derive the orbit-average projected area of the zenith face, $A_{+Z}\cos\beta/\pi$, and state the condition on the eclipse fraction under which it holds. Evaluate the EOL generation of this face at the worst β.

5. **Tumbling with wings deployed.** After wing deployment but before detumbling, what is EOSAT-1's orbit-average generation at BOL and the worst β? Compare with the stowed case. What assumption about self-shadowing does the Cauchy result make, and in which direction does it err for a spacecraft with deployed wings?

6. **Penumbra.** Compute the angular radii of the Earth and the Sun seen from EOSAT-1 and estimate the duration of one penumbra crossing at the worst β with a simple argument (the rate at which ψ changes near the shadow boundary). Compare with the numerical result of §2.3.2.

7. **Parked drive.** The drive stops with the wing normal pointing to zenith. Compute the EOL orbit-average generation at the worst β and the ratio of wing generation to the tracking case. Does EPS-R1 of Chapter 1 still hold?

8. **LTAN 10:30.** Repeat the β sweep with the LTAN moved to 10:30 (RAAN + 7.5°). Give the new |β| range and the EOL orbit-average generation at the new worst-generation β. Why does generation rise even though the eclipses lengthen?

### Answers

1. 1407.6 W/m² and 1316.7 W/m²; generation scales with irradiance, so 45.7 W becomes 47.2 W at perihelion (+3.4 %) and 44.2 W at aphelion (−3.3 %). The fixed 1 AU value is optimistic in the northern summer, which is when EOSAT-1 reaches its worst-generation β (29 July in the sweep).
2. 12:00: 0.02°; 10:00: −29.7°; 06:00: −82.5°. At noon LTAN the Sun lies in the orbit plane at the equinox. A morning LTAN rotates the plane so that the Sun falls on the side opposite the orbit normal of this retrograde orbit, giving negative β; at 06:00 the Sun is close to the anti-normal.
3. β* = arccos(√(h²+2R_E h)/a) = 68.1° (the Earth's angular radius from the orbit). For the dawn–dusk question you need |β| at the solstice as a function of altitude (from the inclination needed for Sun-synchrony at that altitude) and β*(h); the eclipse-free season starts where |β| exceeds β*.
4. Integrate $\cos\beta\cos\phi$ over |φ| < π/2 and divide by 2π: $2\cos\beta/(2\pi)$. Valid when φ_s ≥ 90°, that is f ≤ 0.5. EOL, worst β: 1.32 W.
5. 20.5 W against 9.26 W stowed. Cauchy assumes a convex body with no self-shadowing; deployed wings shadow body faces and each other at some orientations, so the result overestimates.
6. ρ = 68.15°, α = 0.266°. From cos ψ = −cos β cos φ, dψ/dφ = cos β |sin φ| / sin ψ = 0.836 at the boundary (ψ = ρ, worst β). The penumbra has angular width 2α = 0.533°, crossed at 0.0635°/s × 0.836, which takes 10.0 s, matching the numerical result.
7. 27.8 W; wing ratio 0.495. EPS-R1 needs 1.05 × 22.9 = 24.0 W with one string lost. With the drive parked and no string lost, 27.8 W meets it; losing a wing string as well (3.97 W on a parked wing) gives 23.8 W, just short of the 24.0 W threshold.
8. 13.8–23.6°; 47.2 W at β = −23.6°. Generation follows cos β on the dominant wing term; the cos β gain from 30.7° to 23.6° (6.6 %) outweighs the 1–2 % of the orbit lost to longer eclipses.

---

## References

- [KoppLean2011] Kopp, G. & Lean, J. L., "A new, lower value of total solar irradiance: Evidence and climate significance", *Geophys. Res. Lett.* 38, L01706, 2011.
- [Anspaugh1996] Anspaugh, B. E., *GaAs Solar Cell Radiation Handbook*, JPL Publication 96-9, 1996 (Table 3-1, AM0 spectral irradiance).
- [ASTM-E490-NREL] NREL, *2000 ASTM Standard Extraterrestrial Spectrum Reference E-490-00* (data page).
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, Table 3-1.
- [ECSS-E-ST-10-04] ECSS, *Space environment*, ECSS-E-ST-10-04C Rev.1, 2020 (further reading on solar irradiance and albedo models).
- [ECSS-E-ST-20] ECSS, *Electrical and electronic*, ECSS-E-ST-20C Rev.2, 2022, §5.2.2.2 (budgets over the worst-case season).
- D1: Newland, F., *Concurrent Spacecraft Design*, chapters 7 and 9.
- O1: Newland, F., *Spacecraft Mission Operations*, number log (simulator year-sweep values).

Full entries, URLs and verification dates are in the volume's SOURCES.md.

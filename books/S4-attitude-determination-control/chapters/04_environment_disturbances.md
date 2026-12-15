# Chapter 4 — The orbital environment and disturbance torques

> **Recommended background.** Chapters 2 and 3 of this book. D1, *Concurrent Spacecraft Design*, Chapter 7 (orbit and environment) and Chapter 10 §10.2 (disturbance torques at concept level) [D1]. The four NASA design-criteria monographs on gravitational, aerodynamic, radiation and magnetic torques, all free on the NASA Technical Reports Server [NASA-SP-8024; NASA-SP-8058; NASA-SP-8027; NASA-SP-8018].

The AOCS exists to hold an attitude against torques it did not choose. In low Earth orbit four environmental torques act on every spacecraft: the gravity gradient across its mass distribution, the drag of the residual atmosphere, the pressure of sunlight and the interaction of its own magnetic dipole with the Earth's field. They are tiny (EOSAT-1's largest is about half a micronewton metre), but they act all the time, and a reaction wheel holding the attitude against them stores their angular impulse until the momentum has to be dumped. Internal torques add to them, and one internal torque, the misalignment of the thruster with the centre of mass, is several thousand times larger than all four combined.

This chapter builds the environment models an AOCS needs (geomagnetic field, thermospheric density, Sun and eclipse), derives the four environmental torques from first principles, treats the internal torques, and shows how to separate the momentum that accumulates without limit from the momentum that the orbit returns. It ends with EOSAT-1's disturbance budget. The worked examples compute the worst-case torques, compare the simulator's geomagnetic field with the International Geomagnetic Reference Field, integrate the wheel momentum needed to hold the nominal attitude for three orbits, and compute the density at 513 km across the solar cycle. The analysis produces design-review findings on three points: the simulator's field has the wrong sign, its aerodynamic model puts the centre-of-pressure offset along the flow, and a disposal burn delivers almost five times the wheel cluster's momentum capacity.

## Learning objectives

By the end of this chapter, you will be able to:

1. Evaluate the geomagnetic field with a dipole and with IGRF, and quantify the dipole's error along a sun-synchronous orbit.
2. Compute gravity-gradient, aerodynamic, solar-radiation-pressure and residual-dipole torques from first principles, per surface where needed.
3. Separate secular from cyclic disturbance momentum in the body frame and bound the wheel loading per orbit.
4. Choose worst cases and solar-activity cases defensibly, using the models the ECSS space-environment standard points to.

---

## 4.1 Environment models an AOCS needs

### 4.1.1 Geomagnetic field: dipole, tilted dipole, IGRF and WMM

The geomagnetic field outside the Earth is, to a good approximation, the gradient of a scalar potential expanded in spherical harmonics:

$$V(r,\theta,\phi)=a\sum_{n=1}^{N}\left(\frac{a}{r}\right)^{n+1}\sum_{m=0}^{n}\left(g_n^m\cos m\phi+h_n^m\sin m\phi\right)P_n^m(\cos\theta),$$

with $\mathbf{B}=-\nabla V$, where $r$, $\theta$ and $\phi$ are geocentric radius, colatitude and east longitude, $a$ = 6371.2 km is the reference radius, $P_n^m$ are the Schmidt semi-normalised associated Legendre functions, and $g_n^m$, $h_n^m$ are the Gauss coefficients. The **International Geomagnetic Reference Field** (IGRF) publishes the coefficients to degree 13 every five years, with a linear secular-variation model for the following five; the thirteenth generation is documented by Alken and colleagues [ALKEN-2021], and the fourteenth, released in 2024, is distributed by NOAA's National Centers for Environmental Information [NOAA-IGRF14]. The **World Magnetic Model** (WMM2025), produced by the US and UK agencies for navigation, is valid to the end of 2029 [CHULLIAT-2025]. The ECSS space-environment standard names the geomagnetic and atmospheric models it recommends for engineering analysis [ECSS-E-ST-10-04C-R1].

The degree-1 terms alone form a **centred dipole**, whose field at position $\mathbf{r}$ is

$$\mathbf{B}=B_0\left(\frac{R_E}{r}\right)^3\left[3(\hat{\mathbf{m}}\cdot\hat{\mathbf{r}})\hat{\mathbf{r}}-\hat{\mathbf{m}}\right],\qquad B_0=\sqrt{(g_1^0)^2+(g_1^1)^2+(h_1^1)^2},$$

with $\hat{\mathbf{m}}$ the unit dipole moment. Its magnitude is $B_0(R_E/r)^3$ at the magnetic equator and twice that at the magnetic poles, and its direction relative to an orbiting spacecraft turns at about twice the orbit rate on a polar orbit. Because $g_1^0$ is negative, the Earth's dipole moment points towards the southern hemisphere: the field lines leave the Earth near the south geographic pole and enter it near the north, so the vertical field points down in the northern hemisphere and the horizontal field points north at the equator.

The EOSAT-1 simulator uses a tilted dipole, `smo_common.attitude.igrf_dipole_eci`, with a surface equatorial field $B_0$ = 31.2 µT and a unit vector at colatitude 9.41° and east longitude −72.7°, rotated into ECI by the sidereal angle [EOSAT1-SIM]. The magnetometer model and every magnetic control law in the simulator use this field, and the AOCS manual describes the magnetometer as measuring "the IGRF field rotated into the body frame" [EOSAT1-CFG]. Worked example 4.2 tests that description.

---

### Worked example 4.2 — The simulator's tilted dipole against IGRF-14

**Inputs.** IGRF-14 coefficients to degree 13 at epoch 2025.0 with their 2025–2030 secular variation, from the coefficient file distributed by NOAA [NOAA-IGRF14], evaluated at 2026.634 (the EOSAT-1 epoch, 20 August 2026); the simulator dipole as coded; one day of the EOSAT-1 orbit from the `orbit.yaml` TLE, propagated with SGP4 [SGP4-PY] at 30 s steps, with ECI–ECEF conversion by the sidereal angle of Chapter 2.

**Method.** Synthesise the IGRF field from the potential by the standard recursion for the Schmidt functions; convert both fields to ECI; compare magnitudes and directions at each step. The synthesis is checked in three ways: the field must equal minus the gradient of the potential computed by central differences; the degree-1 synthesis must equal the closed-form centred dipole; and the re-implemented simulator dipole must equal the simulator's own function. The script is `analysis/ch04_disturbances.py`, with the coefficients transcribed in `analysis/ch04_igrf14_coeffs.py`.

**Result.** The IGRF-14 dipole at the epoch has $B_0$ = 29.707 µT, and its north geomagnetic pole lies at colatitude 9.14° and east longitude −72.83°. The simulator's pole position agrees to 0.3°, and its $B_0$ is 5.0 % larger (ratio 1.0503). The sign does not agree. At the north geographic pole on the surface, IGRF gives a vertical ($z$) component of −56.38 µT, pointing into the Earth, and the simulator gives +61.56 µT, pointing out. On the equator at Greenwich, IGRF's northward ($z$) component is +27.42 µT and the simulator's is −30.78 µT. The simulator's $\hat{\mathbf{m}}$ points to the northern geomagnetic pole, so its field is the Earth's field reversed.

Over the day the simulator's field direction differs from IGRF's by between 144.9° and 179.9°, with a mean of 171.3°. With its sign reversed, the simulator dipole differs from IGRF in direction by a mean of 8.73°, an RMS of 10.67°, a 95th percentile of 20.98° and a maximum of 35.08°; these are almost exactly the statistics of IGRF's own centred dipole against the full field (mean 8.72°, maximum 34.75°), so the residual is the non-dipole field that any dipole model omits. The magnitude along the orbit runs from 18.3 to 51.8 µT for IGRF (mean 36.2 µT) and from 24.9 to 50.1 µT for the simulator, a magnitude error with a mean of +8.0 %, an RMS of 22.6 % and a range from −25.8 % to +81.5 %; the largest positive errors occur where the real field is weakest. Figure 4.1 shows the first orbit.

![Figure 4.1](figures/out/fig_S4_04_1_field_orbit.png)

**Figure 4.1** — Geomagnetic field along the first EOSAT-1 orbit of the epoch. Top: magnitude from IGRF-14 (degree 13), from the simulator's tilted dipole and from IGRF-14's own centred dipole. Bottom: direction error against IGRF of the simulator dipole as coded, of the simulator dipole with its sign reversed (which lies under the dashed line) and of the IGRF centred dipole.

*[Source: NOAA-IGRF14 coefficients; EOSAT1-SIM `igrf_dipole_eci`; computed in `analysis/ch04_disturbances.py`]*

**Sanity check.** The synthesised field equals minus the numerical gradient of the potential to a relative $1.8\times10^{-9}$; the degree-1 synthesis equals the closed-form dipole to $2.9\times10^{-16}$; and the re-implemented simulator dipole equals `igrf_dipole_eci` exactly. The IGRF dipole strength of 29.7 µT and a north geomagnetic pole near 80.9° N, 72.8° W follow directly from the three degree-1 coefficients in the file. The field magnitude range of 18 to 52 µT at about 500 km is consistent with a dipole of this strength, whose polar and equatorial values at EOSAT-1's radius are 46.95 and 23.48 µT.

*[Source: computed in `analysis/ch04_disturbances.py`]*

---

### 4.1.2 Design-review finding S4-DR-03: the simulator's field sign

A reversed field is invisible inside the simulator. The magnetometer measures the simulator's field, B-dot damps against it, the magnetic sun-pointing law and the desaturation law act through it, and every one of them works, because each law's sign is set relative to the measured field and the physics ($\boldsymbol{\tau}=\mathbf{m}\times\mathbf{B}$) uses the same field. The error matters wherever the simulated world meets the real one. A ground tool that predicts the field from IGRF or WMM for a magnetometer calibration, an operator who checks a magnetometer reading against a published field value, the magnetorquer sign check in the commissioning sequence (step 8 of `manual/02_aocs.md` §8, "known magnetic field region"), a student who compares simulator telemetry with a field calculator, and the residual-dipole torque, whose direction reverses, all see the opposite sign. A flight-software test that used the simulator as its truth model would pass with a polarity error that the real Earth would expose.

The magnitude error is a separate and smaller issue. A 5 % stronger dipole raises every magnetic torque by 5 %, which is a modelling choice. The omission of the non-dipole field gives errors of up to 35° in direction and +81 % in magnitude, which a TRIAD or MEKF using the dipole as its reference would see as attitude error (Chapters 7 and 8).

The options are: (a) reverse the sign of `igrf_dipole_eci` (a one-line change, with $B_0$ set to the IGRF value of the mission epoch), which fixes the polarity and leaves the non-dipole error; (b) replace the dipole with an IGRF-14 synthesis to degree 13, or a truncated degree such as 8, in both the truth model and the on-board reference, which removes most of the error and costs computation; or (c) keep the dipole on board, as a real CubeSat with limited processing might, and give the truth model full IGRF, so that the reference-model error appears in the simulation as it would in flight. This book recommends (a) at once, because a polarity error in a training simulator teaches the wrong sign, and (c) as the target, because it makes the simulator's magnetometer residuals realistic. The finding is logged as S4-DR-03. Every later chapter that compares simulator magnetic quantities with the real Earth states which field it uses.

### 4.1.3 Thermospheric density: NRLMSIS 2.0 and solar activity

At EOSAT-1's altitude the atmosphere is a few times $10^{-13}$ kg m⁻³ and varies by more than an order of magnitude with solar activity, because extreme-ultraviolet radiation heats and expands the thermosphere. The standard empirical model is NRLMSIS 2.0, which gives temperature and the densities of the neutral species from the ground to the exobase as functions of position, time, the 10.7 cm solar radio flux F10.7 (daily and 81-day mean) and the geomagnetic index Ap [EMMERT-2021]. This book runs it through the open-source `pymsis` package, which wraps the Naval Research Laboratory's code [PYMSIS].

The series baseline fixes three solar-activity cases, F10.7 = 70, 140 and 200 [EOSAT1-BASELINE]. This chapter runs each with the 81-day mean equal to the daily value and, as a stated assumption, Ap = 15 (moderately active), along the actual one-day EOSAT-1 track, whose geodetic altitude varies between 495.9 and 523.0 km with a mean of 505.8 km. The series baseline explains that difference between the configured 513 km and the TLE's mean geodetic altitude, and D3 owns the explanation; the density, which falls with a scale height of 64.0 km near this altitude, is 13.3 % higher on the real track than at a constant 513 km.

**Table 4.1** — NRLMSIS 2.0 density on the EOSAT-1 track, one day from the epoch, Ap 15 (`analysis/ch04_disturbances.py`). These values are this volume's E3 `[EXTENSION]`.

| Case | F10.7 = F10.7a | Orbit-mean density (kg m⁻³) | Range along the track (kg m⁻³) |
|---|---|---|---|
| Solar minimum | 70 | 7.624 × 10⁻¹⁴ | 3.38 × 10⁻¹⁴ to 1.23 × 10⁻¹³ |
| Mean | 140 | 4.689 × 10⁻¹³ | 2.55 × 10⁻¹³ to 7.04 × 10⁻¹³ |
| High | 200 | 1.114 × 10⁻¹² | 6.55 × 10⁻¹³ to 1.65 × 10⁻¹² |
| `aocs.yaml` `rho_kgm3` | — | 2.0 × 10⁻¹² | constant |

*[Source: EMMERT-2021 via PYMSIS; EOSAT1-BASELINE solar cases; computed in `analysis/ch04_disturbances.py`]*

The configured density is 4.27 times the mean case and 1.80 times the high case. The configuration says why: it was set for the retired 450 km altitude and deliberately not re-derived at 513 km [EOSAT1-CFG]. As a design value it is conservative for the aerodynamic torque; Section 4.8 shows the wheel-unloading interval that each case gives. The propulsion configuration's own design density at 513 km, $6.45\times10^{-13}$ kg m⁻³ for F10.7 near 150, sits between this chapter's mean and high cases, as it should. Figure 4.2 shows the orbit-mean density against F10.7.

![Figure 4.2](figures/out/fig_S4_04_2_density.png)

**Figure 4.2** — NRLMSIS 2.0 mean density over the first EOSAT-1 orbit of the epoch against solar flux (F10.7 = F10.7a, Ap 15), with the three series cases marked and the configured constant density for comparison.

*[Source: EMMERT-2021 via PYMSIS; computed by `figures/scripts/fig_S4_04_2_density.py`]*

### 4.1.4 Sun position, eclipse and β angle

The Sun's direction comes from the low-precision series of Chapter 2 (§2.1.5), the same one the simulator's propagator uses [EOSAT1-SIM]. At the epoch the β angle is −30.48°. With a cylindrical shadow model the eclipse fraction over the first day is 0.352, inside the range of 0.351 to 0.372 that `sim/tools/power_budget.py` reports over the year with its conical model [O1]. Solar radiation pressure is zero in umbra, and the switch at each terminator, twice per orbit, leaves a net torque over the orbit that Section 4.7 shows to be EOSAT-1's largest secular term in the simulator.

---

## 4.2 Gravity-gradient torque

### 4.2.1 Derivation and vector form

The gravitational force on a mass element $dm$ at position $\boldsymbol{\rho}$ from the spacecraft's centre of mass, which is at $\mathbf{r}$ from the Earth's centre, is $-\mu(\mathbf{r}+\boldsymbol{\rho})\,dm/|\mathbf{r}+\boldsymbol{\rho}|^3$. Its moment about the centre of mass, expanded to first order in $|\boldsymbol{\rho}|/r$, integrates to

$$\boldsymbol{\tau}_{gg}=\frac{3\mu}{r^3}\,\hat{\mathbf{u}}\times\mathbf{I}\hat{\mathbf{u}},$$

where $\hat{\mathbf{u}}$ is the unit vector from the Earth's centre to the spacecraft, or equivalently the nadir direction, expressed in body axes; the zeroth-order term vanishes because $\int\boldsymbol{\rho}\,dm=0$ about the centre of mass [NASA-SP-8024]. The torque is zero when the nadir lies along a principal axis, and it depends only on differences of principal moments. This is the form in the simulator's `_disturbance_torques` [EOSAT1-SIM].

### 4.2.2 Worst case and its attitude

If the nadir lies in the plane of two principal axes with moments $I_a$ and $I_b$, at an angle $\theta$ from one of them, the torque about the third axis is

$$\tau_{gg}=\frac{3\mu}{2r^3}\,|I_a-I_b|\,\sin2\theta,$$

which is largest at $\theta=45^\circ$ for the largest moment difference. For EOSAT-1 (principal moments 0.0599 and 0.1802 kg m², difference 0.120 kg m²) at $r$ = 6891.1 km the maximum is $2.198\times10^{-7}$ N m. A search over 65 341 nadir directions with the full vector formula gives the same value, which is the independent check. The comment in `aocs.yaml` quotes $4.5\times10^{-7}$ N m at 450 km; the formula $3\mu/r^3\,\Delta I$, without the factor ½, gives $4.396\times10^{-7}$ N m at 513 km, and the difference between the two altitudes is only 3 %, so the comment overstates the term by a factor of two (configuration item B2) [EOSAT1-CFG]. This book uses the script value.

The operating case is far smaller than the worst case. In the perfect nominal attitude the nadir is along body −Z, which is 1.59° from a principal axis, and the torque is $(-3.68,\ -11.04,\ 0)$ nN m, magnitude 11.6 nN m, produced entirely by the products of inertia. In COARSE_SUN at orbit noon the nadir sits in the X–Z plane at a large angle to every principal axis and the torque is 0.154 µN m for β = −20.8° and 0.200 µN m for β = −31.2°, mostly about Y.

---

### Worked example 4.1 — Worst-case environmental torques at 513 km

**Inputs.** From `aocs.yaml` `disturbances`: residual dipole (0.008, −0.005, 0.006) A m², drag area 0.06 m², centre-of-pressure offset 0.03 m, solar-pressure area 0.34 m², $C_D$ = 2.2, $C_R$ = 1.5, density $2.0\times10^{-12}$ kg m⁻³; the simulator's hard-coded solar-pressure arm of 0.05 m; the configured inertia; $\mu=3.986004418\times10^{14}$ m³ s⁻², $R_E$ = 6378.137 km, $B_0$ = 31.2 µT (the simulator's constants), solar pressure $1361/c=4.54\times10^{-6}$ N m⁻² [EOSAT1-CFG; EOSAT1-SIM].

**Method.** Evaluate each torque at its worst attitude and position with the formulas of Sections 4.2 to 4.5; combine as a sum of magnitudes (an upper bound) and a root sum of squares. The script is `analysis/ch04_disturbances.py`, which repeats `analysis/00_baseline_check.py` H3.

**Table 4.2** — EOSAT-1 worst-case environmental torques at 513 km, configured inputs (`analysis/ch04_disturbances.py`).

| Torque | Formula | Value (N m) |
|---|---|---|
| Gravity gradient | $\tfrac{3\mu}{2r^3}\Delta I$, 45° | 2.198 × 10⁻⁷ |
| Aerodynamic | $\tfrac12\rho v^2C_DAd$ | 2.291 × 10⁻⁷ |
| Solar radiation pressure | $\tfrac{S}{c}C_RAd$ | 1.158 × 10⁻⁷ |
| Residual dipole | $\lvert\mathbf{m}\rvert\,2B_0(R_E/r)^3$ | 5.532 × 10⁻⁷ |
| Sum of magnitudes | | 1.118 × 10⁻⁶ |
| Root sum of squares | | 6.482 × 10⁻⁷ |

**Result.** The residual dipole dominates at 0.553 µN m in the polar field of 49.5 µT; the other three are each between 0.12 and 0.23 µN m. The sum is 1.12 µN m and the RSS 0.65 µN m.

**Sanity check.** Dimensions: A m² × T = N m for the dipole term; kg m⁻³ × m² s⁻² × m² × m = N m for the aerodynamic term. The aerodynamic and solar terms agree with the 450 km comments in `aocs.yaml` (2.3 × 10⁻⁷ and 1.1 × 10⁻⁷ N m), which used the same density and areas. The ranking, with the dipole first, matches what D1 §10.2 found for its 3U example [D1].

*[Source: EOSAT1-CFG `aocs.yaml`; computed in `analysis/ch04_disturbances.py`]*

---

## 4.3 Aerodynamic torque

### 4.3.1 Free-molecular flow and surface models

At 500 km the mean free path of the residual gas is far larger than the spacecraft, so the flow is free-molecular: molecules hit the surface individually without colliding with each other near it. A flat plate of area $A$ with outward normal $\hat{\mathbf{n}}$, in a flow of velocity $\mathbf{v}$ relative to the atmosphere, then receives a force that depends on how the molecules are re-emitted. For the common engineering model with full momentum accommodation, the force is along $-\hat{\mathbf{v}}$ with magnitude $\tfrac12\rho v^2C_DA\,\max(0,\hat{\mathbf{n}}\cdot\hat{\mathbf{v}})$, and $C_D$ represents the momentum of the incoming and re-emitted molecules; EOSAT-1 uses 2.2. NASA's monograph on aerodynamic torques sets out the free-molecular models and their uncertainty [NASA-SP-8058]. The atmosphere co-rotates with the Earth, which adds a crosswind of up to 503 m s⁻¹ at the equator, 6.6 % of the orbital speed, that this chapter neglects.

### 4.3.2 Centre-of-pressure offsets and the plate model

The torque is the force's moment about the centre of mass. For a body made of plates, each with centre $\mathbf{c}_i$ from the centre of mass,

$$\boldsymbol{\tau}_{aero}=\sum_i\mathbf{c}_i\times\mathbf{F}_i,\qquad \mathbf{F}_i=-\tfrac12\rho v^2C_DA_i\max(0,\hat{\mathbf{n}}_i\cdot\hat{\mathbf{v}})\,\hat{\mathbf{v}}.$$

For a body treated as one effective plate, this becomes $\boldsymbol{\tau}=\mathbf{d}\times\mathbf{F}$ with $\mathbf{d}$ the offset of the centre of pressure from the centre of mass. Only the component of $\mathbf{d}$ perpendicular to the flow produces a torque. A centre of pressure displaced along the flow, behind the centre of mass, produces no torque at zero angle of attack and a restoring torque when the body turns, the weathervane effect that makes a long spacecraft with its centre of mass forward aerodynamically stable.

EOSAT-1's nominal attitude flies +X into the flow. Its ram face is the +X face, 0.226 × 0.366 m or 0.0827 m², and the wings, whose cell normals turn in the X–Z plane as the drive tracks the Sun, add up to $2\times0.143$ m² at a drive angle of 0° and nothing when edge-on at 90°. The configured drag area of 0.06 m² is below the body's ram face alone; the series baseline registers the same finding for the 0.07 m² drag area used in the orbit-decay configuration and gives S5 ownership of the corrected value [EOSAT1-BASELINE]. Symmetric wings put no torque on a body whose centre of mass lies on the plane of symmetry, but a wing that fails to deploy moves the centre of mass 28.7 mm towards the other wing (Chapter 3) and leaves an uncompensated drag arm: at the configured density the yaw torque is $5.03\times10^{-6}$ N m at a drive angle of 0°, more than four times the whole nominal disturbance sum.

### 4.3.3 Design-review finding S4-DR-04: the simulator's aerodynamic arm

The simulator models aerodynamic drag as a cannonball force along $-\mathbf{v}$ acting at a centre-of-pressure offset of 0.03 m along **+X body** [EOSAT1-SIM]. In the nominal attitude +X is the velocity direction, so the offset lies along the flow and the torque vanishes: along one orbit in the perfect nominal attitude the simulator's aerodynamic torque never exceeds $3.3\times10^{-10}$ N m, the residue of the small angle between +X and the velocity, about 700 times below the worst-case value of Table 4.2 (Figure 4.3). The torque that the configuration comment describes as "secular in LVLH", and that `analysis/00_baseline_check.py` H4 counted as 1.30 mN m s per orbit, needs an offset across the flow.

Neither choice is wrong in itself: an offset along X models a weathervane-stable spacecraft, and an offset across the flow models an asymmetric one. With the offset along the flow, though, the simulator contains no secular aerodynamic momentum in nominal pointing, so any wheel-loading figure taken from it understates the case a real asymmetric EOSAT-1 would see. The options are: (a) move the simulator's offset to a perpendicular axis (Y or Z) so that it reproduces the worst case; (b) compute the aerodynamic torque per plate from `geometry.yaml`, including the wing drive angle and a centre-of-mass offset that can be set per scenario, which models both the symmetric and the failed-wing cases; or (c) keep the model and state in the book and the operations material that the simulator's wheel loading is a best case. This book carries both models in its analysis, labelled S (the simulator as coded) and W (the worst case, with the offset along +Z, across the flow), and recommends (b). The finding is logged as S4-DR-04.

---

## 4.4 Solar radiation pressure torque

Sunlight carries momentum. At 1 AU the solar irradiance of 1361 W m⁻² exerts a pressure $P=S/c=4.54\times10^{-6}$ N m⁻² on a perfectly absorbing surface normal to the Sun. A real surface absorbs part of the light and reflects the rest specularly or diffusely, and the force on a plate depends on the three fractions and on the angle of incidence; NASA's monograph on radiation torques gives the per-plate model [NASA-SP-8027]. For a single effective plate the force is $\mathbf{F}=-PC_RA\,\hat{\mathbf{s}}$, with $\hat{\mathbf{s}}$ the unit vector to the Sun and $C_R$ between 1 (absorbing) and 2 (mirror); EOSAT-1 uses 1.5 and an area of 0.34 m², which includes the wings. The torque is $\mathbf{d}\times\mathbf{F}$, and the simulator places the centre of pressure 0.05 m along body +Y and uses $P=4.5\times10^{-6}$ N m⁻², which gives a worst case of $1.16\times10^{-7}$ N m [EOSAT1-SIM].

In the nominal attitude the Sun direction turns once per orbit in the body frame, so a torque from a fixed body arm rotates with it and largely cancels over a sunlit orbit. The torque is also zero in eclipse, which removes about 35 % of that rotation and leaves a net angular impulse each orbit. In the simulator model the solar-pressure torque is the largest single source of secular momentum, 0.36 mN m s per orbit (Section 4.7).

---

## 4.5 Residual magnetic dipole torque and magnetic cleanliness

Every current loop on the spacecraft (solar-cell strings, battery wiring, harness, motors) and every ferromagnetic part has a magnetic moment, and their vector sum is the spacecraft's **residual dipole** $\mathbf{m}$. In the geomagnetic field it feels the torque

$$\boldsymbol{\tau}_{mag}=\mathbf{m}\times\mathbf{B},$$

the same law the magnetorquers exploit deliberately [NASA-SP-8018]. EOSAT-1's configured residual dipole is (0.008, −0.005, 0.006) A m², magnitude 0.0112 A m² [EOSAT1-CFG]. In the polar field of 49.5 µT (the simulator's dipole at 513 km) the worst-case torque is 0.553 µN m, and at the equator, 24.7 µT, half that. Because the field direction in the body turns at about twice the orbit rate, the torque is mostly cyclic, but the Earth's rotation under the orbit and the tilt of the dipole leave a residual secular part, which Section 4.7 finds comparable to the solar-pressure term.

The residual dipole is the one environmental torque the project controls directly. **Magnetic cleanliness** is the discipline that keeps it small: routing current-carrying wires as twisted pairs and in loops that cancel, laying out solar-cell strings with back-wiring that closes each loop on itself, choosing non-magnetic fasteners and materials, and measuring the spacecraft's dipole in a magnetic facility before launch (Chapter 14). Reducing EOSAT-1's dipole to keep its torque below 0.1 µN m in the polar field would need $|\mathbf{m}|\le2.02$ mA m², a fifth of the configured value. Measurements on flown hardware show where the configured value stands. Two nanosatellites of one programme measured 142 and 80 mA m² as delivered and 4 and 17 mA m² after demagnetisation, and about 580 mA m² with their torquers on [INTA-ANSER] `[read by text extraction; to be confirmed against the paper]`. EOSAT-1's 11.2 mA m² is therefore of the order a small spacecraft reaches only after a demagnetisation step and careful routing; as delivered, a dipole ten times larger would be unremarkable, and it would raise the worst-case torque of Table 4.5 in proportion, to about 5.5 µN m at 112 mA m². The configured value is kept, and Chapter 14 adds the demagnetisation step and the measurement that would support it. The same discipline protects the magnetometer, whose boom exists to put distance between it and the spacecraft's own field (Chapter 5).

---

## 4.6 Internal and other torques: thrust misalignment, slosh, outgassing

Internal torques arise inside the spacecraft or from its own emissions. Propellant slosh, mechanism motion (the solar-array drive, a filter wheel), outgassing and venting, and the thermal snap of a deployable crossing the terminator all produce small, usually transient torques. On EOSAT-1 the 0.400 kg of monopropellant in a 560 cm³ tank is the slosh mass; its effect is a disturbance during and after burns, which Chapter 10 treats as a control-design concern. One internal torque dominates everything else in this chapter, and that is the misalignment of the thruster.

### 4.6.1 Design-review finding S4-DR-05: thrust misalignment during a disposal burn

**Status (4 December 2026): closed by the change of propulsion; kept as a worked finding.** EOSAT-1 now carries an iodine gridded-ion thruster of 0.80 mN (`prop.yaml`). With the same 5 mm offset the torque is 0.0008 × 0.005 = 4.0 µN m, and a 20-minute arc delivers 4.0 × 10⁻⁶ × 1200 = 4.8 mN m s about Y, 6.5 % of the 73.4 mN m s envelope; the wheels would need 15 arcs to saturate from zero, and the rods' 79 µN m is about 20 times the thrust torque, so the momentum can be dumped during each orbit (`analysis/ch04_disturbances.py`). The analysis below is the finding as raised against the former 0.33 N monopropellant module, whose values the script holds as constants.

EOSAT-1's single thruster on the −X face fires along +X body, and `prop.yaml` sets its line of thrust 5 mm from the centre of mass. The former configuration noted the resulting torque of 1.65 mN m at the beginning-of-life thrust of 0.33 N; the simulator applies it about body Y whenever the thruster fires [EOSAT1-CFG; EOSAT1-SIM]. At the end-of-life thrust of 0.14 N the torque is 0.70 mN m. Both are inside a single wheel's 2 mN m torque limit, so the wheels can hold the attitude at first. The difficulty is the angular impulse.

The torque is the thrust times the offset, so the angular impulse delivered to the wheels by a burn is the offset times the burn's linear impulse, whatever the thrust profile:

$$\Delta H=d\int F\,dt=d\,m\,\Delta v.$$

The former disposal plan lowered the perigee by 34.3 m s⁻¹ in six burns of 5.72 m s⁻¹. At the start of disposal the spacecraft mass is 12.255 kg (12.0 kg dry plus the 0.044 kg margin and 0.211 kg disposal propellant that the configuration lists), so each burn's impulse is 70.1 N s and its angular impulse 350 mN m s about Y. The pyramid's momentum envelope about Y is 73.4 mN m s from a zero-momentum start (Chapter 6), so one burn delivers 4.78 times the cluster's capacity. From zero momentum the wheels saturate after 44.5 s at the beginning-of-life thrust and after 104.8 s at the end-of-life thrust, while the burn lasts 212 s and 501 s respectively. The rods cannot help during the burn: their maximum torque of 79 µN m is 4.8 % of the beginning-of-life misalignment torque. Once the wheels saturate the attitude departs, and the propulsion configuration's abort threshold of 2° of attitude error ends the burn. The analysis predicts that a disposal burn as configured cannot be completed; a scripted simulator run, planned for Chapter 13, is needed to confirm how the simulator itself behaves.

The constraint can be stated as a requirement on the offset or on the burn. To keep one 5.72 m s⁻¹ burn within 70 % of the Y envelope, the offset must not exceed 0.73 mm. With the configured 5 mm offset, a burn must not exceed 10.3 N s, or 0.84 m s⁻¹, and the 34.3 m s⁻¹ disposal would need 41 burns, each followed by a momentum dump of about 51 mN m s, which, scaled from the 25 to 48 minutes that `aocs.yaml` measured for a 20 mN m s magnetic dump, is roughly 65 to 122 minutes per burn. The options are: (a) a centre-of-mass and thrust-alignment requirement of 0.7 mm or better, verified by measurement during integration (Chapter 14), with a balance mass to trim it; (b) burns split into short segments with dumps between, at a large cost in operations time and in exposure to the attitude-error abort; (c) on-board estimation of the misalignment torque and a deliberate pre-bias of the wheels to the opposite saturation before each burn, which doubles the usable impulse per burn to 20.5 N s (1.68 m s⁻¹) at 5 mm and still needs 21 burns; (d) a hardware change, such as a gimballed thruster or a second thruster, which `prop.yaml` lists as out of scope. A wing that fails to deploy makes the problem far worse: the 28.7 mm centre-of-mass shift gives a 9.47 mN m torque about Z at beginning-of-life thrust, nearly five times one wheel's torque limit. The finding is logged as S4-DR-05, with option (a) as the recommendation and an interface to S5, *Orbit Determination, Orbit Control and Propulsion*, and S1.

---

## 4.7 Momentum accumulation: secular and cyclic terms

The controller holds the attitude, so the wheels absorb the disturbance's angular impulse. With the body turning at the orbit rate $\boldsymbol{\omega}=(0,\ n,\ 0)$ in the nominal attitude and $\mathbf{I}\boldsymbol{\omega}$ constant, the gyrostat equation of Chapter 3 gives the wheel momentum needed to keep the attitude:

$$\dot{\mathbf{h}}=-\boldsymbol{\tau}_{ext}-\boldsymbol{\omega}\times\mathbf{h},$$

where $\mathbf{h}=\mathbf{A}\mathbf{h}_w$ is the cluster's momentum in body axes and $\boldsymbol{\tau}_{ext}$ includes the steady gyroscopic term $-\boldsymbol{\omega}\times\mathbf{I}\boldsymbol{\omega}$, which is non-zero only through the products of inertia. The cross product moves momentum between the roll and yaw axes once per orbit, and it decides which torques accumulate:

- A torque constant in the body about the **pitch** axis (the orbit normal, parallel to $\boldsymbol{\omega}$) is untouched by the cross product and accumulates linearly: **secular**.
- A torque constant in the body about **roll or yaw** is rotated by the cross product into the other axis and back; the momentum it produces is bounded at $2\tau/n$: **cyclic** in the body, secular neither in the body nor in inertial space.
- A torque fixed in **inertial** space accumulates inertial momentum linearly, and its magnitude in the wheels grows as $\tau t$; its body components oscillate, but its magnitude does not.
- A torque that varies at twice the orbit rate, as the dipole torque largely does, stores and returns momentum with an amplitude $\tau/(2n)$.

The second and third rules are easy to confuse, and the plan for this chapter originally stated the third as cyclic. The script checks all three with a test torque of $10^{-7}$ N m over three orbits: about body pitch it accumulates 1.700 mN m s ($\tau\times3P$ = 1.701); about body roll the momentum peaks at 0.1812 mN m s, exactly $2\tau/n$, and returns to 0.0079 mN m s after three orbits; fixed along ECI $x$ it grows to 1.6999 mN m s, the inertial accumulation. A drag torque about the pitch axis from an offset across the flow is the classic secular term of a nadir pointer.

---

### Worked example 4.3 — Wheel momentum to hold the nominal attitude for three orbits

**Inputs.** The disturbance models of Sections 4.2 to 4.5 with the configured inputs of Worked example 4.1, in two variants: model S, the simulator's `_disturbance_torques` as coded (aerodynamic offset along +X, solar-pressure arm along +Y, simulator dipole field), and model W, the worst case (aerodynamic offset of 0.03 m along +Z, across the flow; solar-pressure arm of 0.05 m along +Z; IGRF-14 field). The configured inertia with its products. Three orbits from the epoch on the SGP4 track, at 10 s steps, with a cylindrical eclipse model.

**Method.** Compute each torque in the perfect nominal attitude at each step; integrate $\dot{\mathbf{h}}=-\boldsymbol{\tau}-\boldsymbol{\omega}\times\mathbf{h}$ by the trapezoidal rule; report the momentum per torque and in total. The equation is linear in $\mathbf{h}$, so the contributions superpose. The script is `analysis/ch04_disturbances.py`.

**Table 4.3** — Wheel momentum needed to hold EOSAT-1's nominal attitude, from zero at the epoch (`analysis/ch04_disturbances.py`). Values in mN m s.

| Source | Model S, after 1 orbit | Model S, after 3 orbits | Model W, after 1 orbit | Model W, after 3 orbits |
|---|---|---|---|---|
| Gravity gradient (products of inertia) | 0.0626 | 0.1878 | 0.0626 | 0.1878 |
| Gyroscopic term $-\boldsymbol{\omega}\times\mathbf{I}\boldsymbol{\omega}$ | 0.0001 | 0.0002 | 0.0001 | 0.0002 |
| Aerodynamic | 0.0000 | 0.0000 | 1.3012 | 3.9014 |
| Solar radiation pressure | 0.3600 | 1.0787 | 0.0945 | 0.2828 |
| Residual dipole | 0.3471 | 1.0385 | 0.2332 | 0.7122 |
| **Total, magnitude** | **0.5827** | **1.7529** | **1.3899** | **3.8860** |

**Result.** In the simulator's model the wheels need 0.58 mN m s after one orbit and 1.75 mN m s after three, from the solar pressure and the residual dipole in roughly equal parts, with no contribution from drag. The momentum is spread over all three axes and grows by 0.584 mN m s per orbit on average, which would reach 70 % of the pyramid's smallest (Z) envelope, 41.9 mN m s, in about 72 orbits, or 4.7 days, if the growth stayed linear. In the worst-case model the drag about pitch dominates at 1.30 mN m s per orbit and the total reaches 3.89 mN m s after three orbits, almost all about Y. Figure 4.3 shows the torques along one orbit and Figure 4.4 the momentum.

![Figure 4.3](figures/out/fig_S4_04_3_torques_orbit.png)

**Figure 4.3** — Disturbance torque magnitudes along the first orbit in the perfect nominal attitude, simulator model S, with the worst-case aerodynamic torque of model W (dashed) for comparison. The solar-pressure torque switches off across the eclipse; the simulator's aerodynamic torque is the residue of a flow almost exactly along its centre-of-pressure offset.

*[Source: computed by `figures/scripts/fig_S4_04_3_torques_orbit.py` from `analysis/ch04_disturbances.py`]*

![Figure 4.4](figures/out/fig_S4_04_4_momentum.png)

**Figure 4.4** — Body-frame wheel momentum needed to hold the nominal attitude over three orbits, simulator model S (left) and worst-case model W (right). Roll and yaw momentum exchange once per orbit; the pitch momentum of model W grows steadily.

*[Source: computed by `figures/scripts/fig_S4_04_4_momentum.py` from `analysis/ch04_disturbances.py`]*

**Sanity check.** The aerodynamic pitch momentum of model W after three orbits, 3.9014 mN m s, equals the constant torque times three periods, 3.8958 mN m s, to 0.14 %; the difference is the variation of speed and radius along the slightly eccentric SGP4 track. Both totals sit inside the secular bound of 3.67 mN m s per orbit from `analysis/00_baseline_check.py` H4, which assumed the whole RSS torque constant in the body for an orbit. The three test cases of Section 4.7 check the treatment of the rotating frame.

*[Source: computed in `analysis/ch04_disturbances.py`]*

---

### Worked example 4.4 — Solar-cycle sensitivity of the wheel loading

**Inputs.** The densities of Table 4.1 and the configured density; the worst-case aerodynamic model W (offset 0.03 m across the flow, drag area 0.06 m², $C_D$ 2.2); orbital speed 7605.4 m s⁻¹; period 5669.3 s; the pyramid's envelope about Y, 73.4 mN m s, with the autonomous desaturation trigger at 70 % of it, 51.4 mN m s (`manual/02_aocs.md` §3.1) [EOSAT1-CFG].

**Method.** Aerodynamic torque from the orbit-mean density, secular pitch momentum per orbit, and the number of orbits to the trigger. The script is `analysis/ch04_disturbances.py`.

**Table 4.4** — Worst-case aerodynamic wheel loading across the solar cycle (`analysis/ch04_disturbances.py`).

| Density case | Torque (N m) | Pitch momentum (mN m s per orbit) | Orbits to 70 % of the Y envelope | Days |
|---|---|---|---|---|
| F10.7 = 70 | 8.732 × 10⁻⁹ | 0.050 | 1037 | 68.1 |
| F10.7 = 140 | 5.370 × 10⁻⁸ | 0.304 | 169 | 11.1 |
| F10.7 = 200 | 1.276 × 10⁻⁷ | 0.723 | 71 | 4.7 |
| Configured 2.0 × 10⁻¹² | 2.291 × 10⁻⁷ | 1.299 | 40 | 2.6 |

**Result.** Even with the offset across the flow and the configured density, the aerodynamic term alone needs a dump only every 2.6 days; at the mean solar case every 11 days. The planner's practice of booking one dump per day (`planning/activity_types.yaml`) covers every case with margin, and the sizing driver for the momentum envelope is the thrust misalignment of Section 4.6.

**Sanity check.** The torque scales linearly with density, so the ratio of rows is the ratio of densities: 2.0 × 10⁻¹² / 4.689 × 10⁻¹³ = 4.27, and 0.304 × 4.27 = 1.30 mN m s per orbit, matching the last row.

*[Source: computed in `analysis/ch04_disturbances.py`]*

---

## 4.8 EOSAT-1 disturbance budget

Table 4.5 assembles the chapter's results into the disturbance budget the rest of the book uses, and Figure 4.5 shows how the worst-case torques would change with altitude for the same spacecraft.

**Table 4.5** — EOSAT-1 disturbance budget at 513 km.

| Item | Worst case | Nominal attitude, simulator model | Nominal attitude, worst-case model | Character |
|---|---|---|---|---|
| Gravity gradient | 0.220 µN m | 11.6 nN m (products of inertia) | 11.6 nN m | secular, 0.063 mN m s per orbit |
| Aerodynamic | 0.229 µN m (configured ρ) | < 0.33 nN m | 0.229 µN m about Y | secular about pitch when offset across the flow |
| Solar radiation pressure | 0.116 µN m | ≤ 0.099 µN m | ≤ 0.116 µN m | cyclic with an eclipse residue |
| Residual dipole | 0.553 µN m | ≤ 0.495 µN m | ≤ 0.519 µN m | mostly twice-orbital, partly secular |
| Wheel momentum after 1 orbit | 3.67 mN m s (bound) | 0.58 mN m s | 1.39 mN m s | |
| Thrust misalignment, iodine arc | 4.0 µN m (0.80 mN at the configured 5.0 mm offset) | — | — | 4.8 mN m s per 20-min arc (former module: 1.65 mN m at BOL, 350 mN m s per disposal burn). S1's layout gives a 5.26 mm offset, 4.2 µN m and 5.1 mN m s per arc; the two volumes differ only in the offset used |

*[Source: computed in `analysis/ch04_disturbances.py` and `analysis/00_baseline_check.py`]*

![Figure 4.5](figures/out/fig_S4_04_5_torque_altitude.png)

**Figure 4.5** — Worst-case torque magnitudes for EOSAT-1 against altitude with the configured inputs, the aerodynamic torque from NRLMSIS 2.0 for F10.7 = 140 with the band from 70 to 200 shaded. The aerodynamic torque equals the residual-dipole torque near 316 km at solar minimum and near 405 km at F10.7 = 200; above 500 km it is the smallest term except near solar maximum.

*[Source: EMMERT-2021 via PYMSIS; computed by `figures/scripts/fig_S4_04_5_torque_altitude.py`]*

The budget has three uses later in the book. The worst-case torques size the magnetorquers' authority margin (Chapter 6) and the wheels' torque margin, both of which are large. The momentum per orbit sets the desaturation schedule (Chapter 9), which for EOSAT-1 is relaxed. The thrust-misalignment line sizes nothing that exists yet, and it is the item a design review would take forward: the momentum envelope that suffices for every environmental torque by a factor of tens falls short by a factor of almost five during one disposal burn.

---

## Summary

The AOCS needs three environment models: the geomagnetic field, the thermospheric density and the Sun. IGRF-14, synthesised to degree 13, gives a field of 18.3 to 51.8 µT along EOSAT-1's orbit. The simulator's tilted dipole has the right pole position and a 5 % larger strength but the opposite sign (finding S4-DR-03); with the sign corrected its direction error against IGRF is the 8.7° mean, 35° maximum of any centred dipole. NRLMSIS 2.0 gives orbit-mean densities of $7.6\times10^{-14}$, $4.7\times10^{-13}$ and $1.1\times10^{-12}$ kg m⁻³ for F10.7 = 70, 140 and 200 on the EOSAT-1 track, against the configured $2.0\times10^{-12}$ kg m⁻³ set at 450 km.

The worst-case environmental torques at 513 km are 0.22 µN m (gravity gradient), 0.23 µN m (aerodynamic), 0.12 µN m (solar pressure) and 0.55 µN m (residual dipole), with a sum of 1.12 µN m. In the nominal attitude the gravity gradient falls to 11.6 nN m from the products of inertia, and the simulator's aerodynamic torque vanishes because its centre-of-pressure offset lies along the flow (finding S4-DR-04).

A torque about the pitch axis accumulates; a body-fixed torque about roll or yaw is bounded at $2\tau/n$; an inertially fixed torque accumulates in inertial space. The wheels need 0.58 mN m s per orbit in the simulator's model and up to 1.39 mN m s in the worst case, which the planner's daily dump covers in every solar-activity case. The thrust misalignment of 5 mm, by contrast, delivers 350 mN m s in each 5.72 m s⁻¹ disposal burn, 4.78 times the Y envelope, and the offset would have to be 0.73 mm or less for one burn to fit (finding S4-DR-05).

---

## Problems

**4.1** At what altitude does EOSAT-1's worst-case aerodynamic torque equal its worst-case residual-dipole torque, at solar minimum (F10.7 = 70) and at F10.7 = 200, with the configured areas and offsets?
*Answer:* about 316 km and about 405 km.

**4.2** Model EOSAT-1 as its +X ram face (0.0827 m²) plus two wings of 0.143 m² each with the drive angle at 0° (cells facing the flow) and at 90° (edge-on), at the configured density. Find the total drag force and the aerodynamic torque for symmetric wings, and the yaw torque if the −Y wing stays stowed (centre of mass 28.7 mm towards +Y, wing centre 0.322 m from the bus centre).
*Answer:* drag $4.69\times10^{-5}$ N at 0° and $1.05\times10^{-5}$ N at 90°, torque zero by symmetry; with one wing failed, $5.03\times10^{-6}$ N m at 0° and $-3.02\times10^{-7}$ N m at 90°.

**4.3** To what magnitude must EOSAT-1's residual dipole be reduced for its torque to stay below 0.1 µN m in the polar field at 513 km?
*Answer:* 2.02 mA m² (the configured value is 11.2 mA m²).

**4.4** Compute the gravity-gradient torque in the COARSE_SUN attitude at orbit noon for β = −20.8° and β = −31.2°.
*Answer:* 0.154 µN m and 0.200 µN m, mostly about body Y.

**4.5** Show that for a nadir pointer a body-fixed torque about the pitch axis accumulates, a body-fixed torque about roll is bounded at $2\tau/n$, and an inertially fixed torque accumulates in inertial space. Evaluate each for a torque of $10^{-7}$ N m over three EOSAT-1 orbits.
*Answer:* pitch, 1.700 mN m s after three orbits; roll, bounded at 0.1812 mN m s; inertial, 1.6999 mN m s in magnitude.

**4.6** With the former monopropellant module (Section 4.6.1), if the thrust offset had been 1 mm instead of 5 mm, could the wheels have held the attitude through one 5.72 m s⁻¹ disposal burn without crossing the 70 % desaturation trigger? How many 20-minute iodine arcs at the configured 5 mm offset would cross the same trigger from zero momentum?
*Answer:* No: the burn delivers 70.1 mN m s, 96 % of the 73.4 mN m s Y envelope; the offset must be 0.73 mm or less. An iodine arc delivers 4.8 mN m s, so 0.70 × 73.4 / 4.8 = 10.7, the eleventh arc without a dump; the magnetorquers dump each arc's momentum within the orbit.

**4.7** Derive the cyclic momentum amplitude of a torque $\tau_0\sin2nt$ and evaluate it for EOSAT-1's worst-case residual-dipole torque.
*Answer:* $\tau_0/(2n)$; 0.251 mN m s peak, 0.501 mN m s peak to peak.

**4.8** From the IGRF-14 degree-1 coefficients, compute the dipole field strength $B_0$ at the EOSAT-1 epoch and compare it with the simulator's 31.2 µT. In which direction does the Earth's dipole moment point?
*Answer:* 29.71 µT, so the simulator is 5.0 % stronger; the moment points towards the southern geomagnetic pole (the field points down in the northern hemisphere).

---

## References

Sources are listed in full in the volume's `SOURCES.md` and, for the items added in this pass, `analysis/SOURCES_ch04.md`; the keys used in this chapter are:

- [ALKEN-2021] Alken, P. et al., "International Geomagnetic Reference Field: the thirteenth generation", *Earth, Planets and Space*, 73, 49, 2021.
- [CHULLIAT-2025] Chulliat, A. et al., *The US/UK World Magnetic Model for 2025–2030: Technical Report*, NOAA NCEI, 2025.
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series volume D1, CC BY 4.0, Chapters 7 and 10.
- [ECSS-E-ST-10-04C-R1] ECSS, *Space engineering: Space environment*, ECSS-E-ST-10-04C Rev.1.
- [EMMERT-2021] Emmert, J. T. et al., "NRLMSIS 2.0: A Whole-Atmosphere Empirical Model of Temperature and Neutral Species Densities", *Earth and Space Science*, 8(3), e2020EA001321, 2021.
- [EOSAT1-BASELINE] Editor's series baseline, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026.
- [EOSAT1-CFG] EOSAT-1 simulator configuration, `sim/configs/eosat1/` (`aocs.yaml`, `prop.yaml`, `geometry.yaml`, `orbit.yaml`, `manual/02_aocs.md`).
- [EOSAT1-SIM] EOSAT-1 simulator source, `aocs_basic.py` (`_disturbance_torques`), `smo_common/attitude.py`, `smo_common/orbit/propagator.py`, `prop_basic.py`.
- [NASA-SP-8018] NASA, *Spacecraft Magnetic Torques*, NASA SP-8018, March 1969.
- [NASA-SP-8024] NASA, *Spacecraft Gravitational Torques*, NASA SP-8024, May 1969.
- [NASA-SP-8027] NASA, *Spacecraft Radiation Torques*, NASA SP-8027, October 1969.
- [NASA-SP-8058] NASA, *Spacecraft Aerodynamic Torques*, NASA SP-8058, January 1971.
- [NOAA-IGRF14] NOAA National Centers for Environmental Information, International Geomagnetic Reference Field, 14th generation, and the coefficient file `igrf14coeffs.txt`.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series volume O1, CC BY 4.0.
- [PYMSIS] Lucas, G., *pymsis*, Python wrapper of the NRLMSIS models, version 0.13.0, MIT licence (NRLMSIS code under NRL's own terms).
- [SGP4-PY] Rhodes, B., *sgp4* Python package, version 2.27, MIT licence.

# Chapter 3 — Perturbations

If the Earth were a point mass in a vacuum, Chapter 2 would be the whole of orbital mechanics, and EOSAT-1's orbit plane would stay fixed in space while the Sun moved around it, ruining the Sun-synchronous design in a few weeks. The real Earth is flattened, its upper atmosphere is thin but not empty, sunlight pushes on the spacecraft, and the Sun and Moon pull on it. Each of these effects is small compared with the central attraction, and each changes the orbit in a characteristic way: some make it rotate, some make it shrink, some make it wobble. The orbit engineer needs to know which effects matter for a given purpose, how big they are, and how to model them at the accuracy the purpose requires.

This chapter develops the tools for that judgement. It starts with the three ways of writing the perturbed equations of motion and the Gauss variational equations, which turn any perturbing acceleration into rates of change of the orbital elements. It then treats the geopotential, atmospheric drag, solar radiation pressure and third-body attraction in turn, derives the secular $J_2$ rates that make Sun-synchronous orbits possible, and closes with a magnitude ladder for EOSAT-1 and a method for choosing a force model. Atmospheric density, which dominates the uncertainty of the drag term, has its own chapter (Chapter 5) and its physics belongs to D3, *Space Environment*.

## Learning outcomes

By the end of this chapter you will be able to:

1. Derive the secular $J_2$ rates of the node, the argument of perigee and the mean anomaly, and evaluate them for a given orbit.
2. Write the Gauss variational equations in the RSW frame and use them to find element rates under any perturbing acceleration.
3. Estimate the magnitudes of the geopotential, drag, solar radiation pressure, solar and lunar accelerations for a given orbit and spacecraft.
4. Choose a force model for a stated accuracy requirement and justify the choice with the position error each omitted force produces.

---

## 3.1 The perturbed two-body problem

### 3.1.1 Cowell, Encke and variation of parameters

The perturbed equation of motion adds a perturbing acceleration $\mathbf f$ to the two-body term:

$$\ddot{\mathbf r} = -\frac{\mu}{r^3}\mathbf r + \mathbf f(\mathbf r, \dot{\mathbf r}, t)$$

Celestial mechanics offers several classical ways to solve it.

**Cowell's method** integrates this equation directly in Cartesian coordinates with a numerical integrator. It is simple, handles any force, and with modern adaptive integrators and computers it is the default for precise work. GMAT, Orekit and every operational orbit-determination system use it [GMAT-MATH]. Its cost is that the integrator must follow the full orbital motion, so it takes small steps even when the perturbation is tiny.

**Encke's method** integrates only the deviation from a reference two-body orbit, $\boldsymbol\delta = \mathbf r - \mathbf r_{ref}$, and rectifies (restarts the reference orbit) when the deviation grows. Because the deviation changes slowly, larger steps are possible. The method was essential when computation was expensive and is now mostly of historical and teaching interest; its rectification logic survives in some on-board propagators.

**Variation of parameters** writes the solution as a two-body orbit whose elements change slowly, and integrates differential equations for the elements. The equations come in two forms. Lagrange's planetary equations apply when the perturbation derives from a potential $R$ (gravity of the Earth's harmonics and of third bodies); the Gauss form applies to any acceleration, conservative or not, resolved into components. Variation of parameters is the route to analytical theories, to understanding what each force does, and to mean-element propagators such as SGP4 and the orbit-averaged lifetime integrators of Chapter 5.

This book uses Cowell's method for numbers and variation of parameters for understanding. The Cowell propagator in `analysis/ch03_forces.py` integrates in the TEME frame of Chapter 2 (treated as inertial over the spans used here) with an adaptive eighth-order Dormand–Prince method and a relative tolerance of 10⁻¹¹; it stands in for the planned `tools/orbitdyn` (`TOOLS.md`).

### 3.1.2 Gauss variational equations in the RSW frame

Resolve the perturbing acceleration into radial, along-track and cross-track components, $\mathbf f = f_R\hat{\mathbf R} + f_S\hat{\mathbf S} + f_W\hat{\mathbf W}$, in the RSW frame of Chapter 2. With $p = a(1 - e^2)$, $h = \sqrt{\mu p}$ and $u = \omega + \nu$, the Gauss equations are:

$$\frac{da}{dt} = \frac{2a^2}{h}\left[e\sin\nu\, f_R + \frac{p}{r} f_S\right]$$

$$\frac{de}{dt} = \frac{1}{h}\left[p\sin\nu\, f_R + \left((p + r)\cos\nu + re\right) f_S\right]$$

$$\frac{di}{dt} = \frac{r\cos u}{h} f_W$$

$$\frac{d\Omega}{dt} = \frac{r\sin u}{h\sin i} f_W$$

$$\frac{d\omega}{dt} = \frac{1}{he}\left[-p\cos\nu\, f_R + (p + r)\sin\nu\, f_S\right] - \frac{r\sin u\cos i}{h\sin i} f_W$$

with a companion equation for the mean anomaly. The first two follow from the work done by the force and the change it makes to the eccentricity vector; the plane equations follow from the torque $\mathbf r\times\mathbf f$ changing $\mathbf h$. Appendix B gives the derivation.

The structure is worth reading term by term, because it is what an engineer uses to place manoeuvres and to anticipate what a disturbance will do (Figure 3.1).

- Only $f_R$ and $f_S$ change $a$, and for a circular orbit only $f_S$ does: $da/dt = 2f_S/n$. A tangential force changes the energy; a radial one only reshapes the orbit.
- Only $f_W$ changes $i$ and $\Omega$, and with different weights around the orbit: inclination responds most at the nodes ($\cos u = \pm1$), the node most at the poles ($\sin u = \pm1$). A plane-change burn to adjust inclination is therefore made at a node (Chapter 9).
- The $1/e$ in $d\omega/dt$ shows the near-circular singularity of Chapter 2 in dynamical form: a small force produces a large change in $\omega$ when $e$ is small, which is why near-circular theories use $(e_x, e_y)$ instead.
- The $1/\sin i$ in $d\Omega/dt$ is the equatorial singularity; it plays no part for Sun-synchronous orbits.

![Figure 3.1](figures/out/fig_s5_03_1_rsw_gauss.png)

**Figure 3.1** — A perturbing acceleration resolved in the RSW frame, and the elements each component changes most. Along-track forces change the energy and the eccentricity, radial forces the shape and timing, cross-track forces the orbit plane.

*[Source: Gauss variational equations as written above; schematic, figures/scripts/fig_s5_03_1_rsw_gauss.py.]*

For a near-circular orbit the equations reduce to forms that can be evaluated in one's head:

$$\frac{da}{dt} \approx \frac{2}{n} f_S, \qquad \frac{di}{dt} \approx \frac{\cos u}{na} f_W, \qquad \frac{d\Omega}{dt} \approx \frac{\sin u}{na\sin i} f_W$$

The first of these gives the drag decay rate in §3.3 and the Δv for a change in $a$ in Chapter 9; the second and third give the solar inclination drift of Chapter 4 once the solar force is averaged around the orbit.

---

## 3.2 Geopotential

### 3.2.1 Spherical harmonics and the zonal terms J₂, J₃, J₄

The gravitational potential of the real Earth outside its surface is written as a series of spherical harmonics,

$$V = \frac{\mu}{r}\left[1 + \sum_{n=2}^{\infty}\sum_{m=0}^{n}\left(\frac{R_E}{r}\right)^n \bar P_{nm}(\sin\phi)\left(\bar C_{nm}\cos m\lambda + \bar S_{nm}\sin m\lambda\right)\right]$$

where $\phi$ is the geocentric latitude, $\lambda$ the longitude, $\bar P_{nm}$ the fully normalised associated Legendre functions and $\bar C_{nm}$, $\bar S_{nm}$ the normalised coefficients of a gravity model such as EGM96 or EGM2008 [GMAT-MATH]. The terms with $m = 0$ are the zonal harmonics; they depend only on latitude and are usually written with the unnormalised coefficients $J_n = -\sqrt{2n+1}\,\bar C_{n0}$:

$$V_{zonal} = \frac{\mu}{r}\left[1 - \sum_{n=2}^{\infty} J_n\left(\frac{R_E}{r}\right)^n P_n(\sin\phi)\right]$$

The EGM96 values used in this book, carried by the C2O core library, are $J_2$ = 1.08262668 × 10⁻³, $J_3$ = −2.53265649 × 10⁻⁶ and $J_4$ = −1.61962159 × 10⁻⁶. $J_2$ describes the Earth's equatorial bulge and is about 400 times larger than any other coefficient. $J_3$, the "pear shape", is odd in latitude and drives the frozen eccentricity of Chapter 4.

Differentiating gives the accelerations in Cartesian form. For $J_2$:

$$\mathbf f_{J_2} = -\frac{3}{2}\frac{J_2\mu R_E^2}{r^5}\begin{pmatrix} x\,(1 - 5z^2/r^2) \\ y\,(1 - 5z^2/r^2) \\ z\,(3 - 5z^2/r^2)\end{pmatrix}$$

with similar expressions for $J_3$ and $J_4$, implemented in `acc_zonal` of `analysis/ch03_forces.py`. On the equator the $J_2$ acceleration is radial, inward and of magnitude $\tfrac32 J_2 (\mu/r^2)(R_E/r)^2$; at the poles it is twice that and also radial.

### 3.2.2 Secular, long-period and short-period effects

The effect of $J_2$ on the elements separates by period. Short-period terms oscillate at multiples of the orbital frequency and average to zero over an orbit; they are the ±9.46 km oscillation of EOSAT-1's osculating $a$ in Chapter 2. Long-period terms oscillate at the frequency of the argument of perigee, with periods of months. Secular terms grow steadily. To first order in $J_2$, averaging the potential over one orbit removes the short-period terms and leaves the secular disturbing function

$$\bar R_{J_2} = \frac{n^2 a^2 J_2}{2}\left(\frac{R_E}{a}\right)^2 \frac{1 - \tfrac{3}{2}\sin^2 i}{(1-e^2)^{3/2}}$$

which depends on $a$, $e$ and $i$ only. Lagrange's equations then give no secular change in $a$, $e$ or $i$, and steady rates in the angles:

$$\dot\Omega = -\frac{3}{2}\, n J_2 \left(\frac{R_E}{p}\right)^2 \cos i$$

$$\dot\omega = \frac{3}{4}\, n J_2 \left(\frac{R_E}{p}\right)^2 \left(5\cos^2 i - 1\right)$$

$$\dot M = n\left[1 + \frac{3}{4} J_2 \left(\frac{R_E}{p}\right)^2 \sqrt{1-e^2}\,\left(3\cos^2 i - 1\right)\right]$$

The derivation for $\dot\Omega$ is short enough to give here for a circular orbit. Averaged over the orbit, $\sin^2\phi = \sin^2 i\,\sin^2 u$ has mean $\tfrac12\sin^2 i$, so the mean of $P_2(\sin\phi)$ is $\tfrac34\sin^2 i - \tfrac12$. With $\bar R = -(\mu/a)J_2(R_E/a)^2\langle P_2\rangle$ and Lagrange's equation $\dot\Omega = (na^2\sin i)^{-1}\,\partial\bar R/\partial i$ for a circular orbit,

$$\dot\Omega = -\frac{\mu}{n a^3\sin i}J_2\left(\frac{R_E}{a}\right)^2\frac{3}{2}\sin i\cos i = -\frac{3}{2}nJ_2\left(\frac{R_E}{a}\right)^2\cos i$$

using $\mu = n^2a^3$. The same steps applied to the $J_4$ term, whose orbit-averaged Legendre polynomial is $\tfrac18(\tfrac{105}{8}\sin^4 i - 15\sin^2 i + 3)$, give

$$\dot\Omega_{J_4} = -\frac{15}{4}\, n J_4\left(\frac{R_E}{a}\right)^4\cos i\left(\frac{7}{4}\sin^2 i - 1\right)$$

The node rate has properties that shape much of LEO mission design. It is negative (westward) for prograde orbits and positive (eastward) for retrograde ones, zero for polar orbits. Its size falls as $a^{-7/2}$. And for a retrograde inclination near 97–99° in LEO it can be made equal to the Sun's apparent motion, 360° per tropical year, which is the Sun-synchronous condition of Chapter 4. The perigee rate vanishes at the critical inclinations where $5\cos^2 i = 1$, $i$ = 63.43° and 116.57°, which Molniya orbits exploit; at 97.39° it is about −3.52° per day, so the perigee of a near-circular Sun-synchronous orbit circulates in about 102 days unless the orbit is frozen (Chapter 4).

**Worked example 3.1 — EOSAT-1's secular J₂ rates and the J₄ correction.**
*Inputs.* TLE mean motion 15.24 rev/day, $e$ = 0.00012, $i$ = 97.39° (`orbit.yaml`); Keplerian $a$ = 6871.93 km and SGP4 Brouwer $a$ = 6868.88 km (Chapter 1); $J_2$, $J_4$, $R_E$, $\mu$ from Appendix A; Sun rate 360°/365.2422 d = 0.985647°/day.

*Method.* Evaluate the three $J_2$ rates with each semi-major axis. Then check by three independent routes: SGP4's own secular node rate (the `nodedot` of the propagator, which includes $J_2$, $J_2^2$ and $J_4$ terms); a Cowell integration of 10 days from the SGP4 state at T-0, first with $J_2$ only and then with $J_2$ to $J_4$, fitting a straight line to the orbit-averaged osculating node; and the 60-day SGP4 node fit of the baseline check.

*Result.* With the Keplerian $a$: $\dot\Omega$ = 0.98720°/day, $\dot\omega$ = −3.5201°/day, $\dot M - n$ = −3.6471°/day. With the Brouwer $a$: $\dot\Omega$ = 0.98873°/day, $\dot\omega$ = −3.5256°/day. Both node rates exceed the Sun rate. The closed-form $J_4$ term is −0.002299°/day.

*Check.* Table 3.1 collects the routes.

**Table 3.1** — EOSAT-1 secular node rate by six routes, against the Sun rate of 0.985647°/day.

| Route | Node rate (°/day) | Minus Sun rate (°/day) |
|---|---|---|
| $J_2$ closed form, Keplerian $a$ | 0.98720 | +0.00155 |
| $J_2$ closed form, Brouwer $a$ | 0.98873 | +0.00308 |
| Cowell, $J_2$ only, 10 days | 0.98788 | +0.00223 |
| Cowell, $J_2$–$J_4$, 10 days | 0.98558 | −0.00007 |
| SGP4 secular rate (`nodedot`) | 0.98552 | −0.00013 |
| SGP4, 60-day fit (NUMBERS H1d) | 0.98554 | −0.00011 |

*[Source: analysis/ch03_j2_rates.py; analysis/00_baseline_check.py.]*

The Cowell runs isolate the $J_4$ contribution as the difference between the two integrations: −0.0023000°/day, against −0.0022990°/day from the closed form, an agreement of 0.04 %. SGP4's secular rate sits 0.00321°/day below the $J_2$ closed form with the Brouwer $a$; $J_4$ accounts for 0.00230 of that, and the rest is the second-order $J_2^2$ term that SGP4 includes and the first-order formula omits. The Cowell $J_2$–$J_4$ rate and the two SGP4 values agree to 6 × 10⁻⁵ °/day, which is the residual of short-period terms in a 10-day fit.

*Interpretation.* The first-order $J_2$ formula, the one in every textbook, overestimates EOSAT-1's node rate by 0.0016 to 0.0031°/day depending on which $a$ is used. That looks small, but it is ten to twenty times larger than the residual the October 2026 ruling achieved, and it corresponds to an LTAN drift of 2.3 to 4.5 minutes per year. An inclination chosen with the first-order formula is wrong by about 0.01–0.02°; Chapter 4 makes the same point from the other side.

*[Source: analysis/ch03_j2_rates.py.]*

Two sensitivities from the same script are used repeatedly later. A 1 km error in $a$ changes EOSAT-1's node rate by −0.000503°/day, or 0.73 minutes of LTAN per year; a 1° error in inclination changes it by 0.133°/day.

### 3.2.3 Tesseral terms and resonance

The terms with $m \geq 1$ depend on longitude as well as latitude. For a LEO satellite they produce oscillations at combinations of the orbital frequency and the Earth's rotation rate, with periods of hours and amplitudes of metres to tens of metres; they average out over a day unless the orbit's ground track repeats. When the satellite completes a whole number of revolutions per day (or per few days), some tesseral terms are sampled at the same longitudes on every pass and their effect accumulates: this is resonance. For LEO it is weak, but a repeat-ground-track mission (Chapter 4) feels it as a slow drift that the station-keeping must absorb. The largest tesseral coefficients are two orders of magnitude smaller than $\bar C_{20}$, and the C2O propagator stand-in does not yet include them; for EOSAT-1's 20 m definitive-orbit requirement a gravity field to degree and order 20 or more is the usual choice in an operational OD system (Chapter 7), and the planned `tools/orbitdyn` is specified to degree 8 at first (`TOOLS.md`).

---

## 3.3 Atmospheric drag

### 3.3.1 Drag acceleration, ballistic coefficient, co-rotating atmosphere

A spacecraft moving through the upper atmosphere at about 7.6 km/s collides with molecules that are, at these altitudes, so sparse that they do not collide with each other near the body (free-molecular flow). The resulting acceleration opposes the velocity relative to the atmosphere:

$$\mathbf f_D = -\frac{1}{2}\rho\,\frac{C_D A}{m}\,v_{rel}\,\mathbf v_{rel} = -\frac{\rho\, v_{rel}}{2B}\mathbf v_{rel}$$

where $\rho$ is the density, $A$ the area projected on the flow, $C_D$ the drag coefficient (about 2.2 for a compact body in free-molecular flow, the value the EOSAT-1 configuration uses) and $B = m/(C_D A)$ the ballistic coefficient. The atmosphere co-rotates with the Earth to a first approximation, so

$$\mathbf v_{rel} = \mathbf v - \boldsymbol\omega_E\times\mathbf r$$

For a circular orbit the along-track component of the atmosphere's velocity is $\omega_E a\cos i$, the same at every latitude. EOSAT-1's retrograde inclination makes it −64 m/s, so the spacecraft meets the atmosphere 0.85 % faster than its orbital speed and the drag force is 1.7 % larger than a non-rotating atmosphere gives. The cross-track component, up to 0.50 km/s over the equator, tilts the drag vector out of the orbit plane and produces a small cross-track force.

EOSAT-1's configuration uses $B$ = 77.9 kg/m², which with $C_D$ = 2.2 and the 12.0 kg dry mass implies $A$ = 0.070 m². Chapter 1 noted that this is smaller than the bus's ram face (0.083 m²) and much smaller than the orbit-mean area with the Sun-tracking wings (about 0.27 m², $B \approx$ 21 kg/m²); Chapter 5 derives the projected area and Chapter 10 its consequences for the budget. This chapter uses the configured value and shows the alternative where it changes a conclusion.

### 3.3.2 Effect on a, e and the along-track position

For a circular orbit drag is purely along-track, $f_S = -\rho v^2/(2B)$, and the Gauss equation gives

$$\frac{da}{dt} = \frac{2}{n}f_S = -\frac{\rho\sqrt{\mu a}}{B}$$

The decay per orbit is $\Delta a = -2\pi\rho a^2/B$, independent of the orbital speed. At the configuration's design density, 6.45 × 10⁻¹³ kg/m³ (`prop.yaml`, a solar-activity case near F10.7 = 150), with $B$ = 77.9 kg/m² and the configuration's radius convention $r = R_E$ + 513 km, EOSAT-1 loses 2.47 m of semi-major axis per orbit, about 37 m per day. The drag acceleration is 2.40 × 10⁻⁷ m/s², and the Δv that would replace the energy lost in a year, $a_D \times$ 1 year, is the 7.56 m/s per year of the Δv budget (NUMBERS H3a).

Drag on an eccentric orbit acts mostly near perigee, where the density is highest. It lowers the apogee faster than the perigee and so circularises the orbit, an effect that matters for the eccentric disposal orbit of Chapter 15 and hardly at all for EOSAT-1's near-circular operational orbit.

The along-track effect is the one that matters for prediction. As the orbit decays the mean motion increases, so the spacecraft runs ahead of an undragged prediction. If $a$ falls linearly at $\dot a$, the mean motion rises at $\dot n = -\tfrac32 (n/a)\dot a$ and the along-track lead grows as

$$\Delta s(t) = \frac{1}{2}a\,\dot n\,t^2 = \frac{3}{2}\,a_D\,t^2$$

with $a_D = \rho v^2/(2B)$. The factor 3/2 surprises people who expect the $\tfrac12 a t^2$ of a body accelerated in a straight line: drag slows the spacecraft locally but speeds it up on average, and the net effect is three times larger than the naive estimate and of the opposite sign. For EOSAT-1 at the design density this gives 2.68 km after one day and 24.1 km after three days, which is why drag uncertainty dominates orbit prediction at this altitude (Chapters 5 and 8).

---

## 3.4 Solar radiation pressure

### 3.4.1 Flat-plate and cannonball models, shadow functions

Sunlight carries momentum. At 1 AU the solar irradiance of 1361 W/m² corresponds to a radiation pressure $P = S/c$ = 4.54 × 10⁻⁶ N/m². A surface that absorbs all the light feels $P$ along the Sun line; one that reflects specularly feels up to $2P$ along its normal. The simplest model, the cannonball, treats the spacecraft as a sphere of cross-section $A$ with a reflectivity coefficient $C_R$ between 1 (absorbing) and 2 (specular mirror):

$$\mathbf f_{SRP} = -\nu\, P\left(\frac{1\ \mathrm{AU}}{d}\right)^2\frac{C_R A}{m}\,\hat{\mathbf s}$$

where $\hat{\mathbf s}$ points from the spacecraft to the Sun, $d$ is the Sun distance and $\nu$ is the shadow function, 1 in sunlight and 0 in umbra. A flat-plate (or "box-wing") model sums the forces on each face and solar array, with separate absorption, specular and diffuse reflection coefficients, and is needed when the spacecraft's attitude makes the effective area vary around the orbit.

EOSAT-1's attitude model uses a cannonball with $A$ = 0.34 m² and $C_R$ = 1.5 (`aocs.yaml`), which gives an acceleration of 1.87 × 10⁻⁷ m/s² at 1 AU on the 12.378 kg spacecraft (12.40 kg with the propulsion module EOSAT-1 carried before December 2026; the difference is 0.2 %), almost identical to the drag acceleration at the design density.

The shadow function needs a shadow model. The cylindrical model, used in this book's propagator and in the eclipse hand checks of the C2O core library, treats the Earth's shadow as a cylinder of radius $R_E$; the conical model distinguishes umbra and penumbra using the angular sizes of the Earth and Sun. For EOSAT-1 the two differ by about ten seconds in eclipse duration (Chapter 4). A propagator that switches SRP on and off abruptly at shadow boundaries gives an integrator trouble; production tools either locate the boundaries as events or use a smooth penumbra function [GMAT-MATH].

### 3.4.2 Eccentricity forcing in Sun-synchronous orbits

For most orbits the SRP force averages to a small net effect over one orbit, because it pushes on one side of the orbit and the other almost equally. The exception is the eccentricity. A force fixed in direction (along the Sun line) and switched off in eclipse produces an orbit-averaged change in the eccentricity vector proportional to the sunlit fraction of the force's component in the orbit plane. In a Sun-synchronous orbit the geometry between the orbit plane and the Sun repeats every day and changes only slowly with the seasons, so this forcing does not average out over days: it accumulates over months and pulls the eccentricity vector with an annual period. For a small spacecraft with a large area-to-mass ratio this can move the eccentricity off the frozen value of Chapter 4 by an amount comparable to the frozen eccentricity itself, which is one reason the EOSAT-1 budget carries an eccentricity-control line. The magnitude is set by the area-to-mass ratio, so the deployed wings matter here as they do for drag; Chapter 10 evaluates the line with the corrected area.

---

## 3.5 Third-body perturbations from the Sun and the Moon

The Sun and the Moon attract the spacecraft and the Earth by slightly different amounts. Only the difference matters for the orbit about the Earth:

$$\mathbf f_{3B} = \mu_b\left(\frac{\mathbf d - \mathbf r}{|\mathbf d - \mathbf r|^3} - \frac{\mathbf d}{d^3}\right)$$

where $\mathbf d$ is the geocentric position of the body and $\mu_b$ its gravitational parameter. For $r \ll d$ the leading term is the tidal acceleration, of magnitude up to $2\mu_b r/d^3$ along the Earth–body line and $\mu_b r/d^3$ perpendicular to it. With $\mu_\odot$ = 1.32712 × 10²⁰ m³/s² and $\mu_{Moon}$ = 4.90280 × 10¹² m³/s², the Moon's tidal effect on a LEO satellite is about twice the Sun's, because $d^3$ is so much smaller.

The propagator computes the Sun's position from the low-precision solar formula in the C2O core library and the Moon's from a short lunar series (six terms in longitude, four in latitude and in parallax). Compared over a month with the built-in ephemeris of the astropy package, the lunar series agrees to 0.51° in direction (including about 0.37° of precession between the two frames) and 670 km in distance, which is more than adequate for a perturbation that is itself a few parts in 10⁷ of the central acceleration.

In LEO the third-body forces produce no secular change in $a$, but they act on the orbit plane over long periods. For most orbits the effect averages over the year. For a Sun-synchronous orbit it does not, because the orbit plane keeps a fixed orientation relative to the Sun. Chapter 4 shows that for EOSAT-1's 10:00 LTAN the result is a steady inclination drift of about −0.05° per year, which through the $J_2$ node rate becomes an LTAN drift that grows with the square of time. SGP4 omits lunar and solar perturbations for orbits with periods under 225 minutes [VALLADO-2006], so the simulator cannot show this effect.

Figure 3.2 shows both long-term effects over EOSAT-1's first month. With $J_2$ alone the node runs ahead of the mean Sun by 0.067° in 30 days, the overestimate that the $J_4$ term of Worked example 3.1 removes; with $J_2$–$J_4$ the node stays within 0.002° of the Sun. The inclination is constant under the zonal terms and falls by about 0.004° in the month once the Sun and the Moon are added, with the Moon's fortnightly term superimposed.

![Figure 3.2](figures/out/fig_s5_03_2_drifts.png)

**Figure 3.2** — EOSAT-1's ascending node relative to the mean Sun (top) and inclination change (bottom) over 30 days from T-0, from Cowell integration of the SGP4 state at T-0 with three force models: $J_2$ only; $J_2$–$J_4$; and $J_2$–$J_4$ with drag, SRP, Sun and Moon. Orbit-averaged osculating elements. In the lower panel the $J_2$-only and $J_2$–$J_4$ curves coincide.

*[Source: analysis/ch03_forces.py; figures/scripts/fig_s5_03_2_drifts.py.]*

---

## 3.6 The magnitude ladder for EOSAT-1 and choosing a force model

**Worked example 3.2 — The perturbing accelerations on EOSAT-1.**
*Inputs.* SGP4 states over one orbit from T-0 at 20 s steps; $J_2$–$J_4$ (EGM96); drag at the design density 6.45 × 10⁻¹³ kg/m³ with $B$ = 77.9 kg/m² (`prop.yaml`); SRP cannonball with $A$ = 0.34 m², $C_R$ = 1.5 (`aocs.yaml`), $m$ = 12.40 kg; Sun and Moon positions at the epoch dates.

*Method.* Evaluate each acceleration at each state and take the maximum and RMS over the orbit. Check each against its leading-order closed form.

*Result.* Table 3.2.

**Table 3.2** — Accelerations on EOSAT-1 over one orbit from T-0.

| Term | Maximum (m/s²) | RMS (m/s²) | Closed-form check (m/s²) |
|---|---|---|---|
| Central gravity | 8.46 | 8.44 | $\mu/a^2$ = 8.44 |
| $J_2$ | 2.33 × 10⁻² | 1.60 × 10⁻² | 1.18 × 10⁻² (equator), 2.36 × 10⁻² (pole) |
| $J_3$ | 6.67 × 10⁻⁵ | 4.12 × 10⁻⁵ | |
| $J_4$ | 4.86 × 10⁻⁵ | 2.78 × 10⁻⁵ | |
| Moon (tidal) | 8.15 × 10⁻⁷ | 6.75 × 10⁻⁷ | $2\mu r/d^3$ = 1.03 × 10⁻⁶ at $d$ = 402 706 km |
| Sun (tidal) | 4.73 × 10⁻⁷ | 3.83 × 10⁻⁷ | $2\mu r/d^3$ = 5.26 × 10⁻⁷ |
| Drag, design case, $B$ = 77.9 kg/m² | | | 2.40 × 10⁻⁷ |
| Drag, design case, $B$ = 21 kg/m² | | | 8.88 × 10⁻⁷ |
| SRP, sunlit | 1.83 × 10⁻⁷ | 1.46 × 10⁻⁷ | 1.87 × 10⁻⁷ at 1 AU |

*[Source: analysis/ch03_magnitude_ladder.py.]*

*Check.* Each maximum lies at or below its closed-form bound: the $J_2$ maximum is within 1.2 % of the polar value (the orbit reaches 82.6° latitude, not 90°), the third-body maxima are below the tidal bound because the Earth–body line is not in the orbit plane, and the SRP maximum is 2 % below the 1 AU value because the Earth is 1.012 AU from the Sun in August.

*Interpretation.* $J_2$ is 2.8 × 10⁻³ of the central attraction and five orders of magnitude larger than the non-gravitational forces. $J_3$ and $J_4$ are next, at a few times 10⁻⁵. Below them, four forces sit within a factor of five of each other: the Moon, the Sun, drag and SRP. With the configured ballistic coefficient drag is the smallest of the four at the design density; with the geometry-based coefficient it is the largest. That ordering changes with solar activity and with altitude (Figure 3.3).

*[Source: analysis/ch03_magnitude_ladder.py.]*

![Figure 3.3](figures/out/fig_s5_03_3_ladder.png)

**Figure 3.3** — Perturbing accelerations on EOSAT-1's area-to-mass ratios against altitude, 300–1500 km. Drag is shown as a band between NRLMSIS 2.1 global-mean densities at F10.7 = 70 and 200 for the configured $B$ = 77.9 kg/m², with a dashed line for $B$ = 21 kg/m² at F10.7 = 140. With the configured ballistic coefficient, drag exceeds SRP below 415 km even at F10.7 = 70 and above it only below 569 km at F10.7 = 200; at 800 km and F10.7 = 140 it has fallen to 4 × 10⁻⁹ m/s².

*[Source: analysis/ch03_forces.py, analysis/ch03_density.py (pymsis [PYMSIS], NRLMSIS 2.1 [MSIS-2.1]); figures/scripts/fig_s5_03_3_ladder.py.]*

Acceleration alone does not decide a force model. What matters is the position error each force produces over the time that matters for the product, and that depends on how the force acts on the elements. A force that changes the energy (drag) produces an along-track error growing as $t^2$; a periodic force (SRP on a near-circular orbit, the Moon's monthly term) produces errors that oscillate. Worked example 3.3 measures these errors directly.

**Worked example 3.3 — Position error from each omitted force.**
*Inputs.* The SGP4 state at T-0. Reference force model: $J_2$–$J_4$, drag (design density 6.45 × 10⁻¹³ kg/m³ applied at the orbit's mean radius, scale height 64.7 km from the NRLMSIS 2.1 global mean at F10.7 = 140 between 480 and 540 km, co-rotating atmosphere, $B$ = 77.9 kg/m²), cannonball SRP with cylindrical shadow, Sun and Moon.

*Method.* Propagate the reference model and seven variants, each omitting one term, for three days with the Cowell propagator; take the difference from the reference in RSW components.

*Result.* Table 3.3.

**Table 3.3** — Position error from omitting one force, EOSAT-1 from T-0 (radial, along-track, cross-track and total, metres).

| Omitted term | 1 day: R / S / W | 1 day total | 3 days total |
|---|---|---|---|
| $J_2$ | −10 619 / −476 600 / 21 536 | 477 204 | 1 453 912 |
| $J_4$ | 6 / −1 517 / −33 | 1 518 | 4 657 |
| $J_3$ | −46 / 880 / 1 | 882 | 2 718 |
| Drag | 34 / −2 659 / 1 | 2 659 | 23 852 |
| SRP | 12 / 31 / −2 | 33 | 52 |
| Sun | 0 / −27 / 13 | 30 | 87 |
| Moon | −1 / −8 / −17 | 19 | 41 |

*[Source: analysis/ch03_force_model_errors.py.]*

*Check.* The along-track error from omitting drag after one day, 2659 m, agrees within 0.8 % with the closed form $\tfrac32 a_D t^2$ = 2681 m of §3.3.2 (the numerical model also includes the 1.7 % co-rotation increase and the variation of density with the osculating radius, which the closed form ignores), and its growth between one and three days (a factor of 9.0 against 9 for a pure $t^2$ law) confirms the quadratic behaviour. Omitting $J_2$ altogether produces an error of 477 km in a day, which is the reason no LEO propagator omits it.

*Interpretation.* Drag dominates the error budget of everything except the zonal harmonics, and its error grows fastest. SRP, Sun and Moon each contribute tens of metres in a day and stay below 100 m over three days. For EOSAT-1's proposed definitive-orbit requirement of 20 m, all of them must be modelled; for a 24-hour prediction to 1 km along-track, drag and the zonal harmonics are essential and the others are marginal; for pass prediction to a few kilometres, SGP4 suffices. The along-track error from a 20 % density error is 532 m after a day and 4.8 km after three, against omitted SRP at 33 m and 52 m: the force model cannot do better than the density model allows.

*[Source: analysis/ch03_force_model_errors.py.]*

The method generalises into a procedure for choosing a force model:

1. State the accuracy requirement and the time span over which it applies (definitive over a fit span, predictive at a horizon).
2. For each candidate force, compute the error from omitting it over that span, by a run like Worked example 3.3 or from published sensitivity studies for a similar orbit.
3. Include every force whose omission error exceeds about a tenth of the requirement, so that the sum of omitted errors stays well inside it.
4. For each included force, ask whether its parameters are known well enough (density, area, reflectivity). If not, estimate them in the orbit determination (Chapter 7) or carry their uncertainty into the covariance (Chapter 8).

Applied to EOSAT-1, the procedure gives a tiered answer. Pass and eclipse prediction for operations at the kilometre level: SGP4 from a TLE refreshed every few days. Definitive orbit to 20 m from GPS: a numerical model with a gravity field of at least degree 20, drag with an estimated drag coefficient, SRP, Sun and Moon. Prediction to 1 km at 24 h for screening: the same model, with the realism of the prediction set by the density forecast (Chapter 8).

---

## Verification note

Each result in this chapter is verified by analysis through an independent route: the $J_2$ and $J_4$ node rates by closed form, Cowell integration and SGP4; the acceleration magnitudes by closed-form bounds; the drag along-track error by the $\tfrac32 a_D t^2$ law. The propagator itself is verified by the two-body conservation test of Chapter 2. A flight project would add a cross-check of the Cowell propagator against GMAT with the same force model [GMAT-SW], as the validation plan of `tools/orbitdyn` requires (agreement within 1 m over a day without drag), and would verify in flight by comparing predictions with GPS-derived definitive orbits.

## Summary

The Gauss variational equations translate any perturbing acceleration into element rates: along-track forces change the energy and the eccentricity, cross-track forces the plane, with the inclination most sensitive at the nodes and the node at the poles. Averaging the $J_2$ potential gives steady rates of the node, perigee and mean anomaly; for EOSAT-1 the first-order node rate is 0.98720°/day with the Keplerian $a$ and 0.98873°/day with the Brouwer $a$, while SGP4, which adds $J_4$ (−0.00230°/day) and $J_2^2$ terms, gives 0.98552°/day, confirmed by Cowell integration to 6 × 10⁻⁵ °/day. At 513 km, $J_2$ produces 1.6 × 10⁻² m/s² (RMS), $J_3$ and $J_4$ a few times 10⁻⁵, and the Moon, Sun, drag and SRP between 1.8 and 8 × 10⁻⁷ m/s². Omitting drag costs 2.7 km along-track in a day and 24 km in three; SRP, Sun and Moon each cost tens of metres. Drag and its density uncertainty set the limit on EOSAT-1's orbit prediction.

## Problems

**3.1** Use the Gauss equation for $\Omega$ with the $J_2$ cross-track acceleration to show that the orbit-averaged node rate of a circular orbit is $-\tfrac32 nJ_2(R_E/a)^2\cos i$. Evaluate it for a 600 km circular orbit at 97.0° with $a = R_E + 600$ km.

**3.2** Find the critical inclinations at which the $J_2$ perigee rate vanishes.

**3.3** Find the decay of semi-major axis per orbit for EOSAT-1 at the design density with $B$ = 77.9 kg/m², using $r = R_E$ + 513 km, by the Gauss equation and by $\Delta a = -2\pi\rho a^2/B$.

**3.4** Using NRLMSIS 2.1 global-mean densities at F10.7 = 140, find the altitude below which drag exceeds SRP for EOSAT-1 ($B$ = 77.9 kg/m², $C_R A/m$ = 1.5 × 0.34/12.4 m²/kg). Repeat for the same spacecraft carrying the 2.0 m² what-if drag sail of [EXTENSION X7] (total mass 12.65 kg, sail facing both flow and Sun).

**3.5** Compute the frozen eccentricity of EOSAT-1 from $e_f = -(J_3/2J_2)(R_E/a)\sin i$.

**3.6** Choose a force model for EOSAT-1 for each of: (a) pass prediction good to 5 km over 3 days; (b) a 24 h predicted ephemeris good to 1 km along-track; (c) a definitive orbit good to 20 m over a 1-day fit span. Justify each with Table 3.3.

**3.7** By how much does a 20 % error in density change EOSAT-1's predicted along-track position after one and three days?

**3.8** What node-rate error, and what LTAN drift per year, does a 1 km error in EOSAT-1's semi-major axis produce?

## Answers

**3.1** $f_W$ from $J_2$ is $-3J_2\mu R_E^2 \sin i\cos i\sin u/r^4$; substituting in the Gauss equation and averaging $\sin^2 u$ over the orbit gives the formula. For 600 km, 97.0°: 0.8865°/day.

**3.2** 63.43° and 116.57°.

**3.3** −2.47 m per orbit by both routes (they are the same equation for a circular orbit).

**3.4** 505 km for EOSAT-1 (drag exceeds SRP below this height at F10.7 = 140); 600 km with the sail.

**3.5** $e_f$ = 0.001077.

**3.6** (a) SGP4 from a recent TLE: its errors are dominated by drag and are kilometres in three days. (b) Numerical model with $J_2$–$J_4$ (at least), drag with a current density forecast and fitted ballistic coefficient; SRP, Sun and Moon add 20–30 m each in a day and should be included for margin. (c) All forces of Table 3.3 plus a gravity field to degree 20 or more and an estimated drag coefficient, since each omitted term exceeds 2 m (a tenth of the requirement).

**3.7** 532 m after one day, 4.77 km after three days (linear in the density error).

**3.8** −0.000503°/day per km; −0.73 min of LTAN per year per km (a higher orbit drifts towards earlier LTAN).

*[Source for all answers: analysis/ch03_problems.py, ch03_j2_rates.py, ch03_force_model_errors.py, ch04_frozen.py.]*

## References

[GMAT-MATH] Hughes, S., *General Mission Analysis Tool (GMAT) Mathematical Specifications*, NASA GSFC, 2007.
[GMAT-SW] NASA, *General Mission Analysis Tool (GMAT)*, open-source software, Apache-2.0, repository nasa/GMAT.
[MSIS-2.1] Emmert, J. T., Jones, M., Siskind, D. E., et al., "NRLMSIS 2.1: An empirical model of nitric oxide incorporated into MSIS", *J. Geophys. Res.: Space Physics* 127, e2022JA030896, 2022.
[PYMSIS] Lucas, G. et al. (SWxTREC), *pymsis*, Python interface to NRLMSIS 2.1, 2.0 and NRLMSISE-00.
[VALLADO-2006] Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, 2006.

Further reading (closed): Montenbruck and Gill, *Satellite Orbits*; Vallado, *Fundamentals of Astrodynamics and Applications*; Curtis, *Orbital Mechanics for Engineering Students*.

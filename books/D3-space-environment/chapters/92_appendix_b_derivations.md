# Appendix B — Derivations

The chapters quote these results and use them in their scripts. Each derivation is short and states its assumptions; each ends with the limiting case or check that the corresponding script applies.

## B.1 The dipole field

The scalar potential of a magnetic dipole of moment $\mathbf M$ at the origin is $V = \mu_0\,\mathbf M\cdot\mathbf r/(4\pi r^3)$, and $\mathbf B = -\nabla V$. With the dipole along $-\hat z$ (Earth's moment points roughly to geographic south) and $B_0 = \mu_0 M/(4\pi a^3)$, the components in spherical coordinates are

$$B_r = -2B_0\left(\frac{a}{r}\right)^3\cos\theta, \qquad B_\theta = -B_0\left(\frac{a}{r}\right)^3\sin\theta$$

so the magnitude is

$$\lvert B\rvert = B_0\left(\frac{a}{r}\right)^3\sqrt{1 + 3\cos^2\theta}$$

At the magnetic equator ($\theta$ = 90°) the field is horizontal and northward with magnitude $B_0(a/r)^3$; at the poles it is vertical with twice that magnitude. In IGRF notation $B_0 = \sqrt{(g_1^0)^2 + (g_1^1)^2 + (h_1^1)^2}$, and the north geomagnetic pole lies at colatitude $\arccos(-g_1^0/B_0)$ and longitude $\arctan2(-h_1^1, -g_1^1)$. **Check:** the IGRF-14 degree-1 synthesis reproduces the pole/equator ratio of exactly 2 (Chapter 13, C13.4). In the vector form used by the simulator, $\mathbf B = B_0(a/r)^3[3(\hat{\mathbf m}\cdot\hat{\mathbf r})\hat{\mathbf r} - \hat{\mathbf m}]$, the unit vector $\hat{\mathbf m}$ must point along the moment, towards the southern geomagnetic pole, for Earth's polarity (Chapter 13, §13.2.3).

## B.2 Field-line equation and McIlwain L

A dipole field line satisfies $dr/(r\,d\theta) = B_r/B_\theta = 2\cot\theta$, which integrates to

$$r = L\,a\sin^2\theta = L\,a\cos^2\lambda$$

with $\lambda$ the magnetic latitude and $L$ the equatorial crossing distance in units of $a$. A trapped particle's guiding centre stays on a shell of constant second adiabatic invariant, and McIlwain defined $L$ in a real field as the equatorial distance of the dipole shell with the same invariant and mirror field. In a pure dipole the invariant latitude $\Lambda$ satisfies $\cos^2\Lambda = 1/L$. Chapter 2 computes $L$ with IRBEM, which integrates the invariant in IGRF; the dipole relation is the check at high latitude.

## B.3 Størmer vertical cutoff

A particle of charge $Ze$ and momentum $p$ has rigidity $R = pc/(Ze)$. In a dipole field the canonical angular momentum about the dipole axis is conserved, and the boundary between allowed and forbidden trajectories from infinity gives the Størmer cutoff. For vertical arrival at radius $r$ and magnetic latitude $\lambda$,

$$R_c = \frac{\mu_0 M c}{16\pi r^2}\cos^4\lambda = C\left(\frac{a}{r}\right)^2\cos^4\lambda, \qquad C = \frac{\mu_0 M c}{16\pi a^2}$$

With the IGRF-14 moment for 2026, $M$ = 7.683 × 10²² A·m², $C$ = 14.19 GV (Appendix A; `analysis/ch91_constants.py` reproduces the Chapter 4 value independently). **Limiting cases:** $R_c \to 0$ at the magnetic poles, so all particles arrive there; on the equator at the surface $R_c = C$. Substituting $\cos^2\lambda = 1/L$ at $r \approx a$ gives the familiar $R_c \approx C/L^2$.

## B.4 Dose–depth geometry: slab and sphere

Let $K(x)$ be the dose per unit omnidirectional fluence at the end of a straight path of areal density $x$ through the shield, and let the incident flux be isotropic with intensity $I$ per steradian. Dose at a point is proportional to the fluence (track length per unit volume) through it, which differs from the flux crossing a plane, so each direction contributes $I\,K(\mathrm{path})\,d\Omega$.

At the centre of a **solid sphere** of radius $t$ every path has length $t$:

$$D_\mathrm{sph}(t) = 4\pi I\,K(t)$$

At depth $t$ in a **semi-infinite slab** irradiated from one side, particles arrive from the outer hemisphere with path $t/\mu$, $\mu = \cos\theta$:

$$D_\mathrm{semi}(t) = 2\pi I\int_0^1 K\!\left(\frac{t}{\mu}\right)d\mu = 2\pi I\,t\int_t^\infty \frac{K(s)}{s^2}\,ds$$

Differentiating with respect to $t$,

$$\frac{dD_\mathrm{semi}}{dt} = \frac{D_\mathrm{semi}}{t} - \frac{2\pi I\,K(t)}{t}$$

and eliminating $K$ gives the conversion used by SHIELDOSE-type codes:

$$D_\mathrm{sph}(t) = 2\left[D_\mathrm{semi}(t) - t\frac{dD_\mathrm{semi}}{dt}\right]$$

The centre of a thin **finite slab** irradiated from both faces receives approximately $2D_\mathrm{semi}(t)$, neglecting particles that cross the whole slab. Since $D_\mathrm{semi}$ decreases with depth, $D_\mathrm{sph} > 2D_\mathrm{semi}$: the sphere is the most conservative geometry for a given wall, which is why Chapter 6 uses the solid-sphere dose at the minimum wall thickness as an upper bound on the sector result.

**Sector analysis.** For a point inside an arbitrary shield, divide the sphere of directions into sectors of solid angle $\Delta\Omega_i$ and areal density $x_i$ along each ray:

$$D = \sum_i \frac{\Delta\Omega_i}{4\pi}D_\mathrm{sph}(x_i)$$

**Check:** with every $x_i = t$ the sum returns $D_\mathrm{sph}(t)$.

## B.5 RPP integral-chord SEU rate

Model the sensitive volume as a rectangular parallelepiped (RPP) of surface area $S$, with an upset whenever the charge deposited along a chord of length $s$ exceeds the critical charge $Q_c$. In silicon, charge deposited is $Q = k\,L\,s$ with $k$ = 0.01037 pC µm⁻¹ per MeV·cm²/mg (Appendix A), so a chord of length $s$ needs LET at least $L_c(s) = Q_c/(k s)$. An isotropic flux crossing a convex body of surface $S$ makes $S\Phi/4$ crossings per unit time, where $\Phi$ is the omnidirectional flux, and the chords of those crossings follow the body's chord-length distribution $f(s)$ (Cauchy's theorem gives the mean chord $4V/S$). The upset rate is therefore

$$R = \frac{S}{4}\int_{s_\mathrm{min}}^{s_\mathrm{max}} f(s)\,F\!\left(L_c(s)\right)ds$$

with $F(L)$ the integral omnidirectional LET flux. This is the integral-chord form of ECSS-E-ST-10-12 clause 9 [ECSS-E-ST-10-12]. In practice $Q_c$ and the RPP dimensions come from the Weibull fit (B.6): the onset LET $L_0$ times the RPP depth gives $Q_c$, and the saturated cross-section gives the lateral area. **Limiting case:** for a step cross-section (a single critical LET and fixed chord) the integral reduces to the product of the saturated cross-section and the flux above threshold, which `analysis/ch07_see_rate.py` checks.

## B.6 Weibull cross-section fit

Heavy-ion test data are fitted with

$$\sigma(L) = \sigma_\mathrm{sat}\left\{1 - \exp\left[-\left(\frac{L - L_0}{W}\right)^s\right]\right\}, \quad L > L_0$$

and $\sigma = 0$ below $L_0$. The four parameters are the saturated cross-section, the onset LET, a width and a shape. Because the data span decades in $\sigma$, the fit minimises the squared differences of $\ln\sigma$, which stops the largest cross-sections dominating, and $L_0$ is bounded below the lowest LET at which upsets were seen. Proton data are fitted with the same form in energy (onset energy $E_0$) or with a Bendel function. **Checks:** a fit to synthetic data generated from known parameters must recover them within the scatter imposed (Chapter 7).

## B.7 Atomic-oxygen flux with thermal spread

In the spacecraft frame the atmosphere is a drifting Maxwellian with drift speed $V$ (the ram speed) and most-probable thermal speed $v_\mathrm{th} = \sqrt{2k_BT/m}$. The number flux onto a flat surface whose outward normal makes angle $\theta$ with the ram direction is

$$\Phi = n\left[\frac{v_\mathrm{th}}{2\sqrt\pi}e^{-S^2\cos^2\theta} + \frac{V\cos\theta}{2}\left(1 + \mathrm{erf}(S\cos\theta)\right)\right], \qquad S = \frac{V}{v_\mathrm{th}}$$

**Limiting cases:** for $S \to \infty$ the flux tends to $nV\cos\theta$ for ram-facing surfaces and to zero for wake-facing ones; for $V \to 0$ it tends to the thermal effusion flux $n v_\mathrm{th}/(2\sqrt\pi) = n\bar c/4$. For atomic oxygen at the 7.685 km/s ram speed, $S$ lies between about 6.6 and 9.0 for thermospheric temperatures of 1 300 to 700 K, so the thermal term matters only for surfaces nearly parallel to the flow and in the wake (Chapter 10).

## B.8 Decay of a circular orbit and along-track error

Gauss's equation for the semi-major axis under a tangential acceleration $a_T$ is $\dot a = 2a^2va_T/\mu$. With $a_T = -\rho v^2/(2B)$ and $v^2 = \mu/a$:

$$\dot a = -\frac{\rho\sqrt{\mu a}}{B}$$

For an exponential atmosphere with scale height $H$ and nearly constant $a$, $dh/dt = -(\rho_0\sqrt{\mu a}/B)e^{-(h-h_0)/H}$ integrates to $e^{(h_0-h)/H} - 1 = (\rho_0\sqrt{\mu a}/(HB))\,t$, so the time to fall many scale heights is $\tau \approx HB/(\rho_0\sqrt{\mu a})$.

**Along-track error.** An unmodelled constant density excess $\delta\rho$ adds $\delta\dot a = \sqrt{\mu a}\,\delta\rho/B$. Since $n = \sqrt{\mu/a^3}$, $\delta n = -\tfrac32(n/a)\delta a$ with $\delta a = \delta\dot a\,t$, and the along-track angle error is $\delta\lambda = \int_0^t\delta n\,dt' = -\tfrac34(n/a)\delta\dot a\,t^2$. The distance error is

$$\delta s = a\lvert\delta\lambda\rvert = \frac34\,n\,\delta\dot a\,t^2$$

**Check:** dimensions s⁻¹ × m s⁻¹ × s² = m; a numerical double integration agrees (Chapter 14).

**Drag make-up.** For a circular orbit held at constant altitude the thrust must equal drag, so the velocity increment per unit time equals $a_D$, and $\Delta V$ per year is $a_D$ times the year in seconds.

## B.9 Orbit-averaged decay of an eccentric orbit

With only tangential drag, Gauss's equations give $\dot a = 2a^2va_T/\mu$ and $\dot e = 2(e + \cos\nu)a_T/v$. The secular rates are their averages over one orbit in time, i.e. over mean anomaly $M$. Using $dM = (1 - e\cos E)\,dE$,

$$\langle\dot a\rangle = \frac{1}{2\pi}\int_0^{2\pi}\frac{2a^2v}{\mu}a_T(1 - e\cos E)\,dE, \qquad \langle\dot e\rangle = \frac{1}{2\pi}\int_0^{2\pi}\frac{2(e+\cos\nu)}{v}a_T(1 - e\cos E)\,dE$$

with $r = a(1 - e\cos E)$, $v^2 = \mu(2/r - 1/a)$, $\cos\nu = (\cos E - e)/(1 - e\cos E)$ and $a_T = -\rho(r)v^2/(2B)$. Because $\rho$ falls steeply with height, the integrand is concentrated near perigee ($E \approx 0$, $\cos\nu \approx 1$), where both rates are negative: the apogee falls while the perigee stays nearly fixed, until the orbit is circular. **Check:** at $e$ = 0 the averages reduce to the circular result of B.8 (Chapter 14: 4.951 against 4.955 years).

## B.10 Poisson impact risk and the ballistic limit

If impacts above a damage threshold occur independently at a constant mean rate $\lambda = \sum_k F_kA_k$, the number in time $T$ is Poisson with mean $N = \lambda T$, and

$$P(\mathrm{no\ event}) = e^{-N}, \qquad P(\geq 1) = 1 - e^{-N} \approx N\ \ (N \ll 1)$$

For a directional stream of flux $F_\perp$ per unit normal area, a plate at angle $\alpha$ collects $F_\perp A\cos\alpha$. A randomly tumbling one-sided plate has mean projected area $A/4$ (Cauchy), so a flux quoted on a tumbling plate converts to stream-normal flux by a factor of 4.

The Cour-Palais single-wall equation (Chapter 15) gives a penetration depth $P_\infty \propto d^{19/18}(V\cos\theta)^{2/3}$, and perforation of a plate of thickness $t$ requires $t < 1.8P_\infty$. Setting $t = kP_\infty$ and solving for $d$ gives the critical diameter

$$d_c = \left[\frac{t}{k\cdot 5.24\,\mathrm{BHN}^{-1/4}(\rho_p/\rho_t)^\beta(V\cos\theta/C_t)^{2/3}}\right]^{18/19}$$

If the cumulative flux follows $F(>d) \propto d^{-q}$, the number of perforations scales as $t^{-18q/19}$; with $q \approx 2.5$, about $t^{-2.4}$.

## B.11 EDAC double errors with periodic scrubbing

Let a memory of $W$ words be upset at a total rate $\lambda$, uniformly over words, and let a scrub restore every word every $T$. A single-error-correcting code fails when two upsets hit the same word within one interval. In one interval a given word receives a Poisson number of upsets with mean $\mu_w = \lambda T/W$, and the probability of two or more is $1 - e^{-\mu_w}(1 + \mu_w) \approx \mu_w^2/2$. Over $W$ words and $Y/T$ intervals per year,

$$N_\mathrm{uncorrectable}\ \mathrm{per\ year} \approx W\frac{Y}{T}\frac{1}{2}\left(\frac{\lambda T}{W}\right)^2 = \frac{\lambda^2TY}{2W}$$

The result is linear in the scrub interval and quadratic in the upset rate, so the rate estimate (Chapter 7) matters more than the scrub period. **Check:** a Monte Carlo of upsets into words agrees within its statistics (NUMBERS.md H5, Chapter 7).

# Appendix B — Derivations

The chapters state and use these results; this appendix derives them in one place, in the order a reader meets them. Each derivation ends with the check the chapters apply to it.

## B.1 Gauss's variational equations

Write a perturbing acceleration in the RSW frame as $\mathbf f = R\,\hat{\mathbf R} + S\,\hat{\mathbf S} + W\,\hat{\mathbf W}$. The osculating elements change because $\mathbf f$ changes the specific energy $\varepsilon = -\mu/(2a)$, the angular momentum vector $\mathbf h = \mathbf r \times \mathbf v$ and the eccentricity vector.

**Semi-major axis.** The rate of change of energy is the power per unit mass, $\dot\varepsilon = \mathbf v \cdot \mathbf f$. In RSW, $\mathbf v = \dot r\,\hat{\mathbf R} + (h/r)\,\hat{\mathbf S}$ with $\dot r = (\mu/h)\, e \sin\nu$. Since $\dot\varepsilon = \mu \dot a/(2a^2)$,

$$\frac{da}{dt} = \frac{2a^2}{h}\left( e \sin\nu\, R + \frac{p}{r}\, S \right), \qquad p = a(1-e^2) = \frac{h^2}{\mu}$$

**Angular momentum and the orbit plane.** The torque per unit mass is $\mathbf r \times \mathbf f = r\,\hat{\mathbf R} \times (S\hat{\mathbf S} + W\hat{\mathbf W}) = rS\,\hat{\mathbf W} - rW\,\hat{\mathbf S}$. The first term changes $h = |\mathbf h|$: $\dot h = rS$. The second tilts $\mathbf h$ about the line through the spacecraft, which, resolved onto the node line and its normal in the orbit plane, gives

$$\frac{di}{dt} = \frac{r \cos u}{h}\, W, \qquad \frac{d\Omega}{dt} = \frac{r \sin u}{h \sin i}\, W$$

with $u = \omega + \nu$ the argument of latitude.

**Eccentricity.** From $p = h^2/\mu$ and $e^2 = 1 - p/a$, differentiating and substituting $\dot h$ and $\dot a$,

$$\frac{de}{dt} = \frac{1}{h}\left[ p \sin\nu\, R + \big( (p + r)\cos\nu + r e \big) S \right]$$

The argument of perigee and the anomaly follow similarly; Chapter 3 lists them.

*Check.* For $\mathbf f$ along the velocity of a circular orbit ($e = 0$, $R = 0$, $S = f$), $\dot a = 2a^2 f/h = 2 f\sqrt{a^3/\mu}$, which is the rate used for the low-thrust spiral (B.6) and for drag decay (Chapter 5).

## B.2 Secular J₂ rates

The $J_2$ term of the geopotential is

$$U_2 = -\frac{\mu J_2 R_E^2}{2 r^3}\left(3 \sin^2\phi - 1\right), \qquad \sin\phi = \sin i \sin u$$

Averaging over one orbit with $\langle a^3/r^3 \rangle = (1 - e^2)^{-3/2}$ and $\langle \sin^2 u \rangle = 1/2$ gives the secular disturbing function

$$\bar R = \frac{n^2 J_2 R_E^2}{4 (1-e^2)^{3/2}}\left(2 - 3\sin^2 i\right)$$

This is the orbit average of $U_2$, written in the convention in which the perturbing acceleration is $+\nabla U_2$ (the bracket uses $\langle \sin^2\phi \rangle = \tfrac12 \sin^2 i$ and $\mu/a^3 = n^2$). Lagrange's planetary equations give the element rates from the partial derivatives of $\bar R$. For the node,

$$\dot\Omega = \frac{1}{n a^2 \sqrt{1-e^2}\,\sin i}\,\frac{\partial \bar R}{\partial i}, \qquad \frac{\partial \bar R}{\partial i} = -\frac{3 n^2 J_2 R_E^2}{2 (1-e^2)^{3/2}} \sin i \cos i$$

and substituting, with $a^2 (1-e^2)^2 = p^2$, gives the first of the three results below. The equations for $\omega$ and $M$ use $\partial \bar R/\partial e$ and $\partial \bar R/\partial a$ in the same way:

$$\dot\Omega = -\frac{3}{2}\, n J_2 \left(\frac{R_E}{p}\right)^2 \cos i$$

$$\dot\omega = \frac{3}{4}\, n J_2 \left(\frac{R_E}{p}\right)^2 \left(5\cos^2 i - 1\right)$$

$$\dot M - n = \frac{3}{4}\, n J_2 \left(\frac{R_E}{p}\right)^2 \sqrt{1 - e^2}\left(3\cos^2 i - 1\right)$$

$a$, $e$ and $i$ have no secular change at first order. Setting $\dot\Omega$ equal to the Sun's mean motion, 0.98565°/day, gives the Sun-synchronous condition of Chapter 4.

*Check.* For EOSAT-1 with the Keplerian $a$ the node rate is 0.98720°/day and with the Brouwer $a$ 0.98873°/day; a Cowell integration with $J_2$ only gives 0.98788°/day, between the two, and the full SGP4 rate of 0.98552°/day differs by the $J_4$ term (−0.00230°/day, closed form agreeing with Cowell to 0.04 %) and the $J_2^2$ remainder (Chapter 3).

## B.3 Clohessy–Wiltshire equations and the 3Δv·t rule

Linearise the motion of a spacecraft about a reference point on a circular orbit of mean motion $n$, in the local frame with $x$ radial, $y$ along-track and $z$ cross-track. Expanding the gravity gradient to first order and adding the Coriolis and centrifugal terms of the rotating frame gives

$$\ddot x - 2n\dot y - 3n^2 x = 0, \qquad \ddot y + 2n\dot x = 0, \qquad \ddot z + n^2 z = 0$$

For an impulsive along-track velocity change $\Delta v$ at $t = 0$ from the reference ($x = y = 0$, $\dot x = 0$, $\dot y = \Delta v$), the solution is

$$x(t) = \frac{2\Delta v}{n}\left(1 - \cos nt\right), \qquad y(t) = \frac{4\Delta v}{n}\sin nt - 3\Delta v\, t$$

The radial offset oscillates between zero and $4\Delta v/n$, reaching its maximum half an orbit after the burn, and the along-track displacement has a secular part $-3\Delta v\,t$. At whole orbits ($nt = 2\pi k$) the oscillating part vanishes and the along-track separation from the unmanoeuvred position is exactly $3\Delta v\,t$: a prograde burn raises the orbit, lengthens the period and leaves the spacecraft behind.

*Check.* For EOSAT-1, 500 m one orbit (5669 s) after the burn needs $\Delta v$ = 500/(3 × 5669) = 29.4 mm/s; a two-body integration gives 500.008 m (0.002 %), and with $J_2$ 498.17 m (Chapter 11, NUMBERS H6a). Half an orbit after the burn the integrated radial offset is 106.10 m against $4\Delta v/n$ = 106.10 m.

## B.4 The two-dimensional probability of collision

At the time of closest approach, under the short-encounter assumption (relative motion rectilinear through the encounter, covariances constant), project the relative position and the combined covariance $\mathbf C = \mathbf C_1 + \mathbf C_2$ onto the plane normal to the relative velocity. In that plane the miss vector is $\boldsymbol\mu$ and the combined 2×2 covariance $\mathbf C_p$. The probability of collision is the probability mass of the bivariate Gaussian within the circle of the combined hard-body radius $R$ centred on the origin:

$$P_c = \frac{1}{2\pi\sqrt{\det \mathbf C_p}} \iint_{|\boldsymbol\xi| \le R} \exp\left[-\frac12 (\boldsymbol\xi - \boldsymbol\mu)^{\mathsf T} \mathbf C_p^{-1} (\boldsymbol\xi - \boldsymbol\mu)\right] d^2\xi$$

For a small $R$ compared with the covariance, the integrand is nearly constant over the disc and

$$P_c \approx \frac{R^2}{2\sqrt{\det \mathbf C_p}}\exp\left(-\frac12\,\boldsymbol\mu^{\mathsf T}\mathbf C_p^{-1}\boldsymbol\mu\right)$$

For an isotropic covariance $\sigma^2 \mathbf I$ and miss distance $d$, the exact integral reduces to a series in Bessel functions (the Rice distribution), which Chapter 11 uses as a benchmark.

*Check.* For the synthetic CDM of Chapter 11, quadrature gives $2.446 \times 10^{-4}$, the small-HBR form $2.447 \times 10^{-4}$, and a Monte Carlo run $2.46 \times 10^{-4} \pm 0.08 \times 10^{-4}$; the isotropic quadrature reproduces the series to ten significant figures.

## B.5 Blowdown relations

A tank of volume $V_t$ holds propellant of density $\rho$ and mass $m_p$, and a gas in the ullage $V_u = V_t - m_p/\rho$. For an isothermal gas, $P V_u$ is constant:

$$P(m_p) = \frac{P_0 V_{u,0}}{V_t - m_p/\rho}, \qquad P_{end} = \frac{P_0 V_{u,0}}{V_t}, \qquad B = \frac{V_t}{V_{u,0}} = \frac{P_0}{P_{end}}$$

For a reversible adiabatic gas, $P V_u^\gamma$ and $T V_u^{\gamma - 1}$ are constant. The tank volume for a propellant volume $V_p$ and blowdown ratio $B$ follows from $V_{u,0} = V_t/B$ and $V_t = V_p + V_{u,0}$:

$$V_t = V_p \frac{B}{B - 1}$$

The work the gas can do expanding isentropically to vacuum is its internal energy, $U = PV/(\gamma - 1)$. In an isothermal blowdown $PV$ is constant, so the stored energy is the same at depletion as at loading.

The pressure decay from a liquid leak $\dot m_L$ at constant temperature follows from differentiating $P V_u$ = constant: $\dot P = -P\,\dot V_u/V_u = -(P/V_u)(\dot m_L/\rho)$.

*Check.* EOSAT-1's former module: $V_p$ = 322.6 cm³, $B$ = 2.36 gives $V_t$ = 560.0 cm³; $P_{end}$ = 22.0/2.36 = 9.33 bar; the adiabatic end pressure $22.0 \times 0.424^{1.4}$ = 6.62 bar (Chapter 13).

## B.5a Arc efficiency of a low-thrust arc

For a near-circular orbit, a tangential impulse $\Delta v$ at argument of latitude $u_0$ moves the eccentricity vector by $(2\Delta v/v)(\cos u_0, \sin u_0)$ and changes the radius at $u$ by $(2a\Delta v/v)(1 + \cos(u - u_0))$ for a prograde impulse. Spread the same $\Delta v$ uniformly over an arc of half-angle $\phi$ centred on $u_0$, with the thrust tracking the velocity. The semi-major-axis change is unchanged, because it does not depend on $u$. The eccentricity change is the vector sum of the elements,

$$\Delta \mathbf{e} = \frac{2\Delta v}{v} \frac{1}{2\phi} \int_{-\phi}^{\phi} (\cos(u_0 + \alpha), \sin(u_0 + \alpha))\, d\alpha = \frac{2\Delta v}{v} \frac{\sin\phi}{\phi} (\cos u_0, \sin u_0),$$

so $\eta_e = \sin\phi/\phi$. At the opposite apsis the radius change is $\Delta a + a\,|\Delta\mathbf{e}|$, which against the impulsive $2\Delta a$ gives $\eta_{apsis} = (1 + \sin\phi/\phi)/2$.

*Check.* EOSAT-1's 20-minute arc, $\phi$ = 38.1°: $\eta_e$ = 0.928, $\eta_{apsis}$ = 0.964; Cowell integration with thrust and mass flow gives 0.928502 and 0.964252 at the `prop.yaml` radius against 0.928503 and 0.964251 in closed form (Chapter 9, Worked example 9.3).

## B.6 Low-thrust spiral between circular orbits

With a small tangential acceleration $f$ on a near-circular orbit, B.1 gives $\dot a = 2 f \sqrt{a^3/\mu}$. The circular speed $v_c = \sqrt{\mu/a}$ changes at

$$\dot v_c = -\frac{1}{2}\sqrt{\frac{\mu}{a^3}}\,\dot a = -f$$

so the accumulated velocity change equals the change in circular speed, $\Delta v = |v_{c,2} - v_{c,1}|$, independent of the thrust history provided the orbit stays nearly circular. This is the coplanar case of Edelbaum's approximation [EDELBAUM-1961, further reading]; Chapter 9 gives the case with a plane change.

*Check.* Numerical integration of two-body motion with a constant retrograde tangential acceleration of $10^{-4}$ m/s² for 10 days: applied 86.400 m/s, change in circular speed 86.39999663 m/s (Chapter 14).

## B.7 Catalyst-bed preheat as a first-order system

A bed of heat capacity $C_b$, coupled by conductance $G$ to a module at constant temperature $T_m$ and heated by $P_h$, obeys $C_b \dot T = P_h - G (T - T_m)$. With $T(0) = T_m$,

$$T(t) = T_m + \frac{P_h}{G}\left(1 - e^{-t/\tau}\right), \qquad \tau = \frac{C_b}{G}$$

and the time to reach $T^*$ is $t^* = -\tau \ln\left[1 - G (T^* - T_m)/P_h\right]$, which exists only if the steady state $T_m + P_h/G$ exceeds $T^*$.

*Check.* For EOSAT-1 ($C_b$ = 50 J/K, $G$ = 0.0417 W/K, 12 W, 180 °C from 10 °C) the closed form gives 1071.3 s and explicit time-stepping 1071.3 s (Chapter 13).

## B.8 Momentum from a thrust offset

A thrust $F$ acting a distance $d$ from the centre of mass applies a torque $dF$. Over a burn the angular impulse is $d \int F\,dt$, and since $\int F\,dt = m\,\Delta v$ for a small burn (mass change negligible over the burn),

$$H = d\, m\, \Delta v$$

which is independent of the thrust level and burn duration.

*Check.* EOSAT-1, one 5.72 m/s disposal burn at 12.21 kg with $d$ = 5 mm: $H$ = 0.349 N m s, 9.5 times the 36.7 mN m s wheel authority about X or Y (Chapter 13).

## B.9 Optimum exhaust velocity for a fixed manoeuvre time

With power-system mass $\alpha P$, $P = F v_e/(2\eta)$ and propellant $F t/v_e$ for a constant-thrust manoeuvre of duration $t$, the mass that depends on $v_e$ is $m(v_e) = \alpha F v_e/(2\eta) + F t/v_e$. Then $dm/dv_e = \alpha F/(2\eta) - F t/v_e^2 = 0$ gives

$$v_e^{*} = \sqrt{\frac{2\eta\,t}{\alpha}}$$

at which the power-system and propellant masses are equal.

*Check.* $\alpha$ = 0.05 kg/W, $\eta$ = 0.5, $t$ = 30 days: $v_e^*$ = 7200 m/s, and both masses equal $F t/v_e^*$ (Chapter 14).

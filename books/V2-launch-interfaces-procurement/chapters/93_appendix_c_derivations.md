# Appendix C — Derivations

This appendix derives four results that the chapters use without proof: the Clohessy–Wiltshire equations and their impulse solution (Chapter 13), the energy stored in a compressed gas (Chapter 9), the root-mean-square acceleration of a random-vibration spectrum defined by straight lines on log–log axes (Chapters 3 and 11), and the mean projected area of a convex body (Chapters 8 and 13). Each derivation ends with the numerical check that `analysis/appC_checks.py` runs, so that a reader who changes an assumption can see whether the result still holds.

## C.1 The Clohessy–Wiltshire equations

### C.1.1 Set-up

Let a chief (the upper stage) move on a circular orbit of radius $a$ with mean motion $n = \sqrt{\mu/a^3}$. Attach to it a rotating frame with $x$ along the outward radius, $y$ along the velocity and $z$ along the orbit normal; the frame turns with angular velocity $\boldsymbol{\omega} = n\,\hat{\mathbf{z}}$. A deputy (the CubeSat) has position $\mathbf{r}_c + \boldsymbol{\rho}$ in inertial space, where $\mathbf{r}_c = a\,\hat{\mathbf{x}}$ and $\boldsymbol{\rho} = (x, y, z)$ is small compared with $a$.

### C.1.2 Relative acceleration

The inertial acceleration of the deputy is $-\mu(\mathbf{r}_c + \boldsymbol{\rho})/|\mathbf{r}_c + \boldsymbol{\rho}|^3$ and that of the chief $-\mu\mathbf{r}_c/a^3$. Expanding the deputy's gravity to first order in $\rho/a$,

$$\frac{\mathbf{r}_c + \boldsymbol{\rho}}{|\mathbf{r}_c + \boldsymbol{\rho}|^3} \approx \frac{1}{a^3}\left[\mathbf{r}_c + \boldsymbol{\rho} - 3\,\frac{\mathbf{r}_c\cdot\boldsymbol{\rho}}{a^2}\,\mathbf{r}_c\right]$$

so the relative gravitational acceleration is

$$\Delta\mathbf{g} = -\frac{\mu}{a^3}\left(\boldsymbol{\rho} - 3x\,\hat{\mathbf{x}}\right) = n^2\,(2x,\ -y,\ -z)$$

In the rotating frame the relative acceleration adds the Coriolis and centrifugal terms. With $\boldsymbol{\omega}$ constant,

$$\ddot{\boldsymbol{\rho}} = \Delta\mathbf{g} - 2\boldsymbol{\omega}\times\dot{\boldsymbol{\rho}} - \boldsymbol{\omega}\times(\boldsymbol{\omega}\times\boldsymbol{\rho})$$

where $-2\boldsymbol{\omega}\times\dot{\boldsymbol{\rho}} = 2n(\dot{y},\ -\dot{x},\ 0)$ and $-\boldsymbol{\omega}\times(\boldsymbol{\omega}\times\boldsymbol{\rho}) = n^2(x,\ y,\ 0)$. Collecting components gives the three equations of Chapter 13:

$$\ddot{x} - 2n\dot{y} - 3n^2x = 0$$

$$\ddot{y} + 2n\dot{x} = 0$$

$$\ddot{z} + n^2 z = 0$$

The assumptions are a circular chief orbit, a spherical Earth with no drag or other perturbation, and $\rho \ll a$. For EOSAT-1, $\rho$ of 12.6 km against $a$ of 6 871.9 km is a ratio of 0.002, and the second-order terms CW drops are of that relative size.

### C.1.3 Solution for an impulse at the origin

The $z$ equation is a harmonic oscillator; with $z(0) = 0$ and $\dot{z}(0) = \Delta v_z$, $z = (\Delta v_z/n)\sin nt$.

The $y$ equation integrates once to $\dot{y} + 2nx = \dot{y}(0) + 2nx(0) = \Delta v_y$. Substituting $\dot{y} = \Delta v_y - 2nx$ into the $x$ equation,

$$\ddot{x} + n^2 x = 2n\,\Delta v_y$$

whose solution with $x(0) = 0$, $\dot{x}(0) = \Delta v_x$ is

$$x(t) = \frac{\Delta v_x}{n}\sin nt + \frac{2\Delta v_y}{n}(1 - \cos nt)$$

Integrating $\dot{y} = \Delta v_y - 2nx$ with $y(0) = 0$,

$$y(t) = \frac{2\Delta v_x}{n}(\cos nt - 1) + \frac{\Delta v_y}{n}(4\sin nt - 3nt)$$

These are the expressions of Chapter 13, §13.2.2.

### C.1.4 Results used in the chapters

- **Along-track drift.** The secular term of $y$ is $-3\Delta v_y t$. After one period $T = 2\pi/n$ it is $-6\pi\Delta v_y/n$, 25.51 km for 1.5 m/s on EOSAT-1's orbit.
- **Period change.** The drift per orbit divided by the orbital speed is the change in the time at which the deputy reaches a given point, $\Delta T = 6\pi\Delta v_y/(nv) = 3T\Delta v_y/v$, since $nv\,T = 2\pi v$. For EOSAT-1, 2.23 s per m/s. The same result follows from Kepler's third law: an along-track impulse changes the specific energy by $v\Delta v$, the semi-major axis by $\Delta a = 2a\,\Delta v/v$, and the period by $\Delta T/T = \frac{3}{2}\Delta a/a = 3\Delta v/v$.
- **Radial impulse.** With $\Delta v_y = 0$ the motion is the closed ellipse $x = (\Delta v_x/n)\sin nt$, $y = (2\Delta v_x/n)(\cos nt - 1)$, which returns to the origin at $t = T$. Its extent is $|x|_{max} = \Delta v_x/n$ and $|y|_{max} = 4\Delta v_x/n$.
- **Second-order drift of the radial case.** A radial impulse adds $\Delta v_x^2/2$ to the specific energy. From $\varepsilon = -\mu/2a$, $\Delta a = 2a^2\Delta\varepsilon/\mu = a(\Delta v_x/v)^2$, and the along-track drift per orbit is $3\pi\Delta a$: 0.27 m and 2.5 m for 1.5 m/s on EOSAT-1, which the two-body integration of Chapter 13 reproduces.

### C.1.5 Check

`appC_checks.py` evaluates the closed-form solution for an arbitrary impulse of (0.7, 1.2, −0.5) m/s, differentiates it numerically and substitutes it into the three equations: the largest residual over 5 000 s is 5 × 10⁻¹⁰ m/s², the round-off of the finite difference. It then integrates the CW equations numerically from the same impulse; at 5 000 s the closed form and the integration agree to better than 1 mm. Chapter 13 checks CW against the full two-body problem (agreement within 4 m in 12.6 km at 45 minutes).

## C.2 Energy stored in a compressed gas

### C.2.1 What is being bounded

A pressure vessel's hazard is the energy it can release if it fails. For a gas the energy depends on how the gas expands, and the range rules of Chapter 9 accept a calculated value. Three expressions bracket it.

### C.2.2 Isentropic expansion to ambient

Let gas at pressure $p$ fill volume $V$ and expand reversibly and adiabatically to ambient pressure $p_a$. The work done by the gas is the change in its internal energy, $W = U_1 - U_2 = m c_v (T_1 - T_2)$. With $pV = mRT$ and $c_v = R/(\gamma - 1)$,

$$W = \frac{p_1V_1 - p_2V_2}{\gamma - 1}$$

Along an isentrope $pV^\gamma$ is constant, so $V_2 = V_1(p_1/p_2)^{1/\gamma}$ and $p_2V_2 = p_1V_1(p_2/p_1)^{(\gamma-1)/\gamma}$. With $p_1 = p$, $p_2 = p_a$,

$$E_s = \frac{pV}{\gamma - 1}\left[1 - \left(\frac{p_a}{p}\right)^{(\gamma - 1)/\gamma}\right]$$

This is the energy of a gas that expands against nothing; the work done pushing back the atmosphere, $p_a(V_2 - V_1)$, is sometimes subtracted, which lowers the value slightly. The rules used in Chapter 9 state their own convention, and the bounds below make the choice unimportant for EOSAT-1.

### C.2.3 Two bounds

**Expansion to vacuum.** As $p_a \to 0$ the bracket tends to 1 and $E_s \to pV/(\gamma - 1)$, the whole internal energy above absolute zero of an ideal gas at constant $c_v$. Any expansion to a finite pressure releases less.

**Isothermal expansion.** If the gas stays at its initial temperature while it expands, heat flows in from the surroundings and the work is

$$E_T = \int_{V}^{V_2} p\,dV = pV\ln\frac{p}{p_a}$$

This is the limit of $E_s$ as $\gamma \to 1$: writing $k = (\gamma - 1)/\gamma$, $(p_a/p)^k = e^{-k\ln(p/p_a)} \approx 1 - k\ln(p/p_a)$, so $E_s \approx pV\,k\ln(p/p_a)/(\gamma - 1) = pV\ln(p/p_a)/\gamma \to pV\ln(p/p_a)$. Because a real rupture is fast, the isothermal value is an upper bound on what the gas can do, and the isentropic value is the usual estimate.

### C.2.4 Check on EOSAT-1's tank

At the X3 hot case the ullage is 231.6 cm³ at 24.86 bar. `appC_checks.py` gives, with these rounded inputs, an isentropic energy of 862 J for nitrogen (863 J with the unrounded inputs of the baseline script, H2d) and 628 J for helium; an expansion-to-vacuum bound of 1 439 J for nitrogen, which the isentropic formula approaches to 1 438 J when the ambient pressure is set to 10⁻⁴ Pa; and an isothermal bound of 1 842 J, which the isentropic formula reproduces when $\gamma$ is set to 1.0001. All three are an order of magnitude below the 20 000 J threshold of the rideshare guide, which is why the tank is classified by its pressure alone (Chapter 9).

## C.3 The rms acceleration of a log–log spectrum

### C.3.1 Straight lines on log–log axes

A random-vibration acceleration spectral density (ASD) $G(f)$, in g²/Hz, is specified by breakpoints joined by straight lines on log–log axes. Between breakpoints $(f_1, G_1)$ and $(f_2, G_2)$ the line is a power law,

$$G(f) = G_1\left(\frac{f}{f_1}\right)^m, \qquad m = \frac{\ln(G_2/G_1)}{\ln(f_2/f_1)}$$

A slope quoted in dB per octave converts as $m = (\mathrm{dB/oct})/(10\log_{10}2) \approx (\mathrm{dB/oct})/3.01$, so +3 dB/oct is $m \approx 1$ and −6 dB/oct is $m \approx -2$.

### C.3.2 The integral

The mean-square acceleration is the area under the ASD, and the rms value its square root:

$$g_{rms}^2 = \int_{f_{lo}}^{f_{hi}} G(f)\,df = \sum_{\mathrm{segments}} \int_{f_1}^{f_2} G_1\left(\frac{f}{f_1}\right)^m df$$

For $m \ne -1$ each segment contributes

$$A = \frac{G_1 f_1}{m + 1}\left[\left(\frac{f_2}{f_1}\right)^{m+1} - 1\right]$$

and for $m = -1$ the integrand is $G_1f_1/f$, which gives

$$A = G_1 f_1 \ln\frac{f_2}{f_1}$$

A flat segment ($m = 0$) reduces to $G_1(f_2 - f_1)$. Integrating a log–log spectrum with a linear trapezoid on a coarse grid overestimates the area of rising and falling segments, which is why the chapters use the closed form, checked by a trapezoid on a fine logarithmic grid.

### C.3.3 Checks

`appC_checks.py` gives 8.899 grms for a flat 0.04 g²/Hz from 20 to 2 000 Hz, which is $\sqrt{0.04 \times 1\,980}$; 3.0349 grms by both the closed form and a 200 001-point trapezoid for a segment of slope exactly −1 (0.04 to 0.004 g²/Hz from 100 to 1 000 Hz), which exercises the logarithmic branch; and 5.568 grms by both routes for the SpaceX rideshare MPE, against the 5.57 grms the guide publishes (H6a). Appendix D lists the same benchmarks as validation cases of the V1-owned `c2o_testlevels` tool.

## C.4 Mean projected area of a convex body

### C.4.1 The result

For a convex body of total surface area $A$, the projected area averaged over all directions of view, uniformly distributed on the sphere, is $A/4$. Chapters 8 and 13 use it for the Sun-facing area of a uniformly tumbling spacecraft.

### C.4.2 Derivation

Take one flat surface element $dA$ with outward normal $\hat{\mathbf{n}}$. Seen from direction $\hat{\mathbf{s}}$ its projected area is $dA\,\max(\hat{\mathbf{n}}\cdot\hat{\mathbf{s}},\,0)$: it is seen only from the side its normal faces. Averaging over $\hat{\mathbf{s}}$ uniform on the unit sphere, with $\theta$ the angle between $\hat{\mathbf{s}}$ and $\hat{\mathbf{n}}$,

$$\langle\max(\cos\theta, 0)\rangle = \frac{1}{4\pi}\int_0^{2\pi}\!\!\int_0^{\pi/2}\cos\theta\,\sin\theta\,d\theta\,d\phi = \frac{1}{4\pi}\cdot 2\pi\cdot\frac{1}{2} = \frac{1}{4}$$

so each element contributes on average $dA/4$. For a convex body, every line of sight that crosses the body enters through exactly one front-facing surface point, so the projected area of the body in direction $\hat{\mathbf{s}}$ is the sum of the projected areas of its front-facing elements, with no overlaps. Summing over the surface gives a mean projected area of $A/4$.

The result holds for any convex shape, so the box of EOSAT-1 needs no special treatment. Because each element contributes on its own, the same factor applies to any subset of the surface: the mean Sun-facing area of the cells on a tumbling spacecraft is a quarter of the total cell area, whether the cells cover the whole body or a few faces, and a one-sided flat panel such as a deployed wing contributes a quarter of its area. Concave bodies, and deployed wings that shade the body, break the no-overlap step and need a numerical treatment.

### C.4.3 Checks

`appC_checks.py` draws 400 000 directions uniformly on the sphere. The ratio of the Monte Carlo mean projected area to $A/4$ is 0.9999 for a unit cube and 1.0003 for EOSAT-1's 0.100 × 0.226 × 0.366 m bus; the mean of $\max(\cos\theta, 0)$ is 0.2496 against the exact 0.25, inside two standard errors of 0.0005. The baseline script makes the same check on EOSAT-1's cell areas and gets 0.0495 m², a quarter of the 0.198 m² of body cells (H3).

*[Source: `analysis/appC_checks.py`, `analysis/appC_results.json`; `analysis/00_baseline_check.py`]*

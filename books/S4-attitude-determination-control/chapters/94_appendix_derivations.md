# Appendix D — Longer derivations

The chapters quote six results whose derivations are longer than the text can carry without losing its thread. They are derived here in full, in the notation of the chapters and the EOSAT-1 convention of Appendix A. Each derivation ends with the numerical check that `analysis/ch94_derivation_checks.py` performs; the script's output is in `analysis/out/ch94_derivation_checks.log`.

---

## D.1 Gravity-gradient torque

A rigid body of mass $m$ has its centre of mass at position $\mathbf{R}_c$ from the Earth's centre, at distance $r = |\mathbf{R}_c|$. A mass element $dm$ at position $\boldsymbol{\rho}$ from the centre of mass feels the force $d\mathbf{F} = -\mu\,dm\,(\mathbf{R}_c + \boldsymbol{\rho})/|\mathbf{R}_c + \boldsymbol{\rho}|^3$, and the torque about the centre of mass is

$$
\boldsymbol{\tau} = \int \boldsymbol{\rho}\times d\mathbf{F} = -\mu\int \frac{\boldsymbol{\rho}\times\mathbf{R}_c}{|\mathbf{R}_c + \boldsymbol{\rho}|^3}\,dm .
$$

Because $|\boldsymbol{\rho}| \ll r$, expand the denominator to first order. With $\hat{\mathbf{r}} = \mathbf{R}_c/r$,

$$
|\mathbf{R}_c + \boldsymbol{\rho}|^{-3} \approx r^{-3}\left(1 - \frac{3\,\hat{\mathbf{r}}\cdot\boldsymbol{\rho}}{r}\right) .
$$

The zeroth-order term integrates to zero, because $\int\boldsymbol{\rho}\,dm = \mathbf{0}$ about the centre of mass. The first-order term leaves

$$
\boldsymbol{\tau} = \frac{3\mu}{r^3}\int (\hat{\mathbf{r}}\cdot\boldsymbol{\rho})\,(\boldsymbol{\rho}\times\hat{\mathbf{r}})\,dm .
$$

The integrand can be written with the inertia tensor $\mathbf{I} = \int\left(\rho^2\mathbf{I}_3 - \boldsymbol{\rho}\boldsymbol{\rho}^T\right)dm$. Since $\int\boldsymbol{\rho}(\boldsymbol{\rho}\cdot\hat{\mathbf{r}})\,dm = \left(\int\rho^2\,dm\right)\hat{\mathbf{r}} - \mathbf{I}\hat{\mathbf{r}}$ and $\hat{\mathbf{r}}\times\hat{\mathbf{r}} = \mathbf{0}$,

$$
\boldsymbol{\tau} = \frac{3\mu}{r^3}\,\hat{\mathbf{r}}\times\mathbf{I}\hat{\mathbf{r}} .
$$

The same expression holds with the nadir unit vector $\hat{\mathbf{n}} = -\hat{\mathbf{r}}$, because it is quadratic in the direction; the simulator writes it with $\hat{\mathbf{n}}$ in body axes (`aocs_basic._disturbance_torques`). For a rotation by $\theta$ about the principal axis $y$ from a nadir along $z$, $\hat{\mathbf{n}} = (\sin\theta, 0, \cos\theta)$ and

$$
\tau_y = \frac{3\mu}{r^3}\left(I_{xx} - I_{zz}\right)\sin\theta\cos\theta = \frac{3\mu}{2r^3}\left(I_{xx} - I_{zz}\right)\sin 2\theta ,
$$

with a maximum of $(3\mu/2r^3)\Delta I$ at $\theta = 45°$. The factor ½ in this maximum is the one the `aocs.yaml` comment omits (EOSAT1_EXTENSIONS B2; Chapter 4). With products of inertia, $\tau_y$ gains a term $(3\mu/r^3)I_{xz}\cos 2\theta$, which vanishes at 45°.

**Check.** For a cloud of 400 point masses of spacecraft size at $r = R_E + 513$ km, the exact torque $\sum\boldsymbol{\rho}_i\times\mathbf{F}_i$ and the closed form agree to a relative $2.16\times10^{-8}$ over 20 random attitudes, the size of the neglected second-order term ($|\boldsymbol{\rho}|/r \approx 2.9\times10^{-8}$).

## D.2 Gyrostat equations with a wheel cluster

Let the body (rigid, inertia $\mathbf{I}_b$ including the wheels' masses as rigid bodies) carry $N$ wheels, wheel $i$ spinning about the body-fixed unit axis $\hat{\mathbf{a}}_i$ with momentum $h_i$ relative to the body. Collect the axes as columns of the distribution matrix $\mathbf{A} = [\hat{\mathbf{a}}_1 \cdots \hat{\mathbf{a}}_N]$ and the wheel momenta as $\mathbf{h}_w$. The total angular momentum about the centre of mass, in body axes, is

$$
\mathbf{H}_b = \mathbf{I}_b\boldsymbol{\omega} + \mathbf{A}\mathbf{h}_w .
$$

Euler's law in the inertial frame, $\dot{\mathbf{H}} = \boldsymbol{\tau}_{ext}$, becomes in the rotating body frame (transport theorem, Chapter 3)

$$
\mathbf{I}_b\dot{\boldsymbol{\omega}} + \mathbf{A}\dot{\mathbf{h}}_w + \boldsymbol{\omega}\times\left(\mathbf{I}_b\boldsymbol{\omega} + \mathbf{A}\mathbf{h}_w\right) = \boldsymbol{\tau}_{ext} .
$$

Each wheel obeys its own axial equation, $\dot{h}_i = \tau_{m,i} - \tau_{f,i}$, motor torque less bearing friction. Substituting,

$$
\dot{\boldsymbol{\omega}} = \mathbf{I}_b^{-1}\left[\boldsymbol{\tau}_{ext} - \mathbf{A}\dot{\mathbf{h}}_w - \boldsymbol{\omega}\times\left(\mathbf{I}_b\boldsymbol{\omega} + \mathbf{A}\mathbf{h}_w\right)\right] .
$$

The term $-\mathbf{A}\dot{\mathbf{h}}_w$ is the wheels' reaction on the body. The simulator returns it from `_apply_wheel_torque` and adds it to the external and magnetic torques as `tau_body`, and `_rk4_step` integrates $\dot{\boldsymbol\omega} = \mathbf{I}_b^{-1}(\boldsymbol{\tau}_{body} - \boldsymbol\omega\times(\mathbf{I}_b\boldsymbol\omega + \mathbf{A}\mathbf{h}_w))$, the same equation. With no external torque, $\mathbf{H}$ is constant in inertial space whatever the motors and friction do, because both act inside the system; friction moves momentum between a wheel and the body without destroying it (Chapter 15 uses this for the degraded-bearing signature). And four wheels at equal and opposite bias speeds in the pyramid give $\mathbf{A}\mathbf{h}_w = \mathbf{0}$, so the bias stores no net momentum.

**Check.** Integrating the gyrostat equations for 2000 s with arbitrary internal motor torques on four pyramid wheels, the inertial momentum $\mathbf{C}^T\mathbf{H}_b$ drifts by a relative $1.17\times10^{-8}$, the integrator tolerance. The simulator's own test of the same property is in Chapter 13, Table 13.2.

## D.3 Steady-state accuracy of a tracker-aided gyro filter

Chapter 8 quotes the steady-state attitude variance of a filter that propagates on a gyro and updates from a star tracker. For one axis, let $\theta$ be the attitude error and $b$ the gyro bias error, with

$$
\dot{\theta} = b + w_v,\qquad \dot{b} = w_u,\qquad y = \theta + v ,
$$

where $w_v$ is the angle random walk (spectral density $q_1 = \sigma_v^2$), $w_u$ the rate random walk ($q_2 = \sigma_u^2$) and $v$ the tracker noise, treated as continuous with density $r = \sigma_m^2\Delta t$ for a per-fix σ $\sigma_m$ at interval $\Delta t$. (The sign of the bias coupling does not affect the variances.) The steady-state covariance $\mathbf{P}$ satisfies the continuous algebraic Riccati equation

$$
\mathbf{0} = \mathbf{F}\mathbf{P} + \mathbf{P}\mathbf{F}^{T} + \mathbf{Q} - \mathbf{P}\mathbf{H}^{T}r^{-1}\mathbf{H}\mathbf{P},\qquad \mathbf{F} = \begin{bmatrix}0 & 1\\ 0 & 0\end{bmatrix},\ \mathbf{H} = \begin{bmatrix}1 & 0\end{bmatrix},\ \mathbf{Q} = \mathrm{diag}(q_1, q_2) .
$$

Writing the three independent components gives

$$
2P_{12} + q_1 - \frac{P_{11}^2}{r} = 0,\qquad P_{22} - \frac{P_{11}P_{12}}{r} = 0,\qquad q_2 - \frac{P_{12}^2}{r} = 0 .
$$

The third gives $P_{12} = \sqrt{q_2 r}$; the first then gives

$$
P_{11} = \sqrt{r}\,\sqrt{q_1 + 2\sqrt{q_2 r}} = \sqrt{r}\,\sqrt{\sigma_v^2 + 2\sigma_u\sqrt{r}} ,
$$

which is Chapter 8's result; and the second gives the bias variance

$$
P_{22} = \frac{P_{11}P_{12}}{r} = \sigma_u\sqrt{\sigma_v^2 + 2\sigma_u\sqrt{r}} .
$$

The two regimes follow by inspection: if $\sigma_v^2 \gg 2\sigma_u\sqrt{r}$, $P_{11} \approx \sqrt{r}\,\sigma_v$, so the attitude σ grows as $r^{1/4}\sigma_v^{1/2}$; in the opposite case it grows as $r^{3/8}\sigma_u^{1/4}$.

EOSAT-1's gyro bias is a first-order Gauss–Markov process (steady-state σ $\sigma_b$, correlation time $\tau_c$), whereas the derivation above assumed a random walk. Its density is $q_2 = 2\sigma_b^2/\tau_c$, and the plant matrix gains $F_{22} = -1/\tau_c$. Over times short against $\tau_c$ the two models agree, which is why the attitude variance is the same to three figures; the bias variance differs, because the Gauss–Markov bias cannot wander beyond $\sigma_b$, while the random-walk formula has no such bound. With the full $\mathbf{F}$, the equation is solved numerically (`scipy.linalg.solve_continuous_are`).

**Check.** For ARW 0.001 ° s⁻¹ᐟ², $\sigma_b = 2.8\times10^{-5}$ ° s⁻¹, $\tau_c = 1800$ s and $\sigma_m = 6″$: at $\Delta t = 0.01$ s the closed form gives an attitude σ of 1.470″, the Gauss–Markov Riccati solution 1.470″ and the discrete filter 1.448″ after each update; the bias σ is $3.06\times10^{-5}$ ° s⁻¹ from the random-walk formula (above the prior, as expected) and $2.304\times10^{-5}$ ° s⁻¹ from both the Gauss–Markov continuous and discrete solutions. At EOSAT-1's 1 s update interval the continuous form overstates the attitude σ (4.65″ against 4.01″ after update) because it ignores the sampling; the bias σ, $2.305\times10^{-5}$ ° s⁻¹, is unchanged. Chapter 8 Table 8.1 compares the routes for the full tracker error model, and Chapter 15 uses the bias result for the calibration analysis.

## D.4 B-dot dissipates rotational energy

With the field fixed in inertial space, its body-frame derivative is $\dot{\mathbf{B}}_b = -\boldsymbol{\omega}\times\mathbf{B}_b$. The B-dot law commands $\mathbf{m} = -k\dot{\mathbf{B}}_b = k\,\boldsymbol{\omega}\times\mathbf{B}$, and the torque is

$$
\boldsymbol{\tau} = \mathbf{m}\times\mathbf{B} = k\left(\boldsymbol{\omega}\times\mathbf{B}\right)\times\mathbf{B} = -k\left[B^2\boldsymbol{\omega} - (\boldsymbol{\omega}\cdot\mathbf{B})\mathbf{B}\right] = -kB^2\boldsymbol{\omega}_{\perp},
$$

where $\boldsymbol{\omega}_\perp$ is the component of the rate perpendicular to the field. The rotational kinetic energy $T = \tfrac12\boldsymbol\omega^T\mathbf{I}\boldsymbol\omega$ of a rigid body changes as $\dot T = \boldsymbol\omega\cdot\boldsymbol\tau$ (the gyroscopic term $\boldsymbol\omega\times\mathbf{I}\boldsymbol\omega$ does no work), so

$$
\dot{T} = \boldsymbol{\omega}\cdot\boldsymbol{\tau} = -kB^2\,|\boldsymbol{\omega}_\perp|^2 = -k\,|\boldsymbol{\omega}\times\mathbf{B}|^2 \le 0 .
$$

Equality holds only when $\boldsymbol\omega$ is parallel to $\mathbf{B}$, which is the rate B-dot cannot damp (Chapter 9 §9.1.2). Scaling the whole dipole down when a rod saturates keeps its direction and so keeps $\dot T \le 0$. Two effects break the guarantee in orbit: the field turns at about twice the orbit rate, adding a term to $\dot{\mathbf{B}}_b$ that does not depend on $\boldsymbol\omega$, and magnetometer noise differentiated at the control rate adds a random term; both matter only at low rates.

**Check.** Over 1000 random rates and fields, $\boldsymbol\omega\cdot\boldsymbol\tau + k|\boldsymbol\omega\times\mathbf{B}|^2$ is zero to a relative $2.0\times10^{-15}$. For Chapter 9's case, $\boldsymbol\omega = (0.10, 0.05, 0)$ rad s⁻¹ and $\mathbf{B} = (20, 0, -30)$ µT with $k = 5\times10^5$ A m² (T s⁻¹)⁻¹, the script reproduces $\mathbf{m} = (-0.75, 1.5, -0.5)$ A m², $\boldsymbol\tau = (-4.50, -3.25, -3.00)\times10^{-5}$ N m and $\boldsymbol\omega\cdot\boldsymbol\tau = -6.1250\times10^{-6}$ W.

## D.5 Cross-product momentum dump: the two asymptotes

The desaturation law commands $\mathbf{m} = k\,(\mathbf{h}\times\mathbf{B})/B^2$, where $\mathbf{h}$ is the stored momentum to be removed. The torque is

$$
\boldsymbol\tau = \mathbf{m}\times\mathbf{B} = \frac{k}{B^2}\left(\mathbf{h}\times\mathbf{B}\right)\times\mathbf{B} = -k\,\mathbf{h}_\perp ,
$$

so only the part of $\mathbf{h}$ perpendicular to the field is removed, at rate $k$, and the stored momentum evolves as $\dot{\mathbf{h}} = -k\,\mathbf{h}_\perp$ (with the attitude held, the external torque changes the total momentum and the wheels give it up).

Take the planar model of Chapter 9: $\mathbf{h}$ and $\hat{\mathbf{B}}$ in one plane, with $\hat{\mathbf{B}}$ turning at the constant rate $\omega_B$. In a frame rotating with the field, with $h_\parallel$ along $\hat{\mathbf{B}}$ and $h_\perp$ across it, the transport theorem adds the rotation of the frame:

$$
\dot{h}_\parallel = \omega_B h_\perp,\qquad \dot{h}_\perp = -k h_\perp - \omega_B h_\parallel .
$$

This is a constant-coefficient linear system with characteristic equation $\lambda^2 + k\lambda + \omega_B^2 = 0$, so

$$
\lambda = -\frac{k}{2} \pm \sqrt{\frac{k^2}{4} - \omega_B^2} .
$$

For $k < 2\omega_B$ the roots are complex and the magnitude of $\mathbf{h}$ decays at $k/2$: the field turns faster than the law can null $h_\perp$, so on average half the momentum lies across the field, and the e-folding time is $2/k$ (the free-running asymptote). For $k > 2\omega_B$ both roots are real; the slow one,

$$
\lambda_{slow} = -\frac{k}{2} + \sqrt{\frac{k^2}{4} - \omega_B^2} \approx -\frac{\omega_B^2}{k}\quad (k \gg \omega_B),
$$

sets the decay: $\mathbf{h}$ locks onto $\hat{\mathbf{B}}$ with a small lag angle $\delta \approx \omega_B/k$, and only that lag is removed, at rate $k\sin^2\delta \approx \omega_B^2/k$, so the e-folding time is $k/\omega_B^2$ (the locked asymptote). The two branches meet at critical damping, $k = 2\omega_B$, where the decay rate is largest, $|\lambda| = \omega_B$, and the e-folding time is $1/\omega_B$. With $\omega_B = 2n = 2.21\times10^{-3}$ s⁻¹ for EOSAT-1, the optimum is $k = 4.415\times10^{-3}$ s⁻¹ with an e-folding time of 453 s; the configured $k = 0.002$ s⁻¹ is $0.91\,\omega_B$, in the free-running branch. Chapter 9 compares this planar result with a three-dimensional model, in which the real field's varying rotation rate softens the locked-branch penalty.

**Check.** Direct integration of $\dot{\mathbf h} = -k\mathbf h_\perp$ with a rotating field gives decay rates of $5.513\times10^{-4}$, $9.890\times10^{-4}$, $5.915\times10^{-4}$ and $1.107\times10^{-4}$ s⁻¹ for $k/\omega_B$ = 0.5, 0.91, 4 and 20, against eigenvalue predictions of $5.518\times10^{-4}$, $1.004\times10^{-3}$, $5.915\times10^{-4}$ and $1.107\times10^{-4}$ s⁻¹. At critical damping the fitted rate ($1.965\times10^{-3}$ s⁻¹) is below $\omega_B$ ($2.207\times10^{-3}$ s⁻¹) because the repeated root gives a $t\,e^{-\omega_B t}$ term that a single-exponential fit over a finite window does not capture.

## D.6 Field of a Helmholtz pair

For a circular loop of radius $R$ carrying current $I$ (with $N$ turns, replace $I$ by $NI$), the Biot–Savart law $d\mathbf{B} = (\mu_0 I/4\pi)\,d\mathbf{l}\times\hat{\mathbf{s}}/s^2$ gives, at a point on the axis a distance $z$ from the plane of the loop, contributions whose components across the axis cancel by symmetry. Each element is at distance $s = \sqrt{R^2 + z^2}$ and contributes an axial component $dB\,R/s$, so integrating over the circumference $2\pi R$,

$$
B(z) = \frac{\mu_0 I}{4\pi}\,\frac{2\pi R}{s^2}\,\frac{R}{s} = \frac{\mu_0 I R^2}{2\left(R^2 + z^2\right)^{3/2}} .
$$

Two coaxial loops at $z = \pm d/2$ give $B_{pair}(z) = B(z - d/2) + B(z + d/2)$. By symmetry the first and third derivatives vanish at the centre. The second derivative of a single loop's field is

$$
\frac{d^2B}{dz^2} = \frac{3\mu_0 I R^2}{2}\,\frac{4z^2 - R^2}{\left(R^2 + z^2\right)^{7/2}},
$$

which is zero at $z = R/2$. Placing each loop at distance $d/2 = R/2$ from the centre therefore makes the second derivative of the pair vanish there, so the field is uniform to fourth order in the distance from the centre; this is the Helmholtz condition $d = R$. The centre field is then

$$
B_0 = 2\,\frac{\mu_0 I R^2}{2\left(R^2 + R^2/4\right)^{3/2}} = \left(\frac{4}{5}\right)^{3/2}\frac{\mu_0 I}{R} .
$$

For a square loop of side $a$, integrating the field of each straight side (the finite-wire result $B = (\mu_0 I/4\pi\rho)(\cos\alpha_1 - \cos\alpha_2)$ for a point at perpendicular distance $\rho$) gives the on-axis field quoted in Chapter 14, and the same second-derivative condition gives the spacing $d \approx 0.5445\,a$.

**Check.** With $\mu_0 NI = 1$ and $R = 0.5$ m, the numerical second derivative of the pair's field at the centre is $-5.1$ and $+3.6$ (relative to $B_0/R^2$: −0.80 and +0.71) for $d/R$ = 0.8 and 1.2, and $-9.3\times10^{-8}$ (relative) at $d = R$, which is zero within the finite-difference error; the centre field times $R$ is 0.715542, equal to $(4/5)^{3/2}$. Chapter 14's Biot–Savart routine reproduces the same centre field to five figures.

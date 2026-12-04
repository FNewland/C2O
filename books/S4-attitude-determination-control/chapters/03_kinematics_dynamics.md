# Chapter 3 — Attitude kinematics and rigid-body dynamics

> **Recommended background.** Chapter 2 of this book (frames, quaternions, the EOSAT-1 convention). Rigid-body dynamics at the level of MIT OpenCourseWare 16.07, Lectures 25 to 31, which derive Euler's equations and treat tops and gyroscopes [MIT-1607-2009]. NASA's design-criteria monograph on gravitational torques gives the engineering background to Section 3.5 [NASA-SP-8024].

Attitude dynamics has two halves. **Kinematics** relates the rate of change of the attitude to the angular velocity, whatever causes the motion; it is geometry and needs no masses. **Dynamics** relates the angular velocity's rate of change to the torques acting on the body, through the mass distribution; it is Newton's second law for rotation. An AOCS uses both in every cycle: the estimator propagates the attitude with the kinematics from the gyro rates, and the controller relies on the dynamics to turn a commanded torque into the intended motion. The simulator's truth model integrates both together.

This chapter derives the kinematic equation of the quaternion and examines how numerical integration preserves, or fails to preserve, its unit norm. It computes EOSAT-1's mass properties in the stowed and deployed configurations, derives Euler's equations for a rigid body and for a body carrying a wheel cluster, and analyses torque-free motion and the stability of spin. It then linearises the dynamics about the orbit frame and asks whether EOSAT-1's nominal attitude is stable under the gravity-gradient torque alone. The three worked examples compute the inertia tensors, follow the separation tumble for one orbit, and place EOSAT-1 on the gravity-gradient stability diagram. One of them confirms a configuration finding that the series has already registered: the simulator's single inertia tensor describes the spacecraft with its wings stowed.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write and integrate the quaternion kinematic equation and keep the norm constraint.
2. Derive Euler's equations for a rigid body and for a body carrying wheels (a gyrostat).
3. Compute the inertia tensor of a composite body, including deployables, and find its principal axes.
4. Analyse torque-free motion and the stability of spin about the major, minor and intermediate axes, including the effect of energy dissipation.
5. Linearise the attitude dynamics about the LVLH frame and locate a spacecraft in the gravity-gradient stability diagram.

---

## 3.1 Kinematics

### 3.1.1 Angular velocity and the transport theorem

The angular velocity $\boldsymbol{\omega}_{BA}$ of frame $B$ relative to frame $A$ is the vector whose cross product gives the rate of change, seen from $A$, of any vector fixed in $B$. For an arbitrary vector $\mathbf{u}$ the rates seen in the two frames are related by the **transport theorem**:

$$\left.\frac{d\mathbf{u}}{dt}\right|_A=\left.\frac{d\mathbf{u}}{dt}\right|_B+\boldsymbol{\omega}_{BA}\times\mathbf{u}.$$

Applied to the axes of $B$, the theorem gives the kinematic equation of the DCM; in components, with $\boldsymbol{\omega}$ expressed in $B$,

$$\dot{\mathbf{C}}_{BA}=-[\boldsymbol{\omega}\times]\,\mathbf{C}_{BA}.$$

Applied to the angular momentum, it gives Euler's equations of Section 3.3. Angular velocities add along a chain of frames, $\boldsymbol{\omega}_{CA}=\boldsymbol{\omega}_{CB}+\boldsymbol{\omega}_{BA}$, provided each is expressed in the same frame before the addition. EOSAT-1 in its nominal attitude rotates relative to ECI at the orbit rate about the orbit normal, so its inertial angular velocity in body axes is $(0,\ n,\ 0)$ with $n=1.1037\times10^{-3}$ rad s⁻¹; a gyro reads that rate, and the controller must not mistake it for an error.

### 3.1.2 Quaternion kinematics and its integration

For EOSAT-1's convention (scalar last, Hamilton product, $\mathbf{C}(\mathbf{q})$ mapping ECI to body), the attitude quaternion evolves as

$$\dot{\mathbf{q}}=\tfrac12\,\mathbf{q}\otimes\begin{bmatrix}\boldsymbol{\omega}\\0\end{bmatrix},$$

with $\boldsymbol{\omega}$ the body rate relative to ECI in body axes. The equation follows from the composition rule of Chapter 2: over a short time $\delta t$ the body turns through the small rotation $\boldsymbol{\omega}\,\delta t$ about its own axes, whose quaternion is $[\tfrac12\boldsymbol{\omega}\delta t;1]$, and with $\mathbf{C}(\mathbf{p}\otimes\mathbf{q})=\mathbf{C}(\mathbf{q})\mathbf{C}(\mathbf{p})$ a rotation about body axes multiplies on the right: $\mathbf{q}(t+\delta t)=\mathbf{q}(t)\otimes[\tfrac12\boldsymbol{\omega}\delta t;1]$. Subtracting $\mathbf{q}(t)$ and dividing by $\delta t$ gives the equation above. Written as a matrix product,

$$\dot{\mathbf{q}}=\tfrac12\,\boldsymbol{\Omega}(\boldsymbol{\omega})\,\mathbf{q},\qquad \boldsymbol{\Omega}(\boldsymbol{\omega})=\begin{bmatrix}-[\boldsymbol{\omega}\times]&\boldsymbol{\omega}\\-\boldsymbol{\omega}^{T}&0\end{bmatrix},$$

which is linear in $\mathbf{q}$ for a given $\boldsymbol{\omega}$. The matrix $\boldsymbol{\Omega}$ is skew-symmetric, so $d|\mathbf{q}|^2/dt=\mathbf{q}^{T}\boldsymbol{\Omega}\mathbf{q}=0$: the exact solution keeps the norm at one. A numerical solution does not, unless the method is built to.

The simulator integrates exactly this equation inside its fourth-order Runge–Kutta step, in `aocs_basic._rk4_step`, with the line `qdot = 0.5 * quat_mult(q, [w, 0])` [EOSAT1-SIM]. The script `analysis/ch02_frames_quaternions.py` confirms that the simulator's `quat_mult` is the Hamilton product, so the code and the equation agree.

### 3.1.3 Numerical integration and norm drift

Compare three integrators. For a constant rate the explicit Euler step multiplies the quaternion by $\mathbf{I}+\tfrac h2\boldsymbol{\Omega}$, whose eigenvalues are $1\pm i\,h|\boldsymbol{\omega}|/2$, so every step multiplies the norm by $\sqrt{1+(h|\boldsymbol{\omega}|/2)^2}$, slightly more than one. The fourth-order Runge–Kutta step multiplies by the degree-four Taylor polynomial of the exponential, whose modulus on the imaginary axis is $1-x^6/144+\dots$ with $x=h|\boldsymbol{\omega}|/2$, slightly less than one. The exponential map of Chapter 2, $\mathbf{q}_{k+1}=\mathbf{q}_k\otimes\exp(\tfrac12\boldsymbol{\omega}h)$, multiplies by a unit quaternion and is exact for a constant rate.

Figure 3.1 shows the three for EOSAT-1's step of 0.5 s and a rate of 1 ° s⁻¹, without renormalisation. Explicit Euler drifts by $10^{-3}$ after 52.5 s (105 steps, exactly the closed form $2\ln1.001/\ln(1+x^2)$) and by $7.1\times10^{-2}$ after one hour. Runge–Kutta's per-step loss at this rate is about $x^6/144=5\times10^{-17}$, below double precision, and after one hour its norm differs from one by $3.5\times10^{-13}$, which is accumulated rounding. The exponential map stays within $4.4\times10^{-16}$. The simulator renormalises after every Runge–Kutta stage and step, so its quaternion holds unit norm to rounding; renormalising is cheap and makes even a crude integrator safe for the norm, although it does nothing for the accuracy of the attitude itself, which depends on the order of the method.

![Figure 3.1](figures/out/fig_S4_03_1_norm_drift.png)

**Figure 3.1** — Departure of the quaternion norm from one, integrated without renormalisation at $h$ = 0.5 s and a constant 1 ° s⁻¹: explicit Euler, fourth-order Runge–Kutta and the exponential map.

*[Source: computed in `analysis/ch03_rigid_body.py`]*

For flight software, the order of operations matters more than the choice of method. The estimator of Chapter 8 propagates its reference quaternion with the exponential map of the measured rate over each gyro interval, which keeps both the norm and the attitude exact for piecewise-constant rates, and it renormalises after every measurement update, where the additive correction would otherwise break the constraint.

---

## 3.2 Mass properties

### 3.2.1 Inertia tensor, parallel-axis theorem, principal axes

The angular momentum of a rigid body about its centre of mass is $\mathbf{H}=\mathbf{I}\boldsymbol{\omega}$, with the inertia tensor

$$\mathbf{I}=\int\left(|\boldsymbol{\rho}|^2\mathbf{1}-\boldsymbol{\rho}\boldsymbol{\rho}^{T}\right)dm,$$

where $\boldsymbol{\rho}$ is the position of the mass element from the centre of mass. The diagonal entries are the moments of inertia and the off-diagonal entries, with the sign convention of this formula, are the negatives of the products of inertia. The tensor is symmetric and positive definite, and each moment is no larger than the sum of the other two (the triangle inequality of inertia), which gives a quick check on any computed tensor.

A composite body is assembled part by part. A part of mass $m$ with tensor $\mathbf{I}_c$ about its own centre of mass, displaced by $\mathbf{d}$ from the composite centre of mass, contributes

$$\mathbf{I}=\mathbf{I}_c+m\left(|\mathbf{d}|^2\mathbf{1}-\mathbf{d}\mathbf{d}^{T}\right),$$

the **parallel-axis theorem** in tensor form. Most CubeSat estimates need only boxes and plates. A uniform box with edges $a$, $b$, $c$ along $x$, $y$, $z$ has $\mathbf{I}=\tfrac{m}{12}\,\mathrm{diag}(b^2+c^2,\ a^2+c^2,\ a^2+b^2)$. A thin plate in the $y$–$z$ plane with sides $s$ (along $y$) and $t$ (along $z$) has $\mathbf{I}=\tfrac{m}{12}\,\mathrm{diag}(s^2+t^2,\ t^2,\ s^2)$.

Because $\mathbf{I}$ is symmetric it has three real eigenvalues, the **principal moments**, with orthogonal eigenvectors, the **principal axes**. In principal axes the tensor is diagonal and Euler's equations take their simplest form. The difference between the body axes defined on the drawings and the principal axes is a fixed rotation that the AOCS designer must know, because a spacecraft spun about a body axis that is not principal will cone.

### 3.2.2 Stowed and deployed configurations of EOSAT-1

---

### Worked example 3.1 — EOSAT-1's inertia, stowed and deployed

**Inputs.** The configured inertia tensor, `aocs.yaml` `mass_properties`:

$$\mathbf{I}_{cfg}=\begin{bmatrix}0.180&0.002&-0.003\\0.002&0.150&0.001\\-0.003&0.001&0.060\end{bmatrix}\ \mathrm{kg\,m^2},$$

with mass 12.0 kg; the envelope 0.100 × 0.226 × 0.366 m (`geometry.yaml` `bus.size_m`); the wings, two folding panels of 209 × 342 mm per wing deploying outward along ±Y from the ±Y faces (`geometry.yaml` `wings`), with about 1.07 kg per wing (`eps.yaml` comment) [EOSAT1-CFG]. Assumptions, stated in plain words: the bus is a uniform box; each deployed wing is a uniform thin plate in the body $y$–$z$ plane (drive angle 0°), with its hinge and hold-down mass spread over the panel.

**Method.** Compute the principal moments and axes of $\mathbf{I}_{cfg}$; compare $\mathbf{I}_{cfg}$ with a uniform 12 kg box of the envelope; assemble the deployed tensor from a 9.86 kg bus box and two plates spanning $|y|$ = 0.113 to 0.531 m with the parallel-axis theorem. The script is `analysis/ch03_rigid_body.py`.

**Result.** The principal moments of $\mathbf{I}_{cfg}$ are 0.05991, 0.14988 and 0.1802 kg m². The minimum axis lies 1.59° from body Z, the intermediate 3.80° from body Y and the maximum 3.99° from body X; the products of inertia rotate the principal axes by a few degrees and change the moments by less than 0.2 %. Table 3.1 compares the cases.

**Table 3.1** — EOSAT-1 inertia: configured, uniform box and deployed estimate (`analysis/ch03_rigid_body.py`).

| Case | $I_{xx}$ (kg m²) | $I_{yy}$ (kg m²) | $I_{zz}$ (kg m²) | Note |
|---|---|---|---|---|
| Configured, `aocs.yaml` | 0.180 | 0.150 | 0.060 | one tensor for all phases |
| Uniform 12 kg box of the envelope | 0.185 | 0.144 | 0.0611 | ratio configured/box 0.973, 1.042, 0.982 |
| Deployed wings, E1 `[EXTENSION]` | 0.4259 | 0.1391 | 0.3032 | ratio deployed/configured 2.37, 0.93, 5.05 |
| One wing deployed, one stowed | 0.2956 | 0.1415 | 0.1723 | centre of mass moves 28.7 mm towards +Y |

The configured tensor is within 4 % of a uniform box on every axis, so it describes the spacecraft with its wings stowed against the ±Y faces. With the wings deployed, the parallel-axis term alone, $2\times1.07\times0.322^2=0.222$ kg m², adds to $I_{xx}$ and $I_{zz}$, because the wing centroids sit 0.322 m out along Y and Y is perpendicular to both X and Z. $I_{zz}$ grows fivefold and $I_{xx}$ more than doubles. $I_{yy}$ falls slightly, because 2.14 kg moves out of the box (where it contributed through the box's 0.366 m length about Y) into plates whose only contribution about Y is their own 0.342 m height.

**Sanity check.** Both tensors satisfy the triangle inequality. An order-of-magnitude check on the deployed $I_{zz}$: 2.14 kg at a mean distance of about 0.33 m contributes about 0.23 kg m², against the bus's 0.05 kg m², which brackets the computed 0.3032. The box comparison is the check that matters for the configuration: a tensor that contained the deployed wings would have an $I_{zz}$ several times the box value, and the configured one has 0.98 times it.

*[Source: EOSAT1-CFG `aocs.yaml`, `geometry.yaml`, `eps.yaml`; computed in `analysis/ch03_rigid_body.py`]*

---

The finding is already in the series register: the configured inertia matches the stowed spacecraft, and S4 owns the deployed value (`EOSAT1_EXTENSIONS.md` E1, configuration item B8) [EOSAT1-BASELINE]. It is recorded as S4-DR-02 in the register of Appendix F because it has three consequences an AOCS review would raise. The controller gains, which `aocs.yaml` defines through $K_p=2I\omega_n^2$ and $K_d=2\zeta I\omega_n$, are five times too small about Z for the deployed spacecraft if computed from the stowed tensor, which lowers the yaw bandwidth by a factor of about $\sqrt5$. The gravity-gradient torque depends on differences of moments, and Section 3.5 shows that deployment moves EOSAT-1 to a different part of the stability diagram. The B-dot time constant $I/(k|B|^2)$ of Chapter 9 grows with the moments, so detumble predictions made with the stowed tensor apply only before deployment. The options are to give the simulator a deployed tensor that it switches to when the wing-status bits show deployment, or keep the configured tensor and treat the deployed one as a book-only value for sizing. This volume uses the stowed tensor wherever it reproduces simulator output and the deployed tensor, labelled, in sizing examples and problems, until the author rules. The deployed value is also preliminary, because it needs the wing mass and hinge location from S1, *Spacecraft Structures*.

### 3.2.3 Measuring mass properties

Early in a project the inertia comes from analysis of the kind just shown, and the mass-properties database tightens it as the design matures. Before launch the flight spacecraft is measured. The centre of mass is found on a set of load cells or a moment-weight table; the moments of inertia are found by suspending the spacecraft as a torsional, bifilar or trifilar pendulum and timing the oscillation, or on a commercial spin-balance machine, which also measures the products of inertia from the dynamic imbalance. Each measured moment is about one axis of the fixture, so the full tensor needs measurements about at least six axes, and the fixture's own inertia has to be measured and subtracted. Deployables are usually measured stowed and their deployed contribution computed, which is the situation this chapter's estimate anticipates. Chapter 14 returns to the measurement as part of the AOCS test campaign; in orbit, the inertia can be checked from the response to known wheel torques, a calibration Chapter 15 describes.

---

## 3.3 Rigid-body dynamics

### 3.3.1 Euler's equations

Newton's second law for rotation states that the rate of change of the angular momentum about the centre of mass, seen in an inertial frame, equals the external torque: $\dot{\mathbf{H}}|_I=\boldsymbol{\tau}$. Applying the transport theorem to express the rate in the body frame, with $\mathbf{H}=\mathbf{I}\boldsymbol{\omega}$ and $\mathbf{I}$ constant in that frame, gives **Euler's equations**:

$$\mathbf{I}\dot{\boldsymbol{\omega}}+\boldsymbol{\omega}\times\mathbf{I}\boldsymbol{\omega}=\boldsymbol{\tau}.$$

In principal axes the three components are

$$I_1\dot\omega_1=(I_2-I_3)\,\omega_2\omega_3+\tau_1,\qquad I_2\dot\omega_2=(I_3-I_1)\,\omega_3\omega_1+\tau_2,\qquad I_3\dot\omega_3=(I_1-I_2)\,\omega_1\omega_2+\tau_3.$$

The quadratic terms couple the axes. They vanish for a body spinning about a single principal axis and for a body with all three moments equal, and they are what make a tumbling spacecraft's motion more interesting than three independent rotations.

### 3.3.2 Torque-free motion and polhodes

With no external torque two quantities are conserved: the angular momentum vector $\mathbf{H}$ in inertial space, and so its magnitude $|\mathbf{H}|^2=\boldsymbol{\omega}^{T}\mathbf{I}^2\boldsymbol{\omega}$, and the rotational kinetic energy $T=\tfrac12\boldsymbol{\omega}^{T}\mathbf{I}\boldsymbol{\omega}$. In principal axes, written in terms of the body components of $\mathbf{H}$,

$$H_1^2+H_2^2+H_3^2=|\mathbf{H}|^2,\qquad \frac{H_1^2}{I_1}+\frac{H_2^2}{I_2}+\frac{H_3^2}{I_3}=2T.$$

The first is a sphere and the second an ellipsoid, and the momentum vector seen from the body moves along their intersection, a closed curve called a **polhode**. The ratio $D=|\mathbf{H}|^2/2T$ has the dimension of a moment of inertia and lies between the smallest and largest principal moments. If $D$ exceeds the intermediate moment the polhode circles the maximum axis; if it is below the intermediate moment, it circles the minimum axis; if it equals it, the motion lies on the separatrix through the intermediate axis. Figure 3.2 shows a family of polhodes on the momentum sphere for EOSAT-1's configured moments.

![Figure 3.2](figures/out/fig_S4_03_2_polhode.png)

**Figure 3.2** — Polhodes on EOSAT-1's momentum sphere for the configured principal moments (0.060, 0.150, 0.180 kg m²). Grey curves circle the maximum and minimum axes; the orange curve is the 14 ° s⁻¹ separation tumble of Worked example 3.2, which lies just on the maximum-axis side of the separatrix.

*[Source: computed in `analysis/ch03_rigid_body.py`]*

---

### Worked example 3.2 — The separation tumble

**Inputs.** The configured inertia tensor (stowed, which is right for the moments after separation); an initial rate of 14 ° s⁻¹, the separation tumble from which the B-dot gain sweep in `aocs.yaml` starts, with the assumption, in plain words, that it is shared equally among the three body axes [EOSAT1-CFG]. No external torque.

**Method.** Integrate Euler's equations and the quaternion kinematics for one orbit (5669 s) with fourth-order Runge–Kutta at $h$ = 0.5 s, renormalising the quaternion, as the simulator does. Track $T$, $|\mathbf{H}|$ and the inertial momentum vector $\mathbf{C}^{T}\mathbf{H}_B$; classify the polhode by $D$. The script is `analysis/ch03_rigid_body.py`.

**Result.** The initial rate is 0.14107 rad s⁻¹ about each axis. The kinetic energy is $3.880826\times10^{-3}$ J and the angular momentum 34.21 mN m s. The effective inertia $D$ is 0.15081 kg m², just above the intermediate moment of 0.14988 kg m², so the polhode circles the maximum axis but passes close to the separatrix: the angle between the maximum axis and $\mathbf{H}$ swings between 18.2° and 79.0°, and the rate magnitude varies between 13.00 and 14.52 ° s⁻¹ as the momentum moves between axes. The polhode period, from the sign changes of the rate about the intermediate axis, is about 104.8 s.

The tumble's angular momentum, 34.21 mN m s, is 1.14 times the 29.95 mN m s capacity of one wheel and 57 % of the pyramid's envelope about Z (Chapter 6). The wheels could in principle absorb it, but only by running several of them far towards their speed limit, and the momentum would still have to be dumped afterwards; the wheels are also not commissioned at separation. B-dot detumble removes the momentum to space through the geomagnetic field instead (Chapter 9). And at the DETUMBLE exit rate of 0.5 ° s⁻¹ about the maximum axis the momentum left is 1.573 mN m s, a small fraction of the wheel envelope, which the wheels take over when they are commissioned.

**Sanity check.** Over the whole orbit the energy changes by a relative $2.1\times10^{-6}$, the momentum magnitude by $1.0\times10^{-6}$ and the inertial momentum vector by $1.4\times10^{-6}$ of its magnitude, the truncation error of a fourth-order method at a step angle of 0.12 rad. The simulator's own test suite contains a free-body momentum-conservation test of the same kind, `test_momentum_conservation_free_body` [EOSAT1-SIM].

*[Source: EOSAT1-CFG `aocs.yaml`; computed in `analysis/ch03_rigid_body.py`]*

---

### 3.3.3 Spin stability and the major-axis rule

A body spinning about a principal axis is in equilibrium. Whether a small disturbance stays small depends on which axis. Linearising Euler's equations about a spin $\Omega$ about axis 2 gives, for the small rates about axes 1 and 3,

$$\ddot\omega_1=\frac{(I_2-I_3)(I_1-I_2)}{I_1I_3}\,\Omega^2\,\omega_1,$$

and the same for $\omega_3$. If $I_2$ is the largest or the smallest moment the coefficient is negative and the disturbance oscillates; if $I_2$ is the intermediate moment the coefficient is positive and the disturbance grows as $e^{\lambda t}$ with

$$\lambda=\Omega\sqrt{\frac{(I_2-I_1)(I_3-I_2)}{I_1I_3}}.$$

For EOSAT-1 spun at 0.5 rad s⁻¹ about its intermediate axis, $\lambda=0.2513$ s⁻¹ and a disturbance e-folds every 4.0 s. Figure 3.3 shows the resulting motion: the rate about the intermediate axis reverses sign at 49.2, 124.9, 200.6 and 276.4 s, the body flipping end over end at regular intervals while the momentum vector stays fixed in space. This is the intermediate-axis or "tennis racket" instability; spin-stabilised spacecraft are designed to spin about another axis.

![Figure 3.3](figures/out/fig_S4_03_3_tennis_racket.png)

**Figure 3.3** — Spin of 0.5 rad s⁻¹ about the intermediate principal axis of EOSAT-1's configured tensor, with a disturbance of 10⁻³ rad s⁻¹ about each of the other axes. The intermediate-axis rate reverses periodically while the momentum is conserved.

*[Source: computed in `analysis/ch03_rigid_body.py`]*

Spin about the minimum axis is stable in the rigid model, but a real spacecraft dissipates energy (in fuel slosh, flexing structure, cable bundles, heat pipes and nutation dampers) while conserving momentum. With $|\mathbf{H}|$ fixed and $T$ falling, $D=|\mathbf{H}|^2/2T$ rises, so the polhode migrates away from the minimum axis, crosses the separatrix and ends in pure spin about the maximum axis, the state of minimum energy for the given momentum. This is the **major-axis rule**: only spin about the axis of maximum moment is stable for a body with internal dissipation. For EOSAT-1 the major axis is X in both the stowed (0.180 kg m²) and deployed (0.4259 kg m²) configurations; the minimum axis is Z when stowed and Y when deployed.

---

## 3.4 Bodies with momentum devices

### 3.4.1 Gyrostat equations with a wheel cluster

A spacecraft carrying spinning wheels is a **gyrostat**: a rigid body plus rotors whose relative spin does not change the mass distribution. Let wheel $i$ spin about the unit axis $\hat{\mathbf{a}}_i$ (fixed in the body) with axial angular momentum $h_i$ relative to the body, and collect the axes as the columns of the distribution matrix $\mathbf{A}=[\hat{\mathbf{a}}_1\ \hat{\mathbf{a}}_2\ \hat{\mathbf{a}}_3\ \hat{\mathbf{a}}_4]$. The total angular momentum is

$$\mathbf{H}=\mathbf{I}\boldsymbol{\omega}+\mathbf{A}\mathbf{h}_w,$$

where $\mathbf{I}$ includes the wheels' mass as part of the body. Applying the transport theorem as before,

$$\mathbf{I}\dot{\boldsymbol{\omega}}=\boldsymbol{\tau}_{ext}-\mathbf{A}\dot{\mathbf{h}}_w-\boldsymbol{\omega}\times\left(\mathbf{I}\boldsymbol{\omega}+\mathbf{A}\mathbf{h}_w\right).$$

The term $-\mathbf{A}\dot{\mathbf{h}}_w$ is the reaction torque of the wheel motors on the body: to turn the body one way the motors accelerate the wheels the other. The term $-\boldsymbol{\omega}\times\mathbf{A}\mathbf{h}_w$ is the gyroscopic coupling of the stored wheel momentum. The simulator's `_rk4_step` implements this equation with the reaction torque folded into its torque argument and the coupling written as `cross(w, I @ w + h_b)` with `h_b = A @ h_wheel` [EOSAT1-SIM].

EOSAT-1's four wheels sit in a pyramid with azimuths 45°, 135°, 225° and 315° and an elevation of 30° above the X–Y plane [EOSAT1-CFG], so each axis is

$$\hat{\mathbf{a}}_i=\left(\cos30^\circ\cos\alpha_i,\ \cos30^\circ\sin\alpha_i,\ \sin30^\circ\right).$$

The bias speed is 1200 rpm with the signs $[+,-,+,-]$, which with the rotor inertia of $5.2\times10^{-5}$ kg m² is 6.535 mN m s per wheel. The body sum $\mathbf{A}\mathbf{h}_w$ is zero to rounding: the pattern $[+,-,+,-]$ is, up to scale, the null-space vector of $\mathbf{A}$, $(-0.5,\ 0.5,\ -0.5,\ 0.5)$, so the wheels store momentum without putting any into the body. Had all four spun at +1200 rpm, the body would carry 13.07 mN m s along +Z, and the orbit rate about +Y would cross it into a gyroscopic torque of 14.42 µN m about X, thirteen times the worst-case environmental disturbance sum of Chapter 4. The null-space bias costs nothing and avoids that.

### 3.4.2 Total momentum and its conservation

The total momentum $\mathbf{H}$ changes only under external torque. When the controller holds an attitude against a disturbance, the disturbance's angular impulse goes into the wheels, and when the AOCS slews the spacecraft the momentum moves from the wheels into the body and back. Momentum budgeting therefore works with $\mathbf{H}$ in inertial space, and a wheel cluster's job is to hold the difference between $\mathbf{H}$ and the body's own $\mathbf{I}\boldsymbol{\omega}$. Chapter 4 computes how fast the environment adds to $\mathbf{H}$, Chapter 6 the envelope of $\mathbf{A}\mathbf{h}_w$ that the cluster can hold, and Chapter 9 how the rods remove the excess.

---

## 3.5 Motion about the orbit frame

### 3.5.1 Linearised equations about LVLH

A nadir-pointing spacecraft holds an attitude fixed in the orbit frame, which itself rotates at $n$ about the orbit normal. The gravity-gradient torque on a body with nadir unit vector $\hat{\mathbf{z}}_B$ (expressed in body axes) at orbit radius $r$ is

$$\boldsymbol{\tau}_{gg}=3n^2\,\hat{\mathbf{z}}_B\times\mathbf{I}\hat{\mathbf{z}}_B,\qquad n^2=\frac{\mu}{r^3},$$

which Chapter 4 derives. Let small roll $\phi$, pitch $\theta$ and yaw $\psi$ describe the body attitude relative to the nominal frame, with roll about the velocity axis X, pitch about the orbit-normal axis Y and yaw about the vertical axis Z, and take the body axes as principal. Expressing the inertial rate as the relative rate plus the frame rate, substituting into Euler's equations with the gravity-gradient torque, and keeping first-order terms gives

$$I_x\ddot\phi+4n^2(I_y-I_z)\,\phi-n\,(I_x-I_y+I_z)\,\dot\psi=\tau_x,$$

$$I_y\ddot\theta+3n^2(I_x-I_z)\,\theta=\tau_y,$$

$$I_z\ddot\psi+n^2(I_y-I_x)\,\psi+n\,(I_x-I_y+I_z)\,\dot\phi=\tau_z.$$

The signs of the two coupling terms depend on the direction chosen for each axis; the stability conclusions do not. Pitch decouples. Roll and yaw are coupled through the orbit rate, because a roll angle seen from the rotating frame becomes a yaw angle a quarter of an orbit later.

### 3.5.2 Gravity-gradient stability (Lagrange and DeBra–Delp regions)

Define the inertia ratios

$$k_R=\frac{I_y-I_z}{I_x},\qquad k_Y=\frac{I_y-I_x}{I_z}.$$

Pitch is a harmonic oscillator, $\ddot\theta+3n^2\,(I_x-I_z)/I_y\,\theta=0$, stable when $I_x>I_z$, which is equivalent to $k_R>k_Y$. The roll–yaw pair has the characteristic equation

$$s^4+\left(1+3k_R+k_Rk_Y\right)n^2s^2+4k_Rk_Yn^4=0,$$

which is stable (all roots on the imaginary axis) when

$$k_Rk_Y>0,\qquad 1+3k_R+k_Rk_Y>0,\qquad \left(1+3k_R+k_Rk_Y\right)^2>16\,k_Rk_Y.$$

The conditions hold in two parts of the $(k_R,k_Y)$ plane. The **Lagrange region**, $I_y>I_x>I_z$ (both ratios positive, $k_R>k_Y$), is the configuration of a gravity-gradient boom: the minimum axis vertical, the maximum axis along the orbit normal. The **DeBra–Delp region** is a thin sliver with both ratios negative, in which the spacecraft is stable to first order only, without the energy argument that protects the Lagrange region; any dissipation can destabilise it. These results are classical, and NASA's monograph on gravitational torques gives the design practice that follows from them [NASA-SP-8024].

---

### Worked example 3.3 — Gravity-gradient stability of EOSAT-1 in its nominal attitude

**Inputs.** The diagonal of the configured (stowed) tensor and of the deployed estimate E1 `[EXTENSION]` from Worked example 3.1, and of the one-wing case; orbit rate $n=1.10365\times10^{-3}$ rad s⁻¹ at 513 km. In the nominal attitude roll is about body X, pitch about body Y (the orbit normal) and yaw about body Z.

**Method.** Compute $k_R$ and $k_Y$; solve the pitch and roll–yaw characteristic equations; as an independent route, linearise the full nonlinear equations (Euler's equations, the gravity-gradient torque and the 3-2-1 kinematics relative to the rotating frame) numerically by finite differences about the nominal equilibrium and compute the eigenvalues of the resulting 6 × 6 matrix. The script is `analysis/ch03_rigid_body.py`.

**Table 3.2** — EOSAT-1 gravity-gradient stability in the nominal attitude (`analysis/ch03_rigid_body.py`). Roots are in units of $n$.

| Case | $k_R$ | $k_Y$ | Pitch frequency | Roll–yaw roots | Verdict | Divergence e-fold time |
|---|---|---|---|---|---|---|
| Stowed (configured) | +0.500 | −0.500 | 1.549 $n$ (3675 s) | ±0.6166, ±1.6218 $i$ | roll–yaw unstable | 1469 s (0.26 orbit) |
| Deployed (E1) | −0.385 | −0.946 | 1.627 $n$ (3500 s) | ±0.7426 ± 0.8098 $i$ | roll–yaw unstable | 1220 s (0.22 orbit) |
| One wing failed | −0.104 | −0.894 | 1.617 $n$ (3521 s) | ±0.3309 ± 0.7072 $i$ | roll–yaw unstable | 2738 s (0.48 orbit) |

**Result.** In every configuration EOSAT-1's pitch is stable, because $I_x>I_z$ in each case, and its roll–yaw motion is unstable. Stowed, the product $k_Rk_Y$ is negative and one pair of roots is real: a yaw divergence that e-folds in 1469 s. Deployed, both ratios are negative, but the discriminant condition fails ($0.209^2<16\times0.364$), so the roots form a complex quartet with positive real parts, an oscillating divergence that e-folds in 1220 s. Figure 3.4 shows that none of the three points lies in either stable region. The nominal attitude is held entirely by the active controller; with the wheels off and no other torques, a nadir-pointed EOSAT-1 would depart from nadir within a fraction of an orbit.

![Figure 3.4](figures/out/fig_S4_03_4_gg_stability.png)

**Figure 3.4** — Gravity-gradient stability diagram with EOSAT-1's three configurations. The shaded areas are the Lagrange region (upper right) and the thin DeBra–Delp sliver; above the diagonal pitch is unstable.

*[Source: computed in `analysis/ch03_rigid_body.py`]*

**Sanity check.** The numerical linearisation reproduces the analytic roots to the four printed decimals in all three cases, and gives the pitch pair separately at the analytic frequency; the residual of the nonlinear equations at the equilibrium is zero, confirming that the nominal attitude is an equilibrium for a principal-axis body. In the limiting case of a symmetric body ($k_R=k_Y=0$) the analysis gives a zero pitch frequency and roll–yaw roots at $\pm i\,n$ and 0, the free nutation of a torque-free body seen from a frame rotating at $n$, as expected.

*[Source: computed in `analysis/ch03_rigid_body.py`]*

---

An Earth-observation spacecraft's layout is set by its imager, arrays and radiator, and gravity-gradient stability in the imaging attitude is rarely among the drivers, so the result is normal for the class. It matters for two reasons. It sets the behaviour of the spacecraft if the wheels stop: the attitude will not stay near nadir, and the safe mode must be able to recover from an arbitrary attitude, which EOSAT-1's DETUMBLE and COARSE_SUN chain is built to do. And the gravity-gradient torque in the nominal attitude, which is zero at the equilibrium of a principal-axis body, becomes a small steady torque when the products of inertia are kept: Chapter 4 finds 11.6 nN m in EOSAT-1's perfect nominal attitude, about 0.06 mN m s per orbit of secular wheel loading.

---

## 3.6 Flexible appendages: when rigid is not enough

The rigid model treats the deployed wings as part of a single rigid body. A real wing is a plate on a hinge with a spring and a latch, and it has bending and torsion modes. When the controller's bandwidth approaches the frequency of such a mode, the controller and the structure exchange energy: the wing's vibration feeds back into the attitude measurement, the controller responds, and the loop can go unstable or ring. Phadnis models nanosatellite deployables as tip masses with stiffness and damping and shows how their flexibility bounds the controller gain [PHADNIS-2018].

The common design rule is to keep the attitude-control bandwidth well below the first flexible mode, a factor of ten being a usual starting point, so that the structure looks rigid to the controller. EOSAT-1's highest configured bandwidth is FINE_POINT's $\omega_n$ = 0.08 rad s⁻¹; a tenfold separation needs the first wing mode above 0.80 rad s⁻¹, or 0.127 Hz. A deployed CubeSat panel's first mode is usually far above that, so the rigid model is likely to be adequate for the attitude loop, but the configuration does not define the wing's modes and this book does not invent them; S1, *Spacecraft Structures*, owns them. The wheels raise a second, separate question: at the 1200 rpm bias speed they rotate at 20 Hz, and any wheel imbalance excites the structure at that frequency and its harmonics. That belongs to the jitter budget, separate from control stability, and Chapter 11 treats it in the stability budget once the wheel imbalance (extension E6) is sourced.

---

## Summary

The quaternion kinematic equation $\dot{\mathbf{q}}=\tfrac12\mathbf{q}\otimes[\boldsymbol{\omega};0]$ preserves the unit norm exactly, but numerical integrators do not: at EOSAT-1's 0.5 s step and 1 ° s⁻¹, explicit Euler drifts by $10^{-3}$ in 52.5 s, Runge–Kutta loses only rounding, and the exponential map is exact for a constant rate. Renormalisation after each step, as the simulator does, makes the norm safe whatever the method.

EOSAT-1's configured inertia tensor (0.180, 0.150, 0.060 kg m²) is within 4 % of a uniform box of the stowed envelope. With the wings deployed the estimate E1 is 0.4259, 0.1391 and 0.3032 kg m², with $I_{zz}$ five times larger; finding S4-DR-02 records the consequences for controller gains, gravity-gradient torque and detumble, already registered in the series baseline as the missing deployed-wing inertia.

Euler's equations, extended for a wheel cluster to $\mathbf{I}\dot{\boldsymbol{\omega}}=\boldsymbol{\tau}_{ext}-\mathbf{A}\dot{\mathbf{h}}_w-\boldsymbol{\omega}\times(\mathbf{I}\boldsymbol{\omega}+\mathbf{A}\mathbf{h}_w)$, govern the truth model. The separation tumble at 14 ° s⁻¹ carries 34.21 mN m s, more than one wheel's capacity, and its polhode lies just on the maximum-axis side of the separatrix. Spin about the intermediate axis is unstable and, with dissipation, only spin about the major axis (X for EOSAT-1) survives. The $[+,-,+,-]$ bias pattern lies in the null space of the pyramid and puts no momentum into the body.

Linearised about the orbit frame, EOSAT-1's pitch is gravity-gradient stable in every configuration, and its roll–yaw motion is unstable stowed, deployed and with one wing failed, with divergence e-fold times between 0.22 and 0.48 orbit. The nominal attitude is held by the controller alone.

---

## Problems

**3.1** One wing fails to deploy and stays folded against the −Y face, inside the envelope. Compute the inertia tensor about the new centre of mass and the shift of the centre of mass. Which axis is now the major axis?
*Answer:* diag(0.2956, 0.1415, 0.1723) kg m² with no products in the uniform model; the centre of mass moves 28.7 mm towards +Y; the major axis is X.

**3.2** EOSAT-1 is spun about each principal axis in turn, with a small energy dissipation. Which spin survives, stowed and deployed, and why do the others not?
*Answer:* only spin about X, the major axis (0.180 kg m² stowed, 0.4259 kg m² deployed); dissipation at fixed momentum raises $|\mathbf{H}|^2/2T$ until the motion reaches the maximum-moment axis, and intermediate-axis spin is unstable even without dissipation.

**3.3** The four wheels run at 1200 rpm with the configured signs $[+,-,+,-]$. What net momentum do they put into the body? What if all four spin at +1200 rpm?
*Answer:* zero (the sign pattern is the null-space vector of $\mathbf{A}$); 13.07 mN m s along +Z.

**3.4** Derive the gyrostat equation that `aocs_basic._rk4_step` integrates. For the all-positive bias of Problem 3.3 and the nominal body rate $n$ about +Y, evaluate the gyroscopic torque $\boldsymbol{\omega}\times\mathbf{A}\mathbf{h}_w$ and compare it with the worst-case environmental disturbance sum of 1.12 µN m.
*Answer:* $\mathbf{I}\dot{\boldsymbol{\omega}}=\boldsymbol{\tau}_{ext}-\mathbf{A}\dot{\mathbf{h}}_w-\boldsymbol{\omega}\times(\mathbf{I}\boldsymbol{\omega}+\mathbf{A}\mathbf{h}_w)$; 14.42 µN m about +X, about 13 times the disturbance sum.

**3.5** A quaternion is integrated with explicit Euler at $h$ = 0.5 s and a constant 1 ° s⁻¹, without renormalisation. How long until its norm has drifted by $10^{-3}$?
*Answer:* 105 steps, 52.5 s.

**3.6** Linearise EOSAT-1's attitude dynamics about the nominal attitude for the stowed tensor and find the roll–yaw oscillation frequency and period, the pitch libration period and the divergence time constant.
*Answer:* roll–yaw oscillation 1.6218 $n$ (period 3510 s); pitch 1.549 $n$ (3675 s); divergence e-fold 1469 s.

**3.7** Using Phadnis's argument for flexible deployables, what is the lowest first-mode frequency of EOSAT-1's wings that keeps a tenfold separation from FINE_POINT's bandwidth?
*Answer:* 0.80 rad s⁻¹, 0.127 Hz.

**3.8** In Worked example 3.2, how does the tumble's angular momentum compare with one wheel's capacity and with the pyramid's envelope about Z (59.9 mN m s, Chapter 6)? How much momentum is left at the DETUMBLE exit rate of 0.5 ° s⁻¹ about the maximum axis?
*Answer:* 34.21 mN m s, 1.14 times one wheel and 57 % of the Z envelope; 1.573 mN m s at exit.

---

## References

Sources are listed in full in the volume's `SOURCES.md`; the keys used in this chapter are:

- [EOSAT1-BASELINE] Editor's series baseline, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026.
- [EOSAT1-CFG] EOSAT-1 simulator configuration, `sim/configs/eosat1/` (`aocs.yaml`, `geometry.yaml`, `eps.yaml`).
- [EOSAT1-SIM] EOSAT-1 simulator source, `aocs_basic.py` (`_rk4_step`), `smo_common/attitude.py`, tests `test_aocs_dynamics.py`.
- [MIT-1607-2009] Widnall, S., Deyst, J. and Greitzer, E., *16.07 Dynamics*, MIT OpenCourseWare, Fall 2009, Lectures 25–31.
- [NASA-SP-8024] NASA, *Spacecraft Gravitational Torques*, NASA SP-8024, May 1969.
- [PHADNIS-2018] Phadnis, M., "Attitude Dynamics Modeling of Nanosatellites with Flexible Deployable Structures", Small Satellite Conference, 2018.

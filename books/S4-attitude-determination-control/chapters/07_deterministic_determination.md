# Chapter 7 — Attitude from vector observations

> **Recommended background.** Chapter 2 (direction cosine matrices, quaternions and the EOSAT-1 convention: scalar-last, mapping ECI to body) and Chapter 5 (the error models of the coarse sun sensor, the magnetometer and the star trackers). This chapter uses the EOSAT-1 convention throughout: $\mathbf{C}$ maps inertial components to body components, $\mathbf{b} = \mathbf{C}\mathbf{r}$.

Two non-parallel directions known in both the body frame and an inertial frame fix the attitude completely. That fact underlies every deterministic attitude method: a spacecraft that measures the Sun and the magnetic field, and knows where both point in inertial space from an ephemeris and a field model, can compute its attitude in one step, with no history and no dynamics model. Deterministic solutions initialise filters, back them up when they diverge, run the coarse modes of most small spacecraft, and sit inside every star tracker. This chapter derives the classical two-vector solution (TRIAD), poses the general least-squares problem for any number of weighted vectors and solves it three ways, derives the covariance of the result and shows how it degrades as the vectors approach collinearity, and fuses the quaternions of two star trackers. The EOSAT-1 examples follow the coarse determination path the simulator flies in COARSE_SUN and test the gate it uses to reject ill-conditioned fixes.

## Learning objectives

By the end of this chapter, you will be able to:

1. Solve the two-vector attitude problem with TRIAD and state how its accuracy depends on vector order and separation angle.
2. Pose Wahba's problem and solve it with Davenport's q-method, QUEST and the singular value decomposition.
3. Compute the attitude covariance of a vector-based solution and its degeneracy as the vectors become collinear.
4. Fuse the attitudes of two star trackers optimally, and say when simple quaternion averaging is not enough.

---

## 7.1 The two-vector problem and TRIAD

Let $\mathbf{b}_1, \mathbf{b}_2$ be two unit vectors measured in the body frame and $\mathbf{r}_1, \mathbf{r}_2$ the same directions in the reference (inertial) frame. If the measurements were perfect, $\mathbf{b}_i = \mathbf{C}\mathbf{r}_i$ for both, and a third pair follows at once from the cross product, because a rotation preserves it: $\mathbf{b}_1\times\mathbf{b}_2 = \mathbf{C}(\mathbf{r}_1\times\mathbf{r}_2)$. Three pairs of linearly independent vectors determine a linear map. With noise, the two measured directions will not quite have the angle between them that the reference directions have, and the problem is overdetermined: two unit vectors carry four independent numbers, and an attitude has three.

TRIAD resolves the inconsistency by trusting one vector completely. It builds an orthonormal triad in each frame,

$$\mathbf{t}_1 = \mathbf{b}_1, \qquad \mathbf{t}_2 = \frac{\mathbf{b}_1\times\mathbf{b}_2}{|\mathbf{b}_1\times\mathbf{b}_2|}, \qquad \mathbf{t}_3 = \mathbf{t}_1\times\mathbf{t}_2$$

and the same from $\mathbf{r}_1, \mathbf{r}_2$ to give $\mathbf{s}_1, \mathbf{s}_2, \mathbf{s}_3$. Stacking each triad as the columns of a matrix, $\mathbf{M}_b = [\mathbf{t}_1\ \mathbf{t}_2\ \mathbf{t}_3]$ and $\mathbf{M}_r = [\mathbf{s}_1\ \mathbf{s}_2\ \mathbf{s}_3]$, the attitude is

$$\mathbf{C} = \mathbf{M}_b\mathbf{M}_r^T$$

which is orthogonal by construction, maps $\mathbf{r}_1$ exactly onto $\mathbf{b}_1$, and maps $\mathbf{r}_2$ into the plane of $\mathbf{b}_1$ and $\mathbf{b}_2$. All the information from the second vector about its angle to the first is discarded; only its azimuth about the first is used. The function `smo_common.attitude.triad(v1_body, v2_body, v1_ref, v2_ref)` in the EOSAT-1 code implements exactly these lines, with the first argument as the trusted vector.

### 7.1.1 Accuracy of TRIAD

The error of a TRIAD solution follows from the construction. Work in a frame with $\mathbf{e}_1$ along $\mathbf{b}_1$ and $\mathbf{e}_2$ in the plane of the two vectors, so that $\mathbf{b}_2 = (\cos\theta, \sin\theta, 0)$ for a separation angle $\theta$. Let each measured unit vector carry an isotropic error of standard deviation $\sigma_i$ per axis perpendicular to it. Write the attitude error as a small rotation vector $\boldsymbol{\delta}$.

- Rotation about $\mathbf{e}_2$ and $\mathbf{e}_3$ is set entirely by where $\mathbf{b}_1$ points, so those two components have variance $\sigma_1^2$ each.
- Rotation about $\mathbf{e}_1$ is set by the component of $\mathbf{b}_2$ out of the $\mathbf{e}_1$–$\mathbf{e}_2$ plane, divided by the lever arm $\sin\theta$. That component has two sources: the noise of $\mathbf{b}_2$ itself, variance $\sigma_2^2$, and the error in where $\mathbf{b}_1$ points. A rotation $\delta_3$ about $\mathbf{e}_3$ moves the plane's normal, and the relative out-of-plane displacement of $\mathbf{b}_2$ is $-\cos\theta\,\delta_3$, which TRIAD attributes to a rotation about $\mathbf{e}_1$.

Collecting terms, the covariance in this frame is

$$\mathbf{P}_{\mathrm{TRIAD}} = \begin{bmatrix} \dfrac{\sigma_2^2 + \sigma_1^2\cos^2\theta}{\sin^2\theta} & 0 & \dfrac{\sigma_1^2\cos\theta}{\sin\theta} \\ 0 & \sigma_1^2 & 0 \\ \dfrac{\sigma_1^2\cos\theta}{\sin\theta} & 0 & \sigma_1^2 \end{bmatrix}$$

At $\theta = 90°$ it reduces to $\mathrm{diag}(\sigma_2^2, \sigma_1^2, \sigma_1^2)$. As $\theta \to 0$ or 180° the rotation about $\mathbf{b}_1$ becomes unobservable and its variance grows as $1/\sin^2\theta$.

The script `analysis/ch07_vector_methods.py` checks the formula against 20 000 Monte Carlo draws for $\sigma_1 = \sigma_2 = 2°$:

**Table 7.1** — TRIAD error (1σ) from the covariance formula and from Monte Carlo, 2° noise on each vector.

| Separation | RSS error, formula | RSS error, Monte Carlo | Rotation about $\mathbf{b}_1$, formula | Same, Monte Carlo |
|---|---|---|---|---|
| 90° | 3.46° | 3.45° | 2.00° | 2.00° |
| 30° | 6.00° | 5.94° | 5.29° | 5.23° |
| 10° | 16.41° | 16.38° | 16.17° | 16.14° |

The agreement, within 1 % at every angle, confirms the derivation. Figure 7.1 plots the RSS error over the whole range of separation.

![Figure 7.1](figures/out/fig_S4_07_1_triad_angle.png)

**Figure 7.1** — TRIAD attitude error (1σ RSS) against the angle between the two vectors, 2° noise on each, from the covariance formula and Monte Carlo. The shaded bands are the angles the EOSAT-1 simulator's gate rejects.

### 7.1.2 Which vector goes first

The order matters only when the two vectors differ in accuracy. TRIAD puts the first vector's error on two axes and mixes both errors on the third, so the more accurate vector belongs first. With a magnetometer direction good to 0.1° and a coarse sun vector good to 2°, 60° apart, TRIAD with the field first gives an RSS error of 2.31°; with the Sun first, 3.06°. The EOSAT-1 code puts the field first (`att.triad(b, v, env['B_eci'], env['sun_hat'])` in `aocs_basic._tick_estimator`), which is the right order for the simulator, where the reference field is the same tilted dipole that generates the measurement and the field's direction is known to the magnetometer noise. In flight the reference field model is the larger error (Chapter 5), and Chapter 4 compares the simulator's tilted dipole with IGRF along the orbit; once the field-model error in direction exceeds the coarse sun sensor's 1.4–2°, the Sun belongs first.

---

## 7.2 Wahba's problem

### 7.2.1 The loss function and the attitude profile matrix

TRIAD uses two vectors and throws information away. The general problem, for $n$ vectors with positive weights $a_i$, is to find the rotation that minimises

$$L(\mathbf{C}) = \frac{1}{2}\sum_{i=1}^{n} a_i\,|\mathbf{b}_i - \mathbf{C}\mathbf{r}_i|^2$$

This is Wahba's problem. Expanding the square with $|\mathbf{b}_i| = |\mathbf{r}_i| = 1$,

$$L(\mathbf{C}) = \sum_i a_i - \sum_i a_i\,\mathbf{b}_i^T\mathbf{C}\mathbf{r}_i = \lambda_0 - \mathrm{tr}(\mathbf{C}\mathbf{B}^T)$$

with $\lambda_0 = \sum a_i$ and the **attitude profile matrix**

$$\mathbf{B} = \sum_i a_i\,\mathbf{b}_i\mathbf{r}_i^T$$

Minimising $L$ is maximising the gain $g(\mathbf{C}) = \mathrm{tr}(\mathbf{C}\mathbf{B}^T)$ over proper orthogonal matrices. All the measurement information enters through the nine numbers of $\mathbf{B}$. When the weights are chosen as $a_i = 1/\sigma_i^2$, the minimiser is the maximum-likelihood attitude for isotropic Gaussian errors on each measured direction, and the inverse variances are the usual weights for that reason.

### 7.2.2 Davenport's q-method

Write $\mathbf{C}$ in terms of the attitude quaternion $\mathbf{q} = (\mathbf{q}_v, q_4)$, scalar last, using the passive form of Chapter 2, $\mathbf{C}(\mathbf{q}) = (q_4^2 - \mathbf{q}_v^T\mathbf{q}_v)\mathbf{I} + 2\mathbf{q}_v\mathbf{q}_v^T - 2q_4[\mathbf{q}_v\times]$. Substituting into $g$ gives a quadratic form,

$$g(\mathbf{q}) = \mathbf{q}^T\mathbf{K}\mathbf{q}, \qquad \mathbf{K} = \begin{bmatrix}\mathbf{S} - \sigma\mathbf{I} & \mathbf{z} \\ \mathbf{z}^T & \sigma\end{bmatrix}$$

with

$$\mathbf{S} = \mathbf{B} + \mathbf{B}^T, \qquad \sigma = \mathrm{tr}\,\mathbf{B}, \qquad \mathbf{z} = (B_{23} - B_{32},\ B_{31} - B_{13},\ B_{12} - B_{21})^T$$

$\mathbf{K}$ is a symmetric, traceless $4\times 4$ matrix, Davenport's matrix. Maximising $\mathbf{q}^T\mathbf{K}\mathbf{q}$ subject to $\mathbf{q}^T\mathbf{q} = 1$ with a Lagrange multiplier gives $\mathbf{K}\mathbf{q} = \lambda\mathbf{q}$: the optimal quaternion is the eigenvector of $\mathbf{K}$ with the largest eigenvalue, and the gain at the optimum is that eigenvalue, $\lambda_{\max}$. The loss at the optimum is $\lambda_0 - \lambda_{\max}$, which is zero for perfect data and grows with the inconsistency of the measurements; it is a useful test statistic for a bad measurement.

Problem 7.2 works a hand case that shows the structure: three orthogonal reference vectors, equal weights $1/3$, and a body rotated 90° about $z$. The trace of $\mathbf{B}$ is 0.3333, $\lambda_{\max}$ is 1.0000, equal to $\lambda_0$ as noise-free data requires, and the eigenvector is $\mathbf{q} = (0, 0, 0.7071, 0.7071)$.

### 7.2.3 QUEST and its characteristic equation

The q-method needs a symmetric eigen-decomposition, which was expensive on early flight computers. QUEST avoids it by noting that $\lambda_{\max}$ is close to $\lambda_0$ for good data and finding it from the characteristic equation of $\mathbf{K}$ by Newton's method starting from $\lambda_0$. The characteristic polynomial can be written in terms of $\mathbf{S}$, $\sigma$ and $\mathbf{z}$ as

$$f(\lambda) = (\lambda^2 - a)(\lambda^2 - b) - c\lambda + c\sigma - d = 0$$

with $a = \sigma^2 - \kappa$, $b = \sigma^2 + \mathbf{z}^T\mathbf{z}$, $c = \Delta + \mathbf{z}^T\mathbf{S}\mathbf{z}$, $d = \mathbf{z}^T\mathbf{S}^2\mathbf{z}$, where $\Delta = \det\mathbf{S}$ and $\kappa = \mathrm{tr}(\mathrm{adj}\,\mathbf{S})$. Given $\lambda_{\max}$, the quaternion follows in closed form from the Rodrigues (Gibbs) vector,

$$\mathbf{q} \propto \begin{bmatrix}\mathbf{x} \\ \gamma\end{bmatrix}, \qquad \mathbf{x} = (\alpha\mathbf{I} + \beta\mathbf{S} + \mathbf{S}^2)\mathbf{z}, \qquad \gamma = (\lambda + \sigma)\alpha - \Delta$$

with $\alpha = \lambda^2 - \sigma^2 + \kappa$ and $\beta = \lambda - \sigma$. A few Newton steps converge to machine precision for any reasonable data set. The closed form has a singularity when the attitude is a 180° rotation from the reference ($\gamma \to 0$), which flight implementations avoid by solving in a rotated reference frame and rotating back.

### 7.2.4 The SVD method

A third route needs no quaternions. Take the singular value decomposition $\mathbf{B} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^T$. The gain is $\mathrm{tr}(\mathbf{C}\mathbf{V}\boldsymbol{\Sigma}\mathbf{U}^T) = \mathrm{tr}(\mathbf{U}^T\mathbf{C}\mathbf{V}\boldsymbol{\Sigma})$, and since $\mathbf{U}^T\mathbf{C}\mathbf{V}$ is orthogonal, the trace is largest when it is the identity, subject to the determinant being $+1$:

$$\mathbf{C} = \mathbf{U}\,\mathrm{diag}(1, 1, \det\mathbf{U}\det\mathbf{V})\,\mathbf{V}^T$$

The SVD is numerically the most stable of the three and the most expensive; its singular values also give the observability directly, since a singular value near zero means a direction about which the vectors do not constrain the attitude.

### 7.2.5 Checking the solvers

With noise-free data the four methods must return the same attitude. The script draws a random attitude and three random reference vectors with weights 0.5, 0.3 and 0.2 and compares each solution with the truth by the Frobenius norm of the matrix difference: TRIAD $4.4\times 10^{-16}$, q-method $2.7\times 10^{-15}$, QUEST $1.5\times 10^{-16}$, SVD $4.7\times 10^{-16}$. All four agree to machine precision, which checks the implementations and the convention (the q-method's $\mathbf{K}$ is built for the passive, ECI-to-body quaternion of EOSAT-1).

### 7.2.6 The loss as a consistency test

The minimum loss $L^* = \lambda_0 - \lambda_{\max}$ is more than a by-product. With weights $a_i = 1/\sigma_i^2$ and Gaussian errors of the assumed size, each measured direction contributes two independent squared errors and the attitude absorbs three, so $2L^*$ follows a chi-square distribution with $2n - 3$ degrees of freedom. For the two-vector case that is one degree of freedom, mean 1 and 95th percentile 3.84. A value far above the distribution says a measurement is wrong (a CSS head reading albedo, a magnetometer saturated by a torquer); a mean well below 1 says the weights are pessimistic.

In Worked example 7.1 below, $2L^*$ over the sunlit arc has a mean of 0.25 and a 95th percentile of 1.06. The low mean is the expected one: with the field nearly exact, the loss sees only the component of the Sun error that changes the Sun–field angle, one axis of the CSS error, which with the Sun on the +X face normal is $1.35°/\sqrt{2}$ per axis; weighted as 2°, that predicts a mean of $(0.95/2)^2$ = 0.23. The test confirms numerically what Chapter 5 found from the sensor model: the 2° assumed for the CSS is conservative by a factor of about two in standard deviation in this attitude. A flight implementation would use the statistic to reject outliers at, for example, the 99.9 % point of $\chi^2_1$, after the weights had been checked against flight data in commissioning.

### 7.2.7 Simultaneity

The vectors of one solution must describe the same instant. If the Sun vector and the field are sampled $\Delta t$ apart while the body turns at rate $\omega$, the solution carries an error of up to $\omega\Delta t$ about an axis perpendicular to the rotation. At the DETUMBLE exit rate of 0.5 ° s⁻¹ a 100 ms skew costs 0.050°, small against the CSS error; in a tumble at 14 ° s⁻¹ it is 1.4°, comparable. Magnetorquer time-sharing (Chapter 6) introduces exactly such a skew, because the magnetometer is sampled in the off-window while the sun sensors may be read at any time; the fix is to time-tag every measurement and either sample the sensors together or propagate one vector to the other's time with the gyro rate.

---

## 7.3 Accuracy and observability

### 7.3.1 Covariance of the estimate

For isotropic errors on each measured direction and weights $a_i = 1/\sigma_i^2$, the Fisher information about a small attitude error $\boldsymbol{\delta}$ is

$$\mathbf{F} = \sum_i \frac{1}{\sigma_i^2}\left(\mathbf{I} - \mathbf{b}_i\mathbf{b}_i^T\right)$$

because a measured direction tells nothing about rotation about itself (the projector removes that axis) and tells about the two perpendicular axes with information $1/\sigma_i^2$ each. The covariance of the optimal (q-method, QUEST or SVD) estimate is $\mathbf{P} = \mathbf{F}^{-1}$. For two vectors this is never worse than TRIAD's and is equal to it when one vector is much more accurate than the other. With the 0.1° field and 2° Sun vectors at 60°, the optimal RSS error is 2.31°, the same as TRIAD with the field first; for two equal 2° vectors 30° apart it is 5.83°, against TRIAD's 6.00°. Over the range that matters for coarse determination the gain from the optimal methods over a correctly ordered TRIAD is small; their advantages are that they take any number of vectors and need no ordering decision.

The same information matrix shows the degeneracy. If all the $\mathbf{b}_i$ are parallel, $\mathbf{F}$ has a zero eigenvalue along their common direction and $\mathbf{P}$ is infinite about it. For two vectors at angle $\theta$, the smallest eigenvalue of $\mathbf{F}$ is proportional to $\sin^2\theta$, as the TRIAD analysis found.

### 7.3.2 Collinear vectors and the EOSAT-1 TRIAD gate

The EOSAT-1 code computes TRIAD only when $|\hat{\mathbf{s}}\times\hat{\mathbf{B}}| > 0.17$, using the reference Sun and field directions (`aocs_basic._tick_estimator`). The gate admits separations between 9.8° and 170.2°. From Table 7.1 and Figure 7.1, at the gate edge a 2° vector error becomes an error of order 15–20° about the trusted vector, and the code's response to a fix far from the current estimate is to re-initialise the filter on it with a 1.5° σ, so the gate is what stops a near-collinear geometry from throwing the estimate away.

### Worked example 7.1 — Coarse determination in COARSE_SUN over an orbit

*Inputs.* Orbit and Sun of `analysis/ch05_env.py` on 4 April (minimum |β|, longest eclipse); COARSE_SUN attitude, +X to the Sun, from `smo_common.attitude.sun_frame_dcm`; CSS model of Chapter 5 (six cosine heads, 0.02 noise, difference and normalise); magnetometer noise 50 nT per axis; the simulator's tilted-dipole field as both truth and reference; samples every 5 s over one orbit.

*Method.* At each sunlit sample, three solutions: TRIAD with the field first (the simulator's order), TRIAD with the Sun first, and the q-method with weights $1/\sigma^2$ ($\sigma_B$ = 50 nT divided by the field magnitude; $\sigma_s$ = 2°, the MEKF's CSS value). Error against the true attitude. The gate test at every sample.

*Result* (`analysis/ch07_vector_methods.py`).

**Table 7.2** — Coarse attitude error over one sunlit orbit arc in COARSE_SUN (all fixes passed the gate).

| Solution | RMS error | 95th percentile |
|---|---|---|
| TRIAD, field first | 1.48° | 3.17° |
| TRIAD, Sun first | 1.78° | 3.49° |
| q-method, weighted | 1.48° | 3.17° |

The orbit is sunlit for 63.3 % of its length; the Sun–field angle stays between 21.7° and 161.4°; the gate rejected no fix.

*Sanity check.* With the field direction known to 0.06–0.12° (50 nT over 49.5–24.7 µT), nearly all the error is rotation about the field, set by the CSS error divided by the sine of the separation; the 1.36° per-axis CSS error of Chapter 5 at a typical separation of 60–90° gives about 1.4–1.6°, as found. The weighted q-method reproduces field-first TRIAD to the quoted precision because the field is twenty times more accurate than the Sun vector, the limit in which the two methods coincide.

### Worked example 7.2 — How often does the gate reject a fix?

*Inputs.* As Worked example 7.1, over one full day at each β extreme, sampled every 30 s.

*Method.* At each sample, eclipse status and the gate test; the fraction of the day without a TRIAD fix is the eclipse fraction plus the fraction of sunlit samples the gate rejects.

*Result* (`analysis/ch07_vector_methods.py`, Figure 7.2). On 4 April (β = −20.8°) the eclipse fraction is 36.6 %, the gate rejects 0.00 % of the day, and the smallest Sun–field angle is 19.1°. On 10 December (β = −31.2°) the figures are 35.9 %, 0.00 % and 29.9°. EOSAT-1 has no coarse fix for 35.9–36.6 % of each day, and all of that is eclipse.

![Figure 7.2](figures/out/fig_S4_07_2_sun_field_angle.png)

**Figure 7.2** — Angle between the Sun and geomagnetic-field directions over one EOSAT-1 day at minimum |β|, with the simulator's TRIAD gate (9.8° and 170.2°) and eclipse marked.

*Sanity check.* The eclipse fractions sit inside O1's yearly range of 0.351 to 0.372 from `sim/tools/power_budget.py`, computed independently. The Sun–field angle oscillates at about twice the orbit rate, because the dipole field direction turns through about 720° per orbit in a near-polar orbit while the Sun is nearly fixed; its envelope drifts over the day as the Earth turns the tilted dipole under the orbit.

For EOSAT-1 the gate is a safeguard that never trips in this orbit: the Sun–field geometry of a 10:00 SSO keeps the two directions at least 19° apart. The same calculation for other local times of the node shows where it matters. A dawn–dusk orbit (06:00) keeps the two directions at least 59.9° apart and the gate never trips; a noon–midnight orbit (12:00), whose Sun line lies in the orbit plane where the field turns, brings them within 0.3° of each other and the gate rejects 4.44 % of the sunlit fixes. The real limitation of EOSAT-1's coarse path is eclipse: a third of every orbit with no Sun, during which the estimator propagates on the gyros with magnetometer-only vector updates (the code applies field updates whenever the magnetometer is valid), which constrain only two axes. Chapter 8 quantifies the growth.

---

## 7.4 Combining two star trackers

### 7.4.1 Optimal fusion

A star tracker is a vector-observation device inside: it solves a small Wahba problem for the stars in its field and outputs a quaternion with an anisotropic error, small about the two axes perpendicular to its boresight and larger about it (Chapter 5). Two trackers with different boresights complement each other, because each tracker's poor roll axis is a good cross-axis of the other.

If tracker $k$'s attitude error has covariance $\mathbf{P}_k$ in body axes, which for a tracker whose axes are the columns of $\mathbf{M}_k$ is

$$\mathbf{P}_k = \mathbf{M}_k\,\mathrm{diag}(\sigma_c^2, \sigma_c^2, \sigma_r^2)\,\mathbf{M}_k^T$$

then the minimum-variance combination of two independent small-angle errors $\boldsymbol{\delta}_1, \boldsymbol{\delta}_2$ is the information-weighted mean,

$$\hat{\boldsymbol{\delta}} = \mathbf{P}_f\left(\mathbf{P}_1^{-1}\boldsymbol{\delta}_1 + \mathbf{P}_2^{-1}\boldsymbol{\delta}_2\right), \qquad \mathbf{P}_f = \left(\mathbf{P}_1^{-1} + \mathbf{P}_2^{-1}\right)^{-1}$$

In practice the fused attitude is formed by expressing both tracker quaternions as small rotations from a common prior (either tracker, or the filter's estimate), combining them this way, and applying the result. The same information sum is what an MEKF does if both trackers' quaternions are processed as measurements in the same step (Chapter 8).

### 7.4.2 Quaternion averaging

When the errors are isotropic, or only a scalar weight per quaternion is known, a simpler method applies. Markley and colleagues showed that the weighted average quaternion that minimises the weighted sum of squared attitude distances is the eigenvector, with the largest eigenvalue, of

$$\mathbf{M} = \sum_k w_k\,\mathbf{q}_k\mathbf{q}_k^T$$

the same eigenvector structure as the q-method, and that it is insensitive to the sign ambiguity of quaternions because $\mathbf{q}\mathbf{q}^T = (-\mathbf{q})(-\mathbf{q})^T$ [MARKLEY-2007]. The method is optimal for scalar weights. For two trackers with strongly anisotropic errors in different body directions, scalar weights cannot express that ST1 should be trusted about X and Y and ST2 about Z, and the average is far from optimal.

### Worked example 7.3 — Fusing EOSAT-1's two star trackers

*Inputs.* NEA 6″ cross-boresight and 40″ about the boresight, 1σ (`aocs.yaml sensors.star_tracker`); ST1 boresight +Z, ST2 boresight (0, 0.707, 0.707) (`geometry.yaml`).

*Method.* Body-frame covariance of each tracker and the information-weighted fusion; a 20 000-draw Monte Carlo of the fusion and of equal-weight quaternion averaging (MARKLEY-2007 eigenvector method) on the same draws (`analysis/ch07_vector_methods.py`, Figure 7.3).

*Result.*

**Table 7.3** — Attitude error (1σ, NEA only) of each EOSAT-1 star tracker, of their optimal fusion, and of equal-weight quaternion averaging.

| Solution | About X | About Y | About Z | Worst axis | RSS |
|---|---|---|---|---|---|
| ST1 alone | 6.00″ | 6.00″ | 40.00″ | 40.00″ | 40.89″ |
| ST2 alone | 6.00″ | 28.60″ | 28.60″ | 40.00″ | 40.89″ |
| Fused, analytic | 4.24″ | 5.82″ | 9.79″ | 10.42″ | 12.15″ |
| Fused, Monte Carlo | 4.28″ | 5.84″ | 9.78″ | — | — |
| Equal-weight average | 4.28″ | 14.74″ | 24.62″ | — | 29.01″ |

![Figure 7.3](figures/out/fig_S4_07_3_dual_st.png)

**Figure 7.3** — One-sigma attitude error ellipses for ST1 alone, ST2 alone and the fused pair, in the body Y–Z and X–Z planes (NEA only).

*Sanity check.* Body X is a cross-boresight axis of both trackers, so the fused X error is $6/\sqrt{2}$ = 4.24″ exactly. ST2's roll axis is at 45° between Y and Z, so its 40″ spreads equally onto both as 28.6″ ($40/\sqrt{2}$ combined with 6″ in quadrature gives 28.6″). The Monte Carlo reproduces the analytic RSS within 0.2 %. Equal-weight averaging halves the variance of each axis's error only where the two trackers are equally good, and leaves Y and Z at 14.7″ and 24.6″.

The result has limits that matter for Chapter 11. The fusion reduces the NEA part of the error only; each tracker also carries a 15″ misalignment and a 3″ low-frequency error that the fusion averages but cannot remove, and they set a floor of order 15″ per axis unless the misalignment is calibrated (Chapter 15). And the EOSAT-1 estimator, as coded, uses only the selected tracker (`st_selected`); fusing both, either here or by processing both quaternions in the MEKF, is a design option the configuration does not take. With the datasheet's 45° baffle (E4), ST1 is blinded for about a fifth of every orbit, and over that arc the attitude falls back to ST2 alone, with its 28.6″ about Y and Z.

### 7.4.3 Relative alignment of two trackers

Two trackers looking at the sky at the same instant give two estimates of one attitude, and their difference $\mathbf{q}_1^{-1}\otimes\mathbf{q}_2$ is a measurement of the relative misalignment between them plus noise. One pair of EOSAT-1 fixes measures the relative alignment with covariance $\mathbf{P}_1 + \mathbf{P}_2$, whose worst axis is 52.4″ (1σ, NEA only); averaging $N$ pairs reduces that by $\sqrt{N}$, so 2742 pairs, about 46 minutes at 1 Hz with neither tracker blinded, pin the relative alignment to 1″. That calibrates one tracker against the other; aligning either with the payload boresight needs ground targets (Chapter 15). It also needs both trackers powered and tracking together, which the simulator allows (`st_power` for each unit) but its estimator does not use.

### 7.4.4 Where to cant the second tracker

ST2's cant decides both its Sun geometry and how well it complements ST1. Rotating ST2's boresight from +Z towards +Y by an angle $c$ improves the fused worst axis as $c$ grows, because ST2's roll axis moves away from ST1's. The Sun limits the cant from below: ST2's minimum Sun angle in nadir pointing is $c + |\beta|$, so with a 45° exclusion and $|\beta| \ge 20.75°$, ST2 is never blinded for $c \ge$ 24.2°. The Earth limits it from above: ST2's boresight is $180° - c$ from nadir, the Earth's angular radius at 513 km is 67.8°, and a 25° Earth exclusion needs $c \le$ 87.2°. Within that window the fused worst-axis error falls from 16.67″ at 24° to 10.42″ at 45°, 8.21″ at 60° and 6.09″ at 87°.

**Table 7.4** — Fused worst-axis error (1σ, NEA only) against the cant of ST2.

| Cant of ST2 | 24° | 45° (configured) | 60° | 87° | 90° |
|---|---|---|---|---|---|
| Worst-axis error | 16.67″ | 10.42″ | 8.21″ | 6.09″ | 5.93″ |

The configured 45° keeps ST2 never less than 65.8° from the Sun and the limb 67.2° from its boresight, with margin for slews; a larger cant would buy better roll knowledge at the cost of Earth-limb margin in off-nadir attitudes. Problem 7.5 asks for the trade.


---

## 7.5 EOSAT-1's coarse determination path

The coarse path of the EOSAT-1 estimator, as the simulator implements it in `aocs_basic._tick_estimator`, runs whenever no star tracker is aiding the filter. It applies in DETUMBLE and early COARSE_SUN, and in any mode in which the trackers are off or blinded. Read line by line, it does four things.

1. If both the CSS and the magnetometer are valid and the reference vectors pass the 0.17 gate, it computes a TRIAD attitude with the field first and converts it to a quaternion.
2. If the filter is not initialised, or its knowledge 3σ exceeds 5°, or the TRIAD attitude is more than 10° from the current estimate, it re-initialises the filter on the TRIAD quaternion with an attitude σ of 1.5° per axis. The comment in the code states the reason: the vector-update linearisation is invalid at large errors, so the algebraic solution is used instead.
3. Otherwise it applies the Sun vector and the field vector as two separate vector updates to the MEKF, each with a 2° σ (Chapter 8 derives the update).
4. In eclipse the CSS is invalid, no TRIAD is possible, and only the field update is applied, which constrains the two axes perpendicular to the field.

**Table 7.5** — Parameters of the EOSAT-1 coarse determination path (`aocs_basic._tick_estimator`, `aocs_estimator.MEKF6`).

| Parameter | Value | Effect |
|---|---|---|
| TRIAD vector order | Field first, Sun second | Correct while the field reference is exact (simulator); reverse when the field-model error exceeds the CSS error |
| Geometry gate | $\lvert\hat{\mathbf{s}}\times\hat{\mathbf{B}}\rvert$ > 0.17 (9.8° to 170.2°) | Never trips at 10:00 LTAN (minimum separation 19.1°) |
| Snap condition | Not initialised, or knowledge 3σ > 5°, or TRIAD > 10° from estimate | Re-initialises on TRIAD |
| Attitude σ at snap | 1.5° per axis | Against 1.48° RMS total found in Worked example 7.1 |
| Vector update σ | 2° for Sun and field | Sun: conservative against 1.36° per axis; field: very conservative against 0.06–0.12° |
| Eclipse | Field update only | Two axes constrained; rotation about the field drifts on the gyros |

Once COARSE_SUN has settled below 0.25 ° s⁻¹ with a tracker tracking five or more stars, the tracker takes over even in COARSE_SUN; that change was made so that gyro calibration could run before the wheels were enabled (manual `02_aocs.md` §7).

The configured 1.5° σ at re-initialisation is consistent with Worked example 7.1's 1.48° RMS total error; as a per-axis figure it is conservative, since most of the error lies about one axis. The configured 2° for the CSS update is conservative against the 1.36° per axis found in Chapter 5. The path has no estimate of the field model's error, which the simulator does not need because its reference and truth fields are the same model. A flight implementation would carry the field-model error in the magnetometer's σ, and then the order of TRIAD and the weights of the q-method would change as §7.1.2 described.

---

## Summary

Two non-parallel vectors fix an attitude. TRIAD builds an orthonormal triad from each pair and trusts the first vector completely; its error about that vector grows as $1/\sin\theta$ with the separation $\theta$, and the more accurate vector belongs first. Wahba's problem generalises to any number of weighted vectors through the attitude profile matrix $\mathbf{B}$; Davenport's q-method takes the dominant eigenvector of a $4\times 4$ matrix built from it, QUEST finds the same answer by Newton iteration on the characteristic equation, and the SVD method finds it from the singular vectors of $\mathbf{B}$. All four agree to machine precision on noise-free data. The covariance of the optimal solution is the inverse of $\sum(\mathbf{I} - \mathbf{b}_i\mathbf{b}_i^T)/\sigma_i^2$. On EOSAT-1, the coarse Sun–field path gives about 1.5° RMS in COARSE_SUN, its 0.17 gate never rejects a fix in this orbit, and the coarse path's real gap is the 36 % of each day spent in eclipse. Fusing the two star trackers optimally cuts the worst-axis NEA error from 40″ to 10.4″, which scalar quaternion averaging cannot do.

---

## Problems

**7.1 TRIAD order.** A magnetometer direction good to 0.1° and a Sun vector good to 2° are 60° apart. Compute the RSS TRIAD error with each vector first and the error of the optimal two-vector solution. When does the order not matter?

**7.2 q-method by hand.** Three noiseless reference vectors along the inertial axes are observed by a body rotated 90° about $z$, with weights 1/3 each. Form $\mathbf{B}$, $\mathbf{K}$, and find $\lambda_{\max}$ and the quaternion.

**7.3 q-method against QUEST.** Show that QUEST's $\lambda_{\max}$ is the q-method's largest eigenvalue, and compare the main cost of each (an eigen-decomposition of a $4\times 4$ symmetric matrix against a few Newton steps and one $3\times 3$ solve). Which would you fly on a 50 MHz processor, and which on an 80 MHz LEON3-class OBC running other tasks?

**7.4 TRIAD at 30°.** Two vectors with 2° noise each are 30° apart. Find the TRIAD RSS error and the optimal two-vector RSS error.

**7.5 Cant of ST2.** Using Table 7.4 and the limits of §7.4.4, choose a cant for ST2 that keeps a 10° margin on both the Sun (45° exclusion, minimum |β|) and the Earth limb (25° exclusion), and state the fused worst-axis error.

**7.6 Coarse outage.** What fraction of a day does EOSAT-1 lack a TRIAD fix at each β extreme, and why? What does the estimator do over those arcs?

### Answers

7.1 Field first 2.31°; Sun first 3.06°; optimal 2.31°. The order does not matter when the two vectors have equal accuracy. 7.2 $\mathrm{tr}\,\mathbf{B}$ = 0.3333; $\lambda_{\max}$ = 1.0000; $\mathbf{q}$ = (0, 0, 0.7071, 0.7071). 7.3 Identical by construction; QUEST is cheaper per solution and suits the smaller processor, with the 180° singularity handled by sequential rotation; on the OBC either fits. 7.4 TRIAD 6.00°; optimal 5.83°. 7.5 Sun margin needs $c \ge$ 34.2°, Earth margin $c \le$ 77.2°; any cant in that window, for example 60° with 8.21″ worst axis. 7.6 36.6 % on 4 April and 35.9 % on 10 December, all eclipse (the gate rejects nothing); the filter propagates on the gyros with field-only vector updates.

---

## References

Inline keys refer to the volume's `SOURCES.md`.

- [MARKLEY-2007] Markley, Cheng, Crassidis and Oshman, "Quaternion Averaging", NASA Goddard, NTRS 20070017872 (2007).
- [SOLA-2017] Solà, "Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508 (2017), for the quaternion conventions referred to in §7.2.2.
- [BASILISK] Basilisk astrodynamics framework documentation, attitude-determination modules (for example CSSEst), as an open implementation of coarse-sun-sensor attitude estimation.
- EOSAT-1 configuration and simulator source [EOSAT1-CFG], [EOSAT1-SIM].
- Further reading (closed; cited for no content): Markley, F. L. and Crassidis, J. L., *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014, doi:10.1007/978-1-4939-0802-8, which reviews TRIAD, Wahba's problem and QUEST (`SOURCES.md` §11).

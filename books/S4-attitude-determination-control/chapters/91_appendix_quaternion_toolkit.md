# Appendix A — Quaternion and rotation toolkit

This appendix collects the rotation identities the book uses, in the EOSAT-1 convention of Chapter 2 §2.6, so that a reader working a problem or reading the simulator's code has them in one place. Every identity below was checked numerically on 2000 random attitudes by `analysis/ch91_identities_check.py`, which implements each formula independently and compares the core ones with the simulator's `smo_common.attitude`; the residual of each check is listed in Section A.10. Derivations are in Chapter 2 (representations), Chapter 3 (kinematics) and Chapter 8 (error states); Solà's open notes give the same algebra in the Hamilton active convention with the scalar first [SOLA-2017], and Markley et al. give the averaging method [MARKLEY-2007].

---

## A.1 The convention

EOSAT-1 writes a quaternion with the scalar last,

$$
\mathbf{q} = \begin{bmatrix}\mathbf{q}_v \\ q_w\end{bmatrix} = \begin{bmatrix} q_x & q_y & q_z & q_w\end{bmatrix}^{T},
$$

uses the Hamilton product ($ij = k$), and gives it a passive meaning: $\mathbf{C}(\mathbf{q})$ maps the components of a vector in the reference frame (ECI, unless stated) to its components in the body frame,

$$
\mathbf{v}_B = \mathbf{C}(\mathbf{q})\,\mathbf{v}_I .
$$

Telemetry 0x0200–0x0203 (attitude), 0x02A0–0x02A3 (estimate) and 0x02AB–0x02AE (reference) all follow it (`geometry.yaml`, `quaternion: xyzw, eci_to_body`).

## A.2 Products, conjugate and norm

**Product.** For $\mathbf{p} = [\mathbf{p}_v;\,p_w]$ and $\mathbf{q} = [\mathbf{q}_v;\,q_w]$,

$$
\mathbf{p}\otimes\mathbf{q} = \begin{bmatrix} p_w\mathbf{q}_v + q_w\mathbf{p}_v + \mathbf{p}_v\times\mathbf{q}_v \\ p_w q_w - \mathbf{p}_v\cdot\mathbf{q}_v \end{bmatrix} .
$$

The product is associative and not commutative; $\mathbf{p}\otimes\mathbf{q} - \mathbf{q}\otimes\mathbf{p} = [2\,\mathbf{p}_v\times\mathbf{q}_v;\,0]$.

**Conjugate and inverse.** $\mathbf{q}^{*} = [-\mathbf{q}_v;\,q_w]$; for a unit quaternion $\mathbf{q}^{-1} = \mathbf{q}^{*}$ and $\mathbf{q}\otimes\mathbf{q}^{-1} = [\mathbf{0};\,1]$. $(\mathbf{p}\otimes\mathbf{q})^{*} = \mathbf{q}^{*}\otimes\mathbf{p}^{*}$.

**Norm.** $\|\mathbf{q}\|^2 = \mathbf{q}_v\cdot\mathbf{q}_v + q_w^2 = 1$ for an attitude. Numerical integration drifts from 1; the simulator renormalises after every step (Chapter 3).

**Matrix forms.** The product can be written as a matrix acting on either factor. With

$$
\boldsymbol{\Xi}(\mathbf{q}) = \begin{bmatrix} q_w\mathbf{I}_3 + [\mathbf{q}_v\times] \\ -\mathbf{q}_v^{T}\end{bmatrix},
$$

$\mathbf{q}\otimes[\boldsymbol{\omega};\,0] = \boldsymbol{\Xi}(\mathbf{q})\,\boldsymbol{\omega}$, which is the form used in the kinematics (A.6). Here $[\mathbf{a}\times]$ is the skew-symmetric matrix with $[\mathbf{a}\times]\mathbf{b} = \mathbf{a}\times\mathbf{b}$.

## A.3 Quaternion and direction cosine matrix

**From quaternion to DCM.**

$$
\mathbf{C}(\mathbf{q}) = \left(q_w^2 - \mathbf{q}_v\cdot\mathbf{q}_v\right)\mathbf{I}_3 + 2\,\mathbf{q}_v\mathbf{q}_v^{T} - 2\,q_w[\mathbf{q}_v\times] .
$$

Written out, this is the matrix in `smo_common.attitude.quat_to_dcm`. $\mathbf{C}$ is orthonormal ($\mathbf{C}\mathbf{C}^T = \mathbf{I}$, $\det\mathbf{C} = +1$), and $\mathbf{C}(-\mathbf{q}) = \mathbf{C}(\mathbf{q})$ because every term is quadratic in $\mathbf{q}$.

**Vector rotation with quaternions.** In this convention the passive transformation is

$$
\begin{bmatrix}\mathbf{v}_B\\ 0\end{bmatrix} = \mathbf{q}^{*}\otimes\begin{bmatrix}\mathbf{v}_I\\ 0\end{bmatrix}\otimes\mathbf{q} .
$$

**Composition.** If $\mathbf{q}_{BA}$ maps frame A to frame B and $\mathbf{q}_{CB}$ maps B to C, then

$$
\mathbf{C}(\mathbf{p}\otimes\mathbf{q}) = \mathbf{C}(\mathbf{q})\,\mathbf{C}(\mathbf{p}),\qquad \mathbf{q}_{CA} = \mathbf{q}_{BA}\otimes\mathbf{q}_{CB} .
$$

The quaternion chain is written in the reverse order of the DCM chain. This is the identity most often violated when code from a different convention is reused.

**From DCM to quaternion (Shepperd's method).** Form the four candidates $C_{11}$, $C_{22}$, $C_{33}$ and $\mathrm{tr}\,\mathbf{C}$ and pick the largest, so that the square root below is of a number at least 1. If the trace is largest,

$$
q_w = \tfrac12\sqrt{1 + \mathrm{tr}\,\mathbf{C}},\qquad \mathbf{q}_v = \frac{1}{4q_w}\begin{bmatrix} C_{23}-C_{32}\\ C_{31}-C_{13}\\ C_{12}-C_{21}\end{bmatrix} ;
$$

if $C_{ii}$ is largest, with $(i,j,k)$ cyclic,

$$
q_i = \tfrac12\sqrt{1 + 2C_{ii} - \mathrm{tr}\,\mathbf{C}},\quad q_j = \frac{C_{ij}+C_{ji}}{4q_i},\quad q_k = \frac{C_{ik}+C_{ki}}{4q_i},\quad q_w = \frac{C_{jk}-C_{kj}}{4q_i} .
$$

The result is defined up to sign; normalise it. The choice of the largest candidate avoids the loss of precision near 180° rotations that the trace-only formula suffers.

## A.4 Axis–angle, rotation vector and Euler angles

**Axis–angle.** A rotation by $\theta$ about the unit axis $\hat{\mathbf{e}}$ has

$$
\mathbf{q} = \begin{bmatrix}\hat{\mathbf{e}}\sin(\theta/2)\\ \cos(\theta/2)\end{bmatrix},\qquad \mathbf{C} = \cos\theta\,\mathbf{I}_3 + (1-\cos\theta)\,\hat{\mathbf{e}}\hat{\mathbf{e}}^{T} - \sin\theta\,[\hat{\mathbf{e}}\times] .
$$

The second form is Euler–Rodrigues. The angle recovered from a quaternion is $\theta = 2\,\mathrm{atan2}(\|\mathbf{q}_v\|, q_w)$, which is better conditioned than $2\arccos q_w$ for small angles.

**Rotation vector (exponential map).** $\boldsymbol{\phi} = \theta\hat{\mathbf{e}}$; $\exp(\boldsymbol{\phi}) = [\hat{\mathbf{e}}\sin(\|\boldsymbol{\phi}\|/2);\,\cos(\|\boldsymbol{\phi}\|/2)]$ and $\log(\mathbf{q}) = 2\,\mathrm{atan2}(\|\mathbf{q}_v\|, q_w)\,\mathbf{q}_v/\|\mathbf{q}_v\|$, which are inverses for $\|\boldsymbol{\phi}\| < \pi$ with $q_w \ge 0$. The exponential map is the exact integrator of constant-rate kinematics over a step: $\mathbf{q}(t+h) = \mathbf{q}(t)\otimes\exp(\boldsymbol{\omega}h)$.

**3-2-1 Euler angles (yaw $\psi$, pitch $\theta$, roll $\phi$).** With the elementary passive rotations $\mathbf{R}_1$, $\mathbf{R}_2$, $\mathbf{R}_3$ of Chapter 2,

$$
\mathbf{C} = \mathbf{R}_1(\phi)\,\mathbf{R}_2(\theta)\,\mathbf{R}_3(\psi),\qquad \mathbf{q} = \mathbf{q}_3(\psi)\otimes\mathbf{q}_2(\theta)\otimes\mathbf{q}_1(\phi),
$$

where $\mathbf{q}_i(a)$ is the axis–angle quaternion about body axis $i$. For yaw 30°, pitch 20°, roll 10° this gives $[0.038135,\ 0.189308,\ 0.239298,\ 0.951549]$ (Chapter 2, Problem 2.1). The sequence is singular at $\theta = \pm 90°$, where yaw and roll rotate about the same axis.

## A.5 Modified Rodrigues parameters

$$
\boldsymbol{\sigma} = \frac{\mathbf{q}_v}{1 + q_w},\qquad \mathbf{C}(\boldsymbol{\sigma}) = \mathbf{I}_3 + \frac{8[\boldsymbol{\sigma}\times]^2 - 4\left(1 - \sigma^2\right)[\boldsymbol{\sigma}\times]}{\left(1 + \sigma^2\right)^2},\qquad \sigma^2 = \boldsymbol{\sigma}\cdot\boldsymbol{\sigma} .
$$

The MRP is singular at $\theta = 360°$. The shadow set $\boldsymbol{\sigma}^{s} = -\boldsymbol{\sigma}/\sigma^2$ describes the same attitude (the same DCM) and is used whenever $\sigma^2 > 1$, which keeps $\|\boldsymbol{\sigma}\| \le 1$ (rotations up to 180°). Basilisk's attitude-control modules (`mrpFeedback`, `mrpPD`) work in MRPs [BASILISK].

## A.6 Kinematics

With $\boldsymbol{\omega}$ the angular velocity of the body relative to the reference frame, expressed in body axes,

$$
\dot{\mathbf{q}} = \tfrac12\,\mathbf{q}\otimes\begin{bmatrix}\boldsymbol{\omega}\\ 0\end{bmatrix} = \tfrac12\,\boldsymbol{\Xi}(\mathbf{q})\,\boldsymbol{\omega},\qquad \dot{\mathbf{C}} = -[\boldsymbol{\omega}\times]\,\mathbf{C} .
$$

These are the equations in `aocs_basic._rk4_step` (`qdot`). For MRPs,

$$
\dot{\boldsymbol{\sigma}} = \tfrac14\left[\left(1 - \sigma^2\right)\mathbf{I}_3 + 2[\boldsymbol{\sigma}\times] + 2\boldsymbol{\sigma}\boldsymbol{\sigma}^{T}\right]\boldsymbol{\omega} .
$$

A body rate in the reference frame is related by $\boldsymbol{\omega}_I = \mathbf{C}^{T}\boldsymbol{\omega}_B$; the LVLH reference of a nadir pointer turns at the orbit rate $n = 1.1037\times10^{-3}$ rad s⁻¹ about the orbit normal (NUMBERS H1), so the body rate in NOMINAL is $+0.0632$ ° s⁻¹ about body +Y.

## A.7 Attitude errors and small angles

**Error quaternion.** The error from an estimate (or a current attitude) to a reference is

$$
\delta\mathbf{q} = \mathbf{q}_{est}^{-1}\otimes\mathbf{q}_{ref},
$$

with the sign chosen so that $\delta q_w \ge 0$ (the shortest rotation). It is expressed in the estimated body frame.

**Small-angle forms.** For a small rotation vector $\delta\boldsymbol{\theta}$,

$$
\delta\mathbf{q} \approx \begin{bmatrix}\tfrac12\delta\boldsymbol{\theta}\\ 1\end{bmatrix},\qquad \mathbf{C}(\delta\mathbf{q}) \approx \mathbf{I}_3 - [\delta\boldsymbol{\theta}\times] .
$$

The error vector used by the simulator's controller and estimator is $2\,\delta\mathbf{q}_v$ (`quat_error_vec`); it equals $\delta\boldsymbol{\theta}$ to third order, with a relative error of $\Theta^2/24$ in the magnitude (Chapter 2, Worked example 2.2).

**Multiplicative update.** The MEKF of Chapter 8 keeps a three-component error state $\delta\boldsymbol{\theta}$ and applies it as $\mathbf{q}^{+} = \mathbf{q}^{-}\otimes\delta\mathbf{q}(\delta\boldsymbol{\theta})$, then renormalises and resets $\delta\boldsymbol{\theta}$ to zero.

**Distance between attitudes.** $\Theta = 2\,\mathrm{atan2}(\|\delta\mathbf{q}_v\|, |\delta q_w|)$, the angle of the error rotation (`quat_angle_deg`). It is a metric on attitudes and is the quantity telemetered as `aocs.att_error` (0x0217) in the wheel modes.

## A.8 Interpolation and averaging

**SLERP.** Between unit quaternions $\mathbf{q}_0$ and $\mathbf{q}_1$ (with $\mathbf{q}_0\cdot\mathbf{q}_1 \ge 0$, flipping $\mathbf{q}_1$ if not),

$$
\mathbf{q}(t) = \mathbf{q}_0\otimes\exp\!\left(t\log\!\left(\mathbf{q}_0^{-1}\otimes\mathbf{q}_1\right)\right),\qquad 0 \le t \le 1,
$$

a constant-rate rotation about a fixed body axis. The simulator's SLEW mode tracks a SLERP reference at the commanded rate (`quat_slerp`).

**Averaging.** The weighted average of quaternions $\mathbf{q}_i$ with weights $w_i$ that minimises the weighted sum of squared Frobenius distances between DCMs is the eigenvector of

$$
\mathbf{M} = \sum_i w_i\,\mathbf{q}_i\mathbf{q}_i^{T}
$$

belonging to its largest eigenvalue [MARKLEY-2007]. The method is insensitive to the sign of each $\mathbf{q}_i$ and is the same algebra as Davenport's q-method (Chapter 7). Chapter 7 uses it to fuse the two star trackers.

## A.9 Translating between conventions

Table A.1 gives the rules for bringing a quaternion from another source into the EOSAT-1 convention. Chapter 2 Figure 2.3 draws the same comparison.

**Table A.1** — Translating a quaternion into the EOSAT-1 convention.

| Source convention | Same attitude in EOSAT-1 form | Product rule to use afterwards |
|---|---|---|
| JPL (scalar last, passive, $\mathbf{q}\otimes_{JPL}$) | same four numbers | reverse the order of every product |
| Hamilton active, scalar first, rotating reference axes onto body axes | reorder $[q_0, q_1, q_2, q_3] \to [q_1, q_2, q_3, q_0]$ | Hamilton, as EOSAT-1 |
| Any source mapping body to reference | conjugate: $[-\mathbf{q}_v;\,q_w]$ | per that source, then as above |
| Unknown | ask the vendor for one test case (an attitude and the vector components it produces) and reproduce it | — |

*[Source: SOLA-2017; EOSAT1-SIM `smo_common/attitude.py`; Chapter 2 §2.6.]*

## A.10 Numerical checks

**Table A.2** — Largest residual of each identity over 2000 random attitudes (`analysis/ch91_identities_check.py`).

| Identity | Largest residual |
|---|---|
| Product (A.2) against `smo_common.quat_mult` | 2.2 × 10⁻¹⁶ |
| DCM (A.3) against `smo_common.quat_to_dcm` | 5.6 × 10⁻¹⁶ |
| $\mathbf{C}\mathbf{C}^{T} = \mathbf{I}$; $\det\mathbf{C} = 1$ | 1.2 × 10⁻¹⁵; 1.6 × 10⁻¹⁵ |
| $\mathbf{C}(-\mathbf{q}) = \mathbf{C}(\mathbf{q})$ | 0 |
| $\mathbf{q}\otimes\mathbf{q}^{-1} = [\mathbf{0};1]$ | 5.6 × 10⁻¹⁶ |
| $\mathbf{C}(\mathbf{p}\otimes\mathbf{q}) = \mathbf{C}(\mathbf{q})\mathbf{C}(\mathbf{p})$ | 5.6 × 10⁻¹⁶ |
| Axis–angle DCM (Euler–Rodrigues) | 7.8 × 10⁻¹⁶ |
| Shepperd round trip; `smo_common.dcm_to_quat` round trip | 3.7 × 10⁻¹⁶; 3.5 × 10⁻¹⁶ |
| $\mathbf{v}_B = \mathbf{q}^{*}\otimes\mathbf{v}\otimes\mathbf{q}$ | 1.3 × 10⁻¹⁵ |
| $\log(\exp\boldsymbol{\phi}) = \boldsymbol{\phi}$ | 4.4 × 10⁻¹⁶ |
| MRP DCM; shadow set gives same DCM | 8.9 × 10⁻¹⁶; 1.1 × 10⁻¹⁵ |
| $\dot{\mathbf{q}} = \tfrac12\boldsymbol{\Xi}(\mathbf{q})\boldsymbol{\omega}$ | 2.8 × 10⁻¹⁷ |
| MRP kinematics (central difference, step 10⁻⁶) | 2.0 × 10⁻¹⁰ (finite-difference error) |
| $\dot{\mathbf{C}} = -[\boldsymbol{\omega}\times]\mathbf{C}$ (central difference, step 10⁻⁶) | 2.6 × 10⁻¹⁰ (finite-difference error) |
| $2\delta\mathbf{q}_v$ against `quat_error_vec` at 10⁻⁴ rad | 3.8 × 10⁻¹⁶ |
| $2\delta\mathbf{q}_v - \delta\boldsymbol{\theta}$ at 10⁻⁴ rad | 2.7 × 10⁻¹² (third order) |
| $\mathbf{C}(\delta\mathbf{q}) - (\mathbf{I} - [\delta\boldsymbol{\theta}\times])$ at 10⁻⁴ rad | 8.0 × 10⁻⁸ (second order) |
| 3-2-1 Euler product order | 1.2 × 10⁻¹⁶ |
| Averaging 50 sign-mixed quaternions with 1 mrad noise: angle to truth | 19.5″ (noise-limited; 1 mrad/√50 = 29″ per axis) |

The residuals at the level of 10⁻¹⁵ are rounding; the small-angle and finite-difference residuals scale as the stated order, as the approximations predict.

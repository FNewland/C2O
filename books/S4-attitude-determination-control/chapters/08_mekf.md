# Chapter 8 — Attitude estimation with the multiplicative extended Kalman filter

> **Recommended background.** Chapter 2 (quaternion algebra and the EOSAT-1 convention), Chapter 3 (quaternion kinematics), Chapter 5 (gyro and star-tracker error models) and Chapter 7 (vector observations and their covariance). A first course in Kalman filtering is assumed: the prediction and update equations, the Kalman gain and the covariance recursion.

A star tracker gives attitude a few times a second with arcsecond noise; a gyro gives rate continuously but drifts. Neither alone is enough for an imaging spacecraft: the tracker drops out when the Sun enters its baffle, and the gyro's bias integrates into an attitude error that grows without limit. The standard way to combine them on a spacecraft is the multiplicative extended Kalman filter (MEKF), which propagates the attitude on the gyro, corrects it with each tracker fix, and estimates the gyro bias as it goes. This chapter derives the MEKF from the error-state idea, shows how its noise matrices come from the sensor numbers of Chapter 5, computes its steady-state accuracy three independent ways, tests it for statistical consistency, and reads EOSAT-1's own filter (`aocs_estimator.MEKF6`) line by line. The reading finds one defect that matters in flight, in the vector update the coarse path uses.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive the error-state (multiplicative) EKF for attitude and gyro bias: propagation, update and reset.
2. Set the process noise from gyro ARW and bias parameters and the measurement noise from star-tracker NEA and low-frequency error.
3. Test a filter for consistency (NEES, NIS) and recognise an optimistic or pessimistic covariance.
4. Design innovation gating and the handling of sensor outages, dead axes and saturated gyros.
5. Read and verify the EOSAT-1 `MEKF6` implementation against the equations.

---

## 8.1 Why a multiplicative filter

A Kalman filter estimates a state vector and its covariance. If the attitude quaternion itself were the state, two problems would follow at once. The quaternion has four components but three degrees of freedom, so its $4\times 4$ covariance is singular in the direction of the quaternion; and an additive correction $\hat{\mathbf{q}} + \delta\mathbf{q}$ moves the estimate off the unit sphere, so the filter would have to renormalise after every update, which corrupts the covariance it has just computed. An additive filter on Euler angles avoids the constraint but inherits their singularities and their non-linear kinematics.

The multiplicative formulation sidesteps both. The full attitude is carried as a unit quaternion $\hat{\mathbf{q}}$, the reference, outside the filter's state vector; the filter estimates only the small rotation between the reference and the truth,

$$\mathbf{q} = \hat{\mathbf{q}}\otimes\delta\mathbf{q}(\delta\boldsymbol{\theta}), \qquad \delta\mathbf{q}(\delta\boldsymbol{\theta}) \approx \begin{bmatrix}\tfrac{1}{2}\delta\boldsymbol{\theta}\\ 1\end{bmatrix}$$

where $\delta\boldsymbol{\theta}$ is a three-component rotation vector in body axes. The error state is unconstrained and three-dimensional, so its covariance is a regular $3\times 3$ block. After each measurement update, the estimated $\delta\boldsymbol{\theta}$ is folded into the reference by a quaternion product, and the error state is reset to zero. Solà's report on quaternion kinematics for the error-state filter sets out this structure, the convention choices (Hamilton or JPL product, local or global error) and the reset step in detail [SOLA-2017].

On EOSAT-1 the convention is the one of Chapter 2: quaternions scalar-last, mapping ECI to body, with the Hamilton product of `smo_common.attitude.quat_mult`, and with the error defined on the right (in body axes). `MEKF6` follows it: its propagation is $\hat{\mathbf{q}} \leftarrow \hat{\mathbf{q}}\otimes\delta\mathbf{q}$ and its correction $\hat{\mathbf{q}} \leftarrow \hat{\mathbf{q}}\otimes\delta\mathbf{q}(\delta\hat{\boldsymbol{\theta}})$.

---

## 8.2 The gyro-driven state model

### 8.2.1 Error state and its propagation

The MEKF does not model the spacecraft's dynamics: it treats the gyro as a perfect input apart from its errors. The gyro model of Chapter 5 is

$$\tilde{\boldsymbol{\omega}} = \boldsymbol{\omega} + \mathbf{b} + \mathbf{n}_v, \qquad \dot{\mathbf{b}} = -\frac{1}{\tau_b}\mathbf{b} + \mathbf{n}_u$$

with $\mathbf{n}_v$ white rate noise of density $\sigma_v$ (the ARW) and $\mathbf{n}_u$ white noise driving a first-order Gauss–Markov bias of correlation time $\tau_b$. The filter's rate estimate is $\hat{\boldsymbol{\omega}} = \tilde{\boldsymbol{\omega}} - \hat{\mathbf{b}}$, and the reference quaternion is propagated with it:

$$\dot{\hat{\mathbf{q}}} = \frac{1}{2}\hat{\mathbf{q}}\otimes\begin{bmatrix}\hat{\boldsymbol{\omega}}\\0\end{bmatrix}$$

The error state is $\mathbf{x} = (\delta\boldsymbol{\theta}, \delta\mathbf{b})$, six components, with $\delta\mathbf{b} = \mathbf{b} - \hat{\mathbf{b}}$. Differentiating $\mathbf{q} = \hat{\mathbf{q}}\otimes\delta\mathbf{q}$, substituting both kinematic equations and keeping first-order terms gives

$$\delta\dot{\boldsymbol{\theta}} = -[\hat{\boldsymbol{\omega}}\times]\,\delta\boldsymbol{\theta} - \delta\mathbf{b} - \mathbf{n}_v, \qquad \delta\dot{\mathbf{b}} = -\frac{1}{\tau_b}\delta\mathbf{b} + \mathbf{n}_u$$

The first term is the rotation of the body-axes error by the body's own rate; the second says that an unestimated bias integrates directly into attitude error. In matrix form, $\dot{\mathbf{x}} = \mathbf{F}\mathbf{x} + \mathbf{G}\mathbf{w}$ with

$$\mathbf{F} = \begin{bmatrix} -[\hat{\boldsymbol{\omega}}\times] & -\mathbf{I} \\ \mathbf{0} & -\mathbf{I}/\tau_b \end{bmatrix}$$

### 8.2.2 Discrete transition and process noise

Over a step $h$ the transition matrix is $\boldsymbol{\Phi} = e^{\mathbf{F}h}$. `MEKF6` uses the second-order series,

$$\boldsymbol{\Phi} \approx \mathbf{I} + \mathbf{F}h + \tfrac{1}{2}\mathbf{F}^2h^2$$

which at $h$ = 1 s and the nadir rate of 1.104 × 10⁻³ rad s⁻¹ is far more accurate than needed: the second-order term in the attitude block is $\omega h/2$ = 5.5 × 10⁻⁴ of the first (Problem 8.1). The process noise is

$$\mathbf{Q} = \begin{bmatrix}\sigma_v^2 h\,\mathbf{I} & \mathbf{0}\\ \mathbf{0} & q_b h\,\mathbf{I}\end{bmatrix}, \qquad q_b = \frac{2\sigma_b^2}{\tau_b}$$

where $q_b$ is the density that keeps the Gauss–Markov bias at its steady-state standard deviation $\sigma_b$. The exact discretisation adds off-diagonal terms between attitude and bias; their size relative to the ARW term is $q_b h/(2\sigma_v^2)$, which `analysis/ch08_mekf.py` evaluates as 4.4 × 10⁻⁷ for EOSAT-1's gyro, so `MEKF6` is right to omit them. The covariance is propagated as $\mathbf{P} \leftarrow \boldsymbol{\Phi}\mathbf{P}\boldsymbol{\Phi}^T + \mathbf{Q}$ and symmetrised.

From the configuration (`aocs.yaml sensors.gyro`), $\sigma_v$ = 0.001 °/√s = 1.745 × 10⁻⁵ rad s⁻¹ᐟ², $\sigma_b$ = 2.8 × 10⁻⁵ ° s⁻¹ and $\tau_b$ = 1800 s, so the equivalent rate random walk is $\sigma_u = \sigma_b\sqrt{2/\tau_b}$ = 1.629 × 10⁻⁸ rad s⁻¹ s⁻¹ᐟ².

---

## 8.3 Measurement updates

### 8.3.1 Star-tracker quaternion update

A tracker delivers a measured quaternion $\tilde{\mathbf{q}}$. The innovation is the small rotation from the reference to the measurement, in body axes:

$$\boldsymbol{\nu} = 2\,\mathrm{vec}\left(\hat{\mathbf{q}}^{-1}\otimes\tilde{\mathbf{q}}\right)$$

with the sign of $\hat{\mathbf{q}}^{-1}\otimes\tilde{\mathbf{q}}$ chosen so that its scalar part is positive. To first order $\boldsymbol{\nu} = \delta\boldsymbol{\theta} + \mathbf{v}$, so the measurement matrix is $\mathbf{H} = [\mathbf{I}\ \ \mathbf{0}]$. The measurement noise $\mathbf{R}$ is the tracker error expressed in body axes. `MEKF6` builds it in two parts (`_R_nea` and `_R_bias`):

$$\mathbf{R} = \frac{1}{n}\mathrm{diag}(\sigma_c^2, \sigma_c^2, \sigma_r^2) + \sigma_{\mathrm{LF}}^2\,\mathbf{I}$$

where $n$ is the number of fixes averaged into one update (1 in NOMINAL, 4 in FINE_POINT), $\sigma_c$ = 6″ and $\sigma_r$ = 40″ are the NEA, and $\sigma_{\mathrm{LF}} = \sqrt{3^2 + 15^2}$ = 15.30″ combines the low-frequency error and the misalignment. Only the NEA averages down with $n$. The diagonal form of the NEA term assumes the tracker's boresight is along body Z, true for ST1; for ST2 it would have to be rotated into body axes (Chapter 7's $\mathbf{M}_k$), which `MEKF6` does not do, so on ST2 the filter's roll axis is wrong by 45°. That is a small inconsistency next to the findings below, but a reader building a filter should not copy it.

### 8.3.2 Vector updates: Sun and magnetic field

A unit-vector measurement $\tilde{\mathbf{b}}$ of a reference direction $\mathbf{r}$ is predicted as $\hat{\mathbf{b}} = \mathbf{C}(\hat{\mathbf{q}})\mathbf{r}$. With $\mathbf{q} = \hat{\mathbf{q}}\otimes\delta\mathbf{q}$ and the passive convention, $\mathbf{C}(\mathbf{q}) = \mathbf{C}(\delta\mathbf{q})\mathbf{C}(\hat{\mathbf{q}}) \approx (\mathbf{I} - [\delta\boldsymbol{\theta}\times])\mathbf{C}(\hat{\mathbf{q}})$, so

$$\tilde{\mathbf{b}} \approx \hat{\mathbf{b}} - \delta\boldsymbol{\theta}\times\hat{\mathbf{b}} = \hat{\mathbf{b}} + [\hat{\mathbf{b}}\times]\,\delta\boldsymbol{\theta}$$

The innovation is therefore $\boldsymbol{\nu} = \tilde{\mathbf{b}} - \hat{\mathbf{b}}$ and the measurement matrix $\mathbf{H} = [\,[\hat{\mathbf{b}}\times]\ \ \mathbf{0}\,]$, with $\mathbf{R} = \sigma^2\mathbf{I}$ for an isotropic direction error. $\mathbf{H}$ has rank two: a direction says nothing about rotation about itself, as Chapter 7 found for the Fisher information. A pair of such updates with non-parallel vectors constrains all three axes, and the coarse path applies the Sun and field updates together for that purpose.

### 8.3.3 Joseph form and the reset

The gain and update are the standard ones,

$$\mathbf{S} = \mathbf{H}\mathbf{P}\mathbf{H}^T + \mathbf{R}, \qquad \mathbf{K} = \mathbf{P}\mathbf{H}^T\mathbf{S}^{-1}, \qquad \delta\hat{\mathbf{x}} = \mathbf{K}\boldsymbol{\nu}$$

with the covariance in Joseph form,

$$\mathbf{P} \leftarrow (\mathbf{I} - \mathbf{K}\mathbf{H})\mathbf{P}(\mathbf{I} - \mathbf{K}\mathbf{H})^T + \mathbf{K}\mathbf{R}\mathbf{K}^T$$

which stays symmetric and positive definite in finite arithmetic even when the gain is not exactly optimal. The reset folds the attitude part into the reference and the bias part into the bias estimate,

$$\hat{\mathbf{q}} \leftarrow \hat{\mathbf{q}}\otimes\delta\mathbf{q}(\delta\hat{\boldsymbol{\theta}}), \qquad \hat{\mathbf{b}} \leftarrow \hat{\mathbf{b}} + \delta\hat{\mathbf{b}}$$

and sets the error state back to zero. Strictly, the reset also rotates the covariance by the Jacobian of the reset, $\mathbf{I} - \tfrac{1}{2}[\delta\hat{\boldsymbol{\theta}}\times]$ in the attitude block [SOLA-2017]; for arcsecond-sized corrections the effect is negligible, and `MEKF6` omits it.

![Figure 8.1](figures/out/fig_S4_08_1_mekf_blocks.png)

**Figure 8.1** — Block diagram of the EOSAT-1 MEKF (`aocs_estimator.MEKF6`) and its sensor paths as wired in `aocs_basic._tick_estimator`.

---

## 8.4 Tuning

### 8.4.1 From datasheet to Q and R

The noise matrices come from the sensor numbers of Chapter 5, with three conversions to watch. ARW in °/√h divides by 60 to give °/√s, then converts to rad. The bias term needs a model choice: a datasheet bias instability $B$ (an Allan-deviation floor) is not the steady-state σ of a Gauss–Markov process, and Chapter 5 showed that EOSAT-1's configured σ of 0.101 °/h corresponds to an Allan floor-equivalent of 0.094 °/h, against the named part's 0.8 °/h. The tracker's NEA is a per-fix 1σ in the tracker's axes and must be rotated into body axes; its misalignment and low-frequency error are not white and should not be divided by the number of fixes.

### 8.4.2 Steady-state accuracy

For one axis with the bias treated as a random walk and the tracker as a continuous measurement with noise density $r = \sigma_m^2\Delta t$ (per-fix σ $\sigma_m$ at interval $\Delta t$), the steady-state solution of the continuous Riccati equation for the attitude variance is

$$p_{\theta\theta} = \sqrt{r}\,\sqrt{\sigma_v^2 + 2\sigma_u\sqrt{r}}$$

The derivation is a short exercise in solving three coupled algebraic equations and is the result usually used to size a gyro–tracker pair. It shows the two regimes: when the ARW dominates, the attitude σ grows as $r^{1/4}\sigma_v^{1/2}$; when the bias walk dominates, as $r^{3/8}\sigma_u^{1/4}$. A second, exact route for the discrete filter is the discrete algebraic Riccati equation for the two-state system $(\theta, b)$ with $\Phi = [[1, -\Delta t], [0, e^{-\Delta t/\tau_b}]]$, which `scipy.linalg.solve_discrete_are` solves. A third is to iterate `MEKF6` itself until its covariance stops changing.

### Worked example 8.1 — Steady-state knowledge of EOSAT-1

*Inputs.* Gyro: ARW 0.001 °/√s, bias σ 2.8 × 10⁻⁵ ° s⁻¹, τ 1800 s (`aocs.yaml sensors.gyro`). Tracker: NEA 6″ / 40″, LF 3″, misalignment 15″, so 15.30″ not averaged (`aocs.yaml sensors.star_tracker`; `MEKF6` construction in `aocs_basic`). One update per 1 s tick; one fix per update in NOMINAL, four in FINE_POINT. Body rate at the nadir pitch rate.

*Method.* The three routes above, per axis, then the filter's own knowledge figure $3\sqrt{\mathrm{tr}\,\mathbf{P}_{\theta\theta}}$, which the simulator downlinks as `aocs.knowledge_err_3sig` (0x02A7). Then a run of the full EOSAT-1 AOCS model in NOMINAL for one orbit after 1500 s of settling, comparing the reported knowledge with the actual difference between estimated and true attitude.

*Result* (`analysis/ch08_mekf.py`).

**Table 8.1** — Steady-state attitude knowledge of the EOSAT-1 MEKF, 1σ per axis, from three routes.

| Mode | Axis | Per-fix σ | Continuous closed form | DARE, after update | DARE, before update | `MEKF6` iterated |
|---|---|---|---|---|---|---|
| NOMINAL | Cross | 16.43″ | 7.71″ | 7.29″ | 8.13″ | 8.13″ |
| NOMINAL | Roll | 42.83″ | 12.48″ | 12.19″ | — | 12.72″ |
| FINE_POINT | Cross | 15.59″ | 7.51″ | 7.08″ | 7.95″ | 7.95″ |
| FINE_POINT | Roll | 25.18″ | 9.55″ | 9.20″ | — | 9.89″ |

The knowledge figure is 0.0143° (3σ) in NOMINAL and 0.0125° in FINE_POINT, identical from the DARE and from `MEKF6`; the steady-state bias knowledge is 0.0831 °/h. The full model reports a median of 0.0143° over the orbit, the same value, and the manual's "typically ~0.015° 3σ" (`02_aocs.md` §7) matches it. The actual estimation error over the same orbit has an RMS of 0.0090° and a 99.73rd percentile of 0.0171°.

*Sanity check.* The three routes agree: the continuous closed form lies between the discrete prior and posterior values, as it should for a measurement interval much shorter than the filter's time constant, and `MEKF6`'s covariance after propagation equals the DARE prior. Going from NOMINAL to FINE_POINT barely improves the cross axes (8.13″ to 7.95″) because the 15.30″ floor, which four fixes do not average, dominates the per-fix σ; it improves roll from 12.72″ to 9.89″ because there the NEA dominates.

The knowledge budget of 0.05° (3σ) is met with a factor of 3.5 margin. The actual error is another matter, examined in §8.5.

---

## 8.5 Consistency and robustness

### 8.5.1 NEES and NIS tests

A filter is **consistent** if its covariance describes its actual errors. The normalised estimation error squared,

$$\epsilon_k = \delta\boldsymbol{\theta}_k^T\,\mathbf{P}_{\theta\theta,k}^{-1}\,\delta\boldsymbol{\theta}_k$$

is chi-square with three degrees of freedom when the filter is consistent, so its mean is 3. It needs the truth, so it is a simulation test. The normalised innovation squared, $\boldsymbol{\nu}_k^T\mathbf{S}_k^{-1}\boldsymbol{\nu}_k$, needs only flight data and is chi-square with the measurement dimension. Averaged over $N$ independent Monte Carlo runs, $N\bar{\epsilon}$ is chi-square with $3N$ degrees of freedom, which gives a two-sided acceptance band. For 50 runs, the 95 % band for the mean NEES is 2.36 to 3.72. A mean above the band means the filter is optimistic (its covariance is too small) and will reject good measurements or be slow to correct; below the band, pessimistic.

### Worked example 8.2 — Monte Carlo consistency of MEKF6

*Inputs.* `MEKF6` imported from the simulator and configured as in `aocs_basic`; an independent truth model written for this chapter: constant nadir pitch rate, Gauss–Markov bias with the configured parameters, gyro output generated as `aocs_basic._gyro_measurement` does, tracker fixes generated as `aocs_basic._st_measurement` does (NEA, Markov LF error with 1/e time 5670 s, and the fixed misalignment vector of ST1, 19.3″ in magnitude). Fifty runs of 3600 s each; initial attitude error 0.5° per axis; NEES averaged from 600 s.

*Method.* Four truth cases, to separate the causes: (A) matched, with only NEA on the tracker, no gyro noise floor, and the filter's LF term set to zero; (B) the simulator as coded; (C) as coded without the gyro noise floor; (D) the gyro noise floor alone, with a matched tracker.

*Result* (`analysis/ch08_mekf.py`, Figure 8.2).

**Table 8.2** — Mean NEES of MEKF6 over 50 runs (95 % band 2.36 to 3.72).

| Case | Truth model | Mean NEES | Consistent? |
|---|---|---|---|
| A | Matched | 2.99 | Yes |
| B | Simulator as coded | 10.45 | No (optimistic) |
| C | As coded, no gyro floor | 9.00 | No |
| D | Gyro floor only | 4.49 | No |

![Figure 8.2](figures/out/fig_S4_08_2_nees.png)

**Figure 8.2** — Ensemble-average NEES of MEKF6 over 50 Monte Carlo runs for three truth models, with the 95 % band for the 50-run mean.

*Sanity check.* Case A sits at 2.99, in the middle of the band, which checks both the filter and the test harness. For case D, a separate single-axis calculation propagates the true error covariance through the filter's fixed gain when the truth's white gyro noise is 1.5 times the model's (Chapter 5, finding S4-DR-08): the ratio of true to reported variance on a cross axis comes out at 1.44, and $3\times 1.44$ = 4.3 against the 4.49 found.

The run of the full model shows the same thing in a different form (Figure 8.3): over one orbit, the per-axis errors have means of −15.8″, 17.4″ and −7.3″ and standard deviations of 9.6″, 10.0″ and 16.0″, and 15.0 % of the axis samples fall outside the filter's own 3σ bounds, where a consistent filter would put 0.27 %.

![Figure 8.3](figures/out/fig_S4_08_3_error_bounds.png)

**Figure 8.3** — Knowledge error per body axis of the EOSAT-1 MEKF against its own 3σ bounds over one orbit in NOMINAL, from a run of the full AOCS model.

The cause is visible in the means. The tracker's misalignment is a fixed rotation of 19.3″, and the low-frequency error is correlated over an orbit. The filter treats both as white noise of 15.30″ per fix and averages them over many fixes as if they were independent, so its covariance shrinks to a few arcseconds while the actual error keeps a bias of about the misalignment's size. The gyro floor adds a smaller optimism on top. None of this threatens the 0.05° budget: the actual 99.73rd percentile is 0.0171°. It does mean that the downlinked knowledge 3σ understates the real error, by about a factor of 1.2 in the tail and more in the mean, and that a FINE_POINT admission test of knowledge below 0.03° (`_tick_estimator`'s convergence timer) is passed with less margin than it seems.

The remedies can be combined. The misalignment can be calibrated, on the ground against an optical cube and in flight against the second tracker (Chapter 7, §7.4.3) or ground targets (Chapter 15), after which only the residual remains. The reported knowledge can carry the non-averaging floor as a consider term: adding 15.30″ per axis to the filter's covariance before computing the 3σ gives 0.0263° in NOMINAL, still inside the budget and closer to the truth. Or the filter can carry the LF error as extra states with its own Gauss–Markov model, which makes the covariance honest at the cost of three more states, though it cannot observe the static misalignment without a second reference. This is finding **S4-DR-11**.

### 8.5.2 Innovation gating and rejected fixes

A wild measurement, from a misidentified star pattern or a time-tag fault, can destroy the estimate in one update. `MEKF6` gates each tracker fix on its Mahalanobis distance $d^2 = \boldsymbol{\nu}^T\mathbf{S}^{-1}\boldsymbol{\nu}$ and rejects it if $d^2 > 27$ ($3^2\times 3$), counting rejections; after ten consecutive rejections of a tracker that is otherwise healthy, it concludes that the filter is wrong and the tracker healthy, and re-initialises from the measurement.

### Worked example 8.3 — The gate against a wild fix

*Inputs.* NOMINAL steady-state covariance from Worked example 8.1; $\mathbf{R}$ as built by `MEKF6`; the simulator's own test fix, the truth rotated by a quaternion with vector part $\sin 0.4$ about X, which is a 45.8° rotation (`test_innovation_gate_rejects_wild_fix`).

*Method.* $d^2$ for that fix and for small errors; the false-rejection probability of the threshold under the chi-square distribution with three degrees of freedom.

*Result* (`analysis/ch08_mekf.py`). The 45.8° fix gives $d^2 = 7.67\times 10^7$, rejected by seven orders of magnitude. A 0.01° error about X gives 3.86 and a 0.02° error 15.4, both accepted. The threshold of 27 rejects a healthy fix with probability 5.89 × 10⁻⁶, about once in two days at 1 Hz; an error of 95.3″ about a cross axis reaches it. A 1 % false-rejection gate would sit at 11.34, reached by 61.8″.

*Sanity check.* $d^2$ scales with the square of the error: 0.02° gives four times the value of 0.01° (15.4 against 3.86), as it must for a linear innovation.

The consistency result of §8.5.1 bears on the gate. Because the filter's $\mathbf{P}$ is optimistic while $\mathbf{R}$ carries the 15.30″ floor, the innovation covariance $\mathbf{S}$ is dominated by $\mathbf{R}$ and the gate remains sound. A filter that reported a smaller $\mathbf{R}$ to look better would start rejecting good fixes; the separate `_R_bias` term is what prevents that, as the code's comment says.

### 8.5.3 Outages, eclipse coasting and dead axes

With no tracker, the MEKF only propagates, and the attitude covariance grows from its steady-state value. For one axis with a Gauss–Markov bias, the variance after a coast of length $t$ is

$$p(t) = p_0 - 2p_{\theta b}\,g(t) + p_{bb}\,g(t)^2 + \sigma_b^2\left[2\tau_b^2\left(\frac{t}{\tau_b} - 1 + e^{-t/\tau_b}\right) - g(t)^2\right] + \sigma_v^2 t$$

with $g(t) = \tau_b(1 - e^{-t/\tau_b})$. The terms are, in order, the initial attitude variance, the correlation between attitude and bias errors, the initial bias uncertainty integrated over the coast, the bias's own wander during the coast, and the angle random walk. For $t \ll \tau_b$ it reduces to the familiar $p_0 + p_{bb}t^2 + \sigma_v^2 t + \sigma_u^2 t^3/3$.

### Worked example 8.4 — Knowledge during a tracker outage

*Inputs.* NOMINAL steady state of Worked example 8.1; outage lengths of 21.5 min (ST1's blind arc with the 45° baffle, E4, Chapter 5) and 35.2 min (the longest eclipse, O1 number log), the latter as a bound for the case where the tracker cannot be used in eclipse; configured gyro, the simulator's effective 1.5× ARW, and the datasheet bias of 0.8 °/h modelled as a Gauss–Markov σ with the same τ [an assumption, E5].

*Method.* `MEKF6.propagate` with no updates from the steady-state covariance, and the closed form above.

*Result* (`analysis/ch08_mekf.py`, Figure 8.4).

**Table 8.3** — Knowledge 3σ during a star-tracker outage from NOMINAL steady state.

| Time since last fix | Configured gyro | ARW × 1.5 | Datasheet bias 0.8 °/h |
|---|---|---|---|
| 0 | 0.0143° | 0.0143° | 0.0143° |
| 60 s | 0.0435° | — | — |
| 300 s | 0.0982° | — | — |
| 21.5 min | 0.236° | — | 0.805° |
| 35.2 min | 0.321° | 0.418° | 1.374° |

The 0.05° budget is exceeded 81 s after the last fix with the configured gyro and 75 s with the datasheet bias.

![Figure 8.4](figures/out/fig_S4_08_4_outage.png)

**Figure 8.4** — Growth of the MEKF knowledge 3σ during a star-tracker outage from NOMINAL steady state, for the configured gyro, the simulator's effective noise and the datasheet bias.

*Sanity check.* The closed form gives 0.0647° per cross axis and 0.337° (3σ, three axes) at 35.2 min against `MEKF6`'s 0.321°, a 5 % difference from the second-order transition matrix and the body-rate coupling that the closed form omits. Its three dominant terms at 35.2 min are of similar size: ARW 0.0460°, bias wander 0.0523°, initial bias uncertainty 0.0487°. The pure random-walk approximation, which ignores the bias's decay, gives 0.442°, an upper bound. The simulator's test that knowledge grows by more than three times in 300 s (`test_knowledge_grows_without_star_tracker`) is met with a factor of 6.9.

The manual's operational note that with both trackers blinded the attitude is propagated on the gyros "for up to 60 s" (`02_aocs.md` §2.1.3, §7) agrees with this: at 60 s the knowledge is 0.0435°, just inside the budget. Beyond about 80 s an imaging spacecraft has lost its knowledge requirement, so the 60 s rule can be read straight from the filter's covariance. EOSAT-1's simulator uses the trackers in eclipse, as a flight system would (the code comment calls eclipse the best sky a tracker sees), so the 35.2 min case is an upper bound on the coast; with the 45° baffle the 21.5 min blind arc is real, and it is covered only if the estimator switches to ST2 (Chapter 12).

A dead gyro axis is handled by the per-axis process noise argument of `propagate`: `_tick_estimator` passes 0.1 °/√s for an axis whose unit is off or saturated, so that axis's attitude variance grows a hundred times faster than a healthy one's and the tracker updates dominate it. With a tracker present, the attitude stays known on that axis at a cost in noise; without one, it is lost within minutes.

---

## 8.6 Reading MEKF6 against the equations

`MEKF6` is 253 lines of Python and implements every element of §8.2–8.5. Read against the equations, the propagation, the tracker update, the Joseph form, the gate and the reset match them, with the small, deliberate approximations already noted (second-order $\boldsymbol{\Phi}$, no $\mathbf{Q}$ cross term, no covariance rotation at reset, NEA not rotated for ST2). The vector update does not match.

`update_vector` forms the innovation as $\hat{\mathbf{b}}\times\tilde{\mathbf{b}}$ and uses $\mathbf{H} = [\,[\hat{\mathbf{b}}\times]\ \ \mathbf{0}\,]$. From §8.3.2, $\tilde{\mathbf{b}} - \hat{\mathbf{b}} = [\hat{\mathbf{b}}\times]\delta\boldsymbol{\theta}$, so the code's innovation is $\hat{\mathbf{b}}\times(\hat{\mathbf{b}} + [\hat{\mathbf{b}}\times]\delta\boldsymbol{\theta}) = [\hat{\mathbf{b}}\times]^2\delta\boldsymbol{\theta}$, one cross product too many. Either form of innovation works with the matching $\mathbf{H}$: $\tilde{\mathbf{b}} - \hat{\mathbf{b}}$ with $[\hat{\mathbf{b}}\times]$, or $\hat{\mathbf{b}}\times\tilde{\mathbf{b}}$ with $[\hat{\mathbf{b}}\times]^2 = -(\mathbf{I} - \hat{\mathbf{b}}\hat{\mathbf{b}}^T)$. Mixed, the correction is the true error rotated by 90° about the observed direction, since $[\hat{\mathbf{b}}\times]^T[\hat{\mathbf{b}}\times]^2 = [\hat{\mathbf{b}}\times]$ for a unit vector.

### Worked example 8.5 — Testing the vector update

*Inputs.* `MEKF6` from the simulator; the same class with `update_vector` replaced, in memory only, by the form of §8.3.2 (same gate, same Joseph update); the full EOSAT-1 AOCS model.

*Method.* Three tests of increasing scope: (a) one update with a true error of 1° about X and a reference vector along Z, tight σ; (b) 600 s of Sun and field updates on a stationary truth from a 4.4° initial error, 2° σ, 0.05° measurement noise; (c) one orbit of the full model in COARSE_SUN with no tracker, from mode entry, as coded and with the corrected update patched in.

*Result* (`analysis/ch08_mekf.py`, Figure 8.5).

**Table 8.4** — Behaviour of the MEKF6 vector update as coded and corrected.

| Test | As coded | Corrected |
|---|---|---|
| (a) Correction for 1° about X, vector along Z | 1.000° about Y; residual 1.414° | 1.000° about X; residual 0.000° |
| (b) Error after 600 s, static truth (start 4.4°) | 137.286°; 1107 fixes rejected | 0.022°; none rejected |
| (c) COARSE_SUN, sunlit RMS | 1.90° | 1.90° |
| (c) COARSE_SUN, eclipse RMS (maximum) | 37.14° (57.9°); 1281 rejections | 1.05° (13.4°); none rejected |

![Figure 8.5](figures/out/fig_S4_08_5_vector_update.png)

**Figure 8.5** — Knowledge error of the EOSAT-1 MEKF in COARSE_SUN without a star tracker over one orbit, with the vector update as coded and with the corrected residual.

*Sanity check.* Test (a) shows the 90° rotation exactly: a 1° error about X becomes a 1° correction about Y, leaving a 1.414° error ($\sqrt{2}$ times the original), as the algebra predicts.

In sunlight the as-coded path is rescued by the TRIAD snap of Chapter 7 (§7.5): whenever the estimate drifts more than 10° from the TRIAD solution, or the reported knowledge passes 5°, the filter is re-initialised on TRIAD, so the sunlit error stays near the coarse sensors' accuracy. In eclipse there is no TRIAD, only the field update, and each field update pushes the error in the wrong direction; the gate rejects many of them, but those it accepts walk the estimate away. The defect therefore shows in exactly the case the code's comment describes as the reason the coarse path runs in every mode: a NOMINAL or COARSE_SUN spacecraft without a tracker, in eclipse. The fix is the one line of §8.3.2. This is finding **S4-DR-12**, the most consequential of the chapter for operations: until it is fixed, knowledge in eclipse without a tracker should be treated as invalid regardless of what 0x02A7 reports.

---

## 8.7 Other filters

The MEKF is the standard on spacecraft, but three alternatives are worth knowing.

An **unscented Kalman filter** propagates a set of sigma points through the non-linear model instead of linearising it, which helps when the initial error is large and the linearisation is poor. Attitude UKFs use the same error-state idea, with the sigma points generated as small rotations about the reference. Basilisk's `InertialUKF` module is an open implementation that can be run on the same data as `MEKF6` [BASILISK].

A **sun-line filter** estimates only the Sun direction and its rate, from coarse sun sensors, without full attitude. It is the natural estimator for a safe mode whose only goal is to point the arrays at the Sun; Basilisk's `sunlineEKF` is an example [BASILISK], and DiGregorio's improved sensor model for such filters uses low-cost sun sensors with their real deviations from a cosine response [DIGREGORIO-2018].

A **complementary filter** blends gyro-propagated attitude with tracker attitude through fixed high- and low-pass weights. It is a steady-state Kalman filter with frozen gains, cheap and easy to verify, and adequate when the noise statistics do not change; it cannot estimate the gyro bias unless an integral path is added, and it does not report a covariance.

---

## 8.8 EOSAT-1's MEKF in summary

**Table 8.5** — EOSAT-1 MEKF parameters and the results of this chapter.

| Item | Value | Source or result |
|---|---|---|
| State | 3 attitude-error + 3 gyro-bias | `MEKF6` |
| Propagation | $\boldsymbol{\Phi}$ to second order; $\mathbf{Q}$ from ARW and GM bias | §8.2 |
| Tracker update | $\mathbf{R}$ = NEA/n + (15.30″)²; gate $d^2$ > 27; re-initialise after 10 rejections | §8.3.1, §8.5.2 |
| Vector update | Residual inconsistent with $\mathbf{H}$; correction rotated 90° | §8.6, S4-DR-12 |
| Knowledge, NOMINAL / FINE | 0.0143° / 0.0125° 3σ reported | Worked example 8.1 |
| Actual error, NOMINAL | RMS 0.0090°; 99.73 % 0.0171° | Worked example 8.1 |
| Consistency | NEES 10.45 against 2.36–3.72; optimistic | Worked example 8.2, S4-DR-11 |
| Outage | Budget lost after 81 s; 0.236° at 21.5 min; 0.321° at 35.2 min | Worked example 8.4 |

---

## Summary

The MEKF carries the attitude as a reference quaternion and estimates only a small rotation error and the gyro bias, which keeps the state unconstrained and its covariance regular. Its process noise comes from the gyro's ARW and bias model, its measurement noise from the tracker's NEA and the non-averaging floor of misalignment and low-frequency error. On EOSAT-1, three independent routes agree on a steady-state knowledge of 0.0143° 3σ in NOMINAL, the figure the manual quotes. A 50-run Monte Carlo shows the filter is consistent when the truth matches its model and optimistic by a factor of about 3.5 in NEES when it runs against the simulator's truth, because the static misalignment and the correlated low-frequency error are treated as white. Without a tracker the knowledge budget is lost in 81 s, which matches the manual's 60 s rule. Read line by line, `MEKF6` matches its equations except in the vector update, whose innovation and measurement matrix disagree, so that corrections are rotated 90° about the observed direction; it does no harm in sunlight, where TRIAD snaps rescue it, and walks the estimate away in eclipse.

---

## Problems

**8.1 Transition matrix.** Derive $\boldsymbol{\Phi} = \mathbf{I} + \mathbf{F}h + \mathbf{F}^2h^2/2$ for the error-state model and write out its attitude–bias block. At $h$ = 1 s and the nadir pitch rate, what is the ratio of the second-order to the first-order term in the attitude block?

**8.2 Two parts of R.** Explain why `MEKF6` keeps `_R_nea` and `_R_bias` separate, using Table 8.1's NOMINAL and FINE_POINT cross-axis values. What would happen to the gate in FINE_POINT if the whole of $\mathbf{R}$ were divided by four?

**8.3 Datasheet tuning.** Retune $\mathbf{Q}$ for the datasheet gyro (bias 0.8 °/h as a Gauss–Markov σ with τ = 1800 s) and predict the knowledge 3σ after a 35.2 min coast. How does the steady-state knowledge with the tracker change?

**8.4 Additive filter.** Show that an additive update $\hat{\mathbf{q}} + \delta\hat{\mathbf{q}}$ of a unit quaternion does not, in general, give a unit quaternion, and that the $4\times 4$ covariance of a unit quaternion is singular. Which direction is its null space?

**8.5 Time tags.** A star-tracker fix is time-tagged 50 ms late. What attitude error does that produce in nadir pointing, and how does it compare with the cross-axis NEA?

**8.6 Gate threshold.** Find the threshold on $d^2$ that rejects 1 % of healthy fixes, and the single-axis error that reaches it with the NOMINAL $\mathbf{S}$.

**8.7 Magnetometer bias states.** Add a three-component magnetometer bias to the state. Write $\mathbf{H}$ for the field update and state the observability condition in terms of the attitude history (compare Chapter 5, Worked example 5.1).

**8.8 A second filter.** Outline how you would compare `MEKF6` with Basilisk's `InertialUKF` on the same simulated data, and which statistics you would report.

### Answers

8.1 $\boldsymbol{\Phi}_{\theta b} = -h\mathbf{I} + \tfrac{h^2}{2}([\hat{\boldsymbol{\omega}}\times] + \mathbf{I}/\tau_b)$; ratio $\omega h/2$ = 5.5 × 10⁻⁴. 8.2 The NEA averages over four fixes, the 15.30″ floor does not; cross-axis per-fix σ falls only from 16.43″ to 15.59″. Dividing all of $\mathbf{R}$ by four would shrink $\mathbf{S}$ below the real floor and the gate would reject healthy fixes. 8.3 1.374° after 35.2 min; the steady-state knowledge with the tracker rises only slightly, because the tracker dominates at 1 Hz. 8.4 $|\hat{\mathbf{q}} + \delta\mathbf{q}|^2 = 1 + 2\hat{\mathbf{q}}\cdot\delta\mathbf{q} + |\delta\mathbf{q}|^2$; the null space is along $\hat{\mathbf{q}}$. 8.5 11.4″ at 0.0632 ° s⁻¹, about twice the 6″ NEA. 8.6 11.34; 61.8″. 8.7 $\mathbf{H} = [\,[\hat{\mathbf{b}}\times]\ \ \mathbf{0}\ \ \mathbf{I}/|\mathbf{B}|\,]$ in units of the normalised field; observable only if the field direction varies along every body axis over the arc. 8.8 Same seeds and truth; report NEES, RMS and 99.73 % error, and time to converge from a 10° error.

---

## References

Inline keys refer to the volume's `SOURCES.md`.

- [BASILISK] Basilisk astrodynamics framework documentation, attitude-determination modules (InertialUKF, sunlineEKF).
- [DIGREGORIO-2018] DiGregorio, "Improved Model for Low Cost Sun Sensor Attitude Filtering", SmallSat 2018.
- [ECSS-E-ST-60-20C-R2] ECSS, *Star sensor terminology and performance specification*, Rev.2 (2019).
- [ECSS-E-ST-60-21C] ECSS, *Gyro terminology and performance specification*.
- [EPSON-G370] Seiko Epson, M-G370PDG0 IMU brief sheet, Rev 1.1 (2022).
- [MARKLEY-2007] Markley, Cheng, Crassidis and Oshman, "Quaternion Averaging", NTRS 20070017872 (2007).
- [SOLA-2017] Solà, "Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508 (2017).
- EOSAT-1 configuration and simulator source [EOSAT1-CFG], [EOSAT1-SIM]; O1, *Spacecraft Mission Operations*, number log (eclipse durations).
- Further reading (closed; cited for no content): Markley, F. L. and Crassidis, J. L., *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014, doi:10.1007/978-1-4939-0802-8 (`SOURCES.md` §11).

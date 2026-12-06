# Chapter 7 — Estimation: batch least squares and the Kalman filter

Chapter 6 described what EOSAT-1 measures. This chapter turns the measurements into an orbit: a best estimate of the state, an honest statement of its uncertainty, and the evidence that both can be trusted. Two families of method do the work. Batch least squares processes an arc of data at once and is the workhorse of ground orbit determination; the extended Kalman filter processes measurements one at a time as they arrive and is the natural choice on board and in real-time systems. Both rest on the same linearisation of the dynamics and the measurements, and both produce a covariance that is only as good as the models behind it. Much of the chapter is about that last point. A filter or a batch fit that reports a 40-centimetre position uncertainty when its actual error is 7 metres is worse than useless for conjunction screening, and EOSAT-1's own data will show exactly that gap. The chapter derives both methods, sets out the consistency tests that expose an over-confident covariance, uses covariance analysis to decide how much tracking is enough, and works four EOSAT-1 cases: a batch fit to GPS fixes, a Kalman filter on the same data, orbit determination from ground ranging alone, and the recovery of a burn and its thrust scale factor.

## Learning outcomes

After this chapter you should be able to:

1. Derive the weighted batch least-squares solution and its covariance, with and without a priori information.
2. Implement an extended Kalman filter with process noise, and explain state-noise compensation and dynamic-model compensation.
3. Test an estimator's consistency with residual statistics, the normalised estimation error squared (NEES) and the normalised innovation squared (NIS).
4. Perform a covariance analysis to set tracking requirements, including consider parameters.
5. Choose between on-board and ground orbit determination for a small mission.

---

## 7.1 The estimation problem

### 7.1.1 State, dynamics and the state-transition matrix

The state to be estimated is the position and velocity at an epoch t₀, often augmented with parameters such as a drag scale factor or a measurement bias. Collect them in **x**₀. The dynamics are

$$\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x}, t)$$

with **f** the force model of Chapter 3: two-body gravity, the zonal harmonics, drag and whatever else the accuracy requires. For EOSAT-1 this chapter uses two-body motion with J₂, J₃ and J₄ and drag with a co-rotating exponential atmosphere scaled to the configuration's design density of 6.45 × 10⁻¹³ kg/m³ at the orbit's mean altitude. The drag parameter is estimated as a scale factor k on the configured 1/B, so k = 1 means B = 77.9 kg/m². The analysis scripts implement this model directly (`analysis/ch07_odlib.py`), standing in for the planned tools/orbitdyn and tools/odkit of TOOLS.md, which are not yet built. As a check of the force model, the gravitational acceleration matches the numerical gradient of the J₂–J₄ potential to 5 × 10⁻⁹ m/s².

A small deviation δ**x**(t) from a reference trajectory **x***(t) evolves, to first order, as

$$\delta\dot{\mathbf{x}} = A(t)\,\delta\mathbf{x},\qquad A(t) = \left.\frac{\partial\mathbf{f}}{\partial\mathbf{x}}\right|_{\mathbf{x}^*}$$

and its solution maps the deviation at the epoch to any later time through the state-transition matrix Φ:

$$\delta\mathbf{x}(t) = \Phi(t,t_0)\,\delta\mathbf{x}_0,\qquad \dot{\Phi} = A(t)\,\Phi,\qquad \Phi(t_0,t_0) = I$$

The variational equation for Φ is integrated alongside the trajectory: 6 + 36 equations for a six-element state, 7 + 49 with a drag parameter. The scripts take A from central differences of the acceleration. As an independent check, Φ over one hour from the variational equations agrees with a matrix built by differencing complete trajectories to a relative difference of 4.4 × 10⁻⁹.

### 7.1.2 Linearisation and the normal equations

A measurement z_k = h(**x**(t_k)) + ε_k is linearised about the reference in the same way. Its residual against the reference prediction, δz_k = z_k − h(**x***(t_k)), is related to the epoch deviation by

$$\delta z_k = \tilde{H}_k\,\Phi(t_k,t_0)\,\delta\mathbf{x}_0 + \varepsilon_k = H_k\,\delta\mathbf{x}_0 + \varepsilon_k$$

with H̃_k the measurement partials of Chapter 6. Stacking all measurements gives one linear system δ**z** = H δ**x**₀ + **ε**, with many more equations than unknowns. Because h and **f** are non-linear, the solution is iterated: solve for δ**x**₀, update the reference, re-integrate, re-linearise, until the correction is negligible. This is the Gauss–Newton method, and it converges in a few iterations when the starting state is within the linear region, which for an orbit means kilometres in position and metres per second in velocity.

Figure 7.1 shows the flow that every method in this chapter follows, from measurements, a priori information and models through the estimator to the tests and products.

![Figure 7.1](figures/out/fig_s5_07_1_flow.png)

**Figure 7.1** — Orbit-determination flow: inputs, estimator, residual and consistency tests, and products, with the loop back when a test fails.

*[Source: figures/scripts/fig_s5_07_1_flow.py, drawn for this book]*

## 7.2 Batch weighted least squares

### 7.2.1 Solution, covariance and a priori information

Choose δ**x**₀ to minimise the weighted sum of squared residuals

$$J = (\delta\mathbf{z} - H\delta\mathbf{x}_0)^T\,W\,(\delta\mathbf{z} - H\delta\mathbf{x}_0)$$

with W the inverse of the measurement error covariance, W = R⁻¹, block diagonal when measurements at different times are independent. Setting the gradient of J to zero gives the normal equations

$$(H^TWH)\,\delta\hat{\mathbf{x}}_0 = H^TW\,\delta\mathbf{z}$$

and the estimate

$$\delta\hat{\mathbf{x}}_0 = (H^TWH)^{-1}H^TW\,\delta\mathbf{z}$$

In practice the information matrix Λ = Σ H_kᵀ W_k H_k and the vector N = Σ H_kᵀ W_k δz_k are accumulated one measurement at a time, so the full stacked matrix is never formed. If the errors are zero-mean with covariance R and the models are correct, the estimate is unbiased and its covariance is

$$P_0 = (H^TWH)^{-1} = \Lambda^{-1}$$

the formal covariance. It is mapped to any other time with the state-transition matrix,

$$P(t) = \Phi(t,t_0)\,P_0\,\Phi^T(t,t_0)$$

A priori information, a previous solution or an element set with covariance P̄₀ about a state **x̄**₀, enters as one more "measurement" of the state itself:

$$\left(\bar{P}_0^{-1} + H^TWH\right)\delta\hat{\mathbf{x}}_0 = \bar{P}_0^{-1}(\bar{\mathbf{x}}_0 - \mathbf{x}^*_0) + H^TW\,\delta\mathbf{z}$$

A tight a priori pulls the estimate towards **x̄**₀; a loose one leaves the data in charge. Problems 7.2 and 7.3 work the scalar case by hand. The a priori is also how a batch is kept solvable when the data alone cannot determine every parameter, for example a drag scale factor from a two-hour arc.

### 7.2.2 Estimating drag and biases; consider parameters

Parameters that affect the dynamics or the measurements are added to the state when the data can see them. The drag scale factor k is the usual one in low orbit: its partial derivatives enter A through ∂**a**_D/∂k, and Φ carries their effect to every measurement. Measurement biases, a station's range calibration or a receiver's timing offset, are added in the same way, with partials of one or zero.

Some parameters affect the solution but cannot be estimated well from the arc at hand, for instance a station bias with only a few passes. Estimating them would weaken the solution; ignoring them would make the covariance too small. The compromise is to consider them: leave them out of the estimated state, but carry their uncertainty into the covariance. If **c** is a vector of consider parameters with covariance P_cc and H_c the partials of the measurements with respect to them, the consider covariance of the estimate is

$$P_{con} = P_0 + S\,P_{cc}\,S^T,\qquad S = P_0\,H^TWH_c$$

where S is the sensitivity of the estimate to the consider parameters. NASA's navigation filter best-practices report recommends consider analysis for exactly this case, parameters whose uncertainty matters but whose estimation is not justified [NAV-BP]. The range-only example of Section 7.7 carries the five station biases as consider parameters.

**Worked example 7.1 — Batch least squares on six hours of EOSAT-1 GPS fixes.**

**Inputs.** Truth: the simulator's own orbit, SGP4 propagation of the `orbit.yaml` TLE from 2026-08-20 12:00 UTC (TEME treated as inertial over the arc). Measurements: GPS position every 8 s for 6 h (the GPS_NAV housekeeping interval), 2701 fixes, generated with the simulator's noise model, per-axis σ = 5 m × PDOP with PDOP drawn as the simulator does after a fix (Worked example 6.1), seed 7. Each fix is weighted by its own PDOP. Model: J₂–J₄ and drag as in Section 7.1, estimating position, velocity and the drag scale factor k (seven parameters), no a priori. Starting state: the first GPS fix and the true velocity perturbed by 0.1 m/s.

**Method.** Gauss–Newton batch least squares with the variational state-transition matrix; formal covariance from the information matrix, mapped to the arc end with Φ and expressed in the radial, in-track and cross-track (RIC) frame. Actual errors against the SGP4 truth.

**Result.** The fit converges in three iterations. Post-fit residual RMS per axis is 6.71, 7.57 and 7.28 m; the normalised RMS, the RMS of residuals divided by each fix's σ, is 1.202. Table 7.1 compares the formal uncertainty with the actual error.

**Table 7.1** — Six-hour GPS batch fit: formal 1σ against actual error, RIC (m), at the epoch and at the arc end.

| | Radial | In-track | Cross-track | 3D |
|---|---|---|---|---|
| Formal 1σ, epoch | 0.08 | 0.34 | 0.15 | 0.38 |
| Actual error, epoch | −6.82 | 1.71 | −0.51 | 7.04 |
| Formal 1σ, arc end | 0.08 | 0.35 | 0.15 | 0.39 |
| Actual error, arc end | −5.20 | −2.16 | −1.39 | 5.80 |

*[Source: analysis/ch07_batch_gps.py B1–B3]*

The estimated drag scale factor is k = 0.032 ± 0.008, so the data say the drag on the simulator's orbit is about one thirtieth of the configured value, an apparent B of 2465 kg/m². The formal velocity uncertainty at the epoch is 0.36, 0.08 and 0.17 mm/s.

**Check.** Three independent checks agree on what this means. First, the actual error is 18.5 times the formal 3D sigma, so the formal covariance is not credible; the normalised RMS of 1.2, above the value of 1 that white noise and a correct model would give, is the signal in the data that something is unmodelled. Second, the cause is the model difference between SGP4, which generated the truth, and the numerical force model: repeating the fit with SGP4's own WGS-72 constants for μ, R_E and J₂–J₄ lowers the normalised RMS to 1.106 and the epoch error to 5.26 m, and the remaining difference is SGP4's truncated theory, which Chapter 8 measures separately (a best fit of the numerical model to noise-free SGP4 positions over one day leaves 4–7 m RMS per axis). Third, the small k is the SGP4 drag term speaking: the TLE's B* corresponds to far less drag than the configured ballistic coefficient, the subject of finding S5-DR-06 in Chapter 8.

The prediction tells a better story than the epoch. Propagated 24 h past the end of the arc, the solution's actual error against SGP4 is −8.0, −28.7 and −9.9 m RIC, against a formal in-track 1σ of 28.6 m; at 72 h it is −195 m in-track against 220.6 m formal. The in-track growth is dominated by the drag-parameter uncertainty, which the formal covariance captures, while the epoch error is a nearly constant radial offset with a matching velocity difference (13.3 mm/s in-track at the arc end) that leaves the orbital energy, and so the prediction, almost untouched. Against the proposed definitive-orbit requirement of 20 m 3D (1σ) `[EXTENSION]` (X3), the actual 7.0 m meets it with margin; the evidence comes from the analysis of the actual error, since the formal 0.38 m describes the noise alone.

*[Source: analysis/ch07_batch_gps.py B7, B8; analysis/ch08_sgp4_vs_numerical.py N1]*

**Arc length.** With a 2 h arc the formal 3D sigma at the epoch is 0.75 m and k = 0.454 ± 0.163, essentially undetermined; with a 12 h arc the formal sigma falls to 0.27 m and k to 0.038 ± 0.001. The actual error stays between 7 and 8 m at the epoch in all three cases, because the model difference sets it. Lengthening the arc helps the parameters the dynamics reveal slowly, drag above all, and does nothing for an error the model cannot represent.

**Correlated measurement error.** The simulator's GPS noise is white (finding S5-DR-05). To see what a real receiver's correlated errors do, the same fit was repeated with a first-order Gauss–Markov error of 3 m steady-state σ and a 30-minute time constant added to every axis, an assumption representing slowly varying broadcast ephemeris and clock errors. The normalised RMS rises only to 1.282, the formal sigma is unchanged at 0.38 m, the actual epoch error is 8.38 m, and the estimated k jumps to 0.106 ± 0.008, absorbing part of the slow error as if it were drag. Figure 7.2 shows the two sets of residuals. The correlated case looks almost the same in a plot of individual residuals; its 10-minute running mean wanders where the white case stays flat. Testing residuals for correlation as well as for size is the cheap way to catch this.

![Figure 7.2](figures/out/fig_s5_07_2_residuals.png)

**Figure 7.2** — Post-fit residuals of the six-hour GPS batch fit, normalised by each fix's σ, for the simulator's white noise (upper) and with an added 3 m Gauss–Markov error (lower), with ±3 bounds and the 10-minute running mean of the x component.

*[Source: analysis/ch07_batch_gps.py B1, B4; figures/scripts/fig_s5_07_2_residuals.py]*

## 7.3 Sequential estimation

### 7.3.1 Kalman and extended Kalman filters

A sequential estimator updates its state and covariance at each measurement. Between measurements it propagates both:

$$\hat{\mathbf{x}}_k^- = \hat{\mathbf{x}}_{k-1}^+ + \int_{t_{k-1}}^{t_k}\mathbf{f}(\mathbf{x},t)\,dt,\qquad P_k^- = \Phi_k\,P_{k-1}^+\,\Phi_k^T + Q_k$$

where Φ_k = Φ(t_k, t_{k−1}) and Q_k is the process noise covariance, discussed below. At a measurement it forms the innovation ν_k = z_k − h(**x̂**_k⁻), its covariance S_k = H̃_k P_k⁻ H̃_kᵀ + R_k, the gain K_k = P_k⁻ H̃_kᵀ S_k⁻¹, and updates

$$\hat{\mathbf{x}}_k^+ = \hat{\mathbf{x}}_k^- + K_k\,\nu_k$$

$$P_k^+ = (I - K_k\tilde{H}_k)\,P_k^-\,(I - K_k\tilde{H}_k)^T + K_k R_k K_k^T$$

The second form of the covariance update, the Joseph form, stays symmetric and positive definite in finite arithmetic, and is preferred for that reason [NAV-BP]. Because the reference is re-centred on the latest estimate at every step, this is the extended Kalman filter (EKF): the linearisation follows the estimate instead of a fixed reference trajectory. With no process noise and the same data, an EKF and a batch fit converge to the same answer at the end of the arc; the difference is in how they handle what the model leaves out.

### 7.3.2 Process noise: state-noise and dynamic-model compensation

A batch fit assumes the force model is perfect over the arc. A filter running for days cannot, so it admits that the true acceleration differs from the model by an unknown random amount, and represents it as process noise. In state-noise compensation (SNC) the unmodelled acceleration is white noise of spectral density σ_a² on each axis, which over an interval Δt adds to the position-velocity covariance

$$Q = \sigma_a^2\begin{bmatrix}\tfrac{\Delta t^3}{3}I & \tfrac{\Delta t^2}{2}I\\ \tfrac{\Delta t^2}{2}I & \Delta t\,I\end{bmatrix}$$

Too little process noise and the filter becomes over-confident, its gain falls towards zero, and it stops following the data. Too much and it throws away the dynamics and follows every noisy measurement. In dynamic-model compensation (DMC) the unmodelled acceleration is instead estimated as extra states, each a first-order Gauss–Markov process with a time constant τ, so a slowly varying or nearly constant unmodelled force, such as a drag error, is tracked as a quantity in its own right. DMC costs three more states and two more tuning numbers (σ and τ); it is the better choice when the dominant model error is a slowly varying force, and the EOSAT-1 example shows why.

A useful rule of thumb follows from the steady-state behaviour of a filter with a white-acceleration model. Per axis, such a filter behaves like a second-order tracking loop whose natural frequency is

$$\omega \approx \left(\frac{\sigma_a^2}{\sigma_z^2\,\Delta t}\right)^{1/4}$$

for position measurements of σ_z every Δt. A constant unmodelled acceleration a_u then leaves a steady lag error of about a_u/ω². The rule predicts, before any simulation, how much process noise a known force-model error needs.

### 7.3.3 Smoothing

A filter's estimate at time t uses only the measurements up to t. For reconstruction after the fact, the definitive orbit used for geolocating images or calibrating a burn, a smoother runs a second pass backward in time and combines both directions, so every estimate uses all the data. The Rauch–Tung–Striebel form stores the filter's predicted and updated estimates and covariances and corrects them backwards with a gain built from Φ and the stored covariances. A smoothed filter with SNC and a batch fit with a well-chosen arc give comparable definitive orbits; the batch is simpler to run and to audit, which is why ground orbit determination for small missions is usually a batch.

**Worked example 7.2 — An EKF on EOSAT-1 GPS fixes and its tuning.**

**Inputs.** Measurements: the simulator GPS model as in Worked example 7.1, 8 s spacing, 6 h. Truth: a numerical orbit with the configured drag (B = 77.9 kg/m², design density), started from the SGP4 epoch state. Filter: J₂–J₄ only, so drag, an along-track acceleration of a_u = 2.39 × 10⁻⁷ m/s², is the unmodelled force; one fourth-order Runge–Kutta step per 8 s interval; Φ_k to second order from A; Joseph update; initial covariance 1 km and 1 m/s per axis with the initial error drawn from it. SNC with σ_a = 5 × 10⁻⁷, 5 × 10⁻⁶, 8 × 10⁻⁶, 1.5 × 10⁻⁵ and 5 × 10⁻⁵ m/s².

**Method.** For each tuning, 25 Monte Carlo runs with independent noise and initial errors; NEES averaged over the runs at each epoch and compared with the 95 % bounds for 6 × 25 degrees of freedom, after the first hour; NIS mean; actual position RMS. The lag rule of Section 7.3.2 as an independent prediction of the along-track error.

**Result.** Table 7.2.

**Table 7.2** — EKF consistency against process-noise tuning (25 runs, truth with unmodelled drag). The NEES 95 % bounds for 25 runs are 4.72–7.43 about an expected value of 6; the expected NIS is 3.

| σ_a (m/s²) | Mean NEES | Epochs inside NEES bounds | Mean NIS | Position RMS per axis (m) | Along-track RMS (m) | Lag rule a_u/ω² (m) |
|---|---|---|---|---|---|---|
| 5 × 10⁻⁷ | 1472.37 | 0.00 | 4.60 | 4.11 | 6.60 | 8.13 |
| 5 × 10⁻⁶ | 9.09 | 0.00 | 3.00 | 0.61 | 0.68 | 0.81 |
| 8 × 10⁻⁶ | 5.04 | 0.73 | 2.99 | 0.53 | 0.62 | — |
| 1.5 × 10⁻⁵ | 3.50 | 0.00 | 2.98 | 0.54 | 0.64 | — |
| 5 × 10⁻⁵ | 3.16 | 0.00 | 2.97 | 0.71 | 0.69 | 0.08 |

*[Source: analysis/ch07_ekf_gps.py K2, K3, K5]*

**Check.** The lag rule predicts 8.13 m of along-track lag for the smallest process noise, and the single-run filter in Figure 7.3 drifts to about 10 m in-track while its 3σ envelope stays near ±1.3 m; the 25-run along-track RMS is 6.60 m. At σ_a = 5 × 10⁻⁶ the rule predicts 0.81 m, matching the 0.68 m along-track RMS. The NIS test alone does not separate the tunings well: it is 4.60 for the badly under-tuned filter and close to 3 for all the others, because the innovations are dominated by the 6–9 m measurement noise. NEES, which needs the truth and so is available only in simulation, discriminates sharply: 8 × 10⁻⁶ m/s² gives a mean NEES of 5.04 with 73 % of epochs inside the bounds, the consistent tuning; 5 × 10⁻⁶ is over-confident and 1.5 × 10⁻⁵ and above are conservative. The consistent filter's actual error is barely smaller than its neighbours' (0.53 m per axis against 0.54 m and 0.61 m), so the purpose of tuning for consistency is a covariance that can be believed, which a filter tuned for the smallest error alone would not guarantee.

![Figure 7.3](figures/out/fig_s5_07_3_ekf.png)

**Figure 7.3** — EKF along-track (blue) and radial (orange) position error for one run, with the filter's ±3σ along-track envelope, for σ_a = 5 × 10⁻⁷ m/s² (upper: the filter lags the unmodelled drag and its covariance does not admit it) and 8 × 10⁻⁶ m/s² (lower: consistent).

*[Source: analysis/ch07_ekf_gps.py; figures/scripts/fig_s5_07_3_ekf.py]*

**When the truth is SGP4.** Run against the simulator's SGP4 orbit instead, the same filter cannot be made consistent by SNC: with σ_a = 5 × 10⁻⁵ m/s² the mean NEES over 10 runs is 304, the actual RMS error is 2.99, 3.89 and 0.72 m RIC against formal values of 0.88, 0.77 and 0.72 m. The SGP4 orbit differs from the numerical model by a smooth, nearly periodic pattern of several metres (Chapter 8), which is neither white nor a constant force. This is the practical meaning of the consistency test: when NEES or the residual statistics fail for every reasonable tuning, the model is wrong, and more process noise is the wrong fix.

*[Source: analysis/ch07_ekf_gps.py K4]*

## 7.4 Is the estimator telling the truth?

Every operational orbit determination should pass a short list of tests before its products are released, and the list is the same for batch and sequential estimators [NAV-BP].

- **Residual size.** The post-fit normalised RMS should be close to 1. Well above 1 means the noise model is optimistic or the force model incomplete; well below means the weights are too pessimistic.
- **Residual structure.** Residuals should look like noise: no trends with time, elevation, temperature or attitude; no step at a manoeuvre; no correlation from one sample to the next beyond what the noise model allows. A running mean, a histogram and a plot against elevation catch most problems.
- **Outliers.** Measurements whose residuals exceed a threshold, typically 3 to 5σ, are edited out and the fit repeated. The editing must be reported, since a fit that edits half its data has a model problem.
- **Innovation consistency (filters).** The NIS, νᵀS⁻¹ν, should average to the measurement dimension, and its time series should stay inside χ² bounds.
- **Estimation-error consistency (simulation).** The NEES, (**x̂** − **x**)ᵀP⁻¹(**x̂** − **x**), averaged over Monte Carlo runs, should lie inside the χ² bounds for the state dimension. It needs the truth, so it is a design and verification tool, run on simulated data before flight and on the simulator in training.
- **Overlap and prediction tests.** Two solutions from overlapping arcs should agree within their combined covariance in the overlap; a prediction should agree with the next solution within the propagated covariance. These are the flight equivalents of NEES, and they are what established that the six-hour batch of Worked example 7.1 predicts better than its epoch error suggests.

Worked example 7.1 failed the residual-size test mildly (1.2) and would have failed an overlap test on the epoch state badly; Worked example 7.2 shows NEES separating a consistent filter from an over-confident one where NIS could not. Both are typical: the cheap tests on flight data catch gross problems, and the expensive tests in simulation are what earn a covariance the right to be sent to a screening service.

## 7.5 Covariance analysis and tracking requirements

Covariance analysis answers design questions without measurements. Given a reference trajectory, a measurement schedule and its noise model, the information matrix Λ = Σ H_kᵀ W_k H_k can be built from partials alone, and its inverse is the covariance the estimator would achieve if the models were right. Adding consider parameters gives a more honest version. Mapping the covariance forward, with the drag uncertainty included, gives the prediction accuracy. The method is linear, fast and exact for the linearised problem, and it is how tracking requirements are set before launch.

**Worked example 7.3 — How many stations does range-only orbit determination need?**

**Inputs.** EOSAT-1 reference orbit over one day from the epoch (truth with drag at 1.3 times the design density); two-way range every 10 s from each station above its 5° mask, σ = 10 m, station biases of 5 m (1σ) carried as consider parameters `[EXTENSION]` (X2); state and drag scale factor estimated. Stations added in order of passes per day: Svalbard, Troll, Inuvik, Iqaluit, O'Higgins. Prediction 24 h past the arc end, with a 20 % (1σ) density forecast error over the prediction day added in quadrature (536 m for B = 77.9 kg/m² and 1962 m for B = 21.3 kg/m², Worked example 5.3).

**Method.** Information matrix and consider covariance from the partials along the reference; state-transition matrices to the arc end and the prediction time.

**Result.** Table 7.3 and Figure 7.4.

**Table 7.3** — Covariance analysis for range-only orbit determination of EOSAT-1 (one-day arc).

| Stations | Passes per day | Ranges | 3D position at arc end, 1σ (m) | Along-track at +24 h, OD only (m) | With density error, B = 77.9 (m) | With density error, B = 21.3 (m) |
|---|---|---|---|---|---|---|
| Svalbard | 13.0 | 606 | 10.9 | 76.8 | 542 | 1964 |
| + Troll | 24.0 | 1118 | 9.3 | 85.3 | 543 | 1964 |
| + Inuvik | 34.5 | 1562 | 4.7 | 41.6 | 538 | 1963 |
| + Iqaluit | 43.5 | 1945 | 4.3 | 43.0 | 538 | 1963 |
| + O'Higgins | 51.5 | 2297 | 3.9 | 42.5 | 538 | 1963 |

*[Source: analysis/ch07_covariance.py V1, V2]*

![Figure 7.4](figures/out/fig_s5_07_4_covariance.png)

**Figure 7.4** — Covariance analysis for EOSAT-1 range-only orbit determination: 3D position at the end of a one-day arc and along-track uncertainty 24 h later, as stations are added, with and without the density forecast error.

*[Source: analysis/ch07_covariance.py; figures/scripts/fig_s5_07_4_covariance.py]*

**Check.** Adding the second station slightly worsens the along-track prediction, from 76.8 to 85.3 m, because each new station brings a new unknown bias in the consider covariance; the third, Inuvik, at a different longitude, brings the geometry that halves it. The consider covariance is checked against Monte Carlo in Worked example 7.4.

**Tracking requirements.** Even a single high-latitude station determines EOSAT-1's position at the arc end to about 11 m from one day of ranging, and three stations to under 5 m. The prediction a day later is set almost entirely by the density forecast: 538 m against an orbit-determination contribution of 42.5 m with all five stations. The proposed requirement X3, 1 km along-track at 24 h, is met with any station set for the configured B and missed by a factor of two with the geometric B of finding S5-DR-04, whatever the tracking. Adding stations leaves the 538 m unchanged; a better density forecast, a shorter prediction interval or a smaller, better-known ballistic coefficient would reduce it.

## 7.6 On-board navigation for small satellites

On-board orbit determination puts a filter, usually an EKF with GNSS measurements, in the flight software. It gives the attitude control system a continuous orbit for nadir pointing and Sun and Earth vectors, it tags payload data with position and time, and it lets the spacecraft run autonomously between passes. NASA's survey of small-spacecraft navigation notes both routes: on-board solutions from GNSS receivers, and on-board propagation of an orbit uploaded from ground tracking [SST-SOA-5].

The trade for a small mission turns on four questions. Does any function need the orbit in real time with better accuracy than a propagated upload provides? Is there processor time and flight-software effort for a filter, its tuning and its fault handling? Does the receiver run continuously? And who verifies the filter, since an on-board estimator that diverges without raising an alarm is worse than none? EOSAT-1's manual states that the on-board computer runs the attitude software's orbit determination and that orbit control is ground-planned (`manual/07_orbit_ops.md` §5); the ground can also upload a state vector through the same parameters the GPS fills (Chapter 8.6). For EOSAT-1 the on-board orbit serves pointing and time tagging, both satisfied by tens of metres, while every product that matters for manoeuvres and conjunctions comes from ground batch orbit determination on downlinked GPS fixes. That division, simple on board and careful on the ground, is the usual answer for small missions without autonomous orbit control.

## 7.7 EOSAT-1 orbit determination

### 7.7.1 From GPS telemetry

Worked examples 7.1 and 7.2 are the GPS case. For operations the procedure is a six-hour or longer batch on the GPS_NAV fixes with the fix status as the validity flag, PDOP weighting, a drag scale factor estimated, residual and overlap tests, and the prediction accuracy judged from overlap tests in preference to the formal epoch covariance. On the simulator, the drag parameter recovered from the data will not match the configured B until finding S5-DR-06 is resolved.

### 7.7.2 Range-only, GPS-denied

If the GPS receiver fails, EOSAT-1's orbit must come from ranging alone. Covariance analysis (Worked example 7.3) says that is feasible; a Monte Carlo test says whether the estimator achieves it.

**Worked example 7.4 — EOSAT-1 orbit determination from ground range only.**

**Inputs.** As Worked example 7.3, with all five stations. Truth: numerical orbit with drag at 1.3 times the design density, unknown to the estimator. Each run draws new noise and new station biases (5 m, 1σ). Start: truth perturbed by 200 m per axis in position and 0.2 m/s in velocity. Arcs of 1 day (2297 ranges) and 3 days (6742 ranges); five runs for the 1-day arc and three for the 3-day arc.

**Method.** Batch least squares estimating state and k; biases as consider parameters; actual errors against truth; prediction 24 h past the end of the 1-day arc.

**Result.** For the 1-day arc the formal 3D 1σ at the arc end is 1.2 m and the consider 3D 1σ 3.9 m (3.3, 1.8 and 1.1 m RIC); the Monte Carlo RMS error is 4.1, 1.1 and 1.3 m (3D 4.5 m). The drag scale factor is recovered as 1.304 ± 0.007 against the true 1.3. Predicted 24 h ahead, the consider along-track 1σ is 42.5 m and the actual error in the first run 27.3 m. For the 3-day arc the consider 3D 1σ falls to 2.9 m and the Monte Carlo RMS to 3.6 m, with k determined to better than 0.001.

**Check.** The consider covariance is consistent with the Monte Carlo errors (3.9 m against 4.5 m RMS over five runs for the 1-day arc; 2.9 m against 3.6 m over three runs for the 3-day arc, both within the scatter of a few runs), while the formal covariance (1.2 m and 0.7 m) is too small by a factor of three to five because it ignores the biases. The drag estimate recovers the deliberate 30 % density error. The range count is 2297 per day here, against 2313 in the simulator's own contact model (Worked example 6.2); the difference comes from the WGS-84 station positions and numerical truth used here against the simulator's 6371 km station model and SGP4.

*[Source: analysis/ch07_range_only.py R1–R4]*

Ranging from five polar stations is therefore a complete backup for EOSAT-1's orbit determination, with definitive accuracy of a few metres. The small uncertainty comes from the large number of samples and the strong dynamics constraint; it depends on the bias model being honest, and in flight it would be confirmed by comparing range-only and GPS solutions during commissioning.

### 7.7.3 After a burn: re-estimating the orbit and calibrating the thruster

A manoeuvre breaks the dynamics model at one instant. The standard practice is to determine the orbit before the burn and after it on separate arcs, each ending or starting at the burn time, and to difference the two velocity estimates at the burn epoch. The difference is the achieved Δv, with a covariance equal to the sum of the two velocity covariances when the arcs share no data. Comparing it with the commanded Δv gives the thrust scale factor and the pointing error that the next burn should correct.

**Worked example 7.5 — Recovering a burn and the thrust scale factor.**

**Inputs.** Burn: 0.85 m/s prograde, the `orbit_manoeuvre` default of the former monopropellant baseline; on the iodine baseline the same Δv is a block of eleven 20-minute arcs between the two orbit determinations, and the example treats the block as one impulse, which a flight analysis would replace by modelling the arcs as a force in the orbit determination (Chapter 9, §9.5). For the example the module is assumed to deliver 3 % less than commanded (scale factor 0.97) with the thrust vector 0.5° off towards radial, the misalignment of X4 `[EXTENSION]` put in its worst direction. Burn at 6 h after the epoch, impulsive (Chapter 9 shows the finite-burn loss is negligible at this size). Truth: numerical orbit with the configured drag. Orbit determination: six-hour GPS batch before and after the burn, as in Worked example 7.1.

**Method.** Δv̂ = **v̂**_after(t_b) − **v̂**_before(t_b) in RIC; covariance P_Δv = P_v,before + P_v,after; scale factor |Δv̂|/0.85 m/s; misalignment from the radial and in-track components. Independent check on the change in semi-major axis: vis-viva before and after against the Gauss result Δa = 2a²vΔv_t/μ.

**Result.** The true burn is 7.20 mm/s radial and 824.47 mm/s in-track. The estimate is 6.93, 824.47 and 0.39 mm/s RIC with 1σ of 0.52, 0.12 and 0.24 mm/s. The thrust scale factor is 0.9700 ± 0.0001 and the misalignment in the radial–in-track plane 0.48 ± 0.04°, against the true 0.97 and 0.5°. The osculating semi-major axis rises by 1481.0 m; the Gauss expression gives 1480.6 m.

**Check.** All estimates lie within 1σ of truth. The along-track uncertainty of 0.12 mm/s is 0.015 % of the burn, so a 0.85 m/s burn calibrates the module far better than its performance varies from burn to burn. That conclusion is optimistic in one respect: the truth here obeys the estimator's force model exactly. With the model differences of Worked example 7.1, the velocity errors at the burn epoch reach millimetres per second (13.3 mm/s in-track in that example) and are partly common to both arcs, so they partly cancel in the difference; the scale factor would then be known to between a few tenths of a per cent and about 1.6 %, depending on how much cancels, which is still enough to correct the next burn (Problem 7.9).

*[Source: analysis/ch07_burn_calibration.py C1–C3]*

## 7.8 Verification of an orbit-determination system

An orbit-determination system is verified in three steps. The software is verified against cases with known answers: simulated data from a truth model, where the NEES test checks the covariance as well as the estimate, and the same tracking data processed by an independent open estimator such as GMAT's [GMAT-SW], where the solutions should agree within their uncertainties. TOOLS.md lists these as the benchmarks of the planned tools/odkit. The measurement and force models are validated in flight during commissioning by comparing GPS-only, range-only and catalogue solutions and by overlap tests. The products are then checked routinely by the tests of Section 7.4, with every release recording the arc, the residual statistics, the edited data and the estimated parameters, so that a later anomaly can be traced to the orbit that was used.

## Summary

Batch least squares solves the normal equations (HᵀWH)δ**x̂** = HᵀWδ**z** about a reference trajectory and iterates; its formal covariance (HᵀWH)⁻¹ is correct only if the noise is white and the model complete. The EKF propagates and updates state and covariance at each measurement and needs process noise; a white-acceleration model behaves like a tracking loop that lags a constant unmodelled force by about a_u/ω², which for EOSAT-1's drag predicts the 8 m lag of an under-tuned filter. On six hours of simulated EOSAT-1 GPS fixes the batch achieves 7.0 m actual error against a 0.38 m formal sigma, the difference coming from the gap between SGP4 and the numerical model; predictions agree with their covariance better than the epoch state does. NEES discriminates filter tunings where NIS cannot, and selects σ_a = 8 × 10⁻⁶ m/s² for drag as the unmodelled force. Range from the five stations alone determines the orbit to about 4 m from one day of data, and a covariance analysis shows that EOSAT-1's 24-hour prediction is limited by the density forecast, about 540 m for the configured B and 2 km for the geometric one, while tracking contributes about 40 m. Two orbit determinations around a 0.85 m/s burn recover its thrust scale factor to 0.01 % in an ideal model and to between a few tenths of a per cent and 1.6 % with realistic model errors.

## Problems

**7.1** Starting from J = (δ**z** − Hδ**x**)ᵀW(δ**z** − Hδ**x**), derive the normal equations and show that the estimate's covariance is (HᵀWH)⁻¹ when W = R⁻¹.

**7.2** A constant x is measured three times, z = 10.2, 9.8 and 10.5, each with σ = 0.5. Find the least-squares estimate and its σ. Repeat with an a priori x̄ = 9.5 with σ = 0.5.

**7.3** Repeat Problem 7.2 with the a priori σ tightened to 0.1. What has the a priori done to the estimate, and when would you accept that?

**7.4** From Worked example 7.1, compare the uncertainty of the drag scale factor from 2 h, 6 h and 12 h arcs. Explain why drag becomes observable only over several orbits, using the along-track error growth of Chapter 5.

**7.5** A filter on EOSAT-1 GPS fixes (σ_z = 6 m every 8 s) must keep its lag to a 20 % drag error (a_u = 0.2 × 2.39 × 10⁻⁷ m/s²) below 1 m. What white-acceleration spectral density σ_a does the lag rule require?

**7.6** A filter's position error at one epoch is (3, −2, 1) m with covariance diag(4, 4, 1) m². Compute the NEES and decide whether this single sample is consistent at the 95 % level.

**7.7** An orbit solution has a semi-major-axis uncertainty of 1 m (1σ). Ignoring drag, how large is the along-track uncertainty 24 h later?

**7.8** Make the case for and against an on-board EKF on EOSAT-1, using the four questions of Section 7.6. What would change your answer?

**7.9** Two orbit determinations around a 0.85 m/s burn each give the velocity with 0.3 mm/s (1σ) per axis, independent. What is the 1σ uncertainty of the thrust scale factor?

**7.10** Planet's early constellations determined their orbits without GNSS receivers [FOSTER-2015]. Explain which measurements and which properties of their operations made that possible, and what EOSAT-1 would lose if it did the same.

## Answers

**7.1** ∂J/∂δ**x** = −2HᵀW(δ**z** − Hδ**x**) = 0 gives (HᵀWH)δ**x̂** = HᵀWδ**z**; E[δ**x̂**δ**x̂**ᵀ] = (HᵀWH)⁻¹HᵀWRWH(HᵀWH)⁻¹ = (HᵀWH)⁻¹ with W = R⁻¹.

**7.2** x̂ = 10.167, σ = 0.289; with the a priori, x̂ = 10.000, σ = 0.250.

**7.3** x̂ = 9.571, σ = 0.094: the a priori dominates; acceptable only if it is independent and really that good.

**7.4** σ_k = 0.163, 0.008 and 0.001 for 2, 6 and 12 h. Drag shows itself through along-track drift growing as t², so its signature rises above the noise only after several orbits.

**7.5** ω = 2.19 × 10⁻⁴ rad/s, σ_a = 8.11 × 10⁻⁷ m/s².

**7.6** NEES = 4.25, inside the 95 % χ²(3) interval of 0.216 to 9.35.

**7.7** 3π × 1 m per orbit × 15.24 orbits = 144 m.

**7.8** Open answer.

**7.9** √2 × 0.3 mm/s ÷ 0.85 m/s = 0.00050, i.e. 0.05 %.

**7.10** Open answer: ground radar and optical tracking and the public catalogue, frequent updates and an operational tolerance for kilometre-level predictions; EOSAT-1 would lose the metre-level definitive orbit for geolocation and the prompt post-burn calibration.

*[Source: analysis/ch07_problems.py; analysis/ch07_batch_gps.py B5]*

## References

Open sources cited in this chapter (full entries in SOURCES.md):

- [NAV-BP] Carpenter, J. R. and D'Souza, C. N., *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018.
- [SST-SOA-5] NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 5, 2026.
- [GMAT-SW] NASA, *General Mission Analysis Tool*, open-source software.
- [FOSTER-2015] Foster, C., Hallam, H. and Mason, J., arXiv:1509.03270, 2015.
- [CCSDS-TDM] CCSDS 503.0-B-2, *Tracking Data Message*, 2020.

Further reading (closed): Tapley, Schutz and Born, *Statistical Orbit Determination*; Montenbruck and Gill, *Satellite Orbits*.

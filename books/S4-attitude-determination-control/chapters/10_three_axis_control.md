# Chapter 10 — Three-axis control with reaction wheels

> **Recommended background.** Chapter 2 (quaternion conventions and the attitude error), Chapter 3 (Euler's equations with a wheel cluster), Chapter 6 (wheel allocation and the null space), Chapter 8 (the MEKF that supplies the estimate). ECSS-E-HB-60A, the ECSS control engineering handbook, describes the control design and verification process that this chapter applies [ECSS-E-HB-60A].

Once the wheels are commissioned, EOSAT-1 points its imager with a quaternion-feedback controller that drives four reaction wheels in a pyramid. The controller is short. In the simulator it is a dozen lines (`AOCSBasicModel._pd_torque`), and its gains are two numbers per mode in the configuration. The engineering is in what surrounds those lines: how the reference attitude and its rate are generated, how a 120° acquisition is kept from spinning the spacecraft up past its safety threshold, how the sample rate and the estimator's update rate eat into the phase margin, how much sensor noise reaches the line of sight, and how far the bandwidth must stay below the first mode of the deployed wings.

This chapter derives the quaternion PD law and its Lyapunov stability proof, turns a bandwidth and damping specification into gains, and adds integral action for the quasi-static disturbance. It then treats tracking of a rotating reference, large-angle manoeuvres, and the loop in the frequency domain. Each step is checked on EOSAT-1, analytically (`analysis/ch10_loop_design.py`) and in the simulator (`analysis/ch10_sim_loop.py`, driving `AOCSBasicModel` through `analysis/sim_harness.py`) [EOSAT1-SIM]. One of those checks shows that the loop the simulator closes is not the loop its configuration describes, and the chapter uses that finding to show how such a discrepancy is caught and handled at a design review.

## Learning objectives

By the end of this chapter you will be able to:

1. Derive quaternion-feedback PD and PID laws and prove stability with a Lyapunov function.
2. Choose gains from bandwidth and damping and check them against sensor noise, sample rate, actuator limits and flexible modes.
3. Track a rotating reference (LVLH nadir) with rate feed-forward and gyroscopic compensation.
4. Plan rate-limited slews and handle large-angle acquisition without saturating the rate.
5. Analyse the closed loop in the frequency domain, including discretisation and delay.

---

## 10.1 Error dynamics and the quaternion PD law

### 10.1.1 Lyapunov stability

Let $\hat q$ be the estimated attitude and $q_r$ the reference, both scalar-last quaternions mapping inertial to body axes as in Chapter 2. The error quaternion that rotates the estimate onto the reference is

$$\delta q = \hat q^{-1}\otimes q_r = \begin{bmatrix}\delta\mathbf q_v\\ \delta q_4\end{bmatrix}$$

For a small error, $\delta\mathbf q_v\approx\tfrac12\delta\boldsymbol\theta$, where $\delta\boldsymbol\theta$ is the rotation vector in body axes. EOSAT-1's library returns $\delta\boldsymbol\theta=2\,\delta\mathbf q_v$, after flipping the sign of the whole quaternion if $\delta q_4<0$ so that the error always describes the shorter of the two rotations (`smo_common.attitude.quat_error_vec`) [EOSAT1-SIM].

Consider first the regulation problem, a fixed reference and no disturbance, with the body rate $\boldsymbol\omega$ and a quaternion error $\mathbf q_v, q_4$ measured from the target. The law

$$\boldsymbol\tau = -k\,\mathbf q_v - \mathbf K_d\,\boldsymbol\omega$$

with scalar $k>0$ and positive-definite $\mathbf K_d$ is globally stabilising apart from the unwinding question discussed below. Take the candidate

$$V = \tfrac12\boldsymbol\omega^\mathsf{T}\mathbf I\boldsymbol\omega + 2k(1-q_4)$$

which is zero only at $\boldsymbol\omega=0$, $q_4=1$ and positive elsewhere. Euler's equation gives $\mathbf I\dot{\boldsymbol\omega}=\boldsymbol\tau-\boldsymbol\omega\times\mathbf I\boldsymbol\omega$ and the quaternion kinematics give $\dot q_4=-\tfrac12\mathbf q_v\cdot\boldsymbol\omega$. Then

$$\dot V = \boldsymbol\omega^\mathsf{T}\boldsymbol\tau - \boldsymbol\omega^\mathsf{T}(\boldsymbol\omega\times\mathbf I\boldsymbol\omega) + k\,\mathbf q_v\cdot\boldsymbol\omega = -\boldsymbol\omega^\mathsf{T}\mathbf K_d\boldsymbol\omega \le 0$$

because $\boldsymbol\omega^\mathsf T(\boldsymbol\omega\times\mathbf a)=0$ for any $\mathbf a$. $\dot V$ vanishes only where $\boldsymbol\omega=0$; on that set the dynamics reduce to $\mathbf I\dot{\boldsymbol\omega}=-k\mathbf q_v$, so $\boldsymbol\omega$ stays zero only if $\mathbf q_v=0$. By LaSalle's invariance principle the state converges to $\boldsymbol\omega=0$, $\mathbf q_v=0$, which is $q_4=\pm1$: the same physical attitude described by two quaternions. The candidate above treats $q_4=-1$ as a maximum of $V$, so a spacecraft starting near $q_4=-1$ would turn almost a full revolution to reach $q_4=+1$. Choosing the sign of $\delta q$ so that $\delta q_4\ge0$, as EOSAT-1 does, removes this unwinding: the controller always turns through the smaller angle, at the cost of a switch in the law at exactly 180°.

With EOSAT-1's error vector $\delta\boldsymbol\theta=2\,\delta\mathbf q_v$, the law $\boldsymbol\tau=K_p\,\delta\boldsymbol\theta-\dots$ corresponds to $k=2K_p$ in the proof, and the Lyapunov function becomes $\tfrac12\boldsymbol\omega^\mathsf T\mathbf I\boldsymbol\omega+4K_p(1-q_4)$. For a diagonal $\mathbf K_p$ that is not a multiple of the identity, this proof does not carry over, because $\mathbf q_v^\mathsf T\mathbf K_p\boldsymbol\omega$ is no longer the derivative of a function of $q_4$ alone, and a different Lyapunov function is needed. For EOSAT-1 the per-axis gains matter at small angles, where the linear analysis of Section 10.1.2 applies axis by axis, while at large angles the error saturation of Section 10.3.2 caps the error at a fixed magnitude.

### 10.1.2 Gains from bandwidth and damping

For small errors about a principal axis with inertia $I$, the law $\tau=K_p\,\delta\theta-K_d\,\dot\theta$ acting on the full angle $\delta\theta$ gives the closed loop

$$I\ddot\theta + K_d\dot\theta + K_p\theta = 0$$

with natural frequency $\omega_n=\sqrt{K_p/I}$ and damping ratio $\zeta=K_d/(2\sqrt{K_pI})$. The gains for a specified $\omega_n$ and $\zeta$ are therefore

$$K_p = I\omega_n^2, \qquad K_d = 2\zeta I\omega_n \qquad (\text{error } \delta\theta)$$

If the law acts on the vector part of the error quaternion, $\tau=K_p\,\delta q_v-K_d\dot\theta$ with $\delta q_v\approx\delta\theta/2$, the same specification needs twice the proportional gain:

$$K_p = 2I\omega_n^2, \qquad K_d = 2\zeta I\omega_n \qquad (\text{error } \delta\mathbf q_v)$$

The second form is the one usually quoted for quaternion feedback. EOSAT-1's configuration states it, "Kp = 2 I wn^2, Kd = 2 zeta I wn" (`aocs.yaml control`), and the code computes exactly those matrices with the stowed inertia [EOSAT1-CFG]. The code then multiplies $K_p$ by `quat_error_vec`, which is $\delta\boldsymbol\theta=2\,\delta\mathbf q_v$. The proportional term is twice as strong as the configuration intends. Substituting $K_p=2I\omega_n^2$ into the first closed-loop form gives the loop that actually runs:

$$\omega_{eff} = \sqrt2\,\omega_n, \qquad \zeta_{eff} = \frac{\zeta}{\sqrt2}$$

The product $\zeta_{eff}\omega_{eff}=\zeta\omega_n$ is unchanged, so the 2 % settling envelope $4/(\zeta\omega_n)$ is what the configuration expects. The overshoot and the bandwidth are not.

**Worked example 10.1 — Gains per mode.**

*Inputs.* `aocs.yaml control.modes` bandwidth and damping for each wheel mode; stowed inertia diagonal 0.180, 0.150, 0.060 kg m² [EOSAT1-CFG].

*Method.* Gains from the configuration's formula; the effective loop from the error definition; overshoot $\exp(-\pi\zeta/\sqrt{1-\zeta^2})$ for both; settling $4/(\zeta\omega_n)$ (`analysis/ch10_loop_design.py`). Then a test in the simulator: NOMINAL settled for 1200 s, a rate impulse of 0.05 ° s⁻¹ added about body Y, and the error about Y recorded each second; the damping ratio follows from the ratio of the first two opposite peaks, $\zeta=\ln(1/r)/\sqrt{\pi^2+\ln^2(1/r)}$, and the frequency from their spacing.

*Result.* Table 10.1. For NOMINAL the gains are $K_p=5.76\times10^{-4}$, $4.80\times10^{-4}$ and $1.92\times10^{-4}$ N m rad⁻¹ and $K_d=1.01\times10^{-2}$, $8.40\times10^{-3}$ and $3.36\times10^{-3}$ N m s rad⁻¹ about X, Y and Z. The intended loop (ω_n 0.040 rad s⁻¹, ζ 0.70) would overshoot 4.6 %; the effective loop has ω = 0.0566 rad s⁻¹ (9.00 mHz) and ζ = 0.495 and overshoots 16.7 %. Settling is 143 s in both. In the simulator the first peak after the kick was 0.4575° at 20 s and the second −0.0727° at 82 s, a ratio of 0.159, giving ζ = 0.505 and ω_n = 0.0587 rad s⁻¹ (Figure 10.1).

*Sanity check.* The simulator's measured damping and frequency agree with the effective loop to 2 % and 4 % and disagree with the intended loop by 28 % and 47 %. The test is independent of the analytic calculation: it uses the full nonlinear model with the estimator, sensor noise, wheel dynamics and disturbances. The NOMINAL settling time also matches the simulator's own test, which requires the NOMINAL error to stay inside an imaging band after 1200 s (`test_nominal_steady_state_error_band`).

**Table 10.1** — EOSAT-1 wheel-mode loops: configured specification, the loop the simulator closes, and margins with a 0.75 s equivalent delay (body X axis).

| Mode | ω_n, ζ (configured) | ω_eff (rad s⁻¹), ζ_eff | Overshoot intended / actual | Settling (s) | Crossover (rad s⁻¹) | Phase margin, no delay / 0.75 s | Delay margin (s) |
|---|---|---|---|---|---|---|---|
| NOMINAL, ECLIPSE, INERTIAL | 0.040, 0.70 | 0.0566, 0.495 | 4.6 % / 16.7 % | 143 | 0.0716 | 51.4° / 48.3° | 11.8 |
| FINE_POINT | 0.080, 0.75 | 0.1131, 0.530 | 2.8 % / 14.0 % | 67 | 0.1479 | 54.2° / 47.9° | 5.6 |
| SLEW | 0.060, 0.90 | 0.0849, 0.636 | 0.2 % / 7.5 % | 74 | 0.1229 | 61.5° / 56.2° | 8.0 |
| DESAT | 0.020, 0.70 | 0.0283, 0.495 | 4.6 % / 16.7 % | 286 | 0.0358 | 51.4° / 49.9° | 24.3 |

*[Source: `analysis/ch10_loop_design.py`; gains from EOSAT1-CFG; crossover and margins are the same on all three axes because the gains scale with inertia.]*

![Figure 10.1](figures/out/fig_S4_10_1_kick.png)

**Figure 10.1** — Response of EOSAT-1 in NOMINAL to a 0.05 ° s⁻¹ rate kick about body Y. The simulator (orange) follows the loop the code actually closes (blue dashed, ω_n 0.057 rad s⁻¹, ζ 0.49); the loop the configuration specifies (grey dashed, ω_n 0.040, ζ 0.70) is shown for comparison.

*[Source: `analysis/ch10_sim_loop.py`.]*

The discrepancy does not make EOSAT-1 unstable or even poorly behaved: the phase margins in Table 10.1 are 48° or more with the delay included. What it does is change three things a designer relies on. The bandwidth is 41 % higher than specified, so more estimator noise reaches the line of sight (Section 10.4.2) and the separation from the wing mode is smaller. The overshoot after a disturbance is three to four times larger. And any reviewer who checks the configuration against a requirement on bandwidth or damping is checking the wrong numbers. This is finding S4-DR-16.

> **Design-review finding S4-DR-16 — Proportional gain applied to the doubled error vector.** *Observation.* `aocs.yaml` specifies $K_p=2I\omega_n^2$, the gain for a law acting on $\delta\mathbf q_v$; `_pd_torque` applies it to `quat_error_vec`, which is $2\,\delta\mathbf q_v$. Every wheel mode therefore runs at $\sqrt2$ times the configured bandwidth and $1/\sqrt2$ times the configured damping. The simulator's rate-kick response confirms it (ζ 0.505 and ω_n 0.0587 rad s⁻¹ measured in NOMINAL against 0.495 and 0.0566 predicted for the effective loop). *Options.* (a) Change the gain formula in the code to $K_p=I\omega_n^2$, which restores the specified loop and lowers every mode's bandwidth; the NOMINAL disturbance offset doubles (Section 10.1.3) and must be re-checked against the imaging band. (b) Keep the code and re-specify the configuration's $\omega_n$ and $\zeta$ to the values that run (Table 10.1), so that the documentation matches the behaviour. (c) Apply $K_p$ to $\delta\mathbf q_v$ instead of $\delta\boldsymbol\theta$, which is option (a) in a different form. *Analysis.* Section 10.1.2, Table 10.1, Figure 10.1. *Recommendation.* (b) for the current baseline, because every closed-loop number already measured on the simulator, including the FINE pointing performance used in Chapter 11, was obtained with the loop as it runs; (a) at the next control redesign.

### 10.1.3 Integral action and anti-windup

A PD law holds a constant disturbance torque $T_d$ with a steady error $\theta_{ss}=T_d/K_p$. With the effective NOMINAL gain about Y ($4.80\times10^{-4}$ N m rad⁻¹), the worst-case RSS disturbance of 0.648 µN m from Chapter 4 gives 0.0773° and the aerodynamic torque alone (0.229 µN m) gives 0.0273°. FINE's four times larger gain reduces these to 0.0193° and 0.0068°. In the simulator's NOMINAL run with feed-forward, the mean error components were −0.0287°, −0.0411° and −0.0501° about X, Y and Z and the mean total error 0.0714°, consistent with offsets of this size plus the star-tracker misalignment of Chapter 11.

FINE_POINT adds an integral term so that the quasi-static part of the disturbance is carried by the integrator rather than by a pointing offset. The code uses $\mathbf K_i=\mathbf K_p\,\omega_n/8$, which places the integral corner at $\omega_n/8=0.0100$ rad s⁻¹ in FINE, a factor eight below the configured bandwidth and a time constant of 100 s, slow enough not to erode the phase margin much. Two anti-windup measures protect it. The integral state is clamped to a magnitude that keeps $|K_i\int\delta\theta|$ within a stated fraction of $K_p\times0.05°$, and it is reset to zero whenever the error is saturated by the acquisition rule of Section 10.3.2. Both follow standard practice: an integrator must not accumulate during a large manoeuvre, or it will overshoot by the accumulated amount when the manoeuvre ends.

FINE also has a control deadband of 0.005° (`attitude_error_deadband_deg`): the law returns zero torque when the error is below 0.005° and the relative rate below 0.002 ° s⁻¹. The deadband stops the wheels chattering against noise. Chapter 11 shows that it also sets the floor of FINE's short-term stability, because inside it the spacecraft drifts freely under the disturbance torque.

---

## 10.2 Tracking a moving reference

### 10.2.1 Reference generation: LVLH, inertial, sun, target

The reference attitude and its rate come from the active mode and pointing frame (`_compute_reference`). EOSAT-1 has four:

- **Nadir (LVLH).** The default. The body attitude is the LVLH frame turned 180° about X, $\mathbf C_{bi}=\mathrm{diag}(1,-1,-1)\,\mathbf C_{LVLH}$, which puts body −Z (the imager) at nadir, +Z at zenith, +X near the velocity and +Y along the orbit normal (ruling Q4; Chapter 2). The reference rate is the orbit rate about the orbit normal, computed in closed form from the ECI state, $\boldsymbol\omega_{orb}=\mathbf r\times\mathbf v/|\mathbf r|^2$, and rotated into body axes with the estimated attitude.
- **Inertial.** A commanded ECI quaternion with zero reference rate (mode INERTIAL).
- **Sun.** +X at the Sun and Y along $\hat{\mathbf s}\times$nadir, used by COARSE_SUN and as a selectable frame.
- **Target.** −Z at a ground point, with the target position rotated from Earth-fixed to inertial axes through the Greenwich sidereal angle.

For the last two, no closed-form rate is coded; the rate is obtained by differencing successive reference quaternions, $\boldsymbol\omega_r\approx2\,\mathrm{vec}(q_{r,k-1}^{-1}\otimes q_{r,k})/\Delta t$, and any value above 0.02 rad s⁻¹ is rejected as a step in the reference rather than a rate. The code comment records why this was added: before it existed, target tracking held 0.63° mean error and COARSE_SUN 3.16°, against 0.055° for nadir, which had the analytic rate [EOSAT1-SIM]. Differencing is what flight software does when a reference cannot be differentiated in closed form, and the rejection threshold is what stops a mode change from being differentiated into a huge rate command.

### 10.2.2 Feed-forward and gyroscopic terms

The full EOSAT-1 law is

$$\boldsymbol\tau_c = \mathbf K_p\,\delta\boldsymbol\theta - \mathbf K_d(\hat{\boldsymbol\omega}-\boldsymbol\omega_r) + \boldsymbol\omega_r\times(\mathbf I\hat{\boldsymbol\omega}+\mathbf h_w)$$

The rate error uses the reference rate, so a body that turns with the reference sees no derivative action. Without that term the derivative gain resists the reference motion, and the steady state needs a proportional error to balance it: $K_p\theta=K_d\omega_r$, or

$$\theta_{lag} = \frac{K_d}{K_p}\,\omega_r = \frac{\zeta}{\omega_n}\,n$$

The result holds with either gain convention, because the ratio $K_d/K_p$ is the same in both. The last term cancels the gyroscopic coupling in Euler's equation for a body rotating at the reference rate: with the body following the reference, $\boldsymbol\omega\times(\mathbf I\boldsymbol\omega+\mathbf h_w)$ would otherwise appear as a disturbance at orbit rate. For a nadir pointer with no net wheel momentum it is tiny, but stored momentum makes it large: 20 mN m s of net wheel momentum turning at the orbit rate is a torque of 22.1 µN m, 34 times the worst-case environmental disturbance.

**Worked example 10.2 — Nadir tracking with and without the rate feed-forward.**

*Inputs.* NOMINAL configured gains (ω_n 0.040 rad s⁻¹, ζ 0.70); orbit rate $n=1.1037\times10^{-3}$ rad s⁻¹ (NUMBERS.md H1).

*Method.* Analytic lag $\zeta n/\omega_n$. In the simulator, NOMINAL settled for 1200 s, then the reference rate replaced by zero by wrapping `_compute_reference` at run time (no file was edited), and the mean error over the last 600 s of a 1500 s run read.

*Result.* The analytic lag is 1.107°. The simulator's mean error without the feed-forward was 1.152° about −Y with 0.006° and −0.042° about X and Z. With the feed-forward the mean total error was 0.0714° and the largest 0.0874°.

*Sanity check.* The two values agree within 4 %; the remainder is the disturbance offset of Section 10.1.3, which adds to the lag about Y. The sign is right: the body lags behind a reference that turns positively about +Y. Removing the feed-forward would push the nadir error to 22 times the 0.05° capture gate, which is why every tracking frame must carry its rate.

---

## 10.3 Large-angle manoeuvres

### 10.3.1 Eigenaxis slews and rate limits

The shortest rotation between two attitudes is about a single fixed axis, the eigenaxis of the error quaternion (Chapter 2). EOSAT-1's SLEW mode (`_tick_slew`) builds a reference that moves along that rotation at a commanded constant rate, by spherical linear interpolation between the start and target quaternions, $q_r(t)=\mathrm{slerp}(q_0,q_t,\min(1,t\,\dot\phi/\phi))$, and feeds the axis times the commanded rate forward as $\boldsymbol\omega_r$. It tracks the moving reference with the SLEW gains. The slew completes when the reference has arrived and the true error is below 0.2°, or on a timeout of twice the nominal duration plus 120 s. The default rate is 0.5 ° s⁻¹.

A constant-rate reference demands an instantaneous rate step at the start and the end, which the loop cannot follow; the overshoot and the torque peak come from those steps. For sizing, the minimum-time rest-to-rest manoeuvre with a torque limit is bang-bang: accelerate for half the time, decelerate for the other half. A 30° slew in 120 s needs an angular acceleration $4\phi/T^2=1.45\times10^{-4}$ rad s⁻², a torque of 21.8 µN m about Y, a peak rate of 0.500 ° s⁻¹ and a peak body momentum of 1.31 mN m s. All three are small against the 2 mN m wheel torque and the 73.4 mN m s envelope.

In the simulator a 30° slew about Y at 0.5 ° s⁻¹ (the simulator's own test case, `test_slew_30deg_completes_and_resumes_nominal`) completed and returned to NOMINAL at 60 s, the nominal duration, with a peak body rate of 0.590 ° s⁻¹ (the 0.5 ° s⁻¹ slew rate plus the orbit rate and the overshoot) and a peak wheel torque of 63.1 µN m, three times the bang-bang figure because the rate step is taken in a few seconds rather than over half a minute (Figure 10.2, right).

### 10.3.2 Saturating the error for acquisition

A large error presents a different problem. If NOMINAL is entered 120° from nadir, after a dump or a safing episode, a linear PD would spin the body up to a rate proportional to the error. In a single-axis linear model with the NOMINAL gains about Y, the unsaturated PD from 120° reaches a peak rate of 3.73 ° s⁻¹, well above the 2 ° s⁻¹ emergency threshold that sends any wheel mode to DETUMBLE (`emergency_rate_threshold_dps`; Chapter 12). The code comment estimates about 5 ° s⁻¹ for the three-axis case [EOSAT1-SIM].

EOSAT-1 limits the error magnitude fed to the proportional term. With the law $\tau=K_p\delta\theta-K_d\omega$, the rate settles where the two terms balance, $\omega=(K_p/K_d)\,\delta\theta=(\omega_n/\zeta)\,\delta\theta$ for the configured gains. Saturating the error at

$$|\delta\boldsymbol\theta|_{max} = \omega_{cap}\,\frac{\zeta}{\omega_n}$$

therefore makes the body approach the target at no more than the cap $\omega_{cap}$, which is the slew rate (0.5 ° s⁻¹ by default). The saturated error is 8.75° in NOMINAL, 4.69° in FINE, 7.50° in SLEW and 17.5° in DESAT. Inside that error the law is linear and the normal gains apply; outside it, the spacecraft behaves like a rate servo turning about the error axis. The torque at the saturated error is 73.3 µN m about Y in NOMINAL, so the wheels are never near their limit. The integrator, where present, is held at zero while the error is saturated.

**Worked example 10.3 — A 120° acquisition with the rate cap.**

*Inputs.* NOMINAL gains; rate cap 0.5 ° s⁻¹; initial attitude 120° from nadir about body X with zero rate, the estimator initialised on the true attitude.

*Method.* Single-axis linear model with and without the error saturation (`analysis/ch10_loop_design.py`); EOSAT-1 simulator with the full nonlinear model (`analysis/ch10_sim_loop.py`).

*Result.* The linear model with saturation reaches a peak rate of 0.500 ° s⁻¹ and comes inside 0.1° after 261 s. The simulator reached a peak rate relative to the reference of 0.501 ° s⁻¹, came inside 1° after 259 s and inside 0.1° after 328 s, without leaving NOMINAL. Without saturation the linear model peaks at 3.73 ° s⁻¹ and would trip the emergency detumble.

*Sanity check.* A rate-limited turn through 120° at 0.5 ° s⁻¹ takes 240 s; both results are a little longer because the last 8.75° are taken on the linear law. The simulator's longer approach to 0.1° is the 16.7 % overshoot of the effective loop of Section 10.1.2.

![Figure 10.2](figures/out/fig_S4_10_2_slew.png)

**Figure 10.2** — Left: 120° acquisition in NOMINAL with the rate cap; the error falls at a constant 0.5 ° s⁻¹ until it is inside the 8.75° saturation limit. Right: a 30° SLEW about Y at 0.5 ° s⁻¹, with the overshoot of the body rate at the start of the manoeuvre.

*[Source: `analysis/ch10_sim_loop.py`.]*

The acquisition time sets one of the FDIR persistence values of Chapter 12: an attitude error above 5° is only an anomaly if it lasts longer than the slowest commanded acquisition.

---

## 10.4 The loop in the frequency domain

### 10.4.1 Sample rate, delay and discretisation

Figure 10.3 shows the EOSAT-1 wheel-mode loop as the simulator implements it. The rigid body is integrated with RK4 at $h=0.5$ s, and the control law is evaluated at every sub-step. The estimate it uses is refreshed once per model tick, every 1 s at the engine's tick rate, so within a tick the controller works from a held estimate. The motor lag of 0.05 s is negligible at these frequencies.

![Figure 10.3](figures/out/fig_S4_10_3_loop.png)

**Figure 10.3** — EOSAT-1 wheel-mode attitude loop (`AOCSBasicModel`): reference generation, error saturation, quaternion PD with feed-forward, allocation to the pyramid, wheels, rigid body, sensors and MEKF.

For a loop whose bandwidth is far below the sample rate, sampling acts mainly as a delay. A measurement held for a period $T_s$ is on average $T_s/2$ old, and a control applied as a zero-order hold over $h$ adds $h/2$, so the equivalent delay is $T_d\approx 0.5+0.25=0.75$ s. The open loop of one axis is then

$$L(s) = \frac{K_d s + K_p}{I s^2}\,e^{-sT_d}$$

The delay subtracts $\omega_cT_d$ radians of phase at crossover. The products $\omega_n h$ are 0.010 to 0.040 for the configured bandwidths, far inside the RK4 stability limit of 2.83 that the configuration quotes, so the integration is not the issue; the delay is.

**Worked example 10.4 — Phase margins with the sampling delay.**

*Inputs.* Effective gains of Table 10.1; $T_d=0.75$ s.

*Method.* Crossover of $|L(j\omega)|=1$ and phase margin found numerically on a dense frequency grid (`analysis/ch10_loop_design.py`); delay margin $=\mathrm{PM}/\omega_c$.

*Result.* Table 10.1 and Figure 10.4. FINE_POINT has the highest crossover, 0.1479 rad s⁻¹, and loses 6.4° of phase to the delay, from 54.2° to 47.9°; its delay margin is 5.6 s. NOMINAL crosses over at 0.0716 rad s⁻¹ with 48.3° of margin and an 11.8 s delay margin.

*Sanity check.* For the PD loop without delay the phase margin is $\arctan(K_d\omega_c/K_p)$, which depends only on the damping; the computed values (51.4° for ζ_eff 0.495, 54.2° for 0.530, 61.5° for 0.636) increase with damping as they should. The 6.4° phase loss equals $0.1479\times0.75$ rad. A delay margin of 5.6 s against a 1 s sample period means FINE could tolerate a star-tracker or estimator latency of several seconds before losing stability, though its performance would degrade much earlier.

![Figure 10.4](figures/out/fig_S4_10_4_bode.png)

**Figure 10.4** — Open-loop Bode plots about body X for the four wheel-mode gain sets, including the 0.75 s equivalent delay. Dots mark the crossovers.

*[Source: `analysis/ch10_loop_design.py`.]*

### 10.4.2 Noise transmission and the knowledge–control trade

The controller acts on the estimate, so estimation error enters the loop at the same point as the reference. The true pointing error is the control error minus the knowledge error; at frequencies below the bandwidth the controller makes the estimate follow the reference and the body inherits the knowledge error, and above the bandwidth the body ignores it. The complementary sensitivity $T=L/(1+L)$ is the transfer from knowledge error to pointing error.

For EOSAT-1 in FINE, Chapter 8 and Chapter 11 find a steady-state estimation noise of about 4.8″ per axis from the star-tracker noise and the gyro's angle random walk (`analysis/ch11_budget_eosat1.py`). A discrete simulation of one axis, with the estimation error modelled as the first-order process the steady-state filter produces and the FINE loop closed on the held estimate (`analysis/ch09_10_11_problems.py`), gives an estimation noise of 4.83″ and a pointing jitter of 3.09″ (1σ). The loop passes about two thirds of the estimation noise to the line of sight, because the filtered estimate's error has most of its power at frequencies within the loop's reach.

This sets the knowledge–control trade. The disturbance offset falls as $1/\omega_n^2$ and the transient response quickens with bandwidth, while the transmitted knowledge noise rises with bandwidth. FINE's integrator removes the static offset without raising the bandwidth, which is why EOSAT-1 can keep its FINE bandwidth near 0.1 rad s⁻¹. The deadband of Section 10.1.3 is a cruder answer to the same trade: it stops the wheels reacting to noise below 0.005°, at the cost of short-term stability.

### 10.4.3 Flexible modes and gain limits

A rigid-body controller sees a flexible appendage as an unmodelled dynamic. If the loop's gain at the appendage's frequency is not small, the controller can excite or destabilise the mode. Phadnis modelled nanosatellite deployables as tip masses on springs and dampers and showed how they bound the controller gain [PHADNIS-2018]. The design rule used in practice is a frequency separation: keep the closed-loop bandwidth one to two decades below the first flexible mode.

**Worked example 10.5 — Deployed-wing separation.**

*Inputs.* First mode of a deployed EOSAT-1 wing on its hinges at least 1 Hz, a requirement proposed by volume S1, *Spacecraft Structures* (extension E-07, which cites the FINE bandwidth as its reason); effective closed-loop frequencies of Table 10.1.

*Method.* Ratio of the wing frequency to the effective closed-loop frequency.

*Result.* NOMINAL closes at 9.00 mHz and FINE at 18.0 mHz; the 1 Hz wing mode is 111 times above NOMINAL and 56 times above FINE, between one and a quarter and two decades.

*Sanity check.* With the configured (not effective) bandwidths, the separations would be $\sqrt2$ larger. The ratio is the quantity S1 should carry: if the wing's measured frequency comes in lower, or if S4-DR-16 is resolved by raising rather than re-documenting the gains, the separation must be re-checked.

The deployed wings also change the inertia. With extension E1's deployed tensor `[EXTENSION E1]` and the gains computed for the stowed tensor, the X-axis bandwidth would fall by a factor $\sqrt{0.180/0.426}=0.65$. The configuration uses one tensor for every phase, so the simulator does not show this. Problem 2 computes the gains that would restore the specified bandwidth with the wings out.

---

## 10.5 EOSAT-1's control modes

EOSAT-1 flies six wheel modes with three gain sets (Table 10.1). NOMINAL tracks nadir; ECLIPSE and INERTIAL use the NOMINAL gains with a different reference or a different estimator source; SLEW tracks the interpolated reference with stiffer damping; DESAT holds the entry attitude at a quarter of the NOMINAL bandwidth while the rods dump momentum (Chapter 9); FINE_POINT doubles the NOMINAL bandwidth, adds integral action and the deadband, takes star-tracker fixes at 4 Hz, and draws 15 W against NOMINAL's 9 W (`control.modes.*.power_w`).

FINE_POINT is entered only by ground command, and only when a readiness mask reads zero (`_update_fine_ready`, telemetry 0x02C5). Its bits are: the selected star tracker not tracking at least five stars; fewer than three active wheels; the MEKF not converged and held below 0.03° knowledge for 30 s; relative rate above 0.01 ° s⁻¹; momentum at or above 70 % of the envelope; propagation-only knowledge (eclipse or no aiding); and a slew within the last 60 s [EOSAT1-SIM]. If FINE is the commanded mode and the spacecraft drops to NOMINAL for any reason, the model re-promotes it once the mask has read zero for 30 s, so that one eclipse or one dump does not cost the mission its imaging mode for the rest of the pass.

**Worked example 10.6 — FINE_POINT on three wheels.**

*Inputs.* FINE gains; the pyramid of Chapter 6, whose 3-of-4 subsets all have condition number 2.175 (`aocs.yaml` R3 note); FINE's deadband relaxed by a factor four when only three wheels are active (`_fine_degraded_db_factor`).

*Method.* Simulator: NOMINAL settled, FINE commanded and run for 3000 s, once with four wheels and once with wheel 4 disabled in NOMINAL and allowed to spin down for 600 s before FINE was commanded (`analysis/ch10_sim_loop.py`). Eclipses interrupt FINE, so the statistics are over the 954 s of FINE in each run.

*Result.* With four wheels the total pointing error averaged 0.0103°, its 99th percentile was 0.0499° and its largest value 0.0730°. With three wheels the mode was accepted and flagged degraded; the mean was 0.0119°, the 99th percentile 0.0534° and the largest 0.0765°. The configuration's own measurement reported 0.0208° on four wheels and 0.0188° on three [EOSAT1-CFG].

*Sanity check.* Three wheels in a pyramid span all three axes, so FINE remains possible; what is lost is the null space, used for bias-speed regulation and zero-crossing avoidance. A 16 % rise in the mean error and a similar rise in the tail are consistent with the relaxed deadband. The configuration's measurement, from a different geometry, puts both cases near 0.02°, and both runs agree that the degraded set is usable.

![Figure 10.5](figures/out/fig_S4_10_5_fine_three_wheels.png)

**Figure 10.5** — Left: line-of-sight error during FINE_POINT on four and on three wheels. Right: the transient when wheel 4 is disabled while the spacecraft is in FINE.

*[Source: `analysis/ch10_sim_loop.py`.]*

The right panel of Figure 10.5 shows a case the three-wheel test hides. When wheel 4 was disabled while the spacecraft was already in FINE, the model brakes the disabled wheel dynamically, at about 5 % of its momentum per second (`_apply_wheel_torque`). The wheel's bias momentum, −6.51 mN m s, went into the body within a few tens of seconds. The pointing error peaked at 12.67° after 33 s and came back under 0.05° only after 134 s. The mode stayed FINE throughout: FINE checks only that three wheels remain, and the body rate stayed under the 2 ° s⁻¹ emergency threshold. The payload's capture gate, which requires an error below 0.05°, would refuse a capture during the transient, but an imaging strip already under way would be corrupted. A wheel can be isolated at any time by the wheel-temperature FDIR rule of Chapter 12.

> **Design-review finding S4-DR-17 — Wheel isolation in FINE_POINT.** *Observation.* Disabling a wheel in FINE brakes its bias momentum (6.5 mN m s at the 1200 rpm bias) into the body; in the simulator the error peaked at 12.7° and recovered in 134 s while the mode remained FINE. *Options.* (a) On wheel isolation, leave FINE for NOMINAL and let the re-promotion logic return when the readiness mask clears. (b) Spin the isolated wheel down under control through the remaining three, at a torque the attitude loop can absorb, before cutting its drive. (c) Tighten the payload's strip-abort criterion so that a degraded strip is flagged. *Recommendation.* (a) and (b); (b) is what a flight wheel driver would normally do unless the wheel itself has failed.

The operator can also scale the commanded torque on each body axis (per-axis torque gains, `set_torque_gain`). A gain $g$ on one axis multiplies both $K_p$ and $K_d$ on that axis, so the loop about it runs at $\sqrt g$ times its frequency and its damping ratio is also multiplied by $\sqrt g$: with $g=0.5$ about Y in NOMINAL, the effective frequency becomes 0.0400 rad s⁻¹ and the damping ratio 0.350. Such a change is a tool for diagnosis (the debris-strike exercise of Chapter 12 turns on a corrupted gain) and must never be left in place without re-checking the margins.

## Summary

The quaternion PD law with rate feed-forward and gyroscopic compensation is globally stabilising for regulation, and choosing the error quaternion with a non-negative scalar part avoids unwinding. Gains follow from bandwidth and damping, but only once the definition of the error is fixed: EOSAT-1's gain formula assumes the vector part of the error quaternion while its code applies the gain to the full rotation vector, so every mode runs at √2 times its configured bandwidth and 1/√2 times its damping, which a rate-kick test in the simulator confirmed. Integral action in FINE removes the 0.02° disturbance offset; the reference rate feed-forward removes a 1.1° tracking lag; saturating the proportional error at ω_cap ζ/ω_n turns a 120° acquisition into a 0.5 ° s⁻¹ rate-limited turn that finishes in about 330 s instead of a 3.7 ° s⁻¹ swing that would trip the emergency detumble. With the 0.75 s equivalent delay of a 1 s estimate held over 0.5 s control steps, all modes keep at least 48° of phase margin, and the 1 Hz wing mode lies 56 times above FINE's closed-loop frequency. FINE works on three wheels with a small loss, but isolating a wheel while in FINE dumps its bias momentum into the body and needs a mode response.

## Problems

**10.1** Prove that the law $\boldsymbol\tau=-k\mathbf q_v-\mathbf K_d\boldsymbol\omega$ is stable using $V=\tfrac12\boldsymbol\omega^\mathsf T\mathbf I\boldsymbol\omega+2k(1-q_4)$, and state what $V$ becomes when the law acts on $\delta\boldsymbol\theta=2\mathbf q_v$ with gain $K_p$.

**10.2** Compute the NOMINAL gains (ω_n 0.040 rad s⁻¹, ζ 0.70, configured formula) for the deployed inertia of extension E1 (0.426, 0.139, 0.303 kg m²).

**10.3** The control is computed from an estimate held for 1 s and applied over 0.5 s steps. How much phase does the resulting delay remove at FINE's crossover, 0.1479 rad s⁻¹? Compare with the phase margins of Table 10.1.

**10.4** FINE uses $K_i=K_p\omega_n/8$. Find the integral corner frequency and time constant in FINE, and the steady drag offset the integrator removes about Y.

**10.5** Size the wheel torque and momentum for a rest-to-rest 30° slew about Y in 120 s with a bang-bang profile. Compare with the 2 mN m wheel torque and with the simulator's peak torque for the 60 s constant-rate slew.

**10.6** An estimate with 4.8″ of noise per axis drives the FINE loop. Estimate the pointing jitter it causes and explain why it is smaller than the estimate noise.

**10.7** The operator sets the torque gain about Y to 0.5 in NOMINAL. Find the effective natural frequency and damping ratio about Y, using the loop as it runs.

**10.8** Without the orbit-rate feed-forward, find the nadir-tracking lag in NOMINAL analytically and compare with the simulator.

### Answers

**10.1** $\dot V=-\boldsymbol\omega^\mathsf T\mathbf K_d\boldsymbol\omega\le0$ and LaSalle gives convergence to $\boldsymbol\omega=0$, $\mathbf q_v=0$; with $\delta\boldsymbol\theta=2\mathbf q_v$, $k=2K_p$ and $V=\tfrac12\boldsymbol\omega^\mathsf T\mathbf I\boldsymbol\omega+4K_p(1-q_4)$.

**10.2** $K_p=1.363\times10^{-3}$, $4.45\times10^{-4}$, $9.70\times10^{-4}$ N m rad⁻¹; $K_d=2.386\times10^{-2}$, $7.78\times10^{-3}$, $1.697\times10^{-2}$ N m s rad⁻¹ (X, Y, Z).

**10.3** 6.4°; FINE's margin falls from 54.2° to 47.9°.

**10.4** Corner 0.0100 rad s⁻¹, time constant 100 s; the aerodynamic offset removed is 0.0068° about Y (0.0193° for the worst-case RSS torque).

**10.5** Torque 21.8 µN m, peak rate 0.500 ° s⁻¹, momentum 1.31 mN m s, about 1 % of the 2 mN m wheel torque; the simulator's constant-rate 60 s slew peaked at 63.1 µN m because of the rate step at the start.

**10.6** About 3.1″ (1σ; 3.09″ for 4.83″ of estimate noise). The loop follows the estimate only below its bandwidth, so the higher-frequency part of the estimation error does not reach the body.

**10.7** ω_eff = 0.0400 rad s⁻¹, ζ_eff = 0.350.

**10.8** Analytic 1.107°; simulator 1.152° (the difference is the disturbance offset about Y).

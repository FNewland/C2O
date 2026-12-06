# Chapter 9 — Rate damping, magnetic pointing and momentum management

> **Recommended background.** Chapter 3 (rigid-body dynamics and the gyrostat equations), Chapter 4 (the geomagnetic field and the disturbance budget), Chapter 6 (magnetorquer authority and the wheel momentum envelope). NASA SP-8018, *Spacecraft Magnetic Torques*, is the open design monograph behind much of this chapter [NASA-SP-8018].

A magnetorquer is the only actuator on EOSAT-1 that can change the spacecraft's total angular momentum. The reaction wheels move momentum between the body and the rotors; the rods push against the Earth's field and so exchange momentum with the planet. That single property gives the rods three jobs. They take out the tumble that the dispenser leaves at separation, they hold the spacecraft roughly towards the Sun before the wheels are switched on, and for the rest of the mission they bleed off the momentum the wheels collect from the environment. All three jobs run into the same geometric fact: a dipole in a field produces a torque perpendicular to the field, so at any instant one direction in space is out of reach. Most of what is surprising about magnetic control, including several of the numbers in EOSAT-1's own configuration comments, follows from that fact.

This chapter derives the B-dot rate-damping law and its energy property, estimates the detumble time in closed form and then shows why the estimate is optimistic. It treats the choice of gain, the effect of magnetometer noise and sampling, magnetic sun acquisition with rods alone, and the cross-product momentum-dumping law, whose gain has an optimum set by the rate at which the field turns. It ends with how momentum management is planned in operations. Every EOSAT-1 number comes from a script in the volume's `analysis/` folder, and the simulator results come from running the EOSAT-1 AOCS model (`AOCSBasicModel` in `sim/`) stand-alone through a small harness, `analysis/sim_harness.py`, with the geometry of the 513 km, 97.39° orbit [EOSAT1-SIM]. The tool `tools/adcs_sizing` planned for these calculations (TOOLS.md, T1; registered as T8 `adcsbud` in the series tool map) is not built yet, so the chapter computes with its own scripts.

## Learning objectives

By the end of this chapter you will be able to:

1. Derive the B-dot law and its energy-dissipation property, estimate a detumble time, and explain why the simple estimate is optimistic.
2. Choose a B-dot gain against rod saturation, field geometry and magnetometer noise.
3. Design a magnetic sun-acquisition law that uses rods only.
4. Derive the cross-product momentum-dumping law and choose its gain relative to the field rotation rate.
5. Plan momentum management for a mission: dump triggers, scheduling, imaging inhibits and the return to pointing.

---

## 9.1 Rate damping with B-dot

### 9.1.1 The law and why it dissipates energy

Write $\mathbf{B}$ for the geomagnetic field vector expressed in body axes and $\boldsymbol{\omega}$ for the body rate relative to inertial space. If the spacecraft were stationary in an inertially fixed field, the field seen in the body would change only because the body turns:

$$\dot{\mathbf{B}}_b = -\boldsymbol{\omega}\times\mathbf{B}_b$$

The B-dot law commands a magnetic dipole proportional to the measured rate of change of the body-frame field,

$$\mathbf{m} = -k\,\dot{\mathbf{B}}_b$$

with the gain $k$ in A m² per T s⁻¹. Substituting the kinematic relation gives $\mathbf{m}=k\,\boldsymbol{\omega}\times\mathbf{B}$, and the torque on the body is

$$\boldsymbol{\tau} = \mathbf{m}\times\mathbf{B} = k(\boldsymbol{\omega}\times\mathbf{B})\times\mathbf{B} = -k\left[B^2\boldsymbol{\omega} - (\boldsymbol{\omega}\cdot\mathbf{B})\mathbf{B}\right] = -kB^2\boldsymbol{\omega}_\perp$$

where $\boldsymbol{\omega}_\perp = \boldsymbol{\omega} - (\boldsymbol{\omega}\cdot\hat{\mathbf{B}})\hat{\mathbf{B}}$ is the part of the rate perpendicular to the field. The rotational kinetic energy $T=\tfrac{1}{2}\boldsymbol{\omega}^\mathsf{T}\mathbf{I}\boldsymbol{\omega}$ of a rigid body changes only through external torque, $\dot T = \boldsymbol{\omega}\cdot\boldsymbol{\tau}$ (Chapter 3), so

$$\dot T = -kB^2\,|\boldsymbol{\omega}_\perp|^2 \le 0$$

The law can never add energy. It needs no attitude estimate and no rate sensor, only a magnetometer and a clock, and it works at rates far above the range of the gyros. The EOSAT-1 configuration gives the reason for specifying detumble on the magnetometer: the tactical-grade gyro clips at 400 ° s⁻¹ (`aocs.yaml sensors.gyro.max_rate_dps`), so a violent separation can saturate the rate measurement, while the magnetometer still reads the field [EOSAT1-CFG].

A check with numbers makes the result concrete. For $\boldsymbol{\omega}=(0.10, 0.05, 0)$ rad s⁻¹, $\mathbf{B}=(20, 0, -30)$ µT and $k=5\times10^5$ A m² (T s⁻¹)⁻¹, the commanded dipole is $(-0.75, 1.5, -0.5)$ A m², inside the 1.6 A m² rod limit, the torque is $(-4.50, -3.25, -3.00)\times10^{-5}$ N m and $\boldsymbol{\omega}\cdot\boldsymbol{\tau}=-6.125\times10^{-6}$ W, equal to $-kB^2|\boldsymbol{\omega}_\perp|^2$ to the last digit (`analysis/ch09_10_11_problems.py`).

In practice the guarantee is weakened. The field is not inertially fixed: on a 97.39° orbit the field direction in inertial space turns at about twice the orbit rate, so the measured $\dot{\mathbf B}_b$ carries an extra term that does not depend on $\boldsymbol\omega$. And the rods saturate. EOSAT-1 scales the whole commanded dipole down when any component exceeds 1.6 A m², which keeps its direction and so keeps $\boldsymbol{\omega}\cdot\boldsymbol\tau\le0$ for the $\boldsymbol\omega$-dependent part. In the independent rigid-body run described below, the product $\boldsymbol{\omega}\cdot\boldsymbol\tau$ was positive on some steps, with a largest value of $4.78\times10^{-10}$ W, against a typical dissipation of order $10^{-6}$ W early in the tumble. The orbital term matters only when the body rate has fallen to a few times the orbit rate.

### 9.1.2 What B-dot cannot damp

The torque is always perpendicular to $\mathbf B$, so the component of the spacecraft's angular momentum along the field cannot be changed at that instant. In inertial space the angular momentum $\mathbf H$ obeys $\dot{\mathbf H}=\boldsymbol\tau$ and so

$$\frac{d}{dt}\left(\mathbf H\cdot\hat{\mathbf B}\right) = \mathbf H\cdot\frac{d\hat{\mathbf B}}{dt}$$

The field-aligned momentum is removed only as fast as the field direction turns. For a body whose principal moments are not equal, $\mathbf H$ and $\boldsymbol\omega$ are not parallel and the body's own nutation moves $\hat{\mathbf B}$ through the body quickly while the tumble is fast. Once the rate is low, the only thing turning $\hat{\mathbf B}$ is the orbit. The dotted curve in Figure 9.1 shows the consequence. After the first ten minutes nearly all of the remaining rate lies along the field, and the total rate falls only as the orbit carries the field direction round.

This is the first appearance of a pattern that returns in Section 9.3. A magnetic law that removes the perpendicular part of a vector quickly leaves the vector aligned with the field, and the aligned vector then decays at a rate that only the field's rotation sets. Push the gain higher and the perpendicular part is killed faster, the vector stays more tightly locked to $\hat{\mathbf B}$, and the slow phase gets longer.

### 9.1.3 Detumble time: estimate and simulation

A design estimate splits the detumble into two phases. While the commanded dipole exceeds the rod limit, the rods run saturated and the rate falls linearly; once $k\omega B$ drops below $m_{max}$ the law is linear and the rate decays exponentially. With $I$ the largest principal moment and $\eta$ a factor for the share of the rate that lies perpendicular to the field, the two phases take the times below. In the linear phase the kinetic energy falls as $kB^2|\boldsymbol\omega_\perp|^2$, so the right factor is the mean of $\sin^2$ of the angle between $\boldsymbol\omega$ and $\hat{\mathbf B}$, which is 2/3 for a rate direction uniformly distributed relative to the field. In the saturated phase the rate falls as $m_{max}B\,|\boldsymbol\omega_\perp|/|\boldsymbol\omega|$, whose mean is $\pi/4$; the estimate below keeps 2/3 for both phases, which makes the saturated phase about 15 % longer than the $\pi/4$ value (775 s against 657 s in Worked example 9.1), a small effect beside the gap to the simulation discussed there.

$$\omega_{sat} = \frac{m_{max}}{kB}$$

$$t_{sat} = \frac{I\,(\omega_0-\omega_{sat})}{\eta\, m_{max}B}$$

$$\tau = \frac{I}{\eta k B^2}, \qquad t_{lin} = \tau\ln\frac{\omega_{sat}}{\omega_{exit}}$$

**Worked example 9.1 — Detumble from separation.**

*Inputs.* Gain $k=5.0\times10^5$ A m² (T s⁻¹)⁻¹ and rod limit 1.6 A m² (`aocs.yaml magnetorquers`); initial tumble 14 ° s⁻¹, the case the configuration's gain sweep starts from, split equally over the three body axes [ASSUMPTION, as NUMBERS.md H6]; exit guard 0.5 ° s⁻¹ held for 30 s (`control.transitions`); stowed inertia, largest principal moment 0.180 kg m² (`mass_properties`); representative field 30 µT, the value the configuration's own derivation uses [EOSAT1-CFG].

*Method.* Closed form above; then an independent rigid-body integration (`analysis/ch09_bdot.py`) with RK4 at 0.5 s, gyroscopic coupling, a tilted-dipole field with the same pole and strength as the simulator's `igrf_dipole_eci`, Earth rotation, a circular 97.39° orbit at 6891.1 km radius, and B-dot computed by differencing the body-frame field; then the EOSAT-1 simulator itself (`analysis/ch09_sim_bdot_sweep.py`), which adds 50 nT magnetometer noise, a magnetometer read once per 1 s tick, control every 0.5 s and a first-order filter on the difference.

*Result.* The rods saturate above $\omega_{sat}=6.11$ ° s⁻¹. The saturated phase lasts 775 s; the linear phase has $\tau=601$ s and lasts 1504 s; the closed form gives 2279 s, 0.40 orbit. The independent integration reaches the exit guard at 4086 s (0.72 orbit), with a mean rod dipole of 0.44 A m². The same integration with the simulator's sensor pipeline reaches it at 4011 s. Six simulator runs (three random-number seeds, two starting orbit phases) gave 2570 to 3897 s, mean 3232 s. The configuration's own sweep, made at the retired 450 km altitude from an unstated starting geometry, recorded 4322 s [EOSAT1-CFG].

*Sanity check.* The independent model and the simulator share no code and agree within the spread that the simulator shows between starting phases. The closed form is 44 % shorter than the independent run: it leaves out the rate along $\hat{\mathbf B}$ that the law cannot touch and the field's own rotation, both of which Figure 9.1 shows dominating the second half of the detumble. The separation from the equal-axes case is a limit check: for a pure spin about the field direction the closed form would predict a finite time while the true answer is limited entirely by the field rotation.

![Figure 9.1](figures/out/fig_S4_09_1_detumble.png)

**Figure 9.1** — Body-rate magnitude during B-dot detumble from 14 ° s⁻¹ on EOSAT-1 (stowed inertia, k = 5 × 10⁵). The independent rigid-body model (blue), the same model with the simulator's sensor pipeline (green) and the EOSAT-1 simulator (orange) agree closely; the closed form (grey) is optimistic. The dotted line is the component of the rate along the field: from about 10 min onwards almost all the remaining rate lies along B, where B-dot has no authority.

*[Source: `analysis/ch09_bdot.py`, `analysis/ch09_sim_bdot_sweep.py`; configuration values from EOSAT1-CFG.]*

The spread between runs is large. The simulator's six runs differ by 22 minutes depending on where in the orbit DETUMBLE starts, because the field strength along the orbit varies by a factor of two (24.7 to 49.5 µT, mean 38.1 µT on the tilted dipole) and the field direction turns fastest over the poles. A detumble specification should therefore be written as a bound over the orbit phase and initial axis, and checked against an ensemble of runs, since a single run can sit anywhere in that 22-minute spread.

With the wings deployed the inertia rises to the estimate of extension E1 (0.426, 0.139, 0.303 kg m²) `[EXTENSION E1]`. The closed form, which scales with the largest moment, grows to 5389 s; the independent integration gives 3780 s, faster than the stowed case, because the larger inertia keeps the rods saturated for longer (mean dipole 0.80 A m²) and changes how fast the field direction moves through the body. The closed form is not even a reliable guide to the sign of the change. With one rod failed, the integration gives 4240 s with the X rod lost and 3746 s with the Z rod lost; the crude closed form with $\eta=1/3$ gives 4558 s. EOSAT-1 can detumble on two rods, at some cost in time that depends on which rod fails.

### 9.1.4 Gain choice, noise and filtering

Too low a gain wastes the rods: the law spends most of the detumble in its linear phase with a long time constant. Too high a gain saturates the rods and, more seriously, locks the remaining rate to the field direction. Noise sets a third limit in principle, because differentiating a noisy magnetometer amplifies its noise.

The locking argument can be made quantitative with a planar model. Suppose the field direction turns at a constant rate $\omega_B$ in a plane that contains the rate vector, and let $a=kB^2/I$ be the damping rate the law applies to the perpendicular component. Writing $\delta$ for the angle between the vector and the field, the perpendicular component decays at $a\sin^2\delta$ while the field turns:

$$\dot\delta = -\omega_B - \frac{a}{2}\sin 2\delta$$

For $a<2\omega_B$ the angle keeps circulating and the average of $\cos 2\delta$ over a cycle is zero, so the vector decays at $a/2$. For $a\ge 2\omega_B$ the angle locks at $\sin 2\delta=-2\omega_B/a$ and the decay rate becomes

$$\lambda = \frac{a}{2}\left(1-\sqrt{1-\left(\frac{2\omega_B}{a}\right)^2}\right) \;\to\; \frac{\omega_B^2}{a}\quad (a\gg\omega_B)$$

The fastest decay, $\lambda=\omega_B$, occurs at $a=2\omega_B$, so the planar optimum gain is

$$k^* = \frac{2\,\omega_B I}{B^2}$$

With $\omega_B\approx 2n=2.21\times10^{-3}$ s⁻¹ and the rms field of 39.0 µT, $k^*$ is $5.22\times10^5$ for the largest moment (0.180 kg m²) and $1.74\times10^5$ for the smallest (0.060 kg m²). The configured $5\times10^5$ sits at the planar optimum for the major axis. The planar model ignores saturation and the body's nutation, so it is a guide to the scale of the gain and to the existence of a high-gain penalty; the final choice needs the simulations below.

**Worked example 9.2 — Gain sweep.**

*Inputs.* As Worked example 9.1, with $k$ from $1\times10^5$ to $4\times10^6$.

*Method.* The independent model, without noise, over an ensemble of eight initial conditions (random tumble axis at 14 ° s⁻¹, random attitude, random orbit phase; `analysis/ch09_bdot_gain.py`), and the simulator at $5\times10^5$, $1.5\times10^6$ and $4\times10^6$ (six runs each).

*Result.* Table 9.1 and Figure 9.2. The ensemble mean falls from 6775 s at $1\times10^5$ to a minimum of 1916 s at $1\times10^6$ and rises again to 5637 s at $4\times10^6$. The simulator agrees on the shape: 3232 s mean at the configured gain, 2586 s at $1.5\times10^6$, and at $4\times10^6$ only five of six runs reached the exit guard within four orbits, with a mean of 6205 s for those that did.

*Sanity check.* The rise at high gain appears in the noise-free independent model as strongly as in the simulator, so noise is not its cause. The rate traces at $4\times10^6$ show the perpendicular rate gone within ten minutes and the field-aligned rate then decaying slowly, as the locking analysis predicts.

**Table 9.1** — Detumble time from 14 ° s⁻¹ against B-dot gain (stowed inertia, exit 0.5 ° s⁻¹ for 30 s).

| Gain k (A m² per T s⁻¹) | Independent model, 8 cases: mean (range), s | Simulator, 6 runs: mean (range), s |
|---|---|---|
| 1 × 10⁵ | 6775 (4274–8468) | — |
| 2 × 10⁵ | 3619 (2884–4483) | — |
| 5 × 10⁵ (configured) | 3113 (1910–4550) | 3232 (2570–3897) |
| 1 × 10⁶ | 1916 (764–2898) | — |
| 1.5 × 10⁶ | 2219 (707–3677) | 2586 (1406–3669) |
| 2.5 × 10⁶ | 3855 (671–5558) | — |
| 4 × 10⁶ | 5637 (661–8189) | 6205 (2036–10243), 5 of 6 exited |

*[Source: `analysis/ch09_bdot_gain.py`, `analysis/ch09_sim_bdot_sweep.py`.]*

![Figure 9.2](figures/out/fig_S4_09_2_gain_sweep.png)

**Figure 9.2** — Time to the DETUMBLE exit against B-dot gain. Band and line: independent model over eight initial conditions. Squares: EOSAT-1 simulator, six runs each. Dashed lines: the planar optimum $k^*=2\omega_B I/B^2$ for the largest and smallest principal moments.

The noise question deserves its own check, because the configuration attributes the poor result at high gain to "differentiated magnetometer noise" [EOSAT1-CFG]. The simulator differences a magnetometer that is refreshed once per 1 s tick while the control runs every 0.5 s, then filters the difference with $\hat{\dot B}_{k}=0.7\,\hat{\dot B}_{k-1}+0.3\,\Delta B/h$ (`aocs_basic._tick_detumble`). Passing 50 nT white noise through exactly this pipeline (`analysis/ch09_bdot.py`) gives a filtered noise of $3.0\times10^{-8}$ T s⁻¹ per axis, against $7.07\times10^{-8}$ T s⁻¹ for a raw 1 s difference. The useful signal $\omega B$ equals that noise at 0.057 ° s⁻¹, an order of magnitude below the 0.5 ° s⁻¹ exit guard. Because a differenced white sequence is negatively correlated from one sample to the next, the integral time scale of the filtered noise is about 0.01 s and the angular momentum it injects nearly cancels: the rate floor it would set is below 0.001 ° s⁻¹ even at $4\times10^6$, where the noise dipole is 0.12 A m². Noise does not limit EOSAT-1's detumble; geometry does. This disagreement with the configuration comment is recorded as design-review finding S4-DR-13.

Sampling sets an upper limit on the rate at which B-dot still dissipates energy. The estimate lags the true $\dot{\mathbf B}$ by about half the 1 s magnetometer interval plus the filter's time constant, $0.5\times0.7/0.3=1.17$ s. At a tumble rate $\omega$ the phase lag is roughly

$$\phi(\omega) \approx \frac{\omega\,\Delta t}{2} + \arctan(\omega\,\tau_f)$$

At 14 ° s⁻¹ the lag is 22.9°, so the effective damping is reduced by $\cos\phi=0.921$. The lag reaches 90°, where the law stops removing energy on average, at 70.1 ° s⁻¹. A spacecraft that might separate faster than that needs a faster magnetometer read or a lighter filter, which is a requirement to place on the dispenser's tip-off rate or on the flight software.

> **Design-review finding S4-DR-13 — B-dot gain and the reason for the high-gain penalty.** *Observation.* The configured gain is at the planar optimum for the major axis, but the ensemble minimum of the detumble time lies near $1\times10^6$ (mean 1916 s against 3113 s at the configured value). The configuration comment explains the poorer performance at $1.5\times10^6$ and above by noise; the independent model reproduces the penalty without any noise, and the simulator at 513 km found $1.5\times10^6$ faster on average than $5\times10^5$. *Options.* (a) Keep $5\times10^5$ and correct the comment to name field-direction locking as the mechanism. (b) Raise the gain to $1\times10^6$, the value the configuration already uses for the B-dot part of the rods-only COARSE_SUN law, and accept a wider run-to-run spread. (c) Schedule the gain with the measured $|\mathbf B|$ so that $kB^2/I$ stays near $2\omega_B$. *Analysis.* Section 9.1.4, Table 9.1. *Recommendation.* Option (a) for this baseline, with (b) tested in the simulator before flight software freeze.

---

## 9.2 Magnetic pointing

### 9.2.1 Sun acquisition with rods

Before the wheels are commissioned, EOSAT-1 must hold its solar-array normal near the Sun with the rods alone. The array normal is body +X for a wing drive about Y (`smo_common.attitude.sun_frame_dcm`). The difficulty is that a demanded torque $\boldsymbol\tau_d$ cannot be produced exactly: the best a dipole can do is the part of $\boldsymbol\tau_d$ perpendicular to $\mathbf B$. The dipole that achieves it is

$$\mathbf m = \frac{\mathbf B\times\boldsymbol\tau_d}{B^2}$$

which gives

$$\mathbf m\times\mathbf B = \frac{(\mathbf B\times\boldsymbol\tau_d)\times\mathbf B}{B^2} = \boldsymbol\tau_d - (\boldsymbol\tau_d\cdot\hat{\mathbf B})\hat{\mathbf B}$$

The missing component waits for the field to turn, exactly as in B-dot. A full three-axis hold is out of reach with rods alone in useful time, so the practical design points one axis and lets the spacecraft spin freely about the Sun line. Debois and Viaud compared three all-magnetic strategies for nanosatellite sun acquisition at CNES, and their comparison is the open starting point for this design space [DEBOIS-2017].

EOSAT-1's rods-only COARSE_SUN law (`AOCSBasicModel._mag_sun_dipole`) sums three dipoles, all computed from measured quantities and none from the attitude estimator:

1. B-dot on the magnetometer, in sunlight and eclipse, with gain $1\times10^6$ (`coarse_sun_mag.bdot_gain_am2_per_tps`). It damps the rate perpendicular to the field with no rate sensor.
2. In sunlight, damping of the rate perpendicular to the Sun line, using the coarse-sun-sensor vector's own rate of change. With the Sun inertially fixed, $\dot{\hat{\mathbf s}}=-\boldsymbol\omega\times\hat{\mathbf s}$ in the body, so $\boldsymbol\omega_\perp=\dot{\hat{\mathbf s}}\times\hat{\mathbf s}$; the code low-passes this estimate and realises a torque $-k_d\boldsymbol\omega_\perp$ with the dipole formula above, $k_d=5\times10^{-3}$ N m s.
3. In sunlight, a pointing torque $\boldsymbol\tau=k_p(\hat{\mathbf x}\times\hat{\mathbf s})$ with $k_p=6\times10^{-5}$ N m, switched to a full unit demand when the Sun is behind the +X hemisphere, where $\sin$ of the error would otherwise shrink as the error grows.

The dampers get the rod headroom first and the pointing dipole is scaled into what remains. The code comment records why: an earlier version scaled the sum, a large pointing demand starved the damper and the body nutated. The comment also records that an earlier law damped on the estimator's rate, whose gyro-bias estimate wandered in eclipse by 0.1 to 0.35 ° s⁻¹, and that damping on it pumped energy into the body [EOSAT1-SIM]. Both are design lessons: in a mode meant to survive with the least information, use the least processed measurements, and give damping priority over pointing.

### 9.2.2 EOSAT-1's COARSE_SUN without wheels

**Worked example 9.3 — Rods-only sun acquisition.**

*Inputs.* Gains of `aocs.yaml magnetorquers.coarse_sun_mag` (above); all four wheels disabled; start in sunlight from a post-detumble state with body rate 0.3 ° s⁻¹ about a random axis and a random attitude [ASSUMPTION: representative of the DETUMBLE exit, which guarantees only $|\boldsymbol\omega|<0.5$ ° s⁻¹]; β = −20.8°; four random seeds; three orbits.

*Method.* EOSAT-1 simulator (`analysis/ch09_sim_coarse_sun_mag.py`), recording the true angle between +X and the Sun.

*Result.* The first time the error fell below 15° was 476 to 677 s after entry (8 to 11 minutes). In sunlight, excluding the first 15 minutes after each eclipse exit, the mean error was 6.5 to 8.3°, the 95th percentile 20.6 to 27.4° and the largest 31.9 to 38.7°. The error drifts freely in eclipse because the coarse sun sensors are dark; after eclipse exit the law came back under 15° in 322 to 795 s. Peak body rate was 0.60 to 0.71 ° s⁻¹.

*Sanity check.* The configuration's own three-orbit sweep from card LEOP-005 reports first acquisition at 8 minutes, 0 to 7° while sunlit, re-acquisition about 10 minutes after eclipse exit and a peak rate of 0.50 ° s⁻¹ [EOSAT1-CFG]. The first-acquisition and re-acquisition times agree. The sunlit error here has a longer tail, which comes from the random starting rates and attitudes; the configuration's numbers come from one card's starting state. The array generates power with the cosine of the error, so a 7° mean error costs under 1 % of array output and a 27° excursion costs 11 %.

The COARSE_SUN transition guard is a 15° error held for 60 s with the coarse sensors valid and a star tracker tracking (`control.transitions.coarse_sun_error_deg`; Chapter 12). With rods only, a 95th-percentile error of 21 to 27° means the guard's timer is reset several times per orbit, which is acceptable because, before wheel commissioning, COARSE_SUN is the destination and not a waypoint. The manual's statement of the same guard as 10° (`manual/02_aocs.md` §3.1) disagrees with the configured 15°; the configuration comment explains the change from 10° [EOSAT1-CFG].

Once three or more wheels are healthy, EOSAT-1's COARSE_SUN switches to wheel pointing at a low bandwidth (ω = 0.010 rad s⁻¹, ζ = 0.9, in `_tick_coarse_sun`) with the rods damping rate and dumping momentum. The code comment gives the reason in one line: a 1.6 A m² rod set cannot precess a 0.15 kg m² body to a sun hold in operational time [EOSAT1-SIM]. Chapter 12 returns to this mode as the safe mode.

---

## 9.3 Momentum dumping

### 9.3.1 The cross-product law

Disturbance torques that do not average to zero over an orbit accumulate in the wheels. Chapter 4 bounded the secular accumulation at 3.67 mN m s per orbit in the worst case and 1.30 mN m s per orbit from drag alone, and Chapter 6 found the pyramid envelope to be 73.4 mN m s about X and Y and 59.9 mN m s about Z (NUMBERS.md H4). The rods must remove that momentum without disturbing the attitude, which the wheels hold.

Let $\mathbf h$ be the stored momentum in body axes. The cross-product law commands

$$\mathbf m = k\,\frac{\mathbf h\times\mathbf B}{B^2}$$

and produces

$$\boldsymbol\tau = \mathbf m\times\mathbf B = \frac{k}{B^2}(\mathbf h\times\mathbf B)\times\mathbf B = -k\left[\mathbf h - (\mathbf h\cdot\hat{\mathbf B})\hat{\mathbf B}\right] = -k\,\mathbf h_\perp$$

The gain $k$ is a rate in s⁻¹, and the external torque removes the perpendicular part of the stored momentum with time constant $1/k$. In EOSAT-1 the wheels hold the attitude at the moment of DESAT entry while the rods dump (`_tick_desat`), and the commanded rod torque is fed forward to the wheels so the dump does not drag the attitude. The simulator held the attitude within 0.63° throughout every dump in this chapter.

The same geometry as B-dot applies: $\mathbf h_\parallel$ cannot be removed until the field turns. The time to dump a given momentum therefore has two limits. If $k$ is small, the rods run below their limit and the dump takes about $2\ln(h_0/h_1)/k$. If $k$ is large, the rods saturate and $\mathbf h$ locks to $\hat{\mathbf B}$. The floor is the instantaneous-torque bound: 20 mN m s at 1.6 A m² in a 30 µT field takes 417 s even if the whole momentum stayed perpendicular to the field (NUMBERS.md H5). That figure assumes one rod's worth of dipole. Because EOSAT-1 scales the dipole so that its largest component is 1.6 A m², a dipole along a body diagonal can reach 2.77 A m², and over the poles the field reaches 49.5 µT; the absolute floor is then 146 s.

### 9.3.2 Gain versus field rotation: locking and free running

The planar model of Section 9.1.4 applies directly, with $a$ replaced by $k$. For $k\le 2\omega_B$ the stored momentum decays at $k/2$; for $k>2\omega_B$ it locks to the field and decays at $\lambda(k)$, tending to $\omega_B^2/k$. The optimum is $k=2\omega_B$ with an e-folding time $1/\omega_B$.

The rate at which the field direction turns in inertial space along EOSAT-1's orbit was computed from the tilted dipole (`analysis/ch09_desat_gain.py`): mean $2.223\times10^{-3}$ rad s⁻¹, which is 2.01 times the orbit rate, ranging from $1.66\times10^{-3}$ to $3.33\times10^{-3}$ rad s⁻¹ over the orbit. Taking $\omega_B=2n=2.21\times10^{-3}$ s⁻¹, the planar optimum is $k=4n=4.41\times10^{-3}$ s⁻¹ with an e-folding time of 453 s. The configured $k=0.002$ s⁻¹ is $0.91\times2n$, inside the free-running branch; the planar model predicts a decay rate of $1.00\times10^{-3}$ s⁻¹, 1386 s from 20 to 5 mN m s and 2996 s from 20 to 1 mN m s.

**Worked example 9.4 — A 20 mN m s dump.**

*Inputs.* Configured law: $k=0.002$ s⁻¹, deadband 0.5 mN m s, timeout 3600 s, rods 1.6 A m² (`magnetorquers.desaturation`) [EOSAT1-CFG]; 20 mN m s of stored momentum, the configuration's reference loading.

*Method.* (1) Planar closed form. (2) Independent three-dimensional model: body held inertially at the nadir attitude of the start time, tilted-dipole field along the orbit, rods scaled uniformly into their limit, momentum along body X, Y and Z at four starting orbit phases (twelve cases per gain; `analysis/ch09_desat_gain.py`). (3) EOSAT-1 simulator: NOMINAL settled for 1200 s, each wheel then loaded with +10 mN m s on top of its bias (19.84 mN m s along body +Z), DESAT commanded (`analysis/ch09_sim_dump.py`).

*Result.* Table 9.2. At the configured gain the independent model takes 1163 s on average (slowest of twelve cases 1598 s) to reach 5 mN m s and 2531 s to reach 1 mN m s. The simulator took 1684 s to reach 5 mN m s. The configuration's own measurement at 450 km was 1521 s and 2857 s [EOSAT1-CFG]. The numerical optimum lies between $k=0.003$ and $0.0044$ s⁻¹, where the mean times are about 1000 s to 5 mN m s and 1730 to 1906 s to 1 mN m s; in the simulator, $k=0.0044$ s⁻¹ reached 5 mN m s in 1171 s and 1 mN m s in 1586 s.

*Sanity check.* Three methods with different assumptions bracket each other: the planar model, the 3-D model and the simulator all put the configured dump in the 20 to 30 minute range for the first 15 mN m s. Every time at a linear gain is longer than the 417 s single-rod bound. The manual's figure of 5 to 15 minutes for a dump (`manual/02_aocs.md` §6.1) is close to the instantaneous-torque bound and well below every measured or modelled time; the configuration already flags it for correction (EOSAT1_EXTENSIONS B4).

**Table 9.2** — Dump time against desaturation gain, 20 mN m s initial loading.

| k (s⁻¹) | k / 2n | 3-D model: mean time to 5 mN m s (s) | 3-D model: mean time to 1 mN m s (s) | Planar model to 5 mN m s (s) | Simulator to 5 / to 1 mN m s (s) |
|---|---|---|---|---|---|
| 0.0005 | 0.23 | 4570 | 10025 | 5545 | — |
| 0.001 | 0.45 | 2260 | 5037 | 2773 | — |
| 0.002 (configured) | 0.91 | 1163 | 2531 | 1386 | 1684 / not reached before exit |
| 0.003 | 1.36 | 993 | 1906 | 924 | — |
| 0.0044 | 1.99 | 1000 | 1730 | 630 | 1171 / 1586 |
| 0.007 | 3.17 | 1240 | 2303 | 1769 | — |
| 0.01 | 4.53 | 1441 | 3445 | 2699 | — |
| 0.03 | 13.6 | 3092 | 9409 | 8489 | — |
| 1.0 | 453 | 234 (6 of 12 cases reached it) | 4 of 12 cases reached it | — | 8.92 mN m s left at 3600 s timeout |

*[Source: `analysis/ch09_desat_gain.py`, `analysis/ch09_sim_dump.py`. The planar model's time to 1 mN m s is ln 20 / ln 4 = 2.16 times its time to 5 mN m s.]*

![Figure 9.3](figures/out/fig_S4_09_3_desat_gain.png)

**Figure 9.3** — Time to dump from 20 to 5 mN m s against $k/2n$. The independent 3-D model (circles, mean of twelve cases; triangles, slowest case) follows the planar closed form (dashed) through its two asymptotes, free running at low gain and locked at high gain. The rod torque limit (417 s at 30 µT) is the floor. Simulator results at the configured gain and at $4n$ are shown as orange markers.

The planar model fits the 3-D model well in the free-running branch and overstates the penalty in the locked branch. The field turns fastest over the poles, which breaks the lock for part of each orbit, and the momentum is not confined to the plane in which the field turns, so the component along that plane's normal is always perpendicular to the field and is removed at the full rate $k$. The configuration comment describes $k=0.002$ s⁻¹ as the optimum of the two asymptotes, quoting them as $k/\omega_B^2$ and $2/k$, and sets $k\approx1.8\,\omega_B$ with $\omega_B\approx2\Omega$ [EOSAT1-CFG]. The numbers here say the configured gain is about half the optimum: it costs about 16 % in the time to 5 mN m s and about 46 % in the time to 1 mN m s against $k=0.0044$ s⁻¹. This is finding S4-DR-15.

### 9.3.3 Bang-bang dumping and why it fails here

An obvious improvement is to scale the commanded dipole up to the rod limit so the rods always run flat out in the direction the law chose. EOSAT-1 keeps this as a configuration switch, `saturate_rods`, with a comment saying it was measured and rejected [EOSAT1-CFG]. The independent model shows why. A saturated cross-product law is the limit $k\to\infty$ of the linear law: the perpendicular momentum is removed as fast as the rods allow, the remainder locks to the field, and from then on almost nothing happens. Of the twelve cases at the bang-bang setting, six reached 5 mN m s in 188 to 298 s (those whose momentum started nearly perpendicular to the field, so that the rods worked near their full torque from the start) and six never reached it within three orbits. The simulator case started in a locking geometry and ended at its 3600 s timeout with 8.94 mN m s still stored, the rods at full duty all the way (Figure 9.4). The same happened with the old shipped gain of 1.0 s⁻¹, which ended at 8.92 mN m s. Running the actuator harder cannot fix a problem limited by geometry; only the field's rotation can.

![Figure 9.4](figures/out/fig_S4_09_4_dump.png)

**Figure 9.4** — A 20 mN m s dump in the EOSAT-1 simulator. Top: body momentum for the configured law with its configured exit (green), the same law allowed to run on (blue), $k=4n$ (orange) and bang-bang (grey). Middle: the four wheel speeds for the configured law running on. Bottom: the largest rod duty, which is 1.0 throughout for bang-bang and well below 1 for the linear law.

*[Source: `analysis/ch09_sim_dump.py`.]*

The middle panel shows a detail of the implementation. In DESAT, the null-space regulator also drives the wheel bias speeds from ±1200 rpm towards ±200 rpm (`desaturation_speed_rpm`), so the wheel speeds move for two reasons at once. The exit test in `_check_desat_exit` accepts any of three conditions after a 10 s hold: body momentum inside the 0.5 mN m s deadband, the most loaded wheel below the operator's exit percentage of capacity (default 20 %), or every active wheel within 300 rpm of the desaturation speed. With the defaults, the second condition ended the configured dump at 991 s with 7.53 mN m s still in the body, 38 % of the initial loading, because four wheels sharing the momentum can each sit below 6 mN m s while their sum along one axis is larger. With that test disabled, the third condition ended it at 2631 s with 1.25 mN m s left. An exit based on wheel capacity is reasonable when the purpose of the dump is to restore control authority; it is a poor measure of how much momentum has left the spacecraft.

---

## 9.4 Momentum management in operations

A dump is an operation with costs. It takes 20 to 45 minutes, during which the spacecraft is held at its entry attitude, cannot image and draws 6 W for the AOCS instead of the 9 W of NOMINAL (`control.modes.DESAT.power_w`). The planning questions are when to dump, how to keep dumps away from imaging, and what happens when the dump ends.

**Triggers.** EOSAT-1 has a ground command (`AOCS_DESATURATE`) and an autonomous trigger: with momentum management enabled, the AOCS enters DESAT from NOMINAL, INERTIAL or ECLIPSE when the most loaded wheel exceeds 70 % of its capacity (`mom_mgmt_entry_pct`) [EOSAT1-SIM]. If the trigger watched the body momentum, the worst-case secular accumulation of 3.67 mN m s per orbit would reach 70 % of the 59.9 mN m s Z-axis envelope in 11.4 orbits (NUMBERS.md H4): 1.34 dumps per day, so that one daily dump covers 18.0 hours of worst-case loading. The trigger as coded watches the most loaded wheel and, with the 1200 rpm bias, fires at 18.9 mN m s of body momentum in the worst direction (Chapter 6, S4-DR-09). The same worst case then reaches it in 5.15 orbits, 2.96 dumps per day, and one daily dump covers only 8.1 hours. In the nominal nadir attitude of the real spacecraft only the drag term is secular (1.30 mN m s per orbit), which gives 14.5 orbits between dumps, about one a day (the simulator's model has no secular drag term, S4-DR-04). INERTIAL hold accumulates more, because Earth-fixed disturbances then rotate through the body; the simulator's own test measured 26 % more net momentum over an orbit in INERTIAL than in nadir pointing [EOSAT1-SIM].

**Inhibits.** A dump in the middle of an imaging strip would truncate it. EOSAT-1 sets an automatic inhibit whenever the payload is imaging (`desat_inhibit_auto`, from payload mode 2), refuses a ground-commanded dump in FINE_POINT, and excludes FINE_POINT from the autonomous trigger. In FINE the momentum is instead allowed to build to the 70 % envelope bit of the FINE readiness mask, which refuses re-entry to FINE and so tells the planner before the next strip is planned [EOSAT1-SIM]. The planning rule that follows is to place the daily dump in a gap of at least 45 minutes between imaging opportunities, which over the oceans at 10:00 local time usually means a night-side arc.

**The return to pointing.** DESAT holds the inertial attitude it had at entry while the nadir frame moves on. A nadir-pointing spacecraft held inertially drifts away from nadir at the orbit rate, 0.0632 ° s⁻¹. When the configured dump ended at 991 s, the spacecraft was 62.4° from nadir; the dump that ran to 2631 s ended 166.6° from nadir. NOMINAL then re-acquires at the 0.5 ° s⁻¹ acquisition rate cap of Chapter 10, which takes several minutes and passes the attitude-error FDIR rule of Chapter 12 close to its 420 s persistence. Holding the entry attitude keeps the dump from fighting a tracking manoeuvre, as the code comment says, but it also moves the star trackers' fields of view and the arrays across the sky for up to an hour.

> **Design-review finding S4-DR-14 — DESAT exit criterion and attitude on return.** *Observation.* With default settings the envelope-percentage exit ends a 20 mN m s dump with 38 % of the momentum still stored (7.53 mN m s at 991 s). Because DESAT holds the entry attitude inertially, the spacecraft returns to NOMINAL 62° to 167° from nadir after a dump of 16 to 44 minutes, and the re-acquisition from 166° takes 342 s to come inside 5° (Chapter 12), 78 s inside the 420 s FDIR persistence. *Options.* (a) Track the nadir frame during DESAT and feed the rod torque forward as now. (b) End DESAT on body momentum (deadband or a fraction of the entry loading) rather than wheel capacity. (c) Re-acquire nadir through a commanded SLEW, which does not count against the attitude-error rule. *Analysis.* `analysis/ch09_sim_dump.py`, `analysis/ch12_sim_fdir.py`. *Recommendation.* (a) with (b); (a) also removes the star-tracker exposure question.

> **Design-review finding S4-DR-15 — Desaturation gain.** *Observation.* The configured $k=0.002$ s⁻¹ is $0.91\times2n$, about half the planar optimum $4n=4.41\times10^{-3}$ s⁻¹. The 3-D model gives mean dump times of 1163 s (to 5 mN m s) and 2531 s (to 1 mN m s) at the configured gain against about 1000 s and 1730 s at $4n$; the simulator gave 1684 s against 1171 s to 5 mN m s. *Options.* (a) Keep 0.002 s⁻¹, which runs the rods at a mean largest duty of 0.18 to 0.33 and leaves margin; (b) raise to 0.003 to 0.0044 s⁻¹; (c) correct the configuration comment's statement of the optimum in either case. *Recommendation.* (b) at 0.003 s⁻¹, with (c).

## 9.5 Thruster unloading: a short note

Spacecraft with reaction-control thrusters can unload momentum with a pair of thruster pulses, at a cost in propellant and a small orbit perturbation. EOSAT-1 has no attitude thrusters. Its single iodine ion thruster (which replaced a 1U green-monopropellant module on 4 December 2026) is for orbit manoeuvres, and the AOCS holds the firing attitude on the wheels through each 20-minute arc. A thrust line that misses the centre of mass by an offset $d$ produces a torque $Fd$ for the burn duration and loads the wheels; the simulator models this through the thrust-misalignment torque published by the propulsion model, which joins the environmental torques (`_disturbance_torques`) [EOSAT1-SIM]. Chapter 4 sizes the effect and Chapter 6 checks it against the wheel envelope. The operational consequence for this chapter is that a momentum check and, if needed, a dump belong in every burn procedure, as the simulator's propulsion coupling notes for card NOM-013, which ends with a momentum check [EOSAT1-SIM]. With the iodine thruster each arc loads the wheels with about 4.8 mN m s, which the rods' 79 µN m removes within the orbit, so the check becomes routine.

## Summary

B-dot damps the rate perpendicular to the geomagnetic field with no attitude or rate knowledge and can never add energy, but it has no authority over the field-aligned rate, which decays only as the field turns. On EOSAT-1 this makes the detumble from 14 ° s⁻¹ take about 0.5 to 0.7 orbit (2570 to 4550 s across runs) where a two-phase closed form predicts 0.40 orbit. Raising the gain past about $1\times10^6$ makes the detumble slower because the remaining rate locks to the field; magnetometer noise, differentiated and filtered as the simulator does it, is not the limiting effect. The cross-product dumping law has the same structure: its gain is a rate, the stored momentum decays at $k/2$ below $2\omega_B$ and locks to the field above it, and the fastest dump comes near $k=4n$. The configured gain of 0.002 s⁻¹ dumps 20 mN m s to 5 mN m s in 20 to 28 minutes. Saturating the rods makes matters worse in locking geometries. In operations the dump is booked once a day away from imaging, inhibited during strips, and followed by a large re-acquisition, because DESAT holds the entry attitude inertially.

## Problems

**9.1** For $\boldsymbol\omega=(0.10, 0.05, 0)$ rad s⁻¹, $\mathbf B=(20, 0, -30)$ µT and $k=5\times10^5$ A m² (T s⁻¹)⁻¹, compute the B-dot dipole, the torque and $\boldsymbol\omega\cdot\boldsymbol\tau$, and show that the power equals $-kB^2|\boldsymbol\omega_\perp|^2$. Is the dipole inside the rod limit?

**9.2** Repeat Worked example 9.1 with the deployed inertia of extension E1 (0.426, 0.139, 0.303 kg m²). Give the closed-form time and explain why the numerical model may not follow it.

**9.3** One rod fails. Estimate the detumble time with the closed form using $\eta=1/3$, and compare with the independent model's results for the X rod and the Z rod failed.

**9.4** Using the phase-lag expression of Section 9.1.4 with a 1 s magnetometer interval and a 1.17 s filter time constant, find the lag at 14 ° s⁻¹ and the tumble rate at which B-dot stops dissipating energy on average.

**9.5** Derive the planar optimum dump gain $k=2\omega_B$ from the two asymptotes. For EOSAT-1 ($\omega_B=2n$, $n=1.1037\times10^{-3}$ rad s⁻¹) give the optimum and its e-folding time, and the planar time from 20 to 5 mN m s at the configured gain.

**9.6** With the worst-case secular accumulation of 3.67 mN m s per orbit, a 70 % trigger on the 59.9 mN m s envelope and 15.24 orbits per day, how many dumps per day does the worst case need, and how many hours of worst-case loading does one daily dump cover? Schedule the dump around an imaging plan that inhibits DESAT during strips.

**9.7** The magnetometer fails during DETUMBLE. What does B-dot command, what happens to the body rate, and what does the EOSAT-1 software do if DETUMBLE is commanded with the magnetometer already failed? (Use Chapter 12, Worked example 12.3.)

**9.8** Explain from the locking analysis why the bang-bang dump reached 5 mN m s in about 200 s in half of the twelve cases of Section 9.3.3 and never in the other half.

**9.9** Find the rod-saturation boundary $\omega_{sat}$ for the rods-only COARSE_SUN B-dot gain of $1\times10^6$ at 30 µT.

### Answers

**9.1** $\mathbf m=(-0.75, 1.5, -0.5)$ A m², largest component 1.50 A m², inside the 1.6 A m² limit; $\boldsymbol\tau=(-4.50, -3.25, -3.00)\times10^{-5}$ N m; $\boldsymbol\omega\cdot\boldsymbol\tau=-6.125\times10^{-6}$ W $=-kB^2|\boldsymbol\omega_\perp|^2$.

**9.2** Closed form 5389 s (0.95 orbit): saturated phase 1833 s, τ = 1420 s, linear phase 3555 s. The independent model gives 3780 s, because the larger inertia keeps the rods saturated longer (mean dipole 0.80 A m² against 0.44) and changes the field's motion through the body.

**9.3** Closed form 4558 s; independent model 4240 s (X rod failed) and 3746 s (Z rod failed).

**9.4** 22.9° at 14 ° s⁻¹ (damping reduced by a factor 0.921); 90° at 70.1 ° s⁻¹.

**9.5** Optimum $k=4n=4.41\times10^{-3}$ s⁻¹, e-folding time 453 s; at $k=0.002$ s⁻¹ the planar decay rate is $1.00\times10^{-3}$ s⁻¹ and the time from 20 to 5 mN m s is 1386 s.

**9.6** 1.34 dumps per day; one dump covers 18.0 h of worst-case loading. With the per-wheel trigger as coded (18.9 mN m s, Chapter 6) the figures become 2.96 dumps per day and 8.1 h. The schedule places the dump in the longest night-side gap of at least 45 min between strips.

**9.7** With no valid field the commanded dipole is zero; in the simulator the rate stayed at 1.38 to 1.39 ° s⁻¹ for the 20 minutes after the failure and the mode remained DETUMBLE. A DETUMBLE command with the magnetometer already failed is refused (code DETUMBLE_NO_MAG).

**9.8** In the cases that start with $\mathbf h$ nearly perpendicular to $\mathbf B$, the saturated rods remove almost all of $\mathbf h$ before the field has turned, with the rods near full torque (188 to 298 s, between the 146 s floor and the 417 s single-rod bound). In the others $\mathbf h$ locks to $\hat{\mathbf B}$ and decays at about $\omega_B^2/k$ with $k\to\infty$, so it does not reach 5 mN m s within three orbits.

**9.9** $\omega_{sat}=3.06$ ° s⁻¹.

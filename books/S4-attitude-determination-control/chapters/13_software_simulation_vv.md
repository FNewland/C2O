# Chapter 13 — AOCS software and simulation-based verification

Most of what an AOCS engineer claims about pointing is proved by simulation. The previous chapters derived the estimator, the control laws, the mode logic and the budgets; this chapter turns to the software that carries them and to the simulations that stand in for the orbit the hardware cannot see on the ground. It describes how AOCS flight software is structured and scheduled, using EOSAT-1's as the worked case; how model-, software-, processor- and hardware-in-the-loop testing divide the work of verification; how to check a simulation model before trusting it as evidence; how to run and report a Monte Carlo campaign; and how the results fill an AOCS verification matrix. Three findings about the EOSAT-1 simulator's own model come out of the checks, and they are presented as design-review findings at the points where they arise.

## Learning objectives

By the end of this chapter you will be able to:

1. Structure AOCS flight software into sensor processing, determination, guidance, control, actuator commanding and mode management, and state its execution rates and timing.
2. Plan model-, software-, processor- and hardware-in-the-loop verification and state what each rung proves and what it cannot.
3. Design a Monte Carlo campaign, choose the number of runs for a stated content and confidence, and report the result with its confidence.
4. Verify a simulation model against closed-form cases and an independent model before using it as evidence, and set an acceptance criterion for the comparison.
5. Build an AOCS verification matrix using the methods of ECSS-E-ST-10-02C.

---

## 13.1 AOCS software architecture

### 13.1.1 The functional chain and its rates

Every AOCS application, from a CubeSat's to a geostationary platform's, runs the same chain once per control cycle. Sensor processing reads the units, checks validity and converts raw outputs to calibrated vectors and rates in the body frame. Determination fuses them into an attitude and rate estimate with a covariance (Chapters 7 and 8). Guidance generates the reference attitude and rate the mode requires (Chapter 10). Control computes the torque or dipole demand (Chapters 9 and 10). Actuator commanding distributes the demand over the wheels and rods within their limits (Chapter 6). Wrapped around the chain, mode management decides which version of each block runs, and the AOCS fault detection, isolation and recovery (FDIR) logic watches all of them (Chapter 12). ECSS-E-ST-60-30C structures its AOCS requirements around the same functions and the modes that combine them [ECSS-E-ST-60-30C].

Figure 13.1 shows the EOSAT-1 chain as the simulator implements it in `AOCSBasicModel.tick` [EOSAT1-SIM]. The order inside one 1 s engine tick is fixed: the star trackers, coarse sun sensors, magnetometer, gyros and GPS are sampled; the estimator runs (multiplicative EKF on the star tracker and gyro in the wheel modes, TRIAD on sun and field vectors in DETUMBLE and early COARSE_SUN); the gyro calibration, if running, accumulates; the emergency checks and automatic mode transitions are evaluated; and then the mode's own tick computes the reference and the control demand and integrates the dynamics. The truth integration is sub-stepped at $h = 0.5$ s (`aocs.yaml integration.h_s`), and the control torque and the disturbance torques are recomputed on every sub-step, so the control law effectively runs at 2 Hz on an estimate refreshed at 1 Hz. In FINE_POINT the tracker contributes four samples averaged per tick, imitating a 4 Hz tracker.

![Figure 13.1](figures/out/fig_S4_13_1_sw_chain.png)

**Figure 13.1** — The EOSAT-1 AOCS software functional chain and its rates, as the simulator executes it once per 1 s tick with two 0.5 s control sub-steps.

*[Source: EOSAT1-SIM, `aocs_basic.py` (`tick`, `_run_control_dynamics`, `_tick_estimator`); `aocs.yaml integration`.]*

The order contains two choices worth copying in any design. The estimator updates before the control runs, so the control acts on a measurement taken in the same cycle, and the code comments record that an earlier order (propagate then update) left a one-tick lag that showed up as a pointing offset. The calibration accumulates after the estimator has used the tracker fix, because it averages the filter's bias state and must see the state after that fix. Both are scheduling decisions that a timing diagram shows and a block diagram hides, so the chain should be specified with its order as well as its blocks.

The rates follow from the control bandwidths of Chapter 10. The fastest EOSAT-1 loop is FINE_POINT at $\omega_n = 0.080$ rad s⁻¹ (`aocs.yaml control.modes`); a 2 Hz control rate gives $\omega_n h = 0.04$ at $h = 0.5$ s (0.057 at the effective bandwidth $\sqrt2\,\omega_n$ that Chapter 10 finds the code actually runs, finding S4-DR-16), far inside the RK4 stability limit and inside the usual rule that the sample rate should be ten to twenty times the closed-loop bandwidth in hertz ($\omega_n/2\pi = 0.0127$ Hz here, so 2 Hz is 157 times). On a real OBC most of that margin is consumed by computation and input–output latency, so the timing budget of Problem 13.5 belongs in the design baseline; S6, *On-board Computers*, owns the processor side of it.

### 13.1.2 Commanding and telemetry

The AOCS application is commanded through ECSS PUS service 8 (function management), one function identifier per AOCS function, and reports through housekeeping (service 3), events (service 5) and on-demand parameter reads (service 20). EOSAT-1's catalogue (`commands/tc_catalog.yaml`) defines the AOCS functions shown in Table 13.1, and two design rules can be read from it. Every mode change goes through one function (`AOCS_SET_MODE`, function 0), so the mode logic has a single entry point to guard; and functions that start a long activity, such as the gyro calibration (function 13) or a slew (function 10), report completion through the PUS verification service when the activity ends, so an operator's verification row stays open for the whole activity (COM-003 Step 6 notes this explicitly).

**Table 13.1** — EOSAT-1 AOCS functions under PUS service 8, subtype 1.

| Function | Name | Purpose |
|---|---|---|
| 0 | `AOCS_SET_MODE` | Command one of modes 0–9 (FINE_POINT gated by the fine-ready mask) |
| 1 | `AOCS_DESATURATE` | Start a magnetic momentum dump (mode 7) |
| 2, 3 | `AOCS_DISABLE_WHEEL`, `AOCS_ENABLE_WHEEL` | Remove or restore one wheel (three-of-four operation) |
| 4, 5, 6 | `ST1_POWER`, `ST2_POWER`, `ST_SELECT` | Star tracker power and selection |
| 8, 9 | `RW_SET_SPEED_BIAS`, `MTQ_ENABLE` | Wheel bias offset (commissioning), rod enable |
| 10, 11, 12 | `AOCS_SLEW_TO`, `AOCS_CHECK_MOMENTUM`, `AOCS_BEGIN_ACQUISITION` | Slew, momentum report, acquisition |
| 13 | `AOCS_GYRO_CALIBRATION` | On-board gyro bias calibration arc |
| 14, 15 | `AOCS_RW_RAMP_DOWN`, `AOCS_SET_DEADBAND` | Wheel ramp-down, FINE deadband |
| 84 | `AOCS_GPS_SET_START_MODE` | GPS cold, warm or hot start |
| 85–88 | pointing frame, target quaternion, target geolocation, control bandwidth | Guidance and tuning parameters |
| 89, 90, 91, 96 | fine-ready check, momentum management, estimator reset, desat inhibit | Gating and autonomy settings |

*[Source: EOSAT1-CFG, `commands/tc_catalog.yaml`.]*

The housekeeping design follows the same split as the software. Structure ID 2 (AOCS) carries the attitude, rates, wheel speeds, field and mode; structure ID 7 (AOCS determination) carries the estimate, knowledge 3σ, estimator source and the calibration channels; both are generated every 4 s (`telemetry/hk_structures.yaml`). The estimator-source word (`aocs.est_source`, 0x02C1) and the fine-ready mask (0x02C5) are the two parameters that make the software's internal state legible to an operator: the first says which sensors fed the last update, and the second says which of the seven preconditions for FINE_POINT is unmet. A good AOCS telemetry design exposes every gate the software applies, because an operator cannot diagnose a refusal from a single "refused" flag. S7, *Flight Software*, treats the PUS service structure in general; here the point is that the telemetry is designed from the software's decision points outward.

*[Source: EOSAT1-CFG, `telemetry/hk_structures.yaml`, `manual/02_aocs.md` §4 and §7; O1 Chapter 3 for the PUS services.]*

### 13.1.3 Software standards

ECSS-E-ST-40C sets the software engineering processes for space software: requirements and architecture baselines, design, coding, verification and validation, delivery and maintenance, each with its reviews and documents [ECSS-E-ST-40C]. For an AOCS the standard's distinction between verification (the software meets its technical specification) and validation (the software meets its requirements baseline in its operational context) maps directly onto this chapter's ladder: unit and integration tests against the specification are verification; closed-loop simulation against the AOCS requirements, on the target processor and with hardware, is validation. The ECSS control engineering handbook adds the control-specific steps: the controller is designed and analysed on a model, its robustness to parameter uncertainty is checked, and the implemented controller is shown to match the designed one [ECSS-E-HB-60A]. NASA's handbook places the same activities under product verification and product validation [NASA-SEH-2016].

The EOSAT-1 simulator was written as a training model rather than as flight software, yet it follows several practices worth naming. Its control and guard parameters live in the configuration file instead of the code (`aocs.yaml control`, introduced in 2026-11 so that a design tool can hand them over); every configuration change that alters behaviour carries its derivation as a comment; and its unit tests check physics against closed forms (§13.2.2) as well as checking that code runs. These are the habits that make a flight AOCS application verifiable.

---

## 13.2 Verification by simulation

### 13.2.1 Model, software, processor and hardware in the loop

Simulation-based verification climbs a ladder of increasing realism, and each rung replaces one more modelled element by the real one (Figure 13.2).

- **Model in the loop (MIL).** The control and estimation algorithms run as models, in the analysis language, against a model of the plant and environment. MIL is where the design of Chapters 8 to 11 is done and where Monte Carlo campaigns are cheap. It proves that the algorithms meet the budgets, given the models.
- **Software in the loop (SIL).** The flight code, compiled for the host, replaces the algorithm models. SIL proves that the code computes what the model computes: same quaternion conventions, same gains, same saturation logic, same mode guards. Most AOCS software defects that reach SIL are convention errors (scalar-first against scalar-last quaternions, Chapter 2) and unit errors.
- **Processor in the loop (PIL).** The flight code runs on the flight processor or a representative board, with the plant on a host computer exchanging data in real time. PIL proves timing: that the chain finishes within its cycle in the worst case, that floating-point word length and library functions do not change the result, and that scheduling jitter does not upset a loop. It is the first rung at which the timing budget of §13.1.1 is measured rather than estimated.
- **Hardware in the loop (HIL).** Real sensors and actuators join, stimulated (tracker stimulator, Helmholtz cage, rate table) or loaded (wheels spinning on the bench), so interfaces, polarities and latencies are real. Chapter 14 describes these tests; HIL is where the software and the hardware chapters meet.

![Figure 13.2](figures/out/fig_S4_13_2_xil.png)

**Figure 13.2** — The MIL, SIL, PIL and HIL ladder: what is real at each rung and what each rung can prove.

No rung makes the environment real. Every rung, including HIL, uses modelled disturbances, a modelled orbit and a modelled sky, which is why §13.2.2 matters: the evidence from every rung is only as good as the environment and plant models underneath it.

*[Source: ECSS-E-HB-60A; NASA-SEH-2016; ECSS-E-ST-40C.]*

### 13.2.2 Model validation before use

A simulation is a verification instrument, and an instrument must be calibrated before its readings count. For an attitude simulator the calibration is a set of cases with known answers: conservation laws, closed-form responses and published benchmarks. The EOSAT-1 simulator ships such a set in `sim/tests/test_simulator/test_aocs_dynamics.py`, and the first worked example uses it.

### Worked example 13.1 — Verifying the simulator's AOCS model against closed forms

**Inputs.** The simulator's AOCS model as configured (`aocs.yaml`): inertia diag (0.180, 0.150, 0.060) kg m² with small products; rod limit 1.6 A m²; the reduced orbit stub of the unit tests (circular, 450 km, 97.39°); test cases as in `test_aocs_dynamics.py`. The whole suite (44 tests) passes on the frozen configuration.

**Method.** For four tests, compute the closed-form value the test asserts, call the model exactly as the test does, and record the measured value instead of only a pass/fail. Where the test's tolerance is loose, add a tighter isolated check (`analysis/ch13_model_verification.py`).

**Result.** Table 13.2.

**Table 13.2** — Simulator AOCS model against closed forms.

| Test | Closed form | Expected | Measured | Test tolerance | What it proves |
|---|---|---|---|---|---|
| Free-body momentum conservation, $10^4$ s at $h = 0.5$ s | $\mathbf{H}_{ECI} = C^{T}(I\boldsymbol{\omega} + A\mathbf{h}_w)$ constant | drift 0 | relative drift $7.8\times10^{-11}$; energy drift $6.7\times10^{-12}$ | $10^{-6}$ | gyrostat equations and RK4 integrator (Chapter 3) |
| Constant torque $10^{-4}$ N m about X for 100 s | $\omega_x = \tau t / I_{xx}$ | 0.055556 rad s⁻¹ | 0.055556 rad s⁻¹ (error below $10^{-12}$) | 1 % | Euler's equations, inertia used correctly |
| Rod torque, 1.6 A m² along +X in 30 µT along +Z | $\boldsymbol{\tau} = \mathbf{m}\times\mathbf{B}$ | $4.8\times10^{-5}$ N m about −Y | $(0, -4.8\times10^{-5}, 0)$ N m | 1 % on magnitude | actuator model and sign |
| Gravity gradient at 45° off nadir, r = 6828.1 km | $\tfrac{3\mu}{r^3}(I_{xx}-I_{zz})\sin\theta\cos\theta$ | $2.2537\times10^{-7}$ N m | $2.2537\times10^{-7}$ N m (ratio 1.0000) with other torques zeroed | 0.3× to 5× of expected, other torques present | torque model (Chapter 4) |

*[Source: EOSAT1-SIM tests; computed in `analysis/ch13_model_verification.py`.]*

**Check.** The gravity-gradient case also equals the full-tensor vector form $\tfrac{3\mu}{r^3}\,\hat{\mathbf{n}}\times I\hat{\mathbf{n}}$ to rounding, because at 45° the product-of-inertia term $I_{xz}\cos 2\theta$ vanishes; this is an independent second route to the same number.

The table shows a well-behaved model, and it also shows the limits of the test suite as evidence. The gravity-gradient test accepts any total disturbance between 0.3 and 5 times the expected gravity-gradient term, with the aerodynamic, solar and dipole torques left on. The band was chosen so that the other torques cannot fail the test, and it achieves that, but it also means a factor-2 error in the gravity-gradient coefficient would pass: $2\times2.2537\times10^{-7} = 4.5\times10^{-7}$ N m lies well inside the band. The configuration comment of `aocs.yaml` contains exactly this error (finding B2 of EOSAT1_EXTENSIONS: the comment's $3\mu/r^3\,\Delta I$ omits the factor ½). The code is right, as the isolated check shows, but the test could not have told us.

**Design-review finding S4-DR-22 — the gravity-gradient unit test cannot detect a factor-2 error.** *Observation:* `test_gravity_gradient_at_45deg` accepts 0.3× to 5× of the expected term with other disturbances active. *Analysis:* an isolated evaluation (other terms zeroed) reproduces the closed form to a ratio of 1.0000, so the code is correct; but the test's band admits the factor-2 error class that the configuration comment contains. *Options:* (1) add an isolated check with a 1 % tolerance, as in `analysis/ch13_model_verification.py`; (2) keep the current test and record its purpose as an order-of-magnitude guard only; (3) correct the comment and do nothing to the test. *Recommendation:* option 1 plus correcting the comment, because a test that cannot fail on the known error class does not verify the model.

The same reasoning applies to any model-validation test. It should be designed against the errors it must catch: for every closed-form check, ask what wrong value would still pass, and whether a plausible mistake (a missing ½, a degree used as a radian, a transposed matrix) lands inside the band.

### 13.2.3 Monte Carlo and statistics

A single simulation run gives one sample of a random process: one draw of sensor noise, one initial condition, one set of parameter errors. A requirement stated at 3σ or at 99 % cannot be verified by one sample. Monte Carlo runs the same scenario many times with the random inputs drawn from their distributions and reports the distribution of the output.

The number of runs follows from what is to be claimed. Suppose the claim is that at least a fraction $p$ of all possible runs (the "content") meet the requirement, with confidence $C$. If $n$ independent runs all meet it, the probability of that happening when the true fraction is only $p$ is $p^n$. Setting $p^n = 1 - C$ gives the zero-failure sample size

$$
n = \left\lceil \frac{\ln(1 - C)}{\ln p} \right\rceil .
$$

For 95 % content at 95 % confidence this is 59 runs; for 99 % at 95 %, 299; for 99 % at 99 %, 459; for 99.73 % (the Gaussian 3σ fraction) at 95 %, 1109 (`analysis/ch13_numbers.py`). If one exceedance is allowed and the second-largest value is used as the bound, 99 %/95 % needs 473 runs. With zero failures in $n$ runs, the one-sided Clopper–Pearson 95 % upper bound on the probability of exceeding a limit is $1 - 0.05^{1/n}$, which for 299 runs is 0.00997, the same statement made the other way round.

The same order statistics turn a Monte Carlo into a requirement statement without assuming a distribution. With 299 runs, the largest value of a per-run statistic is a 99 %/95 % upper bound on that statistic: there is 95 % confidence that at least 99 % of runs would not exceed it. Fitting a Gaussian and quoting mean + 3σ is an alternative only when the output is shown to be Gaussian, and pointing-error magnitudes are not (a magnitude is bounded below by zero and skewed).

The three interpretations of ECSS-E-ST-60-10C (temporal, ensemble and mixed; Chapter 11) decide what the per-run statistic is. For a mixed interpretation of an absolute pointing error, the natural choice is the per-run maximum (or per-run 99th percentile) of the error over the observation window, and the ensemble statement is then made across runs [ECSS-E-ST-60-10C; ECSS-TRN-E60-CP].

### Worked example 13.2 — Monte Carlo of FINE_POINT pointing on the simulator

**Inputs.** The simulator AOCS model as configured; star tracker 1 on; 299 runs, each with its own random seed (sensor noise and gyro-bias draw), a random initial attitude offset (uniform axis, angle uniform in 0–10°) and a random initial body rate (each axis uniform in ±0.2 ° s⁻¹); NOMINAL for 1200 s, FINE_POINT commanded, 400 s to settle, then the true pointing error (`att_error`, the angle between true and reference attitude) sampled at 1 s for 300 s. Payload capture gate 0.05° (`activity_types.yaml`).

**Method.** `analysis/ch13_sim_fine_montecarlo.py` runs the campaign (22 min of computing). Per-run statistics: the mean and the maximum of the 300 samples. Requirement statement by zero-failure order statistics.

**Result.** FINE_POINT was accepted and held in all 299 runs. The per-run mean error has a median of 0.0100°. The per-run maximum has a median of 0.0191°, a 95th percentile of 0.0232° and a largest value of 0.0318°. No run exceeded the 0.05° gate. The verification statement is: with 95 % confidence, at least 99 % of FINE_POINT intervals of 300 s have a maximum true pointing error below 0.0318° (Figure 13.3).

**Check.** The configured closed-loop pointing σ for FINE_POINT is 0.007° (`aocs.yaml control.modes`), used by the simulator only on its fast-forward path; for three independent axes of σ = 0.007°, the error magnitude has a mean of $\sigma\sqrt{8/\pi} = 0.0112°$, close to the measured median per-run mean of 0.0100°. The simulator's own test (`test_fine_point_error_band_and_power`) requires a mean below 0.035° and a total below 0.05°, both satisfied with margin by every run.

![Figure 13.3](figures/out/fig_S4_13_3_mc.png)

**Figure 13.3** — Monte Carlo distribution of FINE_POINT true pointing error over 299 runs: per-run mean and maximum (left) and the empirical distribution of the per-run maximum (right). Data from `analysis/ch13_sim_fine_montecarlo.py`.

*[Source: EOSAT1-SIM; EOSAT1-CFG; statistics as derived above.]*

Two limits of this result belong in any report of it. First, the campaign varies seeds and initial conditions and holds the model parameters (inertia, wheel friction, tracker noise and misalignment) at their configured values. A design-verification campaign would also draw those from their uncertainty ranges (inertia ±10 %, tracker noise per datasheet tolerance, misalignment from the alignment measurement), and Problem 13.2 asks for that extension. Second, `att_error` is the true control error against the reference; it excludes the knowledge error, tracker misalignment and thermoelastic terms that the Chapter 11 budget adds to make the absolute pointing error. The Monte Carlo verifies one line of the budget, the closed-loop control error, and the budget carries the rest.

---

## 13.3 Open simulation tools

### 13.3.1 Basilisk

Basilisk is an open astrodynamics simulation framework from the AVS Laboratory at the University of Colorado and LASP, released under the ISC licence, with a C/C++ core and Python scripting [BASILISK; KENNEALLY-2020]. Its documentation describes flight-software algorithm modules for attitude control (among them `mrpFeedback`, `mrpPD`, `rateServoFullNonlinear` and the torque-rod modules `mtbMomentumManagement` and `mtbFeedforward`), attitude determination (`InertialUKF`, `sunlineEKF`, `CSSEst`) and sensor models (coarse sun sensor, IMU, magnetometer, star tracker) [BASILISK]. The momentum-management module biases wheel speeds and dumps momentum with rods through a gain in s⁻¹, and its documentation warns that convergence is not guaranteed with fewer than three orthonormal rods [BASILISK-MTB]. These modules make Basilisk a natural independent check of an AOCS design: the same spacecraft, sensors and laws built in a framework written by someone else.

### 13.3.2 42

42 is an open-source simulation of spacecraft attitude and orbit dynamics written by Eric Stoneking at NASA Goddard, which models multiple rigid and flexible bodies and is used for attitude control system analysis and design [STONEKING-42]. Its flexible-body capability is the property EOSAT-1's own simulator lacks (Chapter 3 §3.6 and the wing-mode check of Chapter 10), so 42 is the tool to reach for when the deployed-wing modes need to be in the loop.

### 13.3.3 The EOSAT-1 simulator's AOCS model

The model used throughout this book is `AOCSBasicModel` with `MEKF6` [EOSAT1-SIM]. Its scope and its gaps decide what it may be used to verify. In scope: rigid-body truth with wheel gyroscopic coupling, a pyramid of four wheels with pseudo-inverse allocation, null-space bias control, motor lag, coulomb and viscous friction and bearing degradation; three rods with clamping and per-rod failure; gravity-gradient, aerodynamic, solar and residual-dipole torques plus thrust misalignment; sensor models for two trackers with sun blinding, six sun-sensor heads, one magnetometer, three gyros with Gauss–Markov bias, temperature coefficient and saturation, and a GPS receiver; ten modes with guards; failure injection. Out of scope: a deployed-wing inertia (one tensor for all phases, EOSAT1_EXTENSIONS E1), structural flexibility, wheel imbalance and jitter, IGRF (a tilted dipole is used, and Chapter 4 found its sign reversed, S4-DR-03), a density that varies with solar activity, an aerodynamic centre of pressure off the flow axis (so the model carries no secular drag torque, S4-DR-04), and Earth-limb blinding of the trackers, which is a display constraint only (TOOLS.md). Two defects found by other chapters also limit what the model can verify until they are fixed: the filter's vector update rotates its corrections by 90° (Chapter 8, S4-DR-12), so tracker-less knowledge in eclipse is not evidence; and the PD law runs at $\sqrt2$ times the configured bandwidth (Chapter 10, S4-DR-16), so any result quoted against a configured gain must say which bandwidth it used.

A verification plan that uses the simulator states these limits next to each result. FINE_POINT jitter, for example, cannot be verified with this model, because the model has no wheel imbalance and no flexible modes; Chapter 11 handles jitter analytically for that reason.

### Worked example 13.3 — Independent cross-check of DETUMBLE

The plan for this book called for running the same detumble case in Basilisk. Basilisk is not installed in the environment used to prepare the book (the package on the Python package index under that name is unrelated), so the cross-check here uses a second independent route instead: a rigid-body model written separately from the simulator, sharing no code with it, which is the model of NUMBERS H6 extended to log its time history. Replacing it with a Basilisk scenario is a task for the C2O tool that will own these cases (`adcsbud`, tool T8 in `tools/TOOL_MAP.md`).

**Inputs.** Stowed inertia from `aocs.yaml`; B-dot gain $k = 5\times10^5$ A m² (T/s)⁻¹ and rod limit 1.6 A m² (`aocs.yaml magnetorquers`); initial rate 14 ° s⁻¹ (the separation tumble of the configuration's gain sweep) split equally over the body axes; exit when $|\boldsymbol\omega| < 0.5$ ° s⁻¹ for 30 s (`aocs.yaml control.transitions`); circular orbit at 513 km and 97.39°; tilted dipole with $B_0 = 3.12\times10^{-5}$ T. Independent model: RK4 at $h = 0.5$ s, ideal noise-free B-dot from the differenced body-frame field. Simulator: `AOCSBasicModel` in DETUMBLE, 1 s ticks, 50 nT magnetometer noise and its first-order filter on the differenced field.

**Method.** Run both from the same initial state and record $|\boldsymbol\omega|(t)$ and the exit time; then repeat for eight random initial rate directions of the same magnitude to measure the scenario spread (`analysis/ch13_cross_check_detumble.py`).

**Result.** For the equal-split case the independent model exits at 4086 s (0.72 orbit) and the simulator at 3439 s (0.61 orbit), 15.8 % earlier (Figure 13.4). Over the eight random directions the independent model takes 1440–4904 s (mean 3185 s) and the simulator 1295–3862 s (mean 2847 s); the ratio simulator/independent has a mean of 0.930 and a range of 0.773–1.172. The configuration's own sweep, at 450 km with a different start, recorded 4322 s.

**Check.** The two time histories lie on top of each other down to about 1 ° s⁻¹ (Figure 13.4), so the B-dot physics agree; the differences arise at the end. The scenario spread (a factor of 3.4 between the fastest and slowest direction) is much larger than the model-to-model difference, which sets the acceptance criterion: two models agree when their exit times for the same scenario differ by less than the spread that the scenario itself produces from small changes, and when their distributions over scenarios overlap. On that criterion the models agree, with one systematic difference that needs an explanation.

![Figure 13.4](figures/out/fig_S4_13_4_cross_check.png)

**Figure 13.4** — Detumble from 14 ° s⁻¹, EOSAT-1 simulator against an independently written rigid-body model. Dotted lines mark each model's exit; the simulator exits while its true rate is still above the 0.5 ° s⁻¹ guard. Data from `analysis/ch13_cross_check_detumble.py`.

The explanation is in the simulator's exit guard. `_check_auto_transitions` tests the published body rates (`rate_roll`, `rate_pitch`, `rate_yaw`), which are the gyro measurement corrected by the estimator's bias state. In DETUMBLE the estimator runs on the TRIAD path, whose sun and field vectors carry no information about gyro bias at the level that matters here, so the bias state wanders. In the equal-split run the published rate fell to 0.44 ° s⁻¹ while the true rate was 0.605 ° s⁻¹, and the mode changed. Over the eight directions, the true rate at the simulator's exit ranged from 0.446 to 0.835 ° s⁻¹. The two largest shortfalls of the simulator (−22.7 % and −21.6 %) are the runs in which the guard fired at true rates of 0.835 and 0.740 ° s⁻¹, and the two runs in which the simulator was slower than the independent model (+17.2 % and +5.3 %) are runs in which the guard fired with the true rate already below 0.5 ° s⁻¹ (0.467 and 0.459 ° s⁻¹).

**Design-review finding S4-DR-23 — the DETUMBLE exit guard reads a bias-corrected rate whose bias is not observable in DETUMBLE.** *Observation:* the guard fires on the estimator's bias-corrected rate; the bias state is unconstrained on the CSS-plus-magnetometer path. *Analysis:* in nine simulated detumbles the true rate at exit was 0.446–0.835 ° s⁻¹ against the 0.5 ° s⁻¹ threshold, up to 67 % above it; COARSE_SUN then starts from a higher rate than its design assumed. COARSE_SUN still acquired in these runs, so the consequence is a loss of margin. *Options:* (1) test the raw gyro rate magnitude, since the configured bias (2.8 × 10⁻⁵ ° s⁻¹) is four orders of magnitude below the threshold; (2) freeze the bias state while the estimator runs on the TRIAD path; (3) use a magnetometer-only rate proxy, $|\dot{\mathbf B}|/|\mathbf B|$, which bounds the rate perpendicular to the field and works when the gyros saturate (the configured 400 ° s⁻¹ range covers the 14 ° s⁻¹ separation case and would only saturate in a violent tumble); (4) accept and record the effective exit rate in the COARSE_SUN design case. *Recommendation:* option 2, with option 1 as the guard input, because it removes the cause without adding a sensor dependence; the S7 volume owns the software change.

*[Source: EOSAT1-SIM, `aocs_basic._check_auto_transitions`, `_tick_estimator`; computed in `analysis/ch13_cross_check_detumble.py`.]*

### Worked example 13.4 — Sub-step consistency and the limits of the fast-forward path

The simulator integrates at $h = 0.5$ s regardless of the engine's tick size, running the whole chain in inner passes of no more than 2 s when a harness hands it a larger step. A model with this property should give the same answer at any tick size, and `test_substep_consistency_dt1_vs_dt60` checks it.

**Inputs.** NOMINAL with tracker 1 on, 3600 s, reduced orbit stub; once with 1 s ticks and once with 60 s ticks.

**Method.** Compare the final true attitudes and the final pointing errors (`analysis/ch13_model_verification.py`).

**Result.** The final pointing errors are 0.0949° (1 s ticks) and 0.0972° (60 s ticks), and the two final attitudes differ by 0.0188°. The test's limits are 0.12° and 0.2° on the errors and 0.5° on the difference.

**Check.** The difference is of the order of the steady pointing error itself, as expected when the two runs draw the same random numbers in a different order (the inner passes are 2 s long in the second run, so sensor samples fall at different times).

Above an engine speed of 60 times real time the simulator bypasses the fast loop altogether (SECULAR path, `aocs.yaml integration.secular_above_speed`; telemetry 0x02C6 reads 1 and event 0x020D is raised). On that path the attitude is placed on the reference plus a random draw from the mode's configured pointing σ, the slow states (wheel momentum, gyro bias, covariance) integrate over the step, and DETUMBLE becomes a closed-form exponential decay of the rate with a 150 s time constant (`aocs_basic._tick_secular`). From 14 ° s⁻¹ that decay reaches 0.5 ° s⁻¹ in 500 s, whereas the full model takes 3439–4322 s (ratio 6.9–8.6), and the linear-phase time constant derived in Chapter 9, $I/(\eta k B^2)$, is 601 s at 30 µT.

**Design-review finding S4-DR-24 — results from the simulator's fast-forward path are not verification evidence.** *Observation:* on the SECULAR path pointing errors are drawn from the configured σ and DETUMBLE decays with a 150 s constant. *Analysis:* the pointing statistics on that path reproduce the configuration by construction, so they cannot verify it, and the detumble is 6.9–8.6 times faster than the full model. *Options:* (1) exclude SECULAR runs from every verification campaign and check 0x02C6 = 0 in the analysis scripts; (2) set the secular detumble constant from the linear-phase value (about 600 s) so that training runs at high speed stay plausible; (3) both. *Recommendation:* option 3; option 1 is a rule for analysts, option 2 a fidelity improvement for training. The honest flagging the simulator already does (telemetry 0x02C6 and event 0x020D) is what makes option 1 enforceable.

*[Source: EOSAT1-SIM; `analysis/ch13_numbers.py`; NUMBERS H6 for the 601 s time constant.]*

### Worked example 13.5 — A scripted disposal burn

Chapter 4 predicted from the momentum budget that a disposal burn as configured cannot be completed: the 5 mm thrust-line offset delivers 350 mN m s per 5.72 m s⁻¹ burn, 4.78 times the wheels' capacity about Y, so the wheels would saturate after 44.5 s of a 212 s burn (finding S4-DR-05). It asked for a scripted simulator run to confirm how the model itself behaves. This example is that run.

**Inputs.** Thrust-misalignment torque about body Y as the propulsion model publishes it (telemetry 0x0B17, $F d$): 1.65 mN m at the beginning-of-life thrust of 0.33 N and 0.70 mN m at the end-of-life 0.14 N, with $d$ = 5 mm (`prop.yaml`), held for 212 s [ASSUMPTION: constant thrust during the burn]; start from settled NOMINAL, and once from FINE_POINT, with the 1200 rpm wheel bias; inertia about Y 0.150 kg m².

**Method.** Set 0x0B17 in the stand-alone model and record the first wheel saturation, the time the attitude error passes the 2° propulsion abort threshold, the peak body rate and the modes (`analysis/ch13_sim_burn.py`). Compare with the authority of the PD law of `_pd_torque`, whose proportional error is saturated at $\theta_{max} = \omega_{cap}\zeta/\omega_n$ with the 0.5 ° s⁻¹ acquisition rate cap.

**Result.** No wheel reached its speed limit in any case. In NOMINAL at beginning-of-life thrust the attitude error passed 2° after 3 s, the body rate rose until the 2 ° s⁻¹ emergency check sent the AOCS to DETUMBLE at 5 s, and the rate peaked at 32.23 ° s⁻¹ with the torque still applied; at end-of-life thrust the error passed 2° after 4 s and DETUMBLE followed at 11 s; from FINE_POINT the sequence was the same as in NOMINAL. The saturated proportional error is 8.75° in NOMINAL and 4.69° in FINE_POINT, so the largest proportional torque the law can command about Y is 73.3 µN m and 157.1 µN m; the beginning-of-life burn torque is 23 and 11 times these.

**Check.** An uncontrolled body accelerates at $\tau/I_{yy}$ = 0.630 ° s⁻² and reaches 2 ° s⁻¹ in 3.2 s, matching the observed time to the emergency transition within one tick.

The run confirms Chapter 4's conclusion that the configured burn cannot be completed, and it shows that the model fails earlier and for a different reason than the momentum budget predicts. The wheels never fill: the control law cannot ask for the torque, because the rate-cap saturation that protects large-angle acquisitions (Chapter 10) also limits the proportional torque to a few percent of the burn disturbance. The momentum limit of S4-DR-05 would apply only after this authority limit is removed.

**Design-review finding S4-DR-25 — the attitude control law cannot hold a burn attitude.** *Status (4 December 2026):* the run above used the former 0.33 N module. With the iodine thruster now in `prop.yaml` the misalignment torque is 4.0 µN m, 5.5 % of the 73.3 µN m NOMINAL authority, so the law should hold the arc attitude; the finding stays open until Worked Example 13.5 is rerun on the current configuration (**to rerun**; the results below are from the former module). *Observation:* with the configured thrust offset, NOMINAL and FINE_POINT lose the attitude within 3–4 s of ignition and the emergency check commands DETUMBLE. *Analysis:* the saturated PD law commands at most 73.3 µN m (NOMINAL) or 157.1 µN m (FINE_POINT) about Y against 1.65 mN m; even the 0.7 mm offset recommended by S4-DR-05 gives 0.23 mN m, three times the NOMINAL authority. *Options:* (1) a burn-hold mode with feed-forward of the predicted misalignment torque (thrust estimate 0x0B09 times the calibrated offset) and an unsaturated proportional term; (2) raise the error saturation only while the thruster fires; (3) both, combined with S4-DR-05's alignment requirement and pre-biased wheels for the momentum. *Recommendation:* option 3; the feed-forward removes the authority limit, and the alignment and pre-bias address the momentum limit that then governs. S5 owns the burn plan and S7 the mode.

*[Source: EOSAT1-SIM `aocs_basic._pd_torque`, `prop_basic` (0x0B17); EOSAT1-CFG `prop.yaml`; Chapter 4 §4.6.1.]*

---

## 13.4 The AOCS verification matrix

The verification matrix brings Chapters 13 and 14 together. Each AOCS requirement receives a verification method from ECSS-E-ST-10-02C (test T, analysis A, review of design R, inspection I), a level (unit, subsystem, spacecraft, in orbit), the evidence that closes it and the stage at which it closes [ECSS-E-ST-10-02C-R1]. For an AOCS, many requirements carry two entries: an analysis on the ground, supported by tests that measured the model's parameters, and a test in orbit that confirms it. Table 13.3 shows a set of rows for EOSAT-1, built on the proposed requirement set E2 `[EXTENSION]` and on configured values.

**Table 13.3** — Rows of the EOSAT-1 AOCS verification matrix.

| Requirement | Method and level | Ground evidence | In-orbit confirmation |
|---|---|---|---|
| APE ≤ 0.10° (3σ, mixed), FINE_POINT | A (spacecraft) + T (in orbit) | Chapter 11 budget; control-error line from the Monte Carlo of WE13.2 (99 %/95 % bound 0.0318°) | `aocs.att_error` and image geolocation after COM-005 and COM-012 |
| AKE ≤ 0.05° (3σ), NOMINAL | A + T (in orbit) | MEKF steady-state analysis (Chapter 8); knowledge line of the Chapter 11 budget, dominated by alignment biases (S4-DR-19) | `aocs.knowledge_err_3sig` (0x02A7) after COM-003; in-flight alignment calibration (Chapter 15) |
| RPE ≤ 6.7″ over 8.4 s (under revision: S4-DR-01, S4-DR-18) | A + T (spacecraft, partial) | Jitter analysis (Chapter 11, simulator 99.73 % RPE 21–22″, not met as written); wheel microvibration measured at the payload mount (Chapter 14) | band-to-band registration in calibration images (P1) |
| Rate at capture ≤ 0.005 ° s⁻¹ | A + T (in orbit) | closed-loop simulation | payload capture gate statistics |
| DETUMBLE exits and hands to COARSE_SUN | T (spacecraft, cage) + A | cage B-dot test at 2 ° s⁻¹ (Chapter 14); simulation from 14 ° s⁻¹ (WE13.3) | LEOP-005 |
| Mode transitions as specified | T (spacecraft, functional) | mode truth table flown on the ground (Chapter 14) | COM-005 |
| Single-wheel failure handled, FINE on three wheels | T (functional, injection) + A | ground injection; simulator test `test_fine_permitted_with_three_wheels` | CTG-007 only if a wheel fails |
| Polarity of every sensor and actuator | T (unit, spacecraft) | polarity chain (Chapter 14, Table 14.1) | magnetorquer sign check (Chapter 15) |
| Residual dipole ≤ configured 0.0112 A m² | T (spacecraft) | dipole measurement (Chapter 14) | momentum accumulation trend |
| AOCS software timing within the cycle | T (PIL) | worst-case execution time on the OBC | processor-load telemetry |
| Wheel momentum envelope ≥ 59.9 mN m s per axis | A + I | envelope analysis (Chapter 6); wheel datasheet and bench torque test | not separately confirmed |

*[Source: EOSAT1_EXTENSIONS E2; EOSAT1-CFG; Chapters 6, 8, 11, 14, 15.]*

A matrix like this stays honest if it follows two rules. Every "A" row names the model and the evidence that validates it (§13.2.2), because an analysis on an unvalidated model closes nothing. And every row with an in-orbit confirmation names the card or telemetry that will provide it, so that commissioning (Chapter 15) can be planned from the matrix rather than discovered during it.

---

## Summary

AOCS flight software runs a fixed chain (sensors, determination, guidance, control, actuation) inside a mode manager and FDIR, and its order and rates are part of its specification; EOSAT-1's simulator runs it once per second with two 0.5 s control sub-steps, a sample rate 157 times the fastest loop bandwidth. Verification climbs from model to software to processor to hardware in the loop, and no rung makes the environment real. A simulator's AOCS model must be validated against closed forms before its outputs count; EOSAT-1's passes every closed-form check exactly, but its gravity-gradient test band would pass a factor-2 error (S4-DR-22). A Monte Carlo statement needs 299 zero-failure runs for 99 % content at 95 % confidence; 299 FINE_POINT runs gave a 99 %/95 % bound of 0.0318° on the per-run maximum control error, with no run near the 0.05° gate. An independent detumble model agrees with the simulator to within the scenario spread, and the comparison exposed an exit guard that fires at true rates up to 0.835 ° s⁻¹ (S4-DR-23). The simulator's fast-forward path reproduces its configuration by construction and cannot be used as evidence (S4-DR-24). A scripted disposal burn loses the attitude within 3–4 s because the saturated control law commands at most 73.3 µN m against a 1.65 mN m misalignment torque (S4-DR-25). The verification matrix records, for each requirement, the ground analysis, the tests that validated its models, and the in-orbit confirmation that commissioning will provide.

---

## Problems

**13.1 Runs for a statement.** How many zero-failure Monte Carlo runs support a 99 %/95 % statement? How many if one exceedance is allowed? How many for 95 %/95 %?

**13.2 Verification-matrix rows.** Write five verification-matrix rows for the E2 requirement set, including the evidence and the in-orbit confirmation for each, and extend the FINE_POINT Monte Carlo of WE13.2 to draw the inertia (±10 %) and tracker NEA from their tolerances. Which parameter would you expect to move the 99 %/95 % bound most, and why?

**13.3 What PIL reveals.** Name three defects that processor-in-the-loop testing would reveal and software-in-the-loop testing could not, and say how each would appear in telemetry.

**13.4 Validating the field model for B-dot.** The simulator uses a tilted dipole. State a criterion under which the dipole is adequate for verifying detumble time, and the evidence that would show it is met (Chapter 4 compares the dipole with IGRF).

**13.5 Timing budget.** The AOCS chain runs at 2 Hz on an 80 MHz LEON3-class OBC [EOSAT1_SERIES_BASELINE]. With 60 000 cycles for the MEKF propagation and tracker update, 20 000 for reference, control and allocation, 40 000 for sensor input and checks and 15 000 for mode logic and FDIR, what is the execution time per cycle and the processor load? What would you add before trusting the number?

**13.6 The fast-forward path.** Explain why a pointing statistic computed while 0x02C6 reads 1 cannot verify the FINE_POINT requirement, and compute the time the SECULAR path takes to detumble from 14 ° s⁻¹ to 0.5 ° s⁻¹.

**13.7 Zero-failure bound.** In 299 runs no run exceeds the 0.05° gate. What is the 95 % upper confidence bound on the probability that a run exceeds it?

**13.8 Guard input.** For S4-DR-23, compare the raw gyro rate and the magnetometer rate proxy $|\dot{\mathbf B}|/|\mathbf B|$ as guard inputs: which component of the body rate does each measure, and which fails when the gyros saturate?

### Answers

**13.1** 299; 473 with one exceedance (second-largest as the bound); 59 for 95 %/95 %.

**13.2** Rows as in Table 13.3. Tracker NEA and misalignment act on knowledge and so on APE but little on the control error `att_error`; inertia changes the PD loop's gains relative to the plant (the gains are computed from the configured inertia), so a ±10 % inertia error moves the closed-loop damping and is the parameter most likely to move the control-error bound.

**13.3** For example: the chain overruns its 0.5 s cycle in the worst case (control commands late, periodic pointing errors or missed telemetry packets); single-precision rounding in the quaternion normalisation or covariance update (slow covariance asymmetry, filter divergence after hours); task-scheduling jitter between the tracker read and the control output (a phase-margin loss visible as lightly damped oscillation in `att_error`).

**13.4** One criterion: the detumble time computed with the dipole and with IGRF along the same orbits differs by less than the scenario spread of WE13.3 (a factor of 3.4 between directions), and the field magnitude error stays within the range over which the rod saturation boundary does not move much; the evidence is the Chapter 4 dipole-against-IGRF statistics plus a detumble run with each.

**13.5** 135 000 cycles, 1.688 ms per 500 ms cycle, 0.34 % of the processor; the cycle counts are assumptions until measured by PIL, and worst-case execution time, interrupt load, input–output waits and cache effects must be added.

**13.6** On that path the attitude is the reference plus a random draw from the configured σ, so the statistic returns the configuration that set it; 500 s.

**13.7** 0.00997 (just under 1 %).

**13.8** The raw gyro measures all three components of the body rate (plus a bias of order 10⁻⁵ ° s⁻¹) and fails at saturation (400 ° s⁻¹ configured); the magnetometer proxy measures only the component of rate perpendicular to the field and is blind to rotation about it, but needs no gyro.

---

## References

[BASILISK] AVS Lab and LASP, Basilisk astrodynamics simulation framework, documentation 2.4.0. · [BASILISK-MTB] Basilisk, `mtbMomentumManagement` module documentation. · [ECSS-E-HB-60A] ECSS, Control engineering handbook, 2010. · [ECSS-E-ST-10-02C-R1] ECSS, Verification. · [ECSS-E-ST-40C] ECSS, Software general requirements. · [ECSS-E-ST-60-10C] ECSS, Control performance, 2008. · [ECSS-E-ST-60-30C] ECSS, Satellite AOCS requirements, 2013. · [ECSS-TRN-E60-CP] ECSS training, Control performance (with PEET), 2021. · [KENNEALLY-2020] Kenneally, P. W., Piggott, S. and Schaub, H., Basilisk: a flexible, scalable and modular astrodynamics simulation framework, *Journal of Aerospace Information Systems*, 2020. · [NASA-SEH-2016] NASA Systems Engineering Handbook, SP-2016-6105 Rev 2. · [STONEKING-42] Stoneking, E., 42: simulation for spacecraft attitude control system analysis and design, source repository. · [EOSAT1-CFG], [EOSAT1-SIM], [EOSAT1_SERIES_BASELINE] as listed in SOURCES.md and `books/kit/`.

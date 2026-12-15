# Chapter 11 — Pointing and stability budgets

> **Recommended background.** Chapter 1 (EOSAT-1's proposed pointing requirements, extension E2), Chapter 5 (star-tracker and gyro error terms), Chapter 8 (the steady-state MEKF), Chapter 10 (the closed loop). The open sources are ECSS-E-ST-60-10C, *Control performance* [ECSS-E-ST-60-10C], its guidelines handbook ECSS-E-HB-60-10A [ECSS-E-HB-60-10A], and the ESA *Pointing Error Engineering Handbook*, ESSB-HB-E-003 [ESSB-HB-E-003].

A pointing requirement is a statement about a random process. "The imager shall point within 0.10° of the target" is incomplete until it says which error is meant (instantaneous, averaged over an exposure, or the change within an exposure), with what confidence, over which population of times and spacecraft, and in which frame. A pointing budget is the analysis that shows a design meets such a statement: it lists every source of error, says how each behaves in time, carries each to the payload line of sight, combines them by rules matched to their behaviour, and compares the result with the requirement. A budget that adds numbers without saying how each behaves in time can be wrong by a factor of two in either direction.

This chapter defines the error indices of ECSS-E-ST-60-10C and the statistical interpretations that make a requirement testable, follows the budget method of ESSB-HB-E-003, and builds EOSAT-1's knowledge, pointing and stability budgets for its FINE_POINT imaging mode. The budgets are computed in `analysis/ch11_budget_eosat1.py`. The tool planned for this work (`tools/pointing_budget`, TOOLS.md T2; T8 `adcsbud` in the series tool map) does not exist yet, so the script implements the steps directly. A second, independent route checks the result: the EOSAT-1 simulator's FINE_POINT run of Chapter 10 provides a time history of the true pointing error from which the same indices are measured. The two routes agree on the absolute errors and disagree sharply on short-term stability, and the disagreement is the main engineering result of the chapter.

## Learning objectives

By the end of this chapter you will be able to:

1. Define the ECSS-E-ST-60-10C performance and knowledge indices and their time windows.
2. Choose and justify a statistical interpretation: temporal, ensemble or mixed.
3. Build a pointing budget by the ESSB-HB-E-003 steps, classifying each error source by its time behaviour.
4. Propagate jitter to the line of sight and set a relative pointing requirement from a payload need.
5. Update a budget with flight data.

---

## 11.1 The indices of ECSS-E-ST-60-10C

ECSS-E-ST-60-10C names a set of error indices so that a requirement can say precisely which error it limits [ECSS-E-ST-60-10C]. The performance indices describe where the controlled axis actually points relative to where it should; the knowledge indices describe how well the spacecraft knows where it points. For an error signal $e(t)$ along one axis and a time window of length $\Delta t$:

- **Absolute performance error (APE)** is the instantaneous error, $e(t)$ itself. An APE requirement limits how far the line of sight can be from its target at any moment.
- **Mean performance error (MPE)** is the mean of the error over a window, $\bar e_{\Delta t}(t)=\frac{1}{\Delta t}\int_{t-\Delta t/2}^{t+\Delta t/2}e\,dt$. It limits the bias of an exposure.
- **Relative performance error (RPE)** is the difference between the instantaneous error and its window mean, $e(t)-\bar e_{\Delta t}(t)$. It limits how much the line of sight moves within an exposure, which is what blurs or misregisters an image.
- The **performance drift error (PDE)** and **performance reproducibility error (PRE)** compare window means at different times: the drift between two windows within an observation, and the repeatability between observations.
- The **absolute knowledge error (AKE)** and its mean and relative forms apply the same definitions to the difference between the estimated and the true attitude.

The ECSS training material for the standard summarises the central identity, APE = MPE + RPE, which holds sample by sample from the definitions [ECSS-TRN-E60-CP]. Figure 11.1 shows the three performance indices read off a simulated EOSAT-1 FINE_POINT error history.

![Figure 11.1](figures/out/fig_S4_11_1_indices.png)

**Figure 11.1** — APE, MPE and RPE on a simulated error history of EOSAT-1 in FINE_POINT (rotation about body X, 1 s samples). The shaded window is 9 samples (8 s), close to the 8.4 s scene time.

*[Source: simulator run of `analysis/ch10_sim_loop.py`, indices computed in `analysis/ch11_budget_eosat1.py`.]*

The window is part of the requirement. For a pushbroom imager the natural window is the time over which the image must hold together. EOSAT-1's commanded strip is 2048 lines at 244 lines per second, 8.4 s (`payload.yaml`); that is the window extension E2 uses for its RPE `[EXTENSION E2]`. A single line takes 1/244 s, and Chapter 1 showed that smear within one line at the capture rate gate is 0.0055 pixel (NUMBERS.md H8). The RPE over the whole scene is the index that matters, because the four spectral bands of the imager view a ground point at slightly different times and must register to each other.

The frame matters as much as the window. EOSAT-1's line of sight is body −Z. Rotations about body X and Y move the line of sight; a rotation about Z rotates the image about its centre and moves points at the edge of the swath. The budget therefore has three columns: X and Y, which displace the line of sight, and Z, which is converted to a displacement at the swath edge.

## 11.2 Statistical interpretations and confidence levels

A requirement such as "APE ≤ 0.10° at 99.73 %" can be read in more than one way. ECSS-E-ST-60-10C distinguishes three statistical interpretations, and its training material sets them out side by side [ECSS-E-ST-60-10C; ECSS-TRN-E60-CP]:

- **Temporal.** For one spacecraft over the stated time, the error must lie inside the bound for the stated fraction of the time, which is the statistic an operator can read from telemetry.
- **Ensemble.** At the worst time, the error must lie inside the bound for the stated fraction of a population: of spacecraft built to the design, or of analysis cases spanning the uncertain parameters; a manufacturer can guarantee this statistic before the spacecraft exists.
- **Mixed.** The fraction applies to the joint population of times and realisations.

![Figure 11.2](figures/out/fig_S4_11_2_interpretations.png)

**Figure 11.2** — Temporal and ensemble interpretations, illustrated on synthetic error histories (each a random bias, an orbit-periodic term and noise). The temporal statistic follows one history; the ensemble statistic takes all histories at one time.

The interpretation decides how a bias is treated. A misalignment is fixed for a given spacecraft but unknown before launch. In a temporal reading it is a constant, the same at every instant, and enters the bound at its actual value; in an ensemble reading it is a random variable across spacecraft and enters at its 99.73 % value. A sinusoidal thermoelastic error of amplitude $A$ has a temporal standard deviation $A/\sqrt2$, but it never exceeds $A$; a budget that converts it to "3σ" as $3A/\sqrt2=2.12A$ overstates it. Problem 3 works this case for EOSAT-1.

EOSAT-1's proposed requirement set uses the mixed interpretation at 3σ (99.73 %) `[EXTENSION E2]`, which suits a single spacecraft whose biases are unknown at design time and whose noise is seen over many images. The budget below accordingly treats biases as random variables with a stated 1σ value, periodic terms by their temporal standard deviation, and noise by its steady-state standard deviation, and combines them by root sum of squares (RSS). Section 11.5 compares this with a worst-case sum.

## 11.3 The budget method of ESSB-HB-E-003

The ESA Pointing Error Engineering Handbook organises a pointing analysis into a sequence of analysis steps, from identifying the error sources, through characterising each by its time behaviour and transferring it to the requirement frame, to combining the contributions and checking the result against each requirement [ESSB-HB-E-003]. PEET, a software framework built for ESA by Astos Solutions and Airbus Defence and Space, implements ECSS-E-ST-60-10C and the handbook [ESA-PEET-2017]. For large flexible spacecraft, Courie, Sanfedino and Alazard describe PELIB, an open extension that adds worst-case analysis with parametric uncertainty [COURIE-2021]. The EOSAT-1 budget follows the same steps by hand.

### 11.3.1 Error sources and their classes

Each source is assigned to a class by its time behaviour over the windows of interest. The classes used here are bias (constant over the observation, random across realisations), periodic (orbit-periodic or harmonic, here with a period of one orbit), and random (noise with a correlation time short compared with the window, or a slowly varying random process treated by its standard deviation). The class decides how a source contributes to each index: a bias contributes fully to APE and MPE and not at all to RPE; noise with a correlation time much shorter than the window contributes to APE and RPE and averages out of MPE; an orbit-periodic term is nearly constant over an 8.4 s window and so behaves like a bias for RPE.

The sources for EOSAT-1's line of sight in FINE_POINT are listed in Table 11.1 with their basis. Four come straight from the configuration [EOSAT1-CFG]: the star tracker's noise-equivalent angle (6″ cross-boresight and 40″ about the boresight, 1σ), its low-frequency error (3″ 1σ per axis with a correlation time of about one orbit), its mounting misalignment (15″), and the gyro's angle random walk (0.001 ° s⁻¹ᐟ²). Four are assumptions that this chapter states and records in `analysis/EXTENSIONS_ch11.md`:

- **X11-1** The alignment of the imager's line of sight to the star tracker is known to 15″ (1σ per axis) from ground measurement before any in-flight calibration, the same figure as the configured tracker mounting misalignment.
- **X11-2** Thermoelastic distortion between the tracker and the imager is orbit-periodic with an amplitude of 5″ per axis; volume S2, *Spacecraft Thermal Control*, owns the thermal input.
- **X11-3** GPS position error is 5 m × PDOP per axis as the simulator models it, with PDOP = 2.
- **X11-4** The time tags of image lines and attitude samples agree to 1 ms.

### 11.3.2 Transfer to the line of sight

Most sources are already angles in body axes, and the transfer to the line of sight is a projection. The estimator noise, the orbit knowledge and the rotation about the line of sight need more thought.

*Estimator noise.* The controller and the image geolocation both work from the MEKF estimate. The relevant noise is the steady-state estimation error, which depends on the tracker noise, the gyro noise and the filter gain. A single-axis model of EOSAT-1's MEKF with exactly its noise settings (`aocs_estimator.MEKF6`: angle random walk in the propagation, tracker noise divided by the number of fixes averaged per tick, and a bias-floor term added to the measurement noise) was iterated to steady state at the 1 s tick. In FINE_POINT, with four fixes per tick, the filter's own standard deviation is 7.08″ about X and Y and 9.20″ about Z. The filter inflates its measurement noise with the low-frequency and misalignment terms (15.3″ RSS) to keep its covariance consistent with the actual error; the actual noise-driven estimation error, computed with the filter's steady gain (0.206) and only the white tracker noise and angle random walk as inputs, is 4.81″ about X and Y and 8.24″ about Z. The bias and low-frequency terms pass through the filter unchanged, because a constant error in the measurement is indistinguishable from a constant error in the attitude, and they are budgeted as separate lines. The filter's own 3σ total over all three axes is 0.0113° in FINE and 0.0133° in NOMINAL; the manual reports that the flight system typically achieves about 0.015° 3σ on the same quantity (`manual/02_aocs.md` §7, telemetry 0x02A7) [EOSAT1-CFG].

*Orbit knowledge.* Geolocation needs the spacecraft position as well as the attitude. A position error $\delta r$ displaces the computed ground point by about $\delta r$; expressed as an equivalent angle at 513 km, a 10 m error (5 m × PDOP 2) is 4.02″.

*Rotation about the line of sight.* The Z-axis error rotates the image. Its 1σ value, from the estimator (8.24″), the low-frequency error, the misalignment and the imager alignment, is 23.0″. At the swath edge, 137 km from the centre for the 274 km swath that `payload.yaml`'s optics give at 513 km, the 3σ rotation displaces the image by 46 m, 1.37 ground sample distances.

### 11.3.3 Combination and margins

With all sources in one class system, the combination for each index is an RSS of the 1σ contributions of the sources that affect it, multiplied by three for the 99.73 % bound under the mixed interpretation. Margins are stated as the fraction of the requirement left unused.

**Worked example 11.1 — Knowledge budget (AKE) in FINE_POINT.**

*Inputs.* Table 11.1.

*Method.* RSS of the per-axis 1σ contributions for an axis that moves the line of sight (X or Y); 3σ; then the radial value combining the two axes (`analysis/ch11_budget_eosat1.py`).

*Result.* The RSS is 22.60″ (1σ) per axis, 67.8″ = 0.0188° (3σ) per axis, and 0.0266° radially, against the AKE requirement of 0.05° `[EXTENSION E2]` and the manual's knowledge budget of 0.05° 3σ. The margin is 47 % on the radial value. Two bias lines, the tracker misalignment and the imager alignment, contribute 88 % of the variance. If an in-flight calibration against ground control points reduces both to a 3″ residual, the per-axis AKE falls to 26.6″ = 0.0074° (3σ).

*Sanity check.* The estimator's own reported 3σ (0.0113° over three axes) is far below the budget because the filter knows nothing of the imager alignment and cannot see a constant misalignment; the budget adds what the filter cannot observe. The volume D1 method for a concept-level budget, an RSS of the sensor terms, gives the same structure (D1 §10.4) [D1].

**Table 11.1** — EOSAT-1 knowledge and pointing budget per line-of-sight axis (X or Y), FINE_POINT, 1σ.

| Source | Class | 1σ (arcsec) | Basis |
|---|---|---|---|
| Estimator noise (tracker NEA + gyro ARW) | random | 4.81 | MEKF6 model, NEA 6″ at 4 Hz, ARW 0.001 ° s⁻¹ᐟ² |
| Tracker low-frequency error | periodic (orbit) | 3.00 | `aocs.yaml lf_bias_arcsec` |
| Tracker mounting misalignment | bias | 15.00 | `aocs.yaml misalign_arcsec` |
| Imager-to-tracker alignment knowledge | bias | 15.00 | X11-1 [ASSUMPTION] |
| Thermoelastic, tracker to imager | periodic (orbit) | 3.54 | X11-2, 5″ amplitude [ASSUMPTION] |
| Orbit knowledge (GPS) | random | 4.02 | X11-3, 10 m at 513 km |
| Time-tag mismatch | bias | 0.23 | X11-4, 1 ms × 0.0632 ° s⁻¹ |
| **AKE, RSS** | | **22.60** | 3σ per axis 0.0188°, radial 0.0266° |
| Control error (FINE) | random | 17.8 | `pointing_sigma_deg` 0.007° total, per axis |
| **APE, RSS** | | **28.8** | 3σ per axis 0.0240°, radial 0.0339° |

*[Source: `analysis/ch11_budget_eosat1.py`; inputs from EOSAT1-CFG and the assumptions listed.]*

**Worked example 11.2 — Pointing budget (APE) in FINE_POINT.**

*Inputs.* The AKE of Worked example 11.1; the configured FINE closed-loop error of 0.007° 1σ (`control.modes.FINE_POINT.pointing_sigma_deg`), taken as a total over two axes and so 17.8″ per axis.

*Method.* RSS of AKE and control error per axis; 3σ; radial.

*Result.* APE is 28.8″ (1σ) per axis, 0.0240° (3σ) per axis and 0.0339° radially, against 0.10° `[EXTENSION E2]`, a margin of 66 %.

*Sanity check.* The simulator's FINE_POINT run of Chapter 10 measures the true error directly. Over 894 s of FINE, the error about X and Y had standard deviations of 17.3″ and 17.7″, matching the configured control error, and mean offsets of −13.9″ and 5.2″, of the size of the configured ST1 misalignment vector. The 99.73rd percentile of the radial error was 59.6″ = 0.0166°. The simulator contains the estimator, the tracker noise, low-frequency error and misalignment, and the control loop, but not the imager alignment, the thermoelastic term, GPS error or time tags. Keeping only the lines the simulator models, the budget gives 23.97″ (1σ) per axis and 0.0283° radially at 3σ, above the measured 0.0166°. The components agree (the measured standard deviation matches the control line and the measured mean matches the misalignment), and the budget is conservative because it treats the misalignment as a 15″ random draw on each axis, where the simulated spacecraft carries one fixed vector, and because the measured value is a temporal statistic of one run (Problem 7). The same run on three wheels gave 72.1″ at the 99.73rd percentile.

![Figure 11.3](figures/out/fig_S4_11_3_budget.png)

**Figure 11.3** — EOSAT-1 APE budget per line-of-sight axis in FINE_POINT, drawn as variance contributions. The two alignment biases and the control error dominate; the estimator noise and the orbit-periodic terms are small.

---

## 11.4 Jitter and stability

### 11.4.1 Wheel disturbances and structural amplification

A reaction wheel with a mass imbalance applies a force and a torque to the structure at its spin frequency. A static imbalance $U_s$ (kg m) is an offset of the rotor's centre of mass from the spin axis; it produces a rotating force $U_s\Omega^2$, which acts on the body through the lever arm $r$ between the wheel and the centre of mass. A dynamic imbalance $U_d$ (kg m²) is a tilt of the rotor's principal axis; it produces a rotating torque $U_d\Omega^2$. EOSAT-1's wheels spin at 1200 rpm in NOMINAL, so the disturbance is at 20 Hz.

At 20 Hz the attitude loop, with a bandwidth near 0.02 Hz, has no authority, and if the structure is rigid at that frequency the body responds as a free inertia: $I\ddot\theta=U_d\Omega^2\cos\Omega t$ gives an amplitude

$$\theta = \frac{U_d\Omega^2}{I\Omega^2} = \frac{U_d}{I}$$

independent of the wheel speed. The static imbalance gives $\theta=U_s r/I$ in the same way. Figure 11.4 shows the closed-loop transfer from dynamic imbalance to attitude for the FINE loop: it rises with the square of frequency below the bandwidth, where the loop suppresses the disturbance, and settles at $1/I$ above it.

![Figure 11.4](figures/out/fig_S4_11_4_jitter.png)

**Figure 11.4** — Attitude response per unit dynamic imbalance, rigid EOSAT-1 with the FINE loop about Y, against wheel speed expressed as frequency. Above the loop bandwidth the response is $1/I$ whatever the speed. Marked: the 1 Hz minimum for the deployed-wing mode (S1 extension E-07), the 200 rpm desaturation target, the 1200 rpm bias and the 5500 rpm limit.

*[Source: gains from `analysis/ch10_loop_design.py`; rigid-body model.]*

The rigid-body result is the floor. A structural mode near the disturbance frequency amplifies the response by up to its quality factor. Volume S1 proposes that the deployed wing's first mode be at least 1 Hz (extension E-07). The wheels pass through 1 Hz at 60 rpm on every zero crossing, and the 200 rpm desaturation target puts the wheels at 3.33 Hz for the duration of a dump. The 1200 rpm bias keeps NOMINAL and FINE well above the wing's first mode, but higher wing modes and panel modes near 20 Hz need S1's modal analysis before the jitter line can be closed.

EOSAT-1's configuration models wheel torque, friction and motor lag but no imbalance, and no public datasheet value for the imbalance of a 30 mN m s wheel was confirmed on this pass (EOSAT1_EXTENSIONS E6). The budget therefore states the jitter line as an allocation, a requirement placed on the wheel. Allocating 2″ of the 6.7″ RPE to wheel jitter at 20 Hz, the rigid-body formulas give the largest acceptable imbalances about the line-of-sight axes (inertia 0.150 kg m² about Y):

$$U_d \le \theta I = 1.45\times10^{-6}\ \mathrm{kg\,m^2} = 1454\ \mathrm{g\,mm^2}$$

$$U_s \le \frac{\theta I}{r} = 2.91\times10^{-5}\ \mathrm{kg\,m} = 29\ \mathrm{g\,mm}$$

with a wheel-to-centre-of-mass lever arm of 0.05 m [ASSUMPTION X11-5]. These are numbers to put in the wheel procurement specification, to be divided by the amplification of any structural mode within the wheel speed range.

### 11.4.2 Smear and registration for a pushbroom imager

**Worked example 11.3 — RPE over the 8.4 s scene.**

*Inputs.* RPE requirement 6.7″ (half the 13.43″ IFOV) over 8.4 s, 3σ `[EXTENSION E2]`; FINE deadband 0.005° with a relative-rate condition of 0.002 ° s⁻¹ (`attitude_error_deadband_deg`, `_pd_torque`); worst-case RSS disturbance 0.648 µN m and aerodynamic torque 0.229 µN m (NUMBERS.md H3); inertia 0.150 kg m²; estimator noise through the loop 3.09″ (Chapter 10); simulator FINE run.

*Method.* (1) Analytic: inside the deadband the controller applies no torque and the body drifts under the disturbance; compute the drift over the window. (2) Simulator: for every 9-sample (8 s) window of the 1 s FINE error history, the largest departure from the window mean about X and Y; its 99.73rd percentile (`analysis/ch11_budget_eosat1.py`).

*Result.* Under the worst-case torque the body accelerates at $4.32\times10^{-6}$ rad s⁻², leaves the 18″ deadband 6.4 s after starting from rest, and would drift 31.4″ in 8.4 s; under the aerodynamic torque alone, 11.1″. The deadband allows a free drift through up to 36″ peak to peak before the controller acts. In the simulator the RPE over 8 s windows averaged 6.8″ and 7.0″ about X and Y, and its 99.73rd percentile was 22.2″ and 21.0″, three times the 6.7″ requirement. On three wheels the 99.73rd percentile was 24.0″ and 16.9″.

*Sanity check.* The simulator's 99.73 % RPE (about 21″) lies between the estimator-noise jitter (about 9″ at 3σ) and the deadband width, as a drift limited by the deadband would. The two analyses use different methods and both say the requirement is not met. The simulator samples at 1 s, so it cannot show 20 Hz jitter, which would add to these figures.

The capture gate offers no protection. The payload admits a capture when the rate is below 0.005 ° s⁻¹ (`activity_types.yaml`), which is 18″ s⁻¹; a body moving at the gate rate for 8.4 s moves 151″, 23 times the RPE requirement. A rate consistent with the RPE would be 6.7″/8.4 s = 0.80″ s⁻¹. The gate is a reasonable test for smear within a line (0.0055 pixel, NUMBERS.md H8) and for a pointing that has settled, and it is not a test for registration over a scene.

> **Design-review finding S4-DR-18 — FINE_POINT short-term stability against the proposed RPE.** *Observation.* The proposed RPE requirement of 6.7″ over 8.4 s (3σ) is not met in the simulator, which gives 21 to 22″ at the 99.73rd percentile in FINE_POINT. The FINE control deadband of 0.005° (18″) is wider than the RPE requirement and lets the body drift freely under the disturbance torque; the capture rate gate of 0.005 ° s⁻¹ would admit 151″ of motion in a scene. *Options.* (a) Reduce the FINE deadband to about 2″ and accept more wheel activity, then re-measure the RPE and the wheel speed statistics. (b) Tighten the capture rate gate to about 0.8″ s⁻¹ (0.0002 ° s⁻¹) so the payload refuses scenes that cannot register. (c) Relax the RPE requirement if volume P1, *Optical Payloads*, shows that its band-to-band registration can be corrected in ground processing from the attitude history, in which case a relative knowledge requirement replaces the relative performance requirement. *Analysis.* Worked example 11.3; `analysis/ch11_budget_eosat1.py`. *Recommendation.* (a) with (b) for the baseline; (c) to be decided with P1, which owns the registration need.

## 11.5 Worst-case versus statistical budgets

An RSS combination assumes the sources are independent and that their joint distribution is close to Gaussian. When a few biases dominate, as here, the assumption is weak: two 15″ biases of unknown sign do not have a Gaussian sum, and with only two of them the 99.73 % value of the sum is closer to their linear sum than to the RSS. A worst-case budget adds the bounds linearly, and is the conservative choice when the sources are few and of fixed but unknown sign, when the requirement protects safety rather than performance, or when the budget will be used to set allocations for suppliers who will each design to their own bound.

For EOSAT-1, adding the 3σ value of every line of Table 11.1 linearly gives 0.0528° per axis against the RSS 0.0240°. The worst case still meets the 0.10° APE, but it would not meet a tighter requirement that the RSS budget satisfies. PELIB's approach, which treats the uncertain parameters of a flexible spacecraft as bounded sets and computes a guaranteed worst case, is the rigorous version of this choice for structures where modal parameters are uncertain [COURIE-2021]. A budget report should state which combination it used and why; ECSS-E-ST-60-10C requires the statistical interpretation to be stated with the requirement [ECSS-E-ST-60-10C].

## 11.6 The EOSAT-1 pointing budget

Table 11.2 collects the results for FINE_POINT against the proposed requirements of extension E2.

**Table 11.2** — EOSAT-1 FINE_POINT budget summary (3σ, mixed interpretation).

| Index | Requirement (E2) | Budget | Simulator | Status |
|---|---|---|---|---|
| AKE, line of sight | 0.05° | 0.0188° per axis, 0.0266° radial | not separable from APE in the run | met, 47 % margin (radial) |
| APE, line of sight | 0.10° | 0.0240° per axis, 0.0339° radial | 0.0166° radial (99.73 %); budget for the same terms 0.0283° | met, 66 % margin (radial) |
| Rotation about the line of sight | — | 46 m at the swath edge (1.37 GSD) | — | for P1 to judge |
| RPE, 8.4 s | 6.7″ | deadband-limited, up to 36″ peak to peak | 21–22″ (99.73 %) | **not met**, S4-DR-18 |
| Wheel jitter at 20 Hz | allocation 2″ | $U_d$ ≤ 1454 g mm², $U_s$ ≤ 29 g mm | not modelled | requirement on the wheel |

*[Source: `analysis/ch11_budget_eosat1.py`.]*

The knowledge budget depends almost entirely on two alignments that must be calibrated in flight; without that calibration the line-of-sight knowledge is 0.0266° radially, and with it 0.0074° per axis. The commissioning plan therefore needs an alignment calibration against ground control points, a task for payload commissioning (Chapter 15). A second point concerns the simulator, which applies every tracker's noise with its weak (40″) axis along body Z, whichever tracker is selected. That is correct for ST1, whose boresight is +Z, but ST2 is canted 45° towards +Y, so its weak axis projects onto body Y and Z equally. With ST2 alone the raw body-Y noise would be 28.6″ instead of 6″, and after the filter 7.02″ instead of 4.81″. Chapter 12 shows that ST2 is the tracker EOSAT-1 should use around orbit noon if the datasheet's 45° sun exclusion applies; the budget for that case must use the larger figure.

> **Design-review finding S4-DR-19 — Alignment calibration and the ST2 noise model.** *Observation.* (1) The tracker mounting misalignment and the imager alignment knowledge contribute 88 % of the AKE variance; the AKE meets 0.05° only with 47 % margin before calibration. (2) The simulator's star-tracker measurement model applies the 40″ about-boresight noise to body Z for both trackers; for ST2 (boresight 45° towards +Y) the weak axis should project onto body Y and Z, raising body-Y noise from 6″ to 28.6″ before filtering. *Options.* (a) Make an in-flight line-of-sight alignment calibration a commissioning requirement and budget its residual (3″ assumed here). (b) Rotate the noise into each tracker's own frame in the measurement model. *Recommendation.* Both.

### Updating the budget with flight data

A budget written before launch is a prediction. After commissioning, each line can be replaced by a measurement. Leung and co-authors describe how Planet calibrated and monitored the attitude systems of a constellation of about 190 Doves automatically, trending estimator residuals and calibration parameters across the fleet [LEUNG-2018]. For a single spacecraft such as EOSAT-1 the update uses three telemetry sources. The estimator's knowledge figure (0x02A7) tracks the filter's own covariance and so measures the random part of the knowledge error; its typical value of 0.015° in the manual is consistent with the 0.0113 to 0.0133° predicted here. Star-tracker innovations show whether the tracker noise and low-frequency error are as specified. And geolocation residuals against ground control points measure the alignment biases directly, which is the only way to see the two lines that dominate the budget. After the update, the temporal interpretation becomes available: for the one spacecraft that flies, the biases are now known numbers rather than random variables.

## Summary

A pointing requirement must name its index, window, confidence and statistical interpretation, and a budget must classify each source by its time behaviour before combining. EOSAT-1's FINE_POINT budget meets the proposed knowledge requirement (0.0266° radial against 0.05°, 3σ) and pointing requirement (0.0339° against 0.10°), and the simulator's measured absolute error agrees with the budget once the ground-only terms are removed. The knowledge is dominated by two alignment biases that an in-flight calibration must reduce. The proposed relative pointing requirement of 6.7″ over the 8.4 s scene is not met: the 0.005° control deadband allows the body to drift through up to 36″, the simulator shows 21 to 22″ at 99.73 %, and the capture rate gate is 23 times too loose to protect registration. Wheel jitter, which the simulator does not model, is carried as an allocation on the wheel's imbalance.

## Problems

**11.1** Classify each of these EOSAT-1 error sources as bias, periodic or random over an 8.4 s window and over an orbit: tracker NEA, tracker low-frequency error, tracker misalignment, imager alignment, thermoelastic distortion, gyro ARW after the filter, GPS position error, time-tag offset, FINE control error, deadband drift.

**11.2** Recompute the estimator line of Worked example 11.1 for ST2 alone, whose 40″ weak axis projects equally onto body Y and Z.

**11.3** The thermoelastic error is a 5″ sinusoid at orbit period. Give its temporal standard deviation and the "3σ" a naive budget would assign, and say which value the APE bound should use under a temporal interpretation.

**11.4** Volume P1 asks for band-to-band registration to 0.25 pixel. What RPE requirement follows?

**11.5** The imager alignment knowledge is 30″ instead of 15″. Recompute the AKE and APE (3σ per axis) and the APE margin to 0.10°.

**11.6** Add the 3σ values of the lines of Table 11.1 linearly and compare with the RSS. When would you use the linear sum?

**11.7** Remove the imager alignment, thermoelastic, GPS and time-tag lines from Table 11.1 and recompute the radial 3σ APE. Explain why the simulator's measured 0.0166° is lower.

**11.8** Halve the wheel-jitter allocation to 1″. What dynamic and static imbalances may the wheel have?

**11.9** A catalogue star tracker is published at 30″ across the boresight (3σ), coarser than the 20″ figure of the export-control entry discussed in Chapter 6 §6.6.3. Take its 1σ noise as 10″, scale the estimator line of Table 11.1 in proportion to the noise as an upper bound, and leave every other line unchanged. Does the AKE still meet 0.05°? Which lines would you revisit before relying on the answer?

### Answers

**11.1** Over 8.4 s: NEA random; low-frequency error periodic, effectively bias; misalignment bias; imager alignment bias; thermoelastic periodic, effectively bias; ARW after the filter random; GPS random, slowly varying (bias within a scene); time tag bias; control error random; deadband drift random with a correlation time of seconds. Over an orbit the low-frequency and thermoelastic terms become periodic and the GPS error random.

**11.2** Raw body-Y NEA 28.6″; after the MEKF 7.02″ instead of 4.81″.

**11.3** σ = 3.54″; naive 3σ = 10.61″, more than twice the 5″ the sinusoid can ever reach; under a temporal interpretation the bound should use the amplitude, 5″.

**11.4** 3.36″ over the scene.

**11.5** AKE 0.0287° per axis (0.0188° before), APE 0.0323° per axis; margin 68 % per axis.

**11.6** Linear sum 0.0528° per axis against RSS 0.0240°. Use the linear sum when a few bias terms of unknown sign dominate, when the requirement protects safety, or when allocating to suppliers.

**11.7** The remaining lines (4.81, 3.00, 15.00 and 17.8″) have an RSS of 23.97″ per axis; radial 3σ = 0.0283°. The simulator's 0.0166° is lower because its misalignment is one fixed vector (about 15″ about X and smaller about Y) rather than a 15″ 1σ random draw on each axis, and its 99.73rd percentile over one run is a temporal statistic of one realisation.

**11.8** $U_d$ ≤ 727 g mm², $U_s$ ≤ 14.5 g mm.

**11.9** Estimator line 4.81 × 10/6 = 8.02″; RSS 23.50″ (1σ); 0.0196° per axis and 0.0277° radially (3σ), a margin of 45 % against 0.05°, down from 47 %. The alignment lines dominate, so the coarser tracker costs little. Revisit the low-frequency error and the mounting misalignment, which were set for the anchor tracker, the about-boresight noise (200″, 3σ, for this unit against 40″, 1σ) wherever ST2's weak axis projects onto the line of sight, and the estimator line itself by rerunning the filter.

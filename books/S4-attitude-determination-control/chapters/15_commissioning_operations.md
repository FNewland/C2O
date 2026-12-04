# Chapter 15 — Commissioning and operating the AOCS

The AOCS engineer's work does not end at launch. The first weeks in orbit are the only time the subsystem can be tested in the environment it was designed for, and the analyses that closed the verification matrix of Chapter 13 are confirmed or corrected then. After commissioning, the AOCS becomes the subsystem whose trends tell the operations team most about the spacecraft's health: wheel currents, momentum growth, knowledge error and the frequency of desaturations each carry a design assumption that the orbit is now testing. This chapter takes EOSAT-1's AOCS from the end of LEOP to routine operations. It orders the commissioning steps by dependency, shows how sensors are calibrated in flight and what each calibration actually buys, sets up the trending that catches slow degradation, and connects the anomaly cards of the operations volume back to the design reasoning behind them. O1, *Spacecraft Mission Operations*, prints the cards and describes how an operations team flies them; this chapter explains why they are built as they are and what the AOCS engineer should take from their results.

## Learning objectives

By the end of this chapter you will be able to:

1. Order AOCS commissioning steps by dependency and state each step's GO criterion.
2. Calibrate sensors in flight (magnetometer, gyro bias, tracker alignment), predict the residual each calibration leaves, and verify the result.
3. Monitor and trend AOCS health (wheel current and friction, knowledge 3σ, momentum and desaturation interval) and choose detection rules.
4. Respond to AOCS anomalies with the O1 cards and feed the results back into the design and the budgets.

---

## 15.1 From LEOP to nominal: the AOCS sequence

### 15.1.1 The state at the end of LEOP

LEOP leaves EOSAT-1 in a deliberately minimal attitude state. The AOCS suite is powered (LEOP-007), the magnetometer and rods are on, B-dot has damped the separation tumble, and the spacecraft has handed itself automatically from DETUMBLE to COARSE_SUN once the rates stayed below 0.5 ° s⁻¹ for 30 s (LEOP-005). In COARSE_SUN it points its +X face at the Sun on the rods alone, using the magnetic sun-acquisition law of Chapter 9 (`aocs.yaml magnetorquers.coarse_sun_mag`). The wheels are disabled, the star trackers and gyros are off, and the automatic promotion out of COARSE_SUN cannot occur, because it requires a tracking star tracker. LEOP-005 calls this hold the LEOP parking state, and it is a safe one: power-positive, independent of the wheels, the trackers and the gyros, and stable for as long as the magnetometer works.

Commissioning has to bring every remaining unit into the loop, one at a time, in an order in which each step is judged by units already verified. ECSS-E-ST-70-11C sets requirements on the operability of such sequences, for example that each mode and transition be observable and commandable from the ground [ECSS-E-ST-70-11C], and O1 Chapter 15 gives the general method of ordering commissioning by dependency [O1].

### 15.1.2 Dependencies and the card chain

Four dependencies fix the AOCS order. Wheels need a working power and thermal environment, so the EPS and TCS cards come first. A gyro bias calibration needs a quiet vehicle (body rate within 0.10 ° s⁻¹ of the reference, `aocs.yaml sensors.gyro.calibration.max_rate_dps`) and a star tracker in the estimator. Fine pointing needs calibrated gyros, a tracker, at least three wheels and a converged filter (the seven legs of the fine-ready mask, 0x02C5). The declaration of nominal operations needs every unit verified, because it arms the phase-gated FDIR rules.

The second dependency is where EOSAT-1's history is instructive. Until October 2026 the gyro calibration card (COM-003) flew before the wheels were enabled (COM-004), in the wheels-off COARSE_SUN hold, on the reasoning that calibration needs a tracker and low rates but not wheels. When flown on the simulator, the rod-only hold hunted at 0.1–0.4 ° s⁻¹ and never met the 0.10 ° s⁻¹ gate, so the author's ruling Q16 of 30 October 2026 swapped the two cards: COM-004 enables the wheels and commands NOMINAL, and COM-003 calibrates the gyros in that wheel-controlled NOMINAL. The physics of the gate did not change; what changed was the recognition that the wheels, and only the wheels, hold the vehicle steady enough to reach it.

### Worked example 15.1 — EOSAT-1's AOCS commissioning order

**Inputs.** The `NEXT:` pointers of the LEOP and commissioning cards (`procedures/leop/*.md`, `procedures/commissioning/*.md`); each card's entry state; the twelve-step sequence of manual §8 (`manual/02_aocs.md`).

**Method.** `analysis/ch15_commissioning_order.py` reads the pointers and builds the chain, checks that every dependency edge implied by the entry states runs forward along it, maps each manual step to the card that performs it, and searches the configuration for statements that predate ruling Q16.

**Result.** The chain is LEOP-001 → LEOP-002 → LEOP-004 → LEOP-007 → LEOP-005 → LEOP-006 → LEOP-003 → COM-001 → COM-002 → COM-004 → COM-003 → COM-005 → COM-006 … COM-012 → COM-011 → COM-013, and no dependency edge is violated (Figure 15.1). Ten of the twelve manual steps map to a card. Two do not: step 2, magnetometer calibration, and step 8, magnetorquer sign check. Because the manual lists its steps in the old order, twelve pairs of manual steps are performed by cards in the opposite order (star camera commissioning, gyro calibration and determination validation, steps 4 to 6, now follow actuator power-on and wheel spin-up, steps 7 and 9). Three statements in the configuration still describe the pre-Q16 order: manual §7 note 2 ("lets COM-003 calibrate before COM-004"), the `aocs.yaml` calibration comment ("COM-003 flies a sun-pointing hold"), and the purpose of LEOP-005 (the hold lasts "until commissioning brings the trackers up (COM-003)", whereas COM-004 now commands NOMINAL first).

**Check.** The order is a valid topological order of the dependency graph, which is the property that matters; the mismatches lie in the documents around the cards.

![Figure 15.1](figures/out/fig_S4_15_1_commissioning.png)

**Figure 15.1** — EOSAT-1 AOCS commissioning dependency graph from suite power-on to the NOMINAL declaration, with the GO criterion of each card; read row 1 then row 2.

*[Source: EOSAT1-CFG, procedure files and `procedure_index.yaml`; manual §7–§8; `analysis/ch15_commissioning_order.py`.]*

**Design-review finding S4-DR-26 — commissioning documents disagree with the card order set by ruling Q16.** *Observation:* manual §7 note 2, the `aocs.yaml` gyro-calibration comment and the LEOP-005 purpose text describe gyro calibration before wheel enable; manual §8 lists the twelve steps in the pre-Q16 order. *Analysis:* the cards are correct and self-consistent (WE15.1), but an engineer planning from the manual would schedule COM-003 in a hold where its gate cannot be met. *Options:* (1) reorder manual §8 to the card chain and correct the three statements; (2) replace manual §8 with a pointer to the card chain, so that one source holds the order. *Recommendation:* option 2, because the order has already changed once and a duplicated sequence will drift again.

**Design-review finding S4-DR-27 — no card performs the magnetometer calibration or the magnetorquer sign check that manual §8 requires.** *Observation:* COM-003 states that there is no on-board magnetometer calibration and calibrates nothing on the magnetometer; COM-013 says the magnetorquer sign check belongs to COM-004, but COM-004 exercises the rods only through the desaturation of its Step 8, judged by wheel speeds "trending toward 0". *Analysis:* a desaturation that converges does show that the rod signs are consistent with the dump law, but it cannot isolate a single reversed rod, and the magnetometer's bias is left unestimated although the coarse determination path (TRIAD) and B-dot both use it. §15.2.1 and WE15.3 show that both checks can be done in orbit cheaply. *Options:* (1) add a ground-processed magnetometer calibration from a few orbits of telemetry (§15.2.1) and a per-rod sign check in NOMINAL (§15.2.4) to COM-004; (2) remove the two steps from manual §8 and accept the implicit check. *Recommendation:* option 1; each check takes under an orbit and needs no new on-board function.

---

## 15.2 In-flight calibration

### 15.2.1 Magnetometer

The magnetometer is EOSAT-1's single-string sensor (manual §2.1.1): B-dot, the magnetic sun law, the desaturation law and the coarse TRIAD all depend on it. Its errors are the bias, scale factor and misalignment of Chapter 5, plus the spacecraft's own field at the boom tip, which the residual-dipole measurement of Chapter 14 bounds. On the ground these are calibrated in a Helmholtz cage; in orbit the spacecraft's own field changes as units are switched, and thermal gradients shift the bias.

Because the magnetometer measures the field vector in the body frame, and the field magnitude does not depend on attitude, a calibration that needs no attitude knowledge is available: compare the measured magnitude $|\mathbf{B}_m|$ with the model magnitude $|\mathbf{B}_{ref}|$ at the GPS position over many samples, and solve for the bias $\mathbf{b}$ and scale terms that minimise

$$
J(\mathbf{b}) = \sum_k \left( |\mathbf{B}_{m,k} - \mathbf{b}|^2 - |\mathbf{B}_{ref,k}|^2 \right)^2 .
$$

Chapter 5 derives this scalar-checking estimator and works it on simulated data (Worked example 5.1): with an injected bias of (300, −200, 150) nT, one orbit of nadir data leaves the cross-track (body Y) component uncertain by 65 nT, because the field of a near-polar orbit lies close to the orbit plane, while one day of nadir data, or one orbit with attitude variety, brings every component to a few nanotesla. The calibration arc is therefore a day of routine housekeeping. Hong describes an in-flight calibration of the PHOENIX CubeSat's magnetometer against IGRF with temperature terms added to the model, which is the natural extension once a few orbits of data across the thermal cycle are available [HONG-2018]. The calibration is done on the ground from housekeeping (`aocs.mag_x/y/z`, 0x020B–0x020D, with GPS position from SID 12), so it needs no on-board function, and the result can be applied on board as a parameter update if the software provides one or carried in the ground's determination checks if it does not. The reference field model matters here: the simulator uses a tilted dipole, and Chapter 4 shows its error against IGRF along the EOSAT-1 orbit; a flight calibration uses IGRF-14 or WMM2025 [NOAA-IGRF14; CHULLIAT-2025].

### 15.2.2 Gyro bias

COM-003 calibrates the gyro bias on board. The function (`AOCS_GYRO_CALIBRATION`, S8 function 13) averages the filter's bias state over an arc, 300 s by default with the first 30 s discarded, and loads the average into a compensation table on the gyro measurement path; the filter's bias state is then reset, because the measurement it sees from the next tick is compensated (`aocs_basic._tick_gyro_calibration`). The design question for the AOCS engineer is what residual this leaves, and that question has two parts: how well the filter sees the bias at all, and what averaging its estimate over the arc adds.

The first part follows from the filter's steady state. A single-axis model of the tracker-aided filter at the NOMINAL tracker rate of 1 Hz has attitude error $\theta$ driven by the gyro's angle random walk $\sigma_v$ and by the bias $b$, which is a first-order Gauss–Markov process with steady-state σ $\sigma_b$ and correlation time $\tau_c$:

$$
\theta_{k+1} = \theta_k + \Delta t\, b_k + w_{\theta},\qquad \mathrm{var}(w_\theta) = \sigma_v^2\,\Delta t ,
$$

$$
b_{k+1} = e^{-\Delta t/\tau_c}\, b_k + w_b,\qquad \mathrm{var}(w_b) = \sigma_b^2\left(1 - e^{-2\Delta t/\tau_c}\right),
$$

with a tracker measurement of noise $\sigma_n$ on $\theta$ each second. Iterating the Kalman covariance recursion to steady state gives the bias uncertainty the filter achieves, and the eigenvalues of the closed-loop error dynamics give the time constant of its slowest error mode, which is the correlation time of the bias error.

### Worked example 15.2 — What the COM-003 calibration leaves behind

**Inputs.** ARW 0.001 ° s⁻¹ᐟ², bias steady-state σ $2.8\times10^{-5}$ ° s⁻¹, correlation time 1800 s (`aocs.yaml sensors.gyro`); tracker NEA 6″ cross-boresight and 40″ about the boresight (`aocs.yaml sensors.star_tracker`); tracker rate 1 Hz in NOMINAL; arc 300 s with 30 s settle (`gyro.calibration`). Simulator cases: (A) healthy unit; (B) a hardware offset of 0.01 ° s⁻¹ injected on each axis [ASSUMPTION: a representative turn-on or thermal offset, larger than the Gauss–Markov bias by a factor of 357 and twice COM-003's 0.005 ° s⁻¹ residual limit]; (C) the same offset with no calibration. After each case the tracker is switched off and the estimate coasts on the gyros alone for 600 s in eclipse (sun sensors dark), with and without the filter's bias state reset first, as a reboot or safe-mode re-initialisation would.

**Method.** Riccati iteration and a 400-run Monte Carlo of the same filter (`analysis/ch15_bias_observability.py`); simulator runs (`analysis/ch15_gyro_cal.py`).

**Result.** The filter's steady-state bias σ is $2.3\times10^{-5}$ ° s⁻¹ (0.083 ° h⁻¹) for either tracker axis, barely below the prior $2.8\times10^{-5}$ ° s⁻¹, and the slowest error mode has a time constant of 921 s. Because the 270 s averaging window is about a third of that time constant, averaging does not reduce the error: the Monte Carlo gives $2.2\times10^{-5}$ ° s⁻¹ for the arc-averaged estimate against $2.3\times10^{-5}$ ° s⁻¹ for the instantaneous one. In the simulator, case A loaded a compensation of magnitude $8.8\times10^{-5}$ ° s⁻¹ (three axes) and left a residual of $8.2\times10^{-5}$ ° s⁻¹ against $2.3\times10^{-5}$ ° s⁻¹ before; the residual is 61 times inside COM-003's 0.005 ° s⁻¹ limit. In case B the calibration estimated the 0.01 ° s⁻¹ offset to within +0.06 %, −0.57 % and +1.01 % on the three axes and left a residual of $1.1\times10^{-4}$ ° s⁻¹ (Figure 15.2). In the 600 s eclipse coast with the bias state reset, the calibrated spacecraft drifted 0.042°; the uncalibrated one drifted 10.15°, close to the $|\mathbf{b}|\,t = 10.39°$ of an uncompensated 0.0173 ° s⁻¹ bias. Without the reset, the two drifted 0.035° and 0.078°, because the filter had already learnt the offset while the tracker was in the loop.

**Check.** The Riccati and Monte Carlo values agree to 1 %, and Chapter 8 (Worked example 8.1) finds the same steady-state bias knowledge, 0.0831 ° h⁻¹, for the full three-axis `MEKF6` with the tracker's low-frequency and misalignment terms included, which confirms that the gyro model, more than the tracker noise, limits the bias estimate. The uncalibrated coast reproduces the simulator's own test (`test_without_the_calibration_the_same_coast_walks_away`), which asserts more than 20° for a 0.05 ° s⁻¹ offset, and scales correctly: 10.15° for 0.0173 ° s⁻¹ is 98 % of $|\mathbf{b}|t$, the remainder coming from the bias σ the filter retains and the coast geometry.

![Figure 15.2](figures/out/fig_S4_15_2_gyro_cal.png)

**Figure 15.2** — The COM-003 gyro calibration arc on the simulator with 0.01 ° s⁻¹ injected on each axis: filter bias estimate (top) and calibration progress (bottom). The filter has already converged when the arc starts; at the end the average is loaded and the bias state reset. Data from `analysis/ch15_gyro_cal.py`.

*[Source: EOSAT1-CFG; EOSAT1-SIM; ECSS-E-ST-60-21C for the terms.]*

The worked example shows what the calibration is for. On a healthy unit it can do no better than the filter, because the bias is a slowly wandering process that the filter tracks to about its own σ; the loaded table then carries the filter's error of the moment, which the next calibration will partly undo. On a unit with a real offset (a turn-on step, a temperature shift, a degradation), the calibration moves that offset out of the filter and into a fixed table, and its value appears the next time the filter loses its bias knowledge: after a reboot, a safe-mode entry or an estimator reset (`AOCS_EST_RESET`, function 91), followed by a tracker outage. In that case the difference is 0.042° against 10.15° in ten minutes, and the second number trips the 5° attitude-error FDIR rule. COM-003's own note says the same: the operational value of the calibration is only visible when the tracker is not available.

The arc length follows. Since the filter's error correlation time is 921 s, an arc shorter than that cannot average the filter error down; it only needs to be long enough for the filter to converge on a new offset, which for a large offset takes tens of seconds (Figure 15.2). A longer arc helps only when its length exceeds the correlation time several times, and then by the factor $\sqrt{2\tau_e/T}$ with $\tau_e = 921$ s (Problem 15.2).

### 15.2.3 Tracker alignment and the budget update

Each tracker's mounting misalignment (15″ per head in `aocs.yaml`) is measured on the ground and enters the knowledge budget of Chapter 11. In orbit two things change it: launch loads shift the mounts, and the thermoelastic distortion of Chapter 11 varies around the orbit. With two trackers, the relative alignment can be calibrated in flight from simultaneous quaternions: the rotation from ST1's frame to ST2's, computed from their outputs, should equal the ground-measured relative alignment, and its mean over many fixes estimates the change.

The accuracy of that estimate has two parts. The white noise of each head (6″ cross-boresight and 40″ about the boresight) averages down as $1/\sqrt{N}$ over $N$ simultaneous fixes: with ST2 canted 45° towards +Y, the relative-alignment noise is 1.1″, 3.8″ and 6.3″ about body X, Y and Z from one minute of 1 Hz fixes and 0.14″, 0.49″ and 0.82″ from an hour (`analysis/ch15_inflight_checks.py`). The low-frequency error (3″ 1σ per axis per head, correlated over about an orbit) averages only over independent orbits: 4.2″ per axis from one orbit, 2.1″ from four and 1.1″ from sixteen. The calibration is therefore limited by the thermoelastic term and needs several orbits of data spread across the season. It gives the relative alignment only; the alignment of either tracker to the imager boresight needs ground control points in images, which P1, *Optical Payloads*, owns. That absolute calibration matters most: Chapter 11 found that the two uncalibrated alignment biases carry 88 % of the variance of the knowledge budget (finding S4-DR-19).

When the in-orbit values are in, the Chapter 11 budget is rerun with them: measured knowledge 3σ from `aocs.knowledge_err_3sig` (0x02A7) replaces the analytic line, the measured relative alignment replaces the ground value, and the APE and AKE margins are reported against E2 `[EXTENSION]`. The manual states that the flight system typically achieves about 0.015° 3σ against the 0.05° budget (manual §7 note 4); commissioning is where "typically" becomes a measured distribution.

### 15.2.4 Magnetorquer sign check in orbit

A rod sign check in orbit can be done without leaving NOMINAL. With the wheels holding attitude, a single rod commanded to a known dipole for a known time produces a torque $\mathbf{m}\times\mathbf{B}$ that the wheels absorb, so the wheel-cluster momentum changes by $-\mathbf{m}\times\mathbf{B}\,T$ and each wheel by its share through the allocation pseudo-inverse. For a 1.6 A m² rod perpendicular to a 30 µT field, a 60 s pulse changes the cluster momentum by 2.88 mN m s, which appears as ±216 rpm on each of the four wheels with a sign pattern unique to each rod: (+, +, −, −) for the X rod with the field along +Z, (−, +, +, −) for the Y rod in the same field, (−, −, +, +) for the Z rod with the field along +X (`analysis/ch15_inflight_checks.py`). Against wheel speeds held near their 1200 rpm bias, a 216 rpm step is unmistakable, and the ground predicts the expected pattern from the field model and the GPS position. The prediction must use IGRF or WMM: Chapter 4 found that the simulator's tilted dipole has the opposite sign to the real field (finding S4-DR-03), so a sign-check procedure validated only on the simulator would carry an inverted expected pattern into flight. This is the in-orbit counterpart of the cage test of Chapter 14 and the check that S4-DR-27 proposes to add to COM-004.

---

## 15.3 Routine operations: momentum, trending and planning

### 15.3.1 Momentum management

In routine operations momentum management is a planning activity. The disturbance budget of Chapter 4 bounds the secular accumulation at 3.67 mN m s per orbit in the worst case, with 1.30 mN m s per orbit from the aerodynamic torque when its centre of pressure is offset across the flow, the one term that is secular in nadir pointing (the simulator puts the offset along the flow, so its model carries no secular drag torque and accumulates 0.58 mN m s per orbit from the solar and dipole terms; finding S4-DR-04), so the body momentum reaches 70 % of the smallest envelope axis (41.9 mN m s of 59.9 mN m s) in no fewer than 11.4 orbits (NUMBERS H4). The simulator's trigger is stricter than that body-envelope figure: it watches the most-loaded wheel, and with the 1200 rpm bias and pseudo-inverse allocation it fires at 18.9 mN m s of body momentum in the worst direction, which the worst-case accumulation reaches in 5.1 orbits; the secular aerodynamic term alone reaches it in 14.5 orbits (Chapter 6, Worked example 6.1 and finding S4-DR-09). The planner books one dump per day (`activity_types.yaml momentum_desaturation`), which matches the aerodynamic case and would need up to three autonomous dumps a day in the worst case. A dump takes 25 to 48 minutes for a 20 mN m s loading (Chapter 9) and the planner books 1800 s with a 3600 s ceiling; it must not overlap imaging, which the AOCS enforces by refusing a dump in FINE_POINT and by the automatic desaturation inhibit while the payload is imaging (`aocs.desat_inhibit`, 0x029A).

Three documents disagree with these values, and an AOCS engineer reviewing the operations products should catch them. NOM-007, the momentum-management card, says that desaturation is routinely performed once per orbit, eleven times more often than the analysis requires. COM-004 Step 8 says a dump takes 5–10 minutes, the figure the configuration itself corrected in 2026-08 (finding B4 of EOSAT1_EXTENSIONS concerns the same error in manual §6.1). And the planner books the dump at 30 W, whereas the AOCS suite power in DESAT mode is 6 W (`aocs.yaml control.modes`).

**Design-review finding S4-DR-28 — momentum-management values in the operations products disagree with the analysis.** *Observation:* NOM-007 (one dump per orbit), COM-004 Step 8 (5–10 min) and the planner's 30 W for a dump disagree with the 5.1- to 14.5-orbit interval of the analysis, the measured 25–48 min and the configured 6 W DESAT suite power. *Analysis:* even against the strict per-wheel trigger (5.1 orbits worst case), a dump every orbit is five times more often than needed and would occupy 26–51 % of every orbit with the attitude held at DESAT entry and imaging unavailable; the duration text misleads an operator watching COM-004's 300 s verification window; the power figure overstates the energy cost of a dump by a factor of five, unless it is meant to include loads the AOCS line does not carry. *Options:* (1) correct NOM-007 to "once per day or on the 70 % trigger", COM-004 to "20–50 min", and the planner power to the DESAT mode power plus any declared extra load; (2) keep the planner power as a deliberate conservatism and say so in its comment. *Recommendation:* option 1 for the two cards; for the power figure, the owner (S3, *Spacecraft Power Systems*) should state what the 30 W includes.

### 15.3.2 Trending

The AOCS trend report is where slow changes become visible before they become anomalies. Leung et al. describe how Planet calibrates and monitors the ADCS of a fleet of about 190 Dove CubeSats with automated pipelines that fit calibration parameters and flag outliers across the fleet [LEUNG-2018]; for a single spacecraft the same idea becomes a monthly report with a short list of quantities, each compared with the commissioning baseline:

- wheel current at bias speed, per wheel, and wheel temperature (bearing health);
- desaturation interval and the momentum at each dump (disturbance budget and residual dipole);
- knowledge 3σ (0x02A7) and the innovation rejection count (tracker health, filter tuning);
- gyro residual bias after each calibration (gyro stability);
- magnetometer calibration residual (field model and spacecraft field);
- pointing error statistics in FINE_POINT against the E2 budget.

Each item needs a detection rule decided in advance. The simplest is a level rule against a reference period (alarm when a daily statistic exceeds the reference mean plus $k$ standard deviations); a slope rule (a regression over a sliding window whose slope differs from zero by more than three of its standard errors) catches drifts that have not yet crossed a level. The choice of $k$ sets the false-alarm rate, as in Chapter 12's persistence analysis.

### Worked example 15.3 — Wheel trending and the CTG-007 decision point

**Inputs.** The simulator's wheel housekeeping laws (`aocs_basic._tick_wheels`): current $I = 0.05 + 0.15\,|\omega|/\omega_{max} + 0.2\,|\tau|/\tau_{max} + 0.3\,d$ A and equilibrium temperature $T = 20 + 0.006\,|\mathrm{rpm}|\,(1 + 5d)$ °C, where $d$ is the bearing degradation the simulator injects (coulomb friction multiplied by $1 + 10d$). RW3 at its 1200 rpm bias with $|\tau| \approx 5$ µN m. [ASSUMPTION: RW3 starts degrading on day 10 and $d$ grows linearly to 0.15 on day 40; the daily median current scatters by 0.002 A (1σ) from speed and load changes during the day.] CTG-007's entry criteria: speed oscillation above ±500 rpm in 10 s, speed above 5500 rpm, temperature above 60 °C, or a stuck wheel.

**Method.** Generate 41 days of daily median current and temperature; take days 0–9 as the reference; apply a level rule (reference mean + 5σ) and a 7-day slope rule at 3σ (`analysis/ch15_wheel_trend.py`).

**Result.** The baseline current is 0.0832 A; the level threshold from the reference period is 0.0910 A. The level rule first alarms on day 15, five days after onset, at $d = 0.025$; the slope rule alarms on day 16 at $d = 0.030$. By day 40 the current has risen by 0.045 A (54 %) and the friction at 1200 rpm has grown from 3.26 to 6.26 µN m, but the temperature has reached only 32.6 °C. To reach CTG-007's 60 °C at 1200 rpm, the degradation would have to reach 0.91. None of CTG-007's entry criteria fires in the 40 days (Figure 15.3). The excess friction also offsets the NOMINAL pointing, because the NOMINAL law has no integral term (Worked example 6.4 and finding S4-DR-10): along RW3's axis the steady offset $\mathbf{K}_p^{-1}\boldsymbol{\tau}$ is 0.088° at the day-15 alarm and 0.531° on day 40, and it would reach the manual's 1° yellow limit only at $d = 0.283$.

**Check.** The healthy current, 0.05 + 0.15 × 1200/5500 + 0.2 × 5 × 10⁻⁶/2 × 10⁻³ = 0.0832 A, matches the script; the day-40 rise of 0.3 × 0.15 = 0.045 A is the degradation term alone, as it should be since speed and torque are held.

![Figure 15.3](figures/out/fig_S4_15_3_wheel_trend.png)

**Figure 15.3** — Synthetic 40-day trend of RW3's daily median current with a bearing degrading from day 10, the level-rule threshold and alarm day, and the wheel temperature against CTG-007's 60 °C entry criterion. Data from `analysis/ch15_wheel_trend.py`.

The wheel driver in the simulator compensates the healthy friction only, so the excess drag of a degraded bearing acts on the body and the control loop absorbs it through the other wheels (`aocs_basic._apply_wheel_torque`). Friction is internal to the spacecraft, so it does not change the total momentum and does not shorten the desaturation interval; the signature is in the degraded wheel's current, its temperature, a slowly growing NOMINAL pointing offset that FINE_POINT's integrator hides during imaging, and, on demand, its run-down time (Chapter 14: 2535 s healthy against 1421 s at $d = 0.1$ from 1200 rpm). CTG-007 is written for the acute cases (jitter, overspeed, overheating, a stuck wheel) and correctly so; the chronic case needs the trend report to open it.

**Design-review finding S4-DR-29 — slow bearing degradation does not meet any CTG-007 entry criterion.** *Observation:* a bearing whose coulomb friction grows by 2.5× over 30 days raises the wheel current by 54 % and its temperature to only 32.6 °C, below CTG-007's 60 °C, with no speed oscillation. *Analysis:* a level or slope rule on daily median current detects it within five to six days of onset, at $d$ of 0.025 to 0.030, when the wheel is still fully serviceable; the NOMINAL pointing offset at that point is 0.088°, too small for the 1° yellow limit to notice. *Options:* (1) add a trend entry to CTG-007 (for example, current at bias speed above the commissioning baseline plus 5σ for three consecutive days), leading to a planned run-down test and, if confirmed, the Step 7 bearing-degradation assessment; (2) keep CTG-007 acute-only and put the rule in the monthly trend report with its own response; (3) add an on-board monitoring rule on wheel current. *Recommendation:* option 2 with a pointer from CTG-007's purpose, because the response to a slow trend is an engineering decision taken over days.

### 15.3.3 Planning around the AOCS

The planner encodes the AOCS constraints that most often cost imaging time. FINE_POINT entry needs the fine-ready mask clear, which takes about 500 s of settled NOMINAL tracking (`activity_types.yaml`); a capture needs the total pointing error below 0.05° and the rate below 0.005 ° s⁻¹ held at the shutter; a dump cannot overlap imaging. With a momentum interval of 5.1 orbits at worst and about 14.5 orbits for the aerodynamic term alone, dumps can always be placed in orbits without imaging; the planner's job is to place it before the 70 % autonomous trigger would fire during a planned strip, since automatic desaturation does not enter from FINE_POINT and the refusal at 70 % (fine-ready bit 4) would block the strip instead. Problem 15.5 asks for a two-week schedule. The tracker selection also belongs in the plan: with the datasheet's 45° sun exclusion (E4 `[EXTENSION]`), FINE_POINT on ST1 is lost for 22.8 % of every orbit around orbit noon and the model has no autonomous handover, whereas ST2 is never blinded (Chapter 12, finding S4-DR-20), so imaging strips near orbit noon should be planned on ST2.

---

## 15.4 Anomalies and the cards

The AOCS cards of O1 encode a hierarchy of responses that follows the FDIR design of Chapter 12. CTG-002 (AOCS anomaly recovery) is the entry for an attitude error above 5°, a wheel above 60 °C or a blinded tracker. CTG-007 handles a single wheel: it isolates the wheel with `AOCS_DISABLE_WHEEL`, relies on the three-of-four allocation (every three-wheel subset of the pyramid spans three dimensions; Chapter 6), dumps momentum and relaxes the pointing limit for three-wheel operation to 1.5°, with recovery only on ground authorisation. CTG-008 handles a tracker failure by selecting the other head, falling back to COARSE_SUN if both are lost. CTG-025 handles sensor loss more broadly and notes the one sensor with no redundancy, the magnetometer. EMG-005 handles loss of attitude.

Three design facts sit behind these cards and are worth reading back into the design.

First, the hierarchy ends in COARSE_SUN because COARSE_SUN is power-positive, needs only the rods, the magnetometer and the sun sensors, and promotes itself back once a tracker is tracking (Chapter 12). The commissioning hold of §15.1.1 and the safe hold of the FDIR are the same state, which is why LEOP-005 and CTG-002 lead to the same place.

Second, the magnetometer is the single point that the cards cannot route around. If it fails, B-dot loses its input, the desaturation law should refuse, and the coarse determination degrades to sun sensors plus gyro coasting (manual §2.1.1). Chapter 12 found that the simulator departs from this description in ways that matter for training (finding S4-DR-21): its desaturation and wheel-based rate damping read the true field and keep working with the magnetometer failed, and a magnetometer failure during DETUMBLE leaves the AOCS there indefinitely with no timeout. Chapter 8 found a further defect that affects the same situation: the filter's vector update rotates its corrections by 90° (S4-DR-12), so tracker-less knowledge in eclipse should be treated as invalid until it is fixed. The NEOSSat recovery is the published precedent: after losing its magnetometer, the Canadian microsatellite was recovered by using the look direction of its single GPS antenna as a reference vector, paired with the Sun [EAGLESON-2018]. EOSAT-1 has a zenith GPS antenna, so the same idea applies, and Chapter 12 develops it as a degraded mode.

Third, every anomaly response produces data the design needs. A wheel disabled under CTG-007 changes the momentum envelope (Chapter 6) and the jitter environment (Chapter 11); a tracker lost under CTG-008 changes the knowledge budget; an attitude-error FDIR trip records how far the estimate drifted and for how long. The AOCS engineer's part in anomaly handling is to take each anomaly report, rerun the affected budget with the new configuration, and return the new margins and any changed limits to operations.

*[Source: O1 cards CTG-002, CTG-007, CTG-008, CTG-025, EMG-005 as configured in EOSAT1-CFG; EAGLESON-2018.]*

---

## 15.5 Lessons from fleets and recoveries

Two published small-satellite programmes bracket what the operations phase can teach an AOCS designer.

The Dove fleet shows what scale makes possible [LEUNG-2018]. With about 190 spacecraft of one design in orbit, calibration and fault detection become statistical: a parameter that is an outlier against the fleet is suspect even if it is within its own limits, and calibration pipelines run automatically for every spacecraft. The design lesson for a single spacecraft is to make every calibration a ground-processable function of housekeeping (as §15.2.1 does for the magnetometer and §15.2.3 for the tracker alignment) so that it can be automated, repeated and compared over time.

NEOSSat shows what a single-string sensor costs and how ingenuity can recover it [EAGLESON-2018]. The loss of the magnetometer removed the spacecraft's coarse reference; recovery came from a reference vector nobody had designed as one. The design lesson is to list, at the design stage, every vector the spacecraft can measure (Sun, field, stars, GPS antenna look direction, Earth limb from the tracker's exclusion logic, ground-station uplink) and to make sure the software can use any pair of them for coarse determination; for EOSAT-1, Chapter 12 and the magnetometer row of the D4 FMECA carry that analysis.

In-flight calibration of a CubeSat magnetometer with temperature terms [HONG-2018] and the thermally induced bias of COTS IMUs measured in vacuum [FOWEE-2018] point the same way: the ground calibration is a starting value, and the orbit is the real calibration facility.

---

## Summary

EOSAT-1's AOCS is commissioned along a card chain whose order follows from dependencies: power and thermal first, then the wheels (COM-004), then the gyro calibration with a tracker in the loop (COM-003), then the mode truth table (COM-005), and the NOMINAL declaration last. The order was changed by ruling Q16 because the rod-only hold could not meet the 0.10 ° s⁻¹ calibration gate, and three configuration texts and the manual's step list still describe the old order (S4-DR-26); two manual steps, magnetometer calibration and rod sign check, have no card (S4-DR-27), and both can be done in orbit cheaply, the sign check as a ±216 rpm wheel-speed pattern from a 60 s rod pulse. The gyro calibration cannot improve on the filter for a healthy unit (bias error σ 2.3 × 10⁻⁵ ° s⁻¹, correlation time 921 s), but it removes a real offset to about 1 % and turns a 10.15° gyro-only drift after a filter reset into 0.042°. Tracker relative alignment is limited by the 3″ low-frequency error and needs several orbits of data. In routine operations the momentum interval is 5.1 orbits at worst against the per-wheel trigger and about 14.5 orbits for the secular aerodynamic term, so a daily dump suffices unless the worst case materialises, and three operations products disagree with that analysis (S4-DR-28). A slow bearing degradation is caught by a current trend within five days of onset but meets no CTG-007 entry criterion (S4-DR-29). Every anomaly feeds a rerun of the affected budget back to operations.

---

## Problems

**15.1 Card order.** Explain, with the numbers of the configuration, why COM-003 cannot reliably run before COM-004 on EOSAT-1, and why it can run before FINE_POINT is first entered.

**15.2 Calibration arc length.** Using the filter error correlation time of WE15.2 (921 s), how long must an averaging arc be to reduce the arc-averaged bias error to half the filter's steady-state σ? Is that worth flying?

**15.3 Monthly trend report.** Design a one-page monthly AOCS trend report for EOSAT-1: list the quantities, the telemetry parameter for each, the reference, the detection rule and the response.

**15.4 Commissioning report.** Write the AOCS section of the commissioning report: which measured values replace which Appendix B entries, and how the Chapter 11 budget is updated.

**15.5 Desaturation scheduling.** Plan the desaturations for a two-week imaging campaign with one strip per orbit on 8 of every 15 orbits, given the worst-case accumulation of 3.67 mN m s per orbit, the 70 % trigger on a 59.9 mN m s axis and a 1800 s dump. How many dumps are needed, and where do they go?

**15.6 Rod sign check.** For a 60 s pulse of the Y rod (1.6 A m²) with the field along +Z at 30 µT, what change does each wheel show, in mN m s and rpm? What pattern would a reversed Y rod give?

**15.7 Tracker alignment.** How many independent orbits of simultaneous ST1–ST2 fixes are needed to estimate the relative alignment to 1.5″ (1σ per axis), if the low-frequency error dominates?

**15.8 Wheel trend detection.** In WE15.3, what degradation fraction does the level rule detect, and how long before the wheel's temperature would reach the CTG-007 limit at 1200 rpm, if the degradation kept growing at the same rate?

### Answers

**15.1** In the wheels-off COARSE_SUN hold the rod-only control hunts at 0.1–0.4 ° s⁻¹ (COM-003 revision note), above the 0.10 ° s⁻¹ calibration gate; with the wheels holding NOMINAL the vehicle settles below it. Calibration needs a tracker in the estimator and a quiet vehicle, and FINE_POINT is not among its preconditions, so it can and should precede the first FINE entry, whose fine-ready mask requires a converged filter.

**15.2** $\sqrt{2\tau_e/T} = 0.5$ gives $T = 8\tau_e$ = 7368 s, about two hours. Not worth flying for a healthy unit, since the simulator's residual on a healthy unit is already 61 times inside the 0.005 ° s⁻¹ limit; for a unit with an offset, the time the filter needs to converge sets the arc.

**15.3** For example: per-wheel current and temperature at bias speed (0x0250–0x0253, 0x0218–0x021B), reference = commissioning month, level rule mean + 5σ and 7-day slope rule; desaturation interval and momentum at dump (0x029B, events), reference = H4 analysis, alarm if the interval falls below twice the 11.4-orbit worst case; knowledge 3σ (0x02A7) against the commissioning distribution; innovation rejections; gyro residual (0x02D2) after calibration; FINE_POINT error statistics against E2. Responses: run-down test, budget rerun, tracker check, recalibration.

**15.4** Measured: wheel friction coefficients and current map, gyro bias and noise, magnetometer bias, tracker relative alignment, knowledge 3σ distribution, momentum accumulation per orbit (implies residual dipole and density). Each replaces its Appendix B line; the Chapter 11 budget is rerun with measured knowledge and alignment and its margins reported against E2.

**15.5** On the body envelope, 41.9 mN m s usable at 3.67 mN m s per orbit is 11.4 orbits; two weeks at 15.24 orbits per day is 213 orbits, so at least 19 dumps (213/11.4 = 18.7). Against the simulator's per-wheel trigger (5.1 orbits, Chapter 6) the worst case needs 42. One per day (14) suffices only if the actual accumulation is near the aerodynamic secular term, which the first week's trend shows. Each dump goes in one of the seven non-imaging orbits of each fifteen, early enough that the 70 % trigger never falls in an imaging orbit.

**15.6** Each wheel changes by 1.176 mN m s, 216 rpm, with pattern (−, +, +, −) on RW1–RW4; a reversed Y rod gives (+, −, −, +).

**15.7** $\sqrt{2}\times3″/\sqrt{k} = 1.5″$ gives $k = 8$ independent orbits.

**15.8** $d = 0.025$ on day 15; at 0.005 per day, $d = 0.91$ would be reached on day 192, about 177 days after the alarm.

---

## References

[CHULLIAT-2025] Chulliat, A. et al., The US/UK World Magnetic Model for 2025–2030: technical report, NOAA NCEI, 2025. · [EAGLESON-2018] Eagleson, S. et al., Single GPS antenna attitude vector pair: NEOSSat recovery, SmallSat 2018. · [ECSS-E-ST-60-21C] ECSS, Gyro terminology and performance specification. · [ECSS-E-ST-70-11C] ECSS, Space segment operability. · [FOWEE-2018] Fowee, K. et al., Characterizing COTS IMU performance in high vacuum, SmallSat 2018. · [HONG-2018] Hong, M.-Y., In-flight magnetometer calibration with temperature compensation for PHOENIX CubeSat, SmallSat 2018. · [LEUNG-2018] Leung, L. et al., ADCS at scale: calibrating and monitoring the Dove constellation, SmallSat 2018. · [NOAA-IGRF14] NOAA NCEI, International Geomagnetic Reference Field, 14th generation. · [O1] Newland, F., *Spacecraft Mission Operations*, open space book series. · [EOSAT1-CFG], [EOSAT1-SIM] as listed in SOURCES.md.

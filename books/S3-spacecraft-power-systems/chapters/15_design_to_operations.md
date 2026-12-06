# Chapter 15 — From design to operations: in-orbit power management and trending

> **Recommended background.** Chapter 11 (protections and the O1 card trace), Chapter 12 (budgets and duty cycles), Chapter 13 (model validation), Chapter 14 (the in-orbit baseline). O1, *Spacecraft Mission Operations*, chapters 14 (LEOP), 15 (commissioning), 16 (routine operations) and 19 (end of life) [O1]. The EOSAT-1 procedures used here are `commissioning/eps_checkout.md` (COM-001) and `nominal/eol_passivation.md` (EOL-001).

The power system's design is finished when the spacecraft is launched, but the design team's work is not. Operations inherit a set of numbers whose origin they did not see: a bus-voltage limit, a state-of-charge floor, an imaging duty, a degradation rate. Each was derived somewhere in the first fourteen chapters of this book, and each will be challenged by flight data. This chapter covers the hand-over: what operations need from the EPS designers, how the in-orbit checkout turns ground predictions into a flight baseline, how array and battery health are trended from housekeeping telemetry, how the design analysis becomes the planner's power constraints, and how the EPS is passivated at end of life. Each step is worked on EOSAT-1 with telemetry produced by the open simulator, so the methods can be rehearsed before a real spacecraft provides the data.

## Learning objectives

By the end of this chapter you will be able to:

1. List what operations need from the EPS design, and trace each operational limit to its design origin.
2. Plan the in-orbit power checkout (O1 COM-001) and turn its measurements into a flight baseline by fitting the array model to telemetry.
3. Estimate array degradation and battery capacity from housekeeping telemetry, with their uncertainties, and recognise the seasonal effects that mislead a naive trend.
4. Derive power constraints for mission planning, including an eclipse-exit state-of-charge floor, from the design analysis.
5. Plan the passivation of the EPS at end of life and identify what the design must provide for it.

---

## 15.1 Handing the EPS to operations

### 15.1.1 What operations need from design

O1 describes the operations side of the hand-over: the documents, the cards, the training and the readiness reviews [O1]. From the EPS designer's side, the package that operations need has six parts.

1. **Limits with their reasons.** Every yellow and red limit, every on-board protection threshold and every card trigger, each with a sentence saying what it protects and where it was derived. A limit without a reason will be changed the first time it is inconvenient.
2. **The budget and its cases.** The mode table, the per-orbit balance by phase, the sustainable duty of each power-hungry mode, and the β and age at which each was computed (Chapter 12).
3. **The models.** A model that operations can run to predict the battery's state of charge for a plan, with its validated range and known limits (Chapter 13, Table 13.3).
4. **The baseline.** The ground measurements of the arrays, the battery and the telemetry calibrations (Chapter 14, §14.6).
5. **The trace from protection to card.** Which card responds to each protection and which design value sits behind each threshold. Chapter 11's Table 11.5 is that trace for EOSAT-1.
6. **The open findings.** The design-review findings that were not closed before launch, with their operational workarounds (Appendix E).

The last item deserves emphasis. EOSAT-1 flies with a known gap: a single shorted battery cell would hold the bus in load shed, because the protection ladder is fixed in volts for eight cells (finding S3-DR-01). Until the cell-count-aware ladder is implemented, operations must know that a sudden battery-voltage step of about 3.6 V calls for CTG-013 and a manual change of the ladder, and the card must say so.

### 15.1.2 Limits and monitoring definitions

EOSAT-1's limits live in two places: the on-board monitoring definitions (PUS service 12, `monitoring/s12_definitions.yaml`) and protection ladder (`simulation.yaml`), and the ground limits of the mission control system (`mcs/limits.yaml`). Table 15.1 traces the main EPS limits to their design origin.

**Table 15.1** — EOSAT-1 EPS limits and where each comes from.

| Parameter | Ground limits (yellow / red) | Design origin |
|---|---|---|
| Bus voltage 0x0105, low | 28.4 V / 27.7 V | The under-voltage flag and EPS safe-mode rungs of the protection ladder, held equal by a consistency test; 28.4 V is 45.8 % state of charge on the linear OCV (NUMBERS H7.4), 41 points below the nominal eclipse minimum (Chapter 11) |
| Bus voltage, high | 34.0 V / 34.6 V | Above the 33.4 V bus cap so noise cannot alarm; 34.0 V is the over-voltage flag |
| Battery temperature 0x0102 | 2–40 °C / 0–45 °C | The datasheet charge window, 0–45 °C (EXT-S3-04) |
| State of charge 0x0101, low | 25 % / 15 % | Below the SoC stage 1 (30 %); 15 % is the EPS safe-mode SoC trigger (Chapter 11) |
| Line currents | per line, below the trip | The over-current trips, which Chapter 10 recommends re-deriving (S3-DR-12) |
| String yields 0x014C–0x014D | report below 70 % | One wing string lost gives 65.9 % on its group (Chapter 11, problem 11.6) |

*[Source: mcs/limits.yaml; simulation.yaml; Chapters 7, 10, 11]*

Two cautions apply to the hand-over of limits. A ground limit on state of charge is only as good as the on-board state-of-charge estimate, which in the simulator is energy-based and uses a linear open-circuit voltage; Chapter 13 showed that a curved OCV moves the state of charge at a given voltage by up to 6 points in mid-range. And a limit that is consistent at beginning of life may not be at end of life: the 28.4 V flag is 45.8 % of nameplate today, but with 20 % capacity fade the same voltage is reached with less energy left in the battery. The trending of §15.3 exists partly to keep the limits honest.

---

## 15.2 Commissioning the power system

### 15.2.1 The power checkout

EOSAT-1's EPS checkout, COM-001, runs early in commissioning, with the spacecraft in its COARSE_SUN Sun hold after LEOP, the payload and cooler off, and at least two orbits of telemetry already archived (`commissioning/eps_checkout.md`). It measures the bus and battery, the array output in sunlight, the battery's discharge through an eclipse and its recovery after, the orbit energy balance, and the bus response to an 8 W load step on the battery-heater line. O1 flies it [O1]. The designer's contribution is to check that each of its pass criteria matches the design, and to supply the predictions against which the measurements are compared.

Most of COM-001's numbers agree with this volume. The eclipse discharge criterion, state of charge falling at less than 1.5 % per minute, compares with 0.38 % per minute at the 22.9 W nominal load on a 100 Wh battery (`analysis/ch15_baseline_fit.py`), so the limit catches a gross fault without false alarms. The sunlit generation range of 40 to 90 W brackets the Sun-pointed prediction. Two of its numbers do not agree:

- Step 3 states that about 74 W is expected at end of life with the spacecraft Sun-pointed. With both wings tracking and the +X face on the Sun, 0.300 m² of cells face the Sun, which gives 87.4 W at BOL and 80.2 W at EOL with the configured K; the whole-spacecraft peak at EOL is 80.8 W (problem 14.7). The card's EOL figure is about 6 W low. An operator who saw 74 W in year three would accept a 7.7 % shortfall as normal. This is recorded as finding S3-DR-25, a correction for the card.
- Step 6 requires an end-of-eclipse state of charge above 50 %. Section 15.4.2 derives a floor of 62 % from the protection ladder and the uncertainties of the battery model; 50 % sits only 4.2 points above the open-circuit under-voltage flag. The criterion is harmless at commissioning, where the measured minimum is near 88 %, but it is the same number that planners might copy, and it is too low for that (finding S3-DR-26).

### 15.2.2 Worked example 15.1: the commissioning baseline

The first thing operations want from commissioning is a single number that summarises the array: the measured plane-of-array constant, which replaces the design's K in every later prediction.

**Inputs.** Housekeeping telemetry from the simulator's EPS and thermal models (`analysis/ch13_sim_runs.py`): beginning of life, six days after the TLE epoch (26 August 2026), nominal attitude and nominal profile, three orbits at 10 s sampling. The fit uses only what the ground receives: generated power (0x0107), consumed power (0x0106), string currents (0x0103, 0x0104) and bus voltage (0x0105), the Sun vector in body axes from the AOCS, the drive's shaft angle (0x0133), and the eclipse prediction from flight dynamics. A second run is identical except that string group A is made 4 % weak with the simulator's `solar_array_partial` injection, standing in for a flight array whose half differs from its design.

**Method.** At each sample, compute the illuminated projected cell area

$$A'(t) = s(t)\left[\sum_{faces} A_f \max(0, \hat n_f \cdot \hat s) + A_{w} \max(0, \hat n_w(\theta) \cdot \hat s)\right]$$

from the attitude, the shaft angle and the sun fraction $s(t)$, and fit the model $P(t) = K\,A'(t)$ to the generated power by least squares over the sunlit samples of orbits 2 and 3:

$$\hat K = \frac{\sum P\,A'}{\sum A'^2}, \qquad \sigma_{\hat K} = \sqrt{\frac{\sum (P - \hat K A')^2}{(n-1)\sum A'^2}}$$

Repeat with the string currents times bus voltage as a second route, and separately for string groups A and B. Then compare the measured orbit averages with the closed-form prediction at the day's β (`analysis/ch15_baseline_fit.py`).

**Results.**

**Table 15.2** — Commissioning baseline from simulated telemetry (BOL, 26 August 2026, β −30.0°).

| Quantity | Value |
|---|---|
| Fitted K from generated power (730 sunlit samples) | 291.18 ± 0.03 W/m² |
| Fitted K from string currents × bus voltage | 291.21 ± 0.03 W/m² |
| Design K at BOL | 291.21 W/m² |
| Fit residual, root mean square | 0.22 W |
| Measured orbit-average generation | 49.33 W |
| Closed-form prediction at the day's β | 49.95 W (measured −1.24 %) |
| Measured orbit-average load | 22.93 W (design 22.9 W) |
| Measured margin per orbit | 41.6 Wh (predicted 42.6 Wh) |
| EOL projection at the worst β from the measured baseline | 45.10 W; margin 35.0 Wh per orbit (design 35.9 Wh) |
| Weak-string run: fitted K for groups A and B | 279.59 and 291.17 W/m² (ratio 0.960) |

*[Source: analysis/ch15_baseline_fit.py; out/ch13_sim_runs.json]*

![Figure 15.1](figures/out/fig_s3_15_1_commissioning.png)

**Figure 15.1** — Commissioning baseline from simulated EOSAT-1 telemetry: generated and consumed power over two orbits at BOL, with the fitted model; the residual below. The slow rise at each eclipse exit is the drive reacquiring the Sun, which the model reproduces because it uses the telemetered shaft angle.

**Interpretation.** The fit recovers the simulator's K to 0.01 %, which it must, since the simulator uses exactly that constant; the example checks the method, and three results carry over to flight.
First, the measured generation is 1.24 % below the closed-form prediction although K is exactly as designed. The difference is the drive's reacquisition after each eclipse (Chapter 13, WE13.1), which the fit captures because it uses the shaft angle and the closed form does not. A team that compared the orbit average with the budget and concluded that the array was 1.2 % weak would be wrong; the baseline must be K, fitted with the real geometry, and the EOL projection must carry the measured ratio of orbit average to closed form forward. Done that way, the projection gives 45.10 W at EOL and the worst β, against the simulator's own 45.07 W.

Second, the statistical uncertainty of the fitted K, 0.03 W/m², is unrealistically small. It reflects only the simulator's 0.5 % panel noise. In flight, the limit is the calibration of the telemetry: in the weak-string run the fit finds the 4 % deficit of group A exactly (ratio 0.960) at 187 times its statistical standard error, but with a 1 % gain uncertainty on each string-current channel the same deficit is only 2.8 standard deviations. The telemetry calibration measured in Chapter 14 (§14.4.1) decides what commissioning can detect.

Third, the commissioning fit is the first point of the trend. The 4 % weak group A reduced the orbit-average generation by only 1.95 %, well inside the margin; the commissioning report records it, the yield monitors are re-referenced to it, and the trend of §15.3 watches whether it grows.

---

## 15.3 Trending

### 15.3.1 Array yield and degradation

The array degrades slowly: the configuration assumes 2.75 % per year, while Chapter 4 found that trapped radiation alone would cause at most 1.3 % over three years (finding S3-DR-10). Which is right will be decided by flight data, and the method for extracting a rate of a fraction of a per cent per year from noisy daily telemetry matters more than any single measurement.

The trended quantity is the yield, the measured orbit-average generation divided by the prediction of the commissioning-calibrated model for the same day. The prediction must include everything that changes generation apart from degradation: the β angle, the eclipse fraction, the attitude, the drive behaviour and the Sun–Earth distance. A straight line fitted to the yield against time then gives the degradation rate.

**Inputs for the example.** A synthetic first year from the TLE epoch, one orbit-average value per day (`analysis/ch15_trending.py`): the closed-form generation at the day's analytic β and eclipse fraction at BOL, multiplied by the commissioning ratio 0.9876 (WE15.1), by the inverse square of the Sun–Earth distance, by a linear age factor at a true rate of 1.0 % per year (an assumption chosen between the radiation-only and configured rates), and by a day-to-day scatter of 0.3 % (an assumption for attitude variations and telemetry averaging).

**Results.**

**Table 15.3** — Degradation rate fitted to the synthetic first-year yield (true rate 1.0 %/yr; negative values mean the yield appears to rise).

| Model used for the yield | 90 days | 180 days | 365 days |
|---|---|---|---|
| Commissioning model with Sun distance | 0.79 ± 0.45 %/yr | 0.83 ± 0.17 %/yr | 0.98 ± 0.05 %/yr |
| Same model without Sun distance (as the simulator) | −19.4 %/yr | −11.4 %/yr | +5.3 %/yr |
| Raw generation, no normalisation | −40.1 %/yr | −13.4 %/yr | +8.2 %/yr |

*[Source: analysis/ch15_trending.py]*

![Figure 15.2](figures/out/fig_s3_15_2_yield.png)

**Figure 15.2** — Array trending over a synthetic first year. Top: daily orbit-average generation and the commissioning model without the Sun-distance factor. Bottom: yield against the model with and without the Sun-distance factor, with the fitted rate.

With the full model, the fit recovers the true rate to 0.98 ± 0.05 %/yr after a year, and to within its uncertainty after six months. Without the Sun-distance factor, the result is meaningless for any window shorter than several years: commissioning in August is followed by four months of rising irradiance towards perihelion, so the array appears to improve by 19 % per year in the first quarter, and the full year's fit is biased by the 6.9 % peak-to-peak irradiance cycle. The simulator holds the solar irradiance at 1361 W/m² all year, so a trend built on its K model would make exactly this error; the omission is recorded as finding S3-DR-24. It also matters for the budget: Chapter 2 noted that the worst-generation β falls three weeks after aphelion, where the EOL generation with the distance factor is 44.2 W instead of 45.7 W.

The fitted rate feeds back to the design. Projected over three years, the fitted 0.98 %/yr gives an age factor of 0.971 (0.967 at the two-standard-deviation limit), against the configuration's 0.9175. If flight data confirm a rate near Chapter 4's radiation estimate, EOSAT-1 has about 6 % more end-of-life generation than its budget assumes, the planner's imaging duty can be raised (§15.4.1), and a mission extension becomes a question for the battery alone.

The same trend detects sudden losses. A 5 % loss of string group A, which carries about half the array's output, steps the total yield by 2.5 %, 8 times the daily scatter, and the group-A yield channel by 5 %, 17 times. The on-board yield monitors report only below 70 %, so a loss of this size is found only by the ground trend (problem 15.1).

### 15.3.2 Battery capacity and resistance estimation

The battery fades with time and cycles (Chapter 6), and the on-board state of charge, computed against the nameplate capacity, becomes optimistic as it does. Operations need the actual capacity, but the battery is never at rest in orbit: it charges in sunlight and discharges in eclipse every 94 minutes. The capacity must be estimated from telemetry taken while it works.

**Worked example 15.2: capacity from housekeeping telemetry.** *Inputs.* The "true" battery is the equivalent circuit of Chapter 13 (anchored OCV curve, $R_0$ = 0.32 Ω, one RC pair of 0.08 Ω and 300 s, constant-current and constant-voltage charge control) with its capacity faded 10 % to 3.125 Ah (an assumption: the fade to be detected), driven by the simulator's nominal EOL power profile repeated for 40 orbits. Telemetry is sampled every 10 s with the simulator's own noise levels (0.02 V on voltage, 0.1 A on current) and a current-sensor offset of +10 mA (an assumption). The ground knows the OCV curve and the DC resistance $R_0 + R_1$ = 0.40 Ω from the battery acceptance tests (Chapter 14).

*Method A (routine).* In each orbit, take two pseudo-open-circuit points, each the mean of six samples: one minute before umbra entry, when the battery has finished its constant-voltage charge and is idle, and the last minute of the eclipse. Correct each voltage for the current, $V_{oc} = V - I(R_0 + R_1)$, convert to state of charge with the inverse OCV curve, count the charge between the two points, and divide:

$$\hat C = \frac{\int I\,dt}{s_a - s_b}$$

*Method B (planned test).* Once, open the charge path at eclipse entry with the same command EOL-001 uses (S2 device 0x010F) and close it 79 minutes later, so that one discharge spans about 30 % state of charge instead of 11 %, and apply the same estimator.

*Results* (`analysis/ch15_capacity_estimation.py`).

**Table 15.4** — In-orbit capacity estimation for a battery faded to 3.125 Ah.

| Case | Mean error | Spread (1σ) |
|---|---|---|
| Method A, one orbit | — | 3.13 % |
| Method A, mean of 40 orbits | −0.34 % | 0.50 % (standard error) |
| Method A, without the current offset | +0.14 % | — |
| Method A, DC resistance estimate 10 % low | −4.47 % | — |
| Method A, battery cold (resistance doubled), ground uses the 25 °C value | −23.9 % | — |
| Method B, one planned discharge (200 noise realisations) | −1.12 % | 1.29 % |

*[Source: analysis/ch15_capacity_estimation.py]*

![Figure 15.3](figures/out/fig_s3_15_3_capacity.png)

**Figure 15.3** — Capacity estimates from simulated telemetry: single-orbit estimates from the routine eclipse swing, their running mean with two standard errors, and the planned deep-discharge test, against the true faded capacity and the nameplate.

*Check.* The single-orbit spread of method A can be predicted from an error budget: the voltage noise and the current noise carried through the resistance correction, averaged over six samples and divided by the OCV slope near full charge (8.20 V per unit state of charge) and the 11.0 % swing, give 2.86 %; the current noise integrated through the eclipse adds 1.14 %; together 3.07 %, against 3.13 % observed. The offset term alone predicts −1.6 %; the observed mean error is smaller because other small biases partly cancel it.

*Interpretation.* The routine estimate converges to within half a per cent in about forty orbits, three days, and detects a 10 % fade comfortably. Its accuracy is limited by bias. A 10 % error in the resistance used for the voltage correction produces a 4.5 % capacity error, and a cold battery whose resistance has doubled produces a 24 % error if the ground does not correct for temperature. The estimator must therefore use a resistance that is itself trended (the eclipse-entry voltage step gives $R_0$ every orbit) and corrected to the battery temperature in the telemetry. The planned test reduces the noise by a factor of 2.4 because the swing is 2.7 times larger, and its −1.1 % bias is almost entirely the current offset over 79 minutes; a calibrated offset, measured with the line currents summed in a known state, removes it. Method B costs one orbit at 70 % minimum state of charge and should be planned once a year, in a season with no imaging campaign.

Capacity is half of the battery's health; resistance is the other. The step in battery voltage at each eclipse entry, divided by the step in current, gives the ohmic resistance every orbit, and its trend at a fixed temperature is a sensitive indicator of ageing. The same telemetry also detects a failed cell: a shorted cell produces a step of about one-eighth of the pack voltage that no load change explains (Chapter 11, finding S3-DR-21).

### 15.3.3 Seasonal effects

EOSAT-1's generation varies through the year for three reasons that have nothing to do with health. The β angle swings between −20.6° and −30.7°, which changes the wings' cosine and the eclipse length; in the simulator's year sweep at EOL, generation runs from 44.99 W to 47.00 W (Chapter 13). The Sun–Earth distance changes the irradiance by 6.9 % peak to peak. And the battery heater's duty changes with the thermal environment, which moves the load.

A trend that ignores them confuses season with ageing. Fitting a straight line to the simulator's raw generation between day 90 (β −20.8°) and day 345 (β −31.2°) gives an apparent loss of 6.0 % per year (problem 15.3), more than twice the configured rate, from geometry alone. The cure is the one already applied: trend the yield against a model that includes every seasonal term, and compare like seasons year on year.

---

## 15.4 Power in planning

### 15.4.1 Constraints

The mission planner needs simple rules derived from the budget, each of which it can check against a plan before uplink. For EOSAT-1 the design supplies:

- **imaging duty**: the fraction of an orbit the imaging chain may run at a margin ratio of 1.10, 77 % at EOL and the worst β (Chapter 12), with the thermal limit of 30 minutes per orbit (32 %) binding first;
- **manoeuvre scheduling**: no iodine arc in the same orbit as the FPA cooler, which would raise that orbit's load from 40.05 W to 40.05 + 15 × 1300/5669.3 = 43.49 W, a ratio of 1.04 against the 1.10 required (Chapter 12);
- **transmitter duty**: commanding sessions raise the transmitter's orbit average by about 1.2 W when the outside-pass duty goes from 25 to 60 % (Chapter 12, problem 12.9);
- **an end-of-eclipse state-of-charge floor**, derived in §15.4.2, which turns any plan into a single check on a predicted number.

The imaging duty should not be a constant. It depends on the measured array constant and the array's age, both of which the trend provides. With the WE15.1 measured ratio applied to the closed-form generation, the duty at a ratio of 1.10 is

$$d = \frac{\bar P_{gen}/1.10 - 22.9\ \mathrm{W}}{24.1\ \mathrm{W}}$$

which gives 90.4 % at BOL, 75.1 % at three-year EOL and 64.9 % at five years (`analysis/ch15_planning.py`). The planner's fixed 77 % is the simulator's EOL value (Chapter 12); computed from the measured baseline, the EOL figure is 1.9 points lower, because the measured ratio includes the drive's reacquisition loss. Thermal binds first at every age, so the practical effect is small, but the planner should take its power number from the latest trend.

### 15.4.2 Worked example 15.3: the eclipse-exit state-of-charge floor

A planner can predict the state of charge at the end of each eclipse of a plan with the energy model of Chapter 12. The rule it needs is a floor: the lowest predicted end-of-eclipse state of charge it may accept.

**Inputs.** The under-voltage flag, 28.4 V (`simulation.yaml`); the linear open-circuit voltage of the configuration; the nominal load, 22.9 W, and the battery resistance $R_0$ = 0.32 Ω [EXTENSION EXT-S3-05]; the largest difference between the linear and the anchored OCV curves, 6.0 points of state of charge [ch06 N6.15]; the warm survival load, 12.14 W [ch11 N11.10]; the longest eclipse, 34.94 min [ch07 N7.1].

**Method.** The floor is built from three terms (`analysis/ch15_planning.py`).

1. *Where the protection acts.* At 22.9 W and a terminal voltage of 28.4 V, the battery current is 0.806 A, so the open-circuit voltage is 28.4 + 0.806 × 0.32 = 28.66 V, which is 48.5 % state of charge on the linear OCV.
2. *How wrong the state of charge might be.* The OCV curve of the flight cells is not yet measured (finding S3-DR-03), and the linear and anchored curves differ by up to 6.0 points; the floor carries that as a margin until the C/20 measurement of Chapter 14 replaces it.
3. *What the spacecraft needs if something else goes wrong.* A plan that ends an eclipse just above the protection leaves nothing for a further eclipse in which a fault forces the survival configuration. One longest eclipse at 12.14 W is 7.07 Wh, 7.1 points of a 100 Wh battery.

**Result.** The floor is 48.5 + 6.0 + 7.1 = 61.6 %, rounded up to **62 %**. At end of life with 20 % fade, the survival eclipse is 8.8 points of 80 Wh and the floor rises to 63.4 %.

**Checks.** The nominal orbit minimum at EOL and the worst β is 86.86 % [ch11 N11.5], 24.9 points above the floor, so routine operations never approach it. From a full battery, the floor allows a single eclipse load of up to 65.3 W, above the 62.0 W peak bus power (Chapter 1), so no single eclipse of any plan can violate it. The floor binds on sequences of negative orbits: in the simulator's continuous-imaging run at EOL, starting from 90 %, the orbit minimum stays above 62 % for 4 orbits and crosses it in the fifth.

The floor sits 12 points above COM-001's end-of-eclipse criterion of 50 %, which in turn sits only 4.2 points above the open-circuit flag. As a commissioning check, 50 % does no harm; as a planning rule it would allow a plan whose next eclipse could cross the under-voltage flag with the load at its nominal value and the OCV curve at its least favourable. The planner should use 62 %, and the card's criterion should cite the same derivation (finding S3-DR-26).

---

## 15.5 End of life

### 15.5.1 Passivation of batteries and arrays

At end of life a spacecraft is passivated: its stored energy is removed or made safe so that a later failure cannot cause an explosion or a break-up that adds debris. L2, *Space Sustainability*, owns the requirement; this section covers what it means for the EPS. For EOSAT-1 the stored energies are the propellant (handled by S5's disposal burns and the propulsion inhibit), the reaction wheels' momentum, and the battery.

EOSAT-1's passivation card, EOL-001, stops the on-board automation, disables the autonomy that could undo passivation, switches off the payload and cooler, stops the wheels, and in its last step opens the battery charge path with an S2 device command to the charge regulator, after which the battery discharges into the remaining loads with the transmitters still on (`nominal/eol_passivation.md`). From the card's 70 % entry state of charge, with the computer, receiver and transmitter drawing 12.5 W, the battery reaches the bottom of the bus window in 5.6 h; with the transmitter off after EOL-002, at 7.5 W, in 9.3 h (`analysis/ch15_planning.py`). At 24.0 V, the bottom of the bus window, the anchored OCV curve still holds 11.1 % of the charge and 8.6 Wh of energy, so a battery-clamped spacecraft that has run itself flat is low in energy but not empty.

Passivation raises design questions that the battery-clamped bus does not answer by itself.

- **Will the battery stay disconnected?** On EOSAT-1 the charge-path command acts on the charge regulator. If its state is held in volatile memory, the regulator returns to its default state when the computer browns out at the end of the discharge, and the next sunlight recharges the battery: the passivation undoes itself. Passivation needs a charge inhibit that survives a power cycle, a latching relay or a fused link, and the design must show it.
- **Can the spacecraft be commanded after the battery is isolated?** With the battery disconnected, a battery-clamped bus has nothing to hold its voltage; it would follow the array's open-circuit voltage in sunlight and collapse in eclipse. Chapter 12 proposed a small regulator to hold the bus within the receiver's input range on array power, so that the final commands can be sent.
- **Is the array safe?** Arrays cannot be switched off, but they can be disconnected from the bus by the MPPT or by the same latching inhibit, so that a later short cannot draw array power through damaged harness.

Chapter 12 raised the first two as a design-review finding (S3-DR-22); this chapter adds the requirement for a non-volatile charge inhibit to the same finding, S3-DR-22 in Appendix E.

### 15.5.2 Disposal constraints

EOSAT-1's disposal is by perigee lowering with its own iodine thruster, flown as about 459 arcs of 20 minutes, one per orbit over 30 days, before passivation (Chapter 12, §12.2.5; prop.yaml). For the EPS, disposal is 30 days of manoeuvre orbits, each 17.18 W of orbit-average load above nominal, at end of life and possibly after other failures. The EPS constraints are that each arc orbit closes its energy balance with the end-of-life generation (ratio 1.14, Chapter 12), that the propulsion line is last in the load-shed order so that an under-voltage event during an arc sheds the payload chain first, and that the passivation of §15.5.1 follows the last arc while the battery still holds enough charge for the card's 70 % entry condition. L2 and S5 own the disposal requirement and the orbit lifetime analysis; the EPS supplies the energy for both.

---

## Summary

- Operations need from the EPS design: limits with their reasons, the budget and its cases, a validated model, the ground baseline, the protection-to-card trace and the open findings. EOSAT-1's limits trace to the protection ladder, the datasheet charge window and the FDIR stages (Table 15.1).
- COM-001's checks mostly match the design; its end-of-life Sun-pointed power (74 W against 80.2 W, S3-DR-25) and its 50 % end-of-eclipse criterion (against a derived 62 % floor, S3-DR-26) should be corrected.
- A least-squares fit of the array constant to commissioning telemetry, with the real attitude and shaft angle, recovers K to 0.01 % on simulated data; the 1.24 % gap between measured and closed-form generation comes from the drive's reacquisition and says nothing about the array's health. Telemetry calibration limits what commissioning can detect: a 4 % weak string group is 2.8 standard deviations with 1 % channel gains.
- A degradation rate is extracted from the yield against a model that includes β, eclipse, drive and Sun distance; with all of them, a year of data gives 0.98 ± 0.05 %/yr for a true 1.0 %/yr. Without the Sun-distance factor, which the simulator lacks (S3-DR-24), the fitted rate is meaningless for windows shorter than several years.
- Battery capacity can be estimated every orbit from two pseudo-OCV points and coulomb counting; forty orbits give the faded capacity to 0.5 %, but a resistance error of 10 % biases it by 4.5 % and an uncorrected cold battery by 24 %. A planned deep discharge once a year reduces the noise by a factor of 2.4.
- The planner's imaging duty should follow the measured array constant (90.4 % BOL, 75.1 % EOL, 64.9 % at five years); its end-of-eclipse state-of-charge floor is 62 % (63.4 % with 20 % fade).
- Passivation by opening the charge path takes 5.6 to 9.3 h from 70 %, leaves 8.6 Wh below 24.0 V, and needs a charge inhibit that survives a power cycle and a way to hold the bus for the receiver on array power alone (S3-DR-22).

---

## Problems

**15.1 A 5 % string loss.** String group A suddenly loses 5 % of its output. With a daily scatter of 0.3 % on the orbit-average yield, how many standard deviations is the step in the total yield and in the group-A yield? Would the on-board yield monitor report it?

**15.2 Capacity with a cold battery.** Using Table 15.4, explain why a cold battery biases method A low, and estimate the capacity that would be reported for the 3.125 Ah battery if the temperature correction of the resistance were forgotten.

**15.3 Season or ageing?** The simulator's EOL generation is 47.00 W on day 90 (β −20.8°) and 45.04 W on day 345 (β −31.2°) of the sweep. What degradation rate would a straight line through these two points imply? What is the actual degradation in the simulator between them?

**15.4 The floor at end of life.** Recompute the end-of-eclipse floor of WE15.3 for a battery that has faded 20 %, and explain which term changes.

**15.5 Passivation time.** After EOL-001 step 5 the battery holds 70 Wh. How long does it supply the computer, receiver and transmitter (12.5 W), and how long the computer and receiver alone (7.5 W)? How much energy is left below 24.0 V on the anchored OCV curve?

**15.6 A margin 30 % below prediction.** In the first year, the measured per-orbit energy margin at the worst β, scaled to EOL, is 30 % below the design's 35.9 Wh. What orbit-average generation does that imply, what ratio to the design's 45.67 W, and how many standard deviations of the K uncertainty of Chapter 13 is that? What should the team look at first?

### Answers

15.1 2.5 % in the total yield, 8.3 standard deviations of the daily value; 5 % in the group-A yield, 16.7 standard deviations. The on-board monitor reports only below 70 %, so it would not; the ground trend finds it in one day.
15.2 The resistance correction subtracts too little at the end of eclipse, so the end-of-eclipse open-circuit voltage, and with it the state of charge, comes out too low; the swing is overstated and the capacity understated. The reported capacity would be about 24 % low, roughly 2.38 Ah.
15.3 −6.0 %/yr from the two points (an apparent loss); the simulator's array is at its fixed EOL age factor in both runs, so the actual degradation between them is zero.
15.4 63.4 %: the survival-eclipse term grows from 7.1 to 8.8 points because the same 7.07 Wh is a larger share of 80 Wh.
15.5 5.6 h and 9.3 h; 8.6 Wh (11.1 % of the charge) remains below 24.0 V.
15.6 38.86 W, a ratio of 0.851 to 45.67 W, which is −3.2 standard deviations of the 4.7 % EOL uncertainty of K. Look first at what the K budget cannot contain: attitude (are the wings tracking, is the drive stuck), a string or section loss in the string-current telemetry, and the telemetry calibration; only then question the cell data.

*[Source: analysis/ch15_trending.py; ch15_capacity_estimation.py; ch15_planning.py]*

---

## References

- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0, chapters 14, 15, 16 and 19.
- EOSAT-1 configuration and procedures: `sim/configs/eosat1/mcs/limits.yaml`, `monitoring/s12_definitions.yaml`, `simulation.yaml`, `planning/activity_types.yaml`, `procedures/commissioning/eps_checkout.md` (COM-001), `procedures/nominal/eol_passivation.md` (EOL-001); `sim/tools/power_budget.py`.

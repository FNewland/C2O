# Chapter 14 — Test–model correlation and the flight model

A thermal model is built before there is hardware to measure, from datasheet emittances, estimated contact conductances and a node breakdown chosen by judgement. The thermal-balance test of Chapter 13 measures what the model can only estimate. Correlation is the step that brings the two together: compare predictions with measurements, decide which model parameters are wrong, adjust them within what physics allows, and stop when the agreement meets a stated criterion. The correlated model then becomes the flight model, the one whose predictions operations will fly with, and the uncertainty applied to those predictions drops from 10 K to 5 K. This chapter teaches the criteria, the sensitivity analysis that chooses the parameters, the least-squares adjustment and its pitfalls, the passage from test to flight configuration, and correlation in orbit from housekeeping telemetry. EOSAT-1 has no thermal-balance data yet, so the worked examples use the simulator's own network code as the test article, an arrangement that has the advantage of a known right answer.

## Learning outcomes

After this chapter you should be able to:

1. State correlation criteria (mean error, standard deviation, heater duty) and compute them from test and model data.
2. Choose correlation parameters by sensitivity and adjust them by least squares without over-fitting.
3. Carry a correlated model to flight predictions with reduced uncertainty.
4. Correlate in flight from housekeeping telemetry and trend the thermal design over the mission.

## 14.1 What correlation means and what it does not prove

A model is correlated when its predictions, run for the test configuration with the test's inputs, agree with the test's measurements within the criteria of Section 14.2. That statement is narrower than it sounds, in three ways.

First, correlation is a statement about the test configuration. A balance test has stowed wings, a shroud at 100 K, heaters in place of sunlight and a harness guarded by zero-Q heaters; Table 13.4 showed that this configuration runs about 1.5 K warmer than the flight orbit-average for the same absorbed heat. A model that agrees with the test has shown that its conductances and emittances are right; whether its orbital fluxes are right is a separate question, answered by the environment analysis of Chapters 2–4 and, later, by flight data.

Second, agreement does not prove the parameters are right individually. If two parameters can trade against each other with the same effect on every sensor, a fit can land anywhere along that trade and still match. Section 14.3.2 shows such a pair in EOSAT-1 and how to separate it.

Third, correlation does not validate the design. A perfectly correlated model can still predict a unit outside its allowable range; correlation only tells you to believe that prediction. ECSS-E-ST-10-02C distinguishes verification (the product meets its requirements) from validation (the product does what the user needs) [ECSS-E-ST-10-02C]; correlation is part of verifying the analysis that verifies the requirements.

In the terms of research methodology, a balance test is a calibration data set. The honest check of a calibrated model is a prediction of a case not used in the calibration: a fourth balance case held back, or the first weeks of flight data. The worked examples keep that discipline.

## 14.2 Criteria: GEVS §2.6.4.5 and ECSS practice

GEVS states numerical correlation criteria for the balance test [GEVS §2.6.4.5]. With the error at each sensor defined as $\Delta T = T_{model} - T_{data}$:

- the average error over all sensors is less than ±1.0 °C;
- the standard deviation of the errors is less than 2.5 °C;
- errors larger than 5 °C are each justified;
- heater duty cycles in the model agree with the balance data within 5 %.

It also asks that pre-test prediction differences above 3 °C be assessed, which catches gross errors before any adjustment. ECSS-E-ST-31C requires the thermal model to be correlated with the thermal-balance test and sets the model uncertainty to be applied before and after [ECSS-E-ST-31C]; the numbers this book uses are those of X2, 10 K before correlation and 5 K after. ECSS-E-ST-31-04C governs how the correlated model is exchanged with other parties, so that a customer or a prime can rerun it [ECSS-E-ST-31-04C].

The two statistics do different jobs. The mean error detects a bias common to all nodes, such as a wrong external emittance or a missing heat input. The standard deviation detects scatter, which points at local errors such as one wrong contact conductance. The heater-duty criterion catches what temperatures alone can hide: a thermostat-controlled node sits at its setpoint whatever the model gets wrong, and its error appears only as a wrong heater power.

The statistics need the sample to be meaningful. Fourteen sensors in three cases give 42 errors, enough for a mean and a standard deviation. A dozen sensors all on the structure would agree beautifully and say nothing about the panels. Sensor placement (Section 13.4) is part of the correlation design.

**Equations.** For N errors,

$$\overline{\Delta T} = \frac{1}{N}\sum_{k=1}^{N}\Delta T_k$$

$$s_{\Delta T} = \sqrt{\frac{1}{N-1}\sum_{k=1}^{N}\left(\Delta T_k - \overline{\Delta T}\right)^2}$$

and the heater-duty error is the difference in duty fraction, in percentage points.

## 14.3 Method

### 14.3.1 Sensitivity-guided parameter choice

A model has many parameters; a balance test has a few dozen numbers. Adjusting everything leads to a fit that matches the data and predicts nothing. The parameters to adjust are chosen by three tests:

1. **Uncertain.** The parameter's pre-test value carries real uncertainty. Masses and areas are known; contact conductances, effective emittances of blankets and internal radiative couplings are not. In EOSAT-1, every conductance in `tcs.yaml` is an engineering estimate calibrated to design intent (THERMAL_MODEL.md §5), and the internal (εA)_eff couplings are hand-set; these are the candidates.
2. **Influential.** The measured temperatures respond to it. The sensitivity matrix $S_{kj} = \partial T_k / \partial \ln p_j$ says by how many kelvin sensor k moves for a change of parameter j; working in $\ln p$ puts a 10 % change in a large conductance and a 10 % change in a small one on the same footing.
3. **Distinguishable.** Its column in S is not a multiple of another's. Two parameters with parallel columns cannot both be adjusted; the data will determine only their combination.

Figure 14.2 shows the sensitivity matrix of the EOSAT-1 network in two balance cases, computed by central differences on the book's model.

![Figure 14.2](figures/out/fig_S2_14_2_sensitivity.png)

**Figure 14.2** — Sensitivity of each thermocouple to each correlation parameter, in kelvin per unit change of ln p, for the hot operational and survival balance cases. Labels are shown where the magnitude is 1 K or more. The battery row is blank in the survival case because its heater holds it at the thermostat mid-band.

The external emittance column dominates: a 10 % error in the emittance of the body faces moves every node by about 7 K in the hot case and 5 K in the survival case, because the whole spacecraft balances absorbed heat against emission (the single-node result of Chapter 6, where dT/dε = −T/(4ε)). Each local conductance moves mainly its own node: the AOCS-to-structure conductance moves the AOCS node by −9 K per unit ln p and almost nothing else; the battery's +Y mount moves the battery, and in the survival case it moves the whole spacecraft by 2 K through the heater power it draws. And the internal radiation column is small everywhere, which already warns that the test will not pin it down.

### 14.3.2 Least-squares adjustment and identifiability

With the parameters chosen, the adjustment minimises the weighted sum of squared residuals

$$\chi^2(\mathbf{p}) = \sum_{c}\sum_{k}\left(\frac{T^{model}_{ck}(\mathbf{p}) - T^{data}_{ck}}{\sigma_T}\right)^2 + \sum_c\left(\frac{D^{model}_c(\mathbf{p}) - D^{data}_c}{\sigma_D}\right)^2$$

over cases c and sensors k, with heater duties D included as data. The weights are the measurement uncertainties: σ_T for temperatures and σ_D for duties. Bounds keep each parameter physical; a contact conductance cannot fall to zero or grow tenfold without someone noticing in the design. A trust-region least-squares solver, such as SciPy's `least_squares` used in the worked examples, handles bounds directly.

After the fit, the Jacobian J of the scaled residuals gives the parameter covariance

$$\mathbf{\Sigma}_p \approx \left(\mathbf{J}^{\mathsf T}\mathbf{J}\right)^{-1}$$

whose diagonal gives each parameter's standard uncertainty and whose normalised off-diagonal terms are the correlation coefficients between parameters. A correlation near ±1 marks a pair the data cannot separate; the singular values of J show the same thing as a near-zero singular value, and their ratio, the condition number, measures how ill-posed the fit is.

**Worked example 14.1 — Correlating the EOSAT-1 model against a synthetic balance test**

*Test article.* The simulator's network code, `thermal_network.py`, loaded read-only from `sim/` and run with the configured parameters of `tcs.yaml`, in the chamber configuration of Chapter 13 (wings stowed, black shroud at 100 K, absorbed-flux heaters at the powers of Table 13.3). Three balance cases: hot operational (hot-case dissipation, 41.55 W), cold operational (nominal dissipation, cold-operational heater powers), survival (OBC and receiver only, survival heater powers, battery heater active). The battery heater is represented as holding the battery at its thermostat mid-band, +7.5 °C, whenever the free solution would be colder, and the heater power needed is read as duty = P/8 W.

*Measurements.* Steady temperatures at 14 thermocouple nodes (six panels, structure, OBC, battery, transceiver, imager, AOCS, propulsion module, iodine reservoir) plus the battery heater duty, with Gaussian noise σ_T = 0.25 K (X5, ±0.5 K read as two standard deviations) and a fixed random seed. The true heater duties are 0 % (hot), 9.99 % (cold) and 45.54 % (survival).

*Book model.* The independent code `analysis/ch13_netlib.py`, with 12 parameter multipliers: ten conductance groups, the internal radiative couplings as one group, and the external emittance of the six body faces. Started from a deliberately wrong set: each conductance multiplier 0.7 or 1.3 (±30 %), the internal radiation ×1.3, and the external emittance ×0.92 (an 8 % error, which is already large for a measured coating). A start of ±30 % is mild for joints. Section 5.6 shows that the conductance of a board stack, and perhaps of a battery mount, can be wrong by a factor of ten before test, and the bounds of ×0.3 to ×3 used in the adjustment below would not contain such an error. Problem 14.8 follows that case through.

*Step 1, code check.* At the true parameters the two codes agree to 2.8 × 10⁻¹² K in temperature and 2.2 × 10⁻¹³ W in heater power. The test article and the model solve the same physics; any disagreement below is parameter error.

*Step 2, statistics before correlation.* Mean error +4.89 K, standard deviation 1.82 K, maximum 9.86 K, 20 of 42 errors above 5 K, worst heater duty error 18.5 percentage points (the model needs no heater in the cold case and only 27.0 % in survival). The mean and duty criteria fail; the standard deviation passes, which shows why the mean must be checked separately. The bias comes almost entirely from the 8 % emittance error, as Figure 14.2 predicts.

*Step 3, adjustment.* Weighted least squares on ln p with bounds ×0.3 to ×3, σ_D set so that the GEVS 5 % duty tolerance counts as two standard deviations. Converged in 8 function evaluations.

*Step 4, statistics after.* Mean error −0.0006 K, standard deviation 0.22 K, maximum 0.57 K, no error above 5 K, worst duty error 0.24 percentage points. All GEVS criteria pass by a wide margin, and the residual scatter equals the measurement noise, as it should when the model is structurally right.

*Result.*

**Table 14.1** — Fitted parameter multipliers (truth = 1) and their standard uncertainty in ln p.

| Parameter | Start | Fitted | 1σ (ln p) |
|---|---|---|---|
| G ±X panels–structure | 1.30 | 1.018 | 0.104 |
| G ±Y panels–structure | 0.70 | 1.003 | 0.080 |
| G +Z panel–structure | 1.30 | 0.935 | 0.109 |
| G −Z panel–structure (imager island) | 0.70 | 0.909 | 0.262 |
| G OBC–structure | 1.30 | 0.969 | 0.077 |
| G battery–+Y panel | 0.70 | 1.010 | 0.043 |
| G battery–structure | 1.30 | 0.962 | 0.195 |
| G imager–−Z panel | 0.70 | 1.045 | 0.088 |
| G transceiver–structure | 1.30 | 0.987 | 0.038 |
| G AOCS–structure | 0.70 | 0.956 | 0.019 |
| (εA) internal, all links | 1.30 | 1.104 | 0.718 |
| ε external, body faces | 0.92 | 1.0007 | 0.0010 |

*[Source: `analysis/ch14_correlation.py`; seed 20261201.]*

*Sanity check.* Eleven of the twelve fitted multipliers lie within two standard deviations of 1. The AOCS mount, at 0.956 with σ 0.019 in ln p, lies 2.4σ away, about what chance gives one parameter in twelve when each has a 5 % chance of falling outside 2σ. The external emittance is recovered to 0.07 %, and its formal uncertainty of 0.10 % agrees with how strongly every sensor responds to it. The internal radiation is recovered to 10 %, but its uncertainty is ±0.72 in ln p, a factor of 2.05 either way: the fit landed close to the truth by luck, and the data would have accepted half or double. The scatter plot of Figure 14.1 shows the before-and-after errors.

![Figure 14.1](figures/out/fig_S2_14_1_scatter.png)

**Figure 14.1** — Model minus measured temperature at the 14 thermocouples of the three synthetic balance cases, before correlation (start set) and after. The shaded band is the GEVS ±1 °C limit on the mean error.

The identifiability analysis explains Table 14.1's weak entries. The condition number of the scaled Jacobian is 1220, and the smallest singular value is 1.28 against 1561 for the largest. The worst-correlated pairs are:

**Table 14.2** — Parameter pairs most correlated after the three-case fit.

| Pair | Correlation coefficient |
|---|---|
| G −Z panel–structure / (εA) internal | −0.991 |
| G ±X panels–structure / (εA) internal | −0.910 |
| G ±X panels–structure / G −Z panel–structure | +0.901 |
| G ±Y panels–structure / (εA) internal | −0.873 |
| G ±X panels–structure / G ±Y panels–structure | +0.871 |
| G ±Y panels–structure / G −Z panel–structure | +0.865 |

*[Source: `analysis/ch14_correlation.py`.]*

The first pair is physical. The −Z panel and imager form an island joined to the structure by 0.04 W/K of titanium and G10 mounts in parallel with a low-emittance back (εA = 0.003 m²) whose linearised conductance is 4σ(εA)T³ = 0.018 W/K at 300 K. Both paths carry heat in proportion to the temperature difference across the island, so in any steady case where that difference is set by the same heat flow, raising one and lowering the other gives the same temperatures. The data see only the sum.

### 14.3.3 Separating a correlated pair

Two parameters with the same steady signature can be separated by a case that changes their relative weight. Radiation scales with T³ and conduction does not, so a case at a very different temperature helps a little; a case that drives heat through the island much harder helps more.

The designed fourth case repeats the cold operational case with an extra 3 W test heater on the −Z face only. It raises the island's temperature difference relative to the rest of the spacecraft without changing anything else. Refitting with four cases reduces the uncertainty of the −Z conductance from 0.262 to 0.167 in ln p and that of the internal radiation from 0.718 to 0.590, and lowers the condition number from 1220 to 1098. The correlation between the two stays high (−0.985), because the internal-radiation parameter still lumps seven links of which only one touches the island. For test design this means that to correlate a specific conductance, the engineer puts a test heater where it drives heat through that conductance and through no other uncertain path, and gives the internal-radiation links their own parameter if they matter.

Do they matter? Section 14.4 answers that by propagating the fitted uncertainty to the flight predictions.

### 14.3.4 Transient correlation

Steady balance cases identify conductances and emittances; they say nothing about capacitances, which appear only when temperatures change. A transient phase, such as the cool-down between two balance cases or a heater switched on in a stable case, adds that information. The method is the same least-squares fit, with residuals over time samples instead of steady values, and an integrator in place of the steady solver. Because capacitances are usually well known from masses and specific heats, transient correlation is most useful for checking them and for identifying conductances whose steady signature is weak. Section 14.5 applies it to flight data, where every orbit is a transient test.

Over-fitting is the main risk in transient correlation: a model with enough free parameters can follow any trace. Three habits limit it. Fit only parameters chosen by Section 14.3.1. Hold back part of the data (a case, or the second half of a trace) and check the prediction there. And prefer a physical explanation for every adjustment larger than the parameter's pre-test uncertainty; a contact conductance that has to triple to fit the data usually points at a missing path.

## 14.4 From test model to flight model

The correlated test model is converted to the flight model by changing the configuration back, and only the configuration: deploy the wings and restore their hinges (0.05 W/K instead of the 1.0 W/K stowed contact), remove the shroud, the test heaters and the zero-Q guards, and put back the orbital environment and attitude. Every conductance, emittance and capacitance keeps its correlated value. The flight predictions are then made for the design cases of Chapter 11 with the post-correlation uncertainty, 5 K (X2), instead of 10 K.

That 5 K is a policy number; the fit does not produce it. It is useful to compare it with what the fit itself says about the flight predictions.

**Worked example 14.2 — Flight-prediction uncertainty from the fitted parameters**

*Inputs.* The fitted multipliers and their covariance from Worked example 14.1; the flight network (wings deployed) in the hot case, β −31.2°, orbit-average inputs; output temperatures of the OBC, battery and imager.

*Method.* Linearise the flight prediction with respect to ln p by central differences (G_f, 3 × 12), then propagate the covariance: $\mathbf{\Sigma}_T = \mathbf{G}_f \mathbf{\Sigma}_p \mathbf{G}_f^{\mathsf T}$.

*Result.* Two standard deviations: OBC 0.33 K, battery 0.43 K, imager 0.47 K. The fitted model differs from the truth by −0.05, −0.12 and −0.17 K in these predictions. The start set, before correlation, was wrong by +4.31, +5.25 and +7.57 K.

*Sanity check.* The poorly identified internal radiation barely matters for flight: its column in G_f is small for the same reason its column in S was small. A parameter that the test cannot see is one whose uncertainty the flight prediction does not feel, provided the flight configuration does not route heat through it much more strongly than the test did.

*[Source: `analysis/ch14_correlation.py`.]*

The formal 2σ of under half a kelvin is far below the 5 K policy, and that is expected, because the formal number assumes the model's structure is exactly right. It covers parameter error only. Real flight predictions also carry errors the test cannot reveal: the orbital environment (albedo and OLR variability, Chapter 2), the dissipation by mode (what the units actually draw), the change from stowed to deployed wings, and the node breakdown itself. The 5 K post-correlation uncertainty is meant for those. A project that wanted to reduce it further would need flight data, which is the subject of the next section.

The correlated model is delivered with a report: the model, its parameter values before and after, the statistics per case, the sensitivity and identifiability analysis, and the list of adjustments with a physical reason for each. ECSS-E-ST-31-04C governs the data exchange format so that the model outlives the tool it was built in [ECSS-E-ST-31-04C].

## 14.5 In-orbit correlation from telemetry

Every orbit is a thermal test that nobody has to pay a chamber for. The eclipse is a step change in absorbed heat that lasts a third of an orbit; the panels cool, the structure follows more slowly, and the heaters switch. Housekeeping telemetry records it all, at a rate set by the packet budget. For EOSAT-1 the TCS housekeeping structure (SID 3) carries the six panel temperatures, the OBC, the battery and the FPA every 60 s, packed as 16-bit integers in hundredths of a kelvin (`telemetry/hk_structures.yaml`). That is 94 samples per orbit, about 33 of them in eclipse at β −31.2°.

What flight data can identify differs from what a balance test can. The absorbed fluxes are no longer controlled, so external emittance and absorptance are now uncertain inputs rather than known ones. On the other hand, the transient carries capacitance and conductance information that steady cases lack, and the spacecraft runs through its real modes, heater cycles and seasons.

**Worked example 14.3 — Fitting panel conductances from eclipse transients**

*Flight data.* The simulator's network code flying the nominal case (cooler off), nadir pointing, β −31.2°, nominal environment, battery heater on its thermostat, with sun, albedo and Earth IR computed by the simulator's own flux routine. After eight orbits to settle, three orbits are sampled at 60 s at the eight published nodes 0x0400–0x0407; each sample gets σ = 0.25 K of noise and is quantised to 0.01 K, as SID 3 would carry it: 284 samples per sensor.

*Model.* `analysis/ch13_netlib.py` in the same case, with four conductance groups free (±X panels, ±Y panels, +Z panel, OBC mount), started at ×1.3, ×0.7, ×1.3, ×0.7.

*Method.* Least squares over all samples, with the model run to its periodic state for each trial and interpolated to the sample times.

*Result.* Before: mean error +0.19 K, standard deviation 1.55 K, maximum 5.26 K; the −Y panel has an RMS error of 1.94 K and the −Z panel, whose conductance was not perturbed, 0.23 K. After 29 evaluations: mean +0.02 K, standard deviation 0.254 K, maximum 0.96 K, every node's RMS equal to the injected noise. Fitted multipliers 1.000, 0.995, 0.994 and 1.011, with formal uncertainties of 0.001–0.003 in ln p.

*Sanity check.* At the true parameters the model's residuals are already at the noise level (standard deviation 0.260 K, mean +0.032 K), which confirms the two codes agree in transient as they did in steady state. The fitted +Z and OBC multipliers both lie 4.3 formal standard deviations from 1, and the −Y multiplier 2.1: the formal uncertainty is too small, because a residual of a few hundredths of a kelvin from the two integrators' different time steps is treated as information. Model-form error of this size, about 1 % in a conductance, sets the real floor of in-orbit correlation; it is invisible in the formal statistics. The same noise reaches the correlations between parameters. The covariance the script reports, built from the optimiser's last finite-difference Jacobian, puts the +Z and OBC multipliers at a correlation of 1.000, which would mean the data cannot separate them; a Jacobian recomputed at the solution does not reproduce it. A formal statistic from a fit to a numerically noisy model should be recomputed with a step larger than the noise before anyone reads a conclusion into it.

*[Source: `analysis/ch14_inflight.py`.]*

![Figure 14.3](figures/out/fig_S2_14_3_inflight.png)

**Figure 14.3** — In-orbit correlation from 60 s housekeeping: −Y and +X panel temperatures over one orbit of simulated telemetry, the starting model (±30 % on four conductances) and the fitted model. Eclipse shaded.

The figure shows where the information lies. In sunlight the −Y panel is near equilibrium with its absorbed heat, and the starting model's error is a nearly constant offset that a wrong absorptance could equally explain. In eclipse the panel cools at a rate set by C/(G + 4εσAT³), and the shape of the cooling curve fixes G. A fit that used only sunlit samples would trade conductance against absorptance; the eclipse breaks the tie, as the designed balance case did in Section 14.3.3.

In practice, in-orbit correlation adds three difficulties the example avoids. The dissipation is not known exactly: EOSAT-1 telemeters line currents, so the loads per node can be reconstructed, but each line's split between nodes (`tcs.yaml network.dissipation`) is itself an estimate. The environment varies from orbit to orbit with clouds and surface, so a single orbit is noisy; fitting a week of orbits averages it. And the sensors are the flight thermistors, whose accuracy (X5) and placement were chosen for monitoring, which is why comparing them with the test thermocouples during the balance test (Section 13.4) pays off later.

### 14.5.1 Trending

Once correlated, the model becomes a reference against which the mission's data are trended. The quantity trended is the residual, telemetry minus model, for each node, averaged over an orbit or a day. Seasonal changes in β and solar distance move the panel temperatures by one to two kelvin, in opposite directions on the sun side and the other faces (Chapter 15), but the model follows them, so the residual stays flat while the spacecraft is healthy. A residual that drifts slowly upward on the sunlit faces is the signature of rising solar absorptance; one that steps at a mode change points at a dissipation error; one that appears on a single node after a manoeuvre suggests a mechanical change, such as a loosened joint. Chapter 15 takes these signatures into operations.

## 14.6 EOSAT-1: what a real correlation campaign needs

The worked examples used a test article whose structure matches the model exactly, so correlation could succeed completely. A real EOSAT-1 campaign would differ in ways worth planning for:

- **Data set.** The three balance cases of Section 13.7 plus the designed −Z case, with heater powers measured and 28 thermocouples. The fourth case costs about 11 chamber hours and is the cheapest way to separate the imager island's conductance from the internal radiation.
- **Parameters.** The ten conductance groups and the external emittance of Table 14.1, plus separate parameters for the −Z low-emittance back and for the OBC's internal radiation if the island and the OBC's cold-case margin justify them.
- **Criteria.** GEVS §2.6.4.5, with the prediction differences above 3 °C assessed before any adjustment.
- **Reserved check.** One balance case or a transient segment held out of the fit and predicted.
- **Flight follow-up.** Fit the panel and OBC conductances from the first weeks of housekeeping as in Worked example 14.3, compare with the test values, and trend the residuals for the rest of the mission.

Open question Q8 of the plan asks whether a real CubeSat thermal-vacuum data set could replace the synthetic one; until then, the simulator-as-article exercise is the book's correlation case, and its known answer is what makes it a fair teaching tool.

## Summary

Correlation adjusts a thermal model's uncertain parameters until its predictions match a thermal-balance test within criteria: under GEVS, mean error within ±1 °C, standard deviation below 2.5 °C, errors over 5 °C justified, heater duties within 5 %. Parameters are chosen by uncertainty, influence and distinguishability, read from the sensitivity matrix. For EOSAT-1 the external emittance dominates every node's response, local conductances mainly move their own node, and the internal radiation barely shows. A synthetic correlation against the simulator's own network code took the model from a +4.89 K mean error and 18.5-point duty error to −0.0006 K and 0.24 points, recovering eleven of the twelve parameters within two standard deviations, while the internal radiation remained uncertain to a factor of two because it trades against the imager island's mounts. A designed case with a heater on the −Z face reduces that ambiguity. The fitted parameters predict flight temperatures to under 0.5 K (2σ) for parameter error alone; the 5 K post-correlation policy covers model-form and environment errors the test cannot reach. Housekeeping at 60 s identifies panel conductances from eclipse transients to about 1 %, a limit set by model-form error, since the noise averages out over hundreds of samples.

## Problems

**14.1** A balance case gives these model-minus-test errors at ten sensors (K): 1.8, −0.6, 2.4, 0.9, −1.1, 3.6, 0.2, 1.5, −0.4, 5.6. The model's heater duty is 52 % against 47 % measured. Compute the GEVS statistics and state which criteria pass.

**14.2** In Worked example 14.1, which two parameters are most correlated, and with what coefficient? Show physically why both fit equally well, and quantify how much the designed −Z heater case improves the uncertainty of each.

**14.3** In the cold operational balance case the battery is held at +7.5 °C with a heater duty of 9.99 % of 8 W, while the +Y panel reads +1.57 °C and the structure +7.14 °C. With the battery's internal heat at 0.7 W and its structure mount fixed at 0.05 W/K, find the conductance of its +Y mount. How much does a +0.5 K error in the +Y panel reading change the answer?

**14.4** The fitted model predicts the flight hot-case OBC, battery and imager temperatures with 2σ uncertainties of 0.33, 0.43 and 0.47 K. Why is the post-correlation uncertainty applied in design still 5 K? List the error sources it covers.

**14.5** How many TCS housekeeping samples does EOSAT-1 return per orbit at 60 s, and about how many fall in eclipse at β −31.2° (eclipse fraction 0.354)? Why are the eclipse samples worth more than the sunlit ones for fitting conductances?

**14.6** After the three-case fit, the external emittance has a 1σ uncertainty of 0.0010 in ln p and the internal radiation 0.72. Express the latter as a multiplicative factor and explain the difference using Figure 14.2.

**14.7** Propose a balance case that would separate the battery's +Y mount from its structure mount, and explain which sensor carries the information.

**14.8** Suppose the real OBC-to-structure conductance were 0.06 W/K, a tenth of the 0.6 W/K the model starts from (finding S2-DR-20). (a) Could the adjustment of Worked example 14.1, with its bounds of ×0.3 to ×3, reach the true value? (b) Which measurement would show the error before any fitting, and how large would it be with the OBC dissipating 3 W and a radiative coupling of 0.0543 W/K?

### Answers

**14.1** Mean +1.39 K (fails ±1.0 °C); standard deviation 2.08 K (passes < 2.5 °C); one error above 5 K (5.6 K, must be justified); duty error 5 points (at the limit; fails "within 5 %" if read strictly).
**14.2** G of the −Z panel mount and the internal radiation, −0.991. Both are parallel paths across the imager island. With the fourth case, 1σ in ln p falls from 0.262 to 0.167 (−Z mount) and from 0.718 to 0.590 (internal radiation).
**14.3** P_heater = 0.799 W; G = (0.799 + 0.7 − 0.05 × 0.36)/5.93 = 0.250 W/K, the configured value. With the +Y panel reading 0.5 K high, G = 0.273 W/K (+9 %).
**14.4** The 0.33–0.47 K covers parameter error with a structurally exact model. The 5 K covers environment variability (albedo, OLR, β, solar distance), dissipation by mode, the test-to-flight configuration change (wings, harness), node breakdown and unmodelled paths.
**14.5** 94.5 samples per orbit, about 33 in eclipse. In sunlight a conductance error looks like an absorptance error; the eclipse cooling rate depends on C/(G + 4εσAT³) alone.
**14.6** A factor of 2.05 either way. The internal-radiation column of the sensitivity matrix is small for every sensor, while the emittance column moves every node by 5–7 K per 10 %.
**14.7** One possible answer: repeat a stable cold case with an extra heater on the +Y face. The +Y mount then carries more heat than the structure mount, and the battery heater duty (not the battery temperature, which is held) carries the information.
**14.8** (a) No. A factor of 0.1 lies outside the lower bound of 0.3, so the fit would stop at 0.18 W/K and spread the remaining error over other parameters; the bounds must cover the range of the finding, 0.03 to 0.6 W/K, a factor of 0.05. (b) The OBC thermocouple in any case with the OBC powered: its rise above the structure would be 3/(0.06 + 0.0543) = 26.2 K against the 4.59 K predicted, an error of 21.7 K that no other parameter of the model can produce at that sensor alone.

## References

- [ECSS-E-ST-10-02C] ECSS, *Verification*, Rev.1, 2018.
- [ECSS-E-ST-31C] ECSS, *Thermal control general requirements*, 2008.
- [ECSS-E-ST-31-04C] ECSS, *Exchange of thermal analysis data*, 2018.
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 2021.
- EOSAT-1 configuration `sim/configs/eosat1/subsystems/tcs.yaml`, `telemetry/hk_structures.yaml`; simulator module `sim/packages/smo-simulator/src/smo_simulator/models/thermal_network.py`; `docs/plan_2026-11/THERMAL_MODEL.md`.

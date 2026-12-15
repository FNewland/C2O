# Chapter 11 — Worst cases, uncertainty and margins

> **Recommended background.** Chapter 2 (environments and β), Chapter 3 (BOL and EOL properties), Chapter 6 (the network model) and Chapters 8–10 (the hardware whose margins are checked here). The margin rules come from ECSS-E-ST-31C, ECSS-E-ST-10-03C and GSFC-STD-7000B (GEVS) §2.6, with the GSFC design rules (GSFC-STD-1000) for the NASA view; the environment statistics behind the cases come from NASA/TM-2001-211221. Chapter 13 turns the margins into test temperatures.

A thermal model predicts one temperature history for one set of inputs. A design review needs something else: confidence that every unit stays within its allowable range in every credible situation, despite inputs nobody knows exactly. Getting from the first to the second is a three-step discipline. Build design cases that bracket the credible situations, each one pushing every input in the same adverse direction for the unit being checked. Attach an uncertainty to the predictions that reflects how well the model is known. Then compare the widened predictions with the allowable ranges and report the difference as margin.

The chapter teaches each step on EOSAT-1 and ends with the margin table that would go to its critical design review. Six rows of that table are negative, and they group into three findings. Two were already visible in the simulator's own runs: the imager's survival in a cold load shed and the FPA cooler in hot-case imaging. The third, the battery's charge limit when heater lines are shed, comes from the fault-management analysis of Chapter 9; and the case construction itself shows that the imager's hot margin is consumed by the uncertainty when end-of-life properties are applied. The chapter treats each as a review finding, with options, as a thermal engineer would.

## Learning outcomes

By the end of this chapter you will be able to:

1. Define hot and cold design cases by stacking environment, season, attitude, dissipation and optical properties, choosing each input's adverse value for the unit being checked, and justify each choice.
2. Apply the ECSS chain of temperatures (predicted, design, acceptance, qualification) and its GEVS equivalent to EOSAT-1's units, including heater-controlled units.
3. Run one-at-a-time sensitivity and Monte Carlo analyses on a thermal network, and explain the difference between uncertainty and margin and between a deterministic stack and a percentile.
4. Produce a margin table for a design review, with its findings and their options.

---

## 11.1 Building the cases

A design case is a complete set of model inputs chosen so that one or more units reach their extreme temperature. Hot cases maximise heat input and minimise rejection; cold cases do the opposite. Each case is built from a small number of independent choices, and the discipline is to make each choice deliberately and record why.

### 11.1.1 Environment and season

A LEO spacecraft's environment is set by the solar flux, the albedo and the outgoing longwave radiation (OLR). The solar flux follows the Earth's distance from the Sun: 1414 W/m² at perihelion in early January and 1322 W/m² at aphelion in early July, from 1361 W/m² at 1 AU and an eccentricity of 0.0167 [TFAWS-2023]. Albedo and OLR vary with latitude, surface, cloud and time, and the extreme values a node experiences depend on how long the node averages them, which is its thermal time constant. Anderson, Justus and Batts tabulated these statistics from Earth Radiation Budget Experiment data by inclination and averaging time [TM-2001-211221]; Rickman's TFAWS short course tabulates the albedo range widening from about 0.18–0.24 over 24 hours to 0.06–0.50 over 16 seconds [TFAWS-2023]. Chapter 2 develops the case selection in full and proposes re-sourcing EOSAT-1's hot and cold sets to the TM tables [EXTENSION X4].

This chapter uses the environment sets the simulator already carries: nominal 1361 W/m², albedo 0.30, OLR 237 W/m²; hot 1414 W/m², 0.35, 261 W/m²; cold 1322 W/m², 0.25, 218 W/m² (`simulation.yaml`, THERMAL_MODEL.md §4). They are orbit-average values, appropriate for the slow nodes whose margins dominate the table (the structure at 2867 J/K, the battery with a 30-minute time constant, the imager island with 1.7 hours). Their source is a closed handbook, which is why Chapter 2 replaces it; the uncertainty analysis of §11.2 perturbs albedo by ±0.03 and OLR by ±12 W/m² around them to represent the residual.

The season enters through β as well as through the solar flux. EOSAT-1's Sun-synchronous orbit keeps β between −31.2° and −20.8° all year (NUMBERS H1). In the nominal nadir attitude, the larger |β| gives the larger orbit-average absorbed heat on the body (62.65 W against 61.94 W, NUMBERS H3), because it puts more sun on the −Y face and shortens the eclipse. The smaller |β| gives the longest eclipse (34.9 minutes at −20.8°, against 33.3 minutes at −31.2°, cylindrical shadow). So:

- **Hot cases** take β = −31.2° with the hot environment.
- **Cold cases** take β = −20.8° with the cold environment.

Strictly, the two extremes of β and of solar flux do not coincide in date, so combining them adds conservatism. It is common practice to combine them in early design and to relax the combination only if margins are short and the date-by-date analysis shows it is safe.

### 11.1.2 Attitude and mode

Attitude decides which faces see the Sun and the Earth, and mode decides which units dissipate. For EOSAT-1 four attitude-and-mode combinations matter:

- **Nominal nadir hold with imaging.** −Z at nadir, the Sun sweeping the ±X and +Z faces and lighting −Y at β. The hot operational case puts the imager in IMAGING for the whole orbit with the FPA cooler and the transmitter on, which is the simulator's "hot case" and an abuse case: the mission plans short captures, but nothing on board prevents a long one.
- **Nominal nadir hold, cooler off.** The power-budget "nominal" profile of 23.1 W (OBC 6 W, receiver 1.5 W, AOCS 9 W, imager idle 2.4 W, plus the unattributed residual of the measured bus load), which is the cold operational case when combined with the cold environment.
- **Safe mode (COARSE_SUN).** +X at the Sun, payload and cooler off, AOCS on. Its cold variant uses the cold environment.
- **Load shed (survival).** Only the OBC and receiver powered (7.7 W), the AOCS line off so the body drifts (modelled as tumbling), with the heater lines either kept on under thermostat or shed.

The roll of the spacecraft about the Sun line in safe mode is not defined by EOSAT-1's configuration in a form the harness can use; the harness puts the orbit-normal component of the body frame on +Z [ASSUMPTION]. The simulator engine, which flies the real AOCS law, gives a safe-mode structure 8 K colder and an imager 8 K warmer than the harness in the nominal environment (Chapter 12, §12.4). The safe-mode results below are therefore less certain than the others, and their uncertainty is larger than the 10 K applied to all cases.

### 11.1.3 Dissipation

Internal dissipation is often the largest single term in a small spacecraft's balance. EOSAT-1's bus moves by about 0.86 K per watt of internal dissipation at fixed attitude (Chapter 12, WE12.2), so a 10 % error in a 23 W load is a 2 K error in the bus temperature. Each case takes its dissipation from the EPS line loads it would actually see, mapped to the nodes that carry them (`tcs.yaml network.dissipation`): half the 6 W OBC line in the OBC node and half in the power electronics on the structure; the cooler's 15 W on the structure through its rejection strap; 85 % of the transmitter's DC power in the transponder (the rest leaves as RF). Hot cases take the highest credible load (the abuse case above); cold cases the lowest that the mode allows. Heater power is not an input: the network computes it from the thermostats.

One modelling choice belongs here because it acts like a dissipation term. The simulator subtracts each solar-cell face's full maximum-power output from that face's absorbed heat, whatever the load. A spacecraft whose battery is full cannot deliver that power anywhere, and the surplus stays on board as heat (§9.5.1; finding S2-DR-12 in Chapter 12). Because the simulator's convention is colder, it is the conservative choice for cold cases, and an energy-conserving convention (the array delivers only what the loads use) is the conservative choice for hot cases. The EOSAT-1 cases below make that choice per case.

### 11.1.4 BOL and EOL properties

Coatings degrade in orbit, mostly by a rise in solar absorptance under ultraviolet, atomic oxygen and contamination. Cold cases therefore use beginning-of-life (BOL) absorptance and hot cases end-of-life (EOL) [HB31-P6]. EOSAT-1's configuration holds a single set of properties. This volume proposes an EOL shift for the Z-93 white areas from Kauder's coating reference [TP-2005-212792], but until that table has been read the shift is a placeholder of +0.05 [EXTENSION X3; ASSUMPTION: provisional]. The hot case below applies it, and reports the effect separately so that the eventual value can be substituted without rerunning the reasoning. Applied to the Z-93 fractions of every face, it raises the −Z radiator's area-weighted absorptance from 0.28 to 0.32.

### 11.1.5 Worked example WE11.1: the EOSAT-1 design cases

**Inputs.** As above; the full network of `tcs.yaml`; the case table of Figure 11.1.

**Method.** The volume's network harness (`analysis/ch09_harness.py`), 18 orbits to a periodic steady state, statistics from the last orbit and heater duty from the last three. Script `analysis/ch11_cases.py`.

![Figure 11.1](figures/out/fig_S2_11_1_cases.png)

**Figure 11.1** — EOSAT-1 design-case matrix. Hot cases (red) combine the hot environment, the larger |β|, the nadir hold with continuous imaging, EOL properties and the energy-conserving array convention; cold cases (blue) combine the cold environment, the smaller |β|, BOL properties and the simulator's array convention. P_int includes heater power.
*[Source: `analysis/ch11_cases.py`.]*

**Results.**

**Table 11.1** — Predicted temperatures in the EOSAT-1 design cases, orbit minimum / mean / maximum in °C (calculated; `analysis/ch11_cases.py`).

| Node | HOT-OP | COLD-OP | SAFE-C | SURV-ON | SURV-OFF |
|---|---|---|---|---|---|
| Battery | +19.5 / +22.4 / +25.1 | +5.0 / +7.7 / +10.1 | +4.9 / +7.1 / +10.1 | +5.0 / +7.3 / +10.1 | −15.3 / −12.6 / −9.6 |
| Battery heater duty | 0 % | 17 % | 18 % | 53 % | lines off |
| OBC | +28.1 / +34.4 / +40.0 | +6.7 / +12.3 / +17.2 | +4.7 / +10.7 / +16.7 | −8.2 / −3.3 / +1.4 | −12.2 / −7.4 / −2.7 |
| Imager | +38.5 / +39.5 / +40.5 | +6.8 / +7.5 / +8.2 | −30.7 / −29.7 / −28.8 | −28.3 / −27.0 / −25.7 | −30.5 / −29.2 / −27.8 |
| Transponder | +30.1 / +37.0 / +43.0 | +3.4 / +9.5 / +14.8 | +1.4 / +8.0 / +14.3 | −11.5 / −6.1 / −1.0 | −15.6 / −10.2 / −5.1 |
| AOCS units | +33.9 / +38.8 / +43.6 | +12.2 / +16.7 / +20.9 | +10.2 / +15.1 / +20.2 | −11.9 / −8.0 / −4.0 | −15.9 / −12.1 / −8.1 |
| Structure | +21.7 / +29.8 / +36.3 | +0.5 / +7.7 / +13.6 | −1.5 / +6.1 / +12.9 | −14.3 / −8.0 / −2.3 | −18.4 / −12.1 / −6.4 |
| Propulsion module | +16.7 / +25.8 / +40.0 | −2.9 / +5.4 / +19.0 | −5.7 / +1.1 / +6.6 | −15.2 / −9.3 / −3.8 | −18.9 / −13.0 / −7.6 |
| Deployable wing (+Y) | −41.3 / +22.6 / +65.6 | −48.1 / +14.9 / +56.8 | −48.5 / +17.4 / +59.9 | −55.4 / −12.0 / +14.8 | −55.7 / −12.3 / +14.6 |
| P_int (W) | 41.2 | 24.5 | 17.9 | 12.0 | 7.7 |

The EOL absorptance shift adds 0.9 K to the imager and 0.8 K to the OBC maximum in the hot case (HOT-OP against the same case with BOL properties). The FPA cooler's achievable temperature in HOT-OP is +6.7 °C (+5.8 °C with BOL properties), against its −15 °C setpoint.

The propulsion module swings much further than any other internal node: 23.3 K over the hot orbit and 22.0 K over the cold operational orbit, with no thruster firing in any case. The iodine unit's body is 600 J/K on a 1.0 W/K link to the −X panel (the doubler of the iodine baseline) and 0.4 W/K to the structure, so it follows the −X panel through the orbit; the former monopropellant module, 1830 J/K on 0.7 W/K, swung by 6.5 K in the same hot case. The orbit mean barely moved (+25.8 °C against +27.3 °C), but the hot maximum rose from +31.0 to +40.0 °C, and that maximum is what the margin of §11.4 uses.

**Sanity checks.** (1) The cold-case battery minimum is the thermostat ON point in every case where the heater line is powered, as it must be when the heater has authority (SAFE-C undershoots it by 0.1 K between thermostat samples). (2) SURV-OFF reproduces the simulator engine's cold-season load shed (structure −11.4 °C mean, OBC −6.7 °C, battery −10.9 °C, OBC_THERMAL_ANALYSIS §8.1) within 1.7 K; the harness runs at β −20.8° and the engine at −30.4°, and WE9.2 shows the β effect on these nodes to be about 0.5 K. (3) The ordering is right: SURV-OFF is colder than SURV-ON everywhere except the imager, which is isolated from the heated battery and changes by only 2 K. (4) The wing swings by over 100 K in every case, as a 963 J/K plate on 0.05 W/K hinges should.

---

## 11.2 Uncertainty

### 11.2.1 Sources and size before and after correlation

A prediction's uncertainty is the range within which the real temperature is expected to fall, given the inputs used. Its sources fall into four groups:

1. **Physical properties**: optical properties (measured to ±0.02 at best, Chapter 3), conductances (the contact conductance of a metal joint is rarely known to better than a factor of two before test; for boards on spacers and for spring clips, correlated models have moved by one to two orders of magnitude, as when a daughterboard-to-card-guide joint on one flown CubeSat was tuned from 1.07 to 0.02 W/K [MASON-MINXSS; to be confirmed against the paper]; Chapter 5 §5.6 and finding S2-DR-20), capacitances.
2. **Environment**: the residual uncertainty of albedo and OLR around the case values, and the variability of β and solar flux within a season.
3. **Dissipation**: the difference between the budgeted and the real power of each unit, and its distribution inside the unit.
4. **Modelling**: node breakdown, the lumping of gradients, view-factor approximations, the attitude law, and choices such as the array convention.

ECSS-E-ST-31C does not normally allow an uncertainty below 10 K before the model has been correlated with a thermal-balance test, as D1 summarises the standard [ECSS-E-ST-31C]. After correlation, GEVS applies a 5 °C uncertainty margin [GEVS]. EOSAT-1 adopts 10 K now and 5 K after the correlation of Chapter 14 [EXTENSION X2]. A fixed allowance like this is the industrial practice for small programmes; the sensitivity and Monte Carlo analyses below are how a thermal engineer checks whether the allowance is adequate for a particular model.

### 11.2.2 Sensitivity and Monte Carlo

**One-at-a-time sensitivity** varies one input (or group of inputs) to each end of its range with all others nominal and records the change in each output. Plotted as a tornado chart, it ranks the inputs by influence and shows which direction of each is adverse for each output. It ignores interactions and says nothing about how likely the extremes are.

The **deterministic stack** sets every input at the end that is adverse for the output in question and runs the model once. It is the classical worst case: every input wrong in the same direction at the same time.

**Monte Carlo** draws every input at random from its distribution, runs the model $N$ times and reads percentiles from the output distribution. With independent inputs it shows how unlikely the deterministic stack is. Its statistical precision is limited by $N$: the uncertainty of the $p$-quantile estimate can be bounded with the binomial distribution of the number of samples below it, and the confidence interval narrows only as $1/\sqrt{N}$. With $N$ = 2000 the 95th percentile is the 1900th ordered sample, and its 95 % confidence interval runs between about the 1881st and the 1919th.

A useful check links the two: for independent inputs with uniform distributions, each input's contribution to the output variance is about $\left(\Delta^+ - \Delta^-\right)^2 / 12$, with $\Delta^\pm$ the one-at-a-time output changes at the two ends, and the root-sum-square of the contributions estimates the Monte Carlo standard deviation. It is only an estimate, because the tornado varies whole groups of inputs together while the Monte Carlo varies each member independently, which lets some of them cancel.

### 11.2.3 Worked example WE11.3: sensitivity and Monte Carlo on EOSAT-1

**Inputs.** Two cases: HOT-OP (outputs: OBC and imager maxima) and SURV-ON (outputs: OBC and imager minima, battery heater duty). Uncertain inputs and ranges, all uniform [ASSUMPTION: ranges for a pre-correlation model]:

**Table 11.2** — Uncertain inputs for the EOSAT-1 sensitivity and Monte Carlo analyses.

| Group | Members | Range |
|---|---|---|
| G_own | conductors touching the output's unit | × 0.8 to 1.2, each |
| G_rest | all other conductors | × 0.8 to 1.2, each |
| R_int | internal radiative couplings (εA)_eff | × 0.8 to 1.2, each |
| α | area-weighted solar absorptance per external node | ± 0.02 |
| ε | area-weighted IR emittance per external node | ± 0.02 |
| albedo | case value | ± 0.03 |
| OLR | case value | ± 12 W/m² |
| P_int | every internal load, one common factor | × 0.9 to 1.1 |

**Method.** Tornado: each group at each end with all members together (16 runs per output). Deterministic stack: every group at its adverse end for that output. Monte Carlo: 2000 independent draws per case. To keep the 4000 runs affordable the orbit is resolved in 120 steps instead of 360; at nominal inputs this shifts the extremes by 0.2 to 0.3 K, a resolution error recorded with the results. Script `analysis/ch11_monte_carlo.py` (seeded, so it reproduces exactly).

**Results.**

![Figure 11.3](figures/out/fig_S2_11_3_tornado.png)

**Figure 11.3** — One-at-a-time sensitivities of four EOSAT-1 outputs. Red: input group at the upper end of its range; blue: lower end. Duty is in percentage points.
*[Source: `analysis/ch11_monte_carlo.py`, key `tornado`.]*

The tornado ranks internal dissipation first for both hot outputs: ±10 % moves the OBC maximum by ±2.7 K and the imager maximum by ±3.7 K. Emittance (±1.4 to 1.5 K on the OBC) and absorptance (±1.3 K) follow for the OBC, and OLR and emittance (about ±1.2 and ±1.1 K) and the imager's own mounts (+1.0 / −0.7 K) for the imager. For the cold imager the other conductors lead (+1.2 / −1.3 K), because the island is fed by the structure, followed by absorptance (±1.2 K), emittance and OLR. The OBC minimum in SURV-ON is clamped by its own heater at −10 °C, so its sensitivities are small and one-sided. The battery duty varies by at most 9 points across all groups; its tornado is ragged because the duty of a thermostat cycling three or four times an orbit changes in steps even when averaged over three orbits.

**Table 11.3** — Deterministic stack against Monte Carlo (N = 2000), EOSAT-1 (calculated; `analysis/ch11_monte_carlo.py`).

| Output | Nominal inputs | Monte Carlo mean (σ) | Monte Carlo P95 or P5 [95 % CI] | Deterministic stack | Stack − percentile |
|---|---|---|---|---|---|
| OBC max, HOT-OP | +39.7 °C | +39.7 (1.78) | P95 +42.6 [+42.5, +42.7] | +48.2 °C | 5.7 K |
| Imager max, HOT-OP | +40.3 °C | +40.3 (2.35) | P95 +44.0 [+43.9, +44.2] | +49.4 °C | 5.4 K |
| Imager min, SURV-ON | −28.5 °C | −28.6 (1.09) | P5 −30.4 [−30.5, −30.3] | −34.5 °C | 4.1 K |
| OBC min, SURV-ON | −8.5 °C | −8.4 (1.10) | P5 −10.0 [−10.0, −10.0] | −10.0 °C | 0.0 K |
| Battery duty, SURV-ON | 56 % | 54 % (4.7) | P95 62 % [62, 62] | 76 % | 14 points |

![Figure 11.4](figures/out/fig_S2_11_4_mc.png)

**Figure 11.4** — Monte Carlo distributions (2000 runs per case) for four EOSAT-1 outputs, with the result at nominal inputs, the 95th (or 5th) percentile and the deterministic stack.
*[Source: `analysis/ch11_monte_carlo.py`, key `mc`.]*

**Sanity checks.** (1) The Monte Carlo means agree with the nominal-input results within 0.13 K for every temperature output, as they should for inputs that enter almost linearly and are drawn symmetrically. (2) The root-sum-square estimate from the tornado gives σ = 2.06 K for the OBC maximum and 2.46 K for the imager maximum, against 1.78 and 2.35 K from the Monte Carlo; the estimate is higher, as expected, because the tornado moves each group's members together. (3) The deterministic stack lies beyond every one of the 2000 samples for the hot outputs and the imager minimum, which is what "every input adverse at once" should mean for eight independent groups.

**Adequacy of the 10 K allowance.** For the hot outputs the 95th percentile lies 2.9 K (OBC) and 3.7 K (imager) beyond the nominal prediction, and the deterministic stack 8.6 and 9.1 K beyond. The 10 K pre-correlation uncertainty therefore covers the stack of the parameter uncertainties considered here with about 1 K to spare, but leaves little room for modelling errors that the parameter set does not represent, such as the attitude law (the 8 K safe-mode difference of §11.1.2) or the array convention (up to 6 K, S2-DR-12). It follows that the 10 K value is not conservative for EOSAT-1's safe-mode predictions until the attitude law is resolved, and that the thermal-balance test of Chapter 13 must include a case that exercises the array convention, so that the correlation can settle it.

The battery duty shows the other side of the stack. Its deterministic stack, 76 %, breaks the 70 % rule; its 95th percentile, 62 %, does not. Which number the review uses is a policy decision. GEVS writes its 70 % rule on the worst-cold-case prediction [GEVS], and the stack is a defensible reading of that. On this reading the configured 8 W heater has no reserve once every parameter is adverse, which reinforces the recommendation of S2-DR-08 (keep the battery heater out of the load-shed duty limits).

---

## 11.3 Margins: the ECSS chain and GEVS margins

### 11.3.1 The ECSS chain

ECSS-E-ST-31C builds a chain of temperature ranges outwards from the prediction [ECSS-E-ST-31C], and ECSS-E-ST-10-03C sets the test margins at the end of it [ECSS-E-ST-10-03C]. As this volume applies it [EXTENSION X2]:

1. **Calculated (predicted) range**: the extremes over all design cases.
2. **Design range**: the predicted range widened by the uncertainty, 10 K each side before correlation and 5 K after.
3. **Acceptance range**: the design range widened by the acceptance margin, 5 K.
4. **Qualification range**: the acceptance range widened by a further 5 K.

The **requirement** is that the design range lies inside the unit's allowable range; the difference is the **margin**. The acceptance and qualification ranges then become the unit test temperatures (Chapter 13). A unit whose allowable range is narrower than its qualification range has to be qualified to its allowable range, and the margin has to be found in the design.

For a heater-controlled unit the cold end of the chain is anchored on the thermostat's ON point. The model still has to show that the heater has authority and a duty below 70 % in the worst cold case; if it does, the cold end of the design range is the ON point, and GEVS allows the cold margin to that point to fall to 5 °C [GEVS].

### 11.3.2 The GEVS equivalent

GEVS works from the allowable flight temperature (AFT) outwards: the test temperatures are set beyond the AFT range by fixed margins (5 °C for acceptance, 10 °C for protoflight, 15 °C for qualification), and a 5 °C uncertainty margin is applied by reducing the AFT range that the correlated predictions must stay within [GEVS]. GSFC-STD-1000 states the same intent as design rules on thermal design margins and test temperature margins [GSFC-STD-1000]. The two systems differ in where they start: ECSS from the prediction, GEVS from the allowable. For a unit predicted well inside its AFT they produce different test temperatures, which is the D1/V1 interface item recorded in this volume's PLAN.md and taken up in Chapter 13.

---

## 11.4 EOSAT-1 hot, cold and survival cases and the margin table

### 11.4.1 Worked example WE11.2: the margin table

**Inputs.** The case results of Table 11.1; the allowable ranges of EOSAT-1's three units with published ratings [EXTENSION X1]: GomSpace BPX battery, charge 0 to +45 °C and discharge −20 to +60 °C [BPX]; iOBC-class OBC −25 to +65 °C [iOBC]; Simera TriScape100 imager, operating −10 to +50 °C and survivable −25 to +65 °C [TriScape100]. The transponder, AOCS units and wings have no verified ratings yet (X1 lists them as TBD), so they are predicted but not margined. The iodine propulsion unit has a published operating range, −40 to +50 °C (the satsearch listing of the NPT30-I2-1U, quoted in `docs/compliance/EOSAT1_IODINE_BASELINE.md` §2.1); `ch11_margins.py` does not yet carry it, so its margin is worked by hand after the table. Uncertainty 10 K [EXTENSION X2].

**Method.** Cold margin $= (T_{\min} - U) - T_{\mathrm{AFT,low}}$ and hot margin $= T_{\mathrm{AFT,high}} - (T_{\max} + U)$; negative is a violation. A unit is checked against its operating range in cases where it is powered and its non-operating range otherwise; the battery is "operating" (charged every orbit) whenever its heater line is powered. Thermostat-controlled minima take the ON point without the uncertainty, and their check is the duty (Chapter 9). Script `analysis/ch11_margins.py`.

**Results.**

**Table 11.4** — EOSAT-1 margin table, pre-correlation (U = 10 K) (calculated; `analysis/ch11_margins.py`).

| Case | Unit (state) | AFT (°C) | Predicted min / max (°C) | Cold margin (K) | Hot margin (K) | Note |
|---|---|---|---|---|---|---|
| HOT-OP | Battery (op.) | 0 / +45 | +19.5 / +25.1 | +9.5 | +9.9 | |
| HOT-OP | OBC (op.) | −25 / +65 | +28.1 / +40.0 | +43.1 | +15.0 | |
| HOT-OP | Imager (op.) | −10 / +50 | +38.5 / +40.5 | +38.5 | **−0.5** | S2-DR-11 (BOL: +0.5) |
| HOT-OP | FPA (setpoint −15 °C) | — | floor +6.7 | — | **−21.7** | S2-DR-11 |
| COLD-OP | Battery (op.) | 0 / +45 | +5.0 / +10.1 | +5.0 (thermostat; duty 17 %) | +24.9 | |
| COLD-OP | OBC (op.) | −25 / +65 | +6.7 / +17.2 | +21.7 | +37.8 | |
| COLD-OP | Imager (op.) | −10 / +50 | +6.8 / +8.2 | +6.8 | +31.8 | |
| SAFE-C | Battery (op.) | 0 / +45 | +4.9 / +10.1 | +4.9 (thermostat; duty 18 %) | +24.9 | |
| SAFE-C | OBC (op.) | −25 / +65 | +4.7 / +16.7 | +19.7 | +38.3 | |
| SAFE-C | Imager (non-op.) | −25 / +65 | −30.7 / −28.8 | **−15.7** | +83.8 | S2-DR-02; attitude-law caveat |
| SURV-ON | Battery (op.) | 0 / +45 | +5.0 / +10.1 | +5.0 (thermostat; duty 53 %) | +24.9 | duty stack 76 % (§11.2.3) |
| SURV-ON | OBC (op.) | −25 / +65 | −8.2 / +1.4 | +6.8 | +53.6 | |
| SURV-ON | Imager (non-op.) | −25 / +65 | −28.3 / −25.7 | **−13.3** | +80.7 | S2-DR-02 |
| SURV-OFF | Battery (non-op.) | −20 / +60 | −15.3 / −9.6 | **−5.3** | +59.6 | below charge limit; S2-DR-08 |
| SURV-OFF | OBC (op.) | −25 / +65 | −12.2 / −2.7 | +2.8 | +57.7 | |
| SURV-OFF | Imager (non-op.) | −25 / +65 | −30.5 / −27.8 | **−15.5** | +82.8 | S2-DR-02 |

![Figure 11.2](figures/out/fig_S2_11_2_margins.png)

**Figure 11.2** — Predicted ranges per case (thick bars), widened by the 10 K pre-correlation uncertainty (thin lines), against the operating (green) and non-operating (grey) allowable ranges of the battery, OBC and imager. The battery's cold end in the heater-controlled cases is the +5 °C thermostat ON point, which carries no modelling uncertainty (§11.3.1).
*[Source: `analysis/ch11_margins.py`, `analysis/ch11_cases.py`.]*

**The ECSS chain for the margined units.** Over all operating cases the OBC's predicted range is −12.2 to +40.0 °C, its design range −22.2 to +50.0 °C, acceptance −27.2 to +55.0 °C and qualification −32.2 to +60.0 °C. The cold end of the acceptance and qualification ranges lies below the iOBC's −25 °C rating, so the OBC's unit tests would be run to its rating at the cold end and the design must show its margin at the design range, which it does (2.8 K in SURV-OFF). By GEVS the protoflight test levels would be −35 and +75 °C, 10 °C beyond the AFT, both outside the published rating; a CubeSat buying a commercial OBC cannot test it there, which is part of why Chapter 13 tailors the test levels. The battery's chain runs from the +5 °C thermostat floor to a design maximum of +35.1 °C, with acceptance to +40.1 °C and qualification to +45.1 °C, the last just above its +45 °C charge rating.

**The propulsion module, by hand.** Over all cases the module's predicted range is −18.9 °C (SURV-OFF) to +40.0 °C (HOT-OP), so its design range is −28.9 to +50.0 °C against the unit's −40 to +50 °C operating range. The cold margin is +11.1 K. The hot margin is +0.0 K (+0.02 K before rounding): the orbit-periodic hot case, with the thruster off, already uses the whole 10 K uncertainty. Its acceptance and qualification maxima, +55.0 and +60.0 °C, lie outside the published range, so the unit, like the OBC, would be tested to its rating. With the former module the same case peaked at +31.0 °C and left 9 K. The simulator puts a 20-minute arc at 50.6 °C (S2-DR-19); on this hot orbit the arc's own heat comes on top of a node that is already at its design limit without it.

**Sanity checks.** Every margin in Table 11.4 can be recomputed by hand from Table 11.1 and the two formulas; the script asserts nothing beyond that arithmetic. The negative margins survive without the 10 K allowance: the imager's survival margins remain negative (−3.3 to −5.7 K) even with no uncertainty at all, and the FPA shortfall is 20 K before any uncertainty is applied.

### 11.4.2 Findings

The table yields the findings below, under the identifiers of the register in Appendix F.

**S2-DR-02 — Imager survival in cold safe mode and load shed.** The unpowered TriScape100 falls to −28.3 to −30.7 °C in SAFE-C, SURV-ON and SURV-OFF, below its −25 °C survivable limit before any uncertainty. The series baseline already lists this as an S2 finding, and the simulator's own runs show it (−26.7 °C mean in the engine's cold-season load shed). Options, from the trade of Chapter 10: a 1.5 W payload survival heater on a line kept powered in load shed (minimum −18.8 °C, 6.2 K of margin before uncertainty); an operational rule limiting the time spent with the payload line off in the cold season; or both. The SAFE-C result carries the attitude-law caveat of §11.1.2; the simulator engine, in the nominal environment, puts the imager at −18.4 °C mean in safe mode.

**S2-DR-11 — Imager hot margin and the FPA in continuous hot-case imaging.** Imaging for the whole orbit in the hot case takes the imager to +40.5 °C, a margin of −0.5 K against its +50 °C operating limit after the 10 K uncertainty, and the FPA cooler cannot hold its setpoint (achievable +6.7 °C against −15 °C). The imager's own margin is positive at BOL (+0.5 K) and depends on the provisional EOL shift, so its sign will change with X3's final value. The FPA shortfall is large and does not depend on the EOL value. Options: an operating constraint on imaging duty in the hot season, sized in Chapter 12 (§12.7) from the island's 1.7 h time constant; a larger or better-isolated imager radiator, which the 100 × 226 mm nadir face cannot provide; or acceptance that the detector runs warm in long hot-season acquisitions.

**S2-DR-08 (from Chapter 9) — Battery below its charge limit when heater lines are shed.** SURV-OFF takes the battery to −15.3 °C, inside its non-operating (discharge) range with 5.3 K of margin but far below the 0 °C charge limit, so it cannot be recharged when the Sun returns. The operations manual already advises keeping line 5 powered; the FDIR duty limits of Chapter 9 currently undo that advice.

**S2-DR-19 (re-scoped by this chapter) — Propulsion module hot margin.** The hand margin above leaves the iodine unit with no hot margin in HOT-OP before it fires: +40.0 °C predicted, +50.0 °C design, against a +50 °C operating limit. The design range stops at the limit, and any firing in the hot season goes past it, since the simulator's 20-minute arc alone reaches 50.6 °C. The finding was raised from the simulator's arc; the network adds that the margin is gone on the hot orbit itself, because the 600 J/K body follows the −X panel through its 1.0 W/K doubler. Options, in addition to those of Appendix F: a hot case with a 20-minute arc added, run on the network before CDR, to size the fix; a second conductive path to the structure, which lowers the orbit swing as well as the arc peak; a lower-absorptance or lower-emittance finish on the −X panel near the unit, checked against the cold cases; and the hot-season arc limits of S5.

**Pre-correlation uncertainty in safe mode.** Not a baseline problem, but a model problem for the review to note: the 10 K allowance does not cover the 8 K attitude-law difference between the harness and the simulator in safe mode together with the parameter stack. The fix is to resolve the safe-mode roll from the AOCS model and to rerun SAFE-C before CDR.

---

## Summary

Design cases are built input by input, choosing the adverse value of each for the unit being checked: hot cases combine the hot environment, the larger |β| (−31.2° for EOSAT-1's body in nadir), the highest credible dissipation, EOL absorptance and, where models disagree, the warmer modelling convention; cold cases combine the opposites, with β −20.8° for the longest eclipse. The ECSS chain widens the predicted range by the uncertainty (10 K before correlation, 5 K after) to the design range, which must lie inside the allowable range, and then by 5 K and 5 K more to the acceptance and qualification test ranges; GEVS starts instead from the allowable range. Heater-controlled minima are anchored on the thermostat and checked by duty.

On EOSAT-1, the sensitivity analysis ranks internal dissipation first for the hot outputs, followed by emittance, absorptance and OLR. The deterministic stack of the parameter uncertainties sits 9 K beyond the nominal prediction and 4–6 K beyond the Monte Carlo 95th percentile, so the 10 K allowance covers the parameters but not the larger modelling choices, such as the safe-mode attitude law. The margin table is positive for the battery and OBC in every case where their heater lines are powered. It is negative for the unpowered imager in every cold case (S2-DR-02), marginal for the imager and badly negative for the FPA in continuous hot-case imaging (S2-DR-11), and negative against the battery's charge limit when heater lines are shed (S2-DR-08). Worked by hand, the iodine propulsion unit has no hot margin left on the hot orbit before it fires (S2-DR-19).

## Problems

1. **The battery's cold β.** Using Table 9.2, state which β is the battery's cold case in the load shed and explain why in terms of the orbit geometry. *Answer: on the energy-conserving convention −20.8°, duty 40.9 % against 35.9 % at −31.2°: the smaller |β| gives the longest eclipse (34.9 min against 33.3 min), during which the battery's sinks cool. On the simulator convention the two are within 0.3 points (52.3 % and 52.6 %), so the geometry argument is decided by the convention that conserves energy.*

2. **Safe mode and the cold case.** Compare the OBC minimum in SAFE-C with COLD-OP and explain the difference using the dissipation of each case. *Answer: +4.7 °C against +6.4 °C; safe mode sheds the imager's 2.4 W and the 4.2 W residual, so P_int falls from 24.5 to 17.9 W, partly offset by the +X face and the wings facing the Sun.*

3. **Imager hot margin.** Compute the TriScape100's hot margin in HOT-OP with EOL and with BOL properties, and say what Δα the EOL shift would need for the margin to be exactly zero, assuming the imager maximum moves linearly with Δα. *Answer: −0.5 K (EOL) and +0.5 K (BOL); the 0.05 shift moves the maximum by 1.03 K (+40.54 against +39.51 °C), so zero margin corresponds to Δα ≈ 0.05 × 0.49/1.03 ≈ 0.02.*

4. **Stack against percentile.** For the OBC maximum in HOT-OP, give the gap between the deterministic stack and the Monte Carlo 95th percentile, and explain in one paragraph why the stack is further out. *Answer: 5.7 K; eight independent groups at their adverse ends at once is far less probable than 5 %.*

5. **What drives the FPA.** The FPA floor follows the imager temperature at about 1 K per kelvin (Chapter 10). Using Figure 11.3, rank the top three uncertain inputs for the FPA floor in HOT-OP. *Answer: internal dissipation (±3.7 K), then OLR and IR emittance (about ±1.1 to 1.2 K each), then the imager's own mounts (+1.0 / −0.7 K).*

6. **RSS estimate.** Using the tornado values for the imager maximum (P_int −3.74/+3.66, ε +1.15/−1.11, OLR −1.17/+1.16, α −0.80/+0.79, G_own +0.97/−0.67, G_rest +0.59/−0.50, albedo −0.53/+0.53, R_int +0.13/−0.13 K), estimate the Monte Carlo standard deviation with the uniform-distribution formula, and compare with Table 11.3. *Answer: 2.46 K against 2.35 K from the Monte Carlo.*

7. **Monte Carlo precision.** With N = 2000 the 95 % confidence interval of the OBC's 95th percentile is about 0.22 K wide. Roughly how many runs would halve it? *Answer: about four times as many, 8000, since the width scales as 1/√N.*

8. **The CDR margin slide.** Prepare the six lines a thermal engineer would put on EOSAT-1's CDR margin slide from Table 11.4 and the hand margin of the propulsion unit: the units with positive margin, the three negative findings with their worst numbers, the propulsion unit's hot margin, and the decision requested for each. *Answer (numbers): battery and OBC positive in all powered cases (smallest +2.8 K, OBC in SURV-OFF); imager survival −15.7 K (SAFE-C), decision: survival heater or operational rule; imager hot −0.5 K and FPA −21.7 K (HOT-OP), decision: imaging-duty constraint; battery −15.3 °C with lines shed, decision: exempt the battery heater from the FDIR duty limits; propulsion unit hot margin +0.0 K in HOT-OP before any arc, decision: second conductive path or hot-season arc limit (S2-DR-19).*

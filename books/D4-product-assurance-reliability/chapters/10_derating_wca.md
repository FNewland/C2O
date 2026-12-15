# Chapter 10 — Derating, Part Stress and Worst-Case Analysis

> **Recommended background.** Chapter 9 (part levels and the PDM declared components list). The power-system volume S3, *Spacecraft Power Systems*, designs the bus that sets the electrical stresses here, and S2, *Spacecraft Thermal Control*, predicts the unit temperatures that set the thermal stresses. Chapter 11 adds radiation drift to the worst-case analysis.

A part that is operated well inside its ratings fails less often and drifts less than one operated at its limits. Derating turns that observation into a rule: every part is used at no more than a stated fraction of each of its ratings, at the worst operating point the design can reach. Part stress analysis is the check that the rule has been followed for every part on every board. Worst-case analysis (WCA) goes one step further and asks whether a circuit still meets its function when every tolerance, temperature coefficient, ageing drift and radiation drift takes its worst value together. This chapter teaches the three methods on the EOSAT-1 unregulated bus, which swings from 24.0 V to 33.6 V with the battery state of charge and flags over-voltage at 34.0 V. The worked examples size a bus capacitor, check a processor junction temperature, check the battery heater circuit and every PDM line against its overcurrent trip, and carry out a worst-case analysis of the bus-voltage telemetry. The last of these exposes a design-review finding: two protection thresholds in the EOSAT-1 configuration are closer together than the telemetry can resolve.

## Learning outcomes

By the end of this chapter you will be able to:

1. Apply a derating table (ECSS-Q-ST-30-11C Rev.2, EEE-INST-002) to voltage, current, power and junction temperature.
2. Carry out a part stress analysis for a board from its worst-case electrical and thermal environment.
3. Perform a worst-case circuit analysis for one parameter, combining tolerance, temperature, ageing and radiation drift, by extreme value, root-sum-square and Monte Carlo methods.
4. Identify the operating extremes of EOSAT-1 from its configuration and use them as derating inputs.
5. Flag overstressed parts and write a derating waiver.

---

## 10.1 Why derate

Most failure mechanisms in electronic parts accelerate with stress. Dielectric breakdown in a capacitor depends on the field across the dielectric; electromigration in a conductor depends on current density and temperature; the chemical reactions that degrade a semiconductor junction or a polymer follow an Arrhenius law in temperature, as Chapter 9 showed for burn-in. A rating on a data sheet is the stress the manufacturer guarantees the part will survive for its specified life under specified conditions; it marks the edge of the safe region, and a design that operates there has no margin left. ECSS-Q-ST-30-11C Rev.2 defines the rating as the maximum parameter value specified and guaranteed by the manufacturer and the procurement specification, a limit not to be exceeded in operation and the reference for derating, and the load ratio as the permissible operating level after derating, given as a percentage of the rating [ECSS-Q-ST-30-11C-R2].

Derating does three things for a spacecraft. It lowers the failure rate of each part, which is why reliability handbooks carry stress factors in their part models (Chapter 4). It leaves margin for the things the designer did not predict: transients, temperature excursions, manufacturing spread. And it slows parametric drift, which matters for analogue functions whose accuracy must hold to end of life. The cost is size and mass: a capacitor rated for twice the voltage is larger, a resistor rated for twice the power is larger, and a transistor with a lower junction temperature needs a better thermal path.

Derating also connects parts assurance to the system design, because the stresses come from the system. The voltage a bus capacitor sees is set by the battery chemistry and the charge control; the temperature a processor sees is set by the thermal design and the operating modes. A parts engineer who derates against the nominal bus voltage, or against a typical-case unit temperature instead of the hot case, leaves the worst-case stress unchecked.

## 10.2 Derating rules

### 10.2.1 ECSS-Q-ST-30-11C Rev.2

The ECSS derating standard is organised by part family and group code, with a table of load ratios or limits for each family and, where needed, a separate clause of additional application rules that are not derating as such [ECSS-Q-ST-30-11C-R2]. Its general rules cover transients: for transient or surge conditions without a rating, the transient must stay below the steady-state maximum rating, and for periodic or repeated transients the steady-state derating applies. As an exception for repeated transients where that rule cannot be met, the load ratio for listed parameters (connector voltage and current, ceramic capacitor voltage, resistor current, diode current, transistor current) may not exceed the steady-state derated value plus 10 % or 80 % of the rating, whichever is lower. Where radiation-sensitive parts are identified, the standard sends the reader to ECSS-Q-ST-60-15 (Chapter 11).

Several family rules are used in this chapter:

- **Ceramic capacitors** (Table 6-1): the sum of DC and AC voltage at no more than 60 % of rated voltage up to a case temperature of 85 °C, falling linearly to 40 % at 110 °C, with no use above 110 °C.
- **Solid tantalum capacitors** (Table 6-2): the same voltage curve, with 100 % surge-current screening of all surface-mount types and the note that polymer tantalum may need more derating to control drift of equivalent series resistance.
- **Chip resistors** (Table 6-30): voltage 80 %; RMS power 50 % up to 85 °C case, falling to zero at 125 °C.
- **FETs** (Table 6-36): drain-source voltage 80 % of rated or the single-event safe operating area, whichever is lower; gate-source voltage 75 %; drain current 75 %; power 65 %; junction temperature 110 °C or $T_{j\max}$ − 40 °C, whichever is lower, with an exception up to 125 °C for evaluated parts with $T_{j\max}$ ≥ 150 °C.
- **Logic integrated circuits** (Table 6-19): supply voltage at no more than the manufacturer's maximum recommended value; output current 80 %; junction temperature 110 °C or $T_{j\max}$ − 40 °C.

The standard defines junction temperature as the highest measured or predicted temperature at the junction, and notes that the predicted value can be taken as the case temperature plus the junction-to-case thermal resistance times the actual power.

### 10.2.2 EEE-INST-002 tables

EEE-INST-002 requires derating to its Table 4 for each part category, and states that its factors do not preclude more stringent derating, for example to account for radiation degradation [EEE-INST-002]. Its rules for the same families are:

- **Ceramic capacitors** (CCR, CKS, CKR, CDR): voltage factor 0.60 applied to the sum of peak AC ripple and DC voltage, maximum ambient 110 °C; parts in low-voltage applications (below 10 V DC) of styles CCR, CKR and CDR to be rated at least 100 V.
- **Solid tantalum**: 0.50 up to 70 °C, 0.30 at 110 °C, derated linearly between.
- **RM chip resistors**: power 0.6 up to $T_1$ = 70 °C, falling linearly to zero at $T_2$ = 118 °C; voltage 0.8; no exposure above 150 °C even unloaded.
- **Transistors**: power 0.60, current 0.75, voltage 0.75 (worst combination of DC, AC and transient); power MOSFET gate-source voltage 0.60 and drain-source voltage 0.75; junction temperature at most 125 °C or 40 °C below the manufacturer's maximum, whichever is lower, with a warning that power MOSFETs are susceptible to single-event burnout and gate rupture.
- **Monolithic microcircuits**: supply or input voltage 0.9 (digital) and 0.8 (linear); power 0.8 and 0.75; maximum operating junction temperature 0.8 and 0.75, with $T_j$ not above 110 °C or 40 °C below the manufacturer's maximum.
- **Plastic encapsulated microcircuits**: a supply-voltage rule written between the nominal and maximum rated supplies, junction temperature at 0.8 of maximum or 95 °C for digital parts (0.7 or 85 °C for linear and mixed-signal), output current 0.8 (0.7).

Marshall's MSFC-STD-3012A makes the analysis itself a deliverable: the equipment manufacturer submits a parts application analysis for each end item showing that every part meets the derating requirements and is not overstressed in worst-case environments, operating conditions and duty cycles, by reference designator, including procured subassemblies; project approval is needed before a part is used where derating is not met, and derating is optional only for grade 4 parts [MSFC-STD-3012A].

### 10.2.3 Where the two disagree

The two standards agree on most numbers and differ in their reference temperatures. EEE-INST-002 states its capacitor and resistor limits against ambient temperature; ECSS-Q-ST-30-11C states them against case temperature. For a ceramic capacitor the EEE-INST-002 factor stays at 0.60 up to 110 °C ambient, while ECSS starts to reduce the load ratio at 85 °C case and reaches 40 % at 110 °C. For a chip resistor EEE-INST-002 allows 60 % power up to 70 °C and zero at 118 °C, while ECSS allows 50 % up to 85 °C and zero at 125 °C, so EEE-INST-002 is more generous below 77 °C and ECSS above it. Figure 10.1 draws both. For FETs, EEE-INST-002 is stricter on voltage (0.75 and 0.60 against 80 % and 75 %) and on power (0.60 against 65 %).

![Figure 10.1](figures/out/fig_d4_10_1_derating_curves.png)

**Figure 10.1** — Allowed load ratio against temperature for ceramic capacitor voltage (left) and chip resistor power (right) under EEE-INST-002 (ambient temperature) and ECSS-Q-ST-30-11C Rev.2 (case temperature). The shaded band is the OBC unit temperature range of EOSAT-1, −20 °C to +60 °C.

*[Source: EEE-INST-002 Table 4 (sections C1 and R2); ECSS-Q-ST-30-11C-R2 Tables 6-1 and 6-30. Curves redrawn for this book.]*

A project must pick one standard per part family and say so in its parts policy. Mixing them part by part, taking whichever is looser, defeats the purpose. EOSAT-1 follows EEE-INST-002 because its parts policy is written in EEE-INST-002 levels (Chapter 9), and checks the ECSS value where the two differ inside the unit's temperature range.

## 10.3 Part stress analysis

### 10.3.1 The method

A part stress analysis is a table, one row per part and one column per derated parameter. For each parameter it records the rating, the applied stress at the worst-case operating point, the stress ratio

$$S = \frac{\mathrm{applied\ stress}}{\mathrm{rating}}$$

and the allowed load ratio $L$ from the derating table at the part's worst-case temperature. The part passes when $S \le L$ for every parameter. Four rules make the table honest.

1. **Use the worst operating point.** The applied voltage is the highest voltage the node can reach, including steady-state extremes and repeated transients; the applied current is the highest current in the worst mode; the temperature is the hot-case temperature of the unit plus the part's own rise.
2. **Sum what the standard sums.** Capacitor voltage limits apply to DC plus peak AC; transistor voltage limits apply to the worst combination of DC, AC and transient.
3. **Take the temperature at the right place.** Ambient, case and junction temperatures differ by the thermal resistances in between, and the derating table says which one it means.
4. **Record the source of every number.** The rating comes from the data sheet of the part on the DCL; the stress comes from the circuit and the system configuration; the load ratio comes from a named table.

### 10.3.2 Operating extremes of EOSAT-1

The electrical stresses on every bus-connected part come from the battery. EOSAT-1 flies a GomSpace NanoPower BPX pack in an 8-series configuration, 100 Wh, with an open-circuit voltage from 24.0 V empty to 33.6 V full and 28.8 V nominal (`eps.yaml: battery`). The simulation configuration adds an over-voltage flag at 34.0 V and a ladder of under-voltage protection levels (`simulation.yaml: eps.bus_protection`). The simulator caps the bus at 33.4 V by a code constant in `eps_basic`. Figure 10.2 draws the envelope.

![Figure 10.2](figures/out/fig_d4_10_2_bus_envelope.png)

**Figure 10.2** — EOSAT-1 bus voltage envelope: battery open-circuit range, protection ladder (`uv_v`, `eps_safe_v`, `aocs_safe_v`, `cascade_v`), bus cap and over-voltage flag, with the voltages that a 63 V ceramic capacitor and a 36 V current monitor may see after derating.

*[Source: `eps.yaml: battery`; `simulation.yaml: eps.bus_protection`. Computed by `analysis/ch10_derating.py`.]*

The derating input is the highest voltage any configuration defines, max(33.6 V, 34.0 V) = 34.0 V. The 33.4 V cap belongs to the simulator's model; a real bus at full charge sits at the 33.6 V open-circuit voltage plus whatever the charge regulator adds during the constant-voltage phase, and the over-voltage flag at 34.0 V is the level the design itself declares abnormal. Using 34.0 V means that a part which passes derating will still pass when the over-voltage flag is about to trip, which is the condition in which the FDIR is expected to act and the hardware must survive. The lowest bus voltage is the empty-battery 24.0 V; for constant-power loads, which draw their highest current at the lowest voltage, the shed level of each line (`simulation.yaml: eps.load_shed.levels_v`) is the lowest voltage at which the line is still on.

Thermal stresses come from the unit temperature limits in `tcs.yaml`. The OBC warning band is −10 °C to +50 °C and the alarm band −20 °C to +60 °C; the FDIR puts the OBC in safe mode above 65 °C (`fdir.yaml: obdh.temp > 65`). By the author's ruling of 15 December 2026 `tcs.yaml` owns the OBC hot limit, so the 65 °C rule of `fdir.yaml` and the yellow +60 °C and red +70 °C of `mcs/limits.yaml` disagree with the owning file; S2 records this as S2-DR-21. This chapter uses the alarm band as the qualification-level design range for the avionics stack, so a derated part must meet its load ratios at +60 °C unit temperature plus its own rise.

### 10.3.3 Worked example (a): a ceramic capacitor on the bus

**Inputs.** Worst bus voltage 34.0 V (above); ceramic capacitor, EEE-INST-002 factor 0.60 up to 110 °C ambient; ECSS load ratio 60 % up to 85 °C case, linear to 40 % at 110 °C; no significant AC ripple across a decoupling capacitor on the battery bus. Standard voltage ratings 6.3, 10, 16, 25, 35, 50, 63, 100 V.

**Method.** The minimum rating is $V_{\min} = V_{\mathrm{bus,max}}/L$; select the next standard value and compute the stress ratio.

**Result.** $V_{\min}$ = 34.0/0.60 = 56.7 V, so the part must be rated 63 V, at a stress ratio of 0.54. At a case temperature up to 85 °C the ECSS rule gives the same answer. Above 85 °C it does not: at 95 °C case the ECSS load ratio is 0.52 and the minimum rating 65.4 V, which moves the selection to 100 V; at 105 °C it is 0.44 and 77.3 V. The 63 V part is therefore correct for the PDM as long as its case stays below 85 °C, which a board in a unit limited to +60 °C does by a wide margin.

**Sanity check.** Reverse the calculation: 63 V × 0.60 = 37.8 V allowed, above every voltage the configs define (33.4 V cap, 33.6 V full charge, 34.0 V flag). A 50 V part would allow only 30.0 V and fail at full charge. The result is computed by `analysis/ch10_derating.py` and appears in the volume number log as H5.

The same rule applied to a solid tantalum capacitor at the +60 °C unit alarm temperature gives a load ratio of 0.50 and a minimum rating of 68.0 V (Problem 10.1). Tantalum parts on an unregulated 28.8 V bus need either a high rating or a position behind a regulator.

### 10.3.4 Current and voltage monitors on the bus

The PDM of Chapter 9 measures each line current with a current-shunt monitor whose input common-mode voltage is the bus voltage. EEE-INST-002 derates the input voltage of a linear microcircuit by 0.8. Three candidate parts give very different results (Table 10.1; `analysis/ch10_derating.py`, ratings from the manufacturers' product pages [TI-INA226-Q1] [TI-INA228-Q1] [TI-INA901-SP]):

**Table 10.1** — Common-mode voltage stress of three current monitors on the 34.0 V worst-case bus, EEE-INST-002 linear factor 0.8.

| Part | Grade | Common-mode max (V) | Allowed at 0.8 (V) | Stress ratio at 34.0 V | Result |
|---|---|---|---|---|---|
| INA226-Q1 | automotive | 36 | 28.8 | 0.944 | fails |
| INA228-Q1 | automotive | 85 | 68.0 | 0.400 | passes |
| INA901-SP | QML-V | 65 | 52.0 | 0.523 | passes |

*[Source: common-mode ratings from TI product pages read 2026-12-01; computed by `analysis/ch10_derating.py`.]*

The 36 V part would be operated at 94 % of its maximum common-mode voltage whenever the battery is near full charge, and its derated limit of 28.8 V equals the nominal bus voltage, so it would be outside derating for half the battery's range. It is a popular part on CubeSat power boards built for lower bus voltages, which is why the check is worth making explicitly on a 28.8 V design. The PDM DCL carries the 65 V QML-V part, which passes derating and also meets the Level 2 policy.

### 10.3.5 Worked example (b): junction temperature of the OBC processor

**Inputs.** Processor dissipation 1.5 W at 80 MHz, from the manufacturer's product page for the GR712RC [GR712RC-PAGE] (the OBC clock of `manual/04_obdh.md` is 80 MHz). Unit temperature at the OBC warning limit +50 °C, alarm limit +60 °C and FDIR safe-mode threshold +65 °C (`tcs.yaml`, `fdir.yaml`). Junction-to-unit thermal resistance 20 K/W, combining junction-to-case, case-to-board and board-to-chassis paths (assumption A10-1, to be replaced by the data-sheet junction-to-case value and the S2 board model). Maximum rated junction temperature 150 °C (assumption A10-2).

**Method.** $T_j = T_{\mathrm{unit}} + P\,\theta_{j-u}$. The ECSS limit is $\min(110\,°\mathrm{C}, T_{j\max} - 40)$; the EEE-INST-002 digital limit is $\min(0.8\,T_{j\max}, 110\,°\mathrm{C}, T_{j\max} - 40)$.

**Result.** $T_j$ = 80 °C at the warning limit, 90 °C at the alarm limit and 95 °C at the FDIR threshold. Both standards give a limit of 110 °C for $T_{j\max}$ = 150 °C, so the processor has 20 K of margin at the alarm limit. The largest junction-to-unit resistance that keeps the junction within derating at +60 °C is (110 − 60)/1.5 = 33.3 K/W.

**Sanity check.** A 1.5 W part with a 20 K/W path rises 30 K above its mounting, which is a reasonable figure for a ceramic quad flat package soldered to a multilayer board with thermal vias; a part dissipating 1.5 W with no designed thermal path could easily exceed 33 K/W and fail the check. The result is sensitive to the assumed maximum junction temperature: if the data sheet gives 125 °C instead of 150 °C, the ECSS limit becomes 85 °C and the same design fails by 5 K at the alarm limit (Problem 10.7).

### 10.3.6 Worked example (c): the battery heater circuit

**Inputs.** Battery heater 8.0 W (`tcs.yaml: heaters[battery].power_w`; `simulation.yaml: eps.line_power_w.htr_bat`), treated as resistive and rated at the 28.8 V nominal bus (assumption A10-3). Worst bus 34.0 V. Line overcurrent trip 0.5 A (`simulation.yaml: eps.overcurrent.thresholds_a.htr_bat`). Switch: an N-channel MOSFET rated 100 V with $R_{DS(on)}$ at most 15.1 mΩ [TI-CSD19534Q5A] (the PDM pass transistor type of Chapter 9, used here as a line switch for the example).

**Method.** $R = V_{\mathrm{nom}}^2/P$; $I_{\max} = V_{\max}/R$; $P_{\max} = V_{\max}^2/R$; switch voltage stress $V_{\max}/V_{DS}$; conduction loss $I_{\max}^2 R_{DS(on)}$.

**Result.** The heater resistance is 103.68 Ω. The current is 0.278 A at 28.8 V and 0.328 A at 34.0 V, where the heater dissipates 11.15 W. The trip at 0.5 A is 1.52 times the worst-case current, so the heater will not trip at full charge, and a short across the heater (which draws far more) will. The MOSFET sees a drain-source stress of 0.34 against limits of 0.75 (EEE-INST-002) and 0.80 (ECSS), and its conduction loss is 1.62 mW, negligible against any power derating.

**Sanity check.** Power scales with the square of voltage for a resistive heater: (34.0/28.8)² = 1.39, and 8.0 W × 1.39 = 11.15 W. The thermal designer should know that the battery heater delivers 39 % more power at full charge than its nameplate value, and the heater element itself must be rated for it.

### 10.3.7 All nine lines against their trips

The same check applied to every PDM line gives the stress on each line switch and the margin of each trip against normal current. Constant-power loads are evaluated at the lowest voltage at which the line is still on (its shed level, or 24.0 V for lines that are never shed); the two heaters are resistive and evaluated at 34.0 V. Table 10.2 lists the results.

**Table 10.2** — Worst-case line current against the overcurrent trip for the nine EOSAT-1 PDM lines.

| Line | Power (W) | Worst-case voltage (V) | Worst-case current (A) | Trip (A) | Trip / worst current | Trip / nominal at 28 V |
|---|---|---|---|---|---|---|
| obc | 6.0 | 24.0 | 0.250 | 2.0 | 8.00 | 9.33 |
| ttc_rx | 1.5 | 24.0 | 0.062 | 0.3 | 4.80 | 5.60 |
| ttc_tx | 11.0 | 27.2 | 0.404 | 1.0 | 2.47 | 2.55 |
| payload | 5.5 | 28.4 | 0.194 | 2.5 | 12.91 | 12.73 |
| fpa_cooler | 15.0 | 27.8 | 0.540 | 1.0 | 1.85 | 1.87 |
| htr_bat | 8.0 | 34.0 | 0.328 | 0.5 | 1.52 | 1.75 |
| htr_obc | 4.0 | 34.0 | 0.164 | 0.3 | 1.83 | 2.10 |
| aocs_wheels | 12.0 | 26.5 | 0.453 | 0.8 | 1.77 | 1.87 |
| prop | 82.0 | 26.1 | 3.142 | 4.0 | 1.27 | 1.37 |

*[Source: `eps.yaml` unit powers; `simulation.yaml: eps.line_power_w`, `load_shed.levels_v`, `overcurrent.thresholds_a`. Computed by `analysis/ch10_derating.py`; inrush currents excluded.]*

Every trip sits above its worst-case steady current; the smallest margin is 1.27 on the propulsion line, which since 4 December 2026 carries the iodine thruster's 82 W (the former module's 14 W line had 1.49). The configuration comment describes the trips as about 150 % of nominal at 28 V, which holds for the cooler, heaters and wheels; the propulsion line is at 137 %, but the `obc`, `ttc_rx` and `payload` trips are 5.6 to 12.7 times nominal. A trip that far above normal current protects the harness against a hard short but cannot see a partial fault; Chapter 11 shows the consequence for latch-up detection on the payload line, and Chapter 13 checks each trip against the current rating of the wire it protects. Inrush is excluded here; the eFuse current-limit and soft-start settings must be chosen so that the inrush of each load does not reach the trip, and that check belongs to the PDM design analysis.

## 10.4 Worst-case analysis

### 10.4.1 What WCA asks

Derating keeps each part inside safe stresses; worst-case analysis checks that the circuit built from those parts still does its job. It asks whether a circuit output stays within its specification at end of life when all its parameters take their worst values: initial tolerance, temperature coefficient over the operating range, ageing over the mission, and radiation-induced drift. ECSS-Q-ST-60-15C Rev.1 requires a WCA of any function containing parts whose performance degrades with total dose, to show that the function stays in specification at the end of its radiation design lifetime [ECSS-Q-ST-60-15C-R1], and ECSS lists a worst-case analysis handbook in its dependability branch [ECSS-L2-Q30-2023].

Extreme value analysis, root-sum-square combination and Monte Carlo simulation each combine the contributions in a different way.

**Extreme value analysis (EVA)** sets every parameter to the end of its range that pushes the output furthest and evaluates the circuit. It bounds the result absolutely but assumes every part is at its worst at once, which overstates the spread when there are many independent contributors.

**Root-sum-square (RSS)** linearises the output about nominal, $\delta y = \sum_i (\partial y/\partial x_i)\,\delta x_i$, treats each $\delta x_i$ as an independent random variable with standard deviation $\sigma_i$, and combines

$$\sigma_y = \sqrt{\sum_i \left(\frac{\partial y}{\partial x_i}\right)^2 \sigma_i^2}$$

For a parameter known only to lie within $\pm a_i$ with no preferred value, a uniform distribution gives $\sigma_i = a_i/\sqrt{3}$. The result is usually quoted at 3σ.

**Monte Carlo** draws every parameter from its distribution, evaluates the exact (nonlinear) circuit equation many times and reads percentiles from the result. It needs no linearisation and checks the RSS assumptions.

A sound WCA reports all three when it can, because their relationship is itself a check: the Monte Carlo extremes must lie inside the EVA bounds, and the RSS 3σ value should lie between the Monte Carlo 99.73 % interval and the EVA bound.

### 10.4.2 Worked example (d): the bus-voltage telemetry chain

The EOSAT-1 FDIR and load-shed logic act on the bus voltage: payload shed at 28.4 V, EPS safe mode at 27.7 V, AOCS safe mode at 26.1 V and the fault-propagation cascade at 25.9 V (`simulation.yaml: eps.bus_protection`). Every one of those actions depends on a measurement, and the measurement has an error. The worked example designs the measurement chain and computes that error.

**Inputs.** Resistive divider, top resistor $R_1$ = 340 kΩ and bottom resistor $R_2$ = 25.5 kΩ, feeding a 12-bit analogue-to-digital converter with a 2.500 V reference (assumption A10-4). Divider ratio $k = R_2/(R_1+R_2)$ = 0.069767, full scale 35.83 V, above the 34.0 V over-voltage flag; one least significant bit is 8.75 mV of bus voltage. Tolerance budget (assumption A10-5, typical of thin-film resistors procured to a military specification and a precision reference, to be replaced by the selected parts' data): resistor initial ±0.10 %, temperature coefficient ±25 ppm/K, end-of-life drift including ageing and radiation ±0.10 %; reference initial ±0.20 %, temperature coefficient ±10 ppm/K, end-of-life drift ±0.05 %; converter integral nonlinearity ±2 LSB plus quantisation ±0.5 LSB. Temperature range −20 °C to +60 °C about a 25 °C calibration, so the largest excursion is 45 K.

**Method.** The worst-case fractional tolerance of each resistor is 0.10 % + 25 ppm/K × 45 K + 0.10 % = 0.3125 %; of the reference, 0.20 % + 10 ppm/K × 45 K + 0.05 % = 0.295 %. The sensitivity of the divider ratio to the two resistors follows from differentiating $k$:

$$\frac{\delta k}{k} = (1-k)\left(\frac{\delta R_2}{R_2} - \frac{\delta R_1}{R_1}\right)$$

so the two resistors contribute with opposite signs and a combined worst case of $2(1-k)$ times the single-resistor tolerance. The reference error scales the reading directly, and the converter error is a fixed number of LSBs. The script `analysis/ch10_wca.py` evaluates the exact reading equation at all 16 corners for EVA, combines linearised terms for RSS with uniform distributions, and runs 200 000 Monte Carlo trials (seed 20261201).

**Result.** At the AOCS safe-mode level of 26.1 V the EVA bounds are −0.250 V and +0.252 V. The RSS 3σ value is 0.232 V. The Monte Carlo trials give a standard deviation of 0.077 V, a 99.73 % interval from −0.202 V to +0.204 V and extremes of −0.243 V and +0.238 V. At the 28.8 V nominal the EVA half-width is 0.275 V, and at 34.0 V it is 0.321 V. Figure 10.3 shows the Monte Carlo distribution with the bounds.

![Figure 10.3](figures/out/fig_d4_10_3_wca.png)

**Figure 10.3** — Monte Carlo distribution of the bus-voltage telemetry error at 26.1 V, with the extreme-value bounds, the RSS 3σ bounds and half the 0.2 V gap between the AOCS safe-mode and cascade thresholds.

*[Source: computed by `analysis/ch10_wca.py`; divider and tolerances as stated in the text.]*

**Sanity checks.** The Monte Carlo extremes lie inside the EVA bounds, and the RSS 3σ value of 0.232 V lies between the Monte Carlo 99.73 % bound of 0.204 V and the EVA bound of 0.252 V, as it should for a sum of a few uniform terms (both checks are asserted in the script). A hand estimate agrees: the resistor pair contributes 2 × 0.930 × 0.3125 % = 0.58 % and the reference 0.295 %, together 0.876 % of 26.1 V = 0.229 V, plus 2.5 LSB × 8.75 mV = 0.022 V, total 0.251 V.

### 10.4.3 What the result means for EOSAT-1

The battery's open-circuit voltage changes by 0.096 V per percent of state of charge (`eps.yaml`: 33.6 V − 24.0 V over 100 %). A worst-case error of ±0.252 V is therefore ±2.6 % of state of charge, and the RSS value ±2.4 %. The configuration documents each protection level with a state-of-charge equivalent to a tenth of a percent (for example, `aocs_safe_v: 26.1` at 21.9 %), a precision the measurement cannot support.

More pointedly, the AOCS safe-mode level (26.1 V) and the cascade level (25.9 V) are 0.2 V apart, while the measurement uncertainty at either level is ±0.25 V. Whether the two actions happen in the intended order depends on how they are measured. If both are evaluated on the same telemetry channel, the gain and reference errors are common to both comparisons and cancel in the ordering; only the converter noise and nonlinearity differ between two readings, at most 2 × 2.5 LSB = 0.044 V, which is less than the 0.2 V gap, so the order is preserved even though the absolute trip voltages are uncertain by a quarter of a volt. If the cascade is implemented in hardware (a comparator on the PDM, for example) while the AOCS safe mode reads the OBC telemetry, the errors are independent and the order is not guaranteed.

> **Design-review finding D4-DR-08.** *Bus protection thresholds closer than the measurement uncertainty.* The EOSAT-1 configuration sets `aocs_safe_v` = 26.1 V and `cascade_v` = 25.9 V, 0.2 V apart; a realistic bus-voltage telemetry chain has a worst-case error of ±0.25 V (±2.6 % state of charge) at these levels. **Options:** (1) require that every bus-voltage protection threshold is evaluated on one measurement channel, so the ordering error is limited to converter noise (0.044 V worst case here); (2) widen the gap between the two levels to at least the sum of the two independent worst-case errors, about 0.5 V; (3) specify a telemetry chain with tighter parts (0.05 % resistors and a 0.05 % reference roughly halve the error) and verify it by calibration in thermal vacuum. **Recommendation:** option 1 for the design, with the measurement accuracy written into the EPS requirements and verified at unit test. **Owner:** S3 (power system) with D4. The simulator, which reads the bus voltage exactly, cannot reveal this; it is a property of hardware.

The variant in Problem 10.3 shows why the tolerance budget belongs in the design: with 1 % resistors of 100 ppm/K and 0.5 % end-of-life drift, the worst-case error at 26.1 V grows to ±1.065 V, which is ±11.1 % of state of charge and wider than the whole gap between the EPS safe level and the AOCS safe level.

## 10.5 Thermal inputs: from unit temperature to junction temperature

The thermal stress in a part stress analysis is a temperature at a defined location, and it is built up from the outside in. The thermal designer predicts the unit mounting temperature in the hot case, with margins, which for EOSAT-1 is bounded by the alarm limits in `tcs.yaml`. Inside the unit, the board temperature at each part exceeds the mounting temperature by the conduction drop through the board and its mounting; for a part with significant dissipation the case temperature exceeds the board by the case-to-board resistance times the power; and the junction exceeds the case by the junction-to-case resistance times the power:

$$T_j = T_{\mathrm{mount}} + P\left(\theta_{jc} + \theta_{cb}\right) + \Delta T_{\mathrm{board}}$$

The junction-to-case resistance is a data-sheet value. The case-to-board resistance depends on the package, the solder joints, any thermal pad or underfill and the copper area and vias under the part; it is usually larger than the junction-to-case resistance for a part that relies on its leads. The board rise depends on the board's in-plane conductance and the other dissipating parts nearby. A conductive-path design that brings the hot parts close to the board edges and the unit's mounting face is what makes the derating achievable.

A CubeSat makes this harder than a larger spacecraft does. There is no air, so a part that would be convection-cooled on the bench runs hotter in thermal vacuum, which is why a bench measurement of case temperature is not a substitute for analysis. And units are small and thermally coupled, so the hot case for one unit (the OBC during a long downlink with the transmitter on, for example) may be set by another unit's dissipation. Problem 10.2 applies the method to the FPA cooler switch, and Chapter 13 continues with the wire and connector thermal limits.

## 10.6 EOSAT-1: derating on an unregulated 28.8 V bus

The examples in this chapter add up to a derating policy for EOSAT-1 that a parts engineer can apply board by board.

1. **Voltage input.** Every bus-connected part is derated against 34.0 V, the over-voltage flag. Capacitors directly on the bus are rated at least 63 V (ceramic) and at least 68 V if solid tantalum is used at a unit temperature up to +60 °C; current and voltage monitors need a common-mode rating of at least 34.0/0.8 = 42.5 V.
2. **Thermal input.** The unit alarm limits of `tcs.yaml` are the mounting temperatures; every part with more than about 0.1 W of dissipation gets a junction or case temperature calculation with a documented thermal resistance.
3. **Current input.** Constant-power loads are evaluated at the lowest voltage at which they are on, resistive loads at the highest bus voltage; inrush is checked against the line current limit and trip.
4. **Function.** Every analogue function whose output feeds an autonomous action (bus-voltage and battery-temperature telemetry first) gets a worst-case analysis with end-of-life drifts, and the result is compared with the spacing of the thresholds that depend on it.
5. **Waivers.** A part that fails derating is replaced or waived. A waiver states the part, the parameter, the rating, the applied stress and allowed load ratio, the duration and conditions of the overstress (for example, only at full charge above 32 V), the reliability consequence, the alternatives considered, and the verification that will be done; it is approved by the parts control board and recorded against the DCL line. If the duration of the overstress cannot be stated, the waiver cannot be assessed and should be returned to the designer.
6. **Unit-level rating.** A bought unit connected to the bus is treated as one part whose rating is its stated input range. The bus range, including the 34.0 V over-voltage flag, must lie inside that range, or the unit needs its own supply. No derating factor is applied to a unit's stated range, because the vendor has already set it; what is checked is containment, and a unit whose range does not contain the bus fails the check however large the margins of the parts inside it may be.

Item 6 fails for two EOSAT-1 lines of Table 10.2, and the series teaches both as design-review findings without changing the design (owner ruling of 15 December 2026). The `prop` line feeds the iodine thruster, whose product sheet states an input range of 12 to 28 V [NPT30-SHEET]. The `ttc_tx` line feeds the S-band transmitter, and the configuration names as its reference part a transceiver with a stated range of 11 to 28 V (`eps.yaml`, comment on the S-band transponder). Both lines are switched straight from the bus. The ratio of the highest bus voltage to the units' stated maximum is 34.0/28 = 1.21 at the over-voltage flag and 33.6/28 = 1.20 at full charge, and it is already 28.8/28 = 1.03 at the nominal voltage. In state-of-charge terms the bus is at or below 28.0 V only under 41.7 %; the `prop` line is closed above 26.1 V (21.9 %) and the `ttc_tx` line above 27.2 V (33.3 %), so each unit is inside its stated range for a narrow band only, and outside it in normal operation.

> **Design-review finding D4-DR-17 (thruster input range).** *Finding.* The iodine thruster's stated input range, 12 to 28 V, does not contain the bus range of 24.0 to 33.6 V (34.0 V at the over-voltage flag); the stress ratio on the stated maximum is 1.21. *Analysis.* `analysis/ch10_derating.py` (unit-level rating); D2 Worked Example 5D gives the same check as an ICD line (D2-DR-21). *Options.* (a) Obtain the vendor's interface document and establish whether 28 V is an absolute maximum or a recommended operating limit; (b) a converter or pre-regulator on the `prop` line, sized for 82 W; (c) a lower end-of-charge voltage; (d) a unit variant rated for the bus. *Recommendation.* None is chosen; the design is kept and the finding is taught. A waiver under item 5 cannot be written until (a) is answered, because the duration of the overstress would be most of the mission. *Owner.* S5 with S3 (series finding); D4 for the derating record.

> **Design-review finding D4-DR-18 (S-band transceiver input range).** *Finding.* The S-band transceiver named as reference part has a stated input range of 11 to 28 V on the same bus, with the same stress ratio of 1.21. *Analysis.* As D4-DR-17; D2-DR-22. *Options.* As D4-DR-17, with 11 W on the line. *Recommendation.* None is chosen; taught as a finding. *Owner.* S8 with S3 (series finding); D4 for the derating record.

*[Source: `analysis/ch10_derating.py` (unit-level rating); ThrustMe NPT30-I2 product sheet, 2021 (to be confirmed against the current datasheet and the vendor's interface document); transceiver range from the `eps.yaml` comment (to be confirmed against the vendor datasheet); series baseline]*

The policy closes the loop with Chapter 9: the derating check is what removed the 36 V current monitor from the PDM, and the parts that remain below the Level 2 policy all pass derating, so their waivers concern assurance level and not stress.

## Summary

Derating sets each part's operating stress at a fraction of its rating, at the worst operating point the system can reach. ECSS-Q-ST-30-11C Rev.2 and EEE-INST-002 agree on most load ratios but differ in reference temperature (case against ambient) and in some transistor factors, so a project names one standard per part family. On the EOSAT-1 bus the derating input is the 34.0 V over-voltage flag, which requires 63 V ceramic capacitors (stress ratio 0.54) and removes a 36 V current monitor (stress ratio 0.944). The OBC processor runs at a junction temperature of 90 °C at the +60 °C unit alarm limit with the assumed 20 K/W path, 20 K inside the 110 °C limit. At the 34.0 V over-voltage flag the battery heater draws 0.328 A and dissipates 11.15 W, with its trip 1.52 times higher, and the smallest trip margin of the nine lines is 1.27 on the propulsion line. Two bought units fed from the bus, the thruster and the S-band transceiver, have stated input ranges that end at 28 V, a stress ratio of 1.21 at the over-voltage flag (D4-DR-17, D4-DR-18). A worst-case analysis of the bus-voltage telemetry gives ±0.25 V (±2.6 % state of charge) by extreme value analysis, confirmed by RSS and Monte Carlo, which is larger than the 0.2 V gap between the AOCS safe-mode and cascade thresholds; that is recorded as design-review finding D4-DR-08.

## Problems

**10.1** A solid tantalum capacitor is proposed on the EOSAT-1 bus inside a unit that may reach +60 °C. Using EEE-INST-002, find the minimum voltage rating.

**10.2** The FPA cooler line carries 15.0 W of constant-power load and is shed at 27.8 V. The line switch is a 100 V MOSFET with $R_{DS(on)}$ = 15.1 mΩ. Find the worst-case current, the drain-source stress ratio and the conduction loss, and state whether the switch passes EEE-INST-002 derating on voltage.

**10.3** Repeat the bus-voltage WCA of §10.4.2 with 1 % resistors of 100 ppm/K and 0.5 % end-of-life drift, keeping the reference and converter terms. What is the worst-case error at 26.1 V in volts and in state of charge? Compare it with the gap between `eps_safe_v` and `aocs_safe_v`.

**10.4** Explain why the 33.4 V bus cap in the simulator code is not the right derating input, and which configured value is.

**10.5** Compare the EEE-INST-002 and ECSS-Q-ST-30-11C Rev.2 derating factors for a power MOSFET (drain-source voltage, gate-source voltage, drain current, power, junction temperature). Which standard is stricter on each?

**10.6** Write a derating waiver for an INA226-class current monitor (36 V common-mode maximum) kept on the PDM because of schedule. State the parameter, rating, applied stress, allowed value, duration and conditions of overstress, and the alternatives.

**10.7** In worked example (b), the data sheet turns out to give $T_{j\max}$ = 125 °C. What is the ECSS junction-temperature limit, what is the margin at the +60 °C alarm limit, and what is the largest junction-to-unit thermal resistance that would pass?

**10.8** At what bus voltage does the battery heater current reach its 0.5 A trip? Is that voltage reachable?

### Answers

**10.1** Load ratio 0.50 at ≤ 70 °C; minimum rating 34.0/0.50 = 68.0 V.

**10.2** 15.0/27.8 = 0.540 A; stress 34.0/100 = 0.34 (limit 0.75: passes); loss 0.540² × 0.0151 = 4.4 mW.

**10.3** Resistor tolerance 1.95 %; worst-case error ±1.065 V, ±11.1 % state of charge. The uncertainty band is 2.13 V wide, wider than the 1.6 V gap between 27.7 V and 26.1 V, so even the EPS and AOCS safe-mode levels could no longer be told apart by absolute voltage.

**10.4** 33.4 V is a code constant of the simulator's EPS model and the hardware has no such cap; the battery reaches 33.6 V at full charge and the design declares 34.0 V abnormal with its over-voltage flag, so 34.0 V is the highest configured voltage and the derating input.

**10.5** Drain-source voltage: EEE 0.75, ECSS 0.80 (EEE stricter). Gate-source: EEE 0.60, ECSS 0.75 (EEE stricter). Drain current: 0.75 both. Power: EEE 0.60, ECSS 0.65 (EEE stricter). Junction temperature: EEE at most 125 °C or $T_{j\max}$ − 40 °C; ECSS 110 °C or $T_{j\max}$ − 40 °C, 125 °C only for evaluated parts with $T_{j\max}$ ≥ 150 °C (ECSS stricter).

**10.6** Parameter: input common-mode voltage; rating 36 V; applied up to 34.0 V (stress ratio 0.944); allowed 28.8 V; overstress whenever the bus exceeds 28.8 V, roughly the upper half of the state-of-charge range, so most of the mission; alternatives INA228-Q1 (85 V) or INA901-SP (65 V, QML-V). The overstress is continuous, so the waiver should be rejected.

**10.7** Limit min(110, 125 − 40) = 85 °C; margin 85 − 90 = −5 K (fails); largest resistance (85 − 60)/1.5 = 16.7 K/W.

**10.8** $V = 0.5 \times 103.68$ = 51.8 V; no, the bus cannot exceed the 34.0 V flag level in normal operation.

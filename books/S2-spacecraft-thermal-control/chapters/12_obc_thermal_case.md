# Chapter 12 — The OBC thermal case: an end-to-end study

> **Recommended background.** Chapters 5, 6, 9 and 11. The chapter retells, checks and extends the author's November 2026 study of EOSAT-1's onboard computer (`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`) and the network design note that came out of it (`docs/plan_2026-11/THERMAL_MODEL.md`), with the hardware ratings of the ISIS iOBC and GomSpace NanoMind A3200 datasheets and the margin rules of ECSS-E-ST-31C and GEVS. S6, *Onboard Computers and FPGAs*, takes the board-level view of the same unit; O1, *Spacecraft Mission Operations*, Chapters 17 and 18, uses its operational consequences.

The earlier chapters taught methods one at a time. This one follows a single question through all of them, the way a real thermal problem arrives: from a user, about one unit, with no warning that the answer will change the model, the limits, a heater and an operations manual. In November 2026, during a walkthrough of the EOSAT-1 simulator, the instructor found that the OBC heater could win back only about 4.5 K of an injected cold soak and asked a short question: how cold could the OBC get? The answer took two documents and a new thermal model.

The chapter is written as a design story that a student can repeat with the scripts in `analysis/`. It starts with the model as it was, shows by hand why it could not answer the question, builds the first-order estimate that pointed the way, describes the physical network that replaced it and checks that network independently, then works through the new limits, the survival heater, the cold soak and the operational consequences. It ends with what the study teaches about model fidelity in simulators, including one finding (S2-DR-12) that the original study did not make.

## Learning outcomes

By the end of this chapter you will be able to:

1. Diagnose a thermal model's structural limitation from its equations and hand checks, before running it.
2. Show how internal dissipation sets the bus temperature (about 0.9 K/W for EOSAT-1) and what that means for operating modes.
3. Re-base unit limits on hardware allowable temperatures with a stated margin, and propagate the change to monitoring, heaters and procedures.
4. Size a survival heater against its authority and a cold soak, and decide what not to fix with heater power.
5. Present a thermal analysis with labelled numbers and a reproducible script, and check another model against it.

---

## 12.1 The question: how cold can the OBC get?

The question was asked of a simulator, but it is the question a thermal engineer is asked of a design: what is the lowest temperature this unit reaches in any credible situation, and does it stay inside its allowable range? It teaches well for several reasons.

First, the answer depends on everything at once: the environment, the attitude, what is powered, what the heaters do and how the unit is mounted. No single number in the configuration answers it.

Second, the model in use at the time could produce a number, and the number was wrong for a structural reason that no choice of parameter values could have fixed.

Third, the answer had consequences outside thermal engineering. The OBC's monitoring limits, its heater setpoints, the instructor's failure-injection defaults, the operations manual and the contingency cards all had to change. A thermal analysis that stops at a temperature leaves most of the work undone.

The study labelled every number by its origin: **[Sim]** measured on the simulator, **[Calc]** hand calculation, **[Cfg]** read from configuration, **[Assumed]**, and **[Datasheet]**. This chapter keeps that discipline, using the volume's own labels (Chapter 1): results from this volume's scripts are calculated, results quoted from the study are marked as simulator measurements.

---

## 12.2 The zone model and its fixed sink

### 12.2.1 Equations and hand checks

Before November 2026 the simulator's OBC was a first-order zone. Its equation, as configured, was

$$C\,\frac{dT}{dt} = UA\left(T_{\mathrm{sink}} + \delta_{\mathrm{soak}} - T\right) + G\left(T_{\mathrm{bat}} - T\right) + P_{\mathrm{htr}},$$

with $C$ = 800 J/K and a time constant of 900 s, so $UA = C/\tau = 0.889$ W/K to an internal sink fixed at +10 °C in eclipse and +12 °C in sunlight; $G$ = 0.1 W/K to the battery zone; a 4 W heater under a +5/+10 °C thermostat; and an instructor cold soak $\delta_{\mathrm{soak}}$ that lowered the sink and stepped the node by the same amount (OBC_THERMAL_ANALYSIS §2).

Everything about this model can be computed by hand. The effective time constant is

$$\tau_{\mathrm{eff}} = \frac{C}{UA + G} = \frac{800}{0.989} = 809\ \mathrm{s},$$

the heater's authority is $4/0.989 = 4.04$ K (4.5 K if the battery path is ignored, which is the figure the walkthrough found), and the steady state is

$$T_{ss} = \frac{UA\,(\bar T_{\mathrm{sink}} + \delta_{\mathrm{soak}}) + G\,\bar T_{\mathrm{bat}} + P_{\mathrm{htr}}}{UA + G},$$

with the orbit-average sink $\bar T_{\mathrm{sink}} = 0.363 \times 10 + 0.637 \times 12 = 11.27$ °C at the run's eclipse fraction.

### 12.2.2 Worked example WE12.1: reproducing the zone model

**Inputs.** As above; battery means measured in each run (OBC_THERMAL_ANALYSIS §4.1).

**Method.** The steady-state formula for the six cases the study ran, compared with the simulator's means; the periodic orbit swing from the exact first-order response to the 2 K square-wave sink, checked by direct integration. Script `analysis/ch12_obc_zone.py`.

**Results.**

**Table 12.1** — The zone model's steady states by hand against the simulator (calculated; `analysis/ch12_obc_zone.py`; simulator means from OBC_THERMAL_ANALYSIS §4.1).

| Case | Soak (K) | Battery mean (°C) | Heater (W) | Hand T_ss (°C) | Simulator mean (°C) | Difference (K) |
|---|---|---|---|---|---|---|
| Nominal, lines on | 0 | +7.45 | 0 | +10.89 | +10.96 | +0.07 |
| Heater lines off | 0 | +0.37 | 0 | +10.17 | +10.25 | +0.08 |
| Soak −25, heater off | −25 | −5.44 | 0 | −12.89 | −12.76 | +0.13 |
| Soak −25, heater on | −25 | +16.69 | 4 | −6.61 | −6.85 | −0.24 |
| Soak −60, heater off | −60 | −13.51 | 0 | −45.16 | −45.03 | +0.13 |
| Soak −60, heater on | −60 | +7.59 | 4 | −38.99 | −39.23 | −0.24 |

All six agree within 0.25 K, inside the 0.6 K standard deviation of the process noise the zone model carried. The deterministic orbit swing is 1.64 K by the closed form and by integration (the study quoted 1.8 K, an estimate made without the battery path).

**Sanity check.** A first-order system driven by a square wave of amplitude $A$ with dwell times $t_1$ and $t_2$ has a peak-to-peak response $A(1 - a_1)(1 - a_2)/(1 - a_1 a_2)$, with $a_k = e^{-t_k/\tau}$. With $A = 2 \times 0.889/0.989 = 1.80$ K, $t_1$ = 0.363 orbit and $\tau$ = 809 s, this gives 1.64 K, and the integration agrees to 0.001 K.

### 12.2.3 What the model could not show

The hand checks reveal the problem without running a single extra case. Nothing in the equation depends on what the spacecraft is doing. The sink is a configured constant, so:

- **Safe mode and load shed made no difference.** Switching off the payload, the cooler and the wheels changed nothing at the OBC; switching off the heater lines cost 0.7 K, all of it through the battery path.
- **The OBC did not heat itself.** Its 3 W of dissipation (half the 6 W OBC line in `eps.yaml`) did not appear in the node. Its own temperature was set entirely by the sink.
- **Limits and model disagreed.** The OBC's monitoring limits were yellow +5 °C and red 0 °C, while real CubeSat OBCs are rated to −25 °C (ISIS iOBC [iOBC]) or −30 °C (NanoMind A3200 [A3200]). The model's nominal OBC sat at +9 to +12.5 °C, below the manual's own "nominal 15–50 °C".
- **The heater's job was a yellow alarm.** With the ON point at +5 °C, equal to yellow-low, every heater cycle was by construction a limit violation.

The model could answer "how cold can the OBC get?" only with "as cold as the instructor makes it". For a training simulator whose purpose includes teaching that a powered-down spacecraft gets cold, that was a structural failure. The study's recommendation R2 put a number on the temptation to fix it with heater power: to hold the old green floor of +6.5 °C under the default −25 K soak, the heater would need

$$P = 0.989 \times 6.5 - 0.889\,(11.27 - 25) - 0.1 \times 7.5 = 17.9\ \mathrm{W},$$

72 % of EOSAT-1's 25 W nominal orbit-average load, for a box that real missions do not heat at all.

---

## 12.3 A first-order bus balance by mode

The step that pointed the way was a single-node radiative balance of the whole bus (OBC_THERMAL_ANALYSIS §4.4; this volume's NUMBERS H4 redoes it with the configured coatings). For an isothermal body absorbing environmental heat $Q$ and dissipating $P$ internally,

$$\varepsilon A \sigma T^4 = Q + P,$$

so

$$\frac{dT}{dP} = \frac{T}{4\,(Q + P)} .$$

The bus temperature therefore falls with internal dissipation at a rate fixed by its absolute temperature and its total heat throughput. With EOSAT-1's configured surfaces (εA = 0.247 m²) the slope is 0.68 K/W in the hot case, 0.81 K/W in nominal operations and 0.99 K/W in the cold-season load shed (calculated; `analysis/ch12_obc_modes.py` from NUMBERS H4). The study, with assumed coatings, found 13 to 20 K between nominal and load shed whatever the absorptance, and about 0.9 K/W.

### 12.3.1 Worked example WE12.2: dissipation and bus temperature on the network

**Inputs.** The full EOSAT-1 network (`tcs.yaml`); nominal environment; nadir attitude at β −30.4°; the nominal load map scaled uniformly from 8 to 45 W; heater lines off so that the heaters do not mask the slope; the simulator's array convention.

**Method.** Periodic steady state for each load; linear fit of orbit-average temperature against $P_{\mathrm{int}}$. Second route: the single-node slope. Third: the simulator engine's mode-to-mode change, which also changes attitude. Script `analysis/ch12_obc_modes.py`.

**Results.** At fixed attitude the structure moves 0.86 K/W (0.95 K/W at the low end of the range, 0.78 K/W at the high end) and the OBC 1.05 K/W. In the engine, going from nominal with the cooler running (38.5 W) to the load shed (7.7 W) cools both the structure and the OBC by 0.99 K/W. The OBC sits above the structure by its own dissipation over its mount, $3\ \mathrm{W}/0.654\ \mathrm{W/K} = 4.6$ K by hand and 5.2 K on average in the network runs, where the OBC also exchanges heat with the warmer units around it.

![Figure 12.2](figures/out/fig_S2_12_2_k_per_w.png)

**Figure 12.2** — Orbit-average structure and OBC temperature against internal dissipation on the EOSAT-1 network at fixed nadir attitude (nominal environment), with the OBC's orbit range shaded, and the simulator engine's OBC by operating mode. The engine's mode points fall close to the fixed-attitude line except safe mode, where pointing +X at the Sun changes the absorbed heat as well as the dissipation.
*[Source: `analysis/ch12_obc_modes.py`; engine points from OBC_THERMAL_ANALYSIS §8.1.]*

**Sanity checks.** The single-node slope falls as the bus warms, and so does the network's (0.95 to 0.78 K/W from 8 to 45 W), as $T/(4(Q+P))$ predicts. The OBC's slope exceeds the structure's because its own share of the load rises with the scaling and its mount adds a dissipation-proportional offset.

**What it means for modes.** About 1 K per watt is the rule of thumb the study arrived at and the network confirms. Every operating decision that changes internal power changes the bus temperature in proportion: the 15 W cooler is worth about 13 K on the structure (the engine shows +23.1 °C with it and +9.9 °C without), a load shed to 7.7 W costs 17 to 31 K on the structure depending on what it sheds from, and safe mode, with less power and a Sun-pointed attitude, sits about 9 K below the cooler-off nominal in the engine.

---

## 12.4 The physical network and its calibration

The author's ruling after the study was short: move the limits towards hardware, make the simulator cool down when less power is used, and if possible build a proper thermal model. The result is the 16-node network that this volume has used since Chapter 6 (`tcs.yaml network:`, THERMAL_MODEL.md): the structure, six body panels, two wings, the OBC, battery, transponder, imager, AOCS units, propulsion module and catalyst bed, with sourced masses and coatings, absorbed sun, albedo and Earth infrared through the flat-plate view factor, conduction, internal radiation, and the dissipation the electrical power subsystem actually delivers on each line. The free parameters were the conductances and the coating of the non-cell areas, calibrated against design targets: the battery between +5 and +25 °C under its thermostat in nominal operations, the OBC between +10 and +35 °C, the OBC near −5 °C with lows of −10 to −20 °C in a long cold-season load shed, the FPA holdable at −15 °C in nominal operations, and energy conservation (THERMAL_MODEL.md §5).

### 12.4.1 An independent check of the network

A model built and calibrated in one code needs to be reproduced in another before anyone relies on it. This volume's harness (`analysis/ch09_harness.py`) uses the simulator's own network parser and flux routine but its own integrator, thermostat logic and geometry (circular orbit, cylindrical shadow, idealised attitude laws). Running it on the seven cases of the study's §8.1 tests the integrator and the case set-up, and exposes any physics the engine adds that the configuration does not show.

**Table 12.2** — Harness against the simulator engine, orbit-average temperatures, harness minus engine in kelvin (calculated; `analysis/ch09_harness.py`, `analysis/ch12_obc_modes.py`).

| Case | Structure | OBC | Battery | Imager |
|---|---|---|---|---|
| Nominal, cooler off | +0.8 | +1.0 | −0.6 | +0.4 |
| Safe mode (COARSE_SUN) | +8.4 | +8.6 | −0.2 | −8.1 |
| Load shed, lines off | −0.2 | −0.2 | −1.2 | −1.8 |
| Load shed, lines on | +0.3 | +0.4 | −0.1 | −1.2 |
| Cold-season load shed, lines off | −0.1 | −0.1 | −1.1 | −2.0 |
| Cold-season load shed, lines on | +0.4 | +0.5 | +0.3 | −1.4 |
| Hot case, imaging all orbit | +0.0 | +0.2 | −3.6 | +0.2 |

Six of the seven cases agree within 1 K on the structure and OBC, and each remaining residual has an identifiable cause. The **battery in the hot case** runs 3.6 K warmer in the engine because the engine adds the battery's I²R and charge-inefficiency heat (`tcs.yaml battery_heat`, with `eps.yaml` internal resistance 0.05 Ω and charge efficiency 0.94), which the harness omits; with the battery charging hard every sunlit period this is about 1 W, which across 0.30 W/K accounts for the difference. The **imager** runs 1 to 2 K colder in the harness's load-shed cases, consistent with the harness's tumbling average differing from the engine's drifting attitude for an isolated node with one radiating face. The **safe mode** residual of 8 K, with opposite signs on the bus and the imager, is the roll about the Sun line: the harness puts the orbit normal on +Z, and the engine's AOCS law evidently orients the −Z radiator differently (§11.1.2).

### 12.4.2 Finding S2-DR-12: the array's surplus electrical power leaves the model

To get the agreement of Table 12.2 the harness had to adopt one convention it would not otherwise have chosen. The simulator subtracts each cell face's full maximum-power output from that face's absorbed heat, whatever the electrical load (`eps_basic` publishes maximum-power currents, `tcs_basic._electrical_inputs` subtracts them). The loads then return only what they consume as dissipation. Orbit-averaged, the difference between what the array could deliver and what the spacecraft uses leaves the thermal network: 27.1 W in the cooler-off nominal case, 40.0 W in safe mode with the wings and +X face on the Sun, 12.9 W in the load shed and 11.0 W in the hot case (calculated; `analysis/ch12_obc_modes.py`). The simulator's own energy check closes, because it counts absorbed heat after the subtraction.

In a spacecraft with a full battery the surplus has nowhere to go but into heat on board: in the cells, if the power system moves the array off its maximum-power point, or in a shunt regulator. With an energy-conserving convention (the array delivers only what the loads and the battery use) the harness puts the structure 4.1 to 5.8 K warmer than the simulator in the cold and nominal cases, and 1.6 K warmer in the hot case, where the loads use most of the array.

**Options for the design review:** (1) make the electrical power model curtail array output to the load plus battery acceptance and have the thermal model subtract only what is delivered, leaving the remainder as panel heat, which is the physically correct fix; (2) keep the present convention and state it as a deliberate cold bias of the training model, with the size given here; (3) for design analysis, use the simulator convention for cold cases and the energy-conserving one for hot cases, as Chapter 11 does, until the thermal-balance test of Chapter 13 settles which the hardware follows. The finding does not change any conclusion of the OBC study: every effect it reports is a difference between modes, which the bias shifts but does not reverse.

### 12.4.3 The network over one orbit

Figure 12.1 shows the OBC over one orbit in three cases on the network, against the zone model that preceded it.

![Figure 12.1](figures/out/fig_S2_12_1_obc_models.png)

**Figure 12.1** — The OBC node over one orbit: the retired zone model, identical in every mode, against the 16-node network (harness, simulator array convention) in nominal operations with the cooler off, in a load shed with heater lines off and in the same load shed in the cold season. The network's load-shed OBC crosses the −10 °C heater ON point at the bottom of each orbit in the cold season. Grey: eclipse in the nadir cases.
*[Source: `analysis/ch12_obc_zone.py`, keys `zone_trace_nominal` and `network_trace_*`.]*

The network does what the zone model could not: the OBC follows the spacecraft's power state, swings 9 to 11 K per orbit instead of 1.6 K, and lags the eclipse by most of its own time constant, its minimum arriving shortly after eclipse exit.

---

## 12.5 New limits and the survival heater

### 12.5.1 Re-basing the limits on hardware

The study's recommendation R3 was to choose between keeping the old limits as deliberately conservative training values, with a statement saying so, and moving to an envelope derived from hardware. The author chose the second. The new envelope starts from the iOBC-class rating of −25 to +65 °C [iOBC] [EXTENSION X1] and keeps a 5 K margin at the cold end:

- **red-low −20 °C** (5 K inside the rating), **yellow-low −10 °C**;
- **OBC heater ON −10 °C, OFF −5 °C**, so that a running heater coincides with the yellow limit and means "the spacecraft is cold";
- high side unchanged at yellow +60 °C, red +70 °C.

The change touched `mcs/limits.yaml` (parameter 0x0406), the onboard monitoring definition (S12 0x0406, low limit 0 → −20 °C), the TCS event thresholds in `tcs.yaml`, the heater thermostat, the manual's nominal range (now +20 to +35 °C with the cooler running and +10 to +20 °C without), and the English and French cards (OBC_THERMAL_ANALYSIS §8.4). Propagating a limit change through every place that uses it is part of the thermal engineer's job, and a common source of operational defects when it is not done: the study found a workbook still quoting "line 6 if temp_obc < 0 °C" after the change.

### 12.5.2 Finding S2-DR-01: the OBC red-high limit

The high side was left at red +70 °C and yellow +60 °C on the grounds that the ratings were "65–85 °C" (OBC_THERMAL_ANALYSIS §8.5). That range mixes two parts: the iOBC is rated to +65 °C [iOBC] and the A3200 to +85 °C [A3200]. EOSAT-1's limits are based on the iOBC class, so a red-high of +70 °C lies 5 K above the unit's rating and the yellow-high only 5 K below it. The series baseline assigns this finding to S2.

The thermal analysis shows that the limit can be brought inside the rating at no cost. The worst predicted OBC temperature in any design case is +40.0 °C (HOT-OP, Chapter 11), +50.0 °C with the 10 K pre-correlation uncertainty, and +42.6 °C at the Monte Carlo 95th percentile. A red-high of +60 °C (5 K inside the rating, matching the cold side) and a yellow-high of +55 °C would leave 10.0 K between the design maximum and the new red limit. **Options:** adopt red +60 / yellow +55 °C (recommended, and the subject of problem 5); or name an OBC part rated to at least +75 °C and re-base the whole envelope on it, which would also move the cold limits. The author ruled on 15 December 2026 that `tcs.yaml` owns this limit, at +60 °C with a warning at +50 °C, so the first option stands with the yellow value at +50 °C; +50 °C is also the design maximum with its uncertainty, so a warning there means the prediction has been exceeded. `mcs/limits.yaml` still holds +60 and +70 °C and `fdir.yaml` still acts at 65 °C (S2-DR-21).

### 12.5.3 The survival heater

The OBC heater keeps its 4 W and its line (PDM line 6) but changes role. With the network, the nominal OBC sits at +8 to +20 °C with the cooler off and +22 to +33 °C with it running (OBC_THERMAL_ANALYSIS §8.1); the heater never runs. Its authority, 6.1 K including the internal radiative path (6.7 K on conduction alone, Chapter 9), is small, and that is the right size for its new job: catching the bottom of each orbit in a long cold-season load shed, where the network OBC dips to −12.6 °C with lines off (engine) and the harness's design case SURV-OFF reaches −12.2 °C. With the lines on, the heater's duty is 0 % in every design case of Chapter 11, because the battery heater's 8 W warms the structure enough to keep the OBC above −10 °C. The case in which it does run is a cold soak.

---

## 12.6 Cold soak and heater authority

### 12.6.1 The soak on the network

On the network the instructor's `cold_soak` is an extra heat leak $G_{\mathrm{zone}}\,\delta$ out of the zone, as if its mounting interface were $\delta$ colder, plus an immediate step of $\delta$ (THERMAL_MODEL.md §6). For the OBC, $G_{\mathrm{zone}}$ is its 0.6 W/K mount, so the default −20 K soak extracts 12 W. Because that leak also drains the structure through the mount, the zone moves by more than the offset.

### 12.6.2 Worked example WE12.3: the default soak and the deepest recoverable soak

**Inputs.** From the cooler-off nominal state (harness, simulator convention, β −30.4°): soak −20 K with heater lines off for three orbits (4.7 h), lines on for four orbits (6.3 h), then cleared. The study's engine run used 4 h and 6 h. Then a scan of soak depths with the lines on from the start.

**Method.** Harness with the soak as a constant leak and the initial step. Script `analysis/ch12_obc_soak.py`.

**Results.**

**Table 12.3** — OBC under the default −20 K cold soak, harness against the simulator engine (calculated; engine values from OBC_THERMAL_ANALYSIS §8.2).

| Phase | Harness mean / min (°C) | Engine mean / min (°C) |
|---|---|---|
| Before the soak | +15.3 | +14.9 |
| Soak, heater lines off | −13.9 / −19.9 | −13.6 / −20.4 |
| Soak, heater lines on | −8.3 / −11.6 (OBC heater duty 53 %) | −8.6 / −12.8 (duty 55 %) |
| After clearing | +14.7 | +12.6 |

The zone moves 1.46 times the offset (the engine's "about 1.4×"). The scan with lines on gives: at −15 K the heater cycles at 15 % duty with a minimum of −10.0 °C; at −20 K, 50 % duty, minimum −11.6 °C; at −25 K the heater runs continuously (100 %) and the OBC averages −10.7 °C with a minimum of −16.5 °C; at −30 K and deeper the OBC falls to its red limit or below even with the heater on. The deepest soak the 4 W heater wins back to its thermostat band is therefore −20 K, the default the configuration now uses.

![Figure 12.3](figures/out/fig_S2_12_3_soak.png)

**Figure 12.3** — The OBC under the default −20 K cold soak from the cooler-off nominal state: heater lines off for three orbits, on for four, then the soak cleared (blue), against the case where the lines stay off (grey). With the lines on the heater cycles in its −10/−5 °C band; passively the OBC touches the −20 °C red limit at the bottom of each orbit.
*[Source: `analysis/ch12_obc_soak.py`, key `fig12_3`.]*

**Sanity checks.** (1) The harness reproduces the engine within 0.4 K on the soak means and within 3 percentage points on the duty. (2) Heater authority sets the depth limit: the soak's leak at −25 K is 15 W, and with a network gain of 2.44 K per watt at the OBC (calculated by adding 1 W to the OBC node in the orbit-average steady state), the 4 W heater recovers about 9.8 K of the −36 K the soak would otherwise impose ($1.46 \times 25$), which is not enough to reach −10 °C.

### 12.6.3 Worked example WE12.4: what not to fix with heater power

The zone model's R2 asked for 17.9 W to hold +6.5 °C under a −25 K soak. The same question on the network (orbit-average steady state, cooler-off nominal inputs, battery heater at its nominal duty) gives **11.1 W**. The network needs less because the OBC's own 3 W and the warmer structure now help. Holding the new yellow-low floor of −5 °C under the default −20 K soak takes 3.5 W, which is why the 4 W heater just manages it (Table 12.3).

The conclusion is the same on both models. Either figure is a large fraction of a 6U's power for a unit whose real hazard is an instructor's failure injection; no orbit EOSAT-1 flies demands it. The thermal engineer's job is to choose the soak depth and the heater so that the training exercise teaches what it claims ("the heater can recover this"), and to label anything deeper as a test of limits and survival. The configuration now does both: the OBC soak defaults to −20 K, and the instructor console documents deeper soaks as beyond heater authority.

---

## 12.7 Operations consequences

### 12.7.1 Safe mode and load shed

The network makes the spacecraft's power state visible in its temperatures, and that changes what operators must watch.

- **Safe mode** costs about 9 K on the bus compared with the cooler-off nominal (engine: structure +0.6 °C against +9.9 °C). The battery heater cycles at 22 % (engine) and the OBC stays near +5 °C, inside green. The manual's advice to keep heater lines 5 and 6 powered under thermostat in safe mode (`manual/03_tcs.md` §6) follows from this.
- **A long load shed with heater lines off** takes the battery below its 0 °C charge limit (−7 °C in the engine's nominal-season run, −15.3 °C in the cold-season design case). Line 5 must stay powered; Chapter 9 showed that the FDIR duty limits currently undo that (S2-DR-08).
- **The OBC in a cold-season load shed** reaches its −10 °C heater ON point at the bottom of each orbit. A yellow OBC limit in this situation is the system working as designed; the card that handles it should say so, so that operators do not chase it.

Problem 3 asks which face to point at the Sun in safe mode. The harness answers it: with +X at the Sun the OBC averages +10.7 °C in the cold environment, while with −Y at the Sun it averages −6.6 °C, because the solar array drive axis (body Y) then points at the Sun, the wings turn edge-on and the array's orbit-average capability collapses from 53.5 W to 5.4 W, which would leave the spacecraft power-negative (calculated; `analysis/ch12_obc_modes.py`). The thermal and power answers agree: +X.

### 12.7.2 The FPA monitors in long survival

With the payload off, the uncooled imager follows its isolated radiator down to −23 to −27 °C in the engine's load-shed runs. The FPA's monitoring bands, derived from the regulated detector (warning −22 °C, alarm −25.5 °C, `tcs.yaml fpa_envelope`), then raise a yellow, and in the cold season a red, which fires the onboard rule "FPA overtemp → payload off" on a payload that is already off. The author ruled that the FPA monitors carry a validity condition (parameter 0x0426, set while the payload is powered or the cooler or decontamination heater runs), so an unpowered imager goes unchecked (OBC_THERMAL_ANALYSIS §8.6). That ruling is correct for monitoring and leaves the survival question to design: an unchecked imager at −30.5 °C is still 5.5 K below its survivable limit (S2-DR-02, Chapters 10 and 11). The gating hides the symptom and the survival heater or operational rule of Chapter 10 treats the cause; both are needed.

### 12.7.3 The FPA in the hot season

Chapter 10 showed that the cooler holds −15 °C only while the imager stays below +17.7 °C idle or +16.5 °C imaging. In the hot environment the imager island's idle equilibrium is +21.2 °C (Chapter 10, WE10.2), so the cooler's floor is −11.7 °C before any imaging starts, and −9.1 °C at the end of a 10-minute pass (calculated; `analysis/ch12_obc_modes.py`). The −15 °C setpoint is unreachable in the hot season whatever the imaging plan. Two operational rules follow, for finding S2-DR-11:

1. In the hot season, command the cooler setpoint to −8 °C (inside the commandable −20 to 0 °C envelope, 1 K above the floor at the end of a 10-minute pass), so that the loop regulates instead of saturating and the detector temperature is stable through each pass.
2. Limit continuous imaging in the hot season to about an hour: starting from the idle equilibrium, the imager reaches the sink temperature at which the floor rises to the −3 °C imaging-readiness limit after 66 minutes of continuous imaging.

Both are planning constraints, and both belong in the activity definitions the planner checks (`planning/activity_types.yaml`) as well as in the payload operations cards.

---

## 12.8 Lessons for model fidelity in simulators

The OBC study is a small case, but it carries most of what a thermal engineer needs to know about the models inside simulators, digital twins and training systems.

**Look at the equations before the outputs.** Every structural limitation of the zone model was visible in its equation and in a page of hand checks: a fixed sink cannot respond to power state, and a node without a dissipation term cannot heat itself. The hand checks also proved that the simulator integrated its equation correctly (six cases within 0.25 K), which separated a wrong model from a wrong implementation.

**Check against physics with a first-order estimate.** The single-node balance, with assumed coatings, predicted the size of the mode effect (about 1 K/W) before any network existed, and the network confirmed it. An estimate that cheap should precede any model change.

**Calibrate to design intent, then check independently.** The network was calibrated against stated targets, and this volume's independent harness reproduced it within 1 K in six of seven cases. The disagreements were informative: the battery's own heat (an engine term the configuration does not make obvious), the safe-mode attitude law, and the array convention.

**An energy check tests only the terms a model includes.** The simulator's energy check closes to 1 J per three hours, yet up to 40 W of array surplus leaves the model (S2-DR-12). It says nothing about energy the model never counted. Independent reproduction, with a deliberately different convention, is what exposes such terms.

**Training models have different fidelity needs from design models.** A design model must be right about extremes; a training model must be right about cause and effect. The zone model failed the second test, which is the one that matters for teaching operators. The network passes it: switch something off and the spacecraft gets colder, at a rate an operator can learn.

**Limits come from hardware, through margins.** The old limits were neither hardware limits nor model predictions; they were a third thing with no stated basis. Re-basing them on the iOBC rating with a 5 K margin, and placing the heater's ON point at the yellow limit, made every number traceable. The remaining exception, the red-high above the rating (S2-DR-01), shows how easily an untraced number survives a review.

---

## Summary

The OBC study began with a question (how cold can the OBC get?) that the simulator's zone model could not answer, because its fixed +10/+12 °C sink ignored what the spacecraft was doing and its node carried no self-heating. Hand checks reproduced the model within 0.25 K and exposed the limitation without new runs. A single-node balance predicted that internal dissipation sets the bus temperature at about 1 K/W, and the 16-node network that replaced the zone model confirms 0.86 K/W on the structure at fixed attitude and 0.99 K/W across the engine's operating modes. This volume's independent harness reproduces the network within 1 K in six of seven cases, and identifies the safe-mode attitude law, the battery's own heat and the array convention as the sources of the remaining differences.

The OBC's limits were re-based on the iOBC-class −25 to +65 °C rating with a 5 K margin at the cold end, and its 4 W heater became a survival heater switching at −10/−5 °C; the high-side limit remains above the rating (S2-DR-01). The heater recovers soaks down to −20 K and no deeper. Holding the old +6.5 °C floor under a −25 K soak would take 11.1 W on the network (17.9 W on the zone model), a cost that should not be paid for a failure-injection case. The study's operational consequences extend to the battery heater line in load shed, the FPA monitors in survival and the cooler setpoint in the hot season. The independent check adds one finding the study did not make: the simulator discards the array's surplus electrical power, which makes it up to 6 K colder than an energy-conserving model (S2-DR-12).

## Problems

1. **Reproduce the six-case hand check.** Using the zone-model equation of §12.2.1 with C = 800 J/K, τ = 900 s, G = 0.1 W/K, the orbit-average sink of 11.27 °C and the battery means of Table 12.1, compute the steady OBC temperature for the soak −25 K, heater-on case. *Answer: (0.889 × (−13.73) + 0.1 × 16.69 + 4)/0.989 = −6.61 °C, against −6.85 °C simulated.*

2. **Deepest recoverable soak.** On the zone model, find the deepest soak from which the 4 W heater could bring the OBC back to +6.5 °C (the old yellow-low plus 1.5 K) with the battery at +7.5 °C. Then give the corresponding answer on the network from §12.6.2. *Answer: −9.4 K on the zone model; −20 K on the network, to the new −10/−5 °C band.*

3. **Safe-mode attitude.** Should EOSAT-1's safe mode point +X or −Y at the Sun for a warmer OBC? Give the cold-environment OBC mean for each and the array's orbit-average capability. *Answer: +X: OBC +10.7 °C, array 53.5 W; −Y: OBC −6.6 °C, array 5.4 W (the wings are edge-on). +X on both thermal and power grounds.*

4. **Move the OBC to the +Y wall.** If the OBC's 0.6 W/K mount were moved from the structure to the +Y panel (the battery's wall), what would happen to its nominal mean and minimum and its hot-case maximum? *Answer: nominal mean +15.3 → +11.3 °C and minimum +9.6 → +5.8 °C; hot-case maximum +37.5 → +30.4 °C. The +Y wall is the cold face, so the OBC runs about 4 to 7 K colder, which helps the hot case and costs margin in the cold case.*

5. **Change request for the OBC red-high limit.** Write the change request for S2-DR-01: current values, proposed values, basis and the parameters and files affected. *Answer (numbers): red-high +70 → +60 °C and yellow-high +60 → +50 °C (the `tcs.yaml` values, which own the limit by the ruling of 15 December 2026; +55 °C by the rule of Chapter 15 was the earlier proposal), against the iOBC +65 °C rating; design maximum +50.0 °C leaves 10.0 K to the new red limit; affects `mcs/limits.yaml` 0x0406, the `fdir.yaml` rule `obdh.temp > 65`, manual 03/08 and the cards; S12 0x0406 and `tcs.yaml event_thresholds` already hold +60 °C.*

6. **The FPA monitor gating.** In the engine's cold-season load shed the unpowered FPA node averages −26.7 °C. Against the FPA warning (−22 °C) and alarm (−25.5 °C) bands, explain what would happen without the 0x0426 validity condition, and what the gating does not fix. *Answer: the node would sit 1.2 K beyond the alarm band and trigger the payload-off rule on a payload already off; the gating suppresses the alarm but the imager remains below its −25 °C survivable limit (S2-DR-02).*

7. **An instructor exercise on heater authority.** Design a 30-minute simulator exercise that teaches heater authority with the OBC. State the injected soak, what the trainee should command, the expected duty and the expected OBC temperatures. *Answer (one design): inject a −20 K soak with heater lines off; the trainee recognises the yellow OBC limit, restores line 6; the heater cycles at about 50 % with the OBC between −12 and −5 °C; then inject −25 K and show the heater at 100 % with the OBC averaging −10.7 °C, so the trainee sees the limit of a 6.1 K authority.*

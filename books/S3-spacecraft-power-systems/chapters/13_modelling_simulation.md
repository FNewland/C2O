# Chapter 13 — Modelling and simulating the power system

> **Recommended background.** Chapter 2 (closed-form orbit-average generation), Chapter 6 (equivalent-circuit cell models), Chapter 9 (converters and charge control) and Chapter 12 (the three-route budget). ECSS-E-ST-10-02C Rev.1 on analysis as a verification method [ECSS-E-ST-10-02]; ECSS-E-ST-20C Rev.2 §5.5.3 on the computation of array output [ECSS-E-ST-20]. The EOSAT-1 simulator source is `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`.

Every number in the first twelve chapters came from a model. Some were a line of algebra, some a few hundred lines of Python, and some came from the open simulator that flies EOSAT-1 in the classroom and in O1, *Spacecraft Mission Operations*. A power engineer has to know which model answers which question, how far each can be trusted, and how to show a reviewer that a model is right enough for the decision it supports. This chapter treats the models themselves as engineering products. It sets out the fidelity levels available for the array, the converters, the battery and the loads; takes the simulator's EPS model apart and lists what it contains and what it leaves out; validates it against the closed form of Chapter 2 and against equivalent-circuit battery models, attributing every part of the difference to a cause; and ends with a design question that the simulator and an independent model answer differently.

## Learning objectives

By the end of this chapter you will be able to:

1. Choose a model fidelity for each EPS element (array, converter, battery, loads) to suit design, verification or operations, and state what each level can and cannot answer.
2. Describe the structure of EOSAT-1's simulator EPS model, its assumptions and the range over which it has been validated.
3. Validate a power model against an independent analysis and open data, attribute the residual to causes, and state its uncertainty in the form ECSS-E-ST-10-02 expects of verification by analysis.
4. Separate the agreement between two models from the uncertainty of their common inputs.
5. Use the simulator and an independent model together to answer a design question, and judge which to believe where they disagree.

---

## 13.1 Why model the EPS

### 13.1.1 Design, verification, training

Power-system models serve design, verification and operations, and one model rarely serves all of them well.

**Design** needs models that can be inverted and swept. The sizing chain of Chapter 5 and the duty-cycle formula of Chapter 12 are closed forms: given a load, they return an area; given an area, a duty. Their value is that the designer can see every term and change any of them in seconds. A design model that takes an hour to run gets run a dozen times in a project; one that takes a second gets run thousands of times, and the design space is explored instead of guessed.

**Verification** needs models whose uncertainty is known. Most power requirements are closed by analysis because no ground test can reproduce an orbit (Chapter 1, §1.3.4). ECSS-E-ST-10-02 accepts analysis as a verification method, and the verification control document then has to say what the analysis assumed and how it was checked [ECSS-E-ST-10-02]. A verification model is therefore judged less by its sophistication than by the evidence behind each input and by an independent check of its output. The closed form of Chapter 2 and the simulator's year sweep are such a pair.

**Training and operations** need models that behave like the spacecraft in time: that drain the battery through an eclipse, trip a line when a load faults, shed loads when the bus falls, and respond to commands. EOSAT-1's simulator was written for this customer. It runs at 1 Hz with the flight telemetry and command set, so operators in O1 learn the cards on it. Its EPS model has to be right where operators look (bus voltage, state of charge, line currents, the protection ladder) and only plausible where they do not.

The trap is to use a model built for one customer to answer another's question without checking that it can. Chapter 8 met this when it tried to compare direct energy transfer with maximum power point tracking on the simulator and found that the simulator has no current–voltage physics at all. This chapter makes the check systematic.

### 13.1.2 Fidelity levels

Figure 13.1 arranges the models of each EPS element into four levels. Level 1 is the budget: an orbit-average number per mode. Level 2 steps in time and tracks energy, with each element reduced to an efficiency or a constant. Level 3 adds circuit behaviour: current–voltage curves, converter averaged models, the battery as an equivalent circuit. Level 4 is physics: cell device models, switched circuits, electrochemistry.

![Figure 13.1](figures/out/fig_s3_13_1_fidelity.png)

**Figure 13.1** — Fidelity ladder of EPS element models. The shaded boxes are the levels of the EOSAT-1 simulator's `eps_basic` model: a level-2 array and load model, and level-1 converter and battery models stepped in time.

The levels are not ranked by quality. A level-4 array model needs spectral quantum-efficiency data, junction-by-junction radiation damage coefficients and temperature maps that a CubeSat project rarely has; fed with guesses, it produces precise numbers of unknown accuracy. The right level for a question is the lowest one whose omissions cannot change the answer. For the orbit-average energy balance of EOSAT-1, level 2 is enough, and Chapter 12 showed three independent level-1 and level-2 routes agreeing to a few per cent. For the converter input rating at eclipse exit, level 3 is the minimum, because the answer is a voltage that only an I–V model contains (Chapter 9). For the battery's response to a soft short, a level-3 equivalent circuit with a thermal node is needed (Chapter 10). For the cycle life of the cells over three years, nothing below an empirical ageing law will do, and even that carries the scatter of the laboratory data (Chapter 6).

---

## 13.2 Element models

### 13.2.1 Array: the K constant and the I–V curve

The simulator, the closed form of Chapter 2 and the budget of Chapter 12 all model the array with one number, the plane-of-array constant

$$K = S\,\eta_{cell}\,f_{inh}\,f_T\,\eta_{MPPT}\,\eta_{harn}\,f_{age}$$

so that the power delivered to the bus by a face of cell area $A$ is $K A \cos\theta$ times the illuminated fraction. For EOSAT-1, $K$ = 291.2 W/m² at beginning of life (BOL) and 267.2 W/m² at the three-year end of life (EOL) [NUMBERS H2.1, H2.3]. This is a level-2 model. It assumes that every term is a constant: that the array always sits at 65 °C in sunlight, that the tracker always finds the maximum power point with 97 % efficiency, that cells on a face share illumination equally, and that power scales linearly with irradiance and cosine.

Each assumption has a regime in which it fails. Partial shading breaks the linear area scaling: Chapter 5 showed that half-shading one cell of an 18-cell string costs 7.2 % of the string's power with a bypass diode and 30.2 % without one, while the K model, scaling with shaded area, predicts 2.8 % [ch05 N5.18, N5.20]. Temperature transients break the constant $f_T$: at eclipse exit a cold wing produces up to 20 % more than the constant model allows (§13.5). And anything that depends on voltage, such as the choice between DET and MPPT, the converter rating, or the cold-array over-voltage, is outside a K model altogether.

What the K model does well is orbit-average energy. Its error there is set by the uncertainty of its factors, and that uncertainty is worth computing explicitly, because it is far larger than the agreement between any two models that share the same K.

**Table 13.1** — Uncertainty budget of EOSAT-1's plane-of-array constant (relative, one standard deviation). Values marked as assumptions are engineering estimates stated here for the purpose of the budget (`analysis/ch13_k_budget.py`).

| Factor | Value in K | 1σ | Basis |
|---|---|---|---|
| Solar irradiance | 1361 W/m² | 0.04 % | 1360.8 ± 0.5 W/m² [KoppLean2011] |
| Cell efficiency, lot mean | 0.295 | 1.0 % | assumption |
| Inherent and assembly factor | 0.85 | 2.0 % | assumption; Chapter 5 implies 0.946 for the laid-out wing |
| Array temperature 65 °C | 0.926 | 2.2 % | assumption, σ = 10 K, with −0.0020 /K |
| Tracking and conversion | 0.97 | 1.0 % | Chapter 9 analyses 0.981 |
| Harness | 0.95 | 1.5 % | Chapter 10 computes 0.983 bottom up |
| Three-year age factor | 0.9175 | 3.0 % | assumption; Chapter 4 finds 0.987 from trapped radiation alone |
| **Root-sum-square, BOL / EOL** | | **3.6 % / 4.7 %** | Monte Carlo, 200 000 draws: 4.7 % |

*[Source: analysis/ch13_k_budget.py; eps.yaml `array_losses`]*

At EOL, one standard deviation of K is 12.5 W/m², or 2.1 W on the 45.67 W orbit-average generation at the worst β. The fifth percentile of the Monte Carlo distribution lies 7.6 % below the nominal. These numbers put the margin of Chapter 12 in context: the 22.8 W margin behind the 49.9 % GSFC figure is 10.6 standard deviations of the generation uncertainty, so the uncertainty of K is not a threat to EOSAT-1's energy balance. It does matter when someone quotes agreement between models as if it were accuracy. The closed form and the simulator agree to 1.4 % (§13.4.1); the uncertainty they share is 3.4 times larger, and agreement between them says nothing about it.

The budget is also biased in one direction. Several factors in the configuration are conservative by design: the temperature (the simulator's own thermal network puts the sunlit wing at 31.6 °C on average, finding S3-DR-11), the conversion efficiency and the harness efficiency. Replacing those three by the book's analysed values while keeping the configured ageing gives a best-estimate EOL constant of 299.8 W/m², 12 % above the design value (`analysis/ch13_k_budget.py`). A sizing constant is meant to sit on the safe side of the best estimate; what the budget must add is by how much.

### 13.2.2 Converter: efficiency or switching model

A converter can be modelled as a fixed efficiency (level 1), an efficiency map over load, input voltage and temperature (level 2), an averaged state-space model that captures its control loop and output impedance (level 3), or a switched circuit (level 4). Chapter 9 used all four implicitly: the loss model of §9.1.3 is an efficiency map built from conduction, switching, gate and core losses; the stability analysis of §9.4 used averaged impedances; and the inductor ripple of Appendix A is a switched-circuit result.

For the energy balance the fixed efficiency is adequate if its value is right. The simulator uses 0.97 for tracking and conversion together; Chapter 9's analysis of the proposed buck MPPT gives 0.9828 for conversion weighted over the EOL worst-β orbit and 0.9984 for perturb-and-observe tracking with a 0.3 V step, a product of 0.981 [ch09 N9.19, N9.30]. The constant is therefore 1.1 % conservative. Where the efficiency map matters is at light load: at a quarter of rated input the analysed efficiency falls to 0.962 because the fixed control and gate losses dominate [ch09 N9.18]. A spacecraft that spends long periods with most of its array in shadow, such as EOSAT-1 tumbling before wing deployment, runs its converters in that region.

### 13.2.3 Battery: energy bucket, equivalent circuit, physics

The simplest battery model, and the simulator's, is an energy bucket: state of charge in watt-hours, an open-circuit voltage that is a straight line from 24.0 V empty to 33.6 V full, a 0.05 Ω series resistance, a charge efficiency of 0.94 applied to the power going in, and a taper that reduces the accepted charge linearly between 90 and 100 % state of charge (`eps.yaml`, `battery`). It integrates energy exactly and produces a voltage that moves in the right direction.

The level-3 alternative is the equivalent circuit of Chapter 6: an open-circuit-voltage curve, a series resistance $R_0$, one or more resistor–capacitor pairs for the slow polarisation, and charge (ampere-hours) as the state. Its voltage is

$$V = V_{oc}(s) + I R_0 + v_{RC}, \qquad \frac{dv_{RC}}{dt} = \frac{I R_1 - v_{RC}}{\tau}$$

with $I$ positive on charge (the opposite sign from Chapter 6, where discharge is positive). For a given power demand $P$ the current follows from $P = V I$, a quadratic in $I$ at each time step. Charge control is then a constraint on $V$ and $I$, the constant-current and constant-voltage phases of Chapter 9, instead of a taper written in state of charge.

A level-4 electrochemical model (single-particle or Doyle–Fuller–Newman, as implemented in the open PyBaMM package [PyBaMM]) resolves lithium concentration in the electrode particles and electrolyte. It predicts behaviour outside the range of any fitted circuit, such as high-rate pulses and low temperature, but needs dozens of material parameters that a cell datasheet does not give. For a CubeSat it serves as a research tool and as a benchmark for the equivalent circuit (Appendix C).

The three battery levels give the same orbit-average energy. They differ in voltage, and the protection ladder of Chapter 11 acts on voltage, so §13.4.2 compares them where that matters.

### 13.2.4 Loads

Loads are usually the best-known part of a power model, because each unit has a datasheet power and a mode table. The modelling choices are in duty cycles and timing. A level-1 budget multiplies each unit's power by its duty (Chapter 12, Table 12.1). A level-2 model replaces the duty with a timeline: passes from the propagator and the station network, captures at given times, the cooler on from 300 to 1600 s of each imaging orbit. A level-3 load model adds the current profile of each unit, including the inrush that sets the over-current trip (Chapter 10, §10.2.4).

The load duties that come from other subsystems' models deserve the same scepticism as K. The battery heater's orbit average is 0.37 W in the nominal profile at the worst β, but 0.56 W in the quiescent profile and 0.64 W at the longest eclipse (Chapter 12, §12.1.4), and its value depends on a thermal network that S2, *Spacecraft Thermal Control*, has not yet correlated with test.

---

## 13.3 The EOSAT-1 simulator model

### 13.3.1 Structure of eps_basic

The simulator's EPS model is a single Python class, `EPSBasicModel`, about two thousand lines long, ticked once per simulated second in the classroom and once every ten seconds by the budget tool `power_budget.py`. Figure 13.2 shows what happens in one tick.

![Figure 13.2](figures/out/fig_s3_13_2_dataflow.png)

**Figure 13.2** — Data flow through one tick of the simulator's EPS model, drawn from the source file. Shaded boxes are inputs from other models or from the instructor.

*[Source: sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py]*

Generation is computed face by face as cell area times K times the cosine of the angle between the face normal and the Sun vector in body axes, times the illuminated fraction. The wings follow the Sun on a drive limited to 1°/s, and their contribution uses the angle the shaft has actually reached, so a slow or stuck drive shows up in the power. Each panel's power carries a small random term (0.5 % standard deviation per face per tick), and the array ages linearly with accumulated sunlit hours at a rate derived from `annual_degradation`, so that three years of sunlight give the 0.9175 factor of the configuration.

Loads are billed line by line from the configuration and from the live state of the other models: the AOCS publishes its mode power, the TCS its heater states, the propulsion model its reservoir-heater, ignition and firing power. Each line has an over-current threshold; a line whose current exceeds it is switched off and flagged.

The battery update takes generation minus load as the net power, applies the taper above 90 % state of charge and the charge efficiency, integrates energy into the state of charge, and computes the battery voltage from the linear open-circuit voltage plus the current times the series resistance. The bus voltage is the battery voltage capped at 33.4 V. The protection logic then compares the bus with the ladder of `simulation.yaml`, raises the under- and over-voltage flags, and sheds one line per tick in the configured order when the bus is below a line's level, restoring them with 0.5 V of hysteresis.

### 13.3.2 Illumination authority

One design decision in the simulator is worth copying in any power model. Illumination is computed once, by the orbit propagator, from a conical Earth-shadow model (`smo_common/orbit/eclipse.py`), and published as a sun fraction from 0 in umbra to 1 in full sun. Every generation path in the EPS model multiplies by that fraction. Generation in eclipse is therefore zero by construction, whatever the attitude, the Sun vector or the branch of the code. The source records why: an earlier version zeroed generation in one branch only, and a tumbling spacecraft produced power in shadow from a stale Sun vector. A single authority for illumination, multiplied in, removes a class of errors that branch-by-branch checks cannot.

### 13.3.3 Failure injection

The instructor can inject failures into the EPS model to exercise the operations cards. Table 13.2 lists the ones a power engineer uses and what each does to the model's state.

**Table 13.2** — EPS failure injections in the simulator and their modelled effect.

| Injection | Modelled effect | Used in |
|---|---|---|
| `solar_array_partial` (array A or B, magnitude) | Scales every face and wing of string group A (+X, +Y, +Z, +Y wing) or B by (1 − magnitude) | Chapters 5, 11; WE15.1 |
| `solar_panel_loss` | Removes or derates one body face | CTG-024 |
| `solar_array_total_loss` | Removes all generation | EMG-002 |
| `sada_stuck` | Freezes the drive; the wings then follow the non-tracking law | Chapter 5 (finding S3-DR-08) |
| `bat_cell` | Subtracts a fixed 3.7 V from the battery voltage | Chapters 7, 11 (finding S3-DR-18) |
| `bus_short` | Adds 80 W of load | Chapter 10 |
| `overcurrent` (line, multiplier) | Multiplies one line's current | CTG-012 |
| `undervoltage` (SoC drop) | Removes state of charge | CTG-001 |
| `overvoltage` | Moves the over-voltage threshold | — |

*[Source: eps_basic.py `FAILURE_SPECS`, `inject_failure`]*

Two of these model the failure only approximately. The cell failure is a fixed voltage offset, which is exact only at 58.3 % state of charge, where one-eighth of the pack voltage equals 3.7 V; at the nominal eclipse minimum it leaves the bus 0.24 V higher than a true seven-cell pack and the protection ladder does not trip (Chapter 11, finding S3-DR-18). The stuck drive rotates the wing normal about the wrong axis and assumes cells on both faces of the wing (Chapter 5, finding S3-DR-08). Both are adequate for rehearsing the card, which only needs the right telemetry signature; neither should be used to size anything.

### 13.3.4 Known limits

Table 13.3 collects the limits of the simulator's EPS model that the chapters of this volume found, with the register number of each in Appendix E.

**Table 13.3** — Known limits of the EOSAT-1 simulator's EPS model.

| Limit | Consequence | Effect on budgets | Register |
|---|---|---|---|
| No I–V or string physics; fixed 32.4 V string voltage | Architecture, converter rating and cold-array questions cannot be flown | None on energy | S3-DR-06 |
| Constant 65 °C array temperature | Generation underestimated by 7 % on the wings on average, 20 % just after eclipse | Conservative | S3-DR-11 |
| Constant 1361 W/m²; no Sun-distance factor | 6.9 % peak-to-peak seasonal swing absent; worst β falls near aphelion | Optimistic by up to 3.3 % near aphelion (44.2 W against 45.7 W, Chapter 2) | S3-DR-24 |
| Drive parked through eclipse, reacquires at 1°/s | 0.62–0.78 W lost per orbit | Conservative by 1.4–1.7 % | S3-DR-23 |
| Linear OCV, 0.05 Ω, energy-based SoC | Voltage, time to under-voltage and SoC differ from an equivalent circuit (§13.4.2) | None on energy | S3-DR-02, S3-DR-03 |
| Tumbling generation multiplied by cos β | LEOP generation 7–14 % low | Conservative | S3-DR-09 |
| Cell failure as −3.7 V; stuck drive about the wrong axis | Wrong ladder response; wrong stuck-wing power | — | S3-DR-18, S3-DR-08 |
| No capacity fade; cycle counter only | Battery ageing cannot be studied | — | — |

*[Source: Chapters 2, 5, 6, 8, 11, 13 and 15 of this volume; Appendix E]*

None of these limits invalidates the simulator for its purpose. Most of them are conservative, and the budget-level results it produces agree with independent routes to within 2 % (Chapter 12). The table exists so that a user knows, before asking the simulator a question, whether the model contains what the question needs.

---

## 13.4 Validation

### 13.4.1 Worked example 13.1: the closed form against the simulator over a year

Chapter 12 found the closed form of Chapter 2 consistently 1.3 to 1.6 % above the simulator, and named three candidate causes: the cylindrical shadow of the closed form, the drive's reacquisition after eclipse, and the simulator's noise. A validation is incomplete until the residual is attributed, so this example takes the difference apart.

**Inputs.** The simulator's EPS model, ticked by the budget tool's harness at 10 s steps (`analysis/ch13_sim_runs.py`): EOL, wings deployed and tracking, nominal attitude, 25 dates spaced 15 days apart from the TLE epoch of 20 August 2026, three orbits at each date with the first discarded. At each tick the harness logs the propagator's β angle and sun fraction, the Sun vector in body axes, the generation and the drive's shaft angle. The closed form is Chapter 2's per-face expression with the cylindrical eclipse fraction [ch02].

**Method.** Two deterministic replicas of the simulator's generation law are computed from the logged quantities, with the simulator's own K and sun fraction and without noise: one with the logged shaft angle, one with perfect tracking. The difference between the closed form at the analytic β and the simulator then splits into four terms:

$$\Delta = \underbrace{G_{cf}(\beta_{an}) - G_{cf}(\beta_{sim})}_{\beta} + \underbrace{G_{cf}(\beta_{sim}) - G_{trk}}_{shadow} + \underbrace{G_{trk} - G_{shaft}}_{drive} + \underbrace{G_{shaft} - G_{sim}}_{noise}$$

The first term is the difference between the analytic Sun-synchronous β of Chapter 2 and the simulator's SGP4 propagation; the second, between a cylindrical shadow and the propagator's conical shadow, together with any difference in the geometry; the third, the drive's lag behind the Sun; the fourth, the simulator's random terms.

**Results** (`analysis/ch13_validation.py`).

**Table 13.4** — Closed-form generation against the simulator at EOL, and the attribution of the difference, at the worst-generation and longest-eclipse dates.

| Term (W) | Day 345 (worst generation) | Day 90 (longest eclipse) | Range over 25 dates |
|---|---|---|---|
| Closed form, analytic β | 45.67 (β −30.66°) | 47.70 (β −20.67°) | — |
| Simulator | 45.04 (β −31.17°) | 47.00 (β −20.80°) | 44.99–47.00 |
| β difference | +0.13 | +0.02 | 0.00 to +0.14 |
| Shadow model | −0.14 | −0.05 | −0.16 to −0.03 |
| Drive parked in eclipse | +0.63 | +0.73 | +0.62 to +0.78 |
| Noise | −0.00 | −0.01 | −0.01 to +0.01 |
| **Total difference** | **+0.63 (+1.39 %)** | **+0.70 (+1.49 %)** | **+1.09 to +1.67 %** |

*[Source: analysis/ch13_validation.py; out/ch13_sim_runs.json]*

![Figure 13.3](figures/out/fig_s3_13_3_validation.png)

**Figure 13.3** — Top: EOSAT-1 orbit-average generation at EOL over a year from the closed form, the simulator, and a replica of the simulator with the drive tracking through eclipse. Bottom: the difference between closed form and simulator, split into its four terms.

The drive term accounts for the whole difference: 101 % of it at the worst-generation date and 105 % at the longest eclipse, with the shadow term small and of the opposite sign. The mechanism is visible in the code. The budget harness sets the Sun vector to zero in eclipse, the generation then falls into the branch that does not slew the drive, and the shaft stays where it was at eclipse entry. During the 34 minutes of eclipse the Sun's bearing moves on by $360° f$, about 128° at the worst β. At eclipse exit the drive turns back at 1°/s, taking about two minutes, and for the first 38° of that turn the wing cells face away from the Sun altogether.

**Sanity check.** The loss can be computed without the simulator. With the shaft error falling linearly from $\epsilon_0 = 360° f$ to zero at rate $\dot\epsilon$, the energy lost is equivalent to

$$t_{lost} = \frac{1}{\dot\epsilon}\int_0^{\epsilon_0} \left[1 - \max(0, \cos\epsilon)\right] d\epsilon$$

seconds of full wing power. For $\epsilon_0$ = 127.8° and 1°/s, $t_{lost}$ = 70.5 s per orbit; multiplied by the sunlit wing power $K_{EOL} A_w \cos\beta$ and divided by the period, it gives 0.68 W, against 0.63 W from the replicas (`analysis/ch13_validation.py`). The 7 % difference comes from the harness's 10 s step, which moves the shaft 10° at a time.

The other terms are small for identifiable reasons. The propagator's conical shadow has an umbra shorter than the cylindrical shadow and a penumbra of about 10 s at each terminator; averaged over the orbit, umbra plus half the penumbra equals the cylindrical fraction to five figures (problem 13.1), so the shadow model is not the cause. The residual shadow term, −0.03 to −0.16 W, is the simulator's slightly shorter eclipse at its own β (0.3549 against 0.3568 at day 345), which reflects the SGP4 orbit's altitude (NUMBERS note N1, finding S3-DR-07). The β term grows through the year from zero at the epoch to 0.54° at day 360, because the analytic node rate of Chapter 2 and the propagator drift apart. The noise averages out over 1100 ticks.

For validation, once the drive term is removed the closed form and the simulator agree to within −0.30 to +0.22 % over the whole year (problem 13.6), which is as close as two models with different orbit propagators can be expected to agree. For design, the simulator's drive behaviour is a model artefact that has a flight counterpart: a flight SADA controller that stops in eclipse would lose the same 1.5 % of generation. Driving the shaft on through eclipse at orbital rate, or pre-positioning it for the predicted Sun bearing at eclipse exit, costs nothing in hardware and is a requirement for the flight software (S7, *Flight Software*). It is recorded as finding S3-DR-23.

### 13.4.2 Worked example 13.2: three battery models on the same power profile

**Inputs.** The power offered to or taken from the battery, generation minus load, logged by the simulator at 10 s steps (`analysis/ch13_sim_runs.py`) for two profiles at EOL on the worst-generation day: four orbits of the nominal profile, and sixteen orbits of the budget tool's `worst` profile (fine pointing all orbit, continuous imaging, a 900 s transmitter hold after every pass) with the protection ladder and load shed disabled in memory, so that the demanded load is never shed. Three models are driven by the same power, each starting at 90 % state of charge:

- **S**, a replica of the simulator's energy bucket (§13.2.3), with the configuration's parameters;
- **E**, an equivalent circuit with charge as its state (3.472 Ah), the datasheet-anchored open-circuit-voltage curve of Chapter 6 [ch06 N6.13], $R_0$ = 0.32 Ω [EXTENSION EXT-S3-05], one RC pair of 0.08 Ω and 300 s as in Chapter 9 (an assumption), unit coulombic efficiency with the resistive loss carried explicitly (an assumption), and constant-current (3.4 A) and constant-voltage (33.6 V) charge control;
- **E0**, the same equivalent circuit with 0.05 Ω and no RC pair, which isolates the effect of the curve's shape from that of the resistance.

**Method.** Each model is integrated at the simulator's 10 s step (`analysis/ch13_battery_models.py`). Model S is first checked against the simulator's own logged state of charge and voltage; it is then the reference against which E and E0 are compared.

**Results.**

**Table 13.5** — Three battery models driven by the same EOSAT-1 power profile.

| Quantity | Simulator | S (energy bucket) | E (ECM, 0.32 Ω + RC) | E0 (ECM, 0.05 Ω) |
|---|---|---|---|---|
| Nominal: lowest state of charge in orbit 4 | 88.29 % | 88.29 % | 88.87 % | 89.83 % |
| Nominal: SoC swing through the last complete eclipse | — | 11.30 points | 9.90 points | — |
| Nominal: battery voltage at the end of that eclipse | 32.44 V | 32.46 V | 32.42 V | 32.75 V |
| Worst, unshed: time to the 28.4 V flag | 6.25 h | 6.25 h | 7.76 h | 9.38 h |
| Worst, unshed: SoC at the flag | 46.7 % | 46.8 % | 46.5 % | 40.8 % |

*[Source: analysis/ch13_battery_models.py]*

![Figure 13.4](figures/out/fig_s3_13_4_battery_models.png)

**Figure 13.4** — Battery voltage from the three models on the same power profile. (a) One nominal orbit: the equivalent circuit rises faster after eclipse exit and holds its constant-voltage limit; the energy bucket follows its taper. (b) The worst profile with load shed disabled: the bucket reaches the under-voltage flag 1.5 h before the equivalent circuit.

**Checks.** The replica S reproduces the simulator's state of charge exactly (zero difference in every orbit minimum) and its voltage with a root-mean-square difference of 0.020 V, which is the simulator's own voltage noise. Model S is therefore a faithful copy of the simulator's battery, and the comparison of S with E is a comparison of the simulator with an equivalent circuit. This replica result also passes benchmark 5 of the planned battery-cycling functions (Appendix C).

In the nominal orbit the three models agree on voltage to within 0.04 V at the end of eclipse, apart from E0. The difference in state-of-charge swing, 11.3 points in S against 9.9 in E, is a definition: S counts watt-hours against 100 Wh, E counts ampere-hours against 3.472 Ah, and near full charge the cell voltage is well above its 3.6 V mean, so the same energy is fewer ampere-hours (Chapter 9, §9.3.4, made the same point). A telemetry state of charge has to state which it is.

On the worst profile the models disagree by hours. Two effects work in opposite directions. The anchored curve is higher than the straight line through the middle of the range (Chapter 6 found the linear model up to 6.0 points off at 47 % state of charge [ch06 N6.15]), so for the same charge the curved model shows a higher voltage, and E0 reaches 28.4 V 3.1 h later than S, at 40.8 % instead of 46.8 %. The higher resistance and the RC polarisation of E pull its loaded voltage 0.66 V below E0, on average, through the eclipses of the worst profile, whose mean discharge is 49.0 W, and bring the flag 1.6 h earlier than for E0. The net result is that the simulator's battery model reaches the under-voltage flag 1.5 h before the equivalent circuit does on this profile, and does so at almost the same state of charge.

For EOSAT-1 the simulator's battery is conservative on time to the first protection rung, by an amount that depends on two numbers, the true OCV curve and the true DC resistance, that only a measurement on the flight cells can fix (findings S3-DR-02 and S3-DR-03). That is the case for the C/20 open-circuit-voltage measurement and the 10 s DC resistance measurement that Chapter 14 adds to the battery acceptance tests.

### 13.4.3 Against open data

Code-to-code agreement shows that two implementations of a method agree. It cannot show that the method's inputs are right; only comparison with measurements can. The volume's comparisons with open data are collected here.

- **Array constant.** The configured EOL constant, 267.2 W/m², is within 0.5 % of the delivered power density implied by the EnduroSat 6U deployable array's published rating of 19.2 W in LEO over 0.0715 m² (268.5 W/m²) [NUMBERS H2.3; ES-6Uarray]. The BOL wing pair at normal incidence, 69.9 W, sits just below the 72 W starting rating of the MMA eHaWK 6U+ quoted in the NASA state-of-the-art report [NUMBERS H3.5; SoA2026].
- **Cell model.** The single-diode fit reproduces the 3G30-Advanced maximum-power point of the NASA report's Table 3-1 to the printed precision (Appendix C, benchmark 1).
- **Battery circuit.** The one-RC equivalent circuit fitted to the NASA PCoE B0005 cell reproduces its relaxation after a discharge with a root-mean-square residual of 5.4 mV, and the start of the next discharge to 8.7 mV [ch06 N6.2, N6.5; PCoE-battery].
- **Cycle life.** The D1 power-law fit used for EOSAT-1's cycle life reproduces the Preger et al. NMC cycles-to-80 % at 20, 60 and 100 % depth of discharge to within a factor of 1.7 either way [ch06 N6.26; Preger2020].

None of these is a validation of EOSAT-1 itself, which has not flown. They establish that the models are consistent with the best open evidence for similar hardware, which is what a Phase B review can ask.

### 13.4.4 Configuration control and tests

A validated model stays validated only while its inputs and code stay the same. The simulator protects its EPS configuration with tests in `sim/tests/test_content/`. One file, `test_eps_config_manual_consistency.py`, checks that the manual's wing area, total cell area and battery capacity match `eps.yaml`, that each row of the manual's power table matches the configuration, that the payload's standby power is below its imaging power, that the cooler power agrees with the payload configuration, that the peak generation is a credible CubeSat number, and that every key in `eps.yaml` is consumed by the model. The budget tool itself has a gate: `power_budget.py --min-margin-ratio 1.10` exits with an error if any profile's EOL margin ratio falls below 1.10, so a configuration change that breaks the energy balance fails in continuous integration before anyone flies it.

These tests show a working pattern for any power model. Each number that a budget depends on has one source, and a test fails if a copy of it anywhere else disagrees. Problem 13.4 asks for the regression test that is missing: one that recomputes K from the loss stack and compares it with the figure quoted in the manual and in this book, so that the 292 W/m² rounding in the configuration comment and the 291.2 W/m² used here cannot drift further apart unnoticed.

---

## 13.5 Using the C2O tools

This volume's plan proposed two C2O tools, an array and energy-balance package and a battery-cycling package (TOOLS.md); the series tool map has since merged them into one planned tool, T7 `powerbal`, owned by this volume (`tools/TOOL_MAP.md`). It is not yet built. Until it is, the chapter scripts in `analysis/` play its role: each is a small, open reference implementation of one method, and Appendix C records which of the planned validation benchmarks the scripts already pass. The worked examples of this chapter use the scripts and the simulator together, which is how the tool is meant to be used: the independent model checks the simulator, and the simulator checks the independent model's assumptions about timing and interaction.

**Worked example 13.3: what does the constant 65 °C cost?** The simulator's generation uses a constant array temperature of 65 °C (`array_temp_sunlit_c`), while its own thermal network computes the wing temperature every tick and Chapter 8 found it far cooler (finding S3-DR-11). Which should the design believe, and how much does it matter?

*Inputs.* The wing node temperature from the simulator's thermal network over one orbit on the worst-generation day at EOL (logged in Chapter 8 [ch08 N8.1]; provisional until S2 supplies a correlated wing model, EXT-S3-07); the configuration's power coefficient, −0.0020 /K from 28 °C; the closed-form EOL wing generation at the worst β, 35.44 W [ch02].

*Method.* Weight the temperature factor $1 + c_T (T_w - 28)$ by illumination over the orbit and compare it with the constant factor at 65 °C (`analysis/ch13_k_budget.py`).

*Results.* The illumination-weighted wing temperature is 31.5 °C, with a range in sunlight from −49.0 °C at eclipse exit to 56.9 °C. The wing energy is 7.2 % higher with the network temperatures than with 65 °C: 38.00 W orbit average instead of 35.44 W, a gain of 2.56 W, which would raise the EOL worst-β generation from 45.67 W to 48.23 W if the body faces were left at 65 °C. In the first ten minutes after eclipse exit the cold wing delivers 20 % more than the constant model, because the power coefficient works in its favour.

*Judgement.* The two models disagree by 2.6 W, more than the 0.63 W that separates the closed form from the simulator and comparable with the 2.1 W standard deviation of K. The design should keep 65 °C for sizing until S2 delivers a correlated hot-case wing temperature, because the network's boundary conditions are uncorrelated and a hot case (high β, end-of-life optical properties) would be warmer than the nominal day logged here. The thermal-network value is the better best estimate, and operations should expect commissioning telemetry to show more power than the budget, by several per cent in early sunlight. The disagreement has a second use: the cold wing at eclipse exit sets the converter's input rating (Chapter 9, finding S3-DR-16), and there the constant-temperature model would be unsafe because it never sees the cold case at all.

The example shows how the tool and the simulator are meant to work together. Neither model is right on its own. The simulator integrates the thermal and electrical models in time but connects them only one way; the independent model can take any temperature history but has no thermal model of its own. Used together, they bound the answer and show which input decides it.

---

## Summary

- Power models serve design, verification and operations, which need different things: invertibility and speed, known uncertainty, and correct time behaviour. The right fidelity is the lowest level whose omissions cannot change the answer.
- EOSAT-1's array is modelled everywhere with one plane-of-array constant, 291.2 W/m² at BOL and 267.2 W/m² at EOL. Its uncertainty is 3.6 % at BOL and 4.7 % at EOL (one standard deviation), and its configured value is about 12 % below a best estimate because several factors are deliberately conservative.
- The simulator's EPS model is a level-2 array and load model with level-1 converter and battery models, with a single illumination authority, nine failure injections and eight documented limits, most of them conservative.
- The closed form exceeds the simulator by 1.09 to 1.67 % over a year. The whole difference comes from the simulator's drive parking through eclipse and reacquiring the Sun at 1°/s, which costs 0.62 to 0.78 W; without it the two agree within −0.30 to +0.22 %. A flight controller should keep the drive turning through eclipse (S3-DR-23).
- A replica of the simulator's battery reproduces its state of charge exactly. Against an equivalent circuit with the anchored OCV curve and 0.32 Ω, the simulator reaches the under-voltage flag 1.5 h earlier on the unshed worst profile, at almost the same state of charge; the measured OCV curve and DC resistance of the flight cells decide the true value.
- Agreement between two models that share K says nothing about K. Comparison with open data places EOSAT-1's array constant within 0.5 % of a flight product's rating and its battery circuit within a few millivolts of open cell data.
- The constant 65 °C array temperature understates wing generation by 7.2 % on the nominal day and by 20 % just after eclipse; keep it for sizing, expect the extra power in operations, and never use it for the cold-case voltage.

---

## Problems

**13.1 Penumbra in the closed form.** At β = −30.66° the conical shadow gives an umbra fraction of 0.35579 and a total-shadow fraction of 0.35933. Model the penumbra as a linear ramp of illumination and compute the effective shadow fraction and the change in EOL orbit-average generation relative to the cylindrical fraction 0.35756.

**13.2 Error budget of K.** Recompute the EOL root-sum-square uncertainty of Table 13.1 if S2 reduces the uncertainty of the array temperature from 10 K to 5 K. Which factor then dominates?

**13.3 Noise and the margin estimate.** The simulator adds a zero-mean Gaussian term of 1 W standard deviation to the load at every 10 s tick and 0.5 % per face to generation. Estimate the standard deviation of the per-orbit energy margin that this noise produces, and compare it with the 35 Wh margin.

**13.4 A regression test for K.** Write the assertions of a test that recomputes K at BOL and EOL from `eps.yaml` and fails if the result differs from the book's values. What tolerance would catch a 0.5 K edit to `array_temp_sunlit_c`?

**13.5 When the K model fails.** One cell of an 18-cell string is half shaded. Compare the K model's predicted loss of string power with the I–V results of Chapter 5 with and without a bypass diode, and give the ratios.

**13.6 A simulator upgrade.** Propose a change to the simulator that removes the drive term of Table 13.4, and state the validation case and acceptance criterion you would use to show it works.

### Answers

13.1 The effective shadow fraction is 0.35756, equal to the cylindrical value to five figures; the generation changes by 0.0001 W.
13.2 4.29 %; the three-year age factor (3.0 %) dominates.
13.3 About 0.042 W from the load and 0.011 W from generation per orbit average; 0.068 Wh per orbit, 0.2 % of the margin.
13.4 K_BOL = 291.21 W/m² and K_EOL = 267.18 W/m²; a 0.5 K edit changes K_BOL by 0.31 W/m², so a tolerance of 0.05 W/m² catches it.
13.5 The K model predicts 2.8 % (0.5/18); the I–V model gives 7.2 % with a bypass diode (2.6 times) and 30.2 % without (10.9 times).
13.6 Keep the drive slewing at orbital rate (or towards the predicted exit bearing) when the Sun vector is invalid. Validation: rerun the 25-date sweep and require the closed form and the simulator to agree within ±0.5 % at every date; the current residual without the drive term is −0.30 to +0.22 %.

*[Source: analysis/ch13_k_budget.py; analysis/ch13_validation.py; out/ch13_k_budget.json]*

---

## References

- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. https://ecss.nl/list-of-published-ecss-standards-long/
- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [KoppLean2011] Kopp, G. & Lean, J. L., "A new, lower value of total solar irradiance: Evidence and climate significance", *Geophys. Res. Lett.* 38, L01706, 2011. doi:10.1029/2010GL045777.
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, NASA Ames Research Center, 2026, ch. 3. https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf
- [ES-6Uarray] EnduroSat, *6U CubeSat Deployable Solar Array* (product page). https://www.endurosat.com/products/6u-deployable-solar-array/
- [PCoE-battery] Saha, B. & Goebel, K., "Battery Data Set", NASA Prognostics Data Repository, NASA Ames Research Center, 2007. https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/
- [Preger2020] Preger, Y. et al., "Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions", *J. Electrochem. Soc.* 167, 120532, 2020. doi:10.1149/1945-7111/abae37.
- [PyBaMM] Sulzer, V., Marquis, S. G., Timms, R., Robinson, M. & Chapman, S. J., "Python Battery Mathematical Modelling (PyBaMM)", *J. Open Research Software* 9(1), 2021. doi:10.5334/jors.309.
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0.
- EOSAT-1 configuration and simulator: `sim/configs/eosat1/subsystems/eps.yaml`, `simulation.yaml`, `tcs.yaml`; `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`; `sim/packages/smo-common/src/smo_common/orbit/eclipse.py`; `sim/tools/power_budget.py`; `sim/tests/test_content/test_eps_config_manual_consistency.py`.

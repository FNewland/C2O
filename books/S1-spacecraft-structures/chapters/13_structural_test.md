# Chapter 13 — Structural test: from launcher spectra to the shaker

> **Recommended background.** Chapter 2 (the launch environment and the sine crossover), Chapter 4 (test factors and model philosophy), Chapter 8 (modes and effective mass) and Chapter 9 (random response, Miles' equation and peak statistics). ECSS-E-ST-10-03C Rev.1, Tables 4-1, 6-2, 6-4 and 6-6 and clause 6.5.2; GEVS (GSFC-STD-7000B) Table 2.2-2. V1, *Assembly, Integration and Test*, owns the facility, the test procedure and the campaign schedule; this chapter writes the structural content of the specification that V1 executes.

A structure is tested because analysis leaves doubt and the launcher will not take a spacecraft on analysis alone. The test has two jobs that pull in different directions. It must load the structure hard enough to show that the design has margin, and it must not damage the flight hardware it is performed on, because a CubeSat team usually tests the unit it will fly. The test specification is where those two jobs are reconciled, and writing it is structural engineering: the levels come from the loads, the notches come from the design limits, the pass criteria come from the dynamics, and the instrumentation comes from the model.

This chapter derives EOSAT-1's protoflight random level from the launcher's spectrum under three rule sets and shows where they differ. It then writes the test specification, predicts the responses before the test, decides whether the input must be notched, and sets the criteria by which the signature sweeps after each run are judged. The sweeps turn out to be weaker evidence than the standard's criterion suggests, and the chapter ends with what EOSAT-1's campaign does about that.

> **Computed for the former module.** The EOSAT-1 results of this chapter were computed before 4 December 2026 with the former monopropellant module (1.15 kg dry and 0.400 kg of propellant at z = +52 mm, 0.77 kg unallocated, 12.40 kg wet). The iodine unit of Table 1.1 is 0.82 kg dry with 0.378 kg of iodine at the same position, 1.10 kg is unallocated and the wet mass is 12.378 kg. The results concerned are WE 13.2 (sine burst), WE 13.3 with Figure 13.2, WE 13.4 with Table 13.3 and Figure 13.3, and the lines of Table 13.4 that quote them. They have not been rerun for the iodine unit and are to be read as results for the former module (finding S1-DR-14, Appendix E).

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive qualification, acceptance and protoflight random levels from a maximum predicted environment under ECSS-E-ST-10-03, GEVS and a launcher's own rules, and explain why they differ.
2. Write a structural test specification: levels, tolerances, durations, axes, sequence, instrumentation and pass/fail criteria.
3. Predict the interface forces and unit responses of a random test from a modal model and decide whether, where and how deep to notch.
4. Interpret signature sweeps before and after a run, and know what the standard's frequency and amplitude criteria can and cannot detect.
5. Choose between static, sine-burst and sine tests for strength qualification, and size a sine burst for a shaker.

---

## 13.1 Why and when structures are tested

ECSS-E-ST-10-02 lists four verification methods: analysis, test, inspection and review of design [ECSS-E-ST-10-02]. For structures, analysis carries most of the load: every margin in Chapters 4 to 12 is an analysis result. Test is added for three reasons. First, analysis models are uncertain, most of all in joint stiffness, damping and boundary conditions; a test measures them and lets the model be corrected (Chapter 14). Second, a test finds workmanship faults that no model contains: a missing washer, an under-torqued bolt, a cracked solder joint, a cable tie that was never pulled tight. Third, the launch provider requires it. The CubeSat Design Specification states that random vibration testing shall be performed to the levels and durations the launch provider defines, and that a protoflight-tested CubeSat shall not be disassembled or modified afterwards without a waiver [CDS-14.1, 3.1.1, 3.5.2].

When a structure is tested depends on the model philosophy (Chapter 4). In a qualification-model approach a dedicated unit is tested at qualification levels, with margin over the environment and longer durations, and the flight unit receives an acceptance test at the environment level to screen workmanship. In a protoflight approach the flight unit is tested once at qualification levels with acceptance durations [ECSS-E-ST-10-03, 4.5.4]. EOSAT-1, like almost every CubeSat, follows the protoflight approach for the spacecraft (series baseline: a protoflight model plus an engineering model for the avionics). The test therefore has to demonstrate margin without spending the flight unit's life, and its specification must say how much margin, for how long, and what counts as damage.

The CubeSat specification also names what is usually *not* tested. Shock testing "is typically not required" [CDS-14.1, 3.3.1.1], and EOSAT-1's own release devices are burn wires, whose actuation generates negligible shock (E-05). Acoustic testing is replaced by random vibration for a spacecraft of this size, because the acoustic field couples to structure through its area, and a 6U presents too little area for the airborne path to exceed the mechanical path through the dispenser (Chapter 2).

---

## 13.2 Test levels

### 13.2.1 Margins and durations under three rule sets

A test level is derived from the maximum predicted environment (MPE, or maximum expected environment in some documents) by adding a margin and choosing a duration. The rule sets differ in both.

**Table 13.1** — Random-vibration test margins and durations for a spacecraft (space segment element) under three rule sets.

| Rule set | Qualification | Acceptance | Protoflight |
|---|---|---|---|
| ECSS-E-ST-10-03C Rev.1, Tables 6-2, 6-4, 6-6 | MPE + 3 dB, 2 min per axis | MPE + 0 dB, 1 min per axis | MPE + 3 dB, 1 min per axis |
| GEVS, GSFC-STD-7000B, Table 2.2-2 | Limit level + 3 dB, 2 min per axis | Limit level, 1 min per axis | Limit level + 3 dB, 1 min per axis; never below the workmanship spectrum |
| SpaceX Rideshare Payload User's Guide v11, Tables 6-1 and 6-2, containerised CubeSat | MPE + 3 dB, 2 min per axis [to be confirmed against Table 6-2] | MPE, 1 min per axis [to be confirmed against Table 6-2] | MPE, 1 min per axis |

*[Source: ECSS-E-ST-10-03; GEVS; SPX-RPUG. Table entries paraphrased from the standards, which should be read for the full conditions.]*

The ECSS and GEVS protoflight rows agree on the margin (3 dB, a factor of 2 on the acceleration spectral density, √2 on g rms) and on the duration (the acceptance duration). GEVS adds a floor: no spectrum used for testing may fall below its workmanship spectrum, which exists to shake loose the workmanship faults a low launcher spectrum would leave in place. The SpaceX guide allows a containerised CubeSat to be protoflight-tested at the MPE itself, without margin, because the dispenser is the qualified item and the CubeSat inside it is screened for workmanship. A launcher's rule is the minimum the launcher will accept; a project may choose more.

ECSS states the margins for qualification and protoflight as minima that the launcher authority can raise (notes to Tables 6-2 and 6-6), and it defines the sinusoidal and quasi-static tests in terms of the qualification factor $K_Q$ of ECSS-E-ST-32-10 (1.25 for a spacecraft, Chapter 4).

### 13.2.2 Workmanship floors

The GEVS workmanship spectrum rises at 3 dB per octave from 0.01 g²/Hz at 20 Hz to 0.04 g²/Hz at 80 Hz, holds 0.04 g²/Hz to 500 Hz, and falls at 3 dB per octave to 0.01 g²/Hz at 2000 Hz: 6.8 g rms published, 6.79 g rms computed (NUMBERS H3.3) [GEVS]. This book, like the series tool `testlevels`, takes the slopes as exactly ±3 dB/oct from the 0.04 g²/Hz plateau, which puts the end values at 0.01005 g²/Hz. It is a floor for components and, in GEVS, for every test level. A launcher MPE below the floor in some band is raised to the floor there; the result is no longer a single spectrum with a margin but an envelope of two.

### 13.2.3 EOSAT-1's protoflight envelope

**Worked example 13.1 — EOSAT-1's protoflight random level**

*Inputs.* SpaceX MPE, RPUG v11 Table 4-6: 0.01 g²/Hz at 20 Hz, 0.015 g²/Hz from 50 to 700 Hz, 0.03 g²/Hz from 800 to 925 Hz, 0.00644 g²/Hz at 2000 Hz, all axes, joined by straight lines in log–log [SPX-RPUG]. GEVS workmanship spectrum (13.2.2). Margin and duration from Table 13.1. Adopted rule: the envelope of MPE + 3 dB and the workmanship spectrum, 1 min per axis, three axes [EXTENSION E-03].

*Method.* The g rms of a breakpoint spectrum is the square root of the sum of exact segment integrals. On a segment from $(f_1, P_1)$ to $(f_2, P_2)$ with log–log slope $n = \ln(P_2/P_1)/\ln(f_2/f_1)$,

$$\int_{f_1}^{f_2} P\, df = \frac{P_1 f_1}{n+1}\left[\left(\frac{f_2}{f_1}\right)^{n+1} - 1\right], \quad n \neq -1$$

and $P_1 f_1 \ln(f_2/f_1)$ when $n = -1$ (Appendix C). For the envelope, the crossings of the two spectra are found on their straight segments. With the workmanship slopes taken as exactly ±3 dB/oct from the plateau, $n = 3/(10\log_{10}2) = 0.9966$, the MPE + 3 dB plateau of 0.03 g²/Hz meets the rising workmanship line, $0.04(f/80)^{n}$, at 59.9 Hz, and meets the falling line, $0.04(500/f)^{n}$, at 667.3 Hz. The envelope's breakpoints are then 20 Hz, 0.02; 50 Hz, 0.03; 59.9 Hz, 0.03; 80 Hz, 0.04; 500 Hz, 0.04; 667.3 Hz, 0.03; 700 Hz, 0.03; 800 Hz, 0.06; 925 Hz, 0.06; and 2000 Hz, 0.0129 g²/Hz. Above 667.3 Hz the launcher spectrum with margin governs; between 59.9 and 667.3 Hz the workmanship floor governs.

*Result.* Table 13.2 lists the g rms of each candidate level.

**Table 13.2** — Candidate random levels for EOSAT-1's protoflight test.

| Level | g rms | Duration |
|---|---|---|
| SpaceX MPE (RPUG protoflight rule; ECSS acceptance) | 5.57 | 1 min per axis |
| GEVS workmanship | 6.79 | 1 min per axis |
| MPE + 3 dB (ECSS protoflight) | 7.87 | 1 min per axis |
| Envelope of MPE + 3 dB and workmanship (GEVS protoflight; adopted, E-03) | 8.19 | 1 min per axis |

*[Source: `analysis/ch13_test_levels.py`; NUMBERS H3; SPX-RPUG Table 4-6; GEVS Table 2.4-4.]*

*Sanity check.* The breakpoint integral gives 8.1889 g rms and a trapezoid on a 40 001-point logarithmic grid of the pointwise maximum gives the same value to 10⁻⁸. The envelope must exceed each of its parts, 7.87 and 6.79 g rms, and fall below their quadrature sum, 10.40 g rms; it does. MPE + 3 dB is exactly √2 times the MPE (5.568 × 1.4142 = 7.874).

EOSAT-1's adopted level is 47 % above the launcher's minimum in g rms. That costs margin on every unit, and Chapter 9 sized the imager mount to it (41.2 g at 3σ). The choice is the author's open question 2 in the plan, and it rests on one argument: a protoflight test that runs at the launcher's MPE demonstrates that the spacecraft survives the environment, but it demonstrates no margin, and every design factor of Chapter 4 assumed a test at $K_Q$ times the limit load. D1, *Concurrent Spacecraft Design*, uses GEVS workmanship plus 3 dB (9.6 g rms) for its 3U example; EOSAT-1's level is lower because it is derived from a named launcher spectrum instead of the generic floor.

### 13.2.4 Tolerances

A shaker cannot reproduce a spectrum exactly, and the specification states how far the controlled input may deviate. ECSS-E-ST-10-03 Table 4-1 allows −1/+3 dB on the acceleration spectral density from 20 to 1000 Hz, ±3 dB from 1000 to 2000 Hz, and ±10 % on the overall g rms; for sine, ±10 % on amplitude and ±2 % or 1 Hz on frequency; for static and steady-state loads, −0/+10 % [ECSS-E-ST-10-03]. The asymmetric band below 1 kHz exists so that a test cannot drift low where most structural modes live.

The band edges correspond to wide limits in g rms: a spectrum running along the lower edge everywhere would give 6.76 g rms, and one along the upper edge 11.57 g rms. The overall ±10 % (7.37 to 9.01 g rms) is the tighter constraint, and the test is controlled to it. Figure 13.1 shows the specification and its band.

![Figure 13.1](figures/out/fig_s1_13_1_test_spec.png)

**Figure 13.1** — EOSAT-1 protoflight random specification (8.19 g rms) with the ECSS tolerance band, the SpaceX MPE, MPE + 3 dB and the GEVS workmanship spectrum.

*[Source: `analysis/ch13_test_levels.py`; SPX-RPUG Table 4-6 and GEVS Table 2.4-4, redrawn from their breakpoints; ECSS-E-ST-10-03 Table 4-1.]*

### 13.2.5 What the shaker must deliver

The spectrum also sets the stroke and velocity the shaker must supply. Dividing the acceleration spectral density by $(2\pi f)^2$ and $(2\pi f)^4$ and integrating gives the input velocity and displacement: 59.2 mm/s rms and 0.245 mm rms, or 1.47 mm peak-to-peak at 3σ. Random vibration at this level is far inside the stroke of any shaker able to carry a 6U. The low-frequency sine of 13.4 and the sine burst of 13.6 are the cases that test the stroke.

---

## 13.3 Test configurations and fixtures

### 13.3.1 In a test pod or in the flight dispenser

A CubeSat is never bolted to a shaker directly; its interface is its rails, and it is tested inside a fixture that holds the rails the way the dispenser does. Two configurations are common. In the first, the spacecraft is tested in a test pod, a fixture built to the dispenser's internal geometry, with its door, rail guides and preload, which the dispenser supplier or the test house provides. In the second, used for acceptance after integration, the spacecraft is tested inside its flight dispenser, as the CDS describes for the integrated CubeSat–dispenser acceptance test [CDS-14.1, 3.5.3].

The configuration matters because the boundary condition sets the modes. A spacecraft held at its rail ends by springs that are softer than the analysis assumed will show lower frequencies in test than in the fixed-base model, and the difference belongs to the fixture; the spacecraft has no fault. The EXOpod Nova manual reports that the dispenser itself amplifies the input in its own resonance region and advises against modelling the dispenser and CubeSat together, preferring transfer functions measured in test [EXOPOD-NOVA]. The specification therefore names the fixture, its preload, and the input control location.

### 13.3.2 Fixture dynamics and survey

A fixture must be stiff enough that its own first mode lies above the test band, or at least well clear of the spacecraft's modes, and light enough that the shaker can drive the combined mass. A 6U test pod of aluminium typically weighs several kilograms; this chapter assumes 8 kg for the pod and adapter plate together. Before the spacecraft goes in, the empty fixture receives a low-level survey to find its modes and to check that the control accelerometers see a flat input; after the spacecraft is installed, the first survey of each axis establishes the reference signature.

Control is usually by the average of two or more accelerometers on the fixture near the interface, so that a local fixture resonance at one accelerometer does not drive the control loop. The control strategy is V1's subject; the structural specification states where the input is defined (at the rail interface of the pod) and which accelerometers are the control channels.

---

## 13.4 Sine: signature survey, qualification sweep and notching

### 13.4.1 The low-level survey

A sine survey sweeps a low constant acceleration through the band and records the response at each accelerometer. EOSAT-1's specification uses 0.25 g from 5 to 2000 Hz at 2 octaves per minute (E-04), which takes $\log_2(2000/5)/2$ = 4.32 minutes per run. At 5 Hz the input displacement is 2.48 mm peak, so the stroke, rather than the acceleration, sets the survey's low end. Chapter 9 checked that at 2 octaves per minute the imager's 300 Hz, Q = 10 mode is passed slowly enough to reach its steady-state response (peak to steady ratio 1.0002), so the survey's peaks measure the structure's transmissibility without a sweep artefact.

The surveys before and after each high-level run are the main damage check of a protoflight test (13.9).

### 13.4.2 Sine qualification and its stroke

ECSS-E-ST-10-03 Table 6-6 specifies a protoflight sine test at $K_Q$ times the limit sine spectrum, 5 to 100 Hz, at 4 octaves per minute [ECSS-E-ST-10-03]. With the RPUG sine MPE of 1.4 g axial and 1.5 g lateral (E-04), the levels are 1.75 g and 1.875 g, and each sweep takes 1.08 minutes. At 5 Hz, 1.75 g needs 17.4 mm of displacement peak, 34.8 mm peak-to-peak, more than the 25 mm stroke assumed in Chapter 2. The low end of the profile is therefore specified as a constant displacement up to the crossover frequency of Chapter 2, and as constant acceleration above it.

The SpaceX guide does not require sine testing of containerised CubeSats (RPUG Table 6-2), and EOSAT-1's specification runs only the low-level surveys. A sine test would add little: EOSAT-1's first lateral mode is at 122.5 Hz along X and its first mode along Y at 290.8 Hz (Chapter 8, WE 8.1), both above the 100 Hz end of the sine band, so a sine sweep would excite the spacecraft only quasi-statically, which the strength test of 13.6 covers more directly.

### 13.4.3 Notching

Notching reduces the input at a resonance so that the response there does not exceed what the structure was designed to carry. It is legitimate when the test spectrum is an envelope and the real launch would not drive that resonance as hard: an envelope spectrum held at a constant level across a resonance asks the structure to sustain a response the coupled launcher–spacecraft system would not produce. ECSS requires notching criteria and their implementation to be approved by the customer and, where relevant, by the launcher authority (clauses 6.5.2.7 f and 6.5.2.8 d) [ECSS-E-ST-10-03]. Two kinds are used. Primary notching limits the interface force or the CG acceleration of the whole spacecraft to its design loads; secondary notching limits the response of a unit or an appendage to its own design load. Both need a pre-test prediction and both are verified during the low-level runs that precede the full-level run.

---

## 13.5 Random vibration and its control

### 13.5.1 The random run

The random run on each axis is preceded by a ramp: runs at −12, −6 and −3 dB below full level, 30 s each in this specification (a common practice, stated as an assumption), during which the control loop equalises and the response channels are checked against the prediction. Only if each low-level response scales with the input as predicted does the run proceed to full level for 1 minute. With the ramp, each random run takes 2.5 minutes of shaker time.

A minute of random vibration is many cycles. The imager's 300 Hz mode passes through about 18 000 cycles in one minute, and Chapter 9 showed that the largest peak to expect in that time is about 4.6σ, with about 200 peaks above 3σ. The 3σ design convention of GEVS bounds the stress amplitude that dominates fatigue; the largest peaks exceed it, and the factors of Chapter 4 cover them.

### 13.5.2 Response limiting

Response channels can be used to limit the input automatically: a channel on a sensitive unit is given an abort or limit level, and the controller reduces the input in the band where that channel would exceed it. This is notching performed by the controller in real time, and it needs the same approval as a notch written into the specification, because it changes the test the structure receives.

---

## 13.6 Strength: static, sine burst and centrifuge

The random test demonstrates survival of the random environment. Strength against the quasi-static design loads of Chapter 4 is a separate requirement, and ECSS gives three ways to demonstrate it at protoflight: a static test, a sine burst, or a transient test, each at $K_Q$ times the limit load (Table 6-6) [ECSS-E-ST-10-03]. A static test with whiffle trees and load jacks, standard for large spacecraft, is impractical for a 6U. A centrifuge applies a true steady acceleration but loads the spacecraft about a spin axis with a gradient along its length. The sine burst, a few cycles of a low-frequency sinusoid at the required acceleration, applied on the shaker that runs the random test, is the usual CubeSat choice, and the SpaceX guide accepts it for verifying quasi-static loads (RPUG Table 6-2).

A sine burst works as a static test when its frequency is well below the first mode of the structure, so that the whole spacecraft accelerates as a rigid body. For a base-excited single-degree-of-freedom system the ratio of response to input at frequency ratio $r = f/f_n$ is

$$T(r) = \sqrt{\frac{1 + (2\zeta r)^2}{(1 - r^2)^2 + (2\zeta r)^2}}$$

which tends to 1 as $r \to 0$. Requiring the overshoot to stay within the +10 % static tolerance, and in practice within about 5 %, sets the highest usable burst frequency.

**Worked example 13.2 — Sine burst for EOSAT-1's quasi-static strength**

*Inputs.* Limit loads 10 g axial and 17 g lateral (E-02); $K_Q$ = 1.25 (ECSS-E-ST-32-10); first lateral mode 122.5 Hz (Chapter 8, WE 8.1); for the axial direction the lowest unit mode is taken as the imager mount's 300 Hz (E-13), since Chapter 8 models only the lateral planes; Q = 10 (E-12); spacecraft 12.40 kg (former module); test pod and adapter 8 kg (assumed); burst frequency 25 Hz (chosen).

*Levels.* Axial: 1.25 × 10 = 12.5 g. Lateral: 1.25 × 17 = 21.25 g.

*Overshoot.* At 25 Hz the lateral frequency ratio is 25/122.5 = 0.204 and $T$ = 1.043, so the CG sees 22.2 g, 4.3 % above the target and inside the −0/+10 % tolerance. A 5 % limit on overshoot gives $f_{max} = f_n\sqrt{1 - 1/1.05}$ = 26.7 Hz; 25 Hz is just inside. Axially, $T$ = 1.007.

*Shaker demand.* At 25 Hz, 12.5 g requires a displacement of $a/(2\pi f)^2$ = 4.97 mm peak (9.94 mm peak-to-peak) and a velocity of 0.78 m/s; 21.25 g requires 8.4 mm peak. The force is $(m_{sc} + m_{fix})\,a$: 2 501 N axial and 4 251 N lateral, before adding the shaker's own moving mass.

*Sanity check.* Units: m/s² ÷ (rad/s)² = m. Limiting case: as $f \to 0$ the overshoot vanishes but the displacement grows as $1/f^2$; at 10 Hz the axial burst would need 31 mm peak, beyond the stroke. The window between stroke at the low end and overshoot at the high end is narrow. With the 25 mm peak-to-peak stroke assumed in Chapter 2, the lateral burst needs at least 20.5 Hz and the 5 % overshoot allows at most 26.7 Hz; the axial burst needs at least 15.8 Hz.

*Result.* A 25 Hz sine burst of 12.5 g axial and 21.25 g lateral, with a few cycles at full level and smooth ramps, verifies EOSAT-1's quasi-static strength on the same shaker and fixture as the random test. The number of full-level cycles is a matter for the specification and the facility; five to ten is common practice.

A sine burst loads the spacecraft through its rail interface exactly as the dispenser does, so it tests the rails and their clamped contact under the real load path. It does not reproduce the internal load distribution of a coupled-loads event, which is the reason the design loads of Chapter 2 are envelopes.

---

## 13.7 Shock testing and when to skip it

EOSAT-1 runs no system-level shock test (E-05). The launcher's guide lists shock for a containerised CubeSat as an advised test, at the MPE plus 3 dB with two hits per axis for a protoflight unit, and its verification approach does not accept analysis alone or similarity as qualification [SPX-RPUG, §6.1 and Table 6-2; to be checked against the guide]. The basis for EOSAT-1 is therefore stated as a decision not to run an advised test, agreed with the launch provider and recorded with its evidence: the analysis of Chapter 9, the shock qualification of each sensitive unit, and the dispenser data that finding S1-DR-02 still asks for. The reasons are these. The dispenser and the launcher's separation systems produce the shock environment of the RPUG interface SRS, which the dispenser attenuates on its way to the CubeSat, and EOSAT-1's own burn-wire releases generate negligible shock. ECSS treats system-level shock at protoflight as actuation of the shock-producing device without margin (Table 6-6), and NASA-STD-7003A applies 3 dB over the maximum expected flight environment for externally induced shock at protoflight [ECSS-E-ST-10-03; NASA-STD-7003]. Neither requires a CubeSat with no pyrotechnics of its own to be shock-tested at system level, and the CDS confirms the usual practice [CDS-14.1, 3.3.1.1]. Units that are sensitive to shock, such as a reaction wheel with preloaded bearings or a star tracker, carry their supplier's shock qualification, and the structural verification reviews it against the attenuated interface spectrum of Chapter 9.

---

## 13.8 Instrumentation and data reduction

Accelerometers serve three purposes: control of the input, measurement of the responses that the pass criteria use, and monitoring of units against their limits. Each channel in the specification has a location, a direction, a purpose, an expected response from the pre-test prediction, and, where it is a limit channel, an abort level.

For EOSAT-1 the response channels follow the model of Chapter 8: one triaxial accelerometer at the centre of each deck to see the global modes; one on each stowed wing near its centre to see the wing mode and the snubber loads; one triaxial on the imager near its CG; one on the propulsion module; and one at each end of a rail to see the boundary. The control channels are two accelerometers on the test pod's base plate, averaged. A CubeSat has little room for accelerometers, and their cables add mass and stiffness; each channel must justify its place by a mode it observes or a limit it protects.

Data reduction for each run produces the control spectrum against the tolerance band, the response spectra and their g rms, the transmissibility of each response channel, and, for the surveys, the transmissibility plots overlaid before and after the run. Peak frequencies and amplitudes are tabulated for the modes that the pass criteria use.

---

## 13.9 Pass, fail and anomaly handling

### 13.9.1 The criteria

A protoflight structural test passes when the spacecraft shows no structural failure, no loosening, and no change of natural frequency or response beyond the specified criterion, and when it passes its functional and deployment tests afterwards (requirement STR-08, Chapter 1). ECSS-E-ST-10-03 gives the numerical criterion: a resonance search before and after each random run, compared mode by mode, with a frequency shift of less than 5 % and an amplitude shift of less than 20 % for modes with an effective mass above 10 % of the total (clause 6.5.2.7) [ECSS-E-ST-10-03].

The 5 % criterion has a mechanical meaning. Frequency goes as $\sqrt{k/m}$; with mass unchanged, a 5 % drop in frequency is a stiffness loss of $1 - 0.95^2$ = 9.75 %. A joint that has lost a tenth of its stiffness has slipped, gapped or loosened, and the frequency shift is the most sensitive sign of it that a CubeSat test can measure without opening the spacecraft.

### 13.9.2 What the criterion sees, and what it misses

**Worked example 13.3 — Pre-test prediction of a signature change**

*Inputs.* The stick model of EOSAT-1 used in Chapter 14 for correlation: the Chapter 8 WE 8.1 lateral (X) model, a Timoshenko box beam with the two stowed wings, the imager and the propulsion module as oscillators, held at the rail ends by springs; modal damping ζ = 0.05 (E-12). The "after" case reduces the imager-bracket joint stiffness by 15 %, as a loosened bolt might.

*Method.* The base-excitation transmissibility at each accelerometer is computed by modal superposition, $T_j(\omega) = 1 + \sum_r \phi_{jr}\Gamma_r \omega^2/(\omega_r^2 - \omega^2 + 2i\zeta\omega_r\omega)$, with $\Gamma_r$ the participation factor of mode $r$ (`analysis/ch13_signature.py`).

*Result.* On the imager channel, the imager-dominated mode moves from 294.9 to 280.9 Hz, a shift of 4.7 %, and its peak grows by 41 %. That mode carries 1.5 % of the spacecraft's effective mass. The mode with the largest effective mass (49.8 %, at 219.4 Hz in this model) moves by 1.4 % and its peak on the imager channel grows by 11 %. On a mid-deck channel the change is invisible (Figure 13.2).

![Figure 13.2](figures/out/fig_s1_13_2_signature.png)

**Figure 13.2** — Synthetic signature sweeps on the imager and on a mid-deck station, before and after a 15 % loss of stiffness in the imager-bracket joint, from the stick model of Chapter 14.

*[Source: `analysis/ch13_signature.py`; model of `analysis/ch14_correlation.py`. Synthetic data.]*

*Interpretation.* Judged by the letter of clause 6.5.2.7, this spacecraft passes: the only modes above 10 % effective mass shifted by 1.4 % in frequency and 11 % in amplitude. The damaged joint shows up only on the channel mounted on the imager, and there it fails the amplitude criterion while just passing the frequency one. A system-level criterion applied only to the high-mass modes would not have caught a loosened imager mount.

*Sanity check.* For a single oscillator on a rigid base, a 15 % stiffness loss lowers the frequency by $1 - \sqrt{0.85}$ = 7.8 %. The imager mode in the coupled model shifts less (4.7 %) because part of that mode's strain energy is in the deck and the rail-end springs, which did not change.

EOSAT-1's specification therefore adds criteria at unit level: on each unit-mounted channel (imager, propulsion module, each wing), the frequency of the unit's own dominant mode shall shift by less than 5 % and its peak transmissibility by less than 20 % between the surveys before and after each run, whatever its effective mass. The criterion is stricter than the standard's and costs only the accelerometers that the pre-test prediction already called for.

### 13.9.3 When a criterion is exceeded

A criterion exceeded opens an anomaly, and whether it is a failure is decided afterwards. The test stops, the data are reviewed against the prediction, and a non-conformance report is raised. The first questions are whether the change is in the test set-up (a fixture bolt, a loose accelerometer, a cable resonating) or in the spacecraft, and whether it is repeatable: a second survey after a pause shows whether a shift settles or persists. If the spacecraft has changed, it is inspected as far as the protoflight rules allow, the cause is found, and a review board decides whether to repair and retest, accept with justification, or stop. The disassembly rule of CDS 3.5.2 means that any repair needs the launch provider's agreement, which is one more reason to predict before the test and to find set-up faults in the fixture survey.

---

## 13.10 EOSAT-1's mechanical test campaign

### 13.10.1 Pre-test prediction and notching decision

Before the test, the expected interface force of the random run is compared with the force the structure is designed and strength-tested to carry. The interface force in a mode $r$ is its effective mass times its response acceleration; for well-separated modes the modal contributions combine as a root sum square, and the residual mass, which moves with the base, adds the input acceleration times that mass.

**Worked example 13.4 — Do EOSAT-1's random runs need a notch?**

*Inputs.* The lateral modes and effective masses of Chapter 8, WE 8.1: along X, 122.5 Hz (3.16 kg), 268.8 Hz (4.70 kg), 327.3 Hz (1.89 kg), 567.4 Hz (0.95 kg) and smaller modes, with 1.14 kg of residual mass; along Y, 290.8 Hz (2.38 kg), 391.6 Hz (4.41 kg), 649.2 Hz (3.50 kg) and smaller, with 1.51 kg residual. The adopted envelope (WE 13.1). Q = 10 (E-12) and Q = 25 as a sensitivity. Design force: the strength test level, $K_Q$ × 17 g × 12.40 kg = 2 584 N (former module).

*Method.* Miles' equation for each mode at its envelope level, $\ddot{x}_{rms} = \sqrt{(\pi/2) f_r Q P(f_r)}$; 3σ modal force $3\, m_{eff,r}\, \ddot{x}_{rms}\, g_0$; residual force $3 \times 8.19\, g_0\, m_{res}$; root sum square.

*Result.* Table 13.3.

**Table 13.3** — Predicted 3σ interface force of EOSAT-1's random runs against the 2 584 N lateral strength-test force.

| Axis | Q | Largest modal contributions (N) | 3σ interface force, SRSS (N) | Ratio to strength-test force |
|---|---|---|---|---|
| X | 10 | 269 Hz: 1 798; 122 Hz: 815; 327 Hz: 796 | 2 233 | 0.86 |
| X | 25 | 269 Hz: 2 842; 122 Hz: 1 288; 327 Hz: 1 259 | 3 515 | 1.36 |
| Y | 10 | 392 Hz: 2 036; 649 Hz: 1 826; 291 Hz: 946 | 2 943 | 1.14 |
| Y | 25 | 392 Hz: 3 219; 649 Hz: 2 888; 291 Hz: 1 496 | 4 631 | 1.79 |

*[Source: `analysis/ch13_test_levels.py`; modes from `analysis/ch08_dynamics.py`.]*

With Q = 10, the X run stays below the strength-test force and the Y run exceeds it by 14 %. If the real damping is lower (Q = 25), both exceed it. The Y run at Q = 10 can be brought to the strength-test force by notching the input by 1.3 dB in bands of ±10 % around the two largest contributors, 352–431 Hz and 584–714 Hz; the notched spectrum has 8.07 g rms (Figure 13.3).

![Figure 13.3](figures/out/fig_s1_13_3_notching.png)

**Figure 13.3** — Left: EOSAT-1's random specification and the Y-axis input notched by 1.3 dB around the 392 Hz and 649 Hz modes. Right: 3σ modal interface forces along Y for Q = 10 and Q = 25, with the lateral strength-test force.

*[Source: `analysis/ch13_test_levels.py`.]*

*Sanity check.* The modal effective masses plus the residual sum to the spacecraft's 12.40 kg in each axis, so no mass is counted twice or left out. A notch of $d$ dB scales a modal force by $10^{d/20}$, because force goes as the square root of the spectral density; −1.3 dB reduces the two notched contributions by 14 %.

*Decision.* The notch should not be written into the specification on the strength of an assumed Q. The −12 and −6 dB runs on each axis measure the actual transmissibility at the deck and unit channels; the force at full level is predicted from them, and a notch of the required depth is applied only if the measured damping makes it necessary. The specification states the rule (primary notch to limit the 3σ interface force to 2 584 N lateral, applied from the low-level runs, approved by the customer and the launch provider) and the predicted depth (about 1.3 dB for the Y axis at Q = 10). The axial run is predicted the same way from the axial modes of the Chapter 10 finite element model.

The calculation also says something about the design. A random run exceeding the quasi-static strength-test force means that, for EOSAT-1, the random environment sets the loads on the primary structure in the stiff Y direction, and the quasi-static load factors are the lesser case there. Chapter 14 recomputes the margins of the critical elements with that in mind.

The imager's own response is predicted by WE 9.1: 13.73 g rms, 41.2 g at 3σ, 444 N at its interface (NUMBERS H5). That is the limit-channel level for the imager accelerometer, with an abort at a level agreed with the imager supplier. Chapter 8's frequency allocation asks the imager bracket for at least 384.7 Hz; a bracket built to that allocation would see 15.5 g rms, 46.6 g at 3σ and 503 N on the same plateau, and the limit channel is set from the bracket's measured frequency in the first survey.

### 13.10.2 The specification

Table 13.4 collects the structural content of the specification.

**Table 13.4** — EOSAT-1 protoflight mechanical test specification, structural content.

| Item | Specification |
|---|---|
| Test article | EOSAT-1 protoflight model, flight configuration, wings stowed, propellant tank empty with a mass simulant of 0.40 kg (written for the former module; the iodine unit has no tank and the line is to be rewritten, S1-DR-14), remove-before-flight items as for launch |
| Fixture | Test pod to the EXOpod Nova 6UXL internal geometry, rail preload as the flight dispenser; input defined at the pod base |
| Control | Average of two accelerometers on the pod base plate |
| Axes | X, Y, Z, in that order |
| Survey | 0.25 g, 5–2000 Hz, 2 oct/min, before and after each random run and each sine burst |
| Random | 8.19 g rms envelope (WE 13.1), 1 min per axis; ramp −12, −6, −3 dB for 30 s each; tolerances ECSS-E-ST-10-03 Table 4-1 |
| Notching | Primary, to limit the 3σ lateral interface force to 2 584 N, from the low-level runs; customer and launch-provider approval |
| Strength | Sine burst at 25 Hz: 12.5 g axial, 21.25 g lateral, tolerance −0/+10 % at the CG |
| Response channels | Decks, wings, imager, propulsion module, rail ends (13.8); imager limit channel at 41.2 g peak |
| Pass criteria | No structural failure or loosening; for modes above 10 % effective mass, frequency shift < 5 % and amplitude shift < 20 %; the same criteria on each unit's dominant mode at its own channel; functional and deployment tests passed after the campaign |
| Post-test | Visual inspection, torque-stripe check on accessible fasteners, deployment test of both wings (Chapter 11) |

*[Source: this chapter; E-03, E-04; ECSS-E-ST-10-03.]*

### 13.10.3 Sequence and duration

Each axis runs survey, random ramp and full level, survey: 2 × 4.32 + 2.5 = 11.1 minutes of shaker time. Three axes plus the empty-fixture survey give 37.8 minutes, to which the sine bursts add a minute or two. The shaker time is a small fraction of the campaign. Most of a test day goes to mounting and rotating the fixture between axes (or moving it to a slip table for the lateral axes), checking channels, running the low-level steps, reviewing data before each full-level run, and the functional checks between axes. Figure 13.4 shows the flow.

![Figure 13.4](figures/out/fig_s1_13_4_test_flow.png)

**Figure 13.4** — Protoflight mechanical test flow for EOSAT-1: pre-test checks, the per-axis loop of survey, random ramp, full level, survey and comparison, and the post-test deployment and functional tests.

*[Source: this chapter; D1, Concurrent Spacecraft Design, Chapter 14, for the system-level test flow.]*

**Verification statement.** The test specification is verified by review at the test readiness review, against the levels of WE 13.1, the pre-test predictions of WE 13.3 and WE 13.4 and the instrumentation plan of 13.8. The test itself verifies STR-08 and contributes to STR-06 (first mode measured in the survey) and STR-07 (sine burst at $K_Q$ times limit). The measured modes feed the correlation of Chapter 14.

## Summary

- Test levels come from the launcher's MPE plus a margin and a duration. ECSS and GEVS protoflight both use MPE + 3 dB for 1 minute per axis; GEVS adds a workmanship floor; the SpaceX guide accepts the MPE itself for a containerised CubeSat.
- EOSAT-1's adopted level is the envelope of MPE + 3 dB and GEVS workmanship, 8.19 g rms, against 5.57 g rms for the launcher's minimum. The workmanship floor governs from 59.9 to 667.3 Hz.
- ECSS tolerances are −1/+3 dB below 1 kHz, ±3 dB above, and ±10 % on g rms; the overall g rms limit is the tighter.
- Strength is demonstrated on a CubeSat by a sine burst. At 25 Hz, 12.5 g axial and 21.25 g lateral need 5–8 mm of stroke and 2.5–4.3 kN of force, with a 4.3 % overshoot from the 122.5 Hz lateral mode.
- The predicted 3σ interface force of the Y random run exceeds the lateral strength-test force by 14 % at Q = 10; a 1.3 dB notch around 392 and 649 Hz would bring it down, decided from the low-level runs.
- The standard's signature criterion (5 % in frequency, 20 % in amplitude, modes above 10 % effective mass) can miss a loosened unit mount: a 15 % joint stiffness loss in the imager mount shows only on the imager's own channel. EOSAT-1's specification adds the same criteria on each unit's dominant mode.

## Problems

1. **Levels.** An MPE is flat at 0.02 g²/Hz from 20 to 2000 Hz. Give the ECSS protoflight, ECSS qualification and ECSS acceptance levels and durations, and the g rms of each. *Answer:* PF 0.04 g²/Hz, 1 min/axis, 8.90 g rms; qual 0.04 g²/Hz, 2 min/axis, 8.90 g rms; acceptance 0.02 g²/Hz, 1 min/axis, 6.29 g rms.

2. **Envelope crossing.** Find the frequency at which the GEVS workmanship spectrum rises above a flat 0.025 g²/Hz plateau, and the frequency at which it falls below it again. *Answer:* 50 Hz and 800 Hz.

3. **Campaign time.** Compute the shaker time for a three-axis protoflight campaign if the survey runs 10–2000 Hz at 4 oct/min and the random ramp is dropped. *Answer:* each survey 1.91 min; per axis 2 × 1.91 + 1 = 4.82 min; three axes plus a fixture survey 16.4 min.

4. **Frequency drop.** A survey after the Y-axis run shows the 391.6 Hz mode at 372 Hz with an unchanged amplitude. Does it pass the ECSS criterion? What stiffness change does it imply, and what do you do? *Answer:* shift −5.005 %, just outside the criterion of less than 5 %, so it fails; stiffness loss 9.8 %; stop, check set-up and repeat the survey, raise an NCR and inspect the rail-end and deck joints.

5. **Sine burst.** Size a sine burst to verify 12 g axial limit with $K_Q$ = 1.25 on a spacecraft whose first axial mode is 150 Hz, keeping the overshoot below 5 % with Q = 10. Give the highest burst frequency and the displacement at that frequency. *Answer:* 15 g; $f_{max}$ = 32.7 Hz; displacement 3.48 mm peak.

6. **Why a survey.** The SpaceX guide does not require sine testing of containerised CubeSats. Give two reasons a team still runs low-level sine surveys. *Answer (outline):* to establish the reference and post-run signatures for the damage criterion; to measure modes and damping for model correlation and for the notching decision.

7. **Pass/fail.** Write the pass/fail criteria for EOSAT-1's random test in requirement form, including the unit-level criteria of 13.9.2. *Answer (outline):* as Table 13.4, each criterion with a channel, a measured quantity, a threshold and a comparison rule.

8. **Accelerometers.** You may place only five triaxial accelerometers on EOSAT-1 besides the control channels. Choose their locations and justify each from the modes of Chapter 8 and the criteria of 13.9. *Answer (outline):* imager CG (unit mode, limit channel); one wing centre (wing mode near 128 Hz, snubber loads); propulsion module (462.5 Hz unit mode); mid-deck (global modes); one rail end (boundary condition for correlation).

9. **Notch depth.** Repeat the notch calculation of WE 13.4 for the Y axis with Q = 25, notching only the 392 Hz and 649 Hz contributions. What depth is needed, and is it reasonable? *Answer:* the residual and the other modes alone give 1 658 N, so the two notched modes may contribute 1 982 N in quadrature against their present 4 324 N; depth −6.8 dB, a deep notch that would need the launch provider's explicit agreement and a strong case from measured damping.

## References

- [CDS-14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022, clauses 3.1.1, 3.3.1.1, 3.5.1–3.5.3. https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf
- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. https://ecss.nl/standards/active-standards/engineering/
- [ECSS-E-ST-10-03] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022, clause 4.5.4, Table 4-1, Tables 6-2, 6-4, 6-6, clauses 6.5.2.5–6.5.2.8. https://ecss.nl/wp-content/uploads/2022/05/ECSS-E-ST-10-03-Rev.1(31May2022).pdf
- [ECSS-E-HB-10-03] ECSS, *Space engineering — Testing guidelines*, ECSS-E-HB-10-03A, 31 May 2022 (rationale for levels and sequences; further reading). https://ecss.nl/home/ecss-e-hb-10-03a-testing-guidelines-31-may-2022/
- [ECSS-E-ST-32-10] ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019, Table 4-2. https://ecss.nl/wp-content/uploads/2019/09/ECSS-E-ST-32-10C_Rev.2-Corr.1(1August2019).pdf
- [EXOPOD-NOVA] Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024, §3.5–3.6. https://exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, Tables 2.2-2, 2.4-4. https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
- [NASA-STD-7003] NASA, *Pyroshock Test Criteria*, NASA-STD-7003A, 20 December 2011, Table 1. https://mechanical-engineering.gsfc.nasa.gov/NASA-STD-7003A%20Pyroshock%20Standards.pdf
- [NASA-CUBESAT101] NASA CubeSat Launch Initiative, *CubeSat 101*, October 2017, §6.9.2 (further reading on dynamic testing of CubeSats). https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf
- [SPX-RPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, August 2026, Tables 4-2, 4-6, 6-1, 6-2 and §6.1. https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf

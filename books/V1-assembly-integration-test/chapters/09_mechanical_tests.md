# Chapter 9 — Mechanical Test Campaign

> **Recommended background.** GSFC-STD-7000B (GEVS) §2.4 and Appendix B §2.4; ECSS-E-ST-10-03C Rev.1 (Testing) clauses on vibration; ECSS-E-ST-32-10C (structural factors). This chapter uses the protoflight random level derived in Chapter 3 (8.19 grms, V1-X03), the facility and shaker capabilities of Chapter 4, the EGSE and procedure runner of Chapter 7, and the functional tests of Chapter 8. Volume S1, *Spacecraft Structures*, owns the structural model, the first-mode frequency and the margins of safety; this chapter owns the test that checks them.

The mechanical campaign is the first time the flight spacecraft meets the environment it was designed for. For a 6U CubeSat like EOSAT-1 it is short: a few days on a shaker, three axes, a minute of full-level random vibration in each, bracketed by low-level signature runs and functional tests. Those minutes carry more risk than any other part of the campaign, because the test can damage the only flight unit there is, and because a failed signature or a dead unit afterwards sends the team back to rework, retest and a schedule that has no slack left. This chapter sets out how the mechanical tests are specified, set up, controlled and judged, works the numbers a test engineer needs for EOSAT-1 (input levels, response levels, displacement and force demands, notching, signature criteria), and ends with what happens when something breaks.

## Learning objectives

By the end of this chapter, you will be able to:

1. Specify sine, random and, where needed, shock tests for a CubeSat in its dispenser, including control strategy, accelerometer locations, tolerances, abort limits and notching
2. Compute grms, input displacement and shaker force demands for a random profile, and predict SDOF responses with Miles' equation, checked by numerical integration
3. Plan and judge low-level signature sweeps with frequency and amplitude shift criteria
4. Verify power and RF inhibits during vibration, as launch providers require
5. Decide when a vibration anomaly requires rework and which retest the rework triggers

---

## 9.1 The launch environment as a test

A launch exposes a spacecraft to four kinds of mechanical load: quasi-static acceleration from thrust and manoeuvres, low-frequency sinusoidal or transient vibration from engine and structural dynamics (typically up to 100 Hz), broadband random vibration transmitted through the structure from acoustic and aerodynamic sources (20 to 2000 Hz), and shock from separation events. A test programme turns each of these into a laboratory input that envelopes the flight environment with a stated margin. Chapter 3 derived the levels; this chapter runs them.

For a CubeSat the hierarchy of these loads differs from that of a large spacecraft in two ways that shape the whole campaign. First, the CubeSat sits inside a dispenser, which is itself bolted to a launch-vehicle adapter, so the levels are defined at the dispenser-to-vehicle interface and the CubeSat is tested inside its dispenser or an identical substitute [LSP-317, Table 1 note 6; GEVS App. B §2.4.1]. Second, the CubeSat has no lower levels of assembly that a test programme would normally shake on their own. GEVS Appendix B makes the consequence explicit: mechanical verification "will almost always be performed at the payload level on the cubesat mounted in its dispenser", and the random test then has to serve both as the structural qualification and as the workmanship screen for every board inside [GEVS App. B §2.4, §2.4.2.3].

*[Source: GSFC-STD-7000B Appendix B §2.4 and §2.4.2.3]*

**Random vibration carries the campaign.** For a CubeSat whose first mode is above 100 Hz, random vibration is the primary structural load and an effective workmanship test; Appendix B notes that this test alone may be sufficient [GEVS App. B §2.4.2]. Acoustic testing is not needed because the small panels absorb little acoustic energy, and a dedicated modal survey is generally replaced by low-level signature runs in each axis [GEVS App. B §2.4.1.2]. The CubeSat Design Specification lists random vibration, thermal-vacuum bake-out, visual inspection and (rarely) shock as the tests a CubeSat normally sees, with levels set by the launch provider [CDS-14.1, §3].

**Table 9.1** — The EOSAT-1 mechanical test baseline. Levels from Chapter 3 (V1-X02 to V1-X05); the sine decision is the subject of §9.4.

| Test | Level and duration | Basis | Configuration |
|---|---|---|---|
| Low-level signature (sine) | 0.1 g, 5–2000 Hz, 2 oct/min, before and after each full-level run | GEVS App. B §2.4.1.2; V1-X04 | In dispenser, each axis |
| Sine vibration | 1.25 × MPE (1.75 g axial, 1.875 g lateral), 5–100 Hz, 4 oct/min | SPX-RPUG Table 4-2; GEVS Table 2.2-2 | In dispenser, each axis; planned, deletable (§9.4) |
| Random vibration | Envelope of MPE + 3 dB and GEVS workmanship, 8.19 grms, 20–2000 Hz, 1 min/axis | V1-X03; GEVS App. B §2.4.2.3 | In dispenser, each axis |
| Quasi-static | 10 g axial, 17 g lateral limit; 1.25 × limit for test | EOSAT1_SERIES_BASELINE | By analysis and by the random/sine responses (§9.6) |
| Shock | No system test; random-equivalent SRS from the random test compared with the provider's shock spectrum (§9.6) | V1-X05; CDS-14.1 §3.3.1.1; LSP-317 note 3; basis to be checked against the provider's guide | Deployment shock observed in Chapter 12 tests |

*[Source: EOSAT1_EXTENSIONS V1-X02 to V1-X05; NUMBERS H1, H2; EOSAT1_SERIES_BASELINE (launch environment)]*

The order inside the mechanical block is fixed by what each run reveals and what it might damage. Low-level runs come first in each axis so that the facility, fixture and instrumentation are proven at a level that cannot hurt the spacecraft; full-level runs come next; a low-level run after each full-level run looks for change. Functional tests bracket the whole block (Chapter 8), and the magnetic dipole measurement comes after vibration because shaker fields can magnetise the hardware [GEVS §2.2.1].

---

## 9.2 Test set-up

### 9.2.1 Fixture, test pod and dispenser

EOSAT-1 is tested stowed and unpowered, inside the dispenser that will fly it or a flight-identical test pod, with the remove-before-flight (RBF) pin removed and the deployment switches held depressed by the dispenser rails, exactly as it will sit on the launcher [CDS-14.1, §2.3.2; GEVS App. B §2.4.2.3]. Testing in the dispenser matters for a mechanical reason: a rail-style dispenser lets the CubeSat rattle within its clearances, and that rattling is a nonlinear response which an analysis cannot predict and only a test reproduces [GEVS App. B §2.4.1].

The dispenser bolts to an adapter plate, which bolts to the slip table for the two lateral axes and to a head expander on the vertical shaker armature for the third. The fixture has to be stiff enough that its own first resonance lies above the test band or is at least well separated from the spacecraft modes; a fixture survey with dummy mass, at low level, is part of facility readiness (Chapter 4) and should be done before the flight spacecraft arrives. Figure 9.1 shows the configuration and the accelerometer map used in this chapter.

![Figure 9.1](figures/out/fig_v1_09_1_setup.png)

**Figure 9.1** — EOSAT-1 in its dispenser on a slip table, with control accelerometers (C1, C2) on the adapter at the dispenser interface, response accelerometers inside the spacecraft (R1 imager bracket, R2 propulsion module, R3 +Z deck under the star trackers) and one on the dispenser wall (D1). Schematic drawing; distances are indicative.

### 9.2.2 Control and response accelerometers

The *control* accelerometers define the input. They sit on the fixture as close as possible to the dispenser interface, because the levels are specified there [LSP-317, Table 1 note 6]. Two or more control channels are averaged so that a local fixture resonance at one point does not drive the control loop; the controller adjusts its drive spectrum so that the averaged control spectrum matches the reference within tolerance.

The *response* accelerometers measure what the spacecraft does with that input. For EOSAT-1 they go where S1's model predicts the largest responses and where a unit has a rating to protect: the imager bracket (whose design first mode is 300 Hz, S1 E-13), the propulsion module, and the +Z deck that carries the star trackers. Each must be small and light; a 5 g triaxial accelerometer on a 0.1 kg bracket changes the bracket's mode. Cables are tied down to the structure so they do not whip, and every channel is checked for polarity and sensitivity with a hand-held calibrator before the first run.

Inside a closed 6U there is little room, and the flight harness and the test cables compete for it. A common compromise for CubeSats is to fit response accelerometers through access ports in the dispenser, or on the dispenser and the spacecraft's external rails only. The penalty is that internal unit responses are then inferred from the model, so the signature runs (§9.3) become the main evidence of internal health.

### 9.2.3 Tolerances, abort lines and notching

GEVS gives the test tolerances used in this book unless a project states others: random vibration ±3 dB on the acceleration spectral density (ASD) and ±10 % on the overall rms, sine vibration ±10 % on amplitude and ±2 % on frequency, and durations +10 %/−0 % [GEVS §1.13]. A factor of 2 on ASD (+3.01 dB) multiplies grms by √2, so ±3 dB is a wide band on a spectrum but a tight one on the rms; on the EOSAT-1 profile the rms tolerance is 7.37 to 9.01 grms.

*Alarm* and *abort* lines are set in the test procedure, outside the tolerance band. They protect the hardware against a controller that loses the loop, a broken control accelerometer or a fixture that suddenly changes. This book uses an alarm at ±3 dB and an abort at ±6 dB on the control spectrum, plus abort limits on selected response channels, as a test-house convention to be agreed at the test readiness review; a +6 dB error over the whole band would double the input to 16.3 grms. Figure 9.2 shows the profile with its tolerance and abort lines.

![Figure 9.2](figures/out/fig_v1_09_2_random_tol.png)

**Figure 9.2** — The EOSAT-1 protoflight random envelope (8.19 grms) with its ±3 dB tolerance band and ±6 dB abort lines. The dotted curves are the two parents of the envelope: the SpaceX rideshare MPE + 3 dB and the GEVS minimum workmanship level, which governs between 59.9 and 667 Hz.

*[Source: GSFC-STD-7000B §1.13 (tolerances); analysis/ch09_mechanical.py (R.tol_*, R.abort_*)]*

*Notching* is a deliberate reduction of the input spectrum over a narrow band, so that a response at a resonance does not exceed what the design load allows. Two methods are used. In *primary notching*, the notch is written into the reference profile before the test, from the model's predicted response. In *response limiting*, the controller monitors response channels and reduces the input automatically whenever a response reaches its limit. Response limiting needs only the limit values, but it trusts the response accelerometer: a loose sensor that reads high will notch the input and under-test the spacecraft. Every notch is a deviation from the specification and is agreed with the launch provider and recorded, with its justification, in the test report [ECSS-E-HB-32-26].

Force limiting, which measures the interface force with load cells and caps it, is the rigorous cure for the over-testing that a rigid shaker imposes at the spacecraft's resonances [NASA-HDBK-7004]. GEVS Appendix B judges that it will generally not be useful for CubeSats because of their low mass; an impedance argument explains why. Over-testing arises because the shaker is an infinitely stiff, infinitely massive source, whereas the real launcher adapter has finite impedance and its acceleration drops at the payload's resonances. For a 12.4 kg CubeSat in a dispenser bolted to a launcher structure many times heavier, the mounting is close to an infinite-impedance source in flight as well, and the notch that force limiting would produce is small [GEVS App. B §2.4.2].

---

## 9.3 Low-level signature sweeps

A signature run is a low-level vibration test whose purpose is diagnostic. Run before and after each full-level test in the same axis, with the same set-up, it gives two transfer functions (response divided by input) whose comparison shows whether the structure changed. A loosened bolt lowers a stiffness, a cracked bracket lowers it more, a detached harness clamp changes the damping, and a unit that has shifted on its mounts moves a resonance. Each of these appears as a shift in frequency or amplitude of a peak.

For CubeSats GEVS Appendix B accepts a signature test in each axis as sufficient to verify the first frequency, in place of a modal survey, unless the CubeSat-dispenser system has modes below 100 Hz, in which case the launch provider may need a test-verified model [GEVS App. B §2.4.1.2].

### 9.3.1 The sweep

EOSAT-1 uses a sine signature at 0.1 g, 5 to 2000 Hz, at 2 octaves per minute (V1-X04 allows up to 3). The band covers 8.64 octaves, so a sweep takes 4.32 min at 2 oct/min or 2.88 min at 3 oct/min. A random signature at a low overall level (around 0.5 grms) with fine frequency resolution is an equivalent alternative; it takes about the same time and gives a transfer function with less distortion from nonlinear rattling, at the cost of statistical scatter that has to be averaged out.

The sweep must be slow enough for a resonance to build up. The half-power bandwidth of a mode with amplification Q is f_n/Q, which spans log₂(1 + 1/Q) octaves; for Q = 10 that is 0.138 octave, crossed in 4.13 s at 2 oct/min. At 100 Hz the structure completes 413 cycles inside the half-power band, many more than the roughly Q cycles it needs to reach steady state, so the measured peak is the steady-state resonance.

### 9.3.2 Acceptance criteria

The SpaceX rideshare guide accepts a post-test signature if the first-mode frequency has shifted by less than 10 % and its amplitude by less than 30 % [SPX-RPUG, Table 6-3; V1-X04]. These criteria are quick to apply and reflect the physics. Frequency goes as the square root of stiffness over mass,

$$f_n = \frac{1}{2\pi}\sqrt{\frac{k}{m}}$$

so a fractional frequency change Δf/f corresponds to a stiffness change of

$$\frac{\Delta k}{k} = \left(1 + \frac{\Delta f}{f}\right)^2 - 1$$

An 8 % drop in frequency means a 15.4 % loss of effective stiffness; the 10 % limit corresponds to 19 %; a 12 % drop, which fails, means 22.6 %. The same 8 % drop could equally be an 18.1 % increase in modal mass, for example a part that has come loose and now moves with a different portion of the structure. The amplitude criterion is wider because damping is less repeatable than stiffness: bolted joints that settle during the first full-level run commonly change Q by tens of percent without any damage.

**Worked example 9.1.** *Judging an EOSAT-1 signature (synthetic data).*

*Inputs.* A pre-test lateral signature of EOSAT-1 with its first mode at 100 Hz and Q = 10, and a post-test signature with the mode at 92 Hz and Q = 8. Both are synthetic single-degree-of-freedom (SDOF) transfer functions, labelled as such in Figure 9.3; a real campaign would use measured data. Criteria from SPX-RPUG Table 6-3.

*Method.* Locate the peaks of the base-excitation transmissibility

$$|T(f)| = \sqrt{\frac{1 + (2\zeta r)^2}{(1-r^2)^2 + (2\zeta r)^2}}, \qquad r = \frac{f}{f_n}, \quad \zeta = \frac{1}{2Q}$$

on a 20 001-point logarithmic grid and compare frequency and amplitude.

*Result.* The pre-test peak is at 99.8 Hz and the post-test peak at 91.6 Hz: a −8.1 % shift. The peak amplitude falls by 19.7 %. Both are inside the criteria (10 % and 30 %), so the signature passes.

*Sanity check.* The transmissibility peak of an SDOF sits slightly below f_n and its height is close to √(1 + 4ζ²)/(2ζ) ≈ Q, so the expected shifts are about −8 % and −20 %, which the grid search reproduces. Applied to a 12 % frequency drop, the same procedure fails the signature.

![Figure 9.3](figures/out/fig_v1_09_3_signature.png)

**Figure 9.3** — Pre- and post-test signature transfer functions of the worked example (synthetic SDOF data), with the ±10 % frequency band and ±30 % amplitude band of the SpaceX acceptance criteria.

*[Source: SPX-RPUG Table 6-3 (criteria); analysis/ch09_mechanical.py section G]*

Passing the criteria does not close the review. A shift of 6 % in a mode that was predicted to be dominated by the imager bracket deserves a look even though it passes, and a new peak that was absent before the test is an anomaly whatever the first mode does. The test conductor compares the whole transfer function, every peak included, and the post-test review (Chapter 14) records the comparison for every response channel.

---

## 9.4 Sine vibration

The sine test simulates the low-frequency transient and sustained oscillations of the launch, which a CubeSat with a high first mode barely feels. GEVS Appendix B says a sine sweep is generally not required for a small CubeSat and would only be required if the CubeSat's resonant frequency is less than 1.5 times the upper frequency of the launch-vehicle sine environment; it adds that a sine test should be considered when the CubeSat uses a rail-style dispenser or a load isolation system [GEVS App. B §2.4.3]. With the SpaceX sine environment extending to 100 Hz [SPX-RPUG, Table 4-2], the threshold for EOSAT-1 is 150 Hz.

### 9.4.1 The EOSAT-1 decision: a design-review finding

V1-X04 proposed no full-level sine test, on the condition that S1 shows the first mode of EOSAT-1 in its dispenser above 150 Hz. S1 has since set its frequency requirement for the stowed spacecraft fixed at its rails: a 100 Hz design goal and a 40 Hz hard requirement (S1 E-07). A spacecraft that meets S1's goal exactly sits below the GEVS threshold, and EOSAT-1 also flies in a rail-style dispenser. The condition on which V1-X04 deleted the sine test cannot be assumed at this stage of the campaign.

This is recorded as design-review finding **V1-DR-12**: the sine test is restored to the EOSAT-1 baseline at protoflight level (1.25 × MPE, 4 oct/min) and becomes deletable only if the first low-level signature in each axis shows the first mode at or above 150 Hz. The options and their consequences are:

- *Keep the sine test in the baseline (recommended).* It costs about 1.1 min of shaking per axis plus set-up, and the facility booking already includes the shaker; it covers the rail-rattle concern that GEVS raises independently of the frequency.
- *Delete it on the strength of S1's analysis.* This requires S1 to predict a first mode with margin above 150 Hz, which S1's 100 Hz goal does not claim, and leaves the rail-rattle response unverified.
- *Decide at the test.* Plan the sine run, then cancel it if the pre-test signature shows f₁ ≥ 150 Hz in all three axes. This keeps the option open at the cost of a slightly more complex procedure, and is what the EOSAT-1 procedure does.

*[Source: GSFC-STD-7000B App. B §2.4.3; S1 EOSAT1_EXTENSIONS E-07; V1-X04; analysis/ch09_mechanical.py S.gevs_limit_f1_hz, S.s1_goal_f1_hz]*

### 9.4.2 Profile, sweep time and the displacement limit

The protoflight sine level is 1.25 times the MPE: 1.875 g lateral and 1.75 g axial over 5 to 100 Hz, swept at 4 oct/min [GEVS Table 2.2-2; SPX-RPUG Table 4-2]. The band is 4.32 octaves, so one sweep takes 1.08 min per axis. GEVS notes that when a sine sweep is used to satisfy loads requirements instead of simulating an oscillatory environment, a faster sweep (6 to 8 oct/min) may be considered to reduce the risk of overstress [GEVS Table 2.2-2 note 3]; at 6 oct/min the sweep takes 0.72 min.

At low frequency a constant acceleration needs a large displacement, because for a sinusoid

$$a = (2\pi f)^2 d$$

At 5 Hz, 1.875 g requires 18.6 mm zero-to-peak, and a peak velocity of 0.585 m/s. A typical electrodynamic shaker has 25.4 mm peak-to-peak stroke (12.7 mm zero-to-peak, an assumption to be confirmed by the facility, V1-X14), so the profile below a crossover frequency must be displacement-limited:

$$f_c = \frac{1}{2\pi}\sqrt{\frac{a}{d_{max}}}$$

**Worked example 9.2.** *Sine displacement limit for EOSAT-1.*

*Inputs.* Protoflight lateral level 1.875 g (1.25 × 1.5 g, SPX-RPUG Table 4-2 and GEVS Table 2.2-2); shaker stroke 12.7 mm zero-to-peak (assumed, V1-X14).

*Method.* Crossover from the equation above; check by recomputing the displacement at f_c by the velocity route, d = v/ω with v = a/ω.

*Result.* f_c = 6.06 Hz. Below 6.06 Hz the controller holds 12.7 mm, and the acceleration falls with f²: at 5 Hz the input is 1.28 g instead of 1.875 g. The profile is shown in Figure 9.4.

*Sanity check.* d(f_c) by the velocity route returns 12.70 mm. The same calculation reproduces D1's teaching benchmark of 4.98 Hz for 1.25 g and 12.5 mm (NUMBERS H2.5).

The shortfall below 6 Hz is a deviation to be accepted by the launch provider. It is usually accepted for CubeSats because a spacecraft whose modes lie above 60 Hz is quasi-rigid below 6 Hz, and its response there is just the input; the quasi-static loads analysis (§9.6) covers that regime.

![Figure 9.4](figures/out/fig_v1_09_4_sine.png)

**Figure 9.4** — EOSAT-1 protoflight lateral sine profile (1.875 g, 5–100 Hz) with the 12.7 mm stroke limit; below the 6.06 Hz crossover the test is displacement-limited.

*[Source: analysis/ch09_mechanical.py section S; NUMBERS H2]*

### 9.4.3 Response at the first mode and the need for a notch

If EOSAT-1's first mode lies inside the sine band, the spacecraft responds at that mode with an amplification close to Q. At 100 Hz with Q = 10 (S1 E-12), the exact transmissibility gives a response of 18.84 g for the 1.875 g lateral input. The test load allowed by S1's quasi-static design is 1.25 times the 17 g lateral limit load, 21.25 g (EOSAT1_SERIES_BASELINE; GEVS Table 2.2-2). The response is inside it and no notch is needed.

S1 runs Q = 25 as a sensitivity (S1 E-12), because a stiff bolted CubeSat can have very little damping in its first mode. At Q = 25 the response becomes 46.91 g, and the input would have to be notched by 6.9 dB at the resonance to hold the response at 21.25 g. The low-level signature resolves the question before the full-level run: the measured Q at the first mode sets the notch, and the notch is agreed in the test readiness review before anyone stands at the shaker. The 100 Hz resonance is crossed at 4 oct/min in 2.06 s inside its half-power band, about 206 cycles, so the response reaches its steady-state value and the notch is needed if the Q is high.

---

## 9.5 Random vibration

### 9.5.1 Running the profile

The EOSAT-1 random profile is the envelope of the SpaceX rideshare MPE plus 3 dB and the GEVS minimum workmanship level, 8.19 grms over 20 to 2000 Hz, for 1 minute per axis (Chapter 3, V1-X03). The workmanship level governs between 59.9 and 667 Hz, a band that carries 35 % of the mean-square input, and the launcher MPE governs below and above it, with its 0.06 g²/Hz plateau between 800 and 925 Hz.

A random test is never started at full level. The controller first equalises its drive at a low level (typically −12 dB), then steps up through −6 dB and −3 dB to 0 dB, pausing at each step for the test conductor to look at the control and response channels and compare them with predictions. The grms at each step scales as 10^(dB/20): 2.06, 4.10, 5.80 and 8.19 grms. The time at the lower levels does not count towards the full-level duration, and its fatigue damage is small, because fatigue damage under random loading grows with a high power of the stress amplitude. Full-level duration is 1 minute per axis for protoflight (2 minutes for qualification) [GEVS Table 2.2-2]; LSP-REQ-317.01 asks 2 minutes at MPE + 3 dB for protoflight [LSP-317, Table 1], and the SpaceX containerised CubeSat table asks MPE for 1 minute (Chapter 3 discusses the choice).

*[Source: GSFC-STD-7000B Table 2.2-2; LSP-317 Rev B Table 1; analysis/ch09_mechanical.py R.runup_*]*

**What the shaker must deliver.** The input acceleration is Gaussian, so a 3σ peak of 24.6 g (3 × 8.19) is exceeded only 0.27 % of the time. With 25 kg of moving mass (spacecraft, dispenser, adapter and head expander, assumed in V1-X14), the shaker must produce 6.02 kN at 3σ; Chapter 4 sizes the shaker from this and from the sine demand. The random input needs little stroke, because the displacement spectral density is the ASD divided by (2πf)⁴:

$$d_{rms} = g_0\sqrt{\int_{20}^{2000}\frac{W(f)}{(2\pi f)^4}\,df}$$

For the EOSAT-1 envelope W(f) this gives 0.245 mm rms, 1.47 mm peak-to-peak at 3σ, far inside a 25.4 mm stroke. The check is that the integral is dominated by its low-frequency end: lumping the 20 Hz ASD over a 20 Hz band at 20 Hz gives 0.393 mm rms, the same order. The stroke requirement therefore comes from the sine test.

### 9.5.2 Responses and Miles' equation

The test conductor needs a prediction of each response channel before the run, to know what is normal. For a mode that behaves as an SDOF oscillator with natural frequency f_n and amplification Q, excited at its base by a random input whose ASD W is nearly flat around f_n, the response rms is given by Miles' equation:

$$G_{rms} = \sqrt{\frac{\pi}{2}\,f_n\,Q\,W(f_n)}$$

The derivation (Appendix D) integrates |T(f)|² W(f) over frequency; with W constant and the response dominated by the resonance, the integral of the squared transmissibility equals (π/2) f_n Q, to first order in 1/Q. The units check: Hz × g²/Hz under the root gives g.

**Worked example 9.3.** *EOSAT-1 random test responses.*

*Inputs.* The protoflight envelope (V1-X03; ASD 0.040 g²/Hz from 80 to 500 Hz). The first mode of the stowed spacecraft at S1's 100 Hz design goal (S1 E-07), the imager bracket mode at its 300 Hz design target (S1 E-13), Q = 10 with Q = 25 as sensitivity (S1 E-12). The mode at 200 Hz is computed for comparison (Problem 1).

*Method.* Miles' equation; independent check by numerical integration of the exact base-excitation transmissibility squared times the envelope over 20–2000 Hz on 400 001 logarithmically spaced points. 3σ peaks for comparison with the protoflight quasi-static test load of 21.25 g.

*Result.*

**Table 9.2** — Predicted random-vibration responses of EOSAT-1 at the protoflight level.

| Mode | f_n (Hz) | Q | Miles (grms) | Numerical SDOF (grms) | 3σ (g) |
|---|---|---|---|---|---|
| Spacecraft first mode (S1 goal) | 100 | 10 | 7.9 | 7.84 | 24 |
| Spacecraft first mode (S1 goal) | 100 | 25 | 12.5 | 12.47 | 38 |
| Comparison mode | 200 | 10 | 11.2 | 11.20 | 34 |
| Imager bracket (S1 target) | 300 | 10 | 13.7 | 13.74 | 41 |
| Imager bracket (S1 target) | 300 | 25 | 21.7 | 21.69 | 65 |

*[Source: analysis/ch09_mechanical.py R.miles_*; S1 EOSAT1_EXTENSIONS E-07, E-12, E-13]*

*Sanity check.* Miles and the numerical SDOF agree to within 1 %; the largest difference (−1.0 %) is at 100 Hz, where the ASD is still rising at 3 dB/oct below 80 Hz and the flat-spectrum assumption is weakest. At 300 Hz the result agrees with S1's own figure of 13.72 grms (S1 NUMBERS H5.2). The 100 Hz, Q = 10 response at 3σ (24 g) is close to the input 3σ because a 100 Hz mode with Q = 10 sees a band of ASD at 0.04 g²/Hz about 10 Hz wide, which concentrates a share of the input comparable to its whole 8.19 grms.

The predictions change the test plan. A 3σ response of 24 g at the first mode, applied to the whole modal mass, already exceeds the 21.25 g quasi-static test load. The modal mass of the first mode is less than the total mass, so the centre-of-gravity acceleration is lower than the peak response, and S1 converts the response to interface loads with the model. Even so, random vibration is likely to exceed the quasi-static case as the sizing structural load for EOSAT-1, as GEVS Appendix B expects for a CubeSat above 100 Hz [GEVS App. B §2.4.2]. The random test can then serve as the strength test, provided the analysis behind that claim uses realistic damping and load paths [GEVS App. B §2.4.1.3]. The 300 Hz imager bracket sees 41 g at 3σ with Q = 10; the TriScape100 is rated by its supplier to 14.1 grms random at its own interface [SIMERA-TS100], close to the 13.7 grms predicted response, so the R1 channel needs an abort limit and the signature at the bracket mode deserves particular attention. If the first low-level run shows Q near 25, the imager bracket response would reach 21.7 grms, well above the datasheet rating, and a response limit on R1 becomes a notch. The team should know this before the shaker starts.

The first-mode displacement relative to the base, which determines whether the spacecraft can strike the dispenser walls, is small at these levels: at 100 Hz the 3σ relative displacement is 3 × 7.9 g × g₀/(2π × 100 Hz)², or 0.59 mm. That is comparable with rail clearances, which is one reason rail-style dispensers rattle.

**Fatigue exposure.** One minute at 100 Hz is 6000 cycles of the first mode per axis. Fatigue is the failure mode random vibration screens for in solder joints, wire terminations and brittle components; the full-level minute and the run-up together are the workmanship screen that the GEVS envelope adds to the launcher MPE [NASA-PT-TE-1413].

---

## 9.6 Quasi-static loads and shock

**Quasi-static loads.** EOSAT-1's design limit loads are 10 g axial and 17 g lateral (EOSAT1_SERIES_BASELINE, from the SpaceX CubeSat dispenser factors). A dedicated static or centrifuge test is not planned. LSP-REQ-317.01 states that CubeSat structural qualification is adequately achieved through environmental testing only [LSP-317, §6.2.2], and GEVS Appendix B lists three routes to strength qualification: the vibration test when vibration envelopes the structural loads, analysis with no-test factors of safety for simple metallic structures, or a dedicated strength test [GEVS App. B §2.4.1.3]. For EOSAT-1 the vibration route is the natural one, given the responses of Table 9.2; S1 provides the analysis that maps measured responses to margins of safety, and the low-level signatures confirm the model frequencies that analysis rests on. If the analysis shows that quasi-static loads drive a part that vibration does not load, that part is qualified by analysis with the GEVS no-test factors (2.0 on yield and 2.6 on ultimate when qualified by analysis only) [GEVS Table 2.2-2 note 1].

**Shock.** CubeSats rarely need a shock test [CDS-14.1, §3.3.1.1]. External shocks reach EOSAT-1 from the launcher's separation events through the dispenser and from the dispenser's own door release; internal shocks come from the release of the wings and antenna and their hard stops [GEVS App. B §2.4.4]. LSP-REQ-317.01 gives a test that justifies omitting a shock test: shock testing is not required if the qualification random spectrum, converted to an equivalent shock response spectrum (SRS) as the 3σ response of an SDOF with Q = 10, exceeds the qualification shock spectrum at every frequency below 2000 Hz, and if the maximum expected shock above 2000 Hz does not exceed 0.8 × f in g [LSP-317, Table 1 note 3].

The random-equivalent SRS is 3 × Miles(f_n, Q = 10) evaluated across frequency. For the EOSAT-1 protoflight envelope it is 24 g at 100 Hz, 53 g at 500 Hz, 85 g at 1000 Hz (where the MPE plateau of 0.06 g²/Hz governs) and 60 g at 2000 Hz. The qualification random spectrum that LSP compares is MPE + 6 dB, √2 higher in grms than the protoflight envelope where MPE governs, so these values are a conservative lower bound on the comparison curve. The dispenser supplier's release-shock SRS is the input to compare; V2 owns the dispenser interface documents. If the dispenser shock exceeds this curve anywhere below 2000 Hz, the wing and antenna release tests of Chapter 12, run with accelerometers on the imager bracket and star tracker deck, become the evidence that the spacecraft tolerates its own and its dispenser's shocks (V1-X05). Problem 5 asks for the full derivation.

The LSP rule belongs to NASA launches. On EOSAT-1's rideshare the provider's own guide governs, and as read for this edition it lists a shock test as advised for containerised CubeSats, at MPE + 3 dB with two hits per axis for a protoflight unit, and does not accept standalone analysis or similarity as qualification [SPX-RPUG Table 6-2, §6.1]. EOSAT-1 adds no shock test. Its basis is therefore stated as evidence from tests, the random run and the deployment releases, compared with the provider's spectrum, and the project records the decision not to run an advised test and puts it to the provider. `[TO BE CHECKED against the launch provider's guide: the SpaceX rideshare guide, as read for this edition, is the source of this paragraph and its Table 6-2 and §6.1 are to be read in the current issue]`

*[Source: LSP-REQ-317.01 Rev B Table 1 note 3; analysis/ch09_mechanical.py section K]*

---

## 9.7 Inhibits under vibration

The CubeSat Design Specification requires that the deployment switch, actuated while the CubeSat is in its dispenser, electrically disconnects the power system from the powered functions, and that if the switch toggles from the actuated state and back, the satellite resets to its pre-launch state, including its transmission and deployable timers [CDS-14.1, §2.3.2]. LSP-REQ-317.01 requires CubeSats to stay powered off from delivery to the launcher through deployment, not to radiate RF until 45 minutes after deployment, and to carry at least three independent inhibits against inadvertent RF transmission [LSP-317, §6.2.9–6.2.11]. GEVS Appendix B states the consequence for the test, that vibration testing of the CubeSat inside the dispenser typically requires demonstration of no power-on until release, and no RF emissions, during the test [GEVS App. B §2.4.2.3, §2.4.3]. The SpaceX containerised-CubeSat test table likewise asks that the power inhibit be verified during random vibration [SPX-RPUG; V1-X02].

The test has to show that nothing turned on, and three observations together make the case.

1. **Inhibit continuity.** The deployment-switch and RBF circuits are wired through a test break-out (in the dispenser's access port or the umbilical connector, CDS-14.1 §2.3.4) to a monitor outside the shaker. The monitor records continuity at a sampling rate fast enough to catch a switch bounce of a millisecond or less, and latches any opening. A latched event during the run is an anomaly even if the spacecraft is found dead afterwards.
2. **No current.** Where the battery is installed, the battery-side current is monitored through the same break-out, if the design provides a sense line, to show that no load drew current.
3. **No RF.** A broadband RF detector or a spectrum analyser with antennas near the dispenser covers the UHF beacon band (435 to 438 MHz) and the S-band downlink (2200 MHz) (`ttc.yaml`) for the duration of the run.

After the run, the functional test reads the on-board event log and the reboot counter over the umbilical. If the CDS reset rule works, a switch bounce under vibration should have restarted the separation timer from zero, and the log must show no boot. This is a strong check because the spacecraft records its own evidence.

**EOSAT-1 specifics.** EOSAT-1 holds its 30-minute separation timer during which everything stays off (`simulation.yaml phases.separation_timer_s = 1800`); when it expires, the on-board computer and S-band receiver are powered and the UHF beacon starts at about 31 minutes, before the CDS and LSP 45-minute rule (O1 Ch. 14; V1-X16). That deviation is a configuration issue for Chapters 12 and 15, but it affects the vibration test too: a single inhibit opening for longer than 30 minutes is not a credible event on a shaker, so the vibration test cannot itself show a transmission, but the RF inhibit chain that the test verifies must be the one that will fly, three inhibits deep [LSP-317, §6.2.11].

---

## 9.8 After a failure: rework and retest

### 9.8.1 What counts as a failure

A vibration test can fail in several ways, and each needs a different response:

- **A signature shift outside the criteria** (§9.3.2). The structure has changed; the spacecraft has not necessarily lost a function.
- **A functional failure in the post-vibration test.** A unit does not respond, a sensor reads out of family, a deployment switch reads open.
- **An inhibit event during the run** (§9.7). Even if the spacecraft works afterwards, the inhibit design has not been shown.
- **Debris** found in the dispenser or on the bench after the run: a washer, a fragment of adhesive, a cable tie head. Any loose item is a nonconformance until its origin is found.
- **A test anomaly** that is not a hardware failure: an over-test because a control accelerometer came loose, an abort on a false response limit. These are handled under the anomaly process of Chapter 14 and may or may not require retest.

The rule for the test conductor is the same in all cases: stop, put the spacecraft in its safe configuration, record everything, and do not repeat the run to "see if it happens again" before the anomaly is reported and its investigation planned (Chapter 14).

### 9.8.2 Investigation for a frequency shift

Suppose the post-test lateral signature shows f₁ down by 12 %, outside the 10 % criterion (Problem 3). The investigation proceeds from the cheapest and least invasive evidence to the most:

1. Check the test: same fixture torque, same accelerometer positions and mounting, same input level and sweep rate. A loosened fixture bolt can move a peak by more than 10 %.
2. Repeat the low-level signature after re-torquing the fixture. If the shift persists, it belongs to the spacecraft or the dispenser.
3. Compare the response channels. A shift seen on R1 (imager bracket) but not on R3 (+Z deck) points to the imager mount; a shift on every channel points to the primary structure or the rail interface.
4. Remove the spacecraft from the dispenser and inspect: fastener torque stripes, adhesive fillets, harness clamps, the dispenser rails and the CubeSat rail contact surfaces.
5. Run the functional test and compare with the pre-vibration baseline (Chapter 8).

### 9.8.3 What retest the rework triggers

GEVS sets the minimum retest for hardware reworked after a complete mechanical verification programme: the reworked item gets at least a single-axis workmanship random vibration test at the GEVS Table 2.4-4 level, in the axis that best excites the reworked area, and three-axis testing to acceptance levels if the rework or disassembly is significant and acceptance levels are higher than workmanship [GEVS §2.4.2.8]. GEVS Appendix B confirms that the rework rule applies to CubeSats [GEVS App. B §2.4.2.8].

For EOSAT-1 the practical consequences are:

- A replaced fastener or re-bonded clamp, accessible without opening the stack: single-axis workmanship random on the system in its dispenser, in the axis that excites the area, plus a signature before and after.
- A unit replaced or a board reworked: unit-level workmanship random in the worst axis before reinstallation if a unit-level fixture exists; then the full system protoflight random in the affected axes, because the unit's integration (mounting, harness) has itself been disturbed.
- A structural change to correct a frequency shift (a stiffer bracket): this changes the design and the S1 model, and needs a new signature in every axis and a repeat of the protoflight random, with a launch-provider review of the change.

Each retest is followed by the functional test and, if the reworked item is in the thermal-vacuum path, by the TVAC retest rules of Chapter 10 §10.3.3. The decision and its basis go into the nonconformance report and the as-run test record (Chapter 14).

---

## Summary

| Topic | Key points |
|---|---|
| Campaign | EOSAT-1 is shaken stowed, unpowered, inside its dispenser, in three axes: signature, (sine), random, signature in each axis, bracketed by functional tests |
| Set-up | Control accelerometers averaged on the adapter at the dispenser interface; response channels on the imager bracket, propulsion module and star-tracker deck; tolerances ±3 dB ASD and ±10 % rms (GEVS §1.13); alarm and abort lines agreed at the TRR |
| Signature | 0.1 g, 5–2000 Hz, 2 oct/min (4.32 min); pass if f₁ shifts < 10 % and amplitude < 30 % (SPX-RPUG); an 8 % shift is a 15.4 % stiffness loss |
| Sine | GEVS threshold 150 Hz; S1's 100 Hz goal does not clear it, so the sine test returns to the baseline (V1-DR-12); 1.875 g lateral, 1.08 min/axis; displacement-limited below 6.06 Hz; a notch of 6.9 dB is needed if Q = 25 at 100 Hz |
| Random | 8.19 grms, 1 min/axis, run up through −12, −6, −3 dB; 3σ input 24.6 g, 6.02 kN with 25 kg moving; 1.47 mm p-p stroke |
| Responses | Miles' equation within 1 % of numerical SDOF: 7.9 grms at 100 Hz (Q 10), 13.7 grms at the 300 Hz imager bracket; random is the likely sizing load and can serve as the strength test |
| Shock | No system test; the LSP random-equivalent SRS from the random test, 24–85 g below 2000 Hz, is the comparison curve; the provider's guide lists the test as advised, so the basis is put to the provider |
| Inhibits | Continuity of switch and RBF loops latched outside the shaker, no current, no RF; the on-board log confirms no boot |
| Rework | GEVS §2.4.2.8: at least single-axis workmanship random on reworked hardware; three-axis acceptance if the rework is significant |

---

## Problems

1. **Response at 200 Hz.** Compute the response grms and 3σ peak of a 200 Hz, Q = 10 mode under the EOSAT-1 protoflight envelope using Miles' equation, and check it by numerical integration of the SDOF transmissibility. *(Answer: 11.2 grms; 34 g at 3σ; the numerical integral gives 11.20 grms.)*

2. **Sine or no sine.** S1 reports a first mode of EOSAT-1 in its dispenser at 135 Hz. (a) Does GEVS Appendix B require a sine test? (b) If the sine test is run at 1.875 g lateral and the mode lies at 135 Hz, does the sweep excite it at resonance? (c) What would you put in the test procedure? *(Answer: (a) yes, 135 Hz < 150 Hz; (b) no, the sweep stops at 100 Hz, so the response is quasi-static with transmissibility 2.19 at 100 Hz, giving 4.1 g; (c) keep the sine run for the rail-rattle concern, monitor R1–R3, no notch needed.)*

3. **A 12 % shift.** The post-random signature in the lateral axis shows f₁ down by 12 % and the peak amplitude down by 18 %. (a) Does it pass the SPX-RPUG criteria? (b) What stiffness loss or mass gain does the shift imply? (c) List the investigation steps in order and the retest each outcome would trigger. *(Answer: (a) fails on frequency; (b) 22.6 % stiffness loss or 29.1 % mass gain; (c) see §9.8.2–9.8.3.)*

4. **Force limiting.** Using an impedance argument, explain why force limiting rarely reduces the input to a CubeSat at its first mode. Estimate the ratio of the apparent mass of a 12.4 kg CubeSat at its 100 Hz resonance (Q = 10) to a launcher adapter structure of 200 kg effective mass, and say what the ratio implies. *(Answer: apparent mass at resonance is about Q × modal mass, at most 124 kg for 100 % modal mass, so the source remains stiffer and heavier than the load only if the adapter's effective mass exceeds this; with 200 kg the source is still dominant, the flight notch would be shallow, and force limiting would remove at most a few dB.)*

5. **Shock waiver.** Derive the random-equivalent SRS of LSP-REQ-317.01 note 3 (3σ response of a Q = 10 SDOF) for the EOSAT-1 qualification spectrum MPE + 6 dB and give its value at 1000 Hz. Explain why the protoflight envelope gives a lower curve where the MPE governs. *(Answer: 3 × √(π/2 × 1000 × 10 × 4 × 0.03) = 130 g at 1000 Hz; MPE + 6 dB has 4 × MPE where MPE + 3 dB has 2 ×, so the curve is √2 higher.)*

6. **Inhibit monitoring.** Design the power-inhibit monitoring for the random test of a spacecraft that is powered off in its dispenser. State the signals, the sampling and latching requirements, the pass criteria, and the post-test check on board. *(Answer: switch and RBF loop continuity sampled at ≥ 10 kHz with a hardware latch for openings ≥ 100 µs; battery current; RF detector at 435–438 MHz and 2200 MHz; pass if no latch, no current, no RF; post-test: event log shows no boot and the separation timer never started.)*

7. **Run-up.** A controller equalises at −12 dB for 30 s, steps to −6 dB for 20 s and −3 dB for 15 s, then runs 60 s at full level. Using a fatigue exponent b = 4 on the response rms (damage ∝ G_rms^b × time), compute the fraction of the total fatigue damage contributed by the run-up. *(Answer: run-up damage 30 × 0.0040 + 20 × 0.063 + 15 × 0.251 = 5.15 units against 60 at full level; share 7.9 %.)*

8. **Shaker stroke.** For the EOSAT-1 random envelope, compute the rms and 3σ peak-to-peak input displacement and compare them with the 18.6 mm zero-to-peak (37.3 mm peak-to-peak) demanded by the sine test at 5 Hz. Which test sets the stroke requirement? *(Answer: 0.245 mm rms, 1.47 mm p-p; the sine test sets the stroke, by a factor of about 25.)*

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021, §1.13, §2.2.1, Table 2.2-2, §2.4.2.8, §2.4.3, and Appendix B (D. Everett and L. Hartz, 17 May 2018) §2.4. [GEVS] https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
2. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014, §6.2 and Table 1. [LSP-317] https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf
3. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, Tables 4-2, 4-6, 6-2, 6-3 (values cited; tables not reproduced). [SPX-RPUG] https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf
4. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, 9 February 2022, §2.3, §2.4, §3. [CDS-14.1] https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf
5. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [ECSS-E-ST-10-03] https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/
6. ECSS, *Spacecraft mechanical loads analysis handbook*, ECSS-E-HB-32-26A, 19 February 2013. [ECSS-E-HB-32-26] https://ecss.nl/hbstms/ecss-e-hb-32-26a-spacecraft-mechanical-loads-analysis-handbook/
7. ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019. [ECSS-E-ST-32-10] https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/
8. NASA, *Force Limited Vibration Testing*, NASA-HDBK-7004C, 30 November 2012. [NASA-HDBK-7004] https://everyspec.com/NASA/NASA-NASA-HDBK/NASA-HDBK-7004C_46750/
9. NASA, *Preferred Reliability Practices: Random Vibration Testing*, Practice No. PT-TE-1413. [NASA-PT-TE-1413] https://extapps.ksc.nasa.gov/Reliability/Documents/Preferred_Practices/1413.pdf
10. Gordon, S. and Kern, D. L., "Benefits of Spacecraft Level Vibration Testing", Aerospace Testing Seminar, 2015, NTRS 20150020490. [GORDON-KERN-2015] https://ntrs.nasa.gov/citations/20150020490
11. Simera Sense, *TriScape100 Datasheet*, document 036760 rev. 3. [SIMERA-TS100] https://satcatalog.s3.amazonaws.com/components/770/SatCatalog_-_Simera_Sense_-_TriScape100_-_Datasheet.pdf
12. Volume S1, *Spacecraft Structures*, EOSAT-1 extensions E-07, E-12, E-13 and NUMBERS H5 (series cross-reference).
13. EOSAT-1 configuration: `sim/configs/eosat1/simulation.yaml`, `subsystems/ttc.yaml`; analysis script `analysis/ch09_mechanical.py` and `analysis/NUMBERS_ch09.md`.

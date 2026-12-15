# Chapter 3 — Model Philosophy and Test Levels

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 14 §14.2–14.3 (test types and representative levels) and Chapter 22 (derivations); ECSS-E-ST-10-02C Rev.1 §5.2.5 (model philosophy) and Table 5-1; ECSS-E-ST-10-03C Rev.1 (Testing); GSFC-STD-7000B (GEVS) §2.2 and Appendix B; the launch provider's user's guide. Chapter 2 of this book defined the verification stages used here.

Two decisions made before the first unit is ordered fix most of the cost of a test campaign. The first is the model philosophy: which physical models of the spacecraft are built, and what each is tested for. The second is the set of test levels: how hard, how long and how many times each model is shaken, cycled and soaked. This chapter teaches both. It describes the models a project can build and what risk each retires, and it shows how a launch provider's maximum predicted environment becomes a qualification, acceptance or protoflight level by applying factors whose statistical basis an engineer should be able to explain. It then reconciles three rule books, ECSS, NASA's GEVS and the launch provider's guide, that give different answers for the same CubeSat, and derives the EOSAT-1 test specification. The two worked examples are the EOSAT-1 protoflight random vibration level and the trade that selects EOSAT-1's model philosophy.

## Learning objectives

By the end of this chapter, you will be able to:

1. Choose a model philosophy (engineering, structural-thermal, qualification, protoflight and flight models, FlatSat, software validation facility) for a mission and justify it against cost, schedule and heritage
2. Derive qualification, acceptance and protoflight levels from a maximum predicted environment using ECSS-E-ST-10-03, GEVS and a launch provider's guide, and compute their grms, sweep times and margins
3. Explain the statistical basis of a maximum predicted environment (P95/50) and of the +3 dB and 1.25 factors
4. Produce an EOSAT-1 test specification with the test-level functions and check it against published benchmarks
5. Reconcile conflicting requirements from two standards and a launch provider, and record the choice

---

## 3.1 Models and what each retires

A model is a physical or software representation of the spacecraft, built to answer a question before the flight unit has to. Each model costs money and time, and each retires a specific risk. ECSS-E-ST-10-02 asks the project to define its model philosophy early, as part of the verification plan, and to justify it from the heritage of the units, the risk the project will accept and its cost and schedule [ECSS-E-ST-10-02]. The model philosophy is a risk decision. Its technical content follows from the answer to one question for each model: what failure does this model find early that would otherwise be found on the flight unit?

### 3.1.1 Development, engineering, qualification and flight models

**Development models and breadboards** test a principle: a new circuit, an algorithm on representative hardware, a mechanism concept. They are cheap, unrepresentative in form and built during Phases B and C.

**The engineering model (EM)** is functionally representative: flight-like electronics, often with commercial-grade parts, assembled so that interfaces, software and procedures can be exercised. It retires functional and interface risk. An EM is where the flight software meets the hardware for the first time, where the EGSE is debugged and where failures can be injected without risk to flight hardware.

**The structural-thermal model (STM)** is mechanically and thermally representative: flight-standard structure, mass dummies of the units, thermal surfaces and dissipations. It retires structural and thermal design risk by testing them at qualification levels before the flight unit is built, and gives data to correlate the finite-element and thermal models.

**The qualification model (QM)** is a flight-standard article, built to the flight design and processes, tested at qualification levels and durations to show that the design has margin. It is not flown. It retires design risk with the least compromise, because the flight unit never sees qualification levels.

**The flight model (FM)** is the spacecraft that flies. In a QM and FM philosophy it is tested only at acceptance levels, which are meant to reveal workmanship defects without consuming its life.

### 3.1.2 Protoflight: the CubeSat default

In a **protoflight** philosophy there is no separate QM: the flight article, the protoflight model (PFM), is tested at qualification levels for acceptance durations. The qualification levels show design margin; the short durations limit the fatigue life consumed. ECSS-E-ST-10-02 describes protoflight as a recognised approach where the design has some heritage and the risk is accepted, and GEVS Appendix B notes that a single-CubeSat project will almost always follow it and test at payload level in its dispenser [ECSS-E-ST-10-02; GEVS App. B]. The cost saving is a whole article and a whole campaign. The price is that the flight article carries its qualification history: if it fails a protoflight test, the failure is on the flight unit, and the rework and retest come out of the flight unit's life and the project's schedule.

### 3.1.3 The FlatSat and the software validation facility

A **FlatSat** is an engineering model spread on a bench: the avionics units connected by a harness on a flat board, with the power system and radios, but without the structure. It is the cheapest way to have the functional chain available throughout the project. For stack-based avionics a published alternative to a hand-made harness is a FlatSat motherboard, which gives each board its own header and puts a series resistor on every pin, so that a pin conflict between two boards limits the current and can be probed where it occurs. S6 describes the board-level interfaces that such a motherboard carries. Its typical uses are flight-software integration and regression testing, EGSE and procedure validation, safe-to-mate checks of harness designs, and fault injection that no one would perform on flight hardware.

A **software validation facility** is a software model of the spacecraft that runs the flight database and accepts the same telecommands and produces the same telemetry. EOSAT-1 has one already: the open simulator in `sim/`, which speaks CCSDS and PUS over sockets and runs the operations procedures. What it does not model still needs hardware (Chapter 1 §1.4.3 lists those gaps). Procedures and database entries can be validated on it before they touch the FlatSat or the PFM, and it stays available after launch for operations training and anomaly investigation (Chapter 7).

Figure 3.1 sets out the three model philosophies compared in this chapter.

![Figure 3.1](figures/out/fig_v1_03_1_models.png)

**Figure 3.1** — Three model philosophies as model flows. Shaded boxes are environmental test campaigns. The software validation facility (the open simulator with the flight database) supports all three.

*[Source: drawn for this book from the model definitions of ECSS-E-ST-10-02C Rev.1 §5.2.5]*

### 3.1.4 Heritage categories A–D

The model philosophy depends on what each unit brings with it. ECSS-E-ST-10-02 classifies products into four categories by heritage, and assigns each a qualification approach [ECSS-E-ST-10-02, Table 5-1]. Table 3.1 paraphrases the categories and gives EOSAT-1's assignments (V1-X01, V1-X17).

**Table 3.1** — ECSS heritage categories (paraphrased) and their EOSAT-1 members.

| Category | Description | Qualification needed | EOSAT-1 items |
|---|---|---|---|
| A | Off-the-shelf, unmodified, already qualified to a programme at least as severe as this mission's, same manufacturer and processes | Acceptance only | None |
| B | Off-the-shelf, unmodified, qualified, but for a different environment or programme | Delta qualification for the differences | Structure, body panels, wings, battery, S-band transceiver, UHF beacon, AOCS suite |
| C | Off-the-shelf with design modifications | Delta or full qualification, depending on the change | OBC with project software, imager with custom optics, focal-plane cooler, propulsion module |
| D | Newly designed | Full qualification | None at unit level (project-built harness and brackets are qualified with the structure) |

*[Source: ECSS-E-ST-10-02C Rev.1 Table 5-1 (paraphrased); EOSAT1_EXTENSIONS V1-X01; analysis/EXTENSIONS_ch01.md V1-X17]*

No EOSAT-1 unit is category A, so every unit needs some delta qualification. A protoflight system campaign provides it for the category B units, at levels that envelop the launch environment with margin. The category C units carry more risk, and the model philosophy has to say where it is retired.

### 3.1.5 The EOSAT-1 model philosophy trade

**Worked example 3.1 — Choosing a model philosophy for EOSAT-1.**

*Purpose.* Choose between three model philosophies for EOSAT-1 with a weighted trade, and test whether the choice depends on the weights.

*Inputs.* Three options: **PFM only**; **EM (FlatSat) + PFM**, the series baseline [EOSAT1-BASELINE]; and **QM + FM**. Five criteria with weights that sum to 1: cost (0.25), schedule (0.20), risk retired before the flight unit is integrated (0.25), flight-unit life consumed by test (0.10), and software and procedure validation (0.20). Scores from 1 (poor) to 5 (good) are the author's assessments, stated here as assumptions so that a reader can change them.

**Table 3.2** — Model philosophy trade for EOSAT-1. Scores 1–5, higher is better.

| Criterion | Weight | PFM only | EM (FlatSat) + PFM | QM + FM |
|---|---|---|---|---|
| Cost | 0.25 | 5 | 4 | 2 |
| Schedule | 0.20 | 4 | 4 | 2 |
| Risk retired before flight-unit integration | 0.25 | 1 | 4 | 5 |
| Flight-unit life consumed by test | 0.10 | 3 | 3 | 5 |
| Software and procedure validation | 0.20 | 2 | 5 | 4 |
| **Weighted score** | 1.00 | **3.00** | **4.10** | **3.45** |

*[Source: analysis/ch03_test_levels.py part F; scores are stated assumptions]*

The reasoning behind the scores is short. A FlatSat costs a set of engineering units and a bench, much less than a second flight-standard spacecraft, and runs in parallel with the flight build, so its schedule cost is small; QM + FM doubles the flight-standard build and adds a campaign. PFM only retires almost no risk before the flight unit is integrated, because there is nowhere else to load the software or inject a fault; the FlatSat retires most functional and interface risk, and a QM retires environmental design risk as well. The flight unit's life is consumed equally in the two protoflight options and least in QM + FM. Software and procedure validation is best with a FlatSat, which is available for months; a QM is available for a shorter period and is busy with its own campaign.

*Method.* Weighted sum, then two sensitivity tests: each weight multiplied in turn by 0.5, 1.5 and 2 (the others renormalised), and 10 000 sets of random weights drawn uniformly over the simplex (a flat Dirichlet distribution, seed 20261201).

*Result.* EM (FlatSat) + PFM scores 4.10, against 3.45 for QM + FM and 3.00 for PFM only. No single change of a weight by a factor of 0.5, 1.5 or 2 changes the winner. Over the random weight sets, EM + PFM wins 6 685 times in 10 000 (67 %), QM + FM 2 735 times (27 %) and PFM only 580 times (6 %). PFM only becomes the preferred option only when cost carries 64 % of the total weight, with the other criteria in their original proportions.

*Sanity check.* The ranking agrees with GEVS Appendix B's advice that a single CubeSat will follow a protoflight approach [GEVS App. B], and with the observation of §3.1.4 that EOSAT-1 has no category A units but four category C units whose functional risk a FlatSat addresses. QM + FM wins in about a quarter of the random weightings, those that put heavy weight on risk retirement and flight-unit life; that is the region of high-value or multi-satellite missions, where Problem 6 asks the reader to look.

The EOSAT-1 model philosophy is therefore the one of V1-X01: an electrical FlatSat of the avionics, an optional structural-thermal mass dummy for fit checks and fixture qualification, the PFM, and the simulator as software validation facility. The open question of whether the author wants a QM + FM case taught on EOSAT-1 as well (PLAN.md Q1) is answered by this trade for the baseline, and left to the problems for the alternative.

---

## 3.2 From environment to test level

A test level is a launch environment with a margin added, applied for a set duration. The chain from environment to level has three steps: the launch provider predicts the environment; a standard adds a margin that depends on the stage (qualification, acceptance, protoflight); and the project checks that the result is at least the workmanship minimum. Each step has a reason, and an AIT engineer will be asked for it.

### 3.2.1 Maximum predicted environment and its statistics

The **maximum predicted environment** (MPE), or limit level, is the launch provider's statement of the environment its payloads see. For random vibration it is an acceleration spectral density (ASD) in g²/Hz over 20–2000 Hz, specified at the payload interface (for a CubeSat, at the dispenser interface or inside the dispenser).

An MPE is a statistical statement. NASA-HDBK-7005 defines it as the level that will not be exceeded on a stated fraction of flights, estimated with a stated confidence, and the usual choice is **P95/50**: the level not exceeded on 95 % of flights, estimated with 50 % confidence [NASA-HDBK-7005]. The SpaceX rideshare MPE is given on that basis [SPX-RPUG].

The calculation works on logarithms, because flight vibration data are close to log-normally distributed. Given $n$ measured ASD values $x_i$ at one frequency, let $y_i = \log_{10} x_i$ with sample mean $\bar{y}$ and sample standard deviation $s$. The P95/50 level is

$$x_{95/50} = 10^{\,\bar{y} + k\,s}$$

where $k$ is the one-sided normal tolerance factor for 95 % coverage at 50 % confidence. It is computed from the non-central $t$ distribution with $n-1$ degrees of freedom and non-centrality $z_{0.95}\sqrt{n}$:

$$k = \frac{t^{-1}_{n-1,\;z_{0.95}\sqrt{n}}(0.50)}{\sqrt{n}}$$

with $z_{0.95} = 1.645$. As $n$ grows, $k$ tends to $z_{0.95}$; for small samples it is larger, to account for the uncertainty in $\bar{y}$ and $s$.

**Example.** Three flights give ASD values at one frequency of 0.010, 0.014 and 0.018 g²/Hz (synthetic values for illustration). Then $\bar{y} = -1.8662$, $s = 0.1281$ and, for $n = 3$, $k = 1.938$. The P95/50 level is 0.0241 g²/Hz, against a geometric mean of 0.0136 g²/Hz and a largest observation of 0.018 g²/Hz: the MPE is 1.34 times the highest flight measured. Using $k = z_{0.95}$, as if the sample were large, would give 0.0221 g²/Hz, and asking for 90 % confidence instead of 50 % ($k = 5.311$) would give 0.0652 g²/Hz. With large samples $k$ converges to 1.645, which the script checks with $n = 10\,000$.

*[Source: NASA-HDBK-7005 (statistical basis); analysis/ch03_test_levels.py part B]*

The definition has two consequences. An MPE already contains a statistical allowance above the measured flights, so it is not a typical flight; and with 50 % confidence there is an even chance that the true 95th percentile is higher than the stated MPE. The qualification margin covers that and more.

### 3.2.2 Qualification and acceptance margins

For random vibration, GEVS sets the **acceptance** level at the MPE (with a floor at the workmanship level) and the **qualification** level at acceptance plus 3 dB [GEVS Table 2.2-2]. For sine vibration and static loads the qualification factor is 1.25 on the limit level; ECSS-E-ST-32-10 gives the same qualification test factor, $K_Q = 1.25$, with an acceptance factor $K_A = 1.0$ for satellites [ECSS-E-ST-32-10]. For thermal tests GEVS widens the predicted range by 10 °C at each end for qualification and protoflight, and 5 °C for acceptance; ECSS-E-ST-10-03 and ECSS-E-ST-31 reach a similar result by adding a 5 K acceptance margin to the predicted range and a further 5 K qualification margin [ECSS-E-ST-10-03; ECSS-E-ST-31].

The +3 dB margin on a random PSD is a factor of 2 on the ASD at every frequency:

$$10\log_{10}\frac{\mathrm{ASD}_Q}{\mathrm{ASD}_A} = 3\ \mathrm{dB} \;\Rightarrow\; \frac{\mathrm{ASD}_Q}{\mathrm{ASD}_A} = 10^{0.3} = 1.995 \approx 2$$

Since the root-mean-square acceleration is the square root of the integral of the ASD,

$$g_{\mathrm{rms}} = \sqrt{\int_{f_1}^{f_2} \mathrm{ASD}(f)\,df}$$

doubling the ASD multiplies $g_{\mathrm{rms}}$ by $\sqrt{2} = 1.4142$. The GEVS generalised component levels show it: the qualification profile integrates to 14.12 grms and the acceptance profile to 9.99 grms, a ratio of 1.4142 (Table 3.3). The exact factor $10^{3/20} = 1.4125$ differs from $\sqrt{2}$ in the fourth figure; standards treat +3 dB as exactly a factor of 2 on the ASD.

The margins cover three things: the uncertainty in the MPE itself, discussed above; variation between nominally identical flight units, which a qualification test on one article must cover for the others; and the uncertainty in how the test reproduces the flight environment (fixture dynamics, control tolerances, boundary conditions). The structural factors of safety of ECSS-E-ST-32-10 and NASA-STD-5001 are a separate matter, applied to strength in the design analysis [ECSS-E-ST-32-10; NASA-STD-5001].

### 3.2.3 Protoflight levels and durations

A protoflight test uses qualification levels with acceptance durations, so that the flight article demonstrates margin without spending the life a full qualification would take [GEVS Table 2.2-2]. For random vibration GEVS sets one minute per axis for protoflight and acceptance and two minutes for qualification; for sine, a sweep rate of 4 octaves per minute for protoflight and acceptance and 2 for qualification. A 5–100 Hz sweep covers $\log_2(100/5) = 4.322$ octaves, so it takes 1.08 min at 4 octaves per minute and 2.16 min at 2.

The duration rule has a fatigue argument behind it. For a structure whose fatigue damage under random loading scales as $t\,G^b$, with $t$ the duration, $G$ the rms level and $b$ the exponent of its stress-life curve, one minute at +3 dB does the same damage as $2^{b/2}$ minutes at the MPE: 4 min for $b = 4$, 8 min for $b = 6$ and 16 min for $b = 8$. The exponent depends on the material and the joint, and the values here are illustrative, but the conclusion holds across the range: a protoflight minute at qualification level is a hard test, and a qualification duration on the flight unit would consume a large share of its life.

### 3.2.4 Workmanship minimums

The margins above protect against an underestimated environment. A second purpose of vibration testing is to find workmanship defects, cracked solder joints, loose fasteners, chafed wires, and a level that is low enough to be safe for a benign launch may be too low to find them. GEVS therefore sets a minimum workmanship random level for components, which integrates to 6.79 grms [GEVS Table 2.4-4], and asks that a CubeSat's protoflight level be the envelope of the limit level plus 3 dB and that minimum, because a CubeSat usually has no lower level of assembly at which its electronics would otherwise be screened [GEVS App. B §2.4.2.3].

*[Source: GSFC-STD-7000B Table 2.2-2, Table 2.4-3, Table 2.4-4, App. B; ECSS-E-ST-32-10 Table 4-2; analysis/ch03_test_levels.py]*

---

## 3.3 Three rule books for one spacecraft: ECSS-E-ST-10-03, GEVS, the launch provider

A CubeSat on a commercial rideshare meets at least three sets of test requirements, and they do not agree.

**ECSS-E-ST-10-03** defines qualification, acceptance and protoflight test baselines for equipment and for space segment elements, with margins and durations, and the general test sequence [ECSS-E-ST-10-03]. It is the reference for a European agency or contractor programme, and is tailored for small missions in the ECSS handbook ECSS-E-HB-10-03.

**GEVS (GSFC-STD-7000B)** gives NASA Goddard's environmental verification requirements, with Appendix B tailoring them for CubeSats: test at payload level in the dispenser, envelope the workmanship level, base thermal dwell on stabilisation instead of a fixed 24 hours, and accept a reduced EMC programme [GEVS App. B].

**The launch provider** sets what it requires for flight on its vehicle. Two providers' rules are relevant to EOSAT-1. The SpaceX Rideshare Payload User's Guide gives the MPE (5.57 grms, P95/50) and a containerised-CubeSat test table that sets the protoflight random level at the MPE for one minute per axis and requires the power inhibits to be verified during random vibration [SPX-RPUG Tables 4-6, 6-2]. NASA's LSP-REQ-317.01, written for CubeSats on NASA launches, specifies protoflight random vibration at MPE + 3 dB for two minutes per axis [LSP-317 Table 1].

One further standard is written for small spacecraft specifically. ISO 19683, *Space systems — Design qualification and acceptance tests of small spacecraft and units*, appeared in a second edition in 2026; its public preview shows a new clause on system and unit tests for constellations [ISO-19683]. Its body is sold by ISO and was not read for this edition, so no level in this book comes from it; a project whose customer or provider invokes it has to obtain it.

Table 3.3 computes the random levels each rule implies for EOSAT-1, with the published benchmarks the computation reproduces.

**Table 3.3** — Random vibration levels and benchmarks, 20–2000 Hz.

| Profile | Source | Computed (grms) | Published (grms) | Duration per axis |
|---|---|---|---|---|
| GEVS component minimum workmanship | GEVS Table 2.4-4 | 6.79 | 6.8 | 1 min (acceptance) |
| GEVS generalised component qualification (≤ 22.7 kg) | GEVS Table 2.4-3 | 14.12 | 14.1 | 2 min |
| GEVS generalised component acceptance | GEVS Table 2.4-3 | 9.99 | 10.0 | 1 min |
| SpaceX rideshare MPE (P95/50) | SPX-RPUG Table 4-6 | 5.57 | 5.57 | 1 min at MPE (SpaceX protoflight) |
| MPE + 3 dB | LSP-317 rule on SpaceX MPE | 7.87 | — | 2 min (LSP-317) |
| D1 teaching protoflight level (workmanship + 3 dB) | D1 §14.3.3 | 9.60 | 9.6 | 1 min |
| **EOSAT-1 protoflight: envelope of MPE + 3 dB and workmanship** | GEVS App. B rule | **8.19** | — | **1 min** |

*[Source: GSFC-STD-7000B; SPX-RPUG v11; LSP-317; D1 Ch. 14; analysis/ch03_test_levels.py part A]*

The rules disagree in level and duration. SpaceX's protoflight level, 5.57 grms for one minute, is the least severe. LSP-317's 7.87 grms for two minutes adds the qualification margin and doubles the time. GEVS Appendix B gives 8.19 grms for one minute, the envelope that adds both the margin and the workmanship floor. D1 teaches 9.60 grms as a representative protoflight level for courses that have no launch vehicle; it is workmanship plus 3 dB, a different construction, and 1.38 dB (in grms) above EOSAT-1's launcher-derived level. D1's value answers a question asked before a launcher was chosen, and V1 records the difference without changing D1.

Reconciling the rules follows a simple procedure that is worth recording as a decision in the verification plan.

1. **Meet every mandatory requirement.** The launch provider's requirements are mandatory for flight on its vehicle; the standard the project has adopted is mandatory by the project's own choice. EOSAT-1 must at least meet SpaceX's table.
2. **Take the most severe level where they conflict in severity**, unless it over-tests a unit beyond its qualification. Here the GEVS envelope (8.19 grms) envelops the SpaceX MPE everywhere and envelops MPE + 3 dB everywhere.
3. **Take the duration that goes with the chosen level.** The envelope is a protoflight level and GEVS pairs it with one minute per axis. LSP-317's two minutes belongs to its own construction for NASA launches and is not adopted, because EOSAT-1 is not a NASA-manifested payload; if it were, the comparison of §3.2.3 shows that one minute at 8.19 grms does 58 % to 68 % of the damage of two minutes at 7.87 grms (for $b$ = 4 to 8), and the LSP duration would govern.
4. **Record the reasoning and the alternative**, so that if V2 changes the launch provider the test-level script is rerun with the new MPE and the decision is retaken (V1-X02, V1-X03).

---

## 3.4 EOSAT-1 test specification

### 3.4.1 Random vibration

**Worked example 3.2 — The EOSAT-1 protoflight random vibration level.**

*Purpose.* Derive the random vibration level for the EOSAT-1 PFM test in its dispenser, check it against published benchmarks, and give the break-point table that a test facility needs.

*Inputs.* The SpaceX rideshare MPE (Table 4-6: 0.01 g²/Hz at 20 Hz, 0.015 at 50 and 700 Hz, 0.03 at 800 and 925 Hz, 0.00644 at 2000 Hz; 5.57 grms) [SPX-RPUG]; the GEVS component minimum workmanship level (Table 2.4-4: 0.01 g²/Hz at 20 Hz rising at +3 dB/octave to 0.04 at 80 Hz, flat to 500 Hz, falling at −3 dB/octave to 2000 Hz) [GEVS]; the GEVS Appendix B rule that a CubeSat protoflight level is the envelope of limit + 3 dB and workmanship.

*Method.* Between break points an ASD is a straight line on log-log axes, $\mathrm{ASD}(f) = P_1 (f/f_1)^n$ with $n = \log(P_2/P_1)/\log(f_2/f_1)$; a slope in dB per octave converts to $n$ by dividing by $10\log_{10}2 = 3.0103$. Each segment integrates exactly:

$$\int_{f_1}^{f_2} P_1\left(\frac{f}{f_1}\right)^{n} df = \frac{P_1 f_1}{n+1}\left[\left(\frac{f_2}{f_1}\right)^{n+1} - 1\right], \qquad n \neq -1$$

and $P_1 f_1 \ln(f_2/f_1)$ for $n = -1$. The envelope is formed on a dense logarithmic grid (200 001 points) as the larger of twice the MPE and the workmanship ASD, and integrated numerically. The break points of the envelope are those of the two parents plus the frequencies where they cross.

*Result.* The envelope integrates to **8.19 grms** [EXTENSION V1-X03]. Workmanship governs between **59.9 Hz and 667 Hz**, where its 0.04 g²/Hz plateau exceeds twice the MPE's 0.015 g²/Hz; the MPE + 3 dB governs below and above. The workmanship band contributes 35 % of the envelope's mean-square acceleration. Table 3.4 gives the break points for the test specification.

**Table 3.4** — EOSAT-1 protoflight random vibration specification: break points of the envelope, each axis, 1 min per axis.

| Frequency (Hz) | ASD (g²/Hz) | Governing parent |
|---|---|---|
| 20 | 0.0200 | MPE + 3 dB |
| 50 | 0.0300 | MPE + 3 dB |
| 59.9 | 0.0300 | crossing |
| 80 | 0.0400 | GEVS workmanship |
| 500 | 0.0400 | GEVS workmanship |
| 667 | 0.0300 | crossing |
| 700 | 0.0300 | MPE + 3 dB |
| 800 | 0.0600 | MPE + 3 dB |
| 925 | 0.0600 | MPE + 3 dB |
| 2000 | 0.0129 | MPE + 3 dB |
| **Overall** | **8.19 grms** | |

*[Source: SPX-RPUG v11 Table 4-6; GEVS Table 2.4-4 and App. B §2.4.2.3; analysis/ch03_test_levels.py part A]*

*Checks.* (1) The method reproduces the published overall levels of every benchmark in Table 3.3 to the stated precision. (2) The envelope lies between its larger parent (7.87 grms) and the root-sum-square of the two parents (10.40 grms), as an envelope of two non-negative spectra must. (3) Integrating the ten-point break-point table of Table 3.4 in closed form gives 8.189 grms, equal to the numerical integral of the dense envelope. (4) The 3σ input acceleration is 24.6 g, which sizes the shaker in Chapter 4.

Figure 3.2 draws the profiles.

![Figure 3.2](figures/out/fig_v1_03_2_random_psd.png)

**Figure 3.2** — Random vibration spectra on log-log axes: SpaceX rideshare MPE, MPE + 3 dB, GEVS workmanship, GEVS generalised qualification, and the EOSAT-1 protoflight envelope. The shaded band is where workmanship governs.

*[Source: SPX-RPUG v11 Table 4-6; GEVS Tables 2.4-3 and 2.4-4; figures/scripts/fig_v1_03_2_random_psd.py]*

The specification is completed by the test conditions, which Chapter 9 develops: spacecraft in the flight dispenser or a flight-identical test pod; control on the fixture at the pod interface with the usual tolerance bands; low-level signature sweeps before and after each axis; and the power inhibits monitored during the run, as the SpaceX table requires [SPX-RPUG].

### 3.4.2 Sine and quasi-static

The SpaceX guide gives a sine MPE of 1.4 g axial and 1.5 g lateral over 5–100 Hz [SPX-RPUG Table 4-2]. GEVS Appendix B §2.4.3 asks for a sine test only if the first mode of the payload in its dispenser is below 1.5 times the upper frequency of the launch vehicle's sine environment, here 150 Hz. The first mode belongs to S1, *Spacecraft Structures*, and is not yet defined; EOSAT-1's plan is therefore conditional (V1-X04). If S1 reports a first mode above 150 Hz, no full-level sine test is run, and a low-level sine signature sweep (0.1 g) is used before and after random vibration to detect damage. If the first mode is lower, the protoflight sine test is:

- level 1.25 × MPE: 1.875 g lateral and 1.750 g axial;
- sweep 5–100 Hz at 4 octaves per minute, 1.08 min per axis;
- displacement: holding 1.875 g at 5 Hz needs $d = a/(2\pi f)^2 = 18.6$ mm zero-to-peak (17.4 mm axial), beyond a typical 25.4 mm peak-to-peak shaker stroke. Below the crossover frequency $f_c = \sqrt{a/d}/(2\pi) = 6.06$ Hz for a 12.7 mm zero-to-peak stroke (5.85 Hz axial), the profile is displacement-limited, and the provider must accept the reduced input between 5 and 6.06 Hz or the test must move to a long-stroke shaker (Chapter 4).

The quasi-static design loads of the series baseline are 10 g axial and 17 g lateral [EOSAT1-BASELINE]. On the 12.378 kg spacecraft they are 1.21 kN and 2.06 kN; with the 1.25 qualification factor, 12.5 g and 21.25 g, or 1.52 kN and 2.58 kN. They are verified by S1's analysis with positive margins, the analysis model being validated by the signature sweeps and the measured responses of the random test (requirements R21 and R22 of Chapter 2).

### 3.4.3 Thermal vacuum and cycling

The thermal test temperatures start from the predicted range of each unit. Until S2, *Spacecraft Thermal Control*, publishes its correlated analysis, EOSAT-1 uses the ranges from the simulator's thermal network: battery +5 to +22 °C and on-board computer −12.6 to +33 °C (V1-X06; NUMBERS H3).

ECSS-E-ST-31 defines a ladder of temperature ranges, each built on the one below (Figure 3.3) [ECSS-E-ST-31]. The **calculated** range is the thermal model's output. The **predicted** range adds the model uncertainty, which ECSS-E-ST-31 expects to be at least 10 K before the model is correlated with a thermal balance test. The **design** range is the range the unit is specified to; it must contain the predicted range. The **acceptance** range adds an acceptance margin, and the **qualification** range a further qualification margin. GEVS applies ±10 °C to the predicted range for protoflight and qualification and ±5 °C for acceptance [GEVS Table 2.2-2]. With design equal to predicted and 5 K for each ECSS margin, the two routes give the same plateaus only if the predicted range already contains the model uncertainty; GEVS states that at system level the margined predictions include a 5 °C uncertainty allowance [GEVS Table 2.6-1 note 5], and ECSS-E-ST-31 asks for at least 10 K before correlation. This section takes the first pass of V1-X06, ±10 °C on the simulator ranges, so that the ladder can be seen; finding V1-DR-04 below and Chapter 10 add the allowance.

**Table 3.5** — EOSAT-1 protoflight thermal-vacuum temperatures for the two governing units.

| Unit | Predicted (°C) | Acceptance ± 5 (°C) | Protoflight ± 10 (°C) | Rating (°C) | Margin to rating, cold / hot (K) | MCS red limits (°C) | Margin to red, cold / hot (K) |
|---|---|---|---|---|---|---|---|
| Battery (BPX) | +5.0 to +22.0 | 0.0 to +27.0 | **−5.0 to +32.0** | 0 to +45 (charge) | −5.0 / +13.0 | 0 to +45 | −5.0 / +13.0 |
| On-board computer | −12.6 to +33.0 | −17.6 to +38.0 | **−22.6 to +43.0** | −25 to +65 | +2.4 / +22.0 | −20 to +70 | −2.6 / +27.0 |

*[Source: predicted ranges V1-X06; GS-BPX; mcs/limits.yaml; OBC allowable range from S2 X1; analysis/ch03_test_levels.py part E]*

![Figure 3.3](figures/out/fig_v1_03_3_temp_ladder.png)

**Figure 3.3** — Temperature ranges for the EOSAT-1 battery and on-board computer: predicted, acceptance, protoflight, mission-control red limits and unit ratings. The dotted line marks the protoflight cold plateau.

*[Source: definitions after ECSS-E-ST-31C §3.2, drawn afresh; values from Table 3.5]*

Table 3.5 shows two findings that shape the test procedure. The battery's cold plateau, −5 °C, is 5 K below the BPX's 0 °C minimum charge temperature [GS-BPX], so the battery cannot be charged at the cold plateau: it soaks on discharge or non-operating, and the procedure must disable charging before the chamber goes cold. The computer's cold plateau, −22.6 °C, is 2.6 K below its mission-control red-low limit of −20 °C, so the EGSE will raise red alarms on an expected condition unless a test-mode limit set is used (V1-X15, Chapter 7).

A third finding concerns the input to the whole table.

> **V1-DR-04 — Status of the predicted temperature ranges.** The simulator ranges are labelled "predicted" in V1-X06, which places them above the model-uncertainty step of the ECSS ladder. They come from an uncorrelated 16-node network. If they are treated as *calculated*, the predicted range gains at least 10 K at each end (ECSS-E-ST-31) and the protoflight range becomes −15 to +42 °C for the battery and −32.6 to +53.0 °C for the computer. The computer's cold plateau would then be 7.6 K below its −25 °C rating. *Options:* (a) S2 publishes ranges with a stated uncertainty, and V1 sets the plateaus from them (preferred); (b) run the thermal balance cases at the start of the single chamber run (Chapter 10), correlate the model, and set the cycling plateaus from the correlated ranges before cycling starts; (c) keep the current plateaus and accept that the cold margin to the computer's rating rests on an uncorrelated model. *V1 position:* (b) as the plan, (a) as soon as S2 delivers. Chapter 10 completes the analysis and adopts ±15 °C capped at the unit allowable ranges, which gives the computer −25.0 to +48.0 °C; those are the plateaus used in Chapters 7, 13 and 14.

The number of cycles and the chamber time complete the specification. GEVS Table 2.6-1 prefers four thermal-vacuum cycles at system level, with a goal of twelve cycles accumulated across all levels of assembly for workmanship screening [GEVS Table 2.6-1]; EOSAT-1's category B units bring their unit-level cycles from their suppliers' acceptance tests, which the incoming-inspection review checks. With the computer governing both plateaus, the span is 65.6 K; at 1 °C/min with a 2 h dwell and a 3 h functional test at each plateau, a linear first estimate gives 12.19 h per cycle and 104.7 h, or 4.4 days, for four cycles with pump-down, bake-out, set-up and thermal balance (NUMBERS H4). The estimate ignores the lag of the spacecraft behind the chamber. Chapter 10 integrates the thermal network through a cycle, finds 21.7 h, and sets the campaign at 143 h (5.9 days) of chamber time, the figure the rest of the book uses.

### 3.4.4 What is not tested and why

A test specification is complete only when it says what is not tested. EOSAT-1's omissions, each with its reason and its alternative evidence, are:

- **Shock.** No system shock test is planned (V1-X05). The basis rests on the random vibration test: the random spectrum the spacecraft is tested to, converted to a shock response spectrum, is compared with the provider's shock spectrum, which is the route LSP-317 gives for omitting the test, and the CubeSat Design Specification notes that shock testing is typically not required for CubeSats [CDS-14.1; LSP-317]. Deployment shocks are observed during the deployment tests. The decision not to run the test, with this basis, is put to the launch provider. `[TO BE CHECKED against the launch provider's guide: the SpaceX rideshare guide, as read for this edition, lists a shock test as advised for containerised CubeSats (Table 6-2) and does not accept standalone analysis or similarity as qualification (§6.1)]`
- **Full-level sine.** Conditional on the first mode (§3.4.2).
- **Acoustic.** Not run. The provider specifies the CubeSat environment as random vibration at the dispenser, and its containerised-CubeSat test table asks for random vibration with the inhibits monitored [SPX-RPUG Table 6-2].
- **Full EMC programme.** Replaced by card-level measurements and system self-compatibility tests (V1-X10, Chapter 11), as GEVS Appendix B allows for CubeSats.
- **Qualification durations.** Not applied to the flight unit; the protoflight durations of §3.2.3 are used.

Each omission is a line in the verification plan and in the list of what was not tested that goes to operations (Chapter 1 §1.1.3).

---

## 3.5 The test-level tool

The calculations of this chapter are repeated by every volume that touches environmental testing. S1 needs the random levels and Miles' equation; S2 needs the temperature margins and cycle times; V2 needs the levels to compare launch providers. The C2O tool map assigns them to a shared tool, `tools/testlevels/` (T5), owned by this volume, so that the three volumes cannot use different numbers for the same environment [TOOL_MAP; TOOLS.md B1]. The tool is not built yet. The functions in `analysis/ch03_test_levels.py` (exact log-log integration of a break-point ASD, envelopes on a dense grid, dB operations, sine sweep time and crossover, thermal margins and cycle duration, the tolerance factor for P95/50) are its prototype, and the worked examples of this chapter use them.

A test-level tool earns trust only through benchmarks. Table 3.6 lists those the prototype passes; Appendix A will carry the full validation report once the tool is built.

**Table 3.6** — Benchmarks reproduced by the test-level functions.

| Case | Published | Computed | Source |
|---|---|---|---|
| GEVS workmanship overall | 6.8 grms | 6.79 grms | GEVS Table 2.4-4 |
| GEVS generalised qualification overall | 14.1 grms | 14.12 grms | GEVS Table 2.4-3 |
| GEVS generalised acceptance overall | 10.0 grms | 9.99 grms | GEVS Table 2.4-3 |
| SpaceX rideshare MPE overall | 5.57 grms | 5.57 grms | SPX-RPUG Table 4-6 |
| D1 protoflight teaching level | 9.6 grms | 9.60 grms | D1 §14.3.3 |
| D1 sine crossover, 1.25 g and 12.5 mm | 4.98 Hz | 4.98 Hz | D1 §14.3.2 |
| P95/50 tolerance factor, large sample | 1.645 | 1.645 | normal distribution limit |

*[Source: analysis/ch03_test_levels.py; analysis/00_baseline_check.py H1, H2]*

The tool's input files will follow the pattern the tool map sets: a launch-environment file (MPE break points, sine MPE, quasi-static factors, with source and date), a standard file (factors, durations, cycles), a unit list with predicted ranges and ratings, and the test article (mass, first mode, damping). Changing the launch provider will then be a change of one input file and a rerun.

---

## Summary

| Topic | Key points |
|---|---|
| Models | EM and FlatSat retire functional and interface risk; STM retires structural and thermal design risk; QM retires environmental design risk without stressing the flight unit; protoflight tests the flight unit at qualification levels for acceptance durations |
| Heritage | ECSS categories A–D set the delta qualification; EOSAT-1 has no category A unit, seven category B and four category C items |
| EOSAT-1 philosophy | EM (FlatSat) + PFM scores 4.10 against 3.45 (QM + FM) and 3.00 (PFM only); unchanged by any single weight change; wins 67 % of random weightings |
| MPE statistics | P95/50: 95 % of flights, 50 % confidence, log-normal; $k$ = 1.938 for three flights, 1.645 in the limit |
| Margins | Random +3 dB = ASD × 2 = grms × √2; sine and static × 1.25; thermal ± 10 °C protoflight (GEVS) or 5 + 5 K (ECSS) |
| Durations | Protoflight random 1 min/axis; sine 4 oct/min (1.08 min for 5–100 Hz); 1 min at +3 dB equals 4–16 min at MPE for $b$ = 4–8 |
| Rule books | SpaceX 5.57 grms 1 min; LSP-317 7.87 grms 2 min; GEVS App. B envelope 8.19 grms 1 min (adopted); D1 9.60 grms teaching value |
| EOSAT-1 random | 8.19 grms, workmanship governs 59.9–667 Hz, ten break points, 3σ input 24.6 g |
| Sine and static | Sine only if first mode < 150 Hz; 1.875 g lateral, displacement-limited below 6.06 Hz; quasi-static 10/17 g, ×1.25 for qualification, by analysis |
| TVAC | Battery −5 to +32 °C (no charging at cold), OBC −22.6 to +43 °C on the first pass; V1-DR-04 and Chapter 10 move the OBC to −25.0 to +48.0 °C; four cycles, 143 h of chamber time (Chapter 10) |
| Tool | `tools/testlevels/` prototype passes seven benchmarks |

---

## Problems

1. **GEVS acceptance by hand.** Compute the overall level of the GEVS generalised acceptance profile (0.08 g²/Hz from 50 to 800 Hz, +6 dB/octave from 20 Hz, −6 dB/octave to 2000 Hz) by integrating each segment in closed form, and check your result against the published 10.0 grms.

2. **What P95/50 means.** A provider gives an MPE at P95/50 from three flights. Explain in words what P95/50 means, what it does not guarantee, and what the +3 dB qualification margin covers in addition. Using the three synthetic values of §3.2.1, by what factor would the stated MPE rise if the provider used 90 % confidence instead of 50 %?

3. **A different launcher.** EOSAT-1 moves to a vehicle whose MPE is 7.0 grms, flat from 20 to 2000 Hz. Derive the new protoflight level by the GEVS Appendix B rule, state which parent governs where, and give the overall grms.

4. **+3 dB and √2.** Show that adding 3 dB to an ASD at every frequency multiplies the overall grms by √2 (to the precision with which 3 dB equals a factor of 2), and compute the exact factor for exactly 3.000 dB.

5. **Durations.** Compare the protoflight random durations of GEVS, LSP-317 and SpaceX for EOSAT-1, and use the damage relation of §3.2.3 to compute, for $b$ = 6, the ratio of damage done by each provider's protoflight test to that of the EOSAT-1 envelope test.

6. **A constellation.** A university proposes three identical 6U EOSAT-1 spacecraft. Propose a model philosophy, rerun the trade of Table 3.2 with your own scores and weights, and use the GEVS Appendix B advice on multiple CubeSats to justify the choice.

7. **Similarity for the imager.** The TriScape100 datasheet states qualification at 14.1 grms on a GSFC-STD-7000 basis. List the information missing to accept the imager on EOSAT-1 by similarity, and explain why the ratio 14.1/8.19 = 1.72 does not by itself show that the imager is enveloped.

8. **Uncorrelated ranges.** Repeat Table 3.5 treating the simulator ranges as calculated ranges (add 10 K of model uncertainty before the margins). Which plateaus now violate a unit rating, by how much, and what does the test plan do about it?

### Answers to numerical problems

1. Segment mean-squares 1.25, 60.0 and 38.5 g², total 99.75 g², overall 9.99 grms.
2. With $k$ = 5.311 instead of 1.938 the MPE rises from 0.0241 to 0.0652 g²/Hz, a factor of 2.7.
3. The flat ASD is 7.0²/1980 = 0.02475 g²/Hz; MPE + 3 dB is 0.0495 g²/Hz, above the 0.04 g²/Hz workmanship plateau everywhere, so MPE + 3 dB governs across the band: 9.90 grms.
4. Factor $10^{3/20}$ = 1.4125 for exactly 3.000 dB; √2 = 1.4142 for an ASD ratio of exactly 2.
5. For $b$ = 6: LSP-317 (7.87 grms, 2 min) does 1/0.63 = 1.6 times the envelope test's damage; SpaceX (5.57 grms, 1 min) does $(5.57/8.19)^6$ = 0.099 of it.
8. Battery −15 to +42 °C (cold 15 K below the 0 °C charge limit, hot 3 K inside the 45 °C limit); OBC −32.6 to +53.0 °C (cold 7.6 K below the −25 °C rating).

**Answer outlines for the discussion problems.**

6. With three identical spacecraft a qualification model or a first-of-three protoflight becomes attractive, where the launch provider accepts it: the first unit is tested to protoflight (or a QM to qualification) and the other two to acceptance levels and durations. Which of these a provider accepts is set by the test-approach clause of its guide (§6.1 of the SpaceX rideshare guide for EOSAT-1's launch), and that clause is read before the philosophy is chosen `[TO BE CONFIRMED against SPX-RPUG §6.1]`. Rerun the trade with higher weight on cost per unit and on schedule for units two and three; most score sets favour PFM for the first and FM acceptance for the others. GEVS Appendix B allows reduced testing of later identical CubeSats when the first has passed; cite it for the acceptance-level case.
7. Missing: the test report (spectrum, not only grms), the mounting and fixture used in the qualification, the article's configuration against the EOSAT-1 variant (whose optics differ, making it category C), the functional and optical checks after the test, and the predicted response at the imager interface on EOSAT-1. The ratio compares the qualification input with the system input; the imager sees the system input amplified by the structure's resonances, which can exceed the qualification ASD in a narrow band even though the overall ratio is 1.72.


---

## References

- [CDS-14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, 9 February 2022.
- [D1] Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), Chapter 14.
- [ECSS-E-HB-10-03] ECSS, *Space engineering — Testing guidelines*, ECSS-E-HB-10-03A, 31 May 2022.
- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [ECSS-E-ST-10-03] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/
- [ECSS-E-ST-31] ECSS, *Space engineering — Thermal control general requirements*, ECSS-E-ST-31C, 15 November 2008.
- [ECSS-E-ST-32-10] ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019.
- [EOSAT1-BASELINE] Open space book series, *EOSAT-1 series baseline*, books/kit/EOSAT1_SERIES_BASELINE.md, 1 December 2026.
- [GEVS] NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021, with Appendix B, *Environmental Verification for CubeSats*. https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
- [GS-BPX] GomSpace, *NanoPower BPX 100 Wh datasheet*, document 1076870, v1.1.0, 2025.
- [ISO-19683] ISO 19683:2026, *Space systems — Design qualification and acceptance tests of small spacecraft and units*, second edition, 2026. Public preview read; body not read.
- [LSP-317] NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014.
- [MIL-STD-1540C] US DoD, *Test Requirements for Launch, Upper-Stage, and Space Vehicles*, MIL-STD-1540C, 15 September 1994 (historical).
- [NASA-HDBK-7005] NASA, *Dynamic Environmental Criteria*, NASA-HDBK-7005, 4 December 2000.
- [NASA-STD-5001] NASA, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA-STD-5001B with Change 3.
- [NASA-STD-7001] NASA, *Payload Vibroacoustic Test Criteria*, NASA-STD-7001C, 14 July 2026.
- [NASA-STD-7002] NASA, *Payload Test Requirements*, NASA-STD-7002B with Change 1, 24 March 2023.
- [SIMERA-TS100] Simera Sense, *TriScape100 Datasheet*, document 036760, revision 3.
- [SMC-S-016] US Air Force SMC, *Test Requirements for Launch, Upper-Stage, and Space Vehicles*, SMC-S-016, 5 September 2014.
- [SPX-RPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026 (values cited; tables not reproduced).
- [TOOL_MAP] C2O, *Engineering tools: tool map*, tools/TOOL_MAP.md, 1 December 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/`. Analysis: `analysis/ch03_test_levels.py`; numbers in `analysis/NUMBERS_ch03.md`.

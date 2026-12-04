# Chapter 15 — EOSAT-1's Sustainability Case, End to End

The fourteen chapters before this one each took a piece of EOSAT-1's sustainability and worked it through: the lifetime, the rules, the plan, the burn, the passivation, the re-entry, the conjunctions, the footprint, the sky, the life cycle, the licence and the rating. A reviewer, a regulator or the team that takes over the spacecraft needs the pieces assembled into one argument that can be read from start to end and checked line by line. This chapter assembles it. It sets out what a sustainability case is, builds the trace from each requirement's source to its evidence, follows the operations that discharge the requirements at end of life, runs the end-of-life review on a realistic request to extend the mission, and closes with what a successor spacecraft should do differently and with the years after the last command, when the case is still open and almost nobody is watching.

## Learning objectives

After working through this chapter you will be able to:

1. Assemble a complete sustainability case for a small mission: requirements, design features, analyses, verification evidence, operations and reporting.
2. Trace each sustainability requirement from its source through the design and the operations card to the report that closes it.
3. Run an end-of-life review with the sustainability data and decide, with numbers, whether to extend the mission or dispose of the spacecraft.
4. Identify the weakest elements of the case and propose and quantify design changes for a successor.

## 15.1 The case as a document

A sustainability case is an argument that a mission leaves the shared environment in an acceptable state, supported by evidence. It borrows its structure from the safety case of other industries: a set of **claims** (EOSAT-1 re-enters within five years of the end of its operational life), each supported by an **argument** (the disposal burns lower the perigee to 390 km, and drag then brings the spacecraft down within 4.17 years at solar minimum) and resting on **evidence** (the lifetime analysis, its inputs and its independent check; the propellant telemetry at the end-of-life review; the GPS orbit after the burns). The structure makes the weak points visible. A claim with an argument and no evidence is an assertion; a claim whose evidence rests on an assumption is only as strong as the assumption.

For EOSAT-1 the case is not a new document so much as a way of binding together documents that already exist. The space debris mitigation plan (Chapter 5, Appendix B) holds the requirements and their verification methods. The analyses of Chapters 3 to 12 provide the evidence, each with a script and a number log. O1's cards carry the operations. The published commitments of Chapter 13 and the report structure of Chapter 14 provide the reporting. The case adds the trace that connects them and a statement, at each review, of what is closed, what is open and what rests on assumption. Figure 15.1 shows it on one page.

![Figure 15.1](figures/out/fig_l2_15_1_case.png)

**Figure 15.1** — EOSAT-1's sustainability case on one page: the sources of its requirements, the requirements (Appendix B), the design features that meet them, the analyses that verify them, the operations that discharge them and the reports that close them.

*[Source: Table 15.1 and the chapters it cites]*

The case has an owner and a life. It is first written at the mission definition review, when the disposal concept and the casualty-risk budget are chosen (Chapters 5 and 8). It is reissued at every review through the critical design review, when the analyses reach their final form, and at the flight readiness review, when the evidence of test and inspection is added. In operations it is reissued at every review that changes the mission: an extension request, a propulsion anomaly, a change in the solar-activity forecast. It is closed only when the spacecraft has re-entered and the State has been told. For EOSAT-1 that span runs from Phase 0 to 2032 or later.

## 15.2 Requirements to evidence: the trace

### 15.2.1 Worked Example 15.1: EOSAT-1's trace table

**Problem.** Build the trace from each of EOSAT-1's sustainability requirements to its source, the design feature or analysis that meets it, the verification method and evidence, the operations card that discharges it and the report that closes it, and give the status of each at launch.

**Inputs.** The compliance matrix of Chapter 4; the debris mitigation plan of Chapter 5 and Appendix B; the results of Chapters 3 to 14; O1's cards NOM-004, NOM-013, NOM-014 and EOL-001 to EOL-003; the design-review findings of this volume and of S5 (Appendix F).

**Method.** One row per requirement. Identifiers follow the measure families of Chapter 4: release (REL), disposal (DISP), passivation (PASS), re-entry (REN), collision avoidance and trackability (CA), sky and spectrum (SKY), operations and reporting (OPS) and environment (ENV). Verification methods are those of ECSS: analysis (A), review of design (R), inspection (I) and test (T). Status is *closed* when the evidence exists and meets the requirement, *closed on assumption* when it rests on a value marked as an assumption, and *open* when a finding stands against it.

**Result.** Table 15.1.

**Table 15.1** — EOSAT-1's sustainability trace at launch.

| ID | Requirement | Source | Design feature and analysis | Verification and evidence | Operations | Report | Status |
|---|---|---|---|---|---|---|---|
| REL-01 | Release no mission-related objects in normal operations | IADC2025 §5.1; ESSBSTU007 | No separable covers, caps or tethers in the configuration | R: configuration review | — | SDMR | Closed |
| DISP-01 | Residual lifetime under 5 years after end of operational life, at solar minimum | ISEDSMSE00926 D10; ESSBSTU007 5.4.2.3; FCC2274 | 34.32 m/s to 513 × 390 km; 1.46 / 4.17 years; ensemble p50 1.63 years, p90 3.49 years (Ch 3, 5, 6) | A: `00_baseline_check.py`, `ch05_lifetime_compliance.py`; quadrature and bracket checks | NOM-014 | Final report to ISED | Conditional: closed under ESA's full-cycle median; schedule-conditional p50 4.60, p90 5.41 years (L2-DR-02; S5-DR-12) |
| DISP-04 | Cumulative probability of collision with objects > 1 cm, end of life to re-entry, < 10⁻³ | ESSBSTU007 5.4.2.3 a.2 | Screening estimate 5.30 × 10⁻⁴ (mean) and 1.51 × 10⁻³ (solar minimum) for the disposal orbit (Ch 2, Ch 4); 1.30 × 10⁻⁴ and 3.71 × 10⁻⁴ from ESA's 6U curve (Ch 9) | A: screening; MASTER/DRAMA assessment recommended (Ch 5) | — | SDMR | Open (L2-DR-01) |
| DISP-02 | Probability of successful disposal ≥ 0.90 at end of life | ISEDSMSE00926 D11; IADC2025; ESSBSTU007 5.4.1.1 | Six-unit series model 0.92 at 2 years, 0.90 at 2.54 years (Ch 6, X-6) | A: reliability model | End-of-life review | SDMR | Closed on assumption (unit reliabilities assumed, D4 to supply; L2-DR-04) |
| DISP-03 | Keep ≥ 38 m/s from mid-mission; no extension into it | Derived from DISP-01 (34.32 × 1.1) | Propellant budget 64.1 against 66.9 m/s (H4); margin 2.8 m/s | A: budget; telemetry `prop.dv_remaining` (0x0B0C) | NOM-004 | Review minutes | Conditional: holds for 2 years at design-case drag; not for the 3-year design life (L2-DR-03) or a 20 % drag overrun (L2-DR-05) |
| PASS-01 | Deplete propellant; safe the propulsion | IADC2025 §5.2.1; ESSBSTU007 5.3.2.2 | Depletion burn of 6.23 m/s to a 368 km perigee; residue below 5 g (Ch 7) | A, T (interlock test) | NOM-014 Steps 6–7 | SDMR residue paragraph | Closed |
| PASS-02 | Vent or make safe the pressurant | IADC2025 §5.2.1; ESSBSTU007 5.3.2 | No vent: 9.33 bar, up to 1 306 J remain (Ch 7) | A: safe-level argument | — | Residue reported | Open (L2-DR-07; S5-DR-13) |
| PASS-03 | Deactivate the battery charging line; battery at a safe level | IADC2025 §5.2.1; ESACubeSatSDM2025 | Charge regulator off; no disconnect; 100 Wh, at the safe-level threshold (Ch 7) | A, T (regulator command) | EOL-001 Step 5 | SDMR | Closed with residue (L2-DR-08) |
| PASS-04 | Disable autonomy that could undo passivation, before any load is switched | ESSBSTU007 5.3.2; O1 §19.6 | Schedule, procedures, monitoring and two radio event-actions disabled first | R, T (simulator) | EOL-001 Steps 1–2 | Operations log | Closed |
| PASS-05 | Stop the wheels | IADC2025 §5.2.1 | 1.64 J at 1 200 rpm bias; spin-down before power-off (Ch 7) | A, T | EOL-001 Step 4 | SDMR | Closed |
| REN-01 | Casualty risk below 10⁻⁴ per re-entry | ESSBSTU004; ESSBSTU007 5.5 | Every screened part demises in the nominal case; casualty expectation 2.66 × 10⁻⁵ if heating is 0.6 times the nominal, when the four steel flywheels survive (Ch 8) | A: demise screen | — | SDMR | Closed on assumption (X-3 to X-5; L2-DR-12) |
| CA-01 | Able to manoeuvre within 2 days of injection, and of a warning, while natural decay exceeds 5 years | ESSBSTU007 5.3.3.3 h | 0.6 m/s CAM allocation; 0.1 m/s gives 25.6 km along-track in 24 h; propulsion usable only after commissioning, 2–4 weeks (Ch 9) | A, T (simulator scenario) | NOM-004, NOM-013 | — | Open for the first weeks after injection (L2-DR-09); met in routine operations |
| CA-02 | Trackable (10 cm guideline) and orbit known to 100 m | ESSBSTU007 5.3.3.5 | Largest dimension 0.366 m; GPS orbit; no retroreflector (X-7) | A, R | — | Data sheet | Closed |
| CA-03 | Registered with an SSA service; ephemeris and contact kept current | ISEDSMSE00926 D4–D5; UNLTS2019 | Screening registration; GPS ephemerides shared | I (registration record) | NOM-004; EOL-003 Step 3 | Registration record | Closed |
| CA-04 | Set a collision-probability action threshold suited to the local density | ESSBSTU007 5.3.3.3 a, b | Density of objects > 1 cm 1.73 × 10⁻⁶ km⁻³, above ESA's 10⁻⁷ km⁻³ trigger (Ch 9) | A | NOM-004 | Operations plan | Open (L2-DR-10) |
| SKY-01 | Brightness below the target (7.0 Vmag at 513 km: 6.92 by formula, ESA floor 7) | ESSBSTU007 5.6 a; DQSCRP17; ESADQS2026 | Facet model; brightest-case screen 6.78 Vmag (fails), 7.44 at the minimum night-time phase overhead, median 11.51 over a year of passes (Ch 11) | A | — | Assessment published | Conditional: passes with night-time geometry, fails the brightest-case screen |
| SKY-02 | Cease all emissions by command at end of mission, and stay silent | Radio Regulations No. 22.1 (O1 §19.4.2) | S-band PA and transmitter off, then UHF beacon; power-on state of the transmitters after a reset not defined (Ch 7) | T (simulator), I | EOL-002 | Final report | Conditional (L2-DR-06) |
| SKY-03 | Protect radio astronomy; distribute information on request | ESSBSTU007 5.6 c, d; ITU-R RA.769-2 via ESADQS2026 | Needed unwanted-emission attenuation 57.8 dB (S-band) and 63.8 dB (UHF); emission data not in the configuration (Ch 11) | A | — | — | Open (L2-DR-11) |
| OPS-01 | Notify ISED at least 6 months before decommissioning | ISED conditions of licence §19.3 | Planned in the operations schedule (Ch 13: 18 February 2028) | I | EOL-001 precondition | Notice | Closed (planned) |
| OPS-02 | Final debris-mitigation report within 60 days | ISED conditions of licence §19.3 | Report template (Appendix B, Part 2) | I | EOL-003 Step 4 | Report | Closed (planned) |
| OPS-03 | Name an owner to re-entry; removal notice and registry date | RegConv1975 Art. IV(3); ISED §15 | Owner named in close-out; yearly decay review | I | EOL-003 Step 7 | Removal notice | Closed (planned) |
| OPS-04 | Controlled re-entry within 5 years (licence condition wording) | ISED conditions of licence §15 | Not achievable: 99.0 m/s from the disposal orbit (Ch 13) | A | — | Waiver or ISED confirmation | Open (L2-DR-13) |
| ENV-01 | Publish a screening life-cycle assessment with its uncertainty | Voluntary; ESALCAHB | Screening LCA (Ch 12) | A | — | Published report | Closed (voluntary) |

*[Source: Chapters 3–14 and their scripts in `analysis/`; O1 Table 19.2 and cards; Appendix F]*

**Sanity check.** Every row of the Chapter 4 compliance matrix appears in the table (release, break-up, collision, disposal, re-entry, trackability and the dark and quiet skies assessment), every design-review finding of Appendix F that bears on a requirement appears in a status cell,, and every card of O1's end-of-life chain appears at least once in the operations column. Every requirement has a source outside the project except DISP-03, which is derived from DISP-01 and says so.

**Discussion.** Of twenty-three rows, ten are closed, three are closed on assumption or with a residue, four are conditional and six are open. The conditional rows depend on a declared method, a declared mission length or a declared geometry: DISP-01 meets five years under ESA's full-cycle median but not at the 90th percentile of Chapter 3's schedule-conditional ensemble; DISP-03 holds for two years but not for the three-year design life; SKY-01 passes with night-time viewing geometry but fails the brightest-case screen; and SKY-02 depends on the transmitters staying off after a reset. Most of the open rows share a feature: each is a design matter that operations cannot fix. The post-mission collision probability is set by the orbit and the cross-section, the tank has no vent, the propulsion is not usable in the first weeks, the emission data are missing, and the propulsion cannot target a re-entry. Only CA-04, the action threshold, is an operations decision. A trace table leaves these problems in place and puts them where a review board will see them and gives each an owner. The rows closed on assumption are almost as important. DISP-02 and REN-01 are closed only because Chapter 6 and Chapter 8 assumed unit reliabilities and materials; a reviewer who asks for the basis will find extensions X-3 to X-6, and the case is honest only if it says so.

### 15.2.2 What the trace shows about verification

The verification column is dominated by analysis. That is normal for debris mitigation, whose requirements concern events years after launch that cannot be tested on the ground. It puts weight on the quality of the analysis: on its independent checks, on its documented assumptions and, as Chapter 5 argued, on stating lifetimes as distributions with the percentile the rule asks for. Where a test is possible it is cheap and should be done. The passivation commands (PASS-03 to PASS-05) and the cessation of emissions (SKY-02) can all be exercised on the engineering model or in the simulator, and EOSAT-1's end-of-life cards were flown there (O1 §19.9). Inspection closes the reporting rows, and it is the method most often forgotten, because a notice that nobody sends fails no test.

## 15.3 Operations: from NOM-014 to EOL-003

The trace table names four cards for end of life. This section follows them in order and records, against each step, the number from this book that it depends on.

**The end-of-life review.** The decision to end the mission is taken at the end-of-life review, at least six months before decommissioning so that the notice to ISED can be sent (OPS-01). The review confirms the remaining Δv against the 38 m/s reserve, the health of the disposal chain, the disposal plan and its lifetime analysis under the current solar-activity forecast, and the readiness of the cards. Section 15.4 runs the review on an extension request.

**NOM-014, the disposal burns.** Six retrograde burns of 5.72 m/s each lower the perigee from 513 km through 492.3, 471.7, 451.2, 430.7 and 410.3 km to 390 km (Chapter 6). At end-of-blowdown thrust of 0.14 N each burn lasts up to about 500 s, longer than the 300 s default burn watchdog, so the card raises the limit before each burn; S5 records this as an observation for O1 [S5, Appendix F]. S5 also finds that the 5 mm thrust offset puts more momentum into the wheels in one 5.72 m/s burn than they can store, so the six burns cannot be flown as designed without shimming the offset or splitting each burn into many short segments [S5-DR-10]. That finding belongs to S5 and O1; for the sustainability case it means that DISP-01's operations step is not yet demonstrated. After the burns, one orbit of GPS data confirms the disposal orbit, and the rest of the propellant is burned to depletion. Chapter 7 shows that depletion adds 6.23 m/s and lowers the perigee to 368 km, which shortens the residual lifetime to 1.12 years at mean activity and 3.19 years at solar minimum. The case claims only the 390 km orbit and treats the depletion as margin. That margin matters, because Chapter 3 shows that the configuration's × 0.35 solar-minimum case is milder than the minimum of solar cycle 25 through which the disposal orbit will decay after 2028 (finding L2-DR-02).

**EOL-001, passivation.** The card disables on-board automation and the event-actions that could switch a transmitter back on, before it touches any load (PASS-04). It switches off the payload, spins down the wheels and switches off attitude control (PASS-05), and opens the battery charge path (PASS-03). After this step EOSAT-1 is uncontrolled. If it tumbles, its mean cross-section rises to 0.214 m² and its residual lifetime falls to 1.36 years at solar minimum (X-1, NUMBERS.md S1d), a change the case notes but does not credit.

**EOL-002, silence.** The S-band amplifier and transmitter go off first, verified by carrier loss and by the next beacon report, and then the UHF beacon goes off as the last command (SKY-02). The team listens at two passes and sends nothing.

**EOL-003, reporting and close-out.** The card records the decommissioning date, fits the last orbit and predicts the residual lifetime at mean activity and solar minimum with the method stated, tells the SSA service that operations have ended (CA-03), sends the final report to ISED within 60 days (OPS-02), confirms the notices to the remote-sensing authority and the registry, closes the archive, and names the owner who will follow the spacecraft to re-entry (OPS-03).

Figure 15.2 puts the sequence on one time axis with the lifetimes before and after disposal.

![Figure 15.2](figures/out/fig_l2_15_2_timeline.png)

**Figure 15.2** — EOSAT-1 from launch to re-entry: the two-year active phase, followed by the post-mission lifetime with and without disposal at mean solar activity and at solar minimum, against the five-year deadline of ISED Decision D10. Ticks mark the notice to ISED, the end of operational life and the final-report deadline.

*[Source: `analysis/ch13_obligations.json`; `analysis/ch15_extend_or_dispose.json`; NUMBERS.md H1, H3; O1 Table 19.2]*

The figure makes one point that the trace table cannot. Without disposal, EOSAT-1 meets the five-year deadline at mean activity by days and misses it by more than nine years at solar minimum; with disposal, it meets it in both cases. Everything in the end-of-life chain exists to move the spacecraft from the lower two bars to the upper two, and the chain works only if the spacecraft is alive and has its reserve when the decision is taken.

## 15.4 The end-of-life review revisited

### 15.4.1 Worked Example 15.2: extend or dispose?

**Problem.** At the end of its two-year active phase EOSAT-1 has 41 m/s of Δv left, 3 m/s above its reserve, and its payload is working well. The science team asks for one more year. Prepare the review's recommendation.

**Inputs.**

- Remaining Δv 41 m/s [ASSUMPTION: scenario]; reserve 38 m/s (prop.yaml, NOM-014); disposal Δv 34.32 m/s (H2).
- Drag make-up at 513 km: 7.56 m/s per year at the design density (F10.7 about 150), 6.66 m/s per year at mean activity, 2.33 m/s per year at solar minimum (H5 and the prop.yaml scalings).
- Probability of successful disposal from Chapter 6's six-unit model, each unit with a constant failure rate calibrated at two years: 0.92 at two years, 0.901 at 2.5 years, 0.883 at three years; the model reaches 0.90 at 2.54 years.
- Lifetimes from the baseline integrator (CIRA-72 exponential, B = 77.9 kg/m²); footprint as expected area-time product with A = 0.07 m² (Chapter 10).

**Method.** Compare three options: (D) dispose now; (E1) extend one year with drag make-up, then dispose; (E2) extend one year without drag make-up, letting the orbit decay, then dispose from the lower orbit. For each, compute the Δv left at disposal, the perigee it reaches, the residual lifetime at solar minimum, the probability of successful disposal and the expected area-time product. The script is `analysis/ch15_extend_or_dispose.py`.

**Result.** Table 15.2.

**Table 15.2** — Extend or dispose: EOSAT-1 with 41 m/s remaining at the end of year 2. Design-case drag unless stated; residual lifetimes at solar minimum.

| Option | Δv at disposal (m/s) | Perigee reached (km) | Residual lifetime (yr) | P(disposal) | Expected area-time product, solar min. (m²·yr) |
|---|---|---|---|---|---|
| D: dispose now | 41.0 (34.32 needed) | 390 (366.4 if all used) | 4.17 (3.13 if all used) | 0.92 | 0.488 |
| E1: extend with make-up | 33.44 | 393.1 | 4.33 | 0.883 | 0.594 |
| E1 at mean-activity drag | 34.34 | 389.9 | 4.17 | 0.883 | — |
| E2: extend without make-up (decays to 497.6 km) | 41.0 (30.08 needed to 390 km) | 390 (351.4 if all used) | 3.76 (2.36 if all used) | 0.883 | 0.532 |
| E3: extend half a year without make-up (to 505.8 km) | 41.0 (32.33 needed) | 390 | 3.97 | 0.901 | — |

*[Source: `analysis/ch15_extend_or_dispose.py`; Chapter 6 WE 6.5 for P(disposal)]*

**Reading the table.** Option E1 spends 7.56 m/s on drag make-up and leaves 33.44 m/s, below both the 38 m/s reserve and the 34.32 m/s the planned disposal needs. The spacecraft could still reach a 393.1 km perigee and a residual lifetime of 4.33 years at solar minimum, inside the rule, but with a third less margin, and only by spending the dispersion margin the reserve exists to protect. The reserve policy forbids it, and so does EOSAT-1's own published commitment (Chapter 13).

Option E2 is more interesting. If the team stops drag make-up, the orbit decays by 15.4 km in a year at the design density. Disposal from 497.6 km to 390 km then needs only 30.08 m/s, so the reserve is preserved with 10.9 m/s to spare, and the residual lifetime from the lower orbit is shorter (3.76 years at solar minimum). On propellant and lifetime, letting the orbit decay is better than holding it. The price is paid by the payload, whose altitude, swath and ground-track repeat change as the orbit drops, and by the reliability of the disposal chain, which keeps ageing whether or not the thruster fires.

The binding constraint is the disposal probability. Chapter 6's model falls below the 0.90 floor of ISED Decision D11 at 2.54 years (finding L2-DR-04). A full one-year extension, in either form, ends at 0.883 and fails D11; a half-year extension without make-up ends at 0.901 and passes, with 8.67 m/s above the disposal requirement left in the tank.

**Recommendation.** Dispose at the end of the active phase, as planned, or extend by at most six months without drag make-up and dispose at 2.5 years. A one-year extension cannot be approved on the present evidence, because it takes the probability of successful disposal below 0.90. The recommendation would change if the unit reliabilities that Chapter 6 assumed were replaced by better data (D4), or if a health check at the review showed the propulsion and attitude units to be in a better state than the model's constant failure rates imply; Chapter 6 (WE 6.5) shows that a three-year mission would need the propulsion module's reliability over three years to be 0.9589.

**Sanity check.** Three checks support the table. The E1 perigee follows from the sensitivity of 3.58 km per m/s: 0.88 m/s short of 34.32 m/s raises the perigee by about 3.2 km, matching 393.1 km. The E2 Δv is consistent with the same sensitivity applied to the lower starting orbit: 107.6 km of perigee lowering at about 3.6 km per m/s is about 30 m/s. And the disposal probabilities follow from $P(t) = P(2)^{t/2}$ for a chain of constant-rate units: $0.920^{1.5} = 0.883$ and $0.920^{1.25} = 0.901$.

**Discussion.** The example shows why ESA's policy treats a mission extension as a decision for its assessment board, and why ISO 24113's latest edition asks for the disposal capability to be reassessed before any extension (O1 §19.3). The useful mission and the disposal compete for the same propellant and the same ageing hardware. A spacecraft that is performing well invites an extension at exactly the point when its disposal chain is least reliable. The review's job is to put both on the table in numbers, and the case's job is to have the numbers ready.

### 15.4.2 Design-review finding: the design life and the propellant budget

**Finding L2-DR-03, confirmed (raised in Chapter 4).** The series baseline gives EOSAT-1 a design life of three years (eps.yaml, `design_life_years`), but the propellant budget in prop.yaml covers a two-year active phase. At the design-case drag of 7.56 m/s per year, three years of operation with the same disposal and the same 5 % and 10 % margins need 72.8 m/s against a capability of 66.9 m/s at mean specific impulse, a shortfall of 5.9 m/s; the budget closes for an active phase of up to 2.32 years. Chapter 4 raised the finding from its rules matrix; this section adds the end-of-life consequence.

**Analysis.** `analysis/ch15_extend_or_dispose.py` (design_life_check), using the prop.yaml budget structure: deterministic Δv $= 7.55\,t + 6.1 + 34.3$ m/s for $t$ years, times 1.05 and 1.10. The two-year case reproduces prop.yaml's 64.1 m/s.

**Consequence.** A third year can be flown only by stopping drag make-up (as in option E2), which the reserve policy allows, or by spending the disposal reserve, which it forbids. The disposal probability then decides, and Chapter 6's model takes it below 0.90 before three years. As configured, EOSAT-1 is a two-year spacecraft for sustainability purposes, whatever its power system is sized for.

**Options.** (a) Restate the design life as two years for every subsystem, or state that the third year is flown without orbit maintenance; (b) raise the disposal probability, for example with a passive backup (Section 15.5), so that the extension stays above 0.90; (c) re-plan the budget after S5's drag-area finding (S5-DR-04), which changes the drag make-up line by a factor of about 3.7 and would make the two-year budget itself fail. Owner: the author (system), with S5 and D4.

## 15.5 What the next EOSAT should do differently

The trace table and the end-of-life review point to the same few weaknesses. Table 15.3 proposes changes for a successor, EOSAT-2, with an estimate of each one's effect.

**Table 15.3** — Design changes for a successor and their estimated effect.

| Change | Weakness addressed | Estimated effect | Cost |
|---|---|---|---|
| 1. Passive backup disposal device (drag sail with its own timer) | DISP-02 at 0.92; extensions limited to 2.54 years | P(disposal) 0.984, 0.990 and 0.992 for sail reliabilities of 0.80, 0.875 and 0.90; Zero Debris Charter's 99 % reached at 0.875 | About 0.25–0.29 kg and a deployment mechanism (Ch 6) |
| 2. Credit the depletion burn in the plan | DISP-01 margin (16.6 % at solar minimum) | Perigee 368 km, residual lifetime 3.19 years at solar minimum (margin 36 %), area-time product 0.363 m²·yr against 0.432 | None; the propellant is already on board |
| 3. Gas-side vent valve or a propellant management device that lets the pressurant vent through the thruster | PASS-02 open (9.33 bar residual) | Pressurant energy to near zero | A valve, its inhibit and a leak path to verify (S5-DR-13) |
| 4. Battery disconnect or a discharge-to-safe-level circuit | PASS-03 residue | Battery isolated after EOL-001 | A switch rated for the battery current, with its own failure modes |
| 5. Laser retroreflector | CA-02, SSR detectability | SSR DIT questionnaire 0.5 → 1.0; total 0.614 → 0.634 (Ch 14, Problem 8) | Tens of grams on an outer face |
| 6. Transmitters that power up off after any reset, verified by test | SKY-02 conditional (L2-DR-06) | Silence after EOL-002 no longer depends on the battery staying flat | A requirement on S6 and S8 and a flight-model test |
| 7. Correct the drag area and re-plan | S5-DR-04 | Lifetime, drag make-up and the disposal plan all move; see Section 15.5.1 | Analysis only |

*[Source: `analysis/ch15_successor.py`; Chapters 6, 7 and 14; S5 Appendix F]*

Changes 1 and 2 together give the largest gain for the least mass. With a sail backup of reliability 0.875 and the depletion burn credited, the expected area-time product at solar minimum falls from 0.488 to 0.371 m²·yr, and the probability of successful disposal meets the Charter's 99 %. The sail has a second benefit that the table does not show: it gives the spacecraft a disposal path that works when the propulsion has failed, which is the case D11's probability rule is most concerned with.

### 15.5.1 The drag area

Every number in this book that depends on drag uses B = 77.9 kg/m², the configuration value, which rests on a drag area of 0.07 m² (NUMBERS.md N-1). The series baseline makes this a design-review finding owned by S5, and S5 finds that with Sun-tracking wings the orbit-mean drag area is 0.265 m², B = 21.3 kg/m² [S5-DR-04]. With that value S5 computes a natural lifetime of 1.35 to 3.87 years from 513 km with the same exponential atmosphere, and a drag make-up of 27.65 m/s per year, against 7.56.

For the sustainability case the corrected area cuts both ways. A natural lifetime of 3.87 years at solar minimum would meet the five-year rule without any disposal burn, which removes DISP-01's dependence on the propulsion and makes DISP-02 almost irrelevant. But the drag make-up at that area would take the two-year propellant budget to 110.6 m/s, far beyond the 66.9 m/s capability [S5-DR-04], so the mission as planned could not hold its orbit for two years. Problem 5 asks which numbers in this book would change. The answer is most of Chapters 3, 6, 10 and 15, which is why the scripts read B from one place and why S5, L2 and D3 have agreed that S5 owns the value (series baseline).

## 15.6 Closing the long tail

The last command of the mission is not the end of the case. At solar minimum EOSAT-1 re-enters about four years and two months after it falls silent (Chapter 13), and in that time several things must still happen.

**Someone must watch.** The owner named in EOL-003 reviews the decay prediction at least once a year, using public orbit data from the screening service, and compares it with the lifetime analysis. If the spacecraft decays faster than predicted, nothing needs doing; if it decays more slowly, for example because a long solar minimum has set in, the owner tells the regulator before the deadline approaches rather than after. A university office with a rotating staff needs a written handover, a calendar entry for each review and a successor named in advance.

**Someone must report.** After re-entry the owner sends ISED the removal notice and gives the national registry the date, so that Canada can tell the UN Secretary-General under Article IV(3) of the Registration Convention. Re-entry of an object this small is seldom observed; the date is the screening service's last orbit or its decay message.

**The knowledge must outlast the team.** The archive closed by EOL-003 holds the telemetry, the operations log, the cards with their redlines and the disposal report. For a university mission the most valuable part of it is often the lessons: what the disposal campaign took, what the analysis got wrong, what the next team should change. Table 15.3 is the start of that record for EOSAT-1. It belongs in the archive with an owner, and in the next team's mission definition review.

**The case closes when the State has been told.** Until then it is open, and the obligations of Chapter 13 still stand.

## Summary

- A sustainability case is a set of claims, each supported by an argument and evidence, that binds together the debris mitigation plan, the analyses, the operations cards and the reports. It is written at the mission definition review, reissued at every review that changes the mission, and closed when the State has been told of re-entry.
- EOSAT-1's trace table has twenty-three requirements: ten closed, three closed on assumption or with a residue, four conditional (the five-year lifetime depends on the declared statistical method, the reserve holds for two years but not three, the brightness passes only with night-time geometry, and silence depends on the transmitters' state after a reset) and six open (post-mission collision probability, the unvented tank, manoeuvre capability in the first weeks, the action threshold, radio-astronomy protection data and the controlled-re-entry wording of the licence). Verification is mostly by analysis, with test and inspection where they are possible.
- The end-of-life chain runs from the end-of-life review through NOM-014 (six burns to 390 km, depletion to 368 km), EOL-001 (passivation), EOL-002 (silence) and EOL-003 (reports and the long tail).
- With 41 m/s left and a request for one more year, extending with drag make-up breaks the reserve; extending without make-up preserves the reserve and shortens the residual lifetime, but either one-year extension takes the probability of successful disposal to 0.883, below the 0.90 floor. Disposal at two years, or an extension of at most six months without make-up (0.901), is recommended.
- The propellant budget covers 2.32 years at design-case drag, short of the three-year design life (finding L2-DR-03, 5.9 m/s short).
- A successor should add a passive backup disposal device (0.99 with a sail of reliability 0.875), credit the depletion burn, vent the pressurant, isolate the battery and carry a retroreflector, and its whole sustainability case must be re-run once S5's corrected drag area is adopted.

## Problems

1. **Case summary.** Write the summary of EOSAT-1's sustainability case in at most 500 words, with every number traceable to Table 15.1.
2. **Less in the tank.** Repeat Worked Example 15.2 with 36 m/s remaining. (a) By how much does the remaining Δv exceed the disposal requirement, and by how much does it fall short of the reserve? (b) In option E1, how much is left after a year of design-case make-up, what perigee can be reached and what is the residual lifetime at solar minimum? (c) In option E2, how much is left after the burn to 390 km from 497.6 km?
3. **Three changes for EOSAT-2.** Choose three changes from Table 15.3 and estimate their combined effect on the residual lifetime at solar minimum (H3) and on the expected area-time product (H6).
4. **An end-of-life review role-play.** Run the end-of-life review with O1's Chapter 19 cards. One student presents the remaining Δv and the disposal-chain health, one the lifetime analysis, one the regulatory timeline, and one the science case for an extension. Record the decision and the evidence behind it.
5. **If B were corrected.** List the numbers in this book that would change if B were corrected from 77.9 to S5's 21.3 kg/m², and say for each whether it would make the sustainability case stronger or weaker.
6. **Half a year.** Using the constant-failure-rate model, find the longest extension that keeps the probability of successful disposal at or above 0.90, and check it against option E3.
7. **The value of depletion.** By how much does crediting the depletion burn increase the margin to the five-year rule at solar minimum, in years and in per cent?
8. **Open rows.** For each open row of Table 15.1, write the closure action, its owner and the review by which it must be closed.

### Answers

1. Discussion.
2. (a) 1.68 m/s above the disposal requirement; 2.0 m/s below the reserve. (b) 28.44 m/s left; perigee 410.9 km; residual lifetime 5.29 years at solar minimum, which fails the rule. (c) 5.92 m/s left.
3. Depends on the choice; for changes 1 and 2 with a sail reliability of 0.875: residual lifetime 3.19 years at solar minimum, expected area-time product 0.371 m²·yr (from 0.488).
4. Discussion.
5. Discussion. Natural lifetime (H1), residual lifetime (H3), drag make-up (H5), the propellant budget (H4), the area-time products (H6), the SSR Mission Index (Ch 14) and the extension analysis of this chapter would all change; the case becomes stronger on lifetime and much weaker on the propellant budget.
6. 2.54 years from launch, an extension of 0.54 years; option E3 (2.5 years) gives 0.901.
7. From 0.83 to 1.81 years, from 16.6 % to 36.2 % of five years.
8. Discussion.

## References

- [ESALCAHB] ESA Clean Space, *Space System Life Cycle Assessment (LCA) Handbook*, ESSB-HB-U-005, Issue 2, 2026.
- [ESSBSTU004] ESA, *ESA Re-entry Safety Requirements*, ESSB-ST-U-004, Issue 1 Rev. 0, 4 December 2017.
- [ESSBSTU007] ESA, *ESA Space Debris Mitigation Requirements*, ESSB-ST-U-007, Issue 1 Rev. 0, 30 October 2023.
- [DQSCRP17] Chile, Ethiopia, Jordan, Slovakia, Spain and the IAU, *Recommendations to Keep Dark and Quiet Skies for Science and Society*, A/AC.105/C.1/2021/CRP.17, 2021.
- [FCC2274] Federal Communications Commission, FCC 22-74, Second Report and Order, 2022.
- [IADC2025] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025.
- [ISEDSMSE00926] ISED Canada, SMSE-009-26, April 2026.
- [RegConv1975] United Nations, *Convention on Registration of Objects Launched into Outer Space*, 1975.
- [UNLTS2019] COPUOS, *Guidelines for the Long-term Sustainability of Outer Space Activities*, A/74/20, Annex II, 2019.
- [O1] Newland, F., *Spacecraft Mission Operations*, Chapter 19 and cards NOM-004, NOM-013, NOM-014, EOL-001 to EOL-003.
- [S5] Newland, F., *Orbit Determination, Orbit Control and Propulsion*, Appendix F (findings S5-DR-04, S5-DR-10, S5-DR-12, S5-DR-13).

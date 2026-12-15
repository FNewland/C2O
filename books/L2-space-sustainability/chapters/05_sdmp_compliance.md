# Chapter 5 — The Debris Mitigation Plan and Compliance Verification

Chapter 4 ended with a compliance matrix: one row per mitigation measure, one column per instrument, and the governing value picked out for each row. A matrix states what a mission must achieve. Showing that the mission achieves it, and saying who checks, with what evidence and at which point of the project, falls to the space debris mitigation plan and to the report that follows it through development and flight.

This chapter teaches that work as a verification task. It takes the European document set as the worked case, because its templates, requirements and verification guidelines are published openly and fit together, and it applies them to EOSAT-1. The method carries over to a NASA project, where the debris assessment report plays the same part [NASASTD871914C], and to a Canadian licence application, where ISED asks for the same evidence in its own form [ISEDSMSE00926].

The chapter's central worked example is a probabilistic orbit lifetime computed the way ESA's requirements ask: start epochs spread across a whole solar cycle, two density models, and the median compared with the five-year limit. EOSAT-1's disposal orbit passes with a wide margin, but its natural decay from 513 km also passes, narrowly, on one of the two models and fails on the other. How a team handles that result is what a compliance report is for.

## Learning objectives

After this chapter you should be able to:

1. Structure a space debris mitigation plan (SDMP) and report (SDMR) following ESA's documentation requirements and the ECSS requirement set.
2. Select a verification method (analysis, review of design, test, inspection) for each debris requirement and name the open tool that supports it.
3. Perform and document a probabilistic lifetime assessment to the standard asked by ESA's verification guidelines.
4. Trace each SDMP commitment into the design baseline and into the operations cards.
5. Plan when each part of the SDMP is due across the ECSS reviews, from the preliminary requirements review to the end of life.

---

## 5.1 What the plan is for

A debris mitigation requirement is unusual among the requirements a spacecraft team handles. Most requirements protect the mission: a link margin keeps data flowing, a thermal margin keeps a battery alive. A debris requirement protects everyone else, and most of its consequences fall after the mission has ended and the team has dispersed. Nobody on the project is hurt if the residual lifetime is seven years instead of four. The cost falls on other operators, who carry the collision risk for three extra years, and on the agency or regulator that let the spacecraft fly.

The plan exists to make those requirements visible and checkable inside the project, where they compete with requirements that do protect the mission. ESA's requirements put it in procedural terms: the plan sets out how the debris mitigation requirements will be implemented and verified, and the report records the implementation and its verification as the design matures [ESSBSTU007]. ISO 24113, through its European adoption, asks every project to produce a plan of this kind and to keep it current [ECSSUAS10C].

Three properties separate a useful plan from a compliance formality.

- **It is early.** The decisions that settle debris compliance are taken in Phases 0 to B: the orbit, the propulsion or its absence, the tank material, the battery and its switching, the attitude after loss of control. A plan written after the critical design review documents choices nobody can change any more.
- **It is quantitative and states its assumptions.** "The spacecraft will re-enter within five years" is a claim. "The 50th percentile of the residual lifetime, over eleven start epochs and two density models, is 1.63 years" is a result a reviewer can check, rerun and challenge.
- **It is traced.** Each commitment points to a design feature, an analysis, a test or an operations card, so that a reviewer can find the evidence behind it.

*[Source: ESSBSTU007, clause 7 and Annexes A and B; ECSSUAS10C]*

The plan also has a role the requirements do not spell out. It is the document in which the systems engineer argues for debris features when they cost mass, power or schedule. The 40 m/s, 170 hours of firing and 500 thruster starts that EOSAT-1 reserves for disposal (prop.yaml) cannot be used to hold the orbit against drag or to extend the mission. Somebody has to defend that reserve at every review, and the defence is written in the plan.

---

## 5.2 Structure of the SDMP and SDMR

ESA's space debris mitigation requirements define the two documents as document requirements definitions (DRDs): Annex A for the plan and Annex B for the report [ESSBSTU007]. ESA also publishes a template for both on its debris mitigation page, ESA-TECQI-RP-2026-002391 [ESACAP]. The headings below follow the DRDs; a project writing for ESA uses the template's own numbering.

### 5.2.1 Mission description and debris-relevant design features

The first part of each document describes the mission in the terms a debris reviewer needs. The DRD lists:

- programme management: who is responsible, which organisations take part, and a chronology of the reviews and of each SDMP and SDMR issue;
- mission overview: objectives, milestone schedule including planned manoeuvres, mission profile and orbits, the injection, maintenance and disposal requirements, and whether the spacecraft belongs to a recurrent series or a constellation;
- space system description: platform, payload and appendages, the mass budget at launch and at end of mission, and the propulsion, power, attitude control and navigation subsystems;
- the launch service: vehicle and profile, upper-stage de-orbit capability, stage masses and propulsion type.

*[Source: ESSBSTU007, Annex A, A.2.1 b–e]*

The point of this section is selection. A reviewer does not need the full design description; they need the features that decide the debris outcome. For EOSAT-1 that means the 513 km sun-synchronous orbit, the 12.0 kg dry mass and the ballistic coefficient of 77.9 kg/m², the single iodine ion thruster with its 0.378 kg of solid iodine and no pressurant, the 100 Wh lithium-ion battery with no disconnect switch, the four reaction wheels, the two transmitters, and the deployed wings. Each of those appears again later in the plan, attached to a measure.

### 5.2.2 Measures and their verification

The core of both documents is an implementation and verification plan with eleven items. Table 5.1 lists them, with the ESA requirement clauses each one answers and the chapter of this book that teaches the engineering behind it.

**Table 5.1** — The eleven implementation and verification items of the SDMP and SDMR, the ESSB-ST-U-007 clauses they answer, and where this book covers them.

| Item | Plan (Annex A) asks for | Report (Annex B) adds | Main clauses | Chapter |
|---|---|---|---|---|
| 1 Mission-related objects | What is released by design; releases above 1 mm and why | Release list with times, velocities, orbits | 5.2 | 4 |
| 2 Small particles | How releases above 1 mm from motors and pyrotechnics are avoided | Review or test evidence; expected particle count | 5.2 | 4 |
| 3 Accidental break-up from the system | Causes; preliminary analysis | Failure modes, break-up probability, health monitoring | 5.3.1, 5.3.2 | 7 |
| 4 Break-up from impacts | Method and preventive strategies | Collision probability and damage analysis | 5.3.3 | 9 |
| 5 Collision risk | Method, avoidance manoeuvres, trackability | Conjunction analysis, reaction threshold, Δv, procedures | 5.3.3.3, 5.3.3.5 | 9 |
| 6 Disposal | Options, subsystems used, propagation, probability of success | Manoeuvre plan, lifetime analysis with model assumptions, probability, health monitoring, design for removal | 5.4 | 3, 6 |
| 7 Passivation | Energy-storing components, measures, what cannot be passivated | Per component: design and operational measures, residual energy, risks | 5.3.2 | 7 |
| 8 Re-entry | Casualty risk analysis, scenarios, controlled re-entry functions | Fault tree, casualty results, notification plan | 5.5 | 8 |
| 9 Hazardous materials | Materials on board | Names, hazard types, states in each phase | — | 8, 12 |
| 10 Dark and quiet skies | Brightness assessment, mitigation, radio astronomy, data sharing | Brightness results, mitigations implemented | 5.6 | 11 |
| 11 Contingency plan | What happens if a measure fails | Updated contingency plan | — | 6, 7 |

*[Source: ESSBSTU007, Annex A, A.2.1 f items 1–11; Annex B, B.2.1 f items 1–11; requirement clauses 5.2 to 5.6 of Issue 1 Rev. 0]*

The clause numbers in this chapter are those of Issue 1 Rev. 0 of 30 October 2023. ESA lists a Rev. 1 dated 23 October 2025 on its debris mitigation page; a project should check the change log of the issue its contract calls up before quoting a clause [ESACAP].

Each item is closed by a row in the compliance and verification matrix (DRD item g). The matrix gives, for every requirement, its identifier, a status (compliant C, partially compliant PC, non-compliant NC, not applicable NA), the verification method (test T, analysis A, review of design ROD, inspection I), the approach, the reference to the evidence, and the event at which it closes. The report version adds a close-out status and a list of events that could cause a violation later in the mission [ESSBSTU007]. The structure is that of any requirements verification matrix; what makes it a debris matrix is the content of the rows and the fact that several rows stay open into flight.

### 5.2.3 Risk assessments: lifetime, casualty, collision

Three analyses carry most of the quantitative weight of the plan, and each has a defined method.

**Orbit lifetime.** Clause 6.2 f–g of ESSB-ST-U-007 asks for a probabilistic assessment in which the start of the propagation is varied across a full solar cycle of about eleven years. The 50th percentile of the resulting distribution is compared with the limit when the end-of-life eccentricity is below 0.3, and the 90th percentile above 0.3 [ESSBSTU007]. ESA's verification guidelines add the uncertainties to include and the tools that implement the method [ESSBHBU002]. Section 5.5 works this for EOSAT-1.

**Casualty risk.** The expected number of casualties per uncontrolled re-entry must stay below 10⁻⁴, assessed probabilistically, with design for demise preferred over controlled re-entry where it works [ESSBSTU007; ESSBSTU004]. Chapter 8 computes it for EOSAT-1.

**Collision probability.** Two collision numbers appear. One is the cumulative probability of collision with objects above 1 cm from end of life to re-entry, which must stay below 10⁻³ (clause 5.4.2.3 a.2). The other is the per-conjunction threshold of 10⁻⁴ that triggers an avoidance manoeuvre during operations (5.3.3.3 a). The first is a design number and belongs in the plan from the start. ESA's workshop for small-spacecraft developers notes that CubeSats can usually show the cumulative figure from the handbook's worked examples without a mission-specific run, because the threshold is reached only around 600 kg for a typical non-constellation satellite [ESACubeSatSDM2025]. Chapter 9 checks it for EOSAT-1 anyway.

*[Source: ESSBSTU007, clauses 5.3.3.3, 5.4.2.3 and 6.2; ESACubeSatSDM2025, slides on cumulative collision probability]*

A fourth quantity, the probability of successful disposal, is a reliability figure rather than a risk assessment, but it sits beside these three in every review. It must stay above 0.9 through end of life and include both the reliability of the disposal chain and the chance that a debris or meteoroid impact removes it (clause 5.4.1.1). Chapter 6 builds the reliability block diagram for EOSAT-1 and finds 0.920 at the end of the two-year mission.

---

## 5.3 Verification methods and tools

ECSS recognises four verification methods: test, analysis, review of design and inspection. Debris requirements lean heavily on analysis, because most of what they constrain happens in orbit, after the last test, over years.

### 5.3.1 Analysis: DRAMA, DAS and the C2O tools

ESA's verification guidelines name the analysis tools that implement its methods. DRAMA, ESA's Debris Risk Assessment and Mitigation Analysis suite, provides orbit lifetime and disposal analysis (OSCAR), collision flux (ARES and MIDAS) and re-entry survival and casualty risk (SARA); MASTER provides the debris and meteoroid environment [ESSBHBU002]. Both are free after registration. ESA's small-spacecraft workshop describes helper scripts, compatible with DRAMA 3.1.0, that compute disposal trajectories for different target lifetimes and start epochs and then the cumulative collision probability: discretise the decay in 10 km perigee steps, take the annual collision probability of each step from ARES, scale by the time spent there and sum [ESACubeSatSDM2025]. In the United States, NASA's Debris Assessment Software implements the requirements of NASA-STD-8719.14 in the same object-oriented way [NASASTD871914C].

For a teaching book, those tools have one drawback: their inside is not visible. This volume therefore computes every compliance number with short open scripts whose method is written out (analysis/ in the volume folder), and points to DRAMA or DAS as the tools a licensed project would quote. The C2O lifetime tool planned for the series (T1 in TOOLS.md, shared with S5 and D3) is not yet built, so the worked examples in this chapter use the volume's analysis scripts, which reuse the integrator that reproduced EOSAT-1's configuration values in NUMBERS.md (H1–H6). The second density model comes from the NRLMSIS 2.1 global-mean table already shipped in the SpaceCDF package, which is open (MIT) and used in D1.

A teaching script is not a verification tool in the ECSS sense, and the chapter does not pretend otherwise. What it gives is a second, independent route. If a DRAMA run and a 300-line script built from the orbit-averaged equations disagree by a factor of two, one of them has an input wrong, and finding out which is a useful exercise before a review.

### 5.3.2 Review of design, test and inspection

Several debris requirements are verified without any orbit computation.

- **Review of design.** That no object is released by design, that pyrotechnic devices do not release particles above 1 mm, that the propulsion can be inhibited and the battery charge path opened by telecommand: each is shown by examining drawings, schematics and software specifications. The evidence is a design review record.
- **Test.** A passivation function is tested on the ground: the charge regulator can be switched off by the command the operations card uses, and the charge current drops to zero; the propulsion inhibit latches and survives a reset. Deployment mechanisms whose failure would change the disposal (a drag sail, a solar wing whose area is used in the lifetime analysis) are tested for deployment probability. ESA's workshop gives the case of a solar panel whose deployment reliability fell below 0.9 and the questions to ask: is the panel actually needed for the five-year result, is the model over-conservative, can the chain be simplified, and has the mechanism been tested enough [ESACubeSatSDM2025].
- **Inspection.** Material declarations for demise analysis (a titanium tank where the analysis assumed aluminium is a classic late finding) and the presence of trackability aids are checked by inspection of the as-built configuration.

The verification of an operations function sits between test and review. EOSAT-1's passivation is carried by cards (NOM-014, EOL-001, EOL-002); the cards are validated on the simulator before launch and the commands they use are tested on the flight model. The compliance matrix should cite both.

Figure 5.1 follows one requirement, EOSAT-1's five-year post-mission lifetime, from its clause to closed evidence: the verification method chosen, the evidence that method produces, the status the compliance matrix records and the event at which the item is closed and reissued.

![Figure 5.1](figures/out/fig_l2_5_1_vflow.png)

**Figure 5.1** — Verification flow from a debris requirement to closed evidence, with EOSAT-1's lifetime requirement as the worked path.

*[Source: ESSBSTU007 clauses 5.4.2.3 and 6.2; analysis/ch05_lifetime_compliance.py; figure script figures/scripts/fig_l2_5_1_vflow.py]*

### 5.3.3 Assumptions and their documentation

Every analysis in the plan rests on assumptions, and the assumptions decide the answer more often than the method. ESA's DRD for the report asks specifically for "orbit lifetime analysis with model assumptions" [ESSBSTU007]. A useful assumptions section for a lifetime analysis states, for each input:

- the value used and its source (configuration file, datasheet, measurement);
- whether it is calculated, estimated or assumed;
- the range considered and why;
- what would change the conclusion.

For EOSAT-1 the input that most needs this treatment is the drag area. The ballistic coefficient of 77.9 kg/m² corresponds to 0.07 m² with C_D = 2.2 (manual/07_orbit_ops.md), but the bus alone presents 0.0827 m² to the flow in its nominal attitude, the wings add up to 0.286 m² depending on the drive angle, and aocs.yaml records 0.06 m² as its drag area (NUMBERS.md N-1). The series baseline assigns the corrected value to S5 and asks L2 to present the discrepancy as a design-review finding (series baseline, books/kit/EOSAT1_SERIES_BASELINE.md). For compliance this matters in a specific direction. A smaller area means a longer computed lifetime, so the configured value is conservative for the five-year rule and optimistic for drag make-up. The plan should say so in those words, because a reviewer who finds the discrepancy without the explanation will reasonably doubt the rest of the analysis.

The second input is the solar activity model, which section 5.5 treats in detail. The third is the attitude after end of life. A passivated EOSAT-1 has no attitude control; if it tumbles, its mean cross-section is about 0.214 m² and its lifetime from 513 km at solar minimum falls from 14.15 to 4.63 years (NUMBERS.md S1). That is a real effect, but it cannot be credited, because nobody can show what attitude a dead spacecraft will adopt. The plan should state that it is excluded and why.

---

## 5.4 The plan through the life cycle

### 5.4.1 Review gates and what is due at each

Table 7-1 of ESSB-ST-U-007 sets out which document is due at which review and what each issue must contain. The plan is reviewed at the preliminary requirements review (PRR, the ECSS name for the mission definition review stage of an ESA project) with preliminary requirements, verification methods and analyses, and approved at the system requirements review (SRR) with final requirements and methods. The report takes over at the preliminary design review (PDR), with detailed analyses, is reviewed again at the critical design review (CDR), and is approved at the qualification or flight acceptance review (QAR/FAR). It is reviewed at the flight readiness review and approved again after any relevant on-orbit anomaly or environment change, before any mission change or extension, at the end of the mission and before re-entry [ESSBSTU007]. ESA's small-spacecraft workshop adds that a compliance matrix is requested at each mission review [ESACubeSatSDM2025].

Two other gates come from neighbouring documents. ESA's design-for-demise guidelines build the casualty-risk budget from Phase 0, present it at SRR to decide between controlled and uncontrolled re-entry, mature it at PDR and finalise it at CDR [ESSBHBU003]. The probability of successful disposal must be reassessed when the mission is extended, after a detected anomaly, after failures in the same product family, when the radiation or debris environment changes, and in any case at the latest at half the nominal mission lifetime [ESSBSTU007, 5.4.1.2 f].

Figure 5.2 puts these gates on one chart.

![Figure 5.2](figures/out/fig_l2_5_2_sdmp_reviews.png)

**Figure 5.2** — SDMP and SDMR deliverables and the analyses behind them against the review gates, from the preliminary requirements review to re-entry. A marks approval, R review and p a preliminary issue.

*[Source: ESSBSTU007, Table 7-1 and clause 5.4.1.2 f; ESSBHBU003, section 4.3; ESACubeSatSDM2025]*

The figure makes one property of debris compliance visible: the right-hand half of the chart is full. A debris plan is approved during development, and then it must be approved again in flight, by a team whose design engineers have often moved on. The in-flight approvals use the same analyses with flight data: the actual orbit, the remaining propellant, the measured health of the disposal chain. A project that keeps its lifetime and reliability scripts runnable, under configuration control, can produce those updates in days. A project that ran a one-off tool at CDR and archived only the PDF has to rebuild the analysis when the extension request arrives.

ECSS reviews and the NASA life-cycle reviews map onto each other only approximately (D2, *Space Systems Engineering*, Chapter 9 gives the crosswalk). NASA's process ties its own debris assessment reports to its life-cycle reviews [NASASTD871914C]; a project working to it takes the schedule from the standard itself. In the Canadian licensing frame, ISED asks for the disposal method and its probability with the application and a final report within 60 days of decommissioning (O1, Chapter 19).

### 5.4.2 Mission extension and reassessment

The extension gate deserves its own discussion, because it is where compliant missions most often become non-compliant. A mission that has met its objectives and still works will be asked to continue. Each year of extension consumes propellant that was not budgeted, ages the units of the disposal chain, and pushes the end of mission towards a different phase of the solar cycle.

ESA's policy treats an extension as a change that needs fresh debris approval [ESAIPOL2023], and the requirements list it among the events that trigger an SDMR update and a reassessment of the probability of successful disposal [ESSBSTU007]. ISO 24113 added the same reassessment in its 2023 edition (O1, Chapter 19 §19.3). For EOSAT-1 the numbers are worked in Chapter 6 and summarised here, because they illustrate what the SDMR update before an extension has to contain.

- **Propulsion.** One more year at the design-case drag make-up of 7.56 m/s per year, with the 5 % and 10 % margins of the budget, costs 8.73 m/s, which the iodine thruster's 288.5 m/s Δv margin covers. It also costs 8.73 / 0.0776 = 113 arcs and starts, taking the mission from 848 to about 961 starts against 109 in the published qualification; the 500 starts reserved for disposal would be eaten into first. (With the former monopropellant module the margin after one more year was −5.93 m/s.)
- **Reliability.** With the unit reliabilities assumed in Chapter 6, the probability of successful disposal falls from 0.920 at two years to 0.883 at three years, below the 0.9 floor. The chain reaches 0.90 at 2.54 years.
- **Lifetime.** The residual lifetime depends on the phase of the solar cycle at the end of mission (section 5.5). An extension that moves the end of mission into a solar minimum lengthens the residual lifetime.

*[Source: analysis/ch06_disposal_trade.py (WE 6.3, WE 6.5); NUMBERS.md H5]*

The SDMR before an extension is therefore not a formality for EOSAT-1. On these numbers the extension can be granted only if the drag make-up is suspended (the orbit is allowed to decay during the extension, which also shortens the disposal), if the reliability figure is improved with flight evidence that the units are healthy, or if the disposal is flown first and the extension is flown in the disposal orbit. Each option has a cost, and choosing between them is a decision for the end-of-life review that Chapter 15 revisits.

---

## 5.5 Probabilistic lifetime to ESA's verification standard

This section works the central analysis of a LEO debris plan for EOSAT-1, following the method of ESSB-ST-U-007 clause 6.2 and the guidance given to small-spacecraft developers [ESSBSTU007; ESACubeSatSDM2025; ESSBHBU002].

### 5.5.1 The method in four steps

1. **Define the orbit at the reference epoch.** ESA counts the orbit lifetime from injection for a spacecraft without recurrent manoeuvre capability and from end of life for one with it (clause 5.4.2.3 a.1). End of life in ESA's definition is the instant the spacecraft is permanently turned off, normally at the end of the disposal phase (clause 3.2.16). EOSAT-1 has a thruster, so the clock starts after passivation: the natural case starts from the 513 km circular orbit, the disposal case from the 513 × 390 km orbit.
2. **Vary the start epoch over a full solar cycle.** Start the propagation at yearly steps across one cycle, so that the distribution covers every phase.
3. **Use at least two solar activity models.** ESA's workshop asks for two; this captures the model uncertainty that a single run hides.
4. **Add other uncertainties where they matter, propagate each member, and take the percentile.** The 50th percentile is compared with five years when the end-of-life eccentricity is below 0.3. EOSAT-1's disposal orbit has an eccentricity of 0.009, so the median applies.

### 5.5.2 The models used

The decay equations are those of Chapter 3: for a circular orbit,

$$\frac{\mathrm{d}a}{\mathrm{d}t} = -\frac{\rho \sqrt{\mu a}}{B}$$

and, for the eccentric disposal orbit, the orbit-averaged Gauss equations for $a$ and $e$ under tangential drag, integrated until the perigee falls below 120 km. Here $B = m/(C_D A)$ = 77.9 kg/m² is the configured ballistic coefficient and $\mu$ = 398 600.4418 km³/s².

The solar cycle is represented by a smooth cycle in the 10.7 cm solar flux index,

$$F_{10.7}(t) = 135 - 65\cos\left(\frac{2\pi (t + \phi)}{11\ \mathrm{yr}}\right)$$

which runs from 70 at solar minimum to 200 at maximum, the activity cases the series uses (D3). The phase $\phi$ takes the values 0, 1, …, 10 years, so the first member starts at solar minimum and the sixth near maximum. [ASSUMPTION: a sinusoidal cycle of fixed amplitude; real cycles are asymmetric and differ in amplitude, which Chapter 3 treats with a dated forecast.]

Two density models are driven by this flux.

- **Model A** is the CIRA-72 exponential table behind EOSAT-1's configuration values, scaled by a factor $k(F_{10.7})$. EOSAT-1's propulsion file fixes two anchors of that scaling: ×0.35 for solar minimum and ×1.136 for its F10.7 ≈ 150 design case. A log-linear law through both,

$$k = 0.35\, \exp\left[s\,(F_{10.7} - 70)\right], \qquad s = \frac{\ln(1.136/0.35)}{80} = 0.01471\ \mathrm{per\ sfu}$$

gives $k = 1$ (the mean table) at $F_{10.7}$ = 141.4, close to the cycle-average flux. [ASSUMPTION: log-linear interpolation between the configuration's anchors.]
- **Model B** is the NRLMSIS 2.1 global-mean density table of the SpaceCDF package, interpolated in altitude and in F10.7. Below 150 km, outside the table, the CIRA profile shape is joined continuously; the decay below 150 km takes days and does not affect the result.

B is varied by ×0.8, ×1.0 and ×1.2 as a third uncertainty, to show its effect; the core result uses the ESA minimum of eleven epochs and two models.

### 5.5.3 Checking the machinery first

Before trusting an ensemble, check that its members reproduce known results. Holding $F_{10.7}$ at 141.4 makes model A's scale factor exactly 1, and the ensemble integrator then returns 4.95 years for natural decay and 1.46 years for the disposal orbit, the values H1a and H3a of NUMBERS.md. Holding it at 70 returns 14.15 and 4.17 years (H1b, H3b). The integrator is therefore the same one that reproduced EOSAT-1's configuration values.

Model B held constant gives 5.45 years at $F_{10.7}$ = 140 and 29.23 years at 70 for natural decay, and 6.58 years from the disposal orbit at 70. The propulsion file quotes NRLMSIS 2.1 cross-checks of 4.7, 33 and 7.2 years for the same three cases. The two sets agree to between 10 % and 16 %, which is the kind of agreement two independent implementations of a global-mean density with different integration details should give; NUMBERS.md N-3 records that the configuration's figures are not reproduced exactly and are not quoted as results of this volume. Chapter 3 shows, with the open `pymsis` package, that the SpaceCDF table matches the full model's global mean at 400–600 km.

### 5.5.4 Worked Example 5.2: EOSAT-1's probabilistic lifetime

**Inputs.**

- Orbits: 513 km circular (natural case) and 513 × 390 km (disposal case), from orbit.yaml and prop.yaml.
- B = 77.9 kg/m² (prop.yaml), varied ×0.8 to ×1.2 in the extended set.
- Density models A and B as above; cycle phases 0 to 10 years.
- Lifetime counted from end of life (passivation), integrated to 120 km.

**Method.** Integrate each of the 22 core members (11 epochs × 2 models) and the 66 extended members; sort; take the 50th and 90th percentiles; compare the median with five years.

**Result.** Table 5.2 and Figure 5.3.

**Table 5.2** — Probabilistic orbit lifetime of EOSAT-1 from end of life, start epoch varied over a solar cycle.

| Case | Members | p50 (yr) | p90 (yr) | Range (yr) | Share above 5 yr | p50 model A / model B (yr) | Verdict, p50 < 5 yr |
|---|---|---|---|---|---|---|---|
| Natural decay, 513 km | 22 | 4.83 | 7.22 | 2.26–8.01 | 0.45 | 4.71 / 5.43 | Compliant on the pooled median; model B alone non-compliant |
| Natural decay, with B ×0.8–×1.2 | 66 | 4.82 | 7.67 | — | 0.45 | — | As above |
| Disposal orbit, 513 × 390 km | 22 | 1.63 | 3.49 | 0.62–4.39 | 0.00 | 1.54 / 1.73 | Compliant |
| Disposal orbit, with B ×0.8–×1.2 | 66 | 1.70 | 3.75 | — | 0.00 | — | Compliant |

*[Source: analysis/ch05_lifetime_compliance.py; output ch05_lifetime_compliance.out.json]*

![Figure 5.3](figures/out/fig_l2_5_3_epoch_sweep.png)

**Figure 5.3** — EOSAT-1 lifetime from end of life against the phase of the solar cycle at end of life, for natural decay and for the disposal orbit, with the two density models. Dotted lines mark the pooled medians.

**Sanity checks.**

- *Limiting cases.* Constant activity reproduces H1 and H3 exactly (section 5.5.3).
- *Shape.* Members that start at solar maximum (phases 4 and 5) live shortest, because they decay through the high-density years; members that start just after the maximum (phases 6 to 8) live longest, because they meet the following minimum while still high. That ordering is what the physics requires.
- *Second route for the percentile.* A hand-coded interpolation over the sorted members gives the same medians (4.83 and 1.63 years) as the library function.
- *Bracket.* Every natural-decay member (2.26 to 8.01 years) lies between the constant-activity extremes, 2.09 to 14.15 years for model A and 2.41 to 29.23 years for model B at a flux held at 200 and at 70, as it must, because a cycle averages the two.

### 5.5.5 What the result means

The disposal orbit is compliant with a wide margin under ESA's method: a median of 1.63 years against five, no member above five years, and a 90th percentile of 3.49 years. That margin is larger than the 16.6 % the configuration quotes, because the configuration's design case is a solar minimum that lasts the whole decay, which is more severe than any phase of a real cycle.

The natural case is the instructive one. Its pooled median is 4.83 years, 3.4 % below the limit, and 45 % of the members exceed five years. On model A alone it passes (4.71 years); on model B alone it fails (5.43 years). A team that ran only model A could write "natural decay from 513 km meets the five-year requirement at the 50th percentile" and be formally right under the letter of clause 6.2. A team that ran model B would conclude the opposite.

Chapter 3's Worked Example 3.4 adds a second perspective. It forecasts the lifetime for EOSAT-1's own end-of-mission date, 2028.6 to 2029.6, using the NOAA cycle-25 prediction and three cycle-26 amplitudes. That window falls near the coming solar minimum, and the dated forecast gives a median of 8.26 years for natural decay and 4.6 years for the disposal orbit, with a 90th percentile of 5.41 years. The ESA full-cycle method, which deliberately ignores the date, and the dated forecast answer different questions. The first asks whether the design is compliant whatever the launch date. The second asks what will actually happen to this spacecraft. Both belong in the report.

### 5.5.6 Design-review finding

**L2-DR-02 (with Chapter 3, §3.5.1): EOSAT-1's natural-decay compliance depends on the choice of density model, and its disposal margin depends on the end-of-mission date.**

*Finding.* Under ESA's full-cycle method, natural decay from 513 km has a median lifetime of 4.83 years, compliant by 3.4 %, with one model passing and the other failing. A dated forecast for the planned end of mission gives 8.26 years. The disposal orbit is compliant under the full-cycle method (median 1.63 years) but its dated forecast median of 4.6 years leaves 8 % margin, and its 90th percentile exceeds five years.

*Options.*

1. Keep the disposal design and state in the SDMR that compliance is claimed for the disposal orbit only; never claim the natural case, whatever the pooled median says. It costs nothing, and NOM-014 already assumes it.
2. Lower the disposal perigee if the end of mission falls near solar minimum. Chapter 6 shows that each m/s lowers the perigee by about 3.6 km; each extra kilometre costs about four arcs (Chapter 6).
3. Plan the end of mission against the solar-cycle forecast, so that the disposal is flown while activity is still high.

*Analysis behind it.* analysis/ch05_lifetime_compliance.py; Chapter 3 WE 3.4 (analysis/ch03_lifetime.py, L7).

*Recommendation for the review.* Option 1 with option 2 as the operational rule: the SDMR claims only the disposal orbit, states both the full-cycle and the dated results, and NOM-014's Step 7 trim criterion is evaluated against the dated forecast at the time of disposal.

---

## 5.6 EOSAT-1's SDMP, section by section

This section assembles the plan. It is Worked Example 5.1, and its result is the skeleton of Appendix B.

### 5.6.1 Worked Example 5.1: the plan's content and status

**Inputs.** The compliance matrix of Chapter 4 (Worked Example 4.2, analysis/ch04_rules_matrix.py), the configuration files, the cards of O1 Chapter 19, and the results of Chapters 3 and 5 to 9.

**Method.** One row per DRD item; for each, the EOSAT-1 content, the verification method, the evidence, the status and the event that closes it. The status is given as a project would state it at CDR.

**Result.** Table 5.3.

**Table 5.3** — EOSAT-1's SDMP and SDMR content at CDR, by DRD item.

| Item | EOSAT-1 content | Method | Evidence | Status | Closes at |
|---|---|---|---|---|---|
| Mission overview | 513 km SSO, 97.39°; 2-year active phase; 3-year design life; rideshare launch in a 6UXL dispenser slot | ROD | orbit.yaml, mission.yaml; series baseline | C | SRR |
| System description | 12.0 kg dry, 12.378 kg wet; B = 77.9 kg/m² with the drag-area discrepancy stated (N-1); single iodine ion thruster (NPT30-I2 class) | ROD | prop.yaml, geometry.yaml, aocs.yaml | PC (area discrepancy open, owned by S5) | CDR |
| 1 Mission-related objects | None released by design; antenna and wing deployment captive | ROD, I | Mechanism drawings; inspection | C | QAR/FAR |
| 2 Small particles | No pyrotechnics or solid motors | ROD | Bill of materials | C | PDR |
| 3 Accidental break-up | Stores: battery, wheels; iodine stores no energy, no pressurant (Chapter 7) | A, ROD | Stored-energy inventory; battery safety data | PC (battery safe-level case open) | CDR |
| 4 Impact break-up | Cumulative probability, objects above 1 cm, end of life to re-entry; for the Canadian licence, probability over the operational life against ISED D6 (below 0.001 and 0.01) and the neighbourhood within 30 km (D1) | A | Screening estimates of Chapter 2 (§2.5) and Chapter 9 (§9.5.2); D6 screening of Chapter 4 (7.25 × 10⁻⁷ and 3.63 × 10⁻⁵); MASTER/DRAMA run to follow, D1 assessment not yet run | Open (L2-DR-01; D6 and D1 open until the tool run) | PDR |
| 5 Collision risk | 0.6 m/s CAM allocation for six events; GPS ephemerides; SSA registration; avoidance procedure and action threshold for ISED D8 and D14; smallest dimension 0.100 m against D9 | A, ROD, T, I | prop.yaml; Chapter 9; CAM card; geometry.yaml | PC (procedure and threshold not written, L2-DR-10; D9 met with no margin) | FRR |
| 6 Disposal | 34.32 m/s (35.60 m/s as 459 arcs over 30 days) to 513 × 390 km; p50 residual lifetime 1.63 yr (full cycle) and 4.6 yr (dated); P_disposal 0.920 | A, T | WE 5.2; Chapter 6; NOM-014 validated on the simulator | C, with L2-DR-02 recorded | CDR; again at end of mission |
| 7 Passivation | Propulsion heater, power unit and line off, inhibit latched; iodine left solid; wheels stopped; charge path opened; battery stays connected | ROD, T | NOM-014, EOL-001; regulator switching test; inhibit test | PC (battery safe-level) | QAR/FAR |
| 8 Re-entry | Uncontrolled; demise screen shows no survivor above 15 J; casualty expectation below 10⁻⁴ | A | Chapter 8 screen; DRAMA/SARA run to follow | C (screening), final analysis open | CDR |
| 9 Hazardous materials | Solid iodine, 19 g residual at least and up to about 0.3 kg; lithium-ion cells | ROD | Material list | C | CDR |
| 10 Dark and quiet skies | Brightness assessment against 7.0 Vmag (ESA floor at 513 km); S-band and UHF emissions | A | Chapter 11 | Open (L2-DR-11) | CDR |
| 11 Contingency | Propulsion lost before disposal: natural decay, passivate, report (CTG-028, EOL-001) | ROD | Cards | C | ORR |

*[Source: configuration files named in each row; analysis scripts of Chapters 4 to 8; O1 Chapter 19 cards]*

**Check.** Every row of the Chapter 4 matrix appears in Table 5.3: release (items 1 and 2), break-up (3 and 7), collision (4 and 5), disposal (6), re-entry (8) and trackability (5). The ISED rows of that matrix sit in the same items: the collision probability over the operational life (D6, D7) and the orbital neighbourhood (D1, D2) in item 4, the avoidance procedure and capability (D8, D14, D15) and the minimum size (D9) in item 5. Change control of the plan (D3) is the reissue rule of §5.4, under which a change of orbit or design reopens the items it touches. Two rows of the Chapter 4 matrix that are licence conditions rather than design measures, the 60-day final report and the SSA registration, appear in the operations column of item 5 and in the contingency item, and are carried by EOL-003.

### 5.6.2 Tracing commitments into the design and the cards

A plan earns its keep when each commitment can be followed to the place where it is implemented. For EOSAT-1 the trace runs through three kinds of artefact.

- **Configuration items.** The disposal reserve is a rule in prop.yaml ("from mid-mission keep dv_remaining (0x0B0C) >= 40 m/s AND 170 h of firing life AND 500 cycles in reserve for disposal") and a telemetry parameter (0x0B0C) that the operations team watches. The propulsion inhibit is a latching ground command and an arm-inhibit bit (0x0B15 bit 9).
- **Operations cards.** NOM-014 carries the disposal arcs and the propulsion safing; EOL-001 the autonomy, wheels and battery; EOL-002 the end of emissions; EOL-003 the reports and the tracking owner until re-entry.
- **Analyses.** Each analysis number in the matrix is produced by a named script, rerun at each review and at the end of mission.

The direction of the trace matters. A reviewer usually reads it forward, from requirement to evidence. A team should also read it backward: for each card step and each configuration rule that exists for debris reasons, is there a requirement that justifies it? EOSAT-1's 600 s burn watchdog in NOM-014 Step 3 and its 180° yaw are there because of the disposal; if a later change removes the requirement, those features become candidates for removal, and the plan is where the connection is recorded.

---

## 5.7 Reading an SDMR critically

A reviewer reading a debris report looks for a small number of recurring weaknesses. The ESA debris team's account of the first 18 months under its 2023 policy names small missions and the demonstration of disposal probability among the recurring difficulties [Letizia2025SDC9]. From the analysis of this chapter, the following questions catch most problems.

1. **Which percentile, which models, which epochs?** A single lifetime number with no activity case cannot be checked. Table 5.2 shows a spread of a factor of 3.5 between members of the same case.
2. **From which reference epoch is the lifetime counted?** From injection, from end of mission, or from end of life (permanent turn-off) change the answer by the length of the disposal phase. For EOSAT-1 that phase is short (days to weeks), but for a spacecraft that drifts down with electric propulsion it can be a year.
3. **Which area, and why?** A lifetime computed with a stowed area, a deployed area or a tumbling average differs by a factor of about five for EOSAT-1 (Chapter 3, §3.4.2: 14.15 years at solar minimum with 0.07 m², 2.69 years with the bus and wings face-on). The report must say which and justify the choice as conservative.
4. **What happens if the disposal does not happen?** The probability of successful disposal is below one by design. The report should state the consequence of the failure branch: for EOSAT-1, natural decay with a median of 4.83 years over a full cycle, or 8.26 years on the dated forecast.

---

## Summary

| Topic | Key points |
|---|---|
| Purpose of the plan | Makes debris requirements visible and checkable inside the project; early, quantitative with assumptions stated, traced to design and cards |
| Documents | SDMP (Annex A of ESSB-ST-U-007), reviewed at PRR, approved at SRR; SDMR (Annex B), from PDR, approved at QAR/FAR and again before extension, at end of mission and before re-entry |
| Content | Mission and system description; eleven implementation and verification items; compliance matrix with status, method, evidence and close-out event |
| Methods | Analysis dominates (DRAMA, DAS; here open scripts as a second route); review of design, test and inspection for passivation functions, releases and materials |
| Lifetime method | Start epochs over a full solar cycle, at least two density models, median against 5 yr (eccentricity below 0.3) |
| EOSAT-1 result | Disposal orbit p50 1.63 yr, p90 3.49 yr: compliant. Natural decay p50 4.83 yr, model-dependent; dated forecast 8.26 yr. Finding L2-DR-02 |
| Extension | One more year costs 8.73 m/s and about 113 thruster starts, and lowers P_disposal from 0.920 to 0.883 |

---

## Problems

1. **Verification methods.** For each of the following requirements, give the verification method, the level (unit, subsystem, system, operations) and the evidence: (a) no object released by design; (b) propulsion can be permanently inhibited by telecommand; (c) the residual lifetime from end of life is below five years; (d) the probability of successful disposal exceeds 0.9; (e) the spacecraft is identifiable within one day of injection.

2. **Assumptions section.** Draft the assumptions section of EOSAT-1's lifetime analysis (half a page), covering the drag area, the density models, the solar cycle, the reference epoch and the attitude after end of life. For each, state whether the assumption is conservative for the five-year rule.

3. **Mission extension.** A one-year extension is proposed at the end of EOSAT-1's two-year mission. List what the SDMR update must reassess, citing ESSB-ST-U-007 clause 5.4.1.2 f and the ESA policy. Using the numbers of section 5.4.2, state the Δv margin and the probability of successful disposal after the extension.

4. **Casualty budget.** At which review must the casualty-risk budget first exist, and at which review is it first used to take a decision? What decision?

5. **A poor report.** An SDMR extract reads: "Using STK with the Jacchia-Roberts atmosphere, the satellite re-enters in 4.6 years, meeting the five-year requirement." List five pieces of information a reviewer needs before accepting the claim.

6. **Lessons from the first ESA projects.** Using Letizia2025SDC9, identify three lessons for a university CubeSat team preparing its first SDMP.

7. **Percentile by hand.** The eleven model-A lifetimes of EOSAT-1's natural decay (B = 77.9 kg/m²) are, in years: 4.955, 4.116, 3.327, 2.667, 2.264, 2.374, 4.708, 7.225, 7.143, 6.558, 5.789. Find the median and the fraction above five years. Would this set alone pass the ESA criterion?

8. **Model dependence.** Repeat Problem 7 with the model-B set: 5.428, 4.503, 3.642, 2.956, 2.583, 2.736, 6.000, 8.008, 7.846, 7.204, 6.352. Combine both sets (22 members) and find the pooled median using linear interpolation between the 11th and 12th sorted values.

### Answers

1. (a) Review of design, system level, mechanism drawings and inspection of the flight model. (b) Test, system level (inhibit command and latch verified on the flight model, including after a power cycle) plus review of the flight-software specification. (c) Analysis, system level, probabilistic lifetime report (WE 5.2). (d) Analysis, system level, reliability block diagram with unit data (Chapter 6). (e) Review of design and operations: GPS commissioning and ephemeris delivery within one day, with the launch provider's deployment data; ESA does not require a demonstration of actual identification.
2. Open answer. Conservative for the five-year rule: the 0.07 m² area (smaller than the ram face), the exclusion of tumbling, model B; not conservative: model A alone, a dated forecast that assumes a strong cycle 26.
3. Reassess the probability of successful disposal, the lifetime with the new end-of-mission epoch, the Δv budget, passivation readiness and the casualty and collision figures. Δv margin 279.8 m/s, but about 961 thruster starts against 109 qualified; P_disposal 0.883.
4. A Phase 0 rough-order budget exists from the start; it is presented at SRR, where it is used to decide between controlled and uncontrolled re-entry.
5. Density model and its version; solar-activity input (fixed value, forecast, or epoch sweep) and percentile; reference epoch (injection, end of mission, end of life); ballistic coefficient with area, mass and C_D and their justification; stop altitude and propagator settings.
6. Open answer; expect early engagement with the approving agent, a reliability case for the disposal chain built from available data, and a passivation case for batteries that cannot be disconnected.
7. Sorted: 2.264, 2.374, 2.667, 3.327, 4.116, 4.708, 4.955, 5.789, 6.558, 7.143, 7.225. Median 4.708 yr (4.71); 4 of 11 above five years (0.36). Passes.
8. Model B median 5.428 yr (5.43): fails. Pooled: 11th and 12th sorted values are 4.708 and 4.955; median 4.83 yr.

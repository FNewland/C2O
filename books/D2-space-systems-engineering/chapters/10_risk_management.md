# Chapter 10 — Risk Management through the Lifecycle

> **Recommended background.** ECSS-M-ST-80C (*Risk management*), clauses 4 and 5; NPR 8000.4C (*Agency Risk Management Procedural Requirements*), Chapter 1; the NASA Risk Management Handbook, Version 2.0, Part 1, for the practice behind both. This chapter continues *Concurrent Spacecraft Design* (D1) Chapter 15, which built a Phase A risk register on a 5 × 5 likelihood–consequence matrix, and uses the budgets of Chapter 7, the disposal trade of Chapter 8, the review campaign of Chapter 9 and the cost model of Chapter 11. D4, *Product Assurance and Reliability*, owns FMECA and dependability; this chapter owns the project risk register and its link to margins and reserves.

At the EOSAT-1 PDR on 15 July 2024 the risk register had seven entries, and one of them was red. The wet mass at Phase B margins was 14.95 kg against a launch allocation of 12.00 kg, and the risk that the spacecraft would not fit its launch slot scored 5 × 4 = 20 on D1's scale. The board accepted the project's plan to raise a request for deviation and negotiate a mission-specific allocation (Chapter 9, worked example 9A). That plan is a risk mitigation, with a cost, a date and an owner, and the register is the place where the project tracks whether it works. This chapter follows the EOSAT-1 register from PDR to the end of life: how the ECSS and NASA processes structure it, how a mitigation plan is written so that progress can be measured, how risks connect to the technical margins and the cost reserve in numbers, how a risk-informed decision differs from a scored list, and why the most damaging risks in the documented failures were organisational.

## Learning objectives

By the end of this chapter, you will be able to:

1. Run the risk management process of ECSS-M-ST-80C (four steps, nine tasks) and NASA's risk-informed decision making and continuous risk management (NPR 8000.4C), and explain where they differ
2. Maintain a risk register with owners, mitigation plans, triggers and planned burn-down (waterfall) charts, and write a risk acceptance with its rationale
3. Connect risks to technical margins, cost reserve and schedule margin quantitatively, using expected monetary value and margin-erosion calculations
4. Carry out a risk-informed decision between alternatives using performance measures that include uncertainty
5. Recognise organisational risk (schedule pressure, reliance on past success, normalisation of deviance) and design countermeasures into a project's plans

---

## 10.1 Risk after Phase A

D1 Chapter 15 established the register at Phase A: risks identified from the concept, scored on a 5 × 5 matrix whose likelihood levels run from remote (below 5 %) to almost certain (above 80 %) and whose consequence levels run from negligible to catastrophic, with four bands (low 1–4, medium 5–9, high 10–15, critical 16–25) and a strategy for each. Several things change once the project is past SRR.

**The register becomes a controlled document with an owner per risk.** In Phase A a risk is a concern. After SRR it is an item with a named owner who has the authority to act on it, a mitigation plan with dated steps, and a planned score after each step. The project reviews the register at a fixed interval (monthly is common for a small project) and at every review gate.

**Risks start to materialise.** A risk is an event that has not yet happened; once it happens it is an issue, handled by the change, nonconformance or anomaly processes of Chapters 6, 13 and 14. The register records the transition and closes the risk. A register that never closes anything has stopped being used to manage the project.

**Risks acquire numbers.** At Phase A the score is a judgement. By PDR most technical risks can be tied to a budget (mass, power, ΔV, link), a schedule path or a cost line, and their consequence can be expressed in kilograms, metres per second, weeks or dollars. Section 10.4 shows how, and why it matters: a score of 12 tells the board where to look, while "the spare thruster starts fall from 75 to 39 if the drag area is the ram-face value" tells it what to decide.

*[Source: D1 §15.2; ECSS-M-ST-80 §5.2]*

---

## 10.2 ECSS-M-ST-80C and NPR 8000.4C

### 10.2.1 The ECSS process: policy, plan, assessment, decision, monitoring

ECSS-M-ST-80C organises risk management as four steps and nine tasks, applied iteratively through the project:

**Table 10.1** — The four steps and nine tasks of the ECSS-M-ST-80C risk management process.

| Step | Tasks |
|---|---|
| 1 Define risk management implementation requirements | 1 Define the risk management policy; 2 Prepare the risk management plan |
| 2 Identify and assess the risks | 3 Identify risk scenarios; 4 Assess the risks |
| 3 Decide and act | 5 Decide if the risks may be accepted; 6 Reduce the risks; 7 Recommend acceptance |
| 4 Monitor, communicate and accept risks | 8 Monitor and communicate the risks; 9 Submit risks for acceptance (return to Task 6 for risks not accepted) |

*[Source: ECSS-M-ST-80 §5.2, Figure 5-2]*

The **policy** (Task 1) is where a project decides its own scales. ECSS-M-ST-80C does not impose numbers. It asks the project to define scoring schemes for severity and likelihood, a risk index scheme that combines them, criteria for the action to be taken at each risk magnitude and the management level at which it is decided, acceptance criteria for individual risks and for the overall risk, and the formats for communicating risk data (§5.2.1.2 e–m). Its example schemes are deliberately illustrative: the example likelihood scale is lettered A to E and expressed as frequencies over projects (from "about 1 in 10 000 or more projects" for A to "certain to occur, one or more times per project" for E), and the example index combines a letter and a severity number into five magnitudes from very low to very high, of which the example treats very low and low as acceptable and medium and above as unacceptable (Figures 5-3 to 5-6).

That last point is easy to miss when moving between D1's matrix and the ECSS example. Table 10.2 places EOSAT-1's PDR risks on both. Mapping D1's likelihood levels 1–5 onto the letters A–E is done here only for illustration (the two scales are anchored differently, one in probability per risk, the other in frequency over projects), but it shows that the ECSS example would call R-02 and R-04 "medium" and still unacceptable, where D1 calls them "high". The words differ; the instruction to act does not.

**Table 10.2** — EOSAT-1 risk register at PDR (X-09) on the D1 scale and, for comparison, in the cell of the ECSS-M-ST-80C example index (likelihood levels 1–5 mapped to A–E for illustration).

| ID | Risk (cause → event → consequence, abridged) | L | C | Score | D1 band | ECSS example cell | ECSS example action |
|---|---|---|---|---|---|---|---|
| R-01 | Phase B mass growth → wet mass exceeds launch allocation → no launch slot without deviation | 5 | 4 | 20 | critical | E4 very high | unacceptable |
| R-02 | Drag above design case → drag make-up uses thruster starts → disposal start reserve eroded | 3 | 4 | 12 | high | C4 medium | unacceptable |
| R-03 | Low solar activity → slower decay after disposal → residual life > 5 yr | 3 | 3 | 9 | medium | C3 low | acceptable |
| R-04 | Imager at TRL 5 at PDR → EM test failure → CDR slip | 3 | 4 | 12 | high | C4 medium | unacceptable |
| R-05 | Single-string magnetometer, gyros, propulsion → unit failure → loss of capability | 2 | 4 | 8 | medium | B4 low | acceptable |
| R-06 | Operator commands continuous imaging at worst beta → battery drained → safe mode, lost data | 2 | 3 | 6 | medium | B3 low | acceptable |
| R-07 | On-board parameter changed without verification → wrong control response → loss of spacecraft (Hitomi pattern) | 2 | 5 | 10 | high | B5 medium | unacceptable |

*[Source: EOSAT1_EXTENSIONS X-09; analysis/ch10_risk_reserve.py; ECSS-M-ST-80 Figures 5-4 to 5-6; D1 §15.2]*

Each risk in Table 10.2 is written as cause, event and consequence. The form forces a mitigation to attack something specific: R-04's cause is the imager's maturity, its event is a failed engineering-model test, and its consequence is a CDR slip; the mitigation that reduces the likelihood (test the EM early) is different from the one that reduces the consequence (a backup imager, or float in the schedule), and the register should say which is being bought.

### 10.2.2 NASA: risk-informed decision making and continuous risk management

NPR 8000.4C divides risk management into two complementary processes. **Risk-informed decision making** (RIDM) applies when a choice is being made between alternatives. It has three parts: identification of alternatives (formulate objectives and a diverse set of performance measures; formulate decision alternatives recognising both risks and opportunities); analysis of alternatives (an integrated analysis of the risk of each alternative, to develop the technical basis for deliberation); and risk-informed alternative selection (deliberate, select an alternative and accept the associated risk, document the decision and its rationale) (§1.2.2.1). **Continuous risk management** (CRM) applies once an alternative is being implemented and manages the risk to the performance requirements that RIDM set. Its steps are identify, analyse, plan, track and control, with communicate and document running through all of them (§1.2.3.2). Risk acceptance is one of the dispositions available at the plan step, and NPR 8000.4C requires that each acceptance decision be assigned to a single responsible, authoritative individual.

*[Source: NPR-8000 §1.2.2–1.2.3; NASA-RMH2]*

The two frameworks fit together without much forcing. ECSS Steps 2 to 4 correspond to CRM; ECSS Task 1 (policy) and NASA's emphasis on performance measures both fix in advance what the project is trying to protect. Where they differ is in RIDM. ECSS-M-ST-80C manages the risks of a chosen baseline and leaves the choice between baselines to the trade-off process (ECSS-E-ST-10C Annex L, Chapter 8). NASA makes the comparison of risk between alternatives a risk management activity in its own right, with the explicit requirement to accept the risk of the chosen alternative at the moment of choice. For a small project the practical consequence is that a trade-off report should end with the risks the decision accepts, named and owned, which is what worked example 10C does for EOSAT-1's disposal approach.

---

## 10.3 The register in use

### 10.3.1 Mitigation plans, triggers and waterfall charts

A mitigation plan is a sequence of actions, each with a date, an owner, a cost and the score the risk is expected to have once it is done. Plotted against time, the planned scores make a step curve that falls from the current score to the accepted residual; this is the **risk waterfall** (or burn-down). It gives the register two things it otherwise lacks: a plan that progress can be measured against, and an early signal when a step slips.

A **trigger** is an observable condition that sets off a planned contingency action. It turns a risk from something the team worries about into something the team watches. Good triggers are measurable quantities with thresholds derived from the budget the risk threatens. For R-02 the threatened budget is the iodine thruster's start count, and the observable is the drag make-up rate measured from orbit determination after commissioning. Each 20-minute arc gives 0.0776 m/s, so the design drag make-up of 15.11 m/s over two years takes 195 starts. With 848 starts available (the count the 1272-cycle life test is to qualify), 500 held for disposal and 78 for the other active-phase manoeuvres, drag make-up can take 270 starts, 1.38 times the design figure. A measured rate above 7.56 × 1.38 = 10.4 m/s per year is the trigger for the contingency (reduce the drag make-up and accept a lower mean altitude, or start the disposal campaign earlier). With the former monopropellant module the same risk threatened the ΔV margin, and the trigger sat at 8.75 m/s per year, 16 % above design. The calculation is Problem 10.2.

*[Source: prop.yaml dV budget; analysis/ch10_risk_reserve.py]*

Figure 10.2 shows the planned waterfalls of the two risks that dominated the EOSAT-1 PDR.

![Figure 10.2](figures/out/fig_d2_10_2_waterfall.png)

**Figure 10.2** — Planned risk waterfalls for R-01 (wet mass against launch allocation) and R-04 (imager TRL) from SRR to launch, on D1's score scale with its bands shaded. Each step is a mitigation action with a date (Table 10.3) [EXTENSION E10-2].

**Table 10.3** — Mitigation steps behind Figure 10.2.

| Risk | Date | Step | L × C after the step |
|---|---|---|---|
| R-01 | 2024-03-18 | SRR: mass growth expected from the propulsion module and imager | 3 × 4 = 12 |
| R-01 | 2024-07-15 | PDR: maturity-weighted estimate 14.95 kg against 12.00 kg | 5 × 4 = 20 |
| R-01 | 2024-09-30 | Request for deviation raised; launch service provider consulted | 4 × 4 = 16 |
| R-01 | 2025-02-03 | Mission-specific allocation agreed in the launch service agreement | 2 × 3 = 6 |
| R-01 | 2026-05-11 | AR: measured wet mass inside the allocation | 1 × 2 = 2 |
| R-04 | 2024-03-18 | SRR: imager at TRL 4 | 4 × 4 = 16 |
| R-04 | 2024-07-15 | PDR: TRL 5, engineering model in build | 3 × 4 = 12 |
| R-04 | 2024-12-16 | EM thermal-vacuum and imaging test passed | 2 × 4 = 8 |
| R-04 | 2025-03-17 | CDR: TRL 6, design frozen | 2 × 3 = 6 |
| R-04 | 2026-01-19 | QR: imager qualified on the protoflight model | 1 × 3 = 3 |

*[Source: EOSAT1_EXTENSIONS.md E10-2]*

R-01's waterfall rises before it falls. The risk was scored 12 at SRR, when the mass growth was expected but not yet estimated, and 20 at PDR, when the maturity-weighted estimate showed how large it was. A rising score here shows the register working: the better estimate revealed a larger risk, and the project changed its plan. What would be a failure is a waterfall that is redrawn after each slip so that it always appears on track; the planned curve is a baseline and, like any baseline, it changes only through a recorded decision.

### 10.3.2 Risk acceptance and residual risk

Acceptance is a decision to stop reducing a risk and carry it. ECSS-M-ST-80C makes it the subject of two tasks (7, recommend acceptance; 9, submit risks for acceptance) and sends risks that are not accepted back to reduction. NPR 8000.4C requires the acceptance to be made by a single accountable individual at a level appropriate to the risk. Either way, an acceptance is a document with five parts: the risk as written in the register; the residual likelihood and consequence after the mitigations already done; the further mitigations considered and why they were not taken (cost, mass, schedule or the absence of any); the conditions under which the acceptance would be reopened (triggers); and the name and signature of the person accepting it.

EOSAT-1's R-05 (single-string magnetometer, gyros and propulsion) is the standard example of an accepted risk on a CubeSat. Redundancy for each unit would cost mass the project does not have (R-01) and volume a 6U cannot give. The acceptance records the residual score (2 × 4 = 8), the mitigations already in the design (the magnetorquer-only Sun hold that needs no gyro, the ability to fine-point on three of four wheels described in O1 Chapter 15), and a trigger: any in-orbit anomaly on one of the three units reopens the risk at the next review. Problem 10.7 asks for the memorandum.

*[Source: ECSS-M-ST-80 §5.2.3.4, §5.2.4; NPR-8000 §1.2.3.2, §3.5]*

---

## 10.4 Risk, margin and reserve

The register, the technical margins and the cost and schedule reserves are three views of the same uncertainty. A margin is held against growth that the project expects but cannot yet locate; a reserve is held against events that may or may not happen; a risk is one such event with an estimated probability and consequence. The systems engineer's job is to keep the three consistent, and that needs numbers.

**Expected monetary value.** For a risk $i$ with probability $p_i$ of occurring and cost impact $C_i$ if it does, the expected monetary value is

$$\mathrm{EMV}_i = p_i\,C_i,$$

and for a set of independent risks the expected total is the sum. The sum is the mean of the distribution of risk cost; the distribution itself is lumpy, because each risk either happens or does not, and its upper percentiles can be far above the mean. To use D1's likelihood levels in this formula, each level is replaced by the midpoint of its probability range: 2.5 %, 12.5 %, 35 %, 65 % and 90 % for levels 1 to 5. The midpoints are a convention; a project with better estimates should use them.

Only some risks carry a development cost. On EOSAT-1 at PDR two do:

- **R-01.** If the mission-specific allocation is not obtained, the spacecraft must move to a slot with a higher mass limit. The series baseline places EOSAT-1 in an EXOpod Nova 6UXL slot whose limit it meets; the cost of moving from a standard 6U price to such a slot is taken here as 15 % of the 615 kCAD launch line, 92.2 kCAD [ASSUMPTION E10-1]. With likelihood level 5 (90 %), EMV = 83.0 kCAD.
- **R-04.** If the imager engineering model fails its test, the project re-spins the EM (60 kCAD [ASSUMPTION E10-1]) and slips three months. A slip in Phases B–D costs the burn rate of the development team, which for EOSAT-1 is the 1 256 kCAD development budget over 31 months, 40.5 kCAD per month. The impact is 60 + 3 × 40.5 = 181.5 kCAD; at likelihood level 3 (35 %), EMV = 63.5 kCAD.

The total is 146.6 kCAD. Chapter 11's cost Monte Carlo gives a reserve of 135.4 kCAD between P50 and P80 (P50 2 126 kCAD, P80 2 261 kCAD). The discrete-risk EMV is 108 % of that reserve.

*[Source: analysis/ch10_risk_reserve.py; NUMBERS H4, H5]*

The cause of the finding lies in what each number measures. The Monte Carlo reserve of Chapter 11 comes from the spread of each cost line around its estimate: the uncertainty in what a known piece of work will cost. The discrete risks are events that are not in the estimate at all: an EM re-spin is not a line of the bottom-up. NASA's cost estimating handbook treats the two together in a risk-informed cost analysis, and the P80 − P50 gap of an estimate that leaves discrete risks out understates the reserve the project needs. A Monte Carlo of the two discrete risks alone (200 000 draws) confirms the mean (146.9 kCAD) and shows how lumpy the distribution is: its 80th percentile is 273.8 kCAD, because the chance that both risks occur is 0.9 × 0.35 = 0.315. The board's response at PDR should be to hold a reserve that covers the estimating uncertainty and the discrete risks, and to release it as the risks retire. By CDR, with R-01 and R-04 both reduced to likelihood 2, the discrete-risk EMV falls to 34.2 kCAD, 25 % of the estimating reserve, and the reserve is no longer under strain. The finding is recorded as **D2-DR-10** (Appendix G).

**Mitigation economics.** A mitigation is worth buying on cost alone when the EMV it removes exceeds what it costs. For R-04, testing the imager EM in thermal vacuum before PDR would have cost about 45 kCAD [ASSUMPTION E10-1] and reduced the likelihood from level 3 to level 2. The EMV removed is (0.35 − 0.125) × 181.5 = 40.8 kCAD: on cost alone the test is slightly unprofitable, by 4.2 kCAD. But it also removes 0.225 × 3 = 0.67 months of expected slip, and Chapter 11 shows that EOSAT-1 carries only 8 weeks (1.8 months) of schedule margin before its delivery date for a launch that will not wait. A third of a month of expected slip against so little margin is worth more than its cost-rate equivalent, because exceeding the margin means missing the launch, which costs far more than a longer payroll. EMV is a decision aid; when the consequence is a step (a missed launch slot) rather than a slope (a longer payroll), it must be supplemented by the schedule view.

**Margins as risk buffers.** The technical margins of Chapter 7 are reserves of the same kind, held in physical units. R-02 threatened the ΔV margin while EOSAT-1 carried its monopropellant module: 64.1 m/s required against 66.9 m/s, a margin of +2.78 m/s that drag at 1.5 times the design case turned into −5.94 m/s. With the iodine thruster its consequence is computed in starts. The deterministic ΔV budget is 56.93 m/s, of which drag make-up is 15.11 m/s; required ΔV under the project's policy is 56.93 × 1.155 = 65.75 m/s against 354.3 m/s, and even drag at 1.5 times the design case leaves +279.85 m/s. The same excursion, though, leaves the start count 23 short of the 500-start reserve, where the design case leaves 75 to spare. More pointedly, the series baseline records that the configured drag area of 0.07 m² is smaller than the spacecraft's body ram face of 0.0827 m² (S5, *Spacecraft Propulsion and Orbit Control*, owns the corrected orbit-average value). If the ram-face value applied, drag make-up would scale by 0.0827/0.07 = 1.181, required ΔV would become 68.92 m/s (margin +285.41 m/s), and the spare starts would fall from 75 to 39; with the former module the margin would have become −0.38 m/s. The same correction shortens the decay times by the inverse factor, 0.846, which helps the disposal (residual life after the burn at solar minimum falls from 4.2 to 3.56 years) and hurts the drag make-up. R-02's likelihood of 3 ("possible") is therefore optimistic until S5 rules and the life test reports: correcting one input known to be low halves the spare starts, and the 848 starts themselves rest on a test not yet run (S5-DR-16). This is recorded as **D2-DR-11**, with the recommendation that R-02 be raised to likelihood 4 until the drag area is settled and the life test has qualified the start count.

*[Source: prop.yaml dV budget; EOSAT1_SERIES_BASELINE (drag area); analysis/ch10_risk_reserve.py]*

**Schedule.** The schedule reserve is the margin between the planned end of a path and the date it must finish (Chapter 11). Each risk with a schedule consequence draws on it. The expected schedule draw of a set of risks, $\sum p_i\,\Delta t_i$, is the schedule analogue of EMV and, like EMV, its mean hides a lumpy distribution: R-04's three months has a 35 % chance of occurring at PDR and would by itself exceed EOSAT-1's 1.8-month margin.

---

## 10.5 Organisational risk: Columbia and the safety culture

The risks in Table 10.2 are technical and programmatic. The investigations of Chapter 16 show that the risks which turned problems into losses were often organisational, and that they were visible beforehand to anyone looking for them.

The Columbia Accident Investigation Board found the physical cause of the loss of Columbia on 1 February 2003 in a piece of insulating foam that separated from the left bipod ramp of the external tank 81.7 seconds after launch and struck the leading edge of the left wing [CAIB]. It then found the organisational causes rooted in the Shuttle Program's history and culture, including resource constraints, fluctuating priorities, schedule pressures and the mischaracterisation of the Shuttle as operational rather than developmental. Among the cultural traits and practices it found detrimental to safety was reliance on past success as a substitute for sound engineering practice, such as testing to understand why systems were not performing as required, together with organisational barriers that prevented effective communication of critical safety information. The board judged the management practices to be as much a cause of the accident as the foam. Its Chapter 8 discusses the normalisation of deviance: the process by which a departure from the design intent (foam shedding, which the design did not allow) becomes, after repeated flights without loss, an accepted and then an expected condition.

*[Source: CAIB Volume I, pp. 9–10 and Chapter 8]*

The Mars Program Independent Assessment Team found a different organisational risk in the losses of Mars Climate Orbiter and Mars Polar Lander: with cost, schedule and the launch date fixed, margin was the only variable left, and the Mars '98 project was underfunded by at least 30 % [MPIAT]. The team's point applies directly to a CubeSat whose launch slot is fixed and whose budget is a grant: when the constraints are fixed, every surprise is paid from margins, and the margins run out unnoticed unless someone tracks them.

*[Source: MPIAT summary report]*

These are not risks that a 5 × 5 matrix captures well, because their likelihood is not estimated by anyone inside the organisation that suffers them. Countermeasures have to be structural:

- **Write the precursors into the register as risks.** "Schedule pressure leads the team to shorten a test or a review" is a legitimate risk with a cause, an event and a consequence. So is "an anomaly that recurs without loss comes to be treated as normal". Writing them down gives them an owner and a trigger (for example: any review period shortened below its sized duration, §9.2.2; any anomaly recurring three times without a closed investigation).
- **Track margins against a policy and report them at every review.** MPIAT's lesson is that margin erosion under fixed constraints is invisible unless margin history is plotted (Chapter 7 §7.7).
- **Give dissent a channel that does not depend on the chain of command.** ECSS-Q-ST-10C makes product assurance independent of project management for this reason (Chapter 3), and ECSS-M-ST-10-01C puts reviewers with no project involvement on every review team.
- **Treat "it worked last time" as a claim needing evidence.** The Genesis board's finding on heritage (Chapter 9 §9.7) and CAIB's on past success are the same finding in two programmes.

For EOSAT-1, R-07 is the organisational risk the register already holds: a parameter change in flight made without verification on the simulator, the pattern of the Hitomi loss [HITOMI]. Its likelihood is low only if the in-flight change process of Chapter 14 is followed every time, including the times when the team is tired and the change looks trivial.

---

## 10.6 EOSAT-1's risks from PDR to ELR

### 10.6.1 Worked example 10A: the register and its burn-down from PDR to CDR

**Inputs.** The X-09 register (Table 10.2); the mitigation plans of Table 10.3; the CDR scores [EXTENSION E10-1]: R-01 reduced to 2 × 3 after the allocation was agreed; R-04 reduced to 2 × 3 after the EM test and the CDR; the others unchanged.

**Method.** Plot each risk on the 5 × 5 matrix at PDR and CDR (Figure 10.1); sum the scores as a crude index of total exposure; check each band against D1's strategy.

![Figure 10.1](figures/out/fig_d2_10_1_matrix.png)

**Figure 10.1** — EOSAT-1 risks on D1's 5 × 5 matrix at PDR (filled) and, for the two risks that moved, at CDR (open), with the four bands shaded.

**Result.** At PDR the register holds one critical, three high and three medium risks; the sum of scores is 77. At CDR it holds no critical risk, two high (R-02, R-07) and five medium; the sum is 57. D1's strategies say that high risks need active mitigation: R-07's mitigation is the in-flight change procedure (Chapter 14), which can only be verified at the ORR, and R-02's needs the S5 ruling on drag area (D2-DR-11). Neither can be closed by CDR, and both should appear as open items in the CDR data pack with their dates.

**Sanity check.** The fall in total score (77 to 57) comes entirely from R-01 and R-04 (each 20 → 6 and 12 → 6, a reduction of 14 + 6 = 20), which are the two risks with funded mitigation plans. A register whose score falls without any mitigation step having been completed would be a sign that the scores are being adjusted rather than earned.

### 10.6.2 Worked example 10B: expected cost of risk against the cost reserve

**Inputs.** Probabilities from D1's likelihood midpoints; cost impacts for R-01 (92.2 kCAD) and R-04 (181.5 kCAD) as derived in §10.4 [ASSUMPTION E10-1]; the cost reserve P80 − P50 = 135.4 kCAD from H4; the burn rate 40.5 kCAD per month from H5.

**Method.** EMV per risk at PDR and CDR; comparison with the reserve; Monte Carlo of the discrete risks as an independent check of the mean.

**Result.**

**Table 10.4** — Expected monetary value of the two cost-bearing discrete risks at PDR against the estimating reserve.

| | R-01 | R-04 | Total | Share of P80 − P50 reserve |
|---|---|---|---|---|
| Cost impact if it occurs (kCAD) | 92.2 | 181.5 | — | — |
| Probability at PDR | 0.90 | 0.35 | — | — |
| EMV at PDR (kCAD) | 83.0 | 63.5 | 146.6 | 108 % |
| Probability at CDR | 0.125 | 0.125 | — | — |
| EMV at CDR (kCAD) | 11.5 | 22.7 | 34.2 | 25 % |

At PDR the expected cost of the two discrete risks exceeds the estimating reserve. The project should hold, at PDR, a reserve that covers both: for example the P80 of the estimate plus the discrete-risk EMV, 2 261 + 147 = 2 408 kCAD in round numbers, releasing the discrete part as the risks retire.

**Sanity check.** The Monte Carlo mean of the discrete-risk cost (146.9 kCAD) agrees with the closed-form EMV (146.6 kCAD) to 0.2 %. A limiting case confirms the sense of the comparison: if both risks were certain the cost would be 273.8 kCAD, twice the reserve; if both were remote (2.5 %) it would be 6.8 kCAD, a few percent of it. The PDR value lies where it should, between the two and nearer the upper end, because R-01 is nearly certain.

### 10.6.3 Worked example 10C: a risk-informed decision on the disposal approach

**Inputs.** Chapter 8, worked example 8B, ran a weighted-score trade on the disposal approach. Here the same decision is taken as NPR 8000.4C's RIDM asks, by comparing performance measures with their uncertainty. The alternatives are:

- **A1, propulsive perigee lowering (the baseline).** The disposal campaign, 34.32 m/s impulsive flown as about 459 iodine arcs over 30 days (35.60 m/s with the arc losses), lowers the perigee from 513 km to 390 km. prop.yaml gives the residual lifetime as 1.5 years at mean solar activity and 4.2 years at solar minimum (its CIRA-72-scaled model), and quotes an NRLMSIS 2.1 cross-check under a sustained F10.7 = 70 of 7.2 years.
- **A2, a deployable drag device**, sized to give the same 4.2-year residual lifetime at solar minimum as A1 under prop.yaml's model.
- **A3, natural decay** from 513 km: 5.0 years at mean activity and 14.2 years at solar minimum, with 33 years under a sustained F10.7 = 70 (prop.yaml).

**Method.** prop.yaml's decay model integrates $\mathrm{d}a/\mathrm{d}t = -\rho v a / B$ with $\rho$ a function of altitude only and $B = m/(C_D A)$ the ballistic coefficient. Separating variables gives the lifetime as

$$t_{life} = B \int_{a_{end}}^{a_0} \frac{\mathrm{d}a}{\rho(a)\,v(a)\,a},$$

so for a given starting orbit and atmosphere the lifetime is exactly proportional to $B$. A drag device that brings A3's 14.2 years to 4.2 years must reduce $B$ by the same ratio: from 77.9 kg/m² to 23.04 kg/m². With $C_D = 2.2$ (aocs.yaml) and the configured area of 0.07 m² (which reproduces $B$ = 77.9 kg/m² at 12.0 kg), and a device mass of 0.30 kg [ASSUMPTION E10-3], the total drag area must be 0.243 m², so the device adds 0.173 m², 2.47 times the spacecraft's own area (the total is 3.47 times it). The same proportionality transfers each lifetime of A3 to A2 under the other atmosphere cases. The ΔV margins follow from the EOSAT-1 rule with and without the disposal line.

**Result.**

**Table 10.5** — Disposal alternatives for EOSAT-1: residual lifetime and ΔV margin for propulsive disposal, a drag device and natural decay.

| Performance measure | A1 propulsive | A2 drag device | A3 natural decay |
|---|---|---|---|
| Residual life, mean solar activity (yr) | 1.5 | 1.5 | 5.0 |
| Residual life, solar minimum, CIRA-scaled (yr) | 4.2 | 4.2 | 14.2 |
| Residual life, sustained F10.7 = 70 bound (yr) | 7.2 | 9.8 | 33.0 |
| ΔV margin, EOSAT-1 rule (m/s) | +288.6 | +329.7 | +329.7 |
| Thruster starts used at end of life | 459 | 0 | 0 |
| Wet mass (kg) | 12.38 | 12.68 | 12.38 |
| Depends on at end of life | iodine thruster (one thruster with two neutralisers, R-05), attitude for retrograde arcs, power for 459 arcs over 30 days | device deployment mechanism after 2 years in orbit | nothing |
| Meets the 5-year rule at solar minimum | yes | yes | no |

**Deliberation and selection.** A3 fails the regulatory requirement under the solar-minimum case and is eliminated. Between A1 and A2 the measures pull in opposite directions. A2 frees the 459 starts that A1 consumes, more than half of the mission's 848, and removes the end-of-life dependence on a single thruster, but adds 0.30 kg to a spacecraft whose mass is its critical risk (R-01) and a deployment mechanism that must work after two years in orbit. The uncertainty row decides it. Sized to the same nominal solar-minimum lifetime, A2 is less tolerant of the atmosphere model: under the sustained low-activity bound A2 gives 9.8 years against A1's 7.2. A1 lowers the perigee into denser air, where the density uncertainty matters less to the lifetime; A2 starts its decay at 513 km, where it matters more. The project selects **A1** and records the risks it accepts: R-03 (residual life above five years if solar activity stays low, already in the register), the end-of-life dependence on the propulsion module (added to R-05's acceptance), and the erosion of the start reserve by drag (R-02), with the prop.yaml rule that 40 m/s, 170 h of firing and 500 starts are reserved from mid-mission as the control.

**Sanity check.** The $t \propto B$ scaling is exact within the stated model, as the integral shows, and the area it gives is consistent with the configuration (the configured area of 0.07 m² is recovered from $B$, $m$ and $C_D$ to four figures). A2's mean-activity lifetime of 1.5 years equals A1's to the precision shown, which is a coincidence of the two models' numbers (14.2/4.2 and 5.0/1.5 are both close to 3.4) and a useful reminder that equal nominal results can hide unequal sensitivities. The selection agrees with the configuration ruling of 2026-10-30 recorded in prop.yaml, which Chapter 6 treats as an engineering change.

---

## Summary

After Phase A the risk register becomes a controlled list of cause–event–consequence statements, each with an owner, a dated mitigation plan, a planned waterfall and, where possible, a trigger derived from the budget it threatens. ECSS-M-ST-80C structures the process as four steps and nine tasks and leaves the scales to the project's policy; NPR 8000.4C pairs continuous risk management of a baseline with risk-informed decision making between alternatives, and asks for each acceptance to be owned by one person. Risks, margins and reserves describe the same uncertainty and must be kept consistent in numbers. For EOSAT-1 at PDR, the expected cost of the two cost-bearing risks (146.6 kCAD) exceeds the 135.4 kCAD estimating reserve, so the reserve must cover discrete risks as well as estimating spread; by CDR the risks have retired to 34.2 kCAD. With the ram-face drag area the spare thruster starts fall from 75 to 39, and with the former monopropellant module the ΔV margin turned negative (−0.38 m/s), so R-02 is more likely than the register says. A risk-informed comparison of disposal alternatives selects the propulsive burn because it is more tolerant of atmosphere-model uncertainty than a drag device sized to the same nominal lifetime. The documented failures add a class of risk the matrix handles badly: schedule pressure, reliance on past success and normalised deviance, which need structural countermeasures written into the plans.

---

## Problems

**10.1** **Scoring.** Score and band, on D1's scale, five new EOSAT-1 risks: (a) star tracker supplier late, L4 C3; (b) shorted battery cell in orbit, L2 C5; (c) launch delayed by the provider, L1 C4; (d) ground station contract lapses, L3 C2; (e) software build tool licence expires, L5 C2. *Answer: (a) 12 high; (b) 10 high; (c) 4 low; (d) 6 medium; (e) 10 high.*

**10.2** **A trigger for R-02.** EOSAT-1's iodine thruster gives 0.0776 m/s per 20-minute arc, one start per arc. With 848 starts available, a disposal reserve of 500, 78 starts for the active-phase manoeuvres other than drag make-up and a design drag make-up of 15.11 m/s over two years, find the measured drag make-up rate (m/s per year) at which the start reserve is reached, and express it as a ratio to the design rate. Then show that the ΔV margin under the EOSAT-1 rule is not the binding quantity. *Answer: design drag make-up takes 15.11/0.0776 = 195 starts; (848 − 500 − 78)/195 = 1.38, so the trigger is 7.56 × 1.38 = 10.4 m/s per year. The ΔV margin, +288.6 m/s, is used up only by (354.3/1.155 − 56.93)/15.11 + 1 = 17.5 times the design drag.*

**10.3** **EMV with a different burn rate.** If EOSAT-1's development burn rate were 50 kCAD per month, what would R-04's cost impact and PDR EMV be? *Answer: 60 + 3 × 50 = 210 kCAD; EMV 0.35 × 210 = 73.5 kCAD.*

**10.4** **Exposure against reserve.** Add R-08 (shorted battery cell found in acceptance testing, cell-pack rework 40 kCAD, likelihood level 2) to the PDR cost-bearing risks. What is the new total EMV and its share of the 135.4 kCAD reserve? *Answer: R-08 EMV 0.125 × 40 = 5.0 kCAD; total 151.6 kCAD, 112 % of the reserve.*

**10.5** **RIDM sensitivity.** Repeat the A2 sizing of worked example 10C with a device mass of 0.50 kg. What total drag area and device area are needed, and what is the wet mass? *Answer: A = 12.5/(2.2 × 23.04) = 0.247 m²; device 0.177 m²; wet mass 12.88 kg.*

**10.6** **Organisational precursors.** Read CAIB Volume I, Chapter 6 §6.1 on foam shedding before STS-107. List three events that a risk register written as in §10.5 should have captured as precursors, and write a trigger for one of them. *Answer: any three of the documented foam-loss events on earlier flights, the reclassification of foam loss as an accepted in-family event, and the handling of debris-strike imagery requests; a trigger such as "a debris or anomaly report recurs on a third flight without a closed root-cause investigation" reopens the risk at programme level.*

**10.7** **Risk acceptance memorandum.** Write the acceptance for R-05 (single-string magnetometer, gyros and propulsion) with the five parts of §10.3.2, including the end-of-life propulsion dependence that worked example 10C added. *Answer: the memorandum should state the risk, the residual 2 × 4 = 8, the mitigations in the design (magnetorquer Sun hold, three-wheel fine pointing), the redundancy rejected for mass and volume (R-01), triggers (any anomaly on the three units, including a neutraliser failure; the start count reaching the 500-start reserve), and the accepting individual.*

**10.8** **Student team register.** A 3U university CubeSat team has 12 students, a fixed launch in 14 months and no propulsion. Write five cause–event–consequence risks, at least one of them organisational, score them on D1's scale and give each a trigger. *Answer: open; a good answer includes team turnover at term end (organisational), late radio licence, battery procurement, deployer interface, and software not ready for the end-to-end test, each with a measurable trigger.*

---

## References

- [ECSS-M-ST-80] ECSS, *Space project management — Risk management*, ECSS-M-ST-80C, 31 July 2008.
- [NPR-8000] NASA, *Agency Risk Management Procedural Requirements*, NPR 8000.4C, 2022.
- [NASA-RMH2] Dezfuli, H. et al., *NASA Risk Management Handbook, Version 2.0, Part 1*, NASA/SP-20240014019, 2024.
- [NASA-CEH] NASA OCFO, *NASA Cost Estimating Handbook*, Version 4.0, 2015.
- [ECSS-Q-ST-10] ECSS, *Space product assurance — Product assurance management*, ECSS-Q-ST-10C Rev.1, 2016.
- [ECSS-M-ST-10-01] ECSS, *Organization and conduct of reviews*, ECSS-M-ST-10-01C, 2008.
- [CAIB] Columbia Accident Investigation Board, *Report*, Volume I, August 2003.
- [MPIAT] Young, T. (chair), *Mars Program Independent Assessment Team Summary Report*, NASA, 2000.
- [HITOMI] JAXA, *Hitomi Experience Report*, 2016.
- [EOSAT1_SERIES_BASELINE] Series editor, *EOSAT-1 series baseline*, books/kit, 1 December 2026.
- [D1] Newland, F., *Concurrent Spacecraft Design*, Chapter 15.
- [O1] Newland, F., *Spacecraft Mission Operations*, Chapters 15 and 19.

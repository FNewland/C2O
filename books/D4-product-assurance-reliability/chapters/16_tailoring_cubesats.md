# Chapter 16 — Tailoring Product Assurance for CubeSats

> **Recommended background.** Chapters 2–4 (reliability functions, block diagrams and the limits of prediction), Chapter 7 (functional test time against infant mortality), Chapter 15 (records and the critical-item list). ECSS-Q-ST-10C Rev.1 (product assurance management and its pre-tailoring matrix) and the open census studies of small-satellite failures cited below. D2, *Space Systems Engineering*, treats tailoring of the whole standards set; this chapter treats the product assurance branch.

The ECSS product assurance standards were written for spacecraft that cost hundreds of millions of euros, carry instruments nobody can replace, and are built by organisations with a quality department larger than a CubeSat team. Applied in full to a 6U university mission, they would consume the schedule and the budget before the first board was soldered. Applied not at all, they leave the mission to luck, and the open record shows how often luck runs out. Tailoring is the work of deciding, requirement by requirement, what a project keeps, what it adapts and what it drops, and of writing down why. This chapter does that work from evidence. It reviews what the census and survival studies say about CubeSat failures and how far their numbers can be trusted, relates the dominant failure causes to the PA activities that address them, compares redundancy and functional test time as ways of buying reliability on EOSAT-1, and ends with EOSAT-1's tailoring matrix and the requirements it implies.

## Learning objectives

By the end of this chapter, you will be able to:

1. Summarise the open evidence on CubeSat and small-satellite failure rates, including its sources, its definitions and its statistical limits.
2. Relate the dominant failure causes (failures to make contact, functional-integration errors, power and communications) to the PA activities that address them.
3. Tailor the ECSS-Q branch for a CubeSat, keeping the activities whose evidence is strongest and stating what is dropped.
4. Compare redundancy and functional test time as ways of buying reliability, with numbers, and state the assumptions behind the comparison.
5. Write EOSAT-1's tailored PA requirements and defend them at a review.

---

## 16.1 What the record shows

### 16.1.1 Census studies

The first systematic look at CubeSat outcomes was Swartwout's study of the first hundred CubeSats, published in 2013. Its findings frame most later work. Nine of the first 13 CubeSats failed to achieve their mission, and only 8 of the first 36 survived launch and operated successfully, with 14 lost together on one launch failure in 2006. Of 34 failed missions, 27 were university-led; nearly half of the university missions that reached orbit failed, against fewer than 20 % of industry-led missions. A third of all failed missions were never contacted after launch [SWARTWOUT-2013].

*[Source: SWARTWOUT-2013, §2.5–2.6.]*

Jacklin's NASA study widened the scope to small satellites launched from 2000 to 2016 and found 41.3 % failed or partly failed. Split by period, the fraction rose from 28.6 % of 139 missions in 2000–2008 to 42.6 % of 383 in 2009–2016, and 6.1 % of all missions were lost to launch failures. Jacklin presumed a mission had failed when no post-launch publication of its results could be found, a choice that pushes the fraction up [JACKLIN-2019]. Kaminskiy's analysis for NASA Goddard found a launch success of 0.646 (62 of 96 CubeSats in his set) [KAMINSKIY-GSFC-2015]. Villela and colleagues, working towards the thousandth CubeSat, found about 75 % success when launch failures are excluded, treated the outcomes as binomial, and reported an improving trend [VILLELA-2019]. Langer and Bouwmeester analysed 178 CubeSats, fitted Weibull and mixed-Weibull models, examined the dead-on-arrival cases and compared the data with what developers believed about their own reliability [LANGER-BOUWMEESTER-2016].

### 16.1.2 Survival analyses

Census fractions say how many missions failed; survival analysis says when. Kaminskiy's non-parametric Kaplan–Meier estimate puts the median life of a launched CubeSat at 110 days, and his Weibull fit gives a shape parameter $\beta = 0.54$ and a scale $\eta = 200.25$ days [KAMINSKIY-GSFC-2015]. Chapter 2 showed what those numbers mean: a hazard that falls with time, a first-year survival of 0.251, and a hazard at 30 days 3.2 times that at a year (NUMBERS.md, H3). The same fit gives a first-month survival of 0.699 and a three-year survival of 0.082. A shape parameter well below one is the signature of infant mortality: defects present at launch that show themselves early, after which the survivors fail more slowly.

### 16.1.3 Causes and the dead-on-arrival problem

Swartwout examined the failure reports and found a common thread in almost half of the failures: configuration or interface failures between the communications hardware (27 % of failures), the power subsystem (14 %) and the flight processor (6 %), with examples such as batteries or solar panels not connected properly to the power bus, insufficient power to run the transmitter at the level needed to close the link, and unrecoverable processor errors. He called these failures of functional integration, meaning the spacecraft was not operated in a flight-equivalent state before launch, and argued that a large fraction of the no-contact failures belong in the same class. He put two factors forward from conversations with project managers: a belief that system-level design, component design and component assembly are the main obstacles, so that integration will be quick; and schedules that leave no margin for system-level functional testing at the end of development [SWARTWOUT-2013].

The dead-on-arrival problem follows. A CubeSat that is never heard from tells its team nothing about why. The no-contact failures are the most common single category and the least informative, and every PA activity that raises the chance of hearing the spacecraft (a beacon on an always-on line, power-safe start-up, a tested deployment sequence) also raises the chance of learning from whatever goes wrong next.

---

## 16.2 Limits of the evidence

The numbers in §16.1 disagree with each other, and they are supposed to. Before using any of them, a PA engineer has to know what each one measures. Figure 16.1 puts them side by side with their definitions.

![Figure 16.1](figures/out/fig_d4_16_1_census.png)

**Figure 16.1** — What the open census and survival studies report, each with its own definition, with 95 % Wilson intervals where the counts are published. Grey points are model values or reported percentages without published counts.

*[Source: SWARTWOUT-2013; KAMINSKIY-GSFC-2015; JACKLIN-2019; VILLELA-2019; intervals by `analysis/ch16_redundancy_vs_test.py`.]*

The following limits apply to all of them.

1. **Definitions differ.** "Failed" can mean launch failure, no contact, failure to meet the mission objectives, or partial failure; "success" can be counted from launch or from deployment. Villela's 75 % excludes launch failures; Jacklin's 42.6 % includes partial failures and launch failures; Kaminskiy's first-year survival is conditional on a successful launch.
2. **Ascertainment.** Industry missions publish less. Swartwout notes that failed industry missions may not have been identified; Jacklin's rule of presuming failure where nothing was published pushes the other way. Neither bias has a known size.
3. **Small samples.** The first 13 CubeSats give a failure fraction of 0.692 with a Wilson 95 % interval from 0.424 to 0.873, a range too wide to support much. Even Jacklin's 383 missions give a half-width of about 0.05.
4. **Mixed populations.** The studies pool 1U educational satellites and 6U science missions, university and industry teams, first flights and fifth flights of a design. A fitted Weibull describes that mixture, and no single spacecraft in it need follow the fitted curve.
5. **Trend and change.** The population changes as teams learn. Jacklin's rise from 28.6 % to 42.6 % is significant: with 40 of 139 and 163 of 383 failures, a two-proportion test gives $z = 2.85$ and a two-sided $p = 0.0043$. The rise coincides with the growth of CubeSat launches in the later period and does not show that any given team got worse.

Alanazi and Straub's survey of 35 CubeSat teams shows the statistical problem from the other side [ALANAZI-STRAUB-2018]. With 35 respondents, a proportion near one half carries a Wilson 95 % half-width of 0.157, so only large differences between groups of teams (for example, those that used a practice and those that did not) can be distinguished from noise. A study that wanted to show that a PA practice reduces failures by ten percentage points would need samples several times larger than any team survey so far. The practical conclusion is that the evidence can rank the causes of failure and the order of magnitude of the rates; it cannot yet measure the benefit of individual PA activities, and tailoring decisions rest on mechanism (what failure does this activity prevent?) as much as on statistics.

---

## 16.3 What to keep, what to drop

### 16.3.1 The principle

ECSS standards are written to be tailored. ECSS-Q-ST-10C Rev.1 states that it may be tailored for the specific characteristics and constraints of a project, and its clause 6 gives a pre-tailoring matrix that marks each requirement as applicable, applicable with a comment, to be decided case by case, or not applicable, for each of nine space product types [ECSS-Q-ST-10C-R1]. The project's tailoring starts from that matrix and records each further change with its reason.

The evidence of §16.1 suggests where a small mission's PA effort pays most:

- **Functional integration and system test.** Swartwout's integration failures and the β < 1 survival curve both point at defects present at launch. The activities that find them are powered system-level functional testing in a flight-like configuration, end-to-end tests of power-up, deployment and first contact, and the records that show those tests happened (Chapters 7, 13 and 15).
- **Power and communications.** These dominate the attributed failures. The FMECA of Chapter 5, the derating of Chapter 10, the harness work of Chapter 13 and the beacon and inhibit design of Chapter 8 all fall here.
- **Configuration data and fault protection.** Chapter 14 showed how much of a small spacecraft's behaviour lives in tables, and how often the tables are wrong.
- **Parts for the units nothing can back up.** The NASA Engineering and Safety Center's report on commercial parts concludes that part quality dominates reliability for long missions and that board- or box-level testing does not replace part screening [NASA-TM-2014-218261]. On a CubeSat that budget goes to the units whose failure ends the mission with no spare, as EOSAT-1's parts policy (X5) does.

The activities that matter least on a small mission are the ones aimed at absolute reliability numbers: detailed parts-stress predictions for every board, formal availability analysis, and full document sets whose value is contractual rather than technical. Chapter 4 showed that the prediction is still worth doing to compare architectures; it is not worth refining to the third decimal place.

### 16.3.2 What dropping means

Dropping a requirement does not drop the risk it addressed. Each line of a tailoring matrix that says "dropped" or "tailored" should name the risk that the original requirement controlled and say where that risk now goes: to another activity, to the risk register as accepted, or to the operations team as a constraint. A matrix that drops requirements without saying this is a list of omissions, and a review board will treat it as one.

---

## 16.4 Redundancy or test time?

### 16.4.1 The question

A small team has a fixed amount of mass, power, money and time. It can spend some of them on redundancy: a second unit for a function whose loss ends the mission. Or it can spend them on functional test time: hours of the integrated spacecraft running in a flight-like configuration, which find the defects that cause early failures. The two act on different failure mechanisms. Redundancy protects against random failures of a unit during the mission, the constant-rate failures of Chapter 3's block diagram. Test time removes defects present at delivery, the early failures that the field data show dominate CubeSat losses. Which buys more depends on which mechanism dominates, and the evidence says early failures do.

### 16.4.2 Two models and a composite measure

**Redundancy, from the block diagram.** Chapter 3's mission-success RBD gives EOSAT-1 $R(3\,\mathrm{y}) = 0.830$ with its cold spares and 0.629 single-string (NUMBERS.md, H1). The magnetometer is the largest single contributor to unreliability (0.026 at three years). Adding a second magnetometer as a cold spare, at the same 1000 FIT and the same dormant ratio of 0.1 (X2, X3), changes that block from $e^{-\lambda T} = 0.97404$ to the cold-pair value of Chapter 3, a ratio of 1.02626 at three years. The system reliability rises from 0.830 to 0.852. A hot pair gives the same result to three decimals.

**Test time, from Chapter 7.** Chapter 7's equivalent-age model (§7.7) credits each hour of powered system test as $k$ hours of orbit age, so $h$ hours advance the spacecraft along the field survival curve by $a = k h / 24$ days, where $k$ is the test effectiveness of ground test relative to time in orbit (1 if an hour on the flatsat finds early defects as fast as an hour in orbit, less if it does not). Survival over a window $w$ after launch is then

$$R(w \mid h) = \exp\!\left[-\left(\frac{a + w}{\eta}\right)^{\beta} + \left(\frac{a}{\eta}\right)^{\beta}\right],\qquad a = \frac{k h}{24}\ \mathrm{d},$$

with the GSFC values $\beta = 0.54$ and $\eta = 200.25$ d. With no test, $R$ over 30 days, one year and three years is 0.699, 0.251 and 0.082. Table 16.1 shows the effect of test hours.

**Table 16.1** — Survival over the first month, first year and three years after launch against hours of powered system functional test, for three values of the test effectiveness $k$ (Chapter 7 equivalent-age model on the GSFC Weibull).

| $k$ | Test hours | $R$(30 d) | $R$(1 y) | $R$(3 y) |
|---|---|---|---|---|
| — | 0 | 0.699 | 0.251 | 0.082 |
| 1.0 | 500 | 0.833 | 0.323 | 0.107 |
| 1.0 | 2000 | 0.894 | 0.397 | 0.138 |
| 0.5 | 500 | 0.804 | 0.301 | 0.099 |
| 0.5 | 2000 | 0.864 | 0.354 | 0.119 |
| 0.25 | 500 | 0.777 | 0.285 | 0.093 |
| 0.25 | 2000 | 0.833 | 0.323 | 0.107 |

*[Source: `analysis/ch16_redundancy_vs_test.py`, which imports the model of `analysis/ch07_life_test.py`; KAMINSKIY-GSFC-2015.]*

**A common measure.** The two models measure different things, so comparing them needs an assumption. This chapter assumes that the GSFC Weibull describes the field survival of a CubeSat of EOSAT-1's class with its baseline architecture, and that an architecture change scales that survival by the ratio of the RBD reliabilities at the same time, treating the early-failure and random-failure mechanisms as independent. Under that assumption the gain from any change is a ratio, and the two kinds of change can be set against each other: how many hours of test buy the same ratio as a second magnetometer?

### 16.4.3 EOSAT-1 worked example

**Inputs.** H1 $R(3\,\mathrm{y}) = 0.830$ redundant, 0.629 single string; magnetometer 1000 FIT, dormant ratio 0.1, $T$ = 26 298 h (X2, X3, `eps.yaml: design_life_years`); GSFC Weibull $\beta = 0.54$, $\eta = 200.25$ d [KAMINSKIY-GSFC-2015]; Chapter 7's equivalent-age model with $k$ = 1.0, 0.5 and 0.25.

**Method.** Compute the RBD ratio of each architecture change at three years. Find the test hours $h$ that give the same ratio $R(3\,\mathrm{y} \mid h)/R(3\,\mathrm{y} \mid 0)$ by root-finding on the expression above. Compute the composite three-year success probability, field survival times RBD ratio, for the combinations of interest.

**Results.** Figure 16.2 shows the gain from test hours against the gains from redundancy, and Table 16.2 the breakeven hours.

![Figure 16.2](figures/out/fig_d4_16_2_redundancy_vs_test.png)

**Figure 16.2** — (a) Gain in three-year survival from powered system functional test hours for three test effectivenesses, against the gain from a second magnetometer and from all of EOSAT-1's redundancy relative to a single-string design. (b) Composite three-year success probability against test hours at $k$ = 0.5 for the baseline, single-string and two-magnetometer architectures.

*[Source: `analysis/ch16_redundancy_vs_test.py`; assumption of §16.4.2.]*

**Table 16.2** — Hours of powered system functional test that buy the same gain in three-year survival as each redundancy option, under the composite measure.

| Option | RBD ratio at 3 y | Equivalent hours, $k$ = 1.0 | $k$ = 0.5 | $k$ = 0.25 |
|---|---|---|---|---|
| Second magnetometer (cold) | 1.026 | 6 | 11 | 23 |
| All EOSAT-1 redundancy against single string | 1.319 | 531 | 1062 | 2123 |

*[Source: `analysis/ch16_redundancy_vs_test.py`.]*

The second magnetometer buys what about 11 hours of flatsat running buy at $k$ = 0.5. All of EOSAT-1's cold spares together, which cost the mass, power and integration of a second OBC, a second transponder, a second PDM path, a fourth wheel and a second star camera, buy what about 1 062 hours buy at the same effectiveness, roughly six weeks of round-the-clock running. On the composite measure, the baseline architecture with 500 hours at $k$ = 0.5 reaches 0.099 against 0.082 with no test, and adding the second magnetometer to that raises it to 0.101.

**Sanity checks.** At $h = 0$ the model returns the GSFC survival exactly (0.699, 0.251, 0.082), and the first-month value equals Chapter 7's to machine precision, which the script asserts. The magnetometer ratio was checked by its limiting case: with a dormant ratio of zero the cold pair gives $e^{-\lambda T}(1 + \lambda T)$, and with a hot pair the ratio is $1 + (1 - e^{-\lambda T})$; both give 1.026 to three decimals, as they must when $\lambda T = 0.026$ is small. The breakeven hours scale as $1/k$ in the table because the model depends on $h$ only through $kh$, which is a property of the model and a check on the root-finding.

### 16.4.4 What the numbers do and do not say

The result rests on assumptions that have to be read with it.

First, the composite measure is an assumption. It treats a field population of mixed CubeSats as if it were EOSAT-1 and multiplies two models that were fitted to different things. The absolute values (a three-year success near 0.1) say more about the field population than about a 6U mission built with the practices of this book. The ratios depend less on that assumption than the absolute values do.

Second, the Weibull with $\beta < 1$ has a hazard that becomes unbounded as $t \to 0$, so the model credits the first few hours of test with very large gains. The 11-hour breakeven for the magnetometer sits in exactly that region and should be read as "a small amount of test" rather than as a measured number. The 1 062-hour figure for the whole architecture sits where the hazard is finite and the model is better behaved.

Third, $k$ is not known. Chapter 7 explains why ground test is unlikely to be as effective as time in orbit: no vacuum, no radiation, no launch vibration, thermal cycles narrower than orbit, and a team that may not exercise every mode. Langer and colleagues proposed a Bayesian estimate of the functional test time needed to reduce infant mortality [LANGER-ET-AL-2017]; a team that wants a better $k$ can build one from its own test-anomaly log, which is one more reason to keep the logbook of Chapter 15.

The direction of the result survives all three cautions. On the evidence available, for a CubeSat with EOSAT-1's architecture, the next unit of effort buys more reliability as powered functional test than as additional redundancy, until several hundred hours of test have been run. That does not make EOSAT-1's existing redundancy a mistake: the cold spares are what lift its constant-rate prediction from 0.629 to 0.830 and close the X1 requirement, and some of them (the second transponder, the 24-hour command-loss switch) protect the command link, without which no other recovery is possible. It does argue against adding more redundancy before the test programme is secure.

### 16.4.5 Design-review finding D4-DR-03, quantified

Chapter 4 raised finding D4-DR-03 on the basis of the reliability requirement and recommended, among other things, process requirements that address the gap between prediction and field record. The trade above puts a number on that recommendation.

**D4-DR-03 — EOSAT-1's reliability requirement does not address the dominant failure mechanism.** The proposed requirement X1, $R(3\,\mathrm{y}) \ge 0.80$ by prediction with planning failure rates, is met (0.830) and drives the redundancy decisions, but it is a constant-rate requirement. The field evidence puts most CubeSat losses in the first months, through defects present at launch, which the prediction cannot represent and the requirement does not touch. On the composite measure of §16.4.2, the whole redundant architecture buys the same gain as about 1 062 hours of powered system functional test at $k$ = 0.5, and no EOSAT-1 requirement asks for any functional test time.

*Options.* (a) Keep X1 for architecture decisions and add a verification requirement for powered system functional test time, recorded in the spacecraft logbook, with a minimum set by the Chapter 7 model and the schedule (for example 500 hours in flight configuration, about three weeks of continuous running, plus an end-to-end power-up, deployment and first-contact test from a bootloader start). (b) Restate the reliability requirement on a field basis, which would set an unachievable number and could not be verified before launch. (c) Keep X1 alone and accept the early-failure risk without a requirement.

*Recommendation in this book.* Option (a), consistent with the recommendation of Chapter 4. The functional test time is a verification requirement owned by V1, *Assembly, Integration and Test*; the reliability requirement belongs to this volume and to D2, *Space Systems Engineering*.

---

## 16.5 The NASA small-satellite reliability initiative

NASA's Small Spacecraft Systems Virtual Institute runs the Small Satellite Reliability Initiative (SSRI), which collects reliability practice for small missions in a public knowledge base and has held technical interchange meetings with mission case studies; its fourth meeting, at LASP in Boulder in November 2018, included presentations on missions such as MarCO, IceCube, ASTERIA and CYGNSS [SSRI-TIM4]. The knowledge base organises its guidance by lifecycle phase and discipline and is the best open entry point to small-mission practice for parts, workmanship and testing; its pages on EEE parts, for example, discuss common-mode failures of commercial parts and identify workmanship as a frequent root cause [SSRI-KB].

For tailoring, the SSRI knowledge base is useful in a particular way. Each of its practices is tied to a failure it addresses, which is the mechanism argument §16.2 says tailoring must rest on. A team writing its tailoring matrix can cite, for each kept activity, the failure mode in its own FMECA and the SSRI practice that addresses it, and for each dropped one, why that failure mode is controlled elsewhere or accepted. Problem 16.6 asks for three such pairs.

---

## 16.6 EOSAT-1: tailored PA requirements

### 16.6.1 The tailoring matrix

Table 16.3 is EOSAT-1's tailoring of the ECSS-Q standards this book has used. "Kept" means applied as written for the scope stated; "tailored" means applied with stated changes; "dropped" means not applied, with the risk's destination. The rationale column cites the evidence: the chapter of this book where the analysis is, and the failure mechanism it addresses.

**Table 16.3** — EOSAT-1 tailoring matrix for the ECSS product assurance standards used in this book.

| Standard | Decision | Scope and changes | Rationale (evidence) |
|---|---|---|---|
| ECSS-Q-ST-10C Rev.1, PA management | Tailored | One PA manager with independent reporting line (Ch 1); PA plan of a few pages; progress reports at reviews only | Independence is the control that matters (Ch 1); full reporting load not affordable |
| ECSS-Q-ST-10-04C, critical items | Kept | CIL from PDR to AR, retention rationale for every single-string item (Ch 15) | 6 SPF in the FMECA (Ch 5); Swartwout's power and communications failures |
| ECSS-Q-ST-10-09C Rev.1, nonconformances | Tailored | One internal NRB; customer NRB replaced by the faculty supervisor and an external reviewer for majors; NCRs as files with Annex A fields | The process and its records are kept; the organisation is scaled (Ch 15) |
| ECSS-Q-ST-20C Rev.2, quality assurance | Tailored | Logbook and EIDP kept; MIPs at harness and board level; supplier audits replaced by data requirements in purchase orders | Logbook is the evidence of test time (Ch 7, §16.4) |
| ECSS-Q-ST-20-10C, OTS items | Tailored | Evaluation dossier per bought unit, delta qualification by test; maximum-three-candidate rule dropped | Most units are bought (Ch 15); dossier closes the gaps |
| ECSS-Q-ST-30C Rev.1, dependability | Tailored | RBD and prediction for architecture decisions only (X1); availability analysis dropped | Prediction cannot represent early failures (Ch 4, §16.4) |
| ECSS-Q-ST-30-02C, FMECA | Kept | Functional and hardware FMECA, HSIA on FDIR chains, process FMECA for crimping (Ch 5) | Finds SPFs and FDIR gaps; feeds the CIL |
| ECSS-Q-ST-40-12C, FTA | Tailored | One fault tree, loss of the command link (Ch 6) | Command link is the lifeline; one tree checks the RBD |
| ECSS-Q-ST-30-09C, availability | Dropped | — | Single spacecraft, no repair; risk covered by the RBD and FDIR analysis |
| ECSS-Q-ST-30-11C Rev.2, derating | Kept | All parts on OBC, PDM, battery protection; others by family sampling (Ch 10) | Derating failures are critical items (Ch 15) |
| ECSS-Q-ST-40C Rev.1 and ECSS-Q-ST-40-02C, safety and hazard analysis | Kept | Launch safety and inhibits; safety data package (Ch 8) | Launch provider requirement; battery energy and the iodine thruster's hazards (the pressurant energy of H6 belonged to the former module) |
| ECSS-Q-ST-60C Rev.4 and ECSS-Q-ST-60-13C Rev.2, EEE parts | Tailored | EEE-INST-002 Level 2 for OBC, PDM, battery protection; Level 3 with upscreening elsewhere (X5, Ch 9) | Part quality dominates long-mission reliability (NASA-TM-2014-218261) |
| ECSS-Q-ST-60-15C Rev.1, RHA | Tailored | TID and SEE assessment for the avionics with the series shielding baseline (Ch 11); lot testing only where no data exist | 3-year LEO mission; COTS parts |
| ECSS-Q-ST-70C Rev.2 and ECSS-Q-ST-70-02C, materials and outgassing | Tailored | DML with outgassing data from the GSFC database; DPL; no new material qualification (Ch 12) | CDS outgassing limits; optics contamination |
| ECSS-Q-ST-70-61C and ECSS-Q-ST-70-26C Rev.1, workmanship | Tailored | Flight processes as written; certification in-house by externally certified instructors (Ch 13) | Workmanship among the most frequent small-mission root causes |
| ECSS-Q-ST-80C Rev.2, software PA | Tailored | Categories B to D (no A); B items with full coverage; configuration data as software (Ch 14) | Fault protection lives in tables; Hitomi |

*[Source: decisions are this book's; standards as listed in SOURCES.md; evidence from the chapters cited.]*

### 16.6.2 The requirements

The matrix becomes requirements in the PA plan. The ones that most change what the team does are listed in Table 16.4.

**Table 16.4** — EOSAT-1 tailored PA requirements with their verification.

| ID | Requirement | Verification |
|---|---|---|
| PA-01 | The project shall assign a PA manager who does not report to the engineering lead and who signs every NRB decision and review data package. | Inspection of organisation chart and NRB minutes |
| PA-02 | Every single-point failure in the FMECA shall appear in the CIL with a retention rationale accepted at CDR or a design change. | Review of CIL at CDR and AR |
| PA-03 | The integrated spacecraft shall accumulate at least 500 hours of powered functional operation in flight configuration before shipment, recorded in the logbook, including at least one end-to-end run from bootloader start through deployment and first contact. | Inspection of logbook; test report |
| PA-04 | Every change to on-board configuration data after the flight software freeze shall follow the upload chain of Chapter 14 (Figure 14.2), including rehearsal on the simulator or flatsat. | Inspection of change records |
| PA-05 | Every flight harness crimp shall be made by a certified operator with a sealed, calibrated tool and inspected before insertion by a different certified inspector. | Inspection of travellers and tool logs |
| PA-06 | Every overcurrent protection shall be set below the derated current of the conductor it protects and above the worst-case load including measured inrush. | Analysis (Ch 13 method) and EM test |
| PA-07 | Every bought unit shall have an evaluation dossier identifying its gaps against the EOSAT-1 environment and life and the closure of each gap. | Review of dossiers at PDR and CDR |
| PA-08 | Every closed NCR and software problem report shall carry a lesson, and each review's entry criteria shall include the reading of the lessons for the subsystems under review. | Inspection of NCR files and review checklists |

PA-03 implements the recommendation of finding D4-DR-03. PA-06 implements the recommendation of finding D4-DR-13. PA-04 carries the Hitomi lesson.

### 16.6.3 Defending the tailoring

A review board will ask three questions of a tailoring matrix, and the answers should be ready.

*What did you drop and where did the risk go?* Availability analysis is dropped because EOSAT-1 is one spacecraft with no repair; its question (how often is the function available?) is answered for this mission by the RBD and by the FDIR analysis of downtime in safe mode. The customer NRB is replaced by a supervisor and an external reviewer, so independence survives at smaller scale.

*What evidence says the kept activities are the right ones?* The census studies rank power, communications and integration failures first, and the survival analyses show early failures dominate. The kept and strengthened activities (FMECA, CIL, functional test time, workmanship control, configuration-data control) each address one of those mechanisms, and Table 16.3 says which.

*How will you know the tailoring worked?* The logbook, the NCR trend and the critical-item burn-down will show whether the test programme found defects and whether they stopped recurring. In orbit, the first month is the test: on the field data alone, three in ten launched CubeSats do not survive it, and a mission that does has passed the period the tailoring was designed for.

---

## Summary

The open census studies agree that a large fraction of CubeSats fail (from about a quarter excluding launch failures to over 40 % of small satellites including partial failures, depending on definition) and that failures to make contact and functional-integration errors in power and communications lead the causes. Survival analyses add that failures are concentrated early: the GSFC Weibull fit has $\beta = 0.54$, a first-month survival of 0.699 and a first-year survival of 0.251. The evidence has real limits (definitions, ascertainment, small samples, mixed populations) and can rank causes but cannot yet measure the benefit of individual PA activities, so tailoring rests on mechanism as well as statistics. On a composite measure that combines EOSAT-1's block diagram with the field survival curve, a second magnetometer buys what about 11 hours of functional test buy at an effectiveness of 0.5, and all of EOSAT-1's redundancy buys what about 1 062 hours buy; the direction of that result survives the model's limits, and it leads to finding D4-DR-03 and to requirement PA-03 for 500 hours of powered system test. EOSAT-1's tailoring matrix keeps the critical-item, FMECA, derating, safety and workmanship standards, tailors the organisation and documentation of the rest to a small team, and drops only availability analysis, each decision tied to the failure mechanism it addresses.

---

## Problems

**16.1** A census finds 26 successful missions out of 40 launched. Compute the success fraction and its Wilson 95 % interval, and say whether this result is distinguishable from Villela's figure of about 75 %.

**16.2** Write a tailoring matrix for a 1U educational CubeSat with a one-year mission, no propulsion and no payload beyond a camera. Which of the decisions in Table 16.3 change, and why?

**16.3** Using H1 and the Chapter 5 FMECA, argue for or against a redundant EPS control/MPPT unit on EOSAT-1 (contribution to unreliability 0.020 at three years). Use the composite measure of §16.4.2 to state the equivalent functional test hours, and say what else you would need to know.

**16.4** Alanazi and Straub surveyed 35 teams. What is the Wilson 95 % half-width for a proportion near one half at that sample size? Estimate roughly how many teams per group a study would need to detect a ten-percentage-point difference between two groups, and comment on feasibility.

**16.5** Prepare the three answers of §16.6.3 as a five-minute defence of EOSAT-1's tailoring at a mock PDR, adding one question you expect from the board and your answer.

**16.6** Use the SSRI knowledge base to list three practices and, for each, the EOSAT-1 FMECA failure mode it addresses.

**16.7** Under the composite measure, how many hours of powered functional test at $k$ = 0.5 give the same three-year gain as all of EOSAT-1's redundancy? How many weeks of continuous running is that?

**16.8** Test whether Jacklin's rise in failure fraction from 2000–2008 (40 of 139) to 2009–2016 (163 of 383) is statistically significant with a two-proportion test, and give one reason other than declining quality that could explain it.

### Answers

**16.1** 0.650, interval 0.495 to 0.779. The interval contains 0.75, so the result is not distinguishable from Villela's figure at this sample size.

**16.2** Open answer. Expected changes: EEE parts tailored down to Level 3 with selective screening (one-year life); propulsion hazards drop out of the safety analysis; software categories likely C and D except safe-mode and beacon logic; functional test time kept.

**16.3** Open answer. A cold MPPT pair at 750 FIT changes that block's three-year reliability by a ratio of 1.0197 and buys, on the composite measure, the equivalent of 7 hours of functional test at $k$ = 0.5 (3 h at $k$ = 1.0, 13 h at $k$ = 0.25), in the region where the model is least reliable. Also needed: mass, power, volume and cost of the second unit; whether the switching itself adds failure modes; the vendor's reliability data.

**16.4** 0.157. With the normal approximation, detecting a difference of 0.10 between two proportions near 0.5 with 95 % confidence and 80 % power needs about 392 teams per group, which exceeds the number of CubeSat teams that exist; studies of PA practices will have to rely on mechanism and case studies.

**16.5** Open answer.

**16.6** Open answer, for example: workmanship inspection and certification against harness short or open (EPS-07, Chapter 5); end-to-end power-up and deployment test against release failure (TTC-04); EEE part screening for single-string units against MPPT failure (EPS-05).

**16.7** 1 062 hours; about 6.3 weeks (1 062 / 168).

**16.8** $z = 2.85$, two-sided $p = 0.0043$: significant at the 1 % level. Alternative explanation: the 2009–2016 population contains many more CubeSats built by first-time teams, so the mix changed; Jacklin's rule of presuming failure where no results were published may also have applied to more missions in the later period.

---

## References

- [ALANAZI-STRAUB-2018] Alanazi, A. & Straub, J., "Statistical Analysis of CubeSat Mission Failure", SSC18-WKII-04, 32nd Annual AIAA/USU Conference on Small Satellites, 2018.
- [ECSS-Q-ST-10C-R1] ECSS, *Space product assurance — Product assurance management*, ECSS-Q-ST-10C Rev.1, 15 March 2016.
- [JACKLIN-2019] Jacklin, S. A., *Small-Satellite Mission Failure Rates*, NASA/TM-2018-220034, NASA Ames Research Center, March 2019.
- [KAMINSKIY-GSFC-2015] Kaminskiy, M., *CubeSat Data Analysis*, NASA GSFC Code 371, November 2015.
- [LANGER-BOUWMEESTER-2016] Langer, M. & Bouwmeester, J., "Reliability of CubeSats — Statistical Data, Developers' Beliefs and the Way Forward", SSC16-X-2, 30th Annual AIAA/USU Conference on Small Satellites, 2016.
- [LANGER-ET-AL-2017] Langer, M., Weisgerber, M., Bouwmeester, J. & Hoehn, A., "A reliability estimation tool for reducing infant mortality in Cubesat missions", 2017 IEEE Aerospace Conference, doi:10.1109/AERO.2017.7943598.
- [NASA-TM-2014-218261] NASA Engineering and Safety Center, *COTS Components in Spacecraft Systems: Understanding the Risk*, NASA/TM-2014-218261.
- [SSRI-KB] NASA Small Spacecraft Systems Virtual Institute, *Small Satellite Reliability Initiative Knowledge Base*.
- [SSRI-TIM4] NASA Small Spacecraft Systems Virtual Institute, *Small Satellite Reliability Technical Interchange Meeting (TIM-4)*, LASP, Boulder, 7–8 November 2018.
- [SWARTWOUT-2013] Swartwout, M., "The First One Hundred CubeSats: A Statistical Look", *Journal of Small Satellites* 2(2), 213–233, 2013.
- [VILLELA-2019] Villela, T., Costa, C. A., Brandão, A. M., Bueno, F. T. & Leonardi, R., "Towards the Thousandth CubeSat: A Statistical Overview", *International Journal of Aerospace Engineering* 2019, 5063145.

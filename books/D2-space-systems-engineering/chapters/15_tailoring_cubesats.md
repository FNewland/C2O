# Chapter 15 — Tailoring Systems Engineering for CubeSats and University Teams

> **Recommended background.** NASA CubeSat Launch Initiative, *CubeSat 101* (2017); the CubeSat Design Specification Rev 14.1; NPR 7123.1D, Appendix H (the compliance matrix used for tailoring); O1 *Spacecraft Mission Operations* §12.3.5 (reviews for a small team). This chapter draws on every earlier chapter of the book: it decides which of the processes of Chapters 1 to 14 a university team keeps in full, which it scales down and which it drops, and it re-plans EOSAT-1 as a university mission.

*EOSAT-1 re-planned, Monday 8 January 2024.* Suppose the same spacecraft were starting Phase B as a university project. Everything in this book so far has been written for EOSAT-1 as a professionally run project: a team of specialists, eleven formal reviews from SRR to MCR, a document set built on the ECSS document requirements definitions, and a configuration that nobody touches without a change board. Many readers will run a spacecraft project of a different kind: a university team of ten to twenty students, most of them part-time, with a faculty supervisor, a launch slot obtained through a national programme, and a team that will change completely between its first review and its launch. Such a team cannot run the processes of the earlier chapters at full weight, and if it tries, the paperwork displaces the engineering. It also cannot drop them, because the failure modes those processes exist to catch (mass growth, interface errors, unverified changes, review that does not look) are the same at 12 kg as at 1200 kg. This chapter is about the middle path: tailoring with reasons. It sets out what a launch provider and a regulator require of any CubeSat whatever the team's size, derives a minimum systems engineering set from risk and cost, plans reviews with external boards at university scale, and faces the problem that turns most student projects into a relay race, turnover. It ends by re-planning EOSAT-1 as a university mission and stating the risk the tailoring leaves.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive a minimum document and review set for a CubeSat from its risk, its cost and the obligations of its launch provider and regulator.
2. Plan reviews with external boards at university scale and decide which reviews to combine.
3. Organise a student team's systems engineering roles, decision rules and hand-overs across academic terms.
4. Judge which systems engineering practices to keep in full, scale down or drop, and state the reason and the residual risk for each.

---

## 15.1 Why tailoring matters more for small projects

Every standard D2 has used expects to be tailored. ECSS standards are written to be made applicable through a project's requirements, with each clause declared applicable, modified or not applicable in an applicability matrix (Chapter 3); NPR 7123.1D carries a compliance matrix in its Appendix H in which a project records, requirement by requirement, whether it complies fully, partially or with a tailored version, and why [ECSS-TREES] [NPR-7123]. Tailoring is the normal way of using these documents. What differs on a small project is the ratio between the cost of the process and the cost of the thing it protects.

Consider three numbers from EOSAT-1's own baseline. Its bottom-up cost to launch and two years of operations is about 2 108 kCAD [EXTENSION X-06]. Its project-management, systems-engineering and mission-assurance line is 123 kCAD, 13 % of the hardware cost by D1's factor. Its schedule from Phase B kick-off to launch is 31.4 months. A full ECSS document set for a project of that size, around 35 documents from the DRDs this book has used (§15.3), would consume a large part of that line in writing alone, and it would be written by the same people who design, build and test the spacecraft. On a large mission the documents are written by specialists while others build; on a CubeSat every hour spent on a document is an hour not spent on the spacecraft.

The opposite error is also common. Student CubeSat teams that drop systems engineering altogether tend to discover their interface errors, their mass growth and their unverifiable requirements at integration, the most expensive point at which to find them. Stecklein and colleagues' study of error-cost escalation puts the cost of fixing a requirements error found at integration and test at 21 to 78 times the cost of fixing it in the requirements phase, and at 29 to more than 1500 times once in operations [STECKLEIN-2004]. A small team has no slack to absorb a factor of that size. The case for tailoring is therefore a case for keeping the processes that catch the expensive errors early and cutting the ones that only record what the team already knows.

*[Source: STECKLEIN-2004; X-06; NPR 7123.1D Appendix H]*

A useful way to frame the decision is to ask, for each practice, three questions.

1. **What failure does it prevent, and how likely is that failure on this project?** Interface control prevents interface errors, and a student team with subsystems built by different people in different terms is very likely to make them. A separate interface definition document adds little where the interface control document already holds the definitions.
2. **What does it cost here?** A practice that runs as a script on files the team keeps anyway (a requirement trace, a budget roll-up, a VCD) costs almost nothing once set up; a document written by hand and kept in step by hand costs every time anything changes.
3. **Does anybody outside the team require it?** A launch provider, a regulator or a funding agency may require a review, a document or a test regardless of the team's own judgement. Those items are not open to tailoring (§15.2).

---

## 15.2 What a launch provider and regulator require regardless

Some obligations do not depend on the team's size or risk appetite. They come from outside, they are enforced by someone who can refuse the launch or the licence, and they set the floor of any tailored plan.

**The launch provider.** The CubeSat Design Specification fixes the physical and electrical interface of a CubeSat with its dispenser: envelope, rails, mass, centre of mass, deployment switches, inhibits, and a rule that no transmission starts within 45 minutes of deployment [CDS-14.1]. For a 6U CubeSat the CDS gives 12.00 kg as the typical maximum mass and allows heavier spacecraft to be evaluated mission by mission (Chapter 7) [CDS-14.1]. On top of the CDS each launch provider and dispenser has its own interface control document, compliance checklist and test requirements, and the provider reviews the team's compliance before integration. NASA's *CubeSat 101* describes the path for teams flying through the CubeSat Launch Initiative: proposals reviewed for merit and feasibility, an interface control document developed with the launch provider, and a mission readiness review before the CubeSat is integrated into its dispenser [CUBESAT-101]. A university team outside the United States meets an equivalent path through its own launch broker; V2 (*Launch Interfaces and Procurement*) covers it.

**The regulators.** A Canadian Earth-observation CubeSat needs at least a spectrum licence from ISED and a licence under the Remote Sensing Space Systems Act, each with conditions that reach from design to disposal; a spacecraft using amateur frequencies also needs coordination through the International Amateur Radio Union. O1 Chapter 19 summarises the end-of-life part of those conditions: de-orbit within five years of the end of operational life under ISED's 2026 decision for satellites launched from about April 2028, notice six months before decommissioning, a final report within 60 days, and the ability to stop all emissions by telecommand [O1]. L1 (*Space Law, Licensing and Export*) covers the licences and export control; L2 (*Space Sustainability*) covers debris mitigation. The statements of law and licence conditions in this section and in Table 15.1 are subject to the Notice at the front of this book: they give the author's understanding at the date of writing and are to be checked against the current text and with the authority concerned.

**What this means for tailoring.** Each external obligation becomes a requirement in the team's baseline with a trace to its source, and its verification evidence is a deliverable the team cannot skip. For EOSAT-1 these are the lines SR-MASS-001 (launch allocation), SR-CDS-001 (the 45-minute rule), SR-ITU-001 (power flux density), SR-EOL-001 (disposal) and the disposal and passivation operations requirements. Chapter 13 showed that three of them were still open at EOSAT-1's acceptance review; on a university mission they are the lines most likely to delay a launch, because the team does not control the schedule of the people who must accept them.

**Table 15.1** — External obligations a CubeSat team cannot tailor away, with the evidence each needs and the EOSAT-1 requirement that carries it.

| Obligation | Imposed by | Evidence | When due | EOSAT-1 line |
|---|---|---|---|---|
| Dispenser envelope, rails, mass and centre of mass | CDS; launch provider ICD | Measured dimensions and mass properties; compliance checklist | Before integration | SR-MASS-001 |
| Deployment switches and inhibits | CDS; launch provider | Inspection and functional test | Before integration | SR-CDS-001 family |
| No transmission for 45 minutes after deployment | CDS | Timer configuration; functional test | Before integration | SR-CDS-001, OR-001 |
| Launch environment survival | Launch provider | Vibration test report at provider levels | Before integration | SR-LCH-001 |
| Mission readiness or equivalent review | Launch programme (e.g. CubeSat 101) | Review package | Before integration | B3/B4 reviews (§15.4) |
| Spectrum licence and coordination | ISED; IARU for amateur bands | Licence; coordination letter; PFD analysis | Before first transmission | SR-ITU-001, IR-TTC-001 |
| Remote-sensing licence, including disposal plan | Remote Sensing Space Systems Act | Licence application with disposal method and reliability | Before operation | SR-EOL-001 |
| Disposal within five years; notice and final report | ISED conditions | Disposal analysis; notice; report | Design; 6 months before; 60 days after | SR-EOL-001; Chapter 14 |
| Ability to stop emissions by command | Radio Regulations | Design review; demonstration | Before launch | operations requirement |

*[Source: CDS-14.1; CUBESAT-101; O1 Chapter 19 (Table 19.2); EOSAT-1 requirement IDs from X-04 and Chapter 13]*

---

## 15.3 A minimum viable SE set

### 15.3.1 From 35 documents to 12

A full document set for a project like EOSAT-1, built from the DRDs this book has cited, has about 35 documents. Eleven come from the annexes of ECSS-E-ST-10C Rev.1 (system engineering plan, technology plan and matrix, design definition file, function tree, technical budget, specification tree, design justification file, trade-off report, requirements traceability matrix and requirements justification file) [ECSS-E-ST-10]; one is the technical requirements specification of ECSS-E-ST-10-06C; four are the verification plan, verification control document, test reports and review-of-design reports of ECSS-E-ST-10-02C Rev.1; four are the interface documents of ECSS-E-ST-10-24C Rev.1; the management standards add the project management plan, product tree and WBS, the configuration management plan, configuration item list and status accounting, the cost and schedule products, and the risk policy and register; product assurance adds its plan, the critical items list and the nonconformance reports; and operations adds the operations plan with its procedures and the disposal plan (O1).

A university team can carry the same content in twelve documents, because many of the 35 are views of the same data or sections that a small project can merge. Table 15.2 gives the tailored set; Figure 15.1 shows where each of the 35 goes.

**Table 15.2** — The tailored EOSAT-1 document set for a university team: twelve documents, their content and how each is produced.

| # | Tailored document | Holds (from the full set) | Produced |
|---|---|---|---|
| 1 | Project and SE plan | SEP, project management plan, CM plan, risk policy, PA plan (5) | Written once, updated at each board review |
| 2 | Requirement baseline | Technical specification, specification tree, requirement justification (3) | YAML in Git; specification tree generated |
| 3 | RTM and VCD | Traceability matrix, verification control document (2) | Generated from 2 and the evidence records |
| 4 | Design file | Design definition and justification, trade-offs, function tree, product tree, technology matrix (6) | Written; product tree generated from the configuration |
| 5 | Technical budgets | Technical budget, configuration item list (2) | Generated from the configuration, with history |
| 6 | Interface control document set | Interface requirements, control and identification documents (3) | Written per interface; N² generated |
| 7 | Verification and AIT plan | Verification plan (1) | Written |
| 8 | Test and analysis reports | Test reports, review-of-design reports (2) | Written per activity; analysis reports from scripts |
| 9 | Risk, RFD/RFW and NCR log | Risk register, technology plan, critical items, nonconformance reports (4) | One tracked list in the repository's issue tracker |
| 10 | Schedule and cost sheet | WBS, cost estimate and reports, schedule and reports (3) | Spreadsheet or script |
| 11 | Operations plan and cards | Operations plan and procedures (1) | Written; cards checked on the simulator |
| 12 | Licensing, disposal and launch compliance file | Disposal plan (1), plus licence and launch-provider compliance records | Written; external templates |

*[Source: analysis/ch15_tailoring.py (15A); document requirements from ECSS-E-ST-10, ECSS-E-ST-10-02, ECSS-E-ST-10-24, ECSS-M-ST-10/40/60/80, ECSS-Q-ST-10, ECSS-Q-ST-10-09; O1]*

![Figure 15.1](figures/out/fig_d2_15_1_tailoring.png)

**Figure 15.1** — The 35 documents of a full ECSS-based set mapped onto the 12 documents of the tailored EOSAT-1 university set. Squares mark documents generated by script from files the team keeps anyway; two documents are replaced by the content of others.

*[Source: analysis/ch15_results.json; figures/scripts/fig_d2_15_1_tailoring.py]*

The script that builds the mapping counts the outcome. Of the 35 documents, 33 map onto one of the twelve and two are replaced: the interface definition document, whose content the ICD set carries, and the configuration status accounting report, replaced by the Git log and the generated number log of Chapter 6. Nine of the twelve tailored documents merge two or more of the originals. Seven of the 35 become outputs of a script (technical budget, specification tree, traceability matrix, VCD, interface identification, product tree and configuration item list). The reduction is 35 to 12, a ratio of 2.9.

The twelve documents are written for one spacecraft. A team that builds the same platform a second time does not write twelve again. The project and SE plan, the verification and AIT plan, most of the design file and the interface control documents of the platform are written once and reused; the requirement baseline, the budgets and the launch compliance file are part platform and part mission; the licensing file, the operations cards for the payload and the test reports are written for each mission. Chapter 17 sorts the set in that way and shows what a delta review looks at.

### 15.3.2 What the reduction keeps and what it loses

The tailoring removes documents and keeps every function. Every process of Chapters 2 to 14 still happens: requirements are written and traced, interfaces are controlled, changes go through a board, budgets carry margins, risks have owners, verification has a plan and a record. What changes is the form, and three choices drive it.

**Keep the data, generate the views.** Seven of the 35 documents are views of data the team already holds: the requirement YAML, the configuration files, the evidence records. Generating them costs a script once and nothing afterwards, and a generated view is never out of step with its data. This is the strongest reason to keep a student project's baseline in plain files under version control from Phase B onwards, as Chapters 2, 6 and 7 do.

**Merge the plans.** Five management plans become one project and SE plan with a section each. A 7-person team does not need a configuration manager, a risk manager and a product assurance manager writing three plans; it needs one plan that says who decides what and how.

**Keep one list of everything open.** Risks, nonconformances, deviations, waivers and the critical items all describe something that is not yet right and needs an owner and a date. One tracked list with a type field, in the same repository as the requirements, is easier to keep current than four documents, and a review board can read it in one pass.

The losses are real and should be written into the tailored plan. The merged plan blurs the independence of product assurance (Chapter 3), so the plan must name someone outside the design team (the faculty supervisor, an industry mentor) who signs nonconformance dispositions. Dropping the separate technology plan puts the imager's TRL path (Chapter 12) inside the risk log, so the risk entry must carry the TRL steps and their evidence alongside its score. Generated documents are only as good as the data, so the requirement and configuration files themselves need review, by pull request, which is where a student team's quality control actually happens.

### 15.3.3 Which practices to keep, scale or drop

Table 15.3 applies the three questions of §15.1 to the main practices of this book.

**Table 15.3** — Systems engineering practices for a university CubeSat: keep in full, scale down or drop, with the reason and the residual risk.

| Practice (chapter) | Decision | Reason | Residual risk if scaled or dropped |
|---|---|---|---|
| Requirement baseline with trace and rationale (2) | Keep in full | Prevents the most expensive errors; cheap in YAML | — |
| Requirement quality rules (2) | Keep, automated | A script checks them on every change | Rules catch form, not content |
| Applicability matrix of standards (3) | Scale down | One page: which standards apply and which clauses the team follows | A clause the team never read is not followed |
| System model in SysML v2 or Capella (4) | Scale down | Product tree, interfaces and a mass and power roll-up only | Behaviour and failure modes stay in documents |
| Interface control (5) | Keep in full | Interfaces between people who change each term are where student projects fail | — |
| Configuration control with a change board (6) | Keep, light board | The board is two people (systems lead and supervisor) and the pull request | A board that never says no |
| Technical budgets with margins (7) | Keep in full | Mass growth is the classic CubeSat killer (EOSAT-1 itself) | — |
| Technical performance measures (8) | Scale down | Mass, power, ΔV, link and data margins only | — |
| Formal reviews with RIDs (9) | Scale down | Four board reviews, three polls (§15.4) | Fewer chances for outsiders to look |
| Risk register (10) | Keep, merged into the open list | Owners and triggers matter more than scores | Scores drift without a review |
| Earned value (11) | Drop; keep a milestone chart | Student labour is not costed; schedule is the binding constraint | Cost overrun visible late |
| Technology and manufacturing readiness (12) | Scale down | TRL path for the one or two new items only | Optimistic TRL claims |
| Verification plan and VCD (13) | Keep; VCD generated | The VCD is what the launch provider and the board read | — |
| Operations requirements and card validation (14) | Keep in full | The first pass of a student mission is where it is most often lost | — |

*[Source: Chapters 2–14 of this book; CUBESAT-101; O1 §12.3.5]*

---

## 15.4 Reviews at university scale

### 15.4.1 Fewer reviews, each with outsiders

ECSS places eleven reviews between SRR and MCR (Chapter 9). A university team can run them all only by making each one an internal meeting, which defeats the purpose: O1 defines a review as a decision taken on evidence by people who did not produce the evidence [O1]. The better trade is to hold fewer reviews and bring outsiders to each. For EOSAT-1 re-planned as a university mission, the eleven reviews become four board reviews and three team polls.

**Table 15.4** — EOSAT-1's eleven ECSS reviews mapped onto a university plan of four board reviews and three polls.

| ECSS reviews | University review | Board | Main decision |
|---|---|---|---|
| SRR, PDR | B1 — combined SRR/PDR | Supervisor, one industry or agency reviewer, one reviewer from another student team | Requirements and allocated baseline accepted; design approach feasible |
| CDR | B2 — CDR | As B1, plus the launch broker's representative where possible | Design frozen for build; ICDs at final issue |
| QR, AR, ORR | B3 — combined AR/ORR | As B2, plus an operator from another mission | Spacecraft qualified and accepted; cards validated; team ready |
| FRR | B4 — FRR | As B3; launch provider's mission readiness review in parallel | Flight ready; external obligations closed |
| LRR | P1 — launch poll | Team, supervisor | Launch may proceed |
| CRR | P2 — commissioning poll | Team, supervisor | Routine operations may start |
| ELR, MCR | P3 — end-of-life poll | Team, supervisor, licence holder | End the mission; dispose; close |

*[Source: analysis/ch15_tailoring.py (15A, review map); ECSS-M-ST-10C Rev.1 §4.4.3; O1 §12.3.5]*

The polls follow O1's pattern for in-orbit decisions: a GO/NO-GO round at the penultimate step of a card, recorded in the log, followed by a short written report. Finding D2-DR-17 of Chapter 14 applies here too: on a university mission the end-of-life poll must come at least six months before decommissioning if the team is to send ISED its notice after deciding instead of before.

### 15.4.2 Combining SRR and PDR, and its cost

The most consequential choice in Table 15.4 is the combined SRR/PDR. On a student project it is attractive because the team that writes the requirements is usually the team that sketches the design, in the same term, and holding two reviews four months apart (EOSAT-1's SRR and PDR are 3.9 months apart in X-07) can feel like reviewing the same material twice. The cost is that the allocated baseline is set before the requirements have been reviewed by anyone outside. A requirement error that an SRR board would have caught is then allocated, designed against and discovered at CDR or later, when Stecklein's factors are already working against the team.

The tailored plan reduces that cost in three ways. The requirement baseline is circulated to the B1 board four weeks before the review, with a request for written comments on the requirements alone. The B1 agenda takes the requirements first and decides on them before the design is presented. And the requirement quality rules and trace checks of Chapter 2 run on every change, so that form errors are already gone when the board reads the set.

### 15.4.3 Who sits on the board

A university board does not need many people; it needs the right two or three. One should know spacecraft engineering from practice, from industry, an agency, or a professional mission at another university. One should come from another student team, who will read the documents as the next generation of the team will. And at the acceptance and readiness reviews one should be an operator, who will ask the questions about the first pass that designers forget. CubeSat 101's account of the launch initiative's reviews suggests a further practical rule: align the team's own reviews with the launch programme's milestones, so that the material prepared for the launch provider's mission readiness review is the same material the B4 board reads [CUBESAT-101].

---

## 15.5 Teams, turnover and decisions

### 15.5.1 The relay race

A university team changes faster than its project. Students join in their second or third year and leave when they graduate; many are on the team for two years or less, some for a single term. A spacecraft project of EOSAT-1's length runs longer than any one student's membership.

### 15.5.2 Worked example 15B: turnover across EOSAT-1's reviews

**Inputs.** EOSAT-1's review dates (X-07), launch on 20 August 2026; a team model in which each member stays 24 months, with start dates spread evenly over time [ASSUMPTION: a typical two-year membership in a student team; no data source was verified for this pass]; academic terms beginning on 1 January, 1 May and 1 September.

**Method.** A member present at launch started at a time uniformly distributed over the 24 months before launch. That member was also present at a review held $g$ months before launch only if they started at least $g$ months before launch, which happens with probability

$$f(g) = \max\left(0,\ \frac{24 - g}{24}\right)$$

The script evaluates $f$ at each review and checks it by a Monte Carlo draw of 200 000 members; it also counts the term boundaries between Phase B kick-off and launch.

**Result.**

**Table 15.5** — Share of EOSAT-1's launch team that also attended each review, for 24-month membership on staggered starts.

| Review | Months before launch | Share of the launch team present |
|---|---|---|
| SRR | 29.1 | 0.00 |
| PDR | 25.2 | 0.00 |
| CDR | 17.1 | 0.29 |
| QR | 7.0 | 0.71 |
| AR | 3.3 | 0.86 |
| ORR | 1.9 | 0.92 |

*[Source: analysis/ch15_tailoring.py (15C); NUMBERS.md]*

![Figure 15.2](figures/out/fig_d2_15_2_turnover.png)

**Figure 15.2** — Share of a university team present at launch that was also present at each earlier review, for members who stay 24 months on staggered starts; dashed lines mark the seven term boundaries between Phase B kick-off and launch.

*[Source: analysis/ch15_results.json; figures/scripts/fig_d2_15_2_turnover.py]*

**Check.** The Monte Carlo estimate agrees with the closed form within 0.01 at every review (for example 0.288 against 0.29 at CDR). As limiting cases, a review held at launch gives 1, and any review more than 24 months before launch gives 0. The term count is seven (May 2024 to May 2026), so the project crosses seven hand-overs between kick-off and launch.

**Reading the result.** Nobody who reviewed EOSAT-1's requirements at SRR or its preliminary design at PDR is still on the team at launch, and fewer than a third of the launch team was present when the design was frozen at CDR. Every rationale behind a requirement, every reason for a design choice and every waiver must therefore be recoverable from records by people who were not there. A professional team keeps much of that in people's heads and gets away with it; a student team cannot.

### 15.5.3 What turnover asks of the SE process

The result turns several practices of this book from good habits into necessities.

- **Rationale in the requirement record.** The requirements justification file of ECSS-E-ST-10C Annex O (Chapter 2) is the record a new student reads to learn why SR-DV-001 is 65.76 m/s, and why it was 64.1 m/s before the propulsion change. Keeping the rationale field in the YAML next to the requirement is the cheapest way to make it survive.
- **Decisions in the repository.** Every CCB decision (Chapter 6) is a merged pull request with its discussion attached. A decision that was taken in a meeting and not written down will be re-litigated by the next team.
- **Generated status.** The VCD, the budgets and the open list are generated, so a new systems lead can see the project's state on the first day without asking anyone.
- **Term hand-over as a review.** At each term boundary the outgoing and incoming leads hold a short hand-over against the open list and the VCD, and the incoming lead signs that they have received it. Seven hand-overs before launch make this the most frequent review in the project.
- **Overlap.** Where possible, a role is held by two people with staggered terms, so that every hand-over happens between people who have worked together.

### 15.5.4 Worked example 15C: the systems engineering effort

**Inputs.** [ASSUMPTION: 12 team members on average, 8 hours per week each, 40 working weeks per year] over EOSAT-1's 2.61 years from Phase B kick-off to launch; a share of systems engineering effort of 10–15 % of total labour [ASSUMPTION: the range is an editorial planning value that this pass could not source to a verified reference; it brackets the 13 % PM/SE/MA factor that X-06 takes from D1].

**Method.** Total labour = members × hours per week × weeks per year × years; systems engineering effort = 10 % and 15 % of that; per tailored document and as an equivalent number of members working full team hours.

**Result.** Total labour is 10 040 hours. Systems engineering takes 1 004 to 1 506 hours, which is 84 to 126 hours per tailored document, or the equivalent of 1.2 to 1.8 members working only on systems engineering for the whole project.

*[Source: analysis/ch15_tailoring.py (15B)]*

**Check.** The 13 % factor that X-06 uses for project management, systems engineering and mission assurance falls inside the 10–15 % range. The order of magnitude is plausible for a document of the kind of Table 15.2: a two-week block of one person's part-time effort per document per year of the project.

**Reading the result.** One to two people out of twelve, for the whole project, is what the tailored set needs. A team that assigns systems engineering to nobody in particular will spend the same hours anyway, at integration, finding the errors the process would have caught. A team that assigns it to one person for one term will lose the knowledge at the next hand-over. The tailored plan therefore names a systems lead and a deputy on staggered terms, and counts their hours against the twelve documents.

---

## 15.6 EOSAT-1 re-planned as a university mission

### 15.6.1 Worked example 15A: the tailored plan

**Inputs.** EOSAT-1's baseline as developed in Chapters 1 to 14; the external obligations of Table 15.1; the document mapping of Table 15.2; the review mapping of Table 15.4; the turnover and effort results of §15.5.

**Method.** State the plan as a university team would put it in section 1 of its project and SE plan: what it keeps, what it merges, what it drops, the reviews, the roles, and the residual risk.

**Result.** The plan in summary:

- **Standards.** ECSS-E-ST-10C Rev.1, ECSS-E-ST-10-02C Rev.1 and ECSS-E-ST-10-24C Rev.1 applied in tailored form through the twelve documents; the management and product-assurance standards applied through section headings of the project and SE plan; the CDS and the launch provider's ICD applied in full; licence conditions applied in full.
- **Documents.** Twelve (Table 15.2), seven of the original 35 generated by script; two replaced.
- **Reviews.** B1 SRR/PDR in July 2024, B2 CDR in March 2025, B3 AR/ORR in May–June 2026, B4 FRR in July 2026; polls at launch, end of commissioning and end of life, the last at least six months before decommissioning.
- **Configuration.** All requirements, configuration and budgets in one Git repository; every change by pull request with a second reviewer; the CCB is the systems lead and the supervisor; a tag per baseline (Chapter 6).
- **Roles.** Systems lead and deputy on staggered terms; one owner per subsystem, interface and requirement; an independent signatory for nonconformance dispositions (supervisor or industry mentor).
- **Hand-overs.** At each of the seven term boundaries, against the open list and the VCD, signed by the incoming lead.

### 15.6.2 The residual risk

A tailored plan should say plainly what it gives up. EOSAT-1's university plan gives up four things, and each needs a line in the risk log.

1. **An independent look at the requirements before allocation.** The combined SRR/PDR mitigates this by circulating the requirements early and deciding on them first, but the allocated baseline is set at the same meeting. If requirement volatility after B1 exceeds the plan's tolerance (Chapter 2's volatility metric), the team holds a separate requirements review.
2. **A separate qualification review.** With a protoflight model, qualification and acceptance evidence come from the same campaign (Chapter 13), and folding the QR into B3 removes a decision point between the imager's engineering-model tests and the protoflight campaign. The imager's TRL step from 5 to 6 (Chapter 12) is therefore made an explicit B2 entry criterion.
3. **Independence of product assurance.** The merged plan has no separate PA manager. The independent signatory for nonconformance dispositions is the mitigation; a supervisor who also leads the design cannot fill that role.
4. **Cost visibility.** Without earned value, a cost overrun shows only when money runs out. For a project paid largely in student time this is acceptable; for the hardware purchases, a monthly cost-to-complete line in the schedule and cost sheet is kept.

None of these four is a reason to run the full professional set. Each is a known, owned risk whose mitigation costs some hours of attention and no new documents. The large risks of EOSAT-1 (the launch mass of Chapter 7, the thruster start reserve of Chapter 14, the unclassed parameter commands of Chapter 14, the imager's maturity of Chapter 12) are the same in both plans, because the tailored plan keeps every process that catches them.

---

## Summary

- Tailoring is how every standard in this book is meant to be used. On a small project it matters more because the people who would write the documents are the people who build the spacecraft, and the error-cost factors of 21–78 at integration and 29 to more than 1500 in operations are just as unforgiving.
- Launch-provider and regulatory obligations cannot be tailored: dispenser interface and mass, inhibits, the 45-minute rule, launch environment, readiness reviews, spectrum and remote-sensing licences, disposal and the ability to stop emissions.
- A full ECSS-based set of 35 documents maps onto 12 tailored documents for EOSAT-1 (ratio 2.9): nine merge several originals, seven of the originals become script outputs, two are replaced. Every function of the full set survives in a lighter form.
- Eleven ECSS reviews become four board reviews with outsiders and three polls. Combining SRR and PDR saves a review and sets the allocated baseline before an outside look at the requirements, which the plan mitigates.
- With 24-month membership, nobody present at EOSAT-1's SRR or PDR is on the launch team and 0.29 of the launch team attended CDR; the project crosses seven term hand-overs. Rationale and decisions must live in the records.
- At 10–15 % of a 10 040-hour effort, systems engineering needs 1 004 to 1 506 hours, the equivalent of 1.2 to 1.8 members for the whole project.

---

## Problems

**15.1** Tailor the twelve-document set of Table 15.2 for a 1U CubeSat with no propulsion, no payload data downlink beyond housekeeping and a team of six. Which documents merge further, and which external obligations of Table 15.1 still apply in full? *(Answer: open; at least the launch-provider interface, the 45-minute rule, the vibration test, the spectrum licence and the disposal analysis still apply.)*

**15.2** Propose the composition of the B2 CDR board for a university team with no industry partner. Justify each member against §15.4.3. *(Answer: open.)*

**15.3** A team's members stay 18 months on staggered starts. Recompute Table 15.5 for EOSAT-1's review dates. At which reviews is anyone from the launch team present? *(Answer: SRR 0, PDR 0, CDR 0.05, QR 0.61, AR 0.82, ORR 0.89; present from CDR onwards.)*

**15.4** Write a term hand-over plan for the systems lead role: the records reviewed, the checks made, the signature, and the time it takes. *(Answer: open; at least the open list, the VCD status, the budget margins and the CCB decisions since the last hand-over.)*

**15.5** A student team's requirement set has 480 requirements for a 3U CubeSat. Using the cost of keeping each requirement traced and verified, argue for a target size, and say which requirements you would delete or merge. *(Answer: open; a set of order 100–200, comparable with EOSAT-1's ~200 for a 6U, is a defensible target.)*

**15.6** Build a CubeSat 101 compliance checklist for EOSAT-1 from Table 15.1, marking each line with its EOSAT-1 status at the acceptance review (Chapter 13). How many lines were still open? *(Answer: open lines at AR include SR-CDS-001 and SR-ITU-001; SR-MASS-001 closed with a deviation.)*

**15.7** A team proposes to skip CDR because "the design was frozen at PDR and nothing has changed". Write the argument for and against, using the turnover result of §15.5.2 and the error-cost factors of §15.1. *(Answer: open.)*

**15.8** With 15 members at 6 hours per week over 40 weeks per year and the same 2.61 years, what systems engineering effort does the 10–15 % rule give, and how many hours per tailored document? *(Answer: 9 412 h total; 941 to 1 412 h; 78 to 118 h per document.)*

---

## References

- [CDS-14.1] Cal Poly, *CubeSat Design Specification (1U–12U)*, Rev 14.1 (CP-CDS-R14.1), February 2022.
- [CUBESAT-101] NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, NASA, October 2017.
- [D1] Newland, F., *Concurrent Spacecraft Design*, volume D1 of the open space book series, CC BY 4.0.
- [ECSS-E-ST-10] ECSS, *Space engineering — System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017.
- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009.
- [ECSS-TREES] ECSS Secretariat, *ECSS Standards Trees*, March 2025.
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D, effective 5 July 2023.
- [O1] Newland, F., *Spacecraft Mission Operations*, volume O1 of the open space book series, CC BY 4.0, Chapters 12 and 19.
- [STECKLEIN-2004] Stecklein, J. M., Dabney, J., Dick, B., Haskins, B., Lovell, R. & Moroney, G., "Error Cost Escalation Through the Project Life Cycle", 14th Annual INCOSE International Symposium, Toulouse, 2004.

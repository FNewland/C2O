# Chapter 9 — Technical Reviews from SRR to End of Life

> **Recommended background.** ECSS-M-ST-10C Rev.1 (*Project planning and implementation*), §4.4.3, which sets out the phases and the objectives of each project review; ECSS-M-ST-10-01C (*Organization and conduct of reviews*), the whole document, which is short; NPR 7123.1D, Appendix G (life-cycle review entrance and success criteria). This chapter builds on the gate criteria and board roles of *Concurrent Spacecraft Design* (D1) Chapter 16 §16.5–16.6, on the budgets of Chapter 7, the configuration baselines of Chapter 6 and the readiness reviews of *Spacecraft Mission Operations* (O1) Chapter 12. It opens Part III.

On 15 July 2024 the EOSAT-1 project held its preliminary design review. Six months of Phase B had produced a design that met almost every requirement, a mass estimate that did not fit the launch allocation written at the system requirements review, a propellant budget that closed under the project's own margin rule and failed under ESA's, and an imager that had not yet been tested outside a laboratory. A review board had three weeks to read 820 pages and decide whether the project could start detailed design. This chapter is about how such a decision is organised, what each review from SRR to the mission close-out review must establish, and how the evidence for it is assembled from the controlled files of the earlier chapters. D1 Chapter 16 described the SRR and PDR of a Phase A study and how to present at a review. Here the reviews run through the whole lifecycle, and the emphasis moves from presenting a design to judging one.

## Learning objectives

By the end of this chapter, you will be able to:

1. Organise a project review to ECSS-M-ST-10-01C: write the review procedure, assemble the data package, run the RID process from kick-off to the review authority meeting, and close out the actions
2. State the objectives and success criteria of SRR, PDR, CDR, QR, AR, ORR, FRR, LRR, CRR, ELR and MCR, and name the nearest NASA review for each from NPR 7123.1D Appendix G
3. Assemble a review data pack from controlled files (requirements, budgets, risks, verification status), score it against gate criteria and recommend a board outcome
4. Size a review in reviewer-hours and predict RID closure, so that a review has the depth its objectives need
5. Recognise the failure modes of reviews, using the Genesis mishap investigation, and design countermeasures into a review plan

---

## 9.1 What a review is for

A project review, in the words of ECSS-M-ST-10-01C §4.1, examines the technical status of a project at one point in time and assesses it against its targets and requirements, with independent participants who give management confidence in the progress being made. NPR 7123.1D says the same in its own terms: the entrance and success criteria of Appendix G are meant to show acceptable technical maturity, adequate planning, credible budget, schedule and risk, and readiness to proceed to the next phase (§G.1.3). Both documents tie the review to a decision. At the end of a review someone with authority decides whether the project moves on, and the review exists to give that person grounds.

*[Source: ECSS-M-ST-10-01 §4.1; NPR-7123 Appendix G §G.1.1–G.1.3]*

The properties below follow from this, and every later section of the chapter uses them.

**A review answers a stated question.** ECSS-M-ST-10C Rev.1 gives each project review a short list of primary objectives (§4.4.3). The PDR, for example, verifies the preliminary design against the project and system requirements, releases the final management, engineering and product assurance plans, releases the product tree, work breakdown structure and specification tree, and releases the verification plan with the model philosophy. A review whose objectives are not written down has no criterion against which it can be passed or failed.

**A review is held on evidence that already exists.** The data package is assembled from the controlled files: the requirement baseline (Chapter 2), the interface control documents (Chapter 5), the configuration status (Chapter 6), the budgets (Chapter 7), the design definition and justification files (Chapter 8), the risk register (Chapter 10), the cost and schedule (Chapter 11), the readiness assessments (Chapter 12) and the verification control document (Chapter 13). A team that writes new documents for a review has a configuration problem as well as a review problem, because the reviewed document and the controlled document will differ.

**A review is done by people who did not produce the evidence.** ECSS-M-ST-10-01C requires the review team to include representatives of the consumer with no direct involvement in the project activities (§5.2d) and requires the review authority to be chaired by an independent representative of the consumer (§5.2c). The independence has a practical reason. The authors of a design can no longer see the assumptions they made early, and a reader who comes to the documents without those assumptions will trip over them.

What a review cannot do is also worth stating. It cannot verify a design in detail, because a board of five or six people reading for three weeks covers a fraction of what the team produced over months. It samples. A good review samples where the risk is: the interfaces between organisations, the budgets with the least margin, the lowest-TRL items, the requirements without a verification method. Section 9.2.2 turns that into numbers, and §9.7 shows what happened when a review sampled the wrong places.

---

## 9.2 Conducting a review (ECSS-M-ST-10-01C)

### 9.2.1 Bodies, data package and RIDs

ECSS-M-ST-10-01C works with three parties, defined in its §3. The **consumer** specifies the project through a high-level requirement document and provides the money; the **customer** carries out the project within the resources the consumer allocates and implements the review recommendations; the **supplier** does the work under a business agreement with the customer. Two review bodies are formed for each review. The **review authority** (also called the review board) is appointed by the consumer, approves the review procedure, examines the review team's report, endorses or amends its recommendations and decides whether the review objectives have been met. The **review team** is appointed by the review authority, reads the documentation, raises review item discrepancies and assesses the supplier's answers; its leader approves RID contents and dispositions and writes the review team report.

*[Source: ECSS-M-ST-10-01 §3.2, §5.2, §5.3]*

For a university or small-company CubeSat the three parties collapse. EOSAT-1's consumer is the funding agency, its customer is the university project office and its supplier is the same university's engineering team plus a handful of equipment vendors. The roles still have to be filled by different people, because the separation between the person who decides, the people who read and the people who answer is what makes the decision independent.

The **review procedure** (DRD in Annex A) states the purpose and scope of the review, the applicable documents, the prerequisites for holding it, the objectives and success criteria, the review bodies and their members, the data management system for documents, RIDs and actions, the schedule of meetings, and the list of documents in the data package. Writing it forces the project to decide, weeks in advance, what it will be judged on.

The review then runs through a fixed sequence of events (§5.5), shown for the EOSAT-1 PDR in Figure 9.1:

1. **Prerequisite key point.** Confirms that the conditions for starting the review are met: the data package is complete and the documents are at the stated issue. If the prerequisites are not met, the review team leader proposes to the review authority a redefinition of the review, corrective actions, or postponement (§5.4b).
2. **Kick-off meeting.** Presents the review procedure, the product and the documentation, and formally authorises the start of the review.
3. **Review of the documentation.** Reviewers read the data package and record each problem, question or proposed solution on a RID.
4. **Coordination meeting.** The review team leader and the customer go through the RIDs, agree which issues go to the supplier, and release them.
5. **Collocation meeting.** Review team, customer and supplier go through the supplier's answers, agree the final disposition of each RID, identify actions and their due dates, and list the disagreements that go to the review authority.
6. **Review team close-out meeting.** Synthesises the collocation results, prepares the review team report and agrees the major issues for the review authority.
7. **Review authority meeting.** Confirms the review was performed to the procedure, examines the findings, endorses or amends the recommendations, makes decisions if mandated, confirms whether the objectives were achieved, and issues the review authority report.

![Figure 9.1](figures/out/fig_d2_09_1_review_flow.png)

**Figure 9.1** — The review sequence of ECSS-M-ST-10-01C §5.5 laid out for the EOSAT-1 PDR, with the flow of review item discrepancies from raising to disposition. Day offsets and RID counts are the teaching data set of this chapter [EXTENSION E9-2, E9-5]; the order of events is the standard's.

*[Source: ECSS-M-ST-10-01 §5.4–5.6, Annex A; EOSAT1_EXTENSIONS.md]*

A **review item discrepancy** is defined in ECSS-M-ST-10-01C §3.2.3 as an issue, identified by a reviewer, that does not comply with a requirement, a review objective or a design goal. Its minimum content (Annex B) is listed in Table 9.1. Of these fields, the citation and the classification matter most. Every RID cites the document and paragraph it is about, so that the discussion stays on the controlled text. And every RID is classified: **major** if the issue affects an objective of the review, **minor** if it is part of normal work (§5.6b). A review can pass with any number of minor RIDs; it passes with a major RID only if the review authority accepts a disposition for it.

**Table 9.1** — Minimum content of a RID (ECSS-M-ST-10-01C Annex B) with what each field is for.

| Field | Content | Why it is there |
|---|---|---|
| Issue and reference | The discrepancy and the document, page and paragraph it concerns | Keeps the discussion on controlled text; lets the author find it |
| Recommendation | The originator's proposed resolution | Makes the reviewer state what would satisfy them |
| Classification | Major or minor | Separates review objectives from normal work |
| Review team endorsement | Whether the review team adopts the RID | Filters duplicates and misunderstandings before the supplier answers |
| Supplier response | The supplier's position and proposed action | The answer the collocation meeting judges |
| Review team concurrence | Agreement, or not, with the response | Records whether the answer closed the issue |
| Actions | Action items with owners and dates | Turns the RID into tracked work |
| Status or close-out reference | Closed, open, to the board, with the reference that closed it | Makes closure auditable |
| Attachments | Supporting documents | Evidence for both sides |

*[Source: ECSS-M-ST-10-01 Annex B]*

A RID closes when the disposition and any associated actions have been agreed by all parties, and open RIDs go to the review authority for final disposition (§5.6f–g). In practice a RID ends in one of five states: withdrawn by the originator (usually after a clarification), rejected by the review team, closed at collocation with no action (the supplier's answer resolves it), accepted with an action, or passed to the review authority because the parties disagree. The originator is told when the action that closes their RID is closed (§5.6e), which keeps reviewers willing to come back to the next review.

### 9.2.2 The board, the decision and the depth of a review

The review authority decides. It has four realistic outcomes, which D1 §16.6.3 reduces to three:

- **GO**: objectives met; actions, if any, are normal work.
- **GO WITH ACTIONS**: objectives met on condition that named actions close by named dates; the next phase may start, but the project carries the actions as tracked items, and an action still open at the next review is itself a finding.
- **NO GO**: one or more objectives not met; the review is repeated, in full or as a delta review on the failed objectives.
- **Redefined or postponed review**: the prerequisites were not met and the review authority accepts the review team leader's proposal (§5.4b).

The NASA equivalents are similar. NPR 7123.1D's PDR entrance criteria begin by requiring that all RFAs and RIDs from the previous review have been resolved or have a timely closure plan (Table G-6, entrance criterion 1), which makes the carried-over action an explicit entry condition for the next review.

*[Source: ECSS-M-ST-10-01 §5.3.1, §5.4, §5.5.6; NPR-7123 Table G-6; D1 §16.6.3]*

**Sizing a review.** A review samples, and the size of the sample is set by reviewer time. Let a data package have $P$ pages, let a competent reviewer need $t_p$ minutes per page to read with attention (technical text with tables and equations), and let each page be read by $k$ reviewers. The reviewer effort is

$$H = \frac{k\,P\,t_p}{60}$$

hours, shared among $n$ reviewers over $D$ working days, so each reviewer spends $H/(nD)$ hours a day on the review. The EOSAT-1 PDR data package has 820 pages [EXTENSION E9-4]. At 6 minutes a page, a single reading takes 82 reviewer-hours, 13.7 hours for each of six reviewers. Reading every page twice, so that each document is seen by a specialist and by a generalist, takes 164 hours: 27.3 hours per reviewer, or 1.8 hours a day over the 15 working days between kick-off and the coordination meeting. That is a realistic load for volunteers who have other jobs, and it shows why a three-week review period is the minimum for a package of this size. Halve the period and either the pages read per reviewer double or the sample halves.

The same arithmetic applied to the review that is the main case study of §9.7 gives a sharp contrast. The Genesis sample return capsule avionics unit CDR covered 148 charts in four hours [GENESIS-MIB], 1.62 minutes per chart, with no time to read anything outside the meeting. A review at that rate can check that a topic was presented. It cannot check that the design is right.

*[Source: analysis/ch09_reviews.py; GENESIS-MIB Root Cause 3.2]*

**Predicting RID closure.** The actions a review raises must close before the next review. A simple model is enough to plan for this. Suppose each action closes after a time that is exponentially distributed with mean $\tau$, so that the expected number still open after $t$ weeks from $N_0$ actions is

$$N(t) = N_0\,e^{-t/\tau}.$$

With two classes of action (minor, mean $\tau_m$; major, mean $\tau_M$) the expected total is the sum of two such terms, and the probability that at least one of $N_M$ major actions is still open at time $T$ is

$$P_{open} = 1 - \left(1 - e^{-T/\tau_M}\right)^{N_M}.$$

For the EOSAT-1 PDR teaching data set, 64 RIDs were raised; 5 were withdrawn and 4 rejected, leaving 55 valid RIDs, 8 major and 47 minor. Twenty-one closed at collocation without action, 34 were accepted with an action (all 8 majors among them) and 3 major RIDs went to the review authority [EXTENSION E9-2]. With planning values of 6 weeks for a minor action and 14 weeks for a major one, the model gives 0.73 actions expected open at CDR, 35.0 weeks after PDR (a Monte Carlo of the same model gives 0.74), and 90 % of the actions closed after 18.3 weeks. The less comfortable number is the last one: the probability that at least one major action is still open at CDR is 0.496. A single major action with a 14-week mean has an 8.2 % chance of exceeding 35 weeks; with eight of them, one straggler is as likely as not. The project should therefore plan an interim action review, about halfway between PDR and CDR, to find and push the stragglers, which is what Figure 9.3 makes visible.

![Figure 9.3](figures/out/fig_d2_09_3_rids.png)

**Figure 9.3** — Expected open actions after the EOSAT-1 PDR, from the two-class exponential closure model (8 major actions, mean 14 weeks; 26 minor actions, mean 6 weeks). The total falls below 10 % of its initial value after 18.3 weeks; the major-action curve is still above zero at CDR, where the chance that one or more is open is about one half.

*[Source: analysis/ch09_reviews.py; EOSAT1_EXTENSIONS.md E9-2]*

The model is a planning tool. Its check is internal (the closed form agrees with the Monte Carlo to 0.01 actions) and its limiting cases are right: at $t = 0$ all actions are open, and as $\tau \to 0$ they close at once. The means are assumptions. A project that records the closure date of every action from its first review can replace them with its own values at the second.

---

## 9.3 Design reviews: SRR, PDR, CDR

D1 Chapter 16 gave gate criteria for an SRR at the end of Phase A and a PDR at the end of Phase B, written for a concurrent-design study. ECSS-M-ST-10C Rev.1 places the SRR during Phase B, after the contract has started, because a Phase B contract begins by updating the technical requirements specification produced at the PRR and by assessing a preliminary design definition and verification programme against it (§4.4.3.4.3). D1's SRR at the end of Phase A corresponds more closely to the ECSS PRR, whose objectives include the release of the technical requirements specification and the selection of the concepts carried into Phase B (§4.4.3.3.4). The difference matters only when a team mixes the two vocabularies; this book follows ECSS-M-ST-10C for the post-Phase-A reviews.

Table 9.2 lists the objectives of each project review in ECSS-M-ST-10C Rev.1 with the nearest NASA review from NPR 7123.1D Appendix G and the evidence a systems engineer should expect to see. Figure 9.2 draws the correspondence.

**Table 9.2** — Project reviews from SRR to MCR: ECSS objectives (paraphrased from ECSS-M-ST-10C Rev.1 §4.4.3), nearest NASA review (NPR 7123.1D Appendix G) and the systems engineering evidence each needs.

| ECSS review (phase) | Primary objectives | Nearest NASA review | SE evidence in the data pack |
|---|---|---|---|
| SRR (during B) | Release updated technical requirements specifications; assess preliminary design definition and verification programme | MDR/SDR (Table G-5) | Requirement baseline with rationale and methods; specification tree; first budgets; verification approach |
| PDR (end of B) | Verify preliminary design against requirements; release final management, engineering and PA plans, product tree, WBS, specification tree, verification plan with model philosophy | PDR (Table G-6) | Allocated baseline; ICDs issue 1; budgets with Phase B margins; trade-off reports; TRL assessment; risk register; SEP; verification plan |
| CDR (end of C) | Assess qualification status of critical processes; confirm external interface compatibility; release final design, AIT planning, flight manufacturing and test, user manual | CDR (Table G-7); PRR (Table G-8) for series production | Design baseline; ICDs final; budgets with Phase C margins; VCD with planned closure; manufacturing and AIT plans; all single-point failures with rationale |
| QR (during D) | Confirm verification has shown that the design, with margins, meets requirements; verification record complete at all levels; waivers and deviations acceptable | No direct equivalent; SIR (G-9) and TRR (G-10) cover parts | VCD closed for qualification; test reports; NCR and RFW status |
| AR (end of D) | Product free of workmanship errors; acceptance record complete; deliverables available; as-built against as-designed; waivers acceptable; acceptance data package complete; authorise delivery | SAR (Table G-11) | As-built configuration and FCA/PCA; acceptance test reports; NCRs dispositioned; acceptance data package |
| ORR (end of D) | Operational procedures ready and compatible with the flight system; operations teams ready; ground segment accepted for operations | ORR (Table G-12) | Validated procedures; training records; operations requirements verified (Chapter 14) |
| FRR (E, before launch) | Flight and ground segments, with tracking, communications and safety systems, ready for launch | MRR/FRR (Table G-13) | Open-item list closed or accepted; launch configuration; LEOP plan |
| LRR (E, just before launch) | Declare readiness of launcher, space and ground segments; authorise launch | Part of MRR/FRR and the launch provider's process | Final status poll |
| CRR (E, after commissioning) | Declare readiness for routine operations; usually marks hand-over to the operator | PLAR (Table G-14) | Commissioning report; baselines; residual anomalies |
| ELR (E, end of mission) | Mission has completed its useful operation; on-orbit elements configured for safe disposal | DR (Table G-17) | Remaining propellant and power; disposal plan; passivation plan |
| MCR (end of F) | All mission disposal activities adequately completed | DRR (Table G-18) precedes disposal; no NASA review after it | Disposal report; loss-of-signal confirmation |

*[Source: ECSS-M-ST-10 §4.4.3; NPR-7123 Appendix G Tables G-5 to G-18]*

![Figure 9.2](figures/out/fig_d2_09_2_crosswalk.png)

**Figure 9.2** — ECSS project reviews and NASA life-cycle and technical reviews in lifecycle order. Solid lines join close equivalents; dashed lines show partial overlap. NASA's critical event readiness review (CERR) has no fixed ECSS counterpart (ECSS-M-ST-10C §4.4.4 allows project-specific reviews), and ECSS's QR has no single NASA counterpart. The pairing is this book's reading of the two documents.

Some points about the design reviews are easy to miss.

**The direction of the review sequence reverses at CDR.** ECSS-M-ST-10C Rev.1 §4.4.1 describes reviews from the PRR to the PDR as top down: the top-level customer and its first supplier first, then down the customer–supplier chain. From the CDR to the AR the order reverses: the lowest-level supplier first, then up the chain. For EOSAT-1 this means that the propulsion unit supplier's CDR and the imager's CDR must be held before the spacecraft CDR, and their outcomes are inputs to it. A system CDR held before a unit CDR is reviewing a design that is not yet final.

**The PDR is the last review at which the requirement baseline can move cheaply.** After PDR the allocated baseline is under change control (Chapter 6) and the supplier contracts are written against it. NPR 7123.1D's PDR success criteria ask that the top-level requirements, including mission success criteria, technical performance measures and sponsor-imposed constraints, be agreed, finalised and consistent with the preliminary design, and that TBD and TBR items be clearly identified with acceptable plans and schedules for their disposition (Table G-6, success criteria 1 and 13). A PDR that passes with a requirement known to be broken, as EOSAT-1's mass requirement was, must therefore also start the formal change or deviation.

**The CDR releases manufacturing.** The first ECSS CDR objective is to assess the qualification and validation status of the critical processes and their readiness for Phase D. NASA's CDR asks for a list of all single-point failures, their effects and the rationale for accepting each (Table G-7, entrance criterion af). A CDR that reviews drawings but not processes, or that accepts single-point failures without written rationale, has left work for the QR that the QR cannot do, because by then the hardware exists.

---

## 9.4 Production and qualification reviews: QR and AR

### 9.4.1 Qualification review

The QR confirms that the verification process has shown that the design, including margins, meets the applicable requirements; that the verification record is complete at this and all lower levels of the customer–supplier chain; and that all waivers and deviations are acceptable (ECSS-M-ST-10C Rev.1 §4.4.3.6.3). It is a review of the verification control document (Chapter 13) more than of the hardware. Each requirement whose verification stage is qualification must be closed by a referenced test report, analysis report, review-of-design report or inspection report, and every open item must have a disposition.

How the QR relates to hardware depends on the model philosophy. A project with a dedicated qualification model tests the QM to qualification levels and durations, holds the QR on the QM results, and then builds and accepts flight models against a qualified design. EOSAT-1 follows the series baseline of a **protoflight model** plus engineering models for avionics and the imager, with no separate QM [EOSAT1_SERIES_BASELINE]. The flight spacecraft is tested once, at protoflight levels (qualification amplitudes with acceptance durations in the usual definition; V1, *Assembly, Integration and Test*, gives the levels), and both the QR and the AR are held on evidence from that one campaign. The series baseline gives the launch environment as a random maximum predicted environment of 5.57 grms and a protoflight random level of 8.19 grms. The QR asks whether the PFM campaign showed that the design meets its requirements with margin at those levels; the AR asks whether this particular unit is free of workmanship defects and matches its design. With one article the two questions are asked of the same data, and a single anomaly can be a design finding, a workmanship finding, or both.

NASA has no review called QR. The system integration review (Table G-9) checks that the component parts are mature enough to be integrated and that facilities, people and procedures are ready; the test readiness review (Table G-10) checks readiness for a specific test. Part of what ECSS asks of the QR is done at NASA within the verification process itself and audited at the SAR.

### 9.4.2 Acceptance review

The AR confirms that the product is free of workmanship errors and ready for operational use, that the acceptance verification record is complete, that the deliverables listed in the approved deliverable items list are available, that the as-built product matches the as-designed product down to its components, that all waivers and deviations are acceptable, that the acceptance data package is complete, and it authorises delivery and releases the certificate of acceptance (ECSS-M-ST-10C Rev.1 §4.4.3.6.4). The as-built against as-designed check is the physical configuration audit of Chapter 6; the completeness of the acceptance record against the requirements is the functional configuration audit. NASA's system acceptance review (Table G-11) has the same purpose: it verifies the completeness of the end products against their expected maturity and the requirements, and authorises acceptance for operational use or delivery to the launch site.

The AR is also the last review at which a nonconformance can be dispositioned on the ground. A major nonconformance that remains open at AR blocks the certificate of acceptance unless a request for waiver has been approved for it. ECSS-Q-ST-10-09C sets the nonconformance process and its review board; D4, *Product Assurance and Reliability*, covers it in depth. What the systems engineer brings to the AR is the link from each open nonconformance to the requirements it affects, through the VCD, so that the board sees which requirements are not met and why the project proposes to accept that.

*[Source: ECSS-M-ST-10 §4.4.3.6; NPR-7123 Tables G-9 to G-11; ECSS-Q-ST-10-09; EOSAT1_SERIES_BASELINE]*

---

## 9.5 Readiness reviews: ORR, FRR and LRR

O1 Chapter 12 describes the readiness reviews from the operations side, with a ten-line ORR checklist (O1 Table 12.4) and the observation that the ORR is the last point at which a gap can be closed without the spacecraft waiting for it. This section adds what the systems engineer brings.

ECSS-M-ST-10C Rev.1 places the **ORR** at the end of Phase D, alongside the AR, and gives it three objectives: verify that the operational procedures are ready and compatible with the flight system; verify that the operations teams are ready; accept and release the ground segment for operations (§4.4.3.6.5). The phrase "compatible with the flight system" is the systems engineer's part. Every operations procedure assumes values from the design: a telemetry limit, a mode transition, a timer, a power line number. Chapter 14 treats these as operations requirements (the OR-xxx set of X-04) and verifies them before the ORR, by demonstration on a simulator that runs the flight configuration. For EOSAT-1 that means that the 73 procedures of the card set are each validated against the current spacecraft database and the simulator, and that their validation is tied to a configuration baseline (O1 Table 12.4, line 1). If the configuration changes after the ORR, the affected procedures lose their validated status until they are re-run, which is the configuration-management rule of Chapter 6 applied to operations products.

NASA's ORR (Table G-12) asks that all system and support hardware, software, personnel, procedures and user documentation reflect the deployed state of the system and are operationally ready, which is the same check in different words.

The **FRR** verifies that the flight and ground segments, including tracking, communications and safety systems, are ready for launch, and the **LRR**, held just before launch, declares readiness of the launcher, space and ground segments and authorises the launch (§4.4.3.7.3–4). ECSS-M-ST-10C Rev.1 counts both as Phase E reviews. NASA's mission readiness review or flight readiness review (Table G-13) examines tests, demonstrations, analyses and audits that determine readiness for a safe and successful flight and subsequent operations. For a CubeSat on a rideshare, much of the launch readiness belongs to the launch provider and the dispenser operator; the project's FRR covers what the project controls (the spacecraft in launch configuration, its inhibits, the ground segment, the LEOP plan, the station bookings) and the LRR becomes the project's own GO poll before it hands the spacecraft over, which for EOSAT-1 happens weeks before T0. The systems engineering content of the FRR is the open-item list: every RID action, NCR, RFW, verification item marked for in-orbit closure and risk accepted along the way, each with a status and an owner.

*[Source: ECSS-M-ST-10 §4.4.3.6.5, §4.4.3.7; NPR-7123 Tables G-12, G-13; O1 Chapter 12]*

---

## 9.6 In-orbit and closing reviews: CRR, ELR and MCR

The **CRR** is held at the end of commissioning, as part of in-orbit verification, after a series of on-orbit tests designed to show that all elements of the system perform within specification. It declares readiness for routine operations and typically marks the formal hand-over of the system to the operator (§4.4.3.7.5). NASA's post-launch assessment review (Table G-14) evaluates readiness to proceed with full routine operations after post-launch deployment. The systems engineering content is the closure of the verification items that could only be closed in orbit: Chapter 13's VCD carries these as "open–IOV" and the commissioning report is their evidence.

The **ELR** verifies that the mission has completed its useful operation and ensures that all on-orbit elements are configured to allow safe disposal (§4.4.3.7.6). NASA holds a decommissioning review (Table G-17), which confirms the decision to terminate the mission and assesses readiness for safe decommissioning and disposal, and a disposal readiness review (Table G-18) before the final disposal. For EOSAT-1 the ELR checks the thruster against the disposal reserves that prop.yaml requires from mid-mission (40 m/s, the 35.60 m/s campaign plus 10 % rounded up, 170 h of firing and 500 starts), the battery, power and neutraliser state for about 459 arcs over 30 days, and the disposal and passivation procedure (O1 Chapter 19). Chapter 14 works the ELR evidence in detail.

The **MCR** ensures that all mission disposal activities are adequately completed (§4.4.3.8.3). It closes the project's books: the disposal report, the final configuration status, the archive, and the lessons learned, which ECSS-M-ST-10-01C asks every review team report to record (Annex C, item 5) and which this book turns into checks in Chapter 16.

*[Source: ECSS-M-ST-10 §4.4.3.7.5–4.4.3.8; NPR-7123 Tables G-14, G-17, G-18; prop.yaml dV policy; O1 Chapter 19]*

---

## 9.7 When reviews fail: Genesis

On 8 September 2004 the Genesis sample return capsule entered the atmosphere over Utah and its drogue parachute did not deploy; the capsule struck the ground. The mishap investigation board found the proximate cause in the avionics unit: the G-switch sensors that should have sensed deceleration and started the parachute sequence had been designed into the unit inverted. The board then asked why four processes had each failed to catch the error: the design process introduced it, the design review process did not detect it, the verification process did not detect it, and the Red Team review process did not uncover the failure in verification [GENESIS-MIB §5.1].

*[Source: GENESIS-MIB pp. 28–38]*

The review findings read as a list of what this chapter has argued for.

- **The CDR was too high-level to assess the design.** The avionics unit CDR consisted of a four-hour review of 148 charts with little technical content, insufficient for a box-level CDR; there was no noteworthy discussion of the G-switch sensors and no action was assigned on them (Root Cause 3.2). The depth calculation of §9.2.2 gives 1.62 minutes per chart.
- **Key people did not attend.** No one with a system-level view of the drogue deployment took part in the lower-level peer review, and no one from systems engineering took part in the drawing sign-offs (Root Cause 3.1).
- **The independent review was given too little time.** The Red Team had three days to review data products and meet the project, a period shortened to avoid affecting the project schedule; the board found the review insufficient in depth to meet its charter (Root Cause 3.3).
- **Review actions were not forced to closure.** A Red Team focus group recommended an action to coordinate with the avionics group on the parachute initiation system; the action was never completed because the Red Team process did not require actions to be closed (Root Cause 3.4).
- **Heritage lowered the guard.** The project believed the capsule's avionics unit to be a heritage or partly heritage design from Stardust. As a result the design reviews paid less attention to the pyrotechnic firing circuitry, the verification of the sensor orientation was done by comparison with the heritage design (incorrectly), and the Red Team groups did not review the design or the verification method because they judged a problem with a heritage design unlikely (Root Cause 4.1).

Each finding has a countermeasure in the ECSS process, and each countermeasure can be checked before a review is held. The depth problem is answered by sizing the review in reviewer-hours against the data package and by writing the review procedure so that box-level reviews see box-level documents. The attendance problem is answered by naming, in the review procedure, the system-level reviewers who must read each interface and each critical function. The time problem is answered by the prerequisite key point, which lets the review team leader propose postponement when the package is not ready, rather than shortening the reading. The action problem is answered by ECSS-M-ST-10-01C §5.6, under which a RID closes only when its actions are agreed and open RIDs go to the review authority. The heritage problem is answered by Chapter 12's rule that a heritage claim is a TRL claim and needs a technology readiness assessment whenever the design, environment or use has changed.

Chapter 13 takes up the verification side of Genesis (verification by similarity in place of the planned test), and Chapter 16 places Genesis alongside the other investigations.

---

## 9.8 EOSAT-1's review campaign

Table 9.3 lists EOSAT-1's reviews with their dates [EXTENSION X-07] and the interval from the previous one, computed from the milestone file.

**Table 9.3** — EOSAT-1 review campaign: dates (X-07, back-planned from orbit.yaml `t0_epoch` = 2026-08-20) and intervals.

| Review | Date | Interval from previous | Baseline established (Chapter 6) |
|---|---|---|---|
| Phase B kick-off | 2024-01-08 | — | — |
| SRR | 2024-03-18 | 70 d (10.0 weeks) | functional |
| PDR | 2024-07-15 | 119 d (17.0 weeks) | allocated |
| CDR | 2025-03-17 | 245 d (35.0 weeks, 8.0 months) | design |
| QR | 2026-01-19 | 308 d (44.0 weeks, 10.1 months) | qualified design |
| AR | 2026-05-11 | 112 d (16.0 weeks) | as-built |
| ORR | 2026-06-22 | 42 d (6.0 weeks) | operational |
| FRR | 2026-07-27 | 35 d | — |
| LRR | 2026-08-18 | 22 d | — |
| Launch (T0) | 2026-08-20 | 2 d | — |
| CRR | 2026-09-17 | 28 d | in-orbit reference |
| ELR | 2028-08-21 | 704 d (23.1 months) | — |
| MCR | 2028-10-16 | 56 d | — |

*[Source: analysis/ch09_reviews.py; d2_extensions.yaml milestones]*

### 9.8.1 Worked example 9A: the EOSAT-1 PDR data pack and board outcome

**Inputs.** The data pack is generated from the controlled files rather than written for the review. The numbers it carries are:

- *Margins* from Chapter 7 (NUMBERS H1–H3): wet mass at Phase B margins 14.96 kg against the SRR requirement SR-MASS-001 of 12.00 kg (the CDS Rev 14.1 6U typical maximum), a margin of −24.7 %; EOL power margin 41.2 % against capability, against the GSFC-STD-1000 Rule 1.06 Phase B threshold of 15 %. Like the rest of this pack, the margins are computed on the current configuration with Phase B allowances, so the ΔV line is that of the iodine thruster: 354.3 m/s against 65.75 m/s required under EOSAT-1's own policy (+288.6 m/s) and 75.67 m/s under the ESA assessment-study rule (+278.7 m/s). With the monopropellant module the project actually carried at PDR it read 66.9 m/s against 64.1 m/s (+2.8 m/s) and 74.0 m/s (−7.2 m/s), the conflict behind action 2 below (D2-DR-02).
- *Requirement status* [EXTENSION E9-1, teaching data set]: 205 requirements in the X-04 seed set (10 mission, 50 system, 100 subsystem, 25 interface, 20 operations); 44 of the 50 system requirements (88 %) allocated to children; 196 (95.6 %) with a verification method; 11 TBDs and 7 TBCs open, 8.8 % of the set.
- *Risks* from the X-09 register (Chapter 10): one critical risk (R-01, wet mass against launch allocation, 5 × 4 = 20), three high (R-02 ΔV erosion 12, R-04 imager TRL 12, R-07 unverified parameter change 10) and three medium.
- *Configuration*: a request for deviation on SR-MASS-001 raised before the review (Chapter 6, worked example 6C).
- *Readiness*: imager at TRL 5, the only unit below TRL 6 (Chapter 12).

**Method.** Score the pack against the PDR gate criteria of D1 Table 16.5.2, using D1's rule that a failed *must-pass* criterion produces a NO GO or a GO WITH ACTIONS. This book adds a rule for choosing between them: GO WITH ACTIONS when every failed must-pass criterion has a disposition already in the change process (a deviation, a waiver request, or an agreed design change) and a dated plan, NO GO when any does not, or when more than one must-pass criterion fails outright.

**Table 9.4** — EOSAT-1 PDR scorecard against D1 Table 16.5.2 (P pass, PA partial, F fail).

| # | Criterion | Priority | Status | Evidence in the pack |
|---|---|---|---|---|
| 1 | All requirements allocated to subsystems | Must | PA | 88 % of system requirements allocated; the 6 missing are in payload and thermal |
| 2 | Preliminary design complete | Must | P | Design definition file issue 1, all subsystems |
| 3 | All budgets close with Phase B margin | Must | F | Mass −24.7 % against 12.00 kg; power 41.2 % (pass); ΔV +288.6 m/s under EOSAT-1 rule, +278.7 m/s under ESA rule (former module: +2.8 and −7.2 m/s) |
| 4 | Equipment selected (BOM with TRL) | Must | P | BOM with TRL per X-05 |
| 5 | Interfaces defined (N², ICDs) | Must | P | ICD set issue 1 (Chapter 5) |
| 6 | Verification matrix with methods | Must | PA | 95.6 % of requirements with a method |
| 7 | No critical risk unmitigated | Must | P | R-01 critical; mitigation (RFD and allocation request) in progress |
| 8 | Test plan outline | Should | P | AIT plan outline |
| 9 | Software architecture | Should | P | Software architecture document |
| 10 | Bottom-up cost updated | Must | P | X-06 bottom-up (Chapter 11) |

*[Source: analysis/ch09_reviews.py; D1 Table 16.5.2; NUMBERS H1–H3]*

**Result.** One must-pass criterion fails (budgets) and two are partial (allocation, verification methods). The failed criterion has a disposition in the change process (the request for deviation on SR-MASS-001, raised before the review), so the recommendation is **GO WITH ACTIONS**, with these actions on the board's list:

1. Obtain a mission-specific mass allocation from the launch service provider and close the RFD before CDR; until then carry R-01 as critical (owner: systems engineer; due 2025-02-03, the waterfall date of Chapter 10).
2. Record in the SEP which ΔV margin policy governs the project and why. With the module of the day, the ΔV budget passed under one published rule and failed under another; the board must not leave the choice implicit (owner: project manager; due before the first CDR budget issue). After ECR-006 both rules pass and the action's successor is a margin line for thruster starts (Chapter 3, Table 3.4).
3. Allocate the six unallocated system requirements and assign methods to the nine requirements without one (owner: systems engineer; due PDR + 8 weeks).
4. Publish a closure plan with owner and date for each of the 18 TBD/TBC items (owner: systems engineer; due PDR + 4 weeks).
5. Hold a delta-PDR for the imager when its engineering model completes thermal-vacuum and imaging tests, since the imager enters Phase C at TRL 5 (Chapter 12, worked example 12A, which finds this a design-review issue in its own right).

**Sanity check.** The outcome is consistent with the evidence in two independent ways. The mass shortfall is real but cannot be solved by design at PDR: closing it under Phase B margins would need 2.96 kg off a 12.0 kg dry spacecraft, a quarter of its mass (Chapter 10), so the deviation route is the only credible disposition and the board should judge its plan rather than demand a redesign. And the review effort matched the pack: six reviewers reading 820 pages twice over 15 working days is 1.8 hours a day each, which allows a reading of the budgets and interfaces at the depth that found the ΔV policy question in the first place.

### 9.8.2 Worked example 9B: QR criteria and nonconformance status

**Inputs.** The PFM test campaign ended in January 2026. The project's nonconformance log for the campaign [EXTENSION E9-3, teaching data set] holds 27 NCRs, 5 major and 22 minor. At the QR 11 were open, 3 of them major; at the AR 6 remained open, 2 of them major, each with a request for waiver in preparation. Chapter 13 maintains a 30-requirement sample of the VCD: 10 of its requirements were planned to close by QR and 8 had closed; 20 were planned to close by AR and 14 had. At AR, six sample requirements were open against NCRs (SR-THM-001, SR-WDG-001, SR-CLK-001, SR-ITU-001, SR-CDS-001, SR-DRAG-001), each one a design-review finding the series baseline records (for example, the S-band power-flux density against ITU Article 21 limits and the first transmission before the CDS 45-minute rule), and three are planned for in-orbit closure (MR-001, SR-AOCS-001, SR-PL-001).

**Method.** Apply the three ECSS QR objectives as criteria:

**Table 9.5** — EOSAT-1 QR: the ECSS qualification review objectives applied as criteria to the evidence held at the review.

| QR objective (ECSS-M-ST-10C §4.4.3.6.3) | Check against the evidence | Status at QR |
|---|---|---|
| Verification shows that the design, with margins, meets requirements | Sample: 8 of 10 qualification-stage closures done | Not met for 2 requirements |
| Verification record complete at all levels | Two unit-level closures missing in the sample | Not met |
| Waivers and deviations acceptable | 3 major NCRs open; RFD on mass closed (allocation agreed) | Not met for the 3 majors |

**Result.** A strict reading gives NO GO at QR. With a protoflight model the project cannot repeat qualification on other hardware, so the practical outcome is a QR **GO WITH ACTIONS** whose actions are the three major NCR dispositions and the two missing closures, all due before AR, and an AR that checks them. At AR two major NCRs are still open. ECSS-M-ST-10C asks the AR to verify the acceptability of all waivers and deviations; the certificate of acceptance can be released only once those two RFWs are approved by the customer, which makes the RFW approval a prerequisite of the AR meeting. The project's sensible course is to hold the prerequisite key point a week earlier than usual and, if the RFWs are not approved, propose to the review authority a postponement of the AR rather than a conditional acceptance of hardware with an open major nonconformance.

**Sanity check.** The VCD sample closed 70 % of its AR-planned items by AR (14 of 20; Chapter 13). The NCR log is consistent with that: six requirements open against NCRs in the sample match six NCRs open in the log at AR, so every open NCR at AR maps to at least one requirement and no requirement is open against an NCR that the log shows closed.

### 9.8.3 Worked example 9C: CRR criteria from the commissioning closure

**Inputs.** O1's commissioning closure card COM-013 ends with a consolidated read-back of the attitude control, platform and payload against each earlier card's exit state, a poll of all positions, and the declaration of mission phase 6, held through one orbit (sim/configs/eosat1/procedures/commissioning/adcs_commissioning.md). O1 Table 12.2 gives LEOP a planning duration of 1–3 days and commissioning 2–4 weeks. X-07 places the CRR at T0 + 28 days.

**Method.** Write the CRR success criteria as observable states, each tied to the record that shows it, and check the planned date against the phase durations.

**Table 9.6** — EOSAT-1 CRR success criteria written as observable states, with the record that shows each and the source of the state.

| CRR criterion | Record | Source of the state |
|---|---|---|
| Every commissioning card executed and its exit state verified | COM-013 consolidated read-back; commissioning report per-unit section | COM-001…COM-012 exit states |
| Attitude control in the operational family with four wheels, gyros and star tracker as commissioned; attitude error below 1° | COM-013 step 1 telemetry | COM-003, COM-004, COM-005 |
| Platform clean: no load-shed latched, heaters as commissioned, bus voltage and state of charge in range, clock referenced | COM-013 step 2 | COM-001, COM-002, COM-008, LEOP-006 |
| Payload commissioned, calibrated and quiescent | COM-013 step 3; calibration record | COM-010, COM-011, COM-012 |
| Phase 6 declared and held through one orbit | Event log; COM-013 step 5 | COM-013 |
| In-orbit verification items closed or dispositioned | VCD entries marked open–IOV (MR-001, SR-AOCS-001, SR-PL-001) | Chapter 13 |
| Residual anomalies listed with owners | Commissioning report, open items | O1 Table 15.2 |

**Result.** LEOP and commissioning together take 15 to 31 days under O1's planning values; a CRR fixed at T0 + 28 days falls 3 days before the end of the longest case. The CRR should be scheduled on an event (seven days after COM-013 closes, to allow the commissioning report to be written) with T0 + 28 days as the planning date, so that a long commissioning moves the review instead of compressing the evidence. This is recorded as design-review finding **D2-DR-09** (Appendix G).

**Sanity check.** The criteria list reproduces the ECSS CRR objective (declare readiness for routine operations after on-orbit tests show that all elements perform within specification) and adds only what EOSAT-1's own records make observable; every criterion can be answered from telemetry or a document, which is the test O1 §12.2.2 applies to exit criteria.

---

## Summary

A project review is a decision taken on existing evidence by people who did not produce it. ECSS-M-ST-10-01C organises it around a consumer who appoints a review authority, a customer who runs the review and a supplier who answers; a review procedure fixes the objectives, success criteria, prerequisites and data package in advance; and a sequence of meetings from the prerequisite key point to the review authority meeting moves each review item discrepancy from raising to disposition. RIDs cite controlled text, are classed major or minor, and close only when their actions are agreed. ECSS-M-ST-10C Rev.1 gives the objectives of each review from SRR to MCR; NPR 7123.1D Appendix G gives NASA's entrance and success criteria, and the two map closely except at QR, LRR and the NASA critical event review. A review samples, so its depth must be sized: reviewer-hours against pages, and action closure against the time to the next review. For EOSAT-1, the PDR pack generated from the controlled files gives a GO WITH ACTIONS, with the mass deviation, the ΔV margin policy, the imager readiness and the requirement allocation as actions; the QR and AR on a single protoflight model hinge on the disposition of major nonconformances; and the CRR should be scheduled on the closure of the commissioning card rather than on a fixed date. Genesis shows the cost of a review that is too shallow, too short, missing the right people and lenient about heritage.

---

## Problems

**9.1** **RID writing.** The EOSAT-1 PDR power budget states "EOL generation 45.1 W; load 26.5 W; margin 41.2 %" with no statement of the beta angle, the operating profile or the array degradation model. Write one RID on this paragraph with all the Annex B fields you can fill as an originator, and classify it. *Answer: a correctly formed RID cites the budget document and paragraph, states that the margin cannot be assessed without its conditions (worst-beta day, β = −31.2°, nominal imaging profile, 3-year linear ageing), recommends adding them, and is minor, because the conditions exist in the power tool output and the margin (41.2 % against the 15 % Phase B threshold) is not in doubt.*

**9.2** **Review sizing.** An EOSAT-1 CDR data package has 1 400 pages. The board has five reviewers and wants every page read twice at 6 minutes a page. (a) How many reviewer-hours does the reading take? (b) How many working days are needed if no reviewer can give more than 2.5 hours a day? *Answer: (a) 2 × 1 400 × 6 / 60 = 280 h; (b) 280 / (5 × 2.5) = 22.4, so 23 working days.*

**9.3** **RID closure.** A CDR raises 40 actions: 6 from major RIDs (mean closure 12 weeks) and 34 from minor RIDs (mean 5 weeks). QR is 44 weeks later. Using the exponential model, find (a) the expected number of open actions at QR and (b) the probability that at least one major action is open at QR. *Answer: (a) 34 e^(−8.8) + 6 e^(−3.667) = 0.005 + 0.153 = 0.16; (b) 1 − (1 − e^(−3.667))^6 = 1 − (0.9744)^6 = 0.144.*

**9.4** **Disposition.** Disposition each of these PDR RIDs as withdrawn, rejected, closed at collocation, accepted with action, or to the review authority, and justify: (a) "The ICD gives the 5 V rail tolerance as ±5 % but the EPS specification says ±3 %" (supplier agrees); (b) "The SEP does not say which ΔV margin rule applies" (supplier says the EOSAT-1 rule is obvious from prop.yaml); (c) "Reviewer could not find the thermal model" (it is in annex D); (d) "The risk register lacks R-08, battery cell short" (supplier disagrees that it is credible). *Answer: (a) accepted with action (correct one document, update the ICD); (b) to the review authority if the supplier will not record the rule, because it affects a review objective (budgets close with margin) and the parties disagree; (c) withdrawn after clarification; (d) to the review authority if unresolved at collocation, or accepted with action to assess it (the series baseline lists the shorted-cell case as an S3 finding, so the reviewer has grounds).*

**9.5** **CDR scorecard.** At the EOSAT-1 CDR the wet mass estimate is 14.09 kg with Phase C margins, the mission-specific allocation is 14.95 kg, the EOL power margin is 41.2 %, the ΔV margin under the recorded EOSAT-1 rule is +288.6 m/s, two of 30 sampled requirements lack a planned closure, and the imager EM test passed. Compute the mass margin against the allocation and recommend an outcome. *Answer: (14.95 − 14.09)/14.95 = 5.7 %, positive; with every budget closing and two planning gaps that are normal work, GO WITH ACTIONS (the two closure plans) or GO if the board treats them as minor.*

**9.6** **ORR checklist.** Using O1 Table 12.4 and §9.5, list four ORR items that only a systems engineer can supply, with the record for each. *Answer (any four): the configuration baseline against which the cards were validated; the list of operations requirements and their verification status (Chapter 14); the on-board fault-protection configuration that will fly; the open-item list of RIDs, NCRs, RFWs and accepted risks; the in-orbit verification items carried to the CRR.*

**9.7** **Genesis redesign.** Rewrite the Genesis avionics unit CDR as a review procedure: state three prerequisites, two named attendees, the data package and the minimum review period you would require for a 148-chart presentation backed by a 300-page design file. Use 6 minutes per page and three reviewers each reading the whole file. *Answer: prerequisites such as complete design file, schematics and drawings at the issue reviewed, and the verification plan for each critical function (G-switch orientation included); attendees such as the EDL systems engineer and the flight-system systems engineer; reading 3 × 300 × 6 / 60 = 90 h, 30 h per reviewer, so at least 15 working days at 2 h a day before the meeting.*

**9.8** **ELR evidence.** EOSAT-1 reaches its ELR with 260 m/s of ΔV remaining (estimated from the iodine gauging) and 290 thruster starts used, against the 848 that the life test is to qualify. The prop.yaml policy reserves 40 m/s and 500 starts from mid-mission; the disposal campaign is 35.60 m/s in about 459 arcs. Compute the margins above the policy and above the bare campaign, say which one binds, and state one further check the ELR must make before the campaign starts. *Answer: ΔV 260 − 40 = +220 m/s above policy and 260 − 35.60 = +224.4 m/s above the campaign; starts 848 − 290 = 558 left, +58 above the reserve and +99 above the 459 arcs. Starts bind. Further checks include the health of both neutralisers, the battery for 30 days of one arc per orbit, the 180° yaw the retrograde arcs require, and the passivation steps (O1 Chapter 19).*

---

## References

- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009.
- [ECSS-M-ST-10-01] ECSS, *Space project management — Organization and conduct of reviews*, ECSS-M-ST-10-01C, 15 November 2008.
- [ECSS-Q-ST-10-09] ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018.
- [NPR-7123] NASA, *NASA Systems Engineering Processes and Requirements*, NPR 7123.1D, 2023, Appendix G.
- [NPR-7120] NASA, *NASA Space Flight Program and Project Management Requirements*, NPR 7120.5F, 2021.
- [NASA-PMH] Osborne, T. L., *NASA Space Flight Program and Project Management Handbook*, NASA/SP-20220009501, 2022.
- [GENESIS-MIB] Ryschkewitsch, M. (chair), *Genesis Mishap Investigation Board Report*, Volume I, NASA, 2006.
- [CUBESAT-101] NASA CubeSat Launch Initiative, *CubeSat 101*, 2017.
- [EOSAT1_SERIES_BASELINE] Series editor, *EOSAT-1 series baseline*, books/kit, 1 December 2026.
- [D1] Newland, F., *Concurrent Spacecraft Design*, Chapter 16.
- [O1] Newland, F., *Spacecraft Mission Operations*, Chapters 12, 15 and 19.

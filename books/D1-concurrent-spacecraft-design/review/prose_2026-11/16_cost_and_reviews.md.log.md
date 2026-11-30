# Prose rewrite log: 16_cost_and_reviews.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Learning objectives
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements; prices are illustrative (2026) unless a fiscal year is stated.
- AFTER: Vendor products named in this chapter are representative examples, and naming one does not endorse it; prices are illustrative (2026) unless a fiscal year is stated.

### 16.1 Cost estimation methodologies
- BEFORE: The difference is that cost cannot be measured on a bench — it is *estimated*, and the quality of the estimate depends on how much of the design exists when the estimate is made.
- AFTER: Unlike mass or power, cost cannot be measured on a bench. It is *estimated*, and the quality of the estimate depends on how much of the design exists when the estimate is made.

### 16.1 Cost estimation methodologies > 16.1.1 Three primary methods
- BEFORE: The three methods are not alternatives but a sequence: the estimate narrows as the lifecycle proceeds, from a parametric band at mission-concept review to a bottom-up figure at CDR. Figure 16.1 shows this funnel — the uncertainty band narrows from ± 50 % to ± 10 % as the estimating method changes with design maturity.
- AFTER: The three methods are used in sequence, and the estimate narrows as the lifecycle proceeds, from a parametric band at mission-concept review to a bottom-up figure at CDR. Figure 16.1 shows this funnel, in which the uncertainty band narrows from ± 50 % to ± 10 % as the estimating method changes with design maturity.

### 16.1 Cost estimation methodologies > 16.1.2 Parametric cost estimating relationships (CERs)
- BEFORE: A CER is only as good as the database behind it: it must not be used outside the mass and technology range of the missions it was fitted to.
- AFTER: A CER inherits the limits of the database behind it and must not be used outside the mass and technology range of the missions it was fitted to.

### 16.1 Cost estimation methodologies > 16.1.3 A mass-based CER set (illustrative)
- BEFORE: Published subsystem CER sets — the US Air Force Unmanned Space Vehicle Cost Model (USCM), whose CERs are reproduced in the SMAD texts, the Aerospace Corporation SSCM (§16.1.4) and NASA's Project Cost Estimating Capability (PCEC), a general-public-release Excel tool — are fitted to databases of real spacecraft and remain the property of their owners; use them from the source for real estimates.
- AFTER: Published subsystem CER sets are fitted to databases of real spacecraft and remain the property of their owners: the US Air Force Unmanned Space Vehicle Cost Model (USCM), whose CERs are reproduced in the SMAD texts; the Aerospace Corporation SSCM (§16.1.4); and NASA's Project Cost Estimating Capability (PCEC), a general-public-release Excel tool. Use them from the source for real estimates.

### 16.1 Cost estimation methodologies > 16.1.4 SSCM (Small Satellite Cost Model)
- BEFORE: - COTS hardware costs are catalogue prices, not mass-based CERs
- AFTER: - COTS hardware is costed at catalogue prices instead of with mass-based CERs

### 16.1 Cost estimation methodologies > 16.1.6 Worked example: parametric versus bottom-up for the 3U EO CubeSat
- BEFORE: The "parametric" column is catalogue-calibrated — class prices for each subsystem rather than the mass-based CERs of §16.1.3, which §16.1.5 showed to be unusable at this mass:*
- AFTER: The "parametric" column is catalogue-calibrated: it uses class prices for each subsystem rather than the mass-based CERs of §16.1.3, which §16.1.5 showed to be unusable at this mass:*

### 16.1 Cost estimation methodologies > 16.1.6 Worked example: parametric versus bottom-up for the 3U EO CubeSat
- BEFORE: The selected fine-pointing AOCS — a discrete star tracker and four wheels — costs about twice its class price, and the cheaper lines do not offset it.
- AFTER: The selected fine-pointing AOCS (a discrete star tracker and four wheels) costs about twice its class price, and the cheaper lines do not offset it.

### 16.2 Cost breakdown structure (WBS) > 16.2.1 Standard CubeSat WBS
- BEFORE: The percentages (Figure 16.2) are typical of a university or small-company CubeSat and are a starting allocation, not a law: a mission with a custom payload will push 4.0 towards 35 %, and a mission bought as a turnkey bus will collapse 5.0 and 6.0 into a single procurement line.
- AFTER: The percentages (Figure 16.2) are typical of a university or small-company CubeSat and are a starting allocation that each mission adjusts: a mission with a custom payload will push 4.0 towards 35 %, and a mission bought as a turnkey bus will collapse 5.0 and 6.0 into a single procurement line.

### 16.2 Cost breakdown structure (WBS) > 16.2.2 Cost by phase
- BEFORE: The shares below are this book's indicative values for a small mission, not data from a published survey:
- AFTER: The shares below are this book's indicative values for a small mission and do not come from a published survey:

### 16.4 Cost risk and confidence levels
- BEFORE: Point estimates are misleading. Every cost estimate has uncertainty, and the standard practice is to express cost as a probability distribution rather than a single number.
- AFTER: Every cost estimate has uncertainty, so a point estimate on its own misleads, and the standard practice is to express cost as a probability distribution rather than a single number.

### 16.4 Cost risk and confidence levels > 16.4.1 Uncertainty by cost element
- BEFORE: Its cumulative form is the **S-curve** of Figure 16.3 — the probability that the mission costs no more than a given amount — from which the confidence levels are read.
- AFTER: Its cumulative form is the **S-curve** of Figure 16.3 (the probability that the mission costs no more than a given amount), from which the confidence levels are read.

### 16.4 Cost risk and confidence levels > 16.4.1 Uncertainty by cost element
- BEFORE: For this mostly-COTS mission, whose largest element is a fixed-price launch, the per-element table gives P80 ≈ 1.06 × P50 — well below the 1.3 rule of thumb in §16.4.2. The difference is deliberate: the rule of thumb also covers the correlated, programme-level growth that per-element distributions do not capture (requirement changes, schedule slip that drives every labour line, a payload that turns out to need a second iteration), which is why the NASA Cost Estimating Handbook requires inter-element correlation to be quantified in a simulation-based cost-risk analysis (Appendix G, carried into the joint cost-and-schedule confidence level of Appendix J), and why the rule of thumb is still the better planning figure at Phase A.
- AFTER: For this mostly-COTS mission, whose largest element is a fixed-price launch, the per-element table gives P80 ≈ 1.06 × P50, well below the 1.3 rule of thumb in §16.4.2. The difference is deliberate. The rule of thumb also covers the correlated, programme-level growth that per-element distributions do not capture (requirement changes, schedule slip that drives every labour line, a payload that turns out to need a second iteration). For that reason the NASA Cost Estimating Handbook requires inter-element correlation to be quantified in a simulation-based cost-risk analysis (Appendix G, carried into the joint cost-and-schedule confidence level of Appendix J), and the rule of thumb remains the better planning figure at Phase A.

### 16.4 Cost risk and confidence levels > 16.4.2 Confidence levels
- BEFORE: It belongs to the project manager, not to the subsystem leads, and is released against the risk register of Chapter 15 — a risk that materialises draws on the reserve; a risk that is retired returns its share.
- AFTER: It belongs to the project manager rather than the subsystem leads, and it is released against the risk register of Chapter 15: a risk that materialises draws on the reserve, and a risk that is retired returns its share.

### 16.4 Cost risk and confidence levels > 16.4.3 Returning to UniSat-1: cost structure
- BEFORE: **No cost drivers from complexity.** There is no AOCS software development, no deployable-mechanism qualification, no propulsion integration, no thermal-vacuum testing of heaters — all of which add 16–80 kCAD each on a 3U mission.
- AFTER: **No cost drivers from complexity.** There is no AOCS software development, no deployable-mechanism qualification, no propulsion integration, no thermal-vacuum testing of heaters; on a 3U mission each of these adds 16–80 kCAD.

### 16.5 Design reviews: gate criteria and presentation
- BEFORE: The sequence of gates — MCR, SRR, SDR, PDR, CDR, TRR, QR, then the operations reviews ORR, FRR, LRR, CRR and ELR — and the key question each one answers are given in Chapter 1 Table 1.3 and are not repeated here.
- AFTER: The sequence of gates (MCR, SRR, SDR, PDR, CDR, TRR, QR, then the operations reviews ORR, FRR, LRR, CRR and ELR) and the key question each one answers are given in Chapter 1 Table 1.3 and are not repeated here.

### 16.5 Design reviews: gate criteria and presentation > 16.5.3 Presenting at a review
- BEFORE: - Show evidence, not just assertions ("Link-budget analysis shows 4.2 dB margin at worst case")
- AFTER: - Back each claim with evidence ("Link-budget analysis shows 4.2 dB margin at worst case")

### 16.5 Design reviews: gate criteria and presentation > 16.5.3 Presenting at a review
- BEFORE: - Answer questions directly; say "I don't know — we will take an action" if needed
- AFTER: - Answer questions directly; say "I don't know; we will take an action" if needed

### 16.5 Design reviews: gate criteria and presentation > 16.5.3 Presenting at a review
- BEFORE: - Skip backup slides — have the detailed data ready for the question-and-answer period
- AFTER: - Skip backup slides; have the detailed data ready for the question-and-answer period

### 16.6 Conducting a review board
- BEFORE: An independent board — people who did not do the design — evaluates the project against the gate criteria. The independence is the point: the board exists to find what the team can no longer see.
- AFTER: An independent board of people who did not do the design evaluates the project against the gate criteria. Its independence matters because the board exists to find what the team can no longer see.

### 16.6 Conducting a review board > 16.6.3 Outcome
- BEFORE: The board closes with one of three recommendations — **GO**, **NO GO**, or **GO WITH ACTIONS** — announced by the Chair, together with a list of action items, each with a responsible person and a deadline.
- AFTER: The board closes with one of three recommendations (**GO**, **NO GO** or **GO WITH ACTIONS**), announced by the Chair together with a list of action items, each with a responsible person and a deadline.

### Problems
- BEFORE: **Learning curve — exact versus approximate.** For first-unit cost $C_1 =$ 1 260 kCAD and learning rates of 95 %, 90 % and 85 %, compute the total cost of 8, 16 and 32 units using (a) the exact sum $C_1\sum i^{\log_2 L}$ and (b) the continuous approximation of §16.3.1.
- AFTER: **Learning curve: exact versus approximate.** For first-unit cost $C_1 =$ 1 260 kCAD and learning rates of 95 %, 90 % and 85 %, compute the total cost of 8, 16 and 32 units using (a) the exact sum $C_1\sum i^{\log_2 L}$ and (b) the continuous approximation of §16.3.1.

### Problems
- BEFORE: **SRR readiness.** For the UniSat-1 design developed in Chapters 5, 8, 9, 11, 13, 14 and 15, assess each SRR criterion of §16.5.1 as pass, partial or fail, name the evidence (section and table number), and write the action item — owner, deliverable, date — for each criterion that is not a clear pass.
- AFTER: **SRR readiness.** For the UniSat-1 design developed in Chapters 5, 8, 9, 11, 13, 14 and 15, assess each SRR criterion of §16.5.1 as pass, partial or fail, name the evidence (section and table number), and write the action item (owner, deliverable, date) for each criterion that is not a clear pass.

### Problems
- BEFORE: **Presentation.** Draft a six-slide outline for a PDR presentation of the 3U EO mission — mission need, why space, system design and budgets, equipment and verification, risk and cost, operations — and for each slide write the one-sentence conclusion that opens it, in the "lead with the conclusion" form of §16.5.3, with the figure or table of this book that would serve as its evidence.
- AFTER: **Presentation.** Draft a six-slide outline for a PDR presentation of the 3U EO mission (mission need, why space, system design and budgets, equipment and verification, risk and cost, operations), and for each slide write the one-sentence conclusion that opens it, in the "lead with the conclusion" form of §16.5.3, with the figure or table of this book that would serve as its evidence.

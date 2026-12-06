# Chapter 11 — Cost, Schedule and Earned Value

> **Recommended background.** ECSS-M-ST-10C Rev.1, §4.3.4–4.3.7 (product tree, work breakdown structure, work packages, organisation breakdown structure); ECSS-M-ST-60C (*Cost and schedule management*); the NASA Work Breakdown Structure Handbook, the NASA Schedule Management Handbook (§5.7 on schedule margin) and the NASA Earned Value Management Implementation Handbook; NASA Cost Estimating Handbook v4.0, Appendices G and J. This chapter continues *Concurrent Spacecraft Design* (D1) Chapter 16, which introduced parametric, analogy and bottom-up estimating, a Monte Carlo S-curve and confidence levels for a Phase A study. It uses the product tree of Chapter 8, the review dates of Chapter 9 and the risk register of Chapter 10.

In April 2025, fifteen months after the Phase B kick-off and a month after the CDR, the EOSAT-1 project manager compared the work done against the plan and the money spent against the work. The project had done 48 % of its development work, had planned to have done 55 % by then, and had spent 56 % of its development budget. Those three numbers, read with the formulas of this chapter, say that the project will finish over budget by about a sixth and up to four and a half months late, against a launch that will not wait and a schedule margin of eight weeks. This chapter builds the machinery that produces such a statement: a work breakdown structure derived from the product tree, a network schedule with a critical path and an explicit schedule margin, a cost estimate refined from parametric to bottom-up and expressed as a probability distribution, and the earned value indicators that compare progress with plan. It closes by asking what a small project should take from methods designed for programmes a thousand times its size.

## Learning objectives

By the end of this chapter, you will be able to:

1. Build a product-oriented work breakdown structure and dictionary from a product tree (ECSS-M-ST-10C §4.3.5; NASA WBS Handbook) and roll the estimate up through it
2. Build an activity network, compute early and late dates, total float and the critical path, and size and place schedule margin
3. Explain why mass-based cost estimating relationships fail at CubeSat mass, refine an estimate to engineering build-up, and express it as a confidence distribution, including the effect of correlation between elements
4. State NASA's joint cost and schedule confidence level policy and the thresholds at which it applies
5. Compute and interpret the earned value indicators (CV, SV, CPI, SPI, EAC, VAC, TCPI) and an earned-schedule forecast, and judge which forecast to believe

---

## 11.1 From product tree to WBS

ECSS-M-ST-10C Rev.1 defines the work breakdown structure as the principal structure for managing a project, the framework for managing cost, schedule and technical content. It divides the project into manageable work packages organised by the nature of the work, and it is derived from the product tree, with selected elements extended to include support functions (management, engineering, product assurance) and associated services such as test facilities (§4.3.5). A **work package** is any element of the WBS, down to the lowest level that can be measured and managed for planning, monitoring and control; the supplier identifies **control work packages** at the level where it needs visibility, and these together cover the whole scope (§4.3.6). The **organisation breakdown structure** shows the key personnel and the party responsible for each work package (§4.3.7).

The NASA WBS Handbook describes a WBS as a product-oriented family tree of the hardware, software, services and other work products of the project, and gives a standard set of Level 2 elements for space flight projects: 01 project management, 02 systems engineering, 03 safety and mission assurance, 04 science and technology, 05 payload, 06 spacecraft, 07 mission operations system, 08 launch vehicle and services, 09 ground systems, 10 systems integration and testing, 11 education and public outreach. Elements that do not apply may be deleted.

*[Source: ECSS-M-ST-10 §4.3.4–4.3.7; NASA-WBS Appendix A]*

The two approaches differ in emphasis rather than principle. ECSS starts from the product tree and adds the enabling work; NASA starts from a standard template and tailors it. In both, the WBS must contain every piece of work the project will pay for, once. The usual name for this is the 100 % rule: the children of each element sum to exactly the parent's scope. Work missing from the WBS is missing from the estimate and from the schedule, which is the most common way a bottom-up estimate comes in low.

**The WBS dictionary.** Each element has a dictionary entry: its scope (what is included and, as important, what is not), its deliverables, its responsible person from the OBS, its interfaces with other elements, and its link to the product tree item, the requirement specification and the cost account. The dictionary is where the boundaries between work packages are settled. Who pays for the harness between the propulsion module and the spacecraft structure, the platform element or the propulsion element? Who owns the integration of the imager into the spacecraft, the payload element or the AIT element? An undecided boundary becomes either a gap (nobody budgeted it) or an overlap (two people budgeted it), and both are found late.

EOSAT-1's WBS (Figure 11.1) follows the ECSS route. Level 1 separates management, the space segment, launch, the ground segment and operations; Level 2 under the space segment follows the product tree of Chapter 8 (platform, payload) and adds the enabling work that does not belong to one product (flight software, assembly integration and test). The values are the X-06 bottom-up estimate in kCAD 2025.

![Figure 11.1](figures/out/fig_d2_11_1_wbs.png)

**Figure 11.1** — EOSAT-1 work breakdown structure to Level 2 under the space segment, with the X-06 bottom-up estimate (kCAD 2025) rolled up through it. Platform lines are listed under 2.1.

**Table 11.1** — EOSAT-1 WBS roll-up (kCAD 2025, X-06 bottom-up, all values assumed pending vendor quotes).

| WBS element | Content (dictionary summary) | kCAD | Share |
|---|---|---|---|
| 1 Project management, SE, PA | Management, systems engineering, product assurance, reviews | 123 | 5.8 % |
| 2.1 Platform | Structure, EPS, OBDH, AOCS, TT&C, thermal, harness, propulsion module | 644 | 30.6 % |
| 2.2 Payload | Imager development, EM and PFM, cooled focal plane | 300 | 14.2 % |
| 2.3 Flight software | On-board software beyond supplier firmware | 76 | 3.6 % |
| 2.4 Assembly, integration and test | Spacecraft integration, protoflight test campaign, GSE, facilities | 113 | 5.4 % |
| 3 Launch services | Rideshare slot, dispenser integration | 615 | 29.2 % |
| 4 Ground segment | Station network access, mission control adaptation | 47 | 2.2 % |
| 5 Operations | 1.5 FTE for the 2-year active phase plus disposal | 190 | 9.0 % |
| **Total** | | **2 108** | 100 % |

*[Source: analysis/ch11_cpm.py; EOSAT1_EXTENSIONS X-06; d2_extensions.yaml bottom_up]*

The space segment (2.x) totals 1 133 kCAD, 54 % of the project and more than launch, ground and operations together (852 kCAD). The roll-up equals the X-06 total exactly, which the script asserts; a WBS whose roll-up does not match the estimate it claims to structure has a missing or duplicated element.

---

## 11.2 Scheduling

### 11.2.1 Networks, critical path and float

A schedule built as a list of dated bars says when work is planned; it does not say what happens to the end date when a bar moves. An **activity network** does. Each activity has a duration and a set of predecessors that must finish before it can start (finish-to-start links are enough for most project schedules). The **critical path method** (CPM) computes, for each activity:

- the **early start** $ES$ and **early finish** $EF = ES + d$, by a forward pass in which $ES$ is the largest $EF$ of the predecessors;
- the **late finish** $LF$ and **late start** $LS = LF - d$, by a backward pass from the project end, in which $LF$ is the smallest $LS$ of the successors;
- the **total float** $TF = LS - ES$, the time the activity can slip without moving the project end.

Activities with zero total float form the **critical path**; a slip on any of them moves the end date by the same amount. The NASA Schedule Management Handbook stresses a distinction that small teams often blur: float is a computed property of the network logic, and it is not schedule margin.

*[Source: NASA-SCHED §5.7; analysis/ch11_cpm.py]*

The CPM solver used in this chapter (`analysis/ch11_cpm.py`) is checked against a six-activity network solved by hand: A (3 weeks), B (4, after A), C (2, after A), D (5, after B), E (3, after C), F (2, after D and E). By hand, the project takes 14 weeks, the critical path is A–B–D–F, and C and E each have 4 weeks of float. The solver reproduces all three results and asserts them every time it runs.

**The EOSAT-1 network.** Table 11.2 lists the Phase B–D activities of EOSAT-1 [EXTENSION E11-1], with durations in weeks chosen so that the network's early dates reproduce the X-07 review dates. Review meetings are milestones of zero duration.

**Table 11.2** — EOSAT-1 Phase B–D activity network and CPM results (weeks from the Phase B kick-off on 2024-01-08).

| ID | Activity | Duration (wk) | Predecessors | ES | EF | Total float |
|---|---|---|---|---|---|---|
| A | System definition, requirement baseline | 10 | — | 0 | 10 | 0 |
| — | **SRR** | 0 | A | 10 | 10 | 0 |
| B | Bus preliminary design | 17 | SRR | 10 | 27 | 0 |
| C | Imager EM design and build | 26 | SRR | 10 | 36 | 0 |
| D | Imager EM thermal-vacuum and imaging test | 8 | C | 36 | 44 | 0 |
| — | **PDR** | 0 | B | 27 | 27 | 0 |
| E | Propulsion module procurement (long lead) | 52 | PDR | 27 | 79 | 17 |
| F | Bus detailed design | 35 | PDR | 27 | 62 | 0 |
| G | Imager detailed design from EM results | 18 | D, PDR | 44 | 62 | 0 |
| H | Avionics EM and FlatSat | 24 | PDR | 27 | 51 | 11 |
| — | **CDR** | 0 | F, G, H | 62 | 62 | 0 |
| I | Bus PFM units procurement and build | 30 | CDR | 62 | 92 | 4 |
| J | Imager PFM build and unit test | 34 | CDR | 62 | 96 | 0 |
| L | PFM integration | 6 | I, J, E | 96 | 102 | 0 |
| M | Protoflight environmental test campaign | 4 | L | 102 | 106 | 0 |
| — | **QR** | 0 | M | 106 | 106 | 0 |
| O | Final functional tests, FCA/PCA, acceptance data package | 16 | QR | 106 | 122 | 0 |
| — | **AR** | 0 | O | 122 | 122 | 0 |
| P | Operations products (cards, database) | 20 | CDR | 62 | 82 | 26 |
| S | Operational validation, simulation campaign | 14 | P, QR | 106 | 120 | 2 |

*[Source: analysis/ch11_cpm.py; EOSAT1_EXTENSIONS.md E11-1]*

![Figure 11.2](figures/out/fig_d2_11_2_cpm.png)

**Figure 11.2** — The EOSAT-1 network as a Gantt chart: critical activities in orange, others in blue with their total float hatched, review milestones dotted, and the schedule margin between the acceptance review and the required delivery date shaded.

Two critical paths run in parallel to CDR: the bus path (A, B, F) and the imager path (A, C, D, G). After CDR the imager path (J) is critical and the bus PFM (I) has 4 weeks of float. The propulsion unit, the classic long-lead item, has 17 weeks of float in this plan only because it is ordered at PDR; ordered at CDR it would finish at week 114 and push PFM integration back by 18 weeks. The point of finding long-lead items in Phase B (ECSS-M-ST-10C §4.4.3.4.1 lists "initiate any long-lead item procurement" among the Phase B tasks) is visible directly in the float column.

The network also shows what the imager's maturity costs. The imager EM test (D) finishes at week 44, 17 weeks after PDR. If the project had held PDR until the EM test was done, every later milestone would move by 17 weeks; Chapter 12 shows that this is the schedule price of meeting a TRL 6 threshold at PDR, and compares it with the alternative of a delta-PDR for the imager alone.

### 11.2.2 Schedule margin and long-lead items

The NASA Schedule Management Handbook (§5.7) defines **schedule margin** as a separately planned quantity of time above the planned durations, owned and controlled by the project manager, held for situations that cannot be predicted. It recommends that margin be clearly identifiable in the integrated master schedule as tasks labelled as margin, placed at strategic points, preferably at the end of the network just before hardware delivery or project completion, with other candidate locations just before PDR and CDR. It lists ways of sizing margin (expert judgement, rules of thumb, a percentage of duration, the expected value of risk impacts, or a probabilistic schedule risk assessment) and repeats that float is not margin.

*[Source: NASA-SCHED §5.7]*

EOSAT-1's launch is a rideshare: the spacecraft must be delivered to the launch provider for integration into the dispenser weeks before T0, and the launch will not wait for a late payload. The project's required delivery date is 2026-07-06, six weeks and three days before T0 [ASSUMPTION E11-2], which is week 130.0 of the project. The network's early finish of the AR is week 122. The difference, **8.0 weeks**, is the schedule margin: 6.6 % of the 122 weeks from kick-off to AR. It sits where the handbook recommends, at the end of the network before delivery.

Is eight weeks enough? Two of the handbook's sizing methods can be applied with numbers already in this book. By expected value of risk impacts (Chapter 10 §10.4), R-04 alone has an expected schedule draw of 0.35 × 3 months ≈ 1.05 months at PDR, about 4.5 weeks; the margin covers the expected value with about 3.5 weeks to spare for everything else. By a probabilistic view the answer is less comfortable: R-04's three months would exceed the margin by itself if it occurred, and it had a 35 % chance of occurring at PDR. A margin sized to the expected value protects against the average outcome and not against the single large event. The EVM status at month 15 (§11.4) shows the margin under strain from a different direction, a broad productivity shortfall rather than a single event.

---

## 11.3 Estimating through the lifecycle

### 11.3.1 Parametric, analogy and engineering build-up

D1 Chapter 16 introduced the three estimating methods: parametric (cost estimating relationships, CERs, fitted to historical data and driven by a parameter such as mass), analogy (scaling from a similar past project) and engineering build-up (summing the estimated cost of each work package). Their use changes through the lifecycle. Parametric methods dominate before the design exists, analogy fills in where a close precedent exists, and by PDR a project should be estimating bottom-up through its WBS, with parametric estimates kept as a cross-check.

**Why mass-based CERs fail at CubeSat mass.** D1 §16.1.3 gave an illustrative set of mass-based CERs of the form $C = a\,M^b$ (kCAD, with $M$ in kg), stated not to be fitted to any database, and showed that at 3U masses they overestimate CubeSat costs by factors of 6 to 37. Applied to EOSAT-1's subsystem masses (Table 11.3), the same CERs give 6 573 kCAD for the seven hardware lines against 924 kCAD bottom-up, a ratio of 7.2.

**Table 11.3** — D1's illustrative mass CERs at EOSAT-1 subsystem masses (tcs.yaml nodes) against the X-06 bottom-up lines.

| Line | Mass (kg) | CER $aM^b$ (kCAD) | Bottom-up (kCAD) | Ratio |
|---|---|---|---|---|
| Structure | 3.20 | 507 | 20 | 25.4 |
| EPS (wings, battery, panels) | 4.23 | 1 192 | 110 | 10.8 |
| TT&C | 0.30 | 486 | 71 | 6.9 |
| OBDH | 0.35 | 546 | 38 | 14.4 |
| AOCS | 0.90 | 823 | 185 | 4.4 |
| Propulsion (dry) | 0.82 | 345 | 200 | 1.7 |
| Payload | 1.10 | 2 672 | 300 | 8.9 |
| **Total** | | **6 573** | **924** | **7.1** |

*[Source: analysis/ch11_cpm.py; D1 §16.1.3; d2_extensions.yaml d1_cer, bottom_up. The 200 kCAD propulsion line was estimated for the former monopropellant module and is carried unchanged for the iodine unit [ASSUMPTION]]*

The ratios are not random, and their pattern explains the failure. They are largest for the lines where CubeSat hardware is bought as catalogue product at prices set by a market rather than by engineering hours (structure 25.4, OBDH 14.4, EPS 10.8), and smallest for the lines that are custom developments (propulsion 1.7, AOCS integration 4.4). A CER fitted to larger spacecraft encodes the cost of bespoke engineering per kilogram; at CubeSat mass most of the hardware is not bespoke, and a power law with exponent below one, extrapolated far below the data it came from, keeps a large fixed cost that the catalogue market has removed. Before a CER is used, the project must lie inside the range of the data the CER was fitted to, and its procurement model must match. Neither holds for a 6U CubeSat and a mass-based CER from larger missions, and the 7.2 ratio is the result.

### 11.3.2 Cost risk, S-curves and the joint confidence level

**S-curves.** D1 §16.4 described the simulation-based cost-risk method of the NASA Cost Estimating Handbook: give each WBS element a probability distribution, draw from all of them, sum, and read percentiles from the cumulative distribution of the total, the S-curve. EOSAT-1's X-06 baseline, with D1's distributions (normal for catalogue hardware and launch, lognormal for custom hardware and AIT, triangular for software, uniform for operations) and 200 000 draws, gives P50 = 2 126, P70 = 2 209 and P80 = 2 261 kCAD; the point estimate of 2 108 kCAD sits at P45, because the skewed elements pull the median above the sum of the most likely values. An independent check by the method of moments (mean 2 132 kCAD, standard deviation 158 kCAD, normal approximation) gives P80 ≈ 2 265 kCAD, within 0.2 % of the simulation (NUMBERS H4).

**What independence hides.** The simulation above draws each element independently. Real cost elements are correlated: a project that slips pays more for every labour line at once, a technical problem in the imager raises the AIT cost too, and the same optimism pervades every estimate a team makes. The NASA Cost Estimating Handbook asks for inter-element correlation to be quantified, and D1 §16.4.1 noted that its per-element P80/P50 ratio of 1.06 falls well below the rule-of-thumb 1.3 for this reason. To see the size of the effect, the EOSAT-1 simulation was repeated with a common correlation of 0.3 between every pair of elements, using a Gaussian copula (correlated normal scores transformed to each element's own distribution) and the same seed and number of draws.

**Table 11.4** — Effect of correlation between cost elements on the EOSAT-1 cost percentiles.

| | Independent | Pairwise correlation 0.3 |
|---|---|---|
| P50 (kCAD) | 2 127 | 2 121 |
| P70 (kCAD) | 2 210 | 2 261 |
| P80 (kCAD) | 2 262 | 2 348 |
| Standard deviation (kCAD) | 158 | 263 |
| P80 − P50 (kCAD) | 135 | 227 |
| P80 / P50 | 1.064 | 1.107 |

*[Source: analysis/ch11_cpm.py §11C]*

The median barely moves; the spread grows by two-thirds and the reserve needed to reach P80 grows from 135 to 227 kCAD. The analytic check is the variance of a sum of correlated variables, $\sigma^2 = \sum_i \sigma_i^2 + \rho \sum_{i \neq j} \sigma_i \sigma_j$, which gives 158 kCAD at $\rho = 0$ and 265 kCAD at $\rho = 0.3$, against 263 kCAD from the copula (the copula applies the correlation to the normal scores, which for the skewed elements gives a slightly smaller correlation of the costs themselves). Figure 11.3 shows the two S-curves. A project that budgets at P70 from the independent simulation (2 209 kCAD) is funded at only the 63rd percentile of the correlated distribution.

![Figure 11.3](figures/out/fig_d2_11_3_scurve.png)

**Figure 11.3** — EOSAT-1 cost S-curves from the X-06 bottom-up with D1's element distributions: independent elements (NUMBERS H4) and a common pairwise correlation of 0.3. The point estimate is marked; P50 and P80 are labelled on each curve.

**The joint cost and schedule confidence level.** A cost percentile says nothing about whether the schedule that the cost assumes will be met, and the two are coupled: a project that slips costs more. NASA's response is the **joint cost and schedule confidence level** (JCL), the probability of completing all remaining work at or below the budget and on or before the planned completion of Phase D. NPR 7120.5F requires projects with an estimated life-cycle cost above $250M to perform a risk-informed probabilistic analysis of a cost-loaded schedule at KDP C (the transition after PDR) and to be planned and budgeted at a 70 % JCL, with funding in no case below the equivalent of a 50 % JCL unless the decision authority approves and documents it; projects of $1B and above also do this at KDP B (§2.4.3–2.4.4). The NASA Cost Estimating Handbook's Appendix J describes the method.

*[Source: NPR-7120 §2.4.3–2.4.4; NASA-CEH Appendices G, J]*

EOSAT-1, at about 2 MCAD, is two orders of magnitude below the JCL threshold, and nothing obliges it to compute one. But the idea transfers cheaply. The schedule risk of §11.2.2 (R-04's three months, the broad slip of §11.4) and the cost risk of this section are the same events seen twice, and a small project can link them with no more than the burn rate: every month of slip in Phases B–D costs about 40.5 kCAD (the 1 256 kCAD development budget over 31 months). A slip that uses the whole eight-week margin costs about 75 kCAD before anything else goes wrong, more than half the P80 − P50 reserve of the independent simulation.

---

## 11.4 Earned value management

### 11.4.1 The performance measurement baseline

Earned value management compares three quantities at a status date, all in currency:

- **Planned value** (PV, also budgeted cost of work scheduled, BCWS): the budget of the work planned to be done by the status date.
- **Earned value** (EV, budgeted cost of work performed, BCWP): the budget of the work actually done by the status date.
- **Actual cost** (AC, actual cost of work performed, ACWP): what the work done actually cost.

The time-phased PV over the whole project, summed over control work packages, is the **performance measurement baseline**; its final value is the **budget at completion** (BAC). The baseline only works if each work package has an objective way to measure its progress (milestones completed, units built, tests passed), so that EV is earned by evidence and not by estimates of percentage complete. NASA requires an EVM system compliant with EIA-748 for projects of $250M life-cycle cost and above, and makes EVM optional below that threshold; its handbook defines the quantities and indicators used here.

*[Source: NASA-EVM §1, Glossary; GAO-COST]*

For EOSAT-1 the BAC is the 1 256 kCAD of the Phase B–D development lines of X-06 (platform, payload, software, AIT and management; launch, ground and operations are excluded because they are fixed-price services or fall after delivery). The plan runs 31 months.

### 11.4.2 Indicators and forecasts

From PV, EV and AC the standard indicators are

$$CV = EV - AC, \qquad SV = EV - PV,$$

$$CPI = \frac{EV}{AC}, \qquad SPI = \frac{EV}{PV}.$$

A CPI below one means each dollar spent buys less than a dollar of planned work; an SPI below one means work is being done more slowly than planned. Three estimates at completion (EAC) are in common use, each resting on an assumption about future performance:

$$EAC_{CPI} = \frac{BAC}{CPI},$$

which assumes the rest of the work will be done at the cumulative cost efficiency so far;

$$EAC_{budget} = AC + (BAC - EV),$$

which assumes the rest will be done at budget, an optimistic assumption unless the cause of the overrun has been removed; and

$$EAC_{CPI \cdot SPI} = AC + \frac{BAC - EV}{CPI \times SPI},$$

which assumes that schedule pressure will also cost money. The **variance at completion** is $VAC = BAC - EAC$. The **to-complete performance index**

$$TCPI = \frac{BAC - EV}{BAC - AC}$$

is the cost efficiency the remaining work must achieve to finish on the BAC (NASA EVM Handbook glossary). Comparing TCPI with the CPI achieved so far is the most direct test of whether a recovery plan is credible: a TCPI much above the CPI asks the team to become, from now on, far more efficient than it has been.

A useful identity checks any EVM spreadsheet: $AC + (BAC - EV)/CPI$ equals $BAC/CPI$ exactly, because $AC = EV/CPI$.

**Schedule forecasts.** The SPI measured in currency has a known defect: as a project nears completion EV approaches PV whatever the delay, so SPI drifts towards one and stops being informative. A simple time forecast is $T/SPI$, where $T$ is the planned duration. A more dependable alternative is **earned schedule** (ES): the time at which the planned value curve reached the current earned value,

$$PV(ES) = EV(AT),$$

where AT is the actual time of the status date. Then $SPI(t) = ES/AT$ and the duration forecast is $T/SPI(t)$. Earned schedule measures schedule performance in units of time and needs the time-phased PV curve, which a project with a performance measurement baseline already has. It is used here as a second method alongside the currency-based forecast; it is not part of the NASA handbook's core set.

### 11.4.3 EVM for small projects

EOSAT-1 is far below NASA's EVM threshold, and a 2 MCAD project with a dozen people does not need an EIA-748 system. It needs a few things that cost little: a WBS with work packages whose progress can be measured by milestones; a time-phased budget for those work packages (the PV curve); monthly actuals by work package, which any university or company accounting system can supply; and one person who computes CPI, SPI, EAC and TCPI each month and puts them in front of the project manager. The value lies in the early warning: a CPI well below one at mid-project, computed from work packages measured by milestones, is a forecast to act on while there is still time and reserve to act.

---

## 11.5 EOSAT-1's cost and schedule

### 11.5.1 Worked example 11A: WBS and critical path

**Inputs.** The X-06 bottom-up lines (d2_extensions.yaml); the activity network of Table 11.2 [EXTENSION E11-1]; X-07 review dates; the required delivery date 2026-07-06 [ASSUMPTION E11-2].

**Method.** Roll the estimate up through the WBS (Table 11.1); solve the network by CPM (forward and backward pass); compare the early dates of the review milestones with X-07; compute the margin between the AR early finish and the required delivery.

**Result.** The WBS rolls up to 2 108 kCAD, equal to the X-06 total. The network's early finishes reproduce the X-07 review dates exactly (SRR week 10, PDR 27, CDR 62, QR 106, AR 122). The critical activities are A, B, C, D, F, G, J, L, M and O: two parallel critical chains to CDR (bus and imager), then the imager PFM, integration, protoflight test and acceptance. Schedule margin before delivery is 8.0 weeks (6.6 % of the duration to AR).

**Sanity check.** The solver passes the hand-solved six-activity test. The margin is in the range the NASA Schedule Management Handbook's sizing methods would produce for a project whose largest single schedule risk at PDR has an expected value of about 4.5 weeks, and it is placed where the handbook recommends.

### 11.5.2 Worked example 11B: parametric against bottom-up

**Inputs, method and result** are in Table 11.3: D1's illustrative CERs give 6 573 kCAD for the seven hardware lines, 7.1 times the bottom-up 924 kCAD.

**Sanity check.** D1 §16.1.5 found ratios of 6 to 37 at 3U masses with the same CERs; a 6U at roughly three times the mass and with two custom lines (propulsion, payload) sits, as expected, at the lower end of that range, and its line ratios fall as the share of custom work in the line rises.

### 11.5.3 Worked example 11C: the cost S-curve and correlation

**Inputs.** X-06 lines with D1's distributions; seed 20261201; 200 000 draws.

**Result.** Independent elements: P50 2 126, P70 2 209, P80 2 261 kCAD, point estimate at P45, reserve P80 − P50 = 135 kCAD (NUMBERS H4). With a common correlation of 0.3: P80 2 348 kCAD and reserve 227 kCAD.

**Sanity check.** Method of moments: 2 265 kCAD for the independent P80 (within 0.2 %); standard deviation 265 kCAD analytically for $\rho = 0.3$ against 263 kCAD from the copula. Chapter 10 adds that the discrete risks R-01 and R-04 had an expected cost of 146.6 kCAD at PDR, which neither S-curve contains.

### 11.5.4 Worked example 11D: earned value at month 15

**Inputs** [EXTENSION X-11, teaching data set]. BAC 1 256 kCAD; planned duration 31 months; status at month 15 (April 2025, one month after CDR): PV = 55 %, EV = 48 %, AC = 56 % of BAC.

**Method.** Compute PV, EV and AC; the variances and indices; the three EACs, VAC and TCPI; a time forecast by $T/SPI$; and an earned-schedule forecast from a PV curve fitted to the X-11 point. The PV curve is the regularised incomplete beta function $I_x(2, b)$ with $x = t/T$, the shape of a project that ramps up and tails off; $b$ is solved so that $I_{15/31}(2, b) = 0.55$, which gives $b = 2.358$.

**Result.**

**Table 11.5** — EOSAT-1 earned-value indicators at month 15 of 31.

| Quantity | Value |
|---|---|
| PV / EV / AC | 691 / 603 / 703 kCAD |
| CV / SV | −100 / −88 kCAD |
| CPI / SPI | 0.857 / 0.873 |
| EAC = BAC/CPI | 1 465 kCAD (VAC −209 kCAD) |
| EAC = AC + (BAC − EV) | 1 356 kCAD |
| EAC = AC + (BAC − EV)/(CPI·SPI) | 1 576 kCAD |
| TCPI (to BAC) | 1.182 |
| Earned schedule ES at AT = 15 months | 13.62 months; SPI(t) = 0.908 |
| Duration forecast: $T/SPI$ / $T/SPI(t)$ | 35.5 / 34.1 months |
| Forecast slip: currency SPI / earned schedule | 4.5 / 3.1 months |
| Schedule margin before delivery (§11.2.2) | 8.0 weeks = 1.8 months |

![Figure 11.4](figures/out/fig_d2_11_4_evm.png)

**Figure 11.4** — EOSAT-1 earned value status at month 15. Planned value is the fitted beta curve; earned value and actual cost before the status date are drawn proportional to it (only the month-15 values are data). The dashed line runs from the status point to EAC = BAC/CPI; the arrow marks the earned schedule, 13.6 months.

*[Source: analysis/ch11_cpm.py §11D; NUMBERS H5]*

**Interpretation.** The project has earned 603 kCAD of work for 703 kCAD spent, and is 88 kCAD of work behind plan. To finish on budget the remaining 653 kCAD of work must be done for the remaining 553 kCAD, a TCPI of 1.182, 38 % above the efficiency achieved so far (1.182/0.857 = 1.38). That is not a credible plan, and the board should not accept a recovery that assumes it. The defensible cost forecast is the CPI-based EAC of 1 465 kCAD, with the composite 1 576 kCAD as the upper bound if schedule pressure continues to cost money; the optimistic 1 356 kCAD holds only if the cause of the overrun has demonstrably been removed.

The schedule forecasts disagree by more than a month, and the difference matters. The currency SPI says 4.5 months late; earned schedule, which measures the delay in time against the planned PV curve, says 3.1 months. Earned schedule is the better estimate at this point, for the reason given in §11.4.2, but both exceed the 1.8-month margin, and the launch slot does not move. A delay of 3.1 months against 1.8 months of margin means delivery about five to six weeks late unless the project acts. The options are the standard ones, each with a cost: add people to the critical imager and integration path (paid from the reserve, whose discrete-risk demand has fallen to 34 kCAD by CDR, Chapter 10); compress the protoflight test campaign or the post-test functional testing (a technical risk the review board must accept explicitly, and the Genesis lesson of Chapter 9 argues against shortening verification); move to a later launch (a re-manifest cost, which Chapter 10 priced at about 92 kCAD for a comparable change); or reduce scope. The finding is recorded as **D2-DR-12** (Appendix G): at month 15 the EVM forecast slip exceeds the schedule margin to the launch delivery date, and the project must choose and fund a recovery option at the next monthly review.

**Sanity check.** The identity $AC + (BAC - EV)/CPI = BAC/CPI$ holds (both 1 465 kCAD). TCPI by hand: (1 256 − 603)/(1 256 − 703) = 653/553 = 1.181, which rounds to the script's 1.182 (the script uses unrounded PV, EV and AC). The ordering of the three EACs is as it must be for CPI < 1 and SPI < 1: budget-based < CPI-based < composite. The two time forecasts bracket a plausible range, and the earned-schedule value is the smaller, as expected for a project that is front-loaded on the PV curve at mid-project.

---

## Summary

The work breakdown structure is derived from the product tree, extended with management, engineering, assurance and test work, and must contain all the work once; EOSAT-1's rolls up the 2 108 kCAD bottom-up estimate in eight Level 1 and Level 2 elements, with the space segment at 54 % and launch at 29 %. A network schedule solved by the critical path method gives early and late dates and total float; float is a property of the logic, while schedule margin is a separate, owned quantity placed before delivery. EOSAT-1's network reproduces its review dates, has two critical chains to CDR (bus and imager) and 8.0 weeks of margin before the launch delivery date. Mass-based CERs from larger spacecraft overestimate EOSAT-1's hardware by a factor of 7.2, most where the hardware is catalogue product. The cost S-curve gives P50 2 126 and P80 2 261 kCAD with independent elements; a pairwise correlation of 0.3 widens the P80 − P50 reserve from 135 to 227 kCAD. NASA requires a 70 % joint cost and schedule confidence level for projects above $250M; a small project can link cost and schedule through its burn rate. Earned value at month 15 gives CPI 0.857, SPI 0.873, EAC 1 465 kCAD and a TCPI of 1.182 that no recovery plan should assume; the earned-schedule forecast of 3.1 months' slip exceeds the 1.8-month margin, which turns an EVM report into a decision about the launch.

---

## Problems

**11.1** **WBS for a 3U.** Draw a Level 2 WBS for a 3U Earth-observation CubeSat with no propulsion, using the NASA standard Level 2 elements and deleting those that do not apply. Write the dictionary entry for the systems integration and testing element, stating at least two exclusions. *Answer: open; a good WBS keeps 01, 02, 03, 05, 06, 07, 08, 09, 10, deletes 04 and 11 or merges them, and the dictionary excludes, for example, unit-level acceptance testing (in 06) and launch-site operations (in 08).*

**11.2** **CPM.** A 12-activity network has durations (weeks) and predecessors: A 4 (—), B 6 (A), C 3 (A), D 8 (B), E 5 (B, C), F 2 (C), G 7 (D), H 4 (E, F), I 3 (G, H), J 6 (E), K 2 (I, J), L 1 (K). Find the project duration, the critical path and the float of J. *Answer: 31 weeks; A–B–D–G–I–K–L; J has ES 15, EF 21, LS 22, so 7 weeks of float.*

**11.3** **Schedule margin.** A project's largest schedule risks at PDR are a 3-month slip at 35 % and a 2-month slip at 20 %, independent. (a) What is the expected schedule draw? (b) What margin covers the outcome in at least 80 % of cases? *Answer: (a) 0.35 × 3 + 0.20 × 2 = 1.45 months; (b) outcomes 0 (p 0.52), 2 (0.13), 3 (0.28), 5 (0.07); cumulative 0.52, 0.65, 0.93; 3 months covers 93 %, 2 months only 65 %, so 3 months.*

**11.4** **P70 from a sample.** Ten Monte Carlo totals (kCAD) sorted are 1 980, 2 030, 2 060, 2 090, 2 110, 2 140, 2 170, 2 210, 2 260, 2 340. Estimate P50 and P70 by linear interpolation between order statistics (the convention $p = (k-1)/(n-1)$). *Answer: P50 = (2 110 + 2 140)/2 = 2 125; P70: k = 7.3, so 2 170 + 0.3 × 40 = 2 182.*

**11.5** **Correlation.** Two cost elements have standard deviations 100 and 60 kCAD. Find the standard deviation of their sum for correlations 0, 0.3 and 1. *Answer: 116.6, 131.1 and 160.0 kCAD.*

**11.6** **EVM from a table.** At month 10 of a 24-month, 900 kCAD plan, PV = 380, EV = 342 and AC = 400 kCAD. Compute CV, SV, CPI, SPI, EAC (CPI method), VAC and TCPI, and say whether a recovery to BAC is credible. *Answer: CV −58, SV −38, CPI 0.855, SPI 0.900, EAC 1 053 kCAD, VAC −153, TCPI (900 − 342)/(900 − 400) = 1.116; not credible, as it needs 31 % better efficiency than achieved.*

**11.7** **Which EAC?** For EOSAT-1 at month 15, argue which of the three EACs the project should report to its funder, and under what evidence it could report the budget-based value. *Answer: the CPI-based 1 465 kCAD as the central value, with 1 576 kCAD as the upper bound while the schedule slips; the budget-based 1 356 kCAD only with evidence that the cause of the overrun (for example, a one-off imager EM re-work) is behind the project and will not recur.*

**11.8** **Underfunding.** MPIAT found Mars '98 underfunded by at least 30 %. If EOSAT-1's development work needs the CPI-based EAC of 1 465 kCAD but is funded at its BAC of 1 256 kCAD, by what percentage is it underfunded, and what does MPIAT's finding predict will absorb the difference if cost, schedule and launch date are held fixed? *Answer: (1 465 − 1 256)/1 465 = 14.3 % short of the need (16.7 % of the BAC); MPIAT predicts the technical margins and the verification programme absorb it.*

**11.9** **CER validity.** Using Table 11.3, explain why the payload ratio (8.9) is lower than the structure ratio (25.4), and state two conditions under which a mass-based CER could be used for a CubeSat line. *Answer: the payload is custom development, whose cost scales more like the engineering effort the CER encodes; the structure is a catalogue product priced by a market. Conditions: the line's mass lies inside the CER's fitted data range, and its procurement model (custom versus catalogue) matches the CER's data set.*

---

## References

- [ECSS-M-ST-10] ECSS, *Project planning and implementation*, ECSS-M-ST-10C Rev.1, 2009.
- [ECSS-M-ST-60] ECSS, *Space project management — Cost and schedule management*, ECSS-M-ST-60C, 2008.
- [NASA-WBS] Terrell, S. M., *NASA Work Breakdown Structure (WBS) Handbook*, NASA/SP-2016-3404/REV1, 2018.
- [NASA-SCHED] NASA, *NASA Schedule Management Handbook*, NASA/SP-2010-3403, 2011.
- [NASA-EVM] Terrell, S. M. & Richards, B. W., *Earned Value Management (EVM) Implementation Handbook*, NASA/SP-2018-599, 2018.
- [NASA-CEH] NASA OCFO, *NASA Cost Estimating Handbook*, Version 4.0, 2015.
- [GAO-COST] US GAO, *Cost Estimating and Assessment Guide*, GAO-20-195G, 2020.
- [NPR-7120] NASA, *NASA Space Flight Program and Project Management Requirements*, NPR 7120.5F, 2021.
- [MPIAT] Young, T. (chair), *Mars Program Independent Assessment Team Summary Report*, NASA, 2000.
- [D1] Newland, F., *Concurrent Spacecraft Design*, Chapter 16.

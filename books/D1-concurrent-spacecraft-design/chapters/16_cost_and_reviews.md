# Chapter 16 — Cost Estimation and Design Reviews

> **Recommended background.** NASA Cost Estimating Handbook v4.0 (Appendix C, cost estimating relationships); NPR 7120.5F (work breakdown structures); ECSS-M-ST-60C (Cost and schedule management); ECSS-M-ST-10C Rev. 1 §4.4, ECSS-M-ST-10-01C and NPR 7123.1D Appendix G (reviews). Further reading (not open access): SMAD4 Chapter 11 (Cost estimating). This chapter builds on the bill of materials and non-recurring engineering cost of Chapter 13, the verification matrix of Chapter 14 and the risk register of Chapter 15; the review gates themselves are defined in Chapter 1 Table 1.3.

## Learning objectives

By the end of this chapter, you will be able to:

1. Estimate mission cost using parametric (CER), analogy and bottom-up methods, and state the accuracy of each
2. Structure a work breakdown structure (WBS) for a CubeSat project and distribute cost across lifecycle phases
3. Apply learning-curve effects to constellation cost estimation
4. Express cost risk as a distribution and quote P50/P70/P80 confidence levels
5. Prepare for a design review (SRR/PDR/CDR) against explicit gate criteria
6. Present design evidence clearly, respond to review-board questions, and sit on a review board yourself

Vendor products named in this chapter are representative examples, and naming one does not endorse it; prices are illustrative (2026) unless a fiscal year is stated. All costs are in Canadian dollars (CAD; kCAD = thousand CAD), converted from euro prices at the Bank of Canada 2025 annual average of 1.5782 CAD/EUR (1 USD = 1.3978 CAD on the same basis) and rounded.

---

## 16.1 Cost estimation methodologies

*[Source: NASA CEH v4.0 §2.2.2 (Task 5, Figure 5 and Tables 1–3: analogy, parametric and engineering build-up, and how the method changes over the life cycle) and Appendix C; Aerospace Corp SSCM. The accuracy column is this book's indicative values]*
*[URL: https://www.nasa.gov/ocfo/ppc-corner/nasa-cost-estimating-handbook-ceh/ (NASA CEH)]*

Cost is an engineering budget like mass or power: it has a current best estimate, a margin and an allocation, and it must close. Unlike mass or power, cost cannot be measured on a bench. It is *estimated*, and the quality of the estimate depends on how much of the design exists when the estimate is made.

### 16.1.1 Three primary methods

| Method | Description | Accuracy (1σ) | When to use | Data required |
|--------|-------------|---------------|-------------|---------------|
| **Parametric** | Cost estimating relationships (CERs) fitted to a historical database | ± 30–50 % | Phase 0/A (few details known) | Mass, power, mission type |
| **Analogy** | Compare with a similar past mission, adjust for differences | ± 20–40 % | Phase A/B (reference mission available) | Detailed knowledge of the reference |
| **Bottom-up** | Sum vendor quotes + labour estimates + facilities | ± 10–20 % | Phase B/C (detailed design) | BOM, vendor quotes, labour rates |

The three methods are used in sequence, and the estimate narrows as the lifecycle proceeds, from a parametric band at mission-concept review to a bottom-up figure at CDR. Figure 16.1 shows this funnel, in which the uncertainty band narrows from ± 50 % to ± 10 % as the estimating method changes with design maturity.

![Cost-estimate accuracy band narrowing from parametric to bottom-up](../assets/figures/fig_cost_funnel.png)

**Figure 16.1** — Cost-estimate accuracy versus lifecycle phase. The ± 1σ band around the point estimate narrows from about ± 50 % at mission concept review to about ± 10 % at CDR as the estimating method moves from parametric (Phase 0/A) through analogy (A/B) to bottom-up (B/C/D); the review gates of Chapter 1 Table 1.3 are marked on the phase axis.

### 16.1.2 Parametric cost estimating relationships (CERs)

CERs express cost as a function of technical parameters, derived from regression analysis of historical data. The general form is

$$C = a \, M^{\,b} \, f_{\text{complexity}}$$

where $a$ is the regression coefficient, $M$ is the driving parameter (usually dry mass in kg, sometimes power in W or data rate), $b$ is the exponent (typically 0.5–1.0, so that cost grows more slowly than mass) and $f_{\text{complexity}}$ is an adjustment for mission difficulty. A CER inherits the limits of the database behind it and must not be used outside the mass and technology range of the missions it was fitted to.

### 16.1.3 A mass-based CER set (illustrative)

*[Source: CER form and regression practice from NASA CEH v4.0 Appendix C (a US government work); coefficients are this book's own illustrative values]*

Published subsystem CER sets are fitted to databases of real spacecraft and remain the property of their owners: the US Air Force Unmanned Space Vehicle Cost Model (USCM), whose CERs are reproduced in the SMAD texts; the Aerospace Corporation SSCM (§16.1.4); and NASA's Project Cost Estimating Capability (PCEC), a general-public-release Excel tool. Use them from the source for real estimates. To show how such a set is used, and how it fails at CubeSat mass, this chapter uses the set below. Its coefficients were chosen for this book to have the shape of a mass-based CER fitted to spacecraft of roughly 100–1000 kg: exponents of 0.65–0.85, and AOCS, TT&C and data handling the most expensive per kilogram. They are **not fitted to any database and must not be used for a real estimate.** Evaluated for a 410 kg spacecraft (structure 100 kg, thermal 15 kg, EPS 80 kg, TT&C 25 kg, OBDH 20 kg, AOCS 40 kg, propulsion 30 kg, payload 100 kg), the set gives about 139 MCAD of hardware and 173 MCAD with the I&T and management factors.

| Subsystem | Illustrative CER (kCAD, 2025) | Driving parameter |
|-----------|-------------------------------|-------------------|
| Structure | $200\,M_{\text{struct}}^{0.80}$ | Subsystem dry mass (kg) |
| Thermal control | $500\,M_{\text{therm}}^{0.65}$ | Subsystem dry mass (kg) |
| EPS | $350\,M_{\text{EPS}}^{0.85}$ | Subsystem dry mass (kg) |
| TT&C | $1200\,M_{\text{TTC}}^{0.75}$ | Subsystem dry mass (kg) |
| OBDH | $1200\,M_{\text{OBDH}}^{0.75}$ | Subsystem dry mass (kg) |
| AOCS | $900\,M_{\text{AOCS}}^{0.85}$ | Subsystem dry mass (kg) |
| Propulsion | $400\,M_{\text{prop}}^{0.75}$ | Subsystem dry mass (kg) |
| Payload (optical instrument) | $2500\,M_{\text{PL}}^{0.70}$ | Instrument mass (kg) |
| Integration and test | 12 % of hardware cost | — |
| Programme management, systems engineering and mission assurance | 13 % of hardware cost | — |

The two percentage rows are the factors used in the bottom-up estimate of §16.1.6, so that the two methods can be compared line by line.

### 16.1.4 SSCM (Small Satellite Cost Model)

The Aerospace Corporation SSCM is calibrated on post-1990 small satellites of up to 1000 kg. It provides more accurate estimates for small satellites than models fitted to large spacecraft.

*[Source: The Aerospace Corporation, Small Satellite Cost Model (SSCM19), available free of charge to eligible requesters]*

**Key SSCM adjustments for CubeSats:**
- COTS hardware is costed at catalogue prices instead of with mass-based CERs
- Labour costs dominate for university and small-team projects
- NRE depends heavily on mission uniqueness (Chapter 13 §13.1.3 gives the NRE equation)
- Mass-based CERs fitted to spacecraft above about 100 kg over-predict nano- and microsatellite hardware cost, by an order of magnitude for the illustrative set of §16.1.3 (§16.1.5)

### 16.1.5 CubeSat-calibrated pricing: COTS flat prices versus CERs

A practical hybrid approach uses COTS flat pricing for the nano/micro class and CERs for larger spacecraft. The comparison below shows why: for CubeSat-mass subsystems the CER is evaluated far below the mass range it was fitted to, and the fit breaks down. The masses are those of the EOSat-3U equipment list (Chapter 12 §12.5.2); the CER column evaluates the illustrative set of §16.1.3.

| Subsystem | Mass (kg) | CubeSat COTS price (kCAD) | Illustrative CER (kCAD, at that mass) | Ratio CER/COTS |
|-----------|-----------|---------------------------|----------------------------------------|----------------|
| EPS | 0.75 | 24 | 270 | 11 |
| AOCS (fine) | 0.95 | 63 | 860 | 14 |
| TT&C (S-band + UHF) | 0.21 | 32 | 370 | 12 |
| OBC | 0.08 | 16 | 180 | 11 |
| Structure | 0.30 | 13 | 76 | 6 |
| Payload (COTS imager) | 1.26 | 79 (variable) | 2940 | 37 |

*For CubeSats, catalogue prices are more reliable than mass-based CERs for hardware cost. The CER has no term for buying a finished, flight-proven product off the shelf: it prices each kilogram as if it were designed, qualified and built for one mission, and its exponent ($b < 1$) makes a small mass relatively expensive. The ratio is largest where a catalogue product replaces a development (the imager).*

### 16.1.6 Worked example: parametric versus bottom-up for the 3U EO CubeSat

*EOSat-3U, 3U Earth-observation mission (representative vendors, illustrative 2026 prices). The "parametric" column is catalogue-calibrated: it uses class prices for each subsystem rather than the mass-based CERs of §16.1.3, which §16.1.5 showed to be unusable at this mass:*

| WBS element | Parametric (kCAD) | Bottom-up (kCAD) | Notes |
|-------------|-------------------|-------------------|-------|
| Structure | 13 | 12.6 | ISIS 3U structure |
| EPS | 28 | 55.2 | GomSpace P31u + BP4 battery + MMA HaWK wings |
| OBC | 19 | 18.9 | GomSpace NanoMind Z7000 |
| AOCS | 71 | 145.2 | BCT NST + 4 Rocket Lab RW-0.01 + magnetorquers + sun sensors + AAC Clyde Space MM200 magnetometer + GomSpace A3200 ADCS computer |
| TT&C | 35 | 39.5 | AAC Clyde Space PULSAR-HSTX + GomSpace AX100 + antennas |
| Thermal | 8 | 4.7 | Heaters, thermistors, MLI |
| Payload | 103 | 91.5 | Simera Sense MultiScape100 |
| Harness | 5 | 7.9 | Custom cables |
| **Hardware subtotal** | **282** | **375.5** | |
| I&T (12 %) | 34 | 45.1 | |
| Software (8 %) | 23 | 30.0 | |
| PM/SE/MA (13 %) | 37 | 48.8 | |
| Launch | 316 | 307.7 | Rideshare |
| Ground (5 %) | 14 | 18.8 | Volunteer network + dedicated station |
| Operations (3 yr) | 71 | 63.1 | 0.5 FTE |
| **TOTAL** | **777** | **889.0** | |

*The bottom-up estimate, priced line by line from the equipment list of Chapter 12 §12.5.2, is about 14 % above the catalogue-class parametric one. The selected fine-pointing AOCS (a discrete star tracker and four wheels) costs about twice its class price, and the cheaper lines do not offset it. A bottom-up total above the parametric one is a prompt to check the classes: either the design has bought more capability than the class assumed, as here, or a line has been counted twice.* The ≈ 889 kCAD bottom-up total is the figure carried in Chapter 13 §13.6 for the 1U-versus-3U comparison.

---

## 16.2 Cost breakdown structure (WBS)

The work breakdown structure (WBS) is the hierarchical decomposition of all work required to complete the mission. It is the foundation for cost estimation, scheduling and management: every dollar and every hour is booked against exactly one WBS element, so nothing is counted twice and nothing is forgotten.

*[Source: NPR 7120.5F Appendix H (Figure H-2); ECSS-M-ST-60C; NASA CEH v4.0 Appendix B]*

### 16.2.1 Standard CubeSat WBS

Figure 16.2 shows the standard CubeSat WBS: the ten Level-1 elements, each with its typical share of total cost, and the eight Level-2 elements of 5.0 Spacecraft Bus Hardware. The payload (4.0), integration and test (6.0) and software (7.0) elements break down at Level 2 in the same way: 4.1 payload instrument hardware, 4.2 payload software, 4.3 payload calibration and characterisation; 6.1 assembly and integration, 6.2 environmental test campaign, 6.3 test-facility rental; 7.1 flight software, 7.2 ground-segment software, 7.3 mission-planning tools.

![Standard CubeSat WBS tree](../assets/figures/fig_wbs_tree.png)

**Figure 16.2** — The standard CubeSat work breakdown structure as a tree: Mission Total branches to the ten Level-1 elements, each with its typical share of total cost, and 5.0 Spacecraft Bus Hardware is expanded to its eight Level-2 elements. The colours group the elements into management (1–3), space segment (4–6), software (7), launch (8) and ground and operations (9–10).

The percentages (Figure 16.2) are typical of a university or small-company CubeSat and are a starting allocation that each mission adjusts: a mission with a custom payload will push 4.0 towards 35 %, and a mission bought as a turnkey bus will collapse 5.0 and 6.0 into a single procurement line.

### 16.2.2 Cost by phase

The distribution of cost across lifecycle phases matters for budgeting and cash flow. The shares below are this book's indicative values for a small mission and do not come from a published survey:

| Phase | % of total | Activities | Peak staffing |
|-------|-----------|-----------|---------------|
| 0/A (Concept) | 5–10 % | Studies, trade-offs, requirements | Low |
| B (Preliminary design) | 15–20 % | PDR, detailed analysis, long-lead procurement | Growing |
| C (Detailed design) | 30–40 % | CDR, manufacturing, software development | Peak |
| D (Integration and test) | 20–25 % | Assembly, environmental testing, commissioning | High |
| E (Operations) | 10–20 % | Routine operations, anomaly management | Low, steady |
| F (Disposal) | 1–3 % | Decommissioning, de-orbit | Minimal |

---

## 16.3 Learning curve for constellations

*[Source: Wright (1936), the original statement of the unit learning curve; the cumulative forms below follow from it by summation. Further reading (not open access): SMAD4 Chapter 11]*

The tenth copy of a spacecraft is cheaper than the first. The team repeats the same assembly steps and gets faster at them, the test procedures are debugged once and then reused, and parts bought in larger lots cost less each. Chapter 4 §4.6.4 used the cumulative form of this effect to size a constellation budget; here we develop the unit form it rests on.

### 16.3.1 Wright's learning curve

The cost (or labour time) of the $n$-th unit is

$$T_n = T_1 \, n^{\log_2 L}$$

where $T_1$ is the first-unit cost, $L$ is the *learning rate* (0.90 for a "90 % curve") and the exponent $b = \log_2 L = \ln L / \ln 2$ is negative. Writing cost explicitly, $C_n = C_1\, n^{b}$:

| Learning rate $L$ | $b = \log_2 L$ | Cost of 10th unit (% of 1st) |
|--------------|-----|-----|
| 95 % | −0.074 | 84 % |
| 90 % | −0.152 | 70 % |
| 85 % | −0.234 | 58 % |

The total cost of $N$ units is the cumulative sum, which is the form used in Chapter 4:

$$C_{\text{total}} = C_1 \sum_{i=1}^{N} i^{\log_2 L}
\;\approx\; C_1\,\frac{N^{\,1+b}}{1+b} \quad\text{(continuous approximation)}$$

The continuous approximation overestimates the sum by a few per cent for small $N$; use the exact sum when $N < 10$.

### 16.3.2 Simplified rule of thumb

> At a **90 % learning rate**, every time you **double** the number of units, the unit cost drops by **10 %**:
>
> Unit 1: CAD 1 260 k · Unit 2: CAD 1 134 k · Unit 4: CAD 1 021 k · Unit 8: CAD 919 k · Unit 16: CAD 827 k

### 16.3.3 Worked example: 20-satellite constellation

*First-unit cost (bus + payload + I&T): CAD 1 260 k. Learning rate: 90 % ($b = -0.152$). Totals use the exact cumulative sum.*

| Units $N$ | $\sum_{i=1}^{N} i^{b}$ | Average unit cost | Total hardware | Calculation |
|-------|---|--------------|----------------|------|
| 1 | 1.000 | CAD 1 260 k | CAD 1 260 k | First unit |
| 5 | 4.34 | CAD 1 093 k | CAD 5 470 k | $1260 \times 4.34$ |
| 10 | 7.99 | CAD 1 007 k | CAD 10 070 k | $1260 \times 7.99$ |
| 20 | 14.61 | CAD 920 k | CAD 18 410 k | $1260 \times 14.61$ (continuous approx. gives 18 850 k) |

Total constellation estimate:
- 20 satellites, hardware: CAD 18.4 M
- 2 spare units (built as units 21–22 at ≈ 0.63 × 1 260 k each): CAD 1.6 M
- Launch (20 satellites × CAD 315 k rideshare): CAD 6.3 M
- Ground segment: CAD 1.6 M
- Operations (3 years): CAD 1.4 M
- PM/SE/MA (10 % of the above): CAD 2.9 M
- **Total: ≈ CAD 32.2 M**

Without the learning curve the 22 units alone would cost CAD 27.7 M; the curve saves about CAD 7.7 M, which is the business case for building a constellation rather than a series of one-offs.

---

## 16.4 Cost risk and confidence levels

Every cost estimate has uncertainty, so a point estimate on its own misleads, and the standard practice is to express cost as a probability distribution rather than a single number.

*[Source: NASA CEH v4.0 Appendix G (simulation-based cost-risk method); the distributions and 1σ values below are this book's teaching values]*

### 16.4.1 Uncertainty by cost element

Each uncertainty is the element's standard deviation (1σ) as a percentage of its estimate, whatever the distribution. For the bounded shapes this fixes the width: a symmetric triangular distribution with 1σ = 40 % spans ± 40 % × √6 ≈ ± 98 % of the estimate, and a uniform distribution with 1σ = 25 % spans ± 25 % × √3 ≈ ± 43 %. A lognormal element has its median at the estimate.

| Cost element | Distribution | Uncertainty (1σ) | Rationale |
|-------------|-------------|----------------------|-----------|
| COTS hardware | Normal | ± 10 % | Known pricing from vendor quotes |
| Custom hardware | Lognormal | ± 30 % | Development uncertainty skews high |
| Software | Triangular | ± 40 % | Hardest to estimate; frequent overruns |
| Launch | Normal | ± 15 % | Published pricing; contract negotiation |
| Operations | Uniform | ± 25 % | Staffing-level uncertainty |
| I&T | Lognormal | ± 25 % | Test anomalies cause schedule and cost growth |

Each WBS element is assigned a distribution; a Monte Carlo simulation draws from all of them and sums, producing a distribution of total cost. Its cumulative form is the **S-curve** of Figure 16.3 (the probability that the mission costs no more than a given amount), from which the confidence levels are read. Because lognormal and triangular elements are right-skewed, the point (current best) estimate falls to the *left* of P50: a single-number estimate is more likely to be exceeded than met.

![Cost S-curve with P50, P70 and P80 marked](../assets/figures/fig_cost_scurve.png)

**Figure 16.3** — Cost S-curve and confidence levels for the EOSat-3U bottom-up estimate of §16.1.6 (889.0 kCAD), from a Monte Carlo of 200 000 draws in which each cost element follows the distribution of the table above, with its 1σ as stated, and the elements are independent. The result gives P50 ≈ 893 kCAD, P70 ≈ 928 kCAD and P80 ≈ 949 kCAD; the point estimate sits at about P47, slightly to the left of P50 because the custom-payload and integration elements are right-skewed, and the P50-to-P80 reserve is about 56 kCAD (6 %).

For this mostly-COTS mission, whose largest element is a fixed-price launch, the per-element table gives P80 ≈ 1.06 × P50, well below the 1.3 rule of thumb in §16.4.2. The difference is deliberate. The rule of thumb also covers the correlated, programme-level growth that per-element distributions do not capture (requirement changes, schedule slip that drives every labour line, a payload that turns out to need a second iteration). For that reason the NASA Cost Estimating Handbook requires inter-element correlation to be quantified in a simulation-based cost-risk analysis (Appendix G, carried into the joint cost-and-schedule confidence level of Appendix J), and the rule of thumb remains the better planning figure at Phase A.

### 16.4.2 Confidence levels

| Percentile | Meaning | Use |
|-----------|---------|-----|
| **P50** | 50 % probability of being at or below this cost | Project baseline; "expected" cost |
| **P70** | 70 % probability | NASA standard commitment level (NPR 7120.5F) |
| **P80** | 80 % probability | Conservative planning; typical for proposals |

> **Rule of thumb for CubeSat missions:**
>
> $$P_{70} \approx 1.2\,P_{50}, \qquad P_{80} \approx 1.3\,P_{50}$$
>
> Example: if $P_{50} =$ CAD 800 k, then $P_{80} \approx$ CAD 1 040 k.
>
> *This approximation assumes moderate complexity and well-understood COTS hardware. For missions with custom payloads or new technology, use $P_{80} \approx 1.5\,P_{50}$.*

The difference between P50 and the committed level is the **cost reserve**. It belongs to the project manager rather than the subsystem leads, and it is released against the risk register of Chapter 15: a risk that materialises draws on the reserve, and a risk that is retired returns its share.

### 16.4.3 Returning to UniSat-1: cost structure

**Simple WBS, mostly COTS.** UniSat-1's cost structure is fundamentally different from that of larger missions because (a) nearly all hardware is COTS, so NRE is near zero, and (b) the team is small and university-based, so labour costs are low. Chapter 13 §13.6 gave the BOM-based cost summary (≈ 134 kCAD, without operations and with a single management line; the WBS estimate below adds both and comes to ≈ 146 kCAD); here the same mission is estimated by both methods against the WBS of §16.2.1 and carried to a P80 figure.

> **UniSat-1 WBS cost estimate (parametric versus bottom-up; illustrative 2026):**
>
> | WBS element | Parametric (kCAD) | Bottom-up (kCAD) | Notes |
> |-------------|-------------------|-------------------|-------|
> | 1.0 Programme management | 6 | 8 | Faculty oversight, 0.1 FTE × 12 months |
> | 2.0 Systems engineering | 5 | 5 | Team lead |
> | 3.0 Mission assurance | 2 | 2 | Minimal QA for a university mission |
> | 4.0 Payload | 13 | 13 | MEMS sensor PCB + calibration |
> | 5.0 Bus hardware | 62 | 61 | BOM in Chapter 13 §13.6 |
> |   5.1 Structure | 6 | 6 | 1U frame |
> |   5.2 EPS + solar array | 32 | 31 | EPS board + body-mounted cells |
> |   5.3 AOCS (passive) | 2 | 2 | Magnet + hysteresis rods |
> |   5.4 Comms (UHF) | 17 | 17 | Transceiver + antenna |
> |   5.5 OBC | 5 | 5 | Custom Cortex-M board |
> | 6.0 I&T | 13 | 13 | University clean room + vibration facility |
> | 7.0 Software | 8 | 8 | FSW (RTOS) + GSW |
> | 8.0 Launch | 24 | 24 | 1U ISS deployment |
> | 9.0 Ground segment | 8 | 8 | Yagi antenna + volunteer network |
> | 10.0 Operations (6 months) | 5 | 5 | Student operators, 0.2 FTE |
> | **TOTAL (P50)** | **≈ 146** | **≈ 147** | |
> | **P80 (× 1.3)** | **≈ 190** | **≈ 191** | Conservative estimate |

**Key cost observations for 1U missions:**

1. **Hardware is cheap.** Total COTS hardware cost is ≈ 57–69 kCAD. This is less than a single star tracker for a 3U mission.
2. **NRE is minimal.** Only the OBC and payload require custom development. NRE is estimated at ≈ 13 kCAD (payload calibration + OBC board layout), compared with ≈ 80–240 kCAD for custom payloads on larger missions.
3. **Launch cost is proportionally large.** At 24 kCAD, the launch represents ≈ 18 % of the BOM-based total. For a 3U mission at ≈ 316 kCAD launch cost, launch is ≈ 40 % of total. The 1U launch cost is low in absolute terms but still a significant fraction.
4. **Labour dominates.** For a university team, the "free" student labour is the hidden cost. If students were costed at professional rates (≈ 80 CAD/h), the total labour cost would be ≈ 160–320 kCAD, far exceeding the hardware cost. This is typical of educational missions.
5. **No cost drivers from complexity.** There is no AOCS software development, no deployable-mechanism qualification, no propulsion integration, no thermal-vacuum testing of heaters; on a 3U mission each of these adds 16–80 kCAD.

**Learning-curve applicability.** If a university builds a series of 1U demonstrators (UniSat-1, UniSat-2, UniSat-3 …), a 90 % learning rate applies to the hardware and to the recurring labour (software, calibration, I&T, management ≈ 33 kCAD), while launch (24 kCAD) and ground segment (8 kCAD) are fixed:

| Unit | Hardware cost (kCAD) | Total cost (kCAD) |
|------|---------------------|-------------------|
| UniSat-1 | 69 | 134 |
| UniSat-2 | 62 | 124 |
| UniSat-4 | 56 | 115 |
| UniSat-8 | 50 | 106 |

The asymptotic floor is dominated by launch cost (24 kCAD) and irreducible ground-segment and operations costs (≈ 13 kCAD), giving a minimum mission cost of ≈ 60–80 kCAD for repeat builds.

---

## 16.5 Design reviews: gate criteria and presentation

Design reviews are formal decision gates at which the project demonstrates readiness to proceed to the next lifecycle phase. The sequence of gates (MCR, SRR, SDR, PDR, CDR, TRR, QR, then the operations reviews ORR, FRR, LRR, CRR and ELR) and the key question each one answers are given in Chapter 1 Table 1.3 and are not repeated here. This section covers what a review *checks* and how to present at one.

*[Source: NPR 7123.1D Appendix G; ECSS-M-ST-10C Rev. 1 §4.4; ECSS-M-ST-10-01C; NASA SEH Rev 2 §6.7]*
*[URL: https://www.nasa.gov/reference/systems-engineering-handbook/]*

### 16.5.1 Gate criteria for SRR (Phase A)

| # | Criterion | Priority | Evidence |
|---|-----------|----------|----------|
| 1 | All Level 0/1 requirements baselined | Must pass | Requirements document signed (Chapter 5) |
| 2 | ConOps defined (all mission phases) | Must pass | ConOps document (Chapter 4, Chapter 18) |
| 3 | Mission architecture trades completed | Must pass | Trade-study reports with rationale (Chapter 4 §4.6) |
| 4 | Feasibility confirmed (all budgets positive) | Must pass | Mass, power, link budgets with margin (Chapter 8) |
| 5 | Risk register established with mitigations | Must pass | Risk register with scores and plans (Chapter 15) |
| 6 | Preliminary V&V approach defined | Should pass | Verification matrix with ATIR(D) methods assigned (Chapter 14) |
| 7 | Schedule and cost estimate (P50/P80) | Must pass | Cost estimate with WBS (§16.2, §16.4) |
| 8 | Interface requirements identified | Should pass | N² matrix or ICD outline (Chapter 8 §8.3) |

### 16.5.2 Gate criteria for PDR (Phase B → C)

| # | Criterion | Priority | Evidence |
|---|-----------|----------|----------|
| 1 | All requirements allocated to subsystems | Must pass | Requirements allocation matrix (Chapter 6) |
| 2 | Preliminary design complete for all subsystems | Must pass | Design documents, block diagrams (Chapters 9–12) |
| 3 | All budgets close with the Phase B system margin (10 %) | Must pass | Mass, power, link, data, pointing budgets (Chapter 8 Table 8.4 for the margin schedule) |
| 4 | Equipment selected (BOM) | Must pass | BOM with TRL, heritage, cost, lead time (Chapter 13) |
| 5 | All interfaces defined (N² matrix) | Must pass | Interface control documents (Chapter 8 §8.3) |
| 6 | Verification matrix complete with methods assigned | Must pass | Verification matrix (Chapter 14 §14.4) |
| 7 | Risk register updated; no critical risks unmitigated | Must pass | Risk register (Chapter 15) |
| 8 | Test plan outline approved | Should pass | Environmental test plan (Chapter 14 §14.3) |
| 9 | Software architecture defined | Should pass | Software design document |
| 10 | Cost estimate updated (bottom-up) | Must pass | Cost estimate with vendor quotes (§16.1.6) |

A criterion marked *must pass* that fails produces a NO GO or a GO WITH ACTIONS; a *should pass* that fails produces an action item with an owner and a date.

### 16.5.3 Presenting at a review

**Do:**
- Lead with the conclusion ("Mass budget closes with 22 % margin")
- Back each claim with evidence ("Link-budget analysis shows 4.2 dB margin at worst case")
- Acknowledge risks honestly ("Antenna deployment is our highest risk at L3 × C4 = 12")
- State assumptions before results
- Answer questions directly; say "I don't know; we will take an action" if needed

**Do not:**
- Read slides aloud
- Hide problems (review boards always find them)
- Present analysis without stating its assumptions
- Skip backup slides; have the detailed data ready for the question-and-answer period
- Spend the time on the mission description and rush the technical results

---

## 16.6 Conducting a review board

An independent board of people who did not do the design evaluates the project against the gate criteria. Its independence matters because the board exists to find what the team can no longer see. Sitting on a board is as much a skill as presenting to one.

### 16.6.1 Review-board roles

| Role | Responsibility | Key question to ask |
|------|---------------|---------------------|
| **Chair** | Manages the review; ensures all criteria are covered | "Let's systematically check each gate criterion." |
| **Systems reviewer** | Evaluates overall architecture and budgets | "Do all budgets close? What is the minimum margin?" |
| **Technical reviewer** | Evaluates subsystem design decisions | "Why did you choose this component over the alternatives?" |
| **Risk reviewer** | Evaluates risk management and verification | "What is your highest risk? Is the mitigation adequate?" |
| **Operations reviewer** | Evaluates ConOps, ground segment, regulatory status | "What happens if you lose contact for 48 hours?" |

For a small board the Chair may also take one of the reviewer roles, but the Risk reviewer and the Technical reviewer should be different people: the first is looking for what could go wrong, the second for whether the design is right, and one person rarely does both well at once.

### 16.6.2 Reviewer question bank

Standard questions for the board to ask, each of which maps to a chapter of this book:

- "Why is space the right answer? What alternatives were considered?" (Chapter 4)
- "What is your mass margin? What drives it? What if the payload is 20 % heavier than estimated?" (Chapter 8)
- "Walk me through your link budget at worst case. What is the minimum margin?" (Chapter 11)
- "What are your top three risks? What is the residual risk after mitigation?" (Chapter 15)
- "Show me your data budget. Does it close with a single ground station?" (Chapter 11 §11.9, Chapter 17)
- "What happens during a safe-mode entry in eclipse? Does the thermal budget survive?" (Chapters 9, 18)
- "Which component has the lowest TRL? What is your qualification plan?" (Chapters 13, 14)
- "Have you started spectrum licensing? What is on the critical path?" (Chapter 2)
- "What is your single-point-failure list? Which ones have you accepted?" (Chapter 15 §15.4.4)
- "If you had six more months and 20 % more budget, what would you change?"

### 16.6.3 Outcome

The board closes with one of three recommendations (**GO**, **NO GO** or **GO WITH ACTIONS**), announced by the Chair together with a list of action items, each with a responsible person and a deadline. Actions are tracked to closure before the next gate; an action that is still open at the next review is itself a finding.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Cost methods | Parametric (early, CERs), analogy (reference mission), bottom-up (vendor quotes); accuracy narrows from ± 50 % to ± 10 % through the lifecycle |
| CubeSat costs | COTS pricing is often lower than CER predictions; use a hybrid approach |
| WBS | Standard ten-element structure: PM, SE, MA, payload, bus, I&T, software, launch, ground, operations |
| CERs | $C = a\,M^{b}\,f_{\text{complexity}}$; real sets (USCM, SSCM, PCEC) come from their owners, §16.1.3 is illustrative; CubeSats need calibrated CERs |
| Learning curve | $T_n = T_1\,n^{\log_2 L}$; at a 90 % rate each doubling of quantity reduces unit cost by 10 % |
| Cost risk | P50 (baseline), P70 (NASA commitment), P80 (conservative); $P_{80} \approx 1.3\,P_{50}$; the difference is the reserve |
| Reviews | Gates per Chapter 1 Table 1.3; SRR and PDR criteria are explicit "must/should pass" lists with named evidence |
| Presentation | Lead with conclusions, show evidence, acknowledge risks, answer directly |
| Review board | Chair + systems, technical, risk and operations reviewers; GO / NO GO / GO WITH ACTIONS with tracked actions |

---

## Problems

1. **Parametric estimate.** A 6U CubeSat has a structure mass of 1.2 kg, an EPS of 1.5 kg, a TT&C subsystem of 0.4 kg and an AOCS of 1.1 kg. Evaluate the illustrative CERs of §16.1.3 for each subsystem (kCAD), add the 13 % programme-management, systems-engineering and mission-assurance factor, and compare the result with a COTS bottom-up estimate built from the catalogue prices of §16.1.5. By what factor does the CER over-predict, and which subsystem is responsible for most of the difference?

2. **WBS allocation.** A 3U Earth-observation CubeSat has a cost ceiling of 505 kCAD. Allocate it across the ten Level-1 WBS elements of §16.2.1 using the default percentages, then re-allocate for a mission whose payload is a custom hyperspectral imager with 95 kCAD of NRE (Chapter 13 §13.1.3). Which elements shrink to absorb the payload growth, and what does that imply for the test campaign?

3. **Cost by phase.** Using the phase percentages of §16.2.2 and a total of 777 kCAD, draw the cumulative spend curve for the 3U mission over a 26-month development schedule (Phase 0/A 4 months, B 6, C 8, D 8, E 36 following). In which month does the project need its largest cash injection, and what happens to the curve if the launch (WBS 8.0) is paid 50 % at contract signature in Phase B?

4. **Learning curve: exact versus approximate.** For first-unit cost $C_1 =$ 1 260 kCAD and learning rates of 95 %, 90 % and 85 %, compute the total cost of 8, 16 and 32 units using (a) the exact sum $C_1\sum i^{\log_2 L}$ and (b) the continuous approximation of §16.3.1. Tabulate the percentage error of (b) and state the smallest $N$ for which it is below 3 %.

5. **Constellation business case.** Repeat the worked example of §16.3.3 for a 12-satellite constellation at an 85 % learning rate, with two spares, 395 kCAD launch per satellite and a 3-year operations cost of 1.9 MCAD. Compare the per-satellite cost with the single-satellite total of §16.1.6 and explain which WBS elements do *not* benefit from the learning curve.

6. **P50/P80 by Monte Carlo.** Model the bottom-up column of §16.1.6 with the distributions and 1σ values of §16.4.1 (each 1σ is a standard deviation; treat a triangular distribution as symmetric about the estimate and a lognormal as having its median at the estimate). Using a spreadsheet with 1 000 trials, estimate P50, P70 and P80 for the total, and compare the P80/P50 ratio with the 1.3 rule of thumb. Which single element contributes most of the spread?

7. **Cost reduction.** Identify the three largest cost drivers in the bottom-up estimate of §16.1.6 and propose a package of changes that cuts the total by 20 % without changing the mission objectives. For each change, state which engineering budget (mass, power, link, data) or risk score moves, and in which direction.

8. **SRR readiness.** For the UniSat-1 design developed in Chapters 5, 8, 9, 11, 13, 14 and 15, assess each SRR criterion of §16.5.1 as pass, partial or fail, name the evidence (section and table number), and write the action item (owner, deliverable, date) for each criterion that is not a clear pass.

9. **Review board.** Form a five-person board using the roles of §16.6.1 to review the EOSat-3U closure table of Chapter 12 §12.5.3, which flags one red line (imaging-mode power). Write the five questions the board would ask, the evidence it would demand for each, and the recommendation (GO / NO GO / GO WITH ACTIONS) you would expect, with the action items.

10. **Presentation.** Draft a six-slide outline for a PDR presentation of the 3U EO mission (mission need, why space, system design and budgets, equipment and verification, risk and cost, operations), and for each slide write the one-sentence conclusion that opens it, in the "lead with the conclusion" form of §16.5.3, with the figure or table of this book that would serve as its evidence.

---

## References

1. NASA, *NASA Cost Estimating Handbook* (version 4.0), NASA Office of the Chief Financial Officer, 2015. [https://www.nasa.gov/ocfo/ppc-corner/nasa-cost-estimating-handbook-ceh/](https://www.nasa.gov/ocfo/ppc-corner/nasa-cost-estimating-handbook-ceh/)
2. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, Chapter 11 (Cost Estimating). Further reading (not open access).
3. The Aerospace Corporation, *Small Satellite Cost Model* (SSCM19), The Aerospace Corporation, 2019. [https://aerospace.org/sscm](https://aerospace.org/sscm)
4. NASA, *NASA Space Flight Program and Project Management Requirements* (NPR 7120.5F), NASA, 2021, Appendix H, Figure H-2 (standard Level 2 WBS). [https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7120_005F_](https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7120_005F_)
5. ECSS, *Space project management — Cost and schedule management* (ECSS-M-ST-60C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-m-st-60c-cost-and-schedule-management/](https://ecss.nl/standard/ecss-m-st-60c-cost-and-schedule-management/)
6. NASA, *NASA Systems Engineering Processes and Requirements* (NPR 7123.1D), NASA, 2023, Appendix G (Life-Cycle and Technical Review Entrance and Success Criteria). [https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7123_001D_](https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7123_001D_)
7. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §6.7 (Technical Assessment). [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
8. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (Project phasing and reviews). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
9. Wright, T. P., "Factors Affecting the Cost of Airplanes", *Journal of the Aeronautical Sciences*, 3(4), 1936, pp. 122–128.
10. ECSS, *Space project management — Organization and conduct of reviews* (ECSS-M-ST-10-01C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-m-st-10-01c-organization-and-conduct-of-reviews/](https://ecss.nl/standard/ecss-m-st-10-01c-organization-and-conduct-of-reviews/)
11. Wertz, J. R. & Larson, W. J. (eds.), *Space Mission Analysis and Design*, 3rd ed., Microcosm Press / Kluwer Academic, 1999, Chapter 20 (Cost Modeling) (publishes the USCM7 CERs; not reproduced in this book). Further reading (not open access).
12. NASA, *Project Cost Estimating Capability (PCEC)* (MFS-33187-2), NASA Software Catalog, general public release. [https://software.nasa.gov/software/MFS-33187-2](https://software.nasa.gov/software/MFS-33187-2)
13. Bank of Canada, *Annual Exchange Rates* (2025 annual averages: EUR 1.5782 CAD, USD 1.3978 CAD), Bank of Canada, 2026. [https://www.bankofcanada.ca/rates/exchange/annual-average-exchange-rates/](https://www.bankofcanada.ca/rates/exchange/annual-average-exchange-rates/)

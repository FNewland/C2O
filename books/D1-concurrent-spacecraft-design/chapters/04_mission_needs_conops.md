# Chapter 4 — Mission Needs, Stakeholders, Trade Studies and Concept of Operations

> **Recommended background.** NASA Systems Engineering Handbook §4.1, §4.4 and §6.8, Appendix C (How to Write a Good Requirement) and Appendix S (ConOps outline); NPR 7123.1D §3.2.2 (Process 1), §3.2.5 (Process 4) and §3.2.18 (Process 17); ECSS-E-ST-10C Rev.1 §4.3 and Annex B (mission description document); SMAD4 Ch. 3–5 (mission objectives, concept exploration, mission analysis) and Ch. 14 (spacecraft design) as further reading (not open access). This chapter builds on the V-model and the 17 processes of Chapter 1 and on the regulatory and standards context of Chapters 2 and 3.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write a clear problem statement that defines the mission need without prescribing a solution
2. Identify and categorise mission stakeholders using a structured analysis matrix
3. Define mission objectives with measurable success criteria and trace them through the MoE/MoP/TPM hierarchy
4. Structure and execute a trade study using weighted scoring methods (Decision Analysis, Process 17)
5. Evaluate space versus non-space alternatives objectively and document the decision rationale
6. Design a Concept of Operations (ConOps) including mission phases, operational modes, and data flow
7. Capture a mission concept (need, objectives, alternatives and ConOps outline) in a form that a concurrent-design team can work from

---

## 4.1 The problem statement

### 4.1.1 Why start with the problem?

The NASA SEH's requirements checklist asks that requirements state "WHAT is needed, NOT HOW to provide it; i.e., state the problem" (Appendix C), and its Stakeholder Expectations Definition process (§4.1) starts from the problem the system is meant to solve.

The single most common failure in mission design happens before any engineering starts: the team ends up **solving the wrong problem**. Teams jump to solutions ("we need a 6U CubeSat at 500 km") before articulating the actual need ("agricultural monitoring in sub-Saharan Africa requires 10 m resolution multispectral imagery every 5 days"). This premature commitment to a solution:

- Closes off potentially superior alternatives (commercial data purchase, aerial surveys, ground sensors)
- Introduces unnecessary constraints that drive up cost and risk
- Makes it impossible to evaluate mission success (success against what?)
- Violates the fundamental SE principle of **WHAT before HOW**

[Source: NASA SEH Section 4.1; NASA SEH Appendix C — "How to Write a Good Requirement"]

### 4.1.2 Structure of a good problem statement

A rigorous problem statement answers four questions:

| Question | Content | Example |
|----------|---------|---------|
| **What is the problem?** | The capability gap — what is missing or inadequate | "Lack of timely, affordable multispectral imagery at sufficient resolution and revisit" |
| **Who is affected?** | Stakeholders and end users who suffer from the gap | "Agricultural monitoring agencies in sub-Saharan Africa" |
| **What is the impact?** | Consequence of not solving it — quantified if possible | "Delayed or inaccurate crop assessments affecting food aid allocation for 300M people" |
| **What constraints exist?** | Budget, schedule, political, regulatory, or technical limitations | "Budget: < $10M total mission cost; timeline: 3 years to first data" |

### 4.1.3 Good versus bad problem statements

**Good example:**
> "Agricultural monitoring agencies in sub-Saharan Africa lack timely, affordable access to multispectral imagery at sufficient resolution ($\leq 10$ m) and revisit rate ($\leq 5$ days) to support crop yield prediction and food security planning. Current Sentinel-2 data provides 10 m resolution but only 5-day revisit at the equator, and cloud cover reduces usable observations to approximately 60 %. The consequence is delayed or inaccurate crop assessments affecting food aid allocation for 300 million people. Budget constraint: total mission cost $< \$10$M; first data delivery within 3 years."

**Bad example:**
> "We need a 6U CubeSat with a multispectral imager at 500 km SSO."

The bad example prescribes a solution (6U CubeSat, SSO), specifies a design parameter (500 km), and says nothing about the actual problem. It is a **solution statement** written in the place of a problem statement.

### 4.1.4 The WHAT versus HOW principle

At the mission need level, everything should describe **WHAT** is needed, not **HOW** to achieve it:

| WHAT (correct at this stage) | HOW (premature at this stage) |
|------------------------------|-------------------------------|
| "10 m resolution imagery" | "Use a 9 cm aperture telescope" |
| "Daily revisit at equator" | "Deploy a Walker delta constellation of 12 satellites" |
| "Data within 6 hours of acquisition" | "Use X-band downlink at 150 Mbps to 3 ground stations" |
| "Total cost under $10M" | "Use COTS components exclusively" |
| "5-year operational lifetime" | "Select radiation-hardened components" |

The entries in the HOW column are all reasonable design decisions, but they belong in later phases (Phase A/B) and have no place in the problem statement. Fixing the HOW prematurely eliminates design freedom and may lead to suboptimal solutions.

Any one line of the HOW column closes off design options that nobody has yet examined. A 9 cm aperture, for instance, rules out a synthetic-aperture radar, a hosted payload on a larger bus, and buying the imagery from a commercial provider, before anyone has asked whether those would serve the farmers better.

---

## 4.2 Stakeholder identification and analysis

### 4.2.1 Who is a stakeholder?

The NASA SEH glossary (Appendix B) defines a stakeholder as "a group or individual who is affected by or has an interest or stake in a program or project". The definition reaches well beyond the end user to everyone who affects or is affected by the mission.

### 4.2.2 Stakeholder categories for space missions

| Category | Examples | Typical needs | Typical constraints |
|----------|---------|---------------|-------------------|
| **End users** | Scientists, farmers, shipping companies, emergency responders | Data quality, resolution, latency, format, accessibility | Data rights, training, infrastructure |
| **Operators** | Mission control centre, ground station operators | Operability, automation level, staffing, training | Budget for operations, personnel availability |
| **Sponsors / funders** | Space agency (CSA), university, commercial investor, DND | Return on investment, schedule adherence, risk profile | Budget cap, political timelines, reporting requirements |
| **Regulatory** | ISED, ITU, FCC, export control (GAC) | Compliance with spectrum, debris, RSSSA, export regulations | Licensing timelines, filing requirements |
| **Launch provider** | SpaceX, Rocket Lab, ISRO, Arianespace | CDS compliance, mass/volume limits, schedule, payment | Interface requirements, launch window, manifesting |
| **Ground segment** | KSAT, SSC, SatNOGS, own stations | Frequency compatibility, data volume, contact time | Station availability, geographic coverage |
| **Data consumers** | Archives (e.g., EODMS), APIs, partner agencies | Data format (NetCDF, GeoTIFF), metadata standards, timeliness | Format standards, distribution agreements |
| **General public** | Taxpayers (for government-funded missions) | Value for money, transparency, societal benefit | Political expectations, public engagement |
| **Orbital environment** | Other satellite operators, debris community | Debris mitigation, spectrum cleanliness, collision avoidance | IADC guidelines, ISO 24113, FCC 5-year rule |

Company names here are representative examples and are not endorsements.

### 4.2.3 Stakeholder analysis matrix

For each stakeholder, capture five attributes:

| Attribute | Description | Scale |
|-----------|-------------|-------|
| **Name / role** | Who are they? | Text |
| **Needs** | What do they require from the mission? | Text (specific, measurable where possible) |
| **Constraints** | What limitations do they impose? | Text (mandatory vs desirable) |
| **Priority** | How critical is satisfying this stakeholder? | Primary (must satisfy) / Secondary (should satisfy) / Tertiary (nice to have) |
| **Influence** | How much power do they have over the mission? | High / Medium / Low |

> **Illustration.** A mission such as the RADARSAT Constellation Mission (RCM) serves many federal user departments and partners, including DND (maritime surveillance), Environment and Climate Change Canada (sea ice monitoring), Agriculture and Agri-Food Canada (crop monitoring), Natural Resources Canada (forestry), Public Safety Canada (disaster response), and international partners. Each has different priority imaging modes, coverage requirements and data latency needs. The systems engineering challenge is to satisfy all of these needs with a single system architecture (here a three-satellite constellation), which makes RCM a classic example of multi-stakeholder optimisation.

---

## 4.3 Mission objectives and the MoE/MoP/TPM hierarchy

### 4.3.1 From need to objectives

Objectives translate the problem statement into specific, testable goals. Each objective must have:

| Attribute | Description | Example |
|-----------|-------------|---------|
| **Text** | Clear statement of what the mission will achieve | "Provide 10 m GSD multispectral imagery over the target region" |
| **Priority** | Primary (mission fails without) or secondary (desirable) | Primary |
| **Measurable criterion** | How you know the objective is met: a number with a unit | "GSD $\leq$ 10 m at nadir, 4+ spectral bands, revisit $\leq$ 5 days" |
| **Type** | Category of objective | Observation, communication, navigation, science, technology demonstration |

### 4.3.2 Writing good objectives

| Good objective | Why it is good |
|---------------|---------------|
| "Provide 10 m GSD multispectral imagery with 4+ bands for the target region (30° S–30° N), with $\leq$ 5-day revisit and $\leq$ 24 h data latency" | Specific (10 m, 4 bands, geographic scope), measurable (all criteria have numbers and units), relevant to agriculture, achievable with CubeSat technology |
| "Achieve 99.5 % AIS ship detection probability in the North Atlantic within 30 minutes of ship transmission" | Specific (AIS, North Atlantic), measurable (99.5 %, 30 min), relevant to maritime safety |

| Bad objective | Why it is bad |
|--------------|-------------|
| "Take pictures from space" | Not specific, not measurable, no criterion for success |
| "Build a 3U CubeSat" | This is a solution rather than an objective; it says nothing about what the mission should accomplish |
| "Demonstrate new technology" | What technology? What does "demonstrate" mean? How do you know it succeeded? |

### 4.3.3 The MoE / MoP / TPM hierarchy

These three measures form a chain from operational need to tracked design parameter:

[Source: NASA SEH §4.1.1.2.5 (MOEs), §4.2.1.2.5 (MOPs and TPMs) and §6.7 (Technical Assessment)]

| Measure | What it measures | Who sets it | Example | When evaluated |
|---------|-----------------|-------------|---------|---------------|
| **MoE** (Measure of Effectiveness) | How well the system satisfies the operational need | Users / stakeholders | "% of crop assessments delivered within 5 days of acquisition" | Phase E (operations) |
| **MoP** (Measure of Performance) | Technical performance of the system | Systems engineer | "GSD $\leq$ 10 m at nadir" | Phase C/D (verification) |
| **TPM** (Technical Performance Measure) | Design parameter tracked over time | Design team | "Current best estimate of imager mass vs allocation (1.5 kg target)" | All phases (continuous) |

The hierarchy flows downward, as Figure 4.1 shows for the agricultural-monitoring example: the stakeholder need is measured by an MoE, stated as a mission objective, measured by an MoP, written as a technical requirement and tracked through the design as a TPM.

![Vertical chain from stakeholder need through MoE, objective, MoP and requirement to TPM, with an agricultural-monitoring example at each level.](../assets/figures/fig_moe_mop_tpm.png)

**Figure 4.1** — From stakeholder need to tracked design parameter. Each level of the chain is shown with its agricultural-monitoring example, the party that owns the measure and the lifecycle phase in which it is evaluated: MoEs belong to the users and are evaluated in operations, MoPs to the systems engineer and are verified in Phase C/D, and TPMs to the design team and are tracked in every phase.

> **Key equation.** Measures of Effectiveness often involve probability and time, connecting to system-level performance:
>
> $$MoE = P_{\text{detection}} \times P_{\text{data delivery}} \times f(T_{\text{latency}})$$
>
> For an Earth observation mission:
>
> $$MoE_{\text{coverage}} = \frac{A_{\text{imaged per revisit}}}{A_{\text{total target}}} \times (1 - P_{\text{cloud}})$$
>
> where $A_{\text{imaged per revisit}}$ depends on swath width and orbit ground track spacing, $A_{\text{total target}}$ is the target area, and $P_{\text{cloud}}$ is the cloud cover probability.

---

## 4.4 From need to design: the flow

Figure 4.2 shows how the mission need flows through to design decisions without the need itself prescribing the design.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 616" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <text x="270" y="21" text-anchor="middle" font-size="14" font-weight="bold" fill="#1a1a2e">From mission need to design decision</text>
  <rect x="6" y="32" width="528" height="64" rx="6" fill="#e8eaf6" stroke="#3949ab" stroke-width="2"/>
  <text x="20" y="52" font-size="12.5" font-weight="bold" fill="#1a237e">PROBLEM</text>
  <text x="20" y="70" font-size="12" fill="#222">“Need 10 m imagery, 5-day revisit, &lt; $10M”</text>
  <text x="20" y="86" font-size="12" font-style="italic" fill="#555">— describes WHAT is needed</text>
  <line x1="270" y1="96" x2="270" y2="111" stroke="#555" stroke-width="2"/>
  <path d="M264,109 L270,118 L276,109 Z" fill="#555"/>
  <text x="284" y="112" font-size="12" fill="#666" font-style="italic">objectives derived</text>
  <rect x="6" y="120" width="528" height="64" rx="6" fill="#c5cae9" stroke="#3949ab" stroke-width="2"/>
  <text x="20" y="140" font-size="12.5" font-weight="bold" fill="#1a237e">OBJECTIVE</text>
  <text x="20" y="158" font-size="12" fill="#222">“Provide 10 m GSD multispectral imagery, ≤ 5-day revisit”</text>
  <text x="20" y="174" font-size="12" font-style="italic" fill="#555">— measurable goal</text>
  <line x1="270" y1="184" x2="270" y2="199" stroke="#555" stroke-width="2"/>
  <path d="M264,197 L270,206 L276,197 Z" fill="#555"/>
  <text x="284" y="200" font-size="12" fill="#666" font-style="italic">mission trade (Process 17)</text>
  <rect x="6" y="208" width="528" height="80" rx="6" fill="#fff9c4" stroke="#f9a825" stroke-width="2"/>
  <text x="20" y="228" font-size="12.5" font-weight="bold" fill="#bf360c">TRADE DECISION</text>
  <text x="20" y="246" font-size="12" fill="#222">“Dedicated CubeSat — existing services do not meet</text>
  <text x="20" y="262" font-size="12" fill="#222">revisit and resolution together”</text>
  <text x="20" y="278" font-size="12" font-style="italic" fill="#555">— justified choice</text>
  <line x1="270" y1="288" x2="270" y2="303" stroke="#555" stroke-width="2"/>
  <path d="M264,301 L270,310 L276,301 Z" fill="#555"/>
  <text x="284" y="304" font-size="12" fill="#666" font-style="italic">requirements derived</text>
  <rect x="6" y="312" width="528" height="64" rx="6" fill="#e8f5e9" stroke="#2e7d32" stroke-width="2"/>
  <text x="20" y="332" font-size="12.5" font-weight="bold" fill="#1b5e20">REQUIREMENT</text>
  <text x="20" y="350" font-size="12" fill="#222">“The system shall achieve GSD ≤ 10 m at nadir”</text>
  <text x="20" y="366" font-size="12" font-style="italic" fill="#555">— verifiable “shall” statement</text>
  <line x1="270" y1="376" x2="270" y2="391" stroke="#555" stroke-width="2"/>
  <path d="M264,389 L270,398 L276,389 Z" fill="#555"/>
  <text x="284" y="392" font-size="12" fill="#666" font-style="italic">design analysis</text>
  <rect x="6" y="400" width="528" height="64" rx="6" fill="#e3f2fd" stroke="#1565c0" stroke-width="2"/>
  <text x="20" y="420" font-size="12.5" font-weight="bold" fill="#0d47a1">DESIGN CHOICE</text>
  <text x="20" y="438" font-size="12" fill="#222">“SSO 500 km gives 10 m GSD with a 9 cm aperture”</text>
  <text x="20" y="454" font-size="12" font-style="italic" fill="#555">— now the team specifies HOW</text>
  <line x1="270" y1="464" x2="270" y2="479" stroke="#555" stroke-width="2"/>
  <path d="M264,477 L270,486 L276,477 Z" fill="#555"/>
  <text x="284" y="480" font-size="12" fill="#666" font-style="italic">equipment selection</text>
  <rect x="6" y="488" width="528" height="64" rx="6" fill="#fce4ec" stroke="#c62828" stroke-width="2"/>
  <text x="20" y="508" font-size="12.5" font-weight="bold" fill="#b71c1c">EQUIPMENT</text>
  <text x="20" y="526" font-size="12" fill="#222">“Selected: XYZ telescope, 9 cm aperture, 1.5 kg, 8 W”</text>
  <text x="20" y="542" font-size="12" font-style="italic" fill="#555">— component-level HOW</text>
  <rect x="6" y="566" width="350" height="44" rx="4" fill="#eeeeee" stroke="#9e9e9e" stroke-width="1"/>
  <text x="16" y="584" font-size="12" fill="#333" font-weight="bold">At each level the team decides;</text>
  <text x="16" y="601" font-size="12" fill="#555">the design tool supports, it does not dictate.</text>
</svg>

**Figure 4.2** — From mission need to design decision. The problem and objective describe WHAT is needed; the trade decision justifies the chosen approach; only from the requirement level downward does the team specify HOW.

At each level in this hierarchy, the design team makes decisions informed by analysis and trade studies. A concurrent-design tool supports this process with parametric calculations and automated constraint checking, but the team retains decision authority.

---

## 4.5 Decision analysis framework

### 4.5.1 Process 17: Decision Analysis

NASA SEH Process 17 (Decision Analysis) provides the framework for structured alternative evaluation. Every major design decision should follow this process to ensure decisions are auditable, traceable, and defensible.

[Source: NASA SEH §6.8.1.2.1–§6.8.1.2.5 (criteria, alternatives — doing nothing can be one of them — evaluation methods, evaluation, and the robustness of the recommendation) and §6.8.1.3.1 with Table 6.8-1 (the decision report)]

### 4.5.2 The five elements of a rigorous trade study

| Element | Description | Pitfall to avoid |
|---------|-------------|-----------------|
| **1. Decision statement** | What are we deciding? Framed as a question. | Too broad ("What should we build?") or too narrow ("Which reaction wheel?") for the current phase |
| **2. Alternatives** | What are the options? Minimum 3, including "do nothing" | Straw-man alternatives designed to lose; failure to include obvious options |
| **3. Criteria** | What matters? Performance, cost, schedule, risk, compliance | Missing a critical criterion; criteria that overlap (double-counting) |
| **4. Weightings** | How important is each criterion? Normalised to sum to 1.0 | All criteria weighted equally (means nothing matters more than anything else); weights set after seeing scores |
| **5. Scoring** | How well does each alternative perform? | Inconsistent scoring scale; anchoring bias; group conformity |

### 4.5.3 Weighting methods

| Method | Procedure | Best when | Limitations |
|--------|-----------|-----------|------------|
| **Pairwise comparison** | Compare criteria two at a time; count wins. Weight = wins / total comparisons | Small number of criteria ($< 8$) | Circular preferences possible; does not capture magnitude |
| **Swing weighting** | For each criterion, assess the value of moving from worst to best case. Normalise. | Criteria have different units and scales | Requires clear understanding of worst/best cases |
| **Direct assignment** | Team discusses and agrees on weights | Quick preliminary assessment | Subjective; dominated by vocal team members |
| **AHP (Analytic Hierarchy Process)** | Pairwise comparison on a 1–9 ratio scale; compute eigenvector | Complex decisions with many stakeholders | Mathematically complex; consistency check needed |

[Source: AHP and its ratio scale — Saaty [6]; NASA's risk-informed decision-making handbook names AHP and multi-attribute utility theory as formal options and leaves their use to the practitioner (NASA/SP-2010-576, §3, p. 30 [8]). The pairwise-count equation below is derived here; swing weighting and direct assignment are described in the authors' own words]

> **Key equation (pairwise comparison).** For $n$ criteria, there are $\frac{n(n-1)}{2}$ pairwise comparisons. The raw weight of criterion $i$ is
>
> $$w_i^{\text{raw}} = \sum_{j \neq i} p_{ij}$$
>
> where $p_{ij} = 1$ if criterion $i$ is preferred over $j$, 0.5 for a tie, and 0 if $j$ is preferred. The normalised weight is
>
> $$w_i = \frac{w_i^{\text{raw}}}{\sum_{k=1}^{n} w_k^{\text{raw}}}$$

### 4.5.4 Scoring methods

| Type | Description | Example | When to use |
|------|-------------|---------|-------------|
| **Quantitative** | Numeric value normalised to 0–1 | Mass: 5 kg scores 0.8, 10 kg scores 0.4 | When hard numbers exist |
| **Qualitative** | Verbal rating mapped to number | "Excellent" = 1.0, "Good" = 0.75, "Fair" = 0.5, "Poor" = 0.25 | When only expert judgement is available |
| **Threshold (go/no-go)** | Pass/fail gate applied before scoring | "TRL $\geq 6$ required" — below threshold is eliminated | Non-negotiable requirements |

### 4.5.5 Weighted score calculation

For each alternative $a$ across $n$ criteria:

> **Key equation.**
>
> $$S(a) = \sum_{c=1}^{n} w_c \cdot s(a,c)$$
>
> where $w_c$ is the normalised weight of criterion $c$ and $s(a,c)$ is the normalised score (0–1) of alternative $a$ on criterion $c$.
>
> For "higher is better" criteria:
>
> $$s(a,c) = \frac{v(a,c) - v_{\min}(c)}{v_{\max}(c) - v_{\min}(c)}$$
>
> For "lower is better" criteria:
>
> $$s(a,c) = 1 - \frac{v(a,c) - v_{\min}(c)}{v_{\max}(c) - v_{\min}(c)}$$

### 4.5.6 Sensitivity analysis

A trade study result is only meaningful if it is **robust**, that is, if the ranking does not change with small perturbations in weights or scores. Sensitivity analysis tests this:

| Method | Procedure | What it reveals |
|--------|-----------|----------------|
| **Weight perturbation** | Vary each weight by $\pm 20\%$, re-normalise, re-score | Which criteria are "swing" criteria that could flip the outcome |
| **Score perturbation** | Vary each score by $\pm 1$ level, re-calculate | Which scores are the most uncertain and impactful |
| **Threshold analysis** | For each criterion, find the weight at which the 2nd-place alternative overtakes the 1st | How much the weights would need to change to reverse the decision |

> **Illustrative example.** Suppose a team compares Walker Delta, Walker Star and hybrid architectures for a global communications constellation across a dozen criteria (coverage, revisit, inter-satellite-link geometry, launch cost, debris risk and so on). If the ranking survives every weight perturbation up to $\pm 30\%$, the choice can be defended with confidence at review. (For comparison, the real Iridium NEXT constellation, with 66 operational satellites plus 9 in-orbit spares at about 780 km, kept the polar, Walker-Star-type geometry of the first-generation Iridium system it replaced [7].)

---

## 4.6 Space versus non-space alternatives

### 4.6.1 The most important trade study

Before committing to building a satellite, teams must honestly evaluate whether existing solutions meet the need. This is the most important trade study in the mission lifecycle because it determines whether the entire project should proceed.

### 4.6.2 Alternative categories

| Category | Examples | Strengths | Weaknesses |
|----------|---------|-----------|-----------|
| **Existing free data** | Copernicus Sentinel-2, Landsat 8/9 | Zero acquisition cost, proven quality, long archive | Fixed resolution/revisit, no tasking control |
| **Commercial data purchase** | Planet (SuperDove), Maxar (WorldView), ICEYE (SAR) | High resolution, fast tasking, no development risk | Ongoing cost, data rights limitations, vendor dependency |
| **Aerial (drones/aircraft)** | Survey drones, P-3 Orion, Twin Otter | Very high resolution ($< 1$ m), flexible scheduling | Limited area coverage, weather dependent, regulatory constraints |
| **Ground sensors** | IoT networks, weather stations, tide gauges | Continuous monitoring, low per-unit cost | Point measurements only, no spatial coverage |
| **Dedicated satellite** | New CubeSat, SmallSat, or microsatellite | Full control, custom instrument, IP ownership | High cost ($2–50M), development risk, 2–5 year schedule |
| **Constellation** | Multiple dedicated satellites | Global coverage, short revisit ($< 1$ day) | Much higher cost, operational complexity |
| **Hosted payload** | Payload on another operator's bus | Lower cost, shared bus risk | Compromised orbit, limited control, schedule dependency |

### 4.6.3 Decision criteria: when is space justified?

**Space is likely NOT the right answer when:**

- Existing free data (Sentinel-2, Landsat) meets resolution and revisit needs
- Coverage requirement is local (drones or aircraft are cheaper and higher resolution)
- Data rate is very low (ground sensors with cellular/satellite IoT backhaul suffice)
- Budget does not support minimum viable satellite cost (~$2M for a basic 3U CubeSat, indicative 2026)
- Technology readiness is too low for the available schedule

**Space is likely justified when:**

- Global or wide-area coverage is needed simultaneously
- Persistent monitoring is required (24/7 or very frequent revisit $< 5$ days)
- User needs data ownership and control over acquisition scheduling
- No existing service provides the required measurement type (e.g., specific wavelength, polarisation)
- Regulatory or sovereignty requirements demand national control over the sensor

### 4.6.4 Constellation sizing

For missions requiring short revisit, the number of satellites drives cost:

> **Key equation.** A first count of satellites comes from an area balance: within one revisit time $T_{\text{rev}}$ the constellation as a whole has to sweep the Earth's entire surface, $4\pi R_E^2$, while each satellite sweeps a strip of width $W$ that advances at the ground-track speed $v_{\text{ground}}$. For a Walker Delta constellation at altitude $h$ with half-swath angle $\eta$, the number of orbital planes $P$ multiplied by the number of satellites per plane $S$ must therefore satisfy, approximately,
>
> $$P \times S \geq \frac{2\pi R_E}{v_{\text{ground}} \times T_{\text{rev}} \times \tan(\eta)}$$
>
> where $v_{\text{ground}} \approx 7.1$ km/s (ground track velocity at 500 km) and $\eta$ is related to the instrument swath width $W$ by $\eta = W / (2 R_E)$ for small angles. (With $\tan\eta \approx \eta$ the right-hand side becomes $4\pi R_E^2/(v_{\text{ground}}\, T_{\text{rev}}\, W)$, which is the area balance itself; overlap between swaths and the poor coverage of high latitudes by inclined orbits push the real number up.)
>
> The cost does not rise in proportion to $N$, because every unit built is a little cheaper than the one before it (the learning-curve effect):
>
> $$C_{\text{total}} = C_1 \times \sum_{i=1}^{N} i^{\log_2(L)}$$
>
> where $C_1$ is the first unit cost, $N$ is the number of satellites, and $L$ is the learning-curve factor. This book uses 0.90–0.95 for small batches and about 0.85 for long production runs; a NASA Marshall guideline gives about 85 % as the overall value for aerospace work and 90–95 % where the work is largely automated or hard-tooled [9]. Chapter 16 develops the learning curve further in the context of cost estimation.

---

## 4.7 Documenting the trade decision

Every trade study must produce an **auditable decision record**. The NASA SEH's guidance on Process 17 (§6.8) calls for documentation of:

| Element | Content | Purpose |
|---------|---------|---------|
| **Decision statement** | What was decided | Clarity |
| **Alternatives considered** | All options evaluated, including rejected ones | Completeness |
| **Criteria and weights** | What mattered and how much | Transparency |
| **Scoring rationale** | Why each alternative received its score | Auditability |
| **Result and recommendation** | The selected alternative and its total score | Decision record |
| **Sensitivity analysis** | Robustness of the result | Confidence |
| **Risks of selected option** | What could go wrong with the chosen approach | Risk awareness |
| **Responsible person and date** | Who decided and when | Accountability |

> **Illustrative example.** Imagine a federal agency deciding whether to build a dedicated SAR satellite for Arctic maritime surveillance or to rely on RCM data supplemented by commercial SAR tasking. A defensible decision record would list every alternative considered (including "do nothing"), the criteria and the stakeholder panel that set the weights (say DND, Transport Canada and the Canadian Coast Guard), the scores and their rationale, the sensitivity analysis, and the fraction of the maritime-domain-awareness requirements each option meets. A later reviewer could then see why buying data, rather than building a satellite, was or was not chosen.

---

## 4.8 Concept of Operations

A **Concept of Operations (ConOps)** describes how the mission will be operated to deliver what the objectives demand: which elements exist, what phases the mission passes through, which modes the spacecraft occupies and how data flows from instrument to user. It is the bridge between the objectives of §4.3 and the requirements of Chapter 5, and it is the first document a concurrent-design team needs in order to size anything. NASA SEH Appendix S gives a complete outline; this section covers the four elements that drive early design.

### 4.8.1 Three segments of a space mission

Every space mission comprises three segments that must be designed together: the **space segment** (platform, payload and the communications that connect them to the ground), the **ground segment** (ground operations such as commanding, telemetry and orbit determination, and the payload data centre that receives, processes and archives the data), and the **user segment** (the data products, services, portals and training through which the end users obtain value). The ConOps names each segment's elements and the interfaces between them: TM/TC on S-band, payload data on X- or Ka-band, orbit metadata and processed products over terrestrial networks. The detailed decomposition of the segments, their interfaces and the block diagram of the space segment are the subject of Chapter 8 §8.1; the ground segment itself is designed in Chapter 17. At the ConOps stage it is enough to draw an architecture diagram with the segments, the external systems they depend on (GNSS, relay satellites, in-situ sensors) and every connection labelled with its data type and frequency band.

### 4.8.2 Mission phases

The operational phases of the mission, which are distinct from the development phases of Chapter 1 §1.4, are shown in Figure 4.3 and tabulated below. Each has its own activities, duration and dominant risks, and the ConOps must say what the spacecraft and ground segment do in each.

![Mission operations timeline from LEOP through commissioning, nominal and extended operations to disposal.](../assets/figures/fig_conops_timeline.png)

**Figure 4.3** — Mission operations timeline for a typical CubeSat mission: LEOP, commissioning, nominal and extended operations, and disposal, with indicative durations.

| Phase | Duration (typical CubeSat) | Activities | Key risks |
|-------|--------------------------|------------|-----------|
| **LEOP** | 1–3 days | Deployment, antenna deploy, first contact, initial health check | Deployment failure, tumbling, no contact |
| **Commissioning** | 2–4 weeks | Subsystem checkout, calibration, first light, orbit determination | Anomalies, calibration issues |
| **Nominal ops** | Months to years | Routine acquisition, downlink, orbit maintenance | Component degradation, anomalies |
| **Extended ops** | Beyond design life | Continued operations with degraded performance | Solar array degradation, propellant depletion |
| **Disposal** | Days to months | Passivation, deorbit manoeuvre or natural decay | Failure of deorbit system |

### 4.8.3 Operational modes

An **operational mode** is a defined configuration of the spacecraft: which subsystems are active, how it is pointed, how much power it draws and what data flows. Modes exist because a CubeSat cannot do everything at once (generation is limited to roughly 7–25 W for a 3U with deployable panels) and because the operators and the on-board FDIR logic need a small number of well-understood states to command and to fall back to. A safe mode with the minimum load and a Sun-pointing attitude is the anchor; the science, downlink and manoeuvre modes add load on top of it. Table 4.1 illustrates the concept with three of the modes of the 3U EO CubeSat running example; the complete mode table for the spacecraft, the transitions between modes and the FDIR rules that trigger them are given in Chapter 18.

**Table 4.1** — Illustrative operational modes for the 3U EO CubeSat running example (full table, with the nominal/standby mode at 5 W, in Chapter 18).

| Mode | Subsystems active | Pointing | Power | Data flow |
|------|-------------------|----------|-------|-----------|
| **Safe** | EPS, OBC, TTC (beacon), AOCS (coarse) | Sun-pointing | 4 W | Beacon only |
| **Imaging** | + Payload, AOCS (fine pointing) | Nadir or target | 13.5 W | Instrument → OBC storage |
| **Downlink** | + TTC (full TX power) | Ground station track | 10 W | OBC → TX → ground station |

### 4.8.4 Duty cycling

Not all modes can run simultaneously, and the orbit timeline determines what can happen when. For a typical 95-minute orbit at 500 km SSO:

- 60 min sunlight, 35 min eclipse
- ~10 min imaging per orbit (~10 % duty cycle)
- ~8 min downlink per pass (1–2 passes per day over a single ground station)
- ~42 min in the nominal/standby mode
- 35 min eclipse (battery-powered)

The orbit-average power demand is the duty-cycle-weighted sum of the mode powers, and together with the eclipse duration it sizes the solar array and the battery, so the ConOps has to state the duty cycle of every mode. The sizing equations themselves, and the worked UniSat-1 power budget, are given in Chapter 9 §9.2–§9.3.

[Source: duty-cycle averaging and the resulting array and battery sizing are worked from first principles in Chapter 9 §9.2–§9.3; ECSS-E-ST-20C Rev.2 sets the requirements for the power budget itself. Further reading: SMAD4 §21.2]

### 4.8.5 Data flow

The ConOps must trace the data from instrument to user. Figure 4.4 shows the end-to-end pipeline and the parameter that sizes each stage:

![Vertical data pipeline from instrument through on-board storage, downlink, ground reception, L0–L2 processing and archive to user delivery.](../assets/figures/fig_data_pipeline.png)

**Figure 4.4** — The end-to-end data pipeline, grouped by segment. The space segment generates, stores and downlinks the data; the ground segment receives, processes (L0 → L1 → L2) and archives it; the user segment receives the products. The key sizing parameter of each stage is written beside it, and the pipeline is sustainable only if the daily downlink capacity equals or exceeds the daily data generated.

| Stage | Key parameter | Sized by |
|-------|--------------|---------|
| Data generation | GB/day | Payload data rate $\times$ imaging duty cycle |
| On-board storage | GB | Must hold $\geq 1$ day of data ($2\times$ for margin) |
| Downlink per pass | GB/pass | Link data rate $\times$ contact time per pass |
| Processing | hours | Algorithm complexity, compute infrastructure |
| User delivery | hours | Archive API, network bandwidth |

For the system to be sustainable, the daily downlink capacity must equal or exceed the daily data generation; if it does not, data accumulates on board and storage eventually fills. The levers are the link data rate, the number of passes, the contact time per pass and the data generated (duty cycle, on-board compression, selective downlink). The data budget that quantifies this balance is developed in Chapter 11 §11.9, and on-board storage sizing in Chapter 12.

---

## 4.9 Returning to UniSat-1: why 1U rather than 2U or 3U?

The UniSat-1 team must justify the choice of a 1U form factor for their MEMS magnetometer technology demonstration. This is a classic Process 17 (Decision Analysis) exercise.

**Decision statement:** "What CubeSat form factor best supports a MEMS magnetometer technology demonstration within the university's budget and schedule constraints?"

**Alternatives** (costs illustrative, 2026, in CAD converted from euro estimates at 1.5782 CAD/EUR as described in Chapter 16; the mass limits are the conservative values that many deployers impose, whereas CDS Rev 14 allows 2, 4 and 6 kg for 1U, 2U and 3U):

| Alternative | Mass limit | Internal volume | Typical cost | Development time |
|-------------|-----------|-----------------|-------------|----------|
| 1U | 1.33 kg | ~1000 cm³ | 79–316 kCAD | 6–12 months |
| 2U | 2.66 kg | ~2000 cm³ | 158–631 kCAD | 12–18 months |
| 3U | 4.0 kg | ~3000 cm³ | 316–1 260 kCAD | 18–24 months |

**Criteria and scoring:**

| Criterion | Weight | 1U | 2U | 3U | Rationale |
|-----------|--------|-----|-----|-----|-----------|
| Cost | 0.35 | 1.0 | 0.5 | 0.2 | University budget is 237 kCAD total |
| Schedule | 0.25 | 1.0 | 0.6 | 0.3 | Must launch within 12 months |
| Payload fits | 0.20 | 0.8 | 1.0 | 1.0 | MEMS sensor is 50 g, 0.2 W; fits easily in 1U |
| Design simplicity | 0.10 | 1.0 | 0.7 | 0.5 | Smaller team, fewer subsystems |
| Data return | 0.10 | 0.5 | 0.7 | 1.0 | More volume allows better comms, but 9600 bps is sufficient for < 1 kbps payload |
| **Weighted total** | | **0.91** | **0.67** | **0.50** | |

**Result:** 1U wins decisively. The MEMS magnetometer payload (50 g, 0.2 W, < 1 kbps) has no need for the extra volume, mass, or power that 2U/3U would provide. The additional cost and schedule of a larger bus are unjustified.

**Sensitivity check:** Suppose the sponsor cares much less about cost and schedule than the team assumed, and the weights are changed to cost 0.15, schedule 0.15 and data return 0.40 (payload fit and simplicity unchanged). The totals become 0.76 (1U), 0.72 (2U) and 0.73 (3U): 1U still ranks first, but the margin shrinks from 0.24 to 0.03. Data return is therefore the *swing criterion*: the decision holds up under the weights the team actually uses, but a stakeholder who valued data volume above all else could reasonably reach a different answer, and the decision record should say so.

A simple payload does not justify a larger bus, and the constraints of the 1U form factor keep the team focused on the mission objective instead of on capability it does not need.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Problem statement | Defines WHAT is needed, not HOW to solve it; answers what, who, impact, constraints |
| Stakeholder analysis | Identify all parties with legitimate interest; capture needs, constraints, priority, influence |
| Objectives | Must be specific, measurable, and traceable to stakeholder needs via the MoE/MoP/TPM chain |
| Trade study structure | 5 elements: decision, alternatives, criteria, weights, scores; must include sensitivity analysis |
| Space vs non-space | Existing services may already meet the need; evaluate honestly before committing to build |
| Decision documentation | Every trade decision must have auditable rationale per Process 17 |
| ConOps | Three segments (space, ground, user); phases from LEOP to disposal; operational modes and their duty cycles drive the power budget (Chapter 9) |
| Data pipeline | Daily downlink capacity must equal or exceed daily data generation (Chapter 11) |

---

## Problems

1. **Rewriting a solution statement.** A sponsor's brief reads: "We want a 6U CubeSat with a hyperspectral camera at 550 km sun-synchronous orbit to look at algal blooms in the Great Lakes." Rewrite this as a problem statement that answers the four questions of §4.1.2, inventing plausible figures for impact and constraints. Then list three alternatives to a dedicated satellite that your problem statement leaves open and the brief had closed off.

2. **Stakeholder analysis.** For a 3U Earth-observation CubeSat providing weekly NDVI imagery of the Canadian prairies to a provincial agriculture ministry, identify at least six stakeholders from at least five of the categories in §4.2.2 and complete the five-attribute matrix of §4.2.3 for each. Identify one pair of stakeholders whose needs conflict and propose how the conflict might be resolved at the objective level.

3. **MoE/MoP/TPM chain.** Trace the full hierarchy of §4.3.3 (stakeholder need, MoE, mission objective, MoP, technical requirement, TPM) for (a) the crop-monitoring objective in §4.3.2 and (b) the AIS ship-detection objective. For each TPM, state the current-best-estimate quantity, its allocation and who in Table 1.4 owns it.

4. **Pairwise weighting (warm-up).** Practise the pairwise comparison method of §4.5.3 by weighting four criteria for a lunch-restaurant choice (taste, cost, healthiness, speed) using your own preferences, then score three options on a 0–1 scale and compute the weighted total. Afterwards, repeat the exercise for the five criteria of §4.9 and compare the weights you obtain with those the UniSat-1 team assigned by direct assignment.

5. **Weighted scoring and sensitivity.** Three imaging payloads are being compared for the 3U EO CubeSat: A (mass 1.2 kg, power 6 W, GSD 8 m, TRL 8, cost 189 kCAD), B (0.9 kg, 4 W, 12 m, TRL 9, 95 kCAD) and C (1.5 kg, 9 W, 5 m, TRL 6, 316 kCAD). Using the criteria mass, power, GSD, TRL and cost with weights 0.15, 0.15, 0.30, 0.20, 0.20, normalise each criterion with the equations of §4.5.5 (identify which are "higher is better"), compute the weighted score of each alternative, and rank them. Then perform a weight-perturbation sensitivity analysis of ±20 % on each weight in turn and report whether the ranking ever changes. Finally, apply a threshold criterion "TRL ≥ 7" and state how the result changes.

6. **Space or not?** A conservation authority wants to monitor the water level of 40 reservoirs across Ontario once per day with 10 cm accuracy, with a 5-year budget of $3M. Using §4.6, evaluate at least four alternative categories against this need, state which you would recommend and why, and write the decision record of §4.7 for your recommendation (including at least two risks of the selected option).

7. **Constellation sizing.** Using §4.6.4, estimate the number of satellites needed for a 1-day revisit at the equator with a 50 km swath at 500 km altitude. Then estimate the total cost of that constellation if the first unit costs \$4M and the learning-curve factor is 0.90, and compare with a factor of 0.85. How much of the total is saved by the learning curve in each case compared with $N \times C_1$?

8. **ConOps for UniSat-1.** Write a one-page ConOps outline for UniSat-1 (Chapter 1 §1.7): the three segments and their connections, the five operational phases with durations appropriate to a 6-month 1U mission, and a mode table in the format of Table 4.1 with at least three modes, estimating the power of each mode from the subsystem values given in Chapter 1 §1.7. Which modes exist for UniSat-1 that the 3U EO CubeSat also has, and which 3U modes does UniSat-1 not need?

9. **Orbit-average power from duty cycles.** Using the 95-minute orbit timeline of §4.8.4 and the mode powers of Table 4.1 (take the nominal/standby mode as 5 W and the eclipse load as 4.5 W, as in Chapter 8 Table 8.5 and Chapter 18 Table 18.1), compute the orbit-average power demand of the 3U EO CubeSat as the duty-cycle-weighted sum of the mode powers. If the imaging duty cycle is doubled to 20 %, by how much does the orbit-average demand rise? What two design parameters would the Power Engineer in Table 1.4 then have to revisit (see Chapter 9)?

10. **Data balance.** The 3U EO CubeSat imager generates 150 Mbps while imaging for 10 minutes per orbit over 15 orbits per day, and the S-band downlink delivers 2 Mbps over two 8-minute passes per day with 80 % protocol efficiency. Compute the daily data generated and the daily downlink capacity, state whether the system balances and, if it does not, rank the four levers listed in §4.8.5 by how much each would have to change to close the gap. Which lever would you pull first, and what other budgets (Chapter 8) would it affect?

---

## References

1. NASA, *Systems Engineering Handbook* (SP-2016-6105 Rev 2), 2016, Sections 4.1, 4.4, 6.8, Appendix C and Appendix S. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
2. NASA, *NPR 7123.1D — Systems Engineering Processes and Requirements*, 2023, Sections 3.2.2, 3.2.5 and 3.2.18. [https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7123_001D_](https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7123_001D_)
3. ECSS, *ECSS-E-ST-10C Rev.1 — System Engineering General Requirements*, 2017, Section 4.3 and Annex B. [https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/](https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/)
4. ECSS, *ECSS-M-ST-10C Rev.1 — Space project management: Project planning and implementation*, 2009, Section 4.4. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
5. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD* (SMAD4), Microcosm Press, 2011, Ch. 3–5 and 14 (further reading; not open access). [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
6. Saaty, T.L., "How to make a decision: The analytic hierarchy process", *European Journal of Operational Research* 48(1), 9–26, 1990 (the method was introduced in Saaty, *The Analytic Hierarchy Process*, McGraw-Hill, 1980). [https://doi.org/10.1016/0377-2217(90)90057-I](https://doi.org/10.1016/0377-2217(90)90057-I)
7. Iridium Communications, "Iridium Completes Historic Satellite Launch Campaign", news release, 11 January 2019. [https://investor.iridium.com/2019-01-11-Iridium-Completes-Historic-Satellite-Launch-Campaign](https://investor.iridium.com/2019-01-11-Iridium-Completes-Historic-Satellite-Launch-Campaign)
8. Dezfuli, H., Stamatelatos, M., Maggio, G., Everett, C., Youngblood, R. et al., *NASA Risk-Informed Decision Making Handbook* (NASA/SP-2010-576, Version 1.0), NASA, 2010. [https://ntrs.nasa.gov/citations/20100021361](https://ntrs.nasa.gov/citations/20100021361)
9. Delionback, L.M., *Guidelines for Application of Learning/Cost Improvement Curves* (NASA TM X-64968), NASA Marshall Space Flight Center, 1975, §VI. [https://ntrs.nasa.gov/citations/19760006882](https://ntrs.nasa.gov/citations/19760006882)

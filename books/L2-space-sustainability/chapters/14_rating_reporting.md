# Chapter 14 — Rating and Reporting Sustainability

A regulator asks one question of a mission: does it meet the conditions of its licence? The answer is yes or no, and a mission that clears every threshold by a hair receives the same answer as one that clears them all by a factor of ten. A rating asks a different question: how well does the mission behave, compared with what it could have done and with other missions? It gives a graded answer, it can reward practices no regulator requires, and it can be read by people who will never read a licence, such as investors, insurers, customers and the public. This chapter describes the Space Sustainability Rating, the most developed rating of its kind, works an explicitly unofficial self-assessment of EOSAT-1 against its published framework, shows how much of a score depends on the evidence behind each answer as well as on the design, compares the rating with ESA's environment index and with regulatory compliance, and ends with the sustainability report that a reviewer could audit.

## Learning objectives

After working through this chapter you will be able to:

1. Describe the modules of the Space Sustainability Rating, their weights, the formulae of its Mission Index, its verifiability factors and its tiers.
2. Perform and label an unofficial self-assessment of a mission against the published framework, stating every assumption that replaces a computation the rating body makes.
3. Explain how verifiability changes a score and what evidence raises it.
4. Compare a rating with ESA's environment health index and with compliance against regulations.
5. Write a sustainability report whose every claim a reviewer could check.

## 14.1 Why rate

Ratings exist in other fields because compliance information is binary and private while the people who make decisions need graded and public information. Energy labels on appliances and credit ratings of borrowers do this. In space the need arose from the conditions below.

**Regulations set floors.** Chapter 13 showed that the instruments of Table 13.1 define what a mission must do. They are silent on what it could do beyond that. A mission that shares its ephemeris publicly, carries a retroreflector, disposes of itself in one year rather than four and publishes its analysis has done more for the environment than one that meets the five-year rule at solar minimum by a month, and neither regulator nor licence registers the difference.

**Behaviour is more than design.** Several of the practices that matter most to other operators are operational: how quickly an operator answers a conjunction warning, whether it tells others about its manoeuvres, whether its orbit data come with a credible uncertainty. Chapter 9 called these obligations to others. A rating can ask about them; a licence generally does not.

**Different readers need different information.** An insurer pricing a constellation, a customer choosing a launch provider or a ride-share broker, and a member of the public deciding what to think of a mega-constellation all want to compare missions. A rating offers a common scale, at the price of the judgements built into its weights.

The Space Sustainability Rating (SSR) was developed by a group of authors from a space agency, universities, industry and an international forum, and its framework was published at the 8th European Conference on Space Debris in 2021 [SSR2021]. Its design rationale is described in a later journal paper, which is further reading here [SSR2025]. The rating is awarded by the organisation that operates it, on information the operator submits; anyone can read the published framework, and the method can be applied to any mission for teaching. Doing so for EOSAT-1, as this chapter does, produces an unofficial score that the rating's operator has not reviewed and that may differ from what a real rating would give.

## 14.2 The SSR framework

The framework has six modules and one cross-cutting element (Figure 14.1). Five modules contribute to the tier score with fixed weights: the Mission Index (50 %), detectability, identification and tracking (DIT, 15 %), collision avoidance capabilities (15 %), data sharing (15 %) and the application of design and operation standards (5 %). The sixth, external services, contributes only a bonus that is reported separately and does not change the tier. The cross-cutting element is data verification, which applies a factor between 0.5 and 1.0 to every answer according to the evidence behind it. The paper notes that the weights may be revised after its beta tests [SSR2021].

![Figure 14.1](figures/out/fig_l2_14_1_ssr.png)

**Figure 14.1** — The Space Sustainability Rating's modules and weights (left) and its verifiability factors (right), as published in 2021. Redrawn for this book.

*[Source: SSR2021]*

### 14.2.1 Mission Index

The Mission Index measures the mission's use of the orbital environment, in the sense of Chapter 10. Its inputs are those of an environmental index computed by simulation: the object's mass and cross-sectional area, its operational altitude and inclination, its disposal orbit (apogee and perigee), the expected probability of successful disposal and the collision risk after avoidance manoeuvres, evaluated over the whole mission lifetime with environment parameters fixed at a project milestone [SSR2021]. The simulation produces an index $I$, which the framework uses in two ways.

The **absolute score** compares the index with the environment's capacity $C$, through the normalised index $\hat{I} = I/C$:

$$S_a = 0.5 - \frac{1}{\alpha}\log_{10}\hat{I} - \frac{\hat{I}-1}{\beta}$$

with $\alpha = 10$ and $\beta = 50$. A mission whose index equals the capacity ($\hat{I} = 1$) scores 0.5; each factor of ten below capacity adds 0.1, and the linear term penalises missions above capacity increasingly hard. The framework states that only small and medium missions, below 1 000 kg, can reach the maximum.

The **relative score** compares the index with that of a reference mitigation scenario for the same mission, $I_r = I/I_{ref}$:

$$S_r = 1 - I_r^{\gamma}$$

with $\gamma = 3$. A mission that does exactly what the reference assumes scores zero; one that does better scores up to one; one that does worse scores negative.

The two combine as

$$S_i = \max\left(w_a S_a + w_r S_r,\ 0\right)$$

with $w_a = 4w_r$ and $w_a + w_r = 0.5$, so $w_a = 0.4$ and $w_r = 0.1$. The 50 % weight of the module is therefore built into $S_i$, whose maximum is 0.5.

*[Source: SSR2021, Mission Index formulae and constants]*

The form of these formulae shapes everything that follows. The absolute score depends on the logarithm of the mission's share of capacity, so for any small mission it is high and moves slowly. And the relative score carries only a fifth of the module's weight, so a design change that halves a small mission's environmental index moves the tier score by a few hundredths. Section 14.5 shows this for EOSAT-1.

### 14.2.2 Detectability, identification and tracking

The DIT module measures how easily others can find, follow and recognise the object. Its score is the equal-weight average of three parts: detectability $D$, the higher of an optical and a radar result computed by simulating sensor networks; trackability $T$, the average of three metrics of how often and how well the object can be observed; and a questionnaire $Q$ scored from 0 to 1 on features that help others identify and track the object [SSR2021]. Identification as a separate computed element was left out of the first issue. The framework's tiers for $D$ and $T$ are tables of probability of detection, orbital coverage and observation intervals, each mapped to 0, 0.25, 0.5 or 1.

An operator cannot compute $D$ and $T$ as the rating body does, because they need the rating body's sensor models. What it can do is make the object easy to track (size, reflectivity, a retroreflector) and answer the questionnaire well.

### 14.2.3 Collision avoidance capabilities

This module scores three elements: the operator's knowledge of its own orbital state, its availability to coordinate with others, and its capability to coordinate. Each has levels None, Low, Medium and High, and the levels are cumulative, worth 2, 3 and 4 points, so each element is worth at most 9 [SSR2021]. Orbital state knowledge reaches Medium below 10 km of accuracy and High below 1 km, together with regular updates and validated covariance. Availability ranges from emergency-only coordination to routine conjunction assessment with a 24-hour response. Capability ranges from no process, through being contactable and screening against catalogues, to documented procedures and automated routine assessment. A bonus is available for keeping orbital state knowledge after operations end.

The paper's text and one of its tables disagree on the points for the Low level (2 in the text, 1 in the table). This chapter uses the text's 2 and says so; a student who uses 1 will find EOSAT-1's module score falls by 0.111.

### 14.2.4 Data sharing

The data-sharing module counts what the operator shares and with whom. It lists fourteen items in three groups (coordination information, metric information on the satellite and characterisation information) and four audiences: SSA providers, other operators on request, voluntary networks, and the public. Each item has a point value for each audience; ephemerides including planned manoeuvres are worth the most (12 points to an SSA provider, 15 to a network or the public), followed by contact information for collision avoidance (10 to 12). Further items such as anomaly information and machine-to-machine access earn a bonus [SSR2021]. The point values encode the authors' judgement of what helps others most, which is a planned-manoeuvre ephemeris and a person to call.

The paper does not say whether points for several audiences add. This chapter assumes they do, so that publishing an item already shared with an SSA provider earns its public points as well, and states the assumption.

### 14.2.5 Standards and external services

The standards module credits the application of debris mitigation guidelines, the UN guidelines for long-term sustainability, a verifiable mitigation standard or law, standardised operational products such as CCSDS messages, and proximity-operations safety standards. Mandatory adoption counts towards the tier score and voluntary adoption towards the bonus, and any tailoring must be documented [SSR2021]. The paper gives no point values, so this chapter weights the applicable items equally.

The external services module, bonus only, credits features that make on-orbit servicing or active removal possible, commitments to life-extension services, and active removal as a backup to disposal. ESA's design-for-removal interface requirements are an example of what such features look like [ESAD4R2026]; their scope note makes clear that they target larger missions, and EOSAT-1 carries none.

### 14.2.6 Verifiability and tiers

Every answer is multiplied by a verifiability factor that depends on its evidence [SSR2021]:

- **0.5, assertion by the applicant**: an affirmative statement with no supporting documentation;
- **0.6, assertion with technical documentation**: mission design documents disclosed to the rating body;
- **0.8, public release of technical documentation**: documentation submitted to a government or non-profit body for public review;
- **1.0, authority**: independent technical review, or confirmation of compliance by a third-party expert.

Questionnaire modules apply the factor answer by answer; simulation modules such as the Mission Index apply one aggregated factor. The rating is reported as a tier, of which the paper gives silver, gold and platinum as examples; it does not publish the score thresholds of the tiers, and bonus scores are reported separately. A self-assessment can therefore compute a score but not a tier, and this chapter does not invent thresholds.

The verifiability factor is the most consequential design choice in the framework. It multiplies everything, including the Mission Index, so a mission whose answers are all assertions can score at most half of what the same mission scores with independent review. The rating rewards evidence as strongly as it rewards behaviour.

## 14.3 Ratings, indices and compliance compared

Three ways of judging a mission's sustainability are now in use, and they answer different questions (Table 14.1).

**Table 14.1** — Compliance, ESA's environment health index and the Space Sustainability Rating compared.

| | Regulatory compliance | ESA health index | Space Sustainability Rating |
|---|---|---|---|
| Question | Does the mission meet its licence conditions? | Is the environment as a whole on a sustainable path? | How well does this mission behave, relative to capacity and to a reference? |
| Unit of assessment | One mission (or one satellite) | The whole environment, aggregated from per-mission factors | One mission |
| Output | Pass or fail per requirement | An index, with 1 as the sustainability threshold | Weighted score and tier, plus bonus |
| Who assesses | Regulator or agency board | ESA's Space Debris Office | Rating operator, on operator's submission |
| Binding | Yes | No | No |
| What it rewards | Meeting thresholds | Nothing directly; it measures | Behaviour beyond thresholds, and evidence |
| Time horizon | Mission plus disposal (five or 25 years) | 200 years | Mission lifetime, environment fixed at a milestone |

*[Sources: Chapter 4; ESAHealthIndex2025; SSR2021]*

ESA's health index, introduced in October 2025, aggregates per-mission environmental factors over a 200-year horizon into one number for the environment, with 1 as the sustainability threshold; ESA put the level then at about 4 [ESAHealthIndex2025]. It measures the state of the commons and does not judge any one mission, and Chapter 10 explains what it can and cannot say. Its relevance to rating is that the per-mission factors it aggregates are of the same family as the SSR's Mission Index: both ask how much a mission adds to the long-term collision risk of the population, weighted by the consequences. The SSR's capacity normalisation $\hat{I}$ is in effect a mission's share of the budget whose total the health index compares with its threshold.

The differences between compliance and rating are more than of degree. A mission can comply with every regulation and rate poorly (Problem 3 constructs one), because compliance does not ask about data sharing, verifiability or behaviour beyond thresholds. A mission can also rate well and fail to comply, for example a well-documented, data-sharing mission whose natural lifetime exceeds a five-year rule its regulator has just adopted. Neither measure replaces the other. A sustainability report, Section 14.4, should give both.

The rating also differs from compliance in who decides what counts. A regulation's thresholds come out of public consultation and are owned by a State. A rating's weights come from its authors, and Problem 5 asks what values they encode. A 50 % weight on the Mission Index says that the long-term physical effect of a mission on the debris environment matters more than anything an operator does day to day; the 15 % on data sharing says that telling others what you are doing matters as much as being easy to track. These are reasonable judgements, and they are judgements.

## 14.4 Writing a sustainability report

A sustainability report is the document in which an operator gives its account of the mission's effect on the shared environment. Chapter 12 warned against claims that cannot be checked; the report is where that warning is applied. Its readers are the regulator (who will check it against the licence), the rating body (which will assign verifiability factors), other operators (who want to know how to coordinate) and the public.

A report that a reviewer can audit has five properties.

**Every claim has a number, a method and a source.** "EOSAT-1 re-enters within five years" is a claim; "EOSAT-1's 513 × 390 km disposal orbit re-enters in 1.46 years at mean solar activity and 4.17 years at solar minimum, computed with the orbit-averaged Gauss equations and the CIRA-72 exponential atmosphere scaled by 0.35 for solar minimum, script `00_baseline_check.py`" is an auditable claim.

**Assumptions are stated where they are used.** The reliability of the disposal chain, 0.92, rests on assumed unit reliabilities (X-6). A report that quotes 0.92 without saying so invites a reviewer to treat it as demonstrated, and a rating body to assign a factor of 1.0 to an assertion.

**Weaknesses are reported as plainly as strengths.** EOSAT-1's battery cannot be disconnected, its thruster's start count is not yet qualified for the disposal, it carries no retroreflector, and it cannot perform a controlled re-entry. A report that omits them will be found out by any reviewer who reads Chapter 7, and the omission costs more credibility than the weakness.

**Each claim is mapped to the instrument that asks for it.** The compliance matrix of Chapter 4 and the trace table of Chapter 15 do this, and the report can reproduce their rows.

**The evidence is available.** The analysis scripts, the configuration values and the reliability model are published with this book under CC BY 4.0, so a reviewer can rerun them. For a real mission the equivalent is to submit the documents to a public body or publish them, which is what moves an answer from 0.6 to 0.8 in the SSR.

A report structured for both regulator and rating has the following sections: mission description and the sustainability data sheet (Appendix A); compliance with each applicable instrument, by measure, with margins; behaviour beyond compliance (data sharing, collision-avoidance practice, published commitments, Chapter 13); environmental footprint and life-cycle impacts (Chapters 10 and 12); residual risks and weaknesses; evidence list with the verifiability level of each item; and a statement of changes since the last issue. It is reissued at each review and at end of life.

## 14.5 EOSAT-1's self-assessment

### 14.5.1 Worked Example 14.1: an unofficial SSR self-assessment of EOSAT-1

**Problem.** Score EOSAT-1 against the published SSR framework, module by module, in two cases: Case A, the operator registers with a screening service and shares the coordination data it needs, and asserts everything without documentation; Case B, the operator also publishes its orbit, status and characterisation data and the technical documentation behind its answers. Label the result unofficial.

**Inputs.**

- SSR2021 weights 50/15/15/15/5, Mission Index constants $\alpha = 10$, $\beta = 50$, $\gamma = 3$, $w_a = 0.4$, $w_r = 0.1$, collision-avoidance levels 2/3/4 (cumulative), data-sharing points and verifiability factors 0.5/0.6/0.8/1.0.
- EOSAT-1: flight cross-section 0.07 m² (the area behind B = 77.9 kg/m², NUMBERS.md N-1), active phase 2 years, natural lifetime 4.95 / 14.15 years, residual lifetime 1.46 / 4.17 years (Chapters 3 and 6), probability of successful disposal 0.92 (X-6), no autonomous manoeuvres, no retroreflector (X-7), GPS-derived orbit, five ground stations, a university team working fixed hours.

**Assumptions** (each replaces something the rating body computes or the paper leaves open):

1. The environmental index $I$ is proportional to the expected area-time product (Chapter 10), so $I_r$ is a ratio of area-time products. Weighting by the debris flux at each altitude would lower the index of the disposal orbit further, since flux at 390–513 km is lower than at 513 km; this assumption is therefore conservative for the relative score.
2. The reference mitigation scenario is the same mission compliant with the 25-year guideline. For EOSAT-1 that is natural decay, since 14.15 years at solar minimum is below 25.
3. The normalised absolute index is $\hat{I} = 10^{-4}$, with a range of $10^{-5}$ to $10^{-3}$. A 12 kg spacecraft is a tiny share of the capacity of a shell that holds thousands of objects; the range covers two orders of magnitude around that judgement.
4. DIT: $D = 1$ (a 0.37 m object at 513 km is routinely catalogued), $T = 0.667$ (tiers 0.5, 0.5 and 1 for coverage, arc and revisit), $Q = 0.5$ (identifiable through shared ephemerides but no retroreflector).
5. Collision avoidance: Medium in all three elements. GPS gives orbit accuracy far better than 1 km, but EOSAT-1 has no covariance validation process, which High requires; the team coordinates during set daily hours; it screens through a service and has a documented card (O1's collision-avoidance procedure), without automated routine assessment.
6. Data-sharing points for several audiences add; the three items about autonomous manoeuvres are not applicable and are removed from the total.
7. Standards: four applicable items weighted equally; the IADC guidelines and a verifiable law (the ISED licence) are mandatory and score; the UN guidelines and CCSDS products are voluntary and go to the bonus.

**Method.** Compute each module's score, multiply by its weight and the verifiability factor, and add. The script is `analysis/ch14_ssr_self_assessment.py`.

**Mission Index.** The expected area-time product with $P_d = 0.92$ at mean solar activity is

$$\mathrm{ATP} = 0.92\times0.07\,(2+1.46) + 0.08\times0.07\,(2+4.95) = 0.262\ \mathrm{m^2\,yr},$$

against 0.487 m²·yr for the reference, so $I_r = 0.538$ and $S_r = 1 - 0.538^3 = 0.844$. At solar minimum $I_r = 0.432$ and $S_r = 0.920$. With $\hat{I} = 10^{-4}$, $S_a = 0.5 + 0.4 + 0.02 = 0.920$, so $S_i = 0.4\times0.920 + 0.1\times0.844 = 0.452$ at mean activity (0.460 at solar minimum). Across the assumed range of $\hat{I}$, $S_a$ runs from 1.0 to 0.82 and $S_i$ from 0.484 to 0.412.

**DIT.** $(1 + 0.667 + 0.5)/3 = 0.722$.

**Collision avoidance.** Three elements at Medium are 5 points each, 15 of 27, a score of 0.556.

**Data sharing.** In Case A EOSAT-1 shares eight items (contact information, contact hours, ephemeris with manoeuvres, mass, manoeuvrability status and capability, operational status and launch timing) with its SSA provider and with operators on request: 82 of 222 applicable points, 0.369. In Case B it also publishes those eight items and shares its covariance with the SSA provider and on request: 145 of 222, 0.653.

**Standards.** Two of four applicable items mandatory, 0.5, with two voluntary items in the bonus.

**Result.** Table 14.2 and Figure 14.2.

**Table 14.2** — EOSAT-1's unofficial SSR self-assessment (mean solar activity). Module scores on a 0–1 scale (Mission Index divided by its 0.5 weight); totals weighted and multiplied by the verifiability factor.

| Module (weight) | Score, Case A | Score, Case B |
|---|---|---|
| Mission Index (50 %) | 0.905 | 0.905 |
| DIT (15 %) | 0.722 | 0.722 |
| Collision avoidance (15 %) | 0.556 | 0.556 |
| Data sharing (15 %) | 0.369 | 0.653 |
| Standards (5 %) | 0.5 | 0.5 |
| **Total, assertion only (factor 0.5)** | **0.362** | — |
| **Total, with documentation to the rating body (0.6)** | **0.435** | — |
| **Total, public release of documentation (0.8)** | — | **0.614** |
| **Total, independent review (1.0)** | — | **0.767** |
| Bonus | Standards: 2 voluntary items; external services: none | as Case A |

*[Source: `analysis/ch14_ssr_self_assessment.py`; SSR2021]*

![Figure 14.2](figures/out/fig_l2_14_2_eosat1_ssr.png)

**Figure 14.2** — EOSAT-1's unofficial SSR score by module contribution, for the two cases and four verifiability levels. The rating's tier thresholds are not published, so no tier is shown.

*[Source: `analysis/ch14_ssr_self_assessment.json`]*

**Sanity check.** The script recomputes the Case A total by writing the weighted sum out term by term, $0.5\,(0.5\times0.905 + 0.15\times0.722 + 0.15\times0.556 + 0.15\times0.369 + 0.05\times0.5) = 0.362$, and gets the same value as its module loop. The limiting cases of the Mission Index behave as the formulae require: with no disposal, $I_r = 1$, $S_r = 0$ and $S_i = 0.368$; with perfect disposal reliability, $I_r = 0.498$ at mean activity. The area-time products reproduce NUMBERS.md H6 (0.487 and 0.242 m²·yr). As a second route to the relative index, Chapter 10's fragmentation-weighted environmental index, which weights each year in orbit by how long fragments would stay at that altitude, gives $I_r = 0.551$ for the same mission with $P_d = 0.92$, against 0.538 from the area-time proxy; the difference changes $S_r$ by 0.012 and the Case A total by less than 0.001.

**This score is unofficial.** It uses the 2021 framework, which the rating's operator may since have revised; it replaces the rating body's capacity, detectability and tracking simulations with assumptions; and it has not been reviewed by the rating's operator. It is a teaching exercise in the method, and it may not be quoted as EOSAT-1's rating.

### 14.5.2 What the self-assessment shows

**The Mission Index hardly distinguishes designs for a small mission.** Disposing of EOSAT-1, rather than letting it decay, raises $S_i$ from 0.368 to 0.452: 0.084 on a module worth 0.5, or 0.042 on the total with a factor of 0.5. Lowering the disposal perigee to 300 km at solar minimum, which shortens the residual lifetime from 4.17 to 1.28 years, adds a further 0.006 to $S_i$; raising the disposal probability from 0.92 to 0.99 adds 0.002 (Problem 1). The absolute score, which carries four-fifths of the weight, depends on the logarithm of a share of capacity that any 12 kg spacecraft keeps tiny. The framework says as much when it notes that only missions below 1 000 kg can reach the maximum; for those missions the Mission Index is close to saturated, and the other modules decide the score.

**Data sharing is the cheapest design-independent gain.** Publishing eight items EOSAT-1 already shares with its SSA provider raises the data-sharing score from 0.369 to 0.653. The cost is a web page and a policy decision. The engineering content is in what is published: an ephemeris with planned manoeuvres and a stated uncertainty, which needs the orbit-determination product to carry a covariance.

**Collision avoidance is limited by the team.** The three elements are all at Medium for the same reason: a university team that works fixed hours and has no automated screening. Raising them needs an operations arrangement (24-hour contact, automated screening through the service) more than spacecraft hardware.

**Verifiability dominates.** Going from assertion (0.5) to public release of documentation (0.8), with the data-sharing change that goes with it, raises the total from 0.362 to 0.614, a change of 0.252. That is six times the effect of the disposal on the total, and it needs no change to the spacecraft.

### 14.5.3 Worked Example 14.2: raising verifiability

**Problem.** For each verifiability level, state what evidence EOSAT-1's operator would need, and give the score change.

**Inputs.** Table 14.2; the factors of Section 14.2.6.

**Method and result.**

- **From 0.5 to 0.6 (+0.073 on the Case A total).** Disclose the mission design documents to the rating body: the debris mitigation plan (Appendix B), the lifetime and reliability analyses, the collision-avoidance procedure, the data-sharing policy. These exist for any mission that has passed a critical design review.
- **From 0.6 to 0.8 (+0.179 with the Case B data-sharing change).** Submit the same documents to a government or non-profit body for public review. For EOSAT-1 the regulator's public record of the licence application, where it exists, or a deposit in an open repository with a public comment route, would serve; the publication of the analysis in this book under CC BY 4.0 is the kind of release the level describes, though the rating body would decide whether it qualifies.
- **From 0.8 to 1.0 (+0.153).** Obtain an independent technical review or a third-party expert's confirmation of compliance. An ESA-style debris mitigation assessment board, a national agency review, or a review by an independent university team with the competence of Chapters 3 to 9 are candidates.

**Sanity check.** The increments add up: 0.362 + 0.073 + 0.179 + 0.153 = 0.767, the Case B total at a factor of 1.0.

**Discussion.** The cheapest of these steps for a university is the one in the middle. A university publishes as a matter of course, and its students are trained to write reports that others can check. The most expensive is independent review, but a university also has the means to arrange it: a peer institution's team reviewing the debris mitigation plan as a structured exercise would give both the evidence and the teaching.

## Summary

- A rating gives a graded, public, comparative judgement where compliance gives a private pass or fail. The Space Sustainability Rating published its framework in 2021: a Mission Index (50 %), detectability, identification and tracking (15 %), collision avoidance capabilities (15 %), data sharing (15 %) and standards (5 %), with external services as a bonus and a verifiability factor of 0.5 to 1.0 on every answer.
- The Mission Index combines an absolute score, logarithmic in the mission's share of capacity, with a relative score, $1 - I_r^3$, against a reference mitigation scenario, weighted 0.4 and 0.1.
- EOSAT-1's unofficial self-assessment gives 0.362 with every answer asserted and 0.614 with public documentation and wider data sharing; with independent review it would be 0.767. No tier can be given, because tier thresholds are not published.
- For a small mission the Mission Index is close to saturated: EOSAT-1's disposal changes its total by 0.042 at a factor of 0.5, while publishing its documentation and data changes it by 0.252.
- Compliance, ESA's health index and the rating answer different questions; a mission can comply and rate poorly, or rate well and not comply. A sustainability report should give both compliance and behaviour beyond it.
- An auditable report states a number, method and source for every claim, states assumptions where they are used, reports weaknesses plainly, maps each claim to the instrument that asks for it, and makes its evidence available.

## Problems

1. **The best single change.** Using the solar-minimum case, compare the Mission Index $S_i$ of EOSAT-1 for (a) disposal probability 0.99 with the 390 km perigee and (b) disposal probability 0.92 with a 300 km perigee. Which raises it more? What Δv would the 300 km perigee need from 513 km, and why is it unavailable at the end of EOSAT-1's mission?
2. **From 0.6 to 0.8.** List the evidence that moves EOSAT-1's data-sharing answers from "assertion with technical documentation" to "public release", and say who would receive it.
3. **Compliant but poorly rated.** Construct a version of EOSAT-1 that meets every Canadian licence condition but shares only its contact information and ephemeris with its SSA provider, coordinates only in emergencies (Low in all three collision-avoidance elements) and asserts everything. Compute its total and compare it with Case A.
4. **A module for dark and quiet skies.** Design a rating module for dark and quiet skies with three to five scored items, their evidence and their verifiability. Use EOSAT-1's brightness assessment (Chapter 11) to score it.
5. **Who chose the weights?** Critique the SSR's weights. What values does a 50 % weight on the Mission Index encode? Who might weight data sharing higher, and who lower?
6. **The absolute score.** Evaluate $S_a$ for $\hat{I} = 10^{-3}$, $10^{-2}$, 1 and 10. Over what range of $\hat{I}$ does a factor of ten change $S_a$ by about 0.1, and where does the linear term take over?
7. **A lower disposal probability.** Compute $I_r$ and $S_r$ at mean solar activity if EOSAT-1's disposal probability were 0.90, the regulatory floor.
8. **A retroreflector.** If EOSAT-1 carried a laser retroreflector and its DIT questionnaire score rose from 0.5 to 1.0, what would its Case B total be at a factor of 0.8?

### Answers

1. (a) 0.462; (b) 0.466: the lower perigee raises $S_i$ more (residual lifetime 1.28 years). Δv 59.93 m/s from 513 km, about 801 arcs, against the 40 m/s reserve kept for disposal; the Δv is available within the 354.3 m/s capability, but the arcs are 342 more than the planned 459 and would come out of the starts reserved for the active phase.
2. Discussion; the debris mitigation plan, data-sharing policy and orbit products deposited with a public body or regulator for public review.
3. 0.317 (data-sharing points 22 of 222, collision avoidance 0.222), against 0.362 for Case A.
4. Discussion.
5. Discussion.
6. 0.82, 0.72, 0.50 and 0.22. A factor of ten changes $S_a$ by about 0.1 for $\hat{I} \lesssim 1$; above capacity the linear term $(\hat{I}-1)/50$ adds 0.18 between 1 and 10.
7. $I_r = 0.548$, $S_r = 0.836$.
8. DIT 0.889; total 0.634.

## References

- [ESAD4R2026] ESA Clean Space, *Design for Removal: Interface Requirements Document for LEO and GEO missions*, ESA-OPS-SC-RD-2023-001, Issue 3.1, 25 June 2026.
- [ESAHealthIndex2025] ESA, "Sounding the alarm: ESA introduces space environment 'health index'", 22 October 2025.
- [SSR2021] Letizia, F., Lemmens, S., Wood, D., Rathnasabapathy, M., Lifson, M., Steindl, R., Acuff, K., Jah, M., Potter, S., Khlystov, N., "Framework for the Space Sustainability Rating", *Proc. 8th European Conference on Space Debris*, Darmstadt, 2021.
- [SSR2025] Rathnasabapathy, M., et al., "Space sustainability rating: Designing a composite indicator to incentivize satellite operators to pursue long-term sustainability of the space environment", *Acta Astronautica* 232, 622–632, 2025 (further reading).
- Chapters 4, 9, 10 and 13 of this book; O1, *Spacecraft Mission Operations*, Chapter 19.

# Chapter 10 — Orbital Capacity and the Space Environmental Footprint

> **Recommended background.** Chapter 2 (the one-shell source–sink model and critical density), Chapter 3 (lifetime) and Chapter 9 (flux, collision probability and the burden on others). O3, *Space Situational Awareness Analysis*, develops the population models that capacity studies rest on; this chapter uses their results and teaches the metrics a designer applies to one mission.

The rules of Part II judge a mission against fixed limits: five years, 0.9, 10⁻⁴. They say nothing about how many missions the orbital environment can absorb, or how much of that absorbing power one mission uses. Capacity and footprint are the two halves of that question. Capacity is a property of the environment: the total activity that keeps it below a chosen threshold of long-term risk. Footprint is a property of a mission: its share of that total. The idea is borrowed from the climate and planetary-boundary literature, where a carbon budget is divided among emitters [Rockstrom2009, further reading], and it has the same strengths and the same traps. This chapter defines the quantities, derives the simplest footprint metrics a designer can compute by hand, explains ESA's environmental index and its health index, computes EOSAT-1's footprint for four end-of-life options, and ends with what the metrics leave out and how they can be gamed.

## Learning outcomes

After working through this chapter you will be able to:

1. Define orbital (environmental) capacity and explain how it is derived from an evolutionary model and a sustainability threshold.
2. Compute a mission's footprint with the area-time product and a simplified environmental index, and compare disposal options.
3. Interpret ESA's environmental index and its health index, including the threshold of 1 and the current level of about 4.
4. Explain how constellation size, altitude and disposal reliability scale a footprint.
5. Critique footprint metrics: what they include, what they leave out, and how they can be gamed.

---

## 10.1 From risk per mission to a limit for everyone

### 10.1.1 Capacity as a budget

Chapter 2 showed that a shell of the orbital environment has a source of objects (launches, fragmentations) and a sink (atmospheric drag, disposal), and that collisions add a term that grows with the square of the population. Above a critical density the collision term outruns the sink and the population grows without new launches. ESA's annual report shows that LEO is already on that side of the line for objects larger than 10 cm: in its long-term simulations the number of such objects keeps increasing even if all launches stop in 2025 [ESASER2026, §7.2].

Capacity turns this observation into a budget. Choose a measure of the environment's state, a horizon over which to evaluate it and a threshold that the measure must not exceed; then the capacity is the total amount of activity, measured in the same units, that keeps the environment below the threshold. Each mission's footprint is its contribution to that total. The idea is useful to a designer because it converts a global problem into a quantity that can be allocated, traded and compared, like a mass budget, and because it makes visible that the rules of Part II are not the end of the matter: a mission can meet every rule and still use a large share of the budget, because the rules were set without reference to how many missions there would be.

### 10.1.2 Thresholds and reference missions

Every capacity estimate rests on a threshold, and every threshold is a choice. ESA's reports make the choice explicit. The target environment is the one that would follow from a high-level implementation of the IADC guidelines (in particular a 90 % success rate of disposal within 25 years) with the launch traffic observed in 2014, before the growth of small satellites and large constellations. ESA describes it as a subjective but transparent baseline, an "orbital sustainability threshold", and draws the analogy with the 1.5 °C limit of the Paris Agreement [ESASER2026, §7.2]. The 2014 reference was chosen because it is the last year before the fundamental change in launch traffic, and 2005 is used as a second reference because it marks the adoption of the IADC guidelines in national practice.

The reference mission plays the same role at the scale of one satellite. The Space Sustainability Rating computes for each mission an absolute index and a relative index, the latter being the ratio of the mission's index to that of the same mission following the recommended disposal practice for its orbital region, for example the 25-year rule in LEO [SSR2021, §2.1]. A mission that disposes more strictly than the reference scores better than 1; a mission that does less scores worse. The relative index is what a designer can influence: the orbit, the area and the mass are largely fixed by the payload, but the disposal plan and its reliability are design choices.

*[Source: ESASER2026 §7.1–7.2; SSR2021 §2.1]*

## 10.2 Footprint metrics

### 10.2.1 Area-time product

The simplest footprint is the exposure of other objects to the mission, which by the kinetic argument of Chapter 2 is proportional to the cross-section of the object times the time it spends in orbit. The expected number of impacts on (or by) an object of cross-section $A$ in a flux $F$ over a time $T$ is $FAT$. If the flux were the same everywhere, the area-time product

$$\mathrm{ATP} = \int_0^{T_{life}} A(t)\,dt$$

would be proportional to the expected number of collisions the object takes part in over its whole life. It is crude: it ignores the altitude dependence of the flux, the mass of the object (which sets how much debris a collision would create) and where that debris would go. But it can be computed by hand, it rewards the two things a designer controls (area and time in orbit) and it shows the effect of disposal directly.

Two choices of area are possible for EOSAT-1, and they answer different questions. The volume's compliance numbers use the drag area behind $B$ = 77.9 kg/m², 0.07 m² (NUMBERS N-1), and with that area the ATP is the one logged as H6. For collisions, the relevant area is the collision cross-section in the actual attitude. ESA asks that the complete geometry be used, appendages included, in a random tumble after end of life [ESSBSTU007, 6.2 e]; for EOSAT-1 that is the tumbling-average area of 0.214 m² [EXTENSION X-1]. This chapter uses 0.214 m² for footprints and keeps $B$ = 77.9 kg/m² for the lifetimes, a combination that is conservative in both factors.

### 10.2.2 Worked Example 10.1: EOSAT-1's area-time product

**Inputs.** Active phase 2 yr [C, prop.yaml]; post-mission lifetime from 513 km 4.95 yr (mean activity) and 14.15 yr (solar minimum), and from the 513 × 390 km disposal orbit 1.46 and 4.17 yr (NUMBERS H1, H3); area 0.07 m² (H6) and 0.214 m² (X-1).

**Method.** ATP = $A\,(T_{active} + T_{post})$; script `analysis/ch10_footprint.py` (F1), which recomputes the lifetimes with the volume's integrator.

**Results.**

**Table 10.1** — EOSAT-1's area-time product (m²·yr).

| Case | Area 0.07 m², mean | Area 0.07 m², solar min. | Area 0.214 m², mean | Area 0.214 m², solar min. |
|---|---|---|---|---|
| No disposal (natural decay) | 0.487 | 1.130 | 1.487 | 3.455 |
| NOM-014 disposal to 390 km perigee | 0.242 | 0.432 | 0.740 | 1.320 |
| Reduction factor | 2.0 | 2.6 | 2.0 | 2.6 |

*[Source: analysis/ch10_footprint.py (F1); the 0.07 m² columns reproduce NUMBERS H6]*

**Check.** By hand, 0.07 × (2 + 4.95) = 0.4865 and 0.214 × (2 + 14.15) = 3.456, matching the script within rounding. The reduction factor is independent of the area, as it must be when the area is the same in both cases.

**Reading the result.** The disposal burn halves EOSAT-1's lifetime footprint at mean activity and divides it by 2.6 at solar minimum. Of the post-mission part alone (0.214 m²), disposal leaves 0.312 of 1.059 m²·yr at mean activity and 0.892 of 3.027 m²·yr at solar minimum, a factor of 3.4. Once the burn is made, the two operational years dominate the footprint: the active phase accounts for 0.428 m²·yr, 57.8 % of the 0.740 left at mean activity.

### 10.2.3 Probability × consequence × time: an environmental index

The area-time product measures how often the mission might be involved in a collision. It does not measure how bad that collision would be for others. ESA's environmental index adds the consequence. Its definition, given in the annual environment report, starts from the classical risk metric, risk = probability × severity [ESASER2026, §7.1]:

- the probability is that of a catastrophic collision, which depends on the flux of objects able to trigger one and on the object's cross-section; ESA takes the flux from MASTER-8 at each object's orbit;
- the severity is the effect of the resulting fragmentation on operational satellites: ESA simulates the fragment cloud with the NASA break-up model, evolves its density under drag and sums the cumulative collision probability it creates over 25 years for a representative set of target spacecraft;
- the risk is evaluated along the mission profile over 100 years, with disposal manoeuvres and their success rate included for active objects.

Summed over every object in orbit, and over the objects expected to be launched, the same metric measures the state of the whole environment and "introduces the notion of capacity" [ESASER2026, §7.1]. In 2025, 96 % of the total index was associated with inactive objects, the largest contribution coming from spent rocket bodies, with the highest concentrations around 850 km mean altitude and 70–80° inclination [ESASER2026, §7.1].

A designer cannot run ESA's index without its break-up and propagation tools, but the structure can be reproduced in a few lines. Write the expected contribution of a mission as

$$I = \int_0^{T} F\big(h(t)\big)\,A_c\,C\big(h(t)\big)\,dt$$

where $F$ is the flux of objects able to break the spacecraft up (impactors larger than 1 cm, by ESA's threshold of Chapter 9), $A_c$ the collision cross-section and $C(h)$ the consequence of a break-up at altitude $h$. The simplest defensible consequence is the time the fragments stay in orbit: a cloud released at 800 km stays for decades, one released at 400 km for weeks. Take $C(h) = \tau_f(h)/\tau_f(h_0)$, the residual lifetime of a typical fragment released at altitude $h$, normalised to its value at the mission's operating altitude $h_0$. For an orbit with eccentricity, $C$ is averaged over the altitudes the object visits, weighted by the time spent at each (the residence fractions of Chapter 2). With a constant flux the index reduces to a consequence-weighted area-time product; with $C \equiv 1$ it reduces to the ATP itself, which is the check used below.

This simplified index differs from ESA's in three respects that the reader must keep in mind. Its flux is constant with altitude, whereas the real flux of objects larger than 1 cm rises from 500 to 800 km; its consequence counts fragment lifetime but not the density of operational satellites that the fragments would meet; and it ignores the mass of the object, which sets the number of fragments. Each of these understates the difference between low and high orbits, so the altitude effects found below are lower bounds.

### 10.2.4 Worked Example 10.2: EOSAT-1's simplified index

**Inputs.** Collision area 0.214 m² [X-1]; effective flux of objects larger than 1 cm 4.15 × 10⁻⁴ m⁻² yr⁻¹ (Chapter 9, WE 9.3); fragment ballistic coefficient $B_f$ = 10 kg/m² [ASSUMPTION: a representative value for centimetre-to-decimetre fragments]; mean solar activity; horizon 200 years, as in ESA's health index [ESAHealthIndex2025]; probability of successful disposal 0.92 [EXTENSION X-6], with 0.90, 0.95 and 0.99 as sensitivities.

**Method.** `analysis/ch10_footprint.py` (F3) computes $\tau_f(h)$ on 5 km bins with the volume's lifetime integrator (capped at 200 years), integrates the orbit-averaged decay of the natural and disposal trajectories, accumulates residence-weighted consequence, and adds the active phase at $C(513\ \mathrm{km})$ = 1. The expected index with disposal probability $P_d$ is $I = P_d I_{disp} + (1-P_d) I_{nat}$, and the relative index is $I/I_{nat}$, natural decay being the reference practice for a satellite that already meets the 25-year rule at 513 km.

**Results.** A fragment released at 513 km survives 0.64 yr; at 390 km, 0.07 yr; at 800 km, 42.0 yr. The index per unit flux is 0.958 m²·yr for natural decay and 0.491 m²·yr after disposal, a ratio of 0.512. The relative index is 0.561 at $P_d$ = 0.90, 0.551 at 0.92, 0.537 at 0.95 and 0.517 at 0.99. Multiplied by the flux, the natural-decay index corresponds to 3.98 × 10⁻⁴ consequence-weighted impacts.

**Check.** With the consequence set to 1 everywhere, the script's index for natural decay equals the area-time product at 0.214 m², 1.487 m²·yr (see `analysis/NUMBERS_ch10.md`, row F3 check).

**Reading the result.** At 513 km the consequence weighting changes little. A fragment cloud released anywhere below 513 km clears within months, so weighting by fragment lifetime only discounts the lower part of the descent, and the index ratio (0.512) is close to the area-time ratio (0.498). Improving the disposal reliability from 0.90 to 0.99 lowers EOSAT-1's relative index from 0.561 to 0.517, a 7.8 % improvement. For a single small spacecraft at 513 km the footprint is dominated by the choice to dispose at all, and much less by how reliably.

*[Source: analysis/ch10_footprint.py (F3); index structure after ESASER2026 §7.1 and SSR2021 §2.1]*

### 10.2.5 The ESA health index

In October 2025 ESA added a health index to its annual report, a single number that summarises the state of the space environment and what it implies 200 years ahead [ESAHealthIndex2025]. Each object or mission contributes according to its size, its lifetime in orbit, its ability to avoid collisions, its passivation and its probability of fragmenting; the contributions of all objects are summed and compared with a reference baseline. The baseline is the environment that would result from compliance with the IADC guidelines as they stood in 2014, and a value of 1 is the proposed threshold of long-term sustainability. ESA's assessment is that the 2014 forecast was already three times riskier than desirable and that the current level is about 4 [ESAHealthIndex2025]. The report puts the same conclusion in its own terms: under the extrapolation of current behaviour the risk is predicted to be 4 times greater than the acceptable threshold [ESASER2026, §7.2].

The assumptions behind that extrapolation are worth reading, because they are the assumptions of every capacity estimate. ESA repeats the launch traffic of 2017–2025, adds models of the deployment and replenishment of each constellation, assumes an eight-year operational life for payloads outside constellations, and sets post-mission disposal success at 70 % for rocket bodies and 15 % for payloads, the latter reflecting observed behaviour since 2017; constellation members are assumed to dispose at 90 % within 25 years unless better information exists [ESASER2026, §7.2]. The index is therefore a statement about behaviour as much as about physics. It falls if operators dispose more reliably and sooner, and it rises if they do not.

ESA also suggests the uses a designer will meet: the index can be applied in mission design to minimise impact, much as life-cycle assessment is (Chapter 12); a low score becomes a design target that favours short lifetimes, reliable de-orbiting and collision avoidance; and licensing authorities and insurers could adopt it, with an "A to G" style rating for missions in the future [ESAHealthIndex2025]. ESA used the index itself to translate its Zero Debris mandate into numbers (Chapter 13).

*[Source: ESAHealthIndex2025; ESASER2026 §7]*

## 10.3 Scaling: altitude, number, reliability

### 10.3.1 Altitude

The footprint of a mission grows steeply with altitude because two effects compound: the time in orbit after the mission grows roughly exponentially with altitude (Chapter 3), and so does the time any fragments would stay. The simplified index captures both. Figure 10.1 shows it for an EOSAT-1-like mission operated at altitudes from 450 to 850 km, abandoned or disposed of to a 390 km perigee, relative to EOSAT-1's own case at 513 km with $P_d$ = 0.92.

![Figure 10.1](figures/out/fig_l2_10_1_index.png)

**Figure 10.1** — Simplified environmental index of an EOSAT-1-like mission against operating altitude, relative to EOSAT-1 at 513 km with a disposal probability of 0.92. Grey: abandoned; orange and blue: disposal to a 390 km perigee with probability 0.90 and 0.99; green dashed: certain disposal. Constant flux, consequence by fragment lifetime ($B_f$ = 10 kg/m²), 200-year horizon.

*[Source: analysis/ch10_footprint.py (F3 map)]*

The same spacecraft abandoned at 800 km has 2 065 times EOSAT-1's natural-decay index; with disposal at $P_d$ = 0.92 it has 359 times EOSAT-1's baseline index. The disposal Δv needed grows from 34.3 m/s at 513 km to 110.4 m/s at 800 km, a third of EOSAT-1's 354.3 m/s capability (H4) but about 1 480 twenty-minute arcs, nearly twice the thruster's 848 planned starts for the whole mission. A mission at 800 km cannot rely on drag at all: without disposal its footprint is two to three orders of magnitude larger than at 500 km. At high altitude the disposal probability matters far more than at low altitude, because the failed fraction stays for centuries; between $P_d$ = 0.90 and 0.99 the index at 800 km falls by a factor of 4.26. These factors are lower bounds, since the flux of objects larger than 1 cm, which this index holds constant, is itself several times higher at 800 km.

### 10.3.2 Number and reliability: Worked Example 10.3

**Inputs.** A constellation of 100 copies of EOSAT-1, all at 513 km [ASSUMPTION], and a hypothetical fleet of 1 000 for Problem 2; disposal probability 0.90, 0.92, 0.95 or 0.99; footprints of WE 10.1 and WE 10.2.

**Method.** For independent spacecraft the expected footprint of $N$ copies is $N$ times the expected footprint of one; the expected number of spacecraft that fail to dispose is $N(1-P_d)$ (`analysis/ch10_footprint.py`, F4).

**Results.**

**Table 10.2** — Expected footprint of an EOSAT-1 constellation (mean solar activity, area 0.214 m²).

| N | $P_d$ | Expected derelicts | Expected ATP (m²·yr) | Sum of relative indices |
|---|---|---|---|---|
| 100 | 0.90 | 10.0 | 81.5 | 56.1 |
| 100 | 0.92 | 8.0 | 80.0 | 55.1 |
| 100 | 0.95 | 5.0 | 77.7 | 53.7 |
| 100 | 0.99 | 1.0 | 74.7 | 51.7 |
| 1 000 | 0.90 | 100.0 | 815.0 | 561.0 |
| 1 000 | 0.99 | 10.0 | 747.0 | 517.0 |

*[Source: analysis/ch10_footprint.py (F4)]*

**Check.** Linear scaling: 100 × 0.800 m²·yr = 80.0; 100 × (1 − 0.92) = 8.

**Reading the result.** At 513 km the expected footprint is almost insensitive to reliability, because a derelict EOSAT-1 decays within five years at mean activity. What reliability changes is the number of uncontrolled objects: ten derelicts per hundred at 0.90 against one at 0.99. ESA requires 0.95 for constellations precisely because the number of failures scales with fleet size while the per-satellite probability rule does not [ESSBSTU007, 5.4.1.1]. Each derelict is passive in the dense shells below 513 km and, as Chapter 9 showed, imposes avoidance manoeuvres on others while it decays. The constellation also multiplies the expected number of 1 cm impacts on the fleet, to 0.0332 over its life with $P_d$ = 0.92.

## 10.4 Using footprints in design trades

### 10.4.1 Worked Example 10.4: four end-of-life options

The footprint gives a common currency for comparing disposal options whose other merits differ. Four options are compared for EOSAT-1 (Figure 10.2).

1. **Natural decay.** No burn; the spacecraft is passivated in its 513 km orbit.
2. **NOM-014.** Perigee lowered to 390 km with 34.32 m/s, as flown (Chapter 6).
3. **Perigee 300 km.** A deeper disposal of 59.93 m/s, 25.61 m/s more than NOM-014. The iodine thruster has the Δv (354.3 m/s capability against 65.76 m/s required, prop.yaml), but 59.93 / 0.964 / 0.0776 = 801 arcs is 342 more than NOM-014's 459, a campaign of 53 days, and the starts would have to come out of the drag make-up allocation.
4. **Drag sail.** A 2.2 m² sail of the class listed in NASA's state-of-the-art report (0.285 kg) [SSTSOA2026], deployed at end of life. Tumbling, its mean projected area is half its area, so the spacecraft's ballistic coefficient falls to 4.25 kg/m².

**Table 10.3** — EOSAT-1's footprint for four end-of-life options (collision area 0.214 m² during operations).

| Option | Δv (m/s) | Post-mission life, mean / solar min. (yr) | ATP mean / solar min. (m²·yr) | 1 cm impacts over life, mean |
|---|---|---|---|---|
| Natural decay | 0 | 4.95 / 14.15 | 1.487 / 3.455 | 6.17 × 10⁻⁴ |
| NOM-014, 390 km perigee | 34.32 | 1.46 / 4.17 | 0.740 / 1.320 | 3.07 × 10⁻⁴ |
| 300 km perigee | 59.93 | 0.45 / 1.28 | 0.524 / 0.702 | 2.17 × 10⁻⁴ |
| 2.2 m² drag sail, area counted | 0 | 0.27 / 0.77 | 0.783 / 1.442 | 3.25 × 10⁻⁴ |
| 2.2 m² drag sail, area not counted | 0 | 0.27 / 0.77 | 0.486 / 0.593 | 2.02 × 10⁻⁴ |

*[Source: analysis/ch10_footprint.py (F1)]*

![Figure 10.2](figures/out/fig_l2_10_2_footprint.png)

**Figure 10.2** — Area-time product of EOSAT-1 for four end-of-life options, mean and solar-minimum activity, with the sail's area counted as collision area. The dotted line is the contribution of the two-year active phase alone.

**Reading the result.** The drag sail clears the orbit fastest, 0.27 yr at mean activity, but its own area enters the collision footprint: while it is deployed the spacecraft presents 1.31 m² on average, 6.1 times the bare spacecraft. ESA's verification rules decide whether that area counts: they allow a deployed sail to be counted only after end of life and only if an impact on it creates debris [ESSBSTU007, 6.2 e, Note 3]. A thin membrane struck by a centimetre fragment may only be holed; its booms and deployer may well fragment. With the sail counted, its footprint (0.783 m²·yr at mean activity) is slightly larger than NOM-014's (0.740); with it not counted, it is the smallest of the four options that EOSAT-1 can afford (0.486). The 300 km perigee would beat both on footprint, but EOSAT-1 cannot pay for it without abandoning its operational margins. The footprint does not settle the trade alone: deployment reliability, attitude effects and the absence of any thrust for collision avoidance after deployment are the other criteria of Chapter 6's decision matrix.

The last column of Table 10.3 should not be compared directly with the post-mission probabilities of Chapters 2 and 9. It counts the whole life, the two operational years included, with Chapter 9's constant effective flux. Counted from end of life only, the NOM-014 row becomes 0.312 m²·yr × 4.15 × 10⁻⁴ m⁻² yr⁻¹, which is the 1.30 × 10⁻⁴ of Table 9.3. Chapter 2's catalogue-based estimate of the same post-mission quantity is about four times higher (5.30 × 10⁻⁴ at mean activity), because it follows the density through the constellation shells below 513 km and gives the intact objects there their own cross-section; §9.5.2 compares the two routes and finding L2-DR-01 records the open verdict. The ranking of the options is the same on both routes, although Chapter 2's route favours the disposal orbit more strongly because it also counts where the time is spent (§2.5).

### 10.4.2 Where footprints enter the life cycle

Footprint metrics are most useful early. At Phase 0 and A they compare orbits and disposal concepts on a common scale; ESA's handbook asks for the brightness, casualty and lifetime budgets to be set from Phase 0, and footprint belongs with them (Chapter 5). At PDR a footprint per option documents why the selected disposal concept was chosen. In operations, ESA's requirement to quantify the conjunctions and manoeuvres a mission causes for others [ESSBSTU007, 5.3.3.2 e] is a footprint by another name, and Chapter 9's estimate of the avoidance burden of EOSAT-1's descent (23.7 manoeuvres without disposal against 2.83 with it, as upper bounds at mean activity) is the operational counterpart of Table 10.3. Chapter 14 shows how the Space Sustainability Rating turns these quantities into a score.

## 10.5 Limits of the metrics

### 10.5.1 What they leave out

Every footprint metric in this chapter answers a narrower question than its name suggests.

- **Mass and fragment count.** The area-time product treats a 12 kg CubeSat and a 1 200 kg satellite of the same area alike. The number of fragments from a catastrophic collision grows with the mass involved, so the consequence of a collision is much larger for the heavy object. ESA's index includes this through its break-up model; the simplified index of §10.2.3 does not.
- **Where the operational satellites are.** A fragment cloud at 550 km threatens a few thousand constellation satellites; one at 1 200 km threatens far fewer. Fragment lifetime is only a proxy for consequence.
- **Small debris and intentional release.** None of the metrics counts the slag, paint flakes and ejecta that a spacecraft releases or causes, nor intentional releases, which Chapter 4's rules forbid.
- **Other dimensions of sustainability.** The orbital footprint says nothing about the atmosphere (Chapter 12), the night sky (Chapter 11) or the radio spectrum.
- **Changing atmosphere.** The lifetimes behind all footprints assume today's thermosphere. Rising carbon dioxide cools the upper atmosphere and lowers its density, which lengthens lifetimes and so lowers the capacity of LEO over the coming decades [Brown2021]. A footprint computed today for a mission that ends in 2050 is optimistic.

### 10.5.2 How metrics are gamed

A metric that becomes a target attracts designs that score well without doing well. Three patterns are worth recognising in a review.

**Splitting.** Under a per-object metric, one large satellite can be replaced by several small ones whose individual scores look better. The area-time product is not fooled by this when the total area is conserved, because ATP is additive; a metric normalised per object, or a rule with a per-object threshold, is. Problem 4 asks for an index that cannot be improved by splitting.

**Choosing the reference.** The relative index divides by the index of a reference mission. A mission that chooses a lenient reference, for example a 25-year rule where the applicable regime asks for five, looks better than it is. The reference must be the one the regulator applies, and it should be stated with the result.

**Choosing the area and the activity case.** EOSAT-1's own numbers show how much these matter: with the drag area of 0.07 m² instead of the collision area of 0.214 m², its footprint looks three times smaller; with mean instead of solar-minimum activity, its natural-decay footprint looks 2.3 times smaller (Table 10.1). A footprint without its area convention and activity case is not a result.

The general defence is the same as in any budget: state the method, the inputs and the reference with every number, and check by a second route. ESA's verifiability factors in the Space Sustainability Rating, which discount answers that cannot be checked [SSR2021], are a structural version of the same defence (Chapter 14).

## 10.6 EOSAT-1's footprint

Collecting the results of this chapter and of Chapter 9, EOSAT-1's environmental footprint can be stated in the form a design review or a sustainability report would use.

**Table 10.4** — EOSAT-1's orbital footprint (baseline: NOM-014 disposal, $P_d$ = 0.92, mean solar activity unless stated).

| Quantity | Value | Basis |
|---|---|---|
| Area-time product, lifetime, collision area 0.214 m² | 0.740 m²·yr (1.320 at solar minimum) | WE 10.1 |
| Expected area-time product with $P_d$ = 0.92 | 0.800 m²·yr (1.491 at solar minimum) | F2 |
| Reduction by disposal | factor 2.0 (2.6 at solar minimum) | WE 10.1 |
| Relative simplified index (natural decay = 1) | 0.551 | WE 10.2 |
| Cumulative 1 cm impact probability after EOL | 1.30 × 10⁻⁴ (3.71 × 10⁻⁴ at solar minimum) | Ch. 9, WE 9.3 |
| Time in the dense 450–500 km shells | 0.25 yr (0.73 at solar minimum) | Ch. 9, Table 9.4 |
| Avoidance manoeuvres imposed on others, upper bound | 2.83 (8.08 at solar minimum) | Ch. 9, Table 9.4 |

*[Source: analysis/ch10_footprint.py; analysis/ch09_collision.py]*

The table says something the compliance matrix of Chapter 4 does not. EOSAT-1 meets the five-year rule with 16.6 % margin at solar minimum (H3b), but the more informative fact for others is that its disposal burn halves its footprint and cuts by a factor of about eight the work it causes for the constellations below it. A university team that publishes this table alongside its licence documents gives others what they need to judge its use of a shared environment, which is the purpose of footprint metrics. No finding is raised in this chapter: the footprint analysis confirms the disposal design of Chapter 6 and adds no new requirement on the baseline.

## Summary

- Capacity is the total activity that keeps the environment below a chosen threshold over a chosen horizon; footprint is one mission's share. Both depend on a reference that is a stated choice: for ESA, IADC-compliant behaviour with 2014 traffic.
- The area-time product is the simplest footprint. For EOSAT-1 it is 0.740 m²·yr with disposal and 1.487 m²·yr without (collision area 0.214 m², mean activity); disposal divides it by 2.0 at mean activity and 2.6 at solar minimum.
- ESA's environmental index is risk = probability × severity along the mission profile; its health index puts the environment at about 4 times the sustainability threshold of 1, with 96 % of today's index carried by inactive objects.
- A simplified index weighted by fragment lifetime gives EOSAT-1 a relative index of 0.551 at $P_d$ = 0.92; at 513 km reliability changes it little, while at 800 km the same mission's index is 359 times larger even with disposal.
- For constellations, reliability sets the number of derelicts: 10 per 100 at 0.90, 1 at 0.99.
- Footprint metrics omit mass, the location of operational satellites, small debris, the atmosphere and the sky, and they can be gamed by splitting, by choosing a lenient reference or by choosing a favourable area and activity case.

## Problems

1. **Tumbling after passivation.** Compute EOSAT-1's area-time product at solar minimum if it tumbles after passivation, so that its ballistic coefficient during the post-mission decay is 25.5 kg/m² [X-1] instead of 77.9 kg/m², with collision area 0.214 m² throughout. Compare with Table 10.1. *Answer: post-mission lifetime 1.36 yr (NUMBERS S1d); ATP = 0.214 × (2 + 1.36) = 0.72 m²·yr, against 1.320 m²·yr with B = 77.9 kg/m².*

2. **Fleet reliability.** A fleet of 1 000 EOSAT-1 copies disposes with probability 0.90 or 0.99. Compute the expected number of derelicts and the expected area-time product at mean activity, and explain why the second number changes so little. *Answer: 100 and 10 derelicts; 815 and 747 m²·yr; at 513 km a derelict decays in 4.95 yr at mean activity, so the expected footprint is dominated by the active phase and the disposed descent.*

3. **Altitude.** Using Figure 10.1 and §10.3.1, explain why the same mission at 800 km has a footprint two to three orders of magnitude larger than at 513 km, and why the true difference is larger still. *Answer: abandoned, 2 065 times EOSAT-1's natural-decay index; with disposal at 0.92, 359 times its baseline; post-mission and fragment lifetimes grow roughly exponentially with altitude (fragment lifetime 0.64 yr at 513 km, 42.0 yr at 800 km), and the real flux of objects larger than 1 cm, held constant here, is higher at 800 km.*

4. **Splitting.** Design an index that cannot be improved by replacing one satellite of mass $m$ and area $A$ by $k$ satellites of mass $m/k$ and area $A/k$ each, flown in the same orbit with the same lifetime. *Answer: any index additive over objects and linear in area and mass, for example $\sum_i F A_i C T_i + \sum_i \beta m_i T_i$; the area-time product already qualifies; per-object averages and per-object thresholds do not.*

5. **Health index 4.** Explain in three sentences what "health index 4" means and what it does not mean. *Answer: qualitative; the current behaviour, extrapolated over 200 years, is predicted to produce four times the risk of the 2014 IADC-compliant reference; it is neither a probability nor a count of collisions, and it forecasts no particular year.*

6. **A cooling thermosphere.** Using Brown2021's conclusion qualitatively, state the direction of the effect on EOSAT-1's area-time product and on the capacity of LEO if the thermospheric density at 400–500 km in 2050 is lower than today's, and say which of the numbers in Table 10.4 would change. *Answer: lifetimes lengthen, so the post-mission ATP, impact probabilities and time in the dense shells all rise, and capacity falls; the active-phase contribution is unchanged.*

7. **The sail's area.** Recompute the drag-sail row of Table 10.3 at solar minimum with the sail counted and not counted, and state the condition under ESA's rules for each. *Answer: 1.442 and 0.593 m²·yr; the sail counts unless it is shown that an impact by an object larger than 1 cm does not generate debris (ESSB-ST-U-007 6.2 e, Note 3).*

8. **Relative index.** At what disposal probability would EOSAT-1's relative simplified index fall to 0.53? *Answer: from $I/I_{nat} = P_d \times 0.512 + (1-P_d)$, $P_d$ = (1 − 0.53)/(1 − 0.512) = 0.963.*

## References

Keys as in SOURCES.md: ESASER2026; ESAHealthIndex2025; SSR2021; ESSBSTU007; SSTSOA2026; Brown2021; DISCOS2026; Rockstrom2009 (further reading); Letizia2019 (further reading); DAmbrosio2023 (further reading); O3.

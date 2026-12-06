# Chapter 12 — Launch and Life-Cycle Environmental Impacts

> **Recommended background.** Chapter 8 (re-entry and demise), Chapter 10 (footprints and their limits) and D1, *Concurrent Spacecraft Design*, Chapter 3 (mission phases and the product tree). Launch vehicles and their procurement belong to V2, *Launch Interfaces and Procurement*; this chapter uses only the open data a designer needs for a screening assessment. Life-cycle assessment (LCA) has its own international standards, which are closed documents and are not used here; the method is taught from ESA's open material.

The first ten chapters of this book treated the orbit as the environment. A spacecraft also has a footprint on the ground and in the atmosphere: the energy and materials that made it, the propellant burned to put it in orbit, the electricity that runs its ground stations, and the metal oxides and nitrogen oxides it leaves in the upper atmosphere when it burns up. For most industrial products these are counted by life-cycle assessment, a method with an international standard. For space systems the method is younger. ESA has used it since the early 2010s and issued a handbook; the data for space-specific materials and processes are thin and mostly closed; and the most distinctive impacts, those of emissions directly into the stratosphere and mesosphere, are still being quantified by atmospheric scientists [Affentranger2025]. This chapter teaches the method at the depth a mission engineer needs, applies it to EOSAT-1 with open data only, and is explicit about what such a screening can and cannot claim.

## Learning outcomes

After working through this chapter you will be able to:

1. Apply the four phases of life-cycle assessment (goal and scope, inventory, impact assessment, interpretation) to a space mission following the ESA LCA handbook.
2. Choose a functional unit, system boundary and allocation rule for a rideshare small satellite and justify them.
3. Explain the atmospheric effects of launch emissions (black carbon, alumina, water) and of re-entry (metals, nitrogen oxides) and the present uncertainty.
4. Produce a screening LCA of EOSAT-1 with open data and interpret it without overstating it.
5. Identify design levers that reduce life-cycle impacts and their trade-offs with the orbital sustainability measures of earlier chapters.

---

## 12.1 Why the ground and the atmosphere matter too

The space sector is small in global emissions but growing quickly, and its emissions are unusual. An open global inventory of launches and re-entries counts 63 Gg of rocket propellant consumed in 2022, and 3 622 re-entering objects and high-altitude launch components totalling 11 869 tonnes over 2020 to 2022; the share of large constellations in the total rose from 26 % in 2020 to 33 % in 2022 [Barker2024]. Rockets are the only human source that injects pollutants directly into every layer of the atmosphere, including the stratosphere where ozone lives and where particles stay for years [Ryan2022].

The impacts per unit mass are large where they are unusual. Modelling of the 2019 launch and re-entry inventory finds that black carbon from rockets has a radiative forcing per unit mass emitted about 500 times greater than surface and aviation sources, and that nitrogen oxides from re-entry heating and chlorine from solid motors contribute about equally to the stratospheric ozone loss caused by contemporary rockets, which is small globally (0.01 %) but reaches 0.15 % in the Arctic upper stratosphere in spring after a decade of growth [Ryan2022]. Measurements show that about 10 % of the sulfuric-acid particles in the stratosphere already contain aluminium and other metals from the re-entry of satellites and rocket stages [Murphy2023].

The orbital sustainability measures of this book also have atmospheric consequences. Design for demise (Chapter 8) makes a spacecraft burn up completely, which removes the casualty risk on the ground but turns its aluminium into alumina in the upper atmosphere; a study of satellite demise in the era of large constellations identifies the resulting aluminium oxide as a potential driver of ozone depletion [Ferreira2024]. Prompt disposal (Chapter 6) shortens the time in orbit but brings the re-entry forward. A sustainability case that counted only the orbit would miss this tension.

*[Source: Barker2024 abstract and §Methods; Ryan2022 abstract; Murphy2023 significance statement; Ferreira2024 (title and scope as recorded in SOURCES.md)]*

## 12.2 Life-cycle assessment for space

### 12.2.1 Goal, scope, functional unit and boundary

An LCA proceeds in four phases: goal and scope definition, inventory analysis, impact assessment and interpretation. ESA's *Space System Life Cycle Assessment Handbook* (ESSB-HB-U-005, Issue 2, 2026) applies this structure to space projects and aligns the impact categories with the European Union's Environmental Footprint (EF) method [ESALCAHB]. The phases are iterative: interpretation regularly sends the analyst back to redefine the scope (Figure 12.1).

**Goal.** The goal states why the study is done and for whom: to compare two design options, to identify the hot spots of a mission, to support an environmental claim, or to report to an agency. The goal decides how much precision is needed and which choices are acceptable. A hot-spot screening at Phase A can live with ranges of a factor of three; a public comparative claim cannot.

**Functional unit.** Every flow in an LCA is expressed per functional unit, the quantified service the system provides. The functional unit describes what the spacecraft delivers. For an Earth-observation mission sensible choices are a mission ("two years of ocean-colour imaging from a 513 km sun-synchronous orbit"), a quantity of data ("one terabyte of calibrated level-1 products") or a service measure ("one daily global revisit for a year"). The choice matters most when missions are compared: a mission that delivers more data per kilogram looks better per terabyte and no different per mission.

**System boundary.** The boundary says which processes are inside the study. For a space mission ESA's practice covers the whole life cycle: production of materials and components, manufacture and testing, launch (including the launcher's own production and the propellant), operations (ground segment and control centre) and end of life (disposal, re-entry, ground-asset decommissioning). The boundary must be drawn before the inventory, and anything left out must be named.

**Allocation.** A rideshare satellite shares a launcher with dozens of others, and its ground stations are shared with other missions. Allocation rules divide the burdens of a shared process among its users. The usual candidates are mass, volume, number of slots and economic value; each is defensible and each gives a different answer.

### 12.2.2 Inventory

The inventory lists, per functional unit, the flows of materials and energy into the system and of emissions and wastes out of it, process by process. It is where most of the work and most of the uncertainty lie. For a terrestrial product the analyst draws on commercial inventory databases. For space hardware those databases hold few specific processes; ESA has developed its own data for space-specific materials and processes, but it is not openly available, and no open life-cycle inventory database for space hardware exists (PLAN open question 5). Each entry in a space inventory therefore needs a source and a quality label.

### 12.2.3 Impact categories and the EF method

Impact assessment converts the inventory into contributions to impact categories through characterisation factors: kilograms of carbon dioxide equivalent for climate change, of CFC-11 equivalent for ozone depletion, and so on. The EF method defines sixteen such categories and the factors for each; ESA's handbook adopts them and adds space-specific considerations [ESALCAHB; DeOliveira2026]. Two difficulties are peculiar to space. Emissions at altitude have effects that the surface-based characterisation factors do not represent: black carbon in the stratosphere warms far more than the same mass emitted at the ground, and alumina particles and nitrogen oxides deposited between 30 and 80 km have no agreed factors at all. And the categories conflict: an optimisation of a launcher for one indicator can worsen another [DeOliveira2026]. A screening study should therefore report inventory quantities (kilograms of black carbon, alumina, nitrogen oxides) alongside any characterised result, and say which effects are not yet characterised.

### 12.2.4 Interpretation, uncertainty and greenwashing

Interpretation checks completeness, sensitivity and consistency, and states conclusions within the limits of the data. It is also the phase where environmental claims are made, and the phase where they are most easily abused. A sustainability claim about a space mission is greenwashing when it is selective (it counts the orbit and not the launch), when it is not verifiable (no method or data are given), when it compares unlike functional units, or when it presents a range as a point. The systems-engineering remedy is to treat a claim like any other requirement: state it so that it can be verified, name the method, and keep the evidence.

## 12.3 Launch emissions in the atmosphere

Launch emissions depend on the propellant. The open inventory of Barker and colleagues compiles primary emission indices, the mass of each species emitted per kilogram of propellant burned before afterburning in the plume, averaged over the literature (Table 12.1) [Barker2024, Table 1].

**Table 12.1** — Rocket primary emission indices (g per kg of propellant), means of literature values.

| Propellant | H₂O | CO | CO₂ | Black carbon | NOx (fuel) | Al₂O₃ | Chlorine (Cly) |
|---|---|---|---|---|---|---|---|
| Kerosene (RP-1/LOX) | 340 | 318 | 637 | 22 | — | — | — |
| Methane (LCH₄/LOX) | 446 | 120 | 426 | 5 | — | — | — |
| Hydrogen (LH₂/LOX) | 1 058 | — | — | — | — | — | — |
| Hypergolic | 392 | 69 | 150 | 16 | 10 | — | — |
| Solid (ammonium perchlorate) | 302 | 227 | 112 | 16 | — | 328 | 217 |

*[Source: Barker2024 Table 1 and the inventory's `primary_emission_indices.csv` (Zenodo 10.5281/zenodo.13136857), CC BY 4.0]*

Afterburning in the lower atmosphere oxidises much of the carbon monoxide to carbon dioxide and part of the black carbon, and its effect weakens with altitude; the inventory applies best-fit corrections for it [Barker2024]. The primary indices therefore overstate black carbon and carbon monoxide and understate carbon dioxide for the low-altitude part of a launch. All propellants emit water vapour and nitrogen oxides formed in the hot plume; kerosene, hypergolic and solid propellants emit black carbon; solid motors emit alumina particles and chlorine, both of which deplete ozone [Ryan2022]. The radiative forcing caused by these emissions differs by propellant, black carbon from kerosene and alumina from solid motors being the most significant per unit mass [RossSheaffer2014].

## 12.4 Re-entry deposition

What re-enters is the spacecraft itself, the upper stage that delivered it (unless the stage is placed in a long-lived orbit) and, for reusable vehicles, components that return intact. During re-entry the object is heated, breaks up near 78 km (Chapter 8) and ablates. Two classes of product follow. The heated air around the object produces nitrogen oxides from atmospheric nitrogen, whatever the object is made of. The ablated material, mostly aluminium for satellites and rocket bodies, oxidises to alumina and condenses into particles that descend into the stratosphere, where they join the metal-bearing particles that Murphy and colleagues measured [Murphy2023].

The open inventory uses explicit assumptions that a designer can reuse [Barker2024]: the fraction of mass ablated is 30 % for core stages and fairings, 65 % for upper stages, 80 % for payloads outside large constellations and 100 % for constellation payloads; payloads are 40 % aluminium and rocket bodies 70 %; all ablated aluminium converts to alumina, which makes the alumina estimate an upper bound; and nitric oxide equal to 40 % of the object's mass is produced for discarded objects (17.5 % for reusable ones). Every one of these numbers is uncertain by a large factor, and the inventory's authors say so.

The tension with design for demise is direct. A part that survives re-entry is a hazard on the ground and is counted in the casualty-risk budget of Chapter 8; the same part, if redesigned to demise, becomes alumina and metal vapour in the upper atmosphere. Neither outcome is free. The present rules count only the first, because its risk is quantified and its standards exist; the second is, at the time of writing, an open research question with ESA's atmospheric impact roadmap as the response [Affentranger2025].

## 12.5 The ground segment

A mission's ground segment is a continuous consumer of energy: antennas and their drives, RF equipment, computers, the control centre and its buildings. A published life-cycle assessment of ESA's tracking terminal at New Norcia shows how such a study is built and includes a scenario on the electricity mix that powers the station [Zabeo2025]. For a shared station, the burden is allocated to a mission by its share of the station's time, which for a LEO mission is the total duration of its passes.

## 12.6 Design levers

The levers available to a mission engineer act on different phases:

- **Launch.** Ride-sharing divides a launcher's emissions among many payloads; a dedicated small launcher puts all of them on one. Lower mass and smaller volume reduce the allocated share under either allocation rule. The mission rarely chooses the launcher's propellant; where alternatives exist, black carbon and alumina-and-chlorine profiles differ sharply (Table 12.1).
- **On-board propellant.** EOSAT-1 carries 0.378 kg of iodine for an electric thruster, which is loaded before delivery, needs no loading at the launch site and goes into the safety data package as a declared hazardous material (S5 Chapter 16). Its former LMP-103S monopropellant, like other green monopropellants, avoided the handling hazards and toxicity of hydrazine. Either way the propellant mass is small against the launch, so the differences lie mainly in the production and handling categories (Problem 6).
- **Materials.** Aluminium dominates re-entry alumina. Composite structures change both the demise behaviour and the products; titanium and steel parts survive and move the burden to the ground (Chapter 8).
- **Operations.** Fewer, better-scheduled passes, shared stations, and stations powered from low-carbon grids. The ground segment is the one phase whose emissions continue for the whole mission.
- **Lifetime and disposal.** A longer mission spreads the launch and manufacturing burdens over more data; prompt disposal reduces the orbital footprint (Chapter 10). The two pull in opposite directions when an extension is considered (Chapter 15).

Each lever trades against something else, which is why the interpretation phase matters more than any single number.

## 12.7 EOSAT-1's screening LCA

### 12.7.1 Worked Example 12.1: goal, scope and functional unit

**Goal.** Identify the life-cycle hot spots of EOSAT-1 with open data only, to inform the mission's sustainability case (Chapter 15) and to show where better data would change the picture. The study is a screening: it supports no comparative public claim.

**Functional unit.** Two years of ocean-colour imaging from a 513 km sun-synchronous orbit, the mission as specified (prop.yaml's two-year active phase), delivered to the five ground stations of orbit.yaml. A data-based unit would be preferable for comparing missions, but EOSAT-1's data volume over the mission is not fixed in the configuration.

**Boundary.** Figure 12.1 shows it. Inside: launch (the launcher's propellant combustion, allocated), operations (ground stations and control centre, allocated by contact time), and end of life (re-entry of EOSAT-1 and of its allocated share of the upper stage). Named but not quantified: manufacture and test of the spacecraft and its parts, for which no open inventory exists, and the production of launcher hardware and propellants. Excluded: launch-site operations, staff travel and the end of life of ground assets.

**Allocation.** Launch by mass, as ESA's handbook allows and the volume's extension X-9 proposes [EXTENSION X-9]; per-payload allocation as the sensitivity case. Ground stations by contact time.

![Figure 12.1](figures/out/fig_l2_12_1_boundary.png)

**Figure 12.1** — The four phases of an LCA (top) and the system boundary of EOSAT-1's screening study (bottom): what is quantified, what is named but not quantified, what is allocated and what is excluded.

### 12.7.2 Worked Example 12.2: the launch share

**Inputs.**

- Reference launch: a SpaceX Transporter-class rideshare on Falcon 9 [EOSAT1_SERIES_BASELINE]. Falcon 9 stage propellant masses of 414 850 kg and 109 500 kg (524 350 kg in total), kerosene and liquid oxygen, from the inventory's rocket-attribute data [Barker2024 dataset].
- Payload mass carried on five Transporter missions, summed from the open General Catalog of Artificial Space Objects: Transporter-4 (2022-033) 1 629 kg in 38 payloads; Transporter-5 (2022-057) 1 698 kg in 51; Transporter-6 (2023-001) 2 762 kg in 104; Transporter-7 (2023-054) 2 167 kg in 48; Transporter-8 (2023-084) 3 269 kg in 72 [GCAT2026].
- EOSAT-1 at 12.378 kg wet [C, prop.yaml] plus a 6U dispenser share of 5 kg [ASSUMPTION; 0 and 10 kg as sensitivities].
- Kerosene primary emission indices of Table 12.1.

**Method.** Mass allocation: share = (12.378 + 5)/payload mass; emissions = share × propellant × emission index (`analysis/ch12_lca_screen.py`, L1). The denominator counts payloads only and leaves out other customers' dispensers, so the share is an upper estimate.

**Results.** EOSAT-1's mass share is between 0.532 % (Transporter-8) and 1.067 % (Transporter-4), which allocates 2 787 to 5 594 kg of propellant. With the primary indices this is 1 776 to 3 563 kg of CO₂, 886 to 1 779 kg of CO, 948 to 1 902 kg of water and 61.3 to 123.1 kg of black carbon. Including the dispenser sensitivity (0 to 10 kg), the share ranges from 0.379 % to 1.37 % and the propellant from 1 985 to 7 203 kg.

Per-payload allocation gives a very different answer: one-thirty-eighth to one-hundred-and-fourth of the launch, 5 042 to 13 799 kg of propellant, 1.53 to 2.61 times the mass-allocated value. A dedicated Electron launch, whose three stages burn 11 595 kg of propellant (11 350 kg of it kerosene) [Barker2024 dataset], would place 2.1 to 4.2 times the mass-allocated rideshare propellant on EOSAT-1 alone, and about 7 230 kg of CO₂ from the kerosene stages.

**Table 12.2** — EOSAT-1's launch share by Transporter mission (mass allocation, 5 kg dispenser share, primary emission indices).

| Mission | Payloads | Payload mass (kg) | EOSAT-1 share (%) | Propellant (kg) | CO₂ (kg) | Black carbon (kg) | Per-payload propellant (kg) |
|---|---|---|---|---|---|---|---|
| Transporter-4 | 38 | 1 629 | 1.067 | 5 594 | 3 563 | 123.1 | 13 799 |
| Transporter-5 | 51 | 1 698 | 1.023 | 5 366 | 3 418 | 118.1 | 10 281 |
| Transporter-6 | 104 | 2 762 | 0.629 | 3 299 | 2 102 | 72.6 | 5 042 |
| Transporter-7 | 48 | 2 167 | 0.802 | 4 205 | 2 679 | 92.5 | 10 924 |
| Transporter-8 | 72 | 3 269 | 0.532 | 2 787 | 1 776 | 61.3 | 7 283 |

*[Source: analysis/ch12_lca_screen.py (L1); Barker2024 dataset; GCAT2026]*

**Check.** By hand for Transporter-6: 17.378/2 762 = 0.6292 %; 0.6292 % × 524 350 = 3 299 kg; × 0.637 = 2 102 kg CO₂. Allocation by mass and allocation per payload differ by the ratio of EOSAT-1's mass to the mean payload mass, which is what the factor of 1.53 to 2.61 expresses.

**Reading the result.** The launch share of EOSAT-1 is a few tonnes of propellant and some 60 to 120 kg of black carbon, and its range is set less by physics than by two choices: which launch it flies on (a factor of two between Transporter missions) and how the launch is allocated (up to another factor of 2.6). A screening study must report both. Afterburning would lower the black carbon and carbon monoxide and raise the carbon dioxide for the first-stage share; the inventory's altitude-resolved factors would be needed to do better [Barker2024]. Two further burdens are not counted: the production of the reusable first stage and of the expended second stage, and the production of the propellants. Published small-satellite LCAs reviewed by Gainska and colleagues find that launcher manufacturing tends to dominate several impact categories [Gainska2026], so the uncounted part is not small.

### 12.7.3 Re-entry products

**Inputs.** EOSAT-1 re-enters at its dry mass, 12.0 kg [C, prop.yaml; the residual propellant is below 0.05 kg]; payload ablation 80 %, aluminium 40 %, nitric oxide 40 % of mass [Barker2024]. Falcon 9 second-stage dry mass 4 250 kg [Barker2024 dataset], 65 % ablated, 70 % aluminium, allocated by the same mass shares as the launch.

**Method.** Alumina = ablated mass × aluminium fraction × 101.96/(2 × 26.98) = × 1.889 (stoichiometry of Al₂O₃); nitric oxide = 0.40 × mass (`analysis/ch12_lca_screen.py`, L2).

**Results.** EOSAT-1 ablates 9.6 kg, of which 3.84 kg is aluminium, producing at most 7.26 kg of alumina and about 4.8 kg of nitric oxide; 2.4 kg survives or is not ablated, which is the population Chapter 8's casualty analysis deals with. Its share of the upper stage (22.6 to 45.3 kg) contributes 19.4 to 39.0 kg of alumina and 9.0 to 18.2 kg of nitric oxide. The upper-stage share therefore produces 2.7 to 5.4 times EOSAT-1's own re-entry alumina.

**Check.** The alumina upper bound cannot exceed 1.889 × the aluminium mass (3.84 kg → 7.26 kg), and the surviving mass (20 % of 12.0 kg) is consistent in size with the components that Chapter 8's demise screen finds to survive.

### 12.7.4 Worked Example 12.3: the ground segment

**Inputs.** The five stations of orbit.yaml with their 5° masks [C]; the orbit.yaml TLE; station power while tracking 1, 2 or 4 kW and a continuous control-centre share of 0.2, 0.5 or 1.0 kW [ASSUMPTION: low, mid and high cases for a small university mission's share]; grid intensity 0.03, 0.15 or 0.5 kg CO₂e per kWh [ASSUMPTION: a bracket from a low-carbon hydro-dominated grid to a fossil-heavy one]; two years of operations.

**Method.** `analysis/ch12_lca_screen.py` (L3) propagates the TLE with SGP4 for 48 h at 10 s steps and counts passes and visible time at each station; energy = 2 yr × (station-hours per year × station power + 8 766 h × control-centre power).

**Results.** The script counts 103 passes in 48 h, 51.5 a day, with a mean duration of 7.4 min. This reproduces the 103 passes recorded in orbit.yaml from the simulator's own `pass_gap_analysis.py`, an independent implementation, which is the check. Summed over the five stations, the spacecraft is visible for 2 312 station-hours a year; at least one station sees it 22.9 % of the time. The two-year energy is 8 131 kWh in the low case, 18 015 kWh in the mid case and 36 030 kWh in the high case, and the corresponding emissions range from 244 kg CO₂e (low energy, low-carbon grid) to 18 015 kg CO₂e (high energy, fossil-heavy grid), with 2 702 kg in the mid case.

**Reading the result.** Every station-hour is booked to EOSAT-1 here, but in practice not every pass is used, and the stations serve other missions between EOSAT-1's passes; this overstates the operations share. The range spans almost two orders of magnitude, and the two assumptions that set it are the power share and the electricity mix, the latter being the one that Zabeo and colleagues treated as a scenario for New Norcia [Zabeo2025]. For a mission whose stations are in Nunavut, the Northwest Territories, Svalbard and Antarctica, the electricity mix at each remote site, where power may come from local generation rather than a grid, is the first datum to collect.

### 12.7.5 Interpretation

Figure 12.2 and Table 12.3 assemble the screening.

![Figure 12.2](figures/out/fig_l2_12_2_screening.png)

**Figure 12.2** — EOSAT-1 screening LCA by life-cycle phase. (a) Carbon dioxide from the launch share (primary emission index, range over five Transporter launches) and carbon dioxide equivalent from the ground segment over two years (range over the power and grid brackets; the line marks the mid case); manufacture is not quantified. (b) Species deposited in the upper atmosphere: black carbon from the launch share, alumina and nitric oxide from the re-entry of EOSAT-1 and of its upper-stage share.

**Table 12.3** — EOSAT-1 screening LCA summary (ranges; mass allocation of the launch).

| Phase | Quantity | Value | Quality of data |
|---|---|---|---|
| Manufacture and test | all categories | not quantified | no open inventory |
| Launch share | propellant | 2 787–5 594 kg | open inventory, allocation-dependent |
| Launch share | CO₂ (primary) | 1 776–3 563 kg | primary emission index; afterburning not applied |
| Launch share | black carbon | 61.3–123.1 kg | primary emission index (upper bound) |
| Operations, 2 yr | energy | 8 131–36 030 kWh | assumed power shares |
| Operations, 2 yr | CO₂e | 244–18 015 kg | assumed grid bracket |
| Re-entry, EOSAT-1 | Al₂O₃ / NO | 7.26 kg / 4.8 kg | inventory assumptions, upper bound for Al₂O₃ |
| Re-entry, upper-stage share | Al₂O₃ / NO | 19.4–39.0 kg / 9.0–18.1 kg | inventory assumptions, allocation-dependent |

*[Source: analysis/ch12_lca_screen.py (L1–L3)]*

Three conclusions survive the uncertainties. First, the climate-relevant burden of EOSAT-1 is set by the launch and the ground segment in roughly comparable amounts, and the ground segment's share is the one most under the team's control: its range spans a factor of 74 between assumptions, while the launch's spans a factor of 2 for a given allocation. Second, the most distinctive impacts are the stratospheric ones: some 60 to 120 kg of black carbon injected along the ascent and 27 to 46 kg of alumina deposited at the end of life (EOSAT-1 plus its upper-stage share), quantities for which there are as yet no agreed characterisation factors. Third, the result is incomplete in a known direction: manufacture of the spacecraft and the launcher, which the literature finds important, is not counted.

A claim such as "EOSAT-1 is a low-impact mission" is not supported by this study and should not be made. A claim such as "EOSAT-1's allocated launch emissions are 1.8 to 3.6 tonnes of CO₂ and 61 to 123 kg of black carbon under mass allocation, with method and data published" is verifiable, and that is the form a sustainability case should use.

## Summary

- Life-cycle assessment has four iterative phases: goal and scope, inventory, impact assessment, interpretation. ESA's handbook applies them to space with the EU Environmental Footprint categories, but no open inventory database for space hardware exists.
- The functional unit, the boundary and the allocation rule drive the result as much as any physical datum. For EOSAT-1, per-payload allocation of the launch gives 1.53 to 2.61 times the mass-allocated share, and the choice of Transporter mission another factor of two.
- Launch emissions are set by propellant type; kerosene emits black carbon whose forcing per unit mass in the stratosphere is about 500 times that of surface sources. Re-entry deposits nitrogen oxides and alumina; design for demise trades ground casualty risk for atmospheric deposition.
- EOSAT-1's screening: launch share 2 787 to 5 594 kg of propellant, 1 776 to 3 563 kg of CO₂ and 61.3 to 123.1 kg of black carbon; ground segment 244 to 18 015 kg CO₂e over two years; re-entry 7.26 kg of alumina and 4.8 kg of nitric oxide from the spacecraft and 19.4 to 39.0 kg of alumina from its upper-stage share; manufacture not quantified.
- An environmental claim must be stated as a verifiable requirement with its method, data and ranges.

## Problems

1. **Functional unit.** Propose and defend a functional unit for an Earth-observation mission that will be compared with a larger mission delivering five times as much data from a higher orbit. *Answer: qualitative; a data-based unit (terabytes of calibrated products, or area imaged at a stated resolution) for the comparison, with the mission-based unit retained for reporting.*

2. **Mass or volume.** EOSAT-1 occupies a 6U slot in a dispenser on a rideshare that carries 2 762 kg of payloads. If the rideshare's usable payload volume were filled to the same fraction as its mass capacity, and EOSAT-1's slot took 0.25 % of that volume [ASSUMPTION], compare its volume-allocated propellant with the mass-allocated 3 299 kg. *Answer: 0.25 % × 524 350 = 1 311 kg, 0.40 of the mass-allocated value; a dense small satellite is favoured by volume allocation.*

3. **Demise and the atmosphere.** Explain why re-entry of a fully demisable spacecraft adds to atmospheric loading, and estimate the alumina from a demisable 100 kg aluminium-rich satellite with the Barker2024 assumptions for constellation payloads (100 % ablated, 40 % aluminium). *Answer: complete ablation converts the aluminium to Al₂O₃; 100 × 1.00 × 0.40 × 1.889 = 75.6 kg of alumina (upper bound) [Ferreira2024 for the context].*

4. **Uncertain data.** Rank the inventory entries of Table 12.3 by uncertainty and propose how to display it in a report. *Answer: qualitative; operations (factor 74, set by assumptions), launch allocation (factor 2.6 between rules, 2 between launches), re-entry factors (inventory assumptions), emission indices (1 % to 100 % relative standard deviation per Barker2024); show ranges in place of points, and a tornado chart of the assumptions.*

5. **Greenwashing.** Rewrite the claim "EOSAT-1 is a green satellite because it uses a clean propellant and burns up completely" as one or more verifiable requirements, and identify what in the original is misleading. *Answer: qualitative; the claim counts the 0.378 kg on-board propellant and ignores the 2.8 to 5.6 t of launch propellant allocated to the mission, and presents complete demise as a benefit while it deposits about 7.3 kg of alumina; verifiable forms state quantities, method and boundary.*

6. **Iodine, LMP-103S and hydrazine.** Discuss, without numbers you cannot source, how an LCA would compare EOSAT-1's iodine with the LMP-103S it replaced and with hydrazine: which life-cycle stages and impact categories differ, and why the comparison hardly changes the mission total. *Answer: qualitative; production, handling and toxicity categories and ground safety measures differ; the 0.378 kg on board is three to four orders of magnitude below the allocated launch propellant, so the mission total is insensitive, while worker exposure and ground handling are not.*

7. **Dedicated launch.** Compute the ratio of a dedicated Electron launch's propellant to EOSAT-1's mass-allocated share of each of the five Transporter launches, and comment. *Answer: 11 595 kg against 2 787 to 5 594 kg: 2.1 to 4.2 times; per kilogram delivered, a dedicated small launcher carries a much larger burden for a 12 kg satellite.*

8. **Ground segment levers.** With the mid-case station power (2 kW while tracking) and control-centre share (0.5 kW), compute the two-year energy, and the CO₂e at 0.03 and 0.5 kg/kWh. Which lever is larger: halving the passes used, or moving the control centre to a low-carbon grid? *Answer: 18 015 kWh; 540 and 9 008 kg CO₂e; tracking accounts for 9 248 kWh and the control centre for 8 766 kWh, so halving passes saves 4 624 kWh, while the grid choice changes the result by a factor of 16.7.*

## References

Keys as in SOURCES.md: ESALCAHB; Affentranger2025; Zabeo2025; Gainska2026; DeOliveira2026; Ryan2022; Barker2024; Murphy2023; Ferreira2024; RossSheaffer2014; GCAT2026.

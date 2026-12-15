# Chapter 13 — Responsible Space and Governance

The first twelve chapters treated sustainability as engineering: a lifetime to compute, a burn to size, a casualty area to add up, a magnitude to estimate. Each of those numbers was compared with a limit, and each limit came from somewhere. This chapter follows the limits back to their sources and forward to the people who must act on them. It shows how a State's obligations under the space treaties reach a university team as conditions in a licence, compares how Canada, the United States and ESA turn the same concern into different clocks and probabilities, describes the voluntary instruments that go further than any regulator, and asks what it means for a small mission, launched by a university that has never operated a spacecraft before, to be a responsible user of a shared environment. The law itself belongs to L1, *Space Law, Licensing and Export*; this chapter takes from it only what an engineer needs to read a requirement correctly and to know whom it binds.

## Learning objectives

After working through this chapter you will be able to:

1. Explain how treaty obligations of registration, responsibility, liability and due regard reach an engineering team through national authorisation and licence conditions.
2. Compare the Canadian, United States and ESA approaches to post-mission disposal, including when each clock starts, which missions each applies to and what probability each asks for.
3. Describe the Zero Debris Charter and the UN guidelines for long-term sustainability, and estimate what meeting the Charter's targets would demand of EOSAT-1.
4. Discuss equity, new actors and access as sustainability questions with engineering consequences.
5. Draft the end-of-life obligations timeline and the published sustainability commitments of a university mission.

## 13.1 From treaty to licence condition

### 13.1.1 What the treaties ask of States

Five United Nations treaties govern outer space activities. Two of them carry most of the weight for sustainability, and an engineer who has read four articles of the first and one article of the second can follow almost every licence condition in this book back to its origin.

The Outer Space Treaty of 1967 was opened for signature on 27 January 1967 [OST1967]. Its Article VI makes each State internationally responsible for national activities in outer space, whether a government agency or a private body carries them out, and requires that the activities of non-governmental entities be authorised and continuously supervised by the appropriate State. Article VII makes a State that launches or procures the launch of an object, and a State from whose territory or facility it is launched, internationally liable for damage the object causes to another State party on Earth, in the air or in space. Article VIII gives the State on whose registry an object is carried jurisdiction and control over it while it is in space. Article IX asks States to conduct their activities with due regard to the corresponding interests of other States, to avoid harmful contamination and adverse changes in the environment of the Earth, and to hold international consultations before an activity that could cause potentially harmful interference with the activities of others.

*[Source: OST1967 (treaty text as reproduced by NASA History, SP-4225; UNOOSA treaty page for title and dates)]*

The Registration Convention, opened for signature on 14 January 1975, adds the bookkeeping [RegConv1975]. Its Article IV asks the State of registry to give the UN Secretary-General, for each registered object, the name of the launching State, a designator or registration number, the date and territory of launch, the basic orbital parameters (nodal period, inclination, apogee and perigee) and the general function of the object. Article IV(3) asks the State to notify the Secretary-General, as fully and as promptly as possible, of objects that are no longer in Earth orbit.

None of these articles mentions debris, lifetimes or passivation. They speak to States. What they create is a chain of responsibility. Because the State answers internationally for what its nationals do in space (Article VI) and pays for the damage they cause (Article VII), it has every reason to set conditions before it authorises them. The debris rules of Chapter 4 are, in law, the conditions States have chosen to attach to that authorisation. Article IX's due regard is the closest the treaty comes to a sustainability principle, and its wording, which asks for consultation before harmful interference, is the legal ancestor of the conjunction coordination of Chapter 9.

### 13.1.2 How an obligation reaches a team

The path from an article to a burn has five links (Figure 13.1). The State holds the obligation. A national regulator turns it into a licence condition, usually by a published decision after public consultation. The operator writes the condition into the project's requirements, most often through the space debris mitigation plan of Chapter 5. The requirement is allocated to a design feature and verified by analysis, review or test. Finally, operations carry it out with a card and report that it was done.

![Figure 13.1](figures/out/fig_l2_13_1_treaty_flow.png)

**Figure 13.1** — Four of EOSAT-1's sustainability requirements traced from the treaty article behind them, through the Canadian licence condition and the project requirement, to the design feature and the operations step that discharge them. Requirement identifiers are those of the trace table in Chapter 15.

*[Sources: OST1967; RegConv1975; ISEDSMSE00926 Decisions D4, D5, D10, D11; O1 Chapter 19 Table 19.2]*

Each link is a place where the obligation can be lost or distorted. The first row of Figure 13.1 shows a faithful chain: Article VI's supervision becomes ISED's Decision D10 (de-orbit within five years of the end of operational life), which becomes a requirement that the residual lifetime be under five years at solar minimum, which became the 34.32 m/s burn to a 513 × 390 km orbit of Chapter 6, which NOM-014 flies. The last row shows a link that is easy to drop. Article IV(3) of the Registration Convention needs someone to tell the registry when EOSAT-1 has re-entered, which at solar minimum happens about four years after the operations team has disbanded. A project that writes requirements only from the licence's technical annex will miss it, because the duty falls on the State; the licence passes it to the operator as a removal notice, and only a named person in a close-out card (O1's EOL-003 Step 7) carries it to the end.

The chain has consequences for how an engineer should read any sustainability requirement.

The first is that the licence is what binds the operator. A Canadian operator cannot be in breach of the Outer Space Treaty; Canada can. What the operator can breach is a condition of its ISED licence, and the condition's exact words govern. O1 points out one place where words matter for EOSAT-1: the standard condition of licence speaks of a controlled re-entry within five years, while Decision D10 speaks of de-orbiting [O1, §19.4.1]. A spacecraft with a 0.33 N thruster cannot target its re-entry footprint. Section 13.6 returns to this as a design-review finding.

The second is that the State's obligations are broader than any one licence. Liability under Article VII does not end when the operations team switches off the beacon; it lasts as long as the object exists. The engineering response is to make the object's remaining life short and its re-entry harmless, which is what Chapters 6 and 8 did, and to keep the State informed until the end, which is what the long-tail duties of Chapter 15 do.

### 13.1.3 Where the law stops and the engineering begins

The law sets who must act and with what authority; the engineering sets what acting means in numbers. "As soon as practicable" in Decision D10 is a legal standard, and whether a given disposal plan meets it is in the end a matter for the regulator. The engineering contribution is to make the argument quantitative: what the alternatives cost in propellant, mass and risk, and what each would achieve in residual lifetime and area-time product (Chapters 6 and 10). A disposal plan that shows the regulator a trade between a 34.32 m/s burn and the 42.8 m/s that a 360 km perigee would need (prop.yaml), with the second shown not to close the propellant budget, has answered "as soon as practicable" as well as engineering can. Questions of interpretation, liability insurance, the remote-sensing licence and export control go to L1.

## 13.2 National rules compared

### 13.2.1 Canada

Canada regulates the radio side of a satellite through ISED's spectrum licence and the Earth-observation side through the Remote Sensing Space Systems Act; O1 Chapter 19 sets out both for EOSAT-1 [O1, §19.4.1]. Since April 2026 the debris conditions of the spectrum licence are those of ISED's decision SMSE-009-26 [ISEDSMSE00926]. The decisions that reach an operator like EOSAT-1's through the conditions of its licence are these; Chapter 4 lists the ones that are requirements of the application (D1, D6 to D9, D14 and D15).

- **D4 and D5** require every licensee to register with a space situational awareness service for the operational life of the satellite and to keep its orbit data and contact details current.
- **D10** requires LEO licensees to de-orbit their satellites as soon as practicable and no later than five years after the end of the satellite's operational life.
- **D11** requires applicants to demonstrate at least a 90 % probability of successful disposal for each satellite.
- **D19** applies the updated conditions to satellites launched two years after the decision's publication, that is from 1 April 2028 by the header date or 23 June 2028 by the date the page was modified (L1 §12.2.4).

*[Source: ISEDSMSE00926, Decisions D4, D5, D10, D11 and D19, read on 15 December 2026]*

ISED defines the end of operational life as the point at which a satellite has completed its mission, depleted its fuel, or suffered an unrecoverable anomaly or catastrophic failure [O1, §19.3]. The five-year clock therefore starts at an event the operator declares, which gives the end-of-life review of Chapter 15 a regulatory as well as a technical role.

These conditions may not stay in the spectrum licence. In October 2026 ISED opened a consultation on a possible Canadian Space Act (*Consultation on Legislative and Regulatory Modernization for Space Activities*, SPB-007-26), with comments due by 21 December 2026. Under its comprehensive option the requirements for debris mitigation, collision avoidance and end-of-life disposal would move from spectrum licences into the new Act, a single licence would cover a mission, and ISED would have clear authority to impose liability and insurance requirements; the existing processes continue until the new ones are set up [ISEDSPB00726]. It is a consultation paper, and no bill had been introduced on 15 December 2026. L1 Chapter 9 follows it. For the sustainability case the consequence is small: the analyses stay the same, and the licence that asks for them may change.

### 13.2.2 The United States

The Federal Communications Commission's Second Report and Order FCC 22-74, adopted on 29 September 2022, requires space stations in LEO below 2 000 km to complete post-mission disposal as soon as practicable and no more than five years after the end of the mission, and applies to satellites launched after 29 September 2024 [FCC2274]. The FCC licenses the radio of any satellite that serves the United States market or uses a US ground station, so a Canadian operator with a US downlink partner could meet the FCC rule as well as ISED's.

NASA missions follow NASA-STD-8719.14, *Process for Limiting Orbital Debris*, now in Revision C of November 2021 [NASASTD871914C]. Its requirements set is that behind NASA's Debris Assessment Software. This book cites the standard for its existence and process only; its numerical requirements were not read for this edition, and Figure 13.2 leaves it out for that reason.

### 13.2.3 Comparing the clocks

Three instruments now share a five-year number and differ in almost everything else. Table 13.1 sets them side by side, with the 25-year international guideline as the reference.

**Table 13.1** — Post-mission disposal in LEO under four instruments.

| | IADC Rev. 4 (2025) | ESA ESSB-ST-U-007 (2023) | FCC 22-74 (2022) | ISED SMSE-009-26 (2026) |
|---|---|---|---|---|
| Kind of instrument | Inter-agency guideline | Agency requirement, binding on ESA projects | Licence rule (US) | Licence condition (Canada) |
| Lifetime limit | 25 years, as short as practicable | Orbital lifetime under 5 years | 5 years | 5 years, as soon as practicable |
| Clock starts at | End of mission | End of mission (orbital lifetime after disposal) | End of mission | End of operational life (completion, fuel depleted or unrecoverable failure) |
| Probability of successful disposal | ≥ 0.90, goal 0.99 | > 0.90; > 0.95 for large constellations | Not part of the five-year rule | ≥ 0.90 per satellite |
| Statistical basis of the lifetime | Not prescribed | Probabilistic lifetime, 50th percentile for small spacecraft | Not prescribed | Not prescribed |
| Applies to | Agency members' missions, by adoption | ESA missions | Launches after 29 Sep 2024 | Launches from April or June 2028 (L1 §12.2.4) |

*[Sources: IADC2025 §5.3.2; ESSBSTU007 §5.4.1.1, §5.4.2.3; ESACubeSatSDM2025 (50th percentile for small spacecraft); FCC2274; ISEDSMSE00926 D10, D11, D19]*

The table brings out three differences that change an engineering answer.

**When the clock starts.** ISED's end of operational life can come early, when an unrecoverable failure ends the mission, and then the five years start at once. A design whose disposal depends on a working spacecraft has nothing to offer in that case; EOSAT-1, if its propulsion fails at the end of its two-year active phase, decays naturally in 4.95 years at mean solar activity and 14.15 years at solar minimum, which is 9.15 years beyond the deadline in the second case. The probability rule of D11 exists because of this case, and Chapter 6's reliability model is the evidence for it.

**What the lifetime means.** A five-year limit without a statistical basis is ambiguous for a spacecraft whose lifetime depends on solar activity. EOSAT-1's disposal orbit lives 1.46 years at mean activity and 4.17 years at solar minimum (Chapter 6). Under ESA's verification guidance a small spacecraft compares its 50th-percentile lifetime with five years [ESACubeSatSDM2025]; under ISED and the FCC the operator states its assumption and the regulator judges it. EOSAT-1's plan, inherited from O1, takes the configuration's solar-minimum case (density × 0.35) as the design case, which leaves 0.83 years (16.6 %) of margin. Chapter 3 shows that the margin is smaller than it looks: counted from EOSAT-1's own end of mission in 2028, the disposal orbit decays through the minimum of solar cycle 25, and an ensemble over cycle-26 scenarios gives a median residual lifetime of 4.60 years and a 90th percentile of 5.41 years (finding L2-DR-02). Under ESA's full-cycle median method the same orbit lasts 1.63 years (Chapter 5). Which number a regulator accepts depends on the method the operator declares, which is the point of the row.

**Who is caught.** EOSAT-1's two-line element set has an epoch of 20 August 2026. If that is taken as its launch date [EXTENSION X-13], it was launched 20 or 22 months before ISED's updated conditions apply, by the two candidate dates of D19, and after the FCC's. Under a strict reading, its Canadian licence would carry the earlier conditions and its disposal could rest on the 25-year guideline, which natural decay meets at solar minimum (14.15 years). The book plans EOSAT-1 against the five-year rule all the same, as O1 does, because the updated conditions apply to existing licences for satellites launched after the cut-off, and a mission whose re-entry falls in the 2030s would be judged by the expectations of the 2030s.

### 13.2.4 The direction of change

Figure 13.2 places the instruments of Table 13.1 on a time axis. Between 2022 and 2026 three regulators or agencies moved from 25 years to five, while the inter-agency guideline and the ISO standard, which need consensus among many members, kept 25 years and added recommendations to do better. The change is fast by the standards of space regulation: the five-year number passed from a US rule to a European agency requirement to a Canadian licence condition in under four years.

![Figure 13.2](figures/out/fig_l2_13_2_limits.png)

**Figure 13.2** — LEO post-mission disposal limits by instrument, plotted at the date each was decided (hollow markers) or applies (filled markers), with EOSAT-1's lifetime at solar minimum without and with disposal. The bar on the ISED marker joins the two candidate dates of D19, 1 April and 23 June 2028 (L1 §12.2.4). NASA-STD-8719.14C is omitted because its numerical requirements were not read for this edition.

*[Sources: `analysis/ch13_obligations.json`; IADC2025; ECSSUAS10C; ESSBSTU007; FCC2274; ISEDSMSE00926; lifetimes from `analysis/00_baseline_check.py` (H1, H3)]*

For a designer starting a mission in 2026 the lesson of the figure is practical. A spacecraft should be designed against the rules expected when it re-enters, which may be stricter than those in force at its system requirements review. EOSAT-1's natural lifetime of 14.15 years at solar minimum met every rule in force in 2021 and meets none of the five-year rules now.

## 13.3 Agencies as rule-makers: ESA's policy and board

An agency writes rules for its own missions, and because those missions are designed and built by industry, the agency's rules become industry practice. ESA's case shows how this works.

The ESA Space Debris Mitigation Policy of November 2023 sets the objective of zero debris generation for ESA missions by 2030 and creates a Space Debris Mitigation Assessment Board that reviews each mission's compliance, handles waivers and must be consulted on mission extensions [ESAIPOL2023]. The requirements document that implements it, ESSB-ST-U-007, sets the numbers EOSAT-1 has been compared with throughout this book: an orbital lifetime under five years after disposal, a probability of successful disposal above 0.9 (0.95 for large constellations), a casualty risk below 10⁻⁴ (10⁻⁶ per spacecraft for constellations), a collision probability per conjunction below 10⁻⁴ for manoeuvrable spacecraft, passivation probabilities of 0.90 and 0.95, trackability and orbit accuracy requirements, and a dark and quiet skies brightness assessment [ESSBSTU007]. ESA's announcement of the approach in December 2023 described the move from 25 years to five as part of reaching zero debris [ESAZeroDebris2023]. The compliance verification guidelines say how each requirement is shown to be met, including the probabilistic orbital lifetime and the casualty risk analysis that Chapters 5 and 8 applied [ESSBHBU002].

The first eighteen months of the policy produced a review of how it worked in practice [Letizia2025SDC9]. Two of its lessons bear directly on a mission like EOSAT-1. Small missions found the policy's requirements hardest to meet, mainly because many of them lack propulsion and depend on natural decay, which a five-year limit excludes above about 450 km for a spacecraft like EOSAT-1 at solar minimum (452.8 km with B = 77.9 kg/m², from `analysis/ch13_obligations.py`). And demonstrating the probability of successful disposal was a recurring difficulty, because it needs reliability data for units that small missions rarely have. EOSAT-1 meets the first point with its propulsion; on the second, its 0.92 rests on assumed unit reliabilities (extension X-6), which an ESA board would ask to see justified.

An agency's policy matters beyond its own missions for two further reasons. ESA's documents are open, detailed and recent, so they serve as the reference that national regulators and other operators compare themselves with; ISED's 2026 decision and ESA's 2023 requirements share their five-year limit and their 0.9 probability. And the board's practice of reviewing mission extensions gives an extension the status of a design change, which Chapter 15 shows for EOSAT-1.

## 13.4 Voluntary instruments

### 13.4.1 The Zero Debris Charter

The Zero Debris Charter is a non-legally binding document that states its support for existing international and national law, which remain the only binding rules [ZDCText]. ESA reports that it was written by 40 space actors, with about 200 comments received during a two-month consultation in 2023, and that ESA neither owns nor wrote it [ZDCText]. Twelve countries signed it in May 2024 [ZeroDebrisCharter2024]; ESA's page on the Charter listed more than 200 companies, research centres and international organisations and more than 20 countries as signatories when it was checked for this edition.

The Charter has three guiding principles: avoid releasing debris and minimise accidental debris generation; anticipate and reduce harm from debris, including to people, infrastructure, the Earth's environment at re-entry, and dark and quiet skies; and keep improving knowledge of debris at all sizes. Its 2030 targets are quantitative [ZDCText]:

- the probability of generating debris through collisions and break-ups should stay below 1 in 1 000 per object over its whole orbital lifetime;
- objects should be cleared from LEO and GEO after the end of the mission with a probability of success of at least 99 %, by external means if needed;
- the casualty risk from re-entry should be significantly lower than 1 in 10 000, aiming for zero;
- information on objects of 5 cm or smaller in LEO and 20 cm or smaller in GEO should be improved for collision avoidance.

The targets are stricter than any regulator's on the probability of disposal (99 % against 90 %) and on casualty risk (significantly below 10⁻⁴ against 10⁻⁴), and they add a lifetime fragmentation target that no regulation in Table 13.1 contains. Measured against them, EOSAT-1 meets the casualty target comfortably (Chapter 8) and falls well short on disposal reliability. The fragmentation target is harder to judge. Chapters 4 and 10 estimate the expected number of impacts by objects larger than 1 cm over EOSAT-1's remaining life after disposal at between 3.1 × 10⁻⁴ (Chapter 10, mean activity) and 1.5 × 10⁻³ (Chapter 4, solar minimum), depending on the flux and area assumed; since not every such impact fragments a spacecraft, these are upper bounds on the probability the Charter asks about, and the target is met or nearly met.

The size of that shortfall is worth computing, because it shows what a voluntary target asks of a small mission. Chapter 6 models EOSAT-1's disposal chain as six elements in series (propulsion 0.960, the attitude hold during the arcs 0.980, power 0.990, the cold-redundant computer 0.995, commanding 0.995, and the absence of a disabling impact 0.998, all assumed values for the end of a two-year mission), with a product of 0.92 (extension X-6). To reach 0.99 with the same architecture, the unreliability of every element must fall by a factor of 8.2, which takes the propulsion module from 0.960 to 0.9951 and the attitude hold from 0.980 to 0.9976. No change of supplier achieves that for a mostly single-string CubeSat. A parallel route does better. If a passive device that needs none of the four elements, such as a drag sail deployed by its own timer, backs up the propulsive chain, the combined probability is $1-(1-0.92)(1-p_s)$, and 0.99 needs $p_s \ge 0.875$. The device must also meet the lifetime limit on its own from 513 km, which is the sizing problem of Chapter 6. A university mission that wants to sign the Charter in earnest is therefore choosing between a much more reliable bus and a second, independent disposal path.

*[Source: `analysis/ch13_obligations.py` (zero_debris block), using the unit reliabilities of Chapter 6, WE 6.5; extension X-6; ZDCText]*

### 13.4.2 The UN guidelines for long-term sustainability in practice

The Committee on the Peaceful Uses of Outer Space adopted its *Guidelines for the Long-term Sustainability of Outer Space Activities* in June 2019 [UNLTS2019]. They define long-term sustainability as the ability to keep conducting space activities indefinitely, in a way that realises equitable access to the benefits of space for peaceful purposes, meeting the needs of present generations while preserving the space environment for future ones. The definition is the starting point of Chapter 1, and its two halves, continued use and equitable access, recur in this chapter.

The guidelines are addressed to States and international organisations, and most of them concern national policy, regulation, international cooperation and research. A smaller group concerns the safety of space operations and translates directly into operator practice: keeping contact information current and sharing information on space objects and orbital events, improving the accuracy of orbit data, conducting conjunction assessment in all orbital phases, managing the risks of uncontrolled re-entry, and designing and operating small satellites with the same care as large ones. They are voluntary, and their effect comes through States that write them into national rules. ISED's Decisions D4 and D5, which require SSA registration and current orbit data, are an example of a guideline becoming a licence condition.

For an operator the practical test of the guidelines is simple. For each one that addresses operations, could the operator show what it does? EOSAT-1 can: it registers with a screening service, shares its GPS-derived orbit, has a collision-avoidance card and a Δv allocation for it, analyses its re-entry risk, and plans its disposal with a stated probability. The guidelines add nothing to EOSAT-1's design that the regulations of Chapter 4 did not already demand; their contribution is to make the same practices expected of every operator, including those under States whose regulations are less detailed than Canada's.

## 13.5 Equity, new actors and access

The UN definition asks for equitable access, and the rules of this book are written mostly by agencies and regulators of States that have been in space for decades. A new spacefaring State, or a first-time university operator, can reasonably ask whether those rules protect the environment or protect the incumbents. The question has engineering content, because a rule's cost falls differently on different missions.

**Who uses the capacity.** Chapter 10 showed that an orbital shell has a finite capacity for objects at an acceptable collision risk, and that a mission's use of it scales with its cross-section, its altitude and the years it spends in orbit. The early users of LEO left a large share of the present population behind, much of it in the unstable region that Kessler and Anz-Meador identified between about 600 and 1 000 km [KesslerAnzMeador2001]. A rule adopted now constrains new missions while doing little about objects already in orbit. The ethical case for the rule rests on what it prevents: an environment in which the shells new actors most need, the cheap low ones, become crowded or unusable. The fairness concern remains, and remediation of old debris, which the Charter's external-means clause points to, is where it is most often answered.

**What the rules cost a small mission.** EOSAT-1's disposal takes 34.32 m/s, flown as 35.60 m/s in 459 arcs over a month, 10.0 % of its 354.3 m/s capability, and 38 to 98 g of iodine (Chapter 6). Its thruster is 1.2 kg with its iodine, about 0.82 kg dry by estimate (prop.yaml), 6.8 % of the dry mass, in a volume that could otherwise hold payload; the former monopropellant module was 1.15 kg dry, 9.6 %. The scarcer cost is the thruster's life: the disposal alone needs 459 of its starts. A large spacecraft pays the same physics but a smaller share of its budget. NASA's review of small-satellite compliance found that small satellites usually meet the guidelines and that post-mission lifetime is their most frequent violation [Johnson2011]; a five-year rule makes that violation the norm above about 500 km for a spacecraft without propulsion. One response is the rule's own flexibility, since a spacecraft with EOSAT-1's ballistic coefficient below about 450 km meets five years by natural decay even at solar minimum, and another is capacity building, so that new actors can buy the propulsion, the analysis and the screening services they need.

**Who gets to decide.** The instruments of Table 13.1 were written in consultation processes open to anyone, but participation takes time and expertise that new actors and universities often lack. Regulatory capacity building, open documentation of the kind ESA publishes, free screening services such as TraCSS [TraCSSFAQ], and open textbooks and tools that let a first-time team do the analyses of this book are practical contributions to equitable access. So is designing a rule around the outcome it measures and leaving the means open. A five-year residual lifetime can be met with propulsion, a drag sail, a tether or a low orbit; a rule that named one technology would favour whoever supplies it.

**The sky as a shared view.** Equity also concerns people who never operate a spacecraft. The brightness and radio emissions of satellites affect astronomers and anyone who looks at the night sky (Chapter 11). Communities whose cultural and knowledge traditions are tied to the night sky are among those affected; treating that relationship properly needs sources written by those communities and is left to a later edition of this book.

## 13.6 Responsibility for a university mission

### 13.6.1 Who is responsible, and for how long

A university that operates a satellite holds its licences and is the operator in the sense of the rules above. It carries the operator's obligations for as long as they last, and for EOSAT-1 they last well beyond the mission. The two-year active phase ends in August 2028; at solar minimum the spacecraft re-enters in October 2032, more than four years after the last emission. Over that period the students who built the spacecraft will have graduated, the faculty member who led it may have moved on, and the ground station agreements will have lapsed. The obligations that remain (yearly decay reviews, the removal notice to ISED, the date for the national registry) need a named owner in an office that persists, such as the faculty's research office, and a written handover. O1's EOL-003 names the owner as its last step.

A university mission also carries obligations that a company's does not, because it teaches. Its documents are read by students who will design the next missions, so the quality of its sustainability case sets an example. And because universities publish, a university mission can make its sustainability documentation public at little cost, which is exactly the evidence that raises a rating's verifiability factor (Chapter 14).

### 13.6.2 Worked Example 13.1: EOSAT-1's Canadian obligations at end of life

**Problem.** Draw up the dated timeline of EOSAT-1's end-of-life obligations under its Canadian licences, assuming it falls under the updated ISED conditions.

**Inputs.**

- Launch date: taken as the TLE epoch, 20 August 2026 [EXTENSION X-13; orbit.yaml `t0_epoch`].
- End of operational life: end of the two-year active phase (prop.yaml Δv budget).
- Disposal campaign of about 31 days (about 460 NOM-014 arcs over 30.1 days and a GPS orbit check) and two days of passivation and transmitter shutdown (EOL-001, EOL-002) [ASSUMPTION].
- Obligations: ISED six-month notice before decommissioning, final report within 60 days of decommissioning, de-orbit within five years (D10), removal notice; Registration Convention Art. IV(3); O1 Table 19.2.
- Residual lifetime of the 513 × 390 km orbit: 1.46 years (mean), 4.17 years (solar minimum) (Chapter 6); natural lifetime 4.95 and 14.15 years (Chapter 3).

**Method.** Add the durations to the dates and compare the predicted re-entry with the five-year deadline. The script is `analysis/ch13_obligations.py`.

**Result.** Table 13.2.

**Table 13.2** — EOSAT-1's end-of-life obligations timeline under the updated ISED conditions (launch taken as 20 August 2026).

| Date | Event or obligation | Source | Card |
|---|---|---|---|
| 2028-02-18 | Notice to ISED of planned decommissioning and de-orbit (at least six months before) | ISED conditions of licence §19.3 | EOL-001 precondition |
| 2028-08-19 | End of operational life; five-year clock starts | ISEDSMSE00926 D10 | End-of-life review |
| 2028-09-19 | Disposal campaign complete: perigee 390 km after about 460 arcs, propulsion safed | Chapter 6; NOM-014 | NOM-014 |
| 2028-09-21 | Decommissioning: passivation and last emission; 60-day clock starts | O1 §19.6–19.7 | EOL-001, EOL-002 |
| 2028-11-20 | Final debris-mitigation report to ISED due | ISED conditions of licence §19.3 | EOL-003 Step 4 |
| 2030-02-03 | Predicted re-entry, mean solar activity | Chapter 6 | EOL-003 Step 7 |
| 2032-10-20 | Predicted re-entry, solar minimum | Chapter 6 | EOL-003 Step 7 |
| 2033-08-19 | Five-year deadline | ISEDSMSE00926 D10 | — |
| After re-entry | Removal notice to ISED; date to the national registry for the UN register | ISED licence §15; RegConv1975 Art. IV(3) | EOL-003 Step 7 |

*[Source: `analysis/ch13_obligations.py`; O1 Table 19.2]*

At solar minimum, re-entry falls 303 days (0.83 years) before the deadline. Without the disposal burns, re-entry would fall on 1 August 2033 at mean activity, 18 days inside the deadline, and on 12 October 2042 at solar minimum, more than nine years after it.

The dates use the configuration's × 0.35 solar-minimum case. Chapter 3's schedule-conditional ensemble, which follows the real solar cycle from August 2028, would move the median re-entry to 26 March 2033 and the 90th percentile to 16 January 2034, 150 days beyond the deadline (finding L2-DR-02); the timeline should be recomputed with whichever method the debris mitigation plan declares.

**Sanity check.** The margin to the deadline must equal five years minus the residual lifetime at solar minimum, because both are measured from the same end of operational life: 5 − 4.17 = 0.83 years, which the script also computes from the two dates (303 days). The predicted re-entry dates are the end of operational life plus 1.46 and 4.17 years, with 365.25 days per year.

**Discussion.** The first obligation of end of life falls six months before it, in February 2028, so the end-of-life review cannot be a last-minute meeting; it must be planned in the operations schedule from launch. The period of highest regulatory activity is short (two and a half months, from the end of operational life to the final report), and the period of residual obligation is long (up to four years and two months from decommissioning to re-entry at solar minimum). And the timeline depends on the end of operational life, which the operator declares. If EOSAT-1 flies for its three-year design life instead of the two-year active phase (series baseline; eps.yaml), every date after the notice moves by a year, and Chapter 15 shows that the third year cannot be flown without spending the disposal reserve.

### 13.6.3 Design-review finding: controlled re-entry or de-orbit

**Finding L2-DR-13.** ISED's standard condition of licence for LEO satellites requires a controlled re-entry as soon as practicable and within five years, while Decision D10, which the condition implements, requires the satellite to be de-orbited within five years [O1, §19.4.1; ISEDSMSE00926]. EOSAT-1 cannot perform a controlled re-entry. Its single 0.80 mN iodine thruster can lower the perigee to 390 km in about 460 arcs, from which drag brings it down at an unpredictable place years later. A targeted re-entry over an ocean would need a final burn that drops the perigee to about 50 km. From the disposal orbit that burn is 99.0 m/s by vis-viva, on top of the 34.32 m/s already spent; from the operational orbit in one step it would be 133.4 m/s (Chapter 6). The iodine thruster's 354.3 m/s capability could pay for 99.0 m/s, but only as about 1 320 arcs over three months, and a burn that lasts months cannot place an impact point.

**Analysis.** If the condition is read literally, EOSAT-1 does not comply, whatever its residual lifetime. If D10's wording governs, it complies with 0.83 years of margin at solar minimum. Chapter 8 shows that EOSAT-1's casualty risk is far below 10⁻⁴, which is the usual reason to require controlled re-entry.

**Options.** (a) Ask ISED, in the licence application, to confirm that an uncontrolled re-entry within five years satisfies the condition for a spacecraft whose casualty risk is below 10⁻⁴, and record the answer in the debris mitigation plan; (b) record the discrepancy as a known non-compliance with a waiver request; (c) redesign for controlled re-entry, which is not feasible for a 6U with this propulsion. Option (a) is the normal route and is recommended. Owner: L1, with the operator.

*[Source: O1 §19.4.1; ISEDSMSE00926 D10; `analysis/ch13_obligations.py` (controlled_reentry block; vis-viva, with a linearised check of 93.8 m/s)]*

### 13.6.4 Worked Example 13.2: EOSAT-1's published sustainability commitments

**Problem.** Write the one-page statement of sustainability commitments that EOSAT-1's operator would publish at launch, using only results established in Chapters 4 to 12, each with its evidence.

**Inputs.** The compliance matrix of Chapter 4, the debris mitigation plan of Chapter 5 and Appendix B, and the analyses of Chapters 6 to 12.

**Method.** One commitment per measure, each stated as something an outsider could check, with the number, the method and the evidence that will be published. Avoid claims that cannot be verified, such as "environmentally friendly" (Chapter 12). Say what the mission does not do as plainly as what it does.

**Result.** The statement below.

> **EOSAT-1: sustainability commitments (published at launch)**
>
> EOSAT-1 is a 6U Earth-observation CubeSat in a 513 km, 97.39° Sun-synchronous orbit, operated by a university. We commit to the following, and will publish the evidence named against each.
>
> 1. **Disposal.** At the end of the mission we will lower the perigee to 390 km with 34.32 m/s of retrograde burns, so that EOSAT-1 re-enters within 1.46 years at mean solar activity and 4.17 years in our solar-minimum case, inside the five-year limit of ISED Decision D10; we also publish the 90th-percentile lifetime over the solar-cycle scenarios we analysed and will update it at the end-of-life review. We reserve at least 40 m/s, 170 hours of thruster firing and 500 thruster starts for this from mid-mission and will not extend the mission into that reserve. *Evidence: lifetime analysis with its method and solar-activity cases; propellant telemetry at the end-of-life review.*
> 2. **Disposal reliability.** We estimate the probability of successful disposal at 0.92 at the end of a two-year mission. The unit reliabilities behind this are assumptions that we will replace with test and heritage data. *Evidence: reliability model and its inputs.*
> 3. **Passivation.** We will switch off and inhibit the propulsion, leaving its iodine solid, disable on-board autonomy, stop the wheels and open the battery charge path. One residue cannot be removed: a connected battery that discharges through the remaining loads. The propulsion holds no pressurant. *Evidence: passivation analysis and the final debris-mitigation report.*
> 4. **Re-entry.** EOSAT-1 is expected to demise almost entirely; the casualty risk of the parts that may survive is far below 1 in 10 000. *Evidence: demise screening (Chapter 8).*
> 5. **Collision avoidance and data sharing.** We are registered with a conjunction screening service, share GPS-derived orbits, keep contact details current, and hold 0.6 m/s for collision-avoidance manoeuvres. *Evidence: registration record; collision-avoidance procedure.*
> 6. **Sky and spectrum.** Over a year of passes from six observatories EOSAT-1's median brightness is 11.51 visual magnitude, and 7.44 at the brightest night-time geometry overhead, fainter than ESA's target of 7.0; a brightest-case screen that ignores night-time geometry gives 6.78. We will publish our transmitters' unwanted-emission data when we have them, and we will cease all emissions by command at the end of the mission, with both transmitters powering up off after any reset. *Evidence: brightness assessment (Chapter 11); emission test data; end-of-emissions record.*
> 7. **Footprint.** Disposal reduces EOSAT-1's area-time product from 0.487 to 0.242 m²·yr at mean activity and from 1.130 to 0.432 m²·yr at solar minimum. *Evidence: footprint analysis (Chapter 10).*
> 8. **Reporting.** We will report the disposal to ISED within 60 days of decommissioning, inform our screening service and the national registry, and name an owner who will follow EOSAT-1 until re-entry and send the removal notice.
>
> What we do not do: EOSAT-1 has no laser retroreflector, no design-for-removal interface, and cannot perform a controlled re-entry.

**Sanity check.** Every number in the statement appears in a chapter's number log: 34.32 m/s, 1.46 and 4.17 years, 40 m/s and the area-time products (NUMBERS.md H2, H3, H4, H6); 0.92 (X-6, Chapter 6); 170 hours and 500 starts (prop.yaml); 0.6 m/s (prop.yaml CAM allocation); 11.51, 7.44 and 6.78 Vmag (Chapter 11). Each commitment names evidence that exists or will exist at the end-of-life review. The statement is about 450 words, short enough for one page.

**Discussion.** The statement is deliberately modest. It promises what EOSAT-1's design can deliver and names its weaknesses, which a reader of Chapter 14 will recognise as the content that a rating's verifiability factor rewards. A statement of commitments also fixes the mission's behaviour in public, which is the mechanism by which voluntary instruments work: an operator who has published that it will not extend into its disposal reserve has made the end-of-life decision of Chapter 15 harder to reverse without public notice.

## Summary

- The Outer Space Treaty makes States responsible (Article VI) and liable (Article VII) for their nationals' space activities, gives jurisdiction to the State of registry (Article VIII) and asks for due regard to others (Article IX); the Registration Convention asks for registration data and notice of re-entry (Article IV). Operators are bound through national authorisation and licence conditions, whose exact words govern.
- Canada (ISED SMSE-009-26), the United States (FCC 22-74) and ESA (ESSB-ST-U-007) now share a five-year post-mission limit in LEO but differ in when the clock starts, whom the rule applies to, whether a disposal probability is required and how the lifetime is defined statistically. The IADC guidelines and ISO 24113 keep 25 years.
- EOSAT-1, launched (by assumption) on 20 August 2026, falls after the FCC's applicability date and 20 or 22 months before ISED's; it is planned against the five-year rule, which it meets with 0.83 years of margin in the configuration's solar-minimum case and with less, or not at all at the 90th percentile, when the real solar cycle after 2028 is followed (Chapter 3).
- ESA's policy creates a board that reviews compliance, waivers and mission extensions; its first eighteen months showed small missions and disposal-probability demonstration to be the main difficulties.
- The Zero Debris Charter is voluntary and stricter than any regulation. Its 99 % disposal target would require each unit of EOSAT-1's six-unit disposal chain to be 8.2 times less likely to fail, or a passive backup with a reliability of at least 0.875.
- Equity enters through who used the capacity first, what compliance costs a small mission (51.3 % of EOSAT-1's Δv capability) and who takes part in writing the rules.
- A university mission must plan its obligations from six months before the end of operational life to re-entry, up to four years later, and should publish verifiable commitments. EOSAT-1's inability to perform a controlled re-entry against the wording of ISED's licence condition is recorded as finding L2-DR-13.

## Problems

1. **A third year.** EOSAT-1 flies its three-year design life instead of the two-year active phase, with the same disposal. Give the date of the ISED notice, the end of operational life, the five-year deadline and the solar-minimum re-entry date.
2. **Tracing a registration duty.** Trace Article IV(3) of the Registration Convention to a specific EOSAT-1 operations step, naming each link of Figure 13.1 and who holds it.
3. **Registry data.** The Registration Convention asks for the nodal period, inclination, apogee and perigee. Give EOSAT-1's period in its operational orbit from the TLE mean motion of 15.24 rev/day, and the Keplerian period of its 513 × 390 km disposal orbit (altitudes above the 6 378.137 km equatorial radius, μ = 398 600.4418 km³/s²). Why does the circular Keplerian period at 513 km (94.88 min) differ from the TLE value?
4. **Two clocks.** Compare the FCC and ISED five-year rules: when each clock starts, which satellites each applies to, and whether each requires a disposal probability. For a satellite whose propulsion fails unrecoverably one year before the planned end of its mission, when does each clock start?
5. **Failed disposal.** If EOSAT-1's propulsion fails at the end of its operational life, by how many years does natural decay overrun the five-year deadline at solar minimum? At mean solar activity?
6. **The Charter's 99 %.** Using the six unit reliabilities of Chapter 6 (product 0.92), (a) by what common factor must every unit's unreliability fall for the chain to reach 0.99, and what does the propulsion module then need? (b) A drag sail with its own timer backs up the chain; what reliability must it have for the combination to reach 0.99?
7. **Binding the Charter.** Argue for or against writing the Zero Debris Charter's 99 % disposal target into a national licence condition for all LEO satellites. Use EOSAT-1's numbers from Problem 6 in your argument.
8. **A new spacefaring State.** A government launching its first satellite asks why it should accept a five-year limit that early actors, who left most of today's debris, never had to meet. Write a reply of about 300 words that takes the question seriously and uses at least two numbers from this book.
9. **SSA registration paragraph.** Draft the paragraph of EOSAT-1's debris mitigation plan that responds to ISED Decisions D4 and D5.
10. **The long tail.** How many years separate EOSAT-1's decommissioning (21 September 2028) from its predicted re-entry at solar minimum? If the owner reviews the decay prediction each August, how many reviews are made before re-entry?

### Answers

1. Notice 2029-02-18; end of operational life 2029-08-20; deadline 2034-08-20; solar-minimum re-entry 2033-10-21 (if the disposal orbit and its lifetime are unchanged).
2. Treaty duty of the State (Art. IV(3)) → ISED removal notice and registry office request → operator close-out requirement → named owner and yearly decay review → EOL-003 Step 7.
3. 94.49 min from the TLE; 93.62 min for the disposal orbit. The TLE mean motion refers to SGP4's mean elements and a mean altitude that differs from 513 km above the equatorial radius (S5 explains the conventions).
4. FCC: end of mission, launches after 29 September 2024, no probability in the five-year rule; ISED: end of operational life (including unrecoverable failure), launches from 1 April or 23 June 2028 (L1 §12.2.4), ≥ 0.90. In the failure case ISED's clock starts at the failure; the FCC clock starts when the mission ends, which the failure also brings about.
5. 9.15 years at solar minimum; at mean activity natural decay (4.95 years) meets the deadline by 0.05 years.
6. (a) A factor of 8.2; propulsion 0.9951 (from 0.960); (b) 0.875.
7. Discussion.
8. Discussion.
9. Discussion; should name the service, the data shared (GPS ephemerides, manoeuvre plans), the contact point and its hours, and the update interval.
10. 4.08 years; reviews in September 2029, 2030, 2031 and 2032, four in all.

## References

- [ESACubeSatSDM2025] ESA Space Debris Mitigation team, *Space Debris Mitigation for CubeSats and Smallsats*, ESA-TECQI-HO-2025-003724, 11 December 2025.
- [ESAIPOL2023] ESA, *ESA Space Debris Mitigation Policy*, ESA/ADMIN/IPOL(2023)1, 3 November 2023.
- [ESAZeroDebris2023] ESA, "ESA leads the way towards a Zero Debris future", 14 December 2023.
- [ESSBHBU002] ESA, *ESA Space Debris Mitigation Compliance Verification Guidelines*, ESSB-HB-U-002, Issue 3 Rev. 0, 27 June 2025.
- [ESSBSTU007] ESA, *ESA Space Debris Mitigation Requirements*, ESSB-ST-U-007, Issue 1 Rev. 0, 30 October 2023.
- [FCC2274] Federal Communications Commission, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, Second Report and Order, FCC 22-74, 29 September 2022.
- [IADC2025] Inter-Agency Space Debris Coordination Committee, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025.
- [ISEDSMSE00926] Innovation, Science and Economic Development Canada, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
- [ISEDSPB00726] Innovation, Science and Economic Development Canada, *Consultation on Legislative and Regulatory Modernization for Space Activities*, SPB-007-26, October 2026.
- [Johnson2011] Johnson, N. L., "Space Debris Mitigation Guidelines", Symposium on Small Satellite Programmes for Sustainable Development, Graz, 2011, NTRS 20110014989.
- [KesslerAnzMeador2001] Kessler, D. J., Anz-Meador, P. D., "Critical Number of Spacecraft in Low Earth Orbit", *Proc. 3rd European Conference on Space Debris*, ESA SP-473, 2001.
- [Letizia2025SDC9] Letizia, F., et al., "Lessons Learnt from the First 18 Months of ESA's New Space Debris Mitigation Policy", *Proc. 9th European Conference on Space Debris*, Bonn, 2025.
- [NASASTD871914C] NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14 Revision C, 5 November 2021.
- [OST1967] *Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space, including the Moon and Other Celestial Bodies*, opened for signature 27 January 1967; text as reproduced in NASA History SP-4225.
- [RegConv1975] United Nations, *Convention on Registration of Objects Launched into Outer Space*, opened for signature 14 January 1975.
- [TraCSSFAQ] US Office of Space Commerce, "TraCSS Frequently Asked Questions".
- [UNLTS2019] Committee on the Peaceful Uses of Outer Space, *Guidelines for the Long-term Sustainability of Outer Space Activities*, A/74/20, Annex II, 2019.
- [ZDCText] *Zero Debris Charter: Towards a Safe and Sustainable Space Environment*, ESA-hosted text, and ESA, "The Zero Debris Charter", 1 November 2023.
- [ZeroDebrisCharter2024] ESA, "Twelve countries sign the Zero Debris Charter", 22 May 2024.
- [O1] Newland, F., *Spacecraft Mission Operations*, Chapter 19.

# Chapter 4 — Mitigation Guidelines, Standards and National Rules

> **Recommended background.** Chapters 1 to 3 of this volume; O1, *Spacecraft Mission Operations*, Chapter 19 §19.4 (the end-of-life obligations of a Canadian licensee, read at operations level). The IADC guidelines [IADC2025] are sixteen pages long and free; read sections 3 to 5 alongside this chapter. ESA's requirements standard [ESSBSTU007] is longer but its clause 5 is the most complete statement of current practice.

A spacecraft team does not choose its sustainability requirements; it inherits them from a set of documents written by different bodies at different times for different purposes. Some are voluntary guidelines that bind only through national law, some are standards that bind only when a contract calls them up, some are internal requirements of an agency, and some are conditions attached to a licence. They overlap, they use different numbers for the same measure, and they change: the post-mission lifetime limit for LEO fell from 25 years to five in the instruments of three major regulators between 2022 and 2026.

This chapter reads the instruments as an engineer must read them: measure by measure, with the number each one sets and the way it reaches a project. It explains how a guideline becomes a requirement, takes the measures one by one, describes the protected regions and the GEO re-orbit formula, explains what ESA's Zero Debris approach changed, and ends by building EOSAT-1's compliance matrix against six instruments. The matrix exposes a third design-review finding about the mission's Δv budget.

## Learning objectives

By the end of this chapter, you will be able to:

1. State the core measures common to the IADC and UN guidelines and the numerical thresholds of each current instrument: IADC Rev. 4, ISO 24113 through ECSS-U-AS-10C, ESA's ESSB-ST-U-007, NASA-STD-8719.14C, FCC 22-74 and ISED SMSE-009-26.
2. Distinguish guideline, standard, agency requirement and licence condition, and explain how each becomes binding on a project.
3. Build a compliance matrix for a mission against several instruments and identify the governing (most demanding) requirement for each measure.
4. Explain ESA's Zero Debris approach and what it changes relative to the 25-year practice.

---

## 4.1 From guidelines to requirements

### 4.1.1 The IADC and the UN guidelines

The Inter-Agency Space Debris Coordination Committee (IADC) is a forum of thirteen space agencies, including the Canadian Space Agency, ESA, NASA and the UK Space Agency, set up to exchange research on debris and to identify mitigation options. Its *Space Debris Mitigation Guidelines*, document IADC-02-01, were first issued on 15 October 2002 and revised in 2007, 2020, 2021 and, most recently, on 16 January 2025 (Revision 4) [IADC2025]. Revision 2 added the 90 % disposal success rate; Revision 3 added target values for GEO disposal, break-up causes, operational phases and re-entry risk; Revision 4 added a section on large constellations, cumulative re-entry risk, in-orbit commissioning and trackability of small objects, and encouraged a high disposal success rate in LEO.

The guidelines rest on three principles that the IADC says are common to all national standards: prevent explosive and collisional break-ups, remove spacecraft and orbital stages that have ended their missions from the useful, densely populated regions, and limit the objects released during normal operations [IADC2025, Introduction]. They recommend that every project establish a debris mitigation plan with a compliance matrix against the guidelines [IADC2025, 4].

The IADC guidelines informed the *Space Debris Mitigation Guidelines* of COPUOS, which the UN General Assembly endorsed in resolution 62/217 of 22 December 2007 and which were published as ST/SPACE/49 in 2010 [UNSDMG2010; IADC2025, 6]. The UN document has seven guidelines: limit debris released during normal operations; minimise break-ups during operational phases; limit the probability of accidental collision in orbit; avoid intentional destruction and other harmful activities; minimise post-mission break-ups resulting from stored energy; limit the long-term presence of spacecraft and orbital stages in the LEO region after the end of their mission; and limit their long-term interference with the GEO region. The UN text is qualitative. For numbers it points the reader to the IADC guidelines and to national practice.

*[Source: IADC2025, Foreword, Revision History, Introduction, sections 4 and 6; UNSDMG2010]*

### 4.1.2 ISO 24113 and its ECSS adoption

ISO 24113, *Space systems — Space debris mitigation requirements*, turns the consensus into requirement text with "shall" statements that a contract can call up. Its fourth edition was published in May 2023 and is under revision [ISO24113, further reading]. ISO standards are sold, so this book does not quote it. European projects reach it through the ECSS adoption notice ECSS-U-AS-10C Rev. 2 of 9 February 2024, which adopts ISO 24113 with European modifications and is free after registration at ecss.nl [ECSSUAS10C]. ESA's own requirements call up specific clauses of the adoption notice: for example, the requirements on preventing break-ups during normal operations are those of clauses 7.2.2.1 to 7.2.2.4 of ECSS-U-AS-10C Rev. 2 [ESSBSTU007, 5.3.2.1]. O1 Chapter 19 summarises the standard's three operational demands: passivate every store of energy that could cause a break-up, leave the protected regions with a stated probability of success, and execute and report against the plan made at design time. Its LEO limit is the 25 years of the international guidelines, and its notes point to the benefit of much shorter residual lifetimes.

### 4.1.3 Agency requirements: ESA and NASA

**ESA.** ESA's *Space Debris Mitigation Policy* of 3 November 2023 commits the agency to work towards "zero debris" by 2030, to implement the UN guidelines and, as far as applicable, the long-term sustainability guidelines, and to apply its own standard, ESSB-ST-U-007, to every project within its scope, end to end, starting in Phase 0 [ESAIPOL2023, 2 and 4]. The standard, *ESA Space Debris Mitigation Requirements*, Issue 1 of 30 October 2023, is the most detailed public statement of current practice [ESSBSTU007]. (An Issue 1 Revision 1 of October 2025 is listed on ESA's page; its file could not be retrieved for this book, so clause numbers here are those of Issue 1 Revision 0.) Departures are by waiver, assessed by an independent expert panel and a Space Debris Mitigation Assessment Board and decided by the Director General [ESAIPOL2023, 5]. ESA's verification guidelines [ESSBHBU002], design-for-demise guidelines [ESSBHBU003] and re-entry safety requirements [ESSBSTU004] complete the set.

**NASA.** NASA-STD-8719.14C, *Process for Limiting Orbital Debris* (revision C, 5 November 2021), sets the requirements and assessment process for NASA missions and is used with NASA's Debris Assessment Software [NASASTD871914C]. Its five-year review was due in November 2026. This book uses it only as a comparator and does not quote its clause values; a reader working on a NASA mission should read the requirements in the standard itself.

### 4.1.4 Licence conditions: FCC, ISED and others

**United States.** The FCC's Second Report and Order FCC 22-74, adopted on 29 September 2022, requires space stations in LEO below 2 000 km to complete post-mission disposal as soon as practicable and no more than five years after the end of the mission, for satellites launched after 29 September 2024 [FCC2274]. The rule is in 47 CFR §25.283(e), and applicants show compliance in the orbital debris mitigation statement required by §25.114(d)(14). It applies to FCC-licensed satellites and to foreign satellites seeking access to the US market.

**Canada.** ISED's decision SMSE-009-26 of April 2026 changed the debris-mitigation conditions of Canadian space station licences [ISEDSMSE00926]. The decision holds twenty numbered decisions, D1 to D20, read for this volume on 15 December 2026; L1, *Space Law, Licensing and Export Control*, restates each as a requirement in its Table 12.2. Those that set the measures of this chapter are these. Decision D10 requires non-geostationary licensees in LEO to de-orbit their satellites as soon as practicable and no later than five years after the end of the satellite's operational life; D11 requires a demonstrated probability of successful disposal of at least 90 % for each satellite; D4 and D5 require registration with a space situational awareness service and current orbit data and contacts; and D19 limits the updated conditions to satellites launched two years after the decision's publication. The decision's header is dated April 2026 and its page was modified on 23 June 2026, so the conditions bind launches from 1 April 2028 or from 23 June 2028, depending on which date counts as publication (L1 §12.2.4). On collisions, D6 requires an applicant to show, for each satellite over its operational life, a probability of collision below 0.001 with objects larger than 10 cm and below 0.01 with smaller debris, and D7 requires the assumptions, method and tool of that assessment to be documented; D8 asks for the conjunction-assessment and avoidance procedures, with thresholds for action; D9 sets a minimum of 10 cm in the smallest dimension, deployable parts excluded; D14 asks satellites above the altitudes of crewed missions to show that they can perform avoidance manoeuvres; and D15 requires propulsion for avoidance and de-orbit where the apogee is above 600 km. D1 adds an assessment of the satellites at or within 30 km of the proposed orbit, and D3 an updated debris plan when a change of orbit or design affects the assessment. The standard conditions of licence add a notice six months before decommissioning and a final report within 60 days of it. An Earth-observation satellite operated from Canada also needs a licence under the Remote Sensing Space Systems Act, whose regulations require a disposal plan and its reliability (O1 Chapter 19).

**Others.** France's Space Operations Act and its technical regulation, Japan's JAXA standard and the UK's licensing under the Space Industry Act and Outer Space Act each set their own conditions; the IADC lists several among its source documents [IADC2025, Foreword]. L1 covers national regimes.

### 4.1.5 How each becomes binding

The route matters for verification, because it decides who reviews the evidence and what happens if it fails.

- A **guideline** binds only when written into something else. The IADC's 25 years bound nobody until a regulator or agency adopted it.
- A **standard** binds when a contract or an agency requirement names it as applicable. A non-conformance is handled by the project's normal deviation and waiver process.
- An **agency requirement** binds the agency's projects and, through contracts, its suppliers. ESA's policy requires the plan to be approved at the System Requirements Review and the report at the Acceptance Review [ESAIPOL2023, 6.4].
- A **licence condition** binds the licensee by law. Non-compliance can lead to enforcement, and the regulator reads the operator's statement at application time and its reports at end of life.

A university mission like EOSAT-1 is not an ESA project. Its binding instruments are its licences (ISED for spectrum in Canada; the remote-sensing licence; the FCC if it uses US-licensed stations or seeks market access) and whatever its launch provider's contract requires. This book applies ESA's standard to EOSAT-1 as good practice and as a teaching case, because it is the most complete and the most demanding, and it marks where a requirement comes only from ESA.

Figure 4.1 places the instruments in date order.

![Figure 4.1](figures/out/fig_l2_4_1_genealogy.png)

**Figure 4.1** — The debris-mitigation instruments in date order, coloured by kind. Dates are those of the documents (SOURCES.md); the ISED applicability date follows Decision D19 as read in O1 Chapter 19.

*[Source: IADC2025 revision history; UNSDMG2010; ESSBSTU004; UNLTS2019; NASASTD871914C; FCC2274; ISO24113; ESSBSTU007; ESAIPOL2023; ECSSUAS10C; ZeroDebrisCharter2024; ESSBHBU002; ESSBHBU003; ISEDSMSE00926; figures/scripts/fig_l2_4_1_genealogy.py]*

---

## 4.2 The measures, one by one

### 4.2.1 Limiting release during normal operations

All instruments ask that spacecraft be designed not to release debris during normal operations, and that unavoidable releases be minimised in number, area and orbital lifetime [IADC2025, 5.1]. ESA's standard makes it a requirement on the spacecraft (no release except from pyrotechnics, solid or hybrid motors, or environmental degradation) and limits a launch vehicle to one object left in orbit for a single-spacecraft launch and two for a multiple launch [ESSBSTU007, 5.2.1]. For a CubeSat the usual risks are deployment mechanisms that shed pins or burn wires, lens caps and antenna restraints. EOSAT-1's design releases nothing; its wings and antennas are hinged, and its dispenser stays with the launcher.

### 4.2.2 Preventing break-ups

The IADC asks projects to minimise the potential for break-ups during the mission, to design and operate so as to prevent accidental explosions after the end of the mission, and not to plan intentional destruction that creates long-lived debris [IADC2025, 5.2]. During design, each project should show by failure mode and effects analysis, or equivalent, that no probable failure mode leads to an accidental explosive break-up, and if one cannot be excluded, keep its probability below 10⁻³ during all operational phases [IADC2025, 5.2.2]. After the mission, all stores of energy (residual propellant, batteries, pressure vessels, self-destruct devices, flywheels and momentum wheels) should be depleted or made safe when no longer needed; battery charging lines should be deactivated and power to wheels terminated during the disposal phase [IADC2025, 5.2.1].

ESA turns passivation into three requirements: the spacecraft shall include passivation capabilities, shall be passivated before end of life unless a controlled re-entry is performed, and shall be designed for a probability of successful passivation of at least 0.90, or 0.95 in a LEO orbit with a natural decay longer than 25 years or in the GEO region. Passivation is by permanent depletion with no future loading where possible, or by demonstrating that a safe level is reached [ESSBSTU007, 5.3.2.2]. Chapter 7 treats the design and verification.

### 4.2.3 Avoiding collisions

The IADC asks projects to estimate and limit the probability of accidental collision with known objects over the orbital lifetime, to consider avoidance manoeuvres when reliable data are available, to limit the probability of collision with small debris that could prevent disposal, and to enhance trackability where objects are hard to track [IADC2025, 5.4].

ESA's standard is more specific [ESSBSTU007, 5.3.3]:

- A spacecraft shall have a recurrent manoeuvre capability if, among other conditions, it is injected into an orbit crossing the LEO protected region with a natural decay longer than five years, or if its cumulative collision probability with objects larger than 1 cm exceeds 10⁻³ before end of life (5.3.3.2 c).
- With that capability, the acceptable collision probability threshold for a conjunction shall be below 10⁻⁴ (5.3.3.3 a), and the spacecraft shall be able to execute an avoidance manoeuvre within two days if its orbit's natural decay exceeds five years (5.3.3.3 h).
- The spacecraft shall be trackable by a surveillance segment; the note gives at least one dimension larger than 10 cm for an object with perigee in the LEO region (5.3.3.5 a), and it shall be unambiguously identifiable within one day of injection (5.3.3.5 e).

Chapter 9 sizes EOSAT-1's capability against these.

### 4.2.4 Post-mission disposal from LEO and GEO

This is the measure where the instruments differ most.

- **IADC Rev. 4** asks that objects passing through the LEO protected region be de-orbited, preferably by direct re-entry, otherwise into an orbit with a residual lifetime as short as practicable and no more than 25 years, with a probability of successful disposal of at least 90 % and a goal of 99 % or better. It notes that large constellations may need shorter lifetimes or higher success, and that many constellation operators limit residual lifetimes to weeks or months [IADC2025, 5.3.2].
- **ISO 24113 via ECSS-U-AS-10C**: 25 years and a stated probability of success (as summarised in O1 Chapter 19).
- **ESA ESSB-ST-U-007** requires that the orbit lifetime be below five years, counted from end of life for a spacecraft with recurrent manoeuvre capability (or from injection for one without), *and* that the cumulative collision probability with objects larger than 1 cm from end of life to re-entry be below 10⁻³ (5.4.2.3 a). The overall probability of successful disposal shall be kept above 0.9 through to end of life, including the contribution of debris and meteoroid impacts that would prevent disposal (5.4.1.1 a), and above 0.95 for the reliability part in large constellations or orbits with natural decay above 25 years (5.4.1.1 b). Lifetimes are assessed probabilistically, with the median compared with the limit for eccentricities below 0.3 (6.2 f–g; Chapter 3).
- **FCC 22-74**: five years after end of mission, for LEO below 2 000 km, launches after 29 September 2024 [FCC2274].
- **ISED SMSE-009-26**: as soon as practicable and no later than five years after the end of operational life; 90 % probability of successful disposal; launches from about April 2028 [ISEDSMSE00926].

ESA also classifies LEO missions by risk scenario according to the natural decay of their operational orbit: very high above 25 years, high between 5 and 25 years, and medium up to 5 years while still crossing altitudes above 375 km [ESSBSTU007, 4.1]. EOSAT-1, with a natural decay of 4.95 to 14.15 years by the configuration's cases and a median of 8.26 years from its own end of mission (Chapter 3), is a high-risk-scenario mission in ESA's terms.

### 4.2.5 Re-entry safety

If a spacecraft re-enters, the debris that reaches the ground should not pose an undue risk. The IADC recommends 10⁻⁴ as the upper limit of the expected number of human casualties per re-entry [IADC2025, 5.3.2]. ESA makes it a requirement, to be met preferably by design for demise, then by controlled re-entry, and to be assessed probabilistically; constellation spacecraft must reach 10⁻⁶ or re-enter in a controlled way [ESSBSTU007, 5.5]. ESA's re-entry safety requirements define the casualty area and the 15 J threshold [ESSBSTU004]. Chapter 8 computes EOSAT-1's case.

### 4.2.6 Trackability and information sharing

Beyond the trackability requirements above, the UN long-term sustainability guidelines ask States to share contact information and orbital information, to improve the accuracy of orbital data and to perform conjunction assessment during controlled flight [UNLTS2019, B.1, B.2, B.4]. ISED makes registration with an SSA service a licence condition (D4, D5). ESA requires the operator to quantify the accuracy of its orbit knowledge once per revolution and over a seven-day forecast, and to have ephemerides available for collision avoidance [ESSBSTU007, 5.3.3.3, 5.3.3.5].

### 4.2.7 The sky and spectrum

Brightness and radio emissions belong to the third dimension of Chapter 1. ESA requires the developer of any spacecraft in near Earth orbit to quantify its visual brightness, and cites the Dark and Quiet Skies target that satellites should appear fainter than 7.0 + 2.5 log₁₀(h/550 km) visual magnitudes, with 7 as the minimum magnitude [ESSBSTU007, 5.6 a; DQSCRP17]. At EOSAT-1's 513 km the formula gives 6.92 Vmag; with ESA's floor of 7 the governing target is 7.0. Constellations must also propose mitigation and protect the radio astronomy service. The Radio Regulations require that emissions can be ceased by telecommand (O1 Chapter 19). Chapter 11 treats both.

---

## 4.3 Protected regions and disposal orbits

### 4.3.1 LEO and GEO protected regions

The IADC defines two regions whose use should be protected from debris [IADC2025, 3.3.2]:

- **Region A, the LEO protected region**: the spherical region from the Earth's surface up to an altitude of 2 000 km.
- **Region B, the GEO protected region**: the segment of a spherical shell from 200 km below to 200 km above the geostationary altitude of 35 786 km, between latitudes −15° and +15°.

Figure 4.2 shows both to scale. EOSAT-1's orbit and its disposal perigee are deep inside Region A; its whole life, and its disposal, take place in the protected region.

![Figure 4.2](figures/out/fig_l2_4_2_regions.png)

**Figure 4.2** — The IADC protected regions to scale in a meridional section (left), and the LEO region enlarged with EOSAT-1's 513 km orbit and its 390 km disposal perigee (right).

*[Source: IADC2025, 3.3.2; analysis/ch04_rules_matrix.py (R2); figures/scripts/fig_l2_4_2_regions.py]*

### 4.3.2 The GEO re-orbit formula

A GEO spacecraft cannot be de-orbited with a practical amount of propellant, so it is moved above the protected region into a graveyard orbit. The IADC recommends, and ESA requires, a minimum perigee increase above the geostationary altitude of

$$\Delta H = 235\ \mathrm{km} + 1000\,C_R\,\frac{A}{m}$$

with an eccentricity no greater than 0.003, where $C_R$ is the solar radiation pressure coefficient (typically 1.2 to 1.5) and $A/m$ the aspect area to dry mass ratio in m²/kg [IADC2025, 5.3.1.1; ESSBSTU007, 5.4.2.2, equation 1]. The 235 km is the sum of the upper edge of the protected region (200 km) and the largest descent caused by luni-solar and geopotential perturbations (35 km); the second term allows for solar radiation pressure, which drives an eccentricity oscillation whose amplitude scales with $C_R A/m$. The orbit must stay above the region for at least 100 years, and a trajectory analysis should confirm it.

**Worked Example 4.1 — GEO re-orbit altitude (a contrast case).**

*Inputs.* A generic GEO communications satellite of 3 000 kg dry mass with a mean cross-section of 40 m² [ASSUMPTION], so $A/m$ = 0.01333 m²/kg; $C_R$ = 1.2 to 1.5 [IADC2025]; $\mu$ as `prop.yaml`; geostationary radius $R_E$ + 35 786 km.

*Method.* The formula above; a two-burn Hohmann transfer from the circular GEO orbit to a circular orbit $\Delta H$ higher. Script `analysis/ch04_rules_matrix.py` (R1).

*Result.* $\Delta H$ = 251.0 km for $C_R$ = 1.2 and 255.0 km for $C_R$ = 1.5. Raising the orbit by 255.0 km costs 9.26 m/s in two burns, or 3.64 m/s per 100 km; with a bipropellant system at 290 s specific impulse [ASSUMPTION] that is 9.8 kg of propellant.

*Check.* (1) In the limit $A/m \to 0$ the formula gives 235 km, the geometric allowance alone. (2) For small $\Delta r$ the two burns of a Hohmann transfer each approximate $v\,\Delta r/(4r)$, so the total is $v\,\Delta r/(2r)$ = 3 074.7 × 255.0/(2 × 42 164) = 9.30 m/s, within 0.5 % of the exact 9.26 m/s.

*Discussion.* The re-orbit itself is cheap; the difficulty in GEO has been keeping the propellant for it and knowing how much remains in a nearly empty tank. The contrast with EOSAT-1 is instructive: a 513 km spacecraft needs 34.32 m/s, 3.71 times as much, to lower its perigee by 123 km.

---

## 4.4 Zero Debris: what changed in 2023

At its ministerial council in November 2022 the ESA Council encouraged the Director General to implement a "zero-debris approach" for ESA's missions and to encourage others to follow [ESAIPOL2023, 1]. ESA turned that into practice in 2023 with three documents: the policy of 3 November 2023, the requirements standard ESSB-ST-U-007 of 30 October 2023, and a public statement of the approach in December 2023 [ESAIPOL2023; ESSBSTU007; ESAZeroDebris2023]. The Zero Debris Charter, a non-binding text for any organisation to sign, followed in 2024 [ZeroDebrisCharter2024].

Relative to the 25-year practice of the IADC and ISO, the ESA documents make the following changes that matter to a designer.

1. **A five-year lifetime limit.** The LEO lifetime limit falls to five years after end of life for manoeuvrable spacecraft, with the lifetime assessed probabilistically over a full solar cycle (Chapter 3). For EOSAT-1, a natural decay that met the 25-year ceiling with 43.4 % margin even at the configuration's solar minimum (14.15 years) now needs a disposal manoeuvre.
2. **A collision criterion for disposal.** Clearing LEO now also requires a cumulative collision probability below 10⁻³ with objects larger than 1 cm from end of life to re-entry. A short lifetime through crowded shells can fail it (Chapter 2, finding L2-DR-01).
3. **Disposal reliability including impacts.** The 0.9 probability of successful disposal must include the chance that a debris or meteoroid impact disables the disposal functions, and must be kept above 0.9 through to end of life, which ties it to health monitoring and to decisions about mission extension [ESSBSTU007, 5.4.1].
4. **Preparation for removal.** Spacecraft in LEO are to be prepared for removal by a servicer unless their natural decay is below five years and their casualty risk is below 10⁻⁴ [ESSBSTU007, 5.4.1.3]. Chapter 6 discusses what that means for a small mission.
5. **Dark and quiet skies.** Brightness is now quantified at design for every spacecraft [ESSBSTU007, 5.6].

ESA's own review of the first eighteen months of the policy found that small missions, and the demonstration of disposal probability, were recurring difficulties in applying the new requirements [Letizia2025SDC9]. Chapter 5 takes up those lessons.

The FCC's 2022 order and ISED's 2026 decision reached the same five-year limit independently of ESA, for licensees in their jurisdictions. By the end of 2026, therefore, the five-year rule is the practical design value for most new LEO spacecraft in Europe and North America, while the international guidelines and standards still say 25 years.


---

## 4.5 The compliance matrix

A compliance matrix is the table that records, for every measure, what each applicable instrument requires, which requirement governs, and how the project shows compliance. The IADC asks for one in every debris mitigation plan [IADC2025, 4], and ESA's plan template includes one [ESACAP]. It is built in the following steps.

1. **List the measures**, one row each, at a level where one piece of evidence can close a row: lifetime, disposal probability, passivation, and so on. Do not merge measures that need different evidence.
2. **List the applicable instruments**, one column each, and fill the requirement each sets, with its clause. Leave a cell empty, marked "no requirement", where an instrument is silent; silence is information.
3. **Identify the governing requirement** for each row: the most demanding value among the instruments that bind the project. Where the instruments differ in method (a percentile, a solar-activity case), the governing requirement includes the method.
4. **Record the evidence and the verdict**: the project's value, the verification method (analysis, review of design, test, inspection), the document that contains it, and compliant, non-compliant or open.

The matrix is a living document. It is first drawn up in Phase A, when it shapes the design (for EOSAT-1, the five-year rule forced the disposal capability); it is updated at every review; and at end of life it becomes the basis of the final report.

---

## 4.6 EOSAT-1 against six instruments

**Worked Example 4.2 — EOSAT-1's compliance matrix.**

*Inputs.* The six instruments of §4.2; EOSAT-1's values from the baseline (NUMBERS.md H1–H6), Chapter 2 (`analysis/ch02_population.py`) and Chapter 3 (`analysis/ch03_lifetime.py`); the iodine propulsion with no pressurant (`prop.yaml`); the largest dimension of 0.366 m and the smallest of 0.100 m (`geometry.yaml`); the collision screening and the filed apogee of 530 km from L1 Chapter 12; the absence of a retroreflector [EXTENSION X-7]; the assumed disposal probability of 0.92 [EXTENSION X-6]; O1's end-of-life cards.

*Method.* Table 4.1 lists what each instrument requires, measure by measure. Table 4.2 takes the governing requirement for each and compares EOSAT-1's value with it. Script `analysis/ch04_rules_matrix.py` (R3, R4) collects the numbers and margins.

**Table 4.1** — Requirements by measure and instrument (LEO spacecraft). "—" means the instrument sets no requirement for the measure.

| Measure | IADC Rev. 4 (2025) | UN guidelines (2007) | ISO 24113 / ECSS-U-AS-10C | ESA ESSB-ST-U-007 | FCC 22-74 | ISED SMSE-009-26 |
|---|---|---|---|---|---|---|
| Release in normal operations | Design not to release; minimise (5.1) | Guideline 1 | Yes | No release (5.2.1) | Debris statement | — |
| Break-up in operations | No probable failure mode; P < 10⁻³ (5.2.2) | Guideline 2 | 7.2.2 | ECSS-U-AS-10C 7.2.2.1–4 (5.3.2.1) | Debris statement | — |
| Passivation | Deplete or make safe; charge lines off; wheels off (5.2.1) | Guideline 5 | Passivate (O1 Ch. 19) | Capability; P ≥ 0.90 (0.95 if decay > 25 yr) (5.3.2.2) | Debris statement | — |
| Collision avoidance | Estimate, limit, consider manoeuvres (5.4) | Guideline 3 | Yes | Manoeuvre capability if decay > 5 yr; Pc < 10⁻⁴ per conjunction; within 2 days (5.3.3) | Debris statement | Procedures and thresholds for action described (D8); avoidance capability above crewed-mission altitudes (D14); propulsion if apogee > 600 km (D15); SSA registration (D4, D5). No manoeuvre timing set |
| Collision probability over the operational life | n.r. | n.r. | n.r. | n.r. | n.r. | Per satellite: < 0.001 with objects > 10 cm, < 0.01 with debris < 10 cm (D6); assumptions, method and tool documented (D7) |
| Assessment of the orbital neighbourhood | n.r. | n.r. | n.r. | n.r. | n.r. | Satellites at or within 30 km of the proposed orbits; updated if a rideshare orbit differs (D1); recognised tools accepted (D2) |
| Post-mission lifetime | ≤ 25 yr, as short as practicable (5.3.2) | Guideline 6 | 25 yr (O1 Ch. 19) | < 5 yr from end of life, median over a solar cycle (5.4.2.3 a1; 6.2 f–g) | ≤ 5 yr after end of mission (§25.283(e)) | ≤ 5 yr after end of operational life (D10) |
| Cumulative Pc (> 1 cm) after end of life | Minimise (5.4) | — | — | < 10⁻³ (5.4.2.3 a2) | — | — |
| Probability of successful disposal | ≥ 0.90, goal 0.99 (5.3.2) | — | Stated | > 0.9 incl. impacts, to end of life (5.4.1.1) | Statement | ≥ 0.90 (D11) |
| Re-entry casualty | ≤ 10⁻⁴ recommended (5.3.2) | — | Yes | < 10⁻⁴; design for demise first (5.5; ESSB-ST-U-004) | Statement | — |
| Trackability and identification | Enhance trackability (5.4) | — | — | Trackable (10 cm); identified within 1 day (5.3.3.5) | Statement | At least 10 cm in the smallest dimension, deployables excluded (D9); SSA registration (D4, D5) |
| Brightness | — | — | — | Quantify; target 7.0 + 2.5 log₁₀(h/550), min. 7 (5.6) | — | — |
| Change control of the debris plan | n.r. | n.r. | n.r. | n.r. | n.r. | Updated plan when a change of orbit or design affects the assessment (D3) |
| End-of-life reporting | Plan and compliance matrix (4) | — | Plan and report | SDMP at SRR, SDMR at AR (policy 6.4) | — | Notice 6 months before; report within 60 days (conditions of licence) |

*[Source: IADC2025; UNSDMG2010; ECSSUAS10C (as summarised in O1 Ch. 19); ESSBSTU007; ESAIPOL2023; FCC2274; ISEDSMSE00926 (Decisions D1 to D20, read on 15 December 2026; paraphrase checked against L1 Table 12.2). "n.r." marks a cell not read for this row: the three rows added for ISED's decisions were not checked against the other five instruments, so the cell is to be confirmed and is not a statement that the instrument is silent. ISED's decision as read sets no re-entry casualty limit; a Canadian Earth-observation mission meets that question in the disposal analysis of its remote-sensing licence application (L1 §12.3). FCC cells marked "statement" mean the item is part of the orbital debris mitigation statement of §25.114(d)(14) without a separate numerical limit stated in SOURCES.md.]*

**Table 4.2** — EOSAT-1 against the governing requirement of each measure.

| Measure | Governing requirement (source) | EOSAT-1 value | Method | Verdict | Chapter |
|---|---|---|---|---|---|
| Release | No release (ESA 5.2.1) | Hinged wings and antennas; nothing released by design | Review of design | Compliant | 6 |
| Break-up in operations | P < 10⁻³ (IADC 5.2.2) | FMECA not yet done for break-up modes | Analysis | Open | 7 |
| Passivation | P ≥ 0.90 (ESA 5.3.2.2) | NOM-014 Step 9: reservoir heater, power unit and line off, inhibit latched; EOL-001: wheels stopped, charge path opened; no pressurant; battery with no disconnect | Review of design; analysis | Open (battery residue to justify) | 7 |
| Collision avoidance | Manoeuvre within 2 days, Pc < 10⁻⁴ (ESA 5.3.3.3) | Thruster; CAM allocation 0.6 m/s; five ground stations | Analysis | Open | 9 |
| Avoidance procedure and capability | Procedures and thresholds described (ISED D8); capability above crewed-mission altitudes (D14); propulsion if apogee > 600 km (D15) | Thruster, armed only after commissioning (L2-DR-09); threshold not set (L2-DR-10); filed apogee 530 km, 70 km under the D15 trigger | Review of design and procedures | Capability present; procedure open; D15 not triggered | 9 |
| Post-mission lifetime | < 5 yr (FCC, ISED, ESA); ESA: median over a cycle | Disposal orbit: 1.46 yr (mean), 4.17 yr (× 0.35, margin 16.6 %); schedule ensemble p50 4.60 yr (margin 8.0 %), p90 5.41 yr | Analysis | Compliant at p50; see L2-DR-02 | 3, 5, 6 |
| Lifetime without disposal | < 5 yr | 4.95 yr (mean), 14.15 yr (× 0.35, 2.83 times the limit); schedule p50 8.26 yr; ESA full-cycle median 4.83 yr, model-dependent (Chapter 5) | Analysis | Not demonstrated: borderline at best under ESA's median, non-compliant under the configuration's solar-minimum case; disposal required | 3, 5 |
| Collision probability over the operational life | < 0.001 with objects > 10 cm; < 0.01 with debris < 10 cm (ISED D6), by a recognised tool with documented method (D7) | Screening only, from L1 §12.5.1: 7.25 × 10⁻⁷ and 3.63 × 10⁻⁵ over two years with 0.070 m²; 2.22 × 10⁻⁶ for large objects with 0.214 m² | Analysis (DAS, DRAMA or MASTER) | Screening passes by a factor of 275 or more; open until the tool run | 2, 9 |
| Orbital neighbourhood | Assessment within 30 km of the proposed orbit (ISED D1) | Not yet run; Chapter 2 counts the 500–525 km band | Analysis | Open | 2, 9 |
| Cumulative Pc (> 1 cm) after end of life | < 10⁻³ (ESA 5.4.2.3 a2) | Screening 5.30 × 10⁻⁴ (mean) to 1.51 × 10⁻³ (× 0.35) | Analysis (MASTER required) | Open: L2-DR-01 | 2, 9 |
| Probability of successful disposal | ≥ 0.90 (ISED D11; ESA 5.4.1.1; IADC) | 0.92 [EXTENSION X-6, assumed pending D4] | Analysis | Open | 6 |
| Disposal capability | Reserve for disposal (operator policy) | 40 m/s, 170 h and 500 starts kept from mid-mission; Δv margin 288.5 m/s for 2 years, 279.8 m/s for 3 years; starts 848 (2 years) and 961 (3 years) against 109 qualified | Analysis | See L2-DR-03 | 6 |
| Re-entry casualty | < 10⁻⁴ (ESA, IADC) | Demise screening not yet done | Analysis | Open | 8 |
| Trackability | Dimension > 10 cm (ESA 5.3.3.5) | Largest dimension 0.366 m; no retroreflector [X-7]; GPS ephemeris | Review of design | Compliant | 9 |
| Minimum size | At least 10 cm in the smallest dimension, deployables excluded (ISED D9) | Smallest bus dimension 0.100 m (`geometry.yaml`) | Inspection (drawing) | Compliant with no margin | 9 |
| Identification within 1 day | ESA 5.3.3.5 e | Rideshare deployment; depends on launch provider data | Analysis | Open | 9 |
| SSA registration | ISED D4, D5 | Operator action before launch | Inspection | Open | 9, 13 |
| Brightness | Quantify; 7.0 Vmag at 513 km (6.92 by formula, ESA floor 7) | Not yet quantified | Analysis | Open | 11 |
| Change control of the debris plan | Updated plan when orbit or design changes affect the assessment (ISED D3) | SDMP under configuration control (Chapter 5); no operations procedure names the trigger yet | Review | Open | 5 |
| Reporting | ISED notice 6 months; report 60 days | Cards EOL-003 (O1) | Review | Compliant (planned) | 5, 15 |

*[Source: analysis/ch04_rules_matrix.py (R3–R6); NUMBERS.md H1–H6; analysis/ch02_population.py; analysis/ch03_lifetime.py; EOSAT1_EXTENSIONS.md X-6, X-7; O1 Chapter 19; L1 Chapter 12 (Table 12.2 and §12.5.1) for the ISED rows]*

*Check.* The matrix is checked against O1 Table 19.2, which lists the end-of-life obligations of a Canadian licensee and the card that carries each. Every row of O1's table (notices, de-orbit within five years, passivation, cessation of emissions, final report, SSA provider, inoperable-satellite report, removal notice) appears here or belongs to the operations reporting that Chapter 15 traces. The rows added here (release, break-up in operations, collision probability after end of life, casualty, brightness) are design-phase measures that O1 does not cover because they are closed before launch. The ISED rows were checked against L1 Table 12.2, which gives the same position for EOSAT-1 on each decision: D6 screening passes, D9 at the limit, D15 not required, D1 not yet run. The numerical margins were recomputed by hand: (5 − 4.17)/5 = 16.6 %; (5 − 4.60)/5 = 8.0 %; 14.15/5 = 2.83.

*Discussion.* The matrix shows the state of the design clearly. First, the five-year rule governs the lifetime row whichever licence applies, and EOSAT-1 meets it only with its disposal burn; the margin depends on the solar-activity method (L2-DR-02). Second, the matrix has more open rows than closed ones at this stage, which is normal for a design between PDR and CDR; each open row names the chapter that closes it, and Chapter 5 sets when each must be closed. Third, the two smallest numbers in ISED's decision sit close to EOSAT-1. A 6U bus is exactly 10 cm in its smallest dimension, so D9 is met with no margin and a design that shaved a millimetre from the 100 mm face would fail it; and trackability, which the ESA row judges on the largest dimension, is judged by ISED on the smallest. The collision limits of D6, by contrast, are passed by more than two orders of magnitude in screening and seldom drive a CubeSat. Fourth, ISED's own applicability date matters: under D19 the updated conditions apply to satellites launched from April or June 2028 (two candidate dates, above). A 2026 launch would formally fall under the earlier conditions; EOSAT-1 is planned against five years anyway, as O1 does, because the rule will apply to any successor and because the FCC and ESA limits are the same.

**Design-review finding L2-DR-03 (re-scoped 4 December 2026): the three-year design life is not supported by the propulsion's demonstrated life.** The series baseline sets EOSAT-1's design life at three years (from `eps.yaml` `design_life_years`), while `prop.yaml` sizes the Δv budget for a two-year active phase. Repeating `prop.yaml`'s own budget with one more year of drag make-up at the design case (7.56 m/s per year, NUMBERS.md H5) gives a deterministic total of 56.93 + 7.56 = 64.49 m/s and, with the same 5 % Phase C margin and 10 % operations reserve, 64.49 × 1.05 × 1.10 = 74.5 m/s required. The iodine thruster's capability is 354.3 m/s, so the Δv closes with 279.8 m/s to spare. The third year costs (74.5 − 65.76) / 0.0776 = 113 more 20-minute arcs, and each arc is one start of the thruster: the three-year mission needs about 961 starts against 848 for two years, 109 in the published ground qualification and a planned life test of 1272 cycles, 1.5 times the two-year count (S5 finding S5-DR-16). With the former monopropellant module the same arithmetic gave 72.8 m/s against 66.9 m/s, short by 5.9 m/s, which is how this finding was first raised. The finding matters for sustainability because the disposal is the largest line in the budget and the reserve of 40 m/s, 170 hours and 500 starts protects it: in a three-year mission the drag make-up of the third year, or the margins, must give way first.

Options for the review: (a) define the active phase as two years in the mission requirements and treat the third year of the design life as a margin on hardware ageing only, with the end-of-life review at two years; (b) allow the orbit to decay during the third year instead of making up drag (the spacecraft would lose about 12 km in a year at mean activity, and the disposal Δv to a 390 km perigee would fall slightly); (c) reduce the margins with a recorded justification; (d) extend the life test to 1.5 times the three-year start count, about 1440 cycles; or (e) a mission extension decision at two years that reassesses the disposal capability first, which ESA's policy requires in any case. Chapter 6 owns the Δv budget and the reserve policy; the finding is logged in `analysis/CHANGES_ch04.md`.

![Figure 4.3](figures/out/fig_l2_4_3_limits.png)

**Figure 4.3** — EOSAT-1's lifetimes after end of mission against the five-year and 25-year limits: natural decay and the disposal orbit, with the configuration's CIRA-72 cases, the schedule-conditional ensemble median and 90th percentile (Chapter 3), and the sustained F10.7 = 70 NRLMSIS bound.

*[Source: analysis/ch04_rules_matrix.py (R3); figures/scripts/fig_l2_4_3_limits.py]*

---

## Summary

| Topic | Main points |
|---|---|
| Lineage | IADC guidelines 2002 → Rev. 4 (2025); UN debris guidelines (GA 62/217, 2007); ISO 24113:2023 via ECSS-U-AS-10C Rev. 2; ESA ESSB-ST-U-007 and policy (2023); FCC 22-74 (2022); ISED SMSE-009-26 (2026) |
| Binding routes | Guidelines via law or agency rules; standards via contracts; agency requirements on own projects; licence conditions by law |
| LEO lifetime | 25 yr (IADC, ISO); 5 yr (ESA, FCC, ISED); ESA adds median over a solar cycle and cumulative Pc (> 1 cm) < 10⁻³ |
| Disposal probability | ≥ 0.90 (IADC, ESA, ISED); ESA includes impacts and keeps it to end of life |
| Other numbers | Casualty < 10⁻⁴; Pc per conjunction < 10⁻⁴ (ESA); passivation ≥ 0.90; trackable > 10 cm; identified within 1 day; brightness 7.0 Vmag at 513 km |
| Protected regions | A: surface to 2 000 km; B: 35 786 ± 200 km, ±15°; GEO re-orbit ΔH = 235 + 1000 C_R A/m km |
| Zero Debris | Five years; collision criterion for disposal; reliability with impacts; preparation for removal; brightness |
| EOSAT-1 matrix | Lifetime compliant only with disposal; many rows open by chapter; findings L2-DR-01 (Pc), L2-DR-02 (solar cycle), L2-DR-03 (three-year Δv budget short by 5.9 m/s) |

---

## Problems

1. **Which instrument governs?** A 300 kg Earth-observation satellite in a 700 km sun-synchronous orbit is licensed in Canada, launched in 2029, and uses US ground stations under an FCC market-access grant. Which instrument governs its disposal lifetime, and what does Figure 3.2 suggest about how it must comply? *Answer: ISED D10 and FCC 22-74 both set five years and both apply; from 700 km the natural lifetime is tens to hundreds of years for any plausible B, so it needs a propulsive disposal or a drag device.*

2. **GEO re-orbit.** Compute the minimum perigee increase for $A/m$ = 0.02 m²/kg and $C_R$ = 1.3, and the Hohmann Δv to reach it from GEO. *Answer: 261.0 km; 9.47 m/s.*

3. **Percentile and limit.** Explain how ESA's five-year requirement differs from a simple "five years at mean activity" claim, using EOSAT-1's numbers. *Answer: ESA compares the median of a distribution over start dates through a full cycle (and other uncertainties) with five years; a single mean-activity value (4.95 years for natural decay) neither represents the distribution nor its tail. For EOSAT-1 natural decay, the mean-activity value meets five years while the schedule median, 8.26 years, does not.*

4. **Passivation rows.** Draft the rows of EOSAT-1's compliance matrix for passivation: one per store of energy, with requirement, design provision, residue and verification method. *Answer: rows for the iodine propulsion (heater, power unit and line off, inhibit latched; solid iodine residue with no stored energy; review of design and test of the inhibit), battery (charge path opened by EOL-001; no disconnect; safe-level demonstration), wheels (stopped; review), autonomy (disabled first; review of procedure). Chapter 7 gives the numbers.*

5. **Two Canadian operators.** One Canadian operator launches in 2027 and another in 2029. Which ISED conditions apply to each under Decision D19? *Answer: the 2029 launch falls under the updated conditions (five years, 90 %); the 2027 launch, before April 2028, falls under the earlier conditions. D19 applies the updated conditions to existing and new licences but only to satellites launched two years after publication, and D18 applies the new application requirements from publication, so an operator applying today for a 2027 launch still files the D1 and D6 to D9 material (L1 §12.2.4).*

6. **Brightness.** Which instrument in Table 4.1 has a requirement on brightness? Give the clause number and evaluate the target at 400, 513 and 700 km, with and without ESA's floor of 7. *Answer: ESSB-ST-U-007 5.6 a; formula 6.65, 6.92 and 7.26 Vmag; with the floor, 7.0, 7.0 and 7.26.*

7. **As soon as practicable.** Discuss the difference between "as soon as practicable" and a numerical limit, with EOSAT-1's disposal as the example. *Answer: the number sets a ceiling a regulator can check; "as soon as practicable" asks for the shortest lifetime the spacecraft can achieve and invites the question of why EOSAT-1 stops at 390 km if it has propellant for more. The reserve policy and the thruster's start count, about 460 arcs for 390 km and about 570 for 360 km, are the evidence that 390 km is what is practicable; Δv no longer is.*

8. **Three-year budget.** Recompute the three-year Δv budget of finding L2-DR-03 with the deterministic subtotal of `prop.yaml` (56.93 m/s) plus one year of drag make-up at 7.56 m/s, a 5 % margin and a 10 % reserve on top. How many extra thruster starts does the third year need at 0.0776 m/s per arc, and how does the total compare with the 109 starts of the published qualification? *Answer: 64.49 → 67.71 → 74.5 m/s, inside the 354.3 m/s capability; (74.5 − 65.76)/0.0776 = 113 more arcs, so about 961 starts in all, almost nine times the 109 qualified. With the former module the same budget was 72.8 m/s against 66.9 m/s, short by 5.9 m/s.*

---

## References

Keys refer to `SOURCES.md` of this volume.

DQSCRP17; ECSSUAS10C; ESACAP; ESAIPOL2023; ESAZeroDebris2023; ESSBHBU002; ESSBHBU003; ESSBSTU004; ESSBSTU007; FCC2274; IADC2025; ISEDSMSE00926; ISO24113 (further reading); Letizia2025SDC9; NASASTD871914C; UNLTS2019; UNSDMG2010; ZeroDebrisCharter2024; series volumes O1, L1.

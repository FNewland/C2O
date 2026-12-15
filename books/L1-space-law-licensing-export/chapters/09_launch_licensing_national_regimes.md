# Chapter 9 — Launch Licensing and National Regimes Compared

> **Recommended background.** Chapter 2 (launching States and the Liability Convention), Chapter 5 (the ISED space station licence), Chapter 7 (the RSSSA licence) and Chapter 12 (the debris numbers). *Concurrent Spacecraft Design* (D1) Chapter 2 surveys the same regimes in a few pages; this chapter gives the dated detail. *Launch Interfaces and Procurement* (V2) covers the launch services agreement and the dispenser interface.

A small satellite is authorised several times over before it flies, and by more than one country. The State whose operator runs it licenses its radio, its imaging and its disposal; the State from whose territory it is launched licenses the launch and reviews the payload riding on it; and the launch provider, who carries the licence risk for the whole vehicle, asks every customer for evidence that each of those authorisations exists. This chapter covers the launch side of that picture and then steps back to compare three national regimes for a small Earth-observation satellite: Canada, the United States and the United Kingdom, with the European Union's proposed framework as a fourth reference point. It asks one engineering question of each regime: what would EOSAT-1 have to show, by when, and at what cost, to be licensed there? The chapter ends with EOSAT-1 tested against the US streamlined small-satellite rule, the US remote-sensing tiers and the UK process, and with the licensing evidence package a launch provider expects from a payload customer.

Every regulatory statement in this chapter is dated to 1 December 2026 and cites the primary instrument. The chapter is an engineering guide; where a choice turns on the interpretation of a statute or a contract, it says so and leaves the decision to counsel.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Describe how a launch from Canada is authorised today under the *Aeronautics Act* and Transport Canada's interim approach, and state what Bill C-28 would change and how far it had progressed on 1 December 2026
2. Describe the US authorisations a small Earth-observation satellite meets: FAA launch licensing and payload review (14 CFR Part 450), FCC space station licensing including the streamlined small-satellite process (47 CFR §25.122) and the five-year disposal rule, and NOAA's remote-sensing tiers (15 CFR Part 960)
3. Describe the UK regime: which of the *Space Industry Act 2018* and the *Outer Space Act 1986* applies, the CAA's licence types, assessment times, fees, insurance and indemnity
4. Test a spacecraft against a regime's numerical criteria, identify the evidence it lacks, and present a failed criterion as a design-review finding
5. Compare regimes on scope, lead time, cost, debris rules and insurance, and choose a licensing jurisdiction for a mission with a documented trade

---

## 9.1 Launch from Canada

### 9.1.1 Authority under the *Aeronautics Act* and the interim approach

Canada has no statute written for space launch. On 20 January 2023 Transport Canada (TC) announced that commercial launches from Canadian territory would be authorised case by case under existing powers while a dedicated regime was prepared, an interim arrangement expected to last about three years, with an interdepartmental review of each application [TC-2023]. The legal hook is the *Aeronautics Act*: its definition of "aircraft" includes a rocket, so the Minister of Transport can issue an authorisation to launch [TC-LAUNCH-REQ].

The interim approach has now run for 3.86 years (1 411 days from the announcement to 1 December 2026), longer than the three years first expected. For an engineer, the consequence is that every Canadian launch so far proposed is authorised against a draft document and a ministerial decision, with no statutory licence category, no published fee and no statutory timeline for the decision.

*[Source: TC-2023; TC-LAUNCH-REQ; elapsed time from `analysis/ch09_regimes.py`]*

### 9.1.2 What Transport Canada asks for

TC has published its expectations as *Application Requirements for Obtaining Authorization to Launch Uncrewed Orbital and Suborbital Rockets in Canada*, a draft whose latest version, 0.4, is dated 30 April 2025 (page modified 21 August 2026) and which states that it is subject to change [TC-LAUNCH-REQ]. It applies to uncrewed commercial launch vehicles and experimental rockets and excludes amateur rockets; an authorisation is issued for a specific vehicle, launch site, period and, where applicable, payload. The parts that matter to a satellite team, as distinct from the launch operator, are these.

**Payload review.** The application describes each payload or payload class: name, function, dimensions, mass, composition, owner and operator, foreign ownership, hazardous and radioactive materials, pressure vessels, explosive potential, orbital parameters, delivery point, lifetime and disposal plans, and encryption details. TC reviews this to decide whether the launch is in the public interest and unlikely to affect aviation safety. The review excludes aspects of the payload regulated by ISED or by Global Affairs Canada (GAC), and payloads owned or operated by the Government of Canada. The exclusion keeps TC from re-examining a spectrum licence or an RSSSA licence; it does not relieve the payload of those licences, which TC expects to exist.

**Insurance.** The launch operator holds third-party liability insurance in an amount set by the Minister and stated on the authorisation, based on internationally recognised risk models; the draft gives no fixed figure. The policy is in force at least 60 days before the authorised activity, runs from the start of the launch to at least 30 days after the launch ends or after payload deployment, whichever is later, and names as additional insureds the launch operator, its customers and their contractors, and the Government of Canada.

**Indemnity.** The operator indemnifies Canada against claims under the Liability Convention, the Outer Space Treaty or other international law arising from its acts or omissions, to the extent the Government has not been compensated by the operator's insurance. The signed indemnity is due 60 days before the activity.

**Public safety criteria.** Section 4.1 sets the risk the public may bear per launch: collective risk of 1 × 10⁻⁴ expected casualties for the general public and 2 × 10⁻⁴ for neighbouring operations personnel; individual risk of 1 × 10⁻⁶ per launch for a member of the public; an aircraft-impact probability of 1 × 10⁻⁶; and, for a controlled atmospheric disposal, 1 × 10⁻⁴ collective and 1 × 10⁻⁶ individual risk per disposal, or a cumulative casualty area of surviving debris under 7 m², or a broad-ocean target area.

A further requirement applies where the launch uses technology covered by the Canada–United States Technology Safeguards Agreement: a technology security plan and copies of the US licensee's Technology Transfer Control Plans. A Canadian satellite riding a US-built vehicle from a Canadian site would meet this through its launch provider, and the satellite team would find its own access to the vehicle governed by that plan.

*[Source: TC-LAUNCH-REQ, version 0.4, sections 3.2–3.7 and 4.1, read 1 December 2026]*

For a payload customer, the 1 × 10⁻⁴ collective risk is the same number as the casualty criterion for an uncontrolled satellite re-entry in NASA-STD-8719.14 [NASA-STD-8719.14], but here it limits the risk of the launch itself; the satellite's eventual re-entry falls under the satellite's own licences (Chapter 12). The payload data TC asks for overlap almost item for item with what the FAA asks for under 14 CFR §450.43(i) (§9.2.1). A team that keeps one payload data package, maintained under configuration control, can answer either regulator.

### 9.1.3 Bill C-28, the *Canadian Space Launch Act*

Bill C-28 (45th Parliament, 1st session), *An Act to amend the Aeronautics Act and other Acts*, short title *Canadian Space Launch Act*, received first reading on 21 April 2026 and second reading on 26 November 2026, when it was referred to the Standing Committee on Transport, Infrastructure and Communities; committee stage had not started on 1 December 2026, and the bill's page still recorded no committee activity when it was read again on 15 December 2026 [CA-C28]. The bill is pending law: nothing in it binds anyone until Royal Assent and a coming-into-force date. The interval between first and second reading was 219 days.

The Library of Parliament's preliminary legislative summary of 12 May 2026 describes what the bill would do [LOP-C28]:

- bring launch vehicles, re-entry vehicles and their sites under the *Aeronautics Act*, with transitional definitions of "launch vehicle" and "re-entry vehicle" that regulations may later replace (clauses 3, 4, 9);
- create permits for launches and re-entries, notices of determination and certificates for aerodromes used for them, leaving the list of activities that need a permit to regulations; these documents would not be "Canadian aviation documents", so the Act's existing appeal provisions would not apply to them (clauses 3(2), 7);
- create certified launch and re-entry sites, and designated sites declared by the Governor in Council on federal land, with zoning powers over nearby land (clauses 10, 11);
- let the Minister indemnify an owner or operator held liable to third parties, require owners and operators to indemnify the Government of Canada for third-party claims including claims under the Liability Convention, make regulations on financial responsibility, and exempt a person from financial liability or lower the minimum financial responsibility in the public interest (clauses 5, 8, 12, 13);
- extend the Minister's emergency directions to stopping a launch or re-entry (clause 6).

The summary gives no insurance amounts, no penalties and no coming-into-force provisions. The bill also does not license satellites: it concerns launch and re-entry vehicles and sites. A satellite operator would remain under ISED, GAC and the treaties exactly as now, and would meet Bill C-28 only through its launch provider's permit and, if regulations require it, a payload review of the kind TC already performs.

![Figure 9.1](figures/out/fig_L1_09_1_c28_timeline.png)

**Figure 9.1** — Canadian launch authorisation, January 2023 to 1 December 2026: TC's interim approach, the draft application requirements and Bill C-28. Open circles are stages still to come; their positions are schematic, since no dates had been set.

*[Source: TC-2023; TC-LAUNCH-REQ; CA-C28; LOP-C28; dates from `analysis/ch09_regimes.json`; figure `figures/scripts/fig_L1_09_1_c28_timeline.py`]*

An engineer planning a mission for 2027 or 2028 should count the steps still ahead. Before a Canadian launch permit exists, the bill must complete committee study, report stage and third reading in the House, pass the Senate, receive Royal Assent and be brought into force, and the regulations that define which activities need a permit must be made. None of those steps had a date on 1 December 2026. A launch campaign that depends on a domestic site should carry Bill C-28's progress as a schedule risk with a named owner, and EOSAT-1's reference launch (a US rideshare, series baseline) does not depend on it.


### 9.1.4 A possible Canadian Space Act

Bill C-28 covers launch and re-entry. What a Canadian spacecraft does in orbit has no statute of its own: the conditions come through the spectrum licence (Chapters 5 and 12) and, for an imager, the RSSSA (Chapter 7). In October 2026 ISED opened the *Consultation on Legislative and Regulatory Modernization for Space Activities* (SPB-007-26), announced by a news release of 22 October 2026, with comments due by 21 December 2026 [ISED-SPB-007-26; ISED-NR-2026-10-22]. It is a consultation paper. No bill had been introduced on 15 December 2026.

The paper asks about a Space Act that would complement the launch statute. As read on 15 December 2026, its main proposals are these.

- **One licence per mission.** ISED is considering a single licence for a space mission, with requirements written as outcomes over the mission's life (para. 55).
- **Space-operations conditions leave the spectrum licence.** Debris mitigation, collision avoidance and end-of-life disposal would be requirements of the Act, and spectrum licences would deal with spectrum management only (paras 40–41, 78).
- **Liability, insurance and indemnification.** The paper proposes clear authority to impose such requirements on operators (para. 66), which would close the in-orbit gap that Chapter 10 describes.
- **Remote sensing.** Under the comprehensive option the activities now regulated by the RSSSA would come under the new Act; under a targeted option the RSSSA would stay (paras 38, 51).
- **Transition.** The existing processes under the *Radiocommunication Act* and the RSSSA continue until the new regulations and licensing policies have been consulted on and set up, with grandfathering and phasing-in under consideration (paras 43–44).

For a mission planned today the consultation changes no filing, date or condition in this book. It is carried, like Bill C-28, as pending law in the risk register. A mission that would be licensed late in the decade should expect that its debris, collision-avoidance, insurance and remote-sensing obligations may arrive through one mission licence, and should keep the evidence for them (Chapters 7, 10 and 12) in a form that does not depend on which licence asks for it.

*[Source: ISED-SPB-007-26, as read on 15 December 2026; ISED-NR-2026-10-22]*

---

## 9.2 The United States

A US small satellite meets three federal regulators: the Federal Aviation Administration (FAA) for the launch, the Federal Communications Commission (FCC) for the radio station on board, and the National Oceanic and Atmospheric Administration (NOAA) if it images the Earth. A non-US satellite launched from the US meets only the first of these directly, through its launch provider.

### 9.2.1 FAA launch licensing and payload review

The FAA licenses launch and re-entry under 14 CFR Part 450 [US-14CFR450]. The licence is held by the launch operator. A payload customer meets the FAA in two places.

**Payload review (§450.43).** The FAA issues a favourable payload determination if the applicant, payload owner or operator has obtained all required licences, authorisations and permits, and if the launch would not jeopardise public health and safety, safety of property, US national security or foreign policy interests, or international obligations of the United States. The FAA does not make the second determination for aspects of payloads subject to FCC or Department of Commerce regulation, or for US Government payloads. It consults the Department of Defense, the Department of State and other agencies, may review a class of payloads in advance, and lets a payload owner or operator request the review itself. The information required for a payload includes its name or class and function; physical dimensions, weight, composition and any hosted payloads; owner and operator; foreign ownership; and hazardous materials.

The carve-out has the same structure as TC's: the launch regulator stays out of matters that another agency licenses, and checks only that those licences exist. For a Canadian payload on a US launch, "all required licences" means the Canadian ones: ISED's space station licence, GAC's RSSSA licence and any export permits (Chapter 8). The FAA's consultation with the Department of State on foreign policy and international obligations (§450.43(e)(2)) applies to every payload, a foreign imaging payload included; the payload customer does not see that consultation and should allow time for it in the schedule.

**Financial responsibility (Part 440).** The launch operator carries third-party liability insurance in an amount the FAA sets from a maximum probable loss (MPL) determination, capped at the lesser of $500 million or the maximum available at reasonable cost, and the policy protects the licensee's customers and their contractors as additional insureds [US-14CFR440 §440.9]. Every customer also signs a reciprocal waiver of claims (§440.17). Chapter 10 develops both, including what MPL means numerically for a satellite like EOSAT-1.

*[Source: US-14CFR450 §450.43, eCFR current to 22 October 2026; US-14CFR440]*

### 9.2.2 The FCC: streamlined small satellites and the five-year rule

The FCC licenses non-federal space stations under 47 CFR Part 25 (commercial), Part 5 (experimental) and Part 97 (amateur). For small satellites it created a streamlined process in 2020, now §25.122 [US-47CFR25]. An applicant may use it if it can certify every criterion in paragraph (c) for every space station, and the application may cover at most ten space stations (paragraph (b)). Table 9.1 groups the fourteen certifications by what kind of evidence each needs.

**Table 9.1** — The streamlined small-satellite certifications of 47 CFR §25.122(c), grouped by the evidence an engineer must produce.

| Group | Certification (paragraph) | Evidence |
|---|---|---|
| Orbit and life | Non-geostationary only (1); total in-orbit lifetime six years or less (2); deployed at or below 600 km, or carrying propulsion able to perform collision avoidance and de-orbit manoeuvres (3) | Lifetime analysis under stated solar activity; propulsion design |
| Identification and tracking | Unique signal-based telemetry marker (4); 10 cm or larger in smallest dimension (11) | Telemetry frame definition; mechanical drawing |
| Debris | No operational debris released (5); probability of accidental explosion assessed and limited (6); collision probability with objects of 10 cm or larger 0.001 or less (7); disposal by re-entry with a probability of human casualty of zero (8); probability of disabling collision with small debris 0.01 or less (13) | Debris assessment with NASA software or higher fidelity; passivation plan |
| Mass | 180 kg or less including propellant (12) | Mass budget |
| Spectrum | Compatible with existing operations, not materially constraining future entrants (9); ground command can make the station cease transmissions immediately (10) | Interference analysis; transmitter-control design and test |
| Operations | Review and act on conjunction warnings (14) | Operations procedure |

*[Source: US-47CFR25 §25.122(b)–(c), eCFR current to 22 October 2026]*

Paragraph (d) adds narrative items: a system description, the public interest, spectrum sharing, transit through orbits of inhabited spacecraft, collision-risk characteristics, tracking and registration with the 18th Space Control Squadron, manoeuvre and de-orbit design, any proximity operations, a demonstration that the probability of successful disposal is 0.9 or greater (unless drag would limit a failed satellite's lifetime to less than 25 years), and related FCC filings.

Paragraphs (c)(2) and (c)(8) are stricter than they look. Paragraph (c)(2) limits the *total* in-orbit lifetime, from deployment to re-entry, to six years: mission time plus post-mission decay. Paragraph (c)(8) asks for a casualty probability of *zero* as computed by NASA's software, which is a demise requirement. A spacecraft that meets the 1:10 000 casualty criterion common to most regimes but leaves some fragments that reach the ground does not qualify for the streamlined process; it can still be licensed through the standard Part 25 process, at greater cost in time.

**The five-year rule.** The FCC's Second Report and Order on orbital debris (FCC 22-74, adopted 29 September 2022) set a five-year limit for post-mission disposal in LEO below 2 000 km, applicable to space stations licensed under Parts 5, 25 and 97 and to those granted US market access, and binding on satellites launched after 29 September 2024 [US-FCC-22-74]. The codified rule, §25.283(e), says that a space station ending its mission in or passing through LEO below 2 000 km and planning disposal by uncontrolled re-entry must complete disposal as soon as practicable and no later than five years after the end of the mission, where the end of mission is the time the spacecraft can no longer perform collision-avoidance manoeuvres (or, for a spacecraft without that capability, the completion of its primary mission) [US-47CFR25 §25.283(e)]. Section 25.283(c) also requires stored energy to be discharged at the end of the mission.

The FCC rule is written in the same shape as ISED's decision D10 (Chapter 12), with one difference in the clock: ISED counts from the end of operational life, the FCC from loss of collision-avoidance capability. For a propulsive satellite such as EOSAT-1, which keeps manoeuvring until its disposal burns are complete, the two clocks start at nearly the same time.

### 9.2.3 NOAA's remote-sensing tiers

NOAA licenses private remote-sensing space systems operated by US persons under 15 CFR Part 960, rewritten by the final rule of 20 May 2020, effective 20 July 2020 [US-NOAA-2020]. Its central idea is a tier assigned within seven days of a complete application, after consultation with the Departments of Defense and State as appropriate [US-15CFR960 §960.6]:

- **Tier 1**, if the system can collect unenhanced data substantially the same as unenhanced data already available from entities or individuals not licensed under Part 960, such as foreign sources;
- **Tier 2**, if substantially the same data are available only from Part 960 licensees;
- **Tier 3**, if the data are not substantially the same as any already available from domestic or foreign sources.

"Unenhanced data" means the instrument's output, unprocessed or preprocessed (rectified, registered and calibrated), but not conclusions or combinations with other data (§960.4). Conditions grow with the tier, and a system moves to a lower-numbered tier when foreign capability catches up. The 2020 rule also sets a 60-day decision period [US-NOAA-2020].

The tier logic is a comparison with the market, where Canada's RSSSA (Chapter 7) is a licence for any system regardless of what others sell. For EOSAT-1's class of data, four visible and near-infrared bands at 33.39 m ground sample distance (NUMBERS.md H1), the comparison would be made against medium-resolution multispectral data already distributed freely by government missions outside the US. An applicant would have to name those comparators and show that EOSAT-1's unenhanced data are substantially the same; on that showing the system would be Tier 1, the lightest. The book's reasoning here is a worked application of §960.6, not a NOAA determination.

*[Source: US-NOAA-2020; US-15CFR960 §§960.4, 960.6, eCFR current to 22 October 2026]*

---

## 9.3 The United Kingdom

### 9.3.1 Two Acts and a regulator

The UK regulates space activity through two statutes, administered since 2021 by the Civil Aviation Authority (CAA) as regulator [UK-CAA-SPACE; UK-CAA-CAP2602]:

- the **Space Industry Act 2018** (SIA) applies to spaceflight activities and spaceports **in** the UK, by UK or overseas operators; s. 3 prohibits carrying out spaceflight activities in the UK or operating a spaceport except under a licence [UK-SIA];
- the **Outer Space Act 1986** (OSA) applies to UK nationals and UK companies launching or procuring the launch of a space object, operating a space object, or carrying out any activity in outer space, wherever carried on, except activities in the UK that need SIA authorisation (s. 1, as amended in 2021) [UK-OSA].

A single application may cover related activities under both, for example a UK company procuring an overseas launch (OSA) of a satellite operated from the UK (SIA) [UK-CAA-CAP2602]. The UN's 2025 schematic overview of national frameworks still lists the UK Space Agency in the UK entry [UN-NATFW-25], an instance of why every regulatory statement carries its date and primary source (Chapter 1).

The CAA issues four licence types under the SIA (launch and return, range control, orbital operator, spaceport) and the orbital operator licence under either Act, plus "large rocket" permissions under the Air Navigation Order for suborbital rockets [UK-CAA-CAP2602; UK-CAA-SPACE].

### 9.3.2 Process, time and fees

CAP2602, *Space licensing in the UK* (September 2025), sets the CAA's minimum assessment times from acceptance of a full application to grant: 6 months for an orbital licence, 12 months for novel or complex orbital missions, 9 months for launch and spaceport licences and 6 months for range licences. Orbital applications and their evidence must arrive at least 6 months before the desired licence date, or 12 months for a novel or complex activity, to be confirmed in pre-application engagement, which the CAA strongly encourages but does not require. The clock stops while the CAA waits for missing information. The process has an initial screen (meeting within 6 weeks), a full assessment of up to 16 weeks, a 4-week statutory consultation and the consent of the Secretary of State, delegated to the UK Space Agency for orbital licences [UK-CAA-CAP2602].

The orbital operator licence carries a non-refundable application fee of £6 500. Separate entities each need a licence and pay their own fee (for example, one operating a satellite and another procuring its launch), while a joint SIA and OSA licence for one entity is one charge. Launch, spaceport and range licences carry no fee at present, though charges are planned [UK-CAA-CAP2602].

The licence tests are national security, national interest, international obligations, financial and technical resources, and fit and proper persons, with safety and environment added for some licence types. Orbital debris is assessed under the international-obligations test, which refers to the IADC guidelines [UK-CAA-CAP2602; IADC-R4]. A launch or spaceport applicant prepares a safety case and an assessment of environmental effects; an orbital applicant usually does not need a safety case unless the mission is complex.

*[Source: UK-CAA-CAP2602, September 2025]*

### 9.3.3 Insurance, liability and indemnity

The UK is the only one of the three regimes that sets an in-orbit insurance figure. For launch procurement outside the UK and for standard orbital operations outside the UK under the OSA, the CAA's baseline is €60 million, as both insurance requirement and indemnity limit; higher-risk missions may be asked for more. For low-risk missions under the OSA the insurance requirement may be waived, but the €60 million indemnity remains. Launch-phase requirements under the SIA are set by the CAA's Modelled Insurance Requirement [UK-CAA-INS].

The statutes behind those figures are short. Under the OSA, a licensee indemnifies the Government against claims arising from its licensed activities, subject to any limit in the licence (s. 10) [UK-OSA]. Under the SIA, an operator is strictly liable for injury or damage caused in the UK by its craft or anything falling from it (s. 34), must indemnify the Government and listed bodies against claims (s. 36), and the Secretary of State may indemnify the licensee for liability above its insured amount and must indemnify the claimant for any amount cut off by a regulatory liability cap (s. 35) [UK-SIA]. The *Space Industry (Indemnities) Act 2025*, in force since 18 February 2026, changed s. 12(2) of the SIA so that every operator licence **must** specify a limit on the licensee's s. 36 liability, where before it **may** [UK-SIA-IND-25]. A UK licensee's exposure to the Government is now capped in every SIA licence by law.

Chapter 10 compares these figures with EOSAT-1's expected third-party loss.

---

## 9.4 The European Union and its member states

Space activities in the EU are authorised today by member states under their national laws. On 25 June 2025 the European Commission proposed a Regulation on the safety, resilience and sustainability of space activities in the Union, the "EU Space Act" (COM(2025) 335, procedure 2025/0335(COD)) [EPRS-EUSPACEACT]. As described in the European Parliament's research briefing of September 2025, the proposal would:

- apply from 1 January 2030 (with a later date for certain assets whose critical design review closes soon after entry into force), and exclude space assets launched before 2030 and objects used exclusively for defence or national security;
- require EU space operators to hold an authorisation from a member state after a technical assessment, and require third-country providers offering space services or space-based data in the EU to be registered and to designate a legal representative in the EU;
- set rules on trackability, debris mitigation and re-entry; require spacecraft to subscribe to a collision-avoidance service, follow orbital traffic rules and remain manoeuvrable, and require propulsion on constellation satellites;
- register every space operator in a Union Register of Space Objects run by the EU Agency for the Space Programme (EUSPA);
- adapt conditions for research and education institutions and small enterprises, with a partial exemption from the spacecraft rules for research and education spacecraft.

On the briefing's date the file was before the Parliament's Committee on Industry, Research and Energy and the Council's working party on space. Its later progress was not verified for this edition, and the text may change substantially before adoption; treat every detail above as the proposal of June 2025.

For a Canadian university, the third-country provisions mean that a non-EU operator selling data into the EU could fall within the Act, although an open, free data policy such as EOSAT-1's (E-3) is a different case from a commercial service and would need to be read against the final text. The education carve-out signals that the EU intends a lighter regime for university satellites, which is the class this book is written for.

ESA, as an agency, applies its own *Space Debris Mitigation Requirements* to its missions [ESA-SDM-REQ]; they bind ESA projects through contracts and do not apply to operators generally; Chapter 12 uses them as a comparator. National laws of member states (France's 2008 space operations act is the usual example) were not verified for this edition and are not described.

*[Source: EPRS-EUSPACEACT, September 2025]*

---

## 9.5 Comparing regimes and choosing where to license

### 9.5.1 What is compared

Choosing a licensing jurisdiction is rarely free. An operator is licensed where it is established: Canada licenses Canadian operators, the UK's OSA reaches UK nationals and companies, and the US agencies license US persons. A team chooses its jurisdiction mostly by choosing which legal entity operates the satellite, and sometimes by choosing where to launch. The comparison is still worth making, for three reasons: international teams do have a choice of operating entity; the launch site brings its own regime into play whatever the operator's nationality; and the design must satisfy the strictest regime it will meet.

![Figure 9.2](figures/out/fig_L1_09_2_regime_matrix.png)

**Figure 9.2** — Regime comparison for a small LEO Earth-observation satellite, as of 1 December 2026. Darker cells mark a heavier or less certain burden for EOSAT-1, in the book's judgement; the text of each cell cites the instrument.

*[Source: ISED-CPC-2-6-02; CA-RSSSR; TC-LAUNCH-REQ; ISED-SMSE-009-26; US-47CFR25; US-15CFR960; US-14CFR450; UK-CAA-CAP2602; UK-CAA-INS; figure `figures/scripts/fig_L1_09_2_regime_matrix.py`]*

Table 9.2 sets out the comparison as text, with the numbers an engineer plans against.

**Table 9.2** — Regimes compared for a small LEO Earth-observation satellite, as of 1 December 2026.

| Aspect | Canada | United States | United Kingdom |
|---|---|---|---|
| Satellite radio licence | ISED space station licence; 126-day service standard (CPC-2-6-02) | FCC Part 25, streamlined under §25.122 for ≤10 stations; Parts 5, 97 | ITU filing through the UK administration; national spectrum authorisation (not covered here) |
| Remote sensing | RSSSA operating licence; 180-day decision (RSSSR s. 7) | NOAA Part 960, Tiers 1–3 by market availability | Assessed within the CAA orbital licence |
| Launch | TC authorisation under the *Aeronautics Act* (interim; Bill C-28 at committee) | FAA Part 450 licence held by launch operator; §450.43 payload review | SIA launch licence from the UK; OSA for a UK person procuring a launch abroad |
| LEO disposal | 5 years after end of operational life, ≥90 % probability (SMSE-009-26 D10, D11), binding for launches from 2028 | 5 years after end of mission (§25.283(e); FCC 22-74) for launches after 29 September 2024 | IADC guidelines through the international-obligations test |
| Casualty risk | Stated in the RSSSA disposal plan (Schedule 1 item 12); 1 × 10⁻⁴ for launch (TC) | Zero for the streamlined route (§25.122(c)(8)) | Not stated in CAP2602 for orbital licences |
| In-orbit third-party insurance | None found in the instruments reviewed | None among the §25.122 certifications | €60 m baseline under the OSA; waiver possible for low-risk missions |
| Indemnity to the State | Required from launch operators (TC); no general instrument found for satellite operators | Launch: Part 440 regime; satellite: not in §25.122 | OSA s. 10; SIA s. 36, limit stated in every SIA licence since February 2026 |
| Fee | ISED fees page, 2026–27: $327.13 minimum per assigned band a year (Chapter 5 §5.3.5) | Not quantified here | £6 500 per orbital licence |
| Lead time before launch | ISED application 186 days; RSSSA application 240 days (NUMBERS.md H5) | NOAA decision 60 days; FAA MPL determination 90 days after a complete request | 6 months (181 days) standard; 12 months (365 days) novel |

*[Source: as cited in each cell; lead times from `analysis/ch09_regimes.py` block C, taking the licence date as T-0 = 2026-08-20]*

### 9.5.2 Back-scheduling the lead times

Each regime's decision period is turned into a latest submission date by counting back from the date the authorisation must exist. With the authorisation needed at launch, T-0 = 2026-08-20 (`orbit.yaml t0_epoch`), the latest submission for a period of $m$ calendar months is the same day of the month $m$ months earlier, and for a period of $n$ days is

$$
t_{\mathrm{submit}} = t_{\mathrm{need}} - n .
$$

For the UK's standard 6-month orbital assessment this gives 2026-02-20 (181 days before T-0), and for a novel mission 2025-08-20 (365 days). Canada's dates come from Chapter 5 and Chapter 7: the ISED application by 2026-02-15, which allows the 126-day service standard to end 60 days before launch so that the licence can be made operational under N2, and the RSSSA application by 2025-12-23, which allows the 180-day decision period to end by the same date. On the US side, a NOAA decision taking the full 60 days would need a complete application by 2026-06-21, and an FAA MPL determination taking its full 90 days would need a complete request by 2026-05-22; both of those fall to the launch operator or the US licensee, not to a Canadian payload customer.

The check is in the day counts. Six calendar months back from 20 August is 20 February, 181 days because February 2026 has 28 days; twelve months back is 365 days because the interval contains no 29 February. Date arithmetic of this kind is where licensing schedules go wrong, and `analysis/ch09_regimes.py` prints both routes.

The comparison shows that Canada's RSSSA licence, at 240 days, is the longest single lead time for EOSAT-1, longer than a novel UK orbital licence would be at the minimum assessment time. Chapter 14 treats it as the critical item of EOSAT-1's regulatory calendar.

### 9.5.3 A documented trade

When a team does have a choice, for instance a Canadian–UK student mission that could be operated by either partner, the choice should be recorded as a trade study with stated criteria and weights. Table 9.3 shows the method for EOSAT-1 as the question "if EOSAT-1 could be licensed in any of the three jurisdictions, which fits best?". The scores from 1 (poor) to 5 (good) are the book's judgement from §§9.1–9.4 and Table 9.2; the weights are assumed.

**Table 9.3** — Licensing-jurisdiction trade for EOSAT-1. Scores are the book's judgement; weights are assumptions.

| Criterion | Weight | Canada | US | UK |
|---|---|---|---|---|
| Operator eligibility without creating a new legal entity | 0.30 | 5 | 1 | 1 |
| Fit of the debris and casualty evidence already held | 0.20 | 4 | 2 | 4 |
| Insurance and indemnity burden | 0.15 | 4 | 4 | 2 |
| Lead time and fees | 0.15 | 3 | 4 | 3 |
| Regulatory certainty on 1 December 2026 | 0.20 | 3 | 4 | 4 |
| **Weighted score** | 1.00 | **3.95** | **2.70** | **2.65** |

*[Source: `analysis/ch09_regimes.py` block F]*

The weighted score of jurisdiction $j$ is

$$
S_j = \sum_k w_k s_{jk}, \qquad \sum_k w_k = 1 ,
$$

with $w_k$ the weight of criterion $k$ and $s_{jk}$ the score. The eligibility criterion dominates, because a Canadian university operating its own satellite is eligible in Canada and not, without a partner entity, in the other two. The sensitivity check removes that criterion entirely and rescales the other weights to sum to one. Canada still ranks first, narrowly (3.50 against 3.43 for the US and 3.36 for the UK), because its debris evidence and absence of an in-orbit insurance requirement offset its weaker regulatory certainty. A trade whose answer depended on one disputed score would need more work; this one does not, and the record shows why.

---

## 9.6 What the launch provider asks of the payload

The launch provider holds the launch licence and carries the risk that a payload without its own authorisations delays or stops a launch with dozens of other customers on board. Its payload user's guide and launch services agreement therefore ask every customer for a licensing evidence package, usually on a schedule that runs from contract signature to a final confirmation shortly before integration. The detail is the subject of V2, *Launch Interfaces and Procurement*; Table 9.4 lists what the package contains for EOSAT-1 and which regulation each item answers.

**Table 9.4** — EOSAT-1's licensing evidence package for the launch provider.

| Item | Content | Answers | Held by EOSAT-1 on 1 December 2026 (the book's scenario) |
|---|---|---|---|
| Payload description | Name, function, dimensions (0.100 × 0.226 × 0.366 m), wet mass 12.378 kg, composition, hazardous materials (0.378 kg of solid iodine in the electric thruster, Li-ion battery); no pressure vessel (the iodine reservoir stays below 12 kPa even at the melting point, S5 Chapter 16) | 14 CFR §450.43(i); TC-LAUNCH-REQ §3.4 | Configuration data, `geometry.yaml`, `prop.yaml` |
| Owner, operator and foreign ownership | Canadian university (E-2) | §450.43(i)(1)(iii)–(iv) | E-2 |
| Spectrum authorisation | ISED space station licence; ITU filing reference | §450.43(a)(1) "all required licences" | Chapter 5; Article 21 finding open (E-5) |
| Remote sensing authorisation | RSSSA operating licence | §450.43(a)(1) | Chapter 7 |
| Export authorisation | Permit or exemption record for shipment to the US launch site | Provider's contract; CA-EIPA | Chapter 8 |
| Orbit, lifetime and disposal | Delivery orbit, disposal plan, lifetime 4.95 yr natural (mean), 4.17 yr after disposal (solar minimum) | §450.43(i); TC §3.4 | NUMBERS.md H4; Chapter 12 |
| RF inhibits and timers | No transmission before the deployment timer expires; inhibits | CDS-14.1; provider's guide | O1 and V2; first-transmission finding owned by V2 (series baseline) |
| Casualty expectation | Uncontrolled re-entry, 2.686 × 10⁻⁵ screening value | RSSSA Schedule 1 item 12; provider's guide | Chapter 12 screening; L2 owns the final value (E-6) |

*[Source: US-14CFR450 §450.43; TC-LAUNCH-REQ; CDS-14.1; EOSAT-1 configs; NUMBERS.md H4; analysis/ch10_insurance_mpl.json]*

The launch provider does not judge whether EOSAT-1's licences are adequate; it asks for them and passes them to its own regulator. A missing or delayed licence is a schedule risk to the provider and to every other customer on the flight, so the launch agreement can be expected to set a date by which the authorisations must be shown, with a remedy if they are not (§10.7). The engineer's task is to make the evidence package a controlled deliverable with dates in the project schedule, owned by the compliance engineer (Chapter 11).

---

## 9.7 Worked example: EOSAT-1 licensed elsewhere

### 9.7.1 Inputs

EOSAT-1 is licensed in Canada (E-2). This example asks what would change if the same spacecraft, unchanged, were licensed in the US or the UK. The inputs and their sources are:

- dimensions 0.100 × 0.226 × 0.366 m (`geometry.yaml` bus `size_m`), so a smallest dimension of 10.0 cm;
- wet mass 12.378 kg (`prop.yaml`: 12.0 kg dry allocation plus 0.378 kg of iodine);
- altitude 513 km (`mission.yaml`), a single iodine electric thruster with two neutralisers and 336.6 m/s usable above its residual (`prop.yaml`; S5 Chapter 10);
- lifetimes from NUMBERS.md H4: natural decay 4.95 yr (mean activity) and 14.15 yr (solar minimum); residual life after the disposal burn 1.46 yr and 4.17 yr;
- active phase 2 years (`prop.yaml` Δv budget) and design life 3 years (`eps.yaml design_life_years`; series baseline);
- worst Article 21 excess at NOMINAL power, 24.8 dB on the SAFE rung (NUMBERS.md H3);
- casualty expectation from Chapter 12's screening run of SpaceCDF's `reentry_casualty()`, 2.686 × 10⁻⁵ (one in 37 224), on an assumed component list (L2 owns the final value, E-6);
- the data class: four VNIR bands, 33.39 m GSD (H1), released openly (E-3).

### 9.7.2 Method

For the FCC, test each numerical certification of §25.122(c) and identify the evidence the others need. The only derived quantity is the total in-orbit lifetime, from deployment to re-entry, for a satellite that holds its altitude by drag make-up during an active phase of length $T_a$ and then performs its disposal burn:

$$
T_{\mathrm{orbit}} = T_a + T_{\mathrm{res}} ,
$$

where $T_{\mathrm{res}}$ is the residual lifetime after disposal. The approximation treats the altitude as constant during the active phase, which `prop.yaml`'s drag make-up line (7.6 m/s per year at the design density) is sized to achieve. If the disposal burn fails, $T_{\mathrm{orbit}}$ is the natural decay time from 513 km. For NOAA, apply §960.6 to the data class. For the UK, apply CAP2602's process and the €60 million baseline.

### 9.7.3 Results

Table 9.5 sets each numerical certification beside EOSAT-1's value.

**Table 9.5** — EOSAT-1 against the numerical certifications of 47 CFR §25.122. Values from `analysis/ch09_regimes.py`.

| Certification | EOSAT-1 | Limit | Result |
|---|---|---|---|
| (b) number of space stations | 1 | ≤ 10 | meets |
| (c)(2) total lifetime, 2-yr active phase, solar minimum | 6.17 yr | ≤ 6 yr | **fails** |
| (c)(2) total lifetime, 3-yr design life, solar minimum | 7.17 yr | ≤ 6 yr | **fails** |
| (c)(2) total lifetime, 3-yr design life, mean activity | 4.46 yr | ≤ 6 yr | meets |
| (c)(2) failed disposal, natural decay, solar minimum | 14.15 yr | ≤ 6 yr | fails |
| (c)(3) altitude, or propulsion for avoidance and de-orbit | 513 km; propulsion fitted | ≤ 600 km, or propulsion | meets on both |
| (c)(7) collision probability, objects ≥ 10 cm | not yet computed | ≤ 0.001 | evidence missing |
| (c)(8) casualty probability | 2.686 × 10⁻⁵ | 0 | **fails** |
| (c)(9) compatibility with existing operations | PFD 24.8 dB above Table 21-4 at NOMINAL | compliant | **fails until E-5 is ruled** |
| (c)(10) cease transmissions on command | `TTC_PA_OFF`, `TTC_BEACON_TX_OFF` | required | meets (Chapter 6) |
| (c)(11) smallest dimension | 10.0 cm | ≥ 10 cm | meets, with zero margin |
| (c)(12) mass including propellant | 12.378 kg | ≤ 180 kg | meets (6.9 % of the limit) |
| (c)(13) disabling small-debris collision | not yet computed | ≤ 0.01 | evidence missing |

*[Source: US-47CFR25 §25.122; inputs as listed in §9.7.1; `analysis/ch09_regimes.json`]*

Three certifications fail and two lack evidence. The lifetime failure is the instructive one. With the 4.17-year residual life at solar minimum, the active phase may last at most

$$
T_{a,\max} = 6 - 4.17 = 1.83\ \mathrm{yr}
$$

for the total to stay within six years. EOSAT-1's two-year active phase overshoots by 0.17 yr, and its three-year design life by 1.17 yr. At mean solar activity the totals (3.46 and 4.46 yr) pass. The casualty criterion fails because the screening finds 0.325 kg of fragments surviving to the ground; only a design for demise, or a DAS run that shows every fragment demising, would meet a zero criterion. The Article 21 excess fails (c)(9) for the reason Chapter 4 explains.

EOSAT-1 would therefore be licensed by the FCC through the standard Part 25 process, if at all, and the disposal plan would have to show the five-year rule of §25.283(e) met at solar minimum, which it is, by 0.83 yr (NUMBERS.md H4). The FCC's own five-year rule is met; its streamlined process's six-year total is not. The difference is that the five-year rule counts only post-mission time, while the streamlined process counts the whole life.

**NOAA.** On the reasoning of §9.2.3, EOSAT-1's unenhanced data are of a class already available free from non-US government missions, which would place it in Tier 1 if the applicant evidences the comparison with named sources.

**UK.** A UK operating entity would apply for an orbital operator licence under the OSA (the satellite is operated from outside the UK in this scenario) at least 6 months before the licence date, 2026-02-20 for T-0, paying £6 500. Its standard-mission insurance would be €60 million unless the CAA waived it as low-risk, with the €60 million indemnity remaining in either case. The debris case would be assessed against the IADC guidelines, which EOSAT-1 meets by natural decay even at solar minimum (14.15 yr against 25 yr).

### 9.7.4 Sanity checks

- **Limiting case.** If the disposal burn were not performed, the total lifetime would be the natural decay time; the table shows 14.15 yr at solar minimum, which must exceed the disposal case (6.17 yr), and does.
- **Second route.** The lifetime sum is checked by direct addition in the script (2.0 + 4.17 = 6.17 yr) and against Chapter 13's operations calendar, which places re-entry at solar minimum on 2032-11-04, 6.21 yr after T-0 when its decommissioning date (2028-09-03) is used as the start of the residual life. The 0.04 yr difference is the 14 days between end of operations and decommissioning in that calendar.
- **Mass and dimension.** The 12.378 kg wet mass is 6.9 % of the 180 kg limit (ratio 0.0688); the 10.0 cm smallest dimension equals the 10 cm limit exactly, so a drawing tolerance or a protrusion convention could matter, and the application would cite the CubeSat envelope dimension.
- **Casualty value.** Chapter 10 recomputes the casualty area by a second implementation (1.919 m² against SpaceCDF's 1.9189 m²) and checks that it exceeds the 0.36 m² human-area floor times the number of counted fragments (5 counted pieces × 0.36 m² = 1.80 m²).

### 9.7.5 Design-review finding L1-DR-12

**Finding.** With the configured disposal plan (one manoeuvre to a 513 × 390 km orbit at end of mission), EOSAT-1's total in-orbit lifetime at solar minimum is 6.17 yr with the two-year active phase and 7.17 yr with the three-year design life, and its screening casualty expectation is 2.686 × 10⁻⁵, non-zero. It would not qualify for the FCC streamlined process (§25.122(c)(2), (c)(8)) and would not meet a six-year total-lifetime condition in any regime that adopts one. It meets every rule that binds it as a Canadian-licensed satellite.

**Options.**

1. Accept: EOSAT-1 is licensed in Canada, where neither criterion applies. Record the finding so that a change of operator or a US partner's involvement re-opens it. No cost.
2. Dispose earlier or lower: a disposal perigee of 386.5 km gives a 4.0-year residual life at solar minimum for 35.31 m/s impulsive (Chapter 12), which would allow a 2.0-year active phase within six years. The 0.99 m/s increase over the 34.32 m/s plan is 13 more 20-minute arcs and about 1.1 g of iodine for thrust; the iodine thruster carries it easily, so capability is no longer the constraint on this option, while the thruster's start cycles and the month-long campaign are (S5, Chapters 10 and 16). The campaign itself, about 30 days, adds 0.08 yr to the total in-orbit lifetime that these figures do not yet include.
3. Design for demise: replace the surviving items (steel wheel rotors, battery cans, glass optics) with demisable alternatives where they exist; the casualty value is L2's to recompute (E-6).

**Recommendation for the author.** Option 1, with the finding kept open in the compliance register (Chapter 11, item C-15) until L2's casualty analysis is available.

---

## 9.8 How you know you are compliant

The verification methods for a regime comparison are the same as for any regulatory requirement (Chapter 1): analysis for the numerical criteria, inspection of the instrument for the procedural ones, and a record of the filing. For this chapter's material:

- **Numerical criteria** (lifetime, casualty probability, collision probability, dimensions, mass, PFD) are verified by analysis with the regulator's accepted tool where one is named (NASA's debris software for the FCC; DAS, DRAMA or MASTER for ISED, Chapter 12) and recorded with the inputs and the solar-activity assumption.
- **Procedural requirements** (lead times, fees, insurance evidence, indemnity) are verified by inspection of the dated instrument, with the version and the date read recorded in the compliance register. A rule whose "as of" date is more than twelve months old is re-read before it is relied on (TOOLS.md §2.3).
- **Pending law** (Bill C-28 at committee since 26 November 2026; ISED's Space Act consultation, closing 21 December 2026; ISED's 2 GHz framework, intended for spring 2027; the EU Space Act) is carried in the risk register, with a named owner who checks its status at each review.
- **The launch provider's evidence package** is verified by the provider's acceptance, recorded as a dated deliverable.

---

## Summary

A small satellite meets a launch regime through its launch provider and a satellite regime through its operator. In Canada, launch is authorised case by case under the *Aeronautics Act* against TC's draft requirements (version 0.4, April 2025), which carve ISED and GAC matters out of the payload review, require launch-phase insurance naming the Government of Canada and an operator indemnity, and set a 1 × 10⁻⁴ collective risk per launch. Bill C-28 would give launch a statute and the Minister powers over indemnity and financial responsibility; on 1 December 2026 it had passed second reading and been referred to committee, 219 days after first reading.

In the US, the FAA reviews payloads under §450.43 while leaving FCC and Commerce matters to those agencies; the FCC's streamlined process (§25.122) asks for fourteen certifications including a total in-orbit lifetime of six years or less and a zero casualty probability, and its five-year post-mission disposal rule (§25.283(e)) binds satellites launched after 29 September 2024; NOAA assigns remote-sensing systems to tiers by whether the same data are already available elsewhere. In the UK, the CAA licenses under the SIA for activities in the UK and the OSA for UK persons abroad, with a 6-month minimum assessment for orbital licences (12 months if novel), a £6 500 fee, a €60 million insurance and indemnity baseline under the OSA and, since February 2026, a mandatory liability limit in every SIA licence. The EU's proposed Space Act (June 2025) would apply from 2030.

Tested against the US streamlined criteria, EOSAT-1 fails three (total lifetime at solar minimum, 6.17 yr; non-zero casualty probability, 2.686 × 10⁻⁵; the Article 21 excess) and lacks evidence for two, while meeting every rule that binds it in Canada. A documented trade ranks Canada first for EOSAT-1 (3.95 against 2.70 and 2.65), and still first if operator eligibility is given no weight.

---

## Problems

**9.1** Check EOSAT-1 against every certification of 47 CFR §25.122(c), using the inputs of §9.7.1, and list the evidence it lacks. For each failed criterion, give the EOSAT-1 value and the limit.

**9.2** A UK company operates two identical satellites and a second UK company procures their launch abroad. Using CAP2602's fee rules, compute the total application fees (a) if the operator holds one orbital licence covering both satellites, and (b) if each satellite is licensed separately. Ignore the refund scheme for multiple identical licences.

**9.3** Transport Canada's payload review excludes aspects of payloads regulated by ISED or GAC, and the FAA's excludes aspects regulated by the FCC or the Department of Commerce. Explain why both regimes are built this way, name the documents each launch regulator still expects to see for EOSAT-1, and state how many days before an authorised launch activity TC wants the operator's insurance evidence and signed indemnity.

**9.4** Trace Bill C-28 from first reading to the stage reached on 1 December 2026. Compute the days between first and second reading, and list, in order, the steps that remain before a Canadian launch permit could be issued.

**9.5** Recompute the jurisdiction trade of Table 9.3 with the eligibility criterion removed and the other four weights rescaled to sum to one. Give the three scores and say whether the ranking changes.

**9.6** What is the longest active phase EOSAT-1 could have and still meet a six-year total in-orbit lifetime at solar minimum, with the configured disposal manoeuvre? What is it at mean solar activity?

**9.7** For T-0 = 2026-08-20 and the licence needed at T-0, compute the latest submission dates for a UK orbital licence (standard and novel) and compare them with EOSAT-1's ISED and RSSSA application dates. Which is the earliest of the four, and by how many days does it precede the UK standard date?

**9.8** EOSAT-1's launch provider needs an FAA maximum probable loss determination, which the FAA issues within 90 days of a complete request. If the provider's complete request must be in hand by that deadline for a T-0 of 2026-08-20, by what date must EOSAT-1's payload data reach the provider, allowing the provider 30 days to assemble its request?

### Answers

**9.1** Fails: (c)(2) 6.17 yr (2-yr active) and 7.17 yr (3-yr design life) against 6 yr at solar minimum; (c)(8) 2.686 × 10⁻⁵ against zero; (c)(9) PFD excess of 24.8 dB at NOMINAL. Evidence missing: (c)(7) collision probability (≤0.001) and (c)(13) disabling small-debris collision (≤0.01), plus the (d)(9) disposal-probability demonstration is not required because natural decay (14.15 yr) is under 25 years. Meets: (b), (c)(1), (c)(3), (c)(4) (with its telemetry identifier), (c)(10), (c)(11) at 10.0 cm, (c)(12) at 12.40 kg.

**9.2** (a) £13 000 (one orbital licence for the operator, one for the procurer, £6 500 each). (b) £19 500 (two operator licences and one procurer licence).

**9.3** Each launch regulator checks that the licences exist and leaves their substance to the licensing agency, so that one agency decides each question. TC expects the ISED space station licence and the RSSSA licence; the FAA expects "all required licences", which for EOSAT-1 are the same Canadian licences plus any export authorisation. TC wants insurance evidence and the signed indemnity at least 60 days before the authorised activity.

**9.4** First reading 21 April 2026; second reading and referral to the Standing Committee on Transport, Infrastructure and Communities 26 November 2026; 219 days. Remaining: committee study, report stage, third reading in the House, the Senate's stages, Royal Assent, coming into force, and the regulations defining which activities need a permit.

**9.5** Canada 3.50, US 3.43, UK 3.36. The ranking is unchanged, with a margin of 0.07 between Canada and the US.

**9.6** 1.83 yr at solar minimum (6 − 4.17); 4.54 yr at mean activity (6 − 1.46).

**9.7** UK standard 2026-02-20; UK novel 2025-08-20; ISED 2026-02-15; RSSSA 2025-12-23. The earliest is the UK novel date, 184 days before the UK standard date. Of the dates that apply to EOSAT-1 as a Canadian mission, the RSSSA application (2025-12-23) is the earliest, 59 days before the UK standard date.

**9.8** Complete request by 2026-05-22 (T-0 minus 90 days); payload data to the provider by 2026-04-22.

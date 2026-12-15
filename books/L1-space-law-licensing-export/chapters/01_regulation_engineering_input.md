# Chapter 1 — Regulation as an Engineering Input

> **Recommended background.** *Concurrent Spacecraft Design* (D1) Chapters 2 and 3, which survey the regulatory ground in a few pages each, and the ECSS project phases and reviews as D1 presents them. This chapter sets up the method the rest of the book uses: every obligation is found in a dated primary source, written as a verifiable requirement, given an owner and a review gate, and tracked in a compliance register until it closes.

A spacecraft that works perfectly and has no licence does not fly. The launch provider will not integrate it, the ground stations will not track it, and the administration that answers for it internationally will not let it transmit. Regulation therefore belongs in the engineering baseline alongside mass, power and link margin: it sets requirements, it consumes schedule, and it produces numbers that someone has to calculate and defend. This chapter treats it that way. It explains who regulates a Canadian small satellite and under what authority, how the instruments fit together from treaty to licence condition, how to read a regulatory document so that its date and status are clear, and how to turn an obligation into a requirement with a verification method and an owner. The worked example builds the authorisation map for EOSAT-1 and places every filing against the ECSS phases, and in doing so it finds a scheduling conflict between two rules that each look harmless on their own.

This book is an engineering guide to law and regulation. It is not legal advice. Every regulatory statement in it is dated (the reference date for the whole volume is 1 December 2026) and cites the primary government or treaty source by its identifier and version, so that a reader can check whether it still holds. Where a decision belongs to counsel or to a university compliance office, the text says so.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Place any obligation in the hierarchy treaty, statute, regulation, policy or procedure, condition of licence, standard, and say who can change it and how
2. Find, cite and date a primary source, and distinguish it from guidance and commentary
3. Translate an obligation into a verifiable requirement with an owner, evidence and a review gate
4. Map the authorisations a Canadian low-Earth-orbit Earth-observation CubeSat needs onto the ECSS phases 0 to F
5. Explain what "not legal advice" means in practice: which decisions an engineer may take and which go to counsel or a compliance office

---

## 1.1 Why an engineer needs regulation

### 1.1.1 Authorisations on the critical path

Most of the authorisations a small satellite needs have a lead time that is long compared with the time it takes to build the hardware, and several of them can only be applied for once the design is stable enough to describe. Three examples from the Canadian rules in force on 1 December 2026 show the pattern.

- The Department of Innovation, Science and Economic Development (ISED) gives itself 126 calendar days to decide an application for a space station spectrum licence [ISED-CPC-2-6-02, s. 10], and the licence must then be moved from pre-operational to operational status at least 60 calendar days before launch [ISED-N2, condition 9]. The application has to describe the system in enough detail to show compliance with the ITU Radio Regulations, and "simply stating" that the system will comply is not accepted [ISED-CPC-2-6-02, s. 5.1.4].
- A licence under the *Remote Sensing Space Systems Act* is decided within 180 days of a complete application [CA-RSSSR, s. 7], and the application includes design review reports and plans for system disposal, command protection and data protection [GAC-RSSSA-GUIDE].
- The ITU's advance publication of a satellite network, the first international step, should be sent "preferably not later than two years" before the satellite is brought into use [ITU-RR-24, No. 9.1].

Added together and counted back from launch, these rules put regulatory deliverables inside Phases C and D, when the team's attention is on integration and test. D1's Figure 2.3 made the same point with indicative durations; this chapter recomputes it with the dated rules (§1.6).

The first consequence of missing one is usually a launch that does not happen. A launch provider's payload acceptance asks for evidence that the spectrum licence exists (Chapter 9), and a rideshare departs on its date with or without a payload whose paperwork is late. The engineering response is the one used for any other long-lead item: identify it early, schedule it explicitly, and assign an owner.

*[Source: ISED-CPC-2-6-02; ISED-N2; CA-RSSSR; GAC-RSSSA-GUIDE; ITU-RR-24]*

### 1.1.2 Who regulates what in Canada

Canada has no single space agency licensing function. Authority is spread across departments, each acting under its own statute, and a satellite team deals with most of them. Table 1.1 lists them for a Canadian-operated Earth-observation CubeSat as of 1 December 2026.

**Table 1.1** — Canadian authorities a small Earth-observation satellite deals with, as of 1 December 2026.

| Authority | What it authorises or requires | Principal instruments | Chapters |
|---|---|---|---|
| ISED (Spectrum Management and Telecommunications) | Space station spectrum licence; earth station licences in Canada; submits ITU filings for Canada | *Radiocommunication Act*; *Radiocommunication Regulations*; CPC-2-6-02 Issue 7; N2 standard conditions; SMSE-009-26 | 4, 5, 6, 12, 13 |
| Global Affairs Canada (GAC) | Operating licence for a remote sensing space system; export permits | *Remote Sensing Space Systems Act* and Regulations (SOR/2007-66); *Export and Import Permits Act*; Export Control List (SOR/89-202) | 7, 8 |
| Public Services and Procurement Canada (PSPC) | Registration in the Controlled Goods Program to examine, possess or transfer controlled goods | Controlled Goods Program | 8, 11 |
| Transport Canada | Authorisation of launches from Canadian territory (case by case); a launch statute is before Parliament | *Aeronautics Act*; Bill C-28 (first reading 21 April 2026; referred to committee 26 November 2026) | 9 |
| Canadian Space Agency (CSA) | Receives requests to register Canadian space objects with the UN | ISED's CPC-2-6-02 s. 8.8 directs operators to the CSA | 3 |

*[Source: ISED-CPC-2-6-02; ISED-N2; CA-RSSSR; CA-EIPA; CA-ECL; PSPC-CGP; TC-2023; CA-C28]*

The United Nations keeps a schematic overview of national frameworks, compiled from what States report. Its 2025 edition lists for Canada the *Canadian Space Agency Act*, sections 602.43 and 602.44 of the *Canadian Aviation Regulations*, the implementing legislation for the Civil International Space Station Agreement, the RSSSA and its regulations, and the *Radiocommunication Act* [UN-NATFW-25]. It is a useful index. It is also a reminder of why everything must be dated: the same document's entry for the United Kingdom still names the UK Space Agency as the regulator, although the Civil Aviation Authority has carried out that function since 2021 [UN-NATFW-25; UK-CAA-SPACE]. A secondary compilation can lag the law it summarises by years.

A team operating outside Canada, or with foreign partners, adds the authorities of the other countries involved: the launch State's launch regulator (Chapter 9), the export authorities of any country whose parts are on board (Chapter 8), and the administrations that license the ground stations abroad (Chapter 5). EOSAT-1 uses stations in Canada, Norway (Svalbard and the Troll station in Antarctica) and a German-operated station on the Antarctic Peninsula (`orbit.yaml`), so its earth-station picture involves three administrations before the launch State is counted.

---

## 1.2 The legal hierarchy

Obligations reach a spacecraft through a chain of instruments, each made under the authority of the one above. Knowing where an obligation sits in the chain tells an engineer how binding it is, who can change it, how quickly it can change, and whom to ask when its meaning is unclear. Figure 1.1 shows the levels with Canadian examples.

![Figure 1.1](figures/out/fig_L1_01_1_hierarchy.png)

**Figure 1.1** — The hierarchy of obligations for a Canadian satellite, with examples in force on 1 December 2026. The five upper levels bind by their own force; standards and guidelines bind a project only when a licence, a contract or a regulation invokes them.

*[Source: instruments as cited in §§1.2.1–1.2.4]*

### 1.2.1 Treaties and how they reach operators

Treaties bind States. The Outer Space Treaty makes each State Party internationally responsible for "national activities in outer space", whether carried on by government agencies or by non-governmental entities, and requires that the activities of non-governmental entities be subject to "authorization and continuing supervision by the appropriate State Party" [UN-OST, Art. VI]. That sentence is the root of every licence in this book. Canada answers internationally for EOSAT-1 whether or not a Canadian department ever looks at it, so Canada has every reason to look.

A treaty therefore reaches an operator through domestic law. The General Assembly has recommended that States enact laws "authorizing and providing for continuing supervision" of non-governmental space activities [UN-RES59-115, para. 1] and, in 2013, listed the elements such laws should contain: the scope of activities covered, a competent authority with clear conditions and procedures, conditions consistent with the treaties and with the COPUOS debris mitigation guidelines, continuing supervision and enforcement, a national registry, recourse against operators and insurance, and supervision through any transfer of ownership in orbit [UN-RES68-74]. Each of those elements appears somewhere in the Canadian instruments of Table 1.1, although Canada has no single space activities act that gathers them.

The ITU Radio Regulations are a treaty instrument of a different kind. They are administrative regulations that complement the ITU Constitution and Convention, revised by World Radiocommunication Conferences; the 2024 edition incorporates the decisions of WRC-23 and most of its provisions entered into force on 1 January 2025 [ITU-RR-24, Note by the Secretariat]. ISED's standard conditions of licence make them binding on the licensee directly: the licensee and its use of the spectrum are subject to the Radio Regulations, the *Radiocommunication Act*, the *Radiocommunication Regulations* and Canada's spectrum policies "as amended from time to time" [ISED-N2, condition 3]. A change made at WRC-27 can therefore reach EOSAT-1 without any new Canadian statute.

*[Source: UN-OST; UN-RES59-115; UN-RES68-74; ITU-RR-24; ISED-N2]*

### 1.2.2 Statutes, regulations and incorporated documents

A statute is made by Parliament and is hard to change: amendment needs a bill, readings in both Houses and Royal Assent. Bill C-28, which would give launch from Canada its own statute, illustrates the pace. It was introduced on 21 April 2026 and on 26 November 2026, more than seven months later, it had passed second reading and been referred to committee [CA-C28]. An engineer can treat statutes as stable over the life of a CubeSat project, while keeping pending bills in the risk register.

Statutes usually say little that is technical. They create the power to license and leave the detail to regulations made by the Governor in Council, which are easier to amend and are published in the *Canada Gazette*. The *Export and Import Permits Act* prohibits exporting listed goods without a permit [CA-EIPA, ss. 7, 13]; the list itself is a regulation, the *Export Control List* (SOR/89-202), which was last amended on 22 June 2026 [CA-ECL]. The RSSSA sets out the licence requirement; its regulations set the 180-day decision period, the 21-day reporting duty and the content of the application [CA-RSSSR].

A regulation can go one step further and incorporate an external document "as amended from time to time". The Export Control List does this with *A Guide to Canada's Export Control List*, so the technical text that classifies a star tracker or a satellite simulator lives in a Guide that Global Affairs Canada republishes as the Wassenaar and other control lists change; the January 2026 edition came into force on 1 May 2026 [CA-ECL; GAC-ECL-GUIDE-26]. Incorporation by reference keeps a regulation current without a new regulatory amendment each time, and it means that the version of the Guide in force on the date of an export is the one that governs it.

*[Source: CA-C28; CA-EIPA; CA-ECL; CA-RSSSR; GAC-ECL-GUIDE-26]*

### 1.2.3 Procedures, decisions and conditions of licence

Below regulations sit the documents an engineer reads most: the departments' procedures, policy decisions and standard conditions of licence. ISED's family is the one that shapes a spacecraft most directly.

- A **Client Procedures Circular (CPC)** sets out how to apply and what an application must contain. CPC-2-6-02, *Procedure for the Submission of Applications for Spectrum Licences for Space Stations*, Issue 7 of April 2026, covers eligibility, Canadian direction and control, the technical demonstration, the ITU filing, the debris mitigation plan, developmental licences, fees and service standards [ISED-CPC-2-6-02].
- A **decision** (an SMSE paper following a consultation) records a policy change and the reasons for it. SMSE-009-26 changed the debris mitigation requirements in April 2026 [ISED-SMSE-009-26].
- The **standard conditions of licence**, N2 for space stations, are attached to every licence, and further conditions specific to a satellite can be added to the individual licence [ISED-N2].

These documents are made by the department under the powers its statute gives the Minister, and they can change at the pace of a consultation, which in the debris case took 474 to 557 days from consultation to decision depending on which publication date is used (§1.3.2). They bind in different ways. A CPC states what an application must contain, and an application that does not meet it can be denied. A condition of licence binds the licensee as a term of the authorisation, and breaching it puts the licence at risk.

*[Source: ISED-CPC-2-6-02; ISED-SMSE-009-26; ISED-N2]*

### 1.2.4 Standards and guidelines: voluntary until invoked

Standards and guidelines bind nobody by their own force. They become obligations when a regulation, a licence condition or a contract invokes them, and then they bind to the extent of that invocation.

The pattern appears throughout this book. The IADC debris mitigation guidelines (Rev. 4, January 2025) recommend that a satellite leave low Earth orbit within 25 years of the end of its mission [IADC-R4, 5.3.2]; ISED's licence conditions now require five years for satellites in low Earth orbit [ISED-N2, condition 15], and for medium and highly elliptical orbits they require compliance with the IADC guidelines by name. ISO 24113 sets debris mitigation requirements that ESA adopts through ECSS [ISO-24113; ECSS-U-AS-10C]. The COPUOS Space Debris Mitigation Guidelines are not binding at all, yet the General Assembly recommends that national licence conditions be "in line" with them [UN-RES68-74, para. 4]. The CubeSat Design Specification is a Cal Poly document [CDS-14.1] that becomes binding through a launch services agreement and the dispenser provider's interface requirements.

An engineer should record, for each standard a project uses, the instrument that invokes it and the clause. A standard invoked by a contract binds only the parties to that contract and can be waived by them; a standard invoked by a licence condition can be waived only by the regulator, through its own procedure [ISED-CPC-2-6-02, s. 5.1.9].

*[Source: IADC-R4; ISED-N2; ISO-24113; ECSS-U-AS-10C; UN-RES68-74; CDS-14.1; ISED-CPC-2-6-02]*

---

## 1.3 Reading a regulatory document

### 1.3.1 Consultation, decision, effective date and applicability date

A regulatory change in Canada usually passes through a consultation, a decision and an implementation step, and each has its own date. The debris rules for Canadian space station licences are a clear example, and they matter to EOSAT-1 because their applicability depends on its launch date.

ISED published the consultation SMSE-013-24 on 13 December 2024 [ISED-SMSE-013-24] and the decision SMSE-009-26 in April 2026 [ISED-SMSE-009-26]. Reading the two side by side shows how far a final rule can move from a proposal. Table 1.2 lists three of the changes.

**Table 1.2** — Three proposals in SMSE-013-24 and what SMSE-009-26 decided, with the design consequence for a 6U CubeSat at 513 km.

| Topic | Proposed (December 2024) | Decided (April 2026) | Consequence for EOSAT-1 |
|---|---|---|---|
| Orbital environment assessment | Satellites planned or operating within ±100 km of the proposed orbit | Within ±30 km (D1); rideshare missions assess the expected orbit and update it if the final orbit differs | A smaller population to assess; an update is needed if the rideshare drops EOSAT-1 elsewhere |
| Propulsion | Active propulsion, with redundancy, for all spacecraft at and above 400 km | Propulsion capable of collision avoidance and de-orbit only for an apogee above 600 km (D15); no redundancy required (D16) | Not required at 513 km; EOSAT-1's single thruster is a design choice that the licence does not require |
| Disposal reliability | ≥90 % for a single satellite, ≥99 % for each satellite of a constellation (two or more) | ≥90 % for each satellite, with 99 % encouraged (D11) | The single-satellite threshold applies; Chapter 12 shows the 90 % demonstration |

*[Source: ISED-SMSE-013-24, paras 35, 56, 70; ISED-SMSE-009-26, D1, D11, D15, D16]*

The decision then sets two different dates. The updated application requirements apply to new licence applications from the publication date of the decision (D18), while the updated conditions of licence apply to existing and new licences from publication but bind only satellites launched two years after publication (D19), with a case-by-case waiver route (D20) [ISED-SMSE-009-26]. An engineer reading the decision has to answer two separate questions for a given project: was the application submitted after publication, and is the launch date at least two years after publication?

For EOSAT-1 the answer to both is no. Its latest licence application date under the service standard is 2026-02-15 (§1.6), before the decision, and its launch on 2026-08-20 is earlier than either candidate applicability date for D19 (2028-04-01 or 2028-06-23, see below) [NUMBERS H5]. EOSAT-1 nevertheless plans its disposal against the five-year rule, as O1 does, because a rule a regulator has decided is the one the next mission will meet and the margin costs little (Chapter 12).

### 1.3.2 Version control, dating, and sources that contradict themselves

Every regulatory statement in this book carries three pieces of information: the identifier and version of the instrument, the date of that version, and the date on which it was read. The third matters because many government web pages change without a new version number; ISED's N2 page, for example, shows a modification date of 24 April 2026 [ISED-N2], and GAC's RSSSA guide is Version 2.1 of 16 October 2023 on a page modified on 26 January 2026 [GAC-RSSSA-GUIDE].

Sources sometimes contradict each other, and the debris decision provides two cases.

1. **The identifier.** The decision page itself carries the number SMSE-009-26. CPC-2-6-02 Issue 7, which was revised to implement that decision, cites it as SMSE-005-26 [ISED-CPC-2-6-02, introduction; ISED-SMSE-009-26]. This book cites the decision by the number on the decision itself and records the discrepancy, so that a reader who searches for either number finds the note.
2. **The date.** The decision is headed "April 2026" and its web page metadata gives 23 June 2026 [ISED-SMSE-009-26]. Under D19 the updated conditions bind satellites launched two years after publication, which is either 2028-04-01 (taking the first day of the stated month, the earliest reading) or 2028-06-23, a spread of 83 days. A mission launching between those dates cannot tell from the documents alone whether the condition binds it and should ask ISED in writing. EOSAT-1 is clear of both.

The same discipline applies to statistics quoted from secondary compilations. The UN treaty status list gives the number of parties to each space treaty as at 1 January of each year; the 2025 and 2026 editions differ (116 and 118 parties to the Outer Space Treaty, 76 and 77 to the Registration Convention) [UN-STATUS-25; UN-STATUS-26]. Chapter 2 uses the 2026 edition and states the date.

The rule for this book, and the one recommended for a compliance register, is short: cite the primary instrument by identifier, version and date; record the date read; quote the number as printed; and where two sources disagree, record both, state which one the text uses and why.

*[Source: ISED-N2; GAC-RSSSA-GUIDE; ISED-CPC-2-6-02; ISED-SMSE-009-26; UN-STATUS-25; UN-STATUS-26; dates computed in `analysis/ch01_authorisation_map.py`]*

### 1.3.3 Primary sources, guidance and commentary

Three kinds of text compete for an engineer's attention. **Primary sources** are the instruments themselves: treaties, statutes, regulations, procedures, decisions and licence conditions, published by the body that made them. **Official guidance** is published by the regulator to explain the primary source, such as GAC's RSSSA application guide with its answers to frequent questions, ITU web pages on filing procedures for small satellites, or the export controls handbook [GAC-RSSSA-GUIDE; ITU-SMALLSAT-WEB; GAC-EBC-HB]. **Commentary** is everything else: law-firm bulletins, conference papers, news and textbooks, including this one.

Guidance carries the regulator's view and is usually reliable on process, but where it differs from the primary source the primary source governs. Commentary can point to a development and explain it, and it should then lead the reader to the instrument. In this book a requirement is never carried by commentary alone.

---

## 1.4 Obligations as requirements

### 1.4.1 Writing "shall" statements from licence text

A licence condition is written for lawyers and regulators. The project needs it restated as a requirement on a specific part of the system, in the form an engineer can design to and verify. The requirements engineering rules of D1 apply unchanged: one requirement per statement, a measurable criterion, a verification method, and traceability to its source. The common failure is the blanket requirement "the system shall comply with all applicable regulations", which names no clause and cannot be verified.

Take N2 condition 4 as it applies to a non-geostationary satellite. In paraphrase: the primary physical control facility and the network operations centre must be located in Canada, telemetry, telecommand and control functions must originate from those facilities, and there must be staff in Canada able to initiate those commands [ISED-N2, condition 4; ISED-CPC-2-6-02, s. 5.1.3]. For EOSAT-1, whose stations include three outside Canada, the condition becomes several requirements on different elements:

- REG-DC-01: The EOSAT-1 mission control centre, from which all telecommands originate, shall be located in Canada. *Verification:* inspection of the ground segment design and the facility address. *Gate:* PDR.
- REG-DC-02: Each ground station outside Canada shall relay telecommands generated by the mission control centre and shall not originate telecommands. *Verification:* inspection of the ground-segment interface control document and of each station service agreement; test of the command path during the ground segment end-to-end test. *Gate:* ORR.
- REG-DC-03: The operator shall maintain, for each third-party station, a contractual right to direct all operations of the satellite through that station. *Verification:* inspection of the executed agreements by the compliance owner. *Gate:* before the licence application; ISED may review the contract [ISED-CPC-2-6-02, s. 5.1.3].
- REG-DC-04: The operations staffing plan shall provide staff located in Canada able to initiate telecommands at all times the satellite is in contact. *Verification:* inspection of the staffing plan and rota. *Gate:* ORR.

Each requirement now has an element of the system that satisfies it and a piece of evidence that proves it. Table 1.3 continues the exercise for five more conditions that shape the EOSAT-1 design and operations.

**Table 1.3** — Selected ISED conditions for a space station licence (N2, modified 24 April 2026) written as EOSAT-1 requirements.

| ID | Requirement (paraphrasing the condition) | Source | Verification | Evidence | Gate |
|---|---|---|---|---|---|
| REG-LIC-01 | The operator shall submit the modification from pre-operational to operational licence at least 60 calendar days before the launch date | N2 cond. 9 | Filing | Spectrum Management System receipt | ORR |
| REG-ITU-01 | The space segment shall cease all radio emissions on receipt of a telecommand, for each transmitter independently | N2 cond. 3; RR No. 22.1 | Test, then in-orbit demonstration | Test report; EOL-002 record | QR; ELR |
| REG-DEB-01 | The spacecraft shall re-enter no later than five years after the end of its operational life, with a disposal probability of at least 90 % | N2 cond. 15; SMSE-009-26 D10, D11 | Analysis | Disposal analysis (Chapter 12) | CDR |
| REG-SSA-01 | The operator shall register with and use an SSA service providing conjunction alerts, keep its ephemerides current and name a 24/7 contact | N2 cond. 16 | Record | SSA service agreement; contact list | ORR |
| REG-RPT-01 | The operator shall report loss or risk of loss of control to ISED as soon as feasible and file a written report within 21 calendar days | N2 cond. 19.1 | Procedure, then record | Contingency procedure; report log | ORR |
| REG-RPT-02 | The operator shall notify ISED at least six months before decommissioning and file a final debris mitigation report within 60 days after it | N2 cond. 19.3 | Record | Letters to ISED | ELR |

*[Source: ISED-N2; ITU-RR-24; ISED-SMSE-009-26]*

Some regulatory requirements are design requirements (REG-ITU-01 needs a transmitter that can be switched off by command, independently of the others) and some are process requirements on the operator (REG-RPT-01 needs a procedure and a person). Both belong in the register, because a design requirement left out of the specification will not be built and a process requirement left out of the operations plan will not be performed. The gate at which a regulatory requirement is verified is often late, sometimes after launch, but the design that makes it verifiable has to be frozen much earlier.

### 1.4.2 Verifying a regulatory requirement

ECSS recognises four verification methods: test, analysis, review of design, and inspection. Regulatory requirements need all four and two more that are specific to them.

- **Analysis** produces the numbers a regulator asks for: power flux-density at the Earth's surface (Chapter 4), ground sample distance (Chapter 7), orbital lifetime and casualty risk (Chapter 12). The analysis must be documented so that the regulator can follow it, with "explanations, assumptions, methodologies and calculations" [ISED-CPC-2-6-02, s. 5.1.4].
- **Test** verifies design requirements that implement an obligation: transmitter shut-down by telecommand, the inhibits and timers a launch provider requires.
- **Inspection** checks that a document or a configuration matches the requirement: the location of the control centre, the content of a station agreement.
- **Review of design** covers requirements met by the architecture as a whole, such as the separation of the beacon and prime transmitters that lets each be silenced independently.
- **Filing** is verification by the act of submitting something to a regulator by a date, with a receipt. It closes a requirement only when the regulator acknowledges or grants it.
- **Record** is verification by keeping evidence over time: an annual report, a log of conjunction responses, a training record for staff handling controlled goods.

Each method needs an acceptance criterion. For a filing it is the regulator's receipt and, where one is issued, the decision; for a record it is the existence of the entries for the required period, checked at a review.

### 1.4.3 The compliance register and its owner

The compliance register is the requirements database for regulatory obligations. Each line carries the requirement, its source (identifier, version, clause, date read), the element or person that satisfies it, the verification method, the evidence, the gate by which it must close, its status and its owner. D1 gives the position that owns it the name Compliance Engineer; in a university team this is often a student who also owns the export file (Chapter 11).

A register stays useful when every line is dated, so that a rule read more than a year ago is re-read before it is relied on, when every line traces to a primary source, and when the register is reviewed at every project review alongside the risk register, because many regulatory items are also risks: a pending bill, an ambiguous applicability date, a classification that has not been confirmed. Appendix B gives the EOSAT-1 register; the C2O tool `c2o-compliance register` planned in TOOLS.md would generate its skeleton from a mission description, but it does not exist yet, so the worked example in §1.6 uses the volume's own script.

---

## 1.5 Regulation across the lifecycle

Regulatory work follows the project phases. Table 1.4 summarises where the main items fall for a Canadian small satellite, using the ECSS phases and reviews that D1 introduced; Chapter 14 assembles the full EOSAT-1 compliance case at the end of the book.

**Table 1.4** — Regulatory work by ECSS phase for a Canadian LEO Earth-observation CubeSat.

| Phase (exit review) | Regulatory work | Typical evidence |
|---|---|---|
| 0 Mission analysis (MDR) | Identify regimes and authorities; choose services and bands; decide the data policy and operator; first export screening of the concept | Authorisation map; preliminary register |
| A Feasibility (SRR) | Write regulatory requirements; check band availability and status; plan filings against the schedule | Requirements with sources; filing plan |
| B Preliminary definition (PDR) | ITU advance publication (if on the preferred date); environment assessment of the target orbit; export classification of the architecture | API data; first debris assessment; classification record |
| C Detailed definition (CDR) | Licence applications built on the frozen design; RSSSA design-review reports; PFD and disposal analyses | Applications and their analyses |
| D Production and qualification (QR, AR, ORR, FRR) | Tests that verify regulatory design requirements; export permits for shipment; operational licence 60 days before launch; launch provider's payload evidence | Test reports; permits; licence; acceptance |
| E Operations (CRR, ELR) | Registration; annual reports; incident reports; licence amendments; renewals | Reports; registration document |
| F Disposal (MCR) | Decommissioning notice; disposal; final report; registration update after re-entry | Notices; final report; UN update |

*[Source: ISED-CPC-2-6-02; ISED-N2; CA-RSSSR; UN-REG; phases as in D1]*

The table is a guide, and real projects vary. The point to take from it is that the regulatory deliverables of Phases C and D rest on design decisions taken in Phases 0 to B. A team that decides its data policy late cannot choose between a developmental and a regular spectrum licence in time (Chapter 5), and a team that names its transmitter frequencies before checking their allocation status may discover in Phase C that its beacon is in the wrong band (Chapter 6).

---

## 1.6 Worked example: the EOSAT-1 authorisation map and calendar

### 1.6.1 Inputs

- **Mission and payload.** `mission.yaml`: multispectral imager, bands 443 to 865 nm, ocean current monitoring; sun-synchronous orbit at 513 km and 97.39°.
- **Radio.** `subsystems/ttc.yaml`: S-band uplink 2025.0 MHz and downlink 2200.0 MHz; separate UHF beacon transmitter at 437.5 MHz.
- **Ground segment.** `orbit.yaml`: five stations, at Iqaluit and Inuvik (Canada), Svalbard and Troll (Norwegian facilities) and O'Higgins (German-operated, Antarctic Peninsula).
- **T-0.** `orbit.yaml t0_epoch`: 2026-08-20T12:00:00Z, taken as launch and bringing into use of the frequencies on the same day (an assumption, NUMBERS.md H5).
- **Operator and launch.** EOSAT1_EXTENSIONS E-2 [EXTENSION]: a Canadian university operating from Ottawa, launching on a US rideshare procured through a broker; Canada is the State of registry.
- **Data policy.** E-3 [EXTENSION]: open data, no revenue.
- **Project schedule.** The review dates of volume D2 (*Space Systems Engineering*), extension X-07, back-planned from the same T-0: Phase B kick-off 2024-01-08, PDR 2024-07-15, CDR 2025-03-17, QR 2026-01-19, AR 2026-05-11, ORR 2026-06-22, CRR 2026-09-17, ELR 2028-08-21. These are an assumption of that volume, used here so that the series has one schedule. Phase F is taken to end at the mean residual lifetime after disposal, 1.46 years after ELR [NUMBERS H4].
- **Rules.** The dated rules of §1.1.1, with CPC-2-6-02 s. 5.2 (a licence application must reach ISED within six months after ISED submits the associated ITU filing) and the N2 reporting conditions of Table 1.3.

### 1.6.2 Method

First, decide which regimes apply by walking their applicability rules. A Canadian operator transmitting from a space station needs an ISED space station licence and an ITU filing made by Canada [ISED-CPC-2-6-02]. A system that senses the Earth's surface and is operated from Canada needs an RSSSA operating licence [CA-RSSSR; GAC-RSSSA-GUIDE]. Moving the spacecraft, its parts, its software and its technical data across a border can be an export under Canadian rules and, for US-origin content, a re-export under US rules (Chapter 8). A US launch site brings in the launch operator's licence and its payload review under 14 CFR 450.43 [US-14CFR450]. Canada, as a launching State that procured the launch (Chapter 2), registers the object with the UN [UN-REG; ISED-CPC-2-6-02, s. 8.8]. Earth stations in Canada need ISED licences unless exempt [ISED-N2, condition 18]; stations abroad are licensed by their own administrations under the station operators' authorisations.

Second, compute each deadline by counting back from T-0 with the governing rule. The script `analysis/ch01_authorisation_map.py` does this, places each date in an ECSS phase, and measures it against the review at which its evidence is frozen.

Third, look for rules that interact. The ITU and ISED rules are coupled through CPC-2-6-02 s. 5.2, so they are scheduled together as two alternative plans: plan A follows the ITU's preferred date for advance publication, and plan B follows ISED's service standard to the latest possible application.

### 1.6.3 Results

**Table 1.5** — EOSAT-1 authorisations and filings counted from T-0 = 2026-08-20, with the ECSS phase in which each deadline falls (dates computed by `analysis/ch01_authorisation_map.py`).

| ID | Authorisation or filing | Authority and rule | Date | Phase |
|---|---|---|---|---|
| A3 | ITU notification window opens | ITU BR; RR No. 11.25 (not earlier than 3 years before bringing into use) | 2023-08-20 | 0/A |
| A1 | ITU advance publication via ISED, plan A | RR No. 9.1 (preferably not later than 2 years before) | 2024-08-20 | C |
| A2 | ISED licence application, plan A | CPC-2-6-02 s. 5.2 (within 6 months after the ITU filing) | 2025-02-19 | C |
| B1 | ITU filing via ISED, plan B (earliest) | CPC-2-6-02 s. 5.2 | 2025-08-16 | D |
| B2 | ISED licence application, plan B (latest) | CPC-2-6-02 s. 10 (126 days) before A5 | 2026-02-15 | D |
| A4 | RSSSA complete application | SOR/2007-66 s. 7 (180 days) before A5 (assumed: decision wanted by the same date as the operational spectrum licence) | 2025-12-23 | D |
| A6 | Export classification complete; permits for shipment | EIPA, ECL; US rules for US-origin items (assumed: shipment after AR) | 2026-05-11 | D |
| A7 | Payload data to the launch operator for FAA payload review | 14 CFR 450.43 via the launch contract (assumed: by AR) | 2026-05-11 | D |
| A5 | ISED licence made operational | N2 condition 9 (≥60 days before launch) | 2026-06-21 | D |
| A8 | SSA service registration in force | N2 condition 16 (assumed: with A5) | 2026-06-21 | D |
| A9 | Registration data to the CSA | Registration Convention Art. IV (as soon as practicable) (assumed: T-0 + 60 days) | 2026-10-19 | E |
| A10 | First ISED annual report after launch | N2 condition 19.2 (31 March) | 2027-03-31 | E |
| A11 | Decommissioning notice to ISED | N2 condition 19.3 (≥6 months before) | 2028-02-20 | E |
| A12 | Final debris mitigation report | N2 condition 19.3 (≤60 days after decommissioning, taken as 2028-09-03, Chapter 13) | 2028-11-02 | F |

*[Source: rules as cited; dates from `analysis/ch01_authorisation_map.py`, recorded in `analysis/NUMBERS_ch01.md`]*

![Figure 1.2](figures/out/fig_L1_01_2_phase_map.png)

**Figure 1.2** — EOSAT-1 authorisations and filings against the ECSS phases of the D2 schedule. Blue: pre-launch deadlines common to both plans and plan A; orange: plan B, which follows the ISED service standard to the latest application date; green: obligations during operations and disposal. Dates computed by `analysis/ch01_authorisation_map.py`.

*[Source: as Table 1.5]*

Read as a list, the map gives EOSAT-1 six authorisations to obtain before launch (the ISED space station licence with its ITU filing, the RSSSA operating licence, export permits where needed, the launch operator's acceptance after payload review, earth station authorisations, and the SSA service), one registration after launch, and a set of recurring and end-of-life reporting duties. Read as a schedule, it puts the pre-launch work in Phases C and D, as Table 1.4 predicted.

The earth station authorisations have no row in Table 1.5, because the series baseline does not say who holds the licences at Iqaluit and Inuvik. Where the mission is the applicant, ISED's service standards are 77 calendar days for the earth station spectrum licence and 49 for the site approval, and an application may go in no earlier than two years before the station enters service (Chapter 5 §5.3.4) [ISED-CPC-2-6-01 §§6.2.2, 10]. If the two periods are counted one after the other and both authorisations are wanted by A5 (2026-06-21), the application leaves by 2026-02-15, which is 126 days earlier and the same day as B2. That the periods run in sequence is an assumption of this book, to be confirmed with ISED.

### 1.6.4 The interaction between the ITU and ISED rules

The ITU's preferred date for advance publication of EOSAT-1 is 2024-08-20, exactly two years (730 days) before T-0. ISED submits the filing to the ITU on the applicant's behalf, and the licence application must then reach ISED within six months; for a non-geostationary system, a filing not followed by an application in that time is cancelled [ISED-CPC-2-6-02, s. 5.2]. Plan A therefore forces the licence application to 2025-02-19 at the latest, 547 days before launch and 26 days before the CDR. Plan B, which works back from the 126-day service standard and the 60-day pre-launch condition, gives a latest application date of 2026-02-15, 186 days before launch, and the ITU filing can then go to ISED no earlier than 2025-08-16, about 12.1 months before launch.

So the two rules cannot both be followed at their convenient ends. Following the ITU's preference means applying to ISED 361 days earlier than the service standard requires, on a design that has not passed CDR. Following ISED's service standard to the last day means publishing internationally a year later than the ITU recommends. Neither plan breaks a rule: No. 9.1 says "preferably", and ISED does not require an application before the service standard needs it. The choice is a trade between licensing risk and design maturity, and it should be made at Phase B and written into the project plan.

**Design-review finding L1-DR-01: ITU and ISED filing dates are coupled.**

- *Finding.* With T-0 = 2026-08-20, advance publication on the RR No. 9.1 preferred date (2024-08-20) obliges an ISED licence application by 2025-02-19, 26 days before the CDR of the D2 schedule. Applying on the latest date the service standard allows (2026-02-15) delays the ITU filing to 2025-08-16 or later, 12.1 months before bringing into use.
- *Options.* (a) Plan A: file the API after PDR and apply to ISED on the PDR design, then amend the licence if the CDR changes licensed parameters (N2 condition 8 requires prior approval of technical changes [ISED-N2]). (b) Plan B: file the API with the application at the latest date, accepting a shorter period for other administrations to comment before launch. (c) A hybrid: freeze the radio parameters (frequencies, power levels, emission designators, orbit) at PDR as a separate early baseline so that plan A's application describes parameters that will not change, while the rest of the design matures.
- *Assessment.* Option (c) works only if the radio parameters really can be frozen at PDR. For EOSAT-1 that includes the fix for the Article 21 power-flux-density finding of Chapter 4 (L1-DR-03), because the power levels are among the parameters that would be filed. If those decisions slip to CDR, option (c) becomes plan A with its amendment risk, and plan B is the safer choice. Chapters 5 and 14 draw plan B in their worked calendars so that the dates can be followed through; neither chapter rules on the choice.
- *Status.* Open; the choice between (b) and (c) is put to the author (EOSAT-1 has no recorded filing dates). Chapter 14 compares the three plans in Table 14.3.

### 1.6.5 Sanity checks

- *Date arithmetic.* T-0 minus the API preferred date is 730 days, which is 2 × 365 with no 29 February between 2024-08-20 and 2026-08-20, as expected. The four dates shared with NUMBERS H5 (operational licence 2026-06-21, application 2026-02-15, ITU filing 2025-08-16, RSSSA 2025-12-23) are reproduced exactly by an independent script; the check is asserted in its output.
- *Order.* Every pre-launch deadline falls before T-0 and every post-launch duty after it, and the RSSSA date (240 days before launch) is earlier than the ISED date under plan B (186 days), as it must be with a decision period of 180 days against 126.
- *Reference case.* D1's Figure 2.3 puts spectrum licensing at 6 to 12 months; the dated rules give 186 days (6.1 months) from the latest application to launch under plan B and 547 days under plan A, bracketing D1's range. D1's figure predates the 126-day service standard of CPC-2-6-02 Issue 7.

---

## 1.7 Limits of an engineering guide

"Not legal advice" has a practical meaning for an engineer. Some questions in this book have an answer that follows from the text of an instrument and a calculation: the PFD of a transmitter compared with a published limit, the date sixty days before launch, the ground sample distance of an imager. An engineer can and should answer those, document the method and sign the analysis. Other questions turn on the interpretation of a statute, the attribution of a private actor's conduct to a State, the effect of a contract, or the classification of an item for export, where a wrong answer has legal consequences for a person or an institution. Those belong to people with the authority to answer them: counsel, a university's export control office, or the regulator itself through an advisory opinion or a written answer.

Table 1.6 sorts the EOSAT-1 decisions of this volume into the two groups. The dividing line is accountability. An engineer's analysis can and should inform every decision in the right-hand column, and the book shows how; the decision itself is signed by someone else.

**Table 1.6** — EOSAT-1 decisions an engineer can take on documented analysis, and decisions that go to counsel, a compliance office or the regulator.

| Engineer, on documented analysis | Counsel, compliance office or regulator |
|---|---|
| Whether a band is allocated to the service on a primary or secondary basis (Chapter 4) | Whether a beacon qualifies for the amateur-satellite service, which depends on an administration's view (Chapter 6) |
| PFD against Table 21-4 and the power cap that complies (Chapter 4) | Whether an excess can be accepted under No. 21.17 with another administration's agreement (Chapter 4) |
| Registration orbital parameters and their method (Chapter 3) | Which State registers when several are launching States (Chapter 3) |
| The filing calendar and its critical path (this chapter) | Whether a launch date falls within an ambiguous applicability window (§1.3.2) |
| Ground sample distance and geolocation accuracy for the RSSSA application (Chapter 7) | Whether a ground station abroad is a System Participant under the RSSSA (Chapter 7) |
| The decision tree that suggests an export classification (Chapter 8) | The classification itself, and whether a permit is needed (Chapter 8) |
| Orbital lifetime, disposal reliability and casualty risk (Chapter 12) | The acceptance of a waiver request (Chapter 12) |

A useful habit is to write, at the end of any analysis that feeds a regulatory decision, one sentence stating who decides and on what evidence. It keeps the analysis honest about its scope and tells the reader where to go next.

---

## 1.8 How you know you are compliant

For the material of this chapter, compliance is demonstrated by three artefacts. The **authorisation map** (Table 1.5) is verified by inspection against the applicability rules of each regime and reviewed at MDR and again at PDR, when the operator, launch and data policy are fixed. The **compliance register** is verified by inspection at every review: each line traces to a dated primary source read within the last twelve months, has an owner and a verification method, and has a status. The **filing calendar** is verified by analysis (the date arithmetic is rerun from the script whenever T-0 moves) and by record, as each filing receipt and decision is added to the register. The test of the whole is simple to state: at any review, the team can show for every obligation where it comes from, who owns it, how it will be or has been verified, and by when.

---

## Summary

Regulation enters spacecraft engineering as requirements, schedule and numbers. A Canadian Earth-observation CubeSat deals with ISED for spectrum, GAC for remote sensing and export, PSPC for controlled goods, Transport Canada for any launch from Canada and the CSA for registration, each acting under its own statute. Obligations come down a hierarchy from treaty to statute, regulation, procedure and licence condition, with standards binding only where something invokes them; ISED's N2 condition 3 makes the ITU Radio Regulations binding on the licensee "as amended from time to time". Regulatory documents must be read with their dates: SMSE-009-26 applies its application requirements from publication and its updated conditions to satellites launched two years later, and its two publication dates leave an 83-day window of doubt in 2028.

Obligations become requirements in shall form, each allocated to an element or a person, with a verification method (analysis, test, inspection, review, filing or record), evidence, a gate and an owner in a compliance register. The EOSAT-1 authorisation map lists six pre-launch authorisations, a post-launch registration and the recurring reports, and the calendar shows that the ITU's preferred advance-publication date and ISED's six-month filing window together force a licence application 547 days before launch, before CDR, unless the team accepts a later international filing. That conflict is recorded as finding L1-DR-01; the choice of filing plan stays open for the author, with the hybrid of a radio baseline frozen at PDR available only if the power-flux-density fix is made by then.

---

## Problems

**1.1** Classify each of the following by its level in the hierarchy of Figure 1.1, and say whether it binds a Canadian licensee by its own force, binds it because another instrument invokes it, or does not bind it: (a) RR No. 22.1; (b) CPC-2-6-02 Issue 7, s. 5.1.8; (c) ISO 24113:2023; (d) N2 condition 15; (e) IADC-02-01 Rev. 4, section 5.3.2; (f) a law-firm bulletin on SMSE-009-26; (g) the *Export Control List*, SOR/89-202; (h) the CubeSat Design Specification Rev 14.1; (i) GA resolution 68/74; (j) the *Remote Sensing Space Systems Regulations*, s. 7.

**1.2** Rewrite N2 conditions 9, 16 and 19.2 as verifiable EOSAT-1 requirements in the format of Table 1.3, giving the verification method, the evidence and the gate for each.

**1.3** SMSE-013-24 was published on 13 December 2024. Compute the number of days from consultation to decision using each of the two publication dates of SMSE-009-26 (taking "April 2026" as 1 April 2026). From Table 1.2, choose two proposals that changed between consultation and decision and state the design consequence of each change for a 6U CubeSat with no propulsion at 550 km.

**1.4** A colleague's draft cites "ISED decision SMSE-005-26 (2026)". Write the citation you would use instead and the note you would add to the compliance register. Then compute the two possible dates from which the D19 conditions bind and the length of the window between them, and say what you would advise a mission planning to launch on 2028-05-15.

**1.5** Build the authorisation map for UniSat-1, D1's 1U CubeSat with no camera and a UHF transceiver only, operated by the same university from Ottawa and launched on the same US rideshare as EOSAT-1. List which of the EOSAT-1 authorisations of Table 1.5 it does not need and explain why, and identify the one question about its radio that must be settled before its ITU filing route can be chosen.

**1.6** For each of the following EOSAT-1 decisions, say whether the engineer can take it on documented analysis or must refer it, and to whom: (a) the PA power level that meets Article 21 on the LOW rung; (b) whether the US is a launching State for EOSAT-1; (c) whether the open-source simulator may be published with EOSAT-1 configuration files; (d) the nodal period to be entered on the registration form; (e) whether to request a waiver of the five-year disposal condition.

**1.7** EOSAT-1's launch slips to 2027-03-15. Recompute, with the rules of §1.6.1: the date by which the licence must be made operational, the latest ISED application date under plan B, the latest complete RSSSA application, the ITU preferred advance-publication date, and the latest ISED application date under plan A. Which of these dates had already passed on 1 December 2026?

**1.8** List the regulatory requirements of Table 1.3 that are design requirements and those that are process requirements on the operator. For one design requirement, name the test that verifies it before launch and the EOSAT-1 procedure that demonstrates it in orbit.

### Answers

**1.1** (a) Treaty-level provision; binds the licensee through N2 condition 3. (b) Procedure; binds an applicant, since an application that does not meet it can be denied. (c) Standard; binds only if invoked (ISED does not invoke it; ESA does through ECSS-U-AS-10C). (d) Condition of licence; binds by its own force as a term of the licence. (e) Guideline; invoked by N2 condition 15 only for MEO and HEO. (f) Commentary; binds nobody. (g) Regulation; binds by its own force under the EIPA. (h) Standard; binds through the launch contract. (i) GA recommendation; binds nobody, but guides national law. (j) Regulation; binds GAC and applicants by its own force.

**1.2** For example: REG-LIC-01 (cond. 9) filing, SMS receipt, ORR; REG-SSA-01 (cond. 16) record, SSA agreement and 24/7 contact list, ORR; REG-RPT-03 (cond. 19.2) "The operator shall submit an annual report by 31 March each year stating continued compliance with the conditions of licence", record, report and acknowledgement, first due 2027-03-31.

**1.3** 474 days (header date) or 557 days (metadata date). For a 6U at 550 km without propulsion: propulsion (proposed for all satellites at and above 400 km, with redundancy) is not required below a 600 km apogee, so the satellite remains licensable without a thruster; the environment assessment covers ±30 km instead of ±100 km, so fewer conjunction partners are assessed.

**1.4** "ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026 (page metadata 23 June 2026), read 2026-12-01", with a note that CPC-2-6-02 Issue 7 cites the same decision as SMSE-005-26. D19 binds from 2028-04-01 or 2028-06-23, an 83-day window. A launch on 2028-05-15 falls inside it: plan to meet the updated conditions and ask ISED in writing for confirmation.

**1.5** UniSat-1 needs no RSSSA licence (no Earth-imaging sensor) and its export file is lighter; it still needs a spectrum licence and ITU filing, launch-operator acceptance, registration and SSA service. Whether its UHF link qualifies for the amateur-satellite service decides between the amateur coordination route and a regular or developmental licence (Chapter 6).

**1.6** (a) Engineer (Chapter 4 analysis). (b) Counsel or the department; the engineer can show the Art. I tests (Chapter 2). (c) Export control office (Chapter 8). (d) Engineer (Chapter 3). (e) The decision to request is the operator's on the engineer's analysis; the decision to grant is ISED's.

**1.7** Operational licence by 2027-01-14; plan B application by 2026-09-10; RSSSA complete application by 2026-07-18; API preferably by 2025-03-15; plan A application by 2025-09-14. On 1 December 2026 all but the operational-licence date had passed, so the slipped mission is already on plan B and must apply to ISED immediately.

**1.8** Design: REG-ITU-01 (and REG-DEB-01, which needs the propulsion and disposal capability). Process: REG-LIC-01, REG-SSA-01, REG-RPT-01, REG-RPT-02. REG-ITU-01 is verified before launch by a system-level RF test that commands each transmitter off and measures the absence of emission, and demonstrated in orbit by procedure EOL-002 (final transmitter shut-down).

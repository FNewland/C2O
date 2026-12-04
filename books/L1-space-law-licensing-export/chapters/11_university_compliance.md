# Chapter 11 — University Compliance Processes

> **Recommended background.** Chapter 1 §1.4 (obligations as requirements; the compliance register), Chapter 8 (export classification of EOSAT-1 and the public-domain and published-software releases) and Chapter 10 §10.7 (the launch services agreement). *Concurrent Spacecraft Design* (D1) introduces the Compliance Engineer position; *Space Systems Engineering* (D2) treats requirements and review gates in general.

A university satellite project differs from a company's in one respect that shapes all of its compliance work: the people change every year, and most of them are students who will publish what they learn. The licences of Chapters 5 to 9 are held by the institution, the export rules of Chapter 8 apply to every transfer of technology to every team member, and the obligations run for longer than any student's degree. Compliance in this setting is an organisational design problem: who holds each obligation, how a new team member is brought in, how a thesis or a simulator release is checked, what records survive the team, and how all of this is tied to the design reviews that the project already holds. This chapter answers those questions for EOSAT-1 and produces the project's compliance plan as its worked example.

Statements about export rules are dated to 1 December 2026 and cite the primary instrument. A university's own export-control office and legal counsel decide how those rules apply to the institution; this chapter describes what an engineering team must do to give them what they need.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Design a compliance organisation for a university space project, with roles, one accountable owner per task, records and review points, that works with the institution's research, export-control and legal offices
2. Run an export screening for team members, visitors and partners, and set up the handling of controlled technical information
3. Plan the publication and open-source release of mission material (theses, papers, code, the simulator) in a way that is consistent with the Canadian and US export rules
4. Build a compliance register, allocate its items to review gates, and maintain it through the lifecycle
5. Set a records-retention rule from the applicable regulations and the mission timeline

---

## 11.1 Who owns compliance in a university

### 11.1.1 The roles

In a company, a licensing or export obligation belongs to a named department with permanent staff. In a university project it is easy for an obligation to belong to nobody: the faculty member who signed the licence application is teaching, the student who filled it in has graduated, and the institution's offices did not know the satellite existed. The remedy is to name the roles explicitly and to separate the people who do the work from the one person accountable for each task. EOSAT-1 uses the following roles.

- **Principal investigator (PI).** The faculty member who holds the project for the institution. Accountable for anything the institution signs: licence applications, agreements, the register itself.
- **Compliance engineer (CE).** The D1 position: a team member, often a graduate student or staff engineer, who keeps the compliance register, prepares filings, runs the release reviews and is the single point of contact for the institution's offices. Responsible for most tasks and accountable for few.
- **Systems engineer (SE).** Owns the technical analyses that filings rest on (PFD, lifetime, casualty risk) and the design decisions that regulatory findings force.
- **Subsystem leads (SL).** Supply the data the CE needs (part numbers and origins for classification; design detail for release reviews) and apply the handling rules within their subteams.
- **Operations lead (OPS).** Owns the licence-driven tasks in Phase E: reporting, amendments, end-of-life notices (Chapter 13).
- **Export control office (ECO).** The institution's office (in some universities a function of the research office) that decides how export rules apply, screens people, applies for permits and advisory opinions, and keeps the institution's records. Accountable for export decisions.
- **Legal counsel.** Reviews contracts (launch services, ground-station services, partner agreements) and gives opinions where a rule's application is unclear.

### 11.1.2 Responsibility assignment

The allocation is written as a RACI chart: for each task, who is **R**esponsible for doing it, who is **A**ccountable for its outcome (exactly one role), who is **C**onsulted before and who is **I**nformed after. Figure 11.1 shows EOSAT-1's chart for its ten recurring compliance tasks.

![Figure 11.1](figures/out/fig_L1_11_1_raci.png)

**Figure 11.1** — RACI chart for EOSAT-1's recurring compliance tasks. Each row has exactly one A and at least one R, checked by `analysis/ch11_compliance.py`.

*[Source: `analysis/ch11_compliance.py` (RACI table); figure `figures/scripts/fig_L1_11_1_raci.py`]*

The chart separates export decisions from licensing on purpose. Export decisions (screening, classification, release reviews, permits, records) are accountable to the ECO because the institution carries the legal consequence of an unauthorised export, and because a PI under schedule pressure has a conflict of interest when deciding whether a paper can go out. Licensing and contracts are accountable to the PI, who signs for the institution, with counsel responsible for the contract review itself. The script confirms the property every RACI must have: each of the ten tasks has one accountable role (the ECO for five, the PI for five) and at least one responsible role.

The CE is responsible for eight of the ten tasks, which is the point of the position: one person sees every obligation. It is also the chart's weakness, since the CE is often a student who will leave. Section 11.5 deals with that through records; the RACI should also name a deputy CE from the following year's cohort before each review.

---

## 11.2 Export control in teaching and research

### 11.2.1 Canadian rules

Canada's export controls apply to goods and technology listed on the Export Control List (ECL), whatever the means of transfer. The Export and Brokering Controls Handbook makes the point explicitly: a transfer of technology by email, file sharing, a cloud service, a presentation or a conversation is controlled in the same way as a shipment of hardware [GAC-EBC-HB]. A university team transfers technology constantly, so the exemptions in the ECL Guide's general notes carry most of the weight.

The **General Technology Note** of the ECL Guide (January 2026, in force 1 May 2026) controls technology "required" for the development, production or use of listed items according to each category, and then excludes three things: technology "in the public domain", "basic scientific research", and the minimum necessary information for patent applications [GAC-ECL-GUIDE-26]. It also excludes the minimum technology necessary for the installation, operation, maintenance or repair of items that are not controlled or whose export has been authorised. The Guide's definitions decide how far those exclusions reach:

- **"In the public domain"** means technology or software made available without restrictions upon its further dissemination; copyright restrictions do not remove material from the public domain.
- **"Basic scientific research"** means experimental or theoretical work undertaken principally to acquire new knowledge of fundamental principles of phenomena or observable facts, not primarily directed towards a specific practical aim or objective.

The **General Software Note** releases software that is generally available to the public through retail sale and designed for user installation, software in the public domain, and the minimum object code needed to operate an item whose export is authorised [GAC-ECL-GUIDE-26].

The definition of basic scientific research is narrower than many academics assume. Designing, building and operating a specific spacecraft is directed towards a practical aim, so most of a satellite project's engineering work is not basic scientific research in the Guide's sense, even inside a university. The release a satellite project can rely on is the public domain: information becomes uncontrolled when it is made available without restriction on further dissemination. Until then, a design document, an analysis or unpublished code that is "required" for a controlled item is controlled technology, and its transfer to a person or place outside Canada needs a permit unless an exemption applies.

Chapter 8's classification places EOSAT-1, as a Canadian export, under ECL item 1-9.A.4.b (spacecraft) and item 5504.2.a.ii; its simulator falls within the scope of 1-9.A.4.f.2 (simulators for verification of operational procedures) if it is "specially designed" for a controlled spacecraft. Technology required for the development, production or use of those items is controlled by the corresponding technology entries under the General Technology Note.

*[Source: GAC-EBC-HB; GAC-ECL-GUIDE-26, General Technology Note, General Software Note and definitions, read 1 December 2026]*

### 11.2.2 US rules for US-origin technology

A Canadian team that uses US-origin parts, software or data also handles items subject to US law, which follows the item.

**EAR.** Technology or software that has been **published** is not subject to the EAR. The EAR's definition is broad: it includes subscription publications, public libraries, unlimited distribution at an open conference, posting on a publicly available website, and, importantly for academics, submission of a manuscript, presentation or dataset to journal editors, reviewers or co-authors, to researchers conducting fundamental research, or to organisers of open conferences, with the intention that it will be made publicly available if accepted (15 CFR §734.7(a)) [US-EAR]. Technology arising during or resulting from **fundamental research** and intended to be published is also not subject to the EAR (§734.8), and prepublication review by a sponsor only to protect patent rights or the sponsor's proprietary information does not change that. Once a researcher decides to keep results restricted or proprietary, they become subject to the EAR if otherwise within its scope (§734.8, note 2). A release of technology or source code to a foreign person **in the United States** is a "deemed export" to that person's most recent country of citizenship or permanent residency (§734.13(b)); the EAR's re-export provisions in Part 734 govern equivalent releases of US-origin technology outside the United States.

**ITAR.** The ITAR's public-domain definition (22 CFR §120.34) includes information made public through publication, libraries, patents and open conferences in the United States, and fundamental research "at accredited institutions of higher learning in the U.S." [US-ITAR]. A Canadian university does not benefit from the fundamental-research limb of that definition. Separately, the Canadian exemption of §126.5 lets US exporters ship unclassified USML articles to Canadian-registered persons for end use in Canada without a licence, subject to the exclusions of Supplement No. 1 to Part 126; a "Canadian-registered person" is a Canadian national, a dual citizen of Canada and a country not listed in §126.1, or a permanent resident registered in Canada under the *Defence Production Act*. Any re-export or retransfer from that Canadian recipient to another end user or destination needs the prior approval of the State Department's Directorate of Defense Trade Controls (§126.5(d)).

EOSAT-1, on Chapter 8's reasoning, contains no USML item: its spacecraft would be ECCN 9A515.a.5 if it were US-origin, and its iodine electric thruster, below USML XV(e)(11)(iv), would be 9A515.x. The ITAR matters to the project only if a supplier's part or data turns out to be USML-controlled, which the classification worksheet (register item C-07) is there to catch.

*[Source: US-EAR §§734.7, 734.8, 734.13; US-ITAR §§120.34, 126.5; eCFR current to 22 October 2026]*

### 11.2.3 Controlled goods

The Controlled Goods Program, run by Public Services and Procurement Canada, requires anyone who examines, possesses or transfers controlled goods in Canada to register [PSPC-CGP]. Which goods are controlled is set by the *Defence Production Act* schedule, which Chapter 8 (§8.3.4) reads as of 1 December 2026, with its propulsion entries checked again on 4 December 2026 [CA-DPA-SCHED]. For a space project the schedule reaches US-origin ITAR articles and technical data, most of ECL Group 2, item 5504 without spacecraft, payloads and ground stations (but with 5504.2.g radiation-hardened microcircuits and the propulsion entries 1-9.A.5 to 1-9.A.11), and most of Group 6, including propellants such as hydrazine and ADN and the tanks designed for them. The Controlled Goods Regulations themselves, which set the registration and exemption procedures, were not verified for this edition. A university that holds no controlled goods has no registration duty, but must decide that in writing, because the answer can change when a supplier's part is reclassified, a partner brings in equipment or a design adds chemical propulsion. EOSAT-1's register carries this as item C-04, a written determination by the ECO at SRR; the determination should cite the repository's controlled-goods screening (`docs/compliance/CGP_EXPORT_REVIEW.md`, 4 December 2026) as its evidence, which found no controlled goods in the platform or in EOSAT-1 once the baseline moved to an iodine electric thruster (finding L1-DR-21).

---

## 11.3 Students, visitors and international partners

### 11.3.1 Screening

Screening means establishing, before a person gets access to controlled technology, whether that access would be an export or re-export under the applicable rules and, if so, whether an exemption covers it or a permit is needed. It needs two facts about the person (citizenships and permanent residencies) and two about the material (its ECL entry, and whether any of it is US-origin and under which US regime). The second pair comes from the classification worksheet; the first comes from the person, through a form the ECO owns and keeps.

The screening makes no judgement of a person's merit or trustworthiness. It decides whether a transfer needs a permit and records the decision. It is also not a one-time event: a change of citizenship, a move of a team member abroad for an exchange term, or a new US-origin part each reopen it.

### 11.3.2 A team scenario

EOSAT-1's team, in the scenario used throughout this chapter, has 24 members: 14 Canadian citizens, 3 permanent residents and 7 international students, with about 10 visiting researchers a year (EXTENSIONS_ch11.md, X11-1, an assumption). The Canadian controls reviewed in this chapter are framed around transfers out of Canada; how they apply to a foreign national working in Canada, and whether any team member will take or send material abroad, is for the ECO to decide, along with whether US-origin technology is involved. For US-origin technology, the US re-export rules and the §126.5 definition of Canadian-registered persons depend on citizenship and permanent residency. The CE therefore flags 10 of the 24 members (3 permanent residents and 7 international students, 42 % of the team) for individual review by the ECO before access to US-origin technical data; the 14 Canadian citizens need the screening form on file but, unless they hold a citizenship of a country listed in ITAR §126.1, no further review for US-origin data.

This flag sets the ECO's workload. It does not determine anyone's access: if the classification worksheet shows no US-origin controlled technology in a subteam's work, the review for that subteam's members is quick, and for a project designed around openly documented parts, as EOSAT-1 is, it should be.

### 11.3.3 Onboarding and visitors

A new team member's first week includes four compliance steps, in order: the screening form to the ECO; a short briefing on the project's handling rules (where controlled material is stored, what may be shared outside the team, what goes through release review); assignment to a subteam whose material the ECO has cleared for that person; and an entry in the access log. A visitor gets the briefing and an escort, and is shown only material that is published or that the ECO has cleared for the visitor's nationalities.

The visiting-researcher case is where university projects most often slip, because a visit is informal and the material is on a laboratory screen. The handbook's rule that intangible transfers are controlled [GAC-EBC-HB] makes a demonstration of an unpublished, controlled design to a foreign visitor an export. EOSAT-1's register item C-05 (visitor and laboratory access procedure, at SRR) exists for this.

### 11.3.4 Partners and data location

International partners bring two further questions. A partner agreement must say which side's export rules apply to which material and who obtains permits, which is a contract matter for counsel. Shared storage must be placed where the rules allow: a cloud folder hosted outside Canada, or accessible to partner staff abroad, turns every upload of controlled material into an export. EOSAT-1's ground-station partners (Norwegian and German operators of four of the five stations in `orbit.yaml`, E-2) receive telemetry and imagery under the RSSSA data protection plan (Chapter 7) and need no design technology; the agreements should say so, so that the boundary is documented.

---

## 11.4 Publishing and open source

### 11.4.1 Theses, papers and presentations

Publication is the purpose of a university project and also the event that moves technology into the public domain. A release review before publication protects the student and the institution without stopping the work. Figure 11.2 shows EOSAT-1's release review.

![Figure 11.2](figures/out/fig_L1_11_2_release_review.png)

**Figure 11.2** — Release review for a paper, thesis chapter, presentation, code or configuration. The decision boxes follow the ECL General Technology and General Software Notes and the EAR's published and fundamental-research provisions.

*[Source: GAC-ECL-GUIDE-26; US-EAR §§734.7–734.8; figure `figures/scripts/fig_L1_11_2_release_review.py`]*

The review starts from the classification worksheet. Does the draft contain technology or software that a controlled item needs, judged against the classification worksheet? If not, it is released and the decision recorded. If it does, is the content already in the public domain or the product of basic scientific research, with evidence (a citation to the published source, or the nature of the work)? If not, does it rest on proprietary, supplier or US-origin data received under an agreement? If yes, the controlled detail is removed or generalised and the draft re-reviewed; if no, the draft carries new controlled content and the ECO decides whether publishing it is acceptable (in which case publication puts it in the public domain) or whether it must be held and, if it must be shared before publication, licensed.

A draft sent to co-authors abroad, to a foreign reviewer, or to a cloud service is a transfer before it is a publication; the EAR treats submission for publication as publishing for US-origin material (§734.7(a)(5)), but the ECL's public-domain definition turns on actual availability without restriction, so for Canadian-controlled technology the release review should precede the first transfer outside the team. A thesis embargo (a delay requested for patent filing or a sponsor's review) keeps the thesis unpublished during the embargo, so controlled content in it stays controlled until the embargo ends.

### 11.4.2 The simulator and its configurations

The open simulator behind this book series is EOSAT-1's most interesting case. ECL item 1-9.A.4.f.2 controls simulators specially designed for "verification of operational procedures" (command-sequence confirmation, training, rehearsals and operational analysis) for controlled spacecraft, and ECCN 9A515.b controls training simulators on the US side (Chapter 8) [GAC-ECL-GUIDE-26; US-EAR]. The simulator is published on an open repository, which places its code in the public domain under the General Software Note's definition. The project's practice needs care at two points, listed here.

- **Before publication.** Code and configurations under development are not yet public. A branch containing a configuration modelled closely on a real, controlled spacecraft, shared with a team member abroad before it is merged into the public repository, is a transfer of unpublished software.
- **Configuration specificity.** A generic simulator is one thing; a configuration that reproduces the operational procedures of a specific controlled spacecraft, built from that spacecraft's unpublished documentation, is technology for the "use" of that spacecraft. EOSAT-1 is a teaching spacecraft whose configuration is built from openly documented CubeSat hardware, so its configuration is publishable; a future configuration of a real mission's spacecraft might not be.

**Design-review finding L1-DR-14.** The simulator repository has no recorded export review. The publication release covers what is published, but the project has no written decision that EOSAT-1's configurations are free of unpublished controlled technology, no rule for what may be added to the public repository, and no process for configurations of other spacecraft. *Options:* (1) a one-time ECO review of the repository and a short export statement in it, plus the release review of Figure 11.2 for every merge that adds a spacecraft configuration; (2) keep spacecraft-specific configurations in a private repository by default, publishing each after review; (3) do nothing and rely on the publication release, which leaves pre-publication transfers unexamined. *Recommendation for the author:* option 1, which keeps the open model and documents it. This is PLAN.md question Q7, and the register carries it as item C-08.

### 11.4.3 Code, data and the open-data policy

EOSAT-1's open-data policy (E-3: Level-1 and higher products under CC BY 4.0 within 24 h) concerns imagery, which the RSSSA and its data protection plan govern (Chapter 7); export controls on technology do not reach it. Flight software and ground software written by the team follow the same release review as papers. Encryption is the one software area where publication does not settle the question: the General Software Note's first entry does not release software controlled by the ECL's information-security category, and the EAR's published-software release excludes most encryption software (§734.7(b)) [GAC-ECL-GUIDE-26; US-EAR]. A team that adds command authentication or link encryption should have the ECO review that code before it is published.

---

## 11.5 Records and audits

### 11.5.1 What to keep

The compliance file is the project's memory. It holds the register; the classification worksheets; screening records; release-review decisions; permits, exemption records and advisory opinions; licence applications, licences and correspondence with ISED, GAC and TC; the launch agreement and its waivers; insurance certificates; the debris and casualty analyses with their inputs; and the reports filed during operations. The test of the file is whether a person who joins the project after every current member has left could answer a regulator's question from it.

### 11.5.2 How long to keep it

Retention periods come from each regime. The EAR's rule is concrete: records the EAR requires are kept for five years from the latest of the export of the item, any known re-export, transfer or diversion, or any other termination of the transaction (15 CFR §762.6) [US-EAR]. Canadian permits carry their own conditions; the ECO should state the Canadian periods in the project's retention schedule (register item C-03).

For EOSAT-1, the latest events can be read from the mission timeline. The flight unit ships to the US integration site on 2026-07-06 (Chapter 8's launch-campaign timeline). Five years after that is 2031-07-06. But the satellite remains in orbit, and under the university's control, until its re-entry, which Chapter 13's calendar places at 2032-11-04 at solar minimum after a disposal at the end of operations (2028-08-20). If the export transaction is regarded as running until the item ceases to exist, five years after re-entry is 2037-11-04. Liability considerations point the same way: claims under the Liability Convention can arise at re-entry and are presented up to a year after the damage or identification (Chapter 10), and the Cosmos 954 settlement came more than three years after the event.

The defensible rule for a university is the conservative one: keep the export and licensing file until five years after re-entry or the end of all obligations, whichever is later. For EOSAT-1 that spans 11.3 years from the shipment to the end of retention. The rule should be written as a requirement with an owner:

> **C-03.** The project shall retain the export and licensing file defined in the retention schedule until five years after the later of EOSAT-1's re-entry and the closure of all licence obligations, in the custody of the institution's export control office. Verification: inspection of the archive index at ELR and annually thereafter.

The custody clause matters more than the period. A file kept on a student's laptop or a project drive that is deleted when the grant ends does not exist in year eight. The ECO, or the institution's records office, holds the archive.

### 11.5.3 Audits

An internal audit at each major review checks a sample of the file against the register: are the screening forms on file for current members, does each published paper have a release decision, do the classification worksheets cover the current bill of materials? The CE prepares the audit; the ECO performs it for export items and the PI for licensing items. An external audit (a regulator's inspection or a funder's review) then finds a file that has already been checked.

---

## 11.6 Integrating compliance with design reviews

### 11.6.1 Allocating obligations to gates

Compliance work slips when it is a separate track with its own deadlines that nobody reviews. The fix is to allocate every register item to the ECSS review by which it must close, so that the review board checks it with the technical items. Table 11.1 lists EOSAT-1's project-level register, 26 items, with the review that closes each. Chapter 14 holds the full mission register (44 items, including obligations that arise during operations); the 26 here are the items the university's own processes produce.

**Table 11.1** — EOSAT-1 project compliance register (the university-process subset), by closing review.

| ID | Obligation | Source | Owner | Evidence | Closes at |
|---|---|---|---|---|---|
| C-01 | Screen team members, visitors and partners before access to controlled technology | GAC-EBC-HB | ECO | screening record per person | MDR |
| C-02 | Adopt a publication and release-review procedure | GAC-ECL-GUIDE-26 | CE | approved procedure | MDR |
| C-03 | Set the records-retention rule | US-EAR | ECO | retention schedule | MDR |
| C-04 | Decide whether Controlled Goods Program registration is needed | PSPC-CGP | ECO | written determination | SRR |
| C-05 | Visitor and laboratory access procedure | GAC-EBC-HB | CE | procedure; access log | SRR |
| C-06 | ITU advance publication information filed through ISED | ITU-RR-24 | CE | API reference | PDR |
| C-07 | Classify every bill-of-materials item | GAC-ECL-GUIDE-26 | CE | classification worksheet | PDR |
| C-08 | Export review of the simulator configuration (L1-DR-14) | GAC-ECL-GUIDE-26 | ECO | release decision record | PDR |
| C-09 | Article 21 PFD compliance demonstration (E-5) | ITU-RR-24 | SE | analysis; design change record | PDR |
| C-10 | UHF beacon service decision | IARU-INFO | SE | decision record | PDR |
| C-11 | Debris mitigation plan | ISED-SMSE-009-26 | SE | plan; lifetime analysis | PDR |
| C-12 | ISED space station licence application | ISED-CPC-2-6-02 | CE | application; acknowledgement | CDR |
| C-13 | RSSSA operating licence application | CA-RSSSR | CE | application; acknowledgement | CDR |
| C-14 | System Participant and ground-station service agreements | GAC-RSSSA-GUIDE | PI | signed agreements | CDR |
| C-15 | Re-entry casualty expectation (L1-DR-13) | CA-RSSSR | SE | casualty analysis (L2) | CDR |
| C-16 | Supplier export documents and re-export conditions | US-ITAR | ECO | supplier statements; licences | CDR |
| C-17 | Launch services agreement: liability, waiver and insurance clauses | US-14CFR440 | Legal | counsel's review memo | CDR |
| C-18 | Technical-data exchange plan with broker and provider | US-EAR | CE | data exchange log | CDR |
| C-19 | Payload information for the FAA payload review | US-14CFR450 | CE | payload data package | CDR |
| C-20 | Verify emission cessation by telecommand on the flight model | ITU-RR-24 | SE | test report | QR/AR |
| C-21 | Export permit or exemption record for shipment to the launch site | CA-EIPA | ECO | permit or exemption record | QR/AR |
| C-22 | ISED licence operational at least 60 days before launch | ISED-N2 | CE | ISED notice | ORR |
| C-23 | Registration information to GAC after launch | UN-REG | CE | submission copy | Ops |
| C-24 | Annual reports and fees | ISED-N2 | CE | report copies; receipts | Ops |
| C-25 | Decommissioning notice to ISED six months ahead | ISED-CPC-2-6-02 | CE | notice copy | ELR |
| C-26 | Close-out: registry update and records archive | UN-REG | CE | archive index | ELR |

*[Source: `analysis/ch11_compliance.py`, also written as `analysis/ch11_register.csv`; source keys as cited]*

Table 11.2 counts the items by review.

**Table 11.2** — EOSAT-1 project register items closing at each review.

| Review | MDR | SRR | PDR | CDR | QR/AR | ORR | Ops | ELR |
|---|---|---|---|---|---|---|---|---|
| Items closing | 3 | 2 | 6 | 8 | 2 | 1 | 2 | 2 |
| Cumulative | 3 | 5 | 11 | 19 | 21 | 22 | 24 | 26 |
| Cumulative share | 12 % | 19 % | 42 % | 73 % | 81 % | 85 % | 92 % | 100 % |

*[Source: `analysis/ch11_compliance.json`]*

### 11.6.2 What each review checks

The distribution says where the compliance workload falls: 42 % of the items close by PDR and 73 % by CDR. The PDR is the review at which regulatory findings must become design decisions, because after PDR the cost of changing the transmitter's power levels or the beacon's band rises with every built unit. EOSAT-1's three open findings (C-09 Article 21, C-10 beacon service, C-15 casualty expectation) all sit at PDR or CDR for that reason.

The compliance gate items a review board should check are:

- **MDR:** the compliance organisation (RACI, CE named, ECO engaged), the release-review procedure, the retention rule, and the first screening of the team.
- **SRR:** the controlled-goods determination, the visitor procedure, and the regulatory requirements written into the system requirements as "shall" statements with verification methods (Chapter 1).
- **PDR:** the ITU advance publication filed; the classification worksheet for the preliminary bill of materials; the simulator's export review; the Article 21, beacon and debris decisions closed or converted to design changes.
- **CDR:** the licence applications submitted; the agreements signed or in final draft; the casualty analysis; supplier export documents on file; counsel's review of the launch agreement; the payload data package.
- **QR/AR and ORR:** emission cessation verified on the flight model; the shipment's export record; the ISED licence operational.
- **Operations and ELR:** registration submitted; reports filed; decommissioning notice; archive closed and handed to the ECO.

Each item enters the review data package as a line with its evidence; an item without evidence is an open action against the review, like any technical item.

---

## 11.7 Worked example: the EOSAT-1 project compliance plan

### 11.7.1 Inputs

- **Team composition:** 24 members (14 Canadian citizens, 3 permanent residents, 7 international students) and about 10 visitors a year (X11-1, assumption).
- **Operator and launch:** a Canadian university operating from Ottawa; rideshare from a US launch site through a broker; five ground stations, four operated abroad (E-2).
- **Bill of materials:** the reference parts named in the configuration comments, countries of origin to be verified from datasheets (E-4); Chapter 8's classification.
- **Software:** the open simulator in `sim/`, published; EOSAT-1 configurations in `sim/configs/eosat1/`.
- **Timeline:** T-0 2026-08-20; shipment to the US integration site 2026-07-06 (Chapter 8); end of operations 2028-08-20 and re-entry at solar minimum 2032-11-04 (Chapter 13).
- **Rules:** as cited in Table 11.1; EAR five-year retention (§762.6).

### 11.7.2 Method

TOOLS.md specifies a `c2o-compliance register` command for this task; on 1 December 2026 the `tools/compliance` package did not yet exist in the repository, so `analysis/ch11_compliance.py` stands in for it with a hand-coded rule list. The script:

1. builds the 26-item register, each item with a source key, owner, evidence and closing review, and checks every source key against SOURCES.md and the chapter source files;
2. counts the items by review and computes the cumulative share;
3. checks the RACI for one accountable and at least one responsible role per task;
4. flags team members for individual ECO review (permanent residents and international students);
5. computes the retention dates under §762.6 from the shipment and from re-entry.

### 11.7.3 Results

- **Register:** 26 items, all with verified source keys; 23 open and 3 design-review findings (C-09, C-10, C-15). Owners: the CE holds 13 items, the ECO 6, the SE 5, the PI 1 and counsel 1.
- **Gate allocation:** 3, 2, 6, 8, 2, 1, 2 and 2 items closing at MDR, SRR, PDR, CDR, QR/AR, ORR, operations and ELR; 42 % closed by PDR and 73 % by CDR (Table 11.2).
- **RACI:** all ten tasks pass; the ECO is accountable for five and the PI for five.
- **Screening:** 10 of 24 members (42 %) flagged for individual ECO review before access to US-origin technical data.
- **Retention:** five years from shipment ends 2031-07-06; five years from re-entry at solar minimum ends 2037-11-04; the plan adopts the later date, a span of 11.3 years from shipment.
- **Findings:** L1-DR-14 (no recorded export review of the simulator repository), added to the PDR items as C-08.

The compliance plan itself is then a short document with five sections: the organisation (Figure 11.1 and the named people), the procedures (screening, onboarding, visitors, release review, records), the register (Table 11.1, kept as `ch11_register.csv` under configuration control), the gate items (§11.6.2), and the retention schedule (§11.5.2).

### 11.7.4 Sanity checks

- **Register arithmetic.** The per-review counts sum to 26, the register length, and the cumulative share reaches 100 % at ELR.
- **Cross-chapter.** Every item of Table 11.1 has a counterpart in Chapter 14's 44-item mission register (the university-process items C-01 to C-05 fall under its export-release and compliance-plan lines), and the dates the plan uses (ISED application, RSSSA application, operational licence) are those of NUMBERS.md H5. Where the two registers place an item at different reviews (emission cessation: CDR there for the design, QR/AR here for the flight-model test), the earlier review checks the design and the later one the evidence. Chapter 14's register is larger because it also carries spectrum, debris and operations obligations that the university's processes do not generate.
- **Date arithmetic.** Five years after 2026-07-06 is 2031-07-06 and after 2032-11-04 is 2037-11-04; neither interval needs a 29 February adjustment because neither start date is 29 February.
- **Realism.** A CE holding half of the register's items is consistent with the position's purpose in D1, and is the reason the RACI names a deputy.

---

## 11.8 How you know you are compliant

- **Organisation:** verified by inspection of the RACI and the named people at MDR, and at each review after a change of cohort.
- **Screening and access:** verified by audit of a sample of screening forms and access-log entries against the current team list.
- **Release reviews:** verified by a release decision on file for every published paper, thesis, presentation and repository merge that adds a spacecraft configuration.
- **Register:** verified at each review; an item without evidence is an open action.
- **Records:** verified by inspection of the archive index at ELR and annually until the retention date, with custody held by the ECO.

---

## Summary

University projects need explicit compliance organisations because their people change every year. EOSAT-1 assigns each recurring task to one accountable role (the export control office for export decisions, the PI for licensing and contracts) and gives most of the work to a compliance engineer, with a deputy named from the next cohort. Canadian export controls apply to intangible transfers as much as to shipments; the ECL's General Technology Note releases technology in the public domain (made available without restriction on further dissemination) and basic scientific research (work not directed towards a practical aim, which excludes most spacecraft engineering). For US-origin material, the EAR treats published and fundamental-research results as outside its scope, and counts submission for publication as publishing; the ITAR's fundamental-research release applies only to US institutions, and its Canadian exemption depends on the recipient being a Canadian-registered person.

A release review before every publication and every merge of a spacecraft configuration lets a team publish without exporting controlled technology by accident; EOSAT-1's simulator repository needs a one-time recorded export review (finding L1-DR-14). Records are kept for at least the EAR's five years from the latest event, which for a satellite that stays in orbit points to five years after re-entry: 2037-11-04 for EOSAT-1, 11.3 years after shipment. The project register of 26 items is tied to the ECSS reviews, with 42 % closing by PDR and 73 % by CDR, so that compliance is reviewed with the design.

---

## Problems

**11.1** Draft the RACI for EOSAT-1's compliance tasks with the seven roles of §11.1.1, so that each task has one accountable role and at least one responsible role. Count how many tasks each role is accountable for in your chart and compare with Figure 11.1.

**11.2** Screen three drafts against the General Technology Note: (a) a conference paper describing EOSAT-1's attitude-control algorithm, derived entirely from published textbooks and the open simulator; (b) a thesis chapter containing a supplier's unpublished thruster qualification data received under a non-disclosure agreement; (c) a poster with EOSAT-1's power budget built from public datasheets. For each, state the decision and the reason.

**11.3** Plan the onboarding of a foreign exchange student joining the AOCS subteam for one term, listing the steps in order, the role responsible for each, and what changes if the subteam's work uses a US-origin star tracker's interface documentation.

**11.4** Write the records-retention requirement for EOSAT-1's export file, and compute the retention end date if the governing event is (a) the shipment on 2026-07-06, (b) re-entry at solar minimum on 2032-11-04. How many years separate the shipment from the later end date?

**11.5** From Table 11.1, list the register items that close at PDR and at CDR, and compute the cumulative share of the register closed by each review.

**11.6** A larger team has 30 members: 18 Canadian citizens, 4 permanent residents and 8 international students. Using the rule of §11.3.2, how many members does the CE flag for individual review, and what share of the team is that?

**11.7** Explain why a Canadian university cannot rely on the ITAR's fundamental-research release, and identify the provision of the ITAR that governs a Canadian university's receipt of a USML article from a US supplier.

**11.8** A student submits a manuscript containing results derived from US-origin software documentation to an international journal on 1 March and it is accepted on 1 June. Under 15 CFR §734.7(a)(5), when did the US-origin content become "published"? Would the same date apply to Canadian-controlled technology in the manuscript under the ECL's public-domain definition?

### Answers

**11.1** Figure 11.1 has the ECO accountable for five tasks (screening, classification, release review, export permits, records) and the PI for five (spectrum filings, RSSSA application, launch contract review, register upkeep, licence reporting). Any chart that gives every task exactly one A and at least one R passes the check.

**11.2** (a) Release: the content is in the public domain (published sources and the published simulator); record the decision. (b) Hold: proprietary supplier data under an agreement; remove or generalise the data and re-review, and check the supplier's export statement. (c) Release, provided the datasheets are public and the budget adds no controlled design detail; record the decision.

**11.3** Screening form to the ECO (CE responsible, ECO accountable); handling briefing (CE); ECO clearance of the subteam's material for the student's nationalities; assignment and access-log entry (subsystem lead); exit check at the end of the term. With US-origin interface documentation, the ECO must also decide whether the documentation is subject to the EAR or ITAR and whether a release to the student is authorised before access.

**11.4** Requirement C-03 of §11.5.2. (a) 2031-07-06; (b) 2037-11-04; 11.3 years from shipment to the later date.

**11.5** PDR: C-06 to C-11 (6 items), cumulative 11 of 26, 42 %. CDR: C-12 to C-19 (8 items), cumulative 19 of 26, 73 %.

**11.6** 12 members (4 + 8), 40 % of the team.

**11.7** The ITAR's public-domain definition (§120.34(a)(8)) covers fundamental research only at accredited institutions of higher learning in the United States. A Canadian university's receipt of an unclassified USML article without a licence is governed by the Canadian exemption, §126.5(b), for Canadian-registered persons, with re-exports or retransfers needing DDTC approval (§126.5(d)).

**11.8** On submission, 1 March, since §734.7(a)(5) treats submission to editors or reviewers with the intention of publication as publishing. Not necessarily for Canadian-controlled technology: the ECL's definition turns on the material being made available without restriction on further dissemination, which happens on publication (on or after 1 June); the release review should therefore precede the 1 March submission.

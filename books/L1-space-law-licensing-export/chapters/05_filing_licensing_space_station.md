# Chapter 5 — Filing and Licensing a Space Station

> **Recommended background.** Chapter 4 (services, allocations, the Article 21 power flux-density limit and emission designators). Chapter 1 (the legal hierarchy and how a licence condition becomes a requirement). *Concurrent Spacecraft Design* (D1) Chapter 2 surveys spectrum licensing in a page; this chapter gives the procedure in full. *Spacecraft Communications* (S8) owns the link budgets quoted here, and *Spacecraft Mission Operations* (O1) Chapter 19 turns the end-of-life conditions into operations cards.

A satellite transmitter needs permission at two levels before it radiates. The national administration licenses the space station under its own law, and the same administration files the station's characteristics with the International Telecommunication Union (ITU) so that other administrations know of it, can object if it would interfere with their systems, and in the end recognise it internationally. The two processes run in parallel, share most of their data, and each has deadlines that are counted from the date the satellite is brought into use. A team that starts either too late cannot launch on time, and a team that starts the ITU filing too early can find its filing expired before the satellite flies.

This chapter takes a small low Earth orbit (LEO) satellite through both levels: the choice of ITU procedure, the content of an advance publication and a notification, the milestones of the Radio Regulations and the Canadian licence application under Innovation, Science and Economic Development Canada's (ISED) client procedure circular CPC-2-6-02. It ends with the EOSAT-1 filing: the procedure chosen, the calendar counted back from launch, and the data sheet an advance publication would carry, together with a design-review finding on how much spectrum EOSAT-1 should ask for.

Every regulatory statement in this chapter is dated to 1 December 2026 and cites the primary instrument by its identifier and version. The chapter is an engineering guide and is not legal advice. Filings to the ITU are made by the administration, never by the operator, and the conditions of a real licence govern over any general statement made here.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Choose the ITU procedure for a small LEO satellite (advance publication under No. 9.1, coordination under No. 9.30 where the band requires it, or the short-duration mission procedure of Resolution 32) and justify the choice from the allocation and the Bureau's guidance
2. Prepare the content of an advance publication and of a notification, and the earth-station data that go with them
3. Plan the ITU milestones (Nos. 9.1, 11.25, 11.44 and, where it applies, No. 11.44C) against a launch date, together with ISED's filing window, service standard and the 60-day operational-licence condition
4. Prepare an ISED space station licence application under CPC-2-6-02, including the demonstration of compliance with Articles 5, 21 and 22 and the space debris mitigation plan
5. Explain the standard conditions of licence (ISED's N2) and the duties that fall between licence grant and launch

---

## 5.1 Two levels: the administration and the ITU

The Radio Regulations (RR) are a treaty instrument. Canada, like every ITU Member State, undertakes to apply them to the stations under its jurisdiction, and it does so through the *Radiocommunication Act*, which gives the Minister the power to issue radio authorisations, and through the procedures and conditions ISED publishes under that Act [CA-RADIO-ACT; ITU-RR-24]. An operator therefore never deals with the ITU directly. It applies to ISED for a licence, and ISED, acting as the notifying administration, submits the ITU filing on the operator's behalf through the Bureau's electronic submission system [ISED-CPC-2-6-02 §5.2; ITU-NGSO].

The two levels answer different questions. The national licence answers whether this operator may operate this station, on what conditions, and with what obligations to the Canadian public (debris mitigation, reporting, fees). The ITU process answers whether the station's frequency assignments can coexist with everybody else's, and, once recorded in the Master International Frequency Register (MIFR), gives those assignments international recognition: other administrations must take them into account. A satellite with a Canadian licence and no ITU recording can be operated, but it has no international standing if a foreign system interferes with it, and it cannot claim protection.

Both levels draw on one data set: orbit, frequencies, emissions, power, antenna characteristics, earth stations and dates. Much of the engineering work of licensing is assembling that data set once, keeping it under configuration control, and making sure the licence application, the ITU filing and the spacecraft as built say the same thing. ISED's circular makes the consistency an explicit requirement: the technical plan in a licence application must be consistent with the ITU filing [ISED-CPC-2-6-02 §5.1.6].

*[Source: ISED-CPC-2-6-02, Issue 7, April 2026, §§5.1.6, 5.2]*

---

## 5.2 The ITU procedures

### 5.2.1 Advance publication (No. 9.1) and comments (No. 9.3)

For a non-geostationary (non-GSO) satellite network in a band that is not subject to coordination under Section II of Article 9, the first step is advance publication information (API). The Bureau's guidance for non-GSO filers states the rule plainly: an API under No. 9.1 for bands not subject to coordination, a coordination request under No. 9.30 for bands that are [ITU-NGSO]. The Bureau's small-satellite page adds that most small satellites follow the non-coordinated API route [ITU-SMALLSAT-WEB].

No. 9.1 sets the timing. The API is sent not earlier than seven years and preferably not later than two years before the planned date of bringing into use (BIU) [ITU-RR-24, No. 9.1]. The first limit is absolute; the second is a recommendation. Once the Bureau publishes the API, other administrations have a period in which to comment under No. 9.3 if they foresee difficulties for their own existing or planned systems, and the notifying administration then works to resolve them.

Comments under No. 9.3 are the main avoidable delay for a small satellite. The Bureau addressed the 2 GHz bands that most small satellites use for telemetry, tracking and command in Circular Letter CR/420 of 31 August 2017. It confirmed that the bands 2 025–2 110 MHz (Earth-to-space) and 2 200–2 290 MHz (space-to-Earth) are not subject to coordination under Section II of Article 9 for non-GSO systems, and it asked administrations filing in them to give specific data in the API (the frequencies and bandwidths actually used) instead of declaring the whole band, because filings that claim the whole band attract No. 9.3 comments from every administration with systems in it [ITU-CR420]. Section 5.5.4 applies this to EOSAT-1.

*[Source: ITU-RR-24, Nos. 9.1, 9.3; ITU-CR420, 31 August 2017]*

### 5.2.2 Coordination (No. 9.30) and when it applies to non-GSO systems

Where a band is subject to coordination, the first filing is a coordination request (CR/C) under No. 9.30, and the network must be coordinated with every administration whose assignments could be affected before it can be notified with full protection. Coordination applies band by band and service by service, so the question is answered from the Table of Frequency Allocations and its footnotes for each frequency the mission uses (Chapter 4). ISED's circular mirrors the split: a CR/C for unplanned bands subject to coordination, an API for unplanned bands not subject to coordination, and Appendix 4 information for planned bands [ISED-CPC-2-6-02 §5.2].

For a university Earth-observation satellite in S-band, coordination is the exception. It becomes the rule when a mission adds a payload downlink in a band where coordination applies, or flies a constellation large enough to fall under the non-GSO coordination provisions written for fixed-satellite and mobile-satellite systems. Problem 5.1 asks you to sort three missions on this basis.

### 5.2.3 Notification, recording and bringing into use (Art. 11)

Notification is the step that leads to recording in the MIFR. Under No. 11.25 the notice is sent not earlier than three years before the assignments are brought into use [ITU-RR-24, No. 11.25]. The Bureau examines the notice, and an assignment that passes is recorded with a date that establishes its international standing.

Two further rules bound the process. No. 11.44 requires the assignments to be brought into use within seven years of the date the Bureau received the API (or the coordination request); a filing whose satellite has not flown by then lapses, and the administration must start again [ITU-RR-24, No. 11.44; ITU-NGSO]. No. 11.44C adds a 90-day bringing-into-use rule, under which a non-GSO satellite must be deployed and maintained in one of the notified orbital planes for a continuous period of 90 days; the 2024 text applies it to non-GSO systems in the fixed-satellite, mobile-satellite and broadcasting-satellite services [ITU-RR-24, No. 11.44C]. An S-band telemetry and command network in the space operation and Earth exploration-satellite services is outside that list, so for EOSAT-1 No. 11.44C does not apply. A team should still check it for every band it files, because a mission that adds a fixed-satellite payload would be caught.

*[Source: ITU-RR-24 (2024 edition), Nos. 11.25, 11.44, 11.44C]*

### 5.2.4 Resolution 32: short-duration missions

The World Radiocommunication Conference of 2019 created a lighter procedure for non-GSO missions of short duration, carried in the 2024 Regulations as Resolution 32 (Rev. WRC-23) [ITU-RR-24]. The Bureau's Resolution 32 page sets out the eligibility conditions as they stood in the WRC-19 text: a validity period of the assignments not exceeding three years, no more than ten satellites, and assignments in bands not subject to coordination under Section II of Article 9. It describes the notification as following launch, no later than two months after bringing into use [ITU-RES32]. The page describes the WRC-19 text; a filer must read the Rev. WRC-23 text in the 2024 Regulations before relying on any detail.

The appeal of Resolution 32 is speed: a mission that would otherwise wait for the API's comment period can be filed closer to launch. Its constraint is the three-year limit, which applies to the frequency assignments themselves. A mission that might be extended, or whose disposal phase runs on, gains little by saving a few months at the start if it must refile later.

### 5.2.5 Cost recovery

The ITU recovers part of the cost of processing satellite filings from the notifying administration, which passes the charge to the operator. ISED's circular states that the applicant pays the ITU cost-recovery charges once ISED has sent the filing, whatever the outcome of the licence application [ISED-CPC-2-6-02 §5.2]. The joint UNOOSA–ITU handout for small satellites quotes 570 Swiss francs for an API and 7 030 Swiss francs for a notification of a non-GSO network not subject to coordination, and notes that amateur-satellite filings incur no cost recovery [UNOOSA-SMALLSAT]. The handout is some years old. The Bureau's cost-recovery presentation to its seminar of December 2024 gives the same two amounts, under Council Decision 482 as modified in 2024, and adds two rules that a budget needs. Each Member State may have the publications for one satellite network a year free of charge, if it nominates that network before the payment period ends, and an invoice is payable within six months of its date, after which the Bureau cancels the publication of an unpaid filing [ITU-COSTREC-24]. A university should not assume that Canada would spend its free network on a CubeSat. Whether the amounts have changed since December 2024 is to be confirmed against Decision 482 on the Bureau's cost-recovery page, so a budget must use the current schedule obtained through ISED. The Bureau's small-satellite page adds that the amateur exemption applies only to filings in which every assignment is in the amateur-satellite service [ITU-SMALLSAT-WEB], a point Chapter 6 returns to.

### 5.2.6 Tools: SpaceCap, SpaceVal and e-Submission

The ITU distributes free software for preparing and checking filings. SpaceCap captures the Appendix 4 data, the validation software checks the file for completeness and consistency, and filings are lodged through the Bureau's e-Submission system; the Bureau's non-GSO guidance also refers to its web-based data capture (GIMS for the graphical data) [ITU-NGSO]. ISED requires an operator account and user identifier for e-Submission before it can submit on an operator's behalf [ISED-CPC-2-6-02 §5.2]. The *Handbook on Small Satellites* (R-HDB-65, 2023), developed under Resolution ITU-R 68, walks through the regulatory path with the same tools and is the best free introduction for a team doing this the first time [ITU-HDB65].

Before choosing frequencies a team also wants to see what others have filed. Since December 2024 the place to look is the Bureau's Space Explorer, which replaced the two older web applications, the Space Network List (SNL online) and the Space Network Systems database (SNS online). Without an account it produces lists of networks and earth stations and summary dashboards of each notice. The detail of a notice, such as its emission characteristics, needs a login: a TIES account, which the ITU gives free to its members' staff, or a one-year subscription at 630 Swiss francs. The data are refreshed every two weeks with each issue of the Bureau's International Frequency Information Circular (BR IFIC), which has been distributed on line and as a downloadable disc image since 1 January 2025, with the DVD sent only on request [ITU-SPACEEXPLORER; ITU-SNS-25; ITU-BRIFIC-ACCESS]. A university that is an ITU Academia member can ask its TIES focal point for accounts; one that is not can still do a first search of the 2 GHz and UHF filings near its orbit in the public part.

*[Source: ITU-SPACEEXPLORER; ITU-SNS-25; ITU-BRIFIC-ACCESS, all as read on 15 December 2026]*

![Figure 5.1](figures/out/fig_L1_05_1_itu_flow.png)

**Figure 5.1** — ITU filing flow for a non-GSO network in bands not subject to coordination, from the operator's data to the recorded assignment, with the RR provisions that set each deadline. The Resolution 32 variant is noted at the foot.

*[Source: ITU-RR-24, Nos. 9.1, 9.3, 11.25, 11.44; ITU-NGSO; ITU-RES32; ISED-CPC-2-6-02 §5.2. Drawn for this book.]*

---

## 5.3 Licensing in Canada (ISED)

ISED licenses space stations under CPC-2-6-02, *Procedure for the Submission of Applications for Spectrum Licences for Space Stations*, Issue 7 of April 2026. The circular sets out who may apply, what an application contains, how the ITU filing is handled, and the service standard, and it points to the standard conditions of licence published as N2 [ISED-CPC-2-6-02; ISED-N2]. The debris requirements it refers to were changed by ISED's decision SMSE-009-26 (Chapter 12). Issue 7 cites that decision as "SMSE-005-26"; the decision page itself carries SMSE-009-26, which is the number this book uses (Chapter 1 discusses the discrepancy) [ISED-SMSE-009-26].

### 5.3.1 Eligibility and Canadian direction and control

The applicant must state how it is eligible to hold a radio authorisation under section 9 of the *Radiocommunication Regulations*, and a corporate applicant gives its incorporation name, date, jurisdiction and number [ISED-CPC-2-6-02 §5.1.2]. For a university the corporation is the university itself; the mission team applies through it, with an officer who can bind it.

Canadian direction and control is the condition that most affects mission architecture. For a non-GSO system the circular requires both the primary physical control facility and the network operations centre to be in Canada and to perform telemetry, telecommand and control, with staff in Canada able to initiate commands for those functions. A geostationary operator may keep its primary facility abroad if it has a Canadian secondary facility able to perform station-keeping, manoeuvres, payload switching and safe-mode entry within 24 hours of an ISED request; that option is not offered to non-GSO systems. Where facilities or agreements are not finalised at the time of application, ISED imposes a condition of licence instead [ISED-CPC-2-6-02 §5.1.3 and Annex B].

The rule says nothing against ground stations abroad. A non-GSO mission typically needs high-latitude stations to see its satellite often, and those stations may be in other countries and operated by other companies, provided the control facility that originates commands, and the operations centre, are in Canada. What the operator has to show is a command path that starts in Canada: the mission control system in Canada builds and releases the telecommands, and the foreign station relays them.

### 5.3.2 Application content

Section 5.1 of the circular lists what an application contains. For an engineer the items fall into five groups [ISED-CPC-2-6-02 §5.1].

1. **General and project information** (CPC-2-6-02 §5.1.1): contacts, frequencies and the spectrum requested in each band, orbital information, the type of service, capacity in megahertz and megabits per second, entry-into-service dates and expected life.
2. **Compliance with the Radio Regulations** (CPC-2-6-02 §5.1.4): the applicant must demonstrate compliance with a calculation or software output; a bare statement is not accepted. For each band it lists the allocations, quotes the relevant footnotes and shows how the technical requirements are met; it identifies the Article 3 limits that apply; it addresses the Article 5 allocations and the Article 21 power flux-density (PFD) limits in the technical content; and for Article 22 it provides the output of the ITU software or a manual calculation. Waivers are considered case by case.
3. **Technical plan** (CPC-2-6-02 §5.1.6): a system description, orbital parameters for a non-GSO system, a minimum dimension of 10 cm for LEO satellites, consistency with the ITU filing, coverage and spectrum-efficiency requirements (a minimum of 1 bit/s/Hz at the edge of coverage), collision-avoidance capability, and collision probabilities below 0.001 for objects larger than 10 cm and below 0.01 for small debris.
4. **Financial affidavit** (CPC-2-6-02 §5.1.7): notarised and signed no more than 60 calendar days before submission.
5. **Space debris mitigation plan** (CPC-2-6-02 §5.1.8): for every satellite, the de-orbit and debris measures described in operational detail; for LEO non-GSO satellites, de-orbit within five years of the end of operational life with at least 90 % probability of successful disposal (99 % encouraged); for non-GSO systems, an orbital environment assessment covering satellites within ±30 km of the proposed orbits, and the conjunction-assessment and avoidance procedures. Satellites with limited manoeuvrability must describe alternative mitigation measures.

Two of these items are traps for a small mission. The spectrum-efficiency figure of 1 bit/s/Hz is written for communications systems; a telemetry link with a strong code and a roll-off filter delivers less than one information bit per hertz of occupied bandwidth (EOSAT-1's SAFE and LOW rungs carry 0.32 bit/s per hertz of occupied bandwidth; only the QPSK HIGH rung, at 1.29 bit/s/Hz, passes), and an applicant should explain why the requirement does not fit a TT&C link, or ask for a waiver, before ISED raises it. And the Article 21 demonstration must be a real calculation at every elevation, which Chapter 4 showed EOSAT-1 fails as configured.

*[Source: ISED-CPC-2-6-02, Issue 7, §§5.1.1–5.1.8]*

### 5.3.3 Developmental licences

The circular provides a developmental licence for research, experimentation or technology demonstration. A developmental licence carries no pecuniary interest and may generate no revenue, and it is issued on a no-interference, no-protection basis: the station may not cause harmful interference and cannot claim protection from it [ISED-CPC-2-6-02 §7.4]. The circular gives no term for a developmental licence. Temporary licences of less than one year, which cannot be renewed, are a separate category (§7.3).

The no-protection condition is the engineering cost. A satellite whose only command link is licensed on a no-protection basis has no regulatory recourse if a stronger system interferes with its uplink. For a technology demonstration that can tolerate a lost week, this is acceptable. For a mission whose purpose is a continuous data product, it is a risk to be written into the risk register and weighed against the regular licence, whose application content is the same but whose standing is not. Section 5.5.1 makes that judgement for EOSAT-1.

The framework decision of May 2022 that set up the present licences and fees also limits where a developmental licence can be used. ISED decided that developmental licences are issued on a no-interference, no-protection basis for research and development, experimentation or technology demonstration without revenue, and the accompanying text states that they "will not be available for spectrum used for TT&C", because harmful interference to telemetry, tracking and command must be avoided. The same paragraph says that TT&C frequencies, including those of amateur satellites and amateur earth stations, receive standard licences, which typically fall under the minimum fee [ISED-SMSE-008-22, Decision D17 and para. 173]. For a CubeSat this matters, because a CubeSat's S-band and UHF links are TT&C links, and the payload data often share them.

How ISED applies the limit to a university mission is not stated in the decision, and this book's reading of CPC-2-6-02 §7.4 found no sentence on it (to be confirmed against Issue 7 and with ISED). One public example suggests that practice is more flexible than the paragraph reads. The University of New Brunswick's page for its VIOLET CubeSat lists a space station licence under CPC-2-6-02 described as developmental and amateur radio, a developmental spectrum licence under CPC-2-6-01 with a site approval and a call sign for the ground station, an IARU coordination letter and an ITU advance publication, and says that VIOLET is not an amateur radio satellite [UNB-VIOLET]. A team should therefore ask ISED, in its first contact and in writing, whether its command and telemetry links can be carried on a developmental licence, and plan on a standard licence until it has the answer. The fee is the same either way (§5.3.5).

### 5.3.4 Earth stations at home and abroad

A space station licence covers the transmitters on the satellite. The earth stations that talk to it need their own authorisations. CPC-2-6-02 names the two Canadian routes: site-approved earth station licences under CPC-2-6-01 and generic earth station licences under CPC-2-6-03 [ISED-CPC-2-6-02 §4], and the N2 conditions require the space station licensee's earth stations to be licensed [ISED-N2]. A station outside Canada is authorised by the administration of the territory where it sits, under that country's law; when a mission buys passes from a commercial network, the network operator normally holds the station licences and the mission's task is to supply the data the provider's regulator needs to add its satellite to the station's authorisation. O1 Chapter 10 describes the operational side of onboarding a satellite to a commercial station, where spectrum licensing is usually the slowest step.

The Canadian earth station procedure has its own content and its own clock. CPC-2-6-01, Issue 6 of September 2023, requires an earth station that performs telemetry, telecommand and control to be licensed before it operates, even when it uses amateur radio service bands (§4.1), so a university ground station in the amateur UHF band that commands a satellite is a licensed earth station and not only an amateur station. The technical information in a site approval application must be certified by a person licensed by a provincial association or order of engineers (§5). The service standards are 77 calendar days for the spectrum licence and 49 calendar days for a site approval under it (§10), and ISED advises filing as early as possible but no earlier than two years before the station enters service, a limit set by international coordination (§6.2.2) [ISED-CPC-2-6-01]. A team that builds its own station needs a licensed engineer to sign the antenna, emission and site data, and should find that person before the application is drafted.

For EOSAT-1 this means two Canadian stations (Iqaluit and Inuvik) that need ISED earth station authorisations for the S-band uplink and downlink, and three foreign stations (Svalbard, Troll and O'Higgins) whose operators obtain the authorisations from their own administrations, with a station in Antarctica raising questions that the station's provider normally answers.

### 5.3.5 Fees and service standards

ISED charges space station licence fees under the Fee Order for Space Stations (Notice SMSE-001-23), on the basis of the spectrum assigned in each band; fees apply once the satellite has been launched and is at its assigned position or orbit, and immediately if the satellite is already in orbit when the licence is issued [ISED-CPC-2-6-02 §9]. The fee order itself is not among the sources this book has read. The amounts below come from ISED's fees page, which lists them by fee year, and the rules from the 2022 framework decision.

For the fee year 2026–27 (1 April 2026 to 31 March 2027) the page gives $136.13 per megahertz of spectrum assigned to a space station, a minimum spectrum licence fee of $327.13 per assigned frequency band, and a flat $327.13 for a developmental licence or for frequencies in the amateur radio service. For an earth station that needs site approval and works above 1 GHz and up to 3.4 GHz the rate is $109.04 per megahertz; the earth station minimum, the developmental fee and the amateur radio service fee are each $174.47 [ISED-FEES-26]. The amounts rise each year (the space station minimum was $300.00 in 2023–24). The decision adds that the minimum applies whenever the fee by the megahertz would be lower, and that a new or amended licence is charged one-twelfth of the annual fee for each month, with the licensing year ending on 31 March [ISED-SMSE-008-22, Decisions D16 and D18].

For a small mission the minimum is the fee. At $136.13 per megahertz the minimum of $327.13 is reached at 2.40 MHz, and every narrower assignment costs the same. EOSAT-1's 100 kHz downlink assignment would cost $13.61 by the megahertz and is charged $327.13. The telecommand uplink band and the UHF beacon band are charged the same amount each, the beacon whether or not it is licensed in the amateur radio service. Counting three assigned bands, the space station fee is 3 × $327.13 = $981.39 a year from launch. The count of three assumes that ISED treats the S-band uplink and downlink as separate assigned bands and charges for the band in which the satellite only receives. Both assumptions are to be confirmed with ISED; if the S-band pair counts once, the figure is $654.26. The two Canadian earth stations add at least $174.47 for each licence and band, and the number of those is likewise to be confirmed when the station applications are drafted.

The fee therefore gives little reason to file narrowly. A request of 500 kHz costs the same as one of 100 kHz, and a 5 MHz request costs $680.65 for the band, about twice the minimum. The reasons to ask for no more spectrum than the emission needs are the No. 9.3 exposure and the spectrum-efficiency test (§5.5.4).

*[Source: ISED-FEES-26, as read on 15 December 2026; ISED-SMSE-008-22; arithmetic in `analysis/ch05_filing.py`, C5.7]*

The service standard is 126 calendar days from a complete application to a decision, with the caveat that some applications take longer and the applicant will be told of a revised timeframe [ISED-CPC-2-6-02 §10]. D1 Chapter 2 gives 6–12 months for S-band licensing, which predates Issue 7; a plan should use 126 days as the standard and carry the risk of a longer review in its schedule margin.

### 5.3.6 The ITU filing through ISED

ISED's circular binds the ITU filing to the licence application in time. A filing may be submitted to ISED up to six months before the licence application, and the licence application must then follow within six months of ISED's submission of the filing to the ITU [ISED-CPC-2-6-02 §5.2]. Submission of a filing does not guarantee a licence and does not reserve spectrum, and the applicant must maintain any coordination the filing triggers.

That coupling has a consequence for a university schedule that is easy to miss. No. 9.1 asks for the API preferably two years before bringing into use. If a team files its API on that preferred date, the six-month rule obliges it to submit its full licence application within six months, roughly eighteen months before launch, when many of the design details the application asks for are still moving. A team that wants to apply to ISED as late as the service standard allows must file its API about a year before launch and accept that it has not met the "preferably" date. Section 5.5.2 quantifies the trade.

### 5.3.7 Two consultations that could change this section

Two ISED consultations were open or awaiting a decision on 15 December 2026, and both touch a small satellite in the 2 GHz bands. Neither has changed any rule yet.

The first is the *Consultation on a Policy and Licensing Framework for the use of 2025-2110 MHz and 2200-2290 MHz, including Launch Vehicles and Variable Trajectory Spacecraft* (SMSE-010-26, dated 24 July 2026). Comments closed on 30 September 2026 and reply comments on 4 November 2026, and ISED states that it intends the new framework to take effect in spring 2027, after a decision. These are EOSAT-1's command and telemetry bands. Among the proposals, satellites of the Earth exploration-satellite, space research and space operation services that do not use spread-spectrum modulation would be held to a bandwidth of 6.2 MHz for space-to-Earth and space-to-space links and 2 MHz for Earth-to-space links [ISED-SMSE-010-26]. EOSAT-1's 100 kHz downlink is far inside the proposed cap, so the proposal does not threaten the design; a team that planned a wide downlink in this band should read the decision when it appears. The consultation as read does not address university or developmental use separately.

The second is the *Consultation on Legislative and Regulatory Modernization for Space Activities* (SPB-007-26, October 2026), which asks for comments by 21 December 2026 on a possible Canadian Space Act. Under its comprehensive option the conditions on space operations that now sit in satellite spectrum licences (debris mitigation, collision avoidance and end-of-life disposal among them) would move into the new Act, and spectrum licences would be limited to spectrum management. The paper says that the existing processes under the *Radiocommunication Act* and the RSSSA stay in place until new regulations and licensing policies have been consulted on and set up, and it names grandfathering and phasing-in as transition options [ISED-SPB-007-26, paras 40–44]. Chapter 9 §9.1.4 describes the proposal. For this chapter the consequence is a risk-register line: the licence that carries the debris conditions may not be the spectrum licence for a mission licensed late in the decade.

*[Source: ISED-SMSE-010-26 and ISED-SPB-007-26, as read on 15 December 2026]*

---

## 5.4 Conditions of licence (N2) and the switch to operational

A licence is issued with the standard conditions of N2, *Space Station Licences*, as modified on 24 April 2026, plus any specific conditions ISED adds [ISED-N2]. The conditions that create engineering or operations work are these.

- **Non-transferability and direction and control.** The licence cannot be transferred without ISED's approval, and the direction-and-control arrangements of §5.3.1 must be maintained for the life of the licence.
- **Pre-operational to operational.** The licence is moved from pre-operational to operational status at least 60 days before launch. The operator has to have its final technical data, its debris plan and its earth-station arrangements in place by then, because the switch is the point at which ISED confirms that the station that will fly is the station it licensed.
- **ITU charges and filings.** The licensee pays the ITU cost-recovery charges and supports ISED in maintaining the filing.
- **Debris and space situational awareness.** The debris conditions, including registration with a space situational awareness (SSA) provider and the duties that ISED's 2026 decision added (Chapter 12).
- **Earth stations.** The licensee's earth stations must be licensed.
- **Annual reporting and fees.** An annual report and the annual licence fee.

To these, CPC-2-6-02 adds the amendment and decommissioning rules. Changes inconsistent with the authorisation need an amendment application before the change is made; a non-GSO licensee must submit an updated debris plan when orbital or design changes affect the orbital environment assessment; and changes of orbital parameters or bands are treated as new applications, processed first come, first served. The licensee must notify ISED at least six months before decommissioning or de-orbiting a satellite [ISED-CPC-2-6-02 §§8.2, 8.3]. O1 Chapter 19 (Table 19.2) turns the end-of-life items into cards.

*[Source: ISED-N2, modified 24 April 2026; ISED-CPC-2-6-02 §§8.2–8.3]*

Each of these conditions becomes a requirement in the mission's compliance register in the form Chapter 1 described. Two examples show the pattern.

- *L1-REQ-ISED-01.* The mission shall submit to ISED the final technical data for the operational licence no later than T-0 − 60 days (2026-06-21 for EOSAT-1). Verification: record (ISED acknowledgement). Owner: Compliance Engineer. Gate: Flight Readiness Review.
- *L1-REQ-ISED-02.* The mission shall notify ISED of decommissioning or de-orbit at least six months before the event. Verification: record. Owner: Mission Manager. Gate: End-of-Life Review.

---

## 5.5 Filing for EOSAT-1 (worked examples)

### 5.5.1 Worked example 1: choosing the procedure and the licence

**Inputs.**

- Bands and services: S-band telecommand uplink at 2 025.0 MHz and telemetry downlink at 2 200.0 MHz (`subsystems/ttc.yaml` `ul_freq_mhz`, `dl_freq_mhz`); UHF beacon at 437.5 MHz (`ttc.yaml` `beacon.dl_freq_mhz`). Allocations from Chapter 4: 2 025–2 110 and 2 200–2 290 MHz to the space operation, Earth exploration-satellite and space research services (with fixed and mobile); 435–438 MHz to the amateur-satellite service on a non-interference basis under No. 5.282.
- One satellite; a two-year active phase followed by disposal (the Δv budget comment in `subsystems/prop.yaml`); a three-year design life (`subsystems/eps.yaml` `design_life_years`, and the series baseline).
- Data policy: open data, no revenue [EXTENSION E-3, proposed in `EOSAT1_EXTENSIONS.md`].
- Operator and control centre: a Canadian university with its mission control centre in Ottawa [EXTENSION E-2].

**Method.** Test the S-band link against the coordination question band by band, then test the mission against the Resolution 32 conditions, then choose between a developmental and a regular ISED licence. The UHF beacon is left to Chapter 6, which shows that its service is the open question; it is carried here as a separate filing item whose service is to be decided.

**Result.**

1. *Coordination.* CR/420 states that 2 025–2 110 and 2 200–2 290 MHz are not subject to Section II coordination for non-GSO systems [ITU-CR420]. The S-band network therefore takes the API route under No. 9.1, with specific frequency and bandwidth data.
2. *Resolution 32.* EOSAT-1 meets the numerical conditions on the face of it: one satellite against a limit of ten, bands not subject to Section II, a two-year active phase that leaves 1.0 year of the three-year limit. But the design life is 3.0 years, which leaves no margin at all, and a mission extension (common for a healthy university satellite) would take the assignments past the limit. The residual orbital lifetime after disposal (1.46 years at mean solar activity, 4.17 years at solar minimum, NUMBERS.md H4) adds a period in which the satellite is still in orbit; whether the transmitters are off by then is a matter for Chapter 6 and O1 Chapter 19, but the filing must cover every period in which the station transmits. The book's recommendation is the standard API route: the saving in time is small compared with the cost of a refiling if the mission is extended.
3. *ISED licence type.* On revenue, EOSAT-1 qualifies for a developmental licence under E-3. On purpose, it is an operational Earth-observation mission whose product is a continuous open data set, and its sole command path is the S-band uplink, which on a developmental licence would carry no protection. The book's recommendation is a regular space station licence; the application content is almost identical, and the protection is worth the difference. Problem 5.5 asks what changes if the data were sold.

**Sanity check.** The Bureau's own guidance says most small satellites use the non-coordinated API route [ITU-SMALLSAT-WEB], and EOSAT-1 has nothing that would move it off that route (no fixed-satellite payload, no constellation). The Resolution 32 test is dominated by the design life, which is a configuration value, so the conclusion would change only if the author shortened the design life.

*[Source: inputs from `sim/configs/eosat1/`; numbers from `analysis/ch05_filing.py` (C5.3) and NUMBERS.md H4]*

### 5.5.2 Worked example 2: the ITU and ISED calendar

**Inputs.** T-0 = launch = bringing into use = 2026-08-20 (`orbit.yaml` `t0_epoch`), on the assumption, recorded in NUMBERS.md H5, that EOSAT-1 transmits from deployment so that launch and bringing into use fall on the same day. Rules: RR Nos. 9.1, 11.25 and 11.44 [ITU-RR-24]; Resolution 32's two-month notification limit [ITU-RES32]; CPC-2-6-02's six-month filing window and 126-day service standard; N2's 60-day operational switch; the RSSSA's 180-day decision period and its 45-day launch report (Chapter 7) [CA-RSSSR ss. 7, 22]; ISED's six-month decommissioning notice [ISED-CPC-2-6-02 §8.3].

**Method.** Count back from T-0, latest step first. The operational licence must be in place 60 days before T-0, which fixes the end of ISED's 126-day review and therefore the latest complete application. The six-month window then fixes the earliest date the ITU filing can be submitted through ISED in the same campaign. The RR windows are counted in whole years from T-0. Dates are computed with calendar arithmetic, and each day count is checked by a second route (ordinal day numbers).

**Result.** Table 5.1 gives the calendar; Figure 5.2 draws it.

**Table 5.1** — EOSAT-1 filing calendar counted back from T-0 = 2026-08-20.

| Milestone | Date | Rule |
|---|---|---|
| API, earliest | 2019-08-20 | RR No. 9.1, 7 years before BIU |
| API, preferably by | 2024-08-20 | RR No. 9.1, 2 years before BIU |
| Notification, earliest | 2023-08-20 | RR No. 11.25, 3 years before BIU |
| ITU filing through ISED, earliest in the same campaign | 2025-08-16 | CPC-2-6-02: filing ≤ 6 months before the application |
| RSSSA complete application, latest | 2025-12-23 | 180-day decision period ending at T-0 − 60 d (Chapter 7) |
| ISED complete application, latest | 2026-02-15 | 126-day service standard ending at T-0 − 60 d |
| ISED licence operational | 2026-06-21 | N2: at least 60 days before launch |
| RSSSA launch report | 2026-07-06 | SOR/2007-66 s. 22: at least 45 days before launch |
| Launch and BIU (T-0) | 2026-08-20 | `orbit.yaml` |
| Resolution 32 notification, latest (if that route were chosen) | 2026-10-20 | Two months after BIU |
| Decommissioning notice to ISED | 2028-02-20 | Six months before the end of the two-year active phase (2028-08-20) |
| BIU deadline if the API is filed on 2024-08-20 | 2031-08-20 | RR No. 11.44, 7 years from API receipt |

*[Source: `analysis/ch05_filing.py`, section C5.4; rules as cited]*

![Figure 5.2](figures/out/fig_L1_05_2_calendar.png)

**Figure 5.2** — EOSAT-1 ITU, ISED and RSSSA calendar counted back from T-0. Blue bars are RR windows, green bars ISED steps, orange bars RSSSA steps. The vertical line is T-0.

*[Source: `analysis/ch05_filing.json`; figure script `figures/scripts/fig_L1_05_2_calendar.py`]*

The calendar exposes the coupling described in §5.3.6. If EOSAT-1's API goes in on its preferred date, 2024-08-20, the six-month rule requires the ISED application by 2025-02-19, which is 361 days earlier than the service standard alone would require. If instead the team applies to ISED as late as it can (2026-02-15), the earliest same-campaign API date is 2025-08-16, which gives a lead of 1.01 years before bringing into use, short of the two years No. 9.1 prefers. Neither choice breaks a mandatory rule. The first front-loads the licence work; the second shortens the time available to resolve any No. 9.3 comment before launch. For a filing that follows CR/420's advice and asks for specific frequencies, comments are unlikely, which makes the second option (plan B of Chapter 1) defensible. The choice between plan B and the hybrid of Chapter 1, with the radio baseline frozen at PDR, is open and put to the author as finding L1-DR-01; Table 5.1 and Figure 5.2 follow plan B so that its dates can be traced, and Chapter 14 compares the plans.

**Check.** T-0 minus the preferred API date is 730 days (two years with no 29 February in between); T-0 minus the latest ISED application is 186 days (60 + 126), and the ordinal-day route gives the same date, 2026-02-15. The ITU-to-ISED window is 183 days, the implementation of "six months" used throughout this volume. EOSAT-1 is not bound by ISED's updated debris conditions (decision D19): they apply to satellites launched from 2028-04-01 on the decision's header date, or 2028-06-23 on its page metadata, both after T-0 (NUMBERS.md H5).

### 5.5.3 Worked example 3: the API data sheet

**Inputs.** The TLE in `orbit.yaml`; the frequencies and rate ladder in `ttc.yaml`; the emission designators of Chapter 4 (NUMBERS.md H2); the PFD analysis of Chapter 4 (NUMBERS.md H3) and the proposed per-rung power caps [EXTENSION E-5]; the earth stations in `orbit.yaml` and `planning/ground_stations.yaml`.

**Method.** For each Appendix 4 item that an API for a non-GSO network carries, find the value in the configuration or compute it, and record its source so that a reviewer can trace it. Orbital period comes from the TLE mean motion, $P = 1440/n$ minutes with $n$ in revolutions per day; the semi-major axis follows from Kepler's third law,

$$a = \left(\frac{\mu}{n^{2}}\right)^{1/3}$$

with $\mu = 398\,600.4418\ \mathrm{km^3/s^2}$ and $n$ in radians per second. The apogee and perigee heights filed are the propagated geodetic range recorded in the `orbit.yaml` comment (503–530 km), because a filing describes the altitudes the satellite actually occupies.

**Result.** Table 5.2.

**Table 5.2** — Specimen API data for the EOSAT-1 S-band network (teaching specimen; Appendix E gives the full sheet).

| Item | Value | Source |
|---|---|---|
| Notifying administration | Canada (ISED) | E-2 |
| Satellite network name | EOSAT-1 | `mission.yaml` |
| Orbit | Non-GSO, sun-synchronous, one plane, one satellite | `mission.yaml`, `orbit.yaml` |
| Inclination | 97.39° | TLE line 2 |
| Apogee / perigee height | 530 km / 503 km | `orbit.yaml` comment (propagated range) |
| Period | 94.49 min (15.24 rev/day) | TLE mean motion |
| Date of bringing into use | 2026-08-20 | `orbit.yaml` `t0_epoch` |
| Period of validity | Design life, 3 years | `eps.yaml` |
| Uplink | 2 025.0 MHz, space operation (Earth-to-space), 4 kbit/s telecommand | `ttc.yaml` |
| Downlink | 2 200.0 MHz, space operation and EESS (space-to-Earth) | `ttc.yaml` |
| Emissions, downlink | 3K11G1D (SAFE), 49K8G1D (LOW), 99K5G1D (HIGH) | NUMBERS.md H2 |
| Assigned bandwidth requested | 100 kHz centred on 2 200.0 MHz (see §5.5.4) | C5.2 |
| Maximum power at antenna port, by rung | SAFE −21.8 dBW, LOW −12.2 dBW, HIGH −9.2 dBW (with E-5); 3.0 dBW as configured | NUMBERS.md H3, E-5 |
| Space station antenna | Two hemispherical patches, 3.0 dBi peak, zenith and nadir | `ttc.yaml` `sband_antennas` |
| Maximum PFD at the Earth's surface | Within RR Table 21-4 at every elevation with E-5 caps; −119.2 dB(W/m²) in 4 kHz at nadir for SAFE as configured, 24.8 dB over the limit | NUMBERS.md H3 |
| Earth stations | Iqaluit, Inuvik (Canada); Svalbard (Norway); Troll; O'Higgins (Antarctica): coordinates, 5° minimum elevation, antenna 7.3–13.0 m, G/T 18.5–22.0 dB/K, uplink 200 W | `orbit.yaml`, `planning/ground_stations.yaml` |
| Emission cessation (No. 22.1) | By telecommand: `TTC_PA_OFF`, `EPS_TRANSPONDER_TX`, `TTC_BEACON_TX_OFF` | `commands/tc_catalog.yaml`; Chapter 6 |

*[Source: `analysis/ch05_filing.py` (C5.1, C5.2, API_PFD); NUMBERS.md H2, H3; configuration files as listed]*

**Check.** The period from the mean motion is 94.49 min, and Kepler's third law applied to the semi-major axis derived from the same mean motion returns 94.49 min. The value agrees with O1's NUMBER_LOG (94.49 min). The Kepler semi-major axis is 6 871.9 km, which sits about 494 km above the equatorial radius and below the 513 km mean geodetic altitude. The gap is the difference between a Keplerian radius above the equator and a geodetic height averaged over a polar orbit; the series assigns the explanation to D3 (*Space Environment*), and the filing uses the geodetic heights because they are what an interference analysis needs.

The data sheet cannot be filed with the configured power levels. With the PA at its NOMINAL 2 W, the SAFE rung exceeds Table 21-4 by 24.8 dB, LOW by 15.2 dB and HIGH by 12.2 dB (Chapter 4). CPC-2-6-02 requires the applicant to demonstrate Article 21 compliance, so the API and the licence application must carry either a compliant design (the E-5 caps of 6.6, 60.4 and 120.5 mW, which leave at least 13.8 dB of link margin) or a request for a waiver with a justification ISED would accept. Chapter 4 records the finding and its options; the filing is where it stops being a calculation and becomes a schedule risk.

### 5.5.4 Design-review finding L1-DR-04: how much spectrum to ask for

**Finding.** The comment block in `ttc.yaml` describes the S-band downlink as using "2.0 % of the 5.00 MHz per-mission allocation in 2200–2290 MHz at the top rung." There is no such allocation in the Radio Regulations or in ISED's procedure: the allocation is the whole band to services, and what a mission receives is an assignment of the bandwidth it files for. The widest EOSAT-1 emission occupies 99.5 kHz, which is 0.111 % of the 90 MHz band and 1.99 % of 5 MHz; a 5 MHz request would be 50.2 times what the satellite uses.

**Why it matters.** CR/420 asks filers to give specific data instead of large blocks precisely to avoid No. 9.3 comments [ITU-CR420]; CPC-2-6-02 asks for the spectrum per band and bases the annual fee on the assigned spectrum [ISED-CPC-2-6-02 §§5.1.1, 9]; and the same circular's spectrum-efficiency test is applied per hertz requested. A 5 MHz request invites comments, costs about twice as much each year ($680.65 against the $327.13 minimum, §5.3.5), and makes the efficiency figure fifty times worse.

**Options.**

1. File 100 kHz centred on 2 200.0 MHz, covering the HIGH rung's 99.5 kHz occupied bandwidth (Table 5.2). Add Doppler and oscillator tolerance explicitly if the assignment is to contain the emission at all times; at 2 200 MHz the largest range rate at 5° elevation on an overhead pass is 7.01 km/s, a Doppler shift of ±51.5 kHz (non-rotating Earth), half the 100 kHz emission, so S8 must decide whether the tolerance is carried in the filed bandwidth or in the frequency tolerance entry.
2. File a modest block (for example 500 kHz) to leave room for a future higher rate, at the same annual fee (both requests fall under ISED's minimum, §5.3.5) and with a small No. 9.3 exposure.
3. Keep 5 MHz, with a written justification.

**Recommendation for the author.** Option 1, with the Doppler question passed to S8, and a one-line correction to the `ttc.yaml` comment so that the configuration no longer implies an allocation that does not exist. No simulator behaviour changes.

*[Source: `analysis/ch05_filing.py`, section C5.2; `sim/configs/eosat1/subsystems/ttc.yaml` comment]*

### 5.5.5 The licence application, item by item

With the procedure, calendar and data sheet settled, the CPC-2-6-02 application for EOSAT-1 assembles itself from the work of other chapters. Table 5.3 maps each part to the evidence and its owner.

**Table 5.3** — EOSAT-1's ISED application against the contents of CPC-2-6-02 §5.1.

| CPC-2-6-02 item | EOSAT-1 content | Evidence and owner |
|---|---|---|
| 5.1.1 General and project | Two S-band frequencies, 100 kHz downlink assignment, 4 kbit/s uplink; 1–128 kbit/s capacity; BIU 2026-08-20; 3-year life | This chapter; Compliance Engineer |
| 5.1.2 Eligibility | University as a Canadian corporation; Radiocommunication Regulations s. 9 | University legal office |
| 5.1.3 Direction and control | Primary control facility and operations centre in Ottawa; commands originated there and relayed by five stations | E-2; Mission Manager |
| 5.1.4 RR compliance | Art. 5 allocations and footnotes (Chapter 4); Art. 21 PFD with E-5 caps; Art. 22 cessation by telecommand | Chapter 4, Chapter 6; S8 |
| 5.1.6 Technical plan | Orbit (Table 5.2); 6U, smallest dimension above 10 cm; collision-avoidance capability (iodine ion thruster, 0.80 mN; a 0.1 m/s avoidance manoeuvre is a 26 min arc); collision probabilities | Chapter 12; flight dynamics |
| 5.1.7 Affidavit | Notarised, signed ≤ 60 days before submission | University finance office |
| 5.1.8 Debris plan | Disposal to 513 × 390 km, residual life 4.17 yr at solar minimum; disposal reliability; ±30 km environment assessment; conjunction procedures | Chapter 12, NUMBERS.md H4; D4 for reliability |

*[Source: ISED-CPC-2-6-02 §5.1; EOSAT-1 values as cited]*

---

## 5.6 How you know you are compliant

A filing is verified the same way as any regulatory requirement (Chapter 1): by analysis for the numbers, by inspection of the instrument for the procedure, and by the record of what was filed and what came back.

- **The data set** is verified by inspection against the configuration under change control. Every value in the API and the licence application carries its source (Table 5.2), and the configuration manager signs off that the satellite as built matches the filing before the N2 operational switch.
- **Article 21 and Article 22** are verified by analysis (the PFD at every elevation, Chapter 4) and by test (the telecommand shut-down chain demonstrated on the engineering model and the simulator, Chapter 6).
- **Dates** are verified by the calendar script and by the receipts: the Bureau's acknowledgement of the API with its date of receipt, which starts the No. 11.44 clock; ISED's acknowledgement of a complete application, which starts the 126-day clock; and the operational licence itself.
- **Conditions of licence** are verified by recording each as a requirement with an owner and a gate (§5.4), and by the annual report.
- **Staleness.** The rules in Table 5.1 carry an "as of" date. Before any milestone, the Compliance Engineer re-reads the instrument if its recorded date is more than twelve months old (TOOLS.md §2.3), because ISED revises its circulars and the ITU its Regulations every few years.

---

## Summary

A space station is licensed nationally and filed internationally, by the same administration and from the same data. For a small LEO satellite in the 2 GHz telemetry and command bands, the ITU route is advance publication under No. 9.1, not earlier than seven and preferably not later than two years before bringing into use, then notification under Article 11 not earlier than three years before; the assignments must be brought into use within seven years of the API. CR/420 confirms that 2 025–2 110 and 2 200–2 290 MHz are not subject to Section II coordination for non-GSO systems and asks filers to give specific frequencies. Resolution 32 offers a faster route for missions of three years or less and ten satellites or fewer.

In Canada, CPC-2-6-02 (Issue 7, April 2026) requires a Canadian primary control facility and operations centre for non-GSO systems, a demonstrated compliance with Articles 5, 21 and 22, a 10 cm minimum dimension, collision probabilities below 0.001 and 0.01, and a debris plan with five-year LEO disposal at 90 % reliability. The ITU filing goes through ISED no more than six months before the licence application, the service standard is 126 days, and N2 moves the licence to operational at least 60 days before launch.

For EOSAT-1 (T-0 2026-08-20) the book recommends the standard API route and a regular licence. Under plan B, drawn here for illustration, the ISED application is due by 2026-02-15, the ITU filing goes no earlier than 2025-08-16 in the same campaign, and the operational licence is needed by 2026-06-21; the choice of filing plan is open (finding L1-DR-01). The API must carry 100 kHz around 2 200 MHz (finding L1-DR-04) and compliant power levels, because the configured S-band power exceeds Article 21 by up to 24.8 dB at NOMINAL.

---

## Problems

**5.1** Decide the ITU procedure (API under No. 9.1, coordination request under No. 9.30, or Resolution 32) for three missions, and justify each from the allocation and the Bureau's guidance: (a) a 1U university satellite with a UHF amateur-satellite downlink only, planned for 18 months; (b) EOSAT-1 as configured; (c) a 50-satellite Ku-band communications constellation.

**5.2** For a launch (and bringing into use) on 2027-03-15, compute the earliest API date, the date by which the API should preferably be sent, the earliest notification date and the latest complete ISED application date. Repeat for 2028-11-30, and say whether ISED's updated debris conditions (D19) bind each launch.

**5.3** List the Appendix 4 items an API for EOSAT-1's S-band network needs, and for each find the value in the configuration (file and key) or the chapter that computes it. Which item can EOSAT-1 not yet supply in a compliant form, and why?

**5.4** Write the "Canadian direction and control" description for EOSAT-1's ISED application in no more than 200 words, naming where commands originate, how they reach the satellite through each of the five stations, and what condition ISED could impose if the Ottawa facility were not finished at the time of application.

**5.5** Explain whether EOSAT-1 can hold an ISED developmental licence under the open-data policy of E-3, and what changes if the mission begins to sell processed imagery in its second year. Give the two conditions of a developmental licence that decide the question, and the operational risk of the no-protection condition for EOSAT-1's uplink.

**5.6** Draft the space debris mitigation section of EOSAT-1's ISED application using the numbers of NUMBERS.md H4 (and Chapter 12): natural lifetime from 513 km at mean and minimum solar activity, the disposal manoeuvre and its Δv, the residual lifetime after disposal, and the margin to the five-year limit at solar minimum. State which of ISED's 2026 decisions bind EOSAT-1 as launched.

**5.7** EOSAT-1's launch slips by 18 months. The API was filed on 2024-08-20. Re-plan the ISED and RSSSA applications and the operational licence date, check No. 11.44, and say whether the slipped launch falls under D19. What is the largest whole-month slip that keeps the launch before the earliest D19 date?

**5.8** The `ttc.yaml` comment quotes a "5.00 MHz per-mission allocation". Compute the fraction of 5 MHz, and of the 2 200–2 290 MHz band, that EOSAT-1's widest emission occupies, and the ratio of 5 MHz to that emission. Give two regulatory reasons, each with its source, for filing the smaller figure.

### Answers

**5.1** (a) API under No. 9.1 in the amateur-satellite service with IARU coordination (Chapter 6); Resolution 32 is also possible on the numbers (one satellite, 1.5 years, a band not subject to Section II coordination), but an amateur filing already avoids cost recovery. (b) API under No. 9.1 (CR/420); Resolution 32 eligible on the numbers but not recommended, because the 3.0-year design life leaves 0.0 years of margin. (c) Coordination request under No. 9.30; also outside Resolution 32 on satellite count (50 against 10).

**5.2** 2027-03-15: API earliest 2020-03-15, preferably by 2025-03-15, notification earliest 2024-03-15, ISED application by 2026-09-10; not bound by D19. 2028-11-30: API earliest 2021-11-30, preferably by 2026-11-30, notification earliest 2025-11-30, ISED application by 2028-05-28; bound by D19 (after both 2028-04-01 and 2028-06-23).

**5.3** Orbit (inclination 97.39°, apogee 530 km, perigee 503 km, period 94.49 min: `orbit.yaml`); frequencies (`ttc.yaml`); emissions 3K11G1D, 49K8G1D, 99K5G1D (H2); antenna characteristics (`ttc.yaml` `sband_antennas`, 3.0 dBi); power per emission (`ttc.yaml` `pa_*_power_w`); maximum PFD (H3); earth stations (`orbit.yaml`, `planning/ground_stations.yaml`); BIU date (`t0_epoch`). The power and PFD items cannot be supplied in compliant form: at 2 W the PFD exceeds Table 21-4 by 12.2–24.8 dB; compliant caps are 6.6, 60.4 and 120.5 mW (E-5).

**5.4** Model answer elements: primary control facility and network operations centre at the Ottawa mission control centre, staffed in Canada and able to initiate all TT&C commands; telecommands built and released in Ottawa and carried over terrestrial links to Iqaluit and Inuvik (Canada) and to the Svalbard, Troll and O'Higgins stations, which relay them without originating commands; telemetry returned to Ottawa. If the facility is unfinished at application, ISED applies a condition of licence (CPC-2-6-02 §5.1.3).

**5.5** Eligible on revenue while E-3 holds (no pecuniary interest, no revenue, CPC-2-6-02 §7.4); not eligible once imagery is sold, so the licence must become a regular licence (an amendment before the change, §8.2). The no-protection condition means no regulatory remedy if interference blocks the only command uplink.

**5.6** Natural decay 4.95 yr (mean) and 14.15 yr (solar minimum); disposal to 513 × 390 km costs 34.32 m/s impulsive, 35.60 m/s flown as 20-minute arcs (38.06 m/s with the fixed-attitude allowance); residual life 1.46 yr (mean) and 4.17 yr (solar minimum), 0.83 yr inside the five-year limit at solar minimum. As launched (2026-08-20), the updated conditions of SMSE-009-26 do not bind EOSAT-1 (D19: launches from 2028-04-01 or 2028-06-23); CPC-2-6-02 §5.1.8 still asks for five-year disposal in the application, so the plan meets it voluntarily.

**5.7** New T-0 2028-02-20. ISED application by 2027-08-18, operational licence by 2027-12-22, RSSSA application by 2027-06-25. No. 11.44 deadline 2031-08-20: 3.50 years used, 3.50 years left. Not bound by D19 (41 days before 2028-04-01). Largest whole-month slip before 2028-04-01: 19 months. (A slip of 20 months, to 2028-04-20, would be bound.)

**5.8** 99.5 kHz is 1.99 % of 5 MHz and 0.111 % of 90 MHz; 5 MHz is 50.2 times the emission. Reasons: CR/420 asks for specific data to avoid No. 9.3 comments; CPC-2-6-02 bases the annual fee on the assigned spectrum (§9) and tests spectrum efficiency per hertz (CPC-2-6-02 §5.1.6).

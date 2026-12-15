# Chapter 8 — Export Control

> **Recommended background.** Chapter 1 (the legal hierarchy; "as amended from time to time"), Chapter 7 (the RSSSA, which controls operations, as distinct from the transfer of goods and technology treated here). Chapter 11 turns this chapter into university procedures: screening of team members and visitors, publication review and the records an audit expects. *Launch Interfaces and Procurement* (V2) owns the launch services agreement; *Onboard Computers and FPGAs* (S6) and *Attitude Determination and Control* (S4) own the parts whose ratings decide several of the classifications below.

Spacecraft, their parts and the know-how to build and operate them are controlled goods and technology in every major space-faring country. A satellite that images the Earth, steers itself and survives radiation uses technologies that also serve reconnaissance, missiles and weapons, and the multilateral export-control regimes were created to slow their spread. For a university team the controls arrive in ordinary forms: a component that cannot be shipped to a partner without a permit, a student who cannot be shown a datasheet, a conference talk that needs a review, a satellite that has to be exported to the country it launches from, and the open-source software the team would like to publish.

This chapter explains the regimes and the Canadian and US lists that implement them, the method of classifying an item, the transfers that count as exports and the releases that take published and research material out of control, and the special rules that apply to US-origin items in Canada. The worked examples classify EOSAT-1 and its parts, examine whether the open EOSAT-1 simulator is a controlled item, and plan the export events of a launch campaign from a US launch site.

Every statement here is dated to 1 December 2026 (the propulsion items of §8.3.4 and §8.7.1 were checked again on 4 December 2026) and cites the instrument as read on or before that date: Canada's *Export Control List* (SOR/89-202) and *A Guide to Canada's Export Control List – January 2026* (in force 1 May 2026); the US International Traffic in Arms Regulations (ITAR, 22 CFR Parts 120–130) and Export Administration Regulations (EAR, 15 CFR Parts 730–774) as published in the electronic Code of Federal Regulations in November 2026; and the schedule to Canada's *Defence Production Act*. This chapter is an engineering guide and not legal advice, and the notice in the front matter applies to all of it: no export-control office has reviewed the classifications made here. A classification in this book is the book's own reasoning, set out so that a reader can follow it; a determination is made by the exporter's compliance office, and where there is doubt, by Global Affairs Canada (GAC), the US Directorate of Defense Trade Controls (DDTC) or the US Bureau of Industry and Security (BIS).

## Learning outcomes

By the end of this chapter, you will be able to:

1. Explain the multilateral regimes (Wassenaar Arrangement, Missile Technology Control Regime) and how Canada's Export Control List and the US Munitions List and Commerce Control List implement them
2. Classify a spacecraft, its subsystems, ground equipment, software and technology against ECL items 1-9.A.4 and 5504 and against USML Category XV and ECCN 9A515, with a documented decision process
3. Identify the transfers that are exports (shipment, e-mail, cloud storage, visitor access, presentations) and the releases for public-domain information, basic scientific research and published software
4. Apply the Canadian rules for US-origin items (the §126.5 Canadian exemption and its exclusions, re-export approval, ECL 5504.2.i) and decide when the Controlled Goods Program applies
5. Plan the permits and authorisations for a foreign launch campaign

---

## 8.1 Why space items are controlled

A modern small Earth-observation satellite contains, in miniature, the functions of a reconnaissance satellite: an imager, a pointing system, a propulsion unit, radiation-tolerant computing, encrypted command links, and a ground segment that tasks, commands and processes. Most of these functions are dual-use: the same star tracker serves science and surveillance, the same thruster could in principle sit on a missile stage, and the same ground-station software could run a military constellation. Export controls do not forbid these items. They require that their transfer to another country, or to a foreign person, be authorised where the item meets a listed threshold, and they leave everything below the thresholds and everything already in the public domain free to move.

The engineering work is therefore threshold work. For each item the team asks which list entry could apply, reads the entry's technical parameters, compares them with the item's specification, and records the result with its sources. A classification is a short technical argument, and like any analysis in this book it can be checked.

---

## 8.2 The multilateral regimes

Canada is a participating State in the Wassenaar Arrangement, whose public *List of Dual-Use Goods and Technologies and Munitions List* is the source of most of Canada's Group 1 and Group 2 entries. The current text is WA-LIST (25) 1 Corr. of 15 January 2026, which carries the amendments agreed at the December 2025 plenary; its Category 9.A.4 (space launch vehicles, spacecraft, spacecraft buses, mission equipment, on-board systems and terrestrial equipment) is the source of ECL item 1-9.A.4 [WA-LIST-25]. The Missile Technology Control Regime's annex is the source of ECL Group 6 [CA-ECL]. The regimes are political commitments; they bind no exporter. What binds is the national list that implements them, and each State may add controls of its own.

The United States implements the same regimes through two lists with different legal bases. Defence articles are on the US Munitions List (USML, 22 CFR §121.1) administered by DDTC under the ITAR; dual-use and less sensitive military items are on the Commerce Control List (CCL, Supplement No. 1 to 15 CFR Part 774) administered by BIS under the EAR. Spacecraft appear on both: those with the capabilities listed in USML Category XV(a) are ITAR items, and all other spacecraft are EAR items under Export Control Classification Number (ECCN) 9A515 [US-ITAR §121.1; US-EAR, ECCN 9A515].

![Figure 8.1](figures/out/fig_L1_08_1_regimes.png)

**Figure 8.1** — The multilateral regimes and the national lists and permit systems that implement them for a Canadian space project, with the path by which US-origin items in Canada stay under US control.

*[Source: WA-LIST-25; CA-ECL; GAC-ECL-GUIDE-26; US-ITAR; US-EAR; CA-DPA-SCHED. Drawn for this book.]*

---

## 8.3 Canada

### 8.3.1 The Act, the List and the Guide

The *Export and Import Permits Act* (EIPA) prohibits the export or transfer of goods and technology on the Export Control List except under a permit issued under section 7, and section 13 makes it an offence [CA-EIPA ss. 7, 13]. The Export Control List (SOR/89-202, last amended 22 June 2026) incorporates *A Guide to Canada's Export Control List* "as amended from time to time" and divides controlled items into Groups: 1 dual-use; 2 munitions; 3 nuclear non-proliferation; 4 nuclear-related dual-use; 5 miscellaneous, including item 5504 (strategic goods and technology) and item 5505 (the catch-all for weapons of mass destruction end-uses); 6 Missile Technology Control Regime items; 7 chemical and biological weapons non-proliferation; 9 Arms Trade Treaty items; Group 8 has been repealed [CA-ECL]. D1 Chapter 2 (§2.8.2) lists Groups 1, 2, 4, 6 and 7 only; Groups 3, 5 and 9 must be added, and Group 5 matters most to a space project.

GAC's *Export and brokering controls handbook* explains how the controls are applied. The controls apply whatever the means of delivery, so technology sent by e-mail, uploaded to a server abroad or shown to a visitor is exported as surely as a shipped box; Section C sets out the method of classification; the handbook describes the advisory opinions GAC gives on request; and Section D.5 lists the cases in which a permit is required for export to the United States, which for many Group 1 items it is not [GAC-EBC-HB].

*[Source: CA-EIPA (current to 2026-11-12); CA-ECL (SOR/89-202, amended to SOR/2026-151); GAC-EBC-HB (page modified 2026-06-12)]*

### 8.3.2 Group 1, Category 9: item 1-9.A.4

Item 1-9.A.4 of the January 2026 Guide covers space launch vehicles, "spacecraft", "spacecraft buses", "spacecraft mission equipment", on-board systems, terrestrial equipment, air-launch platforms and sub-orbital craft [GAC-ECL-GUIDE-26, item 1-9.A.4]. The sub-items that reach a small Earth-observation mission are:

- **1-9.A.4.b** "Spacecraft". The Guide defines a spacecraft as a craft designed to operate in, persist in or transit through space as a satellite, space probe or space vehicle. There is no size or performance threshold: every satellite is caught.
- **1-9.A.4.c** "Spacecraft buses": the equipment that provides the support infrastructure and the location for the mission equipment.
- **1-9.A.4.d** "Spacecraft mission equipment" (the payload), but only when it incorporates one of the items listed in the entry, which include several Category 3, 5 and 6 entries (for example 1-6.A.2 optical sensors and 1-6.A.4 optics); a payload that incorporates none of them is not caught by 1-9.A.4.d.
- **1-9.A.4.e** On-board systems or equipment specially designed for spacecraft and performing (1) command and telemetry data handling, including bus data management, storage and processing; (2) payload data handling; or (3) attitude and orbit control, including the sensing and actuation that determine and control position and orientation.
- **1-9.A.4.f** Terrestrial equipment specially designed for spacecraft: (1) telemetry and telecommand equipment specially designed for frame synchronisation and error correction of telemetry used to monitor the health of the bus, or for formatting commands that control the bus; and (2) simulators specially designed for "verification of operational procedures" of spacecraft, which a technical note defines as command-sequence confirmation, operational training, operational rehearsals or operational analysis.

Software specially designed for the operation of items in 1-9.A.4.e or 1-9.A.4.f is item 1-9.D.5, and technology for the development of items in 1-9.A.4 to 1-9.A.12 is 1-9.E.1 [GAC-ECL-GUIDE-26, items 1-9.D.5, 1-9.E.1].

*[Source: GAC-ECL-GUIDE-26, Group 1 Category 9, and Definitions of Terms ("spacecraft", "spacecraft bus", "spacecraft mission equipment")]*

### 8.3.3 Group 5: 5504 strategic goods and 5505 catch-all

Item 5504.2 controls strategic goods and technology for all destinations other than the United States [GAC-ECL-GUIDE-26, item 5504]. The sub-items that matter here are:

- **5504.2.a.ii** propulsion and space-related equipment referred to in 1-9.A.4 to 1-9.A.11, with the associated 1-9.D software and 1-9.E technology. A spacecraft caught by 1-9.A.4 is therefore also a 5504 item.
- **5504.2.d** payloads specially designed or modified for spacecraft, and components specially designed for them, not controlled elsewhere in Group 1. This catches the payload that 1-9.A.4.d did not.
- **5504.2.e** ground control stations for telemetry, tracking and control of space launch vehicles or spacecraft, and their specially designed components.
- **5504.2.g** radiation-hardened microelectronic circuits that meet or exceed all of: a total dose of 5 × 10⁵ rad(Si); a dose-rate upset of 5 × 10⁸ rad(Si)/s; a neutron dose of 1 × 10¹⁴ n/cm²; a single-event upset rate of 1 × 10⁻⁷ errors/bit/day or less; and freedom from single-event latch-up with a dose-rate latch-up of 5 × 10⁸ rad(Si)/s or more.
- **5504.2.i** any other article not set out in a to h or in Groups 2 or 6 that is of US origin, has been determined under the ITAR as having substantial military applicability, and has been specially designed or modified for military purposes.

Item 5505, the catch-all, applies to any goods or technology, listed or not, where the exporter has reason to suspect use in chemical, biological or nuclear weapons or their delivery systems; it applies to all destinations except a listed group of countries when the end-use and consignees are there [GAC-ECL-GUIDE-26, item 5505]. It rarely touches a university satellite, but it is why an export record asks for the end-user and end-use as well as the item.

### 8.3.4 Group 2 and the Controlled Goods Program

The Controlled Goods Program (CGP), run by Public Services and Procurement Canada, requires anyone who examines, possesses or transfers controlled goods in Canada to be registered or exempt [PSPC-CGP]. Controlled goods are those in the schedule to the *Defence Production Act*, which for a space project means four things [CA-DPA-SCHED]:

1. US-origin defence articles as defined in the ITAR, and goods made with US-origin ITAR technical data (schedule s. 2);
2. most of ECL Group 2 (s. 3);
3. item 5504 of Group 5, except 5504.2.a.i (GNSS receiving equipment), 5504.2.d to f (payloads, ground control stations, chemiluminescent compounds) and 5504.2.i; and with 5504.2.a.ii read, for the purposes of the schedule, so that its reference to 1-9.A.4 means space launch vehicles only (s. 4). Item 5504.2.g, radiation-hardened microcircuits, remains a controlled good. The narrowing applies to 1-9.A.4 alone: s. 4(2)(a) keeps the references to 1-9.A.5 to 1-9.A.11 in full, and with them liquid, solid and hybrid rocket propulsion systems and their components. Two entries reach small spacecraft: 1-9.A.5, liquid rocket propulsion systems containing any of the systems or components in 1-9.A.6, and 1-9.A.6.f, propellant storage systems using capillary containment or positive expulsion (flexible bladders);
4. most of ECL Group 6 (s. 5). The items kept include propellant substances, with no quantity or performance condition: hydrazine above 70 % (6-4.C.2.a), hydrazine derivatives such as MMH and UDMH (6-4.C.2.b), DMAZ (6-4.C.2.g), the oxidisers in 6-4.C.4.a.1 and a.3 to a.6 (mixed oxides of nitrogen, MON, among them), ADN (6-4.C.4.b.2) and HNF (6-4.C.4.b.4); and liquid propellant tanks specially designed for any of these (6-3.A.8 as modified by s. 5(2)(l)). HAN-based propellants (6-4.C.3) and N₂O₄ (6-4.C.4.a.2) are among the Group 6 items the section excludes.

The reading of 5504.2.a.ii is the key point for a satellite team. A spacecraft, bus, payload or ground station is not a controlled good by virtue of 5504, so a university building a satellite from commercial parts does not, for that reason, need to register. It does need to register if it handles ITAR-listed US parts or technical data, radiation-hardened microcircuits meeting all of the 5504.2.g thresholds, or chemical propulsion of the kinds in items 3 and 4. Neither 1-9.A.5 nor the Group 6 propellant entries has a thrust or size threshold. On the plain reading, a CubeSat monopropellant module whose tank has a diaphragm or a surface-tension device is a 1-9.A.5 system, its propellant is a controlled good if it is hydrazine or ADN-based, and so is a tank designed for that propellant. Propulsion that stores its propellant as a gas (nitrogen, xenon) or as a solid (iodine, indium) meets none of these entries, and neither does a drag device. Section 8.7.1 applies the reading to EOSAT-1.

*[Source: PSPC-CGP; CA-DPA-SCHED, Schedule (section 35), ss. 2–5, read 2026-12-01 and, for ss. 4(2)(a) and 5, again on 2026-12-04; GAC-ECL-GUIDE-26 items 1-9.A.5, 1-9.A.6.f, 6-3.A.8 and 6-4.C]*

### 8.3.5 Permits, general export permits and advisory opinions

Where an item is controlled and its destination requires a permit, the exporter applies to GAC for an individual permit under EIPA section 7. GAC also issues general export permits for defined classes of export, made as regulations under the Act [CA-EIPA], and gives advisory opinions on whether an item is controlled [GAC-EBC-HB]. For a team unsure of a classification, an advisory opinion is the documented way to settle it before a shipment or a collaboration agreement depends on the answer. The portal for permits, the Guide and the handbook is GAC's Export and Import Controls site [GAC-EIC].

### 8.3.6 Technology and software: the General Notes

Two notes at the head of Group 1 decide most questions about publications and code [GAC-ECL-GUIDE-26, Group 1, General Technology Note and General Software Note].

The **General Technology Note** controls technology "required" for the development, production or use of listed items according to each Category, even when the technology also applies to unlisted items. It releases the minimum technology necessary for installing, operating, maintaining or repairing items that are not controlled or whose export has been authorised, and it does not apply to technology "in the public domain", to "basic scientific research", or to the minimum information needed for a patent application. Basic scientific research is defined as experimental or theoretical work undertaken principally to acquire new knowledge of fundamental principles or observable facts, not primarily directed towards a specific practical aim.

The **General Software Note** releases software that is generally available to the public through retail sale and designed for installation by the user, software "in the public domain", and the minimum object code needed to install, operate, maintain or repair items whose export has been authorised (the first and third releases do not apply to Category 5 Part 2 information security software).

"In the public domain" means made available without restrictions upon its further dissemination, and the Guide adds that copyright restrictions do not remove technology or software from the public domain. An open-source licence such as the GNU General Public Licence or CC BY, which restricts nothing about further dissemination, is consistent with the definition; a repository visible only to a project team is not in the public domain, whatever licence it carries.

Two limits follow for a university. Design work on a specific satellite is directed at a practical aim, so it is not basic scientific research, even when it is done in a laboratory; the research release covers the physics and stops short of the spacecraft design. And publication releases what is published, at the moment it is published: a draft paper, a thesis under embargo or an unpublished configuration file remains controlled technology until it is released.

---

## 8.4 The United States

### 8.4.1 ITAR: USML Category XV and the Canadian exemption

USML Category XV(a) lists spacecraft, whether developmental, experimental, research, scientific, commercial, civil or military, that have any of thirteen capabilities. The ones a small Earth-observation design must check are [US-ITAR §121.1, Category XV(a)]:

- (a)(7)(i): electro-optical visible and near-infrared (400–1 000 nm) or infrared remote sensing with fewer than 40 spectral bands and a clear aperture greater than 0.50 m;
- (a)(7)(ii)–(iv): hyperspectral sensing (40 bands or more) with ground sample distance limits (less than 30 m in VNIR and short-wave infrared, less than 200 m in mid-wave and less than 500 m in long-wave infrared, with spectral-bandwidth conditions), GSD being measured from nadir;
- (a)(9) positioning, navigation and timing signals; (a)(10) autonomous collision avoidance; (a)(12) inspection, surveillance or servicing of another spacecraft.

A note to paragraph (a) states that spacecraft not identified there are subject to the EAR under ECCNs 9A004 and 9A515. Paragraph (b) covers ground control systems and training simulators specially designed for the telemetry, tracking and control of XV(a) spacecraft. Paragraph (e) lists controlled parts by threshold, among them (e)(2) space-qualified optics with an active clear aperture greater than 0.35 m or any clear aperture greater than 0.50 m; (e)(3) space-qualified focal plane arrays with peak response above 900 nm and their readout circuits; (e)(4) space-qualified mechanical (active) cryocoolers and active cold-finger systems; (e)(10) attitude determination and control systems that give a geolocation accuracy, without ground control points, of 5 m (CE90) or better from LEO; (e)(12) mono- or bipropellant thrusters above 667.23 N (150 lbf) vacuum thrust; and (e)(16) space-qualified star trackers with accuracy of 1 arcsec (1σ) or better per star coordinate and a tracking rate of 3.0°/s or more. "Space-qualified" means designed, manufactured or qualified by test for operation above 100 km.

The ITAR's Canadian exemption, §126.5, lets US exporters send unclassified USML defence articles and defence services to Canada without a licence for end-use by Canadian federal or provincial authorities or by "Canadian-registered persons" (Canadian nationals and businesses, certain dual nationals and permanent residents registered under the *Defence Production Act*), subject to the exclusions in Supplement No. 1 to Part 126 [US-ITAR §126.5]. The exclusions for Category XV are wide: defence articles and services specific to XV(a) spacecraft (except commercial communications satellites with no other payload), to XV(b) ground control, to propulsion systems allowing on-orbit accelerations above 0.1 g, to attitude determination and control systems with pointing better than 0.02° per axis, to all parts for XV(a) items except those specially designed for commercial communications satellites, and to the technical data for all of these [US-ITAR, Supp. No. 1 to Part 126]. Re-export or retransfer from Canada to any destination other than the US, or to another end-user in Canada, needs DDTC's prior approval (§126.5(d)).

*[Source: US-ITAR §121.1 Category XV and §126.5 with Supplement No. 1 to Part 126 (eCFR, issue of 20 November 2026)]*

### 8.4.2 EAR: ECCN 9A515 and its licence exceptions

ECCN 9A515 covers spacecraft and related items not on the USML [US-EAR, ECCN 9A515]:

- **9A515.a** spacecraft not described in USML XV, subdivided into .a.1 electro-optical remote sensing with a clear aperture greater than 0.35 m and up to 0.50 m; .a.2 remote sensing beyond the near infrared (SWIR, MWIR or LWIR); .a.3 radar remote sensing between 1 and 10 GHz with bandwidth from 100 to 300 MHz; .a.4 space-based logistics, assembly or servicing; and .a.5 every other spacecraft.
- **9A515.b** telemetry, tracking and control equipment: .b.1 ground control systems and training simulators specially designed for the TT&C of 9A004.u or 9A515.a spacecraft; .b.2 terrestrial telemetry and telecommand processing equipment (the same functions as ECL 1-9.A.4.f.1); .b.3 simulators specially designed for verification of operational procedures, with the same four-part technical note as ECL 1-9.A.4.f.2.
- **9A515.d and .e** radiation-hardened microelectronic circuits specially designed for defence articles or 9A515 items, .d at the most demanding thresholds (total dose 5 × 10⁵ rad(Si) and more) and .e.1 for a total dose from 1 × 10⁵ to below 5 × 10⁵ rad(Si) with single-event effect immunity to a linear energy transfer of 80 MeV·cm²/mg or more.
- **9A515.g** remote sensing components specially designed for 9A515.a.1–.a.4 spacecraft, including optics up to 0.50 m and the payloads that perform those functions.
- **9A515.h** spacecraft thrusters using mono- or bipropellants with vacuum thrust of 667.23 N (150 lbf) or less.
- **9A515.x and .y** specially designed parts, components, accessories and attachments not listed elsewhere.

The reasons for control are national security, regional stability, missile technology (for some microcircuits, and for .h when the total impulse capacity reaches 8.41 × 10⁵ N·s) and anti-terrorism. A licence note states that items in 9A515.a.1–.a.4 and .g need a licence for every destination except Australia, Canada and the United Kingdom; for the remaining sub-items, the Commerce Country Chart decides. The licence exception for strategic trade authorisation (STA) is restricted for 9A515.a.1–.a.4 and .g and unavailable under one of its paragraphs for any 9A515 item, and the low-value shipment exception (LVS) has a $1 500 limit. A related-controls note places all services directly related to integrating any satellite with a launch vehicle under the ITAR, whatever the satellite's origin [US-EAR, ECCN 9A515].

*[Source: US-EAR, Supplement No. 1 to Part 774, ECCN 9A515 (eCFR, issue of 25 November 2026)]*

### 8.4.3 Re-export and US content in a Canadian satellite

A Canadian satellite with US-origin parts carries US controls with it. ITAR-listed parts remain ITAR items and their re-export needs DDTC approval (§126.5(d)); the ITAR notes in Category XV(e) explain that a USML part integrated into an EAR spacecraft becomes subject to the EAR only once integrated, while the technical data for it remain under the ITAR [US-ITAR §121.1, notes to paragraph (e)]. EAR-listed parts are governed on re-export by the EAR's rules for foreign-made items that incorporate US content (the de minimis rules), which this book has not verified in detail; a team must obtain a determination before re-exporting a satellite with significant US content to a third country. In Canada, ECL item 5504.2.i reaches US-origin items that the ITAR treats as having substantial military applicability.

Canada also controls US-origin items that appear on no other part of its list. ECL item 5400 covers all goods and technology of United States origin that are not included elsewhere in the List, for all destinations other than the United States. It leaves out goods or technology that have been further processed or manufactured outside the United States so that their value, form or use has changed substantially, or so that new goods or technology have been produced [CA-ECL, item 5400]. General Export Permit No. 12 lets any person export item 5400 goods without an individual permit, except to a country on the Area Control List or to Cuba, the Democratic People's Republic of Korea, Iran or Syria, and requires the notation "GEP-12" on the export report where the *Customs Act* requires one [CA-GEP12; GAC-US-ORIGIN]. Exports to those excluded destinations need an individual permit.

Item 5504.2.i and item 5400 thus stand side by side. The first catches US-origin articles with military applicability; the second is the residual entry, under which a US-made connector, radio module or test instrument that is on no other list still needs the general permit when it leaves Canada for a third country. EOSAT-1's shipment to a US launch site is outside item 5400, whose destinations exclude the United States; a launch from any other country brings it in for every US-origin part that has not been substantially transformed. Whether a US part built into a Canadian satellite has been "further processed" in the item's sense is a question for the compliance office and GAC. The consolidated List read for this paragraph was current to 11 June 2024 and the permit to 22 January 2025; both are to be confirmed against the consolidation in force.

---

## 8.5 Classification method and records

Classification is done item by item, with the specification in hand, against the current text of each list. GAC's handbook describes the Canadian method [GAC-EBC-HB, Section C]; the logic can be put in five steps that work for both countries.

1. **Identify the item** precisely: part number, revision, manufacturer, country of origin, and the specification sheet that gives the parameters the list entries use. A classification of "the star tracker" without a model and a datasheet is not a classification.
2. **Check the most restrictive list first.** For a US-origin item, check the USML (Category XV(a), (b) and (e)) before the CCL; for a Canadian export, check Group 2 before Group 1, and Group 1 entries before Group 5.
3. **Read each candidate entry's parameters** and compare with the specification, recording the numbers on both sides. An item meets an entry only when it meets every parameter the entry requires.
4. **Check the releases**: the General Technology and Software Notes (public domain, basic scientific research, minimum necessary information) in Canada; the EAR's published information and fundamental research provisions in Part 734 and the ITAR's public-domain provisions in the US.
5. **Record and review**: the entry (or "not listed"), the reasoning, the sources and their dates, the person who classified, the reviewer, and the date by which the classification must be re-checked because the lists change every year.

Figure 8.2 draws the decision tree for a small Earth-observation spacecraft in both directions: the US-origin view and the Canadian-export view.

![Figure 8.2](figures/out/fig_L1_08_2_classification_tree.png)

**Figure 8.2** — Classification decision tree for a small Earth-observation spacecraft. Left: if the item is of US origin (USML Category XV, then ECCN 9A515). Right: export from Canada (ECL 1-9.A.4 and Group 5, then the General Notes and the destination). A worksheet for engineers; the determination belongs to the compliance office.

*[Source: US-ITAR §121.1; US-EAR ECCN 9A515; GAC-ECL-GUIDE-26; GAC-EBC-HB. Drawn for this book.]*

---

## 8.6 Export events in a CubeSat project

Most export events in a university project are not shipments. Under the Canadian rules the controls apply regardless of the means of delivery [GAC-EBC-HB], and the US rules treat a release of technology to a foreign person inside the US as an export to that person's country. The events to watch are:

- sending a controlled datasheet, drawing or code to a partner abroad by e-mail, shared drive or a cloud service whose servers are abroad (GAC's notice on cloud storage is summarised below);
- giving a visiting researcher or a student from another country access to controlled technology, in Canada or abroad (Chapter 11 covers screening);
- presenting controlled technology at a conference outside Canada, or putting it in a thesis or paper before it is published;
- shipping hardware for a test (a fit-check, a thermal vacuum test at a foreign facility) and bringing it back;
- shipping the flight unit to a foreign launch site, and exchanging interface and safety data with a foreign launch provider and broker;
- buying US-origin parts, which brings in the US re-export rules, ECL item 5400 and, for ITAR parts, the Controlled Goods Program;
- buying parts from a vendor in another country, where the vendor is the exporter under its own law and the team is the end user (§8.6.1 takes the European Union as the case).

**Cloud storage.** GAC's Notice to Exporters No. 1159, issued on 1 December 2025, says when storing controlled technology on servers outside Canada is a transfer under the Act. It is one when the storage creates a reasonable possibility that a person outside Canada could examine the technology, for instance because staff abroad hold the decryption keys or because the data moved without strong encryption and access control. It is not one when the data are encrypted to an industry standard and the keys are managed so that access from outside is no more than a remote possibility. The notice recommends keys held in Canada under a Canadian resident's control, with rotation, revocation and access logs, and tells an exporter in doubt to apply for a permit [GAC-NOTICE-1159]. For a student team the practical rule is to ask the university where its shared drive stores data and who holds the keys before any controlled file is put on it.

### 8.6.1 Buying from vendors in the European Union

Many CubeSat units are sold from member states of the European Union. Several of the vendors whose products the configuration names as reference parts are based there, and EOSAT-1's iodine thruster is modelled on a class of unit sold from France; the origin of each part is still to be verified under E-4. When a Canadian team buys such a unit, the export is the seller's. The seller classifies the item under EU law, applies for any authorisation, and ships when it has it. The buyer's part is smaller but it is on the schedule's critical path, and it is easy to leave out of a project plan.

The rules are in Regulation (EU) 2021/821, adopted on 20 May 2021, which sets a common list of dual-use items in its Annex I and leaves individual and global authorisations to the competent authority of each member state. The Commission amends Annex I each year by delegated regulation; it adopted updates on 8 September 2025 and on 14 September 2026 [EU-DUALUSE-WEB]. Annex I is built from the same multilateral lists as Group 1 of Canada's ECL, so the entry numbers correspond: Canada's 1-7.A.4 is the EU's 7A004 (star trackers), 1-7.A.5 is 7A005 (satellite navigation receivers with the listed features) and 1-9.A.4 is 9A004 (spacecraft, buses, payloads and on-board systems). This book has read the Canadian entries in the January 2026 Guide and has not read Annex I in the Official Journal, so the correspondence of each sub-entry is to be confirmed against the consolidated Regulation before a classification relies on it.

For listed items going to Canada the seller may not need an individual licence. The Commission's page names Canada among the destinations of the first Union general export authorisation [EU-DUALUSE-WEB]. That authorisation does not cover every item in Annex I, and which items it excludes was not read for this edition (to be confirmed against Annex II of the Regulation). A seller using a general authorisation still has conditions to meet, and a seller whose item is excluded applies for an individual licence, which takes time that the regulation does not fix.

A buyer sees these rules through the seller's terms and forms. One Dutch web shop's general terms, in force since 1 August 2016, say that some items may not be available in the buyer's country, that the seller will tell the buyer when an export permit or licence is needed and may revise the delivery time, and that a government's refusal or suspension of an export licence is force majeure, for which the seller is not liable (Articles 2.5 and 11) [ISIS-TERMS]. Sellers of this kind also ask for a signed end-user statement and a description of the mission before they accept an order; the wording of the form used by a given seller is to be confirmed with that seller.

Four things follow for the project.

1. **Schedule.** The delivery date on a quotation is conditional on the licence. The procurement plan carries the licence as a separate line with its own risk, and long-lead units are ordered early enough that a refusal leaves time for a second source.
2. **Contract.** Under terms like those above the buyer bears the delay. A team that has paid in advance should ask what is refunded if the licence is refused.
3. **The end-user statement is a commitment.** It names the end user, the end use and often the country of use, and it may forbid re-export without the seller's or the authority's consent. The statement is signed by someone who can bind the university, a copy goes in the compliance register, and its terms are checked against the launch plan, since the flight unit will leave Canada for the launch site with the part inside.
4. **Canadian control begins at delivery.** Once the unit is in Canada, its export from Canada is governed by the ECL entry that describes it, whatever the EU entry was, and the classification of §8.5 is done again on the Canadian list.

For EOSAT-1 the thruster is the case to work. The seller would classify it under Annex I, obtain its national authority's licence or use a general authorisation, and ask the university for an end-user statement that names the launch from the United States. Table 8.1 then classifies the delivered thruster under the ECL for the shipment to the launch site. The end-user statement is filed as evidence with the export entries of the register (Appendix B, R35 to R38), and the origin of each reference part remains to be verified under E-4 (finding L1-DR-11).

*[Source: EU-DUALUSE-WEB and ISIS-TERMS, as read on 15 December 2026; GAC-ECL-GUIDE-26 for the Canadian entry numbers]*

---

## 8.7 EOSAT-1 worked examples

### 8.7.1 Worked example 1: classifying EOSAT-1

**Inputs.**

- Imager: four bands at 443, 560, 665 and 865 nm (`mission.yaml`); nadir GSD 33.39 m at 513 km (NUMBERS.md H1); clear aperture 30 mm [EXTENSION E-1, proposed]; a detector cooler holding the focal plane at −15 °C (`payload.yaml` `fpa_cooler_target_c`), specified as thermoelectric since 4 December 2026 (`payload.yaml` `fpa_cooler_type`; finding L1-DR-10).
- Attitude: pointing 1σ of 0.020° in NOMINAL and 0.007° in FINE_POINT; star tracker noise-equivalent angle 6 arcsec across boresight and 40 arcsec about it, low-frequency bias 3 arcsec, misalignment 15 arcsec (`aocs.yaml`); no autonomous collision avoidance.
- Propulsion: one iodine electric thruster, its propellant stored as a solid and fed as a vapour, with no liquid feed system (S5, `prop.yaml`). This baseline replaced a monopropellant thruster of 0.33 N on 0.400 kg of LMP-103S on 4 December 2026 (finding L1-DR-21); the earlier design is kept below as the worked case of a design that enters the schedule.
- Origin of the reference parts: the configuration names commercial parts as mass and power anchors (EnduroSat, GomSpace, Simera Sense, a "Blue Canyon NST class" star tracker, NewSpace Systems and Sinclair Interplanetary class actuators). Their countries of origin and published classifications are not verified in this volume [EXTENSION E-4, to verify].

**Method.** Apply the five steps of §8.5 to the spacecraft and to the parts whose parameters are close to a threshold, first as if each were of US origin and then as a Canadian export. Every number compared is computed in `analysis/ch08_export.py`.

**The thresholds.** Geolocation from pointing needs one derivation. For a nadir-pointing imager at altitude $h$, an attitude error $\sigma_\theta$ on each axis moves the line of sight on the ground by $\sigma_g = h\tan\sigma_\theta$ along each axis. For a circular normal distribution the radius containing 90 % of the points is

$$\mathrm{CE90} = \sqrt{-2\ln 0.10}\;\sigma_g = 2.146\,\sigma_g$$

so the ITAR's 5 m CE90 corresponds to $\sigma_g$ = 2.33 m. Geolocation without ground control points depends on attitude knowledge, so the comparison uses the star tracker's noise and bias (with and without the 15 arcsec misalignment, which calibration removes), and the control error is shown for reference.

**Result.** Table 8.1.

**Table 8.1** — EOSAT-1 against the thresholds that could apply (the book's reasoning; not a determination).

| Item and parameter | EOSAT-1 value | Threshold | Margin | Entry checked and result |
|---|---|---|---|---|
| Imager clear aperture | 0.030 m | > 0.50 m (XV(a)(7)(i)); > 0.35 m (9A515.a.1) | 16.7× and 11.7× below | Not XV(a)(7); not 9A515.a.1 |
| Spectral range and band count | 443–865 nm, 4 bands | VNIR ≤ 1 000 nm; hyperspectral ≥ 40 bands | Within VNIR; 4 bands | Not 9A515.a.2 (no SWIR/MWIR/LWIR); hyperspectral GSD tests do not apply |
| Focal plane peak response | Longest band 865 nm | > 900 nm (XV(e)(3)) | Below, if the detector is silicon | Not XV(e)(3), subject to the detector datasheet |
| Detector cooler | Thermoelectric (no moving parts) | Mechanical cryocooler or active cold finger (XV(e)(4)) | Outside the entry's class | Not XV(e)(4); finding L1-DR-10 closed |
| Geolocation from attitude knowledge, calibrated | σ 6.7″ → CE90 35.8 m | ≤ 5 m CE90 (XV(e)(10)) | 7.2× coarser | Not XV(e)(10) |
| Geolocation, uncalibrated misalignment | σ 16.4″ → CE90 87.7 m | ≤ 5 m CE90 | 17.5× coarser | Not XV(e)(10) |
| Pointing control, NOMINAL / FINE_POINT | 0.020° / 0.007° (CE90 384.3 / 134.5 m) | "Better than 0.02° per axis" (Supp. No. 1 to Part 126) | NOMINAL at the value; FINE_POINT better | Relevant only if the ADCS were an ITAR item; it is not |
| Star tracker accuracy | 6″ across, 40″ about boresight | ≤ 1″ (XV(e)(16)); ≤ 20″ azimuth (ECL 1-7.A.4.a) | 6× coarser than 1″; across-axis within 20″, roll outside | Not XV(e)(16); ECL 1-7.A.4.a depends on how "azimuth accuracy" is specified by the maker: finding L1-DR-11 |
| Electric thruster thrust and specific impulse | 0.80 mN at 1 165 s in use; unit maxima 1.1 mN and 2 400 s | > 300 mN **and** > 1 500 s (XV(e)(11)(iv)) | Thrust 273× below at the unit maximum; Isp above 1 500 s, but the entry needs both | Not XV(e)(11); not 9A515.h (mono- and bipropellant thrusters only) |
| Electric thruster input power | 60 W in use; unit maximum 65 W | > 15 kW (XV(e)(11)(iv)) | 231× below | Not XV(e)(11) |
| Propellant storage and feed | Solid iodine, sublimed; no liquid in the system | Liquid rocket propulsion with capillary or positive-expulsion storage (ECL 1-9.A.5, 1-9.A.6.f) | Outside the entry's class | Not 1-9.A.5; not a controlled good |
| Propellant substance | Iodine | Group 6 propellants kept by DPA s. 5 (6-4.C.2, 6-4.C.4) and their tanks (6-3.A.8) | Not in the list | Not a controlled good |
| On-orbit acceleration | 8.9 × 10⁻⁵ m/s² (9.1 × 10⁻⁶ g) at 1.1 mN | > 0.1 g (Supp. No. 1 exclusion) | About 11 000× below | Not relevant |
| Autonomous collision avoidance | None | XV(a)(10) | — | Not XV(a)(10) |

*[Source: `analysis/ch08_export.py` (C8.1–C8.4); thresholds from US-ITAR §121.1 (Category XV(e)(4), (e)(11)(iv)) and Supp. No. 1 to Part 126, US-EAR ECCN 9A515, GAC-ECL-GUIDE-26 items 1-7.A.4, 1-9.A.5, 1-9.A.6.f, 6-3.A.8 and 6-4.C, CA-DPA-SCHED ss. 4(2)(a) and 5. Thruster values: `prop.yaml` (operating point) and the ThrustMe NPT30-I2-1U published maxima as recorded in the repository's design note `docs/compliance/EOSAT1_IODINE_BASELINE.md` (4 December 2026); S5 owns them]*

**Classification, US-origin view.** EOSAT-1 has none of the XV(a) capabilities, so it is not an ITAR spacecraft. Its imager's aperture and spectral range keep it out of 9A515.a.1 to .a.4, so if it were a US-origin item it would be ECCN 9A515.a.5. Its iodine thruster, if US-origin, is outside 9A515.h, which covers mono- and bipropellant thrusters only, and below XV(e)(11)(iv), which needs more than 300 mN together with more than 1 500 s, or more than 15 kW of input power; a specific impulse above 1 500 s on its own does not meet the entry. Specially designed for a 9A515 spacecraft, it would be 9A515.x. None of the parts in Table 8.1 meets a USML (e) threshold on the data available.

**Classification, Canadian export view.** EOSAT-1 is a "spacecraft" under 1-9.A.4.b and therefore also 5504.2.a.ii. Its on-board computer and attitude and orbit control units, the thruster among them, are 1-9.A.4.e items when exported separately, being specially designed for spacecraft. Its imager is caught by 1-9.A.4.d only if it incorporates one of the listed optical or detector items (which needs the detector and optics datasheets); otherwise, exported on its own, it is 5504.2.d. Its ground station equipment, if specially designed for spacecraft TT&C, is 5504.2.e, and its telemetry and telecommand processing equipment is 1-9.A.4.f.1. Under the *Defence Production Act* schedule, none of these is a controlled good by virtue of 5504, because 5504.2.a.ii is read as launch vehicles only and 5504.2.d and .e are excluded. The propulsion stays outside the schedule's other routes as well: iodine is stored as a solid and sublimed into the thruster, so the system contains no liquid rocket propulsion system (1-9.A.5) and no Group 6 propellant or tank (6-4.C, 6-3.A.8). EOSAT-1 as now specified therefore contains no controlled goods, unless it carries ITAR (USML) parts or 5504.2.g microcircuits.

**The earlier monopropellant design: how a design crosses the line.** Until 4 December 2026 the series baselined a 0.33 N monopropellant thruster fed with 0.400 kg of LMP-103S from a 560 cm³ blowdown tank at 22 bar, which S5 assumed had a diaphragm. LMP-103S is a blend of ADN with methanol, ammonia and water. The US-origin rows of the old Table 8.1 were clear: 0.33 N is 2 022 times below the 667.23 N of XV(e)(12), so a US-origin thruster would have been 9A515.h, and its 816 N·s of total impulse was 1 031 times below the missile-technology reason on 9A515.h. The Canadian schedule gave a different answer, because the entries that catch such a module carry no thrust or size threshold:

- the module is a liquid rocket propulsion system containing a 1-9.A.6 component, since a diaphragm is positive expulsion and a surface-tension device is capillary containment (1-9.A.6.f), so it is 1-9.A.5 and kept by s. 4(2)(a);
- the propellant is ADN-based, 6-4.C.4.b.2, which s. 5 keeps; the Group 6 note on CAS numbers says a mixture containing a listed chemical may carry another CAS number, so the cautious reading treats the blend as the listed item;
- the tank, specially designed for that propellant, is 6-3.A.8 as modified by s. 5(2)(l).

A laboratory that built or held the module would therefore have needed CGP registration on the plain reading, and every student, visitor and partner who examined it would have needed to be registered or exempt. A hydrazine module would have been in the same position under 6-4.C.2.a, and a HAN-based one would have escaped the propellant entry (6-4.C.3 is excluded) but kept the module and tank entries. Nothing was built, and the published design is public-domain technology, so the finding concerned a future build. The design entered the schedule while clearing every US threshold by a factor of a thousand or more, because the Canadian entries depend on the propellant and on how it is stored. Finding L1-DR-21 (§8.7.2) records the change of baseline.

*[Source: CA-DPA-SCHED ss. 4(2)(a), 5; GAC-ECL-GUIDE-26 items 1-9.A.5, 1-9.A.6.f, 6-3.A.8, 6-4.C.2, 6-4.C.4 and the Group 6 note on CAS numbers; `analysis/ch08_export.json` C8.4m for the monopropellant ratios]*

**Sanity check.** The result is what one would expect from the structure of the lists: the ITAR keeps the high-end capabilities (large apertures, fine geolocation, large thrusters) and every ordinary small satellite lands in the EAR's catch-all spacecraft entry and in Canada's spacecraft entry. Each margin in Table 8.1 is at least a factor of 7, except the pointing control value, which sits at the 0.02° wording but is irrelevant for a non-ITAR system, and the star tracker roll accuracy, which needs the maker's statement. Small changes to the design would not move EOSAT-1 across a line; a change of instrument would (Problem 8.4), and so would a change of propellant, as the monopropellant case shows.

### 8.7.2 Design-review findings L1-DR-10, L1-DR-11 and L1-DR-21

**L1-DR-10: the detector cooler's technology is not specified.** `payload.yaml` defines a 15 W cooler holding the focal plane at −15 °C with a cold finger, but not whether it is thermoelectric or mechanical. A space-qualified mechanical cryocooler or active cold-finger system is USML XV(e)(4) if of US origin, which would make it a controlled good in Canada and bring in the §126.5 exclusions. A thermoelectric cooler at a 20 K lift from a +5 °C ambient (`fpa_ambient_c`) is the likely design and is not caught. *Options.* (1) Specify a thermoelectric cooler in `payload.yaml` and pass the value to P1 and S2; (2) specify a mechanical cooler of non-US origin; (3) leave it open and carry a CGP registration risk. *Recommendation.* Option 1; P1 owns the decision. *Resolution (4 December 2026).* Option 1. `payload.yaml` now states `fpa_cooler_type: thermoelectric`. The choice agrees with P1's finding P1-DR-15: once the cold stage is physically isolated (0.05 W/K), a single-stage bismuth-telluride module holds −15 °C against a +12 °C sink on 4.81 W including its driver. The simulator keeps its 15 W cooler law as a teaching abstraction. Closed.

**L1-DR-11: the reference parts' origins and classifications are unverified.** The configuration's parts are named as mass and power anchors, none of them a procurement decision, and E-4 lists them for verification. Two classifications in Table 8.1 depend on facts only a manufacturer's datasheet or export statement can supply: the star tracker's specified azimuth accuracy against ECL 1-7.A.4.a (its 40 arcsec roll noise is outside 20 arcsec, its 6 arcsec cross-boresight noise inside), and the detector's peak response. *Recommendation.* Before PDR, obtain each part's published classification (ECCN or ECL entry) from its maker, record it in the bill-of-materials classification record (Problem 8.5), and close E-4.

**L1-DR-21: the monopropellant module would have been a controlled good.** *Finding (4 December 2026).* EOSAT-1's earlier propulsion, LMP-103S in a blowdown tank with a diaphragm, meets ECL 1-9.A.5 through 1-9.A.6.f (the module), 6-4.C.4.b.2 (the propellant) and 6-3.A.8 (the tank), all kept in the *Defence Production Act* schedule by ss. 4(2)(a) and 5 with no thrust threshold. A surface-tension device in place of the diaphragm meets the same entry. The earlier conclusion of this chapter, that EOSAT-1 contained no controlled goods unless it carried ITAR parts or 5504.2.g microcircuits, had missed these routes. *Options.* (1) Keep the design as published teaching material and state that the module, its propellant and its tank would be controlled goods if built or held in Canada; (2) move the baseline to propulsion outside the schedule, either an electric thruster with solid-stored propellant below XV(e)(11)(iv) or no thruster and a drag device; (3) keep the monopropellant as a real-build option and register with the CGP if it is built. *Ruling.* The author chose option 2 with an iodine electric thruster, so that a team can build EOSAT-1 without holding controlled goods. *Owner.* S5 owns the propulsion design and its velocity-change, power and mass budgets; L2, V2 and the simulator follow S5, and the thruster rows of Table 8.1 follow S5's values. *Status.* Closed for classification. Questions C2 and C3 of the repository's screening review (`docs/compliance/CGP_EXPORT_REVIEW.md` §6), which ask PSPC to confirm the reading for small-satellite monopropellant modules, stay open for the general case.

### 8.7.3 Worked example 2: the simulator as a controlled item

**Inputs.** The EOSAT-1 simulator in `sim/`: open-source software (GPL-3.0, `tools/TOOL_MAP.md`) that runs a mission control system with telemetry frame processing and command formatting, procedures, a planner and an instructor station, and is used in O1 for command-sequence checks, training and rehearsals. Its configuration describes a spacecraft that has not been built.

**Method.** Compare the simulator's functions with ECL 1-9.A.4.f and 1-9.D.5 and with ECCN 9A515.b, then apply the General Software Note and the EAR's published-software provisions.

**Result.**

1. *Function.* The simulator's purpose is the one the ECL's technical note describes: command-sequence confirmation, operational training, operational rehearsals and operational analysis. Its mission control system performs telemetry frame synchronisation and error correction for monitoring the bus's health, and formats commands to control the bus, which are the functions of 1-9.A.4.f.1. Its software is of the kind 1-9.D.5 covers. The parallel US entries are 9A515.b.2 and .b.3.
2. *Specially designed.* Both lists control simulators "specially designed" for spacecraft. A simulator written for a teaching spacecraft that will never fly is an unusual case: it is specially designed for a spacecraft's operations, but not for any spacecraft that exists. The book does not resolve the question; a university that relies on the answer should ask GAC for an advisory opinion.
3. *Release.* The question matters less once the software is published. Under the General Software Note, software "in the public domain" is not controlled, and the definition (available without restrictions on further dissemination; copyright does not count as a restriction) fits software published openly under GPL-3.0. The same reasoning applies to the configuration files and the procedures, as technology, under the General Technology Note, once they are published.
4. *What remains controlled.* Unpublished material: a configuration developed for a real controlled spacecraft, flight-specific procedures, or modifications held in a private repository. Each needs a release review before it is shared with a foreign person or posted.

The practical rule for the series is that material is reviewed before publication and published without restriction afterwards, and that nothing flight-specific from a real mission enters the open repository. This is author question Q7; Chapter 11 sets out the release-review procedure.

*[Source: GAC-ECL-GUIDE-26 items 1-9.A.4.f, 1-9.D.5, General Software Note and the definition of "in the public domain"; US-EAR ECCN 9A515.b]*

### 8.7.4 Worked example 3: the launch campaign from a US site

**Inputs.** Launch on a US rideshare from a US launch site, procured through a broker [EXTENSION E-2, proposed]; T-0 = 2026-08-20; the export events and dates of Table 8.2, which are typical rideshare milestones assumed for this example and not taken from any launch provider's documents.

**Method.** List each transfer, decide which country's controls apply and in which direction, and identify the authorisation or exemption, following §§8.3–8.4.

**Result.**

**Table 8.2** — EOSAT-1 export events for a launch from a US site (dates assumed relative to T-0).

| Date | Event | Direction | Canadian control | US control |
|---|---|---|---|---|
| 2025-08-20 (T-0 − 365 d) | Launch services agreement; interface control document and safety data exchange begin | Canada → US (technical data) | 1-9.E.1 technology for the spacecraft; check the handbook's D.5 list for exports to the US; record | None on the Canadian data; the provider's data to EOSAT-1's team are the provider's export, which it must authorise |
| 2025-11-23 (T-0 − 270 d) | Interface data package, mass and centre-of-mass data to broker and provider | Canada → US | As above | As above |
| 2026-02-21 (T-0 − 180 d) | Fit check of the engineering model at the dispenser supplier | Canada → US and back (temporary) | Temporary export of a 1-9.A.4 item; check D.5 | Return to Canada of a Canadian item |
| 2026-07-06 (T-0 − 45 d) | Flight unit shipped to the US integration site | Canada → US (permanent) | 1-9.A.4.b / 5504.2.a.ii (5504 does not apply to the US); check D.5 | Once in the US, the satellite is subject to US jurisdiction; any US-origin parts already carry their own classifications |
| 2026-07-21 (T-0 − 30 d) | Integration into the dispenser and the launch vehicle | US site | — | ITAR: assistance to a foreign person in integrating a satellite with a launch vehicle is a defence service, whatever the satellite's origin; the provider needs DDTC authorisation to support the team |
| 2026-08-27 (T-0 + 7 d) | Post-launch data: state vectors, separation report | US → Canada | — | Provider's export; normally limited to what its authorisation covers |

*[Source: `analysis/ch08_export.py` (C8.6) for the dates; GAC-EBC-HB; GAC-ECL-GUIDE-26; US-ITAR §121.1 Category IV(i) and the related-controls note of US-EAR ECCN 9A515 for the integration services]*

![Figure 8.3](figures/out/fig_L1_08_3_export_events.png)

**Figure 8.3** — Export events on the EOSAT-1 launch-campaign timeline, with the kind of transfer at each event. Dates are assumed relative to T-0 = 2026-08-20.

*[Source: `analysis/ch08_export.json`; figure script `figures/scripts/fig_L1_08_3_export_events.py`]*

**Reading.** On the Canadian side, the main question is whether the shipments and data exchanges to the US need permits, which the handbook's Section D.5 answers for each listed item; 5504 does not apply to the United States, and many Group 1 items need no permit to the US. On the US side, the surprise for a first-time team is the integration support: what the provider's engineers can tell the team about the launch vehicle, and what help they can give at the site, is set by the provider's ITAR authorisation, which the team should ask about when the launch services agreement is negotiated. The team itself needs no US authorisation to ship its own Canadian satellite to the US, but it must declare the US-origin content of what it ships if it later re-exports anything.

**Check.** The dates follow from T-0 by the stated offsets (computed in the script). The legal reading of each row cites the instrument; where an instrument the book has not verified would decide the answer (the D.5 list for each item, the EAR's de minimis rules), the table says "check" and the compliance office decides.

---

## 8.8 How you know you are compliant

- **Classification records** for every item in the bill of materials, every software package and every document set that leaves the team, with the entry, the reasoning, the sources and their dates, the classifier and the reviewer (Problem 8.5). Verified by inspection at PDR and CDR, and on any change of supplier or part.
- **Permits and authorisations** on file before each export event in Table 8.2, with the permit number or the exemption relied on written on the shipping and transfer records.
- **Release reviews** for every publication, thesis, conference talk and repository push, recorded with the release relied on (public domain, basic scientific research, minimum necessary information).
- **People records**: screening and access records for team members and visitors (Chapter 11), and CGP registration where the team holds controlled goods.
- **Currency**: each classification carries a re-check date, because the ECL Guide, the USML and the CCL are amended every year; the January 2026 Guide came into force on 1 May 2026, and §126.5 of the ITAR was last amended on 18 September 2026 (91 FR 59063).

---

## Summary

Export controls require authorisation for transfers of listed goods and technology across borders and to foreign persons, by any means. Canada implements the Wassenaar and MTCR lists through the Export Control List and its January 2026 Guide: item 1-9.A.4 catches every spacecraft, bus, on-board command and data handling, payload data and AOCS system, terrestrial TM/TC equipment and operational simulator, with 1-9.D.5 for the software that operates them; item 5504.2 adds payloads, ground control stations and radiation-hardened microcircuits (all destinations except the US); 5505 is the weapons-of-mass-destruction catch-all. The General Technology and Software Notes release public-domain material, basic scientific research and the minimum necessary information. The Controlled Goods Program applies to US-origin ITAR articles, most of Group 2, parts of 5504 (including 5504.2.g and the entries 1-9.A.5 to 1-9.A.11, which cover liquid, solid and hybrid rocket propulsion, but excluding spacecraft, payloads and ground stations) and most of Group 6, whose propellant substances (hydrazine, MMH, MON, ADN) and propellant tanks are controlled goods whatever the size of the system.

In the US, spacecraft with USML Category XV(a) capabilities are ITAR items and all others are ECCN 9A515 items, the EAR's .a.1–.a.4 entries capturing larger optics, beyond-NIR sensing, radar and servicing, and .a.5 everything else. The §126.5 Canadian exemption excludes most of Category XV, and re-export needs DDTC approval. Integration services for any satellite on a US launch vehicle are ITAR defence services.

EOSAT-1, with a 30 mm aperture, four VNIR bands, geolocation no better than 35.8 m CE90 and an iodine electric thruster, would be 9A515.a.5 if it were US-origin and is ECL 1-9.A.4.b and 5504.2.a.ii as a Canadian export. As now specified it contains no controlled goods, unless it carries ITAR (USML) parts or 5504.2.g microcircuits. The earlier monopropellant design would have been a controlled good on the plain reading of the schedule (module 1-9.A.5, tank 1-9.A.6.f and 6-3.A.8, ADN propellant 6-4.C.4.b.2), and the series changed the baseline for that reason (L1-DR-21). The detector cooler is now specified as thermoelectric (L1-DR-10, closed); the unverified origins and classifications of the reference parts (L1-DR-11) remain open. The open simulator is released from control once published without restriction, subject to the question of whether a simulator for a notional spacecraft is "specially designed" at all.

---

## Problems

**8.1** Classify five components under the ECL and, if US-origin, under the USML or CCL, giving the entry and the deciding parameter: (a) a spaceborne GNSS receiver without decryption or adaptive antennas; (b) a star tracker with 3 arcsec accuracy on all axes and a 5°/s tracking rate; (c) a radiation-hardened FPGA rated 3 × 10⁵ rad(Si) total dose, latch-up immune to 80 MeV·cm²/mg; (d) an S-band transceiver designed for CubeSats; (e) a cold-gas thruster of 0.05 N.

**8.2** A visiting researcher from a country not on any embargo list joins EOSAT-1's AOCS team for six months. List the Canadian controls engaged (by entry), the information the researcher may see without a permit, and the measures the team should put in place.

**8.3** Is presenting EOSAT-1's AOCS design at a conference in Germany an export? Answer under the ECL, identify the release that would apply to the published paper, and state when the release takes effect.

**8.4** EOSAT-1's imager is replaced by a 0.40 m aperture SWIR imager. Reclassify the spacecraft as if US-origin, and compute its diffraction-limited ground resolution at 1.6 µm from 513 km. Which licence note in ECCN 9A515 now applies, and does Canada benefit from it?

**8.5** Design the classification record for a project bill of materials: list the fields, explain why each is needed, and fill one row for EOSAT-1's thruster.

**8.6** Plan the export permits for launching EOSAT-1 from India instead of the United States: which ECL entries apply to the shipment, which change from the US case, and which US controls follow any US-origin parts.

**8.7** Explain how ECL item 5504.2.i reaches US-origin items in Canada, and contrast it with the §126.5(d) re-export rule.

**8.8** Compute the ground CE90 geolocation for EOSAT-1 in FINE_POINT from its control error alone, and for a hypothetical star tracker of 1 arcsec (1σ) with no other error. Does the second meet USML XV(e)(10)? What does the result say about which part of an ADCS the 5 m threshold is aimed at?

### Answers

**8.1** (a) ECL 1-7.A.5 does not apply (no government decryption, no adaptive antenna); as a component specially designed for a spacecraft on-board system it may fall under 1-9.A.4.e.3 when exported separately; US: not USML XV(e); check the CCL's navigation entries (record "to be determined by the maker's ECCN"). (b) ECL 1-7.A.4.a (3″ ≤ 20″); US: not XV(e)(16) (3″ > 1″); a CCL star-tracker ECCN applies (9A515 related controls point to 7A004 and 7A104). (c) Not 5504.2.g (3 × 10⁵ < 5 × 10⁵ rad(Si)); US: 9A515.e.1 if specially designed for 9A515 items (1 × 10⁵ ≤ 3 × 10⁵ < 5 × 10⁵ with LET ≥ 80). (d) ECL: 1-9.A.4.e.1 if specially designed for spacecraft command and telemetry handling, else check Category 5; US: 9A515.x if specially designed, unless listed elsewhere. (e) Not 9A515.h (cold gas is not mono- or bipropellant); 9A515.x if specially designed. Controlled Goods Program: a thruster that stores its gas as a gas (nitrogen, xenon in a plain pressure vessel) meets neither 1-9.A.5 nor a Group 6 entry and is not a controlled good. One that stores a liquefied gas such as butane or R-236fa, often behind a capillary device, is uncertain, because 1-9.A.6.f catches the storage while the system is not a rocket engine burning a liquid propellant; record it as "to verify" and ask PSPC. Compare the monopropellant case of §8.7.1, where the module, the ADN propellant and the tank are controlled goods.

**8.2** Controlled technology under 1-9.E.1 (development of 1-9.A.4.e AOCS equipment) and 5504.2.a.ii/.c; the researcher may see published and public-domain material and basic scientific research without a permit; measures: classify the AOCS documents, separate published from controlled material, obtain a permit or GAC advisory opinion for the controlled material if the researcher is to see it, record access (Chapter 11).

**8.3** Yes: presenting unpublished controlled technology abroad is an export, whatever the means of delivery. The paper is released as "in the public domain" once published without restriction (General Technology Note); the release takes effect on publication, so the slides and the talk need a review before travel.

**8.4** 9A515.a.1 (0.35 < 0.40 ≤ 0.50 m) and 9A515.a.2 (SWIR); not USML XV(a)(7)(i) (0.40 ≤ 0.50 m; and not hyperspectral). Diffraction limit 1.22 × 1.6 µm / 0.40 m × 513 km = 2.5 m. Licence note 1: worldwide licence for .a.1–.a.4 and .g except Australia, Canada and the UK, so export to Canada needs no licence under that note (other conditions still apply).

**8.5** Fields: item, part number and revision, maker, country of origin, specification reference and date, candidate entries checked, parameters compared (item value and threshold), result (entry or not listed), release relied on, destinations and permit needs, classifier, reviewer, date, re-check date, maker's published classification. Add a field for the Controlled Goods Program result (not listed, controlled good with schedule section and entry, or to verify), because the CGP list differs from the export list. Thruster row for the iodine baseline: NPT30-I2 class, French origin; unit maxima 1.1 mN, 2 400 s and 65 W against XV(e)(11)(iv) (> 300 mN and > 1 500 s, or > 15 kW): thrust 273× and power 231× below, so not met although the Isp exceeds 1 500 s; US-origin case 9A515.x if specially designed (9A515.h covers only mono- and bipropellant thrusters); Canada: part of a 1-9.A.4 spacecraft, or 1-9.A.4.e.3 if exported alone as AOCS actuation; CGP: not listed (solid propellant, no liquid feed, no Group 6 substance). For the earlier monopropellant thruster the row read: 0.33 N; US-origin 9A515.h (≤ 667.23 N, 2 022× below), no MT reason (816 N·s against 8.41 × 10⁵ N·s); CGP: controlled good as part of a 1-9.A.5 module (DPA s. 4(2)(a)), with the ADN propellant (6-4.C.4.b.2) and the tank (6-3.A.8) under s. 5.

**8.6** ECL 1-9.A.4.b and 5504.2.a.ii both apply to India (5504 excludes only the US), so an individual permit is needed for the satellite and for the technical data; the D.5 US exceptions no longer help. US-origin EAR parts follow the EAR's re-export rules to India; ITAR parts need DDTC approval under §126.5(d), and some may be excluded altogether.

**8.7** 5504.2.i makes US-origin articles that the ITAR treats as having substantial military applicability, and that are specially designed for military purposes, Canadian controlled items for export from Canada (all destinations except the US). §126.5(d) is the US side: any re-export or retransfer of an ITAR article from Canada needs DDTC's prior approval. A Canadian exporter of such an item therefore needs both a Canadian permit and US approval.

**8.8** FINE_POINT control: σ_g = 62.7 m, CE90 134.5 m. A 1″ star tracker alone: σ_g = 513 km × 4.85 µrad = 2.49 m, CE90 5.34 m, just outside 5 m. The threshold is aimed at attitude knowledge (determination) of the arcsecond class combined with precise position and timing; control error does not enter geolocation once the image is time-tagged with the attitude solution.
